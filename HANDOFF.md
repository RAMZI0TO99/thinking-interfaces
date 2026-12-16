# Project handoff

Updated 8 December 2026, Asia/Riyadh. Active work is focused exclusively on
Thinking Interfaces and governed by the
[project execution policy](docs/PROJECT_EXECUTION_POLICY.md).
Root owns scheduling, source review and run admission within this project.
There is no dependency on another project or external chat approval.

## Cho2017 Deep benchmark

The benchmark identity investigation led to separate reruns of 207 BCI IV 2a
fits and 721 Cho2017 neural fits. Of the 216 Cho2017 Deep fits, 207 changed
score on the first rerun. The Deep trainer now uses deterministic cuDNN
during the fit and prediction. All 216 were rerun with that fix. Across the
full frozen Cho2017 comparison, Deep scored 0.641036 balanced accuracy and ranked
fourth of seven. That frozen saved comparison still includes 44 earlier Deep
records (superseded only in the separate audited 260/260 candidate comparisons
below).

The archived Linux GPU image (`thinking-interfaces:deep-cu130`, archive SHA-256
`ed05860155da10b82d1cbdec18ed5f0b52821b223c7f82692fca546f52818f53`, 21 verified
layers matching config ID
`sha256:9921d2dcc3ff85f242814ef90a5140cf51d3ae9d0af658e80876ad6417df5d2f`, loaded
under Docker Desktop Engine `29.7.2` containerd OCI manifest
`sha256:b13bb45c7ead3a97d0a8da13bb19824c6b53f45d3d25bc37a73b796c835801cc`)
passed both GPU regression tests (0 skips on the current engine; archived
`deep-test.log`: `Ran 2 tests in 3.015s`) and all 142 package pins under
`--network none --gpus all` on the RTX 4080 Laptop GPU (driver `617.71`).

The bounded two-control real-data container replay ran under an independently
source-reviewed (`ACCEPTED_SOURCE_ONLY`, rev 3) versioned runner
([cho2017_deep_container_replay_v1](tools/local_validation/cho2017_deep_container_replay_v1/README.md))
with read-only input mounts and four fresh container runs
([replay_comparison.json](runs/coordination/cho2017_deep_container_replay_20261206_v1/replay_comparison.json),
[replay_comparison.csv](runs/coordination/cho2017_deep_container_replay_20261206_v1/replay_comparison.csv),
independently audited as `ACCEPTED_OBSERVATION_HELD_44_BATCH` in
[results-audit-v1.json](runs/coordination/cho2017_deep_container_replay_review_20261206_v1/results-audit-v1.json)):

- **Finding 1 (within-container determinism — PASSED):** Fresh container repeats
  matched bit-for-bit on `initial_weights`, `first_gradient`,
  `cuda_rng_after_first_batch`, `final_weights`, ordered `probabilities`,
  `decisions`, `balanced_accuracy`, and all 17 non-timing metrics for both
  controls (`subject_05`/seed 23: `0.5842105263157895`; `subject_48`/seed 53:
  `0.6947368421052631`).
- **Finding 2 (container vs saved host deterministic reference — FAILED):** Both
  controls diverged from the saved Windows host references
  (`subject_05`/seed 23: `0.5842105263157895` vs `0.7157894736842105`,
  `-13.16 pp`; `subject_48`/seed 53: `0.6947368421052631` vs
  `0.7315789473684211`, `-3.68 pp`) starting at `initial_weights` while
  `cuda_rng_after_first_batch` matched.
- **Smallest reproducible discrepancy ([discrepancy_summary.json](runs/coordination/cho2017_deep_container_discrepancy_20261206_v1/discrepancy_summary.json)):**
  Inputs, splits, preprocessing, `DataLoader` permutations, and
  `torch.empty(25, 1, 10, 1).uniform_(0.0, 1.0)` are 100% identical between
  Windows host and Linux container, but CPU `Tensor.uniform_(a, b)` with a
  nonzero lower bound (`uniform_(-0.1, 0.1)`, head-8 `max_abs_diff = 2.79e-9`,
  and `nn.init.xavier_uniform_` called on all 6 `Deep4Net` conv weights,
  head-8 `max_abs_diff = 1.49e-8`) differs by 1–4 float32 ULPs between the
  Windows and Linux PyTorch `2.13.0+cu130` builds (live Windows host check
  confirmed bit-identity between 1 and 24 CPU threads). Starting inside the
  Linux container from the exact Windows host `initial_weights` reproduced
  Windows host `first_gradient`, `cuda_rng_after_first_batch`, `final_weights`,
  `probabilities`, `decisions`, all 17 non-timing metrics, and
  `balanced_accuracy` (`0.7157894736842105` and `0.7315789473684211`)
  bit-for-bit on both controls. (Historical diagnostic caveats recorded in
  [audit-report-v1.json](runs/coordination/cho51_session_meta_audit_20261207_v1/audit-report-v1.json):
  the Dec 6 discrepancy probe ran ad-hoc without a versioned runner/admission,
  `container_discriminator.json` carries a UTF-8 BOM, raw `int32` ULP diffs in
  `discrepancy_summary.json` flipped sign on negative floats while magnitudes
  1–4 ULPs and the causal conclusion hold, and `discrepancy_summary.json:64`
  overstated single-threadedness relative to saved thread counts `24`/`16`;
  `cho2017_deep_container_replay_v1` was updated in place across rev 1→3 before
  strict versioned-directory preservation was applied to all subsequent
  packages.)

The 44-fit container batch remained **HELD** so Windows-host and Linux-container
initial-weight trajectories were not mixed. Under owner authorization (Option A),
the 44 retained `seed_71` (`subject_09`–`subject_52`) Cho2017 Deep fits were
executed on the exact matching Windows host runtime (`Python 3.12.16`,
`torch 2.13.0+cu130`, `CUDA 13.0`, `cuDNN 92000`, RTX 4080 Laptop GPU driver
`617.71`) via the independently reviewed (`ACCEPTED_SOURCE_ONLY`) versioned
runner ([cho2017_deep_host_44_v1](tools/local_validation/cho2017_deep_host_44_v1/README.md),
[source-review-v1.json](runs/coordination/cho2017_deep_host_44_review_20261206_v1/source-review-v1.json)):

- **Consumed attempt `v1` (preserved untouched):**
  [cho2017_deep_deterministic_44_20261206_v1](runs/coordination/cho2017_deep_deterministic_44_20261206_v1/abort_summary.json)
  completed 33/44 fits (`batch_01`–`batch_03`) before external VRAM contention
  dropped free VRAM to 2,925 MiB and `batch_04` failed closed (`rc=3221225725` /
  `0xc00000fd`, clean worker exit, frozen evidence verified unchanged).
- **Accepted attempt `v2` (`ACCEPTED_CANDIDATE_COMPARISON`):**
  [cho2017_deep_deterministic_44_20261206_v2](runs/coordination/cho2017_deep_deterministic_44_20261206_v2/candidate-verification.json)
  completed all 44 fits cleanly across four 11-fit batches and was independently
  audited in [results-audit-v1.json](runs/coordination/cho2017_deep_host_44_review_20261206_v1/results-audit-v1.json)
  (`0` blocking findings). Across the 33 overlapping cells with consumed attempt
  `v1`, all **33/33** matched identically across every non-timing metric
  (`0.0` max absolute float diff across raw records).
- **44-fit paired changes ([paired-44-scores.csv](runs/coordination/cho2017_deep_deterministic_44_20261206_v2/paired-44-scores.csv)):**
  42/44 changed balanced accuracy (`2/44` unchanged: `subject_27`, `subject_32`,
  whose ECE shifted); mean rose from `0.634232` to `0.635765` (`+0.1533 pp`,
  mean abs `3.5535 pp`, range `-13.16 pp` to `+8.95 pp`).
- **Candidate 1,820-record seven-method comparison ([candidate-method-comparison.csv](runs/coordination/cho2017_deep_deterministic_44_20261206_v2/candidate-method-comparison.csv), [candidate-grid.csv](runs/coordination/cho2017_deep_deterministic_44_20261206_v2/candidate-grid.csv)):**
  Combining `windows_host_deterministic_216` (216 prior deterministic Deep fits)
  and `windows_host_deterministic_44` (44 new deterministic Deep fits) yields
  **260/260** unique deterministic schema-3 Deep fits (0 retained legacy Deep
  cells). Deep's mean balanced accuracy moves from `0.641036` to **`0.641296`**
  (`SD 0.113351`, `95% CI [0.609739, 0.672853]`, `+0.0259 pp` vs saved
  deterministic grid, `+0.0310 pp` vs historical `0.640986`) and **remains
  fourth of seven** (`ea_eegnet` `0.703316`, `shallow` `0.674253`, `eegnet`
  `0.656904`, `deep` `0.641296`, `tangent_lr` `0.609559`, `ea_tangent_lr`
  `0.605460`, `fbcsp` `0.588322`).

In addition, **Option B (pure Linux container 260/260 deterministic cohort)**
completed cleanly in a separate directory without mixing runtimes, via the
independently reviewed (`ACCEPTED_SOURCE_ONLY`) runner
[cho2017_deep_container_260_v3](tools/local_validation/cho2017_deep_container_260_v3/README.md)
(`v1`/`v2` preserved untouched):

- **Consumed attempt `v1` (preserved untouched):**
  `runs/coordination/cho2017_deep_linux_260_20261206_v1/`.
- **Accepted attempt `v2` (`ACCEPTED_LINUX_260_COMPARISON`, 0 findings):**
  [summary.json](runs/coordination/cho2017_deep_linux_260_20261206_v2/summary.json),
  [paired-windows-vs-linux-260.csv](runs/coordination/cho2017_deep_linux_260_20261206_v2/paired-windows-vs-linux-260.csv),
  and [linux-deep-candidate-method-comparison.csv](runs/coordination/cho2017_deep_linux_260_20261206_v2/linux-deep-candidate-method-comparison.csv),
  independently audited in
  [results-audit-v1.json](runs/coordination/cho2017_deep_container_260_review_20261206_v3/results-audit-v1.json):
  all 260 cells (5 seeds × 52 subjects across 13 twenty-fit batches) passed
  `2/2` exact single-fit control parity across all 6 trace digests and 17
  non-timing metrics plus `10/10` exact `v1`-vs-`v2` repeatability.
- **Cross-OS comparison:** Pure Linux-260 Deep mean is **`0.637646`**
  (`SD 0.113998`, `95% CI [0.605909, 0.669383]`), **Rank 4/7** (unchanged across
  all seven methods), with paired Linux−Windows delta `-0.3650 pp`
  (`SD 3.7602 pp`, median `-0.5263 pp`, mean abs `2.8200 pp`, range `-14.74 pp`
  to `+14.74 pp`; `112` positive / `136` negative / `12` exact equal).

All nine frozen evidence hashes and the portable Docker archive
(`3,194,737,249` B, SHA-256
`ed05860155da10b82d1cbdec18ed5f0b52821b223c7f82692fca546f52818f53`) remain
verified unchanged as of 8 December 2026. All 20/20 `subject_02` Phase 2
observations and cohort reconciliation were sealed on untouched host provenance
`ce4b3356...`, the authorized 4-file bounded-restore fix advanced checkout
provenance to `ced15bee...` (`E109`), and the completed 4-stage Production Phase
2 v2 code upgrade & canonical 51-target (`df=50`) analysis implementation
advanced checkout provenance to `2d3c2857...` (`E118`–`E120`, `git_dirty: true`,
uncommitted pending owner authorization). Frozen `runs/benchmark` and
`runs/benchmark_table.csv` stay untouched pending any owner adoption decision.
See [owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md)
and [SUGGESTIONS.md](SUGGESTIONS.md) for the next Phase 2 / BD1 steps.

## Phase 2 LoRA evidence gate

- **Publication binder:** `docs/phase2/cho51_lora_publication_binding_v1/` revision 3 is independently `ACCEPTED_SOURCE_ONLY` at 2 files / 19,839 bytes, fingerprint `13d4f3801e1276fbe3cf279a50c6b662a314e45ff1075395492060155f5a64b5`. Revisions 1 and 2 are preserved as `CHANGES_REQUIRED` in `runs/coordination/cho51_lora_publication_binding_20261202_v1/`.
- **What it proves:** supplied-record agreement only. It binds a full projected schema, a separate selected per-tensor digest map and three serial snapshots. It does not authenticate the producer, open weights, observe training or establish target adaptation.
- **Historical 5 December checkout audit:** the [5 December checkout audit](docs/phase2/cho51_resume_audit_20261205.md)
  read 118,557 metadata files and confirmed that all 1,745 historical LoRA-labelled selected-source manifests were fixtures (`synthetic.SelectedSource`, one `[1]` tensor), while the default store remained subject 01 EEGNet. The older `cho51_lora_manifest_binding_v1` package has no transferred verdict.
- **6–7 December supplied-data reviews, meta-audit remediations, and bounded held tests (`ACCEPTED_SUPPLIED_TEST_RESULTS`):**
  All Phase 2 LoRA, P3 custody-verifier, and BD1 supplied-data source packages were independently reviewed (preserving all `CHANGES_REQUIRED` predecessors and prior accepted packages untouched). Following the 4-part independent read-only session meta-audit ([audit-report-v1.json](runs/coordination/cho51_session_meta_audit_20261207_v1/audit-report-v1.json), `0` High / `8` Medium / `15` Low / `6` Info; resolutions recorded in [audit-resolution-v1.json](runs/coordination/cho51_session_meta_audit_20261207_v1/audit-resolution-v1.json)), all actionable code/runner/doc findings were remediated in versioned successors (`tables_v3`, `fsm_v4`, `custody_verifier_v5`, `multiseed_binding_v3`, `held_tests_v7`, `observation_v4`):
  - `docs/phase2/cho51_lora_tensor_observation_v1/` (`ACCEPTED_SOURCE_ONLY`, [source-review-v1.json](runs/coordination/cho51_lora_tensor_observation_review_20261206_v1/source-review-v1.json))
  - `docs/phase2/cho51_lora_observation_record_v2/` (`ACCEPTED_SOURCE_ONLY`, 0 findings, [source-review-v2.json](runs/coordination/cho51_lora_observation_record_review_20261206_v2/source-review-v2.json); `v1` preserved as `CHANGES_REQUIRED`)
  - `docs/phase2/cho51_lora_support_snapshot_v3/` (`ACCEPTED_SOURCE_ONLY`, 0 findings, [source-review-v3.json](runs/coordination/cho51_lora_support_snapshot_review_20261206_v3/source-review-v3.json); `v1`/`v2` preserved as `CHANGES_REQUIRED`)
  - `tools/local_validation/cho51_lora_multiseed_binding_v3/` (`ACCEPTED_SOURCE_ONLY`, 0 blocking findings, torch-free stdlib binder covering all 5 first-tranche seeds / 10 recipes with raw-bytes snapshot canonical verification, strict float `alpha`/`scale`, and exact `_TRAINABLE_ORDERED`, [source-review-v3.json](runs/coordination/cho51_lora_multiseed_binding_review_20261207_v3/source-review-v3.json); `v1` preserved as `CHANGES_REQUIRED`, `v2` preserved as prior accepted)
  - `tools/local_validation/cho51_custody_verifier_v5/` (`ACCEPTED_SOURCE_ONLY`, 0 blocking findings, fail-closed P3 local custody-boundary semantic verifier covering all 48/48 `acceptance-cases.json`, frozen `bootstrap004` checkpoint pins, exact `Decimal` guard bounds, hardlink/alias/full-chain TOCTOU guards, and forced-stop guard enforcement, [source-review-v5.json](runs/coordination/cho51_custody_verifier_review_20261207_v5/source-review-v5.json); `v1`–`v4` preserved untouched)
  - `tools/local_validation/bd1_e1_record_tests_v2/` (`ACCEPTED_SOURCE_ONLY`, [source-review-v2.json](runs/coordination/cho51_bd1_e1_record_tests_review_20261206_v2/source-review-v2.json))
  - `tools/local_validation/bd1_e1_s0_capture_v1/` (`ACCEPTED_SOURCE_ONLY`, [source-review-v1.json](runs/coordination/cho51_bd1_e1_s0_capture_review_20261206_v1/source-review-v1.json)) + `tools/local_validation/bd1_e1_s0_capture_tests_v2/` (`ACCEPTED_SOURCE_ONLY`, [source-review-v2.json](runs/coordination/cho51_bd1_e1_s0_capture_tests_review_20261206_v2/source-review-v2.json))
  - `tools/local_validation/bd1_e1_resource_sample_v1/` (package-level `CHANGES_REQUIRED` on bundled `test_sample.c`, production `sample.c` `PASS_STATIC_NO_DEFECTS`, [source-review-v1.json](runs/coordination/cho51_bd1_e1_resource_sample_review_20261206_v1/source-review-v1.json)) paired with `tools/local_validation/bd1_e1_resource_sample_tests_v2/` (`ACCEPTED_SOURCE_ONLY`, [source-review-v2.json](runs/coordination/cho51_bd1_e1_resource_sample_tests_review_20261206_v2/source-review-v2.json))
  - `tools/local_validation/bd1_e1_tables_v3/` (`ACCEPTED_SOURCE_ONLY`, 0 findings, closed tag/effect/resource-schedule tables with full test-isolation and negative coverage, [source-review-v3.json](runs/coordination/cho51_bd1_e1_tables_review_20261207_v3/source-review-v3.json); `v1` preserved as `CHANGES_REQUIRED`, `v2` preserved untouched)
  - `tools/local_validation/bd1_e1_fsm_v4/` (`ACCEPTED_SOURCE_ONLY`, 0 findings, pure C11 FIPS 180-4 SHA-256 with 63-byte & `>2^32`-bit vectors + single-invocation `S0` driver + 6-op unavailable-`H0` refusal stub + 9-state E1 lifecycle with `COMPLETED_ERROR` fault latching and `io_submit` gating + 8-slot overlapped I/O `CancelIoEx`/`ERROR_NOT_FOUND` tracker + 33-role / 6-conditional-region + 2-confirmation-bound `packing.json` verifier, [source-review-v4.json](runs/coordination/cho51_bd1_e1_fsm_review_20261207_v4/source-review-v4.json); `v1`/`v3` preserved as `CHANGES_REQUIRED`, `v2` preserved untouched)
  - `tools/local_validation/cho51_three_method_binding_v3/` (`ACCEPTED_SOURCE_ONLY`, 0 findings, pure-Python torch-free stdlib binder covering `eegnet`, `labram_linear`, and `labram_full` across all 5 first-tranche seeds / 30 recipes with 5-key phase-2 envelope verification, `RecursionError` depth guard, and reserved-token/empty-bytes guards, [source-review-v3.json](runs/coordination/cho51_three_method_binding_review_20261207_v3/source-review-v3.json); `v1`/`v2` preserved as `CHANGES_REQUIRED`)
  - Latest bounded held-test execution via [cho51_supplied_held_tests_v8](tools/local_validation/cho51_supplied_held_tests_v8/README.md) (`ACCEPTED_SOURCE_ONLY`, 0 blocking findings in [source-review-v8.json](runs/coordination/cho51_supplied_held_tests_review_20261207_v8/source-review-v8.json); earlier accepted runs `20261206_v1` through `20261207_v4` preserved untouched) into [cho51_supplied_held_tests_run_20261207_v5](runs/coordination/cho51_supplied_held_tests_run_20261207_v5/summary.json) was independently audited as **`ACCEPTED_SUPPLIED_TEST_RESULTS`** ([results-audit-v1.json](runs/coordination/cho51_supplied_held_tests_review_20261207_v8/results-audit-v1.json)): both MSVC 19.44.35228 (`/std:c11 /W4 /WX`) and Clang 21.1.6 (`-std=c11 -Wall -Wextra -Wpedantic -Werror`) compiled 17 C files with 0 warnings (`compile_output_clean: true`) and passed 7/7 BD1 C self-tests; isolated `-B` Python passed 8/8 suites (`71/71` checks: 12/12 witness vectors, 21/21 binding vectors, 3/3 observation, 5/5 record v2, 4/4 snapshot v3, 9/9 `custody_verifier_v5` across 48 acceptance cases, 8/8 `multiseed_binding_v3` across 5 seeds / 10 recipes, and 9/9 `three_method_binding_v3` across 3 methods / 5 seeds / 30 recipes; all 7 torch-free suites verified `torch_in_sys_modules: false`, 34/34 pinned inputs and 56/56 deep `reference_pins` verified, 11-root `__pycache__` scan verified `0` new `.pyc` files written — historical pre-review Dec 6 `17:53Z`–`17:58Z` `core/`/`data/`/`evaluation/` `__pycache__` dirs remain unchanged).
  - Hardened LoRA engineering runner [cho51_lora_engineering_observation_v4](tools/local_validation/cho51_lora_engineering_observation_v4/README.md) (`ACCEPTED_SOURCE_ONLY`, 0 blocking findings in [source-review-v4.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v4/source-review-v4.json)) migrates `stage3_bind.py` to raw-bytes `compare_published_support_state_bytes_for_seed`, rejects degenerate `NO_CHANGE`, adds `official_pred.{binding,mask,targets}` assertions, cleans `out_dir/tmp`, and monitors all 11 `__pycache__` roots for any future LoRA engineering runs.
  - Three-method 3-stage engineering runner [cho51_three_method_observation_v2](tools/local_validation/cho51_three_method_observation_v2/README.md) (`ACCEPTED_SOURCE_ONLY`, 0 findings in [source-review-v2.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/source-review-v2.json); `v1` preserved untouched) covers `eegnet`, `labram_linear`, and `labram_full` while working cleanly around an upstream protected-repo defect uncovered by consumed attempt `cho51_three_method_obs_eegnet_seed11_20261207_v1`: `evaluation/phase2_cho_source_restore.py:610-613` (`restore_cho_selected_source()`) omits `maximum_weights_bytes`, causing `SelectedSourceStore.restore()` (`evaluation/phase2_selected_source_store.py:228`) to call `BufferedReader.read(4 GiB + 1)` and throw `MemoryError` on `12.6 KiB` weights whenever Windows commit headroom drops below `4 GiB`; `v2` passes explicit byte bounds (`1 MiB` EEGNet / `64 MiB` LaBraM) without touching protected repo files.
- **6–7 December genuine `subject_02 / labram_lora / five shots / repetition 1` 5-seed engineering observation cohort (`ACCEPTED_ENGINEERING_OBSERVATION`):**
  All five first-tranche seeds (`11, 23, 37, 53, 71`) were executed via independently reviewed (`ACCEPTED_SOURCE_ONLY`) 3-stage runners ([cho51_lora_engineering_observation_v1](tools/local_validation/cho51_lora_engineering_observation_v1/README.md) for `seed 11`, using `v1` observation/snapshot schemas verified by `publication_binding_v1`; [cho51_lora_engineering_observation_v3](tools/local_validation/cho51_lora_engineering_observation_v3/README.md) with 0 review findings in [source-review-v3.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/source-review-v3.json) for `seeds 23, 37, 53, 71`, using `multiseed_v1` schemas; `v2` preserved untouched as `CHANGES_REQUIRED`) into five fresh isolated stores (default `runs/phase2/selected_sources/`, `selection_evidence/`, and `recorder/` untouched; `subject_03`–`subject_52` never queried as targets). Every seed completed 102 real LOSO folds (5,253 gradient steps; **510 folds / 26,265 steps total**, 0 `subject_02` leakage), published canonical `19,736`-byte manifests and `23,307,704`-byte `full_v1` `.safetensors` weights (225/225 exact per-tensor match), matched official `TrainedLoRAManifestRunner.predict_target()` bit-for-bit, and passed torch-free binding (`PERMITTED_CHANGES` on the exact 4 trainable tensors `lora_a`, `lora_b`, `head.bias`, `head.weight`; 221 frozen tensors bit-for-bit unchanged; `scales == 0.25` at all 3 stages; `torch_in_sys_modules: false`):
  - **`seed 11`** (`case_id e851ceba...`, `lr_2e-3` `602640047/1194195600 = 0.504641` over `lr_1e-3` `3741481/7558200 = 0.495023`; `model_state_sha256` `5e7f9a465ec2...` → `576e8b4cb597...`; engineering-only query BA `5417/12640 = 0.428560`, confusion `[[23, 57], [34, 45]]`): [summary.json](runs/coordination/cho51_lora_engineering_observation_run_20261206_v1/summary.json), store `runs/phase2/cho51_lora_selected_store_20261206_v1/`, audit [results-audit-v1.json](runs/coordination/cho51_lora_engineering_observation_review_20261206_v1/results-audit-v1.json).
  - **`seed 23`** (`case_id d6463d1a...`, `lr_1e-3` `1217899963/2388391200 = 0.509925` over `lr_2e-3` `1197448679/2388391200 = 0.501362`; `model_state_sha256` `85618c1819c8...` → `8743520edfca...`; engineering-only query BA `5957/12640 = 0.471282`, confusion `[[43, 37], [47, 32]]`): [summary.json](runs/coordination/cho51_lora_engineering_observation_run_20261207_v1/summary.json), store `runs/phase2/cho51_lora_selected_store_seed23_20261207_v1/`, audit [results-audit-v1.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v1.json).
  - **`seed 37`** (`case_id 167de2e7...`, `lr_2e-3` `6396191/12570480 = 0.508826` over `lr_1e-3` `237917473/477678240 = 0.498071`; `model_state_sha256` `4fcfb9a1f49a...` → `2a4aa49599da...`; engineering-only query BA `6157/12640 = 0.487104`, confusion `[[3, 77], [5, 74]]`): [summary.json](runs/coordination/cho51_lora_engineering_observation_run_20261207_v2/summary.json), store `runs/phase2/cho51_lora_selected_store_seed37_20261207_v1/`, audit [results-audit-v2-seed37.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v2-seed37.json).
  - **`seed 53`** (`case_id c63d27d0...`, `lr_1e-3` `90587533/183722400 = 0.493067` over `lr_2e-3` `391776019/796130400 = 0.492100`; `model_state_sha256` `afb500b7c3e0...` → `9634858dcd05...`; engineering-only query BA `6833/12640 = 0.540585`, confusion `[[47, 33], [40, 39]]`): [summary.json](runs/coordination/cho51_lora_engineering_observation_run_20261207_v3/summary.json), store `runs/phase2/cho51_lora_selected_store_seed53_20261207_v1/`, audit [results-audit-v3-seed53.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v3-seed53.json).
  - **`seed 71`** (`case_id 7a7be32c...`, `lr_1e-3` `1192227001/2388391200 = 0.499176` over `lr_2e-3` `1190551351/2388391200 = 0.498474`; `model_state_sha256` `e73acbd337da...` → `41e441c07580...`; engineering-only query BA `6337/12640 = 0.501345`, confusion `[[63, 17], [62, 17]]`): [summary.json](runs/coordination/cho51_lora_engineering_observation_run_20261207_v4/summary.json), store `runs/phase2/cho51_lora_selected_store_seed71_20261207_v1/`, audit [results-audit-v4-seed71.json](runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v4-seed71.json).
  - **Explicit boundaries preserved:** strictly `engineering_only` (`scientific_evaluation: false`, `experiment_freeze_signed: false`, **0/1,020** accepted final scientific cells, host provenance `ce4b3356...` unchanged).
- **7 December genuine `subject_02 / {eegnet, labram_linear, labram_full} / five shots / repetition 1` three-method engineering observations via `cho51_three_method_observation_v2`:**
  - **`eegnet` (`5/5` first-tranche seeds complete & independently audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 blocking findings):** 510 total LOSO folds / 26,265 steps, 0 `subject_02` leakage, 5/5 isolated stores (`12,664`-byte `.safetensors` weights with 21/21 tensors verified in pure Python), 5/5 `BCIAnchorManifestRunner.predict_target` bit-exact parity, 5/5 torch-free `PERMITTED_CHANGES` on the exact 12/12 EEGNet trainable parameters (`2,642` scalars) with all 9/9 frozen BatchNorm buffers bit-identical (including 3 scalar `int64` `num_batches_tracked == 1`), 6/6 live negative tamper checks failed closed, `new_pycache_dirs: []`, `pyc_changed_files: []`, `tmp_dir_cleaned: true`:
    - `seed 11` (`v2`, `lr_1e-3` `296268563/597097800 = 0.496181` over `lr_2e-3` `18287/37050 = 0.493576`; 100% bit-exact Stage 1 repeatability vs consumed `v1`; query BA `5553/12640 = 0.439320`, confusion `[[47, 33], [56, 23]]`): [summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed11_20261207_v2/summary.json), store `runs/phase2/cho51_eegnet_selected_store_seed11_20261207_v2/`, audit [results-audit-eegnet-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seed11.json) (consumed `v1` preserved untouched in [abort_summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed11_20261207_v1/abort_summary.json)).
    - `seed 23` (`v1`, `lr_1e-3` `1211142841/2388391200 = 0.507096` over `lr_2e-3` `3964187/7856550 = 0.504571`; query BA `3021/6320 = 0.478006`, confusion `[[38, 42], [41, 38]]`): [summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed23_20261207_v1/summary.json), store `runs/phase2/cho51_eegnet_selected_store_seed23_20261207_v1/`.
    - `seed 37` (`v1`, `lr_2e-3` `135287/270180 = 0.500729` over `lr_1e-3` `70324279/140493600 = 0.500551`; query BA `41/79 = 0.518987`, confusion `[[80, 0], [76, 3]]`): [summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed37_20261207_v1/summary.json), store `runs/phase2/cho51_eegnet_selected_store_seed37_20261207_v1/`.
    - `seed 53` (`v1`, `lr_1e-3` `3738179/7558200 = 0.494586` over `lr_2e-3` `291169271/597097800 = 0.487641`; query BA `6469/12640 = 0.511788`, confusion `[[11, 69], [9, 70]]`): [summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed53_20261207_v1/summary.json), store `runs/phase2/cho51_eegnet_selected_store_seed53_20261207_v1/`.
    - `seed 71` (`v1`, `lr_2e-3` `100421983/199032600 = 0.504550` over `lr_1e-3` `1201734161/2388391200 = 0.503156`; query BA `6537/12640 = 0.517168`, confusion `[[23, 57], [20, 59]]`): [summary.json](runs/coordination/cho51_three_method_obs_eegnet_seed71_20261207_v1/summary.json), store `runs/phase2/cho51_eegnet_selected_store_seed71_20261207_v1/`.
    - Seeds `23, 37, 53, 71` & 5-seed cohort isolation audit: [results-audit-eegnet-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json).
  - **`labram_linear` (`5/5` first-tranche seeds complete & independently audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 blocking findings):** 510 total LOSO folds / 26,265 steps, 0 `subject_02` leakage, 5/5 isolated stores (`23,294,624`-byte `.safetensors` weights, 223 `F32` tensors), 5/5 pairwise distinct states/manifests/weights, 5/5 `LaBraMTuningManifestRunner.predict_target` bit-exact parity (with live independent replay verified on `seed 71`), 5/5 torch-free `PERMITTED_CHANGES` on exact `2/223` head tensors (`head.bias`, `head.weight`), `0` pretrained backbone mismatches across all 5 seeds (`220/221` full-tensor bit-identical + `backbone.temporal_embedding[:, :5, :]` prefix slice bit-identical), 16/16 live cohort negative tamper checks failed closed:
    - `seed 11` (`lr_2e-3` `301466371/597097800 = 0.504886` over `lr_1e-3` `14962219/30232800 = 0.494900`; query BA `5417/12640 = 0.428560`, CM `[[23, 57], [34, 45]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_linear_seed11_20261207_v1/summary.json), store `runs/phase2/cho51_labram_linear_selected_store_seed11_20261207_v1/`, audit [results-audit-labram-linear-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seed11.json).
    - `seed 23` (`lr_1e-3` `304401817/597097800 = 0.509802` over `lr_2e-3` `1197448679/2388391200 = 0.501362`; query BA `5957/12640 = 0.471282`, CM `[[43, 37], [47, 32]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_linear_seed23_20261207_v1/summary.json), store `runs/phase2/cho51_labram_linear_selected_store_seed23_20261207_v1/`.
    - `seed 37` (`lr_2e-3` `469991/924300 = 0.508483` over `lr_1e-3` `6995851/14049360 = 0.497948`; query BA `6157/12640 = 0.487104`, CM `[[3, 77], [5, 74]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_linear_seed37_20261207_v1/summary.json), store `runs/phase2/cho51_labram_linear_selected_store_seed37_20261207_v1/`.
    - `seed 53` (`lr_1e-3` `196274239/398065200 = 0.493071` over `lr_2e-3` `391566511/796130400 = 0.491837`; query BA `6833/12640 = 0.540585`, CM `[[47, 33], [40, 39]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_linear_seed53_20261207_v1/summary.json), store `runs/phase2/cho51_labram_linear_selected_store_seed53_20261207_v1/`.
    - `seed 71` (`lr_1e-3` `1192227001/2388391200 = 0.499176` over `lr_2e-3` `1189080371/2388391200 = 0.497858`; query BA `3129/6320 = 0.495095`, CM `[[62, 18], [62, 17]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_linear_seed71_20261207_v1/summary.json), store `runs/phase2/cho51_labram_linear_selected_store_seed71_20261207_v1/`.
    - Seeds `23, 37, 53, 71` & 5-seed cohort isolation audit: [results-audit-labram-linear-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json).
  - **`labram_full` (`5/5` first-tranche seeds complete & independently audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 blocking findings — closes full `20/20` four-method × five-seed `subject_02` cohort on untouched provenance `ce4b3356...`):** 510 total LOSO folds / 26,265 steps (2,040 folds / 105,060 steps across all 4 methods), 0 `subject_02` leakage, 5/5 isolated stores (`23,294,624`-byte `.safetensors` weights), 5/5 pairwise distinct states/manifests/weights, 5/5 `LaBraMTuningManifestRunner.predict_target` bit-exact parity (live replays verified on `seeds 11, 23, 37`), 5/5 torch-free `PERMITTED_CHANGES` on `211/223` model tensors (`209/221` backbone + `head.weight`, `head.bias`; strictly the `12` softmax shift-invariant `backbone.blocks.{0..11}.attn.k_norm.bias` tensors bit-identical to pretrained across all 5 seeds), 20/20 live cohort negative tamper checks failed closed:
    - `seed 11` (`v2`, `lr_1e-3` `801139/1591200 = 0.503481` over `lr_2e-3` `2509735/5028192 = 0.499133`; 100% bit-exact Stage 1 repeatability vs consumed `v1`; query BA `1/2`, CM `[[80, 0], [79, 0]]`, margin `+1.6165 → +0.3698`): [summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed11_20261207_v2/summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed11_20261207_v2/`, audit [results-audit-labram-full-seed11.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seed11.json) (consumed `v1` Stage-1-only clean RAM-guard abort preserved untouched in [abort_summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed11_20261207_v1/abort_summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed11_20261207_v1/`, audit [results-audit-labram-full-seed11-stage1.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seed11-stage1.json)).
    - `seed 23` (`v1`, `lr_2e-3` `1525067/3023280 = 0.504441` over `lr_1e-3` `5047699/10077600 = 0.500883`; query BA `6189/12640 = 0.489636`, CM `[[51, 29], [52, 27]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed23_20261207_v1/summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed23_20261207_v1/`.
    - `seed 37` (`v1`, `lr_1e-3` `94603/189600 = 0.498961` over `lr_2e-3` `535909/1074400 = 0.498798`; query BA `1/2`, CM `[[0, 80], [0, 79]]`, margin `-1.3052 → -0.3551`): [summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed37_20261207_v1/summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed37_20261207_v1/`.
    - `seed 53` (`v1`, `lr_2e-3` `798281/1591200 = 0.501685` over `lr_1e-3` `1196286587/2388391200 = 0.500875`; query BA `2809/6320 = 0.444462`, CM `[[62, 18], [70, 9]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed53_20261207_v1/summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed53_20261207_v1/`.
    - `seed 71` (`v1`, `lr_1e-3` `1192362571/2388391200 = 0.499233` over `lr_2e-3` `628631/1259700 = 0.499032`; query BA `633/1264 = 0.500791`, CM `[[70, 10], [69, 10]]`): [summary.json](runs/coordination/cho51_three_method_obs_labram_full_seed71_20261207_v1/summary.json), store `runs/phase2/cho51_labram_full_selected_store_seed71_20261207_v1/`.
    - Seeds `23, 37, 53, 71` & 5-seed cohort isolation audit: [results-audit-labram-full-seeds23-71.json](runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json).
- **7–8 December 20/20 cohort reconciliation, pre-freeze diagnostics, & audited upstream bounded-restore fix:**
  - **Torch-free 20/20 reconciliation & adaptation diagnostics (`ACCEPTED_COHORT_RECONCILIATION`, 0 blocking findings on untouched `ce4b3356...`):** Independently reviewed package [cho51_four_method_cohort_reconcile_v3](tools/local_validation/cho51_four_method_cohort_reconcile_v3/README.md) (`source-manifest.json` SHA-256 `85b3ba24...`, [source-review-v3.json](runs/coordination/cho51_four_method_cohort_reconcile_review_20261207_v3/source-review-v3.json); `v1`/`v2` preserved `CHANGES_REQUIRED`) executed cleanly into [cho51_four_method_cohort_reconcile_20261207_v1](runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/summary.json) (audit [results-audit-v1.json](runs/coordination/cho51_four_method_cohort_reconcile_review_20261207_v3/results-audit-v1.json)) and exposed three pre-freeze defects in unratified `proposed_four_method_candidates.json`: (1) `labram_lora` ≈ `labram_linear` (`max ||0.25·B@A||_F / ||W_qkv||_F = 7.51e-5`, `794/795` identical query predictions, step-1 `||grad(lora_a)||_F == 0.0` with `76×` larger head gradient); (2) `labram_full` `38.82%` (`lr=1e-3`) / `76.08%` (`lr=2e-3`) LOSO fold collapse and `6.60%–14.16%` `patch_embed` shift (`60/60` `k_norm.bias` exact `0.0` softmax invariance); (3) chance-level smoke budget (`0.5006–0.5031` LOSO BA, frozen `eval()` BatchNorm on EEGNet). Full analysis and owner decisions D1–D4 are documented in [cho51_subject02_four_method_engineering_diagnostics_20261207.md](docs/phase2/cho51_subject02_four_method_engineering_diagnostics_20261207.md) and [owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md).
  - **Upstream bounded-restore fix (`ACCEPTED_CODE_FIX`, 0 findings, post-fix provenance `ced15bee...`):** Applied after sealing the 20/20 cohort & reconciliation on `ce4b3356...`: [phase2_cho_source_restore.py](evaluation/phase2_cho_source_restore.py) now passes method-specific `maximum_weights_bytes` (`1 MiB` EEGNet / `64 MiB` LaBraM) to `selected_store.restore(...)`, and [phase2_selected_source_store.py](evaluation/phase2_selected_source_store.py) replaces single-shot `stream.read(limit + 1)` with `1 MiB`-chunked `_read_stream_bounded()`, eliminating upfront `4 GiB + 1` `MemoryError` while preserving all TOCTOU/hardlink/overflow checks; regression tests added in [test_phase2_cho_source_restore.py](tests/test_phase2_cho_source_restore.py) and [test_phase2_selected_source_store.py](tests/test_phase2_selected_source_store.py). Independently reviewed in [code-review-v2.json](runs/coordination/cho51_upstream_restore_fix_review_20261207_v1/code-review-v2.json) (`code-review-v1.json` preserved); full-repo static & test health verified (`ruff check --no-cache` = `0` across `359` files, `mypy --strict` = `0` across `131` package files, **`152/153` pytest files passed** with sole pre-existing failure `tests/test_contract_freeze.py` from `core/run_record.py` vs `2026-08-31` `configs/contract_freeze.toml`).
  - **Excluded-dev `subject_01` GPU Pre-Freeze Pilots #1–#3 (`E112`, `E116`, `E117`; all 3 complete & audited strictly on `subject_01` only, `0/1,020` scientific cells):**
    - **Pilot #1 (`ACCEPTED_ENGINEERING_SENSITIVITY_PILOT`, `0` findings, `20/20` runs, `1,945.37s` worker):** [summary.json](runs/coordination/cho51_prefreeze_sensitivity_20261208_v2/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_sensitivity_review_20261208_v3/results-audit-v1.json) — proved `EEGNet` BN+`AdamW` jump (`0.491 -> 0.716`, `36.6s`), 12-block `LoRA+` separation (`100% -> 56.9%–60.0%` linear argmax, `0.450 -> 0.619`), `LaBraM Full` LLRD collapse fix (`100% -> 0%`, `patch_embed Δ` cut `345×`, up to `0.731`), and `~44.5-day` 51-fold inner-LOSO vs `~24–44h` single-fit GPU projection.
    - **Pilot #2 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings, `21` fits / `252` support evals / `273` rows, `2,645.68s` worker):** [summary.json](runs/coordination/cho51_prefreeze_regularization_ablation_20261208_v2/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_regularization_ablation_review_20261208_v3/results-audit-v1.json) — proved bit-exact cached frozen-feature `labram_linear` (`0.0` same-batch diff, `3.41e-5` cross-batch, `13.10s` extract -> `2.25s/fit`, `34.6×` speedup), `EEGNet` 4-shot scaling (`0.613 -> 0.708 -> 0.750` at 20-shot with `ls=0.1`, `0` collapses, `head_only_ls01` protecting 1-shot at `0.615`), and the negative LaBraM result that stacking `drop_prob=attn_drop_prob=drop_path_prob=0.1` (`48` stochastic gates) stalls 3–5 ep convergence at `loss=0.696–0.701`.
    - **Pilot #3 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings, `15` fits / `180` support evals / `195` rows, `3,270.91s` worker):** [summary.json](runs/coordination/cho51_prefreeze_labram_nodrop_ablation_20261208_v1/summary.json), [results-audit-v1.json](runs/coordination/cho51_prefreeze_labram_nodrop_ablation_review_20261208_v1/results-audit-v1.json) — closed the Pilot #1/#2 gap (`drop=0.0, source_ls=0.1`) with **`0/156` collapses** across all `LoRA+` & `Full LLRD` rows and 100% cross-pilot deterministic parity on cached `labram_linear` (`4.1s/fit`): `labram_lora_qkv12_e5_d0_ls01` achieved `0sh=0.6813` (`ECE 0.096`) and `reg_l2sp_ls01` `1–20sh=0.6625–0.6813` (`ECE 0.064–0.088`, `+16.0 pp` over linear, `47.5%–50.0%` argmax agreement); `labram_full_llrd_e3_d0_ls01` dominated `e5` in speed (`188.2s` vs `419.4s`, `2.2×` faster), BA (`0sh=0.6688`, `1sh reg_l2sp=0.6938`, `5sh head_only=0.6729`, `20sh unreg=0.6958` up to `0.738`), and calibration (`ECE 0.033–0.109` vs `0.130–0.258`, `patch_embed Δ=0.00019–0.00022`), locking a **`~31.8 GPU-hour`** full-study budget.
  - **Phase 2 Production Blueprint, Storage Audit, & Downstream Analysis Readiness Audit (`E113`–`E115`):** [phase2_production_upgrade_blueprint_20261208.md](docs/phase2/phase2_production_upgrade_blueprint_20261208.md) (4-stage PR plan + latent `256`/`5253` & `labram_source.py:546` catches), [phase2_storage_capacity_audit_20261208.md](docs/phase2/phase2_storage_capacity_audit_20261208.md) (`1.50 GiB` live headroom above `20 GiB` floor; `0.47 GiB` sparse non-full / S1 `6.00 GiB` / S2 `0.49 GiB` peak / S3 `2.31 GiB`; `5.10 GiB` zero-risk reclamation), and [phase2_downstream_analysis_readiness_audit_20261208.md](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md) (5 pre-freeze blockers incl. 52→51 target `df=50`, `ECE`/logit discard in `phase2_pilot.py:867-890`, `audit_phase2_protocol.py:114` `experiment_frozen=true` crash across 15 callers, and 7-item Decision Register checklist).
- **Native resume point:** [BD1 E1 source candidate](tools/local_validation/bd1_e1_source_v1/README.md) (`ACCEPTED_SOURCE_ONLY`), plus reviewed suites `bd1_e1_record_tests_v2`, `bd1_e1_s0_capture_v1`/`tests_v2`, `bd1_e1_resource_sample_v1` (`sample.c` `PASS_STATIC_NO_DEFECTS`)/`tests_v2`, `bd1_e1_tables_v3`, and `bd1_e1_fsm_v4` all compile cleanly under warnings-as-errors (0 warnings across 17 C files on MSVC `/WX` + Clang `-Werror`) and pass 7/7 supplied-data self-tests; `cho51_custody_verifier_v5` passes 9/9 torch-free tests covering all 48/48 `acceptance-cases.json`. In addition, the offline **BD1 E1 C11-vs-Python supplied-data cross-verifier** [bd1_e1_cross_verify_v2](tools/local_validation/bd1_e1_cross_verify_v2/README.md) (`ACCEPTED_SOURCE_ONLY`, `0` findings in [source-review-v2.json](runs/coordination/bd1_e1_cross_verify_review_20261208_v2/source-review-v2.json); `v1` preserved `CHANGES_REQUIRED`) passed all `9/9` negative-tamper oracle self-tests and **`164/164`** differential vectors across 7 categories directly against `packing.json` and independent Python stdlib reference codecs in [bd1_e1_cross_verify_20261208_v1](runs/coordination/bd1_e1_cross_verify_20261208_v1/summary.json) with bitwise-identical `7,964`-byte raw stdout (`10acc1da...`) on both MSVC `19.44.35228` (`/std:c11 /W4 /WX`) and Clang `21.1.6` (`-std=c11 -Wall -Wextra -Wpedantic -Werror`), independently audited as **`ACCEPTED_SUPPLIED_CROSS_VERIFICATION`** (`0` findings in [results-audit-v1.json](runs/coordination/bd1_e1_cross_verify_review_20261208_v2/results-audit-v1.json)). An adopted `H0` host/provider and original capture/final-writer/custody evidence remain open; `H0` remains `H0_NOT_ESTABLISHED`, `E1` remains `REFUSED_UNADMITTED`, `P` stays disabled, `bootstrap004` stays `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` stays unactivated, `actual_restart_observed` remains `false`, and `0/40` BD1 design obligations are qualified. Scientific cells remain **0/1,020** and the freeze is unsigned.

The [portable BD1 source-review archive](evidence/cho51-bd1-e1-source-review-20261205/README.md) and [BD1 review record](docs/phase2/cho51_bd1_e1_source_review_20261205.md) preserve the original v1 paths and review bytes.

## Current engineering position


| Component | What is established | What remains |
| --- | --- | --- |
| Provenance-aware restoration factory | 65 focused tests and one accepted engineering restoration | Broader method and study integration |
| Parent and numerical-worker composition | 63 unit cases, 27 guard controls, one synthetic episode | Canonical measured-case integration; predictive performance not qualified |
| Canonical metadata boundary | 133 distinct cases, 399 phase reports, 34 controls / 102 instances and an accepted aggregate | Runtime and scientific execution |
| P3 adapter and telemetry design | Completed and independently reviewed | Runnable controller integration |
| Metadata/profile mapping and supplied telemetry | Implemented and independently statically reviewed | 117 candidate tests and 34 controls still unexecuted |
| Bootstrap004 | Actual failed attempt and independently reviewed failure record | Unresolved process ownership and cleanup proof |
| Diagnostics005 | Three implemented sources, clean independent static review, two clean PowerShell ASTs | Deliberate prelaunch hold; no runtime exercise |
| Local custody-resolution design | Independent review accepted six design/contract files, three schemas and48 acceptance scenarios | Collector/verifier/controller implementation and actual boundary evidence |
| Boundary diagnostic and byte verifier | 25 adversarial tests passed; bounded raw capture retained32 events with explicit truncation | Positive provider and historical host-association qualification |
| Retained artifact reader and auxiliary joins | 45 tests passed; separate six-artifact retained read check; failed v2 attempt preserved | Authenticated actors/old host and restart/clock/persistence proof remain absent |
| Focused provider capture and decoder | 73 v5 tests passed; four native-fragment matches from six saved rows; v4 namespace defect preserved | Historical host association, restart/clock/persistence qualification; two classic payloads and Security access remain gaps |
| Custody evidence intake |25 tests; nine retained inputs; reviewed UNRESOLVED disposition | Historical host/restart/cleanup remain unqualified |
| Local execution-log search |16 tests; original transcript recovered; six Sysmon queries denied | Protected log content unavailable under current access |
| Current-byte inventory |19 tests; separate accepted742-file retained observation | Complete dependency/loader qualification is separate |
| Local validation contract | Independently accepted design for117 cases,34 successor controls and26 qualification scenarios | Stage-specific implementation, reviews and admissions |
| Preparation foundation | Four frozen supplied-data sources; all 31 methods passed in accepted Q4 | Used in accepted P10 physical preparation; L/V/C remain separate |
| Q supervisor and native reader | Q4 independently accepted: 73 methods, eight timestamp controls, two native fault controls; owned lifecycle closed | Remaining qualification scenarios and separately admitted L/V/C; Q1 custody remains unknown |
| P1 preparation engine | Independent Q qualification accepted:108 methods including35 new preparation tests | P2 supplies its successor map/caller |
| P2 dependency map and file-only caller | Q10 accepted 198 methods/eight UTC/two faults/three sharing checks; P10 accepted 20,406 files and 4,843 edges with final verification and owned closure | Fresh preparation must cover the new L implementation; historical unknown closures remain |
| L observer and collection implementation | Independently source-reviewed; newer native-bootstrap Q2 accepted 368 methods and required controls | Complete finite plan, Lhost compatibility and remaining qualification before L |
| Startup diagnostic | SQ3 accepted 124 methods and required controls; separate D2 observation accepted | Historical diagnostic limits and old failure remain preserved |
| Native-memory bootstrap and fresh P | LP4/LQ4 source-reviewed; Q2 accepted 368 methods; P2 returned 21,115 files, 893 images and 4,847 edges in 116.96 seconds | Physical preparation accepted; finite L plan and remaining qualification incomplete; no L or 117/34 execution |
| Finite L plan and Lhost successor design | Eight design/data files independently accepted; refusal/syntax review and 34 new unexecuted qualification scenarios | Candidate-v2/inventory and provisional accounting built; transitive G2 closure, host capabilities and final acceptance remain |
| Candidate-v2 migration and bounded inventory | LP8/LQ8/lplan5 source-reviewed; Q4 accepted 384 methods; P4 returned 21,425 files, exact migration and 13,406 AST occurrences with zero syntax diagnostics | P physical, migration and bounded inventory scope accepted; five-source accounting built; bounded resolver built; transitive G2 closure and matching host capabilities remain |
| Provisional source decision accounting | Independently reviewed package assigns all 13,406 occurrences; 46 imports, 79 definitions, 36 seeds and 11 pending capability groups | Bounded resolver built; G2 continuation and host capabilities remain |
| Bounded lexical/import/effect resolver | LP10/LQ10/lplan7 source reviewed; Q2 accepted 384+40 methods/all controls; P2 returned 21,777 files and 74 resolver pages | P actual scope accepted; G2 continuation, phase propagation and host capabilities remain |
| Bounded continuation and phase-context kernel | Four-file design accepted; LP11/LQ11/lplan8 source reviewed; fresh Q384+72 accepted with all controls | Supplied-state mechanisms only; real-source reconstruction/reconciliation and matching P producer remain before G2/host/L |
| Real-source reconstruction and reconciliation design | Five-file design independently accepted; 127 historical pages checked; static capacity obstruction established | Obligations and refusal rules preserved; lossless design now completes the capacity decision |
| Lossless state representation and capacity feasibility | Five-file design independently accepted; exact payload/full-frame transport preserves accounting; full real continuation infeasible under current guards | Complete continuation remains refused; bounded observation scope does not change its guards |
| Supplied-data lossless codec and replay/accounting verifier | LP13/LQ13/lplan10 independently reviewed; fresh Q384+100 accepted, 484 distinct methods and all cohort controls | P disabled; real producer, complete reconciliation, native publication and real-case feasibility remain separate |
| Real-source scope and bounded observation | Five-file design independently accepted; fixed 494-byte source/38-row selection and unchanged obligations | Complete continuation still infeasible; P disabled |
| Fixed supplied-byte probe and refusal path | LP17/LQ17/lplan14 source-reviewed; latest32 methods and exact provisional observation passed | Fresh Q NOT ACCEPTED; later control deadline and incomplete final verification |
| Bounded startup-timing diagnostic | One fresh QD run:59/42 timing records, prefix37.76s, external45.45s; final verification and owned closure reviewed | INCOMPLETE_REFUSED for17/16 closeout reservations; no Q acceptance or retry; P disabled |
| SC1 hash/RAM and fixed-slot publisher | Design and LP19/LQ19/lplan16 implementation independently source-reviewed; two implementation findings resolved;54 new methods unexecuted | HB1 design accepted; operational provider binding and native qualification remain open |
| Trusted-host binding and bounded qualification design | Seven-file HB1 design independently accepted;580 source identities and24 new scenarios; two findings resolved | Real provider/lifecycle/capture prerequisites remain; P disabled |
| HB1 frame/parent-join/refusal/collection checks | Independently source-reviewed13-file package;120 new methods unexecuted; exact700-method/28-module roster | CM1 supplied contracts source-reviewed; operational provider/runtime/capture prerequisites remain |
| CM1 bounded component-model runner design | Eight-file design independently accepted; CM-D1 resolved; frozen predecessor | Native/runtime/capture requirements remain |
| CM1 supplied-data contracts | Eight-file package independently source-reviewed; 32 new methods unexecuted; frozen 732/30 roster and 216 selection | CM2 successor source-reviewed; actual runtime prerequisites remain |
| CM2 direct effects and loader/result design | Eight-file design independently accepted; frozen 216-body / 210-subtest / 860-record normal scope | Supplied adapters implemented; complete failure/runtime gates remain |
| CM2 supplied retained-data and callback adapters | Eight-file package independently source-reviewed; 32 new methods unexecuted; 764/32 roster and 248 selection; conditional 1,000-record normal envelope | CM3 parser/join source-reviewed; current-roster/native runtime gates remain |
| CM3 independent evidence and failure/capture design | Seven design files independently accepted; 32 design obligations, none qualified | Supplied parser/join implemented; runtime gates remain |
| CM3 supplied-event parser and evidence join | Eight-file package independently source-reviewed; 32 new methods unexecuted; CM3 snapshot 796/34 roster / 280 selection, frozen 764/248 target | CM4 supplied successor source-reviewed; original producer/observer/runtime gates remain |
| CM4 lifecycle and current-roster integration design | Seven design files independently accepted; CM4-D01 resolved; 28 unqualified scenarios, no new methods | Supplied contracts implemented; original producer/observer/runtime gates remain |
| CM4 supplied-data contracts and current roster | Ten-file package independently source-reviewed; 40 new methods unexecuted; 836/36 roster / 320 selection; conditional 2,368-event envelope | CM5 supplied model source-reviewed; original runtime gates remain |
| CM5 bounded producer/dispatcher and terminal boundary design | Eight files independently accepted; CM5-D01 resolved; 16 effect classes / 320 direct-method obligations, 32 unqualified scenarios | Supplied model implemented/source-reviewed; all original runtime gates remain |
| CM5 supplied producer/refusal/seal model | Six-file package independently source-reviewed; CM5-S01/S02 resolved; 40 new methods unexecuted; source census 876/38/360; producer target stays 836/36/320 | CM6 supplied integration source-reviewed; supplemental profile implementation and all original runtime gates remain |
| CM6 stable cohort and current-census integration design | Eight files independently accepted; fixed Q360, complete C876/38 plus held additions, frozen H836/36/320; 32 unqualified scenarios | Supplied context/collection and integration now source-reviewed; qualification and original runtime gates remain; P disabled |
| CM6 expected context, full collection and prior-debt contracts | Nine package files independently source-reviewed; CM6-S01 resolved; 936/41 source, fixed Q360, 576 held=516 prior+60 new; tests unexecuted | CM6 supplied integration source-reviewed; supplemental profile implementation and original manifest/source/adoption/runtime gates remain |
| CM6 supplied producer/verifier/terminal integration | Thirteen package files independently source-reviewed, no findings; current1016/45, Q360 unchanged,656 held=576 prior+80 new; all new tests unexecuted | S140 design accepted; separate supplemental profile implementation and original execution prerequisites remain; P disabled |
| CM6 S140 supplemental cohort and feasibility design | Eight-file design independently accepted; CM6S-D01 resolved; S140 disjoint Q360, unchanged1016/45 and656 held; conditional706 outer records | Supplied successor now source-reviewed; timing/memory/original feasibility NOT_ESTABLISHED;24 scenarios unqualified |
| CM6 S140 supplied profile and independent raw verification | Fifteen package files source-reviewed after CM6S-S01 metadata correction; current1062/49, fixed Q360/S140,702 held=656 preserved+46 new unexecuted | Whole-operation design accepted; original root/driver/provider qualification remains; P disabled |
| Whole-operation effect/allocation and feasibility design | Eight files independently accepted after WO-D01; explicit acyclic prerequisite path, ten stages,16 effect boundaries,33 report slots; unchanged1062/49,Q360/S140/702 held | B0/B1 root/driver and original provider/capture/packing/effects/resource qualification remain; actual feasibility NOT_ESTABLISHED; no execution |
| PC1 original provider/ingress/capture contract | Eight-file design independently accepted after PC-D01/PC-D02 correction; three supplied projections and two conditional summary regions; unchanged1062/49,Q360/S140/702 held | Supplied parser/refusal implementation source-reviewed; original trust/population/capture/final closure and full feasibility remain unestablished; no execution |
| PC1 supplied parsers, binding checks and refusal handling | Ten package files independently source-reviewed after PC-S01 correction;63 new unexecuted methods,1125/51 source, fixed Q360/S140 and765 held=702 preserved+63 new | BD1 design accepted; original H0/final-retention/population/capture/closure/effect/resource gates remain unestablished; P disabled |
| BD1 native provider/driver and qualification entry design | Eight files independently design-reviewed; concrete H0/G0/S0 roles, E1_PROTOCOL and conditional80/64-byte record packing;1125/51, Q360/S140,765 held unchanged | Actual H0 authority/final witness retention, source/build/runtime/effects/peak/time and qualification remain open;40 scenarios unqualified; P disabled |

The synthetic integration predictions were [1,0] against [0,1], so both were
wrong. Engineering success is not an accuracy claim. No accepted final scientific
cell has been added.

## Next bounded step

**Active 8 December priority:** All empirical excluded-dev pilots (`E112`/`E116`/`E117`), all 4 stages of the Production Phase 2 v2 code & canonical 51-target (`df=50`) analysis upgrade (`E118`–`E119`, independently code-reviewed with `0` findings), repo-wide static/156-file pytest verification (`ruff=0`, `mypy --strict=0` across `200` files, `verify_contract_freeze=True`, `155/156` pytest files passing with lone `test_phase2_cho_sweep.py` disk-headroom hit), and real-data RTX 4080 `subject_01` E2E production qualification (`E120`, [qual_summary.json](runs/coordination/cho51_production_v2_e2e_qual_20261208_v2/qual_summary.json), [results-audit-v1.json](runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/results-audit-v1.json), **`ACCEPTED_ENGINEERING_QUALIFICATION`**, `0` findings, `23.908 MiB` isolated footprint, `4/4` exact restore parity, `0/4` collapses, `eegnet 0.719`, `labram_linear 0.519` / sparse `1.71 KiB`, `labram_lora 0.731` / `+21.25 pp` vs linear / sparse `304.6 KiB`, `labram_full 0.625`) are **COMPLETE**. Next bounded step is strictly owner sign-off on **Decisions D1–D4** ([owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md)) + the 7-item Decision Register checklist ([phase2_downstream_analysis_readiness_audit_20261208.md](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md), storage option S1/S2/S3 & `R1`–`R7` disk reclamation in [phase2_storage_capacity_audit_20261208.md](docs/phase2/phase2_storage_capacity_audit_20261208.md)) before signing `experiment_freeze_signed = true`. The paragraphs below preserve the historical P3/BD1 native baseline context.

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

The full-restart contract remains unchanged for any claim that the old process
cannot persist. The adopted inventory addendum applies only to its narrower
present-byte observation; it does not authorize reuse of old launchers.

## Evidence to preserve

Bootstrap004 remains **FAILED_UNRELEASED_CONSUMED**. Both output streams reached
EOF, but the original child was not proven reaped and release stayed false.
Its missing runtime manifest and custody proof are not repaired by later PID
absence or by a documentation update.

Diagnostics005 remains **STATIC_SOURCE_IMPLEMENTED_REVIEWED_HELD_PRELAUNCH**.
Its independent source review resolved four findings; the earlier check found
all 75 predecessor files unchanged. Static review does not measure its runtime
diagnostics, resource use or cleanup behavior.

Exact source and saved records are available in the
[P3 archive](evidence/cho51-p3-source-checkpoint-20261028/README.md) and locally in
`runs/coordination/cho51_p3_contracts_20261027_v1` and
`runs/coordination/cho51_p3_diagnostics_20261028_v1`.
These paths hold historical evidence, not reusable execution authority.

The [3 November publication checkpoint](docs/phase2/cho51_push_checkpoint_20261103.md)
collects the reviewed CM1-through-CM6, S140 and PC1 supplied implementations,
whole-operation and provider contracts, BD1 design and current documentation.
Its [selected evidence packet](evidence/cho51-bd1-source-checkpoint-20261103/README.md)
preserves705 exact files/73,547,959 bytes, including491 accepted source inputs
and complete19 phase record directories. The twelve preceding active pages are
archived before this publication update. The commit containing this checkpoint
is the new publication context after a successful push;05b3a88 is its predecessor.
Use Git history and the push confirmation for the resulting commit identity.
Original source/receipts retain their identities; other live evidence and runtime
assets remain local. Publication adds no runtime qualification or P admission.

The previous app-managed Python base disappeared during preflight. The successful
v3-v8 operations used a freshly pinned retained Python3.12.14 installation
(732 files) whose exact path is recorded in the milestone's runtime inventory.
The old `.venv` still points to the unavailable base. Recheck rather than reusing
old runtime pins; this phase did not reinstall or relocate an environment.

## Resource and scientific boundaries

Use the applicable resource envelope in the project policy. The existing
4 GiB startup/4 GiB active amendment remains valid for the pending nonnumerical
contracts phase; it is not a blanket limit for unrelated workloads. Check actual
availability locally and retain time, memory, disk, thread and device guards.

Gate A has only the owner's narrow retrospective acceptance. Evaluation targets
are subjects02–52, with52 available source subjects. The final freeze remains
unsigned and accepted final scientific cells remain **0/1020**. Original spent
attempts, raw data, weights and receipts remain unchanged.

## Current documentation

- [Owner pre-freeze decision packet (D1–D4)](docs/phase2/owner_pre_freeze_decision_packet_20261208.md)
- [Production Phase 2 upgrade blueprint (`E113`)](docs/phase2/phase2_production_upgrade_blueprint_20261208.md)
- [Phase 2 storage & capacity audit (`E114`)](docs/phase2/phase2_storage_capacity_audit_20261208.md)
- [Phase 2 downstream analysis & decision register audit (`E115`)](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md)
- [Evidence index (`E01`–`E120`)](docs/where%20are%20we/EVIDENCE_INDEX.md)
- [Project overview, plan and research review](docs/where%20are%20we/README.md)
- [Local execution policy](docs/PROJECT_EXECUTION_POLICY.md)
- [L design acceptance](runs/coordination/cho51_p3_loader_design_20261029_v1/root-design-acceptance.json)
- [L implementation, Q2 acceptance and P2 failure](docs/phase2/cho51_p3_loader_implementation_20261031.md)
- [Startup diagnostic, fresh Q and accepted D observation](docs/phase2/cho51_p3_startup_diagnostic_implementation_20261031.md)
- [Native-memory bootstrap and fresh preparation](docs/phase2/cho51_p3_native_memory_bootstrap_20261031.md)
- [Finite L plan and Lhost successor design](docs/phase2/cho51_p3_finite_l_design_20261031.md)
- [Windows continuation](CONTINUE_HERE.md)
- [Exact historical document snapshots](docs/history/project_focus_20261028/README.md)

For the accepted D observation, use the revised actual review linked from the
startup milestone. It corrects two rounded FILETIME values in a convenience
JSON derivative against intact original records. Preserve exact decimal
identities when handling large Windows timestamps; do not route them through
floating-point JSON numbers. The original derivative and first review remain
retained as superseded identity summaries.

Current policy and this handoff supersede historical scheduling instructions in
dated reports. The 5 December work request covers the current project audit and engineering
follow-up. Admission and scientific decisions still use the project policy.

The frozen execution policy's dated "Current implementation boundary" paragraph
describes the 28 October checkpoint; its sentence naming the boundary collector
as next is historical progress, not the current work queue. The completed stages
and current BD1 provider/driver design are recorded above. Preserve the policy bytes:
its substantive custody requirements change only within the accepted local
validation contract's scope through implementation-specific adoption. Design
acceptance does not activate that replacement or authorize execution.
