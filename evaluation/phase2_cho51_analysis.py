"""Canonical adopted 51-target Cho2017 Phase II paired analysis and report builder.

Implements the adopted 12 October 2026 statistical design choices together with
the 13 October 2026 51-target population amendment (subject_02..subject_52;
subject_01 permanently excluded as evaluation target while retained as source):
- 51 evaluation targets x 4 methods x 5 seeds = 1,020 cells per shot level
  (supports 5-shot primary tranche and multi-shot [1, 5, 10, 20] reuse = 4,080 cells).
- Exact rational five-seed subject means and paired differences.
- Primary superiority contrast: LaBraM LoRA minus LaBraM linear via one-sided
  Pratt Wilcoxon signed-rank test (asymptotic, no continuity correction, alpha=0.05)
  requiring unrounded p < 0.05 AND strictly positive exact rational paired mean.
- Separate 95% and exploratory 90% paired-mean Student-t intervals at df = 50.
- Empty secondary superiority family; all other contrasts are explicitly descriptive.
- Nonparametric effect sizes, seeded bootstrap CIs, Holm-Bonferroni helper,
  and cell-level ECE / Cohen's kappa / single-class collapse aggregation.

This module performs numerical analysis only. The caller must independently admit
every cell, verify provenance/selection/restore pins, and hold a signed freeze
before presenting outputs as final scientific results.
"""

from __future__ import annotations

import math
import re
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

import numpy as np
from scipy.stats import t, wilcoxon  # type: ignore[import-untyped]

from evaluation.phase2_subject_aggregation import (
    ExpectedCell,
    ScoreRow,
    SubjectAggregation,
    aggregate_subject_methods,
)

CHO51_TARGET_SUBJECTS = tuple(f"subject_{index:02d}" for index in range(2, 53))
CHO51_METHODS = ("labram_linear", "labram_lora", "labram_full", "eegnet")
CHO51_SEEDS = (11, 23, 37, 53, 71)
CHO51_ALLOWED_SHOTS = (1, 5, 10, 20)
EXPLORATORY_EQUIVALENCE_MARGIN = 0.05202907926797159
_CHO_SUBJECT_PATTERN = re.compile(r"subject_(?:0[1-9]|[1-4][0-9]|5[0-2])\Z")


def _require_cho51_subject(value: object) -> str:
    if (
        not isinstance(value, str)
        or _CHO_SUBJECT_PATTERN.fullmatch(value) is None
        or value not in CHO51_TARGET_SUBJECTS
    ):
        raise ValueError(
            "subject IDs must belong to adopted 51-target roster subject_02..subject_52"
        )
    return value


def _finite_float(value: Fraction, name: str) -> float:
    result = float(value)
    if not math.isfinite(result) or (value != 0 and result == 0.0):
        raise ValueError(f"{name} cannot be represented as a nonzero finite float")
    return result


def _paired_mean_interval(
    mean: float,
    standard_error: float,
    *,
    confidence_level: float,
    subjects: int,
) -> tuple[float, float]:
    if standard_error == 0.0:
        return mean, mean
    critical = float(t.ppf((1.0 + confidence_level) / 2.0, subjects - 1))
    lower = mean - critical * standard_error
    upper = mean + critical * standard_error
    if not all(math.isfinite(value) for value in (critical, lower, upper)):
        raise ValueError("paired-mean interval contains a non-finite value")
    return lower, upper


def holm_bonferroni_adjust(p_values: Sequence[float]) -> tuple[float, ...]:
    """Exact step-down Holm-Bonferroni p-value adjustment preserving input order."""
    if not isinstance(p_values, Sequence) or isinstance(p_values, (str, bytes)):
        raise ValueError("p_values must be a sequence of floats")
    m = len(p_values)
    if m == 0:
        return ()
    validated: list[float] = []
    for raw in p_values:
        if (
            type(raw) not in (int, float)
            or not math.isfinite(float(raw))
            or not 0.0 <= float(raw) <= 1.0
        ):
            raise ValueError("every p-value must be a finite float in [0, 1]")
        validated.append(float(raw))
    indexed = sorted(enumerate(validated), key=lambda pair: pair[1])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank_idx, (orig_idx, p_val) in enumerate(indexed):
        scaled = min(1.0, p_val * float(m - rank_idx))
        running_max = max(running_max, scaled)
        adjusted[orig_idx] = running_max
    return tuple(adjusted)


@dataclass(frozen=True, slots=True)
class Cho51PairedInputs:
    """Complete 51-target subject aggregation and exact rational paired contrasts."""

    shots_per_class: int
    aggregation: SubjectAggregation
    subject_means_by_method: Mapping[str, tuple[tuple[str, Fraction], ...]]
    paired_differences: tuple[tuple[str, Fraction], ...]
    descriptive_contrasts: Mapping[str, tuple[tuple[str, Fraction], ...]]


@dataclass(frozen=True, slots=True)
class Cho51PairedCalculations:
    """Exact 51-target (df=50) paired calculations and effect-size summaries."""

    subject_count: int
    degrees_of_freedom: int
    mean_difference: Fraction
    sample_variance: Fraction
    positive_count: int
    zero_difference_count: int
    negative_count: int
    nonzero_tied_subject_count: int
    nonzero_absolute_tie_class_count: int
    signed_rank_levels: tuple[tuple[str, int], ...]
    wilcoxon_statistic: float
    wilcoxon_p_value: float
    superiority_criteria_met: bool
    paired_mean_ci_95: tuple[float, float]
    paired_mean_ci_90: tuple[float, float]
    exploratory_margin_within_90_ci: bool
    cohens_dz: float
    rank_biserial_r: float
    bootstrap_mean_ci_95: tuple[float, float]


def build_cho51_paired_inputs(
    rows: Iterable[ScoreRow],
    *,
    shots_per_class: int = 5,
) -> Cho51PairedInputs:
    """Require exact 51 x 4 x 5 = 1,020 cells for shots_per_class before pairing."""
    if type(shots_per_class) is not int or shots_per_class not in CHO51_ALLOWED_SHOTS:
        raise ValueError(f"shots_per_class must belong to {CHO51_ALLOWED_SHOTS}")
    expected_roster = tuple(
        ExpectedCell("cho2017", subject, method, shots_per_class, seed)
        for subject in CHO51_TARGET_SUBJECTS
        for method in CHO51_METHODS
        for seed in CHO51_SEEDS
    )
    if len(expected_roster) != 1020 or len(set(expected_roster)) != 1020:
        raise ValueError("adopted 51-target Cho roster differs")
    aggregation = aggregate_subject_methods(expected_roster, rows)
    expected_groups = {
        ("cho2017", subject, method, shots_per_class)
        for subject in CHO51_TARGET_SUBJECTS
        for method in CHO51_METHODS
    }
    if len(aggregation.means) != 204 or len(aggregation.admitted_digests) != 1020:
        raise ValueError("51-target Cho subject aggregation has incomplete coverage")
    means: dict[tuple[str, str, str, int], Fraction] = {}
    for mean in aggregation.means:
        key = (mean.dataset, mean.subject, mean.method, mean.shots)
        if (
            key not in expected_groups
            or key in means
            or type(mean.contributing_cells) is not int
            or mean.contributing_cells != len(CHO51_SEEDS)
            or type(mean.numerator) is not int
            or type(mean.denominator) is not int
            or mean.denominator <= 0
            or not 0 <= mean.numerator <= mean.denominator
        ):
            raise ValueError("51-target Cho subject mean differs from five-seed roster")
        means[key] = Fraction(mean.numerator, mean.denominator)
    if set(means) != expected_groups:
        raise ValueError("51-target Cho subject means differ from adopted roster")

    ordered_subjects = tuple(sorted(CHO51_TARGET_SUBJECTS))
    by_method = {
        method: tuple(
            (subject, means[("cho2017", subject, method, shots_per_class)])
            for subject in ordered_subjects
        )
        for method in CHO51_METHODS
    }

    def _pair(lhs: str, rhs: str) -> tuple[tuple[str, Fraction], ...]:
        out = tuple(
            (
                subject,
                means[("cho2017", subject, lhs, shots_per_class)]
                - means[("cho2017", subject, rhs, shots_per_class)],
            )
            for subject in ordered_subjects
        )
        if len(out) != 51 or any(not -1 <= diff <= 1 for _, diff in out):
            raise ValueError(f"paired differences for {lhs} - {rhs} out of bounds")
        return out

    primary_pairs = _pair("labram_lora", "labram_linear")
    descriptive = {
        "labram_lora_minus_labram_full": _pair("labram_lora", "labram_full"),
        "labram_lora_minus_eegnet": _pair("labram_lora", "eegnet"),
        "labram_full_minus_labram_linear": _pair("labram_full", "labram_linear"),
        "eegnet_minus_labram_linear": _pair("eegnet", "labram_linear"),
    }
    return Cho51PairedInputs(
        shots_per_class=shots_per_class,
        aggregation=aggregation,
        subject_means_by_method=by_method,
        paired_differences=primary_pairs,
        descriptive_contrasts=descriptive,
    )


def _rank_biserial_from_levels(signed_levels: Sequence[tuple[str, int]]) -> float:
    """Compute Pratt rank-biserial correlation (W+ - W-) / total_rank_sum over 51 units."""
    abs_vals = np.array([abs(level) for _, level in signed_levels], dtype=np.float64)
    signs = np.array(
        [1.0 if level > 0 else (-1.0 if level < 0 else 0.0) for _, level in signed_levels],
        dtype=np.float64,
    )
    if not np.any(signs != 0.0):
        return 0.0
    # Average midranks across all 51 observations (Pratt convention includes zeros in ranking).
    order = np.argsort(abs_vals, kind="mergesort")
    ranks = np.empty(len(abs_vals), dtype=np.float64)
    idx = 0
    while idx < len(abs_vals):
        end = idx + 1
        while end < len(abs_vals) and abs_vals[order[end]] == abs_vals[order[idx]]:
            end += 1
        avg_rank = 0.5 * (idx + 1 + end)
        for pos in range(idx, end):
            ranks[order[pos]] = avg_rank
        idx = end
    nonzero_mask = signs != 0.0
    w_pos = float(np.sum(ranks[signs > 0.0]))
    w_neg = float(np.sum(ranks[signs < 0.0]))
    denom = float(np.sum(ranks[nonzero_mask]))
    return 0.0 if denom == 0.0 else (w_pos - w_neg) / denom


def _bootstrap_mean_ci(
    values: Sequence[float],
    *,
    confidence_level: float = 0.95,
    n_resamples: int = 10_000,
    seed: int = 20261208,
) -> tuple[float, float]:
    if type(n_resamples) is not int or n_resamples < 100:
        raise ValueError("n_resamples must be an integer >= 100")
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("bootstrap seed must be a nonnegative 63-bit integer")
    arr = np.asarray(values, dtype=np.float64)
    if np.all(arr == arr[0]):
        return float(arr[0]), float(arr[0])
    rng = np.random.default_rng(seed)
    indices = rng.integers(0, len(arr), size=(n_resamples, len(arr)))
    means = arr[indices].mean(axis=1)
    alpha = (1.0 - confidence_level) / 2.0
    lo, hi = np.quantile(means, [alpha, 1.0 - alpha])
    return float(lo), float(hi)


def calculate_51_target_paired_inference(
    paired_differences: Sequence[tuple[str, Fraction]],
    *,
    expected_subjects: Sequence[str] = CHO51_TARGET_SUBJECTS,
    alternative: str = "greater",
    bootstrap_seed: int = 20261208,
    bootstrap_resamples: int = 10_000,
) -> Cho51PairedCalculations:
    """Calculate adopted 51-target (df=50) paired inference and effect sizes."""
    if alternative not in ("greater", "two-sided"):
        raise ValueError("alternative must be 'greater' or 'two-sided'")
    if not isinstance(expected_subjects, Sequence) or isinstance(expected_subjects, str):
        raise ValueError("expected_subjects must be an explicit sequence")
    expected = tuple(_require_cho51_subject(subject) for subject in expected_subjects)
    if (
        len(expected) != 51
        or len(set(expected)) != 51
        or set(expected) != set(CHO51_TARGET_SUBJECTS)
    ):
        raise ValueError(
            "expected_subjects must contain exactly subject_02..subject_52 (51 distinct subjects)"
        )
    if not isinstance(paired_differences, Sequence) or isinstance(paired_differences, str):
        raise ValueError("paired_differences must be an explicit sequence")
    if len(paired_differences) != 51:
        raise ValueError("exactly 51 paired differences are required")

    by_subject: dict[str, Fraction] = {}
    for row in paired_differences:
        if not isinstance(row, tuple) or len(row) != 2:
            raise ValueError("each paired difference must be a (subject_id, Fraction) pair")
        subject = _require_cho51_subject(row[0])
        difference = row[1]
        if type(difference) is not Fraction or not -1 <= difference <= 1:
            raise ValueError("paired differences must be exact Fractions in [-1, 1]")
        if subject in by_subject:
            raise ValueError("duplicate paired subject ID")
        if subject not in expected:
            raise ValueError("paired subject is outside expected_subjects")
        by_subject[subject] = difference
    if set(by_subject) != set(expected):
        raise ValueError("paired differences do not match expected_subjects")

    ordered = tuple((subject, by_subject[subject]) for subject in sorted(expected))
    differences = tuple(difference for _, difference in ordered)
    mean = sum(differences, Fraction()) / 51
    sample_variance = sum(((value - mean) ** 2 for value in differences), Fraction()) / 50
    positive_count = sum(value > 0 for value in differences)
    zero_count = sum(value == 0 for value in differences)
    negative_count = sum(value < 0 for value in differences)

    nonzero_counts: dict[Fraction, int] = {}
    for difference in differences:
        if difference != 0:
            magnitude = abs(difference)
            nonzero_counts[magnitude] = nonzero_counts.get(magnitude, 0) + 1
    tied_subjects = sum(count for count in nonzero_counts.values() if count > 1)
    tied_classes = sum(count > 1 for count in nonzero_counts.values())
    level_by_magnitude = {
        magnitude: level for level, magnitude in enumerate(sorted(nonzero_counts), start=1)
    }
    signed_levels = tuple(
        (
            subject,
            0
            if difference == 0
            else (1 if difference > 0 else -1) * level_by_magnitude[abs(difference)],
        )
        for subject, difference in ordered
    )

    if zero_count == 51:
        statistic, p_value = 0.0, 1.0
    else:
        result = wilcoxon(
            [level for _, level in signed_levels],
            zero_method="pratt",
            alternative=alternative,
            method="asymptotic",
            correction=False,
        )
        statistic, p_value = float(result.statistic), float(result.pvalue)
        if not math.isfinite(statistic) or not math.isfinite(p_value) or not 0.0 <= p_value <= 1.0:
            raise ValueError("Wilcoxon calculation produced an invalid result")

    mean_float = _finite_float(mean, "paired mean")
    variance_float = _finite_float(sample_variance, "paired sample variance")
    sd_float = math.sqrt(variance_float)
    standard_error = math.sqrt(_finite_float(sample_variance / 51, "paired-mean variance"))
    ci_95 = _paired_mean_interval(mean_float, standard_error, confidence_level=0.95, subjects=51)
    ci_90 = _paired_mean_interval(mean_float, standard_error, confidence_level=0.90, subjects=51)
    superiority_met = bool(alternative == "greater" and p_value < 0.05 and mean > 0)
    within_margin = bool(
        ci_90[0] > -EXPLORATORY_EQUIVALENCE_MARGIN and ci_90[1] < EXPLORATORY_EQUIVALENCE_MARGIN
    )
    cohens_dz = 0.0 if sd_float == 0.0 else mean_float / sd_float
    rank_biserial = _rank_biserial_from_levels(signed_levels)
    boot_ci_95 = _bootstrap_mean_ci(
        [float(d) for d in differences],
        confidence_level=0.95,
        n_resamples=bootstrap_resamples,
        seed=bootstrap_seed,
    )
    return Cho51PairedCalculations(
        subject_count=51,
        degrees_of_freedom=50,
        mean_difference=mean,
        sample_variance=sample_variance,
        positive_count=positive_count,
        zero_difference_count=zero_count,
        negative_count=negative_count,
        nonzero_tied_subject_count=tied_subjects,
        nonzero_absolute_tie_class_count=tied_classes,
        signed_rank_levels=signed_levels,
        wilcoxon_statistic=statistic,
        wilcoxon_p_value=p_value,
        superiority_criteria_met=superiority_met,
        paired_mean_ci_95=ci_95,
        paired_mean_ci_90=ci_90,
        exploratory_margin_within_90_ci=within_margin,
        cohens_dz=cohens_dz,
        rank_biserial_r=rank_biserial,
        bootstrap_mean_ci_95=boot_ci_95,
    )


def summarize_method_scores(
    subject_means: Sequence[tuple[str, Fraction]],
) -> dict[str, Any]:
    """Descriptive 51-subject summary (exact mean, SD, median, IQR, min/max, 95% t-CI df=50)."""
    if len(subject_means) != 51:
        raise ValueError("method summary requires exactly 51 subject means")
    subjects = [subject for subject, _ in subject_means]
    if len(set(subjects)) != 51 or set(subjects) != set(CHO51_TARGET_SUBJECTS):
        raise ValueError(
            "method summary requires the 51 distinct canonical Cho targets (subject_02..subject_52)"
        )
    values: list[Fraction] = []
    for _, score in subject_means:
        if not isinstance(score, Fraction) or not (Fraction(0) <= score <= Fraction(1)):
            raise ValueError("subject score must be an exact Fraction in [0, 1]")
        values.append(score)
    mean_exact = sum(values, Fraction()) / 51
    var_exact = sum(((v - mean_exact) ** 2 for v in values), Fraction()) / 50
    mean_f = _finite_float(mean_exact, "method mean")
    sd_f = math.sqrt(_finite_float(var_exact, "method sample variance"))
    se_f = math.sqrt(_finite_float(var_exact / 51, "method mean variance"))
    ci_95 = _paired_mean_interval(mean_f, se_f, confidence_level=0.95, subjects=51)
    arr = np.array([float(v) for v in values], dtype=np.float64)
    q25, med, q75 = np.quantile(arr, [0.25, 0.50, 0.75])
    return {
        "subject_count": 51,
        "degrees_of_freedom": 50,
        "mean_exact": [mean_exact.numerator, mean_exact.denominator],
        "mean": mean_f,
        "sd": sd_f,
        "ci_95": [ci_95[0], ci_95[1]],
        "median": float(med),
        "iqr": [float(q25), float(q75)],
        "min": float(arr.min()),
        "max": float(arr.max()),
    }


def _validated_confusion_matrix(raw: Any) -> list[list[int]]:
    if not isinstance(raw, list) or len(raw) < 2:
        raise ValueError("cell calibration row requires square confusion_matrix")
    classes = len(raw)
    matrix: list[list[int]] = []
    for row in raw:
        if (
            not isinstance(row, list)
            or len(row) != classes
            or any(type(v) is not int or v < 0 for v in row)
            or sum(row) < 1
        ):
            raise ValueError(
                "confusion_matrix must be square nonnegative strict ints with positive row sums"
            )
        matrix.append(row)
    return matrix


def summarize_cell_calibration_and_collapse(
    cell_metrics_rows: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Aggregate per-method collapse rates (from confusion_matrix), ECE, and Cohen's kappa."""
    grouped: dict[str, list[Mapping[str, Any]]] = {}
    for row in cell_metrics_rows:
        method = row.get("method")
        if not isinstance(method, str) or not method:
            raise ValueError("cell calibration row requires string method")
        grouped.setdefault(method, []).append(row)
    summary: dict[str, Any] = {}
    for method in sorted(grouped):
        entries = grouped[method]
        collapsed_count = 0
        eces: list[float] = []
        kappas: list[float] = []
        for entry in entries:
            cm = _validated_confusion_matrix(entry.get("confusion_matrix"))
            classes = len(cm)
            col_sums = [sum(cm[r][c] for r in range(classes)) for c in range(classes)]
            is_collapsed = sum(col > 0 for col in col_sums) <= 1
            if "single_class_collapsed" in entry:
                recorded_collapsed = entry["single_class_collapsed"]
                if type(recorded_collapsed) is not bool or recorded_collapsed is not is_collapsed:
                    raise ValueError(
                        "recorded single_class_collapsed disagrees with confusion_matrix"
                    )
            if is_collapsed:
                collapsed_count += 1
            if "ece_10bin" in entry and entry["ece_10bin"] is not None:
                raw_ece = entry["ece_10bin"]
                if isinstance(raw_ece, bool) or not isinstance(raw_ece, (int, float)):
                    raise ValueError("ece_10bin must be a real finite number")
                ece_val = float(raw_ece)
                if not math.isfinite(ece_val) or not 0.0 <= ece_val <= 1.0:
                    raise ValueError("invalid ece_10bin value")
                eces.append(ece_val)
            if "cohen_kappa" in entry and entry["cohen_kappa"] is not None:
                raw_kappa = entry["cohen_kappa"]
                if isinstance(raw_kappa, bool) or not isinstance(raw_kappa, (int, float)):
                    raise ValueError("cohen_kappa must be a real finite number")
                kappa_val = float(raw_kappa)
                if not math.isfinite(kappa_val) or not -1.0 <= kappa_val <= 1.0:
                    raise ValueError("invalid cohen_kappa value")
                total = sum(sum(r) for r in cm)
                diag = sum(cm[i][i] for i in range(classes))
                expected_prod = sum(sum(cm[i]) * col_sums[i] for i in range(classes))
                k_num = total * diag - expected_prod
                k_den = total * total - expected_prod
                expected_kappa = 0.0 if k_den == 0 else float(Fraction(k_num, k_den))
                if not math.isclose(kappa_val, expected_kappa, rel_tol=0.0, abs_tol=1e-9):
                    raise ValueError("cohen_kappa disagrees with confusion_matrix")
                kappas.append(kappa_val)
        n_cells = len(entries)
        summary[method] = {
            "cell_count": n_cells,
            "collapsed_cell_count": collapsed_count,
            "collapse_rate": float(collapsed_count) / float(n_cells),
            "ece_cell_count": len(eces),
            "mean_ece_10bin": float(np.mean(eces)) if eces else None,
            "median_ece_10bin": float(np.median(eces)) if eces else None,
            "max_ece_10bin": float(np.max(eces)) if eces else None,
            "kappa_cell_count": len(kappas),
            "mean_cohen_kappa": float(np.mean(kappas)) if kappas else None,
        }
    return summary


def _calculations_to_dict(calc: Cho51PairedCalculations) -> dict[str, Any]:
    return {
        "subject_count": calc.subject_count,
        "degrees_of_freedom": calc.degrees_of_freedom,
        "mean_difference_exact": [calc.mean_difference.numerator, calc.mean_difference.denominator],
        "mean_difference": float(calc.mean_difference),
        "sample_variance_exact": [calc.sample_variance.numerator, calc.sample_variance.denominator],
        "sample_sd": math.sqrt(float(calc.sample_variance)),
        "positive_count": calc.positive_count,
        "zero_difference_count": calc.zero_difference_count,
        "negative_count": calc.negative_count,
        "nonzero_tied_subject_count": calc.nonzero_tied_subject_count,
        "nonzero_absolute_tie_class_count": calc.nonzero_absolute_tie_class_count,
        "wilcoxon_statistic": calc.wilcoxon_statistic,
        "wilcoxon_p_value": calc.wilcoxon_p_value,
        "superiority_criteria_met": calc.superiority_criteria_met,
        "paired_mean_ci_95": [calc.paired_mean_ci_95[0], calc.paired_mean_ci_95[1]],
        "paired_mean_ci_90": [calc.paired_mean_ci_90[0], calc.paired_mean_ci_90[1]],
        "exploratory_margin": EXPLORATORY_EQUIVALENCE_MARGIN,
        "exploratory_margin_within_90_ci": calc.exploratory_margin_within_90_ci,
        "cohens_dz": calc.cohens_dz,
        "rank_biserial_r": calc.rank_biserial_r,
        "bootstrap_mean_ci_95": [calc.bootstrap_mean_ci_95[0], calc.bootstrap_mean_ci_95[1]],
    }


def build_cho51_analysis_report(
    rows: Iterable[ScoreRow],
    *,
    shots_per_class: int = 5,
    cell_metrics_rows: Sequence[Mapping[str, Any]] | None = None,
    bootstrap_seed: int = 20261208,
    bootstrap_resamples: int = 10_000,
    experiment_freeze_signed: bool = False,
) -> dict[str, Any]:
    """Produce a complete canonical 51-target (df=50) analysis report payload."""
    if type(experiment_freeze_signed) is not bool:
        raise ValueError("experiment_freeze_signed must be an explicit bool")
    paired = build_cho51_paired_inputs(rows, shots_per_class=shots_per_class)
    primary = calculate_51_target_paired_inference(
        paired.paired_differences,
        expected_subjects=CHO51_TARGET_SUBJECTS,
        alternative="greater",
        bootstrap_seed=bootstrap_seed,
        bootstrap_resamples=bootstrap_resamples,
    )
    desc_names = tuple(sorted(paired.descriptive_contrasts))
    desc_calcs = {
        name: calculate_51_target_paired_inference(
            paired.descriptive_contrasts[name],
            expected_subjects=CHO51_TARGET_SUBJECTS,
            alternative="two-sided",
            bootstrap_seed=bootstrap_seed + idx + 1,
            bootstrap_resamples=bootstrap_resamples,
        )
        for idx, name in enumerate(desc_names)
    }
    holm_p = holm_bonferroni_adjust([desc_calcs[name].wilcoxon_p_value for name in desc_names])
    descriptive_report = {
        name: {
            **_calculations_to_dict(desc_calcs[name]),
            "exploratory_holm_bonferroni_p": holm_p[idx],
            "confirmatory_family": "none_descriptive_only",
        }
        for idx, name in enumerate(desc_names)
    }
    method_summaries = {
        method: summarize_method_scores(paired.subject_means_by_method[method])
        for method in CHO51_METHODS
    }
    calibration_summary = (
        summarize_cell_calibration_and_collapse(cell_metrics_rows)
        if cell_metrics_rows is not None
        else None
    )
    return {
        "schema": "cho51_paired_analysis_report_v1",
        "dataset": "cho2017",
        "evaluation_targets": list(CHO51_TARGET_SUBJECTS),
        "excluded_dev_target": "subject_01",
        "target_subject_count": 51,
        "degrees_of_freedom": 50,
        "shots_per_class": shots_per_class,
        "admitted_cell_count": len(paired.aggregation.admitted_digests),
        "secondary_superiority_family": "empty",
        "margin_interpretation": "exploratory_only_not_formal_tost",
        "experiment_freeze_signed": experiment_freeze_signed,
        "engineering_only": not experiment_freeze_signed,
        "scientific_evaluation": experiment_freeze_signed,
        "primary_contrast_lora_minus_linear": _calculations_to_dict(primary),
        "descriptive_contrasts": descriptive_report,
        "method_summaries": method_summaries,
        "calibration_and_collapse": calibration_summary,
    }
