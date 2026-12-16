# Phase II Downstream Analysis, Decision Register & 51-Target Readiness Audit

**Date:** 8 December 2026 (Asia/Riyadh)  
**Implementation Status (Updated 8 December 2026, `E118`–`E120`):** All five technical code blockers identified below — canonical 51-target (`df=50`) `prepare_cho51_route` & [evaluation/phase2_cho51_analysis.py](../../evaluation/phase2_cho51_analysis.py), multi-shot `allowed_shots` wiring, additive `ece_10bin`/`cohen_kappa`/`pred_class_counts`/`single_class_collapsed` cell persistence, `fixed_preregistered_v2` + `sparse_frozen_init_v2` downstream verification & restore, and opt-in `allow_frozen=True` in `scripts/audit_phase2_protocol.py` — have now been **implemented, independently reviewed (`0` findings in [Stage 3 v3](../../runs/coordination/cho51_phase2_v2_stage3_review_20261208_v1/code-review-v3.json)), and live-qualified end-to-end on RTX 4080 strictly on excluded `subject_01` ([results-audit-v1.json](../../runs/coordination/cho51_production_v2_e2e_qual_review_20261208_v1/results-audit-v1.json), `ACCEPTED_ENGINEERING_QUALIFICATION`, `0` findings, provenance `2d3c2857...`)**. Only the owner governance decisions in the 7-item Decision Register checklist (incl. Decision 6/7 checkpoint-overlap review, storage choice, and signing `experiment_freeze_signed = true`) remain open. The original read-only pre-implementation audit below is preserved unchanged.  
**Original Mode:** Read-only static audit on checkout `4cb036c9a740fb0d6401d19d3fd378243bf73fde` / `source_sha256=ced15bee257116d82467967a43d9ebce10e3fd5a07f3ab57046edb0d2debbd7a` (zero files modified, zero caches written at audit time).  
**Related Docs:** [owner_pre_freeze_decision_packet_20261208.md](owner_pre_freeze_decision_packet_20261208.md), [phase2_production_upgrade_blueprint_20261208.md](phase2_production_upgrade_blueprint_20261208.md), [phase2_storage_capacity_audit_20261208.md](phase2_storage_capacity_audit_20261208.md), [decision_register.md](decision_register.md).  
**Explicit Non-Claims:** `engineering_only: true`, `scientific_evaluation: false`, `experiment_freeze_signed: false`, **0/1,020** accepted final scientific cells, `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004` `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, **0/40** native BD1 design obligations qualified.

---

## Executive Verdict (5 Pre-Freeze Blockers Identified)

1. **Zero canonical 51-target (`1,020`-cell) production code exists in `evaluation/`:** Every canonical Cho route, identity, target-attestation, paired-input, and inference module hardcodes `52` targets / `1,040` cells (including `subject_01`). The 51-target code exists only as unwired prototypes under `docs/phase2/cho51_*` and `docs/phase2/cho_51_target_analysis_candidate/`.
2. **Multi-shot (`[1, 5, 10, 20]` / `4,080` cells) is blocked downstream:** Only `phase2_protocol.py`, `phase2_subject_aggregation.py`, and `phase2_cell_aggregation_bridge.py` are shot-agnostic; all `phase2_cho_*` modules hardcode `shots_per_class == 5`.
3. **Phase II cells discard query logits (`ECE` & `cohen_kappa` unrecoverable post-hoc):** [evaluation/phase2_pilot.py](../../evaluation/phase2_pilot.py) (L867–890) drops `outcome.logits` after `argmax`; neither `ECE` nor `cohen_kappa` is recorded in `cells/*.json`. There is no `core/statistics.py`, no production analysis CLI/report writer, no Holm correction, no secondary descriptive contrast code, no collapse-rate collector, and no nonparametric effect sizes/bootstrap CIs.
4. **Downstream verifiers hard-reject `fixed_preregistered_v2` & `sparse_frozen_init_v2`:** [evaluation/phase2_cho_source_restore.py](../../evaluation/phase2_cho_source_restore.py) (L513, 546, 560, 569) + [evaluation/phase2_selected_source_store.py](../../evaluation/phase2_selected_source_store.py) (L498–499) + [evaluation/phase2_cho_publication_gate.py](../../evaluation/phase2_cho_publication_gate.py) (L171) refuse `sparse_frozen_init_v2` (despite `phase2_cho_selected_manifest_bridge.py` and `SelectedSourceStore.restore()` already supporting it); `phase2_cho_selection_file_bridge.py` (L120, 133, 170, 188) and `phase2_runner.py` (L81–135) refuse `>256` steps, `AdamW`, EEGNet CUDA, and 1-candidate templates.
5. **Pre-freeze landmine (`experiment_frozen = true` crashes 15 modules):** [scripts/audit_phase2_protocol.py](../../scripts/audit_phase2_protocol.py) (L112, 114) hardcodes `inner_validation == "source_subject_loso"` AND `experiment_frozen is not False` across 15 callers in `evaluation/` and `adaptation/`; envelope bridges also require `engineering_only is True` / `scientific_evaluation is False`.

---

## 1. 52-Target (`1,040`) vs Adopted 51-Target (`1,020`) Readiness Gap

Under [cho_51_target_amendment_adoption_20261013.md](cho_51_target_amendment_adoption_20261013.md) (L9–21), the **available source cohort stays 52 subjects** (`subject_01`–`subject_52`), while **evaluation targets become 51** (`subject_02`–`subject_52` → `1,020` cells, `204` five-seed means, `51` pairs, variance denominator `50`, Student-$t$ `df = 50`).

| File | Exact Lines | Hardcoded 52 / `1,040` Behavior | Status vs Adopted 51-Target Scope |
| :--- | :--- | :--- | :--- |
| [evaluation/phase2_cho_case_inputs.py](../../evaluation/phase2_cho_case_inputs.py) | L28, L62, L112, L184–191 | `CHO_SUBJECTS = range(1, 53)` used for **both** source catalogs and target plans; asserts `len(plans) == 1040` | **Must split** `AVAILABLE_SUBJECTS` (52) vs `TARGET_SUBJECTS` (`02..52`, 51 → `1,020`) |
| [evaluation/phase2_cho_analysis_identity.py](../../evaluation/phase2_cho_analysis_identity.py) | L21, L86, L114–123, L135, L137, L149, L167–168 | Builds `expected_plans` across 52 `CHO_SUBJECTS`; asserts `len(route.plans) == 1040` & `len(pins) == 1040` | **Rejects 51-target (`1,020`) pins**; must keep 52 catalogs/assets but check 51 target plans |
| [evaluation/phase2_cho_paired_inputs.py](../../evaluation/phase2_cho_paired_inputs.py) | L16, L40, L46–53, L61, L81–90 | Asserts `CHO_SUBJECTS == 01..52` (L40), `1040` cells (L52), `208` means / `1040` digests (L61), `52` pairs (L89) | **Rejects `1,020` rows / `204` means / `51` pairs** |
| [evaluation/phase2_inference.py](../../evaluation/phase2_inference.py) | L20–21, L85–90, L110–111, L134, L149–172 | Requires `52` subjects; computes mean `/ 52`, var `/ 51`, `zero_count == 52`, SE `var / 52`, `t` `df = 51` | **Wrong counts & `df` (`51` vs `50`)**; 51-target prototype exists only in non-canonical `docs/phase2/cho_51_target_analysis_candidate/paired_inference.py` |
| [evaluation/phase2_cho_target_input_bridge.py](../../evaluation/phase2_cho_target_input_bridge.py) | L224, L231 | Asserts `len(route.plans) == 1040`, `len(pins) == 1040`, `1040` unique `case_id`s (`len(catalogs) == 52` is valid) | **Rejects `1,020`-pin 51-target rosters** |
| [evaluation/phase2_cho_analysis_preparation.py](../../evaluation/phase2_cho_analysis_preparation.py) | L199, L225, L233, L236, L306 | Chains `prepare_cho_first_tranche` → identity → target inputs → selection files → `build_cho_paired_inputs` | **Indirectly hard-locked to 52 / `1,040`** |
| `evaluation/phase2_cho_execution.py` & `phase2_cho_source_restore.py` | `execution.py:47,140,189,196-197`; `restore.py:42,324` | `SUBJECTS = 01..52`, `1 <= case_limit <= 1040`; `restore.py:324` allows `subject_01` as outer target | Still permits excluded `subject_01` as target |
| `evaluation/phase2_cell_aggregation_bridge.py` & `phase2_subject_aggregation.py` | `bridge.py:200-225`; `subject_agg.py:78-119` | Roster-count agnostic; accepts any explicit nonempty `expected_roster` & matching `pins` | **Already 51-target compatible** |
| `evaluation/phase2_cho_persisted_target.py` & `phase2_cho_60hz_inventory.py` | `persisted:141-147,172`; `inventory:19,87-93,114` | Enforces 52 source catalogs, 52 B manifests, 52 60 Hz assets | **Valid as-is** (source cohort stays 52) |
| [docs/phase2/decision_register.md](decision_register.md) & [configs/phase2/protocol.toml](../../configs/phase2/protocol.toml) | `register.md:3-19` vs Sep entries; `protocol.toml:24` | Top banner adopts 51 targets / `1,020` cells / `df=50`; `protocol.toml:24` has only `expected_subjects = 52` | **Configs unsynced** with Oct 13 adoption |

---

## 2. Multi-Shot (`[1, 5, 10, 20]` → `4,080` Cells) vs 5-Shot-Only Support

- **Already multi-shot capable:** `configs/phase2/protocol.toml:6-8` (`[1, 5, 10, 20]`); `evaluation/phase2_protocol.py:144-174`; `evaluation/phase2_subject_aggregation.py:18-35,107-118`; `evaluation/phase2_cell_aggregation_bridge.py:35-69,200-322`.
- **Hardcoded to `shots_per_class == 5`:** `evaluation/phase2_cho_case_inputs.py:27,185`; `phase2_cho_analysis_identity.py:24,58,115,123,168`; `phase2_cho_paired_inputs.py:19,43,47,52,57,61,84-85`; `phase2_cho_analysis_preparation.py:199,225,233,306`; `phase2_cho_source_restore.py:325` (`plan.shots_per_class != 5`); `phase2_cho_execution.py:134-141,617`; `configs/phase2/analysis.toml:4`.

---

## 3. Statistical Tests, Calibration (`ECE`), & Pre-Registered Endpoints

*Location note:* `core/statistics.py` does not exist. Phase I stats live in `evaluation/statistics.py` (L25–141; not consumed by Phase II); Phase II stats live in `evaluation/phase2_inference.py` (52-subject) and `docs/phase2/cho_51_target_analysis_candidate/paired_inference.py` (unwired 51-subject prototype).

| Endpoint / Method | Status | Exact Code / Spec Reference & Gap |
| :--- | :--- | :--- |
| Subject-level 5-seed exact-rational mean BA | **Implemented** (52-target only) | `evaluation/phase2_subject_aggregation.py:78-119`, `phase2_cho_paired_inputs.py:37-91` |
| Primary contrast (`LoRA - linear`): one-sided Wilcoxon–Pratt + 95%/90% paired-mean $t$-CIs | **Implemented numerically** (52-target `df=51`; **unwired**) | `evaluation/phase2_inference.py:71-173`; 51-target `df=50` exists only in non-canonical prototype; **no production CLI or real-cell report writer** |
| Superiority decision rule (`p < 0.05` unrounded AND exact `mean > 0`) | **Spec-only** (synthetic prototype only) | Absent from `evaluation/phase2_inference.py` |
| Descriptive summaries & CIs for `labram_full`, `eegnet`, `LoRA - full`, `LoRA - EEGNet` | **Spec-only / Missing in code** | `phase2_cho_paired_inputs.py:81-88` outputs **only** `LoRA - linear` |
| Multiple-comparison correction (Holm–Bonferroni) | **Spec-only / Missing in code** | Declared in `configs/phase2/analysis.toml:13`; zero implementation in codebase |
| Standardized / nonparametric effect sizes & bootstrap CIs | **Missing** | Absent across `evaluation/` and `docs/phase2/` |
| **Calibration (`ECE`), query probabilities, `cohen_kappa`** | **CRITICAL PHASE II SCHEMA GAP** | `evaluation/phase2_pilot.py:867-890` discards `outcome.logits` after `argmax`, storing only `confusion_matrix` & `balanced_accuracy` — **ECE cannot be recovered post-hoc unless v2 cell schema saves it!** |
| **Collapse rate** (single-class prediction collapse) | **Missing in code** (recoverable from `confusion_matrix`) | `phase2_runner.py:231` checks true-class row sums > 0, not predicted-class column sums |

---

## 4. Compatibility with `fixed_preregistered_v2` & `sparse_frozen_init_v2`

| Downstream Module | `fixed_preregistered_v2` | `sparse_frozen_init_v2` | Exact Rejecting Lines / Constraints |
| :--- | :---: | :---: | :--- |
| `phase2_cell_aggregation_bridge.py` | **OK** (if `engineering_only` handled) | **OK** | L157, L192 require `engineering_only is True` on claims/failures |
| `phase2_cho_paired_inputs.py` | **OK** (except 51/multi-shot) | **OK** | Blocked solely by 52-target / 5-shot assertions (L40–44, L52, L61, L89) |
| `phase2_cho_analysis_identity.py` | **Blocked by `validate_protocol`** | **OK** | L50 calls `audit_phase2_protocol.py:112,114` (`inner_validation != "source_subject_loso"`, `experiment_frozen != False`) |
| `phase2_cho_analysis_preparation.py` + `phase2_runner.py` | **REJECTS** | **REJECTS** (via child verifier) | `phase2_runner.py:81,94,103,125,134` hardcodes `CHO_METHOD_FIELDS`, `len(candidates) == 2`, `steps_per_subject` |
| `phase2_cho_selection_file_bridge.py` | **REJECTS** | **OK** | **L120 latent bug:** `<= 256`; L112 `outer_target`; L133–134 forbids EEGNet CUDA; **L170** `stateless_sgd_only`; L188 2-candidate template |
| `phase2_cho_selected_manifest_bridge.py` | **OK** (except `scientific_evaluation`) | **ALREADY OK** | L114–126 & L311–320 support `sparse_frozen_init_v2` & `factored_json_v1`; L329–330 hardcodes `engineering_only` |
| `phase2_cho_source_restore.py` + `phase2_selected_source_store.py` | **REJECTS** | **HARD-REJECTS** | `restore.py:513,546,560,569` + `store.py:498-499` + `publication_gate.py:171` hard-require `full_v1` (despite `SelectedSourceStore.restore()` supporting sparse); `restore.py:325,331` reject `shots != 5` & 1-candidate; `store.py:877-878` require `engineering_only` |

---

## 5. Pre-Freeze Decision Register Checklist ([docs/phase2/decision_register.md](decision_register.md))

**Already adopted (5 of 7 decisions — L3–19; need config/code sync):** D01/Gate A retrospective acceptance; D02 nested fixed-earliest support; 51-target Cho scope (`subject_02`–`subject_52`, 4 methods, 60 Hz Profile B, 5 seeds, `1,020` cells, EA deferred); primary Wilcoxon–Pratt + positive-mean rule (`51` units, `df=50`); empty secondary superiority family & exploratory 90% CI margin display.

**Open / unsigned items before setting `experiment_frozen = true`:**
1. **Checkpoint-cohort & recording-overlap review (Decision 6/7 — PENDING; `decision_register.md:15-16`):** Pretraining overlap with Cho2017/BCI/MMIDB remains unverified (MMIDB known in pretraining); owner must supply checkpoint provenance OR ratify permitted claim/disclosure boundary.
2. **D03 Training recipe, optimizer/regularization, inner-validation, shot-scope, & `ECE`/collapse cell schema:** Replace failing smoke SGD/51-fold template with post-Pilot #2/#3 v2 recipe; decide 5-shot (`1,020` cells) vs all 4 nested shots (`4,080` cells) and whether to persist `ECE`/`cohen_kappa`/collapse in v2 cells before running.
3. **Sync adopted rules into `configs/phase2/{protocol,methods,analysis}.toml` & remove `experiment_frozen == False` / `engineering_only == True` crashes across 15 callers (`audit_phase2_protocol.py:112,114`, envelope bridges).**
4. **Physical storage & checkpoint-retention envelope:** Wire `sparse_frozen_init_v2` (unblocking 3 sites) + single-copy epoch-summary evidence + disk reclamation/offload above `20 GiB` floor.
5. **Canonical 51-target production pipeline & real-cell inference CLI qualification:** Promote 51-target (`df=50`) route, v2 execution/selection/sparse verifiers, and report writer into `evaluation/`.
6. **Clean-tree commit/push authorization & current-source controls refresh:** Commit D1+v2 code + `configs/contract_freeze.toml` sync; refresh 45 source-bound (+ 36 no-future) controls on the final commit (`>=10 GiB` RAM, `>=20 GiB` disk).
7. **Final named experiment freeze ratification & separate scientific compute admission (Decision 7/7):** Sign `experiment_frozen = true`, grant fresh scientific admission, and record explicit deferrals for D04 (TUAB/TUEV), D05 (E1 tokenizer), MMIDB 079/100 eligibility, and EA/TCPL/remaining LaBraM methods.
