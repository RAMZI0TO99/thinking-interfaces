# Owner-Signed Phase II Cho51 v2 Scientific Freeze Record

**Date:** 8 December 2026 (Asia/Riyadh, `19:33+03:00` owner sign-off)  
**Freeze Status:** `experiment_freeze_signed = true` (signed by project owner on dedicated frozen configs; historical `configs/phase2/protocol.toml` remains untouched at `experiment_frozen = false` for legacy-test continuity)  
**Scientific Mode & Gate A:** `scientific_mode = "exploratory"`, `gate_a_signed = false`  
**Completed Scientific Cells at Freeze Signing:** **`0 / 4,080`** (`0 / 1,020` at primary 5-shot; `subject_02`–`subject_52` have zero scientific cells executed under this freeze)

---

## 1. Verbatim Owner Sign-Off Decisions (`A1`–`A4`, 8 December 2026)

| Item | Decision Area | Recorded Owner Answer | Binding Effect |
| --- | --- | --- | --- |
| **A1** | Disk & Storage (`D:`) | `"i have freed some space so work what it"` | Work strictly within live external headroom (`24.215 GiB` free at sign-off / `24.027 GiB` at freeze write, `+4.0+ GiB` above the unchanged `20.0 GiB` hard disk floor). Do **not** delete `R1`–`R7` inside `D:\Aenv\pro3`; do **not** weaken the `20.0 GiB` floor. |
| **A2** | **D3** Scientific Scope, Decisions 6–7 & Freeze Sign-Off | `All 4 nested shots [1, 5, 10, 20] (4,080 cells, same ~31.8 GPU-hours via source reuse), disclose unverified pretraining overlap (Decisions 6-7), and sign experiment_freeze_signed = true` | Signs `experiment_freeze_signed = true` across all 51 adopted targets (`subject_02`–`subject_52`, `df = 50`) × 4 methods × 5 seeds × 4 nested shots `[1, 5, 10, 20]` = **`4,080` cells** (`1,020` single `fixed_preregistered_v2` source fits reused across all 4 shots). Primary confirmatory contrast remains 5-shot `labram_lora - labram_linear`; 1/10/20-shot contrasts and all non-primary method pairs are explicitly descriptive. Decisions 6–7 pretraining-overlap status is formally disclosed (Section 3). |
| **A3** | **D1** Local Git Commit & **D2** Cho2017 Deep Adoption | `Commit audited Phase II v2 + bounded-restore files/docs locally (explicit file list, excluding unrelated pre-existing edits) and adopt Cho2017 Deep Option A (Windows-260) + Option B (Linux-260) appendix` | **Local commit ONLY (no `git push`)** covering strictly the explicit audited Phase II bounded-restore (`E109`) + v2 (`E118`–`E120`) + freeze wiring/config/doc file list, leaving all pre-existing unrelated working-tree edits/deletions untouched. Closes Phase 1 Cho2017 Deep by adopting **Option A (Windows-260: `0.641296 ± 0.113351`, Rank 4/7)** for the canonical 1,820-record table plus **Option B (Linux-260: `0.637646 ± 0.113998`, Rank 4/7)** as a cross-OS numerical-sensitivity appendix, and pins a single Windows `.venv` RTX 4080 runtime for all Phase II scientific cells. |
| **A4** | **D4** Native BD1 / `H0` & P3 Track | `Keep BD1/P3 held at verified supplied-data milestone (164/164 cross-verified) and focus exclusively on Phase II science` | Holds BD1/P3 at its audited supplied-data milestone (`held_tests_v8` 7/7 C + 71/71 Py; `bd1_e1_cross_verify_v2` 164/164 bitwise identical on MSVC & Clang) while focusing execution exclusively on Phase II science; all BD1/`H0` non-claims remain verbatim in force. |

---

## 2. Cryptographic Input & Frozen Configuration Pins

Every Phase II Cho51 v2 scientific cell must bind to these exact file and canonical-config SHA-256 digests:

| Artifact | File SHA-256 | Canonical `config_digest` / Notes |
| --- | --- | --- |
| [configs/phase2/protocol_cho51_v2_frozen.toml](../../configs/phase2/protocol_cho51_v2_frozen.toml) | `528c5230f763ee3ed720da1b0c28ceebd5285bdecdf16f1e4becf6ceff398790` | `fb08b540cc1927fdd51527e5394c1acaba07df6c385c209a2be14dfdb298ddab` (`experiment_frozen = true`, `fixed_preregistered_v2`, shots `[1, 5, 10, 20]`) |
| [configs/phase2/methods_cho51_v2_frozen.toml](../../configs/phase2/methods_cho51_v2_frozen.toml) | `d62c3515e314d9d00f2a3de1190965e7c8b1e3fbc5f2be7c8bdb077afb17917d` | `1426067a127a9cf7a8369d83f1f8f45e36ef4e56d09c521a232ad092f35e0ba4` (4/4 exact parity with E120 qualified recipes) |
| [configs/phase2/analysis_cho51_v2_frozen.toml](../../configs/phase2/analysis_cho51_v2_frozen.toml) | `1d50cdc1b409e22d7c6ed2f3c86585098428012a0ecc92ae9db53d40777ce44a` | `d1991a546a34194308f4bc901479b5d829bb7c5f45e12f65a2702fde345b1dfc` (51 targets, `df = 50`, empty secondary superiority family) |
| [configs/base.toml](../../configs/base.toml) | `02c8e3011abfcafe170f791ec688c791b2187d8e547dd3b2655bae2b5eedf2c4` | Unchanged repo machine floors: `20.0 GiB` free disk (`minimum_free_gb = 20`) & `8,192 MiB` total GPU VRAM (`minimum_gpu_vram_mib = 8192`) |
| [configs/benchmark.toml](../../configs/benchmark.toml) | `2dba370f37039cbee73726c407b7377ad9933385a1acab30f21cceca7bd369b5` | Frozen Phase 1 Cho2017 Profile A artifact threshold (`0.005895795032848071 V`) |
| [configs/phase2/cho_profile_b_60hz.toml](../../configs/phase2/cho_profile_b_60hz.toml) | `6a3d5b9afca7bc0b82532276df1ef8f0a14db85da0eb609b5176ac967d04afb3` | Locked Cho2017 60 Hz Profile B variant |
| [configs/phase2/selection_ceiling.toml](../../configs/phase2/selection_ceiling.toml) | `a7db3ba233c71ff73c5599baa2f48ffb7616deb1c239b7bbfc41b6ac8e466548` | `maximum_gradient_steps = 5253` |
| [configs/phase2/forward_parity.toml](../../configs/phase2/forward_parity.toml) | `c4fb40c5ad5ff8ec91e63b5c954d2ef6a15c9d164171991891536c8a7630ff3e` | Pinned LaBraM backbone architecture config |
| [configs/labram_checkpoint_audit.toml](../../configs/labram_checkpoint_audit.toml) | `4e4ed7e3ce72e5c54dd5b5808391254c32833506de65617508ec51d9f526edbb` | Pinned safe converted LaBraM checkpoint (`.cache/huggingface/hub/models--braindecode--labram-pretrained/snapshots/0563b6c626e7b40d9a36653b763715db94d945d7/model.safetensors`, SHA-256 `53b752edb366fd6395dd3cb7d63ae3e1e16aabed040aa0901d64ef32e8f444f8`) |
| [runs/phase2/cho_60hz_subject01_checks/20260923_bounded/cohort_audit.json](../../runs/phase2/cho_60hz_subject01_checks/20260923_bounded/cohort_audit.json) | `4c6bc85467c94908385f47762a67c0f2703eb87332573d4df1139b441b30b57d` | Complete 52-subject Cho2017 Profile B 60 Hz cohort audit |
| [runs/equivalence_margin_freeze.json](../../runs/equivalence_margin_freeze.json) | `abe6d03492697297d8023b42630bde10fe7d0c704e0625ba824412eaefe90e0c` | Exploratory planning margin `0.05202907926797159` |
| [configs/phase2/protocol.toml](../../configs/phase2/protocol.toml) *(historical, untouched)* | `d8b56cdb28c7cbf3999e9fc65f089535930bff23373ddf46b903695cf095fa95` | Preserved untouched (`experiment_frozen = false`) for legacy-test continuity |

### Locked `method_configuration` Digests (4/4 Bit-Exact Match with Qualified `E120` Run)

| Method | Locked Candidate | Weights Format | `method_configuration` SHA-256 | Source Steps / Fit |
| --- | --- | --- | --- | ---: |
| `eegnet` | `eegnet_v2_e10_ls01` | `full_v1` | `fc1f00ba847832a57ff329ccf7fd6553ae63c1377bf50671c599b1aa2e34a6fa` | `~3,230` (10 ep, `bs=32`) |
| `labram_linear` | `labram_linear_cached_e5_ls01` | `sparse_frozen_init_v2` | `284ca22c971baabcfa1a81a3ef65b3589ab4671f9507688f2c4c52998fe589d0` | `~1,615` (5 ep cached, `bs=32`) |
| `labram_lora` | `labram_lora_qkv12_e5_d0_ls01` | `sparse_frozen_init_v2` | `1cdf0ee60842587149cab9f144d5afc35ed775fdd7c885c7b1e282fd36f2a51c` | `~1,615` (5 ep LoRA+ 4×, `bs=32`) |
| `labram_full` | `labram_full_llrd_e3_d0_ls01` | `full_v1` | `ada7976decdc43de1414f8a0f15a838218e6c908ea71406184f7150ea941f447` | `~969` (3 ep LLRD `0.65`, `bs=32`) |

---

## 3. Decisions 6–7 Checkpoint Pretraining-Overlap Disclosure (Mandatory)

Per owner authorization (`A2`) and the Decision Register:
- The external LaBraM checkpoint (`checkpoints/labram-base.pth`, safely converted to `.cache/huggingface/hub/models--braindecode--labram-pretrained/snapshots/0563b6c626e7b40d9a36653b763715db94d945d7/model.safetensors`, SHA-256 `53b752edb366fd6395dd3cb7d63ae3e1e16aabed040aa0901d64ef32e8f444f8`, pinned in [configs/labram_checkpoint_audit.toml](../../configs/labram_checkpoint_audit.toml)) was pretrained upstream on multiple EEG corpora.
- **Pretraining overlap with Cho2017 and BCI Competition IV 2a is UNVERIFIED** (no upstream subject-level exclusion proof exists), and **PhysioNet MMIDB is known to be included in LaBraM pretraining**.
- Accordingly, **no pretraining-independence claim is made** for Cho2017 results. Within-backbone contrasts (`labram_lora - labram_linear`, `labram_lora - labram_full`, `labram_full - labram_linear`) share the identical pretrained LaBraM checkpoint (`model.safetensors`, `53b752ed...`), while comparisons against from-scratch `eegnet` (`labram_lora - eegnet`, `eegnet - labram_linear`) remain explicitly descriptive and carry this pretraining-overlap disclosure on every scientific table and report.

---

## 4. Guarded Method-Ordered Tranche Plan (Within Unchanged `20.0 GiB` Disk Floor)

All scientific outputs write exclusively to isolated `runs/phase2/cho51_v2_scientific_20261208/` (`store/` + `recorder/` + `progress.json` + `scientific_results.csv`, `write_legacy_evidence_copy = false`), leaving default `runs/phase2/{selected_sources,selection_evidence,recorder}` untouched:

| Tranche | Method | Source Fits | Evaluated Cells (`[1, 5, 10, 20]`) | Est. Wall Time | Est. Disk Footprint | Guard Behavior |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **T1** | `labram_linear` | `255` | `1,020` | `~0.3–0.5 h` | `~0.11 GiB` | Fits comfortably inside `+4.0 GiB` headroom |
| **T2** | `eegnet` | `255` | `1,020` | `~6.3 h` | `~0.04 GiB` | Fits comfortably inside `+4.0 GiB` headroom |
| **T3** | `labram_lora` | `255` | `1,020` | `~15.6 h` | `~0.20 GiB` | Completes 100% of primary confirmatory contrast (`labram_lora - labram_linear`) + `eegnet` anchor using `~0.35 GiB` total |
| **T4** | `labram_full` | `255` | `1,020` | `~13.3 h` | `~5.53 GiB` | Advances fit-by-fit natively on `D:` and pauses cleanly/resumably before crossing the unchanged `20.0 GiB` floor (`~160–170/255` fits fit in current `24.0 GiB` free; remaining fits resume seamlessly once `~1.8 GiB` additional space is freed or offloaded by owner) |

**Unchanged Repo Machine Guards & Stricter Scientific Launcher Pre-Fit Policy:**
- **Unchanged repo hard guards:** `D:` free disk `>= 20.0 GiB` (`configs/base.toml`: `minimum_free_gb = 20`); total GPU VRAM `>= 8,192 MiB` (`configs/base.toml`: `minimum_gpu_vram_mib = 8192`); available host RAM `>= 4.0 GiB` (`evaluation/phase2_pilot.py`); GPU thermal pause at `80 °C` / resume at `<= 76 °C` (`configs/runtime_limits.toml`); `>= 1.0 GiB` free VRAM headroom (`adaptation/source_checkpoint.py`).
- **Additional stricter scientific launcher pre-fit gates (before starting each fit):** free GPU VRAM `>= 6,144 MiB` on RTX 4080 (`cuda:0`, deterministic cuDNN, `TF32=False`, `CUBLAS_WORKSPACE_CONFIG=:4096:8`), GPU temperature `<= 80 °C`, available host RAM `>= 4.0 GiB`, and `D:` free disk `>= 20.0 GiB` plus per-method projected write margin so `labram_full` pauses cleanly before reaching the `20.0 GiB` floor.

---

## 5. Preserved Non-Claims & Scope Boundaries

- `scientific_mode = "exploratory"`, `gate_a_signed = false`, **`0 / 4,080`** scientific cells executed at freeze signing.
- Excluded dev subject `subject_01` is retained as a training source only and is **permanently excluded** as an outer evaluation target (`CHO51_TARGET_SUBJECTS = subject_02..subject_52`).
- Native BD1 / `H0` & P3 remain held at verified supplied-data milestone: `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004 FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, `0/40` native BD1 design obligations qualified.
- Frozen evidence (`9/9` hashes), Docker archive, raw data, weights, `runs/benchmark/`, `runs/benchmark_table.csv`, historical `configs/phase2/{protocol,methods,analysis}.toml`, and default Phase II stores remain untouched.
