# Continue this project

Updated 8 December 2026, Asia/Riyadh.

**Start here for next owner decisions (D1–D4):** Read
[owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md),
the [Pre-Freeze Engineering & Literature Diagnostic Brief](docs/phase2/cho51_subject02_four_method_engineering_diagnostics_20261207.md),
and the three 8 December Phase 2 readiness audits:
[production upgrade blueprint](docs/phase2/phase2_production_upgrade_blueprint_20261208.md),
[storage & capacity audit](docs/phase2/phase2_storage_capacity_audit_20261208.md),
and [downstream analysis & decision register audit](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md).

**For the Cho2017 Deep benchmark**, both **Option A (Windows-host 260/260
deterministic)** and **Option B (pure Linux container 260/260 deterministic)**
are **complete and independently audited**:
- **Option A (`ACCEPTED_CANDIDATE_COMPARISON`):** all 44 retained `seed_71`
  (`subject_09`–`subject_52`) Deep fits ran on the matching Windows host runtime
  under deterministic cuDNN (`runs/coordination/cho2017_deep_deterministic_44_20261206_v2/`,
  with consumed predecessor `v1` preserved untouched). The 260/260 Windows-host
  deterministic Deep cohort (`216 + 44`) scored **`0.641296`** balanced accuracy
  (`SD 0.113351`, `+0.0259 pp` vs saved `0.641036`) and **remained fourth of
  seven methods**.
- **Option B (`ACCEPTED_LINUX_260_COMPARISON`, 0 findings):** all 260 Cho2017
  Deep fits (5 seeds × 52 subjects across 13 twenty-fit batches) ran inside the
  pinned Linux GPU container `thinking-interfaces:deep-cu130`
  (`runs/coordination/cho2017_deep_linux_260_20261206_v2/`, consumed `v1`
  preserved untouched with `10/10` exact repeatability; `2/2` exact single-fit
  control parity; audit
  [results-audit-v1.json](runs/coordination/cho2017_deep_container_260_review_20261206_v3/results-audit-v1.json)).
  The pure Linux 260-fit Deep cohort scored **`0.637646`** (`SD 0.113998`,
  `95% CI [0.605909, 0.669383]`, paired Linux−Windows delta `-0.3650 pp`,
  `SD 3.7602 pp`, `112` positive / `136` negative / `12` equal) and **remained
  fourth of seven methods**.
- The two-control replay (`runs/coordination/cho2017_deep_container_replay_20261206_v1/`)
  and discrepancy discriminator (`runs/coordination/cho2017_deep_container_discrepancy_20261206_v1/`)
  isolated the cross-OS difference to 1–4 float32 ULPs in CPU
  `Tensor.uniform_(a, b)` / `xavier_uniform_`.
Read [HANDOFF.md](HANDOFF.md#cho2017-deep-benchmark) and [SUGGESTIONS.md](SUGGESTIONS.md).

**For Phase 2 four-method `subject_02 / five shots / repetition 1` engineering
observations** (first-tranche Cho methods declared in
[proposed_four_method_candidates.json](runs/phase2/freeze_readiness/20260923_cho60hz_scope/proposed_four_method_candidates.json):
`labram_lora`, `eegnet`, `labram_linear`, `labram_full`; default
`runs/phase2/selected_sources/`, `selection_evidence/`, and `recorder/`
untouched; `subject_03`–`subject_52` never queried as targets; `0` `subject_02`
source leakage):
- **`labram_lora` (`5/5` first-tranche seeds complete & audited,
  `ACCEPTED_ENGINEERING_OBSERVATION`, 510 LOSO folds / 26,265 steps, `4/225`
  trainable tensors changed, `221` frozen bit-identical, `scale=0.25`):**
  - `seed 11` (`lr_2e-3`): [run 20261206_v1](runs/coordination/cho51_lora_engineering_observation_run_20261206_v1/summary.json),
    store `runs/phase2/cho51_lora_selected_store_20261206_v1/`, audit
    [results-audit-v1.json](runs/coordination/cho51_lora_engineering_observation_review_20261206_v1/results-audit-v1.json).
  - `seed 23` (`lr_1e-3`): [run 20261207_v1](runs/coordination/cho51_lora_engineering_observation_run_20261207_v1/summary.json),
    store `runs/phase2/cho51_lora_selected_store_seed23_20261207_v1/`, audit
    [results-audit-v1.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v1.json).
  - `seed 37` (`lr_2e-3`): [run 20261207_v2](runs/coordination/cho51_lora_engineering_observation_run_20261207_v2/summary.json),
    store `runs/phase2/cho51_lora_selected_store_seed37_20261207_v1/`, audit
    [results-audit-v2-seed37.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v2-seed37.json).
  - `seed 53` (`lr_1e-3`): [run 20261207_v3](runs/coordination/cho51_lora_engineering_observation_run_20261207_v3/summary.json),
    store `runs/phase2/cho51_lora_selected_store_seed53_20261207_v1/`, audit
    [results-audit-v3-seed53.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v3-seed53.json).
  - `seed 71` (`lr_1e-3`): [run 20261207_v4](runs/coordination/cho51_lora_engineering_observation_run_20261207_v4/summary.json),
    store `runs/phase2/cho51_lora_selected_store_seed71_20261207_v1/`, audit
    [results-audit-v4-seed71.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v4-seed71.json).
- **`eegnet` (`5/5` first-tranche seeds complete & audited,
  `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings, 510 LOSO folds / 26,265
  steps, `12/21` params changed, `9` BatchNorm buffers bit-identical,
  `BCIAnchorManifestRunner.predict_target` parity):**
  - `seed 11` (`lr_1e-3`, 100% bit-exact vs consumed `v1`): [run v2](runs/coordination/cho51_three_method_obs_eegnet_seed11_20261207_v2/summary.json),
    store `runs/phase2/cho51_eegnet_selected_store_seed11_20261207_v2/`, audit
    [results-audit-eegnet-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seed11.json)
    (consumed `v1` in `cho51_three_method_obs_eegnet_seed11_20261207_v1/` uncovered
    an upstream bug in protected `evaluation/phase2_cho_source_restore.py:610-613`
    omitting `maximum_weights_bytes`, worked around without modifying protected
    source in `cho51_three_method_observation_v2`).
  - `seeds 23, 37, 53, 71` (`lr_1e-3` on `23`/`53`, `lr_2e-3` on `37`/`71`):
    [seed 23](runs/coordination/cho51_three_method_obs_eegnet_seed23_20261207_v1/summary.json),
    [seed 37](runs/coordination/cho51_three_method_obs_eegnet_seed37_20261207_v1/summary.json),
    [seed 53](runs/coordination/cho51_three_method_obs_eegnet_seed53_20261207_v1/summary.json),
    [seed 71](runs/coordination/cho51_three_method_obs_eegnet_seed71_20261207_v1/summary.json),
    isolated stores `runs/phase2/cho51_eegnet_selected_store_seed{23,37,53,71}_20261207_v1/`,
    cohort audit [results-audit-eegnet-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json).
- **`labram_linear` (`5/5` first-tranche seeds complete & audited,
  `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings, 510 LOSO folds / 26,265 steps,
  `2/223` head tensors changed, `221/221` frozen backbone tensors verified
  bit-identical to pinned pretrained LaBraM across all 5 seeds):**
  - `seed 11` (`lr_2e-3`): [run v1](runs/coordination/cho51_three_method_obs_labram_linear_seed11_20261207_v1/summary.json),
    store `runs/phase2/cho51_labram_linear_selected_store_seed11_20261207_v1/`,
    audit [results-audit-labram-linear-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seed11.json).
  - `seeds 23, 37, 53, 71` (`lr_1e-3` on `23`/`53`/`71`, `lr_2e-3` on `37`):
    [seed 23](runs/coordination/cho51_three_method_obs_labram_linear_seed23_20261207_v1/summary.json),
    [seed 37](runs/coordination/cho51_three_method_obs_labram_linear_seed37_20261207_v1/summary.json),
    [seed 53](runs/coordination/cho51_three_method_obs_labram_linear_seed53_20261207_v1/summary.json),
    [seed 71](runs/coordination/cho51_three_method_obs_labram_linear_seed71_20261207_v1/summary.json),
    isolated stores `runs/phase2/cho51_labram_linear_selected_store_seed{23,37,53,71}_20261207_v1/`,
    cohort audit [results-audit-labram-linear-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json).
- **`labram_full` (`5/5` first-tranche seeds complete & audited,
  `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings — closes full `20/20`
  four-method × five-seed `subject_02` cohort, 2,040 total LOSO folds / 105,060
  steps, `211/223` tensors changed with `12` softmax-invariant `k_norm.bias`
  tensors unchanged across all 5 seeds):**
  - `seed 11` (`v2`, `lr_1e-3`, 100% bit-exact Stage 1 repeatability vs consumed `v1`):
    [run v2](runs/coordination/cho51_three_method_obs_labram_full_seed11_20261207_v2/summary.json),
    store `runs/phase2/cho51_labram_full_selected_store_seed11_20261207_v2/`,
    audit [results-audit-labram-full-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seed11.json)
    (consumed `v1` preserved untouched in
    [abort_summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed11_20261207_v1/abort_summary.json),
    audit [results-audit-labram-full-seed11-stage1.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seed11-stage1.json)).
    - `seeds 23, 37, 53, 71` (`lr_2e-3` on `23`/`53`, `lr_1e-3` on `37`/`71`):
    [seed 23](runs/coordination/cho51_three_method_obs_labram_full_seed23_20261207_v1/summary.json),
    [seed 37](runs/coordination/cho51_three_method_obs_labram_full_seed37_20261207_v1/summary.json),
    [seed 53](runs/coordination/cho51_three_method_obs_labram_full_seed53_20261207_v1/summary.json),
    [seed 71](runs/coordination/cho51_three_method_obs_labram_full_seed71_20261207_v1/summary.json),
    isolated stores `runs/phase2/cho51_labram_full_selected_store_seed{23,37,53,71}_20261207_v1/`,
    cohort audit [results-audit-labram-full-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json).
- **20/20 torch-free reconciliation & adaptation diagnostics (`ACCEPTED_COHORT_RECONCILIATION`, 0 findings on untouched `ce4b3356...`):**
  [cho51_four_method_cohort_reconcile_20261207_v1](runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/reconciliation.json)
  (runner `cho51_four_method_cohort_reconcile_v3`, audit
  [results-audit-v1.json](runs/coordination/cho51_four_method_cohort_reconcile_review_20261207_v3/results-audit-v1.json))
  diagnosed `labram_lora ≈ labram_linear` (`794/795` identical query predictions),
  `labram_full` `38.82%–76.08%` LOSO fold collapse (`patch_embed` `6.60%–14.16%`
  shift), and chance-level smoke budgets (`0.501–0.503` BA).
- **Audited upstream bounded-restore fix (`ACCEPTED_CODE_FIX`, 0 findings, post-fix provenance `ced15bee...`):**
  [evaluation/phase2_cho_source_restore.py](evaluation/phase2_cho_source_restore.py)
  and [evaluation/phase2_selected_source_store.py](evaluation/phase2_selected_source_store.py)
  (plus 2 regression test files) independently reviewed in
  [code-review-v2.json](runs/coordination/cho51_upstream_restore_fix_review_20261207_v1/code-review-v2.json);
  full-repo static & test health verified (`ruff=0` across `359` files, `mypy --strict=0` across `131` package files, **`152/153` pytest files passed** with sole pre-existing failure `tests/test_contract_freeze.py` from `core/run_record.py` vs `2026-08-31` `configs/contract_freeze.toml`); uncommitted pending owner authorization.
- **Excluded-dev `subject_01` GPU Pre-Freeze Pilots #1–#3 (`E112`, `E116`, `E117`; all 3 complete & audited strictly on `subject_01` only, `0/1,020` scientific cells):**
  - **Pilot #1 (`ACCEPTED_ENGINEERING_SENSITIVITY_PILOT`, `0` findings, `20/20` runs, `1,945.37s` worker):** [summary.json](runs/coordination/cho51_prefreeze_sensitivity_20261208_v2/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_sensitivity_review_20261208_v3/results-audit-v1.json) — proved `EEGNet` BN+`AdamW` jump (`0.491 -> 0.716`, `36.6s`), 12-block `LoRA+` separation (`100% -> 56.9%–60.0%` linear argmax, `0.450 -> 0.619`), `LaBraM Full` LLRD collapse fix (`100% -> 0%`, `patch_embed Δ` cut `345×`, up to `0.731`), and `~44.5-day` 51-fold inner-LOSO bottleneck vs `~24–44h` single-fit projection.
  - **Pilot #2 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings, `21` fits / `252` support evals / `273` rows, `2,645.68s` worker):** [summary.json](runs/coordination/cho51_prefreeze_regularization_ablation_20261208_v2/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_regularization_ablation_review_20261208_v3/results-audit-v1.json) — proved bit-exact cached frozen-feature `labram_linear` (`0.0` same-batch diff, `3.41e-5` cross-batch, `13.10s` extract -> `2.25s/fit`, `34.6×` speedup), `EEGNet` 4-shot scaling (`0.613 -> 0.708 -> 0.750` at 20-shot with `ls=0.1`, `0` collapses, `head_only_ls01` protecting 1-shot at `0.615`), and the critical negative LaBraM finding that stacking `drop_prob=attn_drop_prob=drop_path_prob=0.1` (`48` stochastic gates) stalls 3–5 ep convergence at `loss=0.696–0.701` (`0sh_BA=0.500–0.508`).
  - **Pilot #3 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings, `15` fits / `180` support evals / `195` rows, `3,270.91s` worker):** [summary.json](runs/coordination/cho51_prefreeze_labram_nodrop_ablation_20261208_v1/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_labram_nodrop_ablation_review_20261208_v1/results-audit-v1.json) — closed the Pilot #1/#2 gap (`drop=0.0, ls=0.1`) with **`0/156` collapses** across `LoRA+` & `Full LLRD`, 100% cross-pilot deterministic parity on cached `labram_linear` (`4.1s/fit`), `LoRA+ e5` `0sh=0.6813` / `reg_l2sp 1–20sh=0.6625–0.6813` (`ECE 0.064–0.088`, `+16.0 pp` vs linear), and `Full LLRD e3` (`188.2s`, `0sh=0.6688`, `1sh=0.6938`, `5sh head_only=0.6729`, `20sh unreg=0.6958` up to `0.738`, `ECE 0.033–0.109`, dominating `e5` in BA, ECE & speed) — locking a **`~31.8 GPU-hour`** full-study budget.
  - **Phase 2 Production Blueprint, Storage Audit, & Downstream Analysis Readiness Audit (`E113`–`E115`):** [blueprint](docs/phase2/phase2_production_upgrade_blueprint_20261208.md), [storage audit](docs/phase2/phase2_storage_capacity_audit_20261208.md), and [downstream audit](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md).
  - **Completed 4-Stage Production Phase 2 v2 Upgrade & Real-Data `subject_01` E2E Qualification (`E118`–`E120`, provenance `2d3c2857...`, `0` findings):**
    - Stages 1–2 ([code-review-v3.json](runs/coordination/cho51_phase2_v2_stage12_review_20261208_v1/code-review-v3.json), `ACCEPTED_CODE_CHANGE`): synced `configs/contract_freeze.toml` (`verify_contract_freeze=True`), fixed `256`/`5253` hardcodes, and implemented opt-in `fixed_preregistered_v2` primitives (`adaptation/v2_training.py`, `source_selection.py`, `labram_source.py`, support runners) + CUDA VRAM staging & `maximum_retained_bytes=0` host-RAM optimization ([source-review-v2.json](runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/source-review-v2.json)).
    - Stages 3A–3B ([code-review-v3.json](runs/coordination/cho51_phase2_v2_stage3_review_20261208_v1/code-review-v3.json), `ACCEPTED_CODE_CHANGE`): wired opt-in v2 `fixed_preregistered_v2`, `sparse_frozen_init_v2`, single-copy evidence, isolated stores/shots, `allow_frozen`, EEGNet `drop_prob=0.0` restore parity, and additive `ece_10bin`/`cohen_kappa`/`pred_class_counts`/`single_class_collapsed` cell persistence across 12 modules, plus canonical 51-target (`df=50`) `prepare_cho51_route` & [evaluation/phase2_cho51_analysis.py](evaluation/phase2_cho51_analysis.py).
    - Stage 4 ([qual_summary.json](runs/coordination/cho51_production_v2_e2e_qual_20261208_v2/qual_summary.json), [results-audit-v1.json](runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/results-audit-v1.json), **`ACCEPTED_ENGINEERING_QUALIFICATION`**, `0` findings): repo-wide `ruff=0`, `mypy --strict=0` (`200` source files), `verify_contract_freeze=True`, `9/9` frozen hashes verified, `155/156` pytest files (`1,099` passed + `1,137` subtests; lone `test_phase2_cho_sweep.py` disk-headroom hit vs `20.0 GiB` `_storage_guard`), and real-data RTX 4080 `subject_01` E2E production run (`896.9s` wall, `23.908 MiB` isolated footprint, `0/4` collapses, `4/4` exact restore parity & auditor-verified `verify_cho_selected_source_state`, `eegnet 0.71875`, `labram_linear 0.51875` / sparse `1,752 B`, `labram_lora 0.73125` / `+21.25 pp` vs linear / sparse `311,952 B`, `labram_full 0.62500`). Scientific cells remain `0/1,020` (`experiment_freeze_signed: false`).

**For supplied-data BD1 C11, P3 custody verifier, LoRA multi-seed binder, and
three-method binder work**, following the 4-part independent read-only session
meta-audit ([audit-report-v1.json](runs/coordination/cho51_session_meta_audit_20261207_v1/audit-report-v1.json),
resolutions in [audit-resolution-v1.json](runs/coordination/cho51_session_meta_audit_20261207_v1/audit-resolution-v1.json)),
all actionable findings were remediated in versioned successors (`tables_v3`,
`fsm_v4`, `custody_verifier_v5`, `multiseed_binding_v3`, `held_tests_v7`,
`observation_v4`) and extended with the torch-free three-method binder
`cho51_three_method_binding_v3` (`ACCEPTED_SOURCE_ONLY`, 0 findings,
[source-review-v3.json](runs/coordination/cho51_three_method_binding_review_20261207_v3/source-review-v3.json))
and runner `cho51_three_method_observation_v2` (`ACCEPTED_SOURCE_ONLY`, 0
findings, [source-review-v2.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/source-review-v2.json)).
Latest held-test runner `cho51_supplied_held_tests_v8` passed independent
static review ([source-review-v8.json](runs/coordination/cho51_supplied_held_tests_review_20261207_v8/source-review-v8.json))
and bounded dual-compiler warnings-as-errors + isolated Python execution
(`ACCEPTED_SUPPLIED_TEST_RESULTS`,
[cho51_supplied_held_tests_run_20261207_v5](runs/coordination/cho51_supplied_held_tests_run_20261207_v5/summary.json),
audit [results-audit-v1.json](runs/coordination/cho51_supplied_held_tests_review_20261207_v8/results-audit-v1.json)):
- **BD1 C11 (`7/7` self-tests, `17` C files, `0` warnings under MSVC `/std:c11
  /W4 /WX` and Clang `-std=c11 -Wall -Wextra -Wpedantic -Werror`):**
  `bd1_e1_source_v1`, `bd1_e1_record_tests_v2`, `bd1_e1_s0_capture_v1`/
  `tests_v2`, `bd1_e1_resource_sample_v1` (`sample.c` `PASS_STATIC_NO_DEFECTS`)/
  `tests_v2`, closed tag/effect/schedule tables `bd1_e1_tables_v3`, and pure C11
  FSM + single-invocation `S0` driver + FIPS 180-4 SHA-256 `bd1_e1_fsm_v4`.
- **Isolated Python (`8/8` suites, `71/71` checks, `7/7` torch-free, `34/34`
  pinned inputs, `56/56` deep `reference_pins`, `0` new `.pyc`):**
  `witness_v1` (12/12), `binding_v1` (21/21), `observation_v1` (3/3),
  `record_v2` (5/5), `snapshot_v3` (4/4), P3 local custody-boundary fail-closed
  verifier `cho51_custody_verifier_v5` (9/9, all 48/48 `acceptance-cases.json`),
  pure-Python multi-seed LoRA binder `cho51_lora_multiseed_binding_v3` (8/8),
  and pure-Python three-method binder `cho51_three_method_binding_v3` (9/9,
  covering `eegnet`, `labram_linear`, `labram_full` across all 5 seeds / 30
  recipes). Hardened LoRA runner `cho51_lora_engineering_observation_v4` is
  `ACCEPTED_SOURCE_ONLY` ([source-review-v4.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v4/source-review-v4.json)).
- **Offline BD1 E1 C11-vs-Python cross-verifier (`ACCEPTED_SUPPLIED_CROSS_VERIFICATION`, 0 findings):**
  [bd1_e1_cross_verify_v2](tools/local_validation/bd1_e1_cross_verify_v2/README.md)
  ([source-review-v2.json](runs/coordination/bd1_e1_cross_verify_review_20261208_v2/source-review-v2.json);
  `v1` preserved `CHANGES_REQUIRED`) ran into
  [bd1_e1_cross_verify_20261208_v1](runs/coordination/bd1_e1_cross_verify_20261208_v1/summary.json)
  (audit [results-audit-v1.json](runs/coordination/bd1_e1_cross_verify_review_20261208_v2/results-audit-v1.json)):
  `9/9` negative-tamper oracle tests + **`164/164`** differential vectors across
  7 categories directly vs `packing.json` and Python stdlib reference codecs,
  bitwise-identical `7,964` B raw stdout (`10acc1da...`) on MSVC `/WX` & Clang `-Werror`.

For native source work, `H0` remains `H0_NOT_ESTABLISHED`, `E1` remains
`REFUSED_UNADMITTED`, `P` stays disabled, `bootstrap004` stays
`FAILED_UNRELEASED_CONSUMED`, `diagnostics005` stays unactivated,
`actual_restart_observed` remains `false`, and `0/40` BD1 design obligations are
qualified: an adopted `H0` host/provider and original capture/final-writer
evidence remain open. Accepted final scientific cells remain **0/1,020** and the
experiment freeze stays unsigned. Read
[HANDOFF.md](HANDOFF.md#phase-2-lora-evidence-gate) and
[SUGGESTIONS.md](SUGGESTIONS.md).

1. Read [HANDOFF.md](HANDOFF.md) for the actual engineering state and next step.
2. Read [the project execution policy](docs/PROJECT_EXECUTION_POLICY.md#same-project-collaboration).
3. On a new Windows clone, follow [WINDOWS_SETUP.md](WINDOWS_SETUP.md).
4. Inspect the local Git state and relevant source/evidence before editing.
   Capture current identities before any later admitted operation.

Root owns this project's scheduling and admission. No outside chat response,
shared schedule or external decision is needed. Keep independent review and
the applicable resource, containment, cleanup and evidence requirements.

## Resume target

**Active 8 December resume focus:** Obtain owner sign-off on Decisions D1–D4 ([owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md), now finalized with all three audited excluded-dev pilots `E112`/`E116`/`E117`) plus the 7-item Decision Register checklist (`E115`), and execute the 4-stage production Phase 2 upgrade (`E113`–`E115`). The paragraphs below preserve the historical P3/BD1 native baseline context.

The [local validation contract](docs/phase2/cho51_p3_local_validation_contract_20261029.md)
has independent design acceptance. It binds 117 candidate cases, 34 successor
controls and 26 qualification scenarios to separate qualification, preparation,
loader/collection, validation and closeout stages. The two retired shared-window
controls are explicitly replaced by local-window controls.

The [P2 dependency map and file-only caller](docs/phase2/cho51_p3_dependency_preparation_20261029.md) have accepted Q10 qualification (198 methods, eight UTC controls, two native fault controls and three sharing checks) and accepted P10 physical preparation: 20,406 files, 888 native images and 4,843 dependency edges. The 105.32-second run completed full final input verification and owned cleanup. Earlier failures and unknown cleanup remain frozen; physical preparation does not qualify loader/ABI behavior.

The [native-memory bootstrap and refreshed preparation](docs/phase2/cho51_p3_native_memory_bootstrap_20261031.md) are implemented and source-reviewed. Fresh native-bootstrap Q2 accepted 368 methods and all required controls, including two actual P-bootstrap cases. Separately admitted P2 returned successfully in 116.96 seconds, reporting 21,115 files, 893 native images and 4,847 dependency edges, full final verification and owned cleanup. P physical preparation is independently accepted for this operation.

The [BD1 B0/B1 provider/driver and qualification-entry design](docs/phase2/cho51_p3_b0b1_design_20261103.md) is independently accepted for design only. Eight files define proposed native G0/S0 under an independently adopted H0, a distinct one-request E1_PROTOCOL entry, witness ownership and conditional fixed-record packing. No test child or Q/S discovery is part of E1. Source remains1125/51, fixed Q360/S140 and765 exact held rows; no new methods or execution. All33 report roles and16 closeout roles remain unchanged; P stays disabled.

The [PC1 supplied implementation](docs/phase2/cho51_p3_pc1_implementation_20261103.md), PC1 design and whole-operation predecessors remain frozen. BD1's40 scenarios join all32 PC1,32 whole-operation,32 CM6 and24 S140 scenarios as unqualified obligations. Conditional byte fit does not establish original H0 availability/isolation, full populations, final M witness retention or complete capture/closure/resource feasibility.

The [checkout audit](docs/phase2/cho51_resume_audit_20261205.md) found the reviewed BD1 design and
no verifiable v4 source package. H0 remains unestablished, E1 remains
unadmitted and P is disabled. The retained source and review pins are
needed to verify the reported v4 milestone.

The [bounded resolver](docs/phase2/cho51_p3_bounded_resolver_20261031.md) and [supplied-data codec](docs/phase2/cho51_p3_lossless_codec_implementation_20261101.md) retain their accepted scoped evidence. The [fixed probe](docs/phase2/cho51_p3_probe_implementation_20261101.md) remains source-reviewed but fresh Q is NOT ACCEPTED: six consumed attempts, latest32 method and three sharing passes followed by a later control deadline and incomplete final verification. Latest owned cleanup is established;8bf386d1 final caller,6f9c898c final caller/outer/bootstrap and131bc595 outer/bootstrap custody remain UNKNOWN. Historical [QD a1f12701](docs/phase2/cho51_p3_qd_execution_20261102.md) retains59/42 timing records,37.7609334s prefix,45.4523028s external return, final verification and owned closure, but overall INCOMPLETE_REFUSED for17/16 closeout accounting. No repair, retry or second QD is inferred. [SC1](docs/phase2/cho51_p3_sc1_implementation_20261102.md) and the [HB1 design](docs/phase2/cho51_p3_host_binding_design_20261102.md) remain frozen source/design predecessors;54 SC1 and10 QD methods,24 HB/40 SC/36 diagnostic scenarios remain unqualified. Complete-Q timing/output feasibility is NOT_ESTABLISHED.

Full Q probe32/100/384 and every control remain held; all guards remain. No original-package-path custody, continuation or debt discharge is established. All18,793 resolver rows,13,406 inventory occurrences,724 queues,1,782 frontiers,1,786 binding loads and3,972 effects remain open. Complete continuation is INFEASIBLE_UNDER_CURRENT_GUARDS: at least31,002 rows against24,000; conditional node/raw-byte findings retain scope. G2 is INCOMPLETE_REFUSED; candidate117/V34 and science remain unexecuted. Old failures stay consumed; documentation does not refresh P custody or census.

The [accepted v8 inventory](docs/phase2/cho51_p3_inventory_observation_20261029.md)
remains a 742-file current-byte observation with 19 passing tests. The 117
candidate tests and 34 successor controls remain unexecuted. Bootstrap004 stays
consumed, diagnostics005 held, custody UNRESOLVED and006 unadmitted. Scientific
cells remain 0/1020. The new scoped policy replacement takes effect only through
implementation-specific adoption; the full-restart claim remains unchanged.

Do not replay historical helpers, launchers, grants, native preparations or
spent attempts. Older executable contracts retain their original dependencies
and require a reviewed successor before use under the current workflow.
Neither a new machine nor a policy change creates proof of historical cleanup.

The [3 November engineering checkpoint](docs/phase2/cho51_push_checkpoint_20261103.md)
publishes the reviewed supplied implementations and designs through BD1, plus a
selected inert source/evidence packet. In a fresh clone, original runs/ links
can be resolved through that packet's original-path-to-copy manifest when listed;
other live historical artifacts remain local. The containing commit is the
publication context after its successful push, with05b3a88 as predecessor.
Publication is not runtime admission. Retained Python3.12.14 supported earlier
engineering observations after the app-managed base disappeared; the old .venv
base remains unavailable. Establish fresh source/runtime pins before execution.
Use [the evidence index](docs/where%20are%20we/EVIDENCE_INDEX.md) to locate the
accepted engineering packets and unchanged failed records.

## Restoration limits

Git contains source, configuration and metadata. Original public recordings,
processed caches, selected weights and environments may require separate
authenticated restoration. The historical Windows snapshot is dated evidence.
Its source identity checks and archived quality results do not certify a changed
source or a new runtime.

Scientific targets remain02–52/source cohort52. Gate A has narrow retrospective
acceptance; the final experiment freeze is unsigned and final scientific cells
remain 0/1020. The broader [project plan](docs/where%20are%20we/PROJECT_PLAN.md)
does not itself admit the study.

Earlier full continuation pages are retained in
[the documentation history](docs/history/project_focus_20261028/README.md).
Historical scheduling instructions are superseded by the active policy.
