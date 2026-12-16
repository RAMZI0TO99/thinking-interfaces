# Recommended next experiments

Updated 8 December 2026. The pinned Linux container two-control replay, the
Windows-host 44-fit deterministic completion (Option A), the pure Linux
container 260-fit cohort (Option B), the full **`20/20`** Phase 2 four-method ×
five-seed `subject_02` engineering cohort (`labram_lora` `5/5`, `eegnet` `5/5`,
`labram_linear` `5/5`, `labram_full` `5/5`), the torch-free **20/20 cohort
reconciliation & adaptation diagnostics**, the **upstream bounded-restore code
fix** (`ced15bee...`, `E109`), the expanded BD1 C11 / P3 held-test suites
(`71/71` Python checks + `7/7` C11 `/WX` & `-Werror` self-tests), the **offline
BD1 C11-vs-Python differential cross-verifier** (`164/164` checks bitwise
identical on MSVC & Clang), excluded-dev `subject_01` GPU **Pilots #1–#3
(`E112`, `E116`, `E117`)**, the **Phase 2 Production Blueprint, Storage Audit,
& Downstream Analysis Readiness Audit (`E113`–`E115`)**, AND the **complete
4-stage Production Phase 2 v2 code upgrade, canonical 51-target (`df=50`)
analysis implementation, repo-wide static/156-file pytest verification, and
real-data RTX 4080 `subject_01` E2E production qualification (`E118`–`E120`,
provenance `2d3c2857...`, `ruff=0`, `mypy --strict=0` across `200` files,
`verify_contract_freeze=True`)** are all complete and independently audited
(`0` findings), while all nine frozen evidence hashes and the portable Docker
archive remain preserved intact. See
[owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md),
[phase2_production_upgrade_blueprint_20261208.md](docs/phase2/phase2_production_upgrade_blueprint_20261208.md),
[phase2_storage_capacity_audit_20261208.md](docs/phase2/phase2_storage_capacity_audit_20261208.md),
and [phase2_downstream_analysis_readiness_audit_20261208.md](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md)
for the complete decision summary.

## 1. Completed two-control container replay and isolated discrepancy

Fresh container runs (`thinking-interfaces:deep-cu130`, Docker Desktop Engine
`29.7.2`, RTX 4080 Laptop GPU driver `617.71`, `--network none --gpus all`,
read-only input mounts) ran twice per control under the independently reviewed
runner `tools/local_validation/cho2017_deep_container_replay_v1/`:

| Target subject | Seed | Saved Windows host BA | Container Run 1 BA | Container Run 2 BA | Within-container exact? | Matches host? |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| `subject_05` | 23 | 0.7157894736842105 | 0.5842105263157895 | 0.5842105263157895 | Yes (all weights/probs/metrics) | No (`-13.16 pp`) |
| `subject_48` | 53 | 0.7315789473684211 | 0.6947368421052631 | 0.6947368421052631 | Yes (all weights/probs/metrics) | No (`-3.68 pp`) |

- **Artifact paths:**
  - Runner (`ACCEPTED_SOURCE_ONLY`, rev 3): `tools/local_validation/cho2017_deep_container_replay_v1/`
  - Reviews & audit (`ACCEPTED_OBSERVATION_HELD_44_BATCH`): `runs/coordination/cho2017_deep_container_replay_review_20261206_v1/`
  - Replay outputs & divergent artifacts: `runs/coordination/cho2017_deep_container_replay_20261206_v1/`
  - Discrepancy & discriminator artifacts: `runs/coordination/cho2017_deep_container_discrepancy_20261206_v1/`
- **Isolated cause:** Inputs, splits, preprocessing, `DataLoader` permutations,
  `cuda_rng_after_first_batch`, and `uniform_(0.0, 1.0)` match bit-for-bit
  across OSes. CPU `Tensor.uniform_(a, b)` with a nonzero lower bound
  (`uniform_(-0.1, 0.1)` / `xavier_uniform_` on all 6 `Deep4Net` conv weights)
  differs by 1–4 float32 ULPs between Windows and Linux PyTorch `2.13.0+cu130`
  builds. Starting inside the Linux container from Windows host `initial_weights`
  reproduced host `first_gradient`, `cuda_rng_after_first_batch`, `final_weights`,
  `probabilities`, `decisions`, all 17 non-timing metrics, and balanced accuracy
  bit-for-bit on both controls.

## 2. Completed Cho2017 Deep deterministic cohorts (Option A Windows-260 and Option B Linux-260)

- **Option A — Windows-host 44-fit completion & 260/260 cohort (`ACCEPTED_CANDIDATE_COMPARISON`):**
  All 44 retained `seed_71` (`subject_09`–`subject_52`) Deep cells (0 overlap
  with the 216 existing deterministic keys; 260 unique pairs total) were rerun
  on the matching Windows `.venv` runtime (`Python 3.12.16`, `torch 2.13.0+cu130`,
  `CUDA 13.0`, `cuDNN 92000`, RTX 4080 Laptop GPU driver `617.71`) under
  `tools/local_validation/cho2017_deep_host_44_v1/` (`ACCEPTED_SOURCE_ONLY`):
  - Consumed attempt `v1` (preserved untouched): `runs/coordination/cho2017_deep_deterministic_44_20261206_v1/` (33/44 fits before external VRAM drop to 2,925 MiB).
  - Accepted attempt `v2`: `runs/coordination/cho2017_deep_deterministic_44_20261206_v2/` (audited in `runs/coordination/cho2017_deep_host_44_review_20261206_v1/results-audit-v1.json`; `33/33` exact repeatability vs `v1`).
  - Paired 44-fit changes (`paired-44-scores.csv`): 42/44 changed BA; 44-cell mean moved `0.634232` → `0.635765` (`+0.1533 pp`, mean abs `3.5535 pp`, min `-13.16 pp`, max `+8.95 pp`).
  - Windows-260 Deep mean = **`0.641296`** (`SD 0.113351`, `95% CI [0.609739, 0.672853]`, `+0.0259 pp` vs saved `0.641036`), **Rank 4/7** (`ea_eegnet` `0.703316`, `shallow` `0.674253`, `eegnet` `0.656904`, `deep` `0.641296`, `tangent_lr` `0.609559`, `ea_tangent_lr` `0.605460`, `fbcsp` `0.588322`).
- **Option B — Pure Linux container 260/260 cohort (`ACCEPTED_LINUX_260_COMPARISON`, 0 findings):**
  All 260 Cho2017 Deep cells (5 seeds × 52 subjects across 13 twenty-fit batches)
  ran inside `thinking-interfaces:deep-cu130` under
  `tools/local_validation/cho2017_deep_container_260_v3/` (`v1`/`v2` preserved
  untouched):
  - Consumed attempt `v1` (preserved untouched): `runs/coordination/cho2017_deep_linux_260_20261206_v1/`.
  - Accepted attempt `v2`: `runs/coordination/cho2017_deep_linux_260_20261206_v2/` (audited in `runs/coordination/cho2017_deep_container_260_review_20261206_v3/results-audit-v1.json`; `2/2` exact single-fit control parity across all 6 trace digests and 17 non-timing metrics; `10/10` exact `v1`-vs-`v2` repeatability).
  - Pure Linux-260 Deep mean = **`0.637646`** (`SD 0.113998`, `95% CI [0.605909, 0.669383]`), **Rank 4/7** (unchanged across all seven methods).
  - Paired Linux−Windows 260-cell comparison (`paired-windows-vs-linux-260.csv`): mean delta `-0.3650 pp`, `SD 3.7602 pp`, median `-0.5263 pp`, mean abs `2.8200 pp`, range `-14.74 pp` to `+14.74 pp` (`112` positive / `136` negative / `12` exact equal).

## 3. Completed Phase 2 supplied-data held tests, BD1 C11 / P3 verifier, and four-method `subject_02` engineering observations

- **Expanded dual-compiler warnings-as-errors BD1 C11 + isolated Python held tests (`ACCEPTED_SUPPLIED_TEST_RESULTS`, `held_tests_v8`):**
  Following the 4-part independent read-only session meta-audit
  (`runs/coordination/cho51_session_meta_audit_20261207_v1/audit-report-v1.json`,
  resolutions in `audit-resolution-v1.json`), all actionable findings were
  remediated in versioned successors (`tables_v3`, `fsm_v4`,
  `custody_verifier_v5`, `multiseed_binding_v3`, `held_tests_v7`,
  `observation_v4`) and extended with the pure-Python torch-free three-method
  binder `tools/local_validation/cho51_three_method_binding_v3/`
  (`ACCEPTED_SOURCE_ONLY`, 0 findings in `runs/coordination/cho51_three_method_binding_review_20261207_v3/source-review-v3.json`;
  `v1`/`v2` preserved `CHANGES_REQUIRED`). Latest runner
  `tools/local_validation/cho51_supplied_held_tests_v8/`
  (`ACCEPTED_SOURCE_ONLY`, 0 blocking findings in `runs/coordination/cho51_supplied_held_tests_review_20261207_v8/source-review-v8.json`)
  ran into `runs/coordination/cho51_supplied_held_tests_run_20261207_v5/`
  (audited in `runs/coordination/cho51_supplied_held_tests_review_20261207_v8/results-audit-v1.json`):
  - **BD1 C11 (0 warnings across 17 C files, 7/7 self-tests passing on both MSVC 19.44.35228 `/std:c11 /W4 /WX` and Clang 21.1.6 `-std=c11 -Wall -Wextra -Wpedantic -Werror`):** `bd1_e1_source_v1`, `bd1_e1_record_tests_v2`, `bd1_e1_s0_capture_v1`/`tests_v2`, `bd1_e1_resource_sample_v1` (`sample.c` `PASS_STATIC_NO_DEFECTS`)/`tests_v2`, closed tag/effect/schedule tables `bd1_e1_tables_v3`, and pure C11 FSM + `S0` driver + FIPS 180-4 SHA-256 `bd1_e1_fsm_v4` (all predecessors preserved untouched).
  - **Isolated Python `-B` (8/8 suites, 71/71 checks, 7/7 torch-free verified `torch_in_sys_modules: false`, 34/34 pinned inputs, 56/56 deep `reference_pins`, 11-root `__pycache__` scan verified `0` new `.pyc` files):** `witness_v1` (12/12), `binding_v1` (21/21), `observation_v1` (3/3), `record_v2` (5/5), `snapshot_v3` (4/4), P3 local custody-boundary fail-closed semantic verifier `cho51_custody_verifier_v5` (9/9, all 48/48 `acceptance-cases.json`), pure-Python multi-seed LoRA binder `cho51_lora_multiseed_binding_v3` (8/8), and pure-Python three-method binder `cho51_three_method_binding_v3` (9/9, covering `eegnet`, `labram_linear`, `labram_full` × 5 seeds / 30 recipes). Hardened runners `cho51_lora_engineering_observation_v4` and `cho51_three_method_observation_v2` are both `ACCEPTED_SOURCE_ONLY` (0 blocking findings).
- **Full 5/5 first-tranche genuine `subject_02 / labram_lora / five shots / repetition 1` engineering observation cohort (`ACCEPTED_ENGINEERING_OBSERVATION`):**
  All five first-tranche seeds (`11, 23, 37, 53, 71`) ran end-to-end into fresh
  isolated stores (default `runs/phase2/selected_sources/`, `selection_evidence/`,
  and `recorder/` untouched; `subject_03`–`subject_52` never queried as targets;
  510 total real LOSO folds, 26,265 gradient steps, 0 `subject_02` leakage, 5/5
  official `TrainedLoRAManifestRunner` bit-for-bit parity, 5/5 torch-free
  `PERMITTED_CHANGES` on the exact 4 trainable tensors with 221 frozen tensors
  unchanged and `scale=0.25`):

| Seed | Runner | Selected | `lr_1e-3` LOSO BA | `lr_2e-3` LOSO BA | Engineering-only `subject_02` query BA (159 trials) | Isolated store | Audit record |
| ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| 11 | `v1` | `lr_2e-3` | `0.495023` | `0.504641` | `5417/12640` (`0.428560`) | `runs/phase2/cho51_lora_selected_store_20261206_v1/` | `runs/coordination/cho51_lora_engineering_observation_review_20261206_v1/results-audit-v1.json` |
| 23 | `v3` | `lr_1e-3` | `0.509925` | `0.501362` | `5957/12640` (`0.471282`) | `runs/phase2/cho51_lora_selected_store_seed23_20261207_v1/` | `runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v1.json` |
| 37 | `v3` | `lr_2e-3` | `0.498071` | `0.508826` | `6157/12640` (`0.487104`) | `runs/phase2/cho51_lora_selected_store_seed37_20261207_v1/` | `runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v2-seed37.json` |
| 53 | `v3` | `lr_1e-3` | `0.493067` | `0.492100` | `6833/12640` (`0.540585`) | `runs/phase2/cho51_lora_selected_store_seed53_20261207_v1/` | `runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v3-seed53.json` |
| 71 | `v3` | `lr_1e-3` | `0.499176` | `0.498474` | `6337/12640` (`0.501345`) | `runs/phase2/cho51_lora_selected_store_seed71_20261207_v1/` | `runs/coordination/cho51_lora_engineering_observation_review_20261207_v3/results-audit-v4-seed71.json` |

- **Remaining three first-tranche Cho methods on `subject_02 / five shots / repetition 1` via `tools/local_validation/cho51_three_method_observation_v2/` (`ACCEPTED_SOURCE_ONLY`, 0 findings):**
  - **`eegnet` (`5/5` seeds complete & audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings):** 510 total LOSO folds / 26,265 steps, 0 `subject_02` leakage, 5/5 `BCIAnchorManifestRunner.predict_target` bit-exact parity, 5/5 torch-free `PERMITTED_CHANGES` on the exact 12/12 EEGNet parameters (`2,642` scalars) with all 9/9 frozen BatchNorm buffers bit-identical (including 3 scalar `int64` `num_batches_tracked`), 6/6 live negative tamper checks failed closed, seed 11 100% bit-exact vs consumed `v1`:

| Seed | Selected | `lr_1e-3` LOSO BA | `lr_2e-3` LOSO BA | Engineering-only `subject_02` query BA (159 trials) | Isolated store | Audit record |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 11 (`v2`) | `lr_1e-3` | `0.496181` | `0.493576` | `5553/12640` (`0.439320`) | `runs/phase2/cho51_eegnet_selected_store_seed11_20261207_v2/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seed11.json` |
| 23 (`v1`) | `lr_1e-3` | `0.507096` | `0.504571` | `3021/6320` (`0.478006`) | `runs/phase2/cho51_eegnet_selected_store_seed23_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json` |
| 37 (`v1`) | `lr_2e-3` | `0.500551` | `0.500729` | `41/79` (`0.518987`) | `runs/phase2/cho51_eegnet_selected_store_seed37_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json` |
| 53 (`v1`) | `lr_1e-3` | `0.494586` | `0.487641` | `6469/12640` (`0.511788`) | `runs/phase2/cho51_eegnet_selected_store_seed53_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json` |
| 71 (`v1`) | `lr_2e-3` | `0.503156` | `0.504550` | `6537/12640` (`0.517168`) | `runs/phase2/cho51_eegnet_selected_store_seed71_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-eegnet-seeds23-71.json` |

  - **`labram_linear` (`5/5` seeds complete & audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings):** 510 LOSO folds / 26,265 steps, 0 `subject_02` leakage, 5/5 `LaBraMTuningManifestRunner.predict_target` parity (live replay on `seed 71`), 5/5 torch-free `PERMITTED_CHANGES` on exact `2/223` head tensors (`head.bias`, `head.weight`), `0` pretrained backbone mismatches across all 5 seeds (`220/221` full + `temporal_embedding[:, :5, :]` slice), 16/16 live cohort negative tamper checks failed closed:

| Seed | Selected | `lr_1e-3` LOSO BA | `lr_2e-3` LOSO BA | Engineering-only `subject_02` query BA (159 trials) | Isolated store | Audit record |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 11 (`v1`) | `lr_2e-3` | `0.494900` | `0.504886` | `5417/12640` (`0.428560`) | `runs/phase2/cho51_labram_linear_selected_store_seed11_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seed11.json` |
| 23 (`v1`) | `lr_1e-3` | `0.509802` | `0.501362` | `5957/12640` (`0.471282`) | `runs/phase2/cho51_labram_linear_selected_store_seed23_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json` |
| 37 (`v1`) | `lr_2e-3` | `0.497948` | `0.508483` | `6157/12640` (`0.487104`) | `runs/phase2/cho51_labram_linear_selected_store_seed37_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json` |
| 53 (`v1`) | `lr_1e-3` | `0.493071` | `0.491837` | `6833/12640` (`0.540585`) | `runs/phase2/cho51_labram_linear_selected_store_seed53_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json` |
| 71 (`v1`) | `lr_1e-3` | `0.499176` | `0.497858` | `3129/6320` (`0.495095`) | `runs/phase2/cho51_labram_linear_selected_store_seed71_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-linear-seeds23-71.json` |

  - **`labram_full` (`5/5` seeds complete & audited, `ACCEPTED_ENGINEERING_OBSERVATION`, 0 findings — closes `20/20` four-method × five-seed `subject_02` cohort):** 510 LOSO folds / 26,265 steps, 0 `subject_02` leakage, 5/5 `LaBraMTuningManifestRunner.predict_target` parity (live replays on `seeds 11, 23, 37`), 5/5 torch-free `PERMITTED_CHANGES` on `211/223` model tensors (`209/221` backbone + `head.bias`, `head.weight`; `12` softmax-invariant `backbone.blocks.{0..11}.attn.k_norm.bias` tensors bit-identical to pretrained across all 5 seeds), 20/20 live cohort negative tamper checks failed closed, `seed 11` `v2` 100% bit-exact Stage 1 vs consumed `v1`:

| Seed | Selected | `lr_1e-3` LOSO BA | `lr_2e-3` LOSO BA | Engineering-only `subject_02` query BA (159 trials) | Isolated store | Audit record |
| ---: | --- | ---: | ---: | ---: | --- | --- |
| 11 (`v2`) | `lr_1e-3` | `0.503481` | `0.499133` | `1/2` (`0.500000`, `[[80,0],[79,0]]`) | `runs/phase2/cho51_labram_full_selected_store_seed11_20261207_v2/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seed11.json` |
| 23 (`v1`) | `lr_2e-3` | `0.500883` | `0.504441` | `6189/12640` (`0.489636`) | `runs/phase2/cho51_labram_full_selected_store_seed23_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json` |
| 37 (`v1`) | `lr_1e-3` | `0.498961` | `0.498798` | `1/2` (`0.500000`, `[[0,80],[0,79]]`) | `runs/phase2/cho51_labram_full_selected_store_seed37_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json` |
| 53 (`v1`) | `lr_2e-3` | `0.500875` | `0.501685` | `2809/6320` (`0.444462`) | `runs/phase2/cho51_labram_full_selected_store_seed53_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json` |
| 71 (`v1`) | `lr_1e-3` | `0.499233` | `0.499032` | `633/1264` (`0.500791`) | `runs/phase2/cho51_labram_full_selected_store_seed71_20261207_v1/` | `runs/coordination/cho51_three_method_observation_review_20261207_v2/results-audit-labram-full-seeds23-71.json` |
  - **Upstream protected-repo bounded-restore fix (now implemented & independently reviewed, `ACCEPTED_CODE_FIX`, 0 findings):** After sealing the 20/20 cohort & reconciliation on `ce4b3356...`, `evaluation/phase2_cho_source_restore.py` and `evaluation/phase2_selected_source_store.py` (plus 2 regression test files) were fixed to pass method-specific `maximum_weights_bytes` (`1 MiB` / `64 MiB`) and use `1 MiB`-chunked `_read_stream_bounded()`, audited in [code-review-v2.json](runs/coordination/cho51_upstream_restore_fix_review_20261207_v1/code-review-v2.json) (post-fix provenance `ced15bee...`, uncommitted pending owner authorization).

## 4. Completed 20/20 reconciliation, diagnostics, & BD1 C11-Python cross-verification (7–8 December)

- **20/20 cohort reconciliation & diagnostics (`ACCEPTED_COHORT_RECONCILIATION`, 0 findings on `ce4b3356...`):**
  [cho51_four_method_cohort_reconcile_20261207_v1](runs/coordination/cho51_four_method_cohort_reconcile_20261207_v1/summary.json) (runner `tools/local_validation/cho51_four_method_cohort_reconcile_v3/`, audit [results-audit-v1.json](runs/coordination/cho51_four_method_cohort_reconcile_review_20261207_v3/results-audit-v1.json)) and [cho51_subject02_four_method_engineering_diagnostics_20261207.md](docs/phase2/cho51_subject02_four_method_engineering_diagnostics_20261207.md) prove `labram_lora ≈ labram_linear` (`794/795` identical query predictions, `max ||0.25·B@A||_F / ||W_qkv||_F = 7.51e-5`), `labram_full` `38.82%–76.08%` LOSO fold collapse (`patch_embed` `6.60%–14.16%` shift, `60/60` `k_norm.bias` exact `0.0` invariance), and chance-level smoke budgets (`0.501–0.503` BA, frozen `eval()` BatchNorm on `eegnet`).
- **Offline BD1 E1 C11-vs-Python cross-verifier (`ACCEPTED_SUPPLIED_CROSS_VERIFICATION`, 0 findings):**
  [bd1_e1_cross_verify_20261208_v1](runs/coordination/bd1_e1_cross_verify_20261208_v1/summary.json) (runner `tools/local_validation/bd1_e1_cross_verify_v2/`, audit [results-audit-v1.json](runs/coordination/bd1_e1_cross_verify_review_20261208_v2/results-audit-v1.json)) passed `9/9` negative-tamper oracle self-tests and **`164/164`** differential vectors across 7 categories directly vs `packing.json` and independent Python stdlib reference codecs, with bitwise-identical `7,964` B raw stdout (`10acc1da...`) on MSVC `19.44.35228` (`/WX`) and Clang `21.1.6` (`-Werror`).

- **Excluded-dev `subject_01` GPU Pilots #1–#3 (`E112`, `E116`, `E117`; all 3 complete & audited, `0/1,020` scientific cells):**
  - **Pilot #1 (`ACCEPTED_ENGINEERING_SENSITIVITY_PILOT`, `0` findings):** `runs/coordination/cho51_prefreeze_sensitivity_20261208_v2/` (`20/20` runs, `1,945.37s` worker; audit `runs/coordination/cho51_prefreeze_sensitivity_review_20261208_v3/results-audit-v1.json`) — proved `EEGNet` BN+`AdamW` jump (`0.491 -> 0.716`, `36.6s`), 12-block `LoRA+` separation (`100% -> 56.9%–60.0%` linear argmax, `0.450 -> 0.619`), `LaBraM Full` LLRD collapse fix (`100% -> 0%`, `patch_embed Δ` cut `345×`, up to `0.731`), and `~44.5-day` 51-fold inner-LOSO vs `~24–44h` single-fit projection.
  - **Pilot #2 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings):** `runs/coordination/cho51_prefreeze_regularization_ablation_20261208_v2/` (`21` fits / `252` support evals / `273` rows, `2,645.68s` worker; audit `runs/coordination/cho51_prefreeze_regularization_ablation_review_20261208_v3/results-audit-v1.json`) — proved bit-exact cached frozen-feature `labram_linear` (`0.0` same-batch diff, `3.41e-5` cross-batch, `13.10s` extract -> `2.25s/fit`, `34.6×` speedup), `EEGNet` 4-shot scaling (`0.613 -> 0.708 -> 0.750` at 20-shot with `ls=0.1`, `0` collapses, `head_only_ls01` protecting 1-shot at `0.615`), and the negative finding that stacking `drop_prob=attn_drop_prob=drop_path_prob=0.1` (`48` gates) stalls 3–5 ep LaBraM at `loss=0.696–0.701`.
  - **Pilot #3 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `0` findings):** `runs/coordination/cho51_prefreeze_labram_nodrop_ablation_20261208_v1/` (`15` fits / `180` support evals / `195` rows, `3,270.91s` worker; audit `runs/coordination/cho51_prefreeze_labram_nodrop_ablation_review_20261208_v1/results-audit-v1.json`) — closed the `drop=0.0, ls=0.1` gap with **`0/156` collapses** across all `LoRA+` & `Full LLRD` rows, `LoRA+ e5` `0sh=0.6813` / `reg_l2sp 1–20sh=0.6625–0.6813` (`ECE 0.064–0.088`, `+16.0 pp` over linear), and `Full LLRD e3` (`188.2s`, `0sh=0.6688`, `1sh=0.6938`, `5sh head_only=0.6729`, `20sh unreg=0.6958` up to `0.738`, `ECE 0.033–0.109`, dominating `e5`), locking a **`~31.8 GPU-hour`** full-study budget.
  - **Phase 2 Readiness Audits (`E113`–`E115`):** `docs/phase2/phase2_production_upgrade_blueprint_20261208.md`, `docs/phase2/phase2_storage_capacity_audit_20261208.md`, and `docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md`.
  - **Completed 4-Stage Production Phase 2 v2 Upgrade & Real-Data `subject_01` E2E Qualification (`E118`–`E120`, provenance `2d3c2857...`, `0` findings):** Stages 1–2 (`runs/coordination/cho51_phase2_v2_stage12_review_20261208_v1/code-review-v3.json`), Stages 3A–3B (`runs/coordination/cho51_phase2_v2_stage3_review_20261208_v1/code-review-v3.json`), and Stage 4 E2E RTX 4080 qualification strictly on excluded `subject_01` (`runs/coordination/cho51_production_v2_e2e_qual_20261208_v2/qual_summary.json`, audit `runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/results-audit-v1.json`, **`ACCEPTED_ENGINEERING_QUALIFICATION`**, `23.908 MiB` isolated footprint, `4/4` exact restore parity, `0/4` collapses, `eegnet 0.719`, `labram_linear 0.519` / sparse `1.71 KiB`, `labram_lora 0.731` / `+21.25 pp` vs linear / sparse `304.6 KiB`, `labram_full 0.625`; `ruff=0`, `mypy --strict=0` across `200` files, `verify_contract_freeze=True`, `155/156` pytest files passing with lone `test_phase2_cho_sweep.py` disk-headroom hit).

## 5. Next actionable owner decisions (detailed in [owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md))

1. **D1 — Commit/push audited bounded-restore + Phase 2 v2 upgrade (`2d3c2857...`):** Authorize committing the audited bounded-restore (`E109`) + 4-stage Phase 2 v2 upgrade (`E118`–`E120`, incl. synced `configs/contract_freeze.toml`, `ruff=0`, `mypy --strict=0` across `200` files, `verify_contract_freeze=True`, `155/156` pytest files passing with lone `test_phase2_cho_sweep.py` live `D:` disk-headroom hit) + audited validation packages/docs (explicit file list; exclude pre-existing unrelated edits), and refresh the 45 source-bound controls when RAM $\ge 10$ GiB.
2. **D2 — Cho2017 Deep benchmark adoption:** Adopt **Option A (Windows-260, `0.641296`, Rank 4/7)** for the primary 1,820-record comparison table + publish **Option B (Linux-260, `0.637646`, Rank 4/7)** as a cross-OS sensitivity appendix; lock one OS/container runtime across all 1,020 Phase 2 cells.
3. **D3 — Phase 2 scientific freeze sign-off & storage choice (`experiment_freeze_signed: false`, `0/1,020` scientific cells):** All empirical pilots (`E112`/`E116`/`E117`), all 4 production Phase 2 v2 code/analysis stages (`E118`–`E119`), and the real-data RTX 4080 `subject_01` E2E production qualification (`E120`) are **complete and independently audited (`0` findings)**. Sign off on the 7-item Decision Register checklist (incl. pending Decision 6/7 checkpoint-overlap review), choose storage option **S1 (`6.00 GiB` + owner-approved `5.10 GiB` zero-risk disk reclamation `R1`–`R7`) vs S2 (`0.49 GiB` peak offload) vs S3 (`2.31 GiB`)**, choose 5-shot (`1,020` cells) vs 4-shot (`4,080` cells) scope, and ONLY THEN sign `experiment_freeze_signed = true` to launch `subject_02`–`subject_52` (`~31.8 GPU-hours`).
4. **D4 — Native BD1 / `H0` & P3 custody track:** Offline supplied-data verification is complete (`held_tests_v8` + `bd1_e1_cross_verify_v2`). Hold native BD1/`H0` unless provisioning an independent trusted Windows host (`H0`) to discharge the 6 host-level blocking gates (`H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004` `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, `0/40` BD1 design obligations qualified).
