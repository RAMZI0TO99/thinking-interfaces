# Pre-Freeze Engineering & Literature Diagnostic Brief: 20/20 Cho2017 `subject_02` Four-Method Cohort

**Date:** 7 December 2026 (Asia/Riyadh)  
**Scope:** Strictly `engineering_only` (`scientific_evaluation: false`, `experiment_freeze_signed: false`, **0/1,020** accepted scientific cells). `subject_03`–`subject_52` were never queried as outer targets; default Phase 2 stores, `runs/benchmark/`, and frozen evidence remain untouched.  
**Audited evidence source:** [reconciliation.json](../../runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/reconciliation.json), [diagnostics.json](../../runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/diagnostics.json), [cohort_table.csv](../../runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/cohort_table.csv), independently audited as `ACCEPTED_COHORT_RECONCILIATION` (`0` blocking findings) in [results-audit-v1.json](../../runs/coordination/cho51_four_method_cohort_reconcile_review_20261207_v3/results-audit-v1.json) on untouched repo provenance `ce4b3356...` (`git_commit=4cb036c9...`).

---

## Executive Summary (Actionable Before Experiment Freeze Sign-Off)

All **20/20** first-tranche `subject_02 / five shots / repetition 1` engineering observations (`labram_lora`, `eegnet`, `labram_linear`, `labram_full` × seeds `11, 23, 37, 53, 71`) completed cleanly (`2,040` LOSO folds, `105,060` gradient steps, `0` `subject_02` source leakage, `20/20` official manifest-runner bit-exact parity, `20/20` torch-free `PERMITTED_CHANGES` binding, `40/40` pairwise distinct pre+post model states).

While the **engineering pipeline is fully validated**, quantitative diagnostics on the **unratified** first-tranche hyperparameter template ([proposed_four_method_candidates.json](../../runs/phase2/freeze_readiness/20260923_cho60hz_scope/proposed_four_method_candidates.json), `status: "proposed_unratified"`) expose **three severe training-regime defects** that the owner should address **before** signing the 1,020-cell scientific experiment freeze:

1. **Primary-contrast degeneracy (`labram_lora` ≈ `labram_linear`):** Under the unratified single-module (`backbone.blocks.11.attn.qkv`), `rank=4`, `alpha=1.0` (`scaling=0.25`), plain-SGD (`51` source steps + `1` support step) template, `labram_lora` perturbs `W_qkv` by at most **`7.51 × 10⁻⁵`** (`0.0075%` relative Frobenius norm), produces **`max |Δlogit| = 0.003424`** across all `795` `subject_02` query trials, and matches `labram_linear` on **`794/795` (`99.87%`)** query predictions (`4/5` identical confusion matrices; `5/5` identical winning LR; mean paired query contrast `+0.125 pp` driven by 1 boundary trial at margin `0.000225`). Signing the 1,020-cell freeze with this template would test a near-null LoRA perturbation rather than a meaningful LoRA vs linear contrast.
2. **`labram_full` instability and single-class collapse:** Under plain SGD without `AdamW`, warmup, or layer-wise learning rate decay (LLRD), `labram_full` suffers single-class collapse on **`38.82%` (`99/255`)** of inner LOSO folds at `lr=1e-3` and **`76.08%` (`194/255`)** at `lr=2e-3`, and was single-class collapsed pre-support on **`4/5`** seeds on `subject_02`. Its input `patch_embed` conv layers shift **`6.60%–14.16%`** relative Frobenius norm—**`15×–40×` larger** than transformer blocks `0..11` (`0.20%–0.83%`).
3. **Smoke-scale step budget sits at chance across all four methods:** With `steps_per_subject=1` and `batch_size=2` for LaBraM (`100` trials/fold) or `batch_size=4` for EEGNet (`200` trials/fold across `50` subjects, vs `~10,000+` available trials), all four methods score **`0.5006–0.5031`** mean LOSO balanced accuracy (and `0.4845–0.4931` on `subject_02`), compared with `0.6569` for properly trained `EEGNet` on Cho2017 ([HANDOFF.md](../../HANDOFF.md#cho2017-deep-benchmark)).

---

## 1. Reconciled 20/20 Cohort Summary (`subject_02`, Engineering-Only)

| Method | Seeds | Winners (`1e-3` / `2e-3`) | Selected LOSO BA (mean ± SD) | Collapsed LOSO folds (`1e-3` / `2e-3`, out of 255) | Support loss (mean ± SD) | `subject_02` query BA (mean ± SD, eng.-only) | Query collapsed seeds | Changed / total tensors |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: | --- |
| `labram_lora` | `5/5` | `3 / 2` | `0.503127 ± 0.007032` | `2 (0.78%)` / `9 (3.53%)` | `1.3076 ± 0.9228` | `0.485775 ± 0.041024` | `0/5` | `4 / 225` |
| `labram_linear` | `5/5` | `3 / 2` | `0.503084 ± 0.006948` | `2 (0.78%)` / `9 (3.53%)` | `1.3077 ± 0.9229` | `0.484525 ± 0.040523` | `0/5` | `2 / 223` |
| `eegnet` | `5/5` | `3 / 2` | `0.500628 ± 0.005327` | `2 (0.78%)` / `14 (5.49%)` | `0.7110 ± 0.0159` | `0.493054 ± 0.034347` | `0/5` | `12 / 21` |
| `labram_full` | `5/5` | `3 / 2` | `0.501560 ± 0.002459` | `99 (38.82%)` / `194 (76.08%)` | `0.8116 ± 0.1730` | `0.486978 ± 0.024211` | `2/5` | `211 / 223` |

*Exact rational means from [reconciliation.json](../../runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/reconciliation.json): `labram_lora` `667591253/1326884000` (LOSO), `30701/63200` (query); `labram_linear` `6007801931/11941956000` (LOSO), `15311/31600` (query); `eegnet` `664275837/1326884000` (LOSO), `31161/63200` (query); `labram_full` `7340207/14634750` (LOSO), `30777/63200` (query).*

---

## 2. Discriminator 1: Why `labram_lora` and `labram_linear` Collapse Together

| Seed | Winner (both) | Pre-support `‖0.25·B@A‖_F / ‖W_qkv‖_F` | Post-support `‖0.25·B@A‖_F / ‖W_qkv‖_F` | Post-support head weight rel. diff | Query `max |Δlogit|` | Query `mean |Δlogit|` | Argmax agree (`159` trials) |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 11 | `lr_2e-3` | `4.74 × 10⁻⁵` | `4.78 × 10⁻⁵` | `2.54 × 10⁻⁴` | `0.001568` | `0.000365` | `159 / 159` |
| 23 | `lr_1e-3` | `1.88 × 10⁻⁵` | `1.88 × 10⁻⁵` | `9.37 × 10⁻⁵` | `0.000774` | `0.000148` | `159 / 159` |
| 37 | `lr_2e-3` | `7.50 × 10⁻⁵` | `7.51 × 10⁻⁵` | `5.03 × 10⁻⁴` | `0.003408` | `0.001661` | `159 / 159` |
| 53 | `lr_1e-3` | `3.15 × 10⁻⁵` | `3.21 × 10⁻⁵` | `2.65 × 10⁻⁴` | `0.001954` | `0.000454` | `159 / 159` |
| 71 | `lr_1e-3` | `5.25 × 10⁻⁵` | `5.23 × 10⁻⁵` | `2.23 × 10⁻⁴` | `0.003424` | `0.001035` | `158 / 159` (`|m|=0.000225`) |

**Root mechanism (verified directly at fresh zero-init on `subject_02` support, seed 11):**
- Because `lora_b` is initialized to exact zero (`adaptation/labram_lora.py`), the step-1 gradient on `lora_a` is identically **`0.0`** (`∂L/∂A = scale · Bᵀ · ∂L/∂(ΔW) = 0`), while `‖grad(lora_b)‖_F = 0.1935` is **`76×` smaller** than `‖grad(head.weight)‖_F = 14.7232`.
- Compounded by `scaling = alpha / rank = 1.0 / 4 = 0.25` (8× smaller than the standard `alpha = 2r` → `scaling = 2.0`), single-block placement (`blocks.11.attn.qkv` only, `1/12` blocks), plain stateless SGD without adaptive per-parameter preconditioning (`AdamW`), and only `51` source + `1` support steps, the resulting effective weight delta `0.25 · B @ A` reaches at most `0.0075%` of `‖W_qkv‖_F`, leaving `lora_a` essentially frozen (`‖lora_a‖_F` unchanged to 6 decimal places across the support step).
- **Literature alignment:** Hayou et al. (*LoRA+: Efficient Low Rank Adaptation of Large Models*, ICML 2024) prove mathematically that uniform learning rates on zero-initialized `B` and random `A` starve feature learning in small-step/large-width regimes and recommend asymmetric learning rates ($\eta_B \gg \eta_A$) plus adaptive optimization (`AdamW`). Recent EEG foundation-model PEFT studies on LaBraM/CBraMod/EEGPT apply LoRA across multiple transformer attention blocks (e.g., upper 4–12 blocks, `qkv` + `proj`), with `r ∈ {8, 16}`, `alpha = 2r`, and `AdamW`.

---

## 3. Discriminator 2: `labram_full` Collapse, `patch_embed` Amplification, & `k_norm.bias` Invariance

| Seed | Winner | Pre-support margin mean (`[min, max]`) | Pre-support class-0 frac | Post-support margin mean (`[min, max]`) | Post-support class-0 frac | `patch_embed` rel. Δ vs pretrained | Transformer blocks `0..11` rel. Δ range |
| ---: | --- | --- | ---: | --- | ---: | ---: | --- |
| 11 | `lr_1e-3` | `+1.6165` (`[+1.350, +2.006]`) | `1.000` (collapsed) | `+0.3698` (`[+0.147, +0.697]`) | `1.000` (collapsed) | **`0.06597`** (`6.60%`) | `0.00201 – 0.00444` |
| 23 | `lr_2e-3` | `-0.0029` (`[-0.231, +0.184]`) | `0.484` | `+0.0349` (`[-0.204, +0.228]`) | `0.648` | **`0.06875`** (`6.87%`) | `0.00206 – 0.00504` |
| 37 | `lr_1e-3` | `-1.3052` (`[-1.441, -1.097]`) | `0.000` (collapsed) | `-0.3551` (`[-0.488, -0.143]`) | `0.000` (collapsed) | **`0.06721`** (`6.72%`) | `0.00236 – 0.00616` |
| 53 | `lr_2e-3` | `+0.5765` (`[+0.336, +0.816]`) | `1.000` (collapsed) | `+0.0933` (`[-0.158, +0.356]`) | `0.830` | **`0.14163`** (`14.16%`) | `0.00217 – 0.00827` |
| 71 | `lr_1e-3` | `+1.0153` (`[+0.532, +1.468]`) | `1.000` (collapsed) | `+0.2861` (`[-0.253, +0.785]`) | `0.874` | **`0.09208`** (`9.21%`) | `0.00199 – 0.00673` |

- **Why `labram_full` collapses:** Without `AdamW`, linear warmup, and layer-wise learning rate decay (`layer_decay=0.65` in Jiang et al., *Large Brain Model for Learning Generic Representations with Tremendous EEG Data in BCI*, ICLR 2024), uniform SGD at `lr=1e-3..2e-3` drives a **`6.6%–14.2%`** perturbation into the input temporal conv stem (`patch_embed`)—`15×–40×` larger than the deep transformer blocks—destroying pretrained feature calibration and causing single-class collapse in `38.82%` (`lr_1e-3`) to `76.08%` (`lr_2e-3`) of inner LOSO folds and `4/5` pre-support `subject_02` models.
- **Exact architectural invariance (`k_norm.bias`):** Across all `60/60` (`5 seeds × 12 blocks`) `backbone.blocks.{0..11}.attn.k_norm.bias` tensors, `max |Δ| == 0.0` bit-for-bit against the pinned pretrained checkpoint (`53b752ed...`). In `braindecode/models/labram.py:1259-1280`, adding a key-independent bias to `K` adds a constant across keys to every row of `Q Kᵀ`, which cancels identically under softmax shift-invariance ($\partial\mathcal{L}/\partial b_k \equiv 0$). This is mathematically expected, not a bug.

---

## 4. Cross-OS Reproducibility Reminder (Cho2017 Deep Benchmark)

From our audited 260/260 Windows (`0.641296`, Rank 4/7) vs pure Linux container (`0.637646`, Rank 4/7) cohorts ([HANDOFF.md](../../HANDOFF.md#cho2017-deep-benchmark)), CPU `Tensor.uniform_(a, b)` with nonzero bounds differs by 1–4 float32 ULPs between MSVC (Windows) and GCC/libstdc++ (Linux) PyTorch `2.13.0+cu130` builds, producing `±14.74 pp` per-fit trajectory variance (`-0.3650 pp` paired mean) while preserving identical ranking and bit-exact intra-OS determinism. **For the 1,020-cell scientific freeze**, all cells in a scientific comparison should execute on **one pinned OS/container runtime** (or explicitly pin initialized weights across runtimes).

---

## 5. Concrete Pre-Freeze Recommendations for the Owner

Before ratifying the scientific candidate template and signing the 1,020-cell experiment freeze (still `0/1,020` scientific cells; all changes require explicit owner approval and a new versioned candidate template):

1. **Separate smoke-test step budgets from scientific training budgets:** Replace `steps_per_subject=1, batch_size=2` (`100` trials/fold) with multi-epoch or full-source-pass training (verifying on `subject_02` / `subject_01` development data that `eegnet` recovers nontrivial cross-subject accuracy near its `~0.60–0.66` benchmark regime before locking the freeze).
2. **Switch LaBraM optimization to `AdamW` + LLRD + warmup (matching Jiang et al., ICLR 2024):** Use `AdamW` (`weight_decay=0.05`, cosine decay, warmup) with `layer_decay ≈ 0.65` and lower peak LR (`~5e-5` to `5e-4`) for `labram_full` to prevent `patch_embed` shock and single-class collapse.
3. **Give `labram_lora` genuine representational capacity:** Expand LoRA targets beyond a single `blocks.11.attn.qkv` layer (e.g., upper 4–12 blocks `qkv` + `proj`), increase scaling (`alpha = 2 * rank`, e.g., `r=8, alpha=16`), use `AdamW` (and optionally LoRA+ $\eta_B > \eta_A$), and run more than `1` support step (e.g., `5–10` steps on the 5-shot support set) — verifying on `subject_02` that `‖scale · B @ A‖_F / ‖W‖_F` reaches a meaningful adaptation scale (`~10⁻²`) before freezing the scientific contrast `labram_lora - labram_linear`.
4. **Lock a single pinned OS/container runtime** across the entire 1,020-cell scientific roster so Windows-vs-Linux CPU RNG ULP drift cannot confound method contrasts.

---

## Explicit Non-Claims

`engineering_only: true`, `scientific_evaluation: false`, `experiment_freeze_signed: false`, `scientific_cells_added: 0` (`0/1,020`), `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004` `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, `0/40` BD1 design obligations qualified.
