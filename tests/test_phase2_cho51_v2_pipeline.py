"""Unit & integration tests for Stage 3A/3B Phase II v2 Cho51 pipeline wiring."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any
from unittest.mock import patch

import numpy as np
import pytest
import torch

from adaptation.v2_training import (
    SourceTrainingPolicyV2,
    SupportPolicyV2,
    cosine_warmup_lr_multiplier,
)
from core.config import canonical_config_json, config_digest, config_snapshot
from core.provenance import SourceProvenance, capture_source
from evaluation.phase2_cell_aggregation_bridge import PinnedCaseCell
from evaluation.phase2_cho_case_inputs import (
    CHO51_TARGET_SUBJECTS,
    CHO_SUBJECTS,
    SELECTED_METHODS,
    ChoCaseInputPins,
    ChoFirstTrancheRoute,
    prepare_cho51_route,
)
from evaluation.phase2_cho_method_template import derive_cho_method_template
from evaluation.phase2_cho_selected_manifest_bridge import verify_cho_selected_manifest_files
from evaluation.phase2_cho_selection_file_bridge import verify_cho_recorded_selection_files
from evaluation.phase2_pilot import CaseOutcome, _calibration_metrics
from evaluation.phase2_profile_binding import CHO_CLASSES, ChoProfileAssets60Hz
from evaluation.phase2_protocol import TrialCatalog, nested_episode, source_selection
from evaluation.phase2_records import CellIdentity, envelope
from evaluation.phase2_runner import CasePlan, CaseRecorder, method_configuration
from evaluation.phase2_selected_source_store import SelectedSourceStore
from evaluation.phase2_selection_evidence_binding import verify_cho_selection_evidence
from evaluation.phase2_subject_aggregation import ExpectedCell
from scripts.audit_phase2_protocol import file_digest, validate_protocol


def _digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def _write_json(path: Path, record: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((canonical_config_json(record) + "\n").encode("utf-8"))


def _base_protocol_config(
    *, frozen: bool = False, inner: str = "fixed_preregistered_v2"
) -> dict[str, Any]:
    return {
        "protocol": {
            "schema_version": 1,
            "phase": 2,
            "scientific_mode": "exploratory",
            "support_policy": "nested_fixed_earliest",
            "query_policy": "all_retained_after_maximum_support",
            "inner_validation": inner,
            "support_draw_seed": "not_applicable_fixed_order",
            "experiment_frozen": frozen,
            "shots_per_class": [1, 5, 10, 20],
            "maximum_support_per_class": 20,
            "model_seeds": [11, 23, 37, 53, 71],
        },
        "preparation": {
            "threshold_config": "configs/benchmark.toml",
            "profile_identity": "profile_a_v1",
            "output_root": "runs/phase2/audit",
        },
        "datasets": {
            "cho2017": {
                "artifact_directory": "data/processed/cho2017/profile_a",
                "classes": list(CHO_CLASSES),
                "expected_subjects": 52,
            }
        },
    }


def test_audit_phase2_protocol_allow_frozen_and_fixed_preregistered_v2() -> None:
    unfrozen_v2 = _base_protocol_config(frozen=False, inner="fixed_preregistered_v2")
    assert validate_protocol(unfrozen_v2) == (1, 5, 10, 20)

    frozen_v2 = _base_protocol_config(frozen=True, inner="fixed_preregistered_v2")
    with pytest.raises(ValueError, match="unfrozen exploratory"):
        validate_protocol(frozen_v2)
    assert validate_protocol(frozen_v2, allow_frozen=True) == (1, 5, 10, 20)

    with pytest.raises(ValueError, match="boolean"):
        validate_protocol(frozen_v2, allow_frozen="yes")  # type: ignore[arg-type]

    bad_inner = _base_protocol_config(frozen=False, inner="unknown_inner")
    with pytest.raises(ValueError):
        validate_protocol(bad_inner)


def test_method_configuration_and_template_v2_vs_v1_strictness() -> None:
    variant_sha = _digest("variant-60hz")
    assets = {
        s: ChoProfileAssets60Hz(_digest(f"b-a-{s}"), _digest(f"b-m-{s}"), variant_sha)
        for s in CHO_SUBJECTS
    }
    v2_src = asdict(
        SourceTrainingPolicyV2(
            epochs=5, batch_size=32, learning_rate=3e-4, head_learning_rate=1e-3,
            lora_b_lr_multiplier=4.0, label_smoothing=0.1,
        )
    )
    v2_sup = asdict(
        SupportPolicyV2(
            optimizer="adamw", steps=10, learning_rate=3e-4, label_smoothing=0.1,
            l2_sp_lambda=0.05, lora_b_lr_multiplier=4.0,
        )
    )
    plan = CasePlan("cho2017", "subject_02", "labram_lora", 5, 11, 1)
    contract = {
        "selection_policy": "fixed_preregistered_v2",
        "v2_source_policy": v2_src,
        "v2_support_policy": v2_sup,
        "candidates": [
            {
                "name": "lora_qkv12_e5",
                "source": {
                    "target_modules": ["backbone.blocks.0.attn.qkv"],
                    "rank": 8, "alpha": 16.0, "seed": 11, "train_head": True,
                    "steps_per_subject": 1, "batch_size": 32, "learning_rate": 3e-4,
                },
                "support": {
                    "train_head": True, "steps": 10, "learning_rate": 3e-4, "query_batch_size": 32,
                },
            }
        ],
    }
    tpl = derive_cho_method_template(plan, contract, assets)
    assert tpl["selection_policy"] == "fixed_preregistered_v2"
    assert tpl["candidates"][0]["source"]["seed"] == "$case_model_seed"
    digest = method_configuration(tpl)
    assert len(digest) == 64

    # Reject 2 candidates under v2.
    bad_two = dict(tpl)
    bad_two["candidates"] = [tpl["candidates"][0], {**tpl["candidates"][0], "name": "dup2"}]
    with pytest.raises(ValueError, match="one preregistered candidate"):
        method_configuration(bad_two)

    # Reject invalid v2_source_policy under v2.
    bad_pol = dict(tpl)
    bad_pol["v2_source_policy"] = {**v2_src, "batch_size": 999}
    with pytest.raises(ValueError):
        method_configuration(bad_pol)


def test_case_recorder_validates_additive_calibration_and_collapse_metrics(
    tmp_path: Path,
) -> None:
    recorder = CaseRecorder(tmp_path)
    base_metrics: dict[str, Any] = {
        "role": "outer_target",
        "selection_evidence_sha256": _digest("sel"),
        "confusion_matrix": [[3, 1], [1, 3]],
        "balanced_accuracy": [3, 4],
        "query_count": 8,
    }
    # Legacy v1 cell without calibration keys still passes.
    assert recorder._validated_metrics(base_metrics)["query_count"] == 8

    # Valid v2 cell with consistent calibration + collapse diagnostics passes.
    v2_metrics = {
        **base_metrics,
        "ece_10bin": 0.12,
        "cohen_kappa": 0.5,
        "pred_class_counts": [4, 4],
        "single_class_collapsed": False,
        "pred_class_0_count": 4,
        "pred_class_1_count": 4,
    }
    validated = recorder._validated_metrics(v2_metrics)
    assert validated["ece_10bin"] == 0.12
    assert validated["single_class_collapsed"] is False

    # Inconsistent pred_class_counts fails closed.
    with pytest.raises(ValueError, match="pred_class_counts"):
        recorder._validated_metrics({**v2_metrics, "pred_class_counts": [5, 3]})
    # Inconsistent single_class_collapsed fails closed.
    with pytest.raises(ValueError, match="single_class_collapsed"):
        recorder._validated_metrics({**v2_metrics, "single_class_collapsed": True})
    # Out-of-range ECE or bool-as-float fails closed.
    with pytest.raises(ValueError, match="ece_10bin"):
        recorder._validated_metrics({**v2_metrics, "ece_10bin": 1.2})
    with pytest.raises(ValueError, match="ece_10bin"):
        recorder._validated_metrics({**v2_metrics, "ece_10bin": True})
    # Out-of-range kappa fails closed.
    with pytest.raises(ValueError, match="cohen_kappa"):
        recorder._validated_metrics({**v2_metrics, "cohen_kappa": -1.5})
    # Binary count mismatch fails closed.
    with pytest.raises(ValueError, match="binary predicted class counts"):
        recorder._validated_metrics({**v2_metrics, "pred_class_0_count": 3})


def test_calibration_metrics_in_pilot_no_double_softmax_for_anchor() -> None:
    targets = torch.tensor([0, 0, 1, 1], dtype=torch.long)
    probs = torch.tensor([[0.8, 0.2], [0.8, 0.2], [0.2, 0.8], [0.2, 0.8]], dtype=torch.float32)
    anchor_outcome = CaseOutcome(
        logits=probs,
        targets=targets,
        support_trial_ids=("s0", "s1"),
        query_trial_ids=("q0", "q1", "q2", "q3"),
        episode_sha256=_digest("ep"),
        checkpoint_sha256=_digest("ckpt"),
        stage_timings_s=(0.1,),
        probabilities_supplied=True,
    )
    anchor_cal = _calibration_metrics(anchor_outcome)
    # Exact |1.0 - 0.8| == 0.2 (double softmax would have yielded ~0.354!).
    assert anchor_cal["ece_10bin"] == pytest.approx(0.2, abs=1e-6)
    assert anchor_cal["cohen_kappa"] == pytest.approx(1.0)
    assert anchor_cal["single_class_collapsed"] is False
    assert anchor_cal["pred_class_0_count"] == 2
    assert anchor_cal["pred_class_1_count"] == 2

    # Raw logits with log(0.8) / log(0.2) softmax to identical [0.8, 0.2] -> ECE == 0.2.
    raw_logits = torch.log(probs)
    logit_outcome = CaseOutcome(
        logits=raw_logits,
        targets=targets,
        support_trial_ids=("s0", "s1"),
        query_trial_ids=("q0", "q1", "q2", "q3"),
        episode_sha256=_digest("ep"),
        checkpoint_sha256=_digest("ckpt"),
        stage_timings_s=(0.1,),
        probabilities_supplied=False,
    )
    logit_cal = _calibration_metrics(logit_outcome)
    assert logit_cal["ece_10bin"] == pytest.approx(0.2, abs=1e-6)


def test_v2_evidence_binding_file_bridge_and_isolated_sparse_store(tmp_path: Path) -> None:
    (tmp_path / "configs/phase2").mkdir(parents=True, exist_ok=True)
    (tmp_path / "configs/phase2/selection_ceiling.toml").write_text(
        "maximum_gradient_steps = 5253\n", encoding="utf-8",
    )
    (tmp_path / "configs/base.toml").write_text(
        "[storage]\nminimum_free_gb = 0.0\n", encoding="utf-8",
    )
    (tmp_path / "configs/benchmark.toml").write_text(
        "[datasets.cho2017]\nartifact_threshold_volts = 0.0005\n", encoding="utf-8",
    )
    protocol_cfg = _base_protocol_config(frozen=False, inner="fixed_preregistered_v2")
    protocol_sha = config_digest(protocol_cfg)

    # 52 synthetic Cho catalogs, each with 60 trials (30 per class -> eligible for 1..20 shots).
    catalogs = tuple(
        TrialCatalog(
            "cho2017",
            subject,
            tuple(f"{subject}-t{i}" for i in range(60)),
            tuple("left_hand" if i % 2 == 0 else "right_hand" for i in range(60)),
            CHO_CLASSES,
            _digest(f"art-{subject}"),
            _digest("preproc"),
        )
        for subject in CHO_SUBJECTS
    )
    plan = CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1)
    selection = source_selection(catalogs, target=plan.target_subject)
    selection_record = envelope("source_selection", asdict(selection))
    source = capture_source(tmp_path)

    # Pooled source trials = 51 * 60 = 3060; batch_size = 64 -> 47*64=3008 + rem 52 -> 48 steps/ep.
    v2_src = SourceTrainingPolicyV2(
        epochs=2, batch_size=64, learning_rate=1e-3, weight_decay=0.01,
        label_smoothing=0.1, drop_prob=0.25, bn_mode="train",
    )
    v2_sup = SupportPolicyV2(
        optimizer="adamw", steps=10, learning_rate=1e-3, label_smoothing=0.1, l2_sp_lambda=0.05,
    )
    candidate = {
        "name": "eegnet_v2_e2",
        "source": {
            "steps_per_subject": 1, "batch_size": 64, "learning_rate": 1e-3, "input_scale": 1e6,
        },
        "support": {
            "steps": 10, "learning_rate": 1e-3, "input_scale": 1e6, "query_batch_size": 64,
        },
    }
    state_ep1 = _digest("state-ep1")
    state_ep2 = _digest("state-ep2")
    contract: dict[str, Any] = {
        "method": "eegnet",
        "dataset": "cho2017",
        "outer_target": "subject_02",
        "selection": config_snapshot(asdict(selection)),
        "protocol_sha256": protocol_sha,
        "profile_a_manifests": {},
        "candidates": [candidate],
        "model_and_sampling_seed": 11,
        "shots_per_class": 5,
        "maximum_gradient_steps": 5253,
        "selection_policy": "fixed_preregistered_v2",
        "v2_source_policy": config_snapshot(asdict(v2_src)),
        "v2_support_policy": config_snapshot(asdict(v2_sup)),
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False,
        "engineering_only": True,
        "scientific_evaluation": False,
        "source": asdict(source),
        "runtime": {
            "python": "3.12", "torch": "2.13", "numpy": "2.0", "braindecode": "1.0",
            "device": "cuda:0", "dtype": "float32", "torch_threads": 4,
            "deterministic_algorithms": False,
            "cuda": "13.0", "cudnn": 90000, "gpu_name": "RTX 4080", "gpu_capability": [8, 9],
            "matmul_tf32": False, "cudnn_tf32": False,
            "cudnn_benchmark": False, "cudnn_deterministic": True,
        },
        "source_execution": {
            "source_device": "cuda:0",
            "support_query_device": "cpu",
            "checkpoint_policy": "disabled",
            "optimizer_resume": "none",
        },
    }
    identities = {
        s: {
            "catalog_sha256": next(c.sha256 for c in catalogs if c.subject == s),
            "artifact_sha256": next(c.artifact_sha256 for c in catalogs if c.subject == s),
            "manifest_sha256": _digest(f"man-{s}"),
            "base_config_sha256": _digest("base"),
        }
        for s in selection.source_subjects
    }
    final_fit = {
        "candidate": "eegnet_v2_e2",
        "candidate_sha256": config_digest(candidate),
        "selection_policy": "fixed_preregistered_v2",
        "validation_subject": None,
        "training_subjects": list(selection.source_subjects),
        "input_identities": identities,
        "seed": 11,
        "initialization": "seeded_random_installed_EEGNet_64_2_512_128_constrained_linear",
        "optimizer": {
            "name": "AdamW",
            "learning_rate": v2_src.learning_rate,
            "weight_decay": v2_src.weight_decay,
            "betas": list(v2_src.betas),
            "fresh": True,
        },
        "settings": candidate["source"],
        "v2_source_policy": contract["v2_source_policy"],
        "trainable_parameters": "all",
        "normalization_and_dropout": "all_modules_train_bn_updated",
        "actual_dropout_probs": {"drop_1": 0.25, "drop_2": 0.25},
        "batchnorm_num_batches_tracked": [97, 97, 97],
        "deterministic_cuda_enforced": True,
        "fit_runtime": contract["runtime"],
        "total_steps": 96,
        "epoch_summaries": [
            {
                "epoch": 1, "steps": 48, "trials_seen": 3060, "mean_loss": 0.68,
                "final_lr_multiplier": cosine_warmup_lr_multiplier(
                    47, 96, warmup_fraction=v2_src.warmup_fraction,
                    min_lr_ratio=v2_src.min_lr_ratio,
                ),
                "state_sha256_after": state_ep1,
            },
            {
                "epoch": 2, "steps": 48, "trials_seen": 3060, "mean_loss": 0.61,
                "final_lr_multiplier": cosine_warmup_lr_multiplier(
                    95, 96, warmup_fraction=v2_src.warmup_fraction,
                    min_lr_ratio=v2_src.min_lr_ratio,
                ),
                "state_sha256_after": state_ep2,
            },
        ],
        "steps": [],
        "initial_state_sha256": _digest("init"),
        "fitted_state_sha256": state_ep2,
        "history_scope": "epoch_boundary_summaries_v2",
        "engineering_only": True,
    }
    evidence = envelope(
        "engineering_smoke",
        {
            "purpose": "bounded_eegnet_source_selection",
            "contract": contract,
            "contract_sha256": config_digest(contract),
            "complete": True,
            "folds": [],
            "selected_candidate": "eegnet_v2_e2",
            "scores": [],
            "final_source_fit": final_fit,
            "outer_target_predictions_performed": False,
        },
    )

    verified = verify_cho_selection_evidence(
        record=evidence,
        evidence_sha256=evidence["sha256"],
        plan=plan,
        protocol_config=protocol_cfg,
        catalogs=catalogs,
        selection_record=selection_record,
        assets={},
        root=tmp_path,
        adapter_model_state_sha256=state_ep2,
        adapter_source_settings=candidate["source"],
        adapter_support_settings=candidate["support"],
    )
    assert verified.selected_candidate == "eegnet_v2_e2"

    # Reject ceiling violation under v2 (required 96 > max 50).
    bad_cap_contract = {**contract, "maximum_gradient_steps": 50}
    bad_cap_ev = envelope(
        "engineering_smoke",
        {
            **evidence["payload"],
            "contract": bad_cap_contract,
            "contract_sha256": config_digest(bad_cap_contract),
        },
    )
    with pytest.raises(ValueError, match="exceeds the declared gradient-step ceiling"):
        verify_cho_selection_evidence(
            record=bad_cap_ev,
            evidence_sha256=bad_cap_ev["sha256"],
            plan=plan,
            protocol_config=protocol_cfg,
            catalogs=catalogs,
            selection_record=selection_record,
            assets={},
            root=tmp_path,
            adapter_model_state_sha256=state_ep2,
            adapter_source_settings=candidate["source"],
            adapter_support_settings=candidate["support"],
        )

    # Verify v2 file bridge binding with isolated evidence file.
    ev_path = tmp_path / "runs/phase2/selection_evidence" / f"{evidence['sha256']}.json"
    _write_json(ev_path, evidence)
    recorder = CaseRecorder(tmp_path)
    method_tpl = derive_cho_method_template(plan, contract, {})
    method_digest = method_configuration(method_tpl)
    method_digests = {m: _digest(m) for m in SELECTED_METHODS}
    method_digests["eegnet"] = method_digest
    route = ChoFirstTrancheRoute((plan,), catalogs, {}, canonical_config_json(protocol_cfg), {}, {})
    pinned_source = SourceProvenance("a" * 40, source.source_sha256, False)
    pinned_contract = {**contract, "source": asdict(pinned_source)}
    pinned_ev = envelope(
        "engineering_smoke",
        {
            **evidence["payload"],
            "contract": pinned_contract,
            "contract_sha256": config_digest(pinned_contract),
        },
    )
    pinned_ev_path = tmp_path / "runs/phase2/selection_evidence" / f"{pinned_ev['sha256']}.json"
    _write_json(pinned_ev_path, pinned_ev)
    identity = CellIdentity(
        plan.dataset, plan.target_subject, plan.method, plan.shots_per_class,
        plan.model_seed, None, None, protocol_sha, _digest("ep"),
        selection_record["sha256"], method_digest, catalogs[1].preprocessing_sha256,
        state_ep2, pinned_source.source_sha256, _digest("env"),
        pinned_source.git_commit, pinned_source.git_dirty,
    )
    cell = envelope(
        "evaluation_cell",
        {
            "identity": asdict(identity),
            "metrics": {
                "role": "outer_target",
                "selection_evidence_sha256": pinned_ev["sha256"],
                "selection_evidence_path": pinned_ev_path.relative_to(tmp_path).as_posix(),
                "confusion_matrix": [[10, 0], [0, 10]],
                "balanced_accuracy": [1, 1],
                "query_count": 20,
                "ece_10bin": 0.05,
                "cohen_kappa": 1.0,
                "pred_class_counts": [10, 10],
                "single_class_collapsed": False,
                "pred_class_0_count": 10,
                "pred_class_1_count": 10,
            },
        },
    )
    _write_json(recorder.output_root / "cells" / f"{identity.sha256}.json", cell)
    pin = PinnedCaseCell(
        plan, ExpectedCell(*plan.identity_key), identity, 1,
        cell["sha256"], _digest("succ"), pinned_ev["sha256"],
    )
    witness = verify_cho_recorded_selection_files(
        route, recorder, (pin,),
        project_root=tmp_path,
        expected_source=pinned_source,
        method_config_sha256=method_digests,
    )
    witness.verify_stable()

    # Verify isolated SelectedSourceStore + preflight allow_sparse + manifest bridge.
    iso_dir = tmp_path / "runs/phase2/isolated_v2_store"
    store = SelectedSourceStore(tmp_path, directory=iso_dir)
    # Build tiny sparse-compatible labram_linear model pair to exercise sparse preflight + bridge.
    from braindecode.models import Labram  # type: ignore[import-untyped]

    from adaptation.labram_tuning import configure_labram_tuning
    from encoder.labram import LaBraMClassifier
    from evaluation.labram_parity import state_digest
    from evaluation.phase2_profile_binding import CHO_CHANNELS

    backbone_init = Labram(n_times=800, n_chans=len(CHO_CHANNELS), n_outputs=0, num_layers=1)
    init_clf = LaBraMClassifier(backbone_init, classes=2, channel_names=CHO_CHANNELS).cpu().eval()
    configure_labram_tuning(init_clf, method="linear")
    backbone_fit = Labram(n_times=800, n_chans=len(CHO_CHANNELS), n_outputs=0, num_layers=1)
    fit_clf = LaBraMClassifier(backbone_fit, classes=2, channel_names=CHO_CHANNELS).cpu().eval()
    fit_clf.load_state_dict(init_clf.state_dict(), strict=True)
    mask = configure_labram_tuning(fit_clf, method="linear")
    with torch.no_grad():
        fit_clf.head.weight.add_(0.1)
    lin_cand = {
        "name": "lin_v2",
        "source": {
            "method": "linear", "steps_per_subject": 1, "batch_size": 32, "learning_rate": 1e-3,
        },
        "support": {
            "method": "linear", "steps": 10, "learning_rate": 1e-3, "query_batch_size": 32,
        },
    }
    lin_contract = {
        "method": "labram_linear",
        "dataset": "cho2017",
        "protocol_sha256": protocol_sha,
        "source": asdict(source),
        "candidates": [lin_cand],
    }
    lin_ev = envelope(
        "engineering_smoke",
        {
            "purpose": "bounded_labram_source_selection",
            "contract": lin_contract,
            "contract_sha256": config_digest(lin_contract),
            "complete": True,
            "selected_candidate": "lin_v2",
            "final_source_fit": {
                "candidate": "lin_v2",
                "candidate_sha256": config_digest(lin_cand),
                "initial_state_sha256": state_digest(init_clf),
                "fitted_state_sha256": state_digest(fit_clf),
                "mask": asdict(mask),
            },
            "outer_target_predictions_performed": False,
        },
    )
    recipe = {"dataset": "cho2017", "method": "labram_linear", "schema": "test_sparse"}
    pub = store.publish(
        fit_clf,
        lin_ev,
        evidence_sha256=lin_ev["sha256"],
        protocol_config=protocol_cfg,
        model_recipe=recipe,
        weights_format="sparse_frozen_init_v2",
        initial_model=init_clf,
    )
    assert pub.weights_format == "sparse_frozen_init_v2"
    # Default allow_sparse=False rejects sparse manifest; allow_sparse=True accepts!
    with pytest.raises(ValueError, match="full_v1"):
        store.preflight_full_weights(pub.manifest_sha256, maximum_bytes=64 * 1024**2)
    pf = store.preflight_full_weights(
        pub.manifest_sha256, maximum_bytes=64 * 1024**2, allow_sparse=True
    )
    assert pf.sha256 == pub.weights_sha256
    # Isolated store manifest verifies with explicit store_root and fails without it.
    with pytest.raises(ValueError, match="direct pinned file"):
        verify_cho_selected_manifest_files(
            tmp_path, pub.manifest_path,
            manifest_sha256=pub.manifest_sha256,
            evidence_sha256=lin_ev["sha256"],
            selection_contract_sha256=config_digest(lin_contract),
            selected_candidate="lin_v2",
            protocol_config_sha256=protocol_sha,
            expected_source=source,
            model_recipe_sha256=config_digest(recipe),
            model_state_sha256=state_digest(fit_clf),
        )
    mw = verify_cho_selected_manifest_files(
        tmp_path, pub.manifest_path,
        manifest_sha256=pub.manifest_sha256,
        evidence_sha256=lin_ev["sha256"],
        selection_contract_sha256=config_digest(lin_contract),
        selected_candidate="lin_v2",
        protocol_config_sha256=protocol_sha,
        expected_source=source,
        model_recipe_sha256=config_digest(recipe),
        model_state_sha256=state_digest(fit_clf),
        store_root=iso_dir,
    )
    mw.verify_stable()


def test_prepare_cho51_route_excludes_subject_01_and_supports_multishot(tmp_path: Path) -> None:
    (tmp_path / "configs/phase2").mkdir(parents=True, exist_ok=True)
    proto_path = tmp_path / "configs/phase2/protocol.toml"
    proto_path.write_text(
        "\n".join([
            "[protocol]",
            "schema_version = 1",
            "phase = 2",
            'scientific_mode = "exploratory"',
            'support_policy = "nested_fixed_earliest"',
            'query_policy = "all_retained_after_maximum_support"',
            'inner_validation = "fixed_preregistered_v2"',
            'support_draw_seed = "not_applicable_fixed_order"',
            "experiment_frozen = true",
            "shots_per_class = [1, 5, 10, 20]",
            "maximum_support_per_class = 20",
            "model_seeds = [11, 23, 37, 53, 71]",
            "",
            "[preparation]",
            'threshold_config = "configs/benchmark.toml"',
            'profile_identity = "profile_a_v1"',
            'output_root = "runs/phase2/audit"',
            "",
            "[datasets.cho2017]",
            'artifact_directory = "data/processed/cho2017/profile_a"',
            'classes = ["left_hand", "right_hand"]',
            "expected_subjects = 52",
            "",
        ]),
        encoding="utf-8",
    )
    thresh_path = tmp_path / "configs/benchmark.toml"
    thresh_path.write_text(
        "[datasets.cho2017]\nartifact_threshold_volts = 0.0005\n", encoding="utf-8",
    )
    prof_a = tmp_path / "data/processed/cho2017/profile_a"
    prof_a.mkdir(parents=True, exist_ok=True)
    for subject in CHO_SUBJECTS:
        (prof_a / f"{subject}.npz").write_bytes(b"placeholder")

    variant_sha = _digest("variant-60hz")
    pins = ChoCaseInputPins(
        protocol_config_sha256=file_digest(proto_path),
        threshold_config_sha256=file_digest(thresh_path),
        cohort_audit_sha256=_digest("cohort-audit"),
        variant_config_sha256=variant_sha,
    )

    def fake_read_catalog(
        path: Path, *, dataset: str, classes: tuple[str, ...],
        threshold: float, preprocessing_sha256: str,
    ) -> tuple[TrialCatalog, dict[str, Any]]:
        subj = path.stem
        cat = TrialCatalog(
            dataset,
            subj,
            tuple(f"{subj}-t{i}" for i in range(60)),
            tuple(classes[i % 2] for i in range(60)),
            classes,
            _digest(f"art-{subj}"),
            preprocessing_sha256,
        )
        return cat, {}

    fake_assets = {
        s: ChoProfileAssets60Hz(_digest(f"ba-{s}"), _digest(f"bm-{s}"), variant_sha)
        for s in CHO_SUBJECTS
    }

    with (
        patch("evaluation.phase2_cho_case_inputs.read_catalog", side_effect=fake_read_catalog),
        patch("evaluation.phase2_cho_case_inputs.load_cho_60hz_assets", return_value=fake_assets),
    ):
        # Frozen protocol refused unless allow_frozen=True.
        with pytest.raises(ValueError, match="unfrozen exploratory"):
            prepare_cho51_route(tmp_path, pins=pins, shots=(5,), allow_frozen=False)

        route_5 = prepare_cho51_route(tmp_path, pins=pins, shots=(5,), allow_frozen=True)
        assert len(route_5.plans) == 1020
        assert len(route_5.catalogs) == 52
        assert len(route_5.labram_assets) == 52
        targets = {p.target_subject for p in route_5.plans}
        assert targets == set(CHO51_TARGET_SUBJECTS)
        assert "subject_01" not in targets
        # subject_01 remains in every scientific target's 51-subject source pool!
        sample_inputs = route_5.inputs_for(route_5.plans[0])
        assert "subject_01" in sample_inputs.selection_record["payload"]["source_subjects"]
        assert len(sample_inputs.selection_record["payload"]["source_subjects"]) == 51

        route_all = prepare_cho51_route(
            tmp_path, pins=pins, shots=(1, 5, 10, 20), allow_frozen=True
        )
        assert len(route_all.plans) == 4080
        assert {p.shots_per_class for p in route_all.plans} == {1, 5, 10, 20}

        # Reject invalid shot arguments.
        with pytest.raises(ValueError, match="distinct positive integers"):
            prepare_cho51_route(tmp_path, pins=pins, shots=(5, 5), allow_frozen=True)
        with pytest.raises(ValueError, match="distinct positive integers"):
            prepare_cho51_route(tmp_path, pins=pins, shots=(True,), allow_frozen=True)
        # Verify nested_episode works cleanly across all shots for subject_02.
        ep = nested_episode(
            route_all.catalogs[1], shots=(1, 5, 10, 20),
            protocol_sha256=config_digest(json.loads(route_all.protocol_config_json)),
        )
        assert len(ep.partitions) == 4
        assert np.all(np.array([p.shots_per_class for p in ep.partitions]) == [1, 5, 10, 20])


def test_stage3_f01_through_f13_review_regressions(tmp_path: Path) -> None:
    from evaluation.phase2_cho_execution_gate import _verify_v2_support_parity
    from evaluation.phase2_cho_publication_gate import publish_verified_cho_source
    from evaluation.phase2_cho_source_restore import restore_cho_selected_source
    from evaluation.phase2_pilot import AnchorAdapter
    from evaluation.phase2_runner import validate_cho_v2_policies

    # F02: validate_cho_v2_policies & method_configuration enforce method/architecture rules.
    with pytest.raises(ValueError, match="LaBraM-only"):
        validate_cho_v2_policies(
            "eegnet", SourceTrainingPolicyV2(layer_decay=0.75), None
        )
    with pytest.raises(ValueError, match="bn_mode='eval'"):
        validate_cho_v2_policies(
            "eegnet", SourceTrainingPolicyV2(bn_mode="eval", drop_prob=0.25), None
        )
    with pytest.raises(ValueError, match="bn_mode='eval'"):
        validate_cho_v2_policies(
            "labram_full", SourceTrainingPolicyV2(bn_mode="train"), None
        )
    with pytest.raises(ValueError, match="layer_decay"):
        validate_cho_v2_policies(
            "labram_lora", SourceTrainingPolicyV2(layer_decay=0.75), None
        )
    with pytest.raises(ValueError, match="lora_b_lr_multiplier"):
        validate_cho_v2_policies(
            "labram_lora",
            SourceTrainingPolicyV2(),
            SupportPolicyV2(support_scope="head_only", lora_b_lr_multiplier=4.0),
        )
    with pytest.raises(ValueError, match="cached_frozen_features"):
        validate_cho_v2_policies(
            "labram_full", SourceTrainingPolicyV2(cached_frozen_features=True), None
        )

    # F04: _verify_v2_support_parity rejects v2_support on v1 contract and malformed _v2_support.
    from adaptation.anchor_manifest import EEGNetAnchorSettings

    dummy_model = torch.nn.Linear(2, 2)
    v2_adapter = AnchorAdapter(
        "eegnet", EEGNetAnchorSettings(1, 1e-3, 1e6, 4), dummy_model,
        v2_support=SupportPolicyV2(steps=2, learning_rate=1e-3),
    )
    with pytest.raises(ValueError, match="v1 selector contract cannot execute with a v2_support"):
        _verify_v2_support_parity(v2_adapter, {"method": "eegnet"})
    with pytest.raises(ValueError, match="v2_support_policy"):
        _verify_v2_support_parity(v2_adapter, {"selection_policy": "fixed_preregistered_v2"})

    # F07: CaseRecorder._validated_metrics cross-checks cohen_kappa against confusion_matrix.
    recorder = CaseRecorder(tmp_path)
    with pytest.raises(ValueError, match="cohen_kappa differs"):
        recorder._validated_metrics({
            "role": "outer_target",
            "selection_evidence_sha256": _digest("sel"),
            "confusion_matrix": [[10, 0], [10, 0]],
            "balanced_accuracy": [1, 2],
            "query_count": 20,
            "cohen_kappa": 0.75,
        })

    # F11: restore_cho_selected_source rejects non-bool allow_frozen.
    with pytest.raises(ValueError, match="allow_frozen must be a boolean"):
        restore_cho_selected_source(
            root=tmp_path,
            plan=CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1),
            method_config={},
            expected_method_config_sha256=_digest("mc"),
            selected_candidate="a",
            manifest_sha256=_digest("m"),
            evidence_sha256=_digest("e"),
            protocol_config={},
            catalogs=(),
            selection_record={},
            assets={},
            allow_frozen="yes",  # type: ignore[arg-type]
        )

    # F10: publish_verified_cho_source rejects non-Mapping evidence_record with ValueError.
    from braindecode.models import EEGNet  # type: ignore[import-untyped]

    from evaluation.labram_parity import state_digest
    from evaluation.phase2_selection_evidence_binding import VerifiedChoSelection

    eeg_live = EEGNet(
        n_chans=64, n_outputs=2, n_times=512, sfreq=128,
        drop_prob=0.0, final_layer_with_constraint=True,
    ).cpu().float().eval()
    eeg_sha = state_digest(eeg_live)
    v2_eeg_src = SourceTrainingPolicyV2(
        epochs=1, batch_size=64, learning_rate=1e-3, drop_prob=0.0, bn_mode="eval"
    )
    v2_eeg_mc = {
        "method": "eegnet",
        "dataset": "cho2017",
        "input_profile": "cho_profile_a",
        "variant_config_sha256": None,
        "candidates": [
            {
                "name": "eeg_v2_d0",
                "source": {
                    "steps_per_subject": 1, "batch_size": 64,
                    "learning_rate": 1e-3, "input_scale": 1e6,
                },
                "support": {
                    "steps": 10, "learning_rate": 1e-3,
                    "input_scale": 1e6, "query_batch_size": 64,
                },
            }
        ],
        "source_seed_policy": "none",
        "selection_policy": "fixed_preregistered_v2",
        "v2_source_policy": config_snapshot(asdict(v2_eeg_src)),
        "v2_support_policy": None,
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False,
    }
    mc_sha = method_configuration(v2_eeg_mc)
    live_src = capture_source(tmp_path)
    pub_adapter = AnchorAdapter("eegnet", EEGNetAnchorSettings(10, 1e-3, 1e6, 64), eeg_live)
    pub_id = CellIdentity(
        "cho2017", "subject_02", "eegnet", 5, 11, None, None,
        config_digest({"p": 1}), _digest("ep"), _digest("sel"), mc_sha, _digest("pr"),
        eeg_sha, live_src.source_sha256, _digest("env"), "a" * 40, False,
    )
    with (
        patch(
            "evaluation.phase2_cho_publication_gate.capture_source",
            return_value=SourceProvenance("a" * 40, live_src.source_sha256, False),
        ),
        pytest.raises(ValueError, match="string-keyed mapping"),
    ):
        publish_verified_cho_source(
            root=tmp_path,
            plan=CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1),
            adapter=pub_adapter,
            identity=pub_id,
            method_config=v2_eeg_mc,
            protocol_config={"p": 1},
            evidence_path=None,
            evidence_record="not_a_mapping",  # type: ignore[arg-type]
            selection=VerifiedChoSelection("eeg_v2_d0", _digest("ev")),
        )

    # F14: _new_model reconstructs exact drop_prob=0.0 EEGNet initial_state_sha256!
    from evaluation.phase2_cho_source_restore import _new_model, prepare_cho_source_restore

    prep_d0 = prepare_cho_source_restore(
        root=tmp_path,
        plan=CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1),
        method_config=v2_eeg_mc,
        expected_method_config_sha256=mc_sha,
        selected_candidate="eeg_v2_d0",
    )
    assert prep_d0.eegnet_drop_prob == 0.0
    with torch.random.fork_rng(devices=[]):
        torch.random.set_rng_state(torch.Generator(device="cpu").manual_seed(11).get_state())
        ref_d0 = EEGNet(
            n_chans=64, n_outputs=2, n_times=512, sfreq=128,
            drop_prob=0.0, final_layer_with_constraint=True,
        ).cpu().float().eval()
    rebuilt_d0 = _new_model(
        prep_d0, final_fit={"initial_state_sha256": state_digest(ref_d0)}
    )
    assert state_digest(rebuilt_d0) == state_digest(ref_d0)

    # F15: bool-vs-float equality in _verify_v2_support_parity fails closed.
    bad_bool_contract = {
        "selection_policy": "fixed_preregistered_v2",
        "v2_support_policy": {
            **config_snapshot(asdict(SupportPolicyV2(steps=2, learning_rate=1e-3))),
            "weight_decay": False,
        },
    }
    with pytest.raises(ValueError, match="differs from selector contract"):
        _verify_v2_support_parity(v2_adapter, bad_bool_contract)

    # F12: nonexistent store_root fails closed with ValueError (not FileNotFoundError).
    (tmp_path / "runs/phase2").mkdir(parents=True, exist_ok=True)
    missing_store = tmp_path / "runs/phase2/does_not_exist"
    with pytest.raises(ValueError, match="dedicated dir"):
        verify_cho_selected_manifest_files(
            tmp_path,
            missing_store / "manifests" / f"{_digest('m')}.json",
            manifest_sha256=_digest("m"),
            evidence_sha256=_digest("e"),
            selection_contract_sha256=_digest("c"),
            selected_candidate="a",
            protocol_config_sha256=_digest("p"),
            expected_source=SourceProvenance("a" * 40, _digest("s"), False),
            model_recipe_sha256=_digest("r"),
            model_state_sha256=_digest("st"),
            store_root=missing_store,
        )

    # F13: derive_cho_method_template rejects stray v2 keys on v1 contract and missing v2_support.
    plan = CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1)
    with pytest.raises(ValueError, match="cannot carry v2 policy keys"):
        derive_cho_method_template(
            plan,
            {"candidates": [], "v2_source_policy": asdict(SourceTrainingPolicyV2())},
            {},
        )
    with pytest.raises(ValueError, match="explicit v2_source_policy and v2_support_policy"):
        derive_cho_method_template(
            plan,
            {
                "selection_policy": "fixed_preregistered_v2",
                "v2_source_policy": asdict(SourceTrainingPolicyV2()),
                "candidates": [],
            },
            {},
        )

    # F01/F03/F05/F11/F15 negative & positive checks on verify_cho_selection_evidence.
    (tmp_path / "configs/phase2").mkdir(parents=True, exist_ok=True)
    (tmp_path / "configs/phase2/selection_ceiling.toml").write_text(
        "maximum_gradient_steps = 5253\n", encoding="utf-8",
    )
    live_src = capture_source(tmp_path)
    frozen_proto = _base_protocol_config(frozen=True, inner="fixed_preregistered_v2")
    frozen_proto_sha = config_digest(frozen_proto)
    cats = tuple(
        TrialCatalog(
            "cho2017", s, tuple(f"{s}-t{i}" for i in range(60)),
            tuple("left_hand" if i % 2 == 0 else "right_hand" for i in range(60)),
            CHO_CLASSES, _digest(f"a-{s}"), _digest("pre"),
        )
        for s in CHO_SUBJECTS
    )
    sel = source_selection(cats, target="subject_02")
    sel_rec = envelope("source_selection", asdict(sel))
    cand_d0 = v2_eeg_mc["candidates"][0]
    rt_cpu = {
        "python": "3.12", "torch": "2.13", "numpy": "2.0", "braindecode": "1.0",
        "device": "cpu", "dtype": "float32", "torch_threads": 4,
        "deterministic_algorithms": False,
    }
    base_contract = {
        "method": "eegnet", "dataset": "cho2017", "outer_target": "subject_02",
        "selection": config_snapshot(asdict(sel)), "protocol_sha256": frozen_proto_sha,
        "profile_a_manifests": {}, "candidates": [cand_d0],
        "model_and_sampling_seed": 11, "shots_per_class": 5, "maximum_gradient_steps": 5253,
        "selection_policy": "fixed_preregistered_v2",
        "v2_source_policy": v2_eeg_mc["v2_source_policy"],
        "v2_support_policy": None,
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2", "tie_break": "single_preregistered_candidate",
        "early_stopping": False, "engineering_only": True, "scientific_evaluation": False,
        "source": asdict(live_src), "runtime": rt_cpu,
    }
    ids_51 = {
        s: {
            "catalog_sha256": next(c.sha256 for c in cats if c.subject == s),
            "artifact_sha256": next(c.artifact_sha256 for c in cats if c.subject == s),
            "manifest_sha256": _digest(f"m-{s}"), "base_config_sha256": _digest("b"),
        }
        for s in sel.source_subjects
    }
    base_fit = {
        "candidate": "eeg_v2_d0", "candidate_sha256": config_digest(cand_d0),
        "selection_policy": "fixed_preregistered_v2", "validation_subject": None,
        "training_subjects": list(sel.source_subjects), "input_identities": ids_51,
        "seed": 11, "initialization": "seeded",
        "optimizer": {
            "name": "AdamW", "learning_rate": 1e-3, "weight_decay": 0.05,
            "betas": [0.9, 0.999], "fresh": True,
        },
        "settings": cand_d0["source"], "v2_source_policy": v2_eeg_mc["v2_source_policy"],
        "trainable_parameters": "all", "normalization_and_dropout": "all_modules_eval",
        "actual_dropout_probs": {"drop_1": 0.0, "drop_2": 0.0},
        "batchnorm_num_batches_tracked": [1, 1, 1],
        "deterministic_cuda_enforced": False, "fit_runtime": rt_cpu,
        "total_steps": 48,
        "epoch_summaries": [
            {
                "epoch": 1, "steps": 48, "trials_seen": 3060, "mean_loss": 0.69,
                "final_lr_multiplier": cosine_warmup_lr_multiplier(
                    47, 48, warmup_fraction=0.1, min_lr_ratio=0.01
                ),
                "state_sha256_after": eeg_sha,
            }
        ],
        "steps": [], "initial_state_sha256": state_digest(ref_d0),
        "fitted_state_sha256": eeg_sha, "history_scope": "epoch_boundary_summaries_v2",
        "engineering_only": True,
    }
    frozen_ev = envelope(
        "engineering_smoke",
        {
            "purpose": "bounded_eegnet_source_selection",
            "contract": base_contract, "contract_sha256": config_digest(base_contract),
            "complete": True, "folds": [], "selected_candidate": "eeg_v2_d0",
            "scores": [], "final_source_fit": base_fit,
            "outer_target_predictions_performed": False,
        },
    )
    # F11: frozen protocol rejected by default, accepted with allow_frozen=True!
    with pytest.raises(ValueError, match="unfrozen exploratory"):
        verify_cho_selection_evidence(
            record=frozen_ev, evidence_sha256=frozen_ev["sha256"], plan=plan,
            protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
            assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
            adapter_source_settings=cand_d0["source"],
            adapter_support_settings=cand_d0["support"],
        )
    ok_frozen = verify_cho_selection_evidence(
        record=frozen_ev, evidence_sha256=frozen_ev["sha256"], plan=plan,
        protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
        assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
        adapter_source_settings=cand_d0["source"],
        adapter_support_settings=cand_d0["support"],
        allow_frozen=True,
    )
    assert ok_frozen.selected_candidate == "eeg_v2_d0"

    # F01 + F15 negative mutations: empty BN list, bool epoch, wrong lr_mult, bool optimizer knob.
    for _mut_name, mut_fit in (
        ("empty_bn", {**base_fit, "batchnorm_num_batches_tracked": []}),
        ("bool_epoch", {
            **base_fit, "epoch_summaries": [{**base_fit["epoch_summaries"][0], "epoch": True}]
        }),
        ("bad_lr_mult", {
            **base_fit,
            "epoch_summaries": [{**base_fit["epoch_summaries"][0], "final_lr_multiplier": 0.5}],
        }),
        ("bool_opt", {
            **base_fit,
            "optimizer": {**base_fit["optimizer"], "fresh": 1},
        }),
    ):
        bad_ev = envelope(
            "engineering_smoke", {**frozen_ev["payload"], "final_source_fit": mut_fit}
        )
        with pytest.raises(ValueError, match="v2|BN|optimizer|epoch"):
            verify_cho_selection_evidence(
                record=bad_ev, evidence_sha256=bad_ev["sha256"], plan=plan,
                protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
                assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
                adapter_source_settings=cand_d0["source"],
                adapter_support_settings=cand_d0["support"],
                allow_frozen=True,
            )

    # F06: _verify_resume_publication passes allowed_shots=(1,) and store_root for isolated store.
    from types import SimpleNamespace

    from evaluation.phase2_cho_sweep import _verify_resume_publication

    one_shot_plan = CasePlan("cho2017", "subject_02", "eegnet", 1, 11, 1)
    iso_store = SelectedSourceStore(tmp_path, directory=tmp_path / "runs/phase2/iso_resume")
    ev_1s_path = tmp_path / "runs/phase2/iso_resume/evidence" / f"{frozen_ev['sha256']}.json"
    _write_json(ev_1s_path, frozen_ev)
    man_1s_path = tmp_path / "runs/phase2/iso_resume/manifests" / f"{_digest('man')}.json"
    _write_json(man_1s_path, {"stub": True})
    fake_route = SimpleNamespace(
        inputs_for=lambda _p: SimpleNamespace(
            protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
            assets={}, profile="cho_profile_a",
        )
    )
    fake_id = CellIdentity(
        "cho2017", "subject_02", "eegnet", 1, 11, None, None,
        frozen_proto_sha, _digest("ep"), sel_rec["sha256"], mc_sha, _digest("pre"),
        eeg_sha, live_src.source_sha256, _digest("env"), "a" * 40, False,
    )
    fake_cell = {
        "payload": {
            "metrics": {
                "selection_evidence_sha256": frozen_ev["sha256"],
                "selection_evidence_path": ev_1s_path.relative_to(tmp_path).as_posix(),
                "selected_source_manifest_sha256": _digest("man"),
                "selected_source_manifest_path": man_1s_path.relative_to(tmp_path).as_posix(),
                "target_input_attestation": {
                    "schema": "cho2017-target-input-v1", "method": "eegnet",
                    "subject": "subject_02", "episode_record_sha256": fake_id.episode_sha256,
                    "profile": "cho_profile_a",
                },
            }
        }
    }
    pins_map = {"git_commit": "a" * 40, "source_sha256": live_src.source_sha256, "git_dirty": False}
    with (
        patch(
            "evaluation.phase2_cho_method_template.derive_cho_method_template",
            return_value=v2_eeg_mc,
        ),
        patch("evaluation.phase2_selection_evidence_binding.verify_cho_selection_evidence"),
        patch(
            "evaluation.phase2_cho_source_restore.prepare_cho_source_restore",
            return_value=SimpleNamespace(model_recipe={"schema": "stub"}),
        ) as prep_mock,
        patch(
            "evaluation.phase2_cho_selected_manifest_bridge.verify_cho_selected_manifest_files"
        ) as man_mock,
    ):
        _verify_resume_publication(
            tmp_path, fake_cell, plan=one_shot_plan, route=fake_route,  # type: ignore[arg-type]
            method_config=v2_eeg_mc, identity=fake_id, pins=pins_map,
            selected_source_store=iso_store,
        )
    assert prep_mock.call_args.kwargs["allowed_shots"] == (1,)
    assert man_mock.call_args.kwargs["store_root"] == iso_store.output


def test_v2_source_shot_reuse_and_allow_frozen_contract(tmp_path: Path) -> None:
    """Verify opt-in v2 4-shot source reuse, allow_frozen propagation, and strict refusals."""
    from braindecode.models import EEGNet  # type: ignore[import-untyped]

    from evaluation.labram_parity import state_digest
    from evaluation.phase2_cho_sweep import ProductionChoCaseRunner

    (tmp_path / "configs/phase2").mkdir(parents=True, exist_ok=True)
    (tmp_path / "configs/phase2/selection_ceiling.toml").write_text(
        "maximum_gradient_steps = 5253\n", encoding="utf-8",
    )
    (tmp_path / "configs/base.toml").write_text(
        "[storage]\nminimum_free_gb = 0.0\n", encoding="utf-8",
    )

    frozen_proto = _base_protocol_config(frozen=True, inner="fixed_preregistered_v2")
    frozen_proto_sha = config_digest(frozen_proto)
    cats = tuple(
        TrialCatalog(
            dataset="cho2017", subject=s, classes=CHO_CLASSES,
            trial_ids=tuple(f"{s}_t{i:03d}" for i in range(60)),
            labels=tuple(CHO_CLASSES[i % 2] for i in range(60)),
            artifact_sha256=_digest(f"art-{s}"), preprocessing_sha256=_digest("pre"),
        )
        for s in CHO_SUBJECTS
    )
    sel_rec = envelope("source_selection", asdict(source_selection(cats, target="subject_02")))
    live_src = capture_source(tmp_path)

    with torch.random.fork_rng(devices=[]):
        torch.random.set_rng_state(torch.Generator(device="cpu").manual_seed(11).get_state())
        eeg_model = EEGNet(
            n_chans=64, n_outputs=2, n_times=512, sfreq=128,
            drop_prob=0.0, final_layer_with_constraint=True,
        ).cpu().float().eval()
    eeg_sha = state_digest(eeg_model)

    v2_src = asdict(
        SourceTrainingPolicyV2(
            epochs=1, batch_size=32, learning_rate=1e-3, weight_decay=0.0,
            warmup_fraction=0.1, min_lr_ratio=0.05, label_smoothing=0.1,
            drop_prob=0.0, bn_mode="train",
        )
    )
    v2_sup = asdict(
        SupportPolicyV2(
            optimizer="adamw", steps=5, learning_rate=5e-4, label_smoothing=0.1,
            l2_sp_lambda=0.05, query_batch_size=32,
        )
    )
    cand = {
        "name": "eeg_v2_reuse",
        "source": {
            "steps_per_subject": 1, "batch_size": 32, "learning_rate": 1e-3,
            "input_scale": 1_000_000.0,
        },
        "support": {
            "steps": 5, "learning_rate": 5e-4, "input_scale": 1_000_000.0,
            "query_batch_size": 32,
        },
    }
    import math
    from importlib.metadata import version

    from adaptation.source_selection import _eegnet_runtime

    total_trials = 51 * 60
    n_full, rem = divmod(total_trials, 32)
    steps_per_ep = n_full + (1 if rem >= 2 else 0)
    trials_per_ep = total_trials if rem >= 2 else total_trials - rem
    last_mult = cosine_warmup_lr_multiplier(
        steps_per_ep - 1, steps_per_ep, warmup_fraction=0.1, min_lr_ratio=0.05,
    )
    rt = _eegnet_runtime("cpu")
    rt["braindecode"] = version("braindecode")
    contract_5 = {
        "method": "eegnet", "dataset": "cho2017", "outer_target": "subject_02",
        "selection": config_snapshot(asdict(source_selection(cats, target="subject_02"))),
        "protocol_sha256": frozen_proto_sha, "profile_a_manifests": {},
        "candidates": [cand], "model_and_sampling_seed": 11, "shots_per_class": 5,
        "maximum_gradient_steps": 5253,
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False, "engineering_only": True, "scientific_evaluation": False,
        "source": asdict(live_src), "runtime": rt,
        "selection_policy": "fixed_preregistered_v2",
        "v2_source_policy": v2_src, "v2_support_policy": v2_sup,
    }
    identities = {
        c.subject: {
            "catalog_sha256": c.sha256, "artifact_sha256": c.artifact_sha256,
            "manifest_sha256": c.artifact_sha256, "base_config_sha256": _digest("base"),
        }
        for c in cats if c.subject != "subject_02"
    }
    bn_tracked = [1 + steps_per_ep] * 3
    fit_v2 = {
        "candidate": "eeg_v2_reuse", "candidate_sha256": config_digest(cand),
        "selection_policy": "fixed_preregistered_v2", "validation_subject": None,
        "training_subjects": [c.subject for c in cats if c.subject != "subject_02"],
        "input_identities": identities, "seed": 11,
        "initialization": "seeded_random_installed_EEGNet_64_2_512_128_constrained_linear",
        "optimizer": {
            "name": "AdamW", "learning_rate": 1e-3, "weight_decay": 0.0,
            "betas": [0.9, 0.999], "fresh": True,
        },
        "settings": cand["source"],
        "v2_source_policy": v2_src,
        "trainable_parameters": "all",
        "normalization_and_dropout": "all_modules_train_bn_updated",
        "actual_dropout_probs": {"drop_1": 0.0, "drop_2": 0.0},
        "batchnorm_num_batches_tracked": bn_tracked,
        "fit_runtime": rt, "deterministic_cuda_enforced": False,
        "total_steps": steps_per_ep,
        "epoch_summaries": [{
            "epoch": 1, "steps": steps_per_ep, "trials_seen": trials_per_ep,
            "mean_loss": 0.65, "final_lr_multiplier": last_mult,
            "state_sha256_after": eeg_sha,
        }],
        "steps": [], "initial_state_sha256": eeg_sha, "fitted_state_sha256": eeg_sha,
        "history_scope": "epoch_boundary_summaries_v2", "engineering_only": True,
    }
    assert math.isfinite(last_mult)
    ev_5 = envelope(
        "engineering_smoke",
        {
            "purpose": "bounded_eegnet_source_selection",
            "contract": contract_5,
            "contract_sha256": config_digest(contract_5),
            "complete": True, "folds": [], "selected_candidate": "eeg_v2_reuse",
            "scores": [], "final_source_fit": fit_v2,
            "outer_target_predictions_performed": False,
        },
    )

    # 1-shot plan reusing 5-shot v2 evidence: rejected by default, accepted with opt-in flag.
    plan_1 = CasePlan("cho2017", "subject_02", "eegnet", 1, 11, 1)
    with pytest.raises(ValueError, match="selection contract"):
        verify_cho_selection_evidence(
            record=ev_5, evidence_sha256=ev_5["sha256"], plan=plan_1,
            protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
            assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
            adapter_source_settings=cand["source"], adapter_support_settings=cand["support"],
            allow_frozen=True,
        )
    verified_1 = verify_cho_selection_evidence(
        record=ev_5, evidence_sha256=ev_5["sha256"], plan=plan_1,
        protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
        assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
        adapter_source_settings=cand["source"], adapter_support_settings=cand["support"],
        allow_frozen=True, allow_v2_source_shot_reuse=True,
    )
    assert verified_1.selected_candidate == "eeg_v2_reuse"

    # Non-boolean allow_v2_source_shot_reuse rejected fail-closed.
    with pytest.raises(ValueError, match="boolean"):
        verify_cho_selection_evidence(
            record=ev_5, evidence_sha256=ev_5["sha256"], plan=plan_1,
            protocol_config=frozen_proto, catalogs=cats, selection_record=sel_rec,
            assets={}, root=tmp_path, adapter_model_state_sha256=eeg_sha,
            adapter_source_settings=cand["source"], adapter_support_settings=cand["support"],
            allow_frozen=True, allow_v2_source_shot_reuse=1,  # type: ignore[arg-type]
        )

    # prepare_cho51_route rejects unsafe protocol_path traversal.
    bad_pins = ChoCaseInputPins(_digest("p"), _digest("t"), _digest("v"), _digest("c"))
    with pytest.raises(ValueError, match="protocol_path"):
        prepare_cho51_route(tmp_path, pins=bad_pins, protocol_path="../evil.toml")

    # ProductionChoCaseRunner rejects invalid evaluate_shots or non-bool allow_frozen.
    rec = CaseRecorder(tmp_path, output_root=tmp_path / "runs/phase2/rec_reuse")
    with pytest.raises(ValueError, match="allow_frozen"):
        ProductionChoCaseRunner(
            root=tmp_path, recorder=rec, protocol_config=frozen_proto, catalogs=cats,
            episode_records={}, selection_records={}, profile_assets={},
            profile_a_manifests={}, labram_template=None, maximum_gradient_steps=5253,
            allow_frozen=1,  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="evaluate_shots"):
        ProductionChoCaseRunner(
            root=tmp_path, recorder=rec, protocol_config=frozen_proto, catalogs=cats,
            episode_records={}, selection_records={}, profile_assets={},
            profile_a_manifests={}, labram_template=None, maximum_gradient_steps=5253,
            evaluate_shots=(5, 5),
        )


def test_production_runner_e2e_4shot_reuse_and_restore_under_frozen_protocol(
    tmp_path: Path,
) -> None:
    """End-to-end zero-mock 4-shot source reuse + frozen protocol + restore parity."""
    import subprocess
    from types import MappingProxyType

    from evaluation.phase2_cho_source_restore import restore_cho_selected_source
    from evaluation.phase2_cho_sweep import ProductionChoCaseRunner
    from evaluation.phase2_pilot import TargetCaseExecutor
    from evaluation.phase2_profile_binding import CHO_CHANNELS
    from scripts.audit_phase2_protocol import read_catalog

    (tmp_path / "configs/phase2").mkdir(parents=True, exist_ok=True)
    (tmp_path / "configs/base.toml").write_text(
        "[storage]\nminimum_free_gb = 0.0\n", encoding="utf-8",
    )
    (tmp_path / "configs/benchmark.toml").write_text(
        "[datasets.cho2017]\nartifact_threshold_volts = 0.0005\n", encoding="utf-8",
    )
    (tmp_path / "configs/phase2/selection_ceiling.toml").write_text(
        "maximum_gradient_steps = 5253\n", encoding="utf-8",
    )
    for cmd in (
        ["git", "init", "-q"],
        ["git", "config", "user.email", "test@local"],
        ["git", "config", "user.name", "Test"],
        ["git", "add", "configs/base.toml"],
        ["git", "commit", "-q", "-m", "init"],
    ):
        subprocess.run(cmd, cwd=tmp_path, check=True)
    frozen_proto = _base_protocol_config(frozen=True, inner="fixed_preregistered_v2")
    proto_sha = config_digest(frozen_proto)
    pre_sha = config_digest({
        "profile_identity": frozen_proto["preparation"]["profile_identity"],
        "threshold_config_sha256": file_digest(tmp_path / "configs/benchmark.toml"),
        "dataset": "cho2017",
        "threshold": 0.0005,
    })

    # Write 52 tiny compressed synthetic Cho Profile A .npz files (44 trials each -> 4 queries).
    prof_dir = tmp_path / "data/processed/cho2017/profile_a"
    prof_dir.mkdir(parents=True, exist_ok=True)
    n_trials = 44
    labels_arr = np.array([CHO_CLASSES[i % 2] for i in range(n_trials)], dtype="<U10")
    sessions_arr = np.array(["s0"] * n_trials, dtype="<U2")
    runs_arr = np.array(["r0"] * n_trials, dtype="<U2")
    idx_arr = np.arange(n_trials, dtype=np.int64)
    ch_arr = np.array(CHO_CHANNELS, dtype="<U4")
    base_signals = np.zeros((n_trials, len(CHO_CHANNELS), 512), dtype=np.float32)
    base_signals[0::2, 0, :8] = 1e-5
    base_signals[1::2, 0, :8] = -1e-5
    cats_list: list[TrialCatalog] = []
    for subj in CHO_SUBJECTS:
        p = prof_dir / f"{subj}.npz"
        np.savez_compressed(
            p, signals=base_signals, labels=labels_arr, sessions=sessions_arr,
            runs=runs_arr, trial_indices=idx_arr, channel_names=ch_arr,
        )
        cat, _ = read_catalog(
            p, dataset="cho2017", classes=CHO_CLASSES, threshold=0.0005,
            preprocessing_sha256=pre_sha,
        )
        cats_list.append(cat)
    catalogs = tuple(cats_list)
    sel_rec = envelope("source_selection", asdict(source_selection(catalogs, target="subject_02")))
    cat_02 = next(c for c in catalogs if c.subject == "subject_02")
    ep_rec = envelope(
        "episode_manifest",
        nested_episode(cat_02, shots=(1, 5, 10, 20), protocol_sha256=proto_sha).payload(),
    )

    v2_src = asdict(
        SourceTrainingPolicyV2(
            epochs=1, batch_size=64, learning_rate=1e-3, weight_decay=0.0,
            warmup_fraction=0.1, min_lr_ratio=0.05, label_smoothing=0.1,
            drop_prob=0.0, bn_mode="train",
        )
    )
    v2_sup = asdict(
        SupportPolicyV2(
            optimizer="adamw", steps=2, learning_rate=5e-4, label_smoothing=0.0,
            l2_sp_lambda=0.0, query_batch_size=32,
        )
    )
    v2_eeg_mc: dict[str, Any] = {
        "dataset": "cho2017",
        "method": "eegnet",
        "input_profile": "cho_profile_a",
        "variant_config_sha256": None,
        "source_seed_policy": "none",
        "selection_policy": "fixed_preregistered_v2",
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False,
        "candidates": [
            {
                "name": "eeg_v2_4shot",
                "source": {
                    "steps_per_subject": 1, "batch_size": 64, "learning_rate": 1e-3,
                    "input_scale": 1_000_000.0,
                },
                "support": {
                    "steps": 2, "learning_rate": 5e-4, "input_scale": 1_000_000.0,
                    "query_batch_size": 32,
                },
            }
        ],
        "v2_source_policy": v2_src,
        "v2_support_policy": v2_sup,
    }

    iso_store = SelectedSourceStore(tmp_path, directory=tmp_path / "runs/phase2/iso_4shot_store")
    rec = CaseRecorder(tmp_path, output_root=tmp_path / "runs/phase2/iso_4shot_rec")
    admission = {
        "admitted": True, "operator_compute_admitted": True,
        "probe_cap_minutes": 10.0, "session_cap_minutes": 120.0,
    }
    executor = TargetCaseExecutor(tmp_path, rec, admission=admission, worker="test_4shot")
    runner = ProductionChoCaseRunner(
        root=tmp_path, recorder=rec, protocol_config=frozen_proto, catalogs=catalogs,
        episode_records={"subject_02": ep_rec}, selection_records={"subject_02": sel_rec},
        profile_assets={}, profile_a_manifests={}, labram_template=None,
        maximum_gradient_steps=5253, source_device="cpu", operator_compute_admitted=True,
        selected_source_store=iso_store, write_legacy_evidence_copy=False,
        allow_frozen=True, evaluate_shots=(1, 5, 10, 20),
    )
    plan_5 = CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1)
    with patch("evaluation.phase2_pilot.compute_admission", return_value=admission):
        out = runner(plan=plan_5, executor=executor, route=None, method_config=v2_eeg_mc)

    assert set(out["cells_by_shot"]) == {1, 5, 10, 20}
    assert out["cell"] == out["cells_by_shot"][5]
    # Exactly one manifest, one weights file, and one evidence file in isolated store.
    assert len(list((iso_store.output / "manifests").glob("*.json"))) == 1
    assert len(list((iso_store.output / "weights").glob("*.safetensors"))) == 1
    assert len(list((iso_store.output / "evidence").glob("*.json"))) == 1

    # All 4 cells share exact selection/manifest/checkpoint pins and distinct nested supports.
    pins_4: list[PinnedCaseCell] = []
    plans_4: list[CasePlan] = []
    query_ids_seen: set[tuple[str, ...]] = set()
    for shot in (1, 5, 10, 20):
        cell_path = Path(out["cells_by_shot"][shot])
        cell_rec = json.loads(cell_path.read_text(encoding="utf-8"))
        ident = CellIdentity(**cell_rec["payload"]["identity"])
        metrics = cell_rec["payload"]["metrics"]
        assert ident.shots_per_class == shot
        assert metrics["selection_evidence_sha256"] == out["selection_evidence_sha256"]
        assert metrics["selected_source_manifest_sha256"] == out["selected_manifest_sha256"]
        anchor = metrics["target_input_attestation"]["anchor"]
        assert len(anchor["support_trial_ids"]) == 2 * shot
        assert len(anchor["query_trial_ids"]) == 4
        query_ids_seen.add(tuple(anchor["query_trial_ids"]))
        p_shot = CasePlan("cho2017", "subject_02", "eegnet", shot, 11, 1)
        plans_4.append(p_shot)
        succ_path = rec.output_root / "successes" / f"{p_shot.case_id}.success.json"
        pins_4.append(PinnedCaseCell(
            p_shot, ExpectedCell(*p_shot.identity_key), ident, 1,
            cell_rec["sha256"], file_digest(succ_path), out["selection_evidence_sha256"],
        ))
    assert len(query_ids_seen) == 1

    # verify_cho_recorded_selection_files rejects reuse by default, accepts opt-in reuse.
    route_4 = ChoFirstTrancheRoute(
        plans=tuple(plans_4), catalogs=catalogs, labram_assets=MappingProxyType({}),
        protocol_config_json=canonical_config_json(frozen_proto),
        selection_records_json=MappingProxyType({"subject_02": canonical_config_json(sel_rec)}),
        episode_records_json=MappingProxyType({"subject_02": canonical_config_json(ep_rec)}),
    )
    live_src = capture_source(tmp_path)
    mc_map = {m: _digest(f"dummy-{m}") for m in SELECTED_METHODS}
    mc_map["eegnet"] = method_configuration(v2_eeg_mc)
    with pytest.raises(ValueError, match="case claims differ"):
        verify_cho_recorded_selection_files(
            route_4, rec, pins_4, project_root=tmp_path,
            expected_source=live_src, method_config_sha256=mc_map,
        )
    witness = verify_cho_recorded_selection_files(
        route_4, rec, pins_4, project_root=tmp_path,
        expected_source=live_src, method_config_sha256=mc_map,
        allow_v2_source_shot_reuse=True,
    )
    assert len(witness.claims) == 4
    witness.verify_stable()

    # restore_cho_selected_source for 1-shot plan reusing 5-shot manifest: exact parity!
    plan_1 = CasePlan("cho2017", "subject_02", "eegnet", 1, 11, 1)
    with pytest.raises(ValueError, match="selection contract"):
        restore_cho_selected_source(
            root=tmp_path, plan=plan_1, method_config=v2_eeg_mc,
            expected_method_config_sha256=mc_map["eegnet"],
            manifest_sha256=out["selected_manifest_sha256"],
            evidence_sha256=out["selection_evidence_sha256"],
            selected_candidate="eeg_v2_4shot",
            protocol_config=frozen_proto, catalogs=catalogs,
            selection_record=sel_rec, assets={},
            store=iso_store, allowed_shots=(1,), allow_frozen=True,
        )
    restored = restore_cho_selected_source(
        root=tmp_path, plan=plan_1, method_config=v2_eeg_mc,
        expected_method_config_sha256=mc_map["eegnet"],
        manifest_sha256=out["selected_manifest_sha256"],
        evidence_sha256=out["selection_evidence_sha256"],
        selected_candidate="eeg_v2_4shot",
        protocol_config=frozen_proto, catalogs=catalogs,
        selection_record=sel_rec, assets={},
        store=iso_store, allowed_shots=(1,), allow_frozen=True,
        allow_v2_source_shot_reuse=True,
    )
    outcome_1 = restored.adapter.predict_target(
        tmp_path, frozen_proto, catalogs, sel_rec, {}, ep_rec,
        outer_target="subject_02", shots_per_class=1,
    )
    cal_1 = _calibration_metrics(outcome_1)
    cell_1_metrics = json.loads(Path(out["cells_by_shot"][1]).read_text(encoding="utf-8"))[
        "payload"
    ]["metrics"]
    assert cal_1["ece_10bin"] == cell_1_metrics["ece_10bin"]
    assert cal_1["cohen_kappa"] == cell_1_metrics["cohen_kappa"]


def test_freeze_review_remediations_f1_to_f8(tmp_path: Path) -> None:
    """Regression coverage for code-review-v1 findings F1, F2, F3, and F8."""
    from types import SimpleNamespace

    from adaptation.labram_adapter_trained import AdapterSourceSettings
    from evaluation.phase2_cho_sweep import (
        ProductionChoCaseRunner,
        _verify_resume_publication,
        run_cho_first_tranche_sweep,
    )
    from evaluation.phase2_pilot import TrainedLaBraMAdapter

    frozen_proto = _base_protocol_config(frozen=True, inner="fixed_preregistered_v2")
    cats = tuple(
        TrialCatalog(
            "cho2017", s, tuple(f"{s}_t{i}" for i in range(44)),
            tuple(CHO_CLASSES[i % 2] for i in range(44)), CHO_CLASSES,
            _digest(f"a-{s}"), _digest("pre"),
        )
        for s in CHO_SUBJECTS
    )
    sel_rec = envelope("source_selection", asdict(source_selection(cats, target="subject_02")))
    ep_rec = envelope(
        "episode_manifest",
        nested_episode(
            next(c for c in cats if c.subject == "subject_02"),
            shots=(1, 5, 10, 20),
            protocol_sha256=config_digest(frozen_proto),
        ).payload(),
    )
    v2_mc = {
        "dataset": "cho2017", "method": "eegnet", "input_profile": "cho_profile_a",
        "variant_config_sha256": None, "source_seed_policy": "none",
        "selection_policy": "fixed_preregistered_v2",
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False,
        "candidates": [{
            "name": "eeg_c",
            "source": {
                "steps_per_subject": 1, "batch_size": 32, "learning_rate": 1e-3,
                "input_scale": 1_000_000.0,
            },
            "support": {
                "steps": 2, "learning_rate": 5e-4, "input_scale": 1_000_000.0,
                "query_batch_size": 32,
            },
        }],
        "v2_source_policy": asdict(SourceTrainingPolicyV2(epochs=1, batch_size=32)),
        "v2_support_policy": asdict(SupportPolicyV2(steps=2, query_batch_size=32)),
    }
    v1_mc = {k: v for k, v in v2_mc.items() if not k.startswith("v2_") and k != "selection_policy"}

    iso_store = SelectedSourceStore(tmp_path, directory=tmp_path / "runs/phase2/f1_store")
    rec = CaseRecorder(tmp_path, output_root=tmp_path / "runs/phase2/f1_rec")
    plan_5 = CasePlan("cho2017", "subject_02", "eegnet", 5, 11, 1)

    # F1: invalid evaluate_shots fails BEFORE selector construction/run with zero disk writes.
    with patch("adaptation.source_selection.BCIEEGNetSourceSelector") as sel_cls:
        for bad_shots, mc, match in (
            ((1, 5), v1_mc, "fixed_preregistered_v2"),
            ((1, 10), v2_mc, "planned primary shot"),
            ((1, 5, 99), v2_mc, "outside the protocol"),
        ):
            runner = ProductionChoCaseRunner(
                root=tmp_path, recorder=rec, protocol_config=frozen_proto, catalogs=cats,
                episode_records={"subject_02": ep_rec}, selection_records={"subject_02": sel_rec},
                profile_assets={}, profile_a_manifests={}, labram_template=None,
                maximum_gradient_steps=5253, selected_source_store=iso_store,
                write_legacy_evidence_copy=False, allow_frozen=True, evaluate_shots=bad_shots,
            )
            with pytest.raises(ValueError, match=match):
                runner(plan=plan_5, executor=SimpleNamespace(), route=None, method_config=mc)
        assert sel_cls.call_count == 0
    assert not iso_store.output.exists()

    # F2: _verify_resume_publication rejects non-bool allow_frozen / allow_v2_source_shot_reuse.
    fake_id = CellIdentity(
        "cho2017", "subject_02", "eegnet", 5, 11, None, None,
        _digest("p"), _digest("e"), _digest("s"), _digest("m"), _digest("pre"),
        _digest("c"), _digest("src"), _digest("env"), "a" * 40, False,
    )
    with pytest.raises(ValueError, match="allow_frozen must be a boolean"):
        _verify_resume_publication(
            tmp_path, {}, plan=plan_5, route=SimpleNamespace(),  # type: ignore[arg-type]
            method_config=v2_mc, identity=fake_id, pins={},
            allow_frozen=1,  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="allow_v2_source_shot_reuse must be a boolean"):
        _verify_resume_publication(
            tmp_path, {}, plan=plan_5, route=SimpleNamespace(),  # type: ignore[arg-type]
            method_config=v2_mc, identity=fake_id, pins={},
            allow_v2_source_shot_reuse="yes",  # type: ignore[arg-type]
        )

    # F3: run_cho_first_tranche_sweep rejects non-bool allow_frozen / allow_v2_source_shot_reuse.
    with pytest.raises(ValueError, match="allow_frozen must be a boolean"):
        run_cho_first_tranche_sweep(
            root=tmp_path, recorder=rec, route=SimpleNamespace(plans=()),  # type: ignore[arg-type]
            admission_path=tmp_path / "adm.json", method_configs={},
            case_runner=lambda **_kw: {}, worker="w",
            receipt_path=tmp_path / "r.json", allow_frozen=1,  # type: ignore[arg-type]
        )
    with pytest.raises(ValueError, match="allow_v2_source_shot_reuse must be a boolean"):
        run_cho_first_tranche_sweep(
            root=tmp_path, recorder=rec, route=SimpleNamespace(plans=()),  # type: ignore[arg-type]
            admission_path=tmp_path / "adm.json", method_configs={},
            case_runner=lambda **_kw: {}, worker="w",
            receipt_path=tmp_path / "r.json",
            allow_v2_source_shot_reuse="yes",  # type: ignore[arg-type]
        )

    # F8: TrainedLaBraMAdapter rejects allow_frozen=True for non-LoRA methods.
    adapter_settings = AdapterSourceSettings(
        target_modules=("backbone.blocks.11",),
        bottleneck_dim=8, seed=11, train_head=True,
        steps_per_subject=1, batch_size=2, learning_rate=1e-3,
    )
    with pytest.raises(ValueError, match="supported for labram_lora"):
        TrainedLaBraMAdapter(
            "labram_adapter",
            SimpleNamespace(),  # type: ignore[arg-type]
            adapter_settings,
            SimpleNamespace(),
            allow_frozen=True,
        )
