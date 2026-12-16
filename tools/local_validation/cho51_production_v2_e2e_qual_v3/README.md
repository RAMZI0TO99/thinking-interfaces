# Cho2017 Production Phase II v2 End-to-End Qualification (`subject_01` Excluded Dev, v3)

Engineering qualification package exercising the real production Phase II v2 Cho2017 pipeline
end-to-end strictly on the permanently excluded development target (`subject_01`, seed `11`,
5-shot) across all four methods (`eegnet`, `labram_linear`, `labram_lora`, `labram_full`).

## Scope & Safety Boundaries

- **Target lock:** Strictly `subject_01` (permanently excluded development target under the
  13 October 2026 51-target amendment). `subject_02`–`subject_52` are **never** evaluated as
  outer targets (`prepare_cho51_route` is verified read-only for 1,020-plan/52-catalog parity).
- **Isolated storage:** Writes exclusively into dedicated `runs/phase2/qual_v2_e2e_20261208_v2/`
  (isolated `SelectedSourceStore` + isolated `CaseRecorder`, `write_legacy_evidence_copy=False`,
  `< 30 MiB` total footprint) and coordination summary directory
  `runs/coordination/cho51_production_v2_e2e_qual_20261208_v2/`.
- **Zero default-store mutation:** Snapshots and asserts zero mutation of
  `runs/phase2/selected_sources/`, `runs/phase2/selection_evidence/`, `runs/phase2/recorder/`,
  11-root `__pycache__/*.pyc`, and `capture_source(root)` provenance.
- **What is verified live on RTX 4080:**
  1. Real `ProductionChoCaseRunner` (`selection_policy='fixed_preregistered_v2'`,
     `source_device='cuda:0'`, `operator_compute_admitted=True`, `write_legacy_evidence_copy=False`,
     `weights_format_by_method={'eegnet': 'full_v1', 'labram_linear': 'sparse_frozen_init_v2',
     'labram_lora': 'sparse_frozen_init_v2', 'labram_full': 'full_v1'}`).
  2. Real `TargetCaseExecutor` + `CaseRecorder` persistence including additive `ece_10bin`,
     `cohen_kappa`, `pred_class_counts`, and `single_class_collapsed`.
  3. Real `verify_cho_recorded_selection_files` + `verify_cho_selected_manifest_files(...,
     store_root=isolated_store.output)` + `witness.verify_stable()`.
  4. Real `restore_cho_selected_source(..., store=isolated_store, allow_sparse=True)` proving
     bit-exact `model_state_sha256` reconstruction from sparse/full safetensors and exact
     restored-adapter cell-level metric parity (`confusion_matrix`, `balanced_accuracy`,
     `pred_class_counts`, `single_class_collapsed`, `ece_10bin`, `cohen_kappa`) over all 160
     `subject_01` query trials.
  5. Real `summarize_cell_calibration_and_collapse` (`evaluation.phase2_cho51_analysis`) across all
     4 persisted cells and exact on-disk storage footprint verification (`< 30 MiB`).

## Explicit Non-Claims

`engineering_only: true`, `scientific_evaluation: false`, `experiment_freeze_signed: false`,
`0/1,020` accepted final scientific cells, `H0_NOT_ESTABLISHED`, `E1 REFUSED_UNADMITTED`,
`P disabled`, `bootstrap004 FAILED_UNRELEASED_CONSUMED`, `diagnostics005` unactivated,
`actual_restart_observed: false`, `0/40` native BD1 design obligations qualified.
