# CITES look-alike species pilot

Does sourced diagnostic text improve frozen-encoder (BioCLIP 2) identification within
documented CITES look-alike groups, beyond species names and generic descriptions?
Full plan: [docs/plan.md](docs/plan.md). Pilot deadline: 2026-12-25.

## Layout

| Path | Contents |
| --- | --- |
| `docs/` | Plan, decision log, candidate-group audit table |
| `sources/` | CITES Checklist/Species+ snapshots, identification guides, look-alike evidence (PDFs, dated) |
| `config/` | Pinned model revisions, environment, experiment settings |
| `data/raw/` | Untouched downloads by provider (git-ignored; download logs kept) |
| `data/media/` | Selected image files (git-ignored) |
| `data/interim/` | Intermediate tables, dedup work (git-ignored) |
| `data/manifests/` | groups, observations, images, traits, splits CSVs, plus failed downloads and revised IDs |
| `data/versions/` | Frozen dataset versions (splits + traits snapshots) |
| `prompts/` | Prompt sets per condition: names (E0), generic (E1), diagnostic (E2), wrong_assignment (E3), no_names (E4) |
| `embeddings/` | Cached embeddings keyed by model revision + dataset version (git-ignored) |
| `results/E0..E5/` | Per-case predictions, raw scores, confusion counts |
| `reports/` | Pilot report, error review |
| `scripts/` | Numbered pipeline steps |
| `src/lookalike/` | Shared code |

## Setup

```bash
python -m venv .venv
.venv/Scripts/activate        # Windows; use source .venv/bin/activate elsewhere
pip install -r requirements.txt
pip freeze > requirements.lock.txt
```

## First step (download queue item 1)

```bash
python scripts/01_download_crypticbio_metadata.py
```

## Rules carried from the plan

- Save metadata before images; record repository/model revisions, never just `main`.
- Use explicit `unknown` values; keep media licenses separate from observation licenses.
- Group images by observation/individual into `specimen_cluster_id` before splitting.
- Define exclusion rules before viewing predictions; log them in `docs/decisions.md`.
- Freeze splits and trait cards before final evaluation; every later change is a new dataset version.

## Notebooks

`notebooks/01_data_exploration.ipynb` explores the first data pull: counts, observers, geography, licenses,
sample photos with labels, duplicates, GBIF overlap, CITES listing and CrypticBio coverage.

Notebook outputs (including third-party photos) are stripped on commit by a git filter. Enable it once per clone:

```bash
git config filter.nbstrip.clean "python -m jupyter nbconvert --clear-output --to notebook --stdin --stdout --log-level=ERROR"
git config filter.nbstrip.smudge cat
```
