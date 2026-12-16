"""Unit tests for Phase II v2 additive training, regularization, and calibration primitives."""

from __future__ import annotations

import math

import numpy as np
import pytest
import torch
from torch import nn

from adaptation.v2_training import (
    SourceTrainingPolicyV2,
    SupportPolicyV2,
    apply_lr_multiplier,
    build_adamw_param_groups,
    compute_query_calibration_metrics,
    cosine_warmup_lr_multiplier,
    is_bn_buffer,
    is_no_weight_decay_param,
    l2_sp_penalty,
    labram_layer_id,
)


def test_source_and_support_policy_validation_rejects_invalid_and_bool_inputs() -> None:
    policy = SourceTrainingPolicyV2()
    assert policy.optimizer == "adamw"
    assert policy.drop_prob == 0.0
    assert policy.attn_drop_prob == 0.0
    assert policy.drop_path_prob == 0.0
    assert policy.label_smoothing == 0.1

    support = SupportPolicyV2()
    assert support.optimizer == "adamw"
    assert support.l2_sp_lambda == 0.05
    assert support.support_scope == "all"

    # Reject bools masquerading as int/float and invalid bounds.
    with pytest.raises(ValueError):
        SourceTrainingPolicyV2(epochs=True)
    with pytest.raises(ValueError):
        SourceTrainingPolicyV2(batch_size=65)
    with pytest.raises(ValueError):
        SourceTrainingPolicyV2(learning_rate=float("nan"))
    with pytest.raises(ValueError):
        SourceTrainingPolicyV2(layer_decay=0.0)
    with pytest.raises(ValueError):
        SourceTrainingPolicyV2(cached_frozen_features=True, drop_prob=0.1)
    with pytest.raises(ValueError):
        SupportPolicyV2(steps=False)
    with pytest.raises(ValueError):
        SupportPolicyV2(l2_sp_lambda=-0.01)
    with pytest.raises(ValueError):
        SupportPolicyV2(label_smoothing=1.0)


def test_llrd_and_lora_plus_param_groups_and_zero_wd() -> None:
    assert labram_layer_id("backbone.patch_embed.0.weight", 12) == 0
    assert labram_layer_id("backbone.blocks.0.attn.qkv.weight", 12) == 1
    assert labram_layer_id("backbone.blocks.11.mlp.fc1.weight", 12) == 12
    assert labram_layer_id("backbone.norm.weight", 12) == 13
    assert labram_layer_id("head.weight", 12) == 13

    assert is_no_weight_decay_param("head.bias", torch.zeros(2))
    assert is_no_weight_decay_param("backbone.norm.weight", torch.zeros(200))
    assert is_no_weight_decay_param("backbone.pos_embed", torch.zeros(1, 65, 200))
    assert not is_no_weight_decay_param("backbone.blocks.3.mlp.fc1.weight", torch.zeros(400, 200))

    assert is_bn_buffer("bnorm.running_mean")
    assert is_bn_buffer("bnorm.running_var")
    assert is_bn_buffer("bnorm.num_batches_tracked")
    assert not is_bn_buffer("bnorm.weight")

    # Build a tiny named hierarchy mimicking LaBraM + LoRA + head.
    class TinyBackbone(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.patch_embed = nn.Linear(4, 4, bias=True)
            self.blocks = nn.ModuleList([nn.Linear(4, 4, bias=False) for _ in range(2)])
            self.lora_b = nn.Parameter(torch.zeros(4, 2))
            self.lora_a = nn.Parameter(torch.ones(2, 4))

    class TinyModel(nn.Module):
        def __init__(self) -> None:
            super().__init__()
            self.backbone = TinyBackbone()
            self.head = nn.Linear(4, 2, bias=True)

    model = TinyModel()
    groups = build_adamw_param_groups(
        model,
        base_lr=1e-3,
        head_lr=2e-3,
        weight_decay=0.05,
        layer_decay=0.5,
        lora_b_lr_multiplier=4.0,
        num_blocks=2,
    )
    param_to_group: dict[int, tuple[float, float]] = {}
    for grp in groups:
        for param in grp["params"]:
            param_to_group[id(param)] = (float(grp["lr"]), float(grp["weight_decay"]))

    assert param_to_group[id(model.head.weight)] == pytest.approx((2e-3, 0.05))
    assert param_to_group[id(model.head.bias)] == pytest.approx((2e-3, 0.0))
    # backbone.lora_b / lora_a sit at layer_id=0 (0.5^3 * 1e-3 = 1.25e-4), and lora_b gets 4x.
    assert param_to_group[id(model.backbone.lora_a)] == pytest.approx((1.25e-4, 0.05))
    assert param_to_group[id(model.backbone.lora_b)] == pytest.approx((5e-4, 0.05))
    # Without layer_decay, lora_b gets base_lr * lora_b_lr_multiplier = 4e-3.
    groups_no_llrd = build_adamw_param_groups(
        model, base_lr=1e-3, weight_decay=0.05, lora_b_lr_multiplier=4.0, num_blocks=2
    )
    no_llrd_map = {id(p): float(g["lr"]) for g in groups_no_llrd for p in g["params"]}
    assert no_llrd_map[id(model.backbone.lora_b)] == pytest.approx(4e-3)
    assert no_llrd_map[id(model.backbone.lora_a)] == pytest.approx(1e-3)
    # block 1 -> layer_id=2, exponent = (2+1)-2 = 1 -> 0.5^1 * 1e-3 = 5e-4
    assert param_to_group[id(model.backbone.blocks[1].weight)] == pytest.approx((5e-4, 0.05))
    # block 0 -> layer_id=1, exponent = 2 -> 2.5e-4
    assert param_to_group[id(model.backbone.blocks[0].weight)] == pytest.approx((2.5e-4, 0.05))
    # patch_embed -> layer_id=0, exponent = 3 -> 1.25e-4
    assert param_to_group[id(model.backbone.patch_embed.weight)] == pytest.approx((1.25e-4, 0.05))
    assert param_to_group[id(model.backbone.patch_embed.bias)] == pytest.approx((1.25e-4, 0.0))


def test_cosine_warmup_schedule_and_apply_lr_multiplier() -> None:
    total = 100
    assert cosine_warmup_lr_multiplier(0, total, warmup_fraction=0.1, min_lr_ratio=0.01) == (
        pytest.approx(0.1)
    )
    assert cosine_warmup_lr_multiplier(9, total, warmup_fraction=0.1, min_lr_ratio=0.01) == (
        pytest.approx(1.0)
    )
    assert cosine_warmup_lr_multiplier(10, total, warmup_fraction=0.1, min_lr_ratio=0.01) == (
        pytest.approx(1.0)
    )
    end = cosine_warmup_lr_multiplier(99, total, warmup_fraction=0.1, min_lr_ratio=0.01)
    assert 0.01 <= end < 0.02

    layer = nn.Linear(4, 2)
    opt = torch.optim.AdamW([{"params": list(layer.parameters()), "lr": 1e-3, "base_lr": 1e-3}])
    apply_lr_multiplier(opt, 0.25)
    assert opt.param_groups[0]["lr"] == pytest.approx(2.5e-4)
    apply_lr_multiplier(opt, 0.5)
    assert opt.param_groups[0]["lr"] == pytest.approx(5e-4)


def test_l2_sp_penalty_exact_value_and_gradient() -> None:
    layer = nn.Linear(3, 2, bias=False)
    with torch.no_grad():
        layer.weight.fill_(1.0)
    anchor = {n: p.detach().clone() for n, p in layer.named_parameters()}
    assert float(l2_sp_penalty(layer, anchor, l2_sp_lambda=0.1).detach()) == 0.0

    with torch.no_grad():
        layer.weight.fill_(2.0)  # diff = 1.0 on 6 entries -> sum sq = 6.0 -> 0.5 * 0.2 * 6 = 0.6
    pen = l2_sp_penalty(layer, anchor, l2_sp_lambda=0.2)
    assert float(pen.detach()) == pytest.approx(0.6)
    pen.backward()
    assert layer.weight.grad is not None
    assert torch.allclose(layer.weight.grad, torch.full_like(layer.weight, 0.2))

    with pytest.raises(ValueError, match="missing L2-SP anchor"):
        l2_sp_penalty(layer, {}, l2_sp_lambda=0.1)


def test_query_calibration_metrics_exact_ba_ece_kappa_and_collapse() -> None:
    # Balanced perfect calibration: 2 class-0 correct at 0.8, 2 class-1 correct at 0.8
    probs = np.array(
        [
            [0.8, 0.2],
            [0.8, 0.2],
            [0.2, 0.8],
            [0.2, 0.8],
        ],
        dtype=np.float32,
    )
    targets = np.array([0, 0, 1, 1], dtype=np.int64)
    metrics = compute_query_calibration_metrics(probs, targets)
    assert metrics["confusion_matrix"] == [[2, 0], [0, 2]]
    assert metrics["balanced_accuracy"] == [1, 1]
    assert metrics["balanced_accuracy_float"] == 1.0
    assert metrics["ece_10bin"] == pytest.approx(0.2)  # |1.0 - 0.8|
    assert metrics["cohen_kappa"] == pytest.approx(1.0)
    assert metrics["single_class_collapsed"] is False
    assert metrics["pred_class_0_count"] == 2
    assert metrics["pred_class_1_count"] == 2

    # Collapsed all-class-0 prediction: BA = 1/2, kappa = 0.0, collapsed = True.
    collapsed_probs = np.array([[0.9, 0.1]] * 4, dtype=np.float32)
    c_metrics = compute_query_calibration_metrics(collapsed_probs, targets)
    assert c_metrics["balanced_accuracy"] == [1, 2]
    assert math.isclose(c_metrics["cohen_kappa"], 0.0, abs_tol=1e-12)
    assert c_metrics["single_class_collapsed"] is True
    assert c_metrics["pred_class_0_count"] == 4
    assert c_metrics["pred_class_1_count"] == 0


class Phase2V2Stage2IntegrationTests(  # type: ignore[misc]
    __import__("unittest").TestCase
):
    """Real end-to-end CPU tests of Stage 2 v2 support & single-fit selectors."""

    setUpClass = classmethod(
        __import__("test_labram_manifest").LaBraMManifestTests.setUpClass.__func__
    )
    tearDownClass = classmethod(
        __import__("test_labram_manifest").LaBraMManifestTests.tearDownClass.__func__
    )

    def setUp(self) -> None:
        __import__("test_labram_manifest").LaBraMManifestTests.setUp(self)
        self.manifests = {n: a.profile_a_manifest_sha256 for n, a in self.assets.items()}

    tearDown = __import__("test_labram_manifest").LaBraMManifestTests.tearDown

    def test_labram_tuning_and_manifest_v2_support_head_only_and_l2sp(self) -> None:
        from adaptation.labram_manifest import LaBraMTuningManifestRunner, LaBraMTuningSettings
        from adaptation.labram_tuning import adapt_labram_tuning_support
        from evaluation.labram_parity import state_digest

        inputs = torch.randn(4, len(self.model.channel_names), 800)
        labels = torch.tensor([0, 1, 2, 3], dtype=torch.long)
        head_only = SupportPolicyV2(
            optimizer="adamw",
            steps=3,
            learning_rate=1e-3,
            label_smoothing=0.1,
            l2_sp_lambda=0.05,
            grad_clip_norm=1.0,
            support_scope="head_only",
            query_batch_size=4,
        )
        res = adapt_labram_tuning_support(
            self.model,
            inputs,
            labels,
            method="full",
            steps=1,
            learning_rate=0.001,
            v2_support=head_only,
        )
        self.assertEqual(len(res.losses), 3)
        self.assertEqual(res.mask.method, "linear")
        self.assertEqual(res.mask.trainable_names, ("head.weight", "head.bias"))
        before = self.model.state_dict()
        after = res.model.state_dict()
        for key, val in before.items():
            if key not in ("head.weight", "head.bias"):
                self.assertTrue(torch.equal(val, after[key]))
        self.assertNotEqual(state_digest(self.model), state_digest(res.model))

        # Verify manifest runner threading & strict v1 backward compatibility.
        runner = LaBraMTuningManifestRunner(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.model,
            self.assets,
            outer_target="subject_01",
        )
        ep = self.records["subject_01"]
        settings = LaBraMTuningSettings("full", 1, 0.001, query_batch_size=4)
        pred_v2 = runner.predict_target(
            ep, shots_per_class=1, settings=settings, v2_support=head_only
        )
        self.assertEqual(len(pred_v2.support_losses), 3)
        self.assertEqual(pred_v2.mask.trainable_names, ("head.weight", "head.bias"))
        pred_v1 = runner.predict_target(ep, shots_per_class=1, settings=settings)
        self.assertEqual(len(pred_v1.support_losses), 1)
        self.assertEqual(pred_v1.mask.method, "full")

    def test_lora_trained_v2_support_lora_plus_and_head_only(self) -> None:
        from adaptation.labram_lora_trained import (
            LoRAContinuationSettings,
            LoRASourceSettings,
            TrainedLoRAManifestRunner,
            initialize_source_lora,
        )
        from evaluation.labram_parity import state_digest

        src_settings = LoRASourceSettings(
            ("backbone.blocks.1.attn.qkv",),
            rank=2,
            alpha=4.0,
            seed=7,
            steps_per_subject=1,
            batch_size=2,
            learning_rate=0.001,
            train_head=True,
        )
        lora_model, _ = initialize_source_lora(self.model, src_settings)
        runner = TrainedLoRAManifestRunner(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            lora_model,
            self.assets,
            source_settings=src_settings,
            source_state_sha256=state_digest(lora_model),
            outer_target="subject_01",
        )
        ep = self.records["subject_01"]
        cont = LoRAContinuationSettings(
            steps=1, learning_rate=0.001, train_head=True, query_batch_size=4
        )
        v2_all = SupportPolicyV2(
            optimizer="adamw",
            steps=3,
            learning_rate=5e-4,
            label_smoothing=0.1,
            l2_sp_lambda=0.05,
            lora_b_lr_multiplier=4.0,
            support_scope="all",
            query_batch_size=4,
        )
        pred_all = runner.predict_target(ep, shots_per_class=1, settings=cont, v2_support=v2_all)
        self.assertEqual(len(pred_all.support_losses), 3)
        self.assertTrue(any("lora_b" in n for n in pred_all.mask.trainable_names))

        v2_head = SupportPolicyV2(
            optimizer="adamw",
            steps=2,
            learning_rate=5e-4,
            label_smoothing=0.1,
            l2_sp_lambda=0.05,
            support_scope="head_only",
            query_batch_size=4,
        )
        pred_head = runner.predict_target(ep, shots_per_class=1, settings=cont, v2_support=v2_head)
        self.assertEqual(len(pred_head.support_losses), 2)
        self.assertEqual(pred_head.mask.trainable_names, ("head.weight", "head.bias"))

    def test_anchor_manifest_v2_support_adamw_l2sp_and_head_only(self) -> None:
        from braindecode.models import EEGNet  # type: ignore[import-untyped]

        from adaptation.anchor_manifest import BCIAnchorManifestRunner, EEGNetAnchorSettings

        eegnet = EEGNet(
            n_chans=22, n_outputs=4, n_times=512, sfreq=128, final_layer_with_constraint=True
        ).eval()
        runner = BCIAnchorManifestRunner(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.manifests,
            outer_target="subject_01",
            eegnet_source=eegnet,
        )
        ep = self.records["subject_01"]
        settings = EEGNetAnchorSettings(1, 0.001, 1e6, 4)
        v2_head = SupportPolicyV2(
            optimizer="adamw",
            steps=3,
            learning_rate=1e-3,
            label_smoothing=0.1,
            l2_sp_lambda=0.05,
            support_scope="head_only",
            query_batch_size=4,
        )
        pred = runner.predict_target(ep, shots_per_class=1, settings=settings, v2_support=v2_head)
        self.assertEqual(pred.fit["v2_support_policy"]["optimizer"], "adamw")
        self.assertEqual(pred.fit["v2_support_policy"]["support_scope"], "head_only")
        self.assertEqual(len(pred.fit["support_losses"]), 3)
        self.assertTrue(
            all(name.startswith("final_layer.") for name in pred.fit["trainable_names"])
        )

    def test_eegnet_selector_fixed_preregistered_v2_bn_train_and_no_target_read(self) -> None:
        from adaptation.anchor_manifest import EEGNetAnchorSettings
        from adaptation.source_selection import (
            BCIEEGNetSourceSelector,
            EEGNetCandidate,
            EEGNetSourceSettings,
        )
        from evaluation.labram_parity import state_digest

        # Corrupt outer target artifact to prove it is never read during v2 source fit.
        (self.root / "data/processed/bci_iv_2a/profile_a/subject_01.npz").write_bytes(
            b"outer target must never be read"
        )
        candidate = EEGNetCandidate(
            "v2_eegnet",
            EEGNetSourceSettings(1, 8, 1e-3, 1e6),
            EEGNetAnchorSettings(1, 1e-3, 1e6, 8),
        )
        v2_src = SourceTrainingPolicyV2(
            epochs=2,
            batch_size=8,
            learning_rate=1e-3,
            weight_decay=0.01,
            label_smoothing=0.1,
            grad_clip_norm=1.0,
            bn_mode="train",
        )
        selector = BCIEEGNetSourceSelector(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.manifests,
            outer_target="subject_01",
            candidates=(candidate,),
            seed=23,
            shots_per_class=1,
            maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=v2_src,
        )
        with self.assertRaisesRegex(ValueError, "run_fold is unavailable"):
            selector.run_fold(candidate_name="v2_eegnet", validation_subject="subject_02")

        res1 = selector.run_selection()
        res2 = selector.run_selection()
        payload = res1.evidence.record["payload"]
        self.assertTrue(payload["complete"])
        self.assertEqual(payload["folds"], [])
        self.assertEqual(payload["scores"], [])
        self.assertEqual(payload["selected_candidate"], "v2_eegnet")
        self.assertEqual(payload["contract"]["selection_policy"], "fixed_preregistered_v2")
        fit = payload["final_source_fit"]
        self.assertEqual(fit["selection_policy"], "fixed_preregistered_v2")
        self.assertEqual(fit["optimizer"]["name"], "AdamW")
        self.assertEqual(len(fit["epoch_summaries"]), 2)
        self.assertTrue(fit["total_steps"] > 0)
        self.assertEqual(fit["steps"], [])
        self.assertTrue(all(c > 0 for c in fit["batchnorm_num_batches_tracked"]))
        self.assertFalse(any(m.training for m in res1.source.modules()))
        self.assertEqual(state_digest(res1.source), fit["fitted_state_sha256"])
        self.assertEqual(state_digest(res1.source), state_digest(res2.source))

    def test_labram_selector_fixed_preregistered_v2_cached_linear_lora_and_full_llrd(self) -> None:
        from adaptation.labram_lora_trained import (
            LoRAContinuationSettings,
            LoRASourceCandidate,
            LoRASourceSettings,
        )
        from adaptation.labram_manifest import LaBraMTuningSettings
        from adaptation.labram_source import (
            BCILaBraMSourceSelector,
            LaBraMSourceCandidate,
            LaBraMSourceSettings,
        )
        from evaluation.labram_parity import state_digest

        # Corrupt outer target profile_b to prove zero outer target reads.
        (self.root / "data/processed/bci_iv_2a/profile_b/subject_01.npz").write_bytes(
            b"outer target must never be read"
        )
        tpl_sha = state_digest(self.model)

        # 1) Cached frozen cls_token labram_linear.
        lin_cand = LaBraMSourceCandidate(
            "v2_linear",
            LaBraMSourceSettings("linear", 1, 8, 1e-3),
            LaBraMTuningSettings("linear", 1, 1e-3, query_batch_size=8),
        )
        lin_pol = SourceTrainingPolicyV2(
            epochs=2,
            batch_size=8,
            learning_rate=1e-3,
            weight_decay=0.05,
            label_smoothing=0.1,
            cached_frozen_features=True,
            extraction_batch_size=8,
        )
        lin_sel = BCILaBraMSourceSelector(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.model,
            self.assets,
            outer_target="subject_01",
            template_state_sha256=tpl_sha,
            candidates=(lin_cand,),
            seed=23,
            shots_per_class=1,
            maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=lin_pol,
        )
        with self.assertRaisesRegex(ValueError, "run_fold is unavailable"):
            lin_sel.run_fold(candidate_name="v2_linear", validation_subject="subject_02")
        lin_res1 = lin_sel.run_selection()
        lin_res2 = lin_sel.run_selection()
        lin_payload = lin_res1.evidence.record["payload"]
        self.assertEqual(lin_payload["contract"]["outer_target"], "subject_01")
        self.assertEqual(lin_payload["contract"]["selection_policy"], "fixed_preregistered_v2")
        self.assertEqual(lin_payload["folds"], [])
        self.assertEqual(lin_payload["scores"], [])
        self.assertTrue(lin_payload["final_source_fit"]["cached_frozen_features"])
        self.assertEqual(len(lin_payload["final_source_fit"]["epoch_summaries"]), 2)
        self.assertEqual(state_digest(lin_res1.source), state_digest(lin_res2.source))

        # 2) LoRA+ v2 fit.
        lora_cand = LoRASourceCandidate(
            "v2_lora",
            LoRASourceSettings(
                ("backbone.blocks.1.attn.qkv",),
                rank=2,
                alpha=4.0,
                seed=7,
                steps_per_subject=1,
                batch_size=8,
                learning_rate=3e-4,
                train_head=True,
            ),
            LoRAContinuationSettings(
                steps=1, learning_rate=3e-4, train_head=True, query_batch_size=8
            ),
        )
        lora_pol = SourceTrainingPolicyV2(
            epochs=1,
            batch_size=16,
            learning_rate=3e-4,
            head_learning_rate=1e-3,
            weight_decay=0.05,
            lora_b_lr_multiplier=4.0,
            label_smoothing=0.1,
            drop_prob=0.0,
            attn_drop_prob=0.0,
            drop_path_prob=0.0,
        )
        lora_sel = BCILaBraMSourceSelector(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.model,
            self.assets,
            outer_target="subject_01",
            template_state_sha256=tpl_sha,
            candidates=(lora_cand,),
            seed=23,
            shots_per_class=1,
            maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=lora_pol,
        )
        lora_res = lora_sel.run_selection()
        lora_fit = lora_res.evidence.record["payload"]["final_source_fit"]
        self.assertEqual(lora_fit["optimizer"]["lora_b_lr_multiplier"], 4.0)
        self.assertEqual(state_digest(lora_res.source), lora_fit["fitted_state_sha256"])

        # 3) Full LLRD v2 fit.
        full_cand = LaBraMSourceCandidate(
            "v2_full",
            LaBraMSourceSettings("full", 1, 16, 1e-4),
            LaBraMTuningSettings("full", 1, 1e-4, query_batch_size=8),
        )
        full_pol = SourceTrainingPolicyV2(
            epochs=1,
            batch_size=16,
            learning_rate=1e-4,
            head_learning_rate=5e-4,
            weight_decay=0.05,
            layer_decay=0.75,
            label_smoothing=0.1,
            drop_prob=0.0,
            attn_drop_prob=0.0,
            drop_path_prob=0.0,
        )
        full_sel = BCILaBraMSourceSelector(
            self.root,
            self.config,
            self.catalogs,
            self.selection_record,
            self.model,
            self.assets,
            outer_target="subject_01",
            template_state_sha256=tpl_sha,
            candidates=(full_cand,),
            seed=23,
            shots_per_class=1,
            maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=full_pol,
        )
        full_res = full_sel.run_selection()
        full_fit = full_res.evidence.record["payload"]["final_source_fit"]
        self.assertEqual(full_fit["optimizer"]["layer_decay"], 0.75)
        self.assertEqual(state_digest(full_res.source), full_fit["fitted_state_sha256"])

    def test_f1_f2_f3_f4_f5_f6_f7_f8_review_regressions(self) -> None:
        from braindecode.models import Labram  # type: ignore[import-untyped]

        from adaptation.anchor_manifest import EEGNetAnchorSettings
        from adaptation.labram_lora_trained import (
            LoRAContinuationSettings,
            LoRASourceCandidate,
            LoRASourceSettings,
            TrainedLoRAManifestRunner,
            continue_trained_lora_support,
            initialize_source_lora,
        )
        from adaptation.labram_manifest import LaBraMTuningManifestRunner, LaBraMTuningSettings
        from adaptation.labram_source import (
            BCILaBraMSourceSelector,
            LaBraMSourceCandidate,
            LaBraMSourceSettings,
        )
        from adaptation.labram_tuning import adapt_labram_tuning_support
        from adaptation.source_selection import (
            BCIEEGNetSourceSelector,
            EEGNetCandidate,
            EEGNetSourceSettings,
        )
        from adaptation.v2_training import (
            deterministic_cuda_context,
            extract_frozen_labram_cls_tokens,
            set_labram_dropout_rates,
        )
        from encoder.labram import LaBraMClassifier
        from evaluation.labram_parity import state_digest

        # F3: Real LaBraMClassifier zero-WD on cls_token, position_embedding, temporal_embedding,
        # norm weights, gamma_1/gamma_2, and all biases.
        real_clf = LaBraMClassifier(
            Labram(n_times=800, n_chans=22, n_outputs=0, num_layers=2),
            classes=4,
            channel_names=self.model.channel_names,
        )
        groups = build_adamw_param_groups(
            real_clf, base_lr=1e-4, head_lr=5e-4, weight_decay=0.05, layer_decay=0.75, num_blocks=2
        )
        wd_by_id = {
            id(p): float(g["weight_decay"]) for g in groups for p in g["params"]
        }
        named = dict(real_clf.named_parameters())
        for zero_wd_name in (
            "backbone.cls_token",
            "backbone.position_embedding",
            "backbone.temporal_embedding",
            "backbone.norm.weight",
            "backbone.norm.bias",
            "backbone.blocks.0.gamma_1",
            "backbone.blocks.0.gamma_2",
            "head.bias",
        ):
            self.assertIn(zero_wd_name, named)
            self.assertEqual(wd_by_id[id(named[zero_wd_name])], 0.0, zero_wd_name)
        self.assertEqual(wd_by_id[id(named["head.weight"])], 0.05)

        # F2: set_labram_dropout_rates replaces nn.Identity() with DropPath on default Labram.
        self.assertEqual(type(real_clf.backbone.blocks[1].drop_path).__name__, "Identity")
        drop_cnt, dp_cnt = set_labram_dropout_rates(
            real_clf, drop_prob=0.1, attn_drop_prob=0.15, drop_path_prob=0.2
        )
        self.assertGreater(drop_cnt, 0)
        self.assertEqual(dp_cnt, 1)  # num_layers=2 -> linspace(0.0, 0.2, 2) => block 1 active
        self.assertEqual(type(real_clf.backbone.blocks[1].drop_path).__name__, "DropPath")
        self.assertAlmostEqual(real_clf.backbone.blocks[1].drop_path.drop_prob, 0.2, places=6)
        _, dp_cnt_zero = set_labram_dropout_rates(
            real_clf, drop_prob=0.0, attn_drop_prob=0.0, drop_path_prob=0.0
        )
        self.assertEqual(dp_cnt_zero, 0)
        self.assertEqual(type(real_clf.backbone.blocks[1].drop_path).__name__, "Identity")

        # F1 + F8: deterministic_cuda_context restores global flags & RNG, and ambient CPU RNG
        # cannot alter EEGNet bn_mode='train' (with dropout=0.25 & trailing remainder==1) or
        # LaBraM with positive drop_prob/drop_path_prob.
        prev_det = torch.are_deterministic_algorithms_enabled()
        prev_rng = torch.random.get_rng_state()
        with deterministic_cuda_context(77, cuda=False):
            _ = torch.rand(10)
            self.assertTrue(torch.are_deterministic_algorithms_enabled())
        self.assertEqual(torch.are_deterministic_algorithms_enabled(), prev_det)
        self.assertTrue(torch.equal(torch.random.get_rng_state(), prev_rng))

        # 8 source subjects * 84 trials = 672; batch_size=61 => 11 full batches + rem=1 dropped.
        eeg_cand = EEGNetCandidate(
            "v2_eeg_rem1",
            EEGNetSourceSettings(1, 61, 1e-3, 1e6),
            EEGNetAnchorSettings(1, 1e-3, 1e6, 8),
        )
        eeg_pol = SourceTrainingPolicyV2(
            epochs=1, batch_size=61, learning_rate=1e-3, drop_prob=0.25, bn_mode="train"
        )
        eeg_sel = BCIEEGNetSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, self.manifests,
            outer_target="subject_01", candidates=(eeg_cand,), seed=23, shots_per_class=1,
            maximum_gradient_steps=256, selection_policy="fixed_preregistered_v2",
            v2_source=eeg_pol,
        )
        r1 = eeg_sel.run_selection()
        _ = torch.rand(100)  # Perturb ambient CPU RNG between runs.
        r2 = eeg_sel.run_selection()
        self.assertEqual(state_digest(r1.source), state_digest(r2.source))
        eeg_fit = r1.evidence.record["payload"]["final_source_fit"]
        self.assertEqual(eeg_fit["total_steps"], 11)
        self.assertEqual(eeg_fit["epoch_summaries"][0]["trials_seen"], 671)
        self.assertEqual(eeg_fit["actual_dropout_probs"], {"drop_1": 0.25, "drop_2": 0.25})

        # LaBraM positive dropout & DropPath determinism across perturbed ambient CPU RNG.
        tpl_sha = state_digest(real_clf)
        dp_cand = LaBraMSourceCandidate(
            "v2_full_drop",
            LaBraMSourceSettings("full", 1, 16, 1e-4),
            LaBraMTuningSettings("full", 1, 1e-4, query_batch_size=8),
        )
        dp_pol = SourceTrainingPolicyV2(
            epochs=1, batch_size=64, learning_rate=1e-4, drop_prob=0.1,
            attn_drop_prob=0.1, drop_path_prob=0.1,
        )
        dp_sel = BCILaBraMSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
            outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(dp_cand,),
            seed=23, shots_per_class=1, maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2", v2_source=dp_pol,
        )
        ld1 = dp_sel.run_selection()
        _ = torch.rand(100)
        ld2 = dp_sel.run_selection()
        self.assertEqual(state_digest(ld1.source), state_digest(ld2.source))

        # F8: Cached vs non-cached labram_linear numerical equivalence.
        lin_cand = LaBraMSourceCandidate(
            "v2_lin_eq",
            LaBraMSourceSettings("linear", 1, 32, 1e-3),
            LaBraMTuningSettings("linear", 1, 1e-3, query_batch_size=8),
        )
        cached_sel = BCILaBraMSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
            outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lin_cand,),
            seed=23, shots_per_class=1, maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=SourceTrainingPolicyV2(
                epochs=1, batch_size=32, learning_rate=1e-3, cached_frozen_features=True,
                extraction_batch_size=32,
            ),
        )
        uncached_sel = BCILaBraMSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
            outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lin_cand,),
            seed=23, shots_per_class=1, maximum_gradient_steps=256,
            selection_policy="fixed_preregistered_v2",
            v2_source=SourceTrainingPolicyV2(
                epochs=1, batch_size=32, learning_rate=1e-3, cached_frozen_features=False,
            ),
        )
        c_res = cached_sel.run_selection()
        u_res = uncached_sel.run_selection()
        self.assertTrue(
            torch.allclose(c_res.source.head.weight, u_res.source.head.weight, atol=1e-5)
        )
        self.assertTrue(torch.allclose(c_res.source.head.bias, u_res.source.head.bias, atol=1e-5))

        # F4: Legacy v1 invalid (method='linear', partial_depth=2) still fails closed.
        x_sup = torch.randn(4, len(self.model.channel_names), 800)
        y_sup = torch.tensor([0, 1, 2, 3], dtype=torch.long)
        with self.assertRaisesRegex(ValueError, "partial_depth"):
            adapt_labram_tuning_support(
                self.model, x_sup, y_sup, method="linear", partial_depth=2,
                steps=1, learning_rate=1e-3, v2_support=None,
            )

        # F5: compute_query_calibration_metrics rejects raw logits, bad bins, float/bool targets.
        with self.assertRaises(ValueError):
            compute_query_calibration_metrics(
                np.array([[2.5, -1.2], [-0.5, 3.0]], dtype=np.float32),
                np.array([0, 1], dtype=np.int64),
            )
        with self.assertRaises(ValueError):
            compute_query_calibration_metrics(
                np.array([[0.8, 0.2], [0.2, 0.8]], dtype=np.float32),
                np.array([0, 1], dtype=np.int64),
                bins=0,
            )
        with self.assertRaises(ValueError):
            compute_query_calibration_metrics(
                np.array([[0.8, 0.2], [0.2, 0.8]], dtype=np.float32),
                np.array([0, 1], dtype=np.int64),
                bins=True,
            )
        with self.assertRaises(ValueError):
            compute_query_calibration_metrics(
                np.array([[0.8, 0.2], [0.2, 0.8]], dtype=np.float32),
                np.array([0.4, 1.0], dtype=np.float32),  # type: ignore[arg-type]
            )

        # F6 + F7: Reject incompatible knobs, empty feature tensor, bad template, bad v2_support.
        with self.assertRaisesRegex(ValueError, "LaBraM-only"):
            BCIEEGNetSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, self.manifests,
                outer_target="subject_01", candidates=(eeg_cand,), seed=23, shots_per_class=1,
                maximum_gradient_steps=256, selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8, attn_drop_prob=0.1),
            )
        lora_cand = LoRASourceCandidate(
            "v2_lora_bad",
            LoRASourceSettings(
                ("backbone.blocks.1.attn.qkv",), rank=2, alpha=4.0, seed=7,
                steps_per_subject=1, batch_size=8, learning_rate=3e-4, train_head=True,
            ),
            LoRAContinuationSettings(
                steps=1, learning_rate=3e-4, train_head=True, query_batch_size=8
            ),
        )
        with self.assertRaisesRegex(ValueError, "layer_decay"):
            BCILaBraMSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
                outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lora_cand,),
                seed=23, shots_per_class=1, maximum_gradient_steps=256,
                selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8, layer_decay=0.75),
            )
        with self.assertRaisesRegex(ValueError, "lora_b_lr_multiplier"):
            BCILaBraMSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
                outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lin_cand,),
                seed=23, shots_per_class=1, maximum_gradient_steps=256,
                selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8, lora_b_lr_multiplier=4.0),
            )
        with self.assertRaisesRegex(ValueError, "LaBraMClassifier"):
            BCILaBraMSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record,
                nn.Linear(2, 2),  # type: ignore[arg-type]
                self.assets, outer_target="subject_01", template_state_sha256=tpl_sha,
                candidates=(lin_cand,), seed=23, shots_per_class=1, maximum_gradient_steps=256,
                selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(
                    epochs=1, batch_size=8, cached_frozen_features=True
                ),
            )
        with self.assertRaises(ValueError):
            extract_frozen_labram_cls_tokens(
                real_clf, torch.empty(0, 22, 800), batch_size=4, device="cpu"
            )
        # SGD with LoRA+ multiplier runs cleanly and head_only + multiplier != 1.0 fails closed.
        lora_m, _ = initialize_source_lora(real_clf, lora_cand.source)
        sgd_res = continue_trained_lora_support(
            lora_m, x_sup, y_sup, source_settings=lora_cand.source, settings=lora_cand.support,
            v2_support=SupportPolicyV2(
                optimizer="sgd", steps=2, learning_rate=1e-3, lora_b_lr_multiplier=4.0
            ),
        )
        self.assertEqual(len(sgd_res.losses), 2)
        with self.assertRaisesRegex(ValueError, "head_only"):
            continue_trained_lora_support(
                lora_m, x_sup, y_sup, source_settings=lora_cand.source, settings=lora_cand.support,
                v2_support=SupportPolicyV2(
                    support_scope="head_only", lora_b_lr_multiplier=4.0
                ),
            )
        # Runner rejects invalid v2_support type before disk I/O.
        t_runner = LaBraMTuningManifestRunner(
            self.root, self.config, self.catalogs, self.selection_record, self.model,
            self.assets, outer_target="subject_01",
        )
        with self.assertRaisesRegex(ValueError, "SupportPolicyV2"):
            t_runner.predict_target(
                {}, shots_per_class=1,
                settings=LaBraMTuningSettings("linear", 1, 1e-3, query_batch_size=4),
                v2_support="bad",  # type: ignore[arg-type]
            )
        l_runner = TrainedLoRAManifestRunner(
            self.root, self.config, self.catalogs, self.selection_record, lora_m, self.assets,
            source_settings=lora_cand.source, source_state_sha256=state_digest(lora_m),
            outer_target="subject_01",
        )
        with self.assertRaisesRegex(ValueError, "SupportPolicyV2"):
            l_runner.predict_target(
                {}, shots_per_class=1, settings=lora_cand.support,
                v2_support="bad",  # type: ignore[arg-type]
            )

        # F8: Legacy v1 selector contract omits v2 keys & outer_target on v1 LaBraM.
        v1_eeg_sel = BCIEEGNetSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, self.manifests,
            outer_target="subject_01",
            candidates=(
                EEGNetCandidate(
                    "v1", EEGNetSourceSettings(1, 4, 1e-3, 1e6),
                    EEGNetAnchorSettings(1, 1e-3, 1e6, 4),
                ),
            ),
            seed=23, shots_per_class=1, maximum_gradient_steps=256,
        )
        self.assertNotIn("selection_policy", v1_eeg_sel.contract)
        self.assertNotIn("v2_source_policy", v1_eeg_sel.contract)
        v1_lab_sel = BCILaBraMSourceSelector(
            self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
            outer_target="subject_01", template_state_sha256=tpl_sha,
            candidates=(
                LaBraMSourceCandidate(
                    "v1", LaBraMSourceSettings("linear", 1, 2, 1e-3),
                    LaBraMTuningSettings("linear", 1, 1e-3, query_batch_size=4),
                ),
            ),
            seed=23, shots_per_class=1, maximum_gradient_steps=256,
        )
        self.assertNotIn("selection_policy", v1_lab_sel.contract)
        self.assertNotIn("outer_target", v1_lab_sel.contract)

        # V2-F1..V2-F5 regressions:
        # V2-F1: EEGNet bn_mode='eval' with drop_prob > 0.0 fails closed.
        with self.assertRaisesRegex(ValueError, "bn_mode='eval' disables dropout"):
            BCIEEGNetSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, self.manifests,
                outer_target="subject_01", candidates=(eeg_cand,), seed=23, shots_per_class=1,
                maximum_gradient_steps=256, selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(
                    epochs=1, batch_size=8, bn_mode="eval", drop_prob=0.25
                ),
            )
        # V2-F2: head_only direct call still validates method & partial_depth upfront.
        head_only_pol = SupportPolicyV2(support_scope="head_only", steps=1, learning_rate=1e-3)
        with self.assertRaisesRegex(ValueError, "unknown tuning method"):
            adapt_labram_tuning_support(
                self.model, x_sup, y_sup, method="bogus",  # type: ignore[arg-type]
                steps=1, learning_rate=1e-3, v2_support=head_only_pol,
            )
        with self.assertRaisesRegex(ValueError, "partial_depth"):
            adapt_labram_tuning_support(
                self.model, x_sup, y_sup, method="partial", partial_depth=None,
                steps=1, learning_rate=1e-3, v2_support=head_only_pol,
            )
        with self.assertRaisesRegex(ValueError, "partial_depth"):
            adapt_labram_tuning_support(
                self.model, x_sup, y_sup, method="partial", partial_depth=999,
                steps=1, learning_rate=1e-3, v2_support=head_only_pol,
            )
        # V2-F3: selectors reject incompatible v2_support.lora_b_lr_multiplier before fitting.
        with self.assertRaisesRegex(ValueError, "lora_b_lr_multiplier"):
            BCIEEGNetSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, self.manifests,
                outer_target="subject_01", candidates=(eeg_cand,), seed=23, shots_per_class=1,
                maximum_gradient_steps=256, selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8, bn_mode="train"),
                v2_support=SupportPolicyV2(lora_b_lr_multiplier=4.0),
            )
        with self.assertRaisesRegex(ValueError, "lora_b_lr_multiplier"):
            BCILaBraMSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
                outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lin_cand,),
                seed=23, shots_per_class=1, maximum_gradient_steps=256,
                selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8),
                v2_support=SupportPolicyV2(lora_b_lr_multiplier=4.0),
            )
        with self.assertRaisesRegex(ValueError, "lora_b_lr_multiplier"):
            BCILaBraMSourceSelector(
                self.root, self.config, self.catalogs, self.selection_record, real_clf, self.assets,
                outer_target="subject_01", template_state_sha256=tpl_sha, candidates=(lora_cand,),
                seed=23, shots_per_class=1, maximum_gradient_steps=256,
                selection_policy="fixed_preregistered_v2",
                v2_source=SourceTrainingPolicyV2(epochs=1, batch_size=8),
                v2_support=SupportPolicyV2(support_scope="head_only", lora_b_lr_multiplier=4.0),
            )
        # V2-F4: complex probabilities fail closed.
        with self.assertRaises(ValueError):
            compute_query_calibration_metrics(
                np.array([[0.8 + 0.5j, 0.2 - 0.5j], [0.2, 0.8]]),  # type: ignore[arg-type]
                np.array([0, 1], dtype=np.int64),
            )
        # V2-F5: EEGNet bn_mode='train' tracked delta == global_step (initial 1 + 11 == 12).
        self.assertTrue(all(c == 12 for c in eeg_fit["batchnorm_num_batches_tracked"]))
