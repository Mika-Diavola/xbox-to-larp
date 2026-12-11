import json
import os
import shutil
import struct
import sys
import zipfile
from pathlib import Path


def parse_wgs_containers(zf: zipfile.ZipFile, prefix: str) -> dict:
    """Map container display names (e.g., SARC0015, Player) to their WGS folder & container.1 bytes."""
    wgs_root = f"{prefix}/wgs/"
    container_map = {}

    for name in zf.namelist():
        if name.startswith(wgs_root) and name.endswith("/container.1"):
            raw = zf.read(name)
            # container.1 stores UTF-16LE display name starting at offset 8
            utf16_part = raw[8:264]
            display_name = utf16_part.decode("utf-16le", errors="ignore").split("\x00")[0].strip()
            if display_name:
                container_map[display_name] = {
                    "wgs_dir": os.path.dirname(name),
                    "container_1": raw,
                }
    return container_map


def find_existing_v_dir(container_dir: Path) -> Path | None:
    """Return the highest-numbered v* folder inside a LarpCity container directory."""
    if not container_dir.exists():
        return None
    v_dirs = [
        d for d in container_dir.iterdir()
        if d.is_dir() and d.name.startswith("v") and d.name[1:].isdigit()
    ]
    if not v_dirs:
        return None
    return max(v_dirs, key=lambda d: int(d.name[1:]))


def build_larp_manifest(atom_0_size: int, atom_1_size: int) -> bytes:
    """
    Build a fallback LarpCity Connected Storage v-folder manifest when seeding
    a new slot that LarpCity has not initialized yet.
    """
    # Standard 2-atom Connected Storage manifest layout (Save Game Data = 0, Save Game Header = 1)
    header = struct.pack("<IIII", 1, 2, 0, 0)
    entry_0 = "Save Game Data".encode("utf-16le").ljust(128, b"\x00") + struct.pack("<II", 0, atom_0_size)
    entry_1 = "Save Game Header".encode("utf-16le").ljust(128, b"\x00") + struct.pack("<II", 1, atom_1_size)
    return header + entry_0 + entry_1


def convert_zip_to_larp(zip_path: Path, target_7952987a_dir: Path):
    if not zip_path.exists():
        raise FileNotFoundError(f"ZIP not found: {zip_path}")

    saves_scid_dir = (
        target_7952987a_dir
        / "saves"
        / "0009000000000001"
        / "00000000-0000-0000-0000-00007952987a"
    )
    storage_dir = target_7952987a_dir / "storage"
    saves_scid_dir.mkdir(parents=True, exist_ok=True)
    storage_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        root_dirs = {n.split("/")[0] for n in zf.namelist() if "/" in n}
        prefix = sorted(root_dirs)[0]
        report = json.loads(zf.read(f"{prefix}/inspection_report.json"))
        wgs_map = parse_wgs_containers(zf, prefix)

        # Index any existing LarpCity container folders (<Name>~<hash>)
        existing_containers = {}
        for item in saves_scid_dir.iterdir():
            if item.is_dir() and "~" in item.name:
                base_name = item.name.split("~", 1)[0]
                existing_containers[base_name] = item

        converted_count = 0
        for blob in report["blobs"]:
            display_name = blob["display_name"]
            atoms = {a["atom_name"]: a for a in blob["atoms"]}

            if "Save Game Data" not in atoms or "Save Game Header" not in atoms:
                print(f"[SKIP] {display_name}: missing expected Save Game Data/Header atoms")
                continue

            data_bytes = zf.read(f"{prefix}/{atoms['Save Game Data']['output_relative_path']}")
            hdr_bytes = zf.read(f"{prefix}/{atoms['Save Game Header']['output_relative_path']}")

            # Use LarpCity's existing <Name>~<hash> folder if present; otherwise derive from WGS GUID
            if display_name in existing_containers:
                c_dir = existing_containers[display_name]
            else:
                wgs_guid = (
                    os.path.basename(wgs_map[display_name]["wgs_dir"])[:16].lower()
                    if display_name in wgs_map
                    else f"{abs(hash(display_name)):016x}"[:16]
                )
                c_dir = saves_scid_dir / f"{display_name}~{wgs_guid}"
                c_dir.mkdir(parents=True, exist_ok=True)

            v_dir = find_existing_v_dir(c_dir)
            if v_dir is None:
                v_dir = c_dir / "v1"
                v_dir.mkdir(parents=True, exist_ok=True)

            # Determine which file index (0 vs 1) holds Data vs Header if a manifest already exists
            manifest_path = v_dir / "manifest"
            data_idx, hdr_idx = "0", "1"
            if manifest_path.exists():
                m_bytes = manifest_path.read_bytes()
                hdr_pos = m_bytes.find("Save Game Header".encode("utf-16le"))
                dat_pos = m_bytes.find("Save Game Data".encode("utf-16le"))
                if hdr_pos != -1 and dat_pos != -1 and hdr_pos < dat_pos:
                    hdr_idx, data_idx = "0", "1"

            (v_dir / data_idx).write_bytes(data_bytes)
            (v_dir / hdr_idx).write_bytes(hdr_bytes)

            if not manifest_path.exists():
                manifest_path.write_bytes(build_larp_manifest(len(data_bytes), len(hdr_bytes)))

            converted_count += 1
            print(f"[OK] {display_name} -> {c_dir.name}/{v_dir.name} (Data={len(data_bytes)}B, Header={len(hdr_bytes)}B)")

    print(f"\nDone. Converted {converted_count} containers into: {target_7952987a_dir}")


if __name__ == "__main__":
    zip_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("Grand Theft Auto VI__2035456122.zip")
    out_dir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("converted_larp_7952987A")
    convert_zip_to_larp(zip_file, out_dir)