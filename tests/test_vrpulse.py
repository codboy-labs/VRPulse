import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from vrpulse.core.booster import (
    BALANCED_GUID,
    HIGH_PERFORMANCE_GUID,
    is_protected_process,
    parse_powercfg_active_guid,
    set_active_power_plan,
)
from vrpulse.core.cleaner import clean_selected_targets, scan_caches
from vrpulse.core.readiness import evaluate_pcvr_readiness
from vrpulse.core.settings import SettingsStore
from vrpulse.core.telemetry import GIB, GpuSnapshot, SystemSnapshot, collect_snapshot, parse_nvidia_smi_csv
from vrpulse.localization.catalog import TranslationCatalog
from vrpulse.ui.main_window import MainWindow


class CoreLogicTests(unittest.TestCase):
    def test_translations_have_matching_ru_and_en_keys(self):
        catalog = TranslationCatalog()
        self.assertGreater(len(catalog.keys()), 50)
        self.assertIn("VRPulse", catalog.text("en", "app.title"))
        self.assertIn("VRPulse", catalog.text("ru", "app.title"))

    def test_nvidia_smi_csv_parser(self):
        gpu = parse_nvidia_smi_csv("NVIDIA GeForce RTX 4070 Super, 34, 4120, 12282, 58, 566.14\n")
        self.assertTrue(gpu.available)
        self.assertEqual(gpu.name, "NVIDIA GeForce RTX 4070 Super")
        self.assertEqual(gpu.load_percent, 34)
        self.assertEqual(gpu.vram_used_mib, 4120)
        self.assertEqual(gpu.vram_total_mib, 12282)
        self.assertEqual(gpu.temperature_c, 58)
        self.assertFalse(parse_nvidia_smi_csv("").available)

    def test_collect_snapshot_returns_valid_ranges(self):
        snap = collect_snapshot(include_gpu=False)
        self.assertGreaterEqual(snap.cpu_cores_logical, 1)
        self.assertGreater(snap.ram_total_bytes, 0)
        self.assertFalse(snap.gpu.available)

    def test_protected_vr_and_system_processes_are_blocked(self):
        for critical in ("vrserver.exe", "OVRServer_x64.exe", "explorer.exe", "VirtualDesktop.Streamer.exe"):
            self.assertTrue(is_protected_process(critical))
        self.assertFalse(is_protected_process("chrome.exe"))

    def test_powercfg_parser_and_guid_validation(self):
        parsed = parse_powercfg_active_guid(
            f"Power Scheme GUID: {HIGH_PERFORMANCE_GUID}  (High performance)\n"
        )
        self.assertEqual(parsed, (HIGH_PERFORMANCE_GUID, "High performance"))
        with self.assertRaises(ValueError):
            set_active_power_plan("not-a-guid; calc.exe")
        self.assertNotEqual(HIGH_PERFORMANCE_GUID, BALANCED_GUID)

    def test_cache_scanner_and_safe_cleaner(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            d3d = root / "Local" / "D3DSCache"
            nv = root / "Local" / "NVIDIA" / "DXCache"
            d3d.mkdir(parents=True)
            nv.mkdir(parents=True)
            (d3d / "shader1.bin").write_bytes(b"x" * 2048)
            (nv / "shader2.toc").write_bytes(b"y" * 4096)

            env = {
                "LOCALAPPDATA": str(root / "Local"),
                "USERPROFILE": str(root),
                "ProgramFiles(x86)": str(root / "PFx86"),
            }
            targets = scan_caches(env)
            non_empty = [t for t in targets if t.file_count > 0]
            self.assertEqual(len(non_empty), 2)
            report = clean_selected_targets(non_empty)
            self.assertEqual(report.deleted_files, 2)
            self.assertEqual(report.freed_bytes, 6144)
            after = scan_caches(env)
            self.assertEqual(sum(t.file_count for t in after), 0)

    def test_pcvr_readiness_tiers(self):
        ultra_snap = SystemSnapshot(
            cpu_percent=12.0,
            cpu_cores_logical=16,
            cpu_cores_physical=8,
            cpu_freq_mhz=4800,
            ram_used_bytes=8 * GIB,
            ram_total_bytes=32 * GIB,
            ram_available_bytes=24 * GIB,
            ram_percent=25.0,
            disk_free_bytes=120 * GIB,
            disk_total_bytes=500 * GIB,
            disk_percent=76.0,
            gpu=GpuSnapshot(True, "RTX 4080", 10, 2000, 16384, 52, "566.14"),
        )
        res = evaluate_pcvr_readiness(ultra_snap, runtimes=("SteamVR", "Meta Quest Link"))
        self.assertEqual(res.score, 100)
        self.assertEqual(res.tier_key, "ready.tier.ultra")
        self.assertEqual(res.preset_hz, 120)


class MainWindowUiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.catalog = TranslationCatalog()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.settings = SettingsStore(Path(self.tmp.name) / "settings.json")
        self.window = MainWindow(self.catalog, self.settings)

    def tearDown(self):
        self.window.pages["dashboard"].timer.stop()
        self.window.close()
        self.tmp.cleanup()

    def test_navigation_and_language_switch(self):
        for route in ("dashboard", "booster", "cleaner", "readiness"):
            self.window.navigate(route)
            self.assertEqual(self.window.current_route, route)
        self.window.set_language("en")
        self.assertEqual(self.window.language, "en")
        self.assertEqual(self.settings.load()["language"], "en")
        self.window.pages["readiness"].copy_btn.click()
        self.assertIn("PCVR SCORE", QApplication.clipboard().text())


if __name__ == "__main__":
    unittest.main()
