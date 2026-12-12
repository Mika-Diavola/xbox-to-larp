<p align="center">
  <img src="assets/xbox-to-larp-header.png" alt="Xbox Series X transitioning into a neon palm-tree PC monitor" width="100%">
</p>

<h1 align="center">Xbox-to-Larp</h1>

<p align="center">
  <strong>From Xbox Series X|S saves to PC. Your progress, carried over.</strong>
</p>

<p align="center">
  An all-in-one desktop save manager &amp; importer for Grand Theft Auto VI and LarpCity / VIctory.
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#getting-started">Getting Started</a> ·
  <a href="#usage">Usage</a> ·
  <a href="#how-it-works">How It Works</a> ·
  <a href="#building">Building</a>
</p>

---

## Overview

**Xbox-to-Larp** is an all-in-one desktop application that connects directly to Xbox Live, downloads your Xbox Connected Storage cloud saves, backs up your local **LarpCity / VIctory** save directory, and imports your Grand Theft Auto VI save data into the local PC save structure.

It bridges the gap between Xbox Connected Storage and LarpCity / VIctory's local Connected Storage implementation—no separate CLI exporter or manual ZIP packaging required.

## Features

- **All-in-one desktop GUI:** Sign in to Xbox Live, browse your play history, download cloud saves, back up local saves, and import into LarpCity / VIctory from a single window.
- **Standalone Windows executable:** Windows users can simply download and run `XboxToLarp.exe` with no Python installation required.
- **Cross-platform Linux support:** Linux users can run `xbox_to_larp.py` directly using Python 3.10+.
- **Built-in Xbox Live pairing:** Authenticates via Microsoft OAuth Device Code flow (`microsoft.com/link`) with ECDSA P-256 Proof-of-Possession signing and session caching.
- **One-click save backup & smart import:** Validates your local `7952987A` save structure, creates timestamped backups into `./backups`, and injects `Save Game Data` and `Save Game Header` atoms cleanly.
- **Container & manifest aware:** Reuses existing LarpCity / VIctory container directories and atom ordering when present, or generates a compatible Connected Storage `manifest` automatically.

## Getting Started

### Windows (`XboxToLarp.exe`)

Windows users do **not** need Python or any external libraries installed.

1. Download **`XboxToLarp.exe`** from the [Releases](https://github.com/Mika-Diavola/xbox-to-larp/releases) page and place it in its own folder (downloaded saves and backups will be stored in `./saves` and `./backups` next to the app).
2. Double-click **`XboxToLarp.exe`** to launch the application.

### Linux (`xbox_to_larp.py`)

Linux users can run **`xbox_to_larp.py`** directly with Python.

#### Requirements

- **Python 3.10 or newer**
- **`python3-tk`** (system Tkinter GUI package)
- **`cryptography`** (required for Xbox Live Proof-of-Possession signing)
- **`pillow`** (optional, enables frosted-glass blur and custom background images)

#### 1. Install dependencies & download `xbox_to_larp.py`

**Debian / Ubuntu**

```bash
sudo apt update && sudo apt install -y python3 python3-tk python3-venv curl
mkdir -p ~/xbox-to-larp && cd ~/xbox-to-larp
curl -fsSL [https://raw.githubusercontent.com/Mika-Diavola/xbox-to-larp/main/xbox_to_larp.py](https://raw.githubusercontent.com/Mika-Diavola/xbox-to-larp/main/xbox_to_larp.py) -o xbox_to_larp.py
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip cryptography pillow
