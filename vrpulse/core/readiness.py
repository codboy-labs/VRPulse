"""PCVR & Quest Link / Air Link / Virtual Desktop hardware readiness scorer."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from vrpulse.core.telemetry import GIB, SystemSnapshot


@dataclass(frozen=True)
class CheckItem:
    item_id: str
    passed: bool
    warning: bool
    title_key: str
    detail_text: str


@dataclass(frozen=True)
class ReadinessReport:
    score: int  # 0..100
    tier_key: str  # "ultra", "ready", "entry", "upgrade"
    preset_resolution_pct: int
    preset_hz: int
    preset_bitrate_mbps: int
    checks: tuple[CheckItem, ...]
    installed_runtimes: tuple[str, ...]


def detect_vr_runtimes(environ: dict[str, str] | None = None) -> tuple[str, ...]:
    """Detect installed PCVR runtimes on Windows."""
    env = os.environ if environ is None else environ
    pf = Path(env.get("ProgramFiles", r"C:\Program Files"))
    pfx86 = Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))
    found: list[str] = []

    if (pfx86 / "Steam" / "steamapps" / "common" / "SteamVR").is_dir() or (
        Path(env.get("LOCALAPPDATA", "")) / "openvr" / "openvrpaths.vrpath"
    ).is_file():
        found.append("SteamVR")
    if (pf / "Oculus" / "Support" / "oculus-runtime" / "OVRServer_x64.exe").is_file():
        found.append("Meta Quest Link")
    if (pf / "Virtual Desktop Streamer" / "VirtualDesktop.Streamer.exe").is_file():
        found.append("Virtual Desktop Streamer")
    return tuple(found)


def evaluate_pcvr_readiness(
    snapshot: SystemSnapshot,
    runtimes: tuple[str, ...] | None = None,
) -> ReadinessReport:
    """Calculate a 0-100 PCVR score and recommended Quest streaming preset."""
    score = 0
    checks: list[CheckItem] = []

    # 1. CPU Cores (max 25 pts)
    cores = snapshot.cpu_cores_physical
    threads = snapshot.cpu_cores_logical
    if cores >= 8 or threads >= 16:
        score += 25
        checks.append(CheckItem("cpu", True, False, "ready.check.cpu", f"{cores}C / {threads}T"))
    elif cores >= 6 or threads >= 12:
        score += 20
        checks.append(CheckItem("cpu", True, False, "ready.check.cpu", f"{cores}C / {threads}T"))
    elif cores >= 4:
        score += 12
        checks.append(CheckItem("cpu", False, True, "ready.check.cpu", f"{cores}C / {threads}T"))
    else:
        score += 5
        checks.append(CheckItem("cpu", False, False, "ready.check.cpu", f"{cores}C / {threads}T"))

    # 2. System RAM (max 25 pts)
    ram_gib = snapshot.ram_total_bytes / GIB
    avail_gib = snapshot.ram_available_bytes / GIB
    if ram_gib >= 30:
        score += 25
        checks.append(
            CheckItem("ram", True, False, "ready.check.ram", f"{ram_gib:.0f} GB ({avail_gib:.1f} GB free)")
        )
    elif ram_gib >= 15:
        score += 20
        checks.append(
            CheckItem("ram", True, False, "ready.check.ram", f"{ram_gib:.0f} GB ({avail_gib:.1f} GB free)")
        )
    elif ram_gib >= 11:
        score += 12
        checks.append(
            CheckItem("ram", False, True, "ready.check.ram", f"{ram_gib:.1f} GB ({avail_gib:.1f} GB free)")
        )
    else:
        score += 5
        checks.append(
            CheckItem("ram", False, False, "ready.check.ram", f"{ram_gib:.1f} GB ({avail_gib:.1f} GB free)")
        )

    # 3. GPU & VRAM (max 35 pts)
    gpu = snapshot.gpu
    if gpu.available and gpu.vram_total_mib:
        vram_gib = gpu.vram_total_mib / 1024
        if vram_gib >= 11.5:
            score += 35
            checks.append(
                CheckItem("gpu", True, False, "ready.check.gpu", f"{gpu.name} ({vram_gib:.0f} GB VRAM)")
            )
        elif vram_gib >= 7.5:
            score += 27
            checks.append(
                CheckItem("gpu", True, False, "ready.check.gpu", f"{gpu.name} ({vram_gib:.0f} GB VRAM)")
            )
        elif vram_gib >= 5.5:
            score += 18
            checks.append(
                CheckItem("gpu", False, True, "ready.check.gpu", f"{gpu.name} ({vram_gib:.0f} GB VRAM)")
            )
        else:
            score += 8
            checks.append(
                CheckItem("gpu", False, False, "ready.check.gpu", f"{gpu.name} ({vram_gib:.1f} GB VRAM)")
            )
    else:
        # Unknown or non-NVIDIA GPU — award neutral baseline and flag info warning
        score += 20
        checks.append(
            CheckItem("gpu", False, True, "ready.check.gpu", "GPU telemetry unavailable (non-NVIDIA / headless)")
        )

    # 4. Free SSD space for VR shader caches & games (max 15 pts)
    disk_free_gib = snapshot.disk_free_bytes / GIB
    if disk_free_gib >= 40:
        score += 15
        checks.append(CheckItem("disk", True, False, "ready.check.disk", f"{disk_free_gib:.1f} GB free"))
    elif disk_free_gib >= 15:
        score += 10
        checks.append(CheckItem("disk", False, True, "ready.check.disk", f"{disk_free_gib:.1f} GB free"))
    else:
        score += 3
        checks.append(CheckItem("disk", False, False, "ready.check.disk", f"{disk_free_gib:.1f} GB free"))

    score = max(0, min(100, score))
    if score >= 88:
        tier_key = "ready.tier.ultra"
        res_pct, hz, bitrate = 130, 120, 400
    elif score >= 72:
        tier_key = "ready.tier.ready"
        res_pct, hz, bitrate = 110, 90, 250
    elif score >= 52:
        tier_key = "ready.tier.entry"
        res_pct, hz, bitrate = 100, 72, 150
    else:
        tier_key = "ready.tier.upgrade"
        res_pct, hz, bitrate = 85, 72, 100

    detected_runtimes = detect_vr_runtimes() if runtimes is None else runtimes
    return ReadinessReport(
        score=score,
        tier_key=tier_key,
        preset_resolution_pct=res_pct,
        preset_hz=hz,
        preset_bitrate_mbps=bitrate,
        checks=tuple(checks),
        installed_runtimes=detected_runtimes,
    )
