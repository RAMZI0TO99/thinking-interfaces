"""Bounded BCI EEGNet source fitting and complete inner LOSO; engineering only.

No external scores, target prediction, early stopping, or scientific publication.
Every invocation starts from seeded random weights and fresh SGD state.
"""

from __future__ import annotations

import json
import math
import platform
from collections.abc import Callable, Mapping
from dataclasses import asdict, dataclass
from fractions import Fraction
from importlib.metadata import version
from pathlib import Path
from typing import Any, Literal, cast

import numpy as np
import torch
from torch import nn

from adaptation.anchor_manifest import BCIAnchorManifestRunner, EEGNetAnchorSettings
from adaptation.source_checkpoint import source_execution_guard
from adaptation.v2_training import (
    SourceTrainingPolicyV2,
    SupportPolicyV2,
    apply_lr_multiplier,
    build_adamw_param_groups,
    cosine_warmup_lr_multiplier,
    deterministic_cuda_context,
    is_bn_buffer,
)
from core.config import canonical_config_json, config_digest, config_snapshot
from core.provenance import capture_source, source_fingerprint
from evaluation.labram_parity import state_digest
from evaluation.phase2_cho_input_snapshot import _ChoInputSnapshot
from evaluation.phase2_cho_profile_a import load_cho_profile_a_subject
from evaluation.phase2_profile_binding import (
    DATASET_CHANNELS,
    BCIProfileASubject,
    load_bci_profile_a_subject,
)
from evaluation.phase2_protocol import (
    TrialCatalog,
    nested_episode,
    require_names,
    selection_gradient_ceiling,
    source_selection,
)
from evaluation.phase2_records import envelope, write_once
from scripts.audit_phase2_protocol import validate_protocol


@dataclass(frozen=True, slots=True)
class EEGNetSourceSettings:
    steps_per_subject: int
    batch_size: int
    learning_rate: float
    input_scale: float

    def __post_init__(self) -> None:
        if any(type(v) is not int or v < 1 for v in (self.steps_per_subject, self.batch_size)):
            raise ValueError("positive source steps and batch size required")
        if any(
            type(v) not in (int, float) or not math.isfinite(v) or v <= 0
            for v in (self.learning_rate, self.input_scale)
        ):
            raise ValueError("positive finite source learning rate and input scale required")


@dataclass(frozen=True, slots=True)
class EEGNetCandidate:
    name: str
    source: EEGNetSourceSettings
    support: EEGNetAnchorSettings

    def __post_init__(self) -> None:
        require_names((self.name,), "candidate name")
        if not isinstance(self.source, EEGNetSourceSettings) or not isinstance(
            self.support, EEGNetAnchorSettings
        ):
            raise ValueError("explicit EEGNet source and support settings required")
        if self.source.input_scale != self.support.input_scale:
            raise ValueError("source and support must use identical units")


@dataclass(frozen=True, slots=True)
class SelectionEvidence:
    """Canonical immutable bytes; decoded dictionaries are independent copies."""

    record_json: str

    @property
    def record(self) -> dict[str, Any]:
        result: dict[str, Any] = json.loads(self.record_json)
        return result

    def write(self, path: Path, *, output_root: Path) -> Path:
        return write_once(path, self.record, output_root=output_root)


@dataclass(frozen=True, slots=True)
class SelectedEEGNet:
    source: nn.Module
    evidence: SelectionEvidence


def _eegnet_runtime(device: str = "cpu") -> dict[str, Any]:
    runtime: dict[str, Any] = {
        "python": platform.python_version(),
        "torch": torch.__version__,
        "numpy": np.__version__,
        "braindecode": version("braindecode"),
        "device": device,
        "dtype": "float32",
        "torch_threads": torch.get_num_threads(),
        "deterministic_algorithms": torch.are_deterministic_algorithms_enabled(),
    }
    if device == "cuda:0":
        runtime.update(
            cuda=torch.version.cuda,
            cudnn=cast(Callable[[], int | None], torch.backends.cudnn.version)(),
            gpu_name=torch.cuda.get_device_name(0),
            gpu_capability=list(torch.cuda.get_device_capability(0)),
            matmul_tf32=torch.backends.cuda.matmul.allow_tf32,
            cudnn_tf32=torch.backends.cudnn.allow_tf32,
            cudnn_benchmark=torch.backends.cudnn.benchmark,
            cudnn_deterministic=torch.backends.cudnn.deterministic,
        )
    return runtime


class BCIEEGNetSourceSelector:
    """Small CPU executor with a fixed candidate roster and complete source-subject LOSO selection.

    Source fit: all parameters, eval-mode normalization/dropout, SGD without
    momentum/decay, canonical subject order, seeded per-subject permutation,
    fixed steps, no query stopping. Source trials can be reused on iterator wrap.
    Seeds initialize both the random EEGNet and an independent sampling generator.
    Selection averages class recall within each fold, then weights folds equally;
    exact rational ties choose the first candidate in the declared roster.

    The complete declared cohort is mandatory. Ineligible sources are never
    silently pruned.
    The hard 256-step and 32-trial batch ceilings limit this engineering executor;
    they are not scientific training budgets or replacements for resource guards.
    """

    def __init__(
        self,
        root: Path,
        protocol_config: Mapping[str, Any],
        catalogs: tuple[TrialCatalog, ...],
        selection_record: Mapping[str, Any],
        profile_a_manifests: Mapping[str, str],
        *,
        outer_target: str,
        candidates: tuple[EEGNetCandidate, ...],
        seed: int,
        shots_per_class: int,
        maximum_gradient_steps: int,
        selection_policy: Literal[
            "source_subject_loso", "fixed_preregistered_v2"
        ] = "source_subject_loso",
        v2_source: SourceTrainingPolicyV2 | None = None,
        v2_support: SupportPolicyV2 | None = None,
        source_device: str = "cpu",
        operator_compute_admitted: bool = False,
        allow_frozen: bool = False,
    ) -> None:
        if type(allow_frozen) is not bool:
            raise ValueError("allow_frozen must be a boolean")
        if selection_policy not in ("source_subject_loso", "fixed_preregistered_v2"):
            raise ValueError(f"unsupported selection_policy: {selection_policy}")
        if source_device not in ("cpu", "cuda:0"):
            raise ValueError("source device must be cpu or cuda:0")
        if (
            not isinstance(candidates, tuple)
            or not candidates
            or any(not isinstance(c, EEGNetCandidate) for c in candidates)
        ):
            raise ValueError("explicit immutable candidate roster required")
        require_names(tuple(c.name for c in candidates), "candidate names")
        settings_hashes = tuple(
            config_digest({"source": asdict(c.source), "support": asdict(c.support)})
            for c in candidates
        )
        if len(set(settings_hashes)) != len(settings_hashes):
            raise ValueError("duplicate candidate settings")
        if type(seed) is not int or not 0 <= seed < 2**63:
            raise ValueError("explicit nonnegative 63-bit seed required")
        ceiling = selection_gradient_ceiling(root)
        if type(maximum_gradient_steps) is not int or not 1 <= maximum_gradient_steps <= ceiling:
            raise ValueError(
                f"engineering gradient-step ceiling must be between 1 and {ceiling}"
            )
        if selection_policy == "source_subject_loso":
            if v2_source is not None or v2_support is not None:
                raise ValueError(
                    "v2 source/support policies require selection_policy='fixed_preregistered_v2'"
                )
            if source_device != "cpu":
                raise ValueError(
                    "EEGNet CUDA execution requires selection_policy='fixed_preregistered_v2'"
                )
            if any(c.source.batch_size > 32 or c.support.query_batch_size > 32 for c in candidates):
                raise ValueError("engineering batch ceiling is 32 trials")
        else:
            if not isinstance(v2_source, SourceTrainingPolicyV2):
                raise ValueError(
                    "fixed_preregistered_v2 requires an explicit SourceTrainingPolicyV2"
                )
            if v2_support is not None:
                if not isinstance(v2_support, SupportPolicyV2):
                    raise ValueError("v2_support must be SupportPolicyV2 or None")
                if v2_support.lora_b_lr_multiplier != 1.0:
                    raise ValueError(
                        "v2_support.lora_b_lr_multiplier != 1.0 is invalid for EEGNet"
                    )
            if len(candidates) != 1:
                raise ValueError("fixed_preregistered_v2 requires exactly one candidate")
            if (
                v2_source.cached_frozen_features
                or v2_source.layer_decay is not None
                or v2_source.lora_b_lr_multiplier != 1.0
                or v2_source.head_learning_rate is not None
                or v2_source.attn_drop_prob != 0.0
                or v2_source.drop_path_prob != 0.0
            ):
                raise ValueError("EEGNet v2 source policy rejects LaBraM-only knobs")
            if v2_source.bn_mode == "eval" and v2_source.drop_prob > 0.0:
                raise ValueError(
                    "EEGNet bn_mode='eval' disables dropout; set drop_prob=0.0 or bn_mode='train'"
                )
            if v2_source.bn_mode == "train" and v2_source.batch_size < 2:
                raise ValueError("bn_mode='train' requires v2_source.batch_size >= 2")
            if any(c.source.batch_size > 64 or c.support.query_batch_size > 64 for c in candidates):
                raise ValueError("v2 batch ceiling is 64 trials")
            if source_device == "cuda:0":
                if operator_compute_admitted is not True:
                    raise ValueError("GPU source execution needs explicit operator admission")
                if not torch.cuda.is_available():
                    raise ValueError("CUDA source execution is unavailable")
        config: dict[str, Any] = config_snapshot(protocol_config)
        shots = validate_protocol(config, allow_frozen=allow_frozen)
        if type(shots_per_class) is not int or shots_per_class not in shots:
            raise ValueError("shots must belong to the audited protocol")
        cho_world = catalogs[0].dataset == "cho2017"
        if cho_world and profile_a_manifests:
            raise ValueError("the Cho2017 Profile A identity carries no sidecar manifests")
        # Reuse the actual anchor's complete-cohort and envelope admission contract.
        BCIAnchorManifestRunner(
            root,
            config,
            catalogs,
            selection_record,
            profile_a_manifests,
            outer_target=outer_target,
            allow_frozen=allow_frozen,
        )
        self._root = root.resolve()
        self._config = config
        self._allow_frozen = allow_frozen
        self._catalogs = {c.subject: c for c in catalogs}
        self._selection = source_selection(catalogs, target=outer_target)
        if cho_world:
            permitted_catalogs = tuple(
                self._catalogs[s] for s in self._selection.source_subjects
            )
            self._cho_inputs: _ChoInputSnapshot | None = (
                _ChoInputSnapshot(
                    self._root, config, permitted_catalogs,
                    maximum_retained_bytes=0, allow_frozen=allow_frozen,
                )
                if selection_policy == "fixed_preregistered_v2"
                else _ChoInputSnapshot(
                    self._root, config, permitted_catalogs,
                    allow_frozen=allow_frozen,
                )
            )
        else:
            self._cho_inputs = None
        self._selection_record = config_snapshot(selection_record)
        self._assets = dict(profile_a_manifests)
        self._candidates = candidates
        self._seed = seed
        self._shots = shots_per_class
        self._maximum = maximum_gradient_steps
        self._selection_policy = selection_policy
        self._v2_source = v2_source
        self._v2_support = v2_support
        self._source_device = source_device
        # Eligibility is checked before the first gradient step, including all folds.
        self._episodes = {
            name: nested_episode(c, shots=shots, protocol_sha256=config_digest(config))
            for name, c in self._catalogs.items()
        }
        if selection_policy == "source_subject_loso":
            for c in candidates:
                if any(len(v.trial_ids) < c.source.batch_size for v in catalogs):
                    raise ValueError("source batch exceeds a retained subject's trial count")
        else:
            assert v2_source is not None
            pooled_trials = sum(
                len(self._catalogs[s].trial_ids) for s in self._selection.source_subjects
            )
            if pooled_trials < v2_source.batch_size:
                raise ValueError("v2 source batch exceeds total pooled source trial count")
        self._contract: dict[str, Any] = {
            "method": "eegnet",
            "dataset": self._selection.dataset,
            "outer_target": outer_target,
            "selection": asdict(self._selection),
            "protocol_sha256": config_digest(config),
            "profile_a_manifests": self._assets,
            "candidates": [asdict(c) for c in candidates],
            "model_and_sampling_seed": seed,
            "shots_per_class": shots_per_class,
            "maximum_gradient_steps": maximum_gradient_steps,
            "source_policy": (
                "all_non_target_subjects; inner_validation_also_excluded"
                if selection_policy == "source_subject_loso"
                else "all_non_target_subjects; fixed_preregistered_no_inner_loso"
            ),
            "score": (
                "mean_subject_balanced_accuracy_exact_rational"
                if selection_policy == "source_subject_loso"
                else "none_fixed_preregistered_v2"
            ),
            "tie_break": (
                "first_in_declared_candidate_order"
                if selection_policy == "source_subject_loso"
                else "single_preregistered_candidate"
            ),
            "early_stopping": False,
            "engineering_only": True,
            "scientific_evaluation": False,
            "source": asdict(capture_source(self._root)),
            "runtime": _eegnet_runtime(source_device),
        }
        if selection_policy == "fixed_preregistered_v2":
            assert v2_source is not None
            self._contract["selection_policy"] = "fixed_preregistered_v2"
            self._contract["v2_source_policy"] = asdict(v2_source)
            self._contract["v2_support_policy"] = (
                asdict(v2_support) if v2_support is not None else None
            )
            if source_device == "cuda:0":
                self._contract["source_execution"] = {
                    "source_device": "cuda:0",
                    "support_query_device": "cpu",
                    "checkpoint_policy": "disabled",
                    "optimizer_resume": "none",
                }

    @property
    def contract(self) -> dict[str, Any]:
        return config_snapshot(self._contract)

    def _candidate(self, name: str) -> EEGNetCandidate:
        for candidate in self._candidates:
            if candidate.name == name:
                return candidate
        raise ValueError("candidate is outside the fixed roster")

    def _admit(self, steps: int) -> None:
        if steps > self._maximum:
            raise ValueError("requested work exceeds the declared gradient-step ceiling")

    def _fit(
        self, candidate: EEGNetCandidate, validation_subject: str | None
    ) -> tuple[nn.Module, dict[str, Any]]:
        from braindecode.models import EEGNet  # type: ignore[import-untyped]

        subjects = tuple(s for s in self._selection.source_subjects if s != validation_subject)
        settings = candidate.source
        n_chans = len(DATASET_CHANNELS[self._selection.dataset])
        n_outputs = len(next(iter(self._catalogs.values())).classes)
        # No global CPU/CUDA seed changes leak to the caller.
        with torch.random.fork_rng(devices=[]):
            torch.random.set_rng_state(
                torch.Generator(device="cpu").manual_seed(self._seed).get_state()
            )
            model: nn.Module = (
                EEGNet(
                    n_chans=n_chans,
                    n_outputs=n_outputs,
                    n_times=512,
                    sfreq=128,
                    final_layer_with_constraint=True,
                )
                .cpu()
                .float()
                .eval()
            )
        initial_sha = state_digest(model)
        buffers = {n: v.clone() for n, v in model.named_buffers()}
        optimizer = torch.optim.SGD(model.parameters(), lr=settings.learning_rate)
        generator = torch.Generator(device="cpu").manual_seed(self._seed)
        history: list[dict[str, Any]] = []
        identities: dict[str, Any] = {}
        for subject in subjects:
            catalog = self._catalogs[subject]
            if self._selection.dataset == "bci_iv_2a":
                data = load_bci_profile_a_subject(
                    self._root,
                    self._config,
                    catalog,
                    profile_a_manifest_sha256=self._assets[subject],
                )
            elif self._selection.dataset == "cho2017":
                data = self._load_cho(catalog)
            else:
                from evaluation.phase2_cho_profile_a import load_mmidb_profile_a_subject

                data = load_mmidb_profile_a_subject(self._root, self._config, catalog)
            identities[subject] = {
                "catalog_sha256": catalog.sha256,
                "artifact_sha256": catalog.artifact_sha256,
                "manifest_sha256": data.manifest_sha256,
                "base_config_sha256": data.base_config_sha256,
            }
            permutation = torch.randperm(len(catalog.trial_ids), generator=generator).tolist()
            for step in range(settings.steps_per_subject):
                positions = range(step * settings.batch_size, (step + 1) * settings.batch_size)
                indices = [permutation[i % len(permutation)] for i in positions]
                x = torch.from_numpy(data.signals[indices].copy()) * settings.input_scale
                y = torch.from_numpy(data.labels[indices].copy())
                optimizer.zero_grad(set_to_none=True)
                loss = nn.functional.cross_entropy(model(x), y)
                if not torch.isfinite(loss):
                    raise ValueError("nonfinite source loss")
                loss.backward()  # type: ignore[no-untyped-call]
                if any(
                    p.grad is None or not torch.isfinite(p.grad).all() for p in model.parameters()
                ):
                    raise ValueError("missing or nonfinite source gradient")
                optimizer.step()
                if any(not torch.isfinite(v).all() for v in model.state_dict().values()):
                    raise ValueError("nonfinite source model state")
                history.append(
                    {
                        "step": len(history) + 1,
                        "subject": subject,
                        "trial_ids": [catalog.trial_ids[i] for i in indices],
                        "subject_step": step + 1,
                        "iterator_wraps": ((step + 1) * settings.batch_size - 1)
                        // len(permutation),
                        "loss": float(loss.detach()),
                        "state_sha256_after": state_digest(model),
                    }
                )
            del data
        optimizer.zero_grad(set_to_none=True)
        if any(not torch.equal(v, buffers[n]) for n, v in model.named_buffers()):
            raise ValueError("source fitting changed fixed normalization buffers")
        return model, {
            "candidate": candidate.name,
            "candidate_sha256": config_digest(asdict(candidate)),
            "validation_subject": validation_subject,
            "training_subjects": subjects,
            "input_identities": identities,
            "seed": self._seed,
            "initialization": (
                f"seeded_random_installed_EEGNet_{n_chans}_{n_outputs}_512_128_constrained_linear"
            ),
            "optimizer": {"name": "SGD", "momentum": 0, "weight_decay": 0, "fresh": True},
            "settings": asdict(settings),
            "trainable_parameters": "all",
            "normalization_and_dropout": "all_modules_eval",
            "steps": history,
            "initial_state_sha256": initial_sha,
            "fitted_state_sha256": state_digest(model),
            "history_scope": "complete_for_this_bounded_fit_only",
            "engineering_only": True,
        }

    def _fold(self, candidate: EEGNetCandidate, subject: str) -> dict[str, Any]:
        model, fit = self._fit(candidate, subject)
        selector = self

        class _SelectionAnchorRunner(BCIAnchorManifestRunner):
            def _load(self, name: str) -> BCIProfileASubject:
                if self._selection.dataset == "cho2017":
                    return selector._load_cho(self._catalogs[name])
                return super()._load(name)

        runner = _SelectionAnchorRunner(
            self._root,
            self._config,
            tuple(self._catalogs.values()),
            self._selection_record,
            self._assets,
            outer_target=self._selection.target_subject,
            validation_subject=subject,
            eegnet_source=model,
            allow_frozen=self._allow_frozen,
        )
        prediction = runner.predict_validation(
            envelope("episode_manifest", self._episodes[subject].payload()),
            shots_per_class=self._shots,
            settings=candidate.support,
        )
        if prediction.source_state_sha256 != fit["fitted_state_sha256"]:
            raise ValueError("inner validation source state differs from its fit history")
        predicted = prediction.probabilities.argmax(axis=1)
        classes = prediction.probabilities.shape[1]
        confusion = np.zeros((classes, classes), dtype=np.int64)
        np.add.at(confusion, (prediction.targets, predicted), 1)
        score = (
            sum(
                (
                    Fraction(int(confusion[i, i]), int(confusion[i].sum()))
                    for i in range(classes)
                    if confusion[i].sum() > 0
                ),
                start=Fraction(),
            )
            / classes
        )
        return {
            "candidate": candidate.name,
            "validation_subject": subject,
            "source_fit": fit,
            "episode_sha256": prediction.episode_sha256,
            "support_trial_ids": prediction.support_trial_ids,
            "query_trial_ids": prediction.query_trial_ids,
            "input_identities": prediction.input_identities,
            "support_fit": prediction.fit,
            "adapted_state_sha256": prediction.fitted_state_sha256,
            "confusion_matrix": confusion.tolist(),
            "balanced_accuracy": [score.numerator, score.denominator],
        }

    def _evidence(self, payload: Mapping[str, Any]) -> SelectionEvidence:
        if self._cho_inputs is not None:
            self._cho_inputs.verify(self._config)
        if source_fingerprint(self._root) != self._contract["source"]["source_sha256"]:
            raise ValueError("source/config identity changed during execution")
        return SelectionEvidence(
            canonical_config_json(
                envelope(
                    "engineering_smoke",
                    {
                        "purpose": "bounded_eegnet_source_selection",
                        "contract": self.contract,
                        "contract_sha256": config_digest(self._contract),
                        **payload,
                    },
                )
            )
        )

    def _load_cho(self, catalog: TrialCatalog) -> BCIProfileASubject:
        if self._cho_inputs is None:
            return load_cho_profile_a_subject(
                self._root,
                self._config,
                catalog,
                allow_frozen=self._allow_frozen,
            )
        return self._cho_inputs.load(self._config, catalog)

    def _fit_v2(self, candidate: EEGNetCandidate) -> tuple[nn.Module, dict[str, Any]]:
        from braindecode.models import EEGNet

        assert self._v2_source is not None
        policy = self._v2_source
        subjects = self._selection.source_subjects
        settings = candidate.source
        n_chans = len(DATASET_CHANNELS[self._selection.dataset])
        n_outputs = len(next(iter(self._catalogs.values())).classes)
        cuda = self._source_device == "cuda:0"
        if cuda:
            source_execution_guard(self._root, cuda=True)

        with torch.random.fork_rng(devices=[]):
            torch.random.set_rng_state(
                torch.Generator(device="cpu").manual_seed(self._seed).get_state()
            )
            model: nn.Module = (
                EEGNet(
                    n_chans=n_chans,
                    n_outputs=n_outputs,
                    n_times=512,
                    sfreq=128,
                    drop_prob=policy.drop_prob,
                    final_layer_with_constraint=True,
                )
                .cpu()
                .float()
                .eval()
            )
        actual_dropout_probs = {
            name: float(module.p)
            for name, module in model.named_modules()
            if isinstance(module, nn.Dropout)
        }
        initial_sha = state_digest(model)
        initial_bn_tracked = {
            n: int(v.item())
            for n, v in model.named_buffers()
            if n.endswith(".num_batches_tracked") or n == "num_batches_tracked"
        }
        non_bn_buffers = {
            n: v.clone()
            for n, v in model.named_buffers()
            if not (policy.bn_mode == "train" and is_bn_buffer(n))
        }

        total_trials = sum(len(self._catalogs[s].trial_ids) for s in subjects)
        n_full, rem = divmod(total_trials, policy.batch_size)
        min_tail = 2 if policy.bn_mode == "train" else 1
        steps_per_epoch = n_full + (1 if rem >= min_tail else 0)
        total_steps = policy.epochs * steps_per_epoch
        self._admit(total_steps)

        needed_bytes = total_trials * n_chans * 512 * 4 + total_trials * 8
        stage_on_cuda = cuda and torch.cuda.mem_get_info(0)[0] >= needed_bytes + 3 * 1024**3
        stage_device = self._source_device if stage_on_cuda else "cpu"
        signals_store: torch.Tensor | None = None
        labels_store: torch.Tensor | None = None
        optimizer: torch.optim.Optimizer | None = None
        x: torch.Tensor | None = None
        y: torch.Tensor | None = None
        idx_dev: torch.Tensor | None = None
        loss: torch.Tensor | None = None
        identities: dict[str, Any] = {}
        epoch_summaries: list[dict[str, Any]] = []
        global_step = 0
        try:
            signals_store = torch.empty(
                (total_trials, n_chans, 512), dtype=torch.float32, device=stage_device
            )
            labels_store = torch.empty((total_trials,), dtype=torch.long, device=stage_device)
            offset = 0
            for subject in subjects:
                catalog = self._catalogs[subject]
                if self._selection.dataset == "bci_iv_2a":
                    data = load_bci_profile_a_subject(
                        self._root,
                        self._config,
                        catalog,
                        profile_a_manifest_sha256=self._assets[subject],
                    )
                elif self._selection.dataset == "cho2017":
                    data = self._load_cho(catalog)
                else:
                    from evaluation.phase2_cho_profile_a import load_mmidb_profile_a_subject

                    data = load_mmidb_profile_a_subject(self._root, self._config, catalog)
                identities[subject] = {
                    "catalog_sha256": catalog.sha256,
                    "artifact_sha256": catalog.artifact_sha256,
                    "manifest_sha256": data.manifest_sha256,
                    "base_config_sha256": data.base_config_sha256,
                }
                n_subj = len(catalog.trial_ids)
                signals_store[offset : offset + n_subj].copy_(
                    torch.from_numpy(data.signals), non_blocking=False
                )
                labels_store[offset : offset + n_subj].copy_(
                    torch.from_numpy(data.labels), non_blocking=False
                )
                offset += n_subj
                del data
            if offset != total_trials:
                raise ValueError("pooled source trial count mismatch")

            generator = torch.Generator(device="cpu").manual_seed(self._seed)
            with (
                torch.random.fork_rng(devices=[0] if cuda else []),
                deterministic_cuda_context(self._seed, cuda=cuda),
            ):
                fit_runtime = _eegnet_runtime(self._source_device)
                model.to(self._source_device)
                model.requires_grad_(True)
                if policy.bn_mode == "train":
                    model.train()
                else:
                    model.eval()
                groups = build_adamw_param_groups(
                    model,
                    base_lr=policy.learning_rate,
                    weight_decay=policy.weight_decay,
                )
                optimizer = torch.optim.AdamW(groups, betas=policy.betas)
                trainable = [p for p in model.parameters() if p.requires_grad]
                for epoch in range(policy.epochs):
                    if cuda:
                        source_execution_guard(self._root, cuda=True)
                    perm = torch.randperm(total_trials, generator=generator)
                    epoch_loss_sum = 0.0
                    epoch_steps = 0
                    epoch_trials = 0
                    last_mult = 1.0
                    for start in range(0, total_trials, policy.batch_size):
                        idx = perm[start : start + policy.batch_size]
                        if len(idx) < min_tail:
                            continue
                        if stage_on_cuda:
                            idx_dev = idx.to(self._source_device)
                            x = signals_store.index_select(0, idx_dev) * settings.input_scale
                            y = labels_store.index_select(0, idx_dev)
                        else:
                            x = (signals_store[idx] * settings.input_scale).to(self._source_device)
                            y = labels_store[idx].to(self._source_device)
                        last_mult = cosine_warmup_lr_multiplier(
                            global_step,
                            total_steps,
                            warmup_fraction=policy.warmup_fraction,
                            min_lr_ratio=policy.min_lr_ratio,
                        )
                        apply_lr_multiplier(optimizer, last_mult)
                        optimizer.zero_grad(set_to_none=True)
                        loss = nn.functional.cross_entropy(
                            model(x), y, label_smoothing=policy.label_smoothing
                        )
                        if not torch.isfinite(loss):
                            raise ValueError("nonfinite source loss")
                        loss.backward()  # type: ignore[no-untyped-call]
                        if any(
                            p.grad is None or not torch.isfinite(p.grad).all() for p in trainable
                        ):
                            raise ValueError("missing or nonfinite source gradient")
                        if policy.grad_clip_norm is not None:
                            torch.nn.utils.clip_grad_norm_(
                                trainable, max_norm=policy.grad_clip_norm
                            )
                        optimizer.step()
                        epoch_loss_sum += float(loss.detach())
                        epoch_steps += 1
                        epoch_trials += int(len(idx))
                        global_step += 1
                    if cuda:
                        torch.cuda.synchronize(0)
                    if any(not torch.isfinite(v).all() for v in model.state_dict().values()):
                        raise ValueError("nonfinite source model state")
                    epoch_summaries.append(
                        {
                            "epoch": epoch + 1,
                            "steps": epoch_steps,
                            "trials_seen": epoch_trials,
                            "mean_loss": epoch_loss_sum / max(1, epoch_steps),
                            "final_lr_multiplier": last_mult,
                            "state_sha256_after": state_digest(model),
                        }
                    )
                optimizer.zero_grad(set_to_none=True)
        finally:
            if optimizer is not None:
                optimizer.state.clear()
            model.cpu().float().eval()
            del optimizer, loss, x, y, idx_dev, signals_store, labels_store
            if cuda:
                torch.cuda.empty_cache()

        if global_step != total_steps:
            raise ValueError("v2 source fit step count mismatch")
        if any(
            not torch.equal(v, non_bn_buffers[n])
            for n, v in model.named_buffers()
            if n in non_bn_buffers
        ):
            raise ValueError("source fitting changed non-BN fixed buffers")
        bn_tracked_map = {
            n: int(v.item())
            for n, v in model.named_buffers()
            if n.endswith(".num_batches_tracked") or n == "num_batches_tracked"
        }
        bn_tracked = list(bn_tracked_map.values())
        if policy.bn_mode == "train" and bn_tracked_map and any(
            bn_tracked_map[n] != initial_bn_tracked[n] + global_step
            for n in bn_tracked_map
        ):
            raise ValueError(
                "bn_mode='train' BatchNorm num_batches_tracked delta differs from global_step"
            )
        return model, {
            "candidate": candidate.name,
            "candidate_sha256": config_digest(asdict(candidate)),
            "selection_policy": "fixed_preregistered_v2",
            "validation_subject": None,
            "training_subjects": subjects,
            "input_identities": identities,
            "seed": self._seed,
            "initialization": (
                f"seeded_random_installed_EEGNet_{n_chans}_{n_outputs}_512_128_constrained_linear"
            ),
            "optimizer": {
                "name": "AdamW",
                "learning_rate": policy.learning_rate,
                "weight_decay": policy.weight_decay,
                "betas": list(policy.betas),
                "fresh": True,
            },
            "settings": asdict(settings),
            "v2_source_policy": asdict(policy),
            "trainable_parameters": "all",
            "normalization_and_dropout": (
                "all_modules_train_bn_updated"
                if policy.bn_mode == "train"
                else "all_modules_eval"
            ),
            "actual_dropout_probs": actual_dropout_probs,
            "batchnorm_num_batches_tracked": bn_tracked,
            "deterministic_cuda_enforced": cuda,
            "fit_runtime": fit_runtime,
            "total_steps": global_step,
            "epoch_summaries": epoch_summaries,
            "steps": [],
            "initial_state_sha256": initial_sha,
            "fitted_state_sha256": state_digest(model),
            "history_scope": "epoch_boundary_summaries_v2",
            "engineering_only": True,
        }

    def run_fold(self, *, candidate_name: str, validation_subject: str) -> SelectionEvidence:
        """One diagnostic fold; explicitly incomplete, never carries a selected candidate."""
        if self._selection_policy == "fixed_preregistered_v2":
            raise ValueError("run_fold is unavailable under fixed_preregistered_v2")
        candidate = self._candidate(candidate_name)
        if validation_subject not in self._selection.source_subjects:
            raise ValueError("validation must be a source subject, never the outer target")
        sources = len(self._selection.source_subjects)
        self._admit(
            (sources - 1) * candidate.source.steps_per_subject + candidate.support.steps
        )
        fold = self._fold(candidate, validation_subject)
        return self._evidence({"complete": False, "folds": [fold], "selected_candidate": None})

    def run_selection(self) -> SelectedEEGNet:
        """Complete every candidate/fold, then fit the winner afresh on all sources.

        Under selection_policy='fixed_preregistered_v2', fits the single preregistered
        candidate once across all non-target source subjects with no inner LOSO.
        No partial-result import or resume exists. Failure returns no winner or final
        fit. Returned evidence can be persisted atomically without overwriting history.
        The returned model is mutable; its recorded state digest must be checked on reuse.
        """
        if self._selection_policy == "fixed_preregistered_v2":
            winner = self._candidates[0]
            model, final_fit = self._fit_v2(winner)
            return SelectedEEGNet(
                model,
                self._evidence(
                    {
                        "complete": True,
                        "folds": [],
                        "selected_candidate": winner.name,
                        "scores": [],
                        "final_source_fit": final_fit,
                        "outer_target_predictions_performed": False,
                    }
                ),
            )
        sources = len(self._selection.source_subjects)
        inner = len(self._selection.inner_folds)
        upper_bound = sum(
            inner * ((sources - 1) * c.source.steps_per_subject + c.support.steps)
            for c in self._candidates
        ) + sources * max(c.source.steps_per_subject for c in self._candidates)
        self._admit(upper_bound)
        folds = [
            self._fold(c, fold.validation_subject)
            for c in self._candidates
            for fold in self._selection.inner_folds
        ]
        scores = []
        for candidate in self._candidates:
            scores.append(
                sum(
                    (
                        Fraction(*f["balanced_accuracy"])
                        for f in folds
                        if f["candidate"] == candidate.name
                    ),
                    start=Fraction(),
                )
                / len(self._selection.inner_folds)
            )
        winner = self._candidates[max(range(len(scores)), key=lambda i: scores[i])]
        model, final_fit = self._fit(winner, None)
        return SelectedEEGNet(
            model,
            self._evidence(
                {
                    "complete": True,
                    "folds": folds,
                    "selected_candidate": winner.name,
                    "scores": [
                        {
                            "candidate": c.name,
                            "mean_balanced_accuracy": [s.numerator, s.denominator],
                        }
                        for c, s in zip(self._candidates, scores, strict=True)
                    ],
                    "final_source_fit": final_fit,
                    "outer_target_predictions_performed": False,
                }
            ),
        )
