# Phase 2 Storage & Capacity Audit (Read-Only, Byte-Grounded)

**Date:** 8 December 2026 (Asia/Riyadh)  
**Mode:** Strictly read-only audit on checkout `4cb036c9a740fb0d6401d19d3fd378243bf73fde` / `source_sha256=ced15bee257116d82467967a43d9ebce10e3fd5a07f3ab57046edb0d2debbd7a` (zero files deleted, moved, or modified; `runs/coordination/cho51_prefreeze_regularization_ablation_20261208_v2/` completed & audited as `E116` adding `~0.6 MiB`, and Pilot #3 `cho51_prefreeze_labram_nodrop_ablation_20261208_v1/` completed & audited as `E117` adding `~0.45 MiB`, zero checkpoints).  
**Related Docs:** [owner_pre_freeze_decision_packet_20261208.md](owner_pre_freeze_decision_packet_20261208.md), [phase2_production_upgrade_blueprint_20261208.md](phase2_production_upgrade_blueprint_20261208.md).  
**Explicit Non-Claims:** `engineering_only: true`, `scientific_evaluation: false`, `experiment_freeze_signed: false`, **0/1,020** accepted final scientific cells, `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`, `P disabled`, `bootstrap004` `FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated, `actual_restart_observed: false`, **0/40** native BD1 design obligations qualified.

---

## Executive Snapshot (`D:` Live Capacity vs Hard 20.0 GiB Floor)

| Metric | Exact Bytes | GiB (Binary, $2^{30}$) | Share / Status |
| --- | ---: | ---: | --- |
| **`D:` Total Capacity** | `478,707,445,760` | `445.8311 GiB` | `100.00%` |
| **`D:` Used Space** | `455,624,970,240` | `424.3338 GiB` | `95.18%` of drive |
| **`D:` Live Free Space** *(audit snapshot)* | `23,082,475,520` | **`21.4972 GiB`** | `4.82%` of drive |
| **Hard Project Disk Floor** | `21,474,836,480` | **`20.0000 GiB`** | Hard-enforced; cannot be weakened |
| **Live Usable Headroom Above Floor** | `1,607,639,040` | **`1.4972 GiB`** (`1,533.16 MiB`) | Halts immediately on breach |
| **`D:\Aenv\pro3` Total** *(excl. active ablation)* | `43,669,380,929` | **`40.6703 GiB`** | **`9.58%`** of `D:` used |
| **Used on `D:` OUTSIDE `D:\Aenv\pro3`** | `411,955,589,311` | **`383.6635 GiB`** | **`90.42%`** of `D:` used |

---

## 1. Exact Disk Footprint Breakdown of `D:\Aenv\pro3`

### 1A. Top-Level Directory Inventory

| Entry (`D:\Aenv\pro3\...`) | Exact Bytes | GiB | Files | Notes |
| --- | ---: | ---: | ---: | --- |
| `data/` | `19,765,855,700` | `18.4084` | `1,101` | Protected raw (`11.4719 GiB`) + processed (`6.9364 GiB`) |
| `runs/` *(excl. active ablation)* | `19,618,081,176` | `18.2708` | `166,805` | `coordination` `7.94 GiB`, `migration_export` `4.48 GiB`, `phase2` `3.57 GiB`, `moabb_reference` `1.92 GiB` |
| `.venv/` | `3,445,584,309` | `3.2090` | `34,256` | Active Windows Python 3.12 + PyTorch CUDA runtime |
| `evidence/` | `535,537,743` | `0.4988` | `6,451` | Frozen / archived evidence packets |
| `checkpoints/` | `102,124,650` | `0.0951` | `210` | `labram-base.pth` (`92.14 MiB`) + Gate A EEGNet weights |
| `.git/` | `75,819,293` | `0.0706` | `5,819` | Git repository object store |
| `docs/` | `41,310,763` | `0.0385` | `1,557` | Documentation & design/contract archives |
| `tools/` | `36,460,059` | `0.0340` | `1,699` | Local validation packages & C11/Python runners |
| `.cache/` | `24,510,081` | `0.0228` | `14` | Pinned HF `labram-pretrained/model.safetensors` (`22.22 MiB`) |
| `tmp/` | `20,725,248` | `0.0193` | `1,742` | `Provenance Windows checkout 001` (`19.77 MiB`) + 5 empty dirs |
| `tests/`, `evaluation/`, `scripts/`, `adaptation/`, root files, other dirs | `3,371,507` | `0.0031` | `461` | Source, configs, tests, docs |
| **Total `D:\Aenv\pro3`** *(excl. active ablation)* | **`43,669,380,929`** | **`40.6703`** | **`220,115`** | **`9.58%`** of `D:` used space |

### 1B. Exact Disk-Floor Enforcement Sites

| File & Exact Lines | Enforcement Mechanism | Behavior on Breach |
| --- | --- | --- |
| [configs/base.toml](../../configs/base.toml) (L10) | `[storage] minimum_free_gb = 20` | Authoritative config floor (`20 GiB`) |
| [evaluation/phase2_supervision_primitives.py](../../evaluation/phase2_supervision_primitives.py) (L148–159, 188, 415–416, 610–694) | `ResourceFloor(disk_bytes=20*GIB, ram_bytes=4*GIB)`; raises `ValueError("Phase II live floors cannot be weakened")` if `< 20 GiB`. Polled every `0.1s` via `shutil.disk_usage(root).free` | Hard-kills entire Windows Job Object (`reason="disk_floor"`). **Independent of `base.toml`.** |
| [evaluation/phase2_selected_source_store.py](../../evaluation/phase2_selected_source_store.py) (L261–268, 801–815) | `_storage_guard(root, pending)` under `.selected-source-publication.lock` | Raises `RuntimeError("selected source publication would cross the project disk floor")` |
| [evaluation/phase2_pilot.py](../../evaluation/phase2_pilot.py) (L79–136, 695–729) & [evaluation/phase2_cho_sweep.py](../../evaluation/phase2_cho_sweep.py) (L325–462) | `machine_snapshot()` / `compute_admission()` before & after every sweep case | Sets `storage_ok=False`, halts entire sweep cleanly |
| `evaluation/phase2_case_transaction.py` (L283–426), `phase2_cho_execution.py` (L302–304, 781), `phase2_cho_analysis_preparation.py` (L124) | All instantiate `ResourceFloor()` (`>= 20 GiB`) | Fail closed before launch or commit |

---

## 2. Exact Projected Disk Footprint of the Full Scientific Study

- **`51` targets (`subject_02`–`subject_52`) × `5` seeds (`11, 23, 37, 53, 71`) = `255` `(target, seed)` pairs per method (`1,020` distinct source fits across `4` methods).**
- Adopted 5-shot first tranche = **`1,020` cells**; full 4-shot nested matrix (`[1, 5, 10, 20]`) = **`4,080` cells** (reusing the same `1,020` source fits — differs by only **`52.75 MiB` = `0.0515 GiB`** in `recorder/`).

### 2A. Measured Per-`(target, seed)` Artifact Sizes (`safetensors` + JSON)

| Method | `full_v1` Weights | `sparse_frozen_init_v2` Weights | Manifest (`full` / `sparse`) | `255`-Pair Weights (`sparse_v2` where valid) |
| --- | ---: | ---: | ---: | ---: |
| `eegnet` | `12,664 B` (`12.4 KiB`) | *Must use `full_v1` (`train_bn=True` mutates BN buffers)* | `3.3 KiB` / — | **`3.08 MiB`** (`0.0030 GiB`) |
| `labram_linear` | `23,294,624 B` (`22.22 MiB`) | **`1,752 B`** (`1.71 KiB`, `2` head tensors) | `19.0 KiB` / `26.7 KiB` | **`0.43 MiB`** (`0.0004 GiB`) |
| `labram_lora` *(upgraded `12-blk r=8`)* | `23,605,208 B` (`22.51 MiB`) | **`311,952 B`** (`304.6 KiB`, `26` tensors) | `21.7 KiB` / `32.7 KiB` | **`75.86 MiB`** (`0.0741 GiB`) |
| `labram_full` | **`23,294,624 B`** (`22.22 MiB`, `223` tensors) | *Same as `full_v1`* | `19.0 KiB` / — | **`5.5322 GiB`** (`5,664.96 MiB`) |
| `labram_partial4` *(`blocks.8..11` + `head`)* | `23,294,624 B` (`22.22 MiB`) | **`7,728,064 B`** (`7.37 MiB`, `70` tensors) | `19.0 KiB` / `29.0 KiB` | **`1.8353 GiB`** (saves `3.6969 GiB` vs full) |

**Two critical Stage 3 storage-wiring findings:**
1. [evaluation/phase2_cho_publication_gate.py](../../evaluation/phase2_cho_publication_gate.py) (L171) asserts `publication.weights_format == "full_v1"`, and [evaluation/phase2_selected_source_store.py](../../evaluation/phase2_selected_source_store.py) (L498, `preflight_full_weights`) refuses `"sparse_frozen_init_v2"`. Stage 3 must wire `sparse_frozen_init_v2` through publication and restore for `labram_linear` & `labram_lora` (and extend `_sparse_mask` at L313 if Option S3 `labram_partial4` is adopted).
2. [evaluation/phase2_cho_sweep.py](../../evaluation/phase2_cho_sweep.py) (L704–706) writes `runs/phase2/selection_evidence/<sha>.json` **and** `SelectedSourceStore.publish()` writes a duplicate copy into `runs/phase2/selected_sources/evidence/<sha>.json` (`2×` bloat). Stage 3 should eliminate dual-write duplication and emit epoch-summary rows (`0.3045 GiB` across all `1,020` fits vs `27.45 / 54.91 GiB` for legacy 51-fold canonical JSON!).

### 2B. Complete Study Disk Projections (Options S1, S2, S3 vs Live `1.4972 GiB` Headroom)

Assumes Stage 3 storage contract (`fixed_preregistered_v2` epoch-summary + `1×` single-copy evidence + `sparse_frozen_init_v2` for `labram_linear`/`labram_lora` + `full_v1` `eegnet` + all `4,080` evaluation cells across `[1, 5, 10, 20]` shots):

| Storage Option | Weights (`255×4`) | Manifests | Evidence (`1×` v2) | Recorder (`4,080` cells) | **Total on `D:`** *(Peak / Final)* | **vs `1.4972 GiB` Live Headroom** |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| **Option S1** *(Keep all 255 `labram_full` `.safetensors` on `D:`)* | `5.6097 GiB` | `0.0199 GiB` | `0.3045 GiB` | `0.0682 GiB` | **`6.0023 GiB`** *(`5.9508 GiB` 5-shot)* | **DEFICIT `+4.5051 GiB`** — requires `>= 4.51 GiB` reclaimed before run |
| **Option S2** *(Verify-and-offload `labram_full` `.safetensors` off `D:` after audited eval; keep sparse `eegnet`/`linear`/`lora` + all manifests/evidence/recorder JSONs on `D:`)* | Final: `0.0775 GiB`<br>Peak (1 active): `0.0992 GiB`<br>Peak (5-seed): `0.1860 GiB` | `0.0199 GiB` | `0.3045 GiB` | `0.0682 GiB` | **Final: `0.4701 GiB`**<br>**Peak (1): `0.4918 GiB`**<br>**Peak (5-seed): `0.5786 GiB`** | **FITS TODAY with `1.0054 GiB` peak margin** |
| **Option S3** *(Adopt `labram_partial4` sparse `blocks.8..11` + `head` on `D:`)* | `1.9128 GiB` | `0.0223 GiB` | `0.3034 GiB` | `0.0682 GiB` | **`2.3068 GiB`** *(`2.2553 GiB` 5-shot)* | **DEFICIT `+0.8095 GiB`** — requires `>= 0.81 GiB` reclaimed |
| *Legacy Contrast (`full_v1` all 4 + 51-fold canonical JSON)* | `16.6733 GiB` | `0.0153 GiB` | `27.4529 GiB` (`1×`) / `54.9058 GiB` (`2×`) | `0.0167 GiB` (`1,020` cells) | **`44.1582` / `71.6111 GiB`** | **Impossible on `D:`** |

---

## 3. Owner-Approvable Disk Reclamation Inventory (Read-Only — Zero Deletions Performed)

| Priority | Exact Path Inside `D:\Aenv\pro3\` | Exact Bytes | GiB | Custody / Safety Notes |
| --- | --- | ---: | ---: | --- |
| **R1 (Duplicate tarball)** | `runs\migration_export\release_assets\` *(58 split chunks)* **or entire** `runs\migration_export\` | `2,407,031,049` / `4,814,062,098` | **`2.2417`** / **`4.4834`** | Exact byte-for-byte duplicate of `history-20261012-v2.tar.gz`; not in `evidence/` or frozen hashes. Removing duplicate `release_assets\` alone unlocks Option S3. |
| **R2 (Ephemeral pytest scratch)** | `runs\coordination\cho51_recorder_qualification_20261015_v1\validation_{002,003}\pytest-temp\` (+ `cho51_selection_qualification_20261015_v1\...\pytest-temp\`) | `860,271,785` | **`0.8012`** | `49,291+` temporary pytest scratch files; review/pin JSONs outside `pytest-temp\` stay untouched. |
| **R3 (Phase 1 secondary venv)** | `runs\moabb_reference\environment\` *(keep JSON audit dirs)* | `2,040,825,731` | **`1.9007`** | Reconstructible Aug 31 TF/MOABB venv (`_pywrap_tensorflow_internal.pyd` = `929 MiB`); keeps all `~21 MiB` result/audit JSONs untouched. |
| **R4 (Stale mypy caches)** | `runs\phase2\type_validation\pro3_types_20261003_{003,004,005}\mypy-cache\` *(keep `receipt.json`)* | `145,796,366` | **`0.1358`** | Old Oct 3 SQLite `.db`/`.db-wal` cache blobs. |
| **R5 (Archive/offload synthetic `.npz` fixtures)** | `fixture\data\` subdirs inside 5 Oct 15 coordination dirs (`cho51_source_fold_20261015_v1`, `cho51_complete_eegnet_20261015_{v2,v3,v4}`, `cho51_linear_lineage_20261015_v2`) | `5,899,450,024` | **`5.4943`** | `832` duplicated fabricated `.npz` test-fixture files; archive off `D:` if preserving Oct census, keeping all closeout/review JSONs intact. |
| **R6 (Archive/offload step-50 test blobs)** | `runs\phase2\gpu_checkpoint_checks\20260919_step50\{full,lora}_checkpoints\*.safetensors` *(keep `receipt.json`)* | `2,331,286,000` | **`2.1712`** | `100` Sept 19 step-50 test `.safetensors` blobs; archive off `D:` only with explicit owner approval. |
| **R7 (Minor scratch)** | `tmp\Provenance Windows checkout 001\` + 5 empty `tmp\` dirs | `20,725,248` | `0.0193` | Temporary checkout copy. |
| **Safe Immediate Clean (`R1[dupl]+R2+R3+R4+R7`)** | — | **`5,474,650,179`** | **`5.0987 GiB`** | Lifts headroom from `1.50 GiB` -> **`6.60 GiB`** (unlocks S2, S3, and S1!) |
| **Full Clean + Offload (`R1[all]+R2..R7`)** | — | **`16,112,417,252`** | **`15.0059 GiB`** | Lifts headroom from `1.50 GiB` -> **`16.50 GiB`** (`36.50 GiB` free on `D:`) |

- **Drive-level note:** **`383.6635 GiB` (`90.42%` of `D:` used space)** resides **outside `D:\Aenv\pro3`** — clearing or offloading even `10–20 GiB` outside `pro3` resolves `D:` pressure with zero impact on any repository file.
- **Explicitly protected (DO NOT DELETE):** `data/` (`18.41 GiB`), `checkpoints/` (`0.10 GiB`), `.cache/huggingface/` (`0.02 GiB`), `evidence/` (`0.50 GiB`), `runs/benchmark/` & `runs/benchmark_table.csv`, `runs/local_runtimes/git_49b1f44d...` (E48), all `20` accepted `subject_02` stores + `2` consumed v1 stores (`0.93 GiB`), all review/audit dirs, `.venv/`, and `.git/`.
