"""CPU-only unit tests for cho51_production_v2_e2e_qual_v3 recipes and production schema."""

from __future__ import annotations

import hashlib
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parents[3]
_PKG = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
if str(_PKG) not in sys.path:
    sys.path.insert(0, str(_PKG))

from recipes import (  # noqa: E402
    ALL_QKV_12,
    EXCLUDED_DEV_TARGET,
    EXPLICIT_NON_CLAIMS,
    QUAL_METHODS,
    QUAL_SEED,
    QUAL_SHOTS,
    WEIGHTS_FORMATS,
    assert_excluded_dev_target,
    build_v2_method_configs,
)

from core.config import config_snapshot  # noqa: E402
from evaluation.phase2_cho_case_inputs import CHO_SUBJECTS  # noqa: E402
from evaluation.phase2_cho_method_template import derive_cho_method_template  # noqa: E402
from evaluation.phase2_cho_sweep import materialize_cho_candidates  # noqa: E402
from evaluation.phase2_profile_binding import ChoProfileAssets60Hz  # noqa: E402
from evaluation.phase2_runner import CasePlan, method_configuration  # noqa: E402

_VARIANT_SHA = "6a3d5b9afca7bc0b82532276df1ef8f0a14db85da0eb609b5176ac967d04afb3"


def _digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def test_excluded_dev_target_lock() -> None:
    assert EXCLUDED_DEV_TARGET == "subject_01"
    assert_excluded_dev_target("subject_01")
    for idx in range(2, 53):
        with pytest.raises(ValueError, match="subject_01"):
            assert_excluded_dev_target(f"subject_{idx:02d}")
    with pytest.raises(ValueError):
        assert_excluded_dev_target("")


def test_build_v2_method_configs_pass_production_schema_and_template_roundtrip() -> None:
    configs = build_v2_method_configs(_VARIANT_SHA)
    assert tuple(configs.keys()) == QUAL_METHODS
    assets = {
        subject: ChoProfileAssets60Hz(
            _digest(f"b-a-{subject}"),
            _digest(f"b-m-{subject}"),
            _VARIANT_SHA,
        )
        for subject in CHO_SUBJECTS
    }
    digests: set[str] = set()
    for method in QUAL_METHODS:
        cfg = configs[method]
        digest = method_configuration(cfg)
        assert len(digest) == 64
        digests.add(digest)
        candidates = materialize_cho_candidates(method, cfg, QUAL_SEED)
        assert len(candidates) == 1
        assert cfg["selection_policy"] == "fixed_preregistered_v2"
        assert cfg["early_stopping"] is False

        # Round-trip through derive_cho_method_template exactly as verify_cho_case_preclaim,
        # restore_cho_selected_source, and verify_cho_recorded_selection_files require.
        plan = CasePlan("cho2017", EXCLUDED_DEV_TARGET, method, QUAL_SHOTS, QUAL_SEED, 1)
        simulated_contract = {
            "selection_policy": "fixed_preregistered_v2",
            "v2_source_policy": cfg["v2_source_policy"],
            "v2_support_policy": cfg["v2_support_policy"],
            "candidates": [asdict(c) for c in candidates],
        }
        method_assets = {} if method == "eegnet" else assets
        derived = derive_cho_method_template(plan, simulated_contract, method_assets)
        assert config_snapshot(cfg) == config_snapshot(derived)
        assert method_configuration(derived) == digest

    assert len(digests) == 4
    assert configs["eegnet"]["candidates"][0]["support"]["query_batch_size"] == 32
    assert configs["eegnet"]["v2_source_policy"]["bn_mode"] == "train"
    assert configs["eegnet"]["v2_source_policy"]["drop_prob"] == 0.0
    assert configs["labram_linear"]["v2_source_policy"]["cached_frozen_features"] is True
    assert configs["labram_lora"]["candidates"][0]["source"]["target_modules"] == list(ALL_QKV_12)
    assert configs["labram_lora"]["v2_source_policy"]["lora_b_lr_multiplier"] == 4.0
    assert configs["labram_lora"]["v2_support_policy"]["lora_b_lr_multiplier"] == 4.0
    assert configs["labram_full"]["v2_source_policy"]["layer_decay"] == 0.65
    assert configs["labram_full"]["v2_support_policy"]["support_scope"] == "head_only"


def test_weights_formats_and_non_claims() -> None:
    assert QUAL_SEED == 11
    assert QUAL_SHOTS == 5
    assert WEIGHTS_FORMATS == {
        "eegnet": "full_v1",
        "labram_linear": "sparse_frozen_init_v2",
        "labram_lora": "sparse_frozen_init_v2",
        "labram_full": "full_v1",
    }
    assert EXPLICIT_NON_CLAIMS["engineering_only"] is True
    assert EXPLICIT_NON_CLAIMS["scientific_evaluation"] is False
    assert EXPLICIT_NON_CLAIMS["experiment_freeze_signed"] is False
    assert EXPLICIT_NON_CLAIMS["accepted_final_scientific_cells"] == "0/1020"
    assert EXPLICIT_NON_CLAIMS["bd1_h0_status"] == "H0_NOT_ESTABLISHED"
    assert EXPLICIT_NON_CLAIMS["bd1_design_obligations_qualified"] == "0/40"


def test_invalid_variant_sha_rejected() -> None:
    with pytest.raises(ValueError, match="SHA-256"):
        build_v2_method_configs("not-a-digest")
