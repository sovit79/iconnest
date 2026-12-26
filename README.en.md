<p align="center"><img src="docs/images/banner.png" alt="IconNest — a search & classify engine that tidies scattered desktop icons into per-monitor grids" width="100%"/></p>

<h1 align="center">IconNest — Desktop Icon Classifier & Organizer</h1>

<p align="center">
  <a href="README.md">한국어</a> ·
  <a href="README.en.md">English</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.es.md">Español</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/platform-Windows-0ea5e9" alt="Platform: Windows"/>
  <img src="https://img.shields.io/badge/license-Proprietary-22d3ee" alt="License: Proprietary"/>
  <img src="https://img.shields.io/badge/languages-33-f59e0b" alt="33 UI languages"/>
  <a href="https://github.com/sovit79/iconnest/releases"><img src="https://img.shields.io/github/v/release/sovit79/iconnest?color=FF8C1A&label=release" alt="Release"/></a>
</p>

IconNest reads the **live desktop ListView** on Windows, scans every icon, auto-classifies it (games / programs / documents / media / archives / folders), then arranges them into clean clusters per monitor. Files never move — only icon coordinates change, and undo is always available.

> **💜 Show support for $0.99** — the installer is **free for everyone** from this repo's [Releases](https://github.com/sovit79/iconnest/releases). If you like the app, consider buying it on the [Microsoft Store for $0.99](https://apps.microsoft.com/detail/9NXLTNRFBF19). Free and paid builds are 100% feature-identical; a purchase simply funds development and updates.

- Microsoft Store: https://apps.microsoft.com/detail/9NXLTNRFBF19 *(live after approval)*
- Homepage: https://sovit79.github.io/iconnest/
- Privacy policy: https://gist.github.com/sovit79/3b83b223400a22b45cf51ac18502532e (`docs/PRIVACY_POLICY_KO.md`)
- Releases (free installer): https://github.com/sovit79/iconnest/releases

## ⬇️ Download & install (Windows 10/11 x64)

| File | Size | When to use |
|---|---|---|
| **[IconNest-Setup-1.2.1.exe](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest-Setup-1.2.1.exe)** | 15.7 MB | Normal install — recommended |
| [IconNest_1.2.1_x64.msix](https://github.com/sovit79/iconnest/releases/download/v1.2.1/IconNest_1.2.1_x64.msix) | 21.0 MB | If you need the MSIX app package |

1. Download the exe and run it. If SmartScreen warns, click **More info → Run anyway** (the installer's signing certificate is still new/self-signed, so the warning is expected)
2. Next → Install. It installs to `%LOCALAPPDATA%\Programs\IconNest` with **no admin rights needed**
3. Launch it, then press **Ctrl+Alt+I** or right-click the tray icon → tidy now

Verify the checksum (PowerShell):
```powershell
Get-FileHash "$env:USERPROFILE\Downloads\IconNest-Setup-1.2.1.exe" -Algorithm SHA256
# 94cfc21baff5188140d83abb1c29b1b1445f7a2ad451ffb51e42b10bea8ceb61
```

## ☕ Sponsor (Solana)

```
7ezFFRe8fvEPPFySXcgUZoh9sHWN7De7gDCEVceVgDGm
```

One address receives SOL, USDC and USDT (SPL network). Sending on any **non-SPL network is unrecoverable**, and anyone quoting a different address is a scammer. A Store purchase remains the best support; crypto comes second.

## Screenshots

<p align="center"><img src="shots/hero.png" alt="IconNest hero" width="900"/></p>

| Classified desktop (game / program / document columns) | Main window (evidence column + ⌕web badges) |
|---|---|
| <img src="shots/store_01_desktop.png" alt="Organized desktop" width="460"/> | <img src="shots/store_02_window.png" alt="Main window" width="460"/> |
| **Per-monitor assignment dialog** | **Live switching across 33 languages** |
| <img src="shots/store_03_assign.png" alt="Screen assignment" width="460"/> | <img src="shots/store_04_language.png" alt="Language picker" width="460"/> |

## Why it beats plain sorters

| | Sort tools | IconNest |
|---|---|---|
| Knows *what* an icon is | ✕ (name/extension only) | ✓ PE version info + uninstall registry + link targets + web search |
| Game vs launcher | ✕ | ✓ (Steam client = program, steam:// title = game) |
| Multi-monitor strategy | flat grid | auto-keep / gather to one screen / **per-category screen assignment** |
| Transparency | none | classification evidence column (rule/cache/web + score), `⌕web` badge |
| Undo | limited | full snapshot based |
| Languages | — | **33 UI languages**, OS language auto-detect, live switching |

```
scan → classify (cached) → [web enrichment] → layout/screen decision → apply → (undo)
```

## Architecture

```
launcher.py            entry point (PyInstaller)
iconnest/
  desk.py              SHELLDLL_DefView → SysListView32 remote read/write (VirtualAllocEx)
  resolve.py           real desktop folders (CSIDL 0x0+0x19) → name→path matching
  win.py               PE version info, uninstall registry → publisher DB
  classify.py          rules → web search (DDG, no key) → cache with provenance
  layout.py            grid/groups/dock, screen split, same-kind clustering
  pipeline.py          scan / apply_layout / undo — Explorer snap-lattice correction
  i18n.py              33-language tables, LANGID auto-detect
  tray.py              tray + global hotkey (Ctrl+Alt+I), pure ctypes
  app.py               tkinter GUI (dark theme, color-coded table, screen dialogs)
```

## Build

```powershell
.venv\Scripts\python.exe -m PyInstaller --noconfirm --clean IconNest.spec
"%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" installer\iconnest.iss
makeappx pack /d build\stage /p build\IconNest_1.2.0_x64.msix /o   # unsigned, for Store upload
```

## Store & license

Submission assets: [STORE.md](STORE.md). The code is proprietary (all rights reserved) — the source is published for viewing and reference only; copying, modifying, redistributing, reselling, or creating derivative works requires prior written permission. The **IconNest name and the Microsoft Store listing are separate from the code**. If the app earned your keep on your desktop, buying it once on the Store is the best thank-you.

Related: [GridTile](https://github.com/sovit79/gridtile) · [session-tracker](https://github.com/sovit79/session-tracker)
