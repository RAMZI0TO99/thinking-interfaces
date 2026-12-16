# Phase II: current starting point

Updated 8 December 2026, Asia/Riyadh.

Phase II asks how adaptation methods compare under a fixed, small target support
budget, with authentic inputs, controlled selection, immutable query state and
subject-level statistical analysis. The current first tranche is Cho2017:
targets02–52, four methods and five seeds, for1,020 planned cells.

Start with the [owner pre-freeze decision packet (D1–D4)](docs/phase2/owner_pre_freeze_decision_packet_20261208.md),
[handoff](HANDOFF.md),
[recommended next steps](SUGGESTIONS.md),
[production upgrade blueprint](docs/phase2/phase2_production_upgrade_blueprint_20261208.md),
[storage & capacity audit](docs/phase2/phase2_storage_capacity_audit_20261208.md),
[downstream analysis & decision register audit](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md),
[project plan](docs/where%20are%20we/PROJECT_PLAN.md), and
[local execution policy](docs/PROJECT_EXECUTION_POLICY.md).
Implementation and reviews are organized entirely within this project.

## Where implementation stands (6–8 December 2026 audited milestones)

- **20/20 `subject_02` four-method engineering cohort & reconciliation (`E107`–`E108`):** All four first-tranche Cho methods (`labram_lora`, `eegnet`, `labram_linear`, `labram_full` × 5 seeds, `2,040` LOSO folds / `105,060` steps, `0` leakage, sealed on untouched `ce4b3356...`) completed and reconciled (`ACCEPTED_COHORT_RECONCILIATION`), exposing why the unratified smoke template must not be frozen ([pre-freeze diagnostic brief](docs/phase2/cho51_subject02_four_method_engineering_diagnostics_20261207.md)).
- **Audited upstream bounded-restore fix & full-repo health (`E109`, `E111`, `ced15bee...`):** 4-file restore fix independently accepted (`ACCEPTED_CODE_FIX`, `0` findings); `ruff=0` (`359` files), `mypy --strict=0` (`131` pkg files), **`152/153` pytest files pass** (sole failure `tests/test_contract_freeze.py` from pre-existing `core/run_record.py` vs `2026-08-31` `configs/contract_freeze.toml`).
- **Excluded-dev `subject_01` GPU Pilots #1–#3 (`E112`, `E116`, `E117` — all 3 complete & audited with `0` findings):** Pilot #1 (`ACCEPTED_ENGINEERING_SENSITIVITY_PILOT`, `20/20` runs) proved `EEGNet` BN+`AdamW` (`0.491 -> 0.716`), 12-blk `LoRA+` separation (`0.450 -> 0.619`), and `Full LLRD` collapse elimination (`0%`, up to `0.731`). Pilot #2 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `273` rows) proved bit-exact cached `labram_linear` (`0.0` same-batch diff, `34.6×` speedup), `EEGNet` 4-shot scaling to `0.750`, and that `drop=0.1/0.1/0.1` (`48` gates) stalls short-horizon LaBraM at `loss=0.696–0.701`. Pilot #3 (`ACCEPTED_ENGINEERING_ABLATION_PILOT`, `195` rows, `drop=0.0, ls=0.1`) achieved **`0/156` collapses** across `LoRA+` & `Full LLRD`, proving `LoRA+ e5` (`0sh=0.681`, `reg_l2sp 1–20sh=0.663–0.681`, `ECE 0.064–0.088`, `+16.0 pp` over linear) and `Full LLRD e3` (`188.2s`, `0sh=0.669`, `1sh=0.694`, `5sh=0.673`, `20sh=0.696`, `ECE 0.033–0.109`, dominating `e5`), locking a **`~31.8 GPU-hour`** full-study budget.
- **Production Blueprint, Storage Audit, & Downstream Analysis Readiness Audit (`E113`–`E115`):** Mapped the 4-stage production PR plan, `20 GiB` disk floor options (`0.47 GiB` sparse non-full + `5.10 GiB` zero-risk reclamation), and 5 downstream blockers.
- **Completed 4-Stage Production Phase 2 v2 Upgrade & Excluded-Dev `subject_01` E2E Qualification (`E118`–`E120`, provenance `2d3c2857...`, `0` findings):** Implemented and independently reviewed Stages 1–2 ([code-review-v3.json](runs/coordination/cho51_phase2_v2_stage12_review_20261208_v1/code-review-v3.json)) & Stages 3A–3B ([code-review-v3.json](runs/coordination/cho51_phase2_v2_stage3_review_20261208_v1/code-review-v3.json)) — resolving `configs/contract_freeze.toml` (`verify_contract_freeze=True`), opt-in `fixed_preregistered_v2` AdamW/LLRD/LoRA+/L2-SP/BN-train/cached-linear training, `sparse_frozen_init_v2` single-copy storage, additive `ece_10bin`/`cohen_kappa`/collapse cell persistence, `allow_frozen`, and canonical 51-target (`df=50`) `prepare_cho51_route` + [evaluation/phase2_cho51_analysis.py](evaluation/phase2_cho51_analysis.py). Verified repo-wide (`ruff=0`, `mypy --strict=0` across `200` files, `155/156` pytest files passing with lone `test_phase2_cho_sweep.py` live `D:` disk-headroom hit) and live-qualified end-to-end on RTX 4080 strictly on excluded `subject_01` ([qual_summary.json](runs/coordination/cho51_production_v2_e2e_qual_20261208_v2/qual_summary.json), [results-audit-v1.json](runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/results-audit-v1.json), **`ACCEPTED_ENGINEERING_QUALIFICATION`**, `23.908 MiB` isolated footprint, `4/4` exact restore parity, `0/4` collapses: `eegnet 0.719`, `labram_linear 0.519` / sparse `1.71 KiB`, `labram_lora 0.731` / `+21.25 pp` vs linear / sparse `304.6 KiB`, `labram_full 0.625`). Only explicit owner sign-off (D1–D4, Decision 6/7 overlap, storage option, `experiment_freeze_signed = true`) remains before touching `subject_02`–`subject_52` scientifically.
- **Supplied-data BD1 C11 / P3 verification complete (`E106`, `E110`):** `held_tests_v8` (`7/7` C11 `/WX` & `-Werror` self-tests, `71/71` isolated Python checks incl. 48/48 `custody_verifier_v5`) + `bd1_e1_cross_verify_v2` (`164/164` differential checks bitwise identical on MSVC & Clang). Native `H0` remains `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004 FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, `0/40` BD1 design obligations qualified.

### Preserved pre-December engineering baseline

The restoration factory and parent/numerical-worker composition have bounded
engineering evidence. The read-only canonical metadata boundary is qualified.
P3 design, metadata/profile mapping and supplied telemetry sources are implemented
and independently statically reviewed;117 candidate tests and34 controls remain
unexecuted.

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

## Decisions and scientific limits

- [Gate A acceptance](docs/phase2/gate_a_acceptance_20261012.md) is retrospective
  and limited to its exact amended criterion.
- [Adopted design choices](docs/phase2/cho_design_decisions_20261012.md) and
  [51-target amendment](docs/phase2/cho_51_target_amendment_adoption_20261013.md)
  govern the first tranche.
- Checkpoint/cohort provenance and overlap claims require their own evidence.
- **Active pre-freeze owner decisions (D1–D4 & 7-item Decision Register checklist):** See [owner_pre_freeze_decision_packet_20261208.md](docs/phase2/owner_pre_freeze_decision_packet_20261208.md) and [phase2_downstream_analysis_readiness_audit_20261208.md](docs/phase2/phase2_downstream_analysis_readiness_audit_20261208.md).
- [The scientific freeze](docs/phase2/scientific_freeze_draft.md) remains unsigned (`experiment_freeze_signed: false`).
- Accepted final scientific cells remain 0/1020. Engineering work does not admit
  a scientific experiment or reset original spent attempts.

The [literature review](docs/where%20are%20we/LITERATURE_REVIEW.md) explains the
research lineage; the [progress report](docs/where%20are%20we/PROGRESS_REPORT.md)
separates completed work from pending claims.
The [Phase II index](docs/phase2/README.md) links the technical reports.

Dated reviews and [archived status pages](docs/history/project_focus_20261028/README.md)
retain their historical meaning. They do not impose superseded scheduling rules
on current work.
