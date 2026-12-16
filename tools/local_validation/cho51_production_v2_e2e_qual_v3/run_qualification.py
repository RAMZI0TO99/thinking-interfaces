"""Orchestrator for excluded-dev subject_01 Production Phase II v2 E2E qualification (v3).

Stays torch-free so only the owned GPU worker imports PyTorch. Enforces manifest/pin
verification, exact package hygiene, CPU unit-test gate, CREATE_NEW_PROCESS_GROUP
teardown, bounded worker timeout, capture_source provenance invariance, zero default
Phase II store mutation, zero __pycache__/*.pyc mutation, >= 20 GiB disk and >= 4 GiB
host RAM floors (pre-run, live 5s monitor, and post-run), guaranteed abort.json on
failure without overwriting prior artifacts, and all 14 explicit non-claims.
"""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

sys.dont_write_bytecode = True

_PKG_DIR = Path(__file__).resolve().parent
_CANDIDATE_REL_DIR = "tools/local_validation/cho51_production_v2_e2e_qual_v3"
_RAM_FLOOR_BYTES = int(4.0 * 1024**3)
_DISK_FLOOR_BYTES = 20 * 1024**3
_VRAM_FLOOR_MIB = 6144
_TEMP_CEILING_C = 82
_WORKER_TIMEOUT_SECONDS = 2400.0
_EXPECTED_CANDIDATE_FILES = frozenset(
    {
        "README.md",
        "qual_worker.py",
        "recipes.py",
        "run_qualification.py",
        "test_recipes.py",
    }
)
_EXPECTED_PKG_FILES = _EXPECTED_CANDIDATE_FILES | {"source-manifest.json"}
_PYCACHE_ROOTS = (
    "core",
    "encoder",
    "adaptation",
    "data",
    "realtime",
    "evaluation",
    "scripts",
    "tests",
    "tools",
    "native",
    "docker",
)
_DEFAULT_PHASE2_STORES = (
    "runs/phase2/selected_sources",
    "runs/phase2/selection_evidence",
    "runs/phase2/recorder",
)
_UPSTREAM_PINS: dict[str, tuple[int, str]] = {
    "configs/phase2/protocol.toml": (
        1122,
        "d8b56cdb28c7cbf3999e9fc65f089535930bff23373ddf46b903695cf095fa95",
    ),
    "configs/benchmark.toml": (
        948,
        "2dba370f37039cbee73726c407b7377ad9933385a1acab30f21cceca7bd369b5",
    ),
    "configs/phase2/cho_profile_b_60hz.toml": (
        352,
        "6a3d5b9afca7bc0b82532276df1ef8f0a14db85da0eb609b5176ac967d04afb3",
    ),
    "configs/phase2/forward_parity.toml": (
        1264,
        "c4fb40c5ad5ff8ec91e63b5c954d2ef6a15c9d164171991891536c8a7630ff3e",
    ),
    "configs/labram_checkpoint_audit.toml": (
        565,
        "4e4ed7e3ce72e5c54dd5b5808391254c32833506de65617508ec51d9f526edbb",
    ),
    "runs/phase2/cho_60hz_subject01_checks/20260923_bounded/cohort_audit.json": (
        40232,
        "4c6bc85467c94908385f47762a67c0f2703eb87332573d4df1139b441b30b57d",
    ),
    ".cache/huggingface/hub/models--braindecode--labram-pretrained/"
    "snapshots/0563b6c626e7b40d9a36653b763715db94d945d7/config.json": (
        4776,
        "813073071865e6799f00f2c7ade117cb86238dd931c1b5f81e97ca68db00188b",
    ),
    ".cache/huggingface/hub/models--braindecode--labram-pretrained/"
    "snapshots/0563b6c626e7b40d9a36653b763715db94d945d7/model.safetensors": (
        23299672,
        "53b752edb366fd6395dd3cb7d63ae3e1e16aabed040aa0901d64ef32e8f444f8",
    ),
    "docs/phase2/cho_51_target_amendment_adoption_20261013.md": (
        2736,
        "a770e8a78f2ad75d2619d563ea72e4943afa9a20f1b6956f0a8d121323ad04ac",
    ),
    "runs/coordination/cho51_phase2_v2_stage12_review_20261208_v1/code-review-v3.json": (
        4856,
        "60dba9c7ffd76edfc1448c5576d07c2293a62688b5274ab7adc45007fbfa7d77",
    ),
    "runs/coordination/cho51_phase2_v2_stage3_review_20261208_v1/code-review-v3.json": (
        4915,
        "bd9bab140c0e30f5d84c1ca2674789ed69fd1c27604cbcfb9e66306311d7a46c",
    ),
    "runs/coordination/cho51_prefreeze_labram_nodrop_ablation_20261208_v1/summary.json": (
        2153,
        "bb22d7fad312e02adeb97b9e0cf9ddf50e2d288c495e619c097342d5ec88500b",
    ),
    "runs/coordination/cho51_prefreeze_labram_nodrop_ablation_review_20261208_v1/"
    "results-audit-v1.json": (
        18880,
        "24aa4011836f6217cc9960cd826125407e5e38e710849c70c7c715a869686163",
    ),
}


class _MEMORYSTATUSEX(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def _sha256_file(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
            size += len(chunk)
    return size, digest.hexdigest()


def _host_ram_bytes() -> tuple[int, int]:
    stat = _MEMORYSTATUSEX()
    stat.dwLength = ctypes.sizeof(_MEMORYSTATUSEX)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat)):
        raise OSError("GlobalMemoryStatusEx failed")
    return int(stat.ullAvailPhys), int(stat.ullTotalPhys)


def _gpu_sample() -> dict[str, Any]:
    proc = subprocess.run(
        [
            "nvidia-smi",
            "--query-gpu=name,memory.free,memory.total,temperature.gpu,utilization.gpu",
            "--format=csv,noheader,nounits",
        ],
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return {"available": False, "error": proc.stderr.strip() or "nvidia-smi failed"}
    parts = [p.strip() for p in proc.stdout.strip().splitlines()[0].split(",")]
    return {
        "available": True,
        "name": parts[0],
        "memory_free_mib": int(parts[1]),
        "memory_total_mib": int(parts[2]),
        "temperature_c": int(parts[3]),
        "utilization_pct": int(parts[4]),
    }


def _resource_snapshot(root: Path) -> dict[str, Any]:
    avail_ram, total_ram = _host_ram_bytes()
    disk = shutil.disk_usage(root)
    return {
        "ram_avail_bytes": avail_ram,
        "ram_avail_gib": round(avail_ram / (1024**3), 3),
        "ram_total_gib": round(total_ram / (1024**3), 3),
        "disk_free_bytes": int(disk.free),
        "disk_free_gib": round(disk.free / (1024**3), 3),
        "gpu": _gpu_sample(),
    }


def _verify_manifest_and_pins(root: Path) -> dict[str, Any]:
    pkg_entries = {p.name for p in _PKG_DIR.iterdir()}
    if pkg_entries != _EXPECTED_PKG_FILES:
        raise ValueError(
            f"package directory entries differ: expected {sorted(_EXPECTED_PKG_FILES)}, "
            f"got {sorted(pkg_entries)}"
        )
    manifest_path = _PKG_DIR / "source-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("candidate_directory") != _CANDIDATE_REL_DIR:
        raise ValueError("source-manifest candidate_directory differs")
    files = manifest.get("files")
    if not isinstance(files, list):
        raise ValueError("source-manifest files must be a list")
    seen: set[str] = set()
    for entry in files:
        rel = entry.get("path")
        if not isinstance(rel, str) or "/" in rel or "\\" in rel or rel in seen:
            raise ValueError(f"invalid manifest entry path: {rel!r}")
        seen.add(rel)
        target = _PKG_DIR / rel
        if not target.is_file() or target.is_symlink():
            raise ValueError(f"manifest file missing or symlink: {rel}")
        size, sha = _sha256_file(target)
        if size != entry.get("bytes") or sha != entry.get("sha256"):
            raise ValueError(f"manifest integrity mismatch for {rel}")
    if seen != _EXPECTED_CANDIDATE_FILES:
        raise ValueError("source-manifest files do not exactly cover candidate files")

    upstream_checked: dict[str, str] = {}
    for rel_path, (exp_bytes, exp_sha) in _UPSTREAM_PINS.items():
        full = root / rel_path
        if not full.is_file() or full.is_symlink():
            raise ValueError(f"upstream pinned file missing: {rel_path}")
        size, sha = _sha256_file(full)
        if size != exp_bytes or sha != exp_sha:
            raise ValueError(f"upstream pin mismatch for {rel_path}")
        upstream_checked[rel_path] = sha
    return {
        "manifest_sha256": _sha256_file(manifest_path)[1],
        "candidate_files_verified": len(seen),
        "upstream_pins_verified": len(upstream_checked),
    }


def _snapshot_tree(root: Path, rel_paths: tuple[str, ...]) -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    for rel in rel_paths:
        base = root / rel
        if not base.exists():
            continue
        for item in base.rglob("*"):
            if item.is_file():
                st = item.stat()
                snap[item.relative_to(root).as_posix()] = (st.st_size, st.st_mtime_ns)
    return snap


def _snapshot_pycache(root: Path) -> dict[str, tuple[int, int]]:
    snap: dict[str, tuple[int, int]] = {}
    for rel in _PYCACHE_ROOTS:
        base = root / rel
        if not base.exists():
            continue
        for item in base.rglob("*.pyc"):
            if item.is_file():
                st = item.stat()
                snap[item.relative_to(root).as_posix()] = (st.st_size, st.st_mtime_ns)
    return snap


def _terminate_tree(proc: subprocess.Popen[str]) -> None:
    if proc.poll() is not None:
        return
    if platform.system() == "Windows":
        subprocess.run(
            ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
            capture_output=True,
            check=False,
            timeout=15,
        )
    else:
        proc.kill()
    with contextlib.suppress(subprocess.TimeoutExpired):
        proc.wait(timeout=10)


def _write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write("\n")


def main() -> int:
    parser = argparse.ArgumentParser(description="Orchestrate Production Phase II v2 E2E qual (v3)")
    parser.add_argument("--project-root", type=Path, default=Path(__file__).resolve().parents[3])
    parser.add_argument(
        "--isolated-dir",
        type=Path,
        default=Path("runs/phase2/qual_v2_e2e_20261208_v2"),
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("runs/coordination/cho51_production_v2_e2e_qual_20261208_v2"),
    )
    args = parser.parse_args()

    root = args.project_root.resolve()
    isolated_dir = (
        args.isolated_dir if args.isolated_dir.is_absolute() else root / args.isolated_dir
    ).resolve()
    output_dir = (
        args.output_dir if args.output_dir.is_absolute() else root / args.output_dir
    ).resolve()
    summary_path = output_dir / "qual_summary.json"
    abort_path = output_dir / "abort.json"
    worker_out = output_dir / "worker_output.json"
    csv_path = output_dir / "qual_results.csv"
    worker_stdout_path = output_dir / "worker_stdout.log"
    worker_stderr_path = output_dir / "worker_stderr.log"

    existing_outputs = [
        p
        for p in (
            summary_path,
            abort_path,
            worker_out,
            csv_path,
            worker_stdout_path,
            worker_stderr_path,
            isolated_dir,
        )
        if p.exists()
    ]
    if existing_outputs:
        raise ValueError(
            "refusing to overwrite existing qualification artifacts: "
            + ", ".join(str(p) for p in existing_outputs)
        )

    t_start = time.perf_counter()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    if str(_PKG_DIR) not in sys.path:
        sys.path.insert(0, str(_PKG_DIR))

    from dataclasses import asdict

    from recipes import EXPLICIT_NON_CLAIMS

    from core.provenance import capture_source

    worker_proc: subprocess.Popen[str] | None = None
    try:
        pin_info = _verify_manifest_and_pins(root)
        pre_source = asdict(capture_source(root))
        pre_stores = _snapshot_tree(root, _DEFAULT_PHASE2_STORES)
        pre_pyc = _snapshot_pycache(root)
        pre_res = _resource_snapshot(root)

        if pre_res["disk_free_bytes"] < _DISK_FLOOR_BYTES:
            raise RuntimeError(f"disk free {pre_res['disk_free_gib']} GiB below 20 GiB floor")
        if pre_res["ram_avail_bytes"] < _RAM_FLOOR_BYTES:
            raise RuntimeError(f"RAM avail {pre_res['ram_avail_gib']} GiB below 4 GiB floor")
        gpu = pre_res["gpu"]
        if not gpu.get("available"):
            raise RuntimeError(f"GPU unavailable: {gpu}")
        if gpu["memory_free_mib"] < _VRAM_FLOOR_MIB:
            raise RuntimeError(
                f"GPU free VRAM {gpu['memory_free_mib']} MiB < {_VRAM_FLOOR_MIB} MiB floor"
            )
        if gpu["temperature_c"] > _TEMP_CEILING_C:
            raise RuntimeError(f"GPU temp {gpu['temperature_c']} C > {_TEMP_CEILING_C} C ceiling")

        # CPU-only recipe unit-test gate BEFORE GPU execution.
        basetemp = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Temp" / "qual_v2_gate"
        if basetemp.exists():
            shutil.rmtree(basetemp, ignore_errors=True)
        gate_env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            gate_proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    "-m",
                    "pytest",
                    "-p",
                    "no:cacheprovider",
                    "--basetemp",
                    str(basetemp),
                    "-q",
                    str(_PKG_DIR / "test_recipes.py"),
                ],
                cwd=str(root),
                env=gate_env,
                capture_output=True,
                text=True,
                timeout=120,
                check=False,
            )
        finally:
            if basetemp.exists():
                shutil.rmtree(basetemp, ignore_errors=True)
        if gate_proc.returncode != 0:
            raise RuntimeError(
                f"CPU recipe unit-test gate failed (rc={gate_proc.returncode}):\n"
                f"{gate_proc.stdout}\n{gate_proc.stderr}"
            )

        output_dir.mkdir(parents=True, exist_ok=True)
        worker_env = {
            **os.environ,
            "PYTHONDONTWRITEBYTECODE": "1",
            "CUBLAS_WORKSPACE_CONFIG": ":4096:8",
        }
        creationflags = (
            getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
            if platform.system() == "Windows"
            else 0
        )
        worker_started = time.perf_counter()
        with (
            worker_stdout_path.open("w", encoding="utf-8") as out_f,
            worker_stderr_path.open("w", encoding="utf-8") as err_f,
        ):
            worker_proc = subprocess.Popen(
                [
                    sys.executable,
                    "-B",
                    str(_PKG_DIR / "qual_worker.py"),
                    "--project-root",
                    str(root),
                    "--isolated-dir",
                    str(isolated_dir),
                    "--worker-out",
                    str(worker_out),
                ],
                cwd=str(root),
                env=worker_env,
                stdout=out_f,
                stderr=err_f,
                text=True,
                creationflags=creationflags,
            )
            max_gpu_temp = int(gpu["temperature_c"])
            min_disk_gib = float(pre_res["disk_free_gib"])
            min_ram_gib = float(pre_res["ram_avail_gib"])
            while worker_proc.poll() is None:
                time.sleep(5.0)
                if time.perf_counter() - worker_started > _WORKER_TIMEOUT_SECONDS:
                    _terminate_tree(worker_proc)
                    raise RuntimeError(
                        f"worker wall-clock timeout ({_WORKER_TIMEOUT_SECONDS}s) exceeded"
                    )
                sample = _resource_snapshot(root)
                min_disk_gib = min(min_disk_gib, float(sample["disk_free_gib"]))
                min_ram_gib = min(min_ram_gib, float(sample["ram_avail_gib"]))
                if sample["gpu"].get("available"):
                    max_gpu_temp = max(max_gpu_temp, int(sample["gpu"]["temperature_c"]))
                    if int(sample["gpu"]["temperature_c"]) > _TEMP_CEILING_C + 3:
                        _terminate_tree(worker_proc)
                        raise RuntimeError("GPU thermal ceiling exceeded during qualification")
                if sample["disk_free_bytes"] < _DISK_FLOOR_BYTES:
                    _terminate_tree(worker_proc)
                    raise RuntimeError("disk floor breached during qualification")
                if sample["ram_avail_bytes"] < _RAM_FLOOR_BYTES:
                    _terminate_tree(worker_proc)
                    raise RuntimeError(
                        f"host RAM floor breached during qualification "
                        f"({sample['ram_avail_gib']} GiB < 4.0 GiB)"
                    )

        rc = worker_proc.returncode
        worker_proc = None
        if rc != 0:
            err_tail = worker_stderr_path.read_text(encoding="utf-8", errors="replace")[-3000:]
            raise RuntimeError(f"qual_worker exited rc={rc}:\n{err_tail}")

        worker_data = json.loads(worker_out.read_text(encoding="utf-8"))
        post_source = asdict(capture_source(root))
        post_stores = _snapshot_tree(root, _DEFAULT_PHASE2_STORES)
        post_pyc = _snapshot_pycache(root)
        post_res = _resource_snapshot(root)

        if post_source != pre_source:
            raise RuntimeError("capture_source provenance changed during qualification")
        if post_stores != pre_stores:
            raise RuntimeError("default Phase II stores changed during qualification")
        new_pyc = sorted(set(post_pyc) - set(pre_pyc))
        changed_pyc = sorted(
            k for k in set(post_pyc) & set(pre_pyc) if post_pyc[k] != pre_pyc[k]
        )
        if new_pyc or changed_pyc:
            raise RuntimeError(
                f"__pycache__/*.pyc mutation detected: new={new_pyc}, changed={changed_pyc}"
            )
        if post_res["disk_free_bytes"] < _DISK_FLOOR_BYTES:
            raise RuntimeError(
                f"post-run disk free {post_res['disk_free_gib']} GiB below 20 GiB floor"
            )
        if post_res["ram_avail_bytes"] < _RAM_FLOOR_BYTES:
            raise RuntimeError(
                f"post-run RAM avail {post_res['ram_avail_gib']} GiB below 4.0 GiB floor"
            )

        summary = {
            "schema": "cho51_production_v2_e2e_qual_summary_v3",
            "status": "COMPLETED",
            "timestamp_utc": datetime.now(UTC).isoformat(),
            "orchestrator_wall_seconds": round(time.perf_counter() - t_start, 3),
            "pin_verification": pin_info,
            "cpu_test_gate_stdout": gate_proc.stdout.strip(),
            "provenance_unchanged": True,
            "default_phase2_stores_unchanged": True,
            "new_pyc": new_pyc,
            "changed_pyc": changed_pyc,
            "resources": {
                "pre": pre_res,
                "post": post_res,
                "min_observed_disk_free_gib": min_disk_gib,
                "min_observed_ram_avail_gib": min_ram_gib,
                "max_observed_gpu_temp_c": max_gpu_temp,
            },
            "worker": worker_data,
            "explicit_non_claims": EXPLICIT_NON_CLAIMS,
        }
        _write_json(summary_path, summary)
        return 0
    except BaseException as exc:
        if worker_proc is not None:
            _terminate_tree(worker_proc)
        try:
            post_res_safe = _resource_snapshot(root)
        except Exception as res_exc:
            post_res_safe = {"error": str(res_exc)}
        _write_json(
            abort_path,
            {
                "schema": "cho51_production_v2_e2e_qual_abort_v3",
                "status": "ABORTED",
                "timestamp_utc": datetime.now(UTC).isoformat(),
                "error_type": type(exc).__name__,
                "error": str(exc),
                "post_resources": post_res_safe,
                "explicit_non_claims": EXPLICIT_NON_CLAIMS,
            },
        )
        raise


if __name__ == "__main__":
    raise SystemExit(main())
