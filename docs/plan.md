# CITES look-alike species research plan

Prepared 15 December 2026. Target milestone 25 December 2026.

## Objective

Test whether sourced diagnostic descriptions improve pretrained-model identification within documented look-alike groups, beyond species names and generic descriptions. Use frozen encoders and a small, auditable dataset for the first experiment.

December 25 is interpreted as the pilot deadline. Species selection remains provisional. Dataset sizes below are collection targets and estimates, not confirmed availability. This file specifies the work and download order. Dataset acquisition and experiments remain to be performed.

## Task definition

Input consists of a specimen photograph, a predefined candidate group, reference descriptions for every candidate, and optional labeled support photographs. Output is a ranked list of species and raw scores. The primary task assumes the correct candidate group is supplied. Evaluate collection-wide identification separately when several groups exist.

Predict species identity. Record endemism with its named geographic region and source. Record CITES listing information with its source and snapshot date. These fields describe different properties and require their own evidence.

## First download queue

| Order | Resource | Download first | Purpose and limit |
| --- | --- | --- | --- |
| 1 | CrypticBio benchmark metadata | Common and Endagered CSVs, approximately 4.02 MB and 795 kB | Inspect species and confusion groups, then sample 50–100 images for pipeline checks. CITES relevance requires a separate check. |
| 2 | CITES Checklist, Species+, identification materials | Records and identification pages for candidate taxa, including synonyms and source dates | Establish candidate groups and create sourced trait cards. |
| 3 | iNaturalist selected-taxon observations | Metadata first for 2–3 candidate groups, then 10–20 independent observations per species for audit | Select a viable group before expanding to the pilot collection. |
| 4 | Curated iNaturalist pilot subset | Aim for 60 independent observations per species across 2–4 species | Main pilot dataset, with original observation metadata and media licenses. |
| 5 | GBIF selected-taxon records and media | Only records needed to fill verified gaps or add independent sources | Trace original providers and remove overlap with iNaturalist. |
| 6 | CrypticBio CommonUnseen metadata | Approximately 3.47 MB, after the core pilot | Additional comparison. The publisher's unseen label must be checked against the particular checkpoint under evaluation. |

### Direct metadata links

- [CrypticBio-Common.csv](https://huggingface.co/datasets/gmanolache/CrypticBio/resolve/main/CrypticBio-Benchmark/CrypticBio-Common.csv)
- [CrypticBio-Endagered.csv](https://huggingface.co/datasets/gmanolache/CrypticBio/resolve/main/CrypticBio-Benchmark/CrypticBio-Endagered.csv)
- [CrypticBio-CommonUnseen.csv](https://huggingface.co/datasets/gmanolache/CrypticBio/resolve/main/CrypticBio-Benchmark/CrypticBio-CommonUnseen.csv)
- [CrypticBio-Invasive.csv](https://huggingface.co/datasets/gmanolache/CrypticBio/resolve/main/CrypticBio-Benchmark/CrypticBio-Invasive.csv), approximately 1.79 MB, optional later comparison.

The spelling Endagered matches the published filename. These CSVs contain metadata and image references. Image bytes need a separate selected download. The four benchmark CSVs total approximately 10.1 MB. Record the repository revision when downloading because main can change.

The full CrypticBio collection is much larger. Start with the benchmark CSVs and selected-taxon queries. Check whether shortlisted taxa appear in the small CSVs before assuming coverage. The full dataset card lists CC BY-NC 4.0. Preserve per-media licensing and attribution for any downloaded images. Reassess permissions before commercial reuse.

Sources and tools for the download queue

- [CrypticBio benchmark directory](https://huggingface.co/datasets/gmanolache/CrypticBio/tree/main/CrypticBio-Benchmark)
- [CrypticBio dataset card](https://huggingface.co/datasets/gmanolache/CrypticBio)
- [CrypticBio curation repository](https://github.com/georgianamanolache/crypticbio)
- [CITES Checklist](https://checklist.cites.org/)
- [Species+](https://speciesplus.net/)
- [CITES identification materials](https://cites.org/eng/imp/identification_materials/index.php)
- [iNaturalist API documentation](https://www.inaturalist.org/api)
- [GBIF occurrence API](https://techdocs.gbif.org/en/openapi/v1/occurrence)

## Species selection and feasibility gate

Start with the original look-alike document if available. Its exact identity remains unresolved. A provisional alternative is the broad-headed map turtle group, including Graptemys pearlensis, G. gibbonsi, G. ernsti, G. pulchra, and G. barbouri. Audit 2–3 candidate groups before committing.

For every proposed pair, record a source describing the resemblance, the relevant specimen form, visible diagnostic differences, and age or sex restrictions. A shared genus or similar embedding is insufficient evidence for a documented look-alike pair.

Inspect a balanced sample without using model accuracy to choose the group. Record whether labels depend on geography, whether diagnostic features appear in photographs, and whether expert review is available. Resolve synonyms and taxonomic changes before assigning class IDs.

Choose a group with usable visual differences and enough independent, attributable observations. If the turtle group fails, apply the same criteria to another documented group. Usable image counts for the proposed turtles have not yet been verified.

References for the provisional group

- [CITES CoP19 Proposal 24](https://cites.org/sites/default/files/documents/E-CoP19-Prop-24.pdf), especially its similar-species discussion. Use current Checklist records for listing status.
- [CITES turtle identification guide](https://cites.org/sites/default/files/vc-files/files/CAN-CITES_Turtle_Guide.pdf)
- [CITES specimen-photography guidance](https://cites.org/sites/default/files/eng/com/sc/71/E-SC71-21.pdf)

## Dataset construction

1. Resolve accepted names and source taxon IDs. Save metadata before downloading images.
2. Sample 10–20 independent observations per species for manual feasibility review. Include varied views and image quality.
3. Expand the selected group toward 60 independent observations per species. For 60, allocate 20 support, 20 development, and 20 test observations. Assign whole clusters, accepting count deviations where necessary.
4. A smaller 30-observation collection can use 10 support, 10 development, and 10 test cases per species. Treat its results as feasibility evidence. Never duplicate observations to fill a split.
5. Group all images from one observation or known individual. Deduplicate exact and near-identical media across providers. Keep known repeated captive specimens together. Separate contributors or sessions when feasible and report the achieved separation.
6. Use species-level IDs with recorded evidence. Research-grade status alone does not prove that a photograph contains sufficient identifying features. Keep label confidence and visual identifiability as separate annotations.
7. Keep uncertain cases with explicit flags. Define exclusion rules before viewing model predictions and report exclusions.
8. Freeze splits and trait cards before final evaluation. Record every later change as a new dataset version.

### Required records

| File | Fields |
| --- | --- |
| groups.csv | group_id, species_id, accepted_name, synonyms, taxon_ids, specimen_form, lookalike_source, source_page, listing_source, listing_snapshot_date, endemic_region, endemic_source |
| observations.csv | observation_id, original_provider, original_url, species_id, contributor_id, specimen_cluster_id, date, captive_status, location_type, label_evidence, label_confidence |
| images.csv | image_id, observation_id, media_url, local_path, media_license, creator, sha256, perceptual_hash, view, age_if_known, quality_flags |
| traits.csv | species_id, trait_id, description, body_region, required_view, age_sex_conditions, source_url, source_page |
| splits.csv | specimen_cluster_id, split, dataset_version |

Use unknown values explicitly. Preserve attribution and media license independently of observation licenses. Track failed downloads and revised identifications.

Public biodiversity images may overlap model pretraining. Audit available source identifiers against training manifests where practical. A project-level held-out set does not establish independence from pretraining. Record unresolved overlap and plan an independently captured, verified test set for the larger study.

## Model download order

1. [BioCLIP 2](https://huggingface.co/imageomics/bioclip-2), main frozen image and text encoder.
2. [BioCAP](https://huggingface.co/imageomics/biocap), replication of the description experiment if time permits. Follow its official implementation for task-specific projection and preprocessing.
3. General CLIP control and [BioCLIP 2.5 Huge](https://huggingface.co/imageomics/bioclip-2.5-vith14), expanded comparisons after the pilot.

Pin model revisions, library versions, tokenizer, input resolution, preprocessing, and normalization. Cache embeddings and start with small GPU batches. Measure actual memory use and throughput. Models with different architectures or training corpora cannot isolate the effect of one training intervention through direct comparison alone.

## Experiments

Use the same candidate species and held-out observations for all methods.

| ID | Method | Purpose |
| --- | --- | --- |
| E0 | Species-name prompts | Main zero-shot baseline |
| E1 | Names plus generic descriptions | Control for additional descriptive text |
| E2 | Names plus sourced diagnostic descriptions | Primary research hypothesis |
| E3 | Names plus diagnostic descriptions assigned to the wrong candidate | Control for whether the correct traits matter |
| E4 | Diagnostic descriptions without species names | Assess reliance on names |
| E5 | Frozen image prototypes using 1, 3, and 5 support observations per species | Practical few-shot comparator |

Write 3–6 short sourced traits per species. Match text length and structure across candidates. Keep every prompt within the tokenizer's context limit. Use multiple fixed permutations for E3 where group size permits. Treat trait presence, absence, and visibility as manual annotations unless a separate trait predictor is validated.

For E5, normalize image embeddings, average support embeddings per class, then normalize the resulting prototype. Predict by cosine similarity. Repeat support sampling with seeds 42, 43, 44, 45, and 46. Keep support, development, and test observations disjoint. Repeated seeds measure support-selection variability.

For the text experiment, define a normalized text embedding for each short prompt and average its cosine similarity with the image embedding over the prescribed prompts. Keep aggregation fixed across controls. A possible fusion is S(c,x) = s_name(c,x) + lambda * s_description(c,x). Select lambda from {0, 0.25, 0.5, 1, 2} on development observations only. Use the same tuning budget for generic and diagnostic descriptions. Log all tested configurations.

Primary comparison is E2 versus E0. E1 and E3 determine whether any benefit depends on correct diagnostic content. Report E4 and E5 as additional evidence. A high similarity score alone does not show that the model located a particular trait.

## Evaluation and interpretation

- Report balanced accuracy, per-species recall, confusion counts, and exact observation counts.
- Compare methods on the same cases. Count wrong-to-right and right-to-wrong changes.
- Show performance by diagnostic-view availability and source where sample sizes permit.
- Use paired confidence intervals at the observation or higher dependency-cluster level. Report small subgroup results descriptively.
- Ten test cases per species in a two-species problem give 20 total cases. One changed prediction moves total accuracy by five percentage points.
- Repeated support seeds do not increase the number of independent test animals.
- Review incorrect cases for missing features, poor images, background dependence, label uncertainty, and true visual confusion.
- Softmax scores require separate calibration evaluation before being presented as probabilities of correctness.
- Avoid revising prompts after inspecting final test errors. Use a new test version for later confirmatory evaluation.

For the full study, use pilot paired disagreements to plan test size around a meaningful improvement. Include several look-alike groups and an independent source or newly captured test set. Generalization across groups needs groups held out from method tuning.

## Calendar

| Date | Work | Deliverable |
| --- | --- | --- |
| Dec 15–16 | Download small metadata, audit candidate groups, load BioCLIP 2 | Candidate table, sample audit, working inference |
| Dec 17–18 | Collect selected images, recover provenance, deduplicate, draft traits | Audited manifests and sourced descriptions |
| Dec 19 | Freeze splits and prompts, extract embeddings | Versioned data and cached embeddings |
| Dec 20–21 | Run name and prototype baselines | Per-case predictions and confusion counts |
| Dec 22–23 | Run description controls and optional BioCAP replication | Paired result table |
| Dec 24–25 | Reproduce results and analyze failures | Pilot report and next-experiment decision |

Completion means reproducible results, traceable inputs, frozen splits, source-backed descriptions, and a clear account of uncertainties. A zero or negative text benefit is a valid pilot outcome.

## Later datasets and experiments

After the core experiment, add multi-view cases from the same verified specimens to test photo requests. Compare a diagnostic view with a generic additional view on the same cases. A static multi-view comparison alone does not validate an automatic view-selection policy.

For audio, audit paired bird observations before committing to a bird group. [BioVITA](https://huggingface.co/risashinoda/BioVITA) and [TaxaBind](https://github.com/mvrl/TaxaBind) offer relevant pretrained models and links to their data. Evaluate image-only, audio-only, and fusion on the same paired cases. Reference recordings from independent animals can support retrieval experiments, but query-level fusion requires evidence associated with the actual query case. Dataset coverage, pairedness, and media permissions require verification before download.

For geography, record whether location is wild observation origin, claimed origin, or inspection location. Evaluate geography alone and missing or incorrect geography. Evaluate unfamiliar-species rejection using a separately collected out-of-group set before calibrating a review threshold.

## Deliverables checklist

- [ ] Candidate selection and supporting identification documents
- [ ] Data and media manifests with licenses and provenance
- [ ] Duplicate clusters and frozen support/development/test splits
- [ ] Sourced diagnostic and control descriptions
- [ ] Pinned model and environment records
- [ ] Reproducible embedding and inference pipeline
- [ ] E0–E5 predictions, paired comparisons, and error review
- [ ] Pretraining-overlap limitations and independent-test collection plan
- [ ] Decision on scaling text, adding views, or changing species groups
