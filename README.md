# Arachne — Desktop Spider Pet

<p align="center">
  <strong>A lightweight spider companion that lives on your desktop.</strong><br/>
  It weaves its web in the corner of your screen, hunts the worms you drop for it,
  carries them home — and levels up with every meal.
</p>

<p align="center">
  <img alt="Platform" src="https://img.shields.io/badge/platform-Windows%2010%2F11-blue">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="Dependencies" src="https://img.shields.io/badge/dependencies-none-brightgreen">
  <img alt="License" src="https://img.shields.io/badge/license-MIT-green">
</p>

---

## Features

- **True desktop overlay** — a borderless, fully transparent window that floats
  above every application, including the taskbar, while remaining
  **click-through**: your desktop stays fully usable underneath.
- **Hunting spider AI** — turn-rate-limited steering pursuit: it accelerates
  toward its prey, gives chase around the screen, catches the worm, carries
  it back to its web, and eats it.
- **Level-up system** — every meal grants XP; a `Lv` badge with an XP bar pops
  up above the spider as it grows.
- **Interactive feeding** — left-click anywhere to drop a worm at your cursor.
  Worms also wander the screen on their own when no prey is present.
- **Zero dependencies** — built only on the Python standard library
  (`tkinter` + Win32 via `ctypes`). No installation beyond Python itself.
- **Silent launch** — `Baslat.vbs` / `baslat.bat` start the pet via `pythonw`,
  so no console window ever appears.

## Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer (with `tkinter`)

## Installation

```powershell
git clone https://github.com/OldRot/arachne-desktop-pet.git
cd arachne-desktop-pet
```

## Usage

Double-click **`Baslat.vbs`** (recommended — no console window), or run:

```powershell
python spider_pet.py
```

| Control | Action |
| --- | --- |
| **Left-click** anywhere | Drop a worm at the cursor (the spider will hunt it) |
| **Esc** | Quit Arachne |

## How It Works

Arachne is a fullscreen, borderless, always-on-top Tk window using magenta
chroma transparency. It extends its Win32 window style with
`WS_EX_LAYERED | WS_EX_TRANSPARENT`, making the overlay click-through so
mouse events reach the windows below. Mouse position and button state are
polled globally via `GetCursorPos` / `GetAsyncKeyState`, steering is
simulated with a capped turn rate for natural movement, and all artwork is
drawn procedurally on a Tk canvas at render time.

```
spider_pet.py   # entire application (overlay window, AI, rendering)
Baslat.vbs      # silent launcher (pythonw)
baslat.bat      # batch launcher (pythonw)
```

## License

Released under the [MIT License](LICENSE).
