"""Safe shader, VR log, and temporary cache scanner & cleaner."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


@dataclass(frozen=True)
class CacheTarget:
    target_id: str
    title_key: str
    description_key: str
    paths: tuple[Path, ...]
    exists: bool
    file_count: int
    size_bytes: int


@dataclass(frozen=True)
class CleanReport:
    deleted_files: int
    freed_bytes: int
    skipped_locked: int


def resolve_cache_targets(environ: Mapping[str, str] | None = None) -> list[tuple[str, str, str, tuple[Path, ...]]]:
    """Return safe, regenerable shader and VR log cache directories."""
    env = os.environ if environ is None else environ
    local = Path(env.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    local_low = Path(env.get("USERPROFILE", str(Path.home()))) / "AppData" / "LocalLow"
    program_files_x86 = Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))

    return [
        (
            "dx_shader",
            "cleaner.dx_shader.title",
            "cleaner.dx_shader.desc",
            (local / "D3DSCache",),
        ),
        (
            "nvidia_shader",
            "cleaner.nvidia_shader.title",
            "cleaner.nvidia_shader.desc",
            (
                local / "NVIDIA" / "DXCache",
                local / "NVIDIA" / "GLCache",
                local_low / "NVIDIA" / "PerDriverVersion" / "DXCache",
            ),
        ),
        (
            "amd_shader",
            "cleaner.amd_shader.title",
            "cleaner.amd_shader.desc",
            (
                local / "AMD" / "DxCache",
                local / "AMD" / "DxcCache",
                local / "AMD" / "GLCache",
            ),
        ),
        (
            "steamvr_cache",
            "cleaner.steamvr.title",
            "cleaner.steamvr.desc",
            (
                local / "openvr" / "cache",
                program_files_x86 / "Steam" / "logs" / "vrclient_vrcompositor.txt",
                program_files_x86 / "Steam" / "appcache" / "shadercache",
            ),
        ),
        (
            "oculus_logs",
            "cleaner.oculus.title",
            "cleaner.oculus.desc",
            (
                local / "Oculus" / "ServiceLogs",
                local / "Oculus" / "OVRServer",
            ),
        ),
    ]


def _measure_paths(paths: tuple[Path, ...], max_files: int = 25_000) -> tuple[bool, int, int]:
    exists = False
    count = 0
    total_bytes = 0
    for root in paths:
        try:
            if root.is_file():
                exists = True
                count += 1
                total_bytes += root.stat().st_size
                continue
            if not root.is_dir():
                continue
            exists = True
            for dirpath, _dirnames, filenames in os.walk(root):
                for name in filenames:
                    if count >= max_files:
                        return exists, count, total_bytes
                    candidate = Path(dirpath) / name
                    try:
                        if not candidate.is_symlink():
                            total_bytes += candidate.stat().st_size
                            count += 1
                    except OSError:
                        continue
        except OSError:
            continue
    return exists, count, total_bytes


def scan_caches(environ: Mapping[str, str] | None = None) -> list[CacheTarget]:
    """Scan all configured cache locations without modifying any files."""
    results: list[CacheTarget] = []
    for target_id, title_key, desc_key, paths in resolve_cache_targets(environ):
        exists, count, size_bytes = _measure_paths(paths)
        results.append(
            CacheTarget(
                target_id=target_id,
                title_key=title_key,
                description_key=desc_key,
                paths=paths,
                exists=exists,
                file_count=count,
                size_bytes=size_bytes,
            )
        )
    return results


def clean_selected_targets(targets: list[CacheTarget]) -> CleanReport:
    """Safely remove files inside selected cache targets; locked files are skipped."""
    deleted = 0
    freed = 0
    skipped = 0

    for target in targets:
        for root in target.paths:
            try:
                if root.is_file() and not root.is_symlink():
                    size = root.stat().st_size
                    try:
                        root.unlink()
                        deleted += 1
                        freed += size
                    except OSError:
                        skipped += 1
                    continue
                if not root.is_dir() or root.is_symlink():
                    continue
                for dirpath, dirnames, filenames in os.walk(root, topdown=False):
                    for filename in filenames:
                        item = Path(dirpath) / filename
                        try:
                            if item.is_symlink():
                                continue
                            size = item.stat().st_size
                            item.unlink()
                            deleted += 1
                            freed += size
                        except OSError:
                            skipped += 1
                    for dirname in dirnames:
                        subdir = Path(dirpath) / dirname
                        try:
                            if not subdir.is_symlink():
                                subdir.rmdir()
                        except OSError:
                            pass
            except OSError:
                skipped += 1

    return CleanReport(deleted_files=deleted, freed_bytes=freed, skipped_locked=skipped)
