"""Game & VR session booster: safe process RAM freer & Windows power plan helper."""

from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass

import psutil


# Non-critical background apps commonly consuming RAM/GPU overlays during PCVR.
# Critical OS, VR runtimes (SteamVR, OVRServer_x64, VirtualDesktop), and drivers are NEVER listed.
KNOWN_BACKGROUND_HOGS: dict[str, str] = {
    "chrome.exe": "Google Chrome",
    "msedge.exe": "Microsoft Edge",
    "brave.exe": "Brave Browser",
    "opera.exe": "Opera Browser",
    "firefox.exe": "Mozilla Firefox",
    "discord.exe": "Discord",
    "spotify.exe": "Spotify",
    "epicgameslauncher.exe": "Epic Games Launcher",
    "battle.net.exe": "Battle.net",
    "ea desktop.exe": "EA App",
    "riotclientservices.exe": "Riot Client",
    "teams.exe": "Microsoft Teams",
    "ms-teams.exe": "Microsoft Teams",
    "onedrive.exe": "Microsoft OneDrive",
    "wallpaper32.exe": "Wallpaper Engine (32-bit)",
    "wallpaper64.exe": "Wallpaper Engine (64-bit)",
}

# Processes that must NEVER be terminated even if passed to custom_hogs.
PROTECTED_VR_AND_SYSTEM = frozenset(
    {
        "explorer.exe",
        "dwm.exe",
        "csrss.exe",
        "lsass.exe",
        "svchost.exe",
        "winlogon.exe",
        "system",
        "vrserver.exe",
        "vrcompositor.exe",
        "vrmonitor.exe",
        "vrdashboard.exe",
        "steam.exe",
        "steamwebhelper.exe",
        "ovrserver_x64.exe",
        "oculusclient.exe",
        "oculusdash.exe",
        "virtualdesktop.streamer.exe",
        "vrpulse.exe",
        "python.exe",
        "pythonw.exe",
    }
)

HIGH_PERFORMANCE_GUID = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
BALANCED_GUID = "381b4222-f694-41f0-9685-ff5bb260df2e"
_GUID_RE = re.compile(r"([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})")


@dataclass(frozen=True)
class HogGroup:
    exe_name: str
    display_name: str
    pids: tuple[int, ...]
    rss_bytes: int


@dataclass(frozen=True)
class BoostResult:
    closed_groups: int
    closed_processes: int
    estimated_freed_bytes: int
    failed_groups: int


def is_protected_process(exe_name: str) -> bool:
    clean = exe_name.strip().casefold()
    return not clean or clean in PROTECTED_VR_AND_SYSTEM


def scan_background_hogs(extra_names: list[str] | None = None) -> list[HogGroup]:
    """Group running user-space background hogs and sum their RSS memory."""
    catalog = dict(KNOWN_BACKGROUND_HOGS)
    for item in extra_names or []:
        norm = item.strip().casefold()
        if norm and not is_protected_process(norm):
            catalog.setdefault(norm, item.strip())

    grouped_pids: dict[str, list[int]] = {}
    grouped_rss: dict[str, int] = {}
    current_pid = os.getpid()

    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            pid = proc.info["pid"]
            name = (proc.info["name"] or "").strip()
            if pid == current_pid or not name:
                continue
            key = name.casefold()
            # Also support Linux process names without .exe when developing/testing
            matched_key = key if key in catalog else (f"{key}.exe" if f"{key}.exe" in catalog else "")
            if not matched_key or is_protected_process(matched_key):
                continue
            mem = proc.info.get("memory_info")
            rss = int(mem.rss) if mem is not None else 0
            grouped_pids.setdefault(matched_key, []).append(pid)
            grouped_rss[matched_key] = grouped_rss.get(matched_key, 0) + rss
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    groups = [
        HogGroup(
            exe_name=exe_key,
            display_name=catalog[exe_key],
            pids=tuple(pids),
            rss_bytes=grouped_rss.get(exe_key, 0),
        )
        for exe_key, pids in grouped_pids.items()
    ]
    return sorted(groups, key=lambda g: g.rss_bytes, reverse=True)


def close_hog_groups(groups: list[HogGroup], timeout_sec: float = 2.0) -> BoostResult:
    """Gracefully terminate selected background app groups (`terminate()`, not force-kill)."""
    closed_groups = 0
    closed_procs = 0
    freed_bytes = 0
    failed_groups = 0
    current_pid = os.getpid()

    for group in groups:
        if is_protected_process(group.exe_name):
            failed_groups += 1
            continue
        targets: list[psutil.Process] = []
        for pid in group.pids:
            if pid == current_pid:
                continue
            try:
                proc = psutil.Process(pid)
                proc.terminate()
                targets.append(proc)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        if not targets:
            failed_groups += 1
            continue
        gone, _alive = psutil.wait_procs(targets, timeout=timeout_sec)
        if gone:
            closed_groups += 1
            closed_procs += len(gone)
            freed_bytes += group.rss_bytes
        else:
            failed_groups += 1

    return BoostResult(
        closed_groups=closed_groups,
        closed_processes=closed_procs,
        estimated_freed_bytes=freed_bytes,
        failed_groups=failed_groups,
    )


def parse_powercfg_active_guid(output: str) -> tuple[str, str] | None:
    """Extract `(guid, plan_name)` from `powercfg /getactivescheme` output."""
    match = _GUID_RE.search(output or "")
    if not match:
        return None
    guid = match.group(1).lower()
    paren = re.search(r"\(([^)]+)\)\s*$", (output or "").strip())
    name = paren.group(1).strip() if paren else guid
    return guid, name


def get_active_power_plan() -> tuple[str, str] | None:
    """Return `(guid, name)` of active Windows power scheme, or None on non-Windows."""
    if os.name != "nt":
        return None
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        res = subprocess.run(
            ["powercfg", "/getactivescheme"],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
            creationflags=creationflags,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if res.returncode != 0:
        return None
    return parse_powercfg_active_guid(res.stdout)


def set_active_power_plan(guid: str) -> bool:
    """Switch active Windows power plan by validated GUID."""
    if not _GUID_RE.fullmatch(guid.strip()):
        raise ValueError("Invalid power scheme GUID")
    if os.name != "nt":
        return False
    creationflags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    try:
        res = subprocess.run(
            ["powercfg", "/setactive", guid.strip()],
            capture_output=True,
            text=True,
            timeout=3,
            check=False,
            creationflags=creationflags,
        )
        return res.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False
