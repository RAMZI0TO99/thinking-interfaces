"""GPU worker executing real production Phase II v2 Cho2017 E2E qualification on subject_01 (v3).

Runs strictly on the permanently excluded development target subject_01 (seed 11, 5-shot)
through ProductionChoCaseRunner, TargetCaseExecutor, isolated SelectedSourceStore, and
isolated CaseRecorder. Never evaluates subject_02..subject_52 as outer targets.
"""

from __future__ import annotations

import argparse
import csv
import gc
import hashlib
import json
import os
import sys
import time
from dataclasses import asdict
from datetime import UTC, datetime
from fractions import Fraction
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

_ROOT = Path(__file__).resolve().parents[3]
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))
_PKG = Path(__file__).resolve().parent
if str(_PKG) not in sys.path:
    sys.path.insert(0, str(_PKG))

import psutil  # type: ignore[import-untyped]  # noqa: E402
import torch  # noqa: E402
from braindecode.models import Labram  # type: ignore[import-untyped]  # noqa: E402
from recipes import (  # noqa: E402
    EXCLUDED_DEV_TARGET,
    EXPLICIT_NON_CLAIMS,
    QUAL_METHODS,
    QUAL_SEED,
    QUAL_SHOTS,
    WEIGHTS_FORMATS,
    assert_excluded_dev_target,
    build_v2_method_configs,
)
from safetensors.torch import load as safetensors_load  # noqa: E402

from core.config import config_digest, load_toml  # noqa: E402
from core.provenance import capture_source  # noqa: E402
from encoder.labram import LaBraMClassifier, configure_pretrained_sequence  # noqa: E402
from evaluation.labram_parity import state_digest  # noqa: E402
from evaluation.phase2_cell_aggregation_bridge import PinnedCaseCell  # noqa: E402
from evaluation.phase2_cho51_analysis import (  # noqa: E402
    CHO51_TARGET_SUBJECTS,
    summarize_cell_calibration_and_collapse,
)
from evaluation.phase2_cho_case_inputs import (  # noqa: E402
    ChoCaseInputPins,
    prepare_cho51_route,
    prepare_cho_first_tranche,
)
from evaluation.phase2_cho_selected_manifest_bridge import (  # noqa: E402
    verify_cho_selected_manifest_files,
)
from evaluation.phase2_cho_selection_file_bridge import (  # noqa: E402
    verify_cho_recorded_selection_files,
)
from evaluation.phase2_cho_source_restore import (  # noqa: E402
    prepare_cho_source_restore,
    restore_cho_selected_source,
    verify_cho_selected_source_state,
)
from evaluation.phase2_cho_sweep import ProductionChoCaseRunner  # noqa: E402
from evaluation.phase2_pilot import (  # noqa: E402
    TargetCaseExecutor,
    _calibration_metrics,
    compute_admission,
)
from evaluation.phase2_profile_binding import CHO_CHANNELS, CHO_CLASSES  # noqa: E402
from evaluation.phase2_protocol import selection_gradient_ceiling  # noqa: E402
from evaluation.phase2_records import CellIdentity, verify_envelope  # noqa: E402
from evaluation.phase2_runner import CaseRecorder, method_configuration  # noqa: E402
from evaluation.phase2_selected_source_store import SelectedSourceStore  # noqa: E402
from evaluation.phase2_subject_aggregation import ExpectedCell  # noqa: E402

_UPSTREAM_CHO_PINS = ChoCaseInputPins(
    protocol_config_sha256="d8b56cdb28c7cbf3999e9fc65f089535930bff23373ddf46b903695cf095fa95",
    threshold_config_sha256="2dba370f37039cbee73726c407b7377ad9933385a1acab30f21cceca7bd369b5",
    variant_config_sha256="6a3d5b9afca7bc0b82532276df1ef8f0a14db85da0eb609b5176ac967d04afb3",
    cohort_audit_sha256="4c6bc85467c94908385f47762a67c0f2703eb87332573d4df1139b441b30b57d",
)
_MAX_ISOLATED_BYTES = 30 * 1024 * 1024
_EXPECTED_QUERY_COUNT = 160
_STATE_WITNESS_RAM_GIB = 6.5


def _load_pinned_labram_template(root: Path, seed: int) -> LaBraMClassifier:
    parity_doc: dict[str, Any] = load_toml(root / "configs/phase2/forward_parity.toml")
    ckpt_doc: dict[str, Any] = load_toml(root / "configs/labram_checkpoint_audit.toml")
    parity: dict[str, Any] = parity_doc["parity"]
    ckpt: dict[str, Any] = ckpt_doc["safe_conversion"]
    cfg_path = root / str(parity["model_config"])
    wt_path = root / str(ckpt["path"])
    cfg_bytes = cfg_path.read_bytes()
    wt_bytes = wt_path.read_bytes()
    if hashlib.sha256(cfg_bytes).hexdigest() != str(parity["model_config_sha256"]):
        raise ValueError("pinned LaBraM backbone config digest differs")
    if hashlib.sha256(wt_bytes).hexdigest() != str(ckpt["sha256"]):
        raise ValueError("pinned LaBraM baseline weights digest differs")
    settings = json.loads(cfg_bytes.decode("utf-8"))
    settings.pop("braindecode_version", None)
    backbone = Labram(**settings)
    backbone.load_state_dict(safetensors_load(wt_bytes), strict=True)
    del wt_bytes
    configure_pretrained_sequence(backbone, samples=800)
    with torch.random.fork_rng(devices=[]):
        torch.random.set_rng_state(
            torch.Generator(device="cpu").manual_seed(seed).get_state()
        )
        template = LaBraMClassifier(
            backbone, classes=len(CHO_CLASSES), channel_names=CHO_CHANNELS,
        ).cpu().float().eval()
    return template


def _tree_bytes(path: Path) -> int:
    total = 0
    if not path.exists():
        return 0
    for entry in path.rglob("*"):
        if entry.is_file():
            total += entry.stat().st_size
    return total


def _confusion_and_ba(
    targets: torch.Tensor, scores: torch.Tensor
) -> tuple[list[list[int]], list[int]]:
    classes = int(scores.shape[1])
    preds = scores.argmax(dim=1).cpu().numpy()
    truth = targets.cpu().numpy()
    cm = [[0 for _ in range(classes)] for _ in range(classes)]
    for t_val, p_val in zip(truth.tolist(), preds.tolist(), strict=True):
        cm[int(t_val)][int(p_val)] += 1
    ba = sum(
        (Fraction(cm[c][c], sum(cm[c])) for c in range(classes)),
        start=Fraction(),
    ) / classes
    return cm, [ba.numerator, ba.denominator]


def _run_qualification(root: Path, isolated_dir: Path, worker_out: Path) -> dict[str, Any]:
    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU is required for production v2 E2E qualification")
    torch.cuda.init()  # type: ignore[no-untyped-call]
    torch.cuda.set_device(0)
    if os.environ.get("CUBLAS_WORKSPACE_CONFIG") != ":4096:8":
        raise RuntimeError("CUBLAS_WORKSPACE_CONFIG=:4096:8 must be set before worker start")
    isolated_dir = isolated_dir.resolve()
    if isolated_dir.exists():
        raise ValueError(f"isolated qualification directory already exists: {isolated_dir}")
    if not isolated_dir.is_relative_to((root / "runs/phase2").resolve()):
        raise ValueError("isolated qualification directory must stay inside runs/phase2")

    started = time.perf_counter()
    source_prov = capture_source(root)
    route = prepare_cho_first_tranche(root, pins=_UPSTREAM_CHO_PINS)

    # Read-only verification of canonical 51-target scientific route builder (zero predictions).
    cho51_route = prepare_cho51_route(root, pins=_UPSTREAM_CHO_PINS, shots=(5,))
    cho51_targets = {plan.target_subject for plan in cho51_route.plans}
    if (
        len(cho51_route.plans) != 1020
        or len(cho51_route.catalogs) != 52
        or EXCLUDED_DEV_TARGET in cho51_targets
        or cho51_targets != set(CHO51_TARGET_SUBJECTS)
    ):
        raise ValueError("prepare_cho51_route read-only check failed")
    del cho51_route

    qual_plans = [
        plan
        for plan in route.plans
        if (
            plan.target_subject == EXCLUDED_DEV_TARGET
            and plan.model_seed == QUAL_SEED
            and plan.shots_per_class == QUAL_SHOTS
        )
    ]
    plan_by_method = {plan.method: plan for plan in qual_plans}
    if tuple(sorted(plan_by_method)) != tuple(sorted(QUAL_METHODS)) or len(qual_plans) != 4:
        raise ValueError("expected exactly 4 subject_01 seed=11 5-shot plans")
    ordered_plans = [plan_by_method[m] for m in QUAL_METHODS]
    for plan in ordered_plans:
        assert_excluded_dev_target(plan.target_subject)

    method_configs = build_v2_method_configs(_UPSTREAM_CHO_PINS.variant_config_sha256)
    method_digests = {
        method: method_configuration(cfg) for method, cfg in method_configs.items()
    }
    protocol_config = json.loads(route.protocol_config_json)
    episode_records = {
        EXCLUDED_DEV_TARGET: json.loads(route.episode_records_json[EXCLUDED_DEV_TARGET])
    }
    selection_records = {
        EXCLUDED_DEV_TARGET: json.loads(route.selection_records_json[EXCLUDED_DEV_TARGET])
    }

    isolated_store = SelectedSourceStore(root, directory=isolated_dir / "store")
    isolated_recorder = CaseRecorder(root, output_root=isolated_dir / "recorder")

    admission = compute_admission(root, operator_admitted=True)
    if not admission["admitted"]:
        raise RuntimeError(f"live compute admission refused: {admission}")
    executor = TargetCaseExecutor(
        root,
        isolated_recorder,
        admission=admission,
        worker="cho51_production_v2_e2e_qual_v3",
    )

    labram_template = _load_pinned_labram_template(root, QUAL_SEED)
    ceiling = selection_gradient_ceiling(root)
    runner = ProductionChoCaseRunner(
        root=root,
        recorder=isolated_recorder,
        protocol_config=protocol_config,
        catalogs=route.catalogs,
        episode_records=episode_records,
        selection_records=selection_records,
        profile_assets=route.labram_assets,
        profile_a_manifests={},
        labram_template=labram_template,
        maximum_gradient_steps=ceiling,
        source_device="cuda:0",
        operator_compute_admitted=True,
        weights_format_by_method=WEIGHTS_FORMATS,
        selected_source_store=isolated_store,
        write_legacy_evidence_copy=False,
    )

    case_records: list[dict[str, Any]] = []
    pinned_cells: list[PinnedCaseCell] = []
    cell_metrics_rows: list[dict[str, Any]] = []
    csv_rows: list[dict[str, Any]] = []

    for plan in ordered_plans:
        assert_excluded_dev_target(plan.target_subject)
        method = plan.method
        mcfg = method_configs[method]
        torch.cuda.reset_peak_memory_stats(0)
        t0 = time.perf_counter()
        run_out = runner(plan=plan, executor=executor, route=route, method_config=mcfg)
        case_seconds = time.perf_counter() - t0
        peak_vram_mib = float(torch.cuda.max_memory_allocated(0)) / (1024**2)

        cell_path = Path(run_out["cell"])
        cell_record = json.loads(cell_path.read_text(encoding="utf-8"))
        cell_payload = cell_record["payload"]
        if not verify_envelope(
            cell_record, kind="evaluation_cell", expected_payload=cell_payload
        ):
            raise ValueError(f"{method}: persisted cell envelope verification failed")
        identity = CellIdentity(**cell_payload["identity"])
        metrics = cell_payload["metrics"]
        success_path = isolated_recorder.output_root / "successes" / f"{plan.case_id}.success.json"
        success_sha = hashlib.sha256(success_path.read_bytes()).hexdigest()
        pin = PinnedCaseCell(
            plan=plan,
            key=ExpectedCell(*plan.identity_key),
            identity=identity,
            attempt=1,
            cell_sha256=cell_record["sha256"],
            success_file_sha256=success_sha,
            selection_evidence_sha256=run_out["selection_evidence_sha256"],
        )
        pinned_cells.append(pin)

        # Verify manifest files against external pins on isolated store.
        manifest_sha = metrics["selected_source_manifest_sha256"]
        manifest_path = root / metrics["selected_source_manifest_path"]
        ev_path = root / metrics["selection_evidence_path"]
        ev_record = json.loads(ev_path.read_text(encoding="utf-8"))
        ev_payload = ev_record["payload"]
        selected_candidate = ev_payload["selected_candidate"]
        prepared = prepare_cho_source_restore(
            root=root,
            plan=plan,
            method_config=mcfg,
            expected_method_config_sha256=identity.method_config_sha256,
            selected_candidate=selected_candidate,
        )
        manifest_witness = verify_cho_selected_manifest_files(
            root,
            manifest_path,
            manifest_sha256=manifest_sha,
            evidence_sha256=run_out["selection_evidence_sha256"],
            selection_contract_sha256=ev_payload["contract_sha256"],
            selected_candidate=selected_candidate,
            protocol_config_sha256=identity.protocol_sha256,
            expected_source=source_prov,
            model_recipe_sha256=config_digest(prepared.model_recipe),
            model_state_sha256=identity.checkpoint_sha256,
            store_root=isolated_store.output,
        )
        manifest_witness.verify_stable()

        # Restore from isolated store (sparse_frozen_init_v2 / full_v1) and verify exact parity.
        assets_for_method: Any = {} if method == "eegnet" else route.labram_assets
        restored = restore_cho_selected_source(
            root=root,
            plan=plan,
            method_config=mcfg,
            expected_method_config_sha256=identity.method_config_sha256,
            selected_candidate=selected_candidate,
            manifest_sha256=manifest_sha,
            evidence_sha256=run_out["selection_evidence_sha256"],
            protocol_config=protocol_config,
            catalogs=route.catalogs,
            selection_record=selection_records[EXCLUDED_DEV_TARGET],
            assets=assets_for_method,
            store=isolated_store,
            allow_sparse=True,
        )
        restored_weights_format = restored.restored.publication.weights_format
        if restored_weights_format != WEIGHTS_FORMATS[method]:
            raise ValueError(
                f"{method}: restored weights_format={restored_weights_format!r} "
                f"!= expected {WEIGHTS_FORMATS[method]!r}"
            )
        if state_digest(restored.restored.model) != identity.checkpoint_sha256:
            raise ValueError(f"{method}: restored model state_digest differs from cell checkpoint")
        if restored.adapter._v2_support is None or config_digest(
            asdict(restored.adapter._v2_support)
        ) != config_digest(mcfg["v2_support_policy"]):
            raise ValueError(f"{method}: restored adapter v2_support policy differs")

        restored_outcome = restored.adapter.predict_target(
            root,
            protocol_config,
            route.catalogs,
            selection_records[EXCLUDED_DEV_TARGET],
            assets_for_method,
            episode_records[EXCLUDED_DEV_TARGET],
            outer_target=EXCLUDED_DEV_TARGET,
            shots_per_class=QUAL_SHOTS,
        )
        if restored_outcome.checkpoint_sha256 != identity.checkpoint_sha256:
            raise ValueError(f"{method}: restored outcome checkpoint_sha256 mismatch")
        if len(restored_outcome.targets) != _EXPECTED_QUERY_COUNT:
            raise ValueError(
                f"{method}: expected {_EXPECTED_QUERY_COUNT} query trials, "
                f"got {len(restored_outcome.targets)}"
            )
        restored_cm, restored_ba = _confusion_and_ba(
            restored_outcome.targets, restored_outcome.logits
        )
        restored_cal = _calibration_metrics(restored_outcome)
        if (
            restored_cm != metrics["confusion_matrix"]
            or restored_ba != metrics["balanced_accuracy"]
            or restored_cal["pred_class_counts"] != metrics["pred_class_counts"]
            or restored_cal["single_class_collapsed"] != metrics["single_class_collapsed"]
            or restored_cal["ece_10bin"] != metrics["ece_10bin"]
            or restored_cal["cohen_kappa"] != metrics["cohen_kappa"]
        ):
            raise ValueError(f"{method}: restored adapter exact cell-metric parity mismatch")

        # Release the restored model and predictions before sampling RAM for state-witness check.
        del restored, restored_outcome
        gc.collect()
        torch.cuda.empty_cache()

        avail_ram_gib = round(psutil.virtual_memory().available / (1024**3), 2)
        state_witness_status: str
        if avail_ram_gib >= _STATE_WITNESS_RAM_GIB:
            witness = verify_cho_selected_source_state(
                root=root,
                plan=plan,
                method_config=mcfg,
                expected_method_config_sha256=identity.method_config_sha256,
                selected_candidate=selected_candidate,
                manifest_sha256=manifest_sha,
                evidence_sha256=run_out["selection_evidence_sha256"],
                protocol_config=protocol_config,
                expected_model_recipe_sha256=config_digest(prepared.model_recipe),
                expected_model_state_sha256=identity.checkpoint_sha256,
                store=isolated_store,
                allow_sparse=True,
            )
            if witness.model_state_sha256 != identity.checkpoint_sha256:
                raise ValueError(f"{method}: state witness digest mismatch")
            state_witness_status = "verified"
            gc.collect()
            torch.cuda.empty_cache()
        else:
            state_witness_status = (
                f"skipped_live_ram_below_6_5_gib_guard (avail_ram_gib={avail_ram_gib})"
            )

        weights_bytes = manifest_witness.weights_path.stat().st_size
        evidence_bytes = ev_path.stat().st_size
        manifest_bytes = manifest_path.stat().st_size
        cell_bytes = cell_path.stat().st_size
        if method == "labram_linear" and weights_bytes >= 8 * 1024:
            raise ValueError(f"labram_linear sparse weights unexpectedly large: {weights_bytes}")
        if method == "labram_lora" and weights_bytes >= 512 * 1024:
            raise ValueError(f"labram_lora sparse weights unexpectedly large: {weights_bytes}")

        final_fit = ev_payload["final_source_fit"]
        ba_frac = Fraction(*metrics["balanced_accuracy"])
        cell_metrics_rows.append(
            {
                "method": method,
                "confusion_matrix": metrics["confusion_matrix"],
                "ece_10bin": metrics["ece_10bin"],
                "cohen_kappa": metrics["cohen_kappa"],
                "single_class_collapsed": metrics["single_class_collapsed"],
            }
        )
        case_summary = {
            "case_id": plan.case_id,
            "method": method,
            "target_subject": plan.target_subject,
            "seed": plan.model_seed,
            "shots_per_class": plan.shots_per_class,
            "selected_candidate": selected_candidate,
            "weights_format": restored_weights_format,
            "case_seconds": round(case_seconds, 3),
            "peak_vram_mib": round(peak_vram_mib, 2),
            "source_total_steps": final_fit["total_steps"],
            "source_epochs": len(final_fit["epoch_summaries"]),
            "final_epoch_mean_loss": round(
                float(final_fit["epoch_summaries"][-1]["mean_loss"]), 6
            ),
            "query_trial_count": int(sum(sum(r) for r in metrics["confusion_matrix"])),
            "balanced_accuracy": float(ba_frac),
            "balanced_accuracy_exact": metrics["balanced_accuracy"],
            "confusion_matrix": metrics["confusion_matrix"],
            "ece_10bin": float(metrics["ece_10bin"]),
            "cohen_kappa": float(metrics["cohen_kappa"]),
            "pred_class_counts": metrics["pred_class_counts"],
            "single_class_collapsed": bool(metrics["single_class_collapsed"]),
            "restore_cell_metric_parity_exact": True,
            "verify_cho_selected_source_state_status": state_witness_status,
            "weights_bytes": weights_bytes,
            "evidence_bytes": evidence_bytes,
            "manifest_bytes": manifest_bytes,
            "cell_bytes": cell_bytes,
            "model_state_sha256": identity.checkpoint_sha256,
            "selection_evidence_sha256": run_out["selection_evidence_sha256"],
            "selected_manifest_sha256": manifest_sha,
            "selected_weights_sha256": run_out["selected_weights_sha256"],
            "cell_sha256": cell_record["sha256"],
            "method_config_sha256": identity.method_config_sha256,
        }
        case_records.append(case_summary)
        csv_rows.append(
            {
                "method": method,
                "target_subject": plan.target_subject,
                "seed": plan.model_seed,
                "shots": plan.shots_per_class,
                "selected_candidate": selected_candidate,
                "weights_format": restored_weights_format,
                "case_seconds": round(case_seconds, 3),
                "peak_vram_mib": round(peak_vram_mib, 2),
                "source_total_steps": final_fit["total_steps"],
                "balanced_accuracy": f"{float(ba_frac):.6f}",
                "ece_10bin": f"{float(metrics['ece_10bin']):.6f}",
                "cohen_kappa": f"{float(metrics['cohen_kappa']):.6f}",
                "single_class_collapsed": bool(metrics["single_class_collapsed"]),
                "restore_cell_metric_parity_exact": True,
                "weights_bytes": weights_bytes,
                "evidence_bytes": evidence_bytes,
                "manifest_bytes": manifest_bytes,
            }
        )

    # Cross-case read-only selection file bridge check across all 4 recorded cells.
    file_witness = verify_cho_recorded_selection_files(
        route,
        isolated_recorder,
        pinned_cells,
        project_root=root,
        expected_source=source_prov,
        method_config_sha256=method_digests,
    )
    file_witness.verify_stable()

    calibration_summary = summarize_cell_calibration_and_collapse(cell_metrics_rows)
    isolated_total_bytes = _tree_bytes(isolated_dir)
    if isolated_total_bytes > _MAX_ISOLATED_BYTES:
        raise ValueError(
            f"isolated qualification footprint {isolated_total_bytes} exceeds 30 MiB budget"
        )

    payload: dict[str, Any] = {
        "schema": "cho51_production_v2_e2e_qual_worker_v3",
        "timestamp_utc": datetime.now(UTC).isoformat(),
        "worker_wall_seconds": round(time.perf_counter() - started, 3),
        "target_subject": EXCLUDED_DEV_TARGET,
        "seed": QUAL_SEED,
        "shots_per_class": QUAL_SHOTS,
        "cho51_route_readonly_check": {
            "passed": True,
            "plan_count": 1020,
            "catalog_count": 52,
            "excluded_dev_target_absent_from_targets": True,
            "outer_scientific_predictions_performed": 0,
        },
        "selection_file_bridge_claims_verified": len(file_witness.claims),
        "isolated_store_dir": isolated_dir.relative_to(root).as_posix(),
        "isolated_total_bytes": isolated_total_bytes,
        "isolated_total_mib": round(isolated_total_bytes / (1024**2), 3),
        "source_provenance": asdict(source_prov),
        "method_config_digests": method_digests,
        "cases": case_records,
        "calibration_and_collapse_summary": calibration_summary,
        "explicit_non_claims": EXPLICIT_NON_CLAIMS,
    }

    worker_out.parent.mkdir(parents=True, exist_ok=True)
    with worker_out.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(payload, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")

    csv_path = worker_out.with_name("qual_results.csv")
    fieldnames = list(csv_rows[0].keys())
    with csv_path.open("w", encoding="utf-8", newline="\n") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(csv_rows)

    return payload


def main() -> int:
    parser = argparse.ArgumentParser(description="Production Phase II v2 E2E GPU worker (v3)")
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--isolated-dir", type=Path, required=True)
    parser.add_argument("--worker-out", type=Path, required=True)
    args = parser.parse_args()
    _run_qualification(args.project_root.resolve(), args.isolated_dir, args.worker_out.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
