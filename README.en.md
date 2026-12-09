<p align="center">
  <img src="assets/vrpulse-banner.svg" alt="VRPulse — PCVR & Gaming Performance Studio" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/codboy-labs/VRPulse/releases/latest"><img src="https://img.shields.io/github/v/release/codboy-labs/VRPulse?color=7C3AED&label=Download%20VRPulse.exe&style=for-the-badge" alt="Latest Release" /></a>
  <a href="https://github.com/codboy-labs/VRPulse/actions"><img src="https://img.shields.io/github/actions/workflow/status/codboy-labs/VRPulse/ci-release.yml?style=for-the-badge&label=Build%20%26%20Tests" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows" alt="Windows 10/11" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-34D399?style=for-the-badge" alt="MIT License" /></a>
</p>

<p align="center">🇬🇧 English &nbsp;|&nbsp; <a href="README.md">🇷🇺 Русский</a></p>

# ⚡ VRPulse — PCVR & Gaming Performance Studio

**VRPulse** is a lightweight, open-source (MIT) portable Windows 10/11 utility engineered for **Meta Quest 2 / 3 / 3S (Link, Air Link, Virtual Desktop)**, **SteamVR**, and demanding PC games.

Zero telemetry, zero background bloat, and no risky registry hacks — just a clean single-file `VRPulse.exe` in English and Russian.

---

## ✨ Key Features

- 📊 **Live Hardware Telemetry (`System Pulse`)** — Real-time CPU load & clock speed, RAM usage, SSD space, and NVIDIA GPU load, VRAM, and temperature.
- 🚀 **1-Click VR & Game Booster** — Detects memory-hungry browsers, overlays, and launchers, calculates exact RAM usage, and gracefully closes selected apps before your VR session (**SteamVR, OVRServer, Virtual Desktop, and Windows services are strictly protected**). Includes one-click Windows *High Performance* power plan switching.
- 🧹 **Shader & VR Log Cleaner (`Stutter Fixer`)** — Safely clears corrupted/stale compiled shaders across **DirectX (`D3DSCache`)**, **NVIDIA (`DXCache`/`GLCache`)**, **AMD (`DxCache`)**, plus bloated **SteamVR** caches and **Meta Quest Link (`OVRServer`)** logs. Active locked files are automatically skipped.
- 🎯 **PCVR Readiness Score & Quest Preset Advisor** — Evaluates your PC on a 0–100 scale, detects installed VR runtimes, and recommends tailored Render Resolution (%), Refresh Rate (72 / 90 / 120 Hz), and Codec Bitrate presets.

---

## 📥 Download Portable `.exe`

Grab **`VRPulse.exe`** from the **[Latest Release](https://github.com/codboy-labs/VRPulse/releases/latest)** — no Python installation required.

> 💡 Looking for direct USB/Wi-Fi ADB Quest headset tools and APK inspection? Check out our companion app **[PIVAC BETA](https://github.com/codboy-labs/PIVAC-BETA)**.

---

## 🛠️ Run from Source

```powershell
git clone https://github.com/codboy-labs/VRPulse.git
cd VRPulse
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

---

## ⚖️ License

Released under the **[MIT License](LICENSE)** by **[codboy-labs](https://github.com/codboy-labs)**. Star ⭐ the repository if VRPulse smoothed out your VR sessions!
