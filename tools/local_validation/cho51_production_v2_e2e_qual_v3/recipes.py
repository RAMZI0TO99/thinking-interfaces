"""Locked Phase II v2 method configurations for excluded-dev subject_01 E2E qualification (v3).

Pure Python definitions (no torch import at module top-level) grounded in audited
Pilots #1-#3 (E112, E116, E117). Strictly locked to permanently excluded development
subject_01, seed 11, 5-shot, engineering_only=True, scientific_evaluation=False.
"""

from __future__ import annotations

from typing import Any

EXCLUDED_DEV_TARGET = "subject_01"
QUAL_SEED = 11
QUAL_SHOTS = 5
QUAL_METHODS: tuple[str, ...] = (
    "eegnet",
    "labram_linear",
    "labram_lora",
    "labram_full",
)
ALL_QKV_12: tuple[str, ...] = tuple(
    f"backbone.blocks.{i}.attn.qkv" for i in range(12)
)
WEIGHTS_FORMATS: dict[str, str] = {
    "eegnet": "full_v1",
    "labram_linear": "sparse_frozen_init_v2",
    "labram_lora": "sparse_frozen_init_v2",
    "labram_full": "full_v1",
}

EXPLICIT_NON_CLAIMS: dict[str, Any] = {
    "engineering_only": True,
    "scientific_evaluation": False,
    "experiment_freeze_signed": False,
    "accepted_final_scientific_cells": "0/1020",
    "outer_scientific_targets_evaluated": [],
    "bd1_h0_status": "H0_NOT_ESTABLISHED",
    "bd1_e1_status": "E1 REFUSED_UNADMITTED",
    "bd1_p_status": "P disabled",
    "bd1_bootstrap004": "FAILED_UNRELEASED_CONSUMED",
    "bd1_diagnostics005": "unactivated",
    "bd1_actual_restart_observed": False,
    "bd1_design_obligations_qualified": "0/40",
    "frozen_evidence_touched": False,
    "default_phase2_stores_touched": False,
}


def assert_excluded_dev_target(target_subject: str) -> None:
    """Refuse any target other than permanently excluded development subject_01."""
    if type(target_subject) is not str or target_subject != EXCLUDED_DEV_TARGET:
        raise ValueError(
            f"production v2 E2E qualification is locked strictly to excluded dev target "
            f"{EXCLUDED_DEV_TARGET!r}, got {target_subject!r}"
        )


def build_v2_method_configs(variant_config_sha256: str) -> dict[str, dict[str, Any]]:
    """Build the four locked Cho2017 Phase II v2 method configurations.

    Every method uses selection_policy='fixed_preregistered_v2' with a single
    preregistered candidate grounded in audited Pilots #2 and #3 (E116, E117):
    - eegnet: AdamW 10 ep, bs=32, bn_mode='train', drop_prob=0.0, ls=0.1,
      input_scale=1e6; support AdamW 10 steps lr=5e-4, wd=0.01, query_batch_size=32.
    - labram_linear: cached frozen cls_tokens AdamW 5 ep, bs=32, lr=1e-3, wd=0.05,
      ls=0.1; support reg_l2sp_ls01 (5 steps lr=2.5e-4, l2_sp=0.05, ls=0.1).
    - labram_lora: 12-block QKV LoRA+ (r=8, alpha=16, 4x B-LR) AdamW 5 ep, bs=32,
      drop=0.0, ls=0.1; support reg_l2sp_ls01 (5 steps lr=5e-5, 4x B-LR, l2_sp=0.05, ls=0.1).
    - labram_full: LLRD=0.65 AdamW 3 ep, bs=32, drop=0.0, ls=0.1; support head_only_ls01
      (10 steps lr=1e-3, support_scope='head_only', l2_sp=0.05, ls=0.1).
    """
    if (
        type(variant_config_sha256) is not str
        or len(variant_config_sha256) != 64
        or any(ch not in "0123456789abcdef" for ch in variant_config_sha256)
    ):
        raise ValueError("variant_config_sha256 must be a lowercase 64-hex SHA-256 digest")

    common_v2 = {
        "dataset": "cho2017",
        "selection_policy": "fixed_preregistered_v2",
        "source_policy": "all_non_target_subjects; fixed_preregistered_no_inner_loso",
        "score": "none_fixed_preregistered_v2",
        "tie_break": "single_preregistered_candidate",
        "early_stopping": False,
    }

    return {
        "eegnet": {
            **common_v2,
            "method": "eegnet",
            "input_profile": "cho_profile_a",
            "variant_config_sha256": None,
            "source_seed_policy": "none",
            "candidates": [
                {
                    "name": "eegnet_v2_e10_ls01",
                    "source": {
                        "steps_per_subject": 1,
                        "batch_size": 32,
                        "learning_rate": 1e-3,
                        "input_scale": 1_000_000.0,
                    },
                    "support": {
                        "steps": 10,
                        "learning_rate": 5e-4,
                        "input_scale": 1_000_000.0,
                        "query_batch_size": 32,
                    },
                }
            ],
            "v2_source_policy": {
                "optimizer": "adamw",
                "epochs": 10,
                "batch_size": 32,
                "learning_rate": 1e-3,
                "head_learning_rate": None,
                "weight_decay": 0.0,
                "betas": [0.9, 0.999],
                "warmup_fraction": 0.1,
                "min_lr_ratio": 0.05,
                "label_smoothing": 0.1,
                "grad_clip_norm": 1.0,
                "layer_decay": None,
                "lora_b_lr_multiplier": 1.0,
                "drop_prob": 0.0,
                "attn_drop_prob": 0.0,
                "drop_path_prob": 0.0,
                "bn_mode": "train",
                "cached_frozen_features": False,
                "extraction_batch_size": 32,
            },
            "v2_support_policy": {
                "optimizer": "adamw",
                "steps": 10,
                "learning_rate": 5e-4,
                "weight_decay": 0.01,
                "betas": [0.9, 0.999],
                "label_smoothing": 0.0,
                "l2_sp_lambda": 0.0,
                "grad_clip_norm": 1.0,
                "lora_b_lr_multiplier": 1.0,
                "support_scope": "all",
                "query_batch_size": 32,
            },
        },
        "labram_linear": {
            **common_v2,
            "method": "labram_linear",
            "input_profile": "cho_profile_b_60hz_v1",
            "variant_config_sha256": variant_config_sha256,
            "source_seed_policy": "none",
            "candidates": [
                {
                    "name": "labram_linear_cached_e5_ls01",
                    "source": {
                        "method": "linear",
                        "steps_per_subject": 1,
                        "batch_size": 32,
                        "learning_rate": 1e-3,
                        "partial_depth": None,
                    },
                    "support": {
                        "method": "linear",
                        "steps": 5,
                        "learning_rate": 2.5e-4,
                        "partial_depth": None,
                        "query_batch_size": 32,
                    },
                }
            ],
            "v2_source_policy": {
                "optimizer": "adamw",
                "epochs": 5,
                "batch_size": 32,
                "learning_rate": 1e-3,
                "head_learning_rate": 1e-3,
                "weight_decay": 0.05,
                "betas": [0.9, 0.999],
                "warmup_fraction": 0.1,
                "min_lr_ratio": 0.02,
                "label_smoothing": 0.1,
                "grad_clip_norm": 1.0,
                "layer_decay": None,
                "lora_b_lr_multiplier": 1.0,
                "drop_prob": 0.0,
                "attn_drop_prob": 0.0,
                "drop_path_prob": 0.0,
                "bn_mode": "eval",
                "cached_frozen_features": True,
                "extraction_batch_size": 32,
            },
            "v2_support_policy": {
                "optimizer": "adamw",
                "steps": 5,
                "learning_rate": 2.5e-4,
                "weight_decay": 0.01,
                "betas": [0.9, 0.999],
                "label_smoothing": 0.1,
                "l2_sp_lambda": 0.05,
                "grad_clip_norm": 1.0,
                "lora_b_lr_multiplier": 1.0,
                "support_scope": "all",
                "query_batch_size": 32,
            },
        },
        "labram_lora": {
            **common_v2,
            "method": "labram_lora",
            "input_profile": "cho_profile_b_60hz_v1",
            "variant_config_sha256": variant_config_sha256,
            "source_seed_policy": "case_model_seed",
            "candidates": [
                {
                    "name": "labram_lora_qkv12_e5_d0_ls01",
                    "source": {
                        "target_modules": list(ALL_QKV_12),
                        "rank": 8,
                        "alpha": 16.0,
                        "seed": "$case_model_seed",
                        "train_head": True,
                        "steps_per_subject": 1,
                        "batch_size": 32,
                        "learning_rate": 2e-4,
                    },
                    "support": {
                        "train_head": True,
                        "steps": 5,
                        "learning_rate": 5e-5,
                        "query_batch_size": 32,
                    },
                }
            ],
            "v2_source_policy": {
                "optimizer": "adamw",
                "epochs": 5,
                "batch_size": 32,
                "learning_rate": 2e-4,
                "head_learning_rate": 5e-4,
                "weight_decay": 0.01,
                "betas": [0.9, 0.999],
                "warmup_fraction": 0.2,
                "min_lr_ratio": 0.01,
                "label_smoothing": 0.1,
                "grad_clip_norm": 1.0,
                "layer_decay": None,
                "lora_b_lr_multiplier": 4.0,
                "drop_prob": 0.0,
                "attn_drop_prob": 0.0,
                "drop_path_prob": 0.0,
                "bn_mode": "eval",
                "cached_frozen_features": False,
                "extraction_batch_size": 32,
            },
            "v2_support_policy": {
                "optimizer": "adamw",
                "steps": 5,
                "learning_rate": 5e-5,
                "weight_decay": 0.01,
                "betas": [0.9, 0.999],
                "label_smoothing": 0.1,
                "l2_sp_lambda": 0.05,
                "grad_clip_norm": 1.0,
                "lora_b_lr_multiplier": 4.0,
                "support_scope": "all",
                "query_batch_size": 32,
            },
        },
        "labram_full": {
            **common_v2,
            "method": "labram_full",
            "input_profile": "cho_profile_b_60hz_v1",
            "variant_config_sha256": variant_config_sha256,
            "source_seed_policy": "none",
            "candidates": [
                {
                    "name": "labram_full_llrd_e3_d0_ls01",
                    "source": {
                        "method": "full",
                        "steps_per_subject": 1,
                        "batch_size": 32,
                        "learning_rate": 5e-4,
                        "partial_depth": None,
                    },
                    "support": {
                        "method": "full",
                        "steps": 10,
                        "learning_rate": 1e-3,
                        "partial_depth": None,
                        "query_batch_size": 32,
                    },
                }
            ],
            "v2_source_policy": {
                "optimizer": "adamw",
                "epochs": 3,
                "batch_size": 32,
                "learning_rate": 5e-4,
                "head_learning_rate": 5e-4,
                "weight_decay": 0.05,
                "betas": [0.9, 0.999],
                "warmup_fraction": 0.2,
                "min_lr_ratio": 0.002,
                "label_smoothing": 0.1,
                "grad_clip_norm": 1.0,
                "layer_decay": 0.65,
                "lora_b_lr_multiplier": 1.0,
                "drop_prob": 0.0,
                "attn_drop_prob": 0.0,
                "drop_path_prob": 0.0,
                "bn_mode": "eval",
                "cached_frozen_features": False,
                "extraction_batch_size": 32,
            },
            "v2_support_policy": {
                "optimizer": "adamw",
                "steps": 10,
                "learning_rate": 1e-3,
                "weight_decay": 0.01,
                "betas": [0.9, 0.999],
                "label_smoothing": 0.1,
                "l2_sp_lambda": 0.05,
                "grad_clip_norm": 1.0,
                "lora_b_lr_multiplier": 1.0,
                "support_scope": "head_only",
                "query_batch_size": 32,
            },
        },
    }
