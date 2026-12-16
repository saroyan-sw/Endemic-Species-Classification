"""Overnight, unattended download of everything the pilot needs that can be fetched automatically.

Steps (each is resumable and independent; a failure is logged and the next step runs):
  1. CrypticBio benchmark CSVs (all four), pinned to the current repo revision
  2. Species+ records for the candidate taxa (CITES listing snapshot)
  3. iNaturalist taxa + observation metadata (research grade and needs_id)
  4. iNaturalist photos, openly licensed only (CC0 / CC-BY*), "large" size
  5. GBIF occurrence metadata (for provenance tracing and iNat overlap removal)
  6. Model weights: BioCLIP 2 and BioCAP, pinned revisions (safetensors + tokenizer)

Usage: python scripts/02_overnight_download.py [--skip-models] [--skip-photos]
Report: data/raw/OVERNIGHT_REPORT.md ; log: logs/overnight_<date>.log
"""
import argparse
import csv
import hashlib
import json
import subprocess
import sys
import time
import traceback
import urllib.parse
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
TODAY = date.today().isoformat()
UA = "lookalike-pilot-research/0.1 (python-urllib)"

# Provisional candidate group (plan: broad-headed map turtles)
SPECIES = [
    "Graptemys pearlensis",
    "Graptemys gibbonsi",
    "Graptemys ernsti",
    "Graptemys pulchra",
    "Graptemys barbouri",
]
OPEN_LICENSES = {"cc0", "cc-by", "cc-by-nc", "cc-by-sa", "cc-by-nc-sa", "cc-by-nd", "cc-by-nc-nd"}
MODELS = {"bioclip-2": "imageomics/bioclip-2", "biocap": "imageomics/biocap"}
MODEL_FILES = ["open_clip_config.json", "open_clip_model.safetensors", "tokenizer.json",
               "tokenizer_config.json", "special_tokens_map.json", "vocab.json", "merges.txt", "README.md"]

LOG_FILE = ROOT / "logs" / f"overnight_{TODAY}.log"
summary: dict = {}


def log(msg: str) -> None:
    line = f"{datetime.now().isoformat(timespec='seconds')} {msg}"
    print(line, flush=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def get_json(url: str, pause: float = 1.0, tries: int = 5):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = json.load(r)
            time.sleep(pause)
            return data
        except Exception as e:  # noqa: BLE001
            wait = 10 * (attempt + 1) ** 2
            log(f"  retry {attempt + 1}/{tries} for {url}: {e}; sleeping {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"failed after {tries} tries: {url}")


def download(url: str, target: Path, tries: int = 5) -> str:
    """Stream to disk with resume; return sha256."""
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_suffix(target.suffix + ".part")
    for attempt in range(tries):
        try:
            have = part.stat().st_size if part.exists() else 0
            headers = {"User-Agent": UA}
            if have:
                headers["Range"] = f"bytes={have}-"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                mode = "ab" if have and r.status == 206 else "wb"
                with open(part, mode) as f:
                    while chunk := r.read(1 << 20):
                        f.write(chunk)
            part.replace(target)
            h = hashlib.sha256()
            with open(target, "rb") as f:
                while chunk := f.read(1 << 20):
                    h.update(chunk)
            return h.hexdigest()
        except Exception as e:  # noqa: BLE001
            wait = 10 * (attempt + 1) ** 2
            log(f"  retry {attempt + 1}/{tries} for {url}: {e}; sleeping {wait}s")
            time.sleep(wait)
    raise RuntimeError(f"failed after {tries} tries: {url}")


def failed(provider: str, url: str, reason: str) -> None:
    with open(ROOT / "data" / "manifests" / "failed_downloads.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), provider, url, reason, "pending"])


# ---------------------------------------------------------------- steps
def step_crypticbio():
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "01_download_crypticbio_metadata.py"), "--all"],
                       capture_output=True, text=True)
    log(r.stdout.strip())
    if r.returncode:
        raise RuntimeError(r.stderr)
    summary["crypticbio"] = r.stdout.strip().splitlines()[-1]


def step_speciesplus():
    out = RAW / "cites" / f"speciesplus_{TODAY}"
    out.mkdir(parents=True, exist_ok=True)
    found = {}
    genus = urllib.parse.quote(SPECIES[0].split()[0])
    for taxonomy in ("cites_eu",):
        page, concepts = 1, []
        while True:
            d = get_json(f"https://www.speciesplus.net/api/v1/taxon_concepts?taxonomy={taxonomy}"
                         f"&taxon_concept_query={genus}&per_page=100&page={page}")
            concepts += d.get("taxon_concepts", [])
            if len(d.get("taxon_concepts", [])) < 100:
                break
            page += 1
        (out / f"search_{genus}.json").write_text(json.dumps(concepts, indent=1), encoding="utf-8")
    for c in concepts:
        if c.get("full_name") in SPECIES or c.get("rank_name") == "GENUS":
            detail = get_json(f"https://www.speciesplus.net/api/v1/taxon_concepts/{c['id']}")
            (out / f"taxon_{c['id']}_{c['full_name'].replace(' ', '_')}.json").write_text(
                json.dumps(detail, indent=1), encoding="utf-8")
            found[c["full_name"]] = c["id"]
    missing = [s for s in SPECIES if s not in found]
    summary["speciesplus"] = f"{len(found)} records saved to {out.relative_to(ROOT)}; missing: {missing or 'none'}"
    log("  " + summary["speciesplus"])


def inat_taxa() -> dict:
    out = RAW / "inaturalist"
    path = out / f"taxa_{TODAY}.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    taxa = {}
    for name in SPECIES:
        d = get_json("https://api.inaturalist.org/v1/taxa?" + urllib.parse.urlencode(
            {"q": name, "rank": "species", "per_page": 5, "all_names": "true"}))
        match = [t for t in d["results"] if t["name"] == name]
        taxa[name] = match[0] if match else None
        if not match:
            log(f"  iNat: no exact taxon for {name}")
    path.write_text(json.dumps(taxa, indent=1), encoding="utf-8")
    return taxa


def step_inat_metadata():
    taxa = inat_taxa()
    out = RAW / "inaturalist" / f"observations_{TODAY}"
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    for name, t in taxa.items():
        if not t:
            continue
        path = out / f"{name.replace(' ', '_')}.jsonl"
        if path.exists():
            counts[name] = sum(1 for _ in open(path, encoding="utf-8"))
            continue
        rows, id_above = [], 0
        while True:
            d = get_json("https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode({
                "taxon_id": t["id"], "quality_grade": "research,needs_id", "per_page": 200,
                "order_by": "id", "order": "asc", "id_above": id_above}))
            res = d["results"]
            rows += res
            if len(res) < 200:
                break
            id_above = res[-1]["id"]
        tmp = path.with_suffix(".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        tmp.replace(path)
        counts[name] = len(rows)
        log(f"  iNat {name}: {len(rows)} observations")
    summary["inat_observations"] = counts


def step_inat_photos():
    obs_dir = RAW / "inaturalist" / f"observations_{TODAY}"
    media = ROOT / "data" / "media" / "inaturalist"
    manifest = ROOT / "data" / "interim" / "inat_photos.csv"
    manifest.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if manifest.exists():
        with open(manifest, encoding="utf-8") as f:
            done = {row["photo_id"] for row in csv.DictReader(f) if row["status"] in ("ok", "skipped_license")}
    new_file = not manifest.exists()
    fields = ["photo_id", "observation_id", "species", "quality_grade", "observer_login", "observed_on",
              "captive", "obs_license", "photo_license", "attribution", "media_url", "local_path", "sha256", "status"]
    stats = {"ok": 0, "skipped_license": 0, "failed": 0, "already": len(done)}
    with open(manifest, "a", newline="", encoding="utf-8") as mf:
        w = csv.DictWriter(mf, fieldnames=fields)
        if new_file:
            w.writeheader()
        for path in sorted(obs_dir.glob("*.jsonl")):
            species = path.stem.replace("_", " ")
            for line in open(path, encoding="utf-8"):
                o = json.loads(line)
                for p in o.get("photos", []):
                    pid = str(p["id"])
                    if pid in done:
                        continue
                    url = (p.get("url") or "").replace("/square.", "/large.")
                    row = {"photo_id": pid, "observation_id": o["id"], "species": species,
                           "quality_grade": o.get("quality_grade"), "observer_login": (o.get("user") or {}).get("login"),
                           "observed_on": o.get("observed_on"), "captive": o.get("captive"),
                           "obs_license": o.get("license_code"), "photo_license": p.get("license_code"),
                           "attribution": p.get("attribution"), "media_url": url, "local_path": "", "sha256": "", "status": ""}
                    if (p.get("license_code") or "").lower() not in OPEN_LICENSES:
                        row["status"] = "skipped_license"
                        stats["skipped_license"] += 1
                    else:
                        ext = Path(urllib.parse.urlparse(url).path).suffix or ".jpg"
                        target = media / species.replace(" ", "_") / f"{o['id']}_{pid}{ext}"
                        try:
                            row["sha256"] = download(url, target, tries=3)
                            row["local_path"] = str(target.relative_to(ROOT)).replace("\\", "/")
                            row["status"] = "ok"
                            stats["ok"] += 1
                        except Exception as e:  # noqa: BLE001
                            row["status"] = "failed"
                            stats["failed"] += 1
                            failed("inaturalist", url, str(e))
                        time.sleep(1.0)  # stay well under iNat media limits
                    w.writerow(row)
                    mf.flush()
                    done.add(pid)
    summary["inat_photos"] = stats
    log(f"  iNat photos: {stats}")


def step_gbif():
    out = RAW / "gbif" / f"occurrences_{TODAY}"
    out.mkdir(parents=True, exist_ok=True)
    counts = {}
    for name in SPECIES:
        m = get_json("https://api.gbif.org/v1/species/match?" + urllib.parse.urlencode({"name": name, "strict": "true"}), pause=0.3)
        (out / f"match_{name.replace(' ', '_')}.json").write_text(json.dumps(m, indent=1), encoding="utf-8")
        key = m.get("usageKey")
        if not key:
            log(f"  GBIF: no match for {name}")
            continue
        rows, offset = [], 0
        while True:
            d = get_json(f"https://api.gbif.org/v1/occurrence/search?taxonKey={key}&limit=300&offset={offset}", pause=0.3)
            rows += d["results"]
            if d.get("endOfRecords") or not d["results"]:
                break
            offset += 300
        with open(out / f"{name.replace(' ', '_')}.jsonl", "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        counts[name] = {"records": len(rows), "with_images": sum(1 for r in rows if r.get("media"))}
        log(f"  GBIF {name}: {counts[name]}")
    summary["gbif"] = counts


def step_models():
    out_root = ROOT / "models"
    res = {}
    for short, repo in MODELS.items():
        info = get_json(f"https://huggingface.co/api/models/{repo}")
        sha = info["sha"]
        available = {s["rfilename"] for s in info.get("siblings", [])}
        dest = out_root / short / sha
        files = {}
        for fn in MODEL_FILES:
            if fn not in available:
                continue
            target = dest / fn
            if target.exists():
                files[fn] = "present"
                continue
            log(f"  {repo}@{sha[:8]} {fn}")
            files[fn] = download(f"https://huggingface.co/{repo}/resolve/{sha}/{fn}", target)
        (dest / "download_log.json").write_text(json.dumps(
            {"repo": repo, "revision": sha, "files": files, "date": TODAY}, indent=1), encoding="utf-8")
        res[short] = f"{repo}@{sha}"
    summary["models"] = res


def write_report(status: dict):
    lines = [f"# Overnight download report ({TODAY})", "",
             "| Step | Status |", "| --- | --- |"]
    lines += [f"| {k} | {v} |" for k, v in status.items()]
    lines += ["", "## Details", "", "```json", json.dumps(summary, indent=2, default=str), "```", "",
              "Not downloaded automatically: cites.org PDFs (site blocks automated clients). "
              "Download manually into sources/: CoP19 Prop. 24, CAN-CITES Turtle Guide, SC71 Doc. 21."]
    (RAW / "OVERNIGHT_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-models", action="store_true")
    ap.add_argument("--skip-photos", action="store_true")
    args = ap.parse_args()
    LOG_FILE.parent.mkdir(exist_ok=True)
    steps = [("crypticbio", step_crypticbio), ("speciesplus", step_speciesplus),
             ("inat_metadata", step_inat_metadata), ("gbif", step_gbif)]
    if not args.skip_photos:
        steps.append(("inat_photos", step_inat_photos))
    if not args.skip_models:
        steps.append(("models", step_models))
    status = {}
    for name, fn in steps:
        log(f"== {name}")
        t0 = time.time()
        try:
            fn()
            status[name] = f"ok ({time.time() - t0:.0f}s)"
        except Exception as e:  # noqa: BLE001
            status[name] = f"FAILED: {e}"
            log(traceback.format_exc())
        write_report(status)
    log(f"== done: {status}")


if __name__ == "__main__":
    main()
