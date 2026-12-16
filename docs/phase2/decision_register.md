# Phase II execution decisions

## Owner adoption and signed Phase II Cho51 v2 scientific freeze, 8 December 2026

Following completion and independent audit (`0` findings) of the 4-stage Production
Phase II v2 upgrade (`E118`–`E119`) and real-data RTX 4080 `subject_01` end-to-end
qualification (`E120`, `ACCEPTED_ENGINEERING_QUALIFICATION`), the project owner
directly signed off four binding decisions (`19:33+03:00`, recorded verbatim in
[cho51_v2_scientific_freeze_20261208.md](cho51_v2_scientific_freeze_20261208.md)
and [cho51_v2_scientific_freeze_20261208.json](cho51_v2_scientific_freeze_20261208.json)):

1. **Signed Scientific Freeze & 4-Shot Scope (`D3`, `experiment_freeze_signed = true`):**
   Ratified dedicated frozen scientific configurations
   [protocol_cho51_v2_frozen.toml](../../configs/phase2/protocol_cho51_v2_frozen.toml)
   (`file_sha256=528c5230...`, `experiment_frozen = true`, `inner_validation = "fixed_preregistered_v2"`),
   [methods_cho51_v2_frozen.toml](../../configs/phase2/methods_cho51_v2_frozen.toml)
   (`file_sha256=d62c3515...`, 4/4 bit-exact match with qualified `E120` recipes), and
   [analysis_cho51_v2_frozen.toml](../../configs/phase2/analysis_cho51_v2_frozen.toml)
   (`file_sha256=1d50cdc1...`), while leaving historical unfrozen
   [configs/phase2/protocol.toml](../../configs/phase2/protocol.toml) (`d8b56cdb...`)
   untouched for legacy test continuity. Scope covers all 51 adopted targets
   (`subject_02`–`subject_52`, `df = 50`; `subject_01` permanently excluded as outer target)
   × 4 methods × 5 seeds × 4 nested shots `[1, 5, 10, 20]` = **`4,080` cells**
   via single `fixed_preregistered_v2` source fits reused across all 4 shots (`1,020` fits).
   Primary confirmatory superiority contrast remains 5-shot `labram_lora - labram_linear`
   (one-sided Pratt Wilcoxon, `alpha = 0.05`, positive exact mean required); empty secondary
   superiority family; 1/10/20-shot curves and all other method pairs are descriptive.
   `scientific_mode` remains `"exploratory"`, `gate_a_signed` remains `false`, and
   `0 / 4,080` scientific cells are completed at freeze signing.
2. **Decisions 6–7 Checkpoint Pretraining-Overlap Disclosure:** Pretraining overlap between
   `labram-base` and Cho2017 / BCI IV 2a is **unverified**, and PhysioNet MMIDB is **known
   to be included in LaBraM pretraining**. This is formally disclosed on the freeze record
   and all downstream outputs; zero pretraining independence is claimed.
3. **Local Audited Commit (`D1`) & Cho2017 Deep Adoption (`D2`):** Authorized a **local-only
   git commit** (no push) of the explicit audited Phase II bounded-restore + v2 + freeze
   file list, excluding all pre-existing unrelated working-tree edits/deletions. Closed
   Phase 1 Cho2017 Deep by adopting **Option A (Windows-260, `0.641296`, Rank 4/7)** for
   the canonical 1,820-record table plus **Option B (Linux-260, `0.637646`, Rank 4/7)** as
   a cross-OS numerical-sensitivity appendix, pinning one Windows `.venv` RTX 4080 runtime
   for Phase II science.
4. **Disk Headroom & BD1/`H0` Hold (`A1`, `D4`):** Owner freed external space on `D:`
   (`24.215 GiB` free at sign-off); `R1`–`R7` inside `pro3` are **not** deleted, and all
   unchanged repo machine guards (`configs/base.toml`: `20.0 GiB` free disk, `8,192 MiB`
   total GPU VRAM; `phase2_pilot.py`: `4.0 GiB` free host RAM; `configs/runtime_limits.toml`:
   `80 °C` pause / `76 °C` resume; `source_checkpoint.py`: `1 GiB` free VRAM headroom) remain
   intact alongside stricter scientific launcher pre-fit gates (`>= 6,144 MiB` free VRAM,
   `<= 80 °C`) via method-ordered resumable tranches (`labram_linear` → `eegnet` →
   `labram_lora` → `labram_full`). Native BD1/`H0` & P3 remain held at the verified
   supplied-data milestone (`164/164` differential cross-verification); all BD1 non-claims
   (`H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004`
   `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`,
   `0/40` native BD1 obligations) remain verbatim in force.

Older sections below retain their dated authority and historical record.

## Current successor scope decision, 13 October 2026

The owner directly answered **Adopt 51 targets (Recommended)** to the exact
[pinned amendment](cho_51_target_amendment_adoption_20261013.md). Future evaluation
now has51 targets, subjects02–52, requiring1,020 complete cells; the available
source cohort remains52. Independent units51/sample-variance denominator50/
Student t df50 replace the prior52-target analysis counts. Methods, seeds,
shots, retained IDs, exploratory margin and empty secondary family are unchanged.
This is a disclosed retrospective change after known engineering history;
historical proposal and52-target implementation remain preserved.

Gate A retains its separately accepted exact retrospective criterion. Five of
seven decisions remain adopted; checkpoint-cohort/overlap review and final
experiment freeze remain pending. A27-check metadata route candidate passed;
actual worker/real-input/collector and numerical/resource qualification remain.
No scientific execution budget, original-case extra attempt or new30-hour
window follows. Older sections below retain their dated authority and limits.

Recorded 5 September 2026 following the user's instruction:
"ok start exeucting the new plan."

The instruction starts execution of the supplied version 2 plan. Its proposed
defaults are the working choices below. This is authorization to proceed, not
scientific Gate A acceptance, approval of expenditure, or permission to publish.
This table records the 5 September treatment. The [28 September pure-inference
follow-up](#pure-cho-inference-preparation-28-september-2026) records the
present source and its unchanged scientific decision boundary.

### Active engineering delegation, 1 October 2026, 16:36 UTC

The user instructed: "work on this project for the next 30h", update docs and
handoff at every big step, audit every major step, and coordinate workflow
with other agents. The session runs through **2 October 22:36 UTC**.
This authorizes engineering fixes, reviews, source-bound validation and
bounded engineering cases within the recorded resource limits. It does
not sign Gate A, ratify the scientific freeze, authorize publication,
or change the admitted statistical method by implication.

The session baseline audit independently recomputed `6566e348`. Its raw
audit passed and full quality stopped at the unchanged 4 GiB RAM floor;
historical `6523283e` quality/controls cannot certify the newer tree.
Current files set the Cho selection ceiling to 5,253, record the 5.5 GiB
analysis cap and contain an affirmative engineering admission. Those
configuration changes supersede older status statements about 256 steps
and absent admission; no completed real Cho case is established.

Pro2 confirmed ownership of the heavy CPU gate window, estimated through
18:45 UTC but requiring explicit release. Pro3 works on low-memory edits
and independent audits meanwhile. A stale pro3 watcher pinned to `6566e348`
was identity-checked and retired; historical attempt files are preserved.
Resource coordination and the fixed session deadline are persisted in
`runs/coordination/30h_session_20261001.json`.

The first whole-case engineering probe will use an explicitly supplied
**6 GiB process-memory cap**, at least **10 GiB available startup RAM**,
the existing 20 GiB disk/4 GiB active host-RAM floors, and the persisted
10-minute attempt/120-minute session limits. This is a conservative new
measurement bound, not a measured or ratified production training cap.
The independent 5.5 GiB analysis cap is unchanged. A stopped child cannot
publish a final recorder cell; source/configuration drift and stale resume
identities must refuse the affected case. Fresh session admission within
the 30-hour delegation must retain its provenance and scientific limits.

| Decision | Treatment recorded 5 September | Remaining evidence at that date |
| --- | --- | --- |
| D01 | Proceed exploratorily under the requested v2 execution; Gate A stays unsigned. Every new result must retain that status. | Formal acceptance requires an independent documented scientific rationale and actual owner decision. |
| D02 | Adopt v2 nested fixed-earliest support at 1/5/10/20 per class, excluding the maximum pool from every query set. Training seeds do not resample support. | Audit eligibility and small query counts before fitting. Cho loader order is not proven acquisition chronology. |
| D03 | Adopt six LaBraM systems plus separate TCPL, with EEGNet and EA-tangent anchors. Primary comparison: LoRA minus linear probe, Cho2017, five shots, seeds 11/23/37/53/71. | Optimizer/search budgets, complete selection and multiplicity families remain unfrozen until verified and costed. BCI is four-class; Cho left/right hand; MMIDB left/right fist. |
| D04 | Checkpoint correspondence and bounded reference-forward parity verified on the explicitly weaker route while TUAB/TUEV access is unavailable. | Seven float32 cases match exactly at all 119 stages. Strict float32 joint-permutation invariance fails; supplemental float64 diagnosis passes. See `forward_parity_review.md`. No external downstream reproduction is claimed. |
| D05 | Inventory E1 tokenizer and masked-prediction components; keep a feasibility outcome separate from a completed probe. | A compatible tokenizer is not yet verified. Missing assets do not authorize substituting a new loss or declaring E1 complete. |
| D06 | One coding agent, one admitted GPU worker; bounded data audits and tests first. | Disk is below the 20 GiB floor. No independent reviewer, cloud budget or backup machine has been supplied. |

Admission evidence is under `runs/phase2/admission/`. The read-only elevated
process query found no experiment worker; it returned only its own PowerShell
process. Files named `requirements*.lock` under the historical candidate checkout
are dependency locks, not active worker locks. No lock or data was deleted.

## Scope of the first implementation

The protocol audit uses the existing Profile A artifacts and their frozen
amplitude thresholds to verify trial identities, eligibility and partitions.
It does not establish Profile B readiness, external encoder parity, useful
decoding, or a frozen Phase II benchmark. Subject exclusions and common-query
counts must remain visible; do not relax the 20-shot pool after inspecting scores.

The old source-bound control receipt becomes stale after source/config/test
changes. Preserve it as historical evidence. Refresh before any checked source
commit when resource admission permits; no checked commit is claimed meanwhile.

## TCPL reference follow-up, 6 September 2026

D03 keeps TCPL as a separate architecture, with faithful reproduction unverified.
The [reference review](tcpl_reference_review.md) records missing constructor
details, a Cho class mismatch and conflicting BCI split descriptions. The current
two-class Cho benchmark stays unchanged. Bounded component engineering can
continue under explicit local contracts; it does not resolve these scientific
or reference-implementation questions.

## Delegated resolution, 19 September 2026

Following the user's instruction "i want you to analyze the best decisions and
make them for me" and the standing "do not push anything to github or gitlab
until i tell you to": the [decision analysis](decision_analysis.md) records
the adopted choices and their evidence. Summary: D01 remains exploratory (an
agent cannot pre-register an acceptance rule after observing the result);
D02 keeps fixed-earliest support (adopted pre-score, fully audited); D03
confirms the structural roster draft freeze while optimizer/search budgets
stay pending the measured pilot; D04/D05 remain unchanged and blocked; D06
keeps one bounded agent, with compute admission for the measured pilot
refused by the machine guard itself today (17.59 GiB free against the
unchanged 20 GiB floor; GPU passes). The delegation is recorded as a
deviation; it is not Gate A approval, scientific freeze, or compute
admission, and no push or commit occurs.

### Pilot admission, 19 September 2026

The user's "ok do it and then keep moving" admits the measured pilot under
the documented below-floor deviation (see the deviation log of the same
date). The executor's machine guard is unchanged and its failing storage
snapshot is recorded in every admission artifact; the authorization is an
operating-mode deviation at the orchestration layer, not a weakened check.


### Freeze draft, 19 September 2026

With the measured pilot complete (milestones 38-43), D03's deferred budgets
are now drafted: the [scientific freeze draft](scientific_freeze_draft.md)
fixes candidate counts, budgets, stopping rules, seeds, failure policy, the
resource envelope and the 1,300-cell primary-tranche manifest from the
measured numbers. It is the working contract under the user's standing
delegation; owner ratification (one sentence) admits E2 execution. The
episode-eligibility policy question (MMIDB 079/100) and the Gate A rationale
remain the register's other open items.


### Freeze reconciliation and delegated corrections, 19 September 2026 (milestone 46)

The owner authorized reconciling the draft for review: "yes do what you
have to and what you see fit." The [reconciliation review](freeze_reconciliation_review.md)
and corrected [draft](scientific_freeze_draft.md) supersede the previous
claim that one sentence of ratification immediately admits E2.

Adopted as documented deviations: retain full tuning in the proposed
primary tranche; use cohort-derived complete LOSO (Cho 51 folds); count
1,300 selection dependencies for 1,300 five-method cells; assume no
unverified seed/shot reuse; clarify paired source/support SGD candidate
rates while retaining the proposed values; correct TCPL to frozen target
conditioning and four-trial Cho source episodes; distinguish measured
pilot settings from proposed candidates; and replace unsupported hour
claims with an incomplete full-search planning proxy. No scientific
settings are ratified by these corrections.

At the saved maximum stage timings, the no-reuse proxy with the 1.25
allowance is 1,893.4 neural hours plus 3,328.0 EA hours. This is not a
complete admitted budget. The previous ~350-450 EA-hour estimate is
superseded. Missing overheads and unseen-candidate/subject timings remain
unknown. The executable configurations and secondary families are still
pending, and the committed-config rule remains in force while commits
remain prohibited without owner authorization and refreshed controls.

Actual source-expression checks also expose incomplete Cho readiness:
LaBraM/TCPL complete selection exceeds 256 steps; EEGNet and EA admission
still undercount with BCI constants; LaBraM's mean still divides by 8.
These defects/limits are recorded without changing source or weakening
guards. The real-data reconstruction verifies 52 Cho artifacts and all
52 episode/selection envelopes; it does not certify scientific execution.

**Still owner-only:** freeze ratification and EA inclusion, MMIDB
episode-eligibility policy, Gate A rationale/sign-off, commit/push
authorization and new-workload compute admission. Passing resource checks
and closing the documented execution prerequisites remain necessary.
No control refresh, scientific run, commit or push occurred.


### Selector arithmetic repair, 19 September 2026 (milestone 47)

The owner's "next step" authorizes the bounded repair of the verified
milestone-46 defects. Adopted as execution-decision deviations: use the
actual cohort for LaBraM candidate means and EEGNet/EA admission, correct
new contract dataset/source-policy metadata, and retain every existing
cap. The before-fit real-cohort refusal is the discriminator; no large
selection is run to demonstrate the fix.

The [repair review](selector_arithmetic_review.md) records failing-before
regressions, passing focused checks, real 52-subject Cho admission and
the fresh quality receipt. LaBraM and EEGNet now request 5,253 steps and
refuse at 256; unchanged TCPL requires 5,151. EA correctly counts 102
inner fits. The undercounts and wrong mean described above are historical
findings, now repaired; their original evidence is preserved.

The freeze, EA inclusion, MMIDB policy, Gate A and commit/push decisions
remain the owner's. Full scientific selection, committed configurations
and a complete measured resource envelope are still prerequisites; the
pilot deviation does not admit E2. Controls stay RAM-deferred. No guard
change, scientific experiment, commit or push occurred.


### Delegated storage cleanup, 19 September 2026 (milestone 48)

The owner explicitly requested removing project junk. Adopted as an operational
deviation: retire only inventoried regenerable bytecode/tool/font caches;
retain reference environments, all scientific assets/evidence and unknown or
inaccessible contents. The [cleanup review](cleanup_review.md) records the
inventory, hash-preservation checks and fresh quality. No ACL change or guard
waiver was used. This storage maintenance makes no scientific or owner-only
decision and does not admit E2, refresh controls, authorize a commit or push.


### C-drive cleanup extension, 19 September 2026

The owner extended milestone-48 cleanup to known project-owned unwanted files
on C:. Adopted only retirement of six fully verified synthetic pytest runs;
retained the incomplete run and shared/unclassified caches. The separate
C-drive follow-up receipt records ownership, stale-PID/worker isolation, exact
deletions and preservation checks. Generic "next step" does not ratify the
freeze or decide EA inclusion, MMIDB eligibility, Gate A or commit/push. Those
owner decisions and the documented execution prerequisites remain open.


### GPU authorization and delegated device assessment, 19 September 2026 (milestone 49)

The owner said "do what you see fit" and explicitly permitted GPU use if best.
Recorded as an operational deviation: perform a bounded CPU/CUDA source-batch
engineering comparison under unchanged admission/cooling limits, then prefer
GPU-capable LaBraM development while retaining CPU for EEGNet at the measured
batch size. Ninety-six steps executed across four methods and both proposed
rates; no scientific case, full selection or target-query score was produced.
The [GPU review](gpu_readiness_review.md) records limits and evidence. Device
preference is provisional: end-to-end GPU integration/timing is still needed.
The existing CPU forecast is neither replaced by an unsupported GPU forecast
nor treated as measured full-sweep time. No change to scientific batch sizes,
selection counts or the 256-step ceiling is adopted. Generic delegation is not
recorded as explicit freeze ratification or EA inclusion; MMIDB, Gate A and
commit/push remain owner-only. No scientific experiment or commit was launched.


### GPU checkpoint execution, 19 September 2026 (milestone 50)

The owner requested appropriate GPU use, crash checkpoints and 12 hours of
autonomous work. Adopted operational deviations: opt-in GPU source SGD for plain
LaBraM tuning/LoRA; retain CPU support/query validation; immutable per-gradient
safetensors and hash-chained JSON checkpoints with an OS writer lock; resume
only after complete original step admission and input/context revalidation.
All generations stay retained; no scientific retention budget or full runtime
forecast is inferred. Two real hard exits/restarts exactly reproduce full/LoRA
source histories and validation folds. See [gpu_checkpoint_review.md](gpu_checkpoint_review.md).
The delegated time window does not adopt Gate A, freeze/EA inclusion, MMIDB
policy, commit/push or an unadmitted scientific workload. The existing control
refresh may be retried if its unchanged RAM guard passes. No controls, scientific
cells, full selections, commits or pushes are claimed by this milestone.


### Current-source control refresh, 19 September 2026 (milestone 51)

The existing authorized retry is now complete after RAM admission passed.
Adopted operational deviations: run the unchanged committed 45-fit CUDA controls
under their original guards, add external monitoring of the project 20 GiB floor,
and reuse the just-completed exact-source milestone-50 quality bundle while
independently auditing the actual new control records. All 45 pass existing
thresholds; no threshold or scientific acceptance rule was chosen after scores.
Historical files, source/config/tests and the draft are preserved. See
[control_refresh_review.md](control_refresh_review.md). The RAM-deferred control
prerequisite is closed for this source/environment. Gate A, freeze/EA inclusion,
MMIDB policy, scientific workload admission and commit/push remain owner-gated.


### Guarded whole-fold device assessment, 19 September 2026 (milestone 52)

To complete the owner's request to use GPU when better, measured fixed full/LoRA
public validation folds on CPU and GPU. Before compute, an elapsed advantage
of at least 1.15x was required for a provisional routing preference. Adopted
operational deviation: full: gpu (CPU/GPU elapsed ratio 1.777x); lora: cpu (CPU/GPU elapsed ratio 0.337x). No accuracy was used, defaults or scientific
settings changed, or full-study speedup inferred. See
[whole_fold_device_review.md](whole_fold_device_review.md). The 204-step probe
preserves source, historical records, exact-source quality and 45/45 controls.
Those unchanged bundles are verified/reused; new evidence is actual matched
workflow timing and identity/preservation checks. All currently identified work
within the GPU/checkpoint/control request is complete. The next scientific action
remains blocked by explicit owner reservations and execution prerequisites;
12-hour delegation does not supply freeze/EA, MMIDB, Gate A or commit/push consent.


### Session close, 20 September 2026 (documentation maintenance)

The owner requested documentation updates and ending the session. This supplies
no scientific approval: freeze ratification/EA inclusion, MMIDB eligibility,
Gate A and commit/push remain unanswered. The autonomous goal is blocked after
three consecutive audits of that boundary; milestones 50-52 completed the
identified authorized GPU/checkpoint/control work. No new engineering milestone
is declared. Resume only within explicit owner decisions and the documented
committed-config, complete-work admission and resource-budget prerequisites.
The existing 571-test/935-subtest quality bundle and 45/45 controls were reverified
against unchanged source. Closure evidence:
`runs/phase2/handoff_checks/20260920_session_close/receipt.json`.


### Owner Cho scope and preprocessing choices, 23 September 2026

The owner selected "Four methods; defer EA" for the first exploratory
Cho2017 five-shot tranche: `labram_linear`, `labram_lora`, `labram_full`
and `eegnet`. EA-tangent remains in the research roster but is deferred to
a separately predeclared and costed comparison. The selected first-tranche
planning count is 1,040 cells and complete selections; the corrected CPU
no-reuse proxy with 1.25 allowance is 1,893.4 hours, not an admitted budget.
The earlier five-method 1,300-cell/5,221.4-hour option remains preserved
as planning history, not the selected first tranche.

The owner also selected "Prepare 60 Hz rebuild" for Cho2017 Profile B,
whose dataset metadata declares 60 Hz line frequency while the current
shared Profile B configuration and artifacts use a 50 Hz notch. Preparation
means a newly versioned 60 Hz config/artifact and binding-audit proposal for
review. Existing 50 Hz artifacts and historical evidence remain untouched;
no preprocessing or scientific run was authorized by this choice.

These are scope and preprocessing-policy choices, not ratification of the
full scientific freeze, compute admission, a guard waiver, Gate A acceptance,
MMIDB eligibility, or commit/push authorization. The full resource envelope,
executable configurations, secondary families and safe complete-work path
remain outstanding. See `freeze_decision_packet_20260923.md`.


### Cho 60 Hz engineering preparation and admission stop, 23 September 2026

After the owner asked to move to the next step, a Cho-only 60 Hz config,
versioned no-clobber writer, explicit 60 Hz binding/asset type, mixed-cohort
rejection and bounded subject-01 spectral diagnostic were prepared. The shared
50 Hz config, historical Cho 50 Hz output directory and prior receipts were
not rewritten. The preparation review records focused synthetic tests and
the independent review fixes for linked-directory aliases and raw-source
hash verification. The exact-source full quality result is recorded there:
589 tests / 935 subtests, lint and types passed. A
read-only 52/52 historical Cho NPZ hash comparison against the saved cohort
receipt also passed. These source/test/config edits make the previous 45/45
source-bound control bundle stale for the new working tree.

At the 15:54 UTC snapshot, disk free was 6.071 GiB against the 20 GiB floor,
and available RAM was 9.611 GiB against the separate 10 GiB control-refresh
startup guard. The prepared writer requires at least 22 GiB free before a
subject and preserves the 20 GiB floor after staging. No real 60 Hz EEG
artifact, diagnostic, control refresh or scientific cell was run. The first
future bounded subject is predeclared as subject 01; resource admission and
input hashes are needed before it can run. Full scientific freeze, committed
executable configurations, complete selection workload admission, Gate A,
MMIDB policy and commit/push remain open. See
`cho_60hz_preparation_review_20260923.md`.


### Cho 60 Hz real cohort engineering completion, 23 September 2026

After disk headroom was restored, the versioned Cho Profile B 60 Hz writer
generated subject 01 and then subjects 02-52 under guarded admission. A
predeclared read-only diagnostic measured 30.67 dB attenuation of subject
01's 60 Hz line-to-sideband ratio, above its 6 dB engineering threshold.
The independent full-cohort audit passed 52/52 new artifact/manifest pairs,
Profile A-to-B trial/label joins, raw/config binding, and real five-shot
episode bindings. All 52 historical 50 Hz NPZ hashes still match the saved
milestone-32 cohort receipt. See the
[real-cohort review](cho_60hz_real_cohort_review_20260923.md) and its
write-once audit receipts.

This later result supersedes the earlier resource-stop snapshot for
preprocessing only. It does not ratify the scientific freeze or admit
scientific cells. Current-source 45-fit controls remain unrefreshed because
the later 7.98 GiB available RAM reading failed their 10 GiB startup guard.
Full freeze, complete workload/resource admission, executable committed
configs, Gate A, MMIDB policy, and commit/push remain open.


### Historical 0f679414 quality and control state, 24 September 2026

The then-current source fingerprint
`0f679414c9c09cdab174a73da5005b8e01022fe1334a43284182f285e3fcf8da`
has a verified [full quality bundle](../../runs/phase2/quality_history/20260924_case_transaction_0f679414.json):
lint and strict types passed, with 725 tests passed, 1 skipped, and 1,002
subtests passed. This supersedes earlier quality counts for readiness checks.
The established source-bound controls remain 0/45 for this fingerprint.
The [first current-source wrapper](../../runs/phase2/control_refresh_checks/20260924_cho60hz_source_0f679414/refresh_result.json)
started a worker, but its own unchanged 10 GiB RAM startup guard deferred
before any fit; no success receipt was written. A separate
[retry wrapper](../../runs/phase2/control_refresh_checks/20260924_cho60hz_retry1_0f679414/README.md)
is prepared for a stable RAM window. The existing 20 GiB disk and 4 GiB
active RAM floors remain in force. No scientific cell was admitted.

The [freeze decision packet](freeze_decision_packet_20260923.md) proposes
an empty secondary superiority family for the selected four-method first
tranche, retaining full tuning and EEGNet as descriptive references. This is
for owner review, not an adopted analysis setting. The separate configured
LoRA-linear TOST equivalence test also needs a formal-versus-exploratory
reporting decision. The named primary Wilcoxon-Pratt test still lacks an
explicit one- or two-sided decision rule and superiority threshold in the
draft analysis configuration. Gate A, full scientific freeze, complete workload and
storage admission, committed executable configurations, MMIDB policy, and
commit/push remain open.

### Historical framed-engineering source state, 24 September 2026

The then-current source fingerprint was
`713fe95ec0fdddb03f52727f506c0d5a47f71273484699def6a555834948a3af`.
Its [write-once full quality receipt](../../runs/phase2/quality_history/20260924_result_channel_713fe95e.json)
verifies lint, strict types, 755 tests passed, 1 skipped, and 1,002 subtests.
The synthetic parent now holds the recorder case lock through an owned Windows
Job child-result frame, publishes the exact proposal bytes itself, and records
engineering success separately from scientific cells. The [transaction
contract](cho_case_transaction_contract_20260924.md) describes its tested
boundary and Windows limitations. No scientific Cho cell was admitted.

The established 45 source-bound controls are 0/45 for this fingerprint. A
[source-pinned wrapper](../../runs/phase2/control_refresh_checks/20260924_result_channel_713fe95e/README.md)
was prepared. Its [write-once 01:23 UTC preflight](../../runs/phase2/control_refresh_checks/20260924_result_channel_713fe95e/preflight_receipt.json)
deferred at 9.653 GiB available RAM against the unchanged 10 GiB startup
guard; no fit began.
The 20 GiB disk and 4 GiB active RAM floors remain in force. Gate A and
full scientific freeze remain unsigned and unratified respectively.

The [then-current-source no-future read-only receipt](../../runs/phase2/gate_a_diagnostics/20260924_no_future_result_channel_713fe95e/receipt.json)
pins a 415.312-second recomputation of all nine raw inputs and context
`fd78136d2d3dc7403baad9f8d22d5866283a5026356559cdea2a94964fc4610f`.
It reports 0 valid / 36 missing matched fits, no invalid or unexpected record,
no score, no training, and no Gate A decision. The receipt, command log,
script pin and exact-source quality bundle independently verify. A second
control preflight at 01:20 UTC again deferred, with 9.763 GiB available RAM.

### Earlier exact-rational aggregation source state, 24 September 2026

The source fingerprint is
`f2d4acdd3d5fab96e96ecb63044c2224b9927c52049719c3dd373350f1fd7f87`.
The [archived full quality receipt](../../runs/phase2/quality_history/20260924_subject_aggregation_f2d4acdd.json)
verifies lint, strict types, 771 tests passed, 1 skipped, and 1,002 subtests.
The [pure aggregation engineering receipt](../../runs/phase2/analysis_aggregation_checks/20260924_f2d4acdd/receipt.json)
pins an explicit-roster, exact-rational subject-method-shot arithmetic core.
It reads no cell files, fits no model and issues no inferential report. A
verified scientific collector, ratified test direction and threshold,
secondary-family decision, and report publication remain open.
The [synthetic full-roster rehearsal](../../runs/phase2/analysis_aggregation_checks/20260924_f2d4acdd/full_roster_synthetic_receipt.json)
grouped 1,040 dummy rows from the selected planning crosswalk into 208
subject-method-shot means with five seeds each; it read no real cell score.
The [then-current-source candidate-route recheck](../../runs/phase2/freeze_readiness/20260924_f2d4acdd_candidate_routes/run_receipt.json)
matched all 1,040 proposed four-method cases under present runner and gate
code. Its two-candidate template is unchanged, unratified and outside
committed scientific configuration; it performed no fit.

The [then-current-source no-future read-only receipt](../../runs/phase2/gate_a_diagnostics/20260924_no_future_subject_aggregation_f2d4acdd/receipt.json)
pins a 415.391-second raw recomputation of all nine inputs and context
`95f4045cbbac80a4573b6e35d501180ab1b341e03fc5af4f71964298b39dec55`.
It reports 0 valid / 36 missing matched fits, no invalid or unexpected
record, no score, no training and no Gate A decision. The earlier `713fe95e`
receipt is historical. The established 45 source-bound controls are 0/45 for
this source, as the [read-only context inventory](../../runs/phase2/control_refresh_checks/20260924_subject_aggregation_f2d4acdd/inventory_receipt.json)
verifies under context
`2c072697d0f93bec69a7c2483a70038ed23a5f820be282dc135cbd53e53faccc`.
The [write-once 01:59 UTC preflight](../../runs/phase2/control_refresh_checks/20260924_subject_aggregation_f2d4acdd/preflight_receipt.json)
deferred at 9.589 GiB available RAM below the unchanged 10 GiB startup
guard; 27.622 GiB disk was free and no fit began. Its
[then-current-source wrapper](../../runs/phase2/control_refresh_checks/20260924_subject_aggregation_f2d4acdd/README.md)
remains prepared for resource admission. No scientific Cho cell, commit or
push occurred. Gate A and the full scientific freeze remain owner decisions.
A later [five-minute read-only watch](../../runs/phase2/control_refresh_checks/20260924_subject_aggregation_f2d4acdd/resource_window_receipt.json)
found available RAM between 9.264 and 9.744 GiB across 21 samples; it saw
no stable 10.5 GiB operational startup margin and started no fit.

### Current recorder-bridge and freeze-readiness handoff, 24 September 2026

The owner allocated 8 GiB RAM for continued work. This is a resource
allocation, not a change to the 10 GiB control-fit startup guard or scientific
admission. A source-neutral review found that the preliminary recorder bridge
could accept Boolean JSON attempt fields and materialize an unbounded directory
inventory. Both checks were tightened, and successful claim provenance now
matches the externally pinned cell identity while a prior failed attempt may
retain its earlier valid source. The final-source
[bridge engineering receipt](../../runs/phase2/analysis_aggregation_checks/20260924_recorder_bridge_hardened_458be569/bridge_receipt.json)
pins 12 synthetic tests, no real cell score and no inference.

The source fingerprint at that 24 September checkpoint was
`458be5698b0c0a7a2dd79afc03c907e94fd51ef88fb19b53999cf744d7def727`.
Its [archived full quality bundle](../../runs/phase2/quality_history/20260924_recorder_bridge_hardened_458be569.json)
passed lint, strict types, 783 tests, 1 skip and 1,009 subtests. The guarded
quality run sampled at least 6.177 GiB available RAM and 26.394 GiB free
disk. The [current-source route rehearsal](../../runs/phase2/freeze_readiness/20260924_458be569_candidate_routes/run_receipt.json)
matched all 1,040 proposed four-method cases without fitting.

The [read-only control inventory](../../runs/phase2/control_refresh_checks/20260924_recorder_bridge_hardened_458be569/inventory_receipt.json)
found 0 valid / 45 missing, no invalid or unexpected record, under context
`400cf099deb83ae15799ffab0cf07b06b6d1e74d44b67cdca2c2b022862f5480`.
The [fit preflight](../../runs/phase2/control_refresh_checks/20260924_recorder_bridge_hardened_458be569/preflight_receipt.json)
deferred at 8.215 GiB available RAM below the unchanged 10 GiB startup guard;
26.627 GiB disk was free. The separate [no-future read-only audit](../../runs/phase2/gate_a_diagnostics/20260924_no_future_recorder_bridge_hardened_458be569/receipt.json)
recomputed all nine proposed raw inputs and found 0 valid / 36 missing matched
fits, no invalid records or score, under context
`172b6bc0cb198efcbc774549e9c699a25d1e3f5b948386dd60d87b34f6705f2c`.
It started no training and did not sign Gate A.

The [write-once readiness handoff](../../runs/phase2/freeze_readiness/20260924_458be569_handoff/receipt.json)
binds these receipts and records zero scientific cells or inferential reports.
At the 08:15 UTC preflight snapshot, the conditional 6.120 GiB sparse-weight
and factored-evidence subtotal would leave only about 0.507 GiB above the
20 GiB disk floor for all unmeasured evidence, checkpoints and temporary peaks.
Complete proposed Cho selection still needs 5,253 steps per case, above the
unchanged 256-step engineering cap. The full scientific freeze, Gate A, a
whole-case resource envelope and committed executable configuration remain
open. No scientific fit, commit or push occurred in this follow-up.

### Pure Cho inference preparation, 28 September 2026

The [technical freeze proposal](cho_four_method_freeze_technical_proposal_20260928.md)
is still unratified. The later [pure inference review](cho_pure_inference_review_20260928.md)
records a numerical implementation and synthetic verification of its
proposed one-sided Pratt statistic and paired-mean intervals. Its source
fingerprint is `9bf0516c11aec1e3cda0635e79fc58a7cc3db5d2df4d496a2039ab661ad597b9`.
The [write-once receipt](../../runs/phase2/analysis_inference_checks/20260928_9bf0516c/receipt.json)
pins full exact-source quality, a fresh 1,040/1,040 read-only route check and
0 valid / 45 missing source-bound controls. This calculation cannot admit
real cells or publish an inferential report.

The owner-selected four-method/60 Hz scope is unchanged. The owner has not
ratified the exact primary decision rule, empty secondary superiority
family, exploratory margin status, candidate settings, physical storage
policy or full scientific freeze. The 5,253-step complete selection remains
above the unchanged 256-step engineering cap, and the complete runtime and
storage envelope is unmeasured. The current-source 45 controls have not
run; the earlier no-future 36-fit diagnostic is also not current for this
source. Gate A, MMIDB policy, commit and push remain separate owner items.
No fit or scientific Cho cell started in this follow-up.

A subsequent [full-roster synthetic inference rehearsal](cho_full_roster_inference_synthetic_review_20260928.md)
checked both an all-zero and a mixed-sign generated-score path across all
1,040 planned cases, 208 means and 52 paired differences. Its
[write-once receipt](../../runs/phase2/analysis_inference_checks/20260928_9bf0516c_full_roster_synthetic/receipt.json)
pins the same source and full quality. It read no real cell score and did
not change the owner decisions or scientific admission boundary above.

The next [synthetic recorder bridge rehearsal](cho_full_roster_recorder_inference_synthetic_review_20260928.md)
checked the full roster through externally pinned canonical recorder-format
fixture files before aggregation and pure inference. Its
[write-once receipt](../../runs/phase2/analysis_inference_checks/20260928_9bf0516c_recorder_bridge_synthetic/receipt.json)
records exact verification of 1,040 synthetic scores, 208 means, 52 paired
differences and rejection of post-pin tampering and an extra claim. The
fixtures were removed. This did not authenticate real Cho cells or ratify
the analysis rule, full freeze, Gate A, cap change or resource admission.

The [current-source no-future read-only attempt](no_future_current_source_guarded_stop_20260928.md)
stopped under its active 4 GiB RAM guard after 491.5 seconds; the minimum
observed available RAM was 3.954 GiB. Its
[write-once receipt](../../runs/phase2/gate_a_diagnostics/20260928_no_future_pure_inference_9bf0516c/receipt.json)
shows stable source and quality but no child audit report. Consequently it
does not refresh the historical 0/36 no-future inventory or change the
separate 0/45 current-source control inventory. No fit, Gate A acceptance,
freeze ratification or cap change occurred.

### Cho analysis identity readiness, 28 September 2026

The [pure identity binder](cho_analysis_identity_binding_review_20260928.md)
adds static input consistency checks for the exact 1,040-case proposed Cho
roster. Source `5dce82b1` passed full exact-source quality (802 tests, 1
skip and 1,016 subtests). Fresh [routes](../../runs/phase2/freeze_readiness/20260928_5dce82b1_candidate_routes/run_receipt.json)
matched 1,040/1,040 and the [control inventory](../../runs/phase2/control_refresh_checks/20260928_identity_binding_5dce82b1/inventory_receipt.json)
found 0 valid / 45 missing. A [synthetic actual-route check](../../runs/phase2/analysis_identity_checks/20260928_5dce82b1_full_roster_synthetic/receipt.json)
passed all 1,040 identities and rejected swapped episode, swapped selection
and mixed-source pins. No score, fit, cell, claim or report was admitted.
The method map and scientific analysis remain unratified; full selection
still exceeds the 256-step cap, and Gate A remains unsigned. The earlier
`9bf0516c` source-bound receipts are historical.

The [new-source guarded no-future check](no_future_identity_source_check_20260928.md)
completed read-only with [0 valid / 36 missing](../../runs/phase2/gate_a_diagnostics/20260928_no_future_identity_binding_5dce82b1/receipt.json)
matched-control records, no invalid or unexpected record. Its nine-subject
writer check ran, but final record-bound raw verification remains false
until the 36 fits exist. It did not run training or sign Gate A. The
separate 45 source-bound controls remain missing.

### Cho paired-input bridge, 28 September 2026

The [pure paired-input review](cho_paired_inputs_review_20260928.md)
records a fixed 1,040-row to 208-mean to 52-pair path using exact rational
scores supplied by an external verifier. The 12 focused tests, Ruff and
strict mypy passed for source `a7841e14`. The previous `5dce82b1` full
quality and source-bound evidence are historical for that source; a fresh
quality bundle and read-only inventory remain pending. D: had 15.178 GiB
free at the last snapshot, below the 20 GiB fit floor. No control fit or
scientific cell started. The owner has not ratified the primary analysis
rule, full freeze, selector-cap change or Gate A decision.

### Paired-input focused follow-up and quality hold, 28 September 2026

The [paired-input review](cho_paired_inputs_review_20260928.md) records
current source `ef8b3f82`. A test-only deterministic sensor removed the
machine-disk dependency from synthetic case lifecycle tests without
changing production resource floors; a new channel-specific test rejects
a post-child disk drop. The [focused receipt](../../runs/phase2/analysis_pairing_checks/20260928_ef8b3f82_focused/receipt.json)
pins 37 passed, 1 skipped, Ruff and mypy. The earlier `a7841e14`
[full-quality attempt](../../runs/phase2/quality_attempts/20260928_cho_paired_inputs_a7841e14_disk_floor/receipt.json)
had four 20 GiB prelaunch disk-floor failures and is preserved as failed
evidence. Full quality and source-bound controls for `ef8b3f82` remain
pending while D: has about 9.3 GiB free. No fit, analysis admission,
freeze ratification or Gate A decision occurred.

### Recorder preparation and target-use gap, 28 September 2026

The [preparation review](cho_analysis_preparation_review_20260928.md)
records source `c535f457`: complete identity verification now precedes
read-only verification of 1,040 pinned recorder cells and construction of
52 exact paired inputs. A focused receipt passes 11 tests, 9 subtests,
Ruff and mypy. The Cho loader hashes the buffers it parses, but the
prediction's observed target Profile B binding is not retained in the
published cell. No existing result gains actual-use proof. Carrying and
externally pinning that binding is a prospective execution requirement,
while EEGNet remains Profile A only. The 20 GiB fit floor, full quality,
45 source-bound controls, scientific freeze, selector-cap resolution and
Gate A remain open. No fit, scientific cell or report occurred.

### Prospective Cho target-input publication, 28 September 2026

The [target-input review](cho_target_input_attestation_review_20260928.md)
records a subsequent engineering change. The Cho case parent carries the
observed LaBraM 60 Hz target binding, or an EEGNet Profile A-only anchor,
into the proposed success cell and checks the selected target identities
before publication. The read-only verifier checks the attestation in
externally pinned cell bytes against the complete planned route before
paired scores are usable. An older cell without the attestation is rejected
by this path; it is not converted into evidence of observed target use.
The read-only verifier checks B profile-config, base-config and B manifest
source digest syntax but does not independently bind these declarations
to persisted bytes. That remains a scientific admission requirement.

The earlier `c535f457` [guarded quality attempt](../../runs/phase2/quality_attempts/20260928_cho_preparation_c535f457_guarded/receipt.json)
stopped at its quality-only active disk floor after Ruff and mypy passed.
No full quality archive was made. Source `98f6f523` has a
[write-once focused receipt](../../runs/phase2/analysis_pairing_checks/20260928_target_attestation_focused/receipt.json)
with stable source, Ruff and strict mypy passing and 9 tests / 15
subtests passing. Full current-source quality remains pending. The production
20 GiB fit floor is unchanged. Earlier inventories found 0/45
source-bound controls and 0/36 no-future records; current-source
inventories, scientific freeze, 5,253-step selector-cap decision and Gate A
remain open; there is no real Cho fit, cell, score or report.

### Persisted Cho target declaration binding, 28 September 2026

Source `147c0d1111fbdbff3d508c7c962af522a6e81301077fb6af13f47d25fb7b931c`
adds the [persisted target declaration check](cho_persisted_target_declarations_review_20260928.md).
For the proposed four-method Cho tranche, the read-only preparation path
requires an independently supplied base-config digest and project root.
It verifies the exact bounded base config, route-pinned 60 Hz variant and
52 B manifests, then compares their declarations with LaBraM's recorded
B binding and EEGNet's target Profile A base pin before scores are read.
The `98f6f523` [focused target-attestation receipt](../../runs/phase2/analysis_pairing_checks/20260928_target_attestation_focused/receipt.json)
is historical; the [new focused receipt](../../runs/phase2/analysis_pairing_checks/20260928_persisted_target_focused/receipt.json)
pins stable source, Ruff, strict mypy, 13 passed, 1 skipped and 15 passed
subtests. Full exact-source quality was pending at that step and later
passed as recorded below.

No owner scientific choice changed. The check does not hash A/B artifacts
or raw source files, replay inference, establish full selection,
checkpoint/environment provenance or scientific admission. Earlier
inventories found 0/45 source-bound controls and 0/36 no-future matched
records; current-source evidence remains open. The 5,253-step complete
selector exceeds the unchanged 256-step cap; the full scientific freeze,
Gate A and production 20 GiB fit guard are unchanged. No real Cho fit,
cell, score, report, commit or push occurred.

### Exact-source quality for persisted Cho target preparation, 28 September 2026

Source `147c0d1111fbdbff3d508c7c962af522a6e81301077fb6af13f47d25fb7b931c`
now has a [passing full quality archive](../../runs/phase2/quality_history/20260928_cho_persisted_target_147c0d11.json)
and [guarded attempt receipt](../../runs/phase2/quality_attempts/20260928_cho_persisted_target_147c0d11_guarded/receipt.json).
Ruff and full strict mypy passed; pytest had 830 passed, 2 skipped and
1,033 passed subtests. Source was stable; minimum free disk was 9.572
GiB. The earlier focused and documentation receipts retain their own
historical scope. The current-source control and no-future refresh is
underway but has no reported outcome yet. This quality result changes no
owner scientific choice, fit guard, selector cap, freeze or Gate A status.
No real Cho fit, cell, score, report, commit or push occurred.

### Current-source control inventory and no-future deferral, 28 September 2026

After the exact-source quality pass for
`147c0d1111fbdbff3d508c7c962af522a6e81301077fb6af13f47d25fb7b931c`,
the [read-only 45-control inventory](../../runs/phase2/control_refresh_checks/20260928_persisted_target_147c0d11/inventory_receipt.json)
found **0 valid / 45 missing** under context
`3440565edc505eccfcb64f35cd53a441b8647297678382de266d5fece4bc0646`.
It found no invalid or unexpected record, no control lock, and started no
fit. The [no-future check-only preflight](../../runs/phase2/gate_a_diagnostics/20260928_no_future_persisted_target_147c0d11/preflight_receipt.json)
recorded **deferred before raw recomputation**: the writer and prepared
wrapper require 20 GiB free disk, while 10.494 GiB was free. No current-source
36-record inventory was verified; the prior 0/36 result applies only to
its earlier source. This is an evidence-status update, not a new scientific
or resource policy. The four-method proposed tranche, EA deferral, 60 Hz
Profile B plan, unsigned freeze and Gate A, 5,253-step selection versus
256-step cap, and unchanged production 20 GiB fit floor remain as before.
No training, Cho cell, score, report or scientific claim resulted.

### Source `48e668e3` query, route and raw evidence, 28 September 2026

Source `48e668e3bc8ed9b8b277454de460d359e686c3519ea5173d2107d771cdb58dcf`
adds the [query and route-origin checks](cho_query_route_raw_review_20260928.md).
The read-only path requires independently supplied `ChoCaseInputPins`,
rederives the exact 1,040-case route before recorder reads, and checks
each cell's query count and true-class confusion-row totals against the
planned target labels before score extraction. The adversarial synthetic
case re-pins a self-consistent but wrong 32-query record and is rejected.
The [raw audit](../../runs/phase2/freeze_readiness/20260928_cho_raw_source_readonly/receipt.json)
rebuilt 1,040 routes, 52 A catalogs and 52 B assets, then directly
hashed 52 declared raw Cho files totaling 10,704,036,837 bytes. The
[method-template revalidation](../../runs/phase2/freeze_readiness/20260928_48e668e3_method_template_readonly/receipt.json)
checked 40 typed candidates and the four method digests; it remains
proposed and unratified.

The source [passed full exact-source quality](../../runs/phase2/quality_history/20260928_cho_query_route_48e668e3.json)
under a [guarded receipt](../../runs/phase2/quality_attempts/20260928_cho_query_route_48e668e3_guarded/receipt.json):
Ruff, full strict mypy, 832 tests and 1,033 subtests passed with 2
skips; source stayed stable and minimum disk/RAM were 10.809/15.077 GiB.
The [source-bound control inventory](../../runs/phase2/control_refresh_checks/20260928_query_route_48e668e3/inventory_receipt.json)
found 0 valid / 45 missing with no invalid or unexpected records. The
[no-future check-only preflight](../../runs/phase2/gate_a_diagnostics/20260928_no_future_query_route_48e668e3/preflight_receipt.json)
deferred before raw recomputation at 11.525 GiB free against 20 GiB
required. The source's 36-record no-future inventory is unverified;
earlier 0/36 findings are historical. The source `147c0d11` quality and
inventory receipts remain valid only for that earlier source. No owner
scientific decision changed. The 5,253-step selector exceeds the
unchanged 256-step cap, the scientific freeze and Gate A are unsigned,
and the production 20 GiB fit floor remains. No fit, real Cho cell,
score, report, scientific admission, commit or push occurred.

### Source `a80b571d` selection-file binding and readiness, 28 September 2026

The [selection-file review](cho_selection_file_binding_review_20260928.md)
records a read-only engineering guard for the proposed four-method,
five-shot, 60 Hz Cho tranche. Each pinned cell must have bounded persisted
selection bytes whose recorded case, candidate settings, selected winner
and final-fit digest claims agree with the rederived route and reviewed
method digest. The composer rechecks physical file stability after
paired-input construction. These are file and claim checks; they do not
prove complete selector execution or scientifically admit a cell.

Source `a80b571d64460dbe18285bb367520195810bccf66fc0b7d1034bad85d2fd7344`
[passed full quality](../../runs/phase2/quality_history/20260928_cho_selection_binding_a80b571d.json)
under a [guarded receipt](../../runs/phase2/quality_attempts/20260928_cho_selection_binding_a80b571d_guarded/receipt.json):
Ruff, strict mypy, 847 passed tests, 2 skipped, 1,033 passed subtests,
stable source, minimum disk/RAM 11.182/13.945 GiB. The
[current raw audit](../../runs/phase2/freeze_readiness/20260928_a80b571d_raw_source_readonly/receipt.json)
verified 1,040 proposed routes, 52 A catalogs, 52 B assets and 52 raw
files totaling 10,704,036,837 bytes. The
[method-template receipt](../../runs/phase2/freeze_readiness/20260928_a80b571d_method_template_readonly/receipt.json)
checked 40 candidates and four matching digests; it is unratified.
The [control inventory](../../runs/phase2/control_refresh_checks/20260928_selection_binding_a80b571d/inventory_receipt.json)
found 0 valid / 45 missing and no invalid or unexpected record. The
[no-future preflight](../../runs/phase2/gate_a_diagnostics/20260928_no_future_selection_binding_a80b571d/preflight_receipt.json)
deferred before raw recomputation at 11.37 GiB free versus 20 GiB
required; the current-source 36-record inventory is unverified. No
scientific policy changed: the 5,253-step selector exceeds the unchanged
256-step cap, the freeze and Gate A are unsigned, and the production
20 GiB fit floor remains. No fit, real Cho cell, score, report,
scientific admission, commit or push occurred.
