"""Download CrypticBio benchmark CSVs pinned to the current repository revision.

Usage:
    python scripts/01_download_crypticbio_metadata.py            # Common + Endagered
    python scripts/01_download_crypticbio_metadata.py --all      # also CommonUnseen + Invasive

Writes files to data/raw/crypticbio/<revision>/ and appends download_log.json
with the revision SHA, URL, size and sha256 of every file.
"""
import argparse
import hashlib
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

REPO = "gmanolache/CrypticBio"
CORE = ["CrypticBio-Common.csv", "CrypticBio-Endagered.csv"]  # spelling matches publisher
LATER = ["CrypticBio-CommonUnseen.csv", "CrypticBio-Invasive.csv"]
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "crypticbio"


def current_revision() -> str:
    with urllib.request.urlopen(f"https://huggingface.co/api/datasets/{REPO}") as r:
        return json.load(r)["sha"]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="include CommonUnseen and Invasive")
    args = ap.parse_args()

    rev = current_revision()
    dest = OUT / rev
    dest.mkdir(parents=True, exist_ok=True)
    log_path = OUT / "download_log.json"
    log = json.loads(log_path.read_text()) if log_path.exists() else []

    for name in CORE + (LATER if args.all else []):
        url = f"https://huggingface.co/datasets/{REPO}/resolve/{rev}/CrypticBio-Benchmark/{name}"
        target = dest / name
        print(f"{name} ...", end=" ", flush=True)
        urllib.request.urlretrieve(url, target)
        data = target.read_bytes()
        entry = {
            "file": name,
            "revision": rev,
            "url": url,
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "downloaded_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        log.append(entry)
        print(f"{entry['bytes']:,} bytes")

    log_path.write_text(json.dumps(log, indent=2))
    print(f"Revision {rev}; log at {log_path}")


if __name__ == "__main__":
    main()
