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
  <a href="#showcase">Showcase</a> ·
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
- **Customizable glassmorphic UI:** Ships with a baked-in default wallpaper and lets you choose any custom background image in-app via **Background...**.

## Showcase

<p align="center">
  <img src="assets/showcase1.jpeg" alt="Xbox-to-Larp Cloud Saves tab showing Xbox Live pairing and cloud games list" width="49%">
  <img src="assets/showcase2.jpeg" alt="Xbox-to-Larp Import GTA VI Save tab and activity log" width="49%">
</p>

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
curl -fsSL https://raw.githubusercontent.com/Mika-Diavola/xbox-to-larp/main/xbox_to_larp.py -o xbox_to_larp.py
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip cryptography pillow
```

**Fedora / RHEL**

```bash
sudo dnf install -y python3 python3-tkinter curl
mkdir -p ~/xbox-to-larp && cd ~/xbox-to-larp
curl -fsSL https://raw.githubusercontent.com/Mika-Diavola/xbox-to-larp/main/xbox_to_larp.py -o xbox_to_larp.py
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip cryptography pillow
```

**Arch Linux**

```bash
sudo pacman -S --needed python tk curl
mkdir -p ~/xbox-to-larp && cd ~/xbox-to-larp
curl -fsSL https://raw.githubusercontent.com/Mika-Diavola/xbox-to-larp/main/xbox_to_larp.py -o xbox_to_larp.py
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip cryptography pillow
```

#### 2. Launch the application

```bash
python3 xbox_to_larp.py
```

---

## Usage

### Tab 1: Download Cloud Saves from Xbox Live

1. **Pair your Microsoft / Xbox account:** On startup, Xbox-to-Larp generates an 8-character pairing code. Click **Copy Code**, click **Open microsoft.com/link**, paste the code in your browser, and sign in with your Xbox account.
2. **Browse your titles:** Once authenticated, your Xbox Title Hub history loads automatically (with **Grand Theft Auto VI** pinned to the top if present).
3. **Download saves:** Click any title in the list and confirm the prompt. All save containers, raw atoms, reconstructed files, and a Windows Gaming Services (`wgs`) folder tree are saved to `./saves/<Game Name>__<TitleID>/`.

### Tab 2: Backup & Import GTA VI Save into LarpCity / VIctory

1. **Initialize the local save folder:** Launch LarpCity or VIctory once, load into the game so it creates its initial save containers under `data\7952987A\saves`, and close the game completely.
2. **Create a backup:** Click **Backup Save**, select your LarpCity / VIctory install directory (or `data\7952987A` folder), and verify that the structure check passes. A timestamped backup is saved into `./backups/`.
3. **Import your save:** Confirm the **Downloaded Save** path (auto-filled when you download GTA VI in Tab 1) and your **LarpCity / VIctory** directory, then click **Import Save**.

---

## How It Works

1. **OAuth Device Code & Proof-of-Possession:** Authenticates via `login.live.com` (`service::user.auth.xboxlive.com::MBI_SSL`), generates a local ECDSA P-256 keypair, signs device and XSTS requests with `Signature` headers, and caches tokens locally in `~/.xbox_to_larp_session.json`.
2. **Xbox Connected Storage Retrieval:** Queries `titlestorage.xboxlive.com` for Title ID `2035456122` / SCID `00000000-0000-0000-0000-00007952987a`, enumerates all container manifests, and downloads every binary save atom (`Save Game Data`, `Save Game Header`, etc.).
3. **LarpCity / VIctory Injection:** Maps downloaded containers into `saves/0009000000000001/00000000-0000-0000-0000-00007952987a/<Container>~<Hash>/v<N>/`, preserving existing manifest atom slot indices or generating a valid binary `manifest` automatically.

---

## Building

To compile a standalone single-file executable yourself using **PyInstaller**:

```bash
pip install pyinstaller cryptography pillow
pyinstaller --onefile --windowed --name XboxToLarp --hidden-import=PIL._tkinter_finder xbox_to_larp.py
```

The compiled binary will be output to `dist/XboxToLarp.exe` (Windows) or `dist/XboxToLarp` (Linux).