"""Real-time hardware telemetry: CPU, RAM, Disk, and NVIDIA GPU via nvidia-smi."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass

import psutil


GIB = 1024 ** 3


@dataclass(frozen=True)
class GpuSnapshot:
    available: bool
    name: str = ""
    load_percent: int | None = None
    vram_used_mib: int | None = None
    vram_total_mib: int | None = None
    temperature_c: int | None = None
    driver_version: str = ""


@dataclass(frozen=True)
class SystemSnapshot:
    cpu_percent: float
    cpu_cores_logical: int
    cpu_cores_physical: int
    cpu_freq_mhz: int | None
    ram_used_bytes: int
    ram_total_bytes: int
    ram_available_bytes: int
    ram_percent: float
    disk_free_bytes: int
    disk_total_bytes: int
    disk_percent: float
    gpu: GpuSnapshot


def parse_nvidia_smi_csv(output: str) -> GpuSnapshot:
    """Parse `nvidia-smi --query-gpu=... --format=csv,noheader,nounits` output."""
    line = next((row.strip() for row in (output or "").splitlines() if row.strip()), "")
    if not line:
        return GpuSnapshot(available=False)
    parts = [part.strip() for part in line.split(",")]
    if len(parts) < 6:
        return GpuSnapshot(available=False)

    def _to_int(raw: str) -> int | None:
        try:
            return int(float(raw))
        except ValueError:
            return None

    name = parts[0]
    load = _to_int(parts[1])
    vram_used = _to_int(parts[2])
    vram_total = _to_int(parts[3])
    temp = _to_int(parts[4])
    driver = parts[5]
    if not name:
        return GpuSnapshot(available=False)
    return GpuSnapshot(
        available=True,
        name=name,
        load_percent=load,
        vram_used_mib=vram_used,
        vram_total_mib=vram_total,
        temperature_c=temp,
        driver_version=driver,
    )


def query_gpu() -> GpuSnapshot:
    """Query NVIDIA GPU stats safely without popping up a console window."""
    smi = shutil.which("nvidia-smi")
    if not smi and os.name == "nt":
        candidate = os.path.join(
            os.environ.get("ProgramFiles", r"C:\Program Files"),
            "NVIDIA Corporation",
            "NVSMI",
            "nvidia-smi.exe",
        )
        if os.path.isfile(candidate):
            smi = candidate
    if not smi:
        return GpuSnapshot(available=False)

    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        completed = subprocess.run(
            [
                smi,
                "--query-gpu=name,utilization.gpu,memory.used,memory.total,temperature.gpu,driver_version",
                "--format=csv,noheader,nounits",
            ],
            capture_output=True,
            text=True,
            timeout=1.5,
            check=False,
            creationflags=creationflags,
        )
    except (OSError, subprocess.SubprocessError):
        return GpuSnapshot(available=False)
    if completed.returncode != 0:
        return GpuSnapshot(available=False)
    return parse_nvidia_smi_csv(completed.stdout)


def collect_snapshot(include_gpu: bool = True) -> SystemSnapshot:
    """Collect a non-blocking snapshot of CPU, RAM, system drive, and GPU."""
    cpu_pct = psutil.cpu_percent(interval=None)
    logical = psutil.cpu_count(logical=True) or 1
    physical = psutil.cpu_count(logical=False) or logical
    freq_mhz: int | None = None
    try:
        freq = psutil.cpu_freq()
        if freq and freq.current > 0:
            freq_mhz = int(round(freq.current))
    except (OSError, NotImplementedError, AttributeError):
        freq_mhz = None

    vm = psutil.virtual_memory()
    root_drive = os.environ.get("SystemDrive", "C:") + "\\" if os.name == "nt" else "/"
    try:
        disk = psutil.disk_usage(root_drive)
        disk_free, disk_total, disk_pct = disk.free, disk.total, disk.percent
    except OSError:
        disk_free, disk_total, disk_pct = 0, 0, 0.0

    gpu = query_gpu() if include_gpu else GpuSnapshot(available=False)
    return SystemSnapshot(
        cpu_percent=cpu_pct,
        cpu_cores_logical=logical,
        cpu_cores_physical=physical,
        cpu_freq_mhz=freq_mhz,
        ram_used_bytes=vm.used,
        ram_total_bytes=vm.total,
        ram_available_bytes=vm.available,
        ram_percent=vm.percent,
        disk_free_bytes=disk_free,
        disk_total_bytes=disk_total,
        disk_percent=disk_pct,
        gpu=gpu,
    )
