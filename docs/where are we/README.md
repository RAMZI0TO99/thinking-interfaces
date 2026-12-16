# Where are we? — Thinking Interfaces

Updated **8 December 2026 (Asia/Riyadh)**. This is the current project overview.
Work is planned, reviewed and admitted within this project under the
[project execution policy](../PROJECT_EXECUTION_POLICY.md).

We have an EEG research platform and several qualified engineering components.
The scientific study has **0 accepted final cells out of 1,020** (`experiment_freeze_signed: false`, `scientific_targets_evaluated: []`).

Between **6 and 8 December 2026 (`E104`–`E120`)**, independently reviewed engineering work completed:

- **Cho2017 Deep deterministic benchmark cohorts (`E104`–`E105`):** Two-control Linux container replay (`ACCEPTED_OBSERVATION_HELD_44_BATCH`), isolating cross-OS drift to 1–4 float32 ULPs in CPU `Tensor.uniform_(a, b)` ($a \ne 0$) / `xavier_uniform_`; full **260/260** Windows host candidate comparison (`0.641296`, Rank 4/7, `ACCEPTED_CANDIDATE_COMPARISON`) and pure **260/260** Linux container cohort (`0.637646`, Rank 4/7, `ACCEPTED_LINUX_260_COMPARISON`, `0` findings); frozen `runs/benchmark/` untouched.
- **Held tests v8 & BD1 C11↔Python differential cross-verification (`E106`, `E110`):** MSVC `/std:c11 /W4 /WX` and Clang `-std=c11 -Wall -Wextra -Wpedantic -Werror` compiled all 17 BD1 C files (`0` warnings, `7/7` self-tests); isolated `-B` Python passed `8/8` suites / `71/71` checks (`ACCEPTED_SUPPLIED_TEST_RESULTS`), and `bd1_e1_cross_verify_v2` passed **`164/164`** C11-vs-Python checks + `9/9` tamper oracles with bitwise-identical `7,964` B stdout (`ACCEPTED_SUPPLIED_CROSS_VERIFICATION`, `0` findings). Supplied-data only: `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `0/40` BD1 obligations qualified.
- **Full `20/20` `subject_02` Phase 2 engineering cohort & diagnostics (`E107`–`E108`):** All four methods (`labram_lora`, `eegnet`, `labram_linear`, `labram_full`) × 5 seeds (`2,040` inner LOSO folds / `105,060` updates, `0` target leakage, isolated stores) independently audited (`ACCEPTED_ENGINEERING_OBSERVATION`) and reconciled (`ACCEPTED_COHORT_RECONCILIATION`, `0` findings) on provenance `ce4b3356...`, exposing chance-level smoke budgets (`0.501–0.503` BA), `labram_lora ≈ labram_linear` (`794/795` identical), and `labram_full` LOSO collapse (`38.8%–76.1%`). `subject_03`–`subject_52` remain untouched.
- **Upstream bounded-restore fix & full-repo static/pytest audit (`E109`, `E111`):** Independently reviewed `ACCEPTED_CODE_FIX` (`0` findings) in `evaluation/phase2_cho_source_restore.py` and `evaluation/phase2_selected_source_store.py` (post-fix provenance `ced15bee...`, `ruff=0`, `mypy --strict=0` across 131 files, `152/153` test files passing; sole failing file is pre-existing `tests/test_contract_freeze.py` drift on `core/run_record.py` vs `2026-08-31` `configs/contract_freeze.toml`).
- **Excluded-dev `subject_01` GPU Pilots #1–#3 (`E112`, `E116`, `E117` — all 3 complete & independently audited with `0` findings):** Zero-contamination engineering pilots strictly on permanently excluded `subject_01` locked the Phase 2 v2 recipes: `EEGNet` (`input_scale=1e6`, `AdamW`, train-mode BN, constrained head, `0.491 -> 0.716 -> 0.750` at 20-shot, `0` collapses), cached frozen-feature `labram_linear` (`0.0` same-batch diff, `34.6×` speedup, `4.1s/fit`), negative proof that stacking `drop=0.1/0.1/0.1` (`48` gates) stalls 3–5 ep LaBraM (`0.500–0.508`), and Pilot #3 (`E117`, `drop=0.0, ls=0.1`, `0/156` collapses across `LoRA+` & `Full LLRD`) proving 12-block `LoRA+` `e5` (`0sh=0.681`, `reg_l2sp 1–20sh=0.663–0.681`, `ECE 0.064–0.088`, `+16.0 pp` over linear) and 3-ep `Full LLRD 0.65` (`188.2s`, `0sh=0.669`, `1sh=0.694`, `5sh=0.673`, `20sh=0.696`, `ECE 0.033–0.109`, dominating 5-ep in BA, ECE & speed) — locking a **`~31.8 GPU-hour`** full-study budget.
- **Phase 2 readiness audits & owner decision packet (`E111`, `E113`–`E115`):** Consolidated into the [Owner Pre-Freeze Decision Packet](../phase2/owner_pre_freeze_decision_packet_20261208.md) alongside the [Production Upgrade Blueprint](../phase2/phase2_production_upgrade_blueprint_20261208.md), [Storage & Capacity Audit](../phase2/phase2_storage_capacity_audit_20261208.md), and [Downstream Analysis & Decision Register Audit](../phase2/phase2_downstream_analysis_readiness_audit_20261208.md).
- **Complete 4-Stage Production Phase 2 v2 Upgrade & Real-Data `subject_01` E2E Qualification (`E118`–`E120`, provenance `2d3c2857...`, `0` findings):** Implemented and independently code-reviewed Stages 1–2 (`ACCEPTED_CODE_CHANGE`) & Stages 3A–3B (`ACCEPTED_CODE_CHANGE`) covering `configs/contract_freeze.toml` (`verify_contract_freeze=True`), opt-in `fixed_preregistered_v2` AdamW/LLRD/LoRA+/L2-SP/BN-train/cached-linear training, `sparse_frozen_init_v2` single-copy storage, additive `ece_10bin`/`cohen_kappa`/collapse cell persistence, `allow_frozen`, and canonical 51-target (`df=50`) `prepare_cho51_route` + `evaluation/phase2_cho51_analysis.py`. Verified repo-wide (`ruff=0`, `mypy --strict=0` across `200` files, `155/156` pytest files passing with lone `test_phase2_cho_sweep.py` live `D:` disk-headroom hit) and live-qualified end-to-end on RTX 4080 strictly on excluded dev `subject_01` (`ACCEPTED_ENGINEERING_QUALIFICATION`, `0` findings, `23.908 MiB` isolated footprint, `4/4` exact restore parity, `0/4` collapses: `eegnet 0.719`, `labram_linear 0.519` / sparse `1.71 KiB`, `labram_lora 0.731` / `+21.25 pp` vs linear / sparse `304.6 KiB`, `labram_full 0.625`). Scientific cells remain `0/1,020` (`experiment_freeze_signed: false`).

Earlier historical context from the [5 December checkout audit](../phase2/cho51_resume_audit_20261205.md) and October–November 2026 P3/BD1 records remains preserved below.

The [local validation contract](../phase2/cho51_p3_local_validation_contract_20261029.md)
has independent design acceptance. It binds 117 candidate cases, 34 successor
controls and 26 qualification scenarios to separate qualification, preparation,
loader/collection, validation and closeout stages. The two retired shared-window
controls are explicitly replaced by local-window controls.

The [P2 dependency map and file-only caller](../phase2/cho51_p3_dependency_preparation_20261029.md) have accepted Q10 qualification (198 methods, eight UTC controls, two native fault controls and three sharing checks) and accepted P10 physical preparation: 20,406 files, 888 native images and 4,843 dependency edges. The 105.32-second run completed full final input verification and owned cleanup. Earlier failures and unknown cleanup remain frozen; physical preparation does not qualify loader/ABI behavior.

The [native-memory bootstrap and refreshed preparation](../phase2/cho51_p3_native_memory_bootstrap_20261031.md) are implemented and source-reviewed. Fresh native-bootstrap Q2 accepted 368 methods and all required controls, including two actual P-bootstrap cases. Separately admitted P2 returned successfully in 116.96 seconds, reporting 21,115 files, 893 native images and 4,847 dependency edges, full final verification and owned cleanup. P physical preparation is independently accepted for this operation.

The [BD1 B0/B1 provider/driver and qualification-entry design](../phase2/cho51_p3_b0b1_design_20261103.md) is independently accepted for design only. Eight files define proposed native G0/S0 under an independently adopted H0, a distinct one-request E1_PROTOCOL entry, witness ownership and conditional fixed-record packing. No test child or Q/S discovery is part of E1. Source remains1125/51, fixed Q360/S140 and765 exact held rows; no new methods or execution. All33 report roles and16 closeout roles remain unchanged; P stays disabled.

The [PC1 supplied implementation](../phase2/cho51_p3_pc1_implementation_20261103.md), PC1 design and whole-operation predecessors remain frozen. BD1's40 scenarios join all32 PC1,32 whole-operation,32 CM6 and24 S140 scenarios as unqualified obligations. Conditional byte fit does not establish original H0 availability/isolation, full populations, final M witness retention or complete capture/closure/resource feasibility.

The [checkout audit](../phase2/cho51_resume_audit_20261205.md) found the reviewed BD1 design and
no verifiable v4 source package. H0 remains unestablished, E1 remains
unadmitted and P is disabled. The retained source and review pins are
needed to verify the reported v4 milestone.

The [bounded resolver](../phase2/cho51_p3_bounded_resolver_20261031.md) and [supplied-data codec](../phase2/cho51_p3_lossless_codec_implementation_20261101.md) retain their accepted scoped evidence. The [fixed probe](../phase2/cho51_p3_probe_implementation_20261101.md) remains source-reviewed but fresh Q is NOT ACCEPTED: six consumed attempts, latest32 method and three sharing passes followed by a later control deadline and incomplete final verification. Latest owned cleanup is established;8bf386d1 final caller,6f9c898c final caller/outer/bootstrap and131bc595 outer/bootstrap custody remain UNKNOWN. Historical [QD a1f12701](../phase2/cho51_p3_qd_execution_20261102.md) retains59/42 timing records,37.7609334s prefix,45.4523028s external return, final verification and owned closure, but overall INCOMPLETE_REFUSED for17/16 closeout accounting. No repair, retry or second QD is inferred. [SC1](../phase2/cho51_p3_sc1_implementation_20261102.md) and the [HB1 design](../phase2/cho51_p3_host_binding_design_20261102.md) remain frozen source/design predecessors;54 SC1 and10 QD methods,24 HB/40 SC/36 diagnostic scenarios remain unqualified. Complete-Q timing/output feasibility is NOT_ESTABLISHED.

Full Q probe32/100/384 and every control remain held; all guards remain. No original-package-path custody, continuation or debt discharge is established. All18,793 resolver rows,13,406 inventory occurrences,724 queues,1,782 frontiers,1,786 binding loads and3,972 effects remain open. Complete continuation is INFEASIBLE_UNDER_CURRENT_GUARDS: at least31,002 rows against24,000; conditional node/raw-byte findings retain scope. G2 is INCOMPLETE_REFUSED; candidate117/V34 and science remain unexecuted. Old failures stay consumed; documentation does not refresh P custody or census.

The [accepted v8 inventory](../phase2/cho51_p3_inventory_observation_20261029.md)
remains a 742-file current-byte observation with 19 passing tests. The 117
candidate tests and 34 successor controls remain unexecuted. Bootstrap004 stays
consumed, diagnostics005 held, custody UNRESOLVED and006 unadmitted. Scientific
cells remain 0/1020. The new scoped policy replacement takes effect only through
implementation-specific adoption; the full-restart claim remains unchanged.

## Read these documents

| Document | What it answers |
| --- | --- |
| [Owner Pre-Freeze Decision Packet](../phase2/owner_pre_freeze_decision_packet_20261208.md) | Immediate owner decisions D1–D4 (upstream commit, Deep 260/260 adoption, Phase 2 v2 upgrade, BD1/`H0` track) |
| [Production Upgrade Blueprint](../phase2/phase2_production_upgrade_blueprint_20261208.md) | Line-referenced 4-stage Phase 2 v2 PR plan and compatibility audit (`E113`) |
| [Storage & Capacity Audit](../phase2/phase2_storage_capacity_audit_20261208.md) | Byte-accurate `D:` disk budget vs hard `20 GiB` floor and sparse/offload options (`E114`) |
| [Downstream Analysis Audit](../phase2/phase2_downstream_analysis_readiness_audit_20261208.md) | 51-target (`1,020`-cell, `df=50`) analysis blockers, query-logit retention, and Decision Register checklist (`E115`) |
| [PROJECT_PLAN.md](PROJECT_PLAN.md) | Research question, adopted study, next engineering steps and completion criteria |
| [LITERATURE_REVIEW.md](LITERATURE_REVIEW.md) | Previous studies behind the datasets, models, adaptation methods and evaluation |
| [PROGRESS_REPORT.md](PROGRESS_REPORT.md) | What has been built, actually validated and left unfinished |
| [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md) | Original decisions, qualifications and preserved evidence (`E01`–`E120`) |
| [HANDOFF.md](../../HANDOFF.md) | Current technical starting point |
| [Project execution policy](../PROJECT_EXECUTION_POLICY.md) | Local ownership, review, resource checks and execution admission |

## Current position

| Area | Current status |
| --- | --- |
| Phase I platform | Historical 5,950-record benchmark across 170 participants, with scoped audits and limitations |
| Gate A | Accepted on 12 October under the exact retrospective amendment; the stronger original numerical claim remains unestablished |
| First Phase II tranche | Cho2017 subjects 02–52, four methods, five seeds and five support trials per class; 1,020 cells, with all 52 source subjects retained |
| Linear restoration factory | 65 focused tests and one genuine locked restoration accepted |
| Linear parent/worker integration | 63 focused cases, 27 guard controls and one synthetic engineering episode accepted |
| Canonical metadata boundary | 133 distinct cases, 399 phase reports and 34 distinct controls / 102 instances accepted |
| P3 adapter and telemetry design | Complete and independently statically reviewed |
| Metadata/profile and telemetry contracts | Implemented and statically reviewed; **117 candidate tests and 34 controls unexecuted** |
| Bootstrap004 | **FAILED_UNRELEASED_CONSUMED**; unresolved ownership/cleanup evidence retained |
| Diagnostics005 | Independently statically reviewed, with a deliberate prelaunch hold; no runtime exercise |
| Local custody design | Independently reviewed; three schemas and48 acceptance scenarios; full matrix and positive boundary remain unqualified |
| Boundary implementation | 25 subset tests passed; bounded raw capture retained32events with truncation; positive boundary remains unqualified |
| Retained reader and auxiliary joins | 45 tests passed; six-artifact retained read check; local integrity/record consistency only; failed v2 attempt preserved |
| Focused provider capture and decoding | 73 passing v5 tests; four supported records decoded from six saved rows; v4 namespace defect preserved; no positive custody boundary |
| Custody evidence intake | 25 passing v6 tests; nine retained artifacts; reviewed UNRESOLVED disposition; six evidence gaps remain |
| Local log recovery |16 passing tests; original command transcript recovered; six Sysmon queries denied |
| Current-byte inventory |19 passing tests; separate accepted742-file retained observation; no historical or launch authority |
| Local validation contract | Independent design acceptance;117 cases and34 successor controls remain unexecuted; full26 qualification matrix remains incomplete |
| Preparation foundation | Four supplied-data source files accepted; all31 methods passed within Q4 |
| Q supervisor and retained reader | Q4 accepted:73 methods,eight timestamp controls and two native fault controls; scoped owned lifecycle closed |
| P1 preparation engine | Q qualification accepted:108 methods including35 new preparation methods,eight timestamp controls and two fault controls; synthetic engine scope; later P10 establishes physical preparation |
| P2 dependency map and caller | Q10: 198 methods plus scoped controls; P10: accepted 20,406-file map, 888 native images and 4,843 edges, complete final verification and owned cleanup |
| L observer and collection implementation | Source-reviewed; native-bootstrap Q2 accepted 368 methods and required controls; finite plan incomplete and no L collection |
| Startup diagnostic | Implemented and source-reviewed; SQ3 accepted 124 methods and required controls; separate D2 observation accepted with owned cleanup; no constructor-completion marker |
| Native-memory bootstrap and fresh P | LP4/LQ4 source-reviewed; Q2 accepted; P2 returned 21,115 files, 893 images and 4,847 edges with cleanup; physical preparation accepted |
| Continuation design and supplied-state kernel | Independent design/source reviews; fresh Q384+72 accepted; real-source producer/P integration pending |
| Reconstruction/reconciliation design | Independently accepted; static row-cap obstruction established; complete obligation joins remain required |
| Lossless state representation | Independently accepted design; full real continuation infeasible under unchanged guards |
| Supplied-data codec/verifier | Implemented and independently reviewed; fresh Q384+100 accepted; P remains disabled |
| Fixed supplied-byte probe | Implemented and source-reviewed; 32 provisional passes; fresh Q refused at a later control deadline; P disabled |
| Startup-timing diagnostic | One fresh QD run; timing and owned cleanup independently reviewed; overall INCOMPLETE_REFUSED for17/16 closeout reservations; full Q held |
| Startup-cost and metadata ownership | SC1 implemented and source-reviewed;54 new methods unexecuted; complete-Q feasibility NOT_ESTABLISHED |
| Supplied CM1-CM6/S140 and PC1 contracts | Independently source-reviewed; current1125 identities/51 modules; fixed Q360/S140 and765 held rows; no current runtime qualification |
| BD1 native provider/driver design & supplied cross-verification | Design accepted (`E95`); `7/7` C11 self-tests (`E106`) and **`164/164`** C11↔Python checks (`E110`, MSVC & Clang bitwise-identical `7,964` B stdout) accepted on supplied data only; actual `H0` authority (`H0_NOT_ESTABLISHED`), `E1` admission (`REFUSED_UNADMITTED`), `P` (`false`), final-witness retention, and `0/40` obligations remain open |
| Cho2017 Deep 260/260 deterministic cohorts | Option A Windows-260 (`0.641296`, Rank 4/7) and Option B Linux-260 (`0.637646`, Rank 4/7) independently audited (`E104`–`E105`); frozen `runs/benchmark/` untouched pending owner decision D2 |
| Four-method `subject_02` engineering cohort & reconciliation | Complete `20/20` runs (`labram_lora`, `eegnet`, `labram_linear`, `labram_full` × 5 seeds, `0` leakage, `ce4b3356...`) audited and reconciled (`E107`–`E108`); `subject_03`–`subject_52` untouched |
| Upstream restore fix & full-repo audit | Audited `ACCEPTED_CODE_FIX` (`E109`, provenance `ced15bee...`); `ruff=0`, `mypy --strict=0`, `152/153` test files passing (sole pre-existing drift: `tests/test_contract_freeze.py` on `core/run_record.py`) |
| Excluded-dev `subject_01` GPU Pilots #1–#3 | All 3 pilots complete & audited (`E112`, `E116`, `E117`, `0` findings each; `0/156` collapses on zero-dropout `LoRA+`/`Full LLRD`, `~31.8 GPU-hour` v2 budget); Blueprint/Storage/Downstream readiness audits saved (`E113`–`E115`) |
| Scientific cells / final freeze | **0/1,020 / unsigned (`experiment_freeze_signed: false`)** |

## What happens next

1. **Owner review & sign-off of Decisions D1–D4** in the [Owner Pre-Freeze Decision Packet](../phase2/owner_pre_freeze_decision_packet_20261208.md) (all 3 excluded-dev `subject_01` pilots `E112`/`E116`/`E117` and all 3 readiness audits `E113`–`E115` are complete):
   - **D1:** Approve committing the audited upstream bounded-restore fix (`E109`) and resolving the pre-existing `core/run_record.py` contract-freeze drift;
   - **D2:** Choose canonical Cho2017 Deep candidate cohort adoption (`Option A` Windows-260 vs `Option B` Linux-260 vs keep frozen);
   - **D3:** Approve the 4-stage Phase 2 v2 upgrade (`E113`–`E115`: locked `fixed_preregistered_v2` single-fit recipes from Pilots #1–#3 + cached `labram_linear` in `~31.8 GPU-hours`, sparse storage + `D:` headroom reclamation, 51-target `df=50` evaluation & query-logit retention, plus checkpoint-overlap Decisions 6/7) before signing any scientific freeze;
   - **D4:** Decide whether to keep BD1/P3 in supplied-data posture (`H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `0/40` obligations qualified) or supply real host authority `H0`.
2. **Execute the owner-approved 4-stage production Phase 2 v2 PRs** (`E113`–`E115`) and qualify end-to-end on excluded `subject_01` before signing `experiment_freeze_signed: true`.
3. **No scientific evaluation runs before explicit freeze sign-off.** All 14 non-claims remain active (`0/1,020` scientific cells, `experiment_freeze_signed: false`, `actual_restart_observed: false`). A negative scientific result could complete a correctly executed study; engineering pilots on excluded `subject_01` do not guarantee target-cohort superiority.

## How to read the evidence

Implemented source, executed engineering qualification and accepted scientific
results are separate claims. Older passing receipts apply to their exact
sources, runtime and scope. Historical decisions and attempts retain their
original meaning; the active workflow is defined by the current project policy.

The documentation before the startup-cost design step is preserved in the
[history manifest](../history/startup_cost_design_20261102/manifest.json).
The [P3 archive](../../evidence/cho51-p3-source-checkpoint-20261028/README.md)
preserves the earlier source checkpoint. Q10/P10 acceptance is documented in the
[P2 milestone](../phase2/cho51_p3_dependency_preparation_20261029.md); the
[L review](../../runs/coordination/cho51_p3_loader_design_20261029_v1/design-review-revision1.json)
accepts design only. No scientific case ran. The literature review is unchanged.
