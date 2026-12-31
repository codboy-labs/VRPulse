<p align="center">
  <img src="assets/vrpulse-banner.svg" alt="VRPulse — PCVR & Gaming Performance Studio" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/codboy-labs/VRPulse/releases/latest"><img src="https://img.shields.io/github/v/release/codboy-labs/VRPulse?style=flat-square&label=Download%20VRPulse.exe" alt="Latest Release" /></a>
  <a href="https://github.com/codboy-labs/VRPulse/releases/latest"><img src="https://img.shields.io/github/downloads/codboy-labs/VRPulse/total?style=flat-square&label=downloads" alt="Downloads" /></a>
  <a href="https://github.com/codboy-labs/VRPulse/actions"><img src="https://img.shields.io/github/actions/workflow/status/codboy-labs/VRPulse/ci-release.yml?style=flat-square&label=Build%20%26%20Tests" alt="CI Status" /></a>
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=flat-square&logo=windows&logoColor=white" alt="Windows 10/11" />
  <a href="LICENSE"><img src="https://img.shields.io/github/license/codboy-labs/VRPulse?style=flat-square" alt="MIT License" /></a>
  <a href="https://github.com/codboy-labs/VRPulse/stargazers"><img src="https://img.shields.io/github/stars/codboy-labs/VRPulse?style=flat-square&label=stars" alt="Stars" /></a>
  <a href="https://github.com/codboy-labs/VRPulse/network/members"><img src="https://img.shields.io/github/forks/codboy-labs/VRPulse?style=flat-square&label=forks" alt="Forks" /></a>
</p>

<p align="center">
  ⬇️ <a href="https://github.com/codboy-labs/VRPulse/releases/latest"><strong>Скачать VRPulse.exe</strong></a> — Python не требуется
  &nbsp;·&nbsp; ⭐ <a href="https://github.com/codboy-labs/VRPulse"><strong>Star</strong></a>, если помогло
</p>

<p align="center">🇷🇺 Русский &nbsp;|&nbsp; <a href="README.en.md">🇬🇧 English</a></p>

# ⚡ VRPulse — PCVR & Gaming Performance Studio

**VRPulse** — лёгкая, полностью открытая (MIT) портативная утилита для **Windows 10/11**, созданная для владельцев **Meta Quest 2 / 3 / 3S (Link, Air Link, Virtual Desktop)**, **SteamVR** и требовательных ПК-игр.

Без телеметрии, без автозагрузки, без опасных твиков реестра — один портативный файл `VRPulse.exe` с киберпанк-интерфейсом на русском и английском языках.

---

## 🔥 Почему VRPulse скачивают перед запуском VR и игр

- 📊 **Живой мониторинг железа (`System Pulse`)** — нагрузка и частоты CPU, занятая/доступная ОЗУ, системный SSD, а также загрузка ядра, температура и видеопамять (VRAM) видеокарт NVIDIA без просадки FPS.
- 🚀 **VR & Game Booster в 1 клик** — находит прожорливые фоновые браузеры, оверлеи и лишние лаунчеры, считает сколько мегабайт ОЗУ они съедают, и аккуратно закрывает выбранные программы перед VR-сессией (**SteamVR, OVRServer, Virtual Desktop и системные процессы Windows жёстко защищены от закрытия**). Плюс быстрое переключение схемы электропитания Windows на *«Высокую производительность»*.
- 🧹 **Очистка кэша шейдеров и логов VR (`Stutter Cleaner`)** — устраняет главную причину микрофризов после обновления драйверов GPU: очищает скомпилированный кэш шейдеров **DirectX (`D3DSCache`)**, **NVIDIA (`DXCache`/`GLCache`)**, **AMD (`DxCache`)**, а также разросшийся кэш и логи **SteamVR** и **Meta Quest Link (`OVRServer`)**. Занятые системой файлы безопасно пропускаются.
- 🎯 **Индекс готовности к PCVR и советник пресетов Quest** — оценивает конфигурацию ПК по 100-балльной шкале, проверяет установленные среды (*SteamVR*, *Meta Quest Link*, *Virtual Desktop Streamer*) и выдаёт готовый пресет разрешения рендера (%), герцовки (72 / 90 / 120 Гц) и битрейта кодека.

---

## 📥 Скачать готовый `.exe`

1. Перейдите в раздел **[Releases](https://github.com/codboy-labs/VRPulse/releases/latest)**.
2. Скачайте **`VRPulse.exe`** (установка Python не требуется).
3. Запустите и выберите нужный инструмент!

> 💡 Также загляните в наш второй проект для прямого управления шлемом по USB/ADB: **[PIVAC BETA](https://github.com/codboy-labs/PIVAC-BETA)**.

---

## 🛠️ Запуск из исходников и сборка

```powershell
git clone https://github.com/codboy-labs/VRPulse.git
cd VRPulse
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

### Запуск тестов
```powershell
python -m unittest discover -s tests -v
```

### Сборка однофайлового `VRPulse.exe`
```powershell
pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean VRPulse.spec
```

---

## ⚖️ Лицензия

Проект распространяется под открытой лицензией **[MIT](LICENSE)** — авторство **[codboy-labs](https://github.com/codboy-labs)**. Если утилита помогла убрать фризы в VR — поставьте ⭐ репозиторию!
