"""Derive the static Cho method template from a selector's recorded roster.

The derived template still needs an independently reviewed digest. Derivation
does not verify the selector's folds, fitted checkpoint, or scientific freeze.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, cast

from core.config import config_snapshot
from evaluation.phase2_profile_binding import ChoProfileAssets60Hz
from evaluation.phase2_runner import CasePlan, method_configuration

SOURCE_POLICY = "all_non_target_subjects; inner_validation_also_excluded"
SCORE = "mean_subject_balanced_accuracy_exact_rational"
TIE_BREAK = "first_in_declared_candidate_order"
SOURCE_POLICY_V2 = "all_non_target_subjects; fixed_preregistered_no_inner_loso"
SCORE_V2 = "none_fixed_preregistered_v2"
TIE_BREAK_V2 = "single_preregistered_candidate"
_CHO_METHODS = frozenset({"labram_linear", "labram_lora", "labram_full", "eegnet"})


def derive_cho_method_template(
    plan: CasePlan,
    contract: Mapping[str, Any],
    assets: Mapping[str, Any],
) -> dict[str, Any]:
    """Build and schema-check one case's static Cho method template (v1 or v2)."""
    if (
        not isinstance(plan, CasePlan)
        or plan.dataset != "cho2017" or plan.method not in _CHO_METHODS
        or not isinstance(contract, Mapping)
        or not isinstance(assets, Mapping)
    ):
        raise ValueError("a typed Cho plan, selector contract and assets are required")
    profile = "cho_profile_a" if plan.method == "eegnet" else "cho_profile_b_60hz_v1"
    variant: str | None = None
    if plan.method != "eegnet":
        if len(assets) != 52 or any(
            not isinstance(asset, ChoProfileAssets60Hz) for asset in assets.values()
        ):
            raise ValueError("complete typed 60 Hz assets are required")
        variants = {asset.variant_config_sha256 for asset in assets.values()}
        if len(variants) != 1:
            raise ValueError("60 Hz variant config differs within the cohort")
        variant = next(iter(variants))
    candidates = config_snapshot({"rows": contract.get("candidates")}).get("rows")
    if not isinstance(candidates, list):
        raise ValueError("selector candidate roster is missing")
    seed_policy = "none"
    if plan.method == "labram_lora":
        seed_policy = "case_model_seed"
        for candidate in candidates:
            if not isinstance(candidate, dict) or not isinstance(candidate.get("source"), dict):
                raise ValueError("LoRA candidate shape differs")
            source_settings = cast(dict[str, Any], candidate["source"])
            if source_settings.get("seed") != plan.model_seed:
                raise ValueError("LoRA source seed differs from the planned model seed")
            source_settings["seed"] = "$case_model_seed"
    is_v2 = "selection_policy" in contract
    if is_v2:
        if contract.get("selection_policy") != "fixed_preregistered_v2":
            raise ValueError("unsupported selection_policy in Cho selector contract")
        if "v2_source_policy" not in contract or "v2_support_policy" not in contract:
            raise ValueError(
                "Cho v2 selector contract requires explicit v2_source_policy and v2_support_policy"
            )
        raw_v2_src = contract["v2_source_policy"]
        if not isinstance(raw_v2_src, Mapping):
            raise ValueError("Cho v2 selector contract requires v2_source_policy mapping")
        raw_v2_sup = contract["v2_support_policy"]
        if raw_v2_sup is not None and not isinstance(raw_v2_sup, Mapping):
            raise ValueError("Cho v2 selector contract v2_support_policy must be mapping or None")
        expected: dict[str, Any] = {
            "method": plan.method,
            "dataset": "cho2017",
            "input_profile": profile,
            "variant_config_sha256": variant,
            "candidates": candidates,
            "source_seed_policy": seed_policy,
            "selection_policy": "fixed_preregistered_v2",
            "v2_source_policy": config_snapshot(raw_v2_src),
            "v2_support_policy": (
                config_snapshot(raw_v2_sup) if raw_v2_sup is not None else None
            ),
            "source_policy": SOURCE_POLICY_V2,
            "score": SCORE_V2,
            "tie_break": TIE_BREAK_V2,
            "early_stopping": False,
        }
    else:
        if "v2_source_policy" in contract or "v2_support_policy" in contract:
            raise ValueError("v1 Cho selector contract cannot carry v2 policy keys")
        expected = {
            "method": plan.method,
            "dataset": "cho2017",
            "input_profile": profile,
            "variant_config_sha256": variant,
            "candidates": candidates,
            "source_seed_policy": seed_policy,
            "source_policy": SOURCE_POLICY,
            "score": SCORE,
            "tie_break": TIE_BREAK,
            "early_stopping": False,
        }
    method_configuration(expected)
    return expected
