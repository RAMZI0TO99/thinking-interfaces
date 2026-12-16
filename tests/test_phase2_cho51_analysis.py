"""Unit tests for canonical adopted 51-target (df=50) Cho2017 Phase II analysis."""

from __future__ import annotations

import hashlib
import math
from fractions import Fraction

import pytest
from scipy.stats import t  # type: ignore[import-untyped]

from evaluation.phase2_cho51_analysis import (
    CHO51_METHODS,
    CHO51_SEEDS,
    CHO51_TARGET_SUBJECTS,
    EXPLORATORY_EQUIVALENCE_MARGIN,
    build_cho51_analysis_report,
    build_cho51_paired_inputs,
    calculate_51_target_paired_inference,
    holm_bonferroni_adjust,
    summarize_cell_calibration_and_collapse,
)
from evaluation.phase2_subject_aggregation import ExpectedCell, ScoreRow


def _digest(label: str) -> str:
    return hashlib.sha256(label.encode("utf-8")).hexdigest()


def _synthetic_1020_rows(
    *,
    shots: int = 5,
    lora_delta_num: int = 1,
    lora_delta_den: int = 10,
) -> list[ScoreRow]:
    rows: list[ScoreRow] = []
    for idx, subject in enumerate(CHO51_TARGET_SUBJECTS):
        base = Fraction(1, 2) + Fraction(idx % 5, 100)
        method_scores = {
            "labram_linear": base,
            "labram_lora": base + Fraction(lora_delta_num, lora_delta_den),
            "labram_full": base + Fraction(1, 20),
            "eegnet": base + Fraction(3, 50),
        }
        for method in CHO51_METHODS:
            score = method_scores[method]
            for seed in CHO51_SEEDS:
                rows.append(
                    ScoreRow(
                        key=ExpectedCell("cho2017", subject, method, shots, seed),
                        numerator=score.numerator,
                        denominator=score.denominator,
                        cell_sha256=_digest(f"{subject}-{method}-{shots}-{seed}"),
                    )
                )
    return rows


def test_51_target_roster_excludes_subject_01_and_accepts_all_4_shots() -> None:
    assert len(CHO51_TARGET_SUBJECTS) == 51
    assert "subject_01" not in CHO51_TARGET_SUBJECTS
    assert CHO51_TARGET_SUBJECTS[0] == "subject_02"
    assert CHO51_TARGET_SUBJECTS[-1] == "subject_52"

    for shots in (1, 5, 10, 20):
        paired = build_cho51_paired_inputs(_synthetic_1020_rows(shots=shots), shots_per_class=shots)
        assert paired.shots_per_class == shots
        assert len(paired.aggregation.admitted_digests) == 1020
        assert len(paired.aggregation.means) == 204
        assert len(paired.paired_differences) == 51
        assert all(diff == Fraction(1, 10) for _, diff in paired.paired_differences)
        assert set(paired.descriptive_contrasts) == {
            "labram_lora_minus_labram_full",
            "labram_lora_minus_eegnet",
            "labram_full_minus_labram_linear",
            "eegnet_minus_labram_linear",
        }


def test_subject_01_row_is_rejected() -> None:
    rows = _synthetic_1020_rows(shots=5)
    rows[0] = ScoreRow(
        key=ExpectedCell(
            rows[0].key.dataset,
            "subject_01",
            rows[0].key.method,
            rows[0].key.shots,
            rows[0].key.seed,
        ),
        numerator=rows[0].numerator,
        denominator=rows[0].denominator,
        cell_sha256=_digest("s01-bad"),
    )
    with pytest.raises(ValueError):
        build_cho51_paired_inputs(rows, shots_per_class=5)


def test_51_target_inference_uses_df50_and_superiority_rule() -> None:
    # Construct varied positive differences so variance > 0 and df=50 is exercised.
    diffs = tuple(
        (subject, Fraction(2 + (idx % 5), 50))
        for idx, subject in enumerate(CHO51_TARGET_SUBJECTS)
    )
    calc = calculate_51_target_paired_inference(diffs, bootstrap_resamples=500, bootstrap_seed=42)
    assert calc.subject_count == 51
    assert calc.degrees_of_freedom == 50
    expected_mean = sum((d for _, d in diffs), Fraction()) / 51
    expected_var = sum(((d - expected_mean) ** 2 for _, d in diffs), Fraction()) / 50
    assert calc.mean_difference == expected_mean
    assert calc.sample_variance == expected_var
    assert calc.positive_count == 51
    assert calc.zero_difference_count == 0
    assert calc.negative_count == 0
    assert calc.superiority_criteria_met is True
    assert calc.wilcoxon_p_value < 0.05
    assert calc.rank_biserial_r == pytest.approx(1.0)
    assert calc.cohens_dz > 0.0

    # Verify exact Student-t df=50 CI formula.
    mean_f = float(expected_mean)
    se_f = math.sqrt(float(expected_var / 51))
    crit95 = float(t.ppf(0.975, 50))
    assert calc.paired_mean_ci_95[0] == pytest.approx(mean_f - crit95 * se_f)
    assert calc.paired_mean_ci_95[1] == pytest.approx(mean_f + crit95 * se_f)

    # Deterministic bootstrap CI repeatability.
    calc2 = calculate_51_target_paired_inference(diffs, bootstrap_resamples=500, bootstrap_seed=42)
    assert calc.bootstrap_mean_ci_95 == calc2.bootstrap_mean_ci_95


def test_all_zero_differences_yield_p1_and_point_interval() -> None:
    zeros = tuple((subject, Fraction(0, 1)) for subject in CHO51_TARGET_SUBJECTS)
    calc = calculate_51_target_paired_inference(zeros, bootstrap_resamples=200)
    assert calc.mean_difference == Fraction(0, 1)
    assert calc.sample_variance == Fraction(0, 1)
    assert calc.wilcoxon_statistic == 0.0
    assert calc.wilcoxon_p_value == 1.0
    assert calc.superiority_criteria_met is False
    assert calc.paired_mean_ci_95 == (0.0, 0.0)
    assert calc.paired_mean_ci_90 == (0.0, 0.0)
    assert calc.exploratory_margin_within_90_ci is True
    assert calc.cohens_dz == 0.0
    assert calc.rank_biserial_r == 0.0
    assert calc.bootstrap_mean_ci_95 == (0.0, 0.0)


def test_holm_bonferroni_exact_step_down_and_validation() -> None:
    adjusted = holm_bonferroni_adjust([0.04, 0.01, 0.03, 0.20])
    # Sorted: 0.01 (*4=0.04), 0.03 (*3=0.09), 0.04 (*2=0.08 -> max=0.09), 0.20 (*1=0.20)
    assert adjusted == pytest.approx((0.09, 0.04, 0.09, 0.20))
    assert holm_bonferroni_adjust([]) == ()
    with pytest.raises(ValueError):
        holm_bonferroni_adjust([0.5, float("nan")])
    with pytest.raises(ValueError):
        holm_bonferroni_adjust([1.1])


def test_calibration_and_collapse_aggregator_detects_collapse_and_mismatch() -> None:
    rows = [
        {
            "method": "labram_lora",
            "confusion_matrix": [[60, 20], [15, 65]],
            "ece_10bin": 0.08,
            "cohen_kappa": 0.5625,
            "single_class_collapsed": False,
        },
        {
            "method": "labram_full",
            "confusion_matrix": [[80, 0], [80, 0]],
            "ece_10bin": 0.25,
            "cohen_kappa": 0.0,
            "single_class_collapsed": True,
        },
    ]
    summary = summarize_cell_calibration_and_collapse(rows)
    assert summary["labram_lora"]["collapse_rate"] == 0.0
    assert summary["labram_lora"]["mean_ece_10bin"] == pytest.approx(0.08)
    assert summary["labram_full"]["collapsed_cell_count"] == 1
    assert summary["labram_full"]["collapse_rate"] == 1.0

    # Tampered single_class_collapsed flag disagrees with confusion_matrix.
    bad = [dict(rows[1], single_class_collapsed=False)]
    with pytest.raises(ValueError, match="disagrees with confusion_matrix"):
        summarize_cell_calibration_and_collapse(bad)

    # F09 strict validation: ragged/bool/negative CM, non-bool collapse, bool ECE, bogus kappa,
    # and summarize_method_scores subject_01 / duplicate / non-Fraction rejection.
    with pytest.raises(ValueError, match="confusion_matrix"):
        summarize_cell_calibration_and_collapse(
            [{"method": "eegnet", "confusion_matrix": [[10, 0], [5]]}]
        )
    with pytest.raises(ValueError, match="confusion_matrix"):
        summarize_cell_calibration_and_collapse(
            [{"method": "eegnet", "confusion_matrix": [[True, 0], [0, 1]]}]
        )
    with pytest.raises(ValueError, match="disagrees with confusion_matrix"):
        summarize_cell_calibration_and_collapse([dict(rows[1], single_class_collapsed=1)])
    with pytest.raises(ValueError, match="ece_10bin"):
        summarize_cell_calibration_and_collapse([dict(rows[0], ece_10bin=True)])
    with pytest.raises(ValueError, match="cohen_kappa disagrees"):
        summarize_cell_calibration_and_collapse([dict(rows[1], cohen_kappa=0.9)])

    from evaluation.phase2_cho51_analysis import summarize_method_scores

    bad_subjects = [(f"subject_{i:02d}", Fraction(3, 5)) for i in range(1, 52)]
    with pytest.raises(ValueError, match="canonical Cho targets"):
        summarize_method_scores(bad_subjects)
    bad_range = [(s, Fraction(3, 2)) for s in CHO51_TARGET_SUBJECTS]
    with pytest.raises(ValueError, match="Fraction in"):
        summarize_method_scores(bad_range)


def test_complete_report_preserves_non_claims_and_margin() -> None:
    report = build_cho51_analysis_report(
        _synthetic_1020_rows(shots=5, lora_delta_num=1, lora_delta_den=20),
        shots_per_class=5,
        bootstrap_resamples=200,
        experiment_freeze_signed=False,
    )
    assert report["target_subject_count"] == 51
    assert report["degrees_of_freedom"] == 50
    assert report["admitted_cell_count"] == 1020
    assert report["excluded_dev_target"] == "subject_01"
    assert report["secondary_superiority_family"] == "empty"
    assert report["margin_interpretation"] == "exploratory_only_not_formal_tost"
    assert report["experiment_freeze_signed"] is False
    assert report["engineering_only"] is True
    assert report["scientific_evaluation"] is False
    assert (
        report["primary_contrast_lora_minus_linear"]["exploratory_margin"]
        == EXPLORATORY_EQUIVALENCE_MARGIN
    )
    assert set(report["method_summaries"]) == set(CHO51_METHODS)
    for desc in report["descriptive_contrasts"].values():
        assert desc["confirmatory_family"] == "none_descriptive_only"
        assert 0.0 <= desc["exploratory_holm_bonferroni_p"] <= 1.0
