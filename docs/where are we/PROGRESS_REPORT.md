# What has been done so far?

Updated **8 December 2026 (Asia/Riyadh)**. This report distinguishes executed
engineering qualifications from static implementation and final scientific
results. The current workflow is owned within this project under the
[project execution policy](../PROJECT_EXECUTION_POLICY.md). Source records are
indexed in [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md).

Between **6 and 8 December 2026 (`E104`–`E120`)**, every 5 December pending draft
and follow-up was independently reviewed and verified on supplied data (`E106`,
`E110`), both **260/260** deterministic Cho2017 Deep cohorts (`Option A`
Windows-260 and `Option B` Linux-260) were audited (`E104`–`E105`), the complete
**`20/20` `subject_02` four-method Phase 2 engineering cohort** was executed,
audited, and reconciled (`E107`–`E108`), the upstream bounded-restore fix was
audited and applied (`E109`, provenance `ced15bee...`), all three **excluded-dev
`subject_01` GPU Pilots #1–#3** were executed and audited (`E112`, `E116`, `E117`,
`0` findings each), all three Phase 2 pre-freeze readiness audits (`E113`–`E115`)
plus the [Owner Pre-Freeze Decision Packet](../phase2/owner_pre_freeze_decision_packet_20261208.md)
(`E111`) were published, and the **complete 4-stage Production Phase 2 v2 code
upgrade, canonical 51-target (`df=50`) analysis implementation, repo-wide
static/156-file pytest verification, and real-data RTX 4080 `subject_01` E2E
production qualification** were completed and independently audited (`E118`–`E120`,
provenance `2d3c2857...`, `0` findings). Historical 5 December provenance records
(`E97`–`E103`) remain preserved unchanged in [EVIDENCE_INDEX.md](EVIDENCE_INDEX.md).
Scientific cells remain **0/1,020** (`experiment_freeze_signed: false`,
`scientific_targets_evaluated: []`).

## 1. Current position

The research platform and several linear engineering components are qualified.
The P3 adapter designs and metadata/telemetry contracts are implemented or
statically reviewed, but their runtime validation is incomplete. The final
scientific study has not been executed.

| Area | Retained status |
| --- | --- |
| Historical main benchmark | 5,950 records across 170 participants, seven baseline variants and five seed labels |
| Gate A reference grid | 450 retained fits; exact retrospective amendment accepted on 12 October |
| Adopted Phase II tranche | 51 Cho evaluation targets, four methods, five seeds and five shots/class: 1,020 cells |
| Provenance-aware linear factory | 65 focused tests and one genuine locked restoration accepted |
| Provenance-aware linear parent/worker | 63 focused cases, 27 guard controls and one synthetic engineering episode accepted |
| Canonical metadata boundary | 133 distinct cases, 399 phase reports and 34 distinct controls / 102 instances accepted |
| P3 designs and contract sources | Independent static reviews complete; 117 candidate tests and 34 controls unexecuted |
| Bootstrap004 | FAILED_UNRELEASED_CONSUMED; the original attempt is spent |
| Diagnostics005 | Three sources statically reviewed; deliberate prelaunch hold and no runtime exercise |
| Local custody design/contracts | Six files independently reviewed; three schemas and48 acceptance scenarios; full matrix and actual boundary remain unqualified |
| Boundary implementation | 25 adversarial subset tests passed; bounded raw capture retained32events with explicit truncation and UNRESOLVED boundary |
| Retained reader and auxiliary joins | 45 tests passed and six pinned artifacts read under retained handles; failed v2 test attempt preserved; boundary remains UNRESOLVED |
| Focused provider capture and decoding | 73 passing v5 tests; four supported records decoded from six saved rows; two classic payloads unsupported; historical host association unresolved |
| Custody evidence intake | 25 passing v6 tests; nine retained inputs; explicit UNRESOLVED disposition; no historical host or launch authority |
| Local log recovery |16 passing tests; original command transcript recovered; six Sysmon queries denied |
| Current-byte inventory |19 passing tests; separate accepted742-file retained observation; no historical or launch authority |
| Local validation contract | Independently accepted design;117 candidates and34 successor controls unexecuted; full26 qualification matrix incomplete |
| Preparation foundation | Four supplied-data sources accepted; all 31 methods passed within Q4; later P10 physical preparation accepted |
| Q supervisor and native reader | Q4 accepted: 73 methods, eight timestamp controls and two native fault controls; complete owned lifecycle for this operation |
| P1 preparation engine | Q-only qualification accepted:108 methods including35 new preparation methods, eight timestamp controls and two fault controls; synthetic physical maps only |
| P2 dependency map and file-only caller | Q10: 198 methods/eight UTC/two faults/three sharing checks; P10 accepted 20,406 files, 888 native images, 4,843 edges and owned cleanup in 105.32 seconds |
| L loader/resource/ABI and collection implementation | Source-reviewed; native-bootstrap Q2 accepted 368 methods and required controls; finite plan remains INCOMPLETE_REFUSED; no L collection |
| Startup diagnostic | Source-reviewed; SQ3 accepted 124 methods and required controls; separate D2 accepted with final verification and owned cleanup; last marker is counter-constructor entry |
| Native-memory bootstrap and fresh P | LP4/LQ4 source-reviewed; Q2 accepted 368 methods; P2 returned 21,115 files, 893 native images, 4,847 edges and owned cleanup; physical preparation accepted |
| Cho2017 Deep 260/260 deterministic cohorts (`E104`–`E105`) | Two-control container replay audited (cross-OS ULP drift isolated); Option A Windows-260 (`0.641296`, Rank 4/7) and Option B Linux-260 (`0.637646`, Rank 4/7) audited with `0` findings; frozen `runs/benchmark/` untouched |
| Held tests v8 & BD1 C11↔Python cross-verify (`E106`, `E110`) | `17` BD1 C files compiled clean under MSVC `/WX` & Clang `-Werror` (`7/7` self-tests), `8/8` Python suites / `71/71` checks passed, and `164/164` C11↔Python checks + `9/9` tamper oracles matched bitwise (`7,964` B stdout). Supplied-data only: `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `0/40` obligations qualified |
| Four-method `subject_02` engineering cohort (`E107`–`E108`) | Full `20/20` runs (`labram_lora`, `eegnet`, `labram_linear`, `labram_full` × 5 seeds; `2,040` LOSO folds / `105,060` updates, `0` leakage, `ce4b3356...`) independently audited and reconciled; `subject_03`–`subject_52` untouched |
| Upstream restore fix & full-repo audit (`E109`, `E111`) | `ACCEPTED_CODE_FIX` (`0` findings, `ced15bee...`); `ruff=0`, `mypy --strict=0`, `152/153` test files passed (sole pre-existing drift: `tests/test_contract_freeze.py` on `core/run_record.py` vs `2026-08-31` freeze digest) |
| Excluded-dev `subject_01` GPU Pilots #1–#3 (`E112`, `E116`, `E117`) | Pilot #1 (`20/20` runs), Pilot #2 (`273` rows), and Pilot #3 (`195` rows, `drop=0.0, ls=0.1`, `0/156` collapses on `LoRA+`/`Full LLRD`) independently audited (`0` findings each), locking a `~31.8 GPU-hour` v2 budget; readiness audits `E113`–`E115` and decision packet `E111` complete |
| Production Phase 2 v2 upgrade & `subject_01` E2E qual (`E118`–`E120`) | All 4 stages implemented & independently audited (`0` findings, `2d3c2857...`): opt-in `fixed_preregistered_v2` AdamW/LLRD/LoRA+/L2-SP/BN-train/cached-linear + `sparse_frozen_init_v2` single-copy storage + additive ECE/kappa/collapse + `allow_frozen` + canonical 51-target (`df=50`) `phase2_cho51_analysis.py`; `ruff=0`, `mypy --strict=0` (`200` files), `verify_contract_freeze=True`, `155/156` pytest files passing (`1` live `D:` headroom hit); real-data RTX 4080 `subject_01` E2E qual **`ACCEPTED_ENGINEERING_QUALIFICATION`** (`23.908 MiB`, `4/4` exact restore parity, `0/4` collapses, `eegnet 0.719`, `labram_linear 0.519` / sparse `1.71 KiB`, `labram_lora 0.731` / sparse `304.6 KiB`, `labram_full 0.625`) |
| Accepted final scientific cells | **0/1,020** (`scientific_targets_evaluated: []`) |
| Checkpoint cohort/overlap review | Unresolved in the retained evidence (Decisions 6–7 pending owner review) |
| Final named experiment freeze | Unsigned (`experiment_freeze_signed: false`) |

Test counts from separate packages are not a scientific completion score.
Each result applies to its exact source, runtime, scope and attempt. An older
pass does not qualify a changed source or a new machine.

## 2. Phase I: research platform and baseline evidence

### Data and preprocessing

Three public datasets were ingested into a unified representation with channel
canonicalization, trial identities, support/query partitions and artifact policy:

| Dataset | Participants | Stored Profile A epochs before the benchmark artifact exclusions |
| --- | ---: | ---: |
| BCI Competition IV 2a | 9 | 5,184 |
| Cho2017 | 52 | 10,520 |
| MMIDB | 109 | 4,917 |
| Total | **170** | **20,621** |

The frozen benchmark artifact rule removes 22 trials, leaving **20,599** retained
trials. Profile A is the narrow-band baseline path. Profile B is the
LaBraM-compatible wider-band, 200 Hz, one-second-patch path; the separately
versioned Cho 60 Hz processing view has all 52 subjects. Two processing views of
one participant are not two independent participants.

Subsequent reconstruction work checked the caches against pinned recordings.
The gap assessment records exact reconstruction for all 170 Profile A subjects;
the BCI and MMIDB reports explicitly document 9/9 and 109/109 subjects. These are
processing-reproducibility results, not proof of who originally generated every
artifact or which recordings trained the pretrained checkpoint. Cho's available
within-class order does not recover global acquisition chronology.

### Evaluation and baseline harness

The platform includes typed data/episode/run contracts, deterministic
configuration, atomic records, grouped/leave-one-subject-out splitting,
support/query isolation, metrics, subject-level summaries, completeness checks,
resume behavior and reporting utilities.

The main Phase I benchmark ran seven variants:

- EEGNet, ShallowFBCSPNet and Deep4Net;
- filter-bank CSP and Riemannian tangent-space logistic regression;
- Euclidean-aligned EEGNet and Euclidean-aligned tangent-space logistic
  regression.

The retained grid contains **315 BCI + 1,820 Cho + 3,815 MMIDB = 5,950 records**.
It reports seed means within participants and subject-level intervals. For
deterministic classical fits, compatible outputs were explicitly reused across
seed-labelled records; these are not five independent fits or support draws.

The main historical matrix fits source and target-support data jointly. A
separate 45-run two-class BCI EEGNet experiment fits sources first and then
fine-tunes on support. Neither is interchangeable with the later Phase II
source-selection/restore/target-adaptation protocol.

### Controls, plausibility and gate interpretation

The retained records include shuffled-label, pre-cue and matched no-future
controls, subject-disjointness checks, exact-copy auditing and high-score
plausibility reviews. The later gap assessment records all **81 original EEGNet
controls** as completed; earlier “remaining 45/36” descriptions are superseded.
The complete-cohort exact-copy audit found no exact copies across 170 subjects
and 20,599 retained trials. This does not rule out every leakage mechanism,
preprocessing confound or checkpoint-exposure concern.

The separate Gate A reference grid contains **450 retained fits**. A 12 October
saved-record audit checked their hashes, split/history fields and retained
ROC-AUC arithmetic without new fitting. The owner accepted Gate A that day
under an exact **retrospective process-based amendment**. Retained seed42
ROC-AUC is **75.6606%**, versus the published **77.15%**. Exact numerical
reproduction, numerical equivalence and a pre-existing acceptance tolerance
remain unestablished. This is not balanced accuracy and should not be mixed
with the Phase II endpoint.

Gate B has documented local deliverables. That fact and the later Gate A
amendment are not a new final scientific Gate B/C sign-off; this review does not
issue one. The old completion matrix contains dated unsigned-Gate-A wording,
which the exact successor acceptance supersedes only within its stated scope.

### Real-time/interface lane

The project implemented LSL replay, a causal received-sample buffer, windowing,
probability-to-decision gating, explicit neutral output, evidence accumulation
and a native command display. A 60-second loopback delivered **7,680/7,680
samples**. The visible held-out replay delivered **6,144/6,144 samples** and
displayed **12/12 windows** over roughly 48 seconds.

All visible-demo decisions were neutral, so **no command was issued**. Saved
epochs had been preprocessed offline. This validates transport, gating and
display behavior for that replay, not useful live brain control or a complete
causal raw-EEG pipeline. The reported processing p95 of about 5.245 ms excludes
four-second acquisition, file handoff and screen paint. CPU fallback was on the
same laptop, not a second physical machine.

## 3. Encoder and adaptation foundation

The project safely extracted and checked retained LaBraM encoder tensors,
implemented named-electrode mappings and patch/shape handling, and reviewed the
local implementation against the reference. A bounded 5 September forward
comparison records **119 exact float32 stage comparisons across seven cases**.
This applies to the tested forward path, not full training parity or a
TUAB/TUEV downstream reproduction. The separate strict float32 joint-permutation
test had a failure; later float64 diagnosis does not erase it.

Linear heads, full/partial tuning, LoRA, bottleneck adapters and support-prompt
mechanisms have implementation and varying levels of integration evidence.
Generic adaptation smoke tests and local prompt prototypes are not faithful
TCPL reproductions. The pretrained checkpoint's actual training-recording
coverage remains a distinct unanswered question even when its tensor bytes
match.

## 4. The adopted 51-target engineering work

After the 13 October owner amendment, separately versioned route, episode,
worker, recorder, selector, publication, tensor and analysis components were
prepared and qualified to varying bounded scopes. They preserve the old
52-target implementation and all 52 source catalogs while retaining only
subjects02–52 for evaluation.

Examples of established component evidence include:

- A recorder collection stage with **20 synthetic cases** and a selection-file
  stage with **43 synthetic cases**, checking the retained 1,020 identities and
  the revised 5,253-step policy. Fabricated complete histories are not measured
  results.
- Four actual synthetic method lifecycles with **69 boundary checks**: four
  claims/intents/engineering successes and **32 observed updates** in total,
  with zero measured scientific cells.
- A staged LaBraM linear source selection: **102 distinct inner folds** plus a
  fresh winning fit, totaling **5,253 updates = 5,151 source + 102 inner-support**.
  Subsequent publication, detached restoration, route and worker qualifications
  extend that chain under their own exact evidence.
- EEGNet complete synthetic selection and genuine source publication, also
  totaling 5,253 updates. Its complete-parent transaction did **not** pass;
  a later separately bounded successful restore does not rewrite that failure.

### Method coverage across engineering observations (updated 8 December 2026)

| Method | Established bounded engineering work (through 8 December 2026) | What must not be claimed complete |
| --- | --- | --- |
| LaBraM linear | Complete `5/5` seeds on `subject_02` engineering cohort (`E107`–`E108`), provenance-aware factory/worker (`E25`–`E26`), upstream bounded-restore fix (`E109`), excluded-dev `subject_01` Pilots #1–#2 (`E112`, `E116`) proving cached frozen-feature exact parity (`0.0` same-batch diff, `2.25s/fit`, `34.6×` speedup) | Production Phase 2 v2 wiring (`E113`), canonical 51-target (`1,020`-cell, `df=50`) analysis (`E115`), final freeze and scientific cells (`0/1,020`) |
| EEGNet | Complete `5/5` seeds on `subject_02` engineering cohort (`E107`–`E108`), upstream bounded-restore fix (`E109`), excluded-dev `subject_01` Pilots #1–#2 (`E112`, `E116`) proving `input_scale=1e6` + `AdamW` + train-mode BN + constrained head (`0.491 -> 0.716` / `0.750` at 20-shot, `0` collapses) | Production Phase 2 v2 wiring (`E113`–`E115`), `subject_03`–`subject_52` runs, and accepted study results |
| LaBraM LoRA | Complete `5/5` seeds on `subject_02` engineering cohort (`E107`–`E108`, exposing smoke-regime collapse to linear), excluded-dev `subject_01` Pilots #1–#3 (`E112`, `E116`, `E117`, proving 12-block `LoRA+` `e5/d0/ls01`: `0sh=0.681`, `reg_l2sp 1–20sh=0.663–0.681`, `ECE 0.064–0.088`, `+16.0 pp` over linear, `47.5%–50.0%` argmax agreement, `0` collapses) | Production Phase 2 v2 wiring (`E113`–`E115`), `subject_03`–`subject_52` runs, and study-wide superiority claims |
| LaBraM full tuning | Complete `5/5` seeds on `subject_02` engineering cohort (`E107`–`E108`, exposing `38.8%–76.1%` LOSO collapse), excluded-dev `subject_01` Pilots #1–#3 (`E112`, `E116`, `E117`, proving `LLRD=0.65` `e3/d0/ls01`: `188.2s`, `0sh=0.669`, `1sh=0.694`, `5sh=0.673`, `20sh=0.696`, `ECE 0.033–0.109`, `patch_embed Δ=0.00019–0.00022`, `0` collapses) | Production Phase 2 v2 wiring (`E113`–`E115`), `D:` storage provisioning (`E114`), `subject_03`–`subject_52` runs, and accepted study results |

All four methods now have complete, independently audited engineering observations
on `subject_02` (`20/20`, `E107`–`E108`) and zero-contamination v2 pre-freeze
recipe verification across all three excluded `subject_01` pilots (`E112`, `E116`,
`E117`), while `subject_03`–`subject_52` remain completely untouched pending owner
approval of D1–D4 and the signed experiment freeze.

## 5. Executed engineering qualifications: 25 October

### A. Provenance-aware restoration factory

The new linear factory separates the **historical producer** of selected-source
artifacts from the **current executor** and actual recorder context. It avoids
spoofing Git identity, rewriting historical evidence or weakening source checks.
The historical producer is `4491e2a…`; the accepted current executor/recorder
context is `c177d00…`, with distinct role-specific source bindings.

It passed **65 focused tests** and one genuine identity-locked restoration and
delivery of the actual canonical `LaBraMTunedAdapter`. The successful transaction
strictly restored the selected state with two safe decodes/state loads and two
read-only verifier calls. It did **no source fitting, support update, query or
measured evaluation**. Independent external closeout and the final document
review passed.

This closes the bounded linear factory compatibility problem, not unchanged
canonical single-root factories or all four method chains. The original
17 October gap assessment predates this closure and must be read with this
successor evidence.

### B. Provenance-aware numerical worker and parent

The separately versioned composition passed **63 focused cases** and **27 stdlib
guard regressions**, then one separately admitted actual synthetic engineering
episode: subject02 / linear / seed11 / five shots per class.

One real identity lock spans the backend, factory, two full verifiers, durable
attestation and engineering terminal. Observed work was:

| Operation | Accepted episode |
| --- | ---: |
| Source fitting | 0 |
| Selected restoration / full model construction | 1 / 1 |
| Support trials | 10 |
| Head-only support/gradient updates | 1 |
| Query inference invocations / trials | 1 / 2 |
| Measured scientific cells | **0** |

The synthetic predictions were **[1,0] against [0,1]: 0/2 correct**. This is
honestly reported and is not a real-data performance estimate or evidence of
general model failure. Engineering acceptance was not based on an accuracy
threshold.

The accepted native Job took **590.082323 seconds under a 600-second cap**.
Both physical input audits and full verifiers stayed inside it; only duplicate
post-terminal parent sweeps moved to mandatory separately supervised external
closeout. That closeout, native closure, custody release and final review passed.
Earlier failed and hard-timeout attempts remain preserved and unaccepted.

### C. Canonical-facing read-only metadata boundary

The P1/P2 boundary authenticates genuine canonical types and pinned metadata,
rederives the **1,040 original / 1,020 adopted** route identities, retains all
**52** source catalogs/assets and keeps producer, executor and recorder roles
separate. It returns an immutable compatibility assessment with every execution
and scientific authority flag false.

The unchanged 133-case suite passed in complementary guarded selections:
**A=36, B=44, C=53**. All batches collected the same full ordered set; selected
sets are disjoint and cover all 133 cases. There are **399 passing
setup/call/teardown phase reports** and **133 unique JUnit cases**, not 399 tests.
Each batch passed the same **34 distinct controls**: **102 instances**, not
102 distinct controls.

No production signal/weight verification, array decoding, model restoration,
training, query, physical selection, case claim or measured publication was
performed in the boundary phase. Its numerical ledger is zero. Small dependency
bootstrap-resource reads are separately identified; “metadata only” does not
claim all interpreter initialization is allocation-free.

A separate admitted standard-library aggregate accepted the coverage and custody
joins. Independent batch, aggregate, document and final export-copy reviews
passed. The final metadata export has **505 files / 46,446,590 bytes**, with no
raw EEG, weights or runtime binaries. Its outside-packet copy audit is accepted
with zero findings. This is evidence custody, not a standalone runnable model
distribution or a new runtime qualification.

### D. Problems found and retained rather than hidden

The metadata phase preserved a logging-device refusal, a low-RAM refusal before
any Job, a Windows Git-spelling/pytest-housekeeping failure and a hard 600-second
timeout without complete test results. A static PID-ownership risk in an
unadmitted aggregate supervisor was corrected in a separately reviewed successor;
no actual PID-reuse incident is asserted. An ordinary export-copy suffix bug
also has its preserved partial copy and narrow correction.

These histories explain why attempts, exact source versions, complete results
and custody reviews matter. Progress dots, partial terminals and successful
cleanup alone were not promoted into passing validation.

## 6. P3 designs, contracts and diagnostics: 27–28 October

The P3 adapter and bounded timing-telemetry designs were completed and
independently statically reviewed. The metadata/profile mapping and
supplied-telemetry implementation followed: six candidate files plus eight
operation sources, with **117 candidate cases across 25 test functions** and
**34 guard controls**. These tests remain unexecuted.

A once-only bootstrap004 attempt actually ran on 27 October and refused an
unexpected descendant. The saved record says the child started but was not
reaped; both pipes reached EOF, while custody and operation release remained
false. Its complete caller-return upper bound was 11.1606095 seconds. Timing
within a bound is not successful cleanup. The exact refused row and secondary
cleanup exception were not retained and remain unknown. Independent review
accepted the failure record as **FAILED_UNRELEASED_CONSUMED**, not a passing
bootstrap or a reusable attempt.

Diagnostics005 adds bounded controller/helper identity, query-call ordinal,
first-refused-row and cleanup-stage/exception metadata. Four review findings
were corrected and independently rechecked. Both PowerShell sources parsed
with zero errors, and all 75 predecessor files matched their preserved hashes.
This was static review only: no diagnostics005 function, helper, controller or
test ran. Its deliberate prelaunch hold remains.

The [local custody design](../phase2/cho51_p3_local_custody_design_20261028.md)
and three machine-readable schemas now have a clean independent static review.
The reviewer identified and Root fixed process/Job memory caps, bounded exact
clock counters and strict attempt identities/cross-file joins. All80 predecessor
files remained exact. The48 acceptance scenarios were specified at that design
milestone; later subset tests do not complete the matrix or qualify a current
machine boundary. The proposed full-restart path still requires authoritative provider
qualification and actual evidence, including the missing event-to-host binding.

The [subsequent boundary implementation](../phase2/cho51_p3_boundary_implementation_20261028.md)
adds25 passing adversarial byte-verifier tests and a separate bounded raw Windows
capture. That capture retained32events, hit its cap and reports UNRESOLVED.
Both new operations recorded normal exit and owned Job/process closure. Their
independent source and actual-result reviews are separate;88 predecessors remain
unchanged. This does not execute all48 original design cases or the 117 candidate
tests/34controls, and it does not repair old004 custody.

The [retained-reader milestone](../phase2/cho51_p3_retained_chain_20261028.md)
adds45 passing tests (31 reader,14 auxiliary) and a separate read of six pinned
project artifacts. A first v2 attempt ran44 methods with one error in a directory
rename postcondition; it remains failed and consumed. V3 replaced that nonisolating
postcondition with real constructor-handle closure checks and added a late-failure
case, keeping the reader, auxiliary implementation and guards unchanged. The
266 preserved predecessors include that failed attempt. This establishes only
current local bytes and structural record joins, not actors or a historical host.

The [focused provider milestone](../phase2/cho51_p3_provider_qualification_20261028.md)
adds a seven-family passive capture: six event rows and 1,315 closed native
handles. V4 passed 57 synthetic tests but refused all actual rows because it
confused event and template namespaces. Its source and outcomes remain exact.
V5 separates those namespaces and adds an explicit native-template-fragment
adapter; all 73 tests passed. A separately admitted offline check decoded four
supported records and preserved two classic Binary refusals. Generic template
matching remains strict; Security-log access denial is retained as a gap.
All 458 predecessors remain exact. Source and actual reviews use different reviewers.

The [custody intake milestone](../phase2/cho51_p3_custody_intake_20261028.md)
adds 25 passing tests and an independently accepted nine-artifact retained
assessment. Root issued an UNRESOLVED disposition under the existing schema.
The checker rejects inconsistent inputs and attempts to upgrade authority;
it has no positive execution path. All 499 predecessors remain unchanged.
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
unadmitted and P is disabled.

## 6b. December 2026 engineering execution, audits, and pre-freeze pilots (6–8 December)

1. **Cho2017 Deep deterministic benchmark & cross-OS audit (`E104`–`E105`):**
   Audited two-control Linux container replay (`ACCEPTED_OBSERVATION_HELD_44_BATCH`)
   established bit-exact within-container determinism and isolated cross-OS
   divergence to 1–4 float32 ULPs in CPU `Tensor.uniform_(a, b)` ($a \ne 0$) /
   `xavier_uniform_`. Option A (`260/260` Windows host deterministic cohort:
   `0.641296`, Rank 4/7, `ACCEPTED_CANDIDATE_COMPARISON`) and Option B (`260/260`
   pure Linux container deterministic cohort: `0.637646`, Rank 4/7, paired
   `-0.3650 pp`, `ACCEPTED_LINUX_260_COMPARISON`, `0` findings) completed cleanly
   without touching frozen `runs/benchmark/`.
2. **Held tests v8 & BD1 C11↔Python differential cross-verification (`E106`, `E110`):**
   Independently audited MSVC `/std:c11 /W4 /WX` and Clang `-std=c11 -Wall -Wextra -Wpedantic -Werror`
   builds of all 17 BD1 C files (`0` warnings, `7/7` self-tests), `8/8` isolated `-B`
   Python suites (`71/71` checks, `ACCEPTED_SUPPLIED_TEST_RESULTS`), and
   `bd1_e1_cross_verify_v2` (`164/164` C11↔Python checks + `9/9` tamper oracles,
   bitwise-identical `7,964` B stdout `10acc1da...`, `ACCEPTED_SUPPLIED_CROSS_VERIFICATION`,
   `0` findings). Supplied-data only: `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`,
   `P disabled`, `0/40` BD1 design obligations qualified.
3. **Full `20/20` `subject_02` four-method cohort & diagnostics (`E107`–`E108`):**
   All four Phase 2 methods × 5 seeds completed on isolated stores (`2,040` inner LOSO
   folds, `105,060` updates, `0` target leakage, `ACCEPTED_ENGINEERING_OBSERVATION`)
   and passed torch-free cross-method reconciliation (`ACCEPTED_COHORT_RECONCILIATION`,
   `0` findings on `ce4b3356...`). Diagnostics ([subject_02 brief](../phase2/cho51_subject02_four_method_engineering_diagnostics_20261207.md))
   proved why the legacy smoke-regime hyperparameters are unsuited for a scientific freeze:
   chance-level `0.501–0.503` BA, `labram_lora ≈ labram_linear` (`794/795` identical),
   and `labram_full` `38.8%–76.1%` LOSO collapse. `subject_03`–`subject_52` untouched.
4. **Upstream bounded-restore fix & full-repo audit (`E109`, `E111`):**
   `evaluation/phase2_cho_source_restore.py` and `evaluation/phase2_selected_source_store.py`
   passed independent code review (`ACCEPTED_CODE_FIX`, `0` findings; provenance
   `ced15bee...`). Full-repo static and pytest checks recorded `ruff=0` (`359` files),
   `mypy --strict=0` (`131` files), and **`152/153` test files passing** (sole failing
   file: `tests/test_contract_freeze.py` due to pre-existing edit on `core/run_record.py`
   vs `2026-08-31` `configs/contract_freeze.toml`).
5. **Excluded-dev `subject_01` GPU Pilots #1–#3 (`E112`, `E116`, `E117` — all 3 complete & audited):**
   Zero-contamination pilots strictly on permanently excluded `subject_01`
   (`ACCEPTED_ENGINEERING_SENSITIVITY_PILOT` & two `ACCEPTED_ENGINEERING_ABLATION_PILOT`,
   `0` findings each) validated all four Phase 2 v2 recipes: `EEGNet` (`0.613 -> 0.708 -> 0.750`
   with `0` collapses), cached frozen-feature `labram_linear` (`0.0` same-batch diff,
   `4.1s/fit`, `34.6×` speedup, 100% cross-pilot deterministic parity), the negative
   finding that stacking `drop_prob=attn_drop_prob=drop_path_prob=0.1` (`48` gates)
   stalls 3–5 ep LaBraM convergence (`0.500–0.508`), and Pilot #3 (`E117`, `drop=0.0, ls=0.1`,
   `0/156` collapses across `LoRA+` & `Full LLRD`) proving 12-blk `LoRA+` `e5` (`0sh=0.681`,
   `reg_l2sp 1–20sh=0.663–0.681`, `ECE 0.064–0.088`, `+16.0 pp` over linear) and 3-ep
   `Full LLRD 0.65` (`188.2s`, `0sh=0.669`, `1sh=0.694`, `5sh=0.673`, `20sh=0.696`,
   `ECE 0.033–0.109`, `2.2×` faster & `~2×` lower ECE than `e5`), locking a **`~31.8 GPU-hour`**
   full-study budget.
6. **Phase 2 Blueprint, Storage & Downstream Audits (`E111`, `E113`–`E115`):**
   Three read-only audits mapped the exact 4-stage production PR plan (`E113`), proved
   the `D:` disk budget (`40.67 GiB` used, `1.50 GiB` live headroom above hard `20 GiB`
   floor; Stage 3 sparse+single-copy shrinks non-`labram_full` across `4,080` cells to
   `0.47 GiB`, `E114`), and exposed 5 downstream blockers including zero canonical
   51-target (`1,020`-cell, `df=50`) analysis code and `phase2_pilot.py:867-890`
   discarding query logits (`E115`), consolidated for owner approval in
   [owner_pre_freeze_decision_packet_20261208.md](../phase2/owner_pre_freeze_decision_packet_20261208.md).

The [bounded resolver](../phase2/cho51_p3_bounded_resolver_20261031.md) and [supplied-data codec](../phase2/cho51_p3_lossless_codec_implementation_20261101.md) retain their accepted scoped evidence. The [fixed probe](../phase2/cho51_p3_probe_implementation_20261101.md) remains source-reviewed but fresh Q is NOT ACCEPTED: six consumed attempts, latest32 method and three sharing passes followed by a later control deadline and incomplete final verification. Latest owned cleanup is established;8bf386d1 final caller,6f9c898c final caller/outer/bootstrap and131bc595 outer/bootstrap custody remain UNKNOWN. Historical [QD a1f12701](../phase2/cho51_p3_qd_execution_20261102.md) retains59/42 timing records,37.7609334s prefix,45.4523028s external return, final verification and owned closure, but overall INCOMPLETE_REFUSED for17/16 closeout accounting. No repair, retry or second QD is inferred. [SC1](../phase2/cho51_p3_sc1_implementation_20261102.md) and the [HB1 design](../phase2/cho51_p3_host_binding_design_20261102.md) remain frozen source/design predecessors;54 SC1 and10 QD methods,24 HB/40 SC/36 diagnostic scenarios remain unqualified. Complete-Q timing/output feasibility is NOT_ESTABLISHED.

Full Q probe32/100/384 and every control remain held; all guards remain. No original-package-path custody, continuation or debt discharge is established. All18,793 resolver rows,13,406 inventory occurrences,724 queues,1,782 frontiers,1,786 binding loads and3,972 effects remain open. Complete continuation is INFEASIBLE_UNDER_CURRENT_GUARDS: at least31,002 rows against24,000; conditional node/raw-byte findings retain scope. G2 is INCOMPLETE_REFUSED; candidate117/V34 and science remain unexecuted. Old failures stay consumed; documentation does not refresh P custody or census.

The [accepted v8 inventory](../phase2/cho51_p3_inventory_observation_20261029.md)
remains a 742-file current-byte observation with 19 passing tests. The 117
candidate tests and 34 successor controls remain unexecuted. Bootstrap004 stays
consumed, diagnostics005 held, custody UNRESOLVED and006 unadmitted. Scientific
cells remain 0/1020. The new scoped policy replacement takes effect only through
implementation-specific adoption; the full-restart claim remains unchanged.

No old failure is repaired by the scoped inventory. Its result is limited to
current bytes under retained handles; source/review/admission/caller joins and
572 preserved predecessors were checked independently.

The [3 November publication checkpoint](../phase2/cho51_push_checkpoint_20261103.md)
collects reviewed CM1-through-CM6/S140 and PC1 supplied source, whole-operation
and provider contracts, BD1 design and the updated project documentation.
A705-file inert packet preserves73,547,959 exact source/metadata bytes;12 active
pages are archived before the publication update. The containing commit becomes
the publication context after a successful push;05b3a88 is the predecessor.
Other live run evidence/runtime assets remain local. Publication adds no runtime
validation and does not change the identities or outcomes of frozen records.

## 7. What remains open (as of 8 December 2026)

1. **Owner sign-off on Decisions D1–D4 ([decision packet](../phase2/owner_pre_freeze_decision_packet_20261208.md)).**
   All three excluded-dev `subject_01` pilots (`E112`, `E116`, `E117`) and all three
   readiness audits (`E113`–`E115`) are complete. Pending owner decisions: D1 (commit
   audited upstream restore fix `E109` + resolve `core/run_record.py` contract-freeze
   drift), D2 (Cho2017 Deep Windows-260 vs Linux-260 vs frozen adoption), D3 (Phase 2 v2
   production upgrade across `E113`–`E115`: locked `fixed_preregistered_v2` single-fit
   recipes in `~31.8 GPU-hours`, cached `labram_linear`, sparse storage + `D:` headroom
   reclamation, canonical 51-target `df=50` evaluation and query-logit retention), and
   D4 (BD1/`H0` host track posture).
2. **Production Phase 2 v2 implementation (4-stage PR plan in `E113`–`E115`).**
   Implement and review the blueprint stages after D3 sign-off, resolving the 5 downstream
   blockers (`evaluation/` 51-target `df=50` support, 4-shot reuse, query-logit persistence
   in `phase2_pilot.py:867-890`, sparse restore/publication wiring, and `audit_phase2_protocol.py`
   `experiment_frozen=true` crash), then qualify end-to-end on excluded `subject_01`.
3. **Checkpoint-specific scientific eligibility & final named freeze.** An authenticated
   complete training-recording/cohort mapping resolving evaluation overlap (Decision Register
   Decisions 6–7) and the explicit signed freeze (`experiment_freeze_signed: true`) remain open.
4. **BD1/P3 real host authority & original-runtime gates (if D4 activates real-host track).**
   Offline supplied-data C11↔Python verification (`164/164`, `E110`) and held tests v8
   (`E106`) are complete, while `H0` remains `H0_NOT_ESTABLISHED`, `E1` `REFUSED_UNADMITTED`,
   `P` disabled, `0/40` BD1 design obligations qualified, `bootstrap004` `FAILED_UNRELEASED_CONSUMED`,
   `diagnostics005` held, `actual_restart_observed: false`, and full continuation infeasible
   under unchanged guards.
5. **Scientific results and analysis.** **`0/1,020`** accepted final scientific cells;
   `subject_03`–`subject_52` untouched; no paired LoRA advantage or study-wide conclusion yet.
6. **Wider research and interface evidence.** E1 checkpoint probes, wider
   methods/datasets/shots, E3 causal decoding and E4 hardware-reduction work
   remain separate. Useful live brain control is not established by transport
   demonstrations.

## 8. Historical evidence and current rules

Older reports retain earlier populations, pending states, failures and policy
bindings. The adopted population is 51 evaluation targets and 52 available
source subjects. Gate A remains the narrow retrospective acceptance, and the
exploratory margin is not a formal equivalence decision.

Current workflow requirements come from the active
[project execution policy](../PROJECT_EXECUTION_POLICY.md). Historical reports
remain evidence of their original scope and cannot override that policy or
certify a successor. In engineering reports, external closeout means verification
outside the test Job; it remains owned by this project.

The pre-update documentation is preserved in the
[history manifest](../history/project_focus_20261028/manifest.json). The
[project plan](PROJECT_PLAN.md) gives the route forward.
