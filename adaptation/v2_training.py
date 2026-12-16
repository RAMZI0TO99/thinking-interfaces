"""Phase II v2 additive training, regularization, and calibration primitives.

Provides strictly validated, deterministic AdamW/LLRD/LoRA+/L2-SP/BN-mode/cached-feature
helpers used by opt-in v2 Phase II source and support selectors. Legacy v1 SGD paths
and v1 config_digest(asdict(...)) contracts remain untouched.
"""

from __future__ import annotations

import math
import os
import re
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from fractions import Fraction
from typing import Any, Literal

import numpy as np
import torch
from numpy.typing import NDArray
from torch import nn

from encoder.labram import LaBraMClassifier

_BLOCK_INDEX_RE = re.compile(r"^backbone\.blocks\.(\d+)\.")
_BN_BUFFER_SUFFIXES = (".running_mean", ".running_var", ".num_batches_tracked")


def _is_real_number(value: object) -> bool:
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(float(value))
    )


def _is_strict_int(value: object) -> bool:
    return type(value) is int


def is_bn_buffer(name: str) -> bool:
    """Return True iff the state_dict / named_buffers key is a BatchNorm running buffer."""
    return name.endswith(_BN_BUFFER_SUFFIXES) or name in (
        "running_mean",
        "running_var",
        "num_batches_tracked",
    )


def is_no_weight_decay_param(name: str, param: torch.Tensor) -> bool:
    """Zero weight decay for 1D tensors, biases, embeddings, and normalization layers."""
    if param.ndim <= 1:
        return True
    lowered = name.lower()
    if lowered.endswith(".bias") or lowered == "bias":
        return True
    return any(
        token in lowered
        for token in (
            "cls_token",
            "pos_embed",
            "position_embedding",
            "time_embed",
            "temporal_embedding",
            "norm",
        )
    )


def labram_layer_id(name: str, num_blocks: int) -> int:
    """Assign depth layer id for LaBraM LLRD (0=patch/embed, 1..N=blocks, N+1=head/norm)."""
    if not _is_strict_int(num_blocks) or num_blocks < 1:
        raise ValueError("num_blocks must be a positive integer")
    if name.startswith("head.") or name.startswith("backbone.norm.") or name.startswith(
        "backbone.fc_norm."
    ):
        return num_blocks + 1
    match = _BLOCK_INDEX_RE.match(name)
    if match is not None:
        block_index = int(match.group(1))
        if not 0 <= block_index < num_blocks:
            raise ValueError(f"block index {block_index} outside 0..{num_blocks - 1}")
        return block_index + 1
    return 0


@dataclass(frozen=True, slots=True)
class SourceTrainingPolicyV2:
    """Typed, immutable v2 source training policy (opt-in; never mutates v1 defaults)."""

    optimizer: Literal["adamw"] = "adamw"
    epochs: int = 5
    batch_size: int = 32
    learning_rate: float = 3e-4
    head_learning_rate: float | None = None
    weight_decay: float = 0.05
    betas: tuple[float, float] = (0.9, 0.999)
    warmup_fraction: float = 0.1
    min_lr_ratio: float = 0.01
    label_smoothing: float = 0.1
    grad_clip_norm: float | None = 1.0
    layer_decay: float | None = None
    lora_b_lr_multiplier: float = 1.0
    drop_prob: float = 0.0
    attn_drop_prob: float = 0.0
    drop_path_prob: float = 0.0
    bn_mode: Literal["eval", "train"] = "eval"
    cached_frozen_features: bool = False
    extraction_batch_size: int = 32

    def __post_init__(self) -> None:
        if self.optimizer != "adamw":
            raise ValueError("v2 source policy requires optimizer='adamw'")
        if not _is_strict_int(self.epochs) or self.epochs < 1:
            raise ValueError("epochs must be a positive integer")
        if not _is_strict_int(self.batch_size) or not 1 <= self.batch_size <= 64:
            raise ValueError("v2 source batch_size must be an integer in 1..64")
        if not _is_real_number(self.learning_rate) or self.learning_rate <= 0:
            raise ValueError("learning_rate must be positive and finite")
        if self.head_learning_rate is not None and (
            not _is_real_number(self.head_learning_rate) or self.head_learning_rate <= 0
        ):
            raise ValueError("head_learning_rate must be positive and finite when set")
        if not _is_real_number(self.weight_decay) or self.weight_decay < 0:
            raise ValueError("weight_decay must be nonnegative and finite")
        if (
            type(self.betas) is not tuple
            or len(self.betas) != 2
            or any(not _is_real_number(b) or not 0.0 <= float(b) < 1.0 for b in self.betas)
        ):
            raise ValueError("betas must be a 2-tuple of finite floats in [0, 1)")
        if not _is_real_number(self.warmup_fraction) or not 0.0 <= self.warmup_fraction < 1.0:
            raise ValueError("warmup_fraction must be in [0, 1)")
        if not _is_real_number(self.min_lr_ratio) or not 0.0 <= self.min_lr_ratio <= 1.0:
            raise ValueError("min_lr_ratio must be in [0, 1]")
        if not _is_real_number(self.label_smoothing) or not 0.0 <= self.label_smoothing < 1.0:
            raise ValueError("label_smoothing must be in [0, 1)")
        if self.grad_clip_norm is not None and (
            not _is_real_number(self.grad_clip_norm) or self.grad_clip_norm <= 0
        ):
            raise ValueError("grad_clip_norm must be positive and finite when set")
        if self.layer_decay is not None and (
            not _is_real_number(self.layer_decay) or not 0.0 < self.layer_decay <= 1.0
        ):
            raise ValueError("layer_decay must be in (0, 1] when set")
        if not _is_real_number(self.lora_b_lr_multiplier) or self.lora_b_lr_multiplier <= 0:
            raise ValueError("lora_b_lr_multiplier must be positive and finite")
        for rate_name, rate in (
            ("drop_prob", self.drop_prob),
            ("attn_drop_prob", self.attn_drop_prob),
            ("drop_path_prob", self.drop_path_prob),
        ):
            if not _is_real_number(rate) or not 0.0 <= rate < 1.0:
                raise ValueError(f"{rate_name} must be finite in [0, 1)")
        if self.bn_mode not in ("eval", "train"):
            raise ValueError("bn_mode must be 'eval' or 'train'")
        if type(self.cached_frozen_features) is not bool:
            raise ValueError("cached_frozen_features must be a bool")
        if (
            not _is_strict_int(self.extraction_batch_size)
            or not 1 <= self.extraction_batch_size <= 64
        ):
            raise ValueError("extraction_batch_size must be an integer in 1..64")
        if self.cached_frozen_features and any(
            rate != 0.0 for rate in (self.drop_prob, self.attn_drop_prob, self.drop_path_prob)
        ):
            raise ValueError("cached_frozen_features requires all dropout rates == 0.0")


@dataclass(frozen=True, slots=True)
class SupportPolicyV2:
    """Typed, immutable v2 target-support adaptation policy."""

    optimizer: Literal["adamw", "sgd"] = "adamw"
    steps: int = 10
    learning_rate: float = 3e-4
    weight_decay: float = 0.0
    betas: tuple[float, float] = (0.9, 0.999)
    label_smoothing: float = 0.1
    l2_sp_lambda: float = 0.05
    grad_clip_norm: float | None = 1.0
    lora_b_lr_multiplier: float = 1.0
    support_scope: Literal["all", "head_only"] = "all"
    query_batch_size: int = 32

    def __post_init__(self) -> None:
        if self.optimizer not in ("adamw", "sgd"):
            raise ValueError("v2 support optimizer must be 'adamw' or 'sgd'")
        if not _is_strict_int(self.steps) or self.steps < 1:
            raise ValueError("v2 support steps must be a positive integer")
        if not _is_real_number(self.learning_rate) or self.learning_rate <= 0:
            raise ValueError("v2 support learning_rate must be positive and finite")
        if not _is_real_number(self.weight_decay) or self.weight_decay < 0:
            raise ValueError("v2 support weight_decay must be nonnegative and finite")
        if (
            type(self.betas) is not tuple
            or len(self.betas) != 2
            or any(not _is_real_number(b) or not 0.0 <= float(b) < 1.0 for b in self.betas)
        ):
            raise ValueError("v2 support betas must be a 2-tuple of finite floats in [0, 1)")
        if not _is_real_number(self.label_smoothing) or not 0.0 <= self.label_smoothing < 1.0:
            raise ValueError("v2 support label_smoothing must be in [0, 1)")
        if not _is_real_number(self.l2_sp_lambda) or self.l2_sp_lambda < 0:
            raise ValueError("v2 support l2_sp_lambda must be nonnegative and finite")
        if self.grad_clip_norm is not None and (
            not _is_real_number(self.grad_clip_norm) or self.grad_clip_norm <= 0
        ):
            raise ValueError("v2 support grad_clip_norm must be positive and finite when set")
        if not _is_real_number(self.lora_b_lr_multiplier) or self.lora_b_lr_multiplier <= 0:
            raise ValueError("v2 support lora_b_lr_multiplier must be positive and finite")
        if self.support_scope not in ("all", "head_only"):
            raise ValueError("v2 support_scope must be 'all' or 'head_only'")
        if not _is_strict_int(self.query_batch_size) or self.query_batch_size < 1:
            raise ValueError("v2 support query_batch_size must be a positive integer")


def build_adamw_param_groups(
    model: nn.Module,
    *,
    base_lr: float,
    head_lr: float | None = None,
    weight_decay: float = 0.05,
    layer_decay: float | None = None,
    lora_b_lr_multiplier: float = 1.0,
    num_blocks: int = 12,
) -> list[dict[str, Any]]:
    """Build deterministic optimizer param groups with zero-WD, LLRD, and LoRA+ B-LR."""
    if not _is_real_number(base_lr) or float(base_lr) <= 0.0:
        raise ValueError("base_lr must be positive and finite")
    if head_lr is not None and (not _is_real_number(head_lr) or float(head_lr) <= 0.0):
        raise ValueError("head_lr must be positive and finite when set")
    if not _is_real_number(weight_decay) or float(weight_decay) < 0.0:
        raise ValueError("weight_decay must be nonnegative and finite")
    if layer_decay is not None and (
        not _is_real_number(layer_decay) or not 0.0 < float(layer_decay) <= 1.0
    ):
        raise ValueError("layer_decay must be finite in (0, 1] when set")
    if not _is_real_number(lora_b_lr_multiplier) or float(lora_b_lr_multiplier) <= 0.0:
        raise ValueError("lora_b_lr_multiplier must be positive and finite")
    if not _is_strict_int(num_blocks) or num_blocks < 1:
        raise ValueError("num_blocks must be a positive integer")
    grouped: dict[tuple[float, float], list[nn.Parameter]] = {}
    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue
        wd = 0.0 if is_no_weight_decay_param(name, param) else float(weight_decay)
        if name.startswith("head.") and head_lr is not None:
            lr = float(head_lr)
        else:
            if layer_decay is not None:
                layer_id = labram_layer_id(name, num_blocks)
                lr = float(base_lr) * (float(layer_decay) ** (num_blocks + 1 - layer_id))
            else:
                lr = float(base_lr)
            if name.endswith(".lora_b") or ".lora_b" in name:
                lr *= float(lora_b_lr_multiplier)
        grouped.setdefault((lr, wd), []).append(param)
    if not grouped:
        raise ValueError("no trainable parameters available for optimizer")
    return [
        {"params": params, "lr": lr, "base_lr": lr, "weight_decay": wd}
        for (lr, wd), params in grouped.items()
    ]


def cosine_warmup_lr_multiplier(
    step: int,
    total_steps: int,
    *,
    warmup_fraction: float,
    min_lr_ratio: float,
) -> float:
    """Linear warmup from 1/warmup_steps -> 1.0 followed by cosine decay -> min_lr_ratio."""
    if not _is_strict_int(step) or not _is_strict_int(total_steps) or total_steps < 1:
        raise ValueError("step and positive total_steps integers required")
    if not 0 <= step < total_steps:
        raise ValueError("step must satisfy 0 <= step < total_steps")
    if not _is_real_number(warmup_fraction) or not 0.0 <= float(warmup_fraction) < 1.0:
        raise ValueError("warmup_fraction must be finite in [0, 1)")
    if not _is_real_number(min_lr_ratio) or not 0.0 <= float(min_lr_ratio) <= 1.0:
        raise ValueError("min_lr_ratio must be finite in [0, 1]")
    warmup_steps = int(round(total_steps * warmup_fraction))
    if warmup_steps > 0 and step < warmup_steps:
        return float(step + 1) / float(warmup_steps)
    denom = max(1, total_steps - warmup_steps)
    progress = min(1.0, max(0.0, float(step - warmup_steps) / float(denom)))
    cosine = 0.5 * (1.0 + math.cos(math.pi * progress))
    return float(min_lr_ratio) + (1.0 - float(min_lr_ratio)) * cosine


def apply_lr_multiplier(optimizer: torch.optim.Optimizer, multiplier: float) -> None:
    """Scale each param group's lr from its immutable base_lr."""
    if not _is_real_number(multiplier) or multiplier < 0.0:
        raise ValueError("lr multiplier must be nonnegative and finite")
    for group in optimizer.param_groups:
        base_lr = float(group.get("base_lr", group["lr"]))
        group["base_lr"] = base_lr
        group["lr"] = base_lr * float(multiplier)


def l2_sp_penalty(
    model: nn.Module,
    anchor_params: Mapping[str, torch.Tensor],
    *,
    l2_sp_lambda: float,
) -> torch.Tensor:
    """Compute exact 0.5 * lambda * sum(||theta - theta_0||_2^2) over trainable params."""
    if not _is_real_number(l2_sp_lambda) or l2_sp_lambda < 0:
        raise ValueError("l2_sp_lambda must be nonnegative and finite")
    first = next(model.parameters())
    zero = torch.zeros((), device=first.device, dtype=first.dtype)
    if l2_sp_lambda == 0.0:
        return zero
    penalty = zero
    for name, param in model.named_parameters():
        if not param.requires_grad:
            continue
        if name not in anchor_params:
            raise ValueError(f"missing L2-SP anchor tensor for {name}")
        anchor = anchor_params[name]
        if anchor.device != param.device or anchor.dtype != param.dtype:
            anchor = anchor.to(device=param.device, dtype=param.dtype)
        diff = param - anchor
        penalty = penalty + torch.sum(diff * diff)
    return 0.5 * float(l2_sp_lambda) * penalty


def set_labram_dropout_rates(
    model: LaBraMClassifier,
    *,
    drop_prob: float,
    attn_drop_prob: float,
    drop_path_prob: float,
) -> tuple[int, int]:
    """Apply dropout and stochastic-depth DropPath probabilities on a cloned LaBraM backbone."""
    if not isinstance(model, LaBraMClassifier):
        raise ValueError("LaBraMClassifier required for dropout configuration")
    for rate_name, rate in (
        ("drop_prob", drop_prob),
        ("attn_drop_prob", attn_drop_prob),
        ("drop_path_prob", drop_path_prob),
    ):
        if not _is_real_number(rate) or not 0.0 <= float(rate) < 1.0:
            raise ValueError(f"{rate_name} must be finite in [0, 1)")
    dropout_count = 0
    for name, module in model.backbone.named_modules():
        if isinstance(module, nn.Dropout):
            module.p = float(attn_drop_prob if "attn_drop" in name else drop_prob)
            dropout_count += 1
    from braindecode.models.labram import DropPath  # type: ignore[import-untyped]

    blocks = model.backbone.blocks
    drop_path_count = 0
    if len(blocks) > 0:
        if float(drop_path_prob) > 0.0:
            rates = (
                [float(drop_path_prob)]
                if len(blocks) == 1
                else [float(x) for x in torch.linspace(0.0, float(drop_path_prob), len(blocks))]
            )
            for block, rate in zip(blocks, rates, strict=True):
                if rate > 0.0:
                    block.drop_path = DropPath(drop_prob=rate)
                    drop_path_count += 1
                else:
                    block.drop_path = nn.Identity()
        else:
            for block in blocks:
                block.drop_path = nn.Identity()
    return dropout_count, drop_path_count


def configure_deterministic_cuda(
    seed: int, *, cuda: bool = True, strict_algorithms: bool = False
) -> None:
    """Enforce deterministic CPU/CUDA seeds and FP32 cuDNN (TF32 disabled)."""
    if not _is_strict_int(seed) or not 0 <= seed < 2**63:
        raise ValueError("nonnegative 63-bit integer seed required")
    torch.random.set_rng_state(torch.Generator(device="cpu").manual_seed(seed).get_state())
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    torch.backends.cudnn.deterministic = True
    torch.backends.cudnn.benchmark = False
    has_cublas = os.environ.get("CUBLAS_WORKSPACE_CONFIG") in (":4096:8", ":16:8")
    if strict_algorithms or not cuda or has_cublas:
        torch.use_deterministic_algorithms(True)
    if cuda and torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


@contextmanager
def deterministic_cuda_context(
    seed: int, *, cuda: bool, strict_algorithms: bool = False
) -> Iterator[None]:
    """Scoped deterministic RNG + execution flags that always restore caller global state."""
    prev_matmul_tf32 = torch.backends.cuda.matmul.allow_tf32
    prev_cudnn_tf32 = torch.backends.cudnn.allow_tf32
    prev_cudnn_det = torch.backends.cudnn.deterministic
    prev_cudnn_bench = torch.backends.cudnn.benchmark
    prev_det_alg = torch.are_deterministic_algorithms_enabled()
    prev_warn_only = torch.is_deterministic_algorithms_warn_only_enabled()
    devices = [0] if cuda and torch.cuda.is_available() else []
    with torch.random.fork_rng(devices=devices):
        try:
            configure_deterministic_cuda(seed, cuda=cuda, strict_algorithms=strict_algorithms)
            yield
        finally:
            torch.backends.cuda.matmul.allow_tf32 = prev_matmul_tf32
            torch.backends.cudnn.allow_tf32 = prev_cudnn_tf32
            torch.backends.cudnn.deterministic = prev_cudnn_det
            torch.backends.cudnn.benchmark = prev_cudnn_bench
            torch.use_deterministic_algorithms(prev_det_alg, warn_only=prev_warn_only)


def extract_frozen_labram_cls_tokens(
    model: LaBraMClassifier,
    signals: torch.Tensor,
    *,
    batch_size: int,
    device: str,
) -> torch.Tensor:
    """Extract frozen LaBraM cls_token features in eval() + inference_mode() at fixed batch_size."""
    if not isinstance(model, LaBraMClassifier):
        raise ValueError("LaBraMClassifier required for frozen feature extraction")
    if model.backbone.fc_norm is not None:
        raise ValueError("frozen cls_token cache requires backbone.fc_norm is None")
    if not _is_strict_int(batch_size) or batch_size < 1:
        raise ValueError("positive integer extraction batch_size required")
    if signals.ndim != 3 or signals.shape[0] < 1 or signals.shape[1] != len(model.channel_names):
        raise ValueError("nonempty signals matching LaBraM (N, C, T) shape required")
    model.eval()
    chunks: list[torch.Tensor] = []
    ch_names = list(model.channel_names)
    with torch.inference_mode():
        for start in range(0, len(signals), batch_size):
            batch = signals[start : start + batch_size].to(device=device, dtype=torch.float32)
            feats = model.backbone(batch, ch_names=ch_names, return_features=True)["cls_token"]
            if not torch.isfinite(feats).all():
                raise ValueError("nonfinite frozen LaBraM features")
            chunks.append(feats.detach().cpu().clone())
    return torch.cat(chunks, dim=0)


def compute_query_calibration_metrics(
    probabilities: NDArray[np.floating[Any]],
    targets: NDArray[np.integer[Any]],
    *,
    bins: int = 10,
) -> dict[str, Any]:
    """Compute exact-rational BA, confusion matrix, 10-bin ECE, Cohen's kappa, and collapse."""
    if not _is_strict_int(bins) or bins != 10:
        raise ValueError("compute_query_calibration_metrics requires bins == 10 for ece_10bin")
    raw_probs = np.asarray(probabilities)
    raw_targets = np.asarray(targets)
    if (
        raw_probs.dtype == np.bool_
        or not (
            np.issubdtype(raw_probs.dtype, np.floating)
            or np.issubdtype(raw_probs.dtype, np.integer)
        )
        or raw_targets.dtype == np.bool_
        or not np.issubdtype(raw_targets.dtype, np.integer)
    ):
        raise ValueError("real numeric probabilities and non-boolean integer targets required")
    probs = raw_probs.astype(np.float64, copy=False)
    y_true = raw_targets.astype(np.int64, copy=False)
    if (
        probs.ndim != 2
        or probs.shape[0] < 1
        or probs.shape[1] < 2
        or y_true.shape != (probs.shape[0],)
        or not np.isfinite(probs).all()
        or bool(np.any(probs < -1e-6))
        or bool(np.any(probs > 1.0 + 1e-6))
        or not bool(np.allclose(probs.sum(axis=1), 1.0, atol=1e-4))
    ):
        raise ValueError(
            "normalized finite 2D probabilities and matching 1D integer targets required"
        )
    n_samples, n_classes = probs.shape
    if np.any(y_true < 0) or np.any(y_true >= n_classes):
        raise ValueError("target labels out of class range")
    y_pred = probs.argmax(axis=1)
    confusion = np.zeros((n_classes, n_classes), dtype=np.int64)
    np.add.at(confusion, (y_true, y_pred), 1)
    present_classes = [i for i in range(n_classes) if int(confusion[i].sum()) > 0]
    if not present_classes:
        raise ValueError("confusion matrix has no present classes")
    ba_exact = (
        sum(
            (Fraction(int(confusion[i, i]), int(confusion[i].sum())) for i in present_classes),
            start=Fraction(),
        )
        / len(present_classes)
    )
    # 10-bin Expected Calibration Error using max predicted probability & exact argmax correctness.
    confidences = np.clip(probs[np.arange(n_samples), y_pred], 0.0, 1.0)
    correctness = (y_pred == y_true).astype(np.float64)
    ece = 0.0
    edges = np.linspace(0.0, 1.0, bins + 1)
    for idx in range(bins):
        lo, hi = float(edges[idx]), float(edges[idx + 1])
        mask = (confidences >= lo) & (confidences <= hi) if idx == 0 else (
            (confidences > lo) & (confidences <= hi)
        )
        count = int(mask.sum())
        if count > 0:
            ece += (count / n_samples) * abs(
                float(correctness[mask].mean()) - float(confidences[mask].mean())
            )
    # Cohen's kappa (multiclass/binary exact from confusion matrix).
    p_obs = float(np.trace(confusion)) / float(n_samples)
    row_sums = confusion.sum(axis=1).astype(np.float64)
    col_sums = confusion.sum(axis=0).astype(np.float64)
    p_exp = float(np.dot(row_sums, col_sums)) / float(n_samples * n_samples)
    kappa = 0.0 if abs(1.0 - p_exp) < 1e-12 else (p_obs - p_exp) / (1.0 - p_exp)
    pred_counts = [int(col_sums[c]) for c in range(n_classes)]
    collapsed = sum(count > 0 for count in pred_counts) <= 1
    result: dict[str, Any] = {
        "confusion_matrix": confusion.tolist(),
        "balanced_accuracy": [ba_exact.numerator, ba_exact.denominator],
        "balanced_accuracy_float": float(ba_exact),
        "ece_10bin": float(ece),
        "cohen_kappa": float(kappa),
        "pred_class_counts": pred_counts,
        "single_class_collapsed": bool(collapsed),
    }
    if n_classes == 2:
        result["pred_class_0_count"] = pred_counts[0]
        result["pred_class_1_count"] = pred_counts[1]
    return result
