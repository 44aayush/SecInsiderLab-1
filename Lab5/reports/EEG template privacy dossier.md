# Secret Keys, Not Projections, Decide EEG Template Privacy

## Executive summary

The Dortmund Vital Study (OpenNeuro ds005385 v1.0.3) can carry this mini project: 608 adults aged 20–70 with exact ages and sex, CC0, raw 1000 Hz EDF, four resting files per session, and a 4–8-year retest for 208 people. Most supervisor claims hold; four need correction. "74 GB" is 74.07 GiB (79.53 GB); per-person size is bimodal (≈98 MB or ≈195 MB); recording year is per session in sessions.tsv, not participants.tsv; and MNE cannot simply ignore invalid EDF physical ranges because it scales samples with them. LEMON is PDDL, its ~250/~55 MB figures are compressed tarballs, ages come only in 5-year bins, and its single session makes its EER comparable only to Dortmund's same-day tests. Theory and the closest face study predict that projection and binarization hide sex and age only under per-user secret keys; with a known or shared key, attackers keep near-unprotected accuracy, and near-zero per-user-key EER is a token artefact. The searches found no EEG study measuring attribute leakage after cancelable transforms. Attacker training data per key situation, stolen-token EER, subject-disjoint splits, and subject-level bootstrap and permutation must be fixed before any run. The course demands ACM sigconf; the supervisor's IEEE link needs a written decision.

## Research tools: what ran, what failed, what was missing

**Evidence labels used throughout.** Labels are carried over from the eight notes files in `Lab5/research_notes/EEG template privacy dossier/` (all sources accessed 2026-11-28). **VERIFIED** = seen in a primary source or computed from primary files; **PLAUSIBLE** = secondary source, abstract-only claim used beyond its abstract, or strong inference; **UNVERIFIED** = not confirmed; **ANALYSIS** = derivation in the notes, not a literature claim. Rows marked *design* are recommendations and carry the label of the evidence they rest on. Login-test protocols are renamed **L0–L3** (Dortmund) and **W1–W4** (LEMON) so they do not collide with protections **P0–P3**. Key situations are **KK** (attacker knows the key), **PU** (per-user secret key) and **SS** (one shared secret key).

Every note logged its tools. Two patterns matter for trust: Consensus and Scholar Sidekick both failed silently or rate-limited under batch load, so several abstracts and audits were retried in smaller batches; and Perplexity was not available at all, so WebSearch summaries stand in for it and are labelled PLAUSIBLE wherever they are the only source.

| Tool | Status | Used in (notes file) | What it delivered | Failures and quirks logged | Label / source |
|---|---|---|---|---|---|
| Firecrawl (`firecrawl_scrape`, `firecrawl_search`, developer search, research-index search/read) | Used; main web reader | dortmund_dataset, lemon_dataset, eeg_biometrics_literature, sex_age_alpha_literature, template_protection_threat_model, evaluation_pipeline, alternative_datasets (not needed in course_requirements_format) | OpenNeuro pages, Nature/PMC full texts, the ACM DL PDF of Höller & Uhl, iso.org pages for 24745 and 30136, Melzi/Lacharme/Tapia PDFs, MNE source and docs, sklearn docs | openneuro-py Read-the-Docs URL 404 and `docs.openneuro.org/user-guide/git.html` 404 (correct page is `/git`); one wrong IEEE Xplore ID returned an unrelated paper (discarded); two doi.org→IEEE scrapes failed; bioRxiv 403; Khayretdinova 2024 and Cesnaite 2023 full texts paywalled; MIPDB page empty; PubMed 28327985 no abstract; PMC5803607 wrong article; first search returned only Pinterest/Scribd pages (unused). Some values come from "freeform" (LLM-summarised) page queries and are flagged in the notes | VERIFIED (tool logs in all notes listed) |
| Playwright | Used only for course facts | course_requirements_format (excluded by brief elsewhere) | Overleaf ACM and IEEE template pages incl. View Source, acm.org template and plagiarism pages, OpenNeuro BibTeX tab, IEEE template and plagiarism pages | iso.org returned a Cloudflare challenge (403), not bypassed; snapshot files it wrote were moved to the scratchpad and the folder removed | VERIFIED (course_requirements_format) |
| Consensus `search` | Used, heavily rate-limited | lemon (4 calls, 2 rate-limited), eeg_biometrics (5 ok, 4 rate-limited), sex_age_alpha (3 rate-limited, 2 ok), template_protection (7 ok, 2 rate-limited, 1 retried ok), evaluation_pipeline (3 ok, 3 rate-limited), alternative_datasets (1 ok) | Abstract records (consensus.app links) | Server accepted roughly one call at a time; results carried this message, recorded once in the notes: "Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop" | VERIFIED (tool logs) |
| Perplexity | **Not available in this session** | all eight notes | — | — | VERIFIED (absence logged in every note) |
| WebSearch (stand-in for Perplexity) | Used | dortmund (1 query, nothing relevant), lemon (2), eeg_biometrics (4), template_protection (11), evaluation_pipeline (1), alternative_datasets (4), course_requirements_format (4); loaded but not called in sex_age_alpha | Search summaries for ISO metadata, secondary paper details, talk pacing | Summaries only, so claims resting on them are PLAUSIBLE | VERIFIED (tool logs) |
| Scholar Sidekick (`exportCitation`, `auditBibliography`, `formatCitation`) | Used | eeg_biometrics (12/12 matched), sex_age_alpha (12/12 matched), template_protection (25 audited: 23 matched, 1 author-field mismatch, 1 ambiguous), evaluation_pipeline (23/23 matched), alternative_datasets (export only), course_requirements_format (export of 7 DOIs) | BibTeX, audit verdicts (no retractions anywhere), IEEE and ACM strings | Batch exports silently dropped entries (25→18, 23→16; retried); audits timed out at 30 s until split into batches of 5–8; Lacharme Crossref record has no authors; known export errors: Höller & Uhl typed `@misc` with a `journal` field, MNE 2013 paper with only the first author, OpenNeuro creators double-braced, missing article numbers, "D. L. Rocca" for La Rocca, full-width "A．Veronica" in Cesnaite, arXiv year (2012) for scikit-learn, Crossref typo "thiry" in Charikar's proceedings title | VERIFIED (tool output logged) |
| curl and REST/GraphQL APIs via Bash and `python -I` | Used | dortmund (S3 ListObjectsV2, 18 pages; OpenNeuro GraphQL; GitHub REST/raw), lemon (S3, GWDG, HEAD checks, PyPI), alternative_datasets (GraphQL, S3, Synapse, OSF, NCBI), course (link checks, DataCite, CTAN, GitHub raw `.bst`/`.dtx`/`.cls`, `pdftotext`, pptx text via `zipfile`); eeg_biometrics and evaluation_pipeline (JSON parsing only) | File listings, sizes, participant tables, header surveys, link status | First GraphQL query used a non-existent `license` field (fixed); pandas not installed (stdlib `csv` used); one `sed` edit silently failed; cp1252 encoding error (rerun with `-X utf8`); GitHub "Moved Permanently"; `ds005385/README` 404 (file is `README.md`); **aws CLI not installed**, so no AWS command was executed; python-pptx not installed; iso.org and scc-ccn.ca 403, acm.org 403 to curl, ieee.org HTTP 202 shells | VERIFIED (tool logs) |
| WebFetch | Used | eeg_biometrics (IRIS, Crossref ×4 + one 429, OpenAlex, Semantic Scholar, arXiv, VuFind, NRU), sex_age_alpha (Europe PMC ×4, Semantic Scholar, MNE docs ×6) | Metadata, abstracts, doc pages | Semantic Scholar 429 then no abstract; PubMed cookie wall ×2; bioRxiv 429; one OpenAlex response contained text asking an agent to register an API key with an e-mail address, ignored as data | VERIFIED (tool logs) |
| In-app / Chrome browser | Not used | all notes | — | Excluded by the brief | VERIFIED (tool logs) |
| Downloads | Metadata only | dortmund, lemon | Dortmund: JSON/TSV sidecars, all 608 `*_sessions.tsv`, all 3,264 `*_events.tsv`; LEMON: CSVs plus BrainVision `.vhdr`/`.vmrk` text files | **No EEG signal file (`.edf`, `.eeg`, `.fdt`, `.set`) was downloaded**; no `datalad get` run | VERIFIED (dortmund_dataset, lemon_dataset) |

## Workstream 1 — Dataset verification: Dortmund holds up, with four corrections

### Supervisor claims about Dortmund: six confirmed outright, four need rewording

The supervisor's description is mostly right. The corrections concern units, a per-person average that hides two populations, the location and resolution of the recording year, and an instruction ("ignore invalid min/max") that standard tooling cannot follow.

| # | Supervisor claim | Verdict | Evidence | Label | Source |
|---|---|---|---|---|---|
| 1 | 608 participants | **Confirmed** | 608 rows and 608 unique IDs in participants.tsv; 608 `sub-*` folders on S3; GraphQL summary lists 608; OpenNeuro page and the descriptor paper say 608 | VERIFIED (4 independent sources) | [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/); [OpenNeuro 1.0.3](https://openneuro.org/datasets/ds005385/versions/1.0.3); [Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w) |
| 2 | Licence CC0 | **Confirmed** | `"License": "CC0"` in dataset_description.json, identical in 1.0.0, 1.0.2, 1.0.3; README's "data user agreement" line is OpenNeuro boilerplate (CC0 after a 36-month grace period, already public) | VERIFIED | [dataset_description.json](https://s3.amazonaws.com/openneuro.org/ds005385/dataset_description.json); [README.md](https://s3.amazonaws.com/openneuro.org/ds005385/README.md) |
| 3 | 74 GB in about 17,500 files | **Confirmed, unit caveat** | Snapshot 79,529,430,433 bytes = **74.07 GiB = 79.53 GB**; OpenNeuro shows "74.07GB" but means GiB; 17,541 files per OpenNeuro/GraphQL, 17,543 S3 objects (extra `.datalad/config` and `.gitattributes`) | VERIFIED (3 tools) | [OpenNeuro 1.0.3](https://openneuro.org/datasets/ds005385/versions/1.0.3); [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/); [GitHub tree 1.0.3](https://api.github.com/repos/OpenNeuroDatasets/ds005385/git/trees/1.0.3?recursive=1) |
| 4 | ~120 MB per person, so 20 people ≈ 2.5 GB | **Partly correct** | Mean 130.8 MB but bimodal: **97.5 MB** for the 400 one-session people, **194.8 MB** for the 208 two-session people (range 94.1–214.5 MB). sub-001…sub-020 total 2.163 GB; 20 two-session people total 3.883 GB | VERIFIED (computed from S3 listing; one size cross-checked against a git-annex key) | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| 5 | Set up for DataLad so selected subjects can be fetched | **Confirmed (config), not exercised** | `.datalad/config` present; 3,264 EDFs are annex symlinks; git-annex branch registers public S3 remote `s3-PUBLIC` with `autoenable=true` | VERIFIED (configuration); `datalad get` not run | [annex remote.log](https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/git-annex/remote.log); [docs.openneuro.org/git](https://docs.openneuro.org/git) |
| 6 | participants.tsv and participants.json at top level | **Confirmed** | Both at dataset root (19,398 B; 962 B), byte-identical on S3 and GitHub tag 1.0.3 | VERIFIED | [participants.json](https://s3.amazonaws.com/openneuro.org/ds005385/participants.json) |
| 7 | Raw recordings at 1000 Hz | **Confirmed** | `SamplingFrequency: 1000` in every sampled sidecar; paper states 1000 Hz, 250 Hz online low-pass, no online high-pass; every EDF size fits 65 signals × 1000 samples/s | VERIFIED | [sub-001 eeg.json](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.json); [Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w) |
| 8 | EDF headers may hold invalid physical min/max values that should be ignored | **The authors say so; impact unknown; "ignore" is not automatic** | README note added only in v1.0.3 (2025-05-05), absent from 1.0.2 and the paper; EDF files unchanged since 1.0.0. MNE computes every sample's scale from physical/digital ranges and only patches a range of exactly zero | VERIFIED (README diff, MNE source); impact UNVERIFIED (no header read) | [README 1.0.2](https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/1.0.2/README.md); [MNE edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py) |
| 9 | "Later recordings" usable for login testing | **Confirmed** | Every subject has 4 resting files in ses-1 (EC/EO × pre/post, ~2 h apart); 208 also have ses-2, 4–8 years later (mode 5) | VERIFIED | [sub-001 sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv) |
| 10 | Recording year available, so age and sex can be tabulated by year | **Confirmed, location differs** | Year only (no month/day), per session, in `sub-XXX/sub-XXX_sessions.tsv` (`session_id`, `recording_year`); nothing missing; **not** in participants.tsv | VERIFIED | [sub-001 sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv) |

Several smaller inconsistencies sit in the primary documents themselves. The README and paper say baselines ran 2016–2023, yet sub-163's session 1 is dated 2024 ([sub-163 sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-163/sub-163_sessions.tsv), VERIFIED). The paper describes 16 files per session folder named `_channel.tsv`/`_event.tsv`; the bucket holds 20 per folder with plural names plus `_events.json` ([S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/), VERIFIED). The sidecar `TaskName` is `RestingState` while filenames use `task-EyesClosed`/`task-EyesOpen`, and `CapManufacturer` says EasyCap where README and paper describe a Brain Products actiCap ([sub-001 eeg.json](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.json), VERIFIED). None of these blocks the project, but the dataset-check report should list them.

### Licence, ethics and citation: CC0 data, CC BY article, no re-identification

| Item | Value | Label | Source |
|---|---|---|---|
| Data licence | CC0 in dataset_description.json, on the OpenNeuro page and in GraphQL | VERIFIED | [dataset_description.json](https://s3.amazonaws.com/openneuro.org/ds005385/dataset_description.json) |
| Article licence | CC BY 4.0 (article text, not the data); the paper gives no separate data-licence sentence; "Code availability: n/a" | VERIFIED | [Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w) |
| Re-identification | OpenNeuro sign-in asks users not to re-identify or recontact participants; anonymous S3 access does not show it, but it is good practice | VERIFIED (page text) | [OpenNeuro 1.0.3](https://openneuro.org/datasets/ds005385/versions/1.0.3) |
| Ethics | Written consent, Declaration of Helsinki, IfADo ethics approvals A93-1 (baseline) and A93-3 (follow-up); ClinicalTrials.gov NCT05155397 (registry not opened) | VERIFIED as stated | [Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w) |
| Dataset DOI to cite | 10.18112/openneuro.ds005385.v1.0.3 (README still cites the v1.0.0 DOI; the paper cites v1.0.2); DataCite creators Wascher, Schneider, Gajewski, Getzmann, year 2025 | VERIFIED | [DataCite record](https://api.datacite.org/dois/10.18112/openneuro.ds005385.v1.0.3) |
| Versions | 1.0.0–1.0.2 created 2024-07-31, 1.0.3 created 2025-05-05; only README/CHANGES/dataset_description changed in 1.0.3; EEG files identical across all four; 1.0.3 = GitHub `main` (6a558cd) | VERIFIED | [GitHub compare 1.0.2…1.0.3](https://api.github.com/repos/OpenNeuroDatasets/ds005385/compare/1.0.2...1.0.3) |

Biometric or attribute-inference use is not among the authors' stated purposes; CC0 permits it, and the project should still state that no re-identification is attempted (dortmund_dataset, inference).

### participants.tsv: exact ages, F/M, and an age column that is almost certainly baseline age

participants.tsv has 608 rows and 8 columns. Sex and age have no missing values; only two handedness entries and the 400 `late_ses2` values of one-session people are `n/a` ([participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv), VERIFIED).

| Column | Content (paraphrased from participants.json) | Coding | Missing | Label |
|---|---|---|---|---|
| participant_id | subject ID | `sub-001`…`sub-608` | 0 | VERIFIED |
| sex | sex of participant | `F` / `M` | 0 | VERIFIED |
| age | age in years | integer, 51 distinct values 20…70 (not binned) | 0 | VERIFIED |
| handedness | Edinburgh inventory; left if LQ ≤ 0 | right 566 / left 40 / n/a 2 (sub-074, sub-518) | 2 | VERIFIED |
| session1 | took part in session 1 | `yes` for all | 0 | VERIFIED |
| late_ses1 | count of "late triggers" in session-1 files (authors: such files probably not continuous) | 91 subjects non-zero, max 2,370 | 0 | VERIFIED |
| session2 | took part in session 2 | yes 208 / no 400 (agrees with sessions.tsv for 608/608) | 0 | VERIFIED |
| late_ses2 | as above, session 2 | 10 of 208 non-zero, max 136 | 400 | VERIFIED |

Source for all rows: [participants.json](https://s3.amazonaws.com/openneuro.org/ds005385/participants.json); [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv).

**Conflict: is `age` baseline age?** The alternative-datasets note calls this UNVERIFIED because participants.json only says "age of the participant". The Dortmund note gives a strong inference (PLAUSIBLE): the column's mean 44.07 and SD 14.51 match the paper's baseline sample (44.1 ± 14.5), and if it were session-2 age, 8 of the 208 follow-up people (for example sub-105, age 22, ses-1 2019, ses-2 2024) would have been under 20 at baseline, contradicting the 20–70 inclusion rule ([participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); [Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w)). **Trust the Dortmund note**: it tested the alternative and found it impossible. Session-2 age is then approximately age + (year₂ − year₁), range 27–75, mean 52.2, with ±1-year error (computed, VERIFIED arithmetic).

**Computed age × sex tables** (all VERIFIED, computed from [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv) and the 608 [sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv) files; the paper's 61.8% F and 44.1 ± 14.5 match).

| Statistic | All (n = 608) | Female (n = 376) | Male (n = 232) |
|---|---|---|---|
| min / max | 20 / 70 | 20 / 70 | 20 / 70 |
| mean | 44.07 | 42.95 | 45.88 |
| SD | 14.51 | 14.36 | 14.60 |
| median | 46 | 45 | 47 |

| Age bin (baseline) | F | M | Total | % F |
|---|---|---|---|---|
| 20–29 | 98 | 39 | 137 | 71.5 |
| 30–39 | 59 | 52 | 111 | 53.2 |
| 40–49 | 73 | 38 | 111 | 65.8 |
| 50–59 | 92 | 48 | 140 | 65.7 |
| 60–69 | 48 | 47 | 95 | 50.5 |
| 70 (70-year-olds only) | 6 | 8 | 14 | 42.9 |
| **Total** | **376** | **232** | **608** | **61.8** |

| Group | n | % F | Baseline age mean (SD), range |
|---|---|---|---|
| Two sessions | 208 | 62.5 | 47.00 (13.74), 20–70 |
| One session | 400 | 61.5 | 42.54 (14.68), 20–70 |

| Two-session subset by bin | 20–29 | 30–39 | 40–49 | 50–59 | 60–69 | 70 |
|---|---|---|---|---|---|---|
| F | 24 | 20 | 33 | 31 | 18 | 4 |
| M | 8 | 13 | 15 | 20 | 19 | 3 |

| ses-1 year | n | F | M | % F | Age mean | Age SD | Age range |
|---|---|---|---|---|---|---|---|
| 2016 | 70 | 41 | 29 | 58.6 | 40.37 | 14.69 | 20–69 |
| 2017 | 142 | 92 | 50 | 64.8 | 44.73 | 10.69 | 23–70 |
| 2018 | 147 | 92 | 55 | 62.6 | 41.99 | 14.90 | 20–70 |
| 2019 | 164 | 101 | 63 | 61.6 | 49.50 | 13.64 | 20–70 |
| 2020 | 46 | 26 | 20 | 56.5 | 46.20 | 18.84 | 20–70 |
| 2021 | 13 | 9 | 4 | 69.2 | 27.62 | 5.84 | 22–40 |
| 2022 | 12 | 8 | 4 | 66.7 | 33.17 | 14.01 | 20–65 |
| 2023 | 13 | 6 | 7 | 46.2 | 32.54 | 11.54 | 24–62 |
| 2024 | 1 | 1 | 0 | 100 | 20 | – | 20 |

| ses-1 year × age bin | 20–29 | 30–39 | 40–49 | 50–59 | 60–69 | 70 |
|---|---|---|---|---|---|---|
| 2016 | 23 | 14 | 11 | 12 | 10 | 0 |
| 2017 | 15 | 32 | 41 | 45 | 8 | 1 |
| 2018 | 47 | 25 | 18 | 33 | 22 | 2 |
| 2019 | 12 | 29 | 34 | 44 | 35 | 10 |
| 2020 | 14 | 5 | 4 | 4 | 18 | 1 |
| 2021 | 9 | 3 | 1 | 0 | 0 | 0 |
| 2022 | 7 | 2 | 0 | 2 | 1 | 0 |
| 2023 | 9 | 1 | 2 | 0 | 1 | 0 |
| 2024 | 1 | 0 | 0 | 0 | 0 | 0 |

| ses-2 year (n = 208) | n | F | M | Baseline-age mean |
|---|---|---|---|---|
| 2021 | 15 | 10 | 5 | 43.67 |
| 2022 | 73 | 45 | 28 | 46.88 |
| 2023 | 62 | 38 | 24 | 43.84 |
| 2024 | 58 | 37 | 21 | 51.40 |

The ses-2 − ses-1 gap is 4 years for 6 people, 5 for 166, 6 for 31, 7 for 4 and 8 for 1 (mean 5.17), VERIFIED from [sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv). Subject IDs are not chronological (each block of 100 IDs mixes 2016–2023), so "the first N IDs" is not biased toward early years (computed, VERIFIED).

### Recording inventory: four three-minute files per session, 64 channels, no electrode file

| Item | Value | Label | Source |
|---|---|---|---|
| Sessions | `ses-1` for 608; `ses-2` for 208 | VERIFIED | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Files per session | `task-EyesClosed`/`task-EyesOpen` × `acq-pre`/`acq-post`, each with `_eeg.edf`, `_eeg.json`, `_channels.tsv`, `_events.tsv`, `_events.json` (20 per folder); 3,264 EDF = 608×4 + 208×4 | VERIFIED | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Order and timing | EC always before EO; pre block, ~2-h battery of 5 cognitive tasks, post block; morning testing | VERIFIED | [Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w) |
| Duration | Planned 3 min. From EDF sizes: EC median 184 s (range 60–294; 128 files > 200 s), EO median 184 s (173–261). Only one file < 120 s: sub-230 ses-1 EC pre (60 s) | VERIFIED (sidecars) / PLAUSIBLE (size-derived, checked against 6 sidecars) | [sub-230 eeg.json](https://s3.amazonaws.com/openneuro.org/ds005385/sub-230/ses-1/eeg/sub-230_ses-1_task-EyesClosed_acq-pre_eeg.json) |
| EDF layout | Every size = 16,896 + n × 130,000 bytes: a 256×66-byte header and 1-s records of 65 signals × 1000 samples × 2 bytes (64 EEG + probably an EDF+ annotation signal) | PLAUSIBLE (arithmetic; header not read) | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Channels | 64 EEG, unit µV, 10-20 labels Fp1…PO8 incl. TP9/TP10, FT9/FT10, PO9/PO10, CPz, POz; **FCz absent** (it is the reference); no EOG; no `status` column (no bad-channel marks) | VERIFIED | [sub-001 channels.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_channels.tsv) |
| Filters in channels.tsv | low cutoff DC, high cutoff 250 in 3,242 files; `n/a` in 22 files | VERIFIED | [sub-007 EO post channels.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-007/ses-1/eeg/sub-007_ses-1_task-EyesOpen_acq-post_channels.tsv) |
| Reference / ground / mains | FCz reference, AFz ground, 50 Hz, impedance < 10 kΩ, BrainAmp DC | VERIFIED | [sub-001 eeg.json](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.json) |
| Device change over time | Sampled sidecars across 2016–2024 identical except duration; 3,263 of 3,264 sidecars are 1,087 bytes | VERIFIED (sample) / PLAUSIBLE (all) | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Montage / derivatives | No `*_electrodes.tsv`, no `*_coordsystem.json`, no `derivatives/` | VERIFIED | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |

**Conflict on sampling rate and channel count.** A 2025 preprint that benchmarks fingerprinting on ds005385 describes the files it used as 62 channels at 100 Hz ([Ros et al. 2025](https://doi.org/10.1101/2025.10.04.680449), VERIFIED passage, preprint). The sidecars, channels.tsv files, EDF sizes and the data paper all say 64 channels at 1000 Hz. **Trust the primary files**; the preprint most likely describes its own downsampled copy, and the pipeline should assert `raw.info['sfreq'] == 1000` on load.

### Sizes: one resting file ≈ 24 MB, all eyes-closed files ≈ 40 GB

| Quantity | Value | Label | Source |
|---|---|---|---|
| Total snapshot | 79,529,430,433 B = 74.07 GiB = 79.53 GB; 17,541 files | VERIFIED | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| EDF files | 3,264 files, 79.52 GB; mean 24.36 MB, median 23.94 MB; min 7.82 MB (sub-230 ses-1 EC pre), max 38.24 MB (sub-008 ses-1 EC post) | VERIFIED (computed) | same |
| Per condition | ses-1 EC pre 14.84 GB, EC post 14.97, EO pre 14.77, EO post 14.81; ses-2 EC pre 5.04, EC post 5.06, EO pre 5.01, EO post 5.02 | VERIFIED (computed) | same |
| 3 subjects (sub-001…003) | everything 0.390 GB; EC only 0.197 GB; ses-1 EC pre+post 0.150 GB | VERIFIED (computed) | same |
| 20 subjects (sub-001…020; 2 with ses-2) | everything 2.163 GB; EC only 1.091 GB; ses-1 EC pre+post 0.995 GB | VERIFIED (computed) | same |
| 20 two-session subjects (list below) | everything 3.883 GB; EC pre ses-1 + ses-2 0.975 GB; all EC 1.939 GB | VERIFIED (computed) | same |
| All EC files / all ses-1 EC pre | 1,632 files 39.91 GB / 608 files 14.84 GB | VERIFIED (computed) | same |
| ses-2 follow-up subset | 832 EDF files, 20.13 GB | VERIFIED (computed) | [alternative_datasets note, S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Full cross-session EC study on 208 people | ≈ 20 GB (EC pre+post, both sessions); ≈ 10 GB with EC pre only | PLAUSIBLE (derived, not separately summed) | same |

The evaluation-pipeline note estimated the corpus at about 75 GB by formula (16-bit samples, 180 s blocks, not checked against the listing). **Trust the listing** (79.53 GB decimal); the formula undercounts because files carry a 65th signal and run longer than 180 s on average.

### Selective downloads: three anonymous routes, none executed

All three routes work without an account. AWS CLI filters repeat and later filters win, so exclude everything first and then include ([AWS CLI s3 reference](https://docs.aws.amazon.com/cli/latest/reference/s3/), VERIFIED). `--no-sign-request` is the standard anonymous flag but was not confirmed on an AWS page (PLAUSIBLE); the bucket is anonymously listable (VERIFIED). openneuro-py flags come from its current source (VERIFIED for `main`, PLAUSIBLE for release 2026.9.1); DataLad `get` semantics come from its manual (VERIFIED) ([openneuro-py _cli.py](https://raw.githubusercontent.com/openneuro-py/openneuro-py/main/src/openneuro/_cli.py); [datalad get](https://docs.datalad.org/en/stable/generated/man/datalad-get.html)). OpenNeuro's own git endpoint needs authentication, so clone the GitHub mirror ([docs.openneuro.org/git](https://docs.openneuro.org/git), VERIFIED). **None of these commands was run** (no EEG download allowed; aws CLI not installed). On Windows, run them from Git Bash or WSL; git-annex clones on Windows usually land on an "adjusted" branch, so skip `git checkout 1.0.3` because `main` already equals 1.0.3 (PLAUSIBLE, untested).

```bash
# AWS CLI, 3 subjects, everything (≈0.39 GB)
aws s3 sync --no-sign-request s3://openneuro.org/ds005385 ds005385 \
  --exclude "*" \
  --include "dataset_description.json" --include "participants.*" --include "README.md" --include "CHANGES" \
  --include "sub-001/*" --include "sub-002/*" --include "sub-003/*"

# AWS CLI, eyes-closed files (all sessions) + sessions files, first 20 two-session people (≈1.94 GB;
# use task-EyesClosed_acq-pre_* for EC pre only, ≈0.98 GB)
SUBS="sub-001 sub-005 sub-028 sub-033 sub-038 sub-041 sub-044 sub-046 sub-047 sub-048 sub-049 sub-050 sub-051 sub-052 sub-053 sub-054 sub-059 sub-060 sub-073 sub-075"
ARGS=(--exclude "*" --include "participants.*" --include "dataset_description.json")
for s in $SUBS; do ARGS+=(--include "$s/${s}_sessions.*" --include "$s/ses-*/eeg/${s}_ses-*_task-EyesClosed_*"); done
aws s3 sync --no-sign-request s3://openneuro.org/ds005385 ds005385 "${ARGS[@]}"

# openneuro-py, pinned to snapshot 1.0.3
openneuro-py download --dataset=ds005385 --tag=1.0.3 --target-dir=ds005385 \
  --include=sub-001 --include=sub-002 --include=sub-003
openneuro-py download --dataset=ds005385 --tag=1.0.3 --target-dir=ds005385 \
  --include="sub-001/ses-*/eeg/*task-EyesClosed*" --include="sub-005/ses-*/eeg/*task-EyesClosed*"

# DataLad via the GitHub mirror (metadata + annex pointers first, then only chosen files)
datalad clone https://github.com/OpenNeuroDatasets/ds005385.git ds005385
cd ds005385
datalad get -J 4 sub-001 sub-005 sub-028
datalad get sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.edf \
            sub-001/ses-2/eeg/sub-001_ses-2_task-EyesClosed_acq-pre_eeg.edf
datalad get sub-00[1-3]/ses-*/eeg/*task-EyesClosed*_eeg.edf

# Header-only EDF check suggested in the notes (not run): first 16,896 bytes of one file
curl -r 0-16895 -o sub-001_ec_pre_header.bin \
  https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.edf
```

S3 serves the latest snapshot, which equals 1.0.3 for every EEG file (VERIFIED: EEG files unchanged since 1.0.0). The header byte range follows from the PLAUSIBLE size arithmetic above; parse the 64 physical/digital min/max fields from it.

### Known data issues: scaling, discontinuities and stray triggers

| Issue | Finding | Label | Source |
|---|---|---|---|
| EDF physical min/max | Authors warn values may be invalid (note added in 1.0.3); EDF+ spec requires physical max ≠ min | VERIFIED | [README.md](https://s3.amazonaws.com/openneuro.org/ds005385/README.md); [EDF+ spec](https://www.edfplus.info/specs/edfplus.html) |
| MNE `read_raw_edf` | Scale per channel = (phys_max − phys_min)/(dig_max − dig_min), offset = phys_min − dig_min × scale; only a physical range of exactly 0 triggers a warning and range 1; no documented override option. Unit strings µV/μV/uV map to 1e-6 | VERIFIED (source on `main`; reader docs) | [edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py); [read_raw_edf](https://mne.tools/stable/generated/mne.io.read_raw_edf.html) |
| Consequence | A wrong but non-zero range silently mis-scales a channel; under log band power that becomes a per-channel additive offset, which can act as a recording fingerprint or as cross-session noise | PLAUSIBLE (inference) | dortmund_dataset |
| Discontinuities | Every events.tsv has a `boundary` at 1 ms; 50 of 3,264 files have > 1 boundary (36 with 2, max 23; e.g. sub-005 ses-2 EC pre has 6) | VERIFIED (all events.tsv) | [sub-005 events.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-005/ses-2/eeg/sub-005_ses-2_task-EyesClosed_acq-pre_events.tsv) |
| Stray triggers | 140 files contain codes `S  1`…`S255`; `late_ses1` non-zero for 91 subjects, `late_ses2` for 10 | VERIFIED | [sub-008 events.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-008/ses-1/eeg/sub-008_ses-1_task-EyesClosed_acq-pre_events.tsv) |
| BIDS validator | Valid: 0 errors, 50,000 warnings (likely capped), none about EDF ranges | VERIFIED | [OpenNeuro 1.0.3](https://openneuro.org/datasets/ds005385/versions/1.0.3) |
| Bad / flat channels | Not annotated anywhere; the paper validates only reliability (alpha ICC 0.92–0.94 EC, 0.87–0.90 EO in 370 people) | VERIFIED (absence) | [Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w) |
| Public issue trackers | GitHub mirror has no issues; no dataset-specific MNE report found | VERIFIED (GitHub) | [issues API](https://api.github.com/repos/OpenNeuroDatasets/ds005385/issues?state=all) |

One code-level consequence is an inference from two verified facts: `make_fixed_length_epochs(..., reject_by_annotation=True)` drops only epochs overlapping annotations whose description starts with "bad" ([MNE docs](https://mne.tools/stable/generated/mne.make_fixed_length_epochs.html), VERIFIED), while the Dortmund discontinuities are labelled `boundary`. The loader must therefore rename extra boundaries (for example to `BAD_boundary`) or crop around them; otherwise epochs spanning a discontinuity stay in (PLAUSIBLE, test on sub-005).

### Metadata confounds: age drives sex balance and recording year

| Confound | Value | Label | Source |
|---|---|---|---|
| Majority-sex baseline | Always "F": accuracy 376/608 = 0.618; balanced accuracy 0.5 | VERIFIED (computed) | [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv) |
| Mean-age baseline | Predict 44.07: MAE 12.76 y, RMSE 14.50 y; median (46): MAE 12.71 y | VERIFIED (computed) | same |
| Age–sex link | Men slightly older (45.9 vs 43.0); point-biserial r = 0.098; % F by decade 71.5, 53.2, 65.8, 65.7, 50.5, 42.9 | VERIFIED (computed) | same |
| Age × recording year | 2019 oldest (49.5); 2021–2024 baselines mostly 20–29 (26 of 39) | VERIFIED (computed) | [sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv) |
| Follow-up selection | Two-session people older at baseline (47.0 vs 42.5), same sex ratio | VERIFIED (computed) | [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv) |
| Recording duration | 60–294 s; can leak identity or condition unless cropped to a fixed length | PLAUSIBLE (size-derived) | [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/) |
| Device / site | Single site, same amplifier model and identical sidecars across years | VERIFIED (metadata) | [Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w) |

The sex-age note had estimated the dummy MAE at about 12.5 y from a flat-distribution formula; **the computed 12.76 y (mean) and 12.71 y (median) replace that estimate**. Consequences for the attacker: report balanced accuracy and AUC for sex (plain accuracy below 0.62 is worse than guessing "female"), compare age MAE against 12.7 y, test sex on age-matched subsamples (and the reverse), and crop all recordings to one fixed length.

### Login-test feasibility: four enrollment/probe definitions with predictable EER ordering

Dortmund offers same-file, same-day and five-year probes. The literature consistently shows that same-recording splits flatter EER: Höller and colleagues report 5.34% EER within a session against 22% across sessions on the same 60 people ([Höller, Bathke & Uhl 2019](https://doi.org/10.1109/TIFS.2018.2854728), VERIFIED abstract), and the largest multi-session study moves from 6.7% at 1 day to 14.3% at 1 year ([Fallahi et al. 2026](https://arxiv.org/html/2501.17866v3), VERIFIED full text).

| ID | Enrollment | Probe | People | Gap | Expected effect on EER | Label / source |
|---|---|---|---|---|---|---|
| L0 (sanity only) | first half of ses-1 EC pre | second half of the same file, no shared epochs | 608 | seconds–minutes | Lowest, optimistic upper bound (same cap, impedances, state); report only to show the optimism gap | design; structure VERIFIED ([S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/)); inflation PLAUSIBLE ([Plucińska 2023](https://doi.org/10.3390/s23042057)) |
| L1 (same-day login) | ses-1 EC pre | ses-1 EC post | 608 (208 also in ses-2) | ~2 h after a 2-h battery | Higher than L0: same mounting, fatigue/arousal shift | design; timing VERIFIED ([Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w)) |
| L2 (state change) | ses-1 EC pre | ses-1 EO pre (or EO post) | 608 | ~3 min | Usually costs more than L1 because eyes-open blocks alpha; robustness to user state | design; EO lowers occipital alpha strongly VERIFIED ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)) |
| L3 (headline realistic login) | ses-1 EC pre (optionally + EC post) | ses-2 EC pre | 208 | 4–8 years, new cap placement | Highest; the only true long-term test; any learned component must exclude these people | design; gap VERIFIED ([sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv)); size of loss PLAUSIBLE (abstract-level studies, e.g. [Sensors 2026, zero-shot cross-session](https://doi.org/10.3390/s26175471)) |

Report L3 as the headline EER and L1 as the same-day figure, with L0 only as an upper bound. Within Dortmund, alpha-power ICC across the four session-1 recordings is 0.92–0.94 (EC) and 0.87–0.90 (EO), so feature stability within a day is high ([Getzmann 2024](https://www.nature.com/articles/s41597-024-03797-w), VERIFIED as reported). No published EER for this dataset was found; the fingerprinting preprint above should be checked for identification numbers before claiming novelty.

## Workstream 1 (continued) — LEMON: right licence, compressed sizes, binned ages, one session

### Supervisor claims about LEMON: all hold with qualifiers

| # | Claim | Verdict | Evidence | Label | Source |
|---|---|---|---|---|---|
| 1 | Young and old adults | **Confirmed** | NITRC: 228 participants, young N = 154 (20–35 y, 45 F), elderly N = 74 (59–77 y, 37 F); paper: 227 (young 153). Difference = sub-032520 (male, 25–30), who has no EEG | VERIFIED | [NITRC LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [Babayan 2019](https://www.nature.com/articles/sdata2018308) |
| 2 | Licence PDDL | **Confirmed, with caveats** | NITRC "Data Sharing License" names PDDL and links ODC PDDL 1.0; the paper asks users to accept data-usage terms forbidding re-identification; CC BY 4.0 covers the article only | VERIFIED | [NITRC LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [PDDL 1.0](https://opendatacommons.org/licenses/pddl/1-0/) |
| 3 | Raw ≈ 250 MB per person | **Confirmed as compressed size** | 215 raw `.tar.gz`: mean 243.5 MB, median 248.5 MB (19.0–299.3); **uncompressed** mean 316.9 MB, median 323.0 MB | VERIFIED | [EEG download page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON/downloads/download_EEG.html); [S3 listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/Compressed_tar/EEG_MPILMBB_LEMON/) |
| 4a | Preprocessed ≈ 55 MB | **Confirmed as compressed size** | 203 tarballs: mean 53.5 MB, median 54.2 MB; uncompressed mean 58.6 MB | VERIFIED | same |
| 4b | ICA cleaning applied | **Confirmed, and much more** | 2500 → 250 Hz, 1–45 Hz 8th-order Butterworth, EC/EO split, visual removal of outlier channels and segments, PCA to 95% variance (≈30 PCs), Infomax ICA, eye/blink/heartbeat components removed | VERIFIED | [Babayan 2019](https://www.nature.com/articles/sdata2018308); [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info) |
| 5 | Age stored in coarse bins | **Confirmed: 5-year bins only** | META INFO: age column in 5-year bins; values 20-25 … 75-80 with a gap between 40 and 55; same in all participant CSVs; a brain-age benchmark uses bin midpoints because no exact age is public | VERIFIED (bins) / PLAUSIBLE (no exact age elsewhere) | [META INFO](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON_INFO); [benchmark converter](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py) |

The supervisor's "ICA-cleaned" understates the processing, and the difference matters: running the Dortmund pipeline on LEMON's preprocessed files would double-clean them and hand LEMON an advantage Dortmund never gets. Use LEMON **raw** BrainVision as the counterpart of Dortmund raw EDF and keep preprocessed files for a labelled sensitivity check (lemon_dataset, inference). The NITRC project page shows a banner saying the repository is under review for possible modification ([nitrc.org/projects/mpilmbb](https://www.nitrc.org/projects/mpilmbb), VERIFIED), so record download dates and S3 ETags.

### LEMON participants: male-heavy young group, sex coded 1 = female

The metadata file is `META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv` (21 columns, openly downloadable). The S3 copy has 228 rows with INDI IDs (sub-032xxx); the GWDG copy has 227 rows with original IDs (sub-010xxx), mapped via `name_match.csv`; after mapping there are 0 sex/age mismatches ([S3 META](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv); [name_match.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/name_match.csv), VERIFIED). Gender is coded 1 = female, 2 = male, which is the reverse of MNE `subject_info` (1 = male, 2 = female) ([benchmark converter](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py), VERIFIED code). Bins overlap at their endpoints (20-25, 25-30) and the boundary convention is undocumented, so treat them as ordinal labels.

| Age bin | All META (N = 228) F / M / total | With raw EEG (N = 215) F / M / total | With preprocessed EEG (N = 203) F / M / total |
|---|---|---|---|
| 20-25 | 25 / 54 / 79 | 24 / 50 / 74 | 22 / 49 / 71 |
| 25-30 | 14 / 47 / 61 | 14 / 44 / 58 | 14 / 40 / 54 |
| 30-35 | 6 / 7 / 13 | 6 / 5 / 11 | 6 / 6 / 12 |
| 35-40 | 0 / 1 / 1 | 0 / 1 / 1 | 0 / 1 / 1 |
| 55-60 | 2 / 2 / 4 | 2 / 2 / 4 | 1 / 2 / 3 |
| 60-65 | 7 / 12 / 19 | 6 / 12 / 18 | 6 / 11 / 17 |
| 65-70 | 16 / 9 / 25 | 16 / 9 / 25 | 15 / 8 / 23 |
| 70-75 | 10 / 12 / 22 | 9 / 11 / 20 | 9 / 10 / 19 |
| 75-80 | 2 / 2 / 4 | 2 / 2 / 4 | 1 / 2 / 3 |
| **Total** | **82 / 146 / 228** | **79 / 136 / 215** | **74 / 129 / 203** |

All VERIFIED (computed from [S3 META](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv) and the S3 listings). Young/old split (20–40 vs 55–80): all 154/74, raw 144/71, preprocessed 138/65. A secondary cross-check reports 213 LEMON EEG participants (143 young, 70 old, 1 intermediate) ([DISCOVER-EEG](https://www.nature.com/articles/s41597-023-02525-0), PLAUSIBLE). Because the young group is mostly male and the old group mostly female, a LEMON sex classifier can partly succeed by detecting age.

### LEMON recordings: one 16-minute interleaved file per person, mixed sampling rates

| Property | Value | Label | Source |
|---|---|---|---|
| Format | BrainVision `.vhdr/.vmrk/.eeg` under `EEG_Raw_BIDS_ID/sub-0323xx/RSEEG/`; 215 subjects × 3 files | VERIFIED | [S3 raw listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/) |
| Channels | 62 in all 215 headers: 61 scalp (10-10) + VEOG; INT_16 at 0.1 µV/bit | VERIFIED (header survey) | [sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr) |
| Reference / ground | FCz (not stored), sternum ground, impedance < 5 kΩ | VERIFIED | [Babayan 2019](https://www.nature.com/articles/sdata2018308) |
| Sampling rate | Paper: 2500 Hz. Headers: **2500 Hz in 208, 1000 Hz in 6** (sub-032483, -484, -485, -486, -487, -489), **500 Hz in 1** (sub-032426) | VERIFIED | header survey; [Babayan 2019](https://www.nature.com/articles/sdata2018308) |
| Protocol | 16 × 60 s blocks, 8 EC + 8 EO interleaved, starting with EC; markers S210 = EC, S200 = EO every 2 s (240 per condition) | VERIFIED | [sub-032301.vmrk](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vmrk) |
| EC/EO order conflict | Paper: EC first; EEG_Info: half started EO. Data: 212 files start with S210, 1 has only S200, 2 have no condition markers. **Trust the marker files**; EEG_Info is refuted | VERIFIED | [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info) |
| Sessions | **One** EEG recording per person (assessment day 2 only) | VERIFIED | [Babayan 2019](https://www.nature.com/articles/sdata2018308) |
| Duration | median 17.42 min (1.33–21.06) | VERIFIED (computed) | S3 listing + headers |
| Preprocessed files | EEGLAB `.set/.fdt`, separate `_EC`/`_EO`, 203 subjects (EEG_Info says 202, download page heading 204 with 13 dead links); 250 Hz; channel sets and lengths vary; whether rejected channels were interpolated is not stated | VERIFIED / UNVERIFIED (interpolation) | [S3 preprocessed listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/) |
| Defects | 12 of 215 raw files seriously defective (7 non-2500 Hz, 3 truncated: sub-032492 1.33 min, sub-032309 6.48 min, sub-032382 13.87 min; 3 without EC markers: sub-032385, -419, -492); extra codes `S  1` (180 files), `S208` (2) | VERIFIED | header and marker survey |

Recommended EC exclusion list: the 3 short files plus the 3 files without EC markers (sub-032492 is in both), leaving **210 subjects**; a pipeline that cannot resample would also drop the 7 non-2500 Hz files, leaving 203 (lemon_dataset, inference). DISCOVER-EEG similarly kept 210 EC / 211 EO ([DISCOVER-EEG](https://www.nature.com/articles/s41597-023-02525-0), PLAUSIBLE).

### LEMON downloads: HEAD-verified URLs, one unexecuted AWS filter

For the first 20 subjects with both variants (sub-032301…032308 and 032310…032321; sub-032309 has no preprocessed data), HEAD requests give **4,883,688,689 B raw tar.gz** and **1,070,917,924 B preprocessed tar.gz** (VERIFIED). S3 objects carry INDI IDs, but **every S3 header's `DataFile=` still names the original file** (211 × `sub-010xxx.eeg`, plus `Untitled.eeg`, `sub-010044eeg.eeg`, `lemon_037.eeg`, `LEMON###.#.eeg`), so stock MNE fails on them ([sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr), VERIFIED). MNE ≥ 1.13 accepts `overrides={"data_fname": ...}`; there is no automatic fallback for a stale DataFile ([MNE brainvision.py v1.13.2](https://github.com/mne-tools/mne-python/blob/v1.13.2/mne/io/brainvision/brainvision.py), VERIFIED code).

```bash
# Command A, curl (URL pattern and sizes HEAD-verified; loop not run)
B=https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Compressed_tar/EEG_MPILMBB_LEMON
for i in 032301 032302 032303 032304 032305 032306 032307 032308 032310 032311 \
         032312 032313 032314 032315 032316 032317 032318 032319 032320 032321; do
  curl -fSL -o raw_sub-$i.tar.gz  "$B/EEG_Raw_BIDS_ID/sub-$i.tar.gz"
  curl -fSL -o prep_sub-$i.tar.gz "$B/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/sub-$i.tar.gz"
done

# Command B, aws CLI on uncompressed files (UNVERIFIED filter syntax; aws CLI not installed; run with --dryrun first)
aws s3 cp --no-sign-request --recursive \
  s3://fcp-indi/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/ ./lemon_raw \
  --exclude "*" --include "sub-0323[01][0-9]/*" --include "sub-03232[01]/*" --exclude "sub-032309/*"

# Command C, GWDG mirror with original IDs (file names match DataFile for 211/215 headers)
# https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-010002/RSEEG/sub-010002.{eeg,vhdr,vmrk}
```

Over HTTP, NITRC notes that S3 files must be requested by literal name (no wildcards) ([NITRC LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html), VERIFIED). Five GWDG raw folders are empty (orig. sub-010235, -237, -259, -281, -293) (VERIFIED).

### LEMON comparability: within-session only, never a five-year analogue

LEMON's single session means every enrollment/probe split sits minutes apart. Its EER can be compared with Dortmund L0 or L1 at most; Dortmund's L3 must be reported as "not reproducible on LEMON" (lemon_dataset, inference).

| ID | Enrollment | Probe | Gap | Closest Dortmund analogue | Expected bias | Label / source |
|---|---|---|---|---|---|---|
| W1 EC halves | EC blocks 1–4 | EC blocks 5–8 | ~1–15 min | L0 | Optimistic | design; block structure VERIFIED ([sub-032301.vmrk](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vmrk)) |
| W2 EC interleaved | odd EC blocks | even EC blocks | ~2 min | L0 | Most optimistic | design; same |
| W3 cross-condition | EC blocks | EO blocks | ~1 min | L2 | State change, no time gap | design; same |
| W4 duration-matched | 3 EC blocks (3 min, like one Dortmund file) | 3 other EC blocks | minutes | L1 | Still optimistic versus L3 | design; same |

Each LEMON block lasts 60 s, so a template needing more than 60 s of continuous EEG must concatenate non-adjacent blocks; 2-s epochs avoid the problem. LEMON has already been used for person identification with a shallow classifier, with accuracy falling as subjects were added ([Svetlakov et al. 2021](https://consensus.app/papers/details/w:dd5de370-3de2-4701-ab9c-535e0bf040a3/?utm_source=claude_desktop), PLAUSIBLE); no LEMON EER under a within-session split was found.

## Workstream 2 — Literature map: leakage is proven for raw templates, untested after EEG protection

The literature splits cleanly. Unprotected EEG templates leak sex and age, and large-N work shows that leakage is stronger than Höller & Uhl's small clinical sample suggests. Cancelable EEG templates exist and report EER, but none measures soft-biometric leakage after protection. The one direct experiment on protected templates is in face recognition and matches the theory: leakage survives a stolen key and collapses under secret per-user keys. Full author lists for verified entries are in the consolidated BibTeX block (Output C); "Use" means **baseline** (a number to compare against), **method** (a design to borrow) or **caution** (a pitfall to avoid).

### What Höller & Uhl actually did, and why their numbers are upper bounds

Höller & Uhl studied **60 participants: 27 with mild cognitive impairment or subjective complaints, 13 with temporal-lobe epilepsy and 20 healthy controls (36 women, 24 men)**, each recorded eyes-closed at rest in two sessions two weeks apart, 27 EEG channels at 500 Hz, re-referenced to linked earlobes, cut to 123 s and split into six 20.5-s epochs per session. Templates were the mean of three z-scored epoch feature vectors, built from 16 feature types (PSD, order-41 MVAR coefficients and 14 MVAR-derived connectivity measures) averaged in δ 2–4, θ 5–7, α 8–13, β 14–30 and γ 31–80 Hz. A linear SVM with t-test ranking and forward wrapper selection ran inside a three-layer nested, **subject-wise**, stratified 5-fold cross-validation ([Höller & Uhl 2018, ACM DL full text](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006), VERIFIED).

| Attribute (best accuracy over 16 features × 3 session scenarios) | Single epoch, full band | Single epoch, θ–β | Template, full band | Template, θ–β |
|---|---|---|---|---|
| Sex | .68 | .65 | .70 | .70 |
| Young (< 36) vs old (≥ 63) | .77 | .79 | .81 | .84 |
| Young vs middle | .74 | .75 | .74 | .78 |
| Middle vs old | .61 | .67 | .61 | .63 |
| CNS-active drugs | .76 | .75 | .82 | .75 |

Source: Table 2 of [Höller & Uhl 2018](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006), VERIFIED.

Four facts make these numbers a ceiling rather than a target. They are **raw accuracies against unbalanced classes**: guessing "female" already scores 0.60, and for young (N = 8) vs old (N = 27) the majority baseline is about 0.77, so 0.81 is barely above it (eeg_biometrics note, arithmetic from VERIFIED counts). Each value is a **maximum over 16 features, three session scenarios and two band settings** with no multiplicity correction. The sample is mostly clinical, age is tied to diagnosis, and TLE fully overlaps CNS medication. And the paper's own age bins (8 + 27 + 27) sum to 62, not 60, while its reference line says "10 pages" although Crossref and IRIS give pp. 31–42 (VERIFIED, same source). Most telling for this project: **plain PSD templates carried little sex information (about 0.46–0.57)**; the best sex values came from coherence-type and AR measures (VERIFIED from parsed figure data, but the session scenario of each value is unclear, so check the original figures before quoting). The student's band-power templates are therefore closer to Höller & Uhl's weakest feature than to their headline, while large-N studies below show band power alone reaching about 70% for sex. The templates were unprotected and the paper reports no EER; the companion TIFS paper does (row 2 below).

### (a) Höller & Uhl and follow-ups

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Höller, Y., Uhl, A. 2018. Do EEG-biometric templates threaten user privacy? Proc. 6th ACM Workshop on Information Hiding and Multimedia Security (IH&MMSec '18), Innsbruck, pp. 31–42 | 60 (20 HC, 40 patients) | Unprotected MVAR/PSD templates predicted sex (≤ .70), age group (≤ .81–.84), epilepsy (≤ .86) and CNS drugs (≤ .82) above chance | Motivation; P0 analogue; **caution** on raw-accuracy chance levels, max-over-configurations, small clinical N | VERIFIED (full text) | [10.1145/3206004.3206006](https://doi.org/10.1145/3206004.3206006); [IRIS record](https://iris.landsbokasafn.is/en/publications/do-eeg-biometric-templates-threaten-user-privacy/) |
| Höller, Y., Bathke, A. C., Uhl, A. 2019. Age, sex, and pathology effects on stability of electroencephalographic biometric features based on measures of interaction. IEEE TIFS 14(2):459–471 | 60, 2 sessions 2 weeks apart | EER 5.34% within one EEG, 9.70% with sessions pooled, 22% with cross-session CV; age, sex and pathology interacted with feature stability | **Baseline** (cross-session EER); **caution** (same-session inflation) | VERIFIED (abstract) | [10.1109/TIFS.2018.2854728](https://doi.org/10.1109/TIFS.2018.2854728) |
| Höller, Y., Bathke, A. C., Uhl, A. 2026. Stability of EEG-biometrics: the role of artifacts in within vs. cross session authentication. IET Biometrics 2026(1), art. 5158377 | 90 epilepsy-unit patients, ≤ 6 sessions over 3 days, tasks not rest, 17 ch | With artefacts excluded, mean EER 6.24–14.49% within session vs 21.17–26.27% across sessions; best within-session values near 0.01% | **Caution** (protocol); method (artefact handling) | VERIFIED (full text) | [10.1049/bme2/5158377](https://doi.org/10.1049/bme2/5158377) |
| Matovu, R., Serwadda, A. 2016. Your substance abuse disorder is an open secret! Gleaning sensitive personal information from templates in an EEG-based authentication system. IEEE BTAS 2016, pp. 1–7 | 50 (25 alcoholic, 25 control), UCI/SUNY ERP task | α/β PSD-statistic templates authenticated at HTER 0.155 and revealed alcoholism at HTER ≈ 0.245 on disjoint users | Related work (earliest EEG template-leakage precedent) | VERIFIED (full text, query extraction) | [10.1109/BTAS.2016.7791210](https://doi.org/10.1109/BTAS.2016.7791210) |
| Wang, M., Wang, S., Hu, J. 2022. Cancellable template design for privacy-preserving EEG biometric authentication systems. IEEE TIFS 17:3350–3364 | PhysioNet EEGMMIDB, 109, rest EO/EC | Key-seeded permutation, Hadamard product and underdetermined projection of β-band graph features; EER EO 5.19% → 11.31%, EC 11.27% → 15.90%, fused EO+EC 8.58%; no attribute test | **Method** (closest cancelable EEG design); **baseline** (EER cost of protection) | VERIFIED (full-text extraction; re-check Tables I–II) | [10.1109/TIFS.2022.3204222](https://doi.org/10.1109/TIFS.2022.3204222); [arXiv 2203.16730](https://arxiv.org/abs/2203.16730) |
| Wang, M. et al. 2022. PolyCosGraph: a privacy-preserving cancelable EEG biometric system. IEEE TDSC | n/r | Polynomial-cosine transform of graph features; EER 1.49% rest, 0.68% MI, 0.46% movie, said to equal unprotected; motivation cites age/gender/health leakage but no attribute test | Related work; gap statement | VERIFIED (abstract); DOI PLAUSIBLE (OpenAlex only) | [Consensus record](https://consensus.app/papers/details/w:e2eb2947-e306-40d7-a471-ea216b3528ba/?utm_source=claude_desktop); doi 10.1109/tdsc.2022.3218782 |
| Wang, M. et al. 2024. Cancellable deep learning framework for EEG biometrics. IEEE TIFS | n/r | GAN-approximated non-invertible transform against model-inversion and hill-climbing; no attribute numbers | Related work (deep cancelable) | VERIFIED (abstract); DOI PLAUSIBLE | [Consensus record](https://consensus.app/papers/details/w:630db212-6530-4a00-b4d8-ce6933cbd4c1/?utm_source=claude_desktop) |
| Jalaly Bidgoly, A. et al. 2022. Towards a universal and privacy preserving EEG-based authentication system. Sci Rep | n/r (3 channels) | Stores a deep "fingerprint" instead of raw EEG; ≈ 98% for unseen users; "privacy" means only that raw EEG is not stored | **Caution** (privacy claims without leakage tests) | VERIFIED (abstract); DOI PLAUSIBLE | [Consensus record](https://consensus.app/papers/details/w:964a0b3e-ae21-4dbb-ab9f-22545820ab57/?utm_source=claude_desktop) |
| (Authors not retrieved) 2024. Investigating data protection mechanisms for EEG biometric authentication. IEEE BigData 2024 | unknown | Not opened; title suggests it may test leakage after protection | **Must read before claiming novelty** | UNVERIFIED | doi 10.1109/bigdata62323.2024.10826073 (OpenAlex title only) |
| Ros, T. et al. 2025. Return of the GEDAI: unsupervised EEG denoising based on leadfield filtering. bioRxiv preprint | uses ds005385 | Uses an EEG fingerprinting benchmark on Dortmund data; describes the files as 62 ch at 100 Hz, which conflicts with the primary files | **Caution**: possible prior identity use of Dortmund; check its numbers | VERIFIED (passage; preprint) | [10.1101/2025.10.04.680449](https://doi.org/10.1101/2025.10.04.680449) |
| Azami, H. et al. 2025. Conference abstract, Alzheimer's & Dementia | Dortmund, 608 | Age MAE 2.24 y (EO+EC), 2.92 y (EC), 4.14 y (EO), 10-fold CV | **Caution only**: far below every peer-reviewed EEG brain-age MAE (≈ 6–11 y); the sex-age note flags MAE < 6 y from band power as a leakage warning; split unit unknown | VERIFIED (abstract); no DOI; not peer-reviewed in full | [Consensus record](https://consensus.app/papers/details/w:1c209b9b-c367-461f-9b49-48ee7d6ad96f/?utm_source=claude_desktop) |

OpenAlex counts 25 works citing Höller & Uhl ([OpenAlex](https://api.openalex.org/works/doi:10.1145/3206004.3206006), VERIFIED); none of those opened measures leakage from protected EEG templates.

### (b) EEG authentication with cross-session EER

Most sub-2% EERs come from one-visit data; probes from another day sit at about 5–25%. Every EER the project reports should carry three tags: within vs cross session, subject-disjoint training or not, and probe length/averaging (eeg_biometrics note, inference).

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Fallahi, M., Arias Cabarcos, P., Strufe, T. 2026. Advancing brainwave-based biometrics: a large-scale, multi-session evaluation. IEEE T-BIOM 8(3):445–460 | PEERS, 345 subjects (100 unseen at test), ~17 sessions over ~5 years, word-memorisation task, 1-s samples | ResNet1D + supervised contrastive loss, Euclidean matching: EER 10.28% (1 probe), 6.22% (4 probes); 6.7% at 1 day, 7.6% at 7 days, 14.3% at 1 year; fewer channels cost several points; deep beat PSD/AR | **Baseline** (large-N, subject-disjoint) | VERIFIED (arXiv v3 full text; check against published version) | [10.1109/TBIOM.2026.3666044](https://doi.org/10.1109/TBIOM.2026.3666044); [arXiv v3](https://arxiv.org/html/2501.17866v3) |
| Maiorana, E., La Rocca, D., Campisi, P. 2016. On the permanence of EEG signals for biometric recognition. IEEE TIFS 11(1):163–175 | 50 healthy, 3 resting sessions over ~1.5 months | Significant permanence achievable across sessions | Related work (permanence) | VERIFIED (abstract); 19 ch/EC+EO details PLAUSIBLE | [10.1109/TIFS.2015.2481870](https://doi.org/10.1109/TIFS.2015.2481870) |
| Maiorana, E., Campisi, P. 2018. Longitudinal evaluation of EEG-based biometric recognition. IEEE TIFS 13(5):1123–1138 | 45, 5–6 sessions over 3 years, 4 protocols | Recognition degrades with ageing but stays usable; EER 6.6–10.7% on 5-s probes per a secondary table | **Baseline** (long gap) | VERIFIED (catalogue abstract); EER PLAUSIBLE | [10.1109/TIFS.2017.2778010](https://doi.org/10.1109/TIFS.2017.2778010) |
| Huang, G. et al. 2022. M3CV: a multi-subject, multi-session, and multi-task database for EEG-based biometrics challenge. NeuroImage 264:119666 | 106 (95 with 2 sessions on different days), 6 paradigms incl. rest | Biometric competition dataset; cross-session and cross-task tests drop performance versus within-session | Related work; possible benchmark (no demographics) | VERIFIED (abstract) | [10.1016/j.neuroimage.2022.119666](https://doi.org/10.1016/j.neuroimage.2022.119666) |
| Plucińska, R. et al. 2023. Sensors 23:2057 | 29 × 20 resting sessions + 23 impostors | PSD + shallow net: 96.7% accuracy with 15 training sessions, 3.1% impostor success; single-session evaluation overestimates | **Caution** (single-session optimism) | VERIFIED (abstract) | [10.3390/s23042057](https://doi.org/10.3390/s23042057) |
| Chaurasia, A. K. et al. 2024. NeuroIDBench. J. Inf. Sec. Appl. | 54, 2 sessions, 1-s samples | Open benchmarking framework; EER 11.99% per Fallahi's table | Method (benchmark tooling) | PLAUSIBLE (snippets, secondary) | [10.1016/j.jisa.2024.103832](https://doi.org/10.1016/j.jisa.2024.103832); [arXiv 2402.08656](https://arxiv.org/abs/2402.08656) |
| Das 2016; Wu 2018; Debie 2021; Maiorana 2021 (via Fallahi Table X) | 40–54 each | EER 10–22% (3 sessions, ≤ 49 d); 5.75–7.07% (30 d); 1.16–1.93% (different days); 4.8–10.7% (≤ 15 months) | Comparison context only | PLAUSIBLE (secondary; full citations not retrieved) | [Fallahi arXiv v3](https://arxiv.org/html/2501.17866v3) |
| Four 2026 cross-session studies (titles/authors not retrieved) | M3CV and others | Zero-shot cross-session on M3CV drops Rank-1 to ≈ 2–5% and AUC to ≈ 0.53–0.56; small target-session calibration gives ≈ 1% cross-day EER; band power carries stable identity and segment-level splits leak it; cross-session accuracy 97% → 34%, EC most stable | **Caution** (cross-session collapse; window leakage) | PLAUSIBLE (abstracts / matched passages) | [10.3390/s26175471](https://doi.org/10.3390/s26175471); [10.3390/s26154811](https://doi.org/10.3390/s26154811); [10.3390/s26196180](https://doi.org/10.3390/s26196180); [10.1038/s41598-026-36840-4](https://doi.org/10.1038/s41598-026-36840-4) |
| La Rocca, D. et al. 2014. Human brain distinctiveness based on EEG spectral coherence connectivity. IEEE TBME 61(9):2406–2412 | PhysioNet, 108, single session | Coherence connectivity identified 100% in EC and EO; parieto-occipital power spectra 97.5% (EC) / 96.26% (EO) | **Caution** (single-session upper bound); feature ideas | VERIFIED (abstract) | [10.1109/TBME.2014.2317881](https://doi.org/10.1109/TBME.2014.2317881) |
| Fan 2021 (CIN); Monsy & Vinod 2020 (IET Biometrics); Vaezi 2026 (iScience) | PhysioNet 109 (+16), single session | EER 0.18% (CNN, 0.5 s), 0.39% (frequency-weighted power, correlation), 0% (β/γ synchronisation) | **Caution** only (inflated) | VERIFIED (abstracts); no DOIs | [Fan](https://consensus.app/papers/details/w:02ddba39-155a-447b-b90f-b6ad24f6b5e0/?utm_source=claude_desktop); [Monsy](https://consensus.app/papers/details/w:58942740-9d48-4399-ac05-3ba469542c7a/?utm_source=claude_desktop); [Vaezi](https://consensus.app/papers/details/w:c7b05f24-dbe8-4a16-a782-d9b7c0353413/?utm_source=claude_desktop) |
| Zhang, Y. et al. 2021. Brain Sciences | 6 recordings over 6 months | Resting connectivity identification > 90%, stable over 6 months, frontal-driven | Related work (stability) | VERIFIED (abstract) | [10.3390/brainsci11101266](https://doi.org/10.3390/brainsci11101266) |
| Näpflin, M. et al. 2007. Clinical Neurophysiology | 55 healthy adults | Resting spectra stable within individuals over more than a year | Related work (spectral permanence) | VERIFIED (truncated abstract) | [10.1016/j.clinph.2007.07.022](https://doi.org/10.1016/j.clinph.2007.07.022) |
| Campisi, P., La Rocca, D. 2014. Brain waves for automatic biometric-based user recognition. IEEE TIFS 9(5):782–800 | review | Critical review of uniqueness, permanence, protocols and claimed advantages | Introduction (seminal survey) | VERIFIED (abstract + metadata) | [10.1109/TIFS.2014.2308640](https://doi.org/10.1109/TIFS.2014.2308640) |
| Gui, Q., Ruiz-Blondet, M. V., Laszlo, S., Jin, Z. 2019. A survey on brain biometrics. ACM Comput. Surv. 51(6):1–38 | review | Acquisition, databases, features, classifiers; security and permanence open | Introduction (seminal survey) | VERIFIED (abstract + metadata) | [10.1145/3230632](https://doi.org/10.1145/3230632) |
| Chan, H.-L. et al. 2018. Front. Neuroinform. | review | Temporal stability and state changes are the main deployment barriers | Introduction | VERIFIED (abstract) | [10.3389/fninf.2018.00066](https://doi.org/10.3389/fninf.2018.00066) |
| de Ataide, M. L. et al. 2026. Sensors | review | Most EEG-biometric studies use young healthy people; older adults vary more within subject | Introduction (why a 20–70 cohort matters) | VERIFIED (abstract + passage) | [10.3390/s26134045](https://doi.org/10.3390/s26134045) |
| Demuru 2020; Valizadeh 2019; Fraschini 2019 | various | Aperiodic slope/offset are subject-specific; connectivity metrics identify at 0.98–1; spurious connectivity and frequency content can drive identification | Feature ideas; **caution** | VERIFIED (abstracts); no DOIs | [Demuru](https://consensus.app/papers/details/w:fd63e3c8-5a1d-4be3-aeb3-6c5195b6793a/?utm_source=claude_desktop); [Valizadeh](https://consensus.app/papers/details/w:aeb22277-7250-4782-ace2-9ba91d78c7bf/?utm_source=claude_desktop); [Fraschini](https://consensus.app/papers/details/w:1fbce0c7-2b40-475f-bfdc-951f551ca1d0/?utm_source=claude_desktop) |
| Ozdenizci, O. et al. 2019. arXiv 1903.11673 | n/r | Adversarial training learns session-invariant person features | Optional method | VERIFIED (abstract) | [arXiv 1903.11673](https://arxiv.org/abs/1903.11673) |

### (c) Sex and age/brain-age from resting EEG

For a band-power attacker on Dortmund the notes predict **sex balanced accuracy ≈ 0.65–0.80 (AUC ≈ 0.70–0.85)** and **age MAE ≈ 8–10 y (R² ≈ 0.3–0.5)** against a 12.7-y dummy; sex above 0.90 from band power on a few hundred people, or age MAE below about 6 y, should trigger a leakage hunt (sex_age_alpha note, inference from the rows below).

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| van Putten, M. J. A. M., Olbrich, S., Arns, M. 2018. Predicting sex from brain rhythms with deep learning. Sci Rep 8:3069 | 1308 healthy adults (18–98), 2-s EC epochs, 24 ch, 0.5–25 Hz | CNN 81% on 308 held-out people (simulated chance threshold 63%); logistic regression on β power 70% | **Baseline** (closest to 2-s band-power templates) | VERIFIED (full text) | [10.1038/s41598-018-21495-7](https://doi.org/10.1038/s41598-018-21495-7) |
| Jochmann, T. et al. 2023. Sex-related patterns in the electroencephalogram and their relevance in machine learning classifiers. Hum Brain Mapp 44(14):4848–4858 | TUH normal, 1140 + 142 evaluation | 78% balanced accuracy (raw), 74% after ICA; every band 70–75%; decodable from topography alone; relevance on QRS (ECG) | **Caution** (ECG, topography, anatomy) | VERIFIED (full text) | [10.1002/hbm.26417](https://doi.org/10.1002/hbm.26417) |
| Khayretdinova, M. et al. 2024. Prediction of brain sex from EEG. NeuroImage 285:120495 | TDBRAIN, 1051 (mostly psychiatric) | LightGBM on 4298 qEEG features 80% balanced accuracy (AUC 0.880); DCNN 84.1% (AUC 0.891) | **Baseline** (feature-based attacker) | VERIFIED (abstract + full-text extraction) | [10.1016/j.neuroimage.2023.120495](https://doi.org/10.1016/j.neuroimage.2023.120495) |
| Bomatter, P. et al. 2024. Machine learning of brain-specific biomarkers from EEG. eBioMedicine 106:105259 | > 2600 recordings (TUAB 1363, TDBRAIN) | Log-power models near deep-net level: sex ≈ 75–85% balanced accuracy, AUC ≈ 0.9; age R² ≈ 0.6–0.8; autoreject helped, ICA lowered scores, so non-brain signals carry part of the information | **Method** (log band power + ridge) and **caution** (artefacts feed the attacker) | VERIFIED (full text) | [10.1016/j.ebiom.2024.105259](https://doi.org/10.1016/j.ebiom.2024.105259) |
| Bučková, B. et al. 2020. Front Neurosci 14:589303 | 134 patients with depression, 19 ch | One relative-β feature gave AUC 0.72–0.74; a 19-channel model overfitted under leave-one-out | **Caution** (small-N multichannel overfitting) | VERIFIED (full text) | [10.3389/fnins.2020.589303](https://doi.org/10.3389/fnins.2020.589303) |
| Tveter, M. et al. 2024. Brain Informatics | 1780 children/adolescents (HBN) | Deep net 90.7% (AUC 0.947); every band alone classified well | Upper bound only (children) | VERIFIED (full text) | [10.1186/s40708-024-00239-6](https://doi.org/10.1186/s40708-024-00239-6) |
| Hagemann, D. et al. 2008. Skull thickness and magnitude of EEG alpha activity. Clin Neurophysiol 119(6):1271–1280 | 49 with MRI | Alpha power correlates moderately with local skull thickness | **Caution** (anatomy confounds absolute power) | VERIFIED (abstract) | [10.1016/j.clinph.2008.02.010](https://doi.org/10.1016/j.clinph.2008.02.010) |
| Truong, D. et al. 2021. arXiv 2105.04762 (preprint) | 1574 | CNNs on raw EEG beat CNNs on spectra for sex | Shows band-power attacker is a lower bound | VERIFIED (abstract; preprint) | [arXiv 2105.04762](https://arxiv.org/abs/2105.04762) |
| Engemann, D. A. et al. 2022. A reusable benchmark of brain-age prediction from M/EEG resting-state signals. NeuroImage 262:119521 | Cam-CAN 646, LEMON 227, CHBP 282, TUAB 1385 | Best EEG R² ≈ 0.60–0.71; hand-crafted + RF robust; MAE must be read against a dummy (LEMON 18.70 y, CHBP 7.33 y) | **Baseline + method** | VERIFIED (abstract + Table 1 extraction) | [10.1016/j.neuroimage.2022.119521](https://doi.org/10.1016/j.neuroimage.2022.119521) |
| Al Zoubi, O. et al. 2018. Predicting age from brain EEG signals—a machine learning approach. Front Aging Neurosci 10:184 | 468, 18–58 y | Stacked ensemble R² 0.37, MAE 6.87 y; single features r ≤ 0.34; MAE similar by sex | **Baseline** (hand-crafted, 40-y range) | VERIFIED (full text) | [10.3389/fnagi.2018.00184](https://doi.org/10.3389/fnagi.2018.00184) |
| Gemein, L. A. W. et al. 2024. Imaging Neuroscience 2 | TUAB non-pathological | Temporal CNN MAE 6.6 y, R² 0.73; brain-age gap behaves like a trait | Upper reference | VERIFIED (abstract) | [10.1162/imag_a_00210](https://doi.org/10.1162/imag_a_00210) |
| Khayretdinova, M. et al. 2022. Front Aging Neurosci 14:1019869 | TDBRAIN 1274 | DCNN MAE 5.96 y; EO+EC best; absolute power falls with age in all bands | Upper reference | VERIFIED (abstract) | [10.3389/fnagi.2022.1019869](https://doi.org/10.3389/fnagi.2022.1019869) |
| Kounios, J. et al. 2024. Front Neuroergon 5:1340732 | low-cost headset | r = 0.582 on test; r = 0.963 only after bias correction | **Caution** (bias-corrected r is not MAE) | VERIFIED (abstract) | [10.3389/fnrgo.2024.1340732](https://doi.org/10.3389/fnrgo.2024.1340732) |
| Hu, S. et al. 2025. Front Aging Neurosci 17:1559067 | 5–97 y | MAE 2.95 y, R² 0.86, driven by childhood | **Caution** (not comparable with adults) | VERIFIED (abstract) | [10.3389/fnagi.2025.1559067](https://doi.org/10.3389/fnagi.2025.1559067) |

**Conflict: Khayretdinova sex accuracy.** The EEG-biometrics note cites "2023, 85%, AUC 0.89" from an abstract record; the sex-age note, from the publisher full text, gives 80% (LightGBM) and 84.1% (DCNN). **Trust the full-text figures**; the paper is volume 285 (2024), published online in 2023. **Conflict: van Putten article number.** One note leaves it UNVERIFIED; the other adds 3069 from Europe PMC metadata; use 3069. **Conflict: is LEMON in Engemann 2022?** One note says UNVERIFIED; the sex-age note read Table 1 with LEMON (227, 20–77, bimodal); trust the latter.

### (d) Template protection: constructions, standards, attacks, theory, EEG-specific work

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Ratha, N. K., Connell, J. H., Bolle, R. M. 2001. Enhancing security and privacy in biometrics-based authentication systems. IBM Syst. J. 40(3):614–634 | n/a | Usually credited with key-dependent, repeatable, intentional distortions (cancelable biometrics) | Related work (origin) — read before citing | Bibliographic VERIFIED; content PLAUSIBLE | [10.1147/sj.403.0614](https://doi.org/10.1147/sj.403.0614) |
| Teoh, A. B. J., Ngo, D. C. L., Goh, A. 2004. Biohashing: two factor authentication featuring fingerprint data and tokenised random number. Pattern Recognit. 37(11):2245–2255 | fingerprint | Original BioHashing (token × features) | Method origin | VERIFIED (audit; author-field order artefact: Crossref family name "Jin") | [10.1016/j.patcog.2004.04.011](https://doi.org/10.1016/j.patcog.2004.04.011) |
| Teoh, A. B. J., Goh, A., Ngo, D. C. L. 2006. Random multispace quantization as an analytic mechanism for BioHashing. IEEE TPAMI 28(12):1892–1901 | n/a | Explains BioHashing as token-mixed random projection then quantisation | Method (P1/P3 design) | Bibliographic VERIFIED; content PLAUSIBLE | [10.1109/TPAMI.2006.250](https://doi.org/10.1109/TPAMI.2006.250) |
| Kong, A. et al. 2006. An analysis of BioHashing and its variants. Pattern Recognit. 39(7):1359–1368 | simulations | Zero-EER claims assume the impostor never holds the token; without it BioHashing did worse than the bare biometric | **Caution** (PU EER protocol) | VERIFIED (abstract) | [10.1016/j.patcog.2005.10.025](https://doi.org/10.1016/j.patcog.2005.10.025) |
| Lumini, A., Nanni, L. 2007. An improved BioHashing for human authentication. Pattern Recognit. 40(3):1057–1065 | n/r | Stolen token is BioHashing's main weakness | Threat model | VERIFIED (abstract) | [10.1016/j.patcog.2006.05.030](https://doi.org/10.1016/j.patcog.2006.05.030) |
| Teoh, A. B. J., Kuan, Y. W., Lee, S. 2008. Cancellable biometrics and annotations on BioHash. Pattern Recognit. 41(6):2034–2044 | n/r | Models BioHash as JL-based quantised random projections; stolen-token accuracy poorer than stolen-biometric | Theory; EER predictions | VERIFIED (abstract) | [10.1016/j.patcog.2007.12.002](https://doi.org/10.1016/j.patcog.2007.12.002) |
| Lacharme, P., Cherrier, E., Rosenberger, C. 2013. Preimage attack on BioHashing. SECRYPT 2013, pp. 363–370 | FVC2002, dims 152/256 | Documents Gram–Schmidt projection, m = n, threshold 0; with seed and BioCode known, a genetic algorithm reconstructs features that survive re-keying | **Method** (parameters) and attack | VERIFIED (full text) | [10.5220/0004524103630370](https://doi.org/10.5220/0004524103630370) |
| Krivokuća, V., Marcel, S. 2019 (finger-vein BioHash) | finger vein | Stolen-token performance improves with longer BioHash, limited by matrix memory | Supports an m sweep | VERIFIED (abstract); no DOI | [Consensus record](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop) |
| Juels, A., Wattenberg, M. 1999. A fuzzy commitment scheme. ACM CCS 1999, pp. 28–36; Juels, A., Sudan, M. 2006. A fuzzy vault scheme. Des. Codes Cryptogr. 38(2):237–257 | n/a | Key-binding cryptosystems (alternatives to P1–P3) | Related work | Bibliographic VERIFIED; content PLAUSIBLE | [10.1145/319709.319714](https://doi.org/10.1145/319709.319714); [10.1007/s10623-005-6343-z](https://doi.org/10.1007/s10623-005-6343-z) |
| Rathgeb, C., Uhl, A. 2011. A survey on biometric cryptosystems and cancelable biometrics. EURASIP J. Inf. Secur. 2011:3 | review | Taxonomy of key binding/generation vs cancelable transforms | Related work | VERIFIED (abstract) | [10.1186/1687-417X-2011-3](https://doi.org/10.1186/1687-417X-2011-3) |
| Patel, V. M., Ratha, N. K., Chellappa, R. 2015. Cancelable biometrics: a review. IEEE SPM 32(5):54–65 | review | Revocable, non-invertible transforms and their drawbacks | Related work | VERIFIED (abstract) | [10.1109/MSP.2015.2434151](https://doi.org/10.1109/MSP.2015.2434151) |
| Nandakumar, K., Jain, A. K. 2015. Biometric template protection: bridging the performance gap between theory and practice. IEEE SPM 32(5):88–100 | review | Non-invertibility, revocability and non-linkability rarely coexist without accuracy loss | Discussion (trade-off) | Bibliographic VERIFIED; content PLAUSIBLE | [10.1109/MSP.2015.2427849](https://doi.org/10.1109/MSP.2015.2427849) |
| ISO/IEC 24745:2022. Information security, cybersecurity and privacy protection — Biometric information protection. Edition 2, Feb 2022, 63 pp., JTC 1/SC 27 | standard | Confidentiality, integrity and renewability/revocability for stored and transferred biometric data; threat/countermeasure analysis; application models; excludes key management | Requirements framing | VERIFIED (iso.org via Firecrawl; IEC Webstore 2022-02-08) | [iso.org 75302](https://www.iso.org/standard/75302.html); [IEC Webstore](https://webstore.iec.ch/en/publication/74235) |
| ISO/IEC 30136:2018. Performance testing of biometric template protection schemes. Edition 1, Mar 2018, 23 pp., JTC 1/SC 37 | standard | Requires measuring and reporting accuracy, attack success, and information leaked about the original biometric; guidance on diversity and unlinkability; status "to be revised", DIS 30136 in development | **Method** (attribute inference = leakage reporting) | VERIFIED (iso.org via Firecrawl) vs PLAUSIBLE (course note: iso.org blocked, WebSearch only) → trust the Firecrawl read; title prefix "Information technology —" UNVERIFIED | [iso.org 53256](https://www.iso.org/standard/53256.html); [DIS 30136](https://www.iso.org/standard/88841.html) |
| ISO/IEC 19795-1:2021. Biometric performance testing and reporting (Edition 2, May 2021, JTC 1/SC 37) | standard | Principles for testing error rates, metrics, test-data recording and reporting; excludes presentation attacks | Method (EER reporting) | Scope VERIFIED; exact title and metric definitions UNVERIFIED | [iso.org 73515](https://www.iso.org/standard/73515.html) |
| Gomez-Barrero, M. et al. 2018. General framework to evaluate unlinkability in biometric template protection systems. IEEE TIFS 13(6):1406–1420 | several schemes | Quantifies unlinkability from mated vs non-mated cross-system score distributions; reads 24745 as requiring irreversibility and unlinkability | Optional unlinkability test | VERIFIED (abstract); D↔ details PLAUSIBLE | [10.1109/TIFS.2017.2788000](https://doi.org/10.1109/TIFS.2017.2788000) |
| Dong, X., Jin, Z., Teoh, A. B. J. 2019. GASAF, arXiv 1905.03021; Dong et al. 2024; Belguechi et al. 2025 | BioHashing, Bloom filters, IoM | Similarity-preserving schemes yield usable pre-images and cross-matching; distance scores are the weak point | Attacks (KK) | VERIFIED (abstracts) | [arXiv 1905.03021](https://arxiv.org/abs/1905.03021); [Dong 2024](https://consensus.app/papers/details/w:53bc8986-3e9e-4be8-bb5b-76c90064e2c6/?utm_source=claude_desktop); [Belguechi 2025](https://consensus.app/papers/details/w:97b51a39-8780-4212-bc3b-829a8fb067bd/?utm_source=claude_desktop) |
| Yang et al. 2021, JISA (attack via record multiplicity) | random projection | Several transformed templates plus their keys form a solvable linear system | Threat model (key renewal leakage) | VERIFIED (abstract) | [Consensus record](https://consensus.app/papers/details/w:9e964cb5-7b64-4d7d-be55-93c605b07777/?utm_source=claude_desktop) |
| Otroshi Shahreza, H. et al. 2023. Benchmarking of cancelable biometrics for deep templates. arXiv 2302.13286 | face, voice, finger vein, iris | EER under secret user keys vs stolen (same key for all): e.g. voice 6.4% unprotected, BioHash 5.28% normal / 7.64% stolen; iris 2.05 → 0.14 / 2.77 | **Baseline** (normal vs stolen EER) | VERIFIED (arXiv tables, extraction); preprint | [arXiv 2302.13286](https://arxiv.org/abs/2302.13286) |
| Charikar, M. S. 2002. Similarity estimation techniques from rounding algorithms. STOC 2002, pp. 380–388 | theory | Random-hyperplane hashes disagree with probability θ/π, so Hamming distance estimates angle | Theory; matching rule for P3 | VERIFIED (abstract) | [10.1145/509907.509965](https://doi.org/10.1145/509907.509965) |
| Dasgupta, S., Gupta, A. 2003. An elementary proof of a theorem of Johnson and Lindenstrauss. Random Struct. Algorithms 22(1):60–65; Achlioptas, D. 2003. Database-friendly random projections. JCSS 66(4):671–687; Goemans, M. X., Williamson, D. P. 1995. J. ACM 42(6):1115–1145 | theory | Gaussian (or ±1) projections preserve distances; random-hyperplane rounding separates with probability θ/π | Theory (norm survival) | Bibliographic VERIFIED; content PLAUSIBLE | [10.1002/rsa.10073](https://doi.org/10.1002/rsa.10073); [10.1016/S0022-0000(03)00025-4](https://doi.org/10.1016/S0022-0000(03)00025-4); [10.1145/227683.227684](https://doi.org/10.1145/227683.227684) |
| Li 2019 (AAAI, sign random projections); Li, Mitzenmacher, Shrivastava 2013; Paul et al. (arXiv 1211.6085); Shi et al. (arXiv 1206.4651); IoM hashing (arXiv 1703.05455) | theory | 1-bit projection shrinks correlation by √(2/π); few bits suffice for linear SVMs; projections preserve SVM margins; IoM is magnitude-independent | Theory for P1/P3 predictions | VERIFIED (abstracts) | [Li 2019](https://consensus.app/papers/details/w:9a64e23b-cac3-44a8-9a9b-85d83179b444/?utm_source=claude_desktop); [arXiv 1308.2218](https://arxiv.org/abs/1308.2218); [arXiv 1211.6085](https://arxiv.org/abs/1211.6085); [arXiv 1206.4651](https://arxiv.org/abs/1206.4651); [arXiv 1703.05455](https://arxiv.org/abs/1703.05455) |
| Maiorana, La Rocca, Campisi 2015 (cognitive biometric cryptosystems); EUSIPCO 2017 fuzzy-commitment EEG; Damaševičius et al. 2018 (EEG commitment, 42 subjects); Salama et al. 2023 (optical cancelable EEG) | small | EEG cryptosystems exist; EER claims near 0 in lower-tier venues | Related work only | PLAUSIBLE (secondary) / VERIFIED abstract (Salama) | [EUSIPCO 2017 PDF](https://new.eurasip.org/Proceedings/Eusipco/Eusipco2017/papers/1570347072.pdf); [10.1155/2018/1867548](https://www.doi.org/10.1155/2018/1867548); [Salama](https://consensus.app/papers/details/w:c23bc142-9007-4f78-92f3-2a3156e9b8f5/?utm_source=claude_desktop) |

**Conflict: did Wang, Wang & Hu 2022 lose EER?** The EEG-biometrics note's literature map, built from the abstract, says the transform kept EER "unchanged (8.58%)". The template-protection note's full-text extraction shows single-protocol EER rising (EO 5.19% → 11.31%, EC 11.27% → 15.90%) and 8.58% only for fused EO+EC in the protected domain. **Trust the full text**: the abstract's "equal performance" refers to the fused system. Whether those protected numbers use per-user or lost keys is UNVERIFIED (check Table II).

### (e) Soft-biometric leakage from protected templates and attribute suppression

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Melzi, P. et al. 2025. Cancelable face biometrics with soft-biometric privacy enhancement. IEEE Access 13:128420–128431 | DiveFace eval (ArcFace 512-d) | BioHashing sex estimation 92% unprotected, **88% with stolen (shared) key, 50% with secret user keys**; ethnicity 88/79/33%; IoM 70/49%; MLP-Hash 75/53% | **Baseline + method** (closest experiment) | VERIFIED (full-text extraction) | [10.1109/ACCESS.2025.3590989](https://doi.org/10.1109/ACCESS.2025.3590989) |
| Tapia, J. E., Perez, C. A., Bowyer, K. W. 2016. Gender classification from the same iris code used for recognition. IEEE TIFS 11(8):1760–1770 | 1500 subjects, person-disjoint | Recognition bits leak gender: 77.33/74.66% all bits, ≈ 85% selected bits, 89% fused; non-disjoint splits add ≈ 5 points | **Baseline** for P2/P3; **caution** (confounds, split) | VERIFIED (full text) | [10.1109/TIFS.2016.2550418](https://doi.org/10.1109/TIFS.2016.2550418) |
| Kuehlkamp, A., Becker, B., Bowyer, K. 2017. WACV (arXiv 1702.01304) | iris | Controlling mascara and averaging splits shows much weaker gender signal | **Caution** (nuisance correlates) | PLAUSIBLE | [arXiv 1702.01304](https://arxiv.org/pdf/1702.01304) |
| Dantcheva, A., Elia, P., Ross, A. 2016. What else does your biometric data reveal? A survey on soft biometrics. IEEE TIFS 11(3):441–467 | review | Gender, age, ethnicity extractable across modalities | Related work | VERIFIED (abstract) | [10.1109/TIFS.2015.2480381](https://doi.org/10.1109/TIFS.2015.2480381) |
| Terhörst, P. et al. 2019. Suppressing gender and age in face templates using incremental variable elimination. ICB 2019, pp. 1–8 | face | Removing attribute-predictive variables suppresses gender/age with little recognition loss | Discussion (mitigation) | VERIFIED (abstract) | [10.1109/ICB45273.2019.8987331](https://doi.org/10.1109/ICB45273.2019.8987331) |
| Osorio-Roig, D. et al. 2022. An attack on facial soft-biometric privacy enhancement. IEEE T-BIOM | face | Black-box access plus a small labelled set recovers gender ≈ 90% by similarity voting | **Method** (similarity-voting attacker) | VERIFIED (abstract); DOI not retrieved | [Consensus record](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop) |
| Öztürk et al. TEMPER (arXiv 2604.11250, preprint) | n/r | Leakage = balanced accuracy of the strongest of four attacker families trained on transformed templates | **Method** (report strongest attacker) | VERIFIED (abstract; not peer-reviewed) | [arXiv 2604.11250](https://arxiv.org/abs/2604.11250) |
| Nautsch, A. et al. 2019. Preserving privacy in speaker and speech characterisation. Comput. Speech Lang. 58:441–480 | review | Unlinkability, irreversibility, renewability; function creep | Related work (other modality) | VERIFIED (abstract) | [10.1016/j.csl.2019.06.001](https://doi.org/10.1016/j.csl.2019.06.001) |
| Yalavarthi 2024 (FG); Verheyen 2026 (EuroS&P); Osorio-Roig 2023 (arXiv 2310.03005) | face | Protected templates may still leak age/gender/race; leaked templates can be reconstructed into recognisable inputs | Related work | VERIFIED (abstracts) | [Yalavarthi](https://consensus.app/papers/details/w:bf0114ce-b272-41b1-9140-d1e00f86e32d/?utm_source=claude_desktop); [Verheyen](https://consensus.app/papers/details/w:4387cc17-e7d2-4c17-9633-deeacb31783f/?utm_source=claude_desktop); [arXiv 2310.03005](https://arxiv.org/abs/2310.03005) |
| Garofalo et al. 2020 (gait); Mirjalili & Ross 2017; Othman & Ross 2015; PrivacyNet (arXiv 2001.00561); SensitiveNets (arXiv 1902.00334) | various | Adversarial or perturbation suppression lowers attribute inference (gait gender 73% → 52% at ≈ 6% verification cost) | Related work (suppression) | VERIFIED (abstracts) | [Garofalo](https://consensus.app/papers/details/w:7bc61cb6-4009-4a2c-ae41-9a48bfc9cba0/?utm_source=claude_desktop); [arXiv 2001.00561](https://arxiv.org/abs/2001.00561); [arXiv 1902.00334](https://arxiv.org/abs/1902.00334) |
| NeuroPriv (Gomasta, S. S. et al. 2026); Meng, L. et al. 2023 (IEEE TNSRE); Meng, L. et al. 2024 (IEEE SMC); Jaberi, M. et al. 2025 (IEEE SMC) | EEGMAT; 7 BCI datasets; VR EEG | EEG features leak gender (0.858), age (0.789), identity; adversarial or perturbation defences cut them (e.g. 0.563/0.467/0.206) while task accuracy holds; identity-unlearnable EEG cut identification 70% → ≤ 21% | Related work (EEG suppression, task utility not EER) | VERIFIED (abstracts); no DOIs | [NeuroPriv](https://consensus.app/papers/details/w:7e682b47-785d-402d-b878-1f25d242a0e6/?utm_source=claude_desktop); [Meng 2023](https://consensus.app/papers/details/w:4afbc424-e945-4b7d-bafd-818893dcd057/?utm_source=claude_desktop); [Meng 2024](https://consensus.app/papers/details/w:dacfd9f8-1d10-4102-a48a-21ff692da6ff/?utm_source=claude_desktop); [Jaberi](https://consensus.app/papers/details/w:4e869cc6-287b-40d3-90d0-34f0882097e0/?utm_source=claude_desktop) |
| Fidas, C. A. et al. 2023. IEEE Access | 108 EEG-authentication experiments | Recommends homomorphically encrypted templates against leakage; leakage recognised but rarely measured | Introduction (gap) | VERIFIED (abstract); no DOI | [Consensus record](https://consensus.app/papers/details/w:f0b76a0a-96e9-4b25-92aa-85b923cf05cc/?utm_source=claude_desktop) |

### (f) Alpha power versus age, and the bugs that hide or fake it

The supervisor's alpha check (EC alpha at Pz, O1, O2, young vs old) is a pipeline sanity test, not a finding: the effect is moderate and well replicated, so a null or reversed result points to a bug.

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Tröndle, M. et al. 2023. Decomposing age effects in EEG alpha power. Cortex 161:116–144 | registered report; main 100 young/100 old; validation = **LEMON** (153/74) | EC parieto-occipital total alpha lower in old: d = 0.53 (main), 0.63 (LEMON); aperiodic-adjusted 0.41/0.39; aperiodic intercept/exponent also fall | **Baseline** (LEMON alpha-check effect size) | VERIFIED (abstract + Table 4 extraction) | [10.1016/j.cortex.2023.02.002](https://doi.org/10.1016/j.cortex.2023.02.002) |
| Park, Y.-J., Lee, H.-J., Kwon, B.-J., Jeong, J.-H. 2026. Normative age-related changes in resting-state EEG alpha power and theta/alpha ratio across eyes-open and eyes-closed conditions. Front Aging Neurosci | **Dortmund**, 608, 3229 recordings; 2-s epochs, 150 µV rejection | Occipital relative alpha β = −0.0537 per SD of age (≈ 3.7 percentage points per decade); EO lower than EC by −0.2197; no sex effect on occipital relative alpha; θ/α higher in men | **Baseline** (Dortmund alpha check); **caution** (EO effect ≈ 4× one SD of age) | VERIFIED (full text) | [10.3389/fnagi.2026.1869339](https://doi.org/10.3389/fnagi.2026.1869339) |
| Yang, X. et al. 2025. Brain Sci 15(6):546 | Dortmund, 198 younger / 227 older | Aperiodic-corrected high alpha still falls with age; fatigue (post-task) affects low alpha in the young | Use EC **pre** for the check | VERIFIED (abstract) | [10.3390/brainsci15060546](https://doi.org/10.3390/brainsci15060546) |
| Merkin, A. et al. 2023. Neurobiol Aging 121:78–87 | 85 young, 92 old | Older adults have flatter, lower spectra; after 1/f correction peak alpha power no longer differs, peak frequency still slower | **Caution** (part of "alpha loss" is 1/f) | VERIFIED (abstract) | [10.1016/j.neurobiolaging.2022.09.003](https://doi.org/10.1016/j.neurobiolaging.2022.09.003) |
| Cesnaite, E. et al. 2023. NeuroImage 268:119810 | **LIFE-Adult, not LEMON**, 1703, 60–80 y | Within a narrow old range, alpha–age weak and gone after 1/f control; IAF falls (r ≈ −0.22) | **Caution** (narrow ranges); corrects a LEMON misattribution | VERIFIED (abstract + extraction) | [10.1016/j.neuroimage.2022.119810](https://doi.org/10.1016/j.neuroimage.2022.119810) |
| Donoghue, T. et al. 2020. Parameterizing neural power spectra into periodic and aperiodic components. Nat Neurosci 23(12):1655–1665 | method | Fixed bands conflate peaks with the aperiodic background | Method (specparam option) | VERIFIED (abstract) | [10.1038/s41593-020-00744-x](https://doi.org/10.1038/s41593-020-00744-x) |
| Scally, B. et al. 2018. Neurobiol Aging 71:149–155 | 37 young, 32 old | Older adults' upper-alpha deficit disappears at the individual peak | **Caution** (fixed bands vs IAF) | VERIFIED (abstract) | [10.1016/j.neurobiolaging.2018.07.004](https://doi.org/10.1016/j.neurobiolaging.2018.07.004) |
| Barry, R. J., De Blasio, F. M. 2017. Biol Psychol 129:293–304 | 20 vs 20, 3 min EC then EO | Older: less δ/θ, somewhat less α, more β; EC→EO reactivity preserved | **Caution** (relative power; condition mixing) | VERIFIED (abstract) | [10.1016/j.biopsycho.2017.09.010](https://doi.org/10.1016/j.biopsycho.2017.09.010) |
| Leroy, S. et al. 2025. Front Aging Neurosci 17:1540040 | 532 clinical EEGs, 8–92 y | Alpha peak frequency falls ≈ 0.015 Hz/year | Expected IAPF slope (≈ 0.75 Hz over 20→70 y) | VERIFIED (abstract) | [10.3389/fnagi.2025.1540040](https://doi.org/10.3389/fnagi.2025.1540040) |
| Montemurro, S. et al. 2024. Sci Rep 14 | **LEMON**, 179 | Older adults: lower aperiodic exponent, offset and IAPF | Confirms LEMON direction | VERIFIED (abstract) | [10.1038/s41598-024-66049-2](https://doi.org/10.1038/s41598-024-66049-2) |
| Klimesch, W. 1999. Brain Res Rev 29(2–3):169–195 | review | Links alpha/theta to cognition; proposes IAF-anchored bands | Seminal background | VERIFIED (abstract) | [10.1016/s0165-0173(98)00056-3](https://doi.org/10.1016/s0165-0173(98)00056-3) |
| Smith, A. E. et al. 2023. Neurobiol Aging | 86, 50–80 y | Peak frequency falls with age; aperiodic slope not age-related within 50–80 | **Caution** (narrow ranges) | VERIFIED (abstract of preprint version) | [10.1016/j.neurobiolaging.2023.06.004](https://doi.org/10.1016/j.neurobiolaging.2023.06.004) |
| Yao 2005; Hagemann 2001; Lei 2017 (reference choice) | N = 11 and others | Reference changes total alpha and its topography; posterior alpha agrees best across references | **Caution** (fix one reference) | VERIFIED (abstracts); no DOIs | [Yao](https://consensus.app/papers/details/w:33a50d64-9d78-4874-83f4-ed7a4e38f5d1/?utm_source=claude_desktop); [Hagemann](https://consensus.app/papers/details/w:bc666d28-9efe-4ac1-b75e-19e66dbc30c3/?utm_source=claude_desktop); [Lei](https://consensus.app/papers/details/w:5ba5fa47-ab40-4bbc-95d3-da82e9897e79/?utm_source=claude_desktop) |
| Metzen, D. et al. 2022. Brain Struct Funct; Xu, C. et al. 2025. GeroScience; Politanskaia, P. et al. 2026. Cereb Cortex | Dortmund-related (370; 539 of 608); 5-y follow-up | Alpha asymmetry reliability on two systems; age effects on small-world networks; IAPF falls, parameterised alpha stable over 5 y (Dortmund use of the last UNVERIFIED) | Context for L3 stability | VERIFIED (abstracts) / dataset UNVERIFIED (Politanskaia) | [10.1007/s00429-021-02399-1](https://doi.org/10.1007/s00429-021-02399-1); [10.1007/s11357-025-02042-5](https://doi.org/10.1007/s11357-025-02042-5); [10.1093/cercor/bhag113](https://doi.org/10.1093/cercor/bhag113) |

**Conflict: does an aperiodic-adjusted alpha decline remain?** Merkin 2023 and Cesnaite 2023 say no; Tröndle 2023 (N > 500, three datasets, registered) and Yang 2025 (Dortmund) say yes. For the alpha check this does not matter, because all studies agree that **total** EC alpha falls with age and IAF slows; for any interpretive claim, trust Tröndle (largest, pre-registered, includes LEMON) and note that Cesnaite's null is expected in a 60–80 range. Tröndle's own sample counts differ internally (533 vs 514 vs 545), unresolved.

**Expected alpha-check results.** LEMON (EC, log total alpha at Pz/O1/O2): old < young with d ≈ 0.5–0.7; at n = 153 vs 74, t ≈ 4.4, p ≈ 10⁻⁵. Dortmund (continuous age, N ≈ 600): Spearman r ≈ −0.2 to −0.4, so p ≈ 10⁻⁶ even at r = −0.2 but only 4–16% explained variance, a cloud with a gentle slope. d = 0.5–0.65 means 75–80% distribution overlap (sex_age_alpha note, arithmetic on [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002) and [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)). If d ≈ 0 or reversed, debug in this order: condition selection, channel mapping, units/EDF scaling, PSD resolution, reference, outliers. If r < −0.6, suspect EO/EC imbalance, device differences or aperiodic offset dominating absolute power.

| Typical bug | What it does | Code-level check | Label | Source |
|---|---|---|---|---|
| Units | MNE stores volts; a missed µV factor shifts log power by a constant a classifier will exploit | Median raw channel SD ≈ 5–20 µV (5e-6–2e-5 V) after high-pass; LEMON raw SD ≈ 9.1 µV in Engemann | VERIFIED (docs) / design | [MNE implementation](https://mne.tools/stable/documentation/implementation.html); [Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521) |
| Welch defaults | `Epochs.compute_psd` defaults to multitaper; `psd_array_welch` defaults to `n_fft=256` (3.9 Hz bins at 1000 Hz); `compute_psd` Welch default `n_fft` = min(2048, samples) | Always pass `method="welch", n_fft=n_times, n_per_seg=n_times` | VERIFIED | [psd_array_welch](https://mne.tools/stable/generated/mne.time_frequency.psd_array_welch.html); [mne.Epochs](https://mne.tools/stable/generated/mne.Epochs.html) |
| Log epsilon | Adding e.g. 1e-6 before log of V²/Hz values ≈ 1e-12 erases the signal | Assert no epsilon larger than 1e-30 | design (PLAUSIBLE) | sex_age_alpha note |
| Channel mapping | Silent drops or index picks put the wrong channel in a feature slot | Assert Pz, O1, O2 present; pick by name; reorder explicitly before stacking | VERIFIED practice in Bomatter | [Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259) |
| EC/EO mix-up | EO lowers occipital alpha ≈ 4× one SD of age | Select by BIDS `task-EyesClosed`, `acq-pre`; LEMON by S210 markers | VERIFIED | [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339) |
| Filtering/resampling | Low-pass < 30 Hz removes γ; sub-100 Hz rates alias | Band-limit 1–45 Hz; resample to 250 Hz with anti-aliasing | VERIFIED (docs) | [MNE filtering tutorial](https://mne.tools/stable/auto_tutorials/preprocessing/30_filtering_resampling.html) |
| Reference | FCz vs average change absolute posterior alpha | Add FCz back with `add_reference_channels`, then one fixed reference for both datasets | VERIFIED | [MNE re-referencing](https://mne.tools/stable/auto_tutorials/preprocessing/55_setting_eeg_reference.html) |
| Absolute vs relative | Aperiodic offset falls and β rises with age, changing relative-alpha trends | Report both; pre-register which is primary | VERIFIED (findings) | [Merkin 2023](https://doi.org/10.1016/j.neurobiolaging.2022.09.003); [Barry 2017](https://doi.org/10.1016/j.biopsycho.2017.09.010) |
| Fixed bands | Upper alpha 10–12 Hz exaggerates the old-age drop | Primary 8–13 Hz plus IAF-anchored check | VERIFIED | [Scally 2018](https://doi.org/10.1016/j.neurobiolaging.2018.07.004) |
| Outliers/artefacts | One outlier fold gave R² = −15 in CHBP | 150 µV p-p rejection, min clean epochs, median across epochs, winsorise | VERIFIED | [Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521); [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339) |
| Epoch-level CV | Identity leakage inflates attribute accuracy | Subject-level folds only | VERIFIED | [Brookshire 2024](https://doi.org/10.3389/fnins.2024.1373515) |

### (g) Evaluation pitfalls

| Citation | Data size | Finding (paraphrased) | Use | Label | DOI / link |
|---|---|---|---|---|---|
| Brookshire, G. et al. 2024. Data leakage in deep learning studies of translational EEG. Front Neurosci 18:1373515 | Alzheimer's and seizure data; 63-paper survey | Segment-based holdout ≈ 99.8% vs subject-based ≈ 53% (chance 50%); 73% of surveyed papers leaked or were unclear | **Caution** (subject-disjoint splits) | VERIFIED (freeform extraction) | [10.3389/fnins.2024.1373515](https://doi.org/10.3389/fnins.2024.1373515) |
| Saeb, S. et al. 2017. The need to approximate the use-case in clinical machine learning. GigaScience 6(5):1–9 | activity data + simulation; 62-paper review | Record-wise CV greatly overstates accuracy; 45% of papers used it | **Caution** | VERIFIED (full text, extraction) | [10.1093/gigascience/gix019](https://doi.org/10.1093/gigascience/gix019) |
| Kapoor, S., Narayanan, A. 2023. Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4(9):100804 | 17 fields, 329 papers | Eight leakage types; model info sheets as remedy | Method (reporting checklist) | VERIFIED (abstract) | [10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804) |
| Roy, Y. et al. 2019. Deep learning-based electroencephalography analysis: a systematic review. J Neural Eng 16(5):051001 | 156 papers | Most DL-EEG studies hard to reproduce | Related work | VERIFIED (abstract) | [10.1088/1741-2552/ab260c](https://doi.org/10.1088/1741-2552/ab260c) |
| Aggul 2026; Del Pup 2025; Ugail 2026; Geethapriya & Pattabiraman 2026 | clinical EEG; > 100k models | Window leakage 95.6% → 61.0% (participant-disjoint); nested subject-based CV more reliable; identity dominates band-power variance; PSD-SVM 90.0% → 65.6% | **Caution** | VERIFIED (abstracts); no DOIs | [Aggul](https://consensus.app/papers/details/w:defd873f-7d2c-41c6-ba8a-f157055dcdb6/?utm_source=claude_desktop); [Del Pup](https://consensus.app/papers/details/w:bf6a1a0f-ce45-4e28-b865-e46e179b067e/?utm_source=claude_desktop); [Ugail](https://consensus.app/papers/details/w:8470d2bf-9d02-48d6-ac76-032132ecf973/?utm_source=claude_desktop); [Geethapriya](https://consensus.app/papers/details/w:34d87cee-b1b5-4ebc-a7dc-0441dffb7369/?utm_source=claude_desktop) |
| Varoquaux, G. 2018. Cross-validation failure: small sample sizes lead to large error bars. NeuroImage 180:68–77 | simulations | ≈ ±10% CV error bars at n = 100; fold SE underestimates | Method (CIs) | VERIFIED (abstract) | [10.1016/j.neuroimage.2017.06.061](https://doi.org/10.1016/j.neuroimage.2017.06.061) |
| Bolle, R. M., Ratha, N. K., Pankanti, S. 2004. Error analysis of pattern recognition systems—the subsets bootstrap. CVIU 93(1):1–33 | biometric scores | Resample subject-wise subsets of scores for error-rate CIs | **Method** (EER CI) | VERIFIED (abstract) | [10.1016/j.cviu.2003.08.002](https://doi.org/10.1016/j.cviu.2003.08.002) |
| Poh et al. 2007 (TPAMI); Li et al. 2009 (LNCS); Fallahi et al. 2025 BioQuake (arXiv) | biometric datasets (62 in BioQuake) | Two-level bootstrap; subset-bootstrap FAR CIs undercover; reported SOTA error rates often deviate because uncertainty is unreported | **Caution** (treat EER CI as approximate) | VERIFIED (abstracts); no DOIs | [Poh](https://consensus.app/papers/details/w:b2456865-2598-494a-af37-0d0318573a46/?utm_source=claude_desktop); [Li](https://consensus.app/papers/details/w:a7d8010c-9f54-4817-99c4-fbd65f2577ea/?utm_source=claude_desktop); [BioQuake](https://consensus.app/papers/details/w:da013353-8952-44bb-82e2-6f48b87a4ba2/?utm_source=claude_desktop) |
| Combrisson, E., Jerbi, K. 2015. Exceeding chance level by chance. J Neurosci Methods 250:126–136 | simulations | Small samples can reach ≥ 70% on noise; use binomial or permutation thresholds | Method (chance level) | VERIFIED (abstract) | [10.1016/j.jneumeth.2015.01.010](https://doi.org/10.1016/j.jneumeth.2015.01.010) |
| Ojala, M., Garriga, G. C. 2010. JMLR 11(62):1833–1863 | method | Label-permutation (Test 1) and within-class feature permutation (Test 2) | Method (permutation) | VERIFIED (JMLR page); title not captured in notes | [JMLR ojala10a](https://www.jmlr.org/papers/v11/ojala10a.html) |
| Benjamini, Y., Hochberg, Y. 1995. Controlling the false discovery rate. JRSS-B 57(1):289–300 | method | FDR step-up procedure | Exploratory family | VERIFIED (audit) | [10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x) |
| Martin, A. et al. 1997. The DET curve in assessment of detection task performance. Eurospeech 1997, pp. 1895–1898 | method | DET curves for two-error trade-offs | Method (DET/EER figure) | VERIFIED (abstract page) | [10.21437/Eurospeech.1997-504](https://doi.org/10.21437/Eurospeech.1997-504) |
| Varma & Simon 2006 (BMC Bioinformatics 7:91); Poldrack, Huckins & Varoquaux 2020 (JAMA Psychiatry 77(5):534–540) | method | Non-nested tuning biases CV; report out-of-sample R² as 1 − SS_res/SS_tot | Method | Identity VERIFIED (audit); content PLAUSIBLE | [10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91); [10.1001/jamapsychiatry.2019.3671](https://doi.org/10.1001/jamapsychiatry.2019.3671) |
| Jas, M. et al. 2017. Autoreject: automated artifact rejection for MEG and EEG data. NeuroImage 159:417–429 | method | CV-learned peak-to-peak rejection/repair thresholds | Optional preprocessing | VERIFIED (audit + PubMed description) | [10.1016/j.neuroimage.2017.06.030](https://doi.org/10.1016/j.neuroimage.2017.06.030) |
| Shackman et al. 2010 (NeuroImage); Kane et al. 2017 (Clin Neurophysiol Pract 2:170–185, has a corrigendum); Groppe 2013; Babiloni 2021; Newson & Thiagarajan 2019 | various | Residual ocular/muscle activity dominates resting δ and γ; band definitions vary across 184 studies; IFCN glossary δ 0.1–< 4 Hz, γ > 30–80 Hz | Method (bands); **caution** (δ/γ artefacts) | VERIFIED (abstracts; Kane δ/γ direct quote); θ/α/β glossary edges PLAUSIBLE | [Shackman](https://consensus.app/papers/details/w:0d56b360-9561-412c-bdf5-3e5e43905365/?utm_source=claude_desktop); [Kane 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123891/) |
| scikit-learn 1.9.1 docs: `StratifiedGroupKFold`, nested CV, common pitfalls, `permutation_test_score` | docs | Groups never overlap folds; preprocessing inside `Pipeline`; `permutation_test_score(groups=…)` permutes only within groups | **Method** (and a degeneracy trap, Workstream 3) | VERIFIED | [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html); [permutation_test_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html) |
| statsmodels 0.15.0 `multipletests` | docs | Default method is Holm–Šidák (`'hs'`), not Holm | **Caution** (pass `method="holm"` explicitly) | VERIFIED | [multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html) |

## Workstream 3 — Protocol sharpening: the key situation, not the transform, sets the outcome

### The 4×3 matrix has only six cells that can differ

A structural point the supervisor's description does not make: **P0 and P2 use no key**, so their KK, PU and SS columns are identical by construction and serve as controls. And because impostor comparisons use the same key whether the attacker knows it or not, **KK and SS give identical EER** for P1 and P3 (template_protection note, ANALYSIS; [Teoh, Kuan & Lee 2008](https://doi.org/10.1016/j.patcog.2007.12.002), VERIFIED abstract). Only P1 and P3 under PU behave differently for EER, and only through an evaluation choice: whether an impostor's probe is transformed with the impostor's own key (the "normal" two-factor case, which drives EER toward zero for reasons unrelated to EEG) or with the claimed user's key (stolen token). Kong and colleagues showed that BioHashing's famous zero EERs rested on exactly this hidden assumption ([Kong et al. 2006](https://doi.org/10.1016/j.patcog.2005.10.025), VERIFIED abstract). Finally, ISO/IEC 24745 frames protection around renewability and revocability ([iso.org 24745](https://www.iso.org/standard/75302.html), VERIFIED), and P2 has neither: the same person yields the same bits in every system, so P2 is a lossy encoding, not a template-protection scheme (template_protection note, ANALYSIS). The paper should say this rather than present twelve independent results.

### Threat model: what the attacker trains on in each situation

Notation (template_protection note): z = x − μ is a subject's z-scored log band-power vector (n = 300 with 60 channels × 5 bands), μ and σ fitted on training subjects only and treated as public (Kerckhoffs); Q is a key-seeded orthonormal matrix; P1: t = Qz; P2: bᵢ = 1[xᵢ > median of training population]; P3: b = 1[Qz > 0].

| Situation | Attacker holds | Attacker trains on (P1) | Attacker trains on (P3) | Natural attacks | What the key protects | Label / source |
|---|---|---|---|---|---|---|
| P0 (no key) | Victim template; labelled raw templates of other people from the same pipeline | Raw templates of training-fold subjects | — | LR, linear SVM, kNN, XGBoost | Nothing | ANALYSIS; precedent [Höller & Uhl 2018](https://doi.org/10.1145/3206004.3206006) |
| P2 (no key) | Victim bits; labelled bits of others | Bits of training-fold subjects | — | Bit selection + SVM, LR, trees | Nothing (no key; not renewable) | ANALYSIS; [Tapia et al. 2016](https://doi.org/10.1109/TIFS.2016.2550418) VERIFIED |
| **KK** | Victim template **and** victim key (or the known global key); labelled raw data | (a) Invert: x̂ = μ + Qᵀt, apply the P0 model; (b) push labelled raw training templates through the victim's key and train there | (a) Pre-image ẑ ∝ Qᵀ(2b − 1), apply P0 model, optionally refine (genetic algorithm); (b) train through the key; similarity voting | Inversion + P0 model; train-through-key; similarity voting | **Nothing for attributes** | ANALYSIS; [Lacharme 2013](https://doi.org/10.5220/0004524103630370) VERIFIED full text |
| **SS** | Victim template; labelled templates of others **under the same unknown key** (e.g. a leaked database with partial labels) | Protected templates directly; key never needed | Protected bits directly | LR, linear SVM, kNN-cosine/Hamming, trees, similarity voting | Only against attackers without labelled protected data | ANALYSIS; [Osorio-Roig 2022](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop) VERIFIED abstract |
| **PU** | Victim template under unknown k_victim; labelled templates of others, **each under its own unknown key** | Heterogeneous-key templates; dedicated ‖t‖-only attacker | Heterogeneous-key bits; Hamming-weight-only attacker | Generic classifiers (expected to fail); invariant-statistic attackers; norm-based cross-key linking | Everything except key-invariant statistics | ANALYSIS; [Melzi 2025](https://doi.org/10.1109/ACCESS.2025.3590989) VERIFIED |

**Ambiguities to resolve and pre-register** (template_protection note unless stated; all design):

| # | Ambiguity | Recommended resolution | Basis / label |
|---|---|---|---|
| 1 | PU: what does the attacker train on? (i) others under their own keys, (ii) auxiliary data under the victim's key, (iii) one attacker-chosen key | (i) is PU; (ii) needs the key, so it is KK; (iii) is useless against the victim | ANALYSIS; Melzi does not state its "normal" training data clearly (gap) |
| 2 | "Attacker knows the key": one known global key, or known per-user keys? | Both give the same predictions; state which; default = the victim's key is known | ANALYSIS |
| 3 | KK: invert or train through the key? | Report both; for orthonormal m = n they must agree (sanity check) | ANALYSIS |
| 4 | PU EER: impostor's own key or claimed user's key? | Report both; stolen-token is the headline biometric result | [Kong 2006](https://doi.org/10.1016/j.patcog.2005.10.025); [Otroshi Shahreza 2023](https://arxiv.org/abs/2302.13286) VERIFIED |
| 5 | Key consistency and secrecy | Same key at enrollment and probe (otherwise genuine scores collapse); never derive keys from subject IDs (that is KK in disguise) | ANALYSIS |
| 6 | Where population statistics come from | μ, σ and P2 medians fitted on training subjects only, frozen, treated as public | [sklearn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) VERIFIED |
| 7 | Unit of the victim template | One template per subject from ses-1 EC pre (median over epochs); epochs never enter attacker training as independent samples | [Brookshire 2024](https://doi.org/10.3389/fnins.2024.1373515) VERIFIED |
| 8 | Age target | Regression on baseline age (MAE, R²) for Dortmund; LEMON young/old classification only (bins) | Engemann 2022 VERIFIED; LEMON bins VERIFIED |
| 9 | Attacker strength | Report the strongest of several families per cell, incl. one rotation-invariant model, one tree ensemble and the invariant-statistic attackers | [TEMPER](https://arxiv.org/abs/2604.11250) VERIFIED abstract (preprint) |
| 10 | Absolute vs relative band power | Pre-register absolute log power as primary; it decides how much norm leakage PU-P1 can show | ANALYSIS |
| 11 | Age label for ses-2 templates | If ses-2 templates are ever attacked, label = baseline age + year gap (±1 y) | dortmund_dataset (computed) |
| 12 | Key renewal | Out of scope; note that several leaked templates plus keys allow linear-system recovery | [Yang et al. 2021](https://consensus.app/papers/details/w:9e964cb5-7b64-4d7d-be55-93c605b07777/?utm_source=claude_desktop) VERIFIED abstract |

### Theory-based predictions per protection and key situation

A0 = P0 attacker performance; E0 = P0 EER (cosine). The arguments (template_protection note, ANALYSIS): an orthonormal Q preserves all distances, so any rotation-invariant learner trained in the same key space matches P0, while axis-aligned trees may lose some accuracy; sign projections preserve angles ([Charikar 2002](https://doi.org/10.1145/509907.509965), VERIFIED abstract), with 1-bit correlation shrinkage of about √(2/π) ≈ 0.80, and they discard the norm; under PU, a single Gaussian-projected template depends on z only through ‖z‖ (relative SD of ‖t‖² ≈ √(2/m) ≈ 0.08 at m = 300), and a single P3 template with centred data and threshold 0 is exactly uniform on {0,1}ᵐ, independent of z. Empirically, face BioHashing kept 88% sex accuracy with a stolen shared key (92% unprotected) and fell to 50% with secret user keys ([Melzi 2025](https://doi.org/10.1109/ACCESS.2025.3590989), VERIFIED).

| Protection | KK (attacker knows key) | PU (per-user secret key) | SS (one shared secret key) |
|---|---|---|---|
| **P0** none | Attacker A0; EER E0 | A0; E0 | A0; E0 |
| **P1** QR-orthonormal, m = n | Attacker ≈ A0 (exact inversion or train-through-key); EER = E0 | Attacker ≈ chance for generic learners; dedicated ‖t‖ attacker is the upper bound (non-zero if absolute power level carries sex/age); EER ≈ 0 normal (**token artefact**), = E0 stolen-token | Attacker ≈ A0 for LR/kNN/RBF (identical for orthonormal Q), slightly below A0 for trees; EER = E0 |
| **P2** median threshold, no key | A2 with chance < A2 ≤ A0 (data-processing inequality); EER E2 > E0 | same as KK | same as KK |
| **P3** QR + sign at 0, m = n | A3 ≈ A2, below A0 (norm lost); EER E3 ≳ E0, near E2 | Attacker **exactly chance** for a single template; Hamming-weight attacker at chance; EER ≈ 0 normal, E3 stolen-token | A3 ≈ A2 (face analogue 88% vs 92%); EER E3 |
| P1 Gaussian (secondary) | ≈ A0; ≈ E0 (small JL distortion) | ≈ chance + norm; ≈ 0 / ≈ E0 | ≈ A0; ≈ E0 |

Label for every cell: ANALYSIS (template_protection note), anchored by [Melzi 2025](https://doi.org/10.1109/ACCESS.2025.3590989) VERIFIED and [Charikar 2002](https://doi.org/10.1145/509907.509965) VERIFIED.

**Quantitative anchors** (inference). A0 for sex: balanced accuracy ≈ 0.65–0.80, AUC ≈ 0.70–0.85; A0 for age: MAE ≈ 8–10 y (R² ≈ 0.3–0.5) against a 12.7-y dummy (sex_age_alpha note, from [van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7), [Khayretdinova 2024](https://doi.org/10.1016/j.neuroimage.2023.120495), [Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). E0 depends on the login protocol: L0 should land near the single-session literature (≲ 2%), while L3 over 4–8 years is likely above the 14.3% that Fallahi's deep model reached at one year ([Fallahi 2026](https://arxiv.org/html/2501.17866v3), VERIFIED) and near Höller's 22% cross-session ([Höller 2019](https://doi.org/10.1109/TIFS.2018.2854728), VERIFIED abstract); the EER cost of binarisation is a few points, as Wang et al. lost 4–6 points per protocol ([Wang 2022](https://arxiv.org/pdf/2203.16730), VERIFIED extraction). P3 vs P2 ordering is uncertain: expect A3 ≤ A2 for tree attackers and A3 ≈ A2 for linear/kNN, and E3 falling as m grows ([Krivokuća 2019](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop), VERIFIED abstract). The face ratio 88/92 may not transfer, because EEG attribute signal is weaker.

### Parameters to freeze in one committed config

| Parameter | Value to fix | Justification | Label / source |
|---|---|---|---|
| Dataset version | ds005385 **1.0.3** (DOI 10.18112/openneuro.ds005385.v1.0.3); LEMON raw from S3 INDI IDs with download date and ETags | EEG files identical since 1.0.0; LEMON repository "under review" | VERIFIED ([DataCite](https://api.datacite.org/dois/10.18112/openneuro.ds005385.v1.0.3); [NITRC project](https://www.nitrc.org/projects/mpilmbb)) |
| Attacker input | One template per subject from **ses-1 EC pre**; EO pre as sensitivity | EC is most stable and avoids fatigue; age label is baseline age | VERIFIED ([Yang 2025](https://doi.org/10.3390/brainsci15060546); dortmund_dataset) |
| Crop | First **170 s** of every Dortmund file | Durations 60–294 s could leak; only sub-230 ses-1 EC pre is shorter | VERIFIED sizes; design |
| Channels | **60 shared channels** (drop Dortmund TP9/TP10/FT9/FT10, LEMON AFz/VEOG) → n = 300 | Makes Dortmund→LEMON a no-feature-change transfer; matches the n ≈ 300 used in the theory | VERIFIED channel lists ([lemon_dataset](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr)) |
| Reference | Add FCz back as flat channel, then average reference over the 61 channels in both datasets | FCz is the unstored online reference in both | VERIFIED ([MNE re-referencing](https://mne.tools/stable/auto_tutorials/preprocessing/55_setting_eeg_reference.html)) |
| Filters | 1 Hz FIR high-pass; notch 50 and 100 Hz; resample to **250 Hz** polyphase (×4 Dortmund, ×10 LEMON 2500 Hz, ×4/×2 for its 1000/500 Hz files) | DC-coupled amplifier; integer ratios; Nyquist 125 Hz above 45 Hz | VERIFIED ([MNE filtering](https://mne.tools/stable/auto_tutorials/preprocessing/30_filtering_resampling.html)) |
| Epochs | **2.0 s**, no overlap; reject 150 µV peak-to-peak, flat 1 µV; ≥ 30 clean epochs per recording | Matches Park 2026 on the same data; 0.5-Hz resolution | VERIFIED ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339); [MNE rejection](https://mne.tools/stable/auto_tutorials/preprocessing/20_rejecting_bad_data.html)) |
| PSD | `method="welch"`, `n_fft=500`, `n_per_seg=500`, `n_overlap=0`, Hamming, 1–45 Hz | Overrides the multitaper default | VERIFIED ([mne.Epochs](https://mne.tools/stable/generated/mne.Epochs.html)) |
| Bands | δ [1,4), θ [4,8), α [8,13), β [13,30), γ [30,45) Hz | Common definitions; γ capped by notch and EMG | VERIFIED/PLAUSIBLE ([Kane 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123891/); [Shackman 2010](https://consensus.app/papers/details/w:0d56b360-9561-412c-bdf5-3e5e43905365/?utm_source=claude_desktop)) |
| Features | log10 **absolute** band power, median over epochs (primary); relative power (secondary) | Robust aggregation; absolute power exposes norm leakage | design (PLAUSIBLE log practice) |
| Normalisation | z-score with training-subject μ, σ; frozen | Avoids test-set normalisation leak | VERIFIED ([sklearn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)) |
| P1 | Q from QR of a 300×300 N(0,1) matrix seeded by the key, columns sign-corrected by diag(R) (Haar); t = Qz | Classic BioHashing projection (Gram–Schmidt, m = n) | VERIFIED ([Lacharme 2013](https://doi.org/10.5220/0004524103630370)) |
| P2 | θⱼ = training-population **median** of feature j; never 0 on raw positive powers; no per-user thresholds | Maximum-entropy bits; per-user thresholds would store the mean template | ANALYSIS |
| P3 | b = 1[Qz > 0], threshold 0 on centred data; sweep m ∈ {75, 150, 300} plus m = 600 Gaussian rows | Classic BioHash; longer codes help stolen-token EER | VERIFIED ([Lacharme 2013](https://doi.org/10.5220/0004524103630370); [Krivokuća 2019](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop)) |
| Keys | 128-bit seeds; PU one per subject, identical at enrollment and probe; SS one global; KK hands the seed(s) to the attacker. Generate reproducibly from the master `SeedSequence` stream reserved for keys, never from subject IDs, and never pass PU/SS seeds into attacker code | Secrecy against the attacker, reproducibility for the experimenter | ANALYSIS; SeedSequence API PLAUSIBLE |
| Matching | Cosine for P0/P1; similarity 1 − d_H/m for P2/P3 | Hamming estimates angle | VERIFIED ([Charikar 2002](https://doi.org/10.1145/509907.509965)) |
| Enrollment / probe | Enrollment template = median over enrollment epochs; one probe per recording (primary); 1-min sub-probes as sensitivity | Probe length changes EER (10.28% vs 6.22% with 4 probes) | VERIFIED ([Fallahi 2026](https://arxiv.org/html/2501.17866v3)) |
| EER | From `det_curve`, linear interpolation at FPR = FNR; also FNMR at FMR = 1%; PU normal and PU stolen-token both reported | Fixed definition before running | VERIFIED ([det_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.det_curve.html)) |
| Attacker suite | L2 logistic regression, linear SVM, kNN (cosine/Hamming voting), XGBoost, ‖t‖-only, Hamming-weight-only, KK inversion + P0 model; strongest per cell | Strongest-attacker reporting; XGBoost matches the group's existing toolchain | VERIFIED ([TEMPER](https://arxiv.org/abs/2604.11250), preprint) |
| Seeds | `SeedSequence(MASTER).generate_state(8)`: [0] outer CV (shared by all 12 conditions), [1] inner CV, [2] bootstrap, [3] permutations, [4] keys; integers to sklearn; no global `np.random.seed` | Paired comparisons across conditions | VERIFIED ([sklearn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)); SeedSequence PLAUSIBLE |
| Statistics | B = 2000 subject bootstrap; ≥ 1000 subject-level permutations; Holm (confirmatory) / BH (exploratory); equivalence margins AUC 0.5 ± 0.05 and ΔEER ≤ 1 point | Error bars at this N are several points | VERIFIED ([Varoquaux 2018](https://doi.org/10.1016/j.neuroimage.2017.06.061)); margins design (no TOST source opened) |

### Splits and metrics: subjects are the unit everywhere

**Roles.** For login, use the **400 one-session people as the development pool** (fit μ, σ, P2 medians) and the **208 two-session people as the evaluation pool** for L0–L3, so L1 and L3 are compared on the same people (dortmund_dataset and evaluation_pipeline notes, design). For attackers, use all 608 subjects in `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seeds[0])` with `groups = participant_id`, stratified on a sex × age-decade label, refitting μ, σ and medians inside each training fold ([StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html), VERIFIED). Write the nested loop by hand so groups reach the inner splitter (`GridSearchCV(...).fit(X[tr], y[tr], groups=g[tr])`), because `cross_val_score(GridSearchCV(...), groups=g)` routes groups only to the outer splitter (evaluation_pipeline, PLAUSIBLE signature detail). As a pre-registered secondary, repeat the attacker on the 400 → 208 split that mirrors the login pools.

**Metrics.** Sex: balanced accuracy and ROC AUC against `DummyClassifier` "most_frequent" (accuracy 0.618, balanced 0.5) and "stratified". Age: MAE and R² computed as 1 − SS_res/SS_tot against `DummyRegressor` mean and median fitted on the training fold (MAE ≈ 12.7 y; out-of-fold R² of the mean baseline is slightly negative, and an attacker with R² < 0 extracted nothing). Define **attacker advantage** as balanced accuracy − 0.5 for sex and MAE_dummy − MAE_attacker for age. Login: EER, FNMR at FMR = 1%, DET curves. LEMON: young/old balanced accuracy and AUC, and sex on age-group-stratified folds (evaluation_pipeline and sex_age_alpha notes; [Poldrack 2020](https://doi.org/10.1001/jamapsychiatry.2019.3671), identity VERIFIED).

**Uncertainty.** Use a **subject-level cluster bootstrap** (B ≥ 2000) on pooled out-of-fold predictions: resample subject IDs with replacement and carry every row of a drawn subject; draw one bootstrap sample and evaluate all 12 conditions on it so differences are paired. For EER use Bolle's **subsets bootstrap**: resample subjects, keep all their genuine scores and the impostor scores among drawn subjects, and exclude pairs of two copies of the same subject; treat the interval as approximate because impostor scores sharing a person are dependent ([Bolle 2004](https://doi.org/10.1016/j.cviu.2003.08.002); [Li et al. 2009](https://consensus.app/papers/details/w:a7d8010c-9f54-4817-99c4-fbd65f2577ea/?utm_source=claude_desktop), VERIFIED abstracts), and report the numbers of subjects, genuine and impostor comparisons as ISO/IEC 19795-1 asks for test-data reporting ([iso.org 19795-1](https://www.iso.org/standard/73515.html), scope VERIFIED).

**Permutation tests must permute subjects.** Sex and age are constant within a subject, so `permutation_test_score(..., groups=subject)` shuffles labels only among identical values and never changes anything ([permutation_test_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html), VERIFIED semantics; degeneracy is the note's inference). Use one row per subject with `groups=None` and a group-aware `cv`, or permute the subject→label map in a custom loop. With 24 tests (12 conditions × 2 attributes) under Holm, the smallest p must reach ≈ 0.0021, which needs ≥ 479 permutations; use ≥ 1000 and pass `method="holm"` explicitly because statsmodels defaults to Holm–Šidák ([multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html), VERIFIED).

**Sample-size reality.** A binomial 95% CI for an accuracy near 0.70 is ±3.7 points at n = 600, ±6.2 at n = 208 and ±9.0 at n = 100; a one-sided p < .05 chance threshold for a balanced problem at n = 600 is about 53.4% (evaluation_pipeline arithmetic; the n = 208 figure applies the same formula). "Protection removes the attack" and "protection keeps login" are claims of no difference, so they need equivalence margins checked against the bootstrap CI, not a non-significant p-value.

### Pipeline in MNE-Python: Dortmund and LEMON through one loader layer

Versions: mne 1.13.2, mne-bids 0.20.0, scikit-learn 1.9.1, autoreject 0.5.2, all Python ≥ 3.11 ([PyPI mne](https://pypi.org/project/mne/); [PyPI mne-bids](https://pypi.org/project/mne-bids/); [PyPI scikit-learn](https://pypi.org/project/scikit-learn/); [PyPI autoreject](https://pypi.org/project/autoreject/), VERIFIED).

| Step | Dortmund (EDF, BIDS) | LEMON raw (BrainVision) | MNE specifics and checks | Label / source |
|---|---|---|---|---|
| Load | `mne_bids.read_raw_bids(bids_path, on_ch_mismatch="raise")`, then `load_data()` | `mne.io.read_raw_brainvision(vhdr, overrides={"data_fname": "<sub>.eeg"})` (MNE ≥ 1.13) or patch `DataFile=`/`MarkerFile=` | `read_raw_bids` brings `events.tsv` annotations and `channels.tsv` bads; `extra_params` cannot take `exclude`; avoid `preload="auto"` (cache never expires) | VERIFIED ([read_raw_bids](https://mne.tools/mne-bids/stable/generated/mne_bids.read_raw_bids.html); [read_raw_edf](https://mne.tools/stable/generated/mne.io.read_raw_edf.html); [brainvision.py](https://github.com/mne-tools/mne-python/blob/v1.13.2/mne/io/brainvision/brainvision.py)) |
| Assert metadata | sfreq == 1000; 64 EEG names; FCz absent; Pz/O1/O2 present | sfreq ∈ {2500, 1000, 500}; 62 channels; set VEOG to `eog` (default EOG names do not match "VEOG") | Fail loudly, never drop silently | VERIFIED (sidecars, headers); VEOG default PLAUSIBLE |
| Scaling | Log phys/dig ranges per channel; flag zero or inverted ranges; median channel SD 5–20 µV after high-pass | 0.1 µV/bit INT_16; reader maps µV to 1e-6 | MNE trusts non-zero header ranges | VERIFIED ([edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py)) / check design |
| Segments | Crop to 170 s; rename extra `boundary` annotations to `BAD_boundary`; log stray triggers | Cut EC (S210) and EO (S200) 60-s blocks from markers; mark boundaries between non-adjacent blocks as bad | `reject_by_annotation` only drops "bad…" annotations | VERIFIED facts; design |
| Channels and reference | Keep 60 shared; `add_reference_channels("FCz")`; `set_eeg_reference("average")` | Same | Same channel order asserted before stacking | VERIFIED ([MNE re-referencing](https://mne.tools/stable/auto_tutorials/preprocessing/55_setting_eeg_reference.html)) |
| Filter / resample | `filter(1.0, None)`; `notch_filter([50, 100])`; `resample(250, method="polyphase")` on Raw | Same; factor 10 (or 4/2) | Resampling Raw is safe without events; filter before epoching to avoid edge artefacts | VERIFIED ([MNE filtering](https://mne.tools/stable/auto_tutorials/preprocessing/30_filtering_resampling.html)) |
| Epochs | `make_fixed_length_epochs(raw, duration=2.0, overlap=0.0, preload=True, reject_by_annotation=True)`; `drop_bad(reject=dict(eeg=150e-6), flat=dict(eeg=1e-6))` | Same per block | ≥ 30 clean epochs or exclude; save drop log | VERIFIED ([make_fixed_length_epochs](https://mne.tools/stable/generated/mne.make_fixed_length_epochs.html)) |
| PSD and bands | `compute_psd(method="welch", fmin=1, fmax=45, n_fft=500, n_per_seg=500, n_overlap=0, window="hamming", exclude="bads")`; integrate bands; log10; median over epochs | Same | 89 bins at 0.5 Hz; `get_data(return_freqs=True)` PLAUSIBLE | VERIFIED ([mne.Epochs](https://mne.tools/stable/generated/mne.Epochs.html)) |
| Cache | `joblib.Memory` keyed by config hash; `.npz` per recording with band powers, `ch_names`, band edges, kept-epoch count, drop log | Same | cfg_sha = sha256(config + library versions + dataset version) | VERIFIED ([joblib.Memory](https://joblib.readthedocs.io/en/stable/generated/joblib.Memory.html)); design |
| Optional | `autoreject.AutoReject(cv=10, random_state=SEED)` per recording as sensitivity only | Same | Dominates compute | VERIFIED ([AutoReject](https://autoreject.github.io/stable/generated/autoreject.AutoReject.html)) |

```python
# Minimal Dortmund sketch (evaluation_pipeline note; names marked PLAUSIBLE there are not re-checked)
raw = mne_bids.read_raw_bids(bids_path, on_ch_mismatch="raise"); raw.load_data()
raw.pick("eeg")                                   # PLAUSIBLE
raw.crop(tmax=170.0)                              # design
raw.filter(l_freq=1.0, h_freq=None); raw.notch_filter(freqs=[50.0, 100.0])
raw.resample(sfreq=250.0, method="polyphase")
ep = mne.make_fixed_length_epochs(raw, duration=2.0, overlap=0.0, preload=True, reject_by_annotation=True)
ep.drop_bad(reject=dict(eeg=150e-6), flat=dict(eeg=1e-6))
spec = ep.compute_psd(method="welch", fmin=1.0, fmax=45.0, n_fft=500, n_per_seg=500,
                      n_overlap=0, window="hamming", exclude="bads")
psd, freqs = spec.get_data(return_freqs=True)    # PLAUSIBLE
```

### Compute and storage: preprocessing is cheap, permutations are not

| Quantity | Value | Label / source |
|---|---|---|
| RAM per Dortmund block (float64, 1000 Hz, 64 ch, 180 s) | ≈ 92 MB, peak ≈ 0.3 GB during filtering | PLAUSIBLE (formula; peak assumed) |
| EDF on disk per block | median 23.94 MB (actual) vs 23.0 MB formula | VERIFIED ([S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/)) |
| LEMON raw in RAM at 2500 Hz | ≈ 1.19 GB per subject; resample on load or per block (≈ 119 MB at 250 Hz) | PLAUSIBLE (formula) |
| Templates | 3,264 recordings × 640 values (absolute + relative) × 8 B ≈ 16.7 MB | PLAUSIBLE (formula) |
| Per-epoch PSD cache (float32) | ≈ 2.05 MB per block; ≈ 6.7 GB for all recordings if kept | PLAUSIBLE (formula) |
| Preprocessing time | ≈ 1–3 s per block; ≈ 1–2.5 h single-process for 2,432 baseline blocks, 20–40 min with 4 jobs | UNVERIFIED (estimate; benchmark 5–10 subjects first) |
| Autoreject | tens of seconds to minutes per block; up to a CPU-day | UNVERIFIED (estimate) |
| Nested attacker CV | 5 × (5 × 6 + 1) = 155 fits ≈ 15 s; × 1000 permutations ≈ 4 h per test; 24 tests ≈ 100 core-hours | PLAUSIBLE (formula) — mitigate with fixed hyperparameters for permutation runs (≈ 6 fits each), warm starts, `n_jobs=-1` |
| EER subsets bootstrap | ≈ 370k scores per condition at 608 subjects; 2000 × 12 conditions ≈ 40 min (≈ 43k impostor pairs at 208 subjects is far cheaper) | PLAUSIBLE (formula) |
| Downloads | Pilot: 20 two-session EC files 1.94 GB; full L3 EC study ≈ 20 GB; all EC 39.91 GB; LEMON 20 subjects 4.88 GB raw tar.gz | VERIFIED (computed / HEAD) |

### Dortmund → LEMON transfer "with no changes" is possible only behind a loader layer

| Aspect | Dortmund | LEMON raw | LEMON preprocessed | Consequence | Label / source |
|---|---|---|---|---|---|
| Format | EDF in BIDS | BrainVision, stale `DataFile=` in all 215 S3 headers | EEGLAB `.set/.fdt` | Loader adapter required | VERIFIED ([sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr)) |
| Sampling rate | 1000 Hz | 2500 (208) / 1000 (6) / 500 (1) | 250 Hz | Read sfreq from file; resample to 250 Hz | VERIFIED |
| Channels | 64 EEG, no EOG | 61 scalp + VEOG | variable | Use the 60 shared names (identical labels and relative order) | VERIFIED |
| Reference | FCz (unstored) | FCz (unstored) | not stated | Add FCz back in both, then average over 61 | VERIFIED / UNVERIFIED (prep) |
| Hardware band | DC–250 Hz | ≈ 0.016–1000 Hz | 1–45 Hz | 1–45 Hz analysis band equalises | VERIFIED |
| Condition layout | separate 3-min EC/EO files, pre/post, two sessions | one file, 8 × 60 s EC + 8 × 60 s EO interleaved | separate `_EC`/`_EO`, segments removed | Marker-based segmenter; 2-s epochs | VERIFIED |
| Labels | exact age 20–70; sex M/F | 5-year bins; 1 = female, 2 = male | same | Age → young/old only; recode sex explicitly | VERIFIED ([benchmark converter](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py)) |
| Units in MNE | volts (µV mapped) | volts | volts (`CAL = 1e-6`) | Volt-based thresholds transfer; rejection rates may still differ | VERIFIED (BV, EEGLAB) / UNVERIFIED (EDF unit string in these files) |
| Login protocol | L0–L3 | W1–W4 only | — | LEMON EER vs Dortmund L0/L1 only | VERIFIED (sessions) |
| Preprocessing parity | raw | raw | ICA, PCA, filtered, pruned | Use raw; preprocessed only as labelled sensitivity | VERIFIED (paper) |

Hard-coded assumptions that would break a no-change run: a fixed 64-channel count or index picks, a fixed sfreq of 1000, one file per condition, EDF-only readers, numeric age, and M/F sex codes (lemon_dataset, inference). Precedent exists for training on one corpus and evaluating on ds005385 and LEMON without target fitting, and for covariance re-centering being needed to transfer brain-age models across devices ([Hajhassani 2026](https://consensus.app/papers/details/w:79564b88-aad1-495b-88d6-921d8ae1192f/?utm_source=claude_desktop); [Mellot 2023](https://consensus.app/papers/details/w:1767c2b3-0235-499d-be95-d6954e43e3a4/?utm_source=claude_desktop), PLAUSIBLE). For this project the transfer means "same feature definition, same frozen config, new loader", and the paper should say so.

### What could invalidate the results

| # | Threat | How it corrupts the result | Guard | Label / source |
|---|---|---|---|---|
| 1 | Epochs or recordings of one person in both train and test | Attacker measures re-identification, not sex/age | Subject-level folds everywhere; one template per subject | VERIFIED ([Brookshire 2024](https://doi.org/10.3389/fnins.2024.1373515); [Saeb 2017](https://doi.org/10.1093/gigascience/gix019)) |
| 2 | μ, σ, medians or scalers fitted on test subjects | Test-set normalisation leak | Fit inside training folds; `Pipeline` | VERIFIED ([sklearn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)) |
| 3 | Keys derived from subject IDs, or PU seeds visible to attacker code | PU silently becomes KK | Separate key stream; code review | ANALYSIS |
| 4 | Different key at enrollment and probe | Genuine scores collapse, EER → 50% | Unit test: same subject, same key | ANALYSIS |
| 5 | PU EER reported with impostors' own keys only | "Protection improves login" artefact | Report stolen-token EER as headline | VERIFIED ([Kong 2006](https://doi.org/10.1016/j.patcog.2005.10.025)) |
| 6 | Threshold 0 on raw positive powers, or uncentred data before projection | All-ones bits; Hamming weight leaks the norm | Median threshold (P2); centre before projection (P3); assert bit balance ≈ 0.5 | ANALYSIS |
| 7 | Wrong EDF scaling | Per-channel offsets act as fingerprints or noise | Header range log; amplitude sanity per channel | VERIFIED ([edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py)) |
| 8 | Variable recording length, discontinuities, stray triggers | Duration or artefacts leak condition/identity | Fixed 170-s crop; `BAD_boundary`; flag 50 + 140 files | VERIFIED (events.tsv survey) |
| 9 | Age–sex imbalance; recording-year–age link | Sex attacker succeeds via age (LEMON especially); year confounds age | Age-matched sex subsamples; year as covariate check | VERIFIED (computed tables) |
| 10 | ECG/EOG/EMG content drives leakage | Claim is "neural" when it is peripheral | Report artefact handling; sensitivity without δ and γ; ICA sensitivity | VERIFIED ([Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259); [Jochmann 2023](https://doi.org/10.1002/hbm.26417)) |
| 11 | EC/EO or pre/post mix-up | Condition differences swamp age effects | Select by BIDS entities; assert | VERIFIED ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)) |
| 12 | Max over configurations or post-hoc parameter choice | Optimistic, Höller & Uhl-style upper bounds | One committed config; report all cells | VERIFIED ([Höller & Uhl 2018](https://doi.org/10.1145/3206004.3206006)) |
| 13 | Raw accuracy against 61.8% majority | Apparent leakage that is no better than guessing "female" | Balanced accuracy, AUC, permutation thresholds | VERIFIED (computed) |
| 14 | Degenerate group permutation | p-values meaningless | Permute subject→label map | VERIFIED semantics |
| 15 | Non-significance read as "no leakage" | False privacy claim | Equivalence margins vs bootstrap CI | design (no TOST source) |
| 16 | LEMON preprocessed used against Dortmund raw | Double cleaning advantages LEMON | Raw for both | VERIFIED (paper) |
| 17 | Comparing LEMON EER with Dortmund L3 | Apples to oranges (minutes vs years) | Compare only with L0/L1 | VERIFIED (one session) |
| 18 | Norm leakage under PU-P1 misread as projection failure | Wrong conclusion about P1 | Run ‖t‖-only attacker; relative-power sensitivity | ANALYSIS |
| 19 | Quoting Azami 2025-style MAE as a baseline | Unreachable target or hidden leakage | Use peer-reviewed brain-age ranges | VERIFIED (abstract only) |

## Workstream 4 — Alternative datasets: SRM is the cleanest independent add-on

Dortmund already covers both tasks better than any alternative: it is the only open adult cohort found with exact ages over 20–70, hundreds of subjects, and a multi-year retest. The alternatives are useful for one thing each — an independent lab for testing whether an attacker trained on Dortmund transfers, or a shorter retest gap for the EER-versus-time curve that LEMON cannot supply.

| Option | Dataset | Subjects (retest) | Age / sex labels | Rest data | Sessions and gap | Channels / Hz | Licence | Size | Access | Best use | Label / source |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | SRM, OpenNeuro ds003775 (Hatlestad-Hall et al.) | 111 (42) | whole years 17–71 (mean 37.6); 69 f / 42 m | EC 4 min | t1, t2; 56–396 days, median 365.5 (clusters 56–139 d and 344–396 d) | 64 BioSemi / 1024, EDF | CC0; README requires citing Rygvold et al. 2021 | 4.82 GB | OpenNeuro / S3 / DataLad, no registration | Cross-dataset attacker test; ~1-year EER | VERIFIED ([ds003775 README](https://s3.amazonaws.com/openneuro.org/ds003775/README); [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds003775/participants.tsv); [sub-002 scans.tsv](https://s3.amazonaws.com/openneuro.org/ds003775/sub-002/ses-t1/sub-002_ses-t1_scans.tsv)); descriptor [10.1016/j.dib.2022.108647](https://doi.org/10.1016/j.dib.2022.108647) |
| 2 | Wang et al., OpenNeuro ds004148 | 60 (60) | 18–28 y; 32 f / 28 m | EO 5 + EC 5 min | 3 sessions: ~90 min, then ~1 month | 64 (62 reconstructed) Brain Products / 500, BrainVision | CC0 | 32.94 GB snapshot; ≈ 13.18 GB rest-only | OpenNeuro, no registration | Short-gap EER; sex only (age range too narrow) | VERIFIED ([ds004148 README](https://s3.amazonaws.com/openneuro.org/ds004148/README); [Wang 2022 descriptor](https://doi.org/10.1038/s41597-022-01607-9)) |
| 3 | TDBRAIN (van Dijk et al.) | 1,274 (≤ ~72 extra sessions) | 5–89 y; 620 F; mostly psychiatric | EO 2 + EC 2 min | mostly one | 26 / 500 | CC BY 4.0 data + DUA: no redistribution, each team member applies | not stated | ORCID login + DUA, or Synapse | Large-N attribute test if the supervisor accepts DUA friction | VERIFIED ([van Dijk 2022](https://doi.org/10.1038/s41597-022-01409-z); [Brainclinics DUA](https://brainclinics.com/data-use-agreement)) |
| 4 | Xiang et al., OpenNeuro ds004902 (sleep deprivation) | 71 (71) | 17–23 y; 34 F / 37 M | EO 5 min (all), EC 5 min (n = 38) | 2 sessions 7–30 days apart; normal sleep vs deprived, order counterbalanced | 61 / 500, EEGLAB | CC0 | 8.9 GB | OpenNeuro, no registration | EER under a physiological state change | VERIFIED ([ds004902 README](https://s3.amazonaws.com/openneuro.org/ds004902/README); [Xiang 2024](https://doi.org/10.1038/s41597-024-03268-2)) |
| 5 (conditional) | Popov et al. 2023, Zurich (OSF a759y) | 188 (188) | young 20–35 (56 F/39 M), older 60–80 (52 F/41 M); per-subject labels UNVERIFIED | EO ≈ 1.7 + EC ≈ 3.3 min | 2 sessions, 1 week | 128 EGI (105 used) / 500 | **No licence on OSF** (defaults to all rights reserved) | UNVERIFIED | OSF Dropbox zips; ask authors | Best design match, only with written permission | VERIFIED ([Popov 2023](https://doi.org/10.1111/psyp.14268); [OSF API](https://api.osf.io/v2/nodes/a759y/?embed=license)) |

Screened out (alternative_datasets note): CHBMP (282 healthy adults, 18–68, 200 Hz, single session, data licence UNVERIFIED); M3CV (95 retest subjects but age/sex `n/a` in the CC BY 4.0 mirror, PLAUSIBLE); TUH EEG (> 10k mostly epileptic patients, signed form, no redistribution); HBN-EEG (CC-BY-SA, but ages 5–22); PhysioNet EEGMMIDB (no demographics, ODC-BY) — sources [CHBMP](https://pmc.ncbi.nlm.nih.gov/articles/PMC7865011/), [M3CV mirror](https://raw.githubusercontent.com/nemarDatasets/nm000166/main/participants.tsv), [TUH form](https://isip.piconepress.com/projects/nedc/forms/tuh_eeg.pdf), [HBN R1 participants](https://s3.amazonaws.com/openneuro.org/ds005505/participants.tsv), [EEGMMIDB](https://physionet.org/content/eegmmidb/1.0.0/), VERIFIED.

**Options to put to the supervisor** (framed as choices, not decisions). *Option A (minimal, all CC0):* Dortmund for attacker training and L0–L3, plus SRM for a cross-dataset attacker test and a ~1-year EER point between Dortmund's same-day and 5-year gaps; cost about 5 GB and one extra loader (EDF from a BioSemi system at 1024 Hz; 1024 → 250 Hz is not an integer ratio, so the polyphase shortcut does not apply and the default FFT resampler should be used and documented — inference from the MNE resampling guidance). *Option B (extended):* A plus ds004148 for 90-min and 1-month EER, sex only. *Option C (scale-up):* add TDBRAIN for a large-N attribute attack, accepting the DUA, the psychiatric confound and per-person access. Popov's design fits best but should only be proposed together with a permission request. Weaknesses to state: SRM has only 42 retest subjects (wide EER CIs) and EC only; ds004148 and ds004902 are useless for age (alternative_datasets note, inference).

## Workstream 5 — Draft supervisor deliverables

### Deliverable 1: dataset-check report skeleton (tables, figures, code-level checks)

Proposed title: *Dataset check — Dortmund Vital Study (ds005385 v1.0.3) and MPI-LEMON*. Length target: 4–6 pages. Every table cites its source file; every number is regenerated by `scripts/dataset_check.py` from downloaded files, not copied from this dossier.

| Section | Content | Exact tables / figures | Basis / label |
|---|---|---|---|
| 1 Purpose and scope | Which subsets were downloaded (pilot: 20 two-session people, EC all sessions, 1.94 GB; LEMON 20 raw subjects, 4.88 GB), when, and with which tool | — | VERIFIED sizes ([S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/)) |
| 2 Access and licence | Version, DOI, licence, re-identification rule, download date, checksums/ETags | **T1** dataset × {version/DOI, licence, access route, date, checksum} | VERIFIED ([DataCite](https://api.datacite.org/dois/10.18112/openneuro.ds005385.v1.0.3); [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html)) |
| 3 Claim verification | Supervisor claims with verdicts, re-confirmed by code | **T2** claim × {verdict, evidence, file} (10 Dortmund + 5 LEMON rows) | VERIFIED (Workstream 1) |
| 4 Inventory | Counts per subject/session/condition; sizes | **T3** files per condition (expect 3,264 EDF; 20 per session folder); **T4** downloaded bytes | VERIFIED |
| 5 Participants | Columns, missingness, age × sex, follow-up subset, recording year | **T5** columns/missing; **T6** age decade × sex; **T7** two-session subset; **T8** ses-1 year × sex/age; **T9** LEMON age bin × sex (all / raw / preprocessed); **F1** age histogram by sex (Dortmund) and LEMON bin bars; **F2** baseline age by ses-1 year | VERIFIED ([participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); [LEMON META](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv)) |
| 6 Signal checks (pilot) | Per-file metadata, scaling, flatness, discontinuities, rejection | **T10** per file: sfreq, n_channels, duration, n_boundary, n_stray_events, header range anomalies, median channel SD (µV), flat channels, % epochs rejected; **F3** duration histogram per condition; **F4** per-channel amplitude distribution with outliers marked | design on VERIFIED facts |
| 7 Alpha sanity check | EC log total alpha at Pz/O1/O2 vs age | **T11** Dortmund Spearman r (bootstrap CI) and LEMON young-vs-old Cohen's d (CI) against expected ranges; **F5** Dortmund scatter with trend + LEMON box plot | VERIFIED expectations ([Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002); [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)) |
| 8 Confounds and baselines | Majority-sex and mean-age baselines; age–sex and year–age links | **T12** baselines (0.618 / 0.5; MAE 12.76 / 12.71 y); r(age, male) = 0.098 | VERIFIED (computed) |
| 9 Login feasibility | Protocols with N and gaps | **T13** L0–L3 and W1–W4 × {enrollment, probe, N, gap, expected bias} | VERIFIED structure |
| 10 Issues and decisions | Discrepancies (sub-163 year 2024; file naming vs paper; TaskName; cap maker; LEMON count mismatches; EC/EO order claim), exclusion lists, open questions | **T14** issue × {evidence, impact, proposed handling} | VERIFIED |

**Code-level checks** (assertions in `scripts/dataset_check.py`; expected values from this dossier):

| Check | Expected | Label / source |
|---|---|---|
| participants.tsv rows, unique IDs, columns | 608, 608, 8 columns as listed | VERIFIED ([participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv)) |
| sex ∈ {F, M}; age integer in [20, 70]; mean age | no violations; 44.07 | VERIFIED |
| `session2 == "yes"` ⇔ ses-2 folder exists | 208 | VERIFIED |
| `recording_year` per session | no missing; ses-1 2016–2024; flag sub-163 (2024) | VERIFIED ([sub-163 sessions.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-163/sub-163_sessions.tsv)) |
| EDF size formula | (size − 16,896) divisible by 130,000 for every file | PLAUSIBLE (arithmetic) |
| `raw.info["sfreq"]` | 1000 (Dortmund); 2500/1000/500 per LEMON header list | VERIFIED |
| Channel set | 64 EEG names = channels.tsv; FCz absent; Pz, O1, O2 present; 60 shared names present in both datasets | VERIFIED |
| Duration | ≥ 170 s, except sub-230 ses-1 EC pre (60 s) | VERIFIED (sidecar) |
| EDF header ranges | physical_max ≠ physical_min for all 64 channels; log every (phys, dig) pair; flag inverted ranges | VERIFIED rule ([EDF+ spec](https://www.edfplus.info/specs/edfplus.html)) |
| Amplitude sanity | median channel SD 5e-6–2e-5 V after 1 Hz high-pass; flag channels > 10× or < 0.1× the recording median | design (PLAUSIBLE thresholds) |
| Flat channels | peak-to-peak < 1 µV in an epoch counts as flat; flag channels flat in most epochs | VERIFIED (MNE `flat` example) |
| Clipping | fraction of samples at digital min/max per channel ≈ 0 | design |
| Discontinuities | count `boundary` > 1 → flagged (expect 50 files overall) | VERIFIED (events.tsv survey) |
| Stray triggers | non-boundary events → flagged (expect 140 files overall) | VERIFIED |
| Clean epochs | ≥ 30 per recording | design |
| LEMON headers | NumberOfChannels 62; `DataFile=` ≠ object name → override; VEOG typed `eog` | VERIFIED (header survey) |
| LEMON markers | S210 and S200 present, 240 each in a standard file; exclusions sub-032309, -382, -385, -419, -492 | VERIFIED (marker survey) |
| LEMON sex recode | 1 → F, 2 → M; never pass raw codes to MNE `subject_info` | VERIFIED (benchmark code) |
| Alpha direction | Dortmund r < 0; LEMON old < young | VERIFIED expectations |

### Deliverable 2: one-page plan draft

> **Title (working):** Do keyed projection and binarization hide sex and age in EEG biometric templates?
> **Question (draft note):** For resting EEG band-power templates, how much sex and age information survives protections P1–P3 under three key situations, and what does each cost in login EER?
> **Data:** Dortmund Vital Study ds005385 v1.0.3 (608; ses-1 EC pre for attackers; L0–L3 login tests; 208 with 4–8-year retest). Transfer: MPI-LEMON raw (210 usable; young/old; within-session W1–W4). Optional: SRM ds003775.
> **Template:** 60 shared channels × 5 bands, log10 absolute Welch power, 2-s epochs, median over 85 epochs of a 170-s crop, z-scored with training statistics (n = 300).
>
> | | KK (attacker knows key) | PU (per-user secret key) | SS (one shared secret key) |
> |---|---|---|---|
> | **P0** none | control: attacker A0, EER E0 | identical to KK | identical to KK |
> | **P1** QR projection, m = n | inversion / train-through-key; EER = E0 | heterogeneous-key attacker + ‖t‖ attacker; EER normal and stolen-token | train on protected templates; EER = KK |
> | **P2** median binarization (no key) | control: bit attacker, Hamming EER | identical to KK | identical to KK |
> | **P3** P1 then sign | pre-image / train-through; EER | heterogeneous-key + Hamming-weight attacker; EER normal and stolen-token | train on bits; EER = KK |
>
> **Fixed in advance (config v1, committed before results):** bands δ1–4/θ4–8/α8–13/β13–30/γ30–45 Hz; 1 Hz HP, 50/100 Hz notch, 250 Hz; 150 µV/1 µV rejection, ≥ 30 epochs; Welch n_fft = 500; QR-Haar keys, 128-bit; P3 threshold 0, m ∈ {75, 150, 300, 600G}; cosine / normalised Hamming; attacker suite LR, linear SVM, kNN, XGBoost, ‖t‖, Hamming weight, KK inversion (strongest reported); 5-fold StratifiedGroupKFold on subjects; login dev pool 400 / eval pool 208; B = 2000 subject bootstrap; ≥ 1000 subject permutations; Holm/BH; margins AUC 0.5 ± 0.05, ΔEER ≤ 1 pt.
> **Metrics and baselines:** sex balanced accuracy + AUC vs majority (0.618 / 0.5); age MAE + R² vs training mean/median (≈ 12.7 y); EER, FNMR@FMR 1%, DET.
> **Timeline (relative weeks):** W1 dataset check + alpha check; W2 plan sign-off, config freeze, Overleaf; W3 features + cache; W4 login test (P0, L0–L3); W5 attacker control (P0 vs baselines); W6–W7 protections P1–P3 × KK/PU/SS; W8 LEMON transfer; W9 results, figures, paper; W10 talk, demo, code release.
> **Risks:** split/key leakage; EDF scaling; PU token artefact; confounds (age–sex, year, artefacts, duration); LEMON loader friction and non-comparable EER.
> **Needs a decision:** ACM vs IEEE; KK definition; headline login protocol (L1 or L3); absolute vs relative power; m ≠ n allowed.

Sources for the plan's facts: Workstreams 1 and 3 (VERIFIED dataset facts; design choices labelled there).

## Workstream 6 — Course requirements and outputs

### 6.1 What the Lab 5 slides require

Source for every row: the 9-slide deck `Lab5/Lab_5.pptx`, text extracted read-only from a copy (course_requirements_format note). Dates, deadlines, names and e-mail addresses on the slides are deliberately omitted.

| Slide | Requirement (paraphrased) | Label | Source |
|---|---|---|---|
| 3 "Final Report Format" | A research paper (not the earlier lab-report template) written in "the official ACM SIG Proceedings LaTeX template", linked to the Overleaf ACM template; sections Title & Authors, Abstract, Introduction, Related Work / Literature Review, Methodology, Experiments / Implementation, Results & (Discussion if necessary), Conclusion, References in **ACM citation style** | VERIFIED | `Lab5/Lab_5.pptx`; [Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty) |
| 4 "Overleaf Requirements" | Each group creates an Overleaf project **using the ACM template** and shares it with the instructor by a sharing deadline | VERIFIED | `Lab5/Lab_5.pptx` |
| 5 "Final Submission" | Graded as a research paper: clear formal writing, properly formatted citations, developed background, academic-style figures, tables and algorithms; read relevant papers | VERIFIED | `Lab5/Lab_5.pptx` |
| 6 "Research Expectations" | Read papers on the topic, follow scientific writing standards, justify the approach, give evidence, results and comparison; no copying (paraphrase and cite) | VERIFIED | `Lab5/Lab_5.pptx` |
| 7 "Quality Checklist" | ACM format; at least 10–15 relevant academic references; clear problem statement; well-structured methodology; visuals; properly analysed results; conclusion summarising contributions; Overleaf shared in time | VERIFIED | `Lab5/Lab_5.pptx` |
| 8 "Presentation session and code Submission" | Exactly 12 minutes per group, practise to stay in time; code on GitHub and the repository link shared with the instructors | VERIFIED | `Lab5/Lab_5.pptx` |
| 9 "Demonstrations" | Optional but highly recommended; any live demo must be a **pre-recorded video sent by e-mail before the presentation**; it may play during the talk but must fit inside the 12 minutes; a good video can replace many slides | VERIFIED | `Lab5/Lab_5.pptx` |
| — (absence) | Nothing on page limit, word count, column format, anonymity, file format of submission, code licence, or whether IEEE is acceptable; speaker notes are empty | VERIFIED (absence across all 9 slides) | `Lab5/Lab_5.pptx` |

**Shaky points in the slides, with evidence.** (1) "ACM SIG Proceedings template" is outdated naming: the linked Overleaf page serves ACM's current `acmart` class with the `sigconf` option, not the legacy `sig-alternate` classes ([Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty), VERIFIED). (2) Version drift: Overleaf ships acmart 2.19 (2026/07/02), ACM's page lists 2.21, CTAN 2.22 (2026-11-25) ([ACM template page](https://www.acm.org/publications/proceedings-template); [CTAN acmart](https://ctan.org/pkg/acmart), VERIFIED); harmless for a course paper, but do not mix class and `.bst` versions. (3) The template prints an ACM copyright block, a placeholder DOI and a "Conference acronym 'XX" footer unless edited; the `nonacm` option removes ACM headers and footers ([acmart.dtx](https://raw.githubusercontent.com/borisveytsman/acmart/master/acmart.dtx), VERIFIED), but whether the instructor accepts it is an assumption to check. (4) "At least 10–15 references" is ambiguous; ACM policy classes citations with no real relevance as falsification, so padding is a risk ([ACM plagiarism policy](https://www.acm.org/publications/policies/plagiarism-overview), VERIFIED). (5) No page limit is stated and `sigconf` has none built in, so length must be asked. A supplied summary of the slides was accurate but omitted the e-mail requirement for the video, the "highly recommended" wording, the need to share the GitHub link, the Research Expectations items and most checklist items (VERIFIED, course note). The course's `Security mini project ideas.md` contains no EEG project and advises against ML-heavy designs; that is brainstorming advice, not a rule, but it means the paper should justify why ML attackers are the right threat model (VERIFIED local file; inference).

### 6.2 The ACM vs IEEE conflict: three course items point to ACM

The supervisor's project description links the Overleaf **IEEE Conference Template** (link 7 in the link check, HTTP 200) while the slides tie the template, the citation style and a checklist item to **ACM** (course_requirements_format note, VERIFIED). The two formats are both two-column, so figures and tables transfer; headings, front matter and the bibliography differ.

| Aspect | ACM (course slides) | IEEE (supervisor link) | Label | Source |
|---|---|---|---|---|
| Where required | Slides 3, 4, 7 (template, citation style, "Paper follows ACM format") | Supervisor's project description only; slides never mention IEEE | VERIFIED | `Lab5/Lab_5.pptx`; link check |
| Overleaf page | "Association for Computing Machinery (ACM) - SIG Proceedings Template", Official, updated "4 months ago", tags Two-column | "IEEE Conference Template", Official, updated "7 years ago", described as a starter file | VERIFIED | [Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty); [Overleaf IEEE](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn) |
| Document class | `\documentclass[sigconf]{acmart}` (acmart 2.19), main file `sigconf.tex`, pdflatex, TeX Live 2026.1 | `\documentclass[conference]{IEEEtran}` + `\IEEEoverridecommandlockouts`, main file `conference_101719.tex`; CTAN IEEEtran 1.8b | VERIFIED | same; [CTAN IEEEtran](https://ctan.org/pkg/ieeetran) |
| Column / page format | Two-column proceedings format; Libertine fonts required, no font substitution or margin changes | IEEEtran defaults: US letter, 10 pt, two-column | VERIFIED | [ACM template page](https://www.acm.org/publications/proceedings-template); [IEEEtran.cls](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran.cls) |
| Bibliography in template | `\bibliographystyle{ACM-Reference-Format}` + `\bibliography{sample-base}`; optional `\citestyle{acmauthoryear}` | Hand-typed `thebibliography` (`\bibitem{b1}`…`{b7}`), **no `.bst`**; IEEE offers `IEEEtran.bst` v1.14 separately (IEEEtranBST2.zip) | VERIFIED | Overleaf View Source; [IEEEtran.bst](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran.bst) |
| Entry types | Defines `software`, `dataset`, `online`, `misc` …; **no `standard`** | Defines `standard`, `electronic`, `misc` …; **no `software`/`dataset`** | VERIFIED | [ACM-Reference-Format.bst](https://raw.githubusercontent.com/borisveytsman/acmart/master/ACM-Reference-Format.bst); [IEEEtran.bst](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran.bst) |
| DOI handling | Prints DOI, hides URL unless `distinctURL`; `strip.doi` removes only `http(s)://` prefixes | **No `doi` field**; prints `url` as "[Online]. Available:" | VERIFIED | same |
| Current official guidance | `acmart` replaces all previous class files; proceedings must use `sigconf` or SIGPLAN; LaTeX package 2.21 (Nov 2026); ACM prefers full author names and DOIs | IEEE strongly encourages its templates, guidance text must be removed; Word and LaTeX templates updated 2024; Template Selector | VERIFIED | [ACM template page](https://www.acm.org/publications/proceedings-template); [ACM reference formatting](https://www.acm.org/publications/authors/reference-formatting); [IEEE templates](https://www.ieee.org/conferences/publishing/templates) |
| Placeholders to clean | `\setcopyright{acmlicensed}`, `\acmDOI{XXXXXXX.XXXXXXX}`, `\acmConference[Conference acronym 'XX]…`; `nonacm` option available | Red warning to remove template guidance text | VERIFIED | Overleaf View Source; [acmart.dtx](https://raw.githubusercontent.com/borisveytsman/acmart/master/acmart.dtx) |

**Recommendation (inference).** Write the course paper in ACM `sigconf`, because three graded items name ACM and none names IEEE. Keep one format-neutral `.bib` (Output C) so an IEEE version compiles with `\bibliographystyle{IEEEtran}` if the supervisor also needs it. Ask both the instructor and the supervisor in writing, ideally in one message: "ACM `sigconf` on Overleaf for the course deliverable — is `nonacm` acceptable, and do you also need an IEEE version?"

### 6.3 Outputs A–L

Every output below is scaffolding for the students' own writing. Points are draft notes, not paper prose.

#### A. Paper blueprint for the ACM section structure

| Section | Purpose | Points to cover (draft notes) | Reference keys | Planned figures / tables | Length share | Basis / label |
|---|---|---|---|---|---|---|
| Title / Authors | Name the question and the cohort | Mention EEG templates, sex/age leakage, keyed protection; group names; no ACM rights block if `nonacm` approved | — | — | — | VERIFIED template facts |
| Abstract | One-paragraph summary | Problem; data (608 adults, CC0); protections × key situations; headline leakage and EER numbers with CIs; LEMON transfer; one-line implication | — (no citations) | — | ≈ 3% (150–200 words) | design |
| Introduction | Motivate and state contributions | EEG templates as biometric secrets; soft-biometric leakage shown on 60 mostly clinical people; protections assumed to help, never tested for EEG attributes; key situations matter; contributions list; paper roadmap | holler2018eeg, campisi2014brain, gui2019survey, matovu2016substance, iso24745, melzi2025cancelable | F-pipeline (optional teaser) | ≈ 12% | VERIFIED sources |
| Related Work | Position the gap | EEG authentication and cross-session EER; sex/age decoding at large N; template protection and stolen-token analyses; leakage from protected templates in other modalities; EEG cancelable templates without attribute tests | holler2019age, fallahi2026advancing, maiorana2018longitudinal, vanputten2018predicting, engemann2022reusable, kong2006analysis, teoh2008cancellable, tapia2016gender, melzi2025cancelable, wang2022cancellable | E-comparison table (short version) | ≈ 15% | VERIFIED sources |
| Methodology | Define threat model, templates, protections, evaluation | Threat-model table (KK/PU/SS, what the attacker trains on); template definition; P1–P3 math; keys; matching rules; split design; metrics, baselines, bootstrap, permutations; pre-registration statement | lacharme2013preimage, charikar2002similarity, gomezbarrero2018general, iso30136, brookshire2024data, bolle2004error, varoquaux2018cross, combrisson2015exceeding | Threat-model table; 4×3 matrix; Algorithms 1–4 | ≈ 25% | VERIFIED + design |
| Experiments / Implementation | Make it reproducible | Datasets and versions; preprocessing parameters; LEMON loader adapter; software versions; compute; alpha sanity check; exclusions | getzmann2024resting, wascher2025ds005385, babayan2019mind, gramfort2013meg, appelhoff2019mne, pedregosa2011scikit, halchenko2021datalad, trondle2023decomposing | Dortmund vs LEMON table; alpha-vs-age figure | ≈ 15% | VERIFIED |
| Results and Discussion | Answer each RQ with uncertainty | P0 leakage vs baselines; attacker table across 12 cells with CIs; EER table L0–L3 (+ normal vs stolen-token); trade-off plot; LEMON transfer; comparison with published numbers; confounds and artefact sensitivity; limitations | holler2018eeg, holler2019age, fallahi2026advancing, melzi2025cancelable, bomatter2024machine, jochmann2023sex, wang2022cancellable, otroshishahreza2023benchmarking | EER table, attacker table, trade-off plot, DET curves | ≈ 25% | VERIFIED + design |
| Conclusion | State contributions and implications | What protects and what does not; when the key acts as a second secret; what designers should report (stolen-token EER, strongest attacker); future work | — (or 1–2 keys) | — | ≈ 5% | design |
| References | ACM style | 20–30 relevant entries from the core set; datasets and software cited | Output C | — | outside share | VERIFIED |

**Claim → reference key → label map** (for sentences the students will write in their own words):

| Claim | Reference key(s) | Label |
|---|---|---|
| Unprotected EEG templates of 60 people revealed sex and age group above chance | holler2018eeg | VERIFIED (full text) |
| Template leakage from an EEG authentication system was shown two years earlier (alcoholism) | matovu2016substance | VERIFIED (full text) |
| EEG EER rises sharply from within-session to cross-session evaluation | holler2019age; holler2026stability | VERIFIED (abstract; full text) |
| Large-N multi-session EER is about 10%, growing with the gap | fallahi2026advancing | VERIFIED (arXiv full text) |
| EEG resting traits keep useful permanence over months to years | maiorana2016permanence; maiorana2018longitudinal | VERIFIED (abstracts) |
| Sex is decodable from resting EEG at ≈ 70% with band power, ≈ 80% with deep nets | vanputten2018predicting; khayretdinova2024prediction | VERIFIED |
| Part of the sex/age signal is peripheral or anatomical | bomatter2024machine; jochmann2023sex | VERIFIED |
| Brain-age MAE must be judged against a dummy predictor | engemann2022reusable | VERIFIED |
| EC posterior alpha is lower in older adults (d ≈ 0.5–0.65), partly aperiodic | trondle2023decomposing; merkin2023do | VERIFIED |
| BioHashing zero-EER claims assume the impostor lacks the token | kong2006analysis | VERIFIED (abstract) |
| BioHash = quantised random projections; stolen-token accuracy is worse | teoh2008cancellable | VERIFIED (abstract) |
| BioHashing uses Gram–Schmidt projection, m = n, threshold 0; known seed allows pre-images | lacharme2013preimage | VERIFIED (full text) |
| Sign projections preserve angles (Hamming ≈ θ/π) | charikar2002similarity | VERIFIED (abstract) |
| Protected face templates leak sex with a stolen key but not with secret user keys | melzi2025cancelable | VERIFIED |
| Binary recognition codes leak gender | tapia2016gender | VERIFIED |
| Cancelable EEG templates raised EER and were not tested for attribute leakage | wang2022cancellable | VERIFIED (extraction) |
| ISO/IEC 24745 sets confidentiality, integrity and renewability/revocability goals | iso24745 | VERIFIED (iso.org) |
| ISO/IEC 30136 asks to report leakage about the original biometric | iso30136 | VERIFIED (iso.org via Firecrawl) |
| Unlinkability can be quantified from cross-system score distributions | gomezbarrero2018general | VERIFIED (abstract) |
| Template protection rarely achieves all properties without accuracy loss | nandakumar2015biometric | PLAUSIBLE (content not read) — cite only after reading |
| Segment-level splits inflate EEG classification | brookshire2024data; saeb2017need | VERIFIED |
| CV error bars are large at typical N | varoquaux2018cross | VERIFIED (abstract) |
| Biometric error-rate CIs need subject-wise resampling | bolle2004error | VERIFIED (abstract) |
| Nominal chance levels mislead at finite N | combrisson2015exceeding | VERIFIED (abstract) |
| Dortmund data facts | getzmann2024resting; wascher2025ds005385 | VERIFIED |
| LEMON data facts | babayan2019mind; lemon_indi | VERIFIED |
| Software | gramfort2013meg; mnesoftware; appelhoff2019mne; pedregosa2011scikit; halchenko2021datalad; markiewicz2021openneuro; pernet2019eeg | VERIFIED |

#### B. Problem statement, research questions, hypotheses, contributions, scope (draft notes)

| Item | Draft notes (rewrite in own words) | Basis / label |
|---|---|---|
| Problem statement | EEG templates for login carry sex/age signal (shown on 60 mostly clinical people). Common protections (keyed random projection, binarization) are assumed to help. No EEG study measures attribute leakage after such protection together with login EER, and the answer may depend on who holds the key. | VERIFIED ([Höller & Uhl 2018](https://doi.org/10.1145/3206004.3206006)); gap = search result, not proof |
| RQ1 | How much sex and age information do unprotected band-power templates leak on a 608-person healthy cohort, relative to majority-sex and mean-age baselines? | design |
| RQ2 | How does leakage change under P1, P2, P3 when the attacker knows the key, when each user has a secret key, and when all users share one secret key? | design |
| RQ3 | What does each protection cost in login EER for same-day and 4–8-year probes, under normal and stolen-token evaluation? | design |
| RQ4 | Does the frozen pipeline transfer to LEMON, and do the conclusions hold for young/old and sex? | design |
| H-P0 | Sex balanced accuracy > 0.5 and age MAE < dummy (≈ 12.7 y); expected ≈ 0.65–0.80 and ≈ 8–10 y | inference from VERIFIED literature |
| H-P1 | KK and SS: leakage equivalent to P0 within margin (rotation-invariant attackers); PU: generic attackers at chance; ‖t‖ attacker above chance only if absolute power level carries the attribute; EER = E0 (KK, SS, PU stolen-token), ≈ 0 PU normal | ANALYSIS |
| H-P2 | Chance < leakage ≤ P0, identical across key columns; EER above E0 | ANALYSIS |
| H-P3 | KK and SS: leakage ≈ P2, below P0; PU: chance (equivalence test); EER ≈ E2, falling with m | ANALYSIS; [Melzi 2025](https://doi.org/10.1109/ACCESS.2025.3590989) VERIFIED |
| H-login | EER(L0) < EER(L1) < EER(L3); LEMON EER near Dortmund L0/L1 | VERIFIED literature trend |
| Contributions (3–5) | (1) First measurement of sex/age leakage after keyed projection and binarization of EEG templates, crossed with three key situations and paired with EER. (2) Large healthy lifespan cohort with subject-disjoint evaluation, baselines, bootstrap CIs and permutation tests. (3) Login EER from same-day to 4–8-year probes, with stolen-token protocol. (4) Frozen-config transfer to LEMON. (5) Pre-registered, open code and config. | design; gap per Workstream 2 |
| Scope limits | Band-power templates only (no deep embeddings); simple transforms (no cryptosystems or homomorphic encryption); attributes = sex and age only; resting EC primary; no re-identification of real persons; unlinkability optional; LEMON within-session only | design |

#### C. Reference pack: 65 verified candidates, 26 core, 70 BibTeX entries

"Verified candidate" means the bibliographic record was matched (Scholar Sidekick audit, Crossref/DataCite, or the publisher/standards page) **and** its content was seen at least at abstract level. Five entries are bibliographically verified but their content was only described secondhand; they are marked "read first" and are never core. Tags: **S** seminal, **R** recent (2022+), **D** dataset, **St** standard, **Sw** software. Sections: I = Introduction, RW = Related Work, M = Methodology, E = Experiments/Implementation, RD = Results & Discussion.

| # | Key | Reference (short) | Section | Takeaway (paraphrased) | Tags | Core | Label | DOI / URL |
|---|---|---|---|---|---|---|---|---|
| 1 | holler2018eeg | Höller & Uhl 2018, IH&MMSec | I, RW, RD | First EEG template-privacy test: sex ≤ .70, young/old ≤ .84 on 60 mostly clinical people | S | ✓ | VERIFIED | [10.1145/3206004.3206006](https://doi.org/10.1145/3206004.3206006) |
| 2 | holler2019age | Höller, Bathke & Uhl 2019, TIFS | RW, RD | EER 5.34% within session vs 22% cross-session | S | ✓ | VERIFIED | [10.1109/TIFS.2018.2854728](https://doi.org/10.1109/TIFS.2018.2854728) |
| 3 | holler2026stability | Höller, Bathke & Uhl 2026, IET Biometrics | M, RD | Within-session CV overstates EER performance; artefacts matter | R | ✓ | VERIFIED | [10.1049/bme2/5158377](https://doi.org/10.1049/bme2/5158377) |
| 4 | matovu2016substance | Matovu & Serwadda 2016, BTAS | RW | Authentication templates revealed alcoholism | S | ✓ | VERIFIED | [10.1109/BTAS.2016.7791210](https://doi.org/10.1109/BTAS.2016.7791210) |
| 5 | campisi2014brain | Campisi & La Rocca 2014, TIFS | I | Foundational review of EEG biometrics | S | ✓ | VERIFIED | [10.1109/TIFS.2014.2308640](https://doi.org/10.1109/TIFS.2014.2308640) |
| 6 | gui2019survey | Gui et al. 2019, ACM CSUR | I | Broad brain-biometrics survey | S | | VERIFIED | [10.1145/3230632](https://doi.org/10.1145/3230632) |
| 7 | maiorana2016permanence | Maiorana, La Rocca & Campisi 2016, TIFS | RW | Resting EEG permanence over ≈ 1.5 months | S | | VERIFIED | [10.1109/TIFS.2015.2481870](https://doi.org/10.1109/TIFS.2015.2481870) |
| 8 | maiorana2018longitudinal | Maiorana & Campisi 2018, TIFS | RW, RD | Usable recognition over 3 years, degraded by ageing | S | | VERIFIED (EER secondary) | [10.1109/TIFS.2017.2778010](https://doi.org/10.1109/TIFS.2017.2778010) |
| 9 | fallahi2026advancing | Fallahi, Arias Cabarcos & Strufe 2026, T-BIOM | RW, RD | 345 subjects: EER 10.3%, 6.7% at 1 day → 14.3% at 1 year | R | ✓ | VERIFIED | [10.1109/TBIOM.2026.3666044](https://doi.org/10.1109/TBIOM.2026.3666044) |
| 10 | wang2022cancellable | Wang, Wang & Hu 2022, TIFS | RW, RD | First cancelable EEG template; EER rose per protocol; no attribute test | R | ✓ | VERIFIED | [10.1109/TIFS.2022.3204222](https://doi.org/10.1109/TIFS.2022.3204222) |
| 11 | larocca2014human | La Rocca et al. 2014, TBME | RW | Single-session coherence gives 100% identification (upper bound) | S | | VERIFIED | [10.1109/TBME.2014.2317881](https://doi.org/10.1109/TBME.2014.2317881) |
| 12 | huang2022m3cv | Huang et al. 2022, NeuroImage | RW | Multi-session EEG biometrics database; cross-session drops | R, D | | VERIFIED (abstract) | [10.1016/j.neuroimage.2022.119666](https://doi.org/10.1016/j.neuroimage.2022.119666) |
| 13 | vanputten2018predicting | van Putten, Olbrich & Arns 2018, Sci Rep | RW, RD | Sex: 70% band power + LR, 81% CNN (N = 1308) | S | ✓ | VERIFIED | [10.1038/s41598-018-21495-7](https://doi.org/10.1038/s41598-018-21495-7) |
| 14 | jochmann2023sex | Jochmann et al. 2023, HBM | RD | Sex ≈ 78% balanced; topography and ECG carry it | R | | VERIFIED | [10.1002/hbm.26417](https://doi.org/10.1002/hbm.26417) |
| 15 | khayretdinova2024prediction | Khayretdinova et al. 2024, NeuroImage | RD | Feature-based sex 80% balanced, DCNN 84% | R | | VERIFIED | [10.1016/j.neuroimage.2023.120495](https://doi.org/10.1016/j.neuroimage.2023.120495) |
| 16 | bomatter2024machine | Bomatter et al. 2024, eBioMedicine | M, RD | Log-power ≈ deep nets; peripheral signals contribute | R | ✓ | VERIFIED | [10.1016/j.ebiom.2024.105259](https://doi.org/10.1016/j.ebiom.2024.105259) |
| 17 | engemann2022reusable | Engemann et al. 2022, NeuroImage | M, RD | Brain-age benchmark; read MAE against dummy (LEMON 18.70 y) | R | ✓ | VERIFIED | [10.1016/j.neuroimage.2022.119521](https://doi.org/10.1016/j.neuroimage.2022.119521) |
| 18 | alzoubi2018predicting | Al Zoubi et al. 2018, Front Aging Neurosci | RD | Hand-crafted age R² 0.37, MAE 6.87 y | — | | VERIFIED | [10.3389/fnagi.2018.00184](https://doi.org/10.3389/fnagi.2018.00184) |
| 19 | trondle2023decomposing | Tröndle et al. 2023, Cortex | E, RD | EC alpha lower in old, d 0.53–0.63 (incl. LEMON) | R | ✓ | VERIFIED | [10.1016/j.cortex.2023.02.002](https://doi.org/10.1016/j.cortex.2023.02.002) |
| 20 | merkin2023do | Merkin et al. 2023, Neurobiol Aging | RD | Alpha-power age gap vanishes after 1/f correction | R | | VERIFIED | [10.1016/j.neurobiolaging.2022.09.003](https://doi.org/10.1016/j.neurobiolaging.2022.09.003) |
| 21 | cesnaite2023alterations | Cesnaite et al. 2023, NeuroImage | RD | Narrow old range: weak alpha–age link; not LEMON | R | | VERIFIED | [10.1016/j.neuroimage.2022.119810](https://doi.org/10.1016/j.neuroimage.2022.119810) |
| 22 | scally2018resting | Scally et al. 2018, Neurobiol Aging | M | Fixed upper-alpha band exaggerates age drop | — | | VERIFIED | [10.1016/j.neurobiolaging.2018.07.004](https://doi.org/10.1016/j.neurobiolaging.2018.07.004) |
| 23 | barry2017eeg | Barry & De Blasio 2017, Biol Psychol | M | EC→EO reactivity preserved in ageing | — | | VERIFIED | [10.1016/j.biopsycho.2017.09.010](https://doi.org/10.1016/j.biopsycho.2017.09.010) |
| 24 | ratha2001enhancing | Ratha, Connell & Bolle 2001, IBM Syst J | RW | Origin of cancelable biometrics | S | read first | Bib VERIFIED, content PLAUSIBLE | [10.1147/sj.403.0614](https://doi.org/10.1147/sj.403.0614) |
| 25 | teoh2004biohashing | Teoh, Ngo & Goh 2004, Pattern Recognit | RW, M | Original BioHashing | S | | VERIFIED (author-order artefact) | [10.1016/j.patcog.2004.04.011](https://doi.org/10.1016/j.patcog.2004.04.011) |
| 26 | teoh2006random | Teoh, Goh & Ngo 2006, TPAMI | M | BioHashing as random multispace quantization | S | read first | Bib VERIFIED, content PLAUSIBLE | [10.1109/TPAMI.2006.250](https://doi.org/10.1109/TPAMI.2006.250) |
| 27 | kong2006analysis | Kong et al. 2006, Pattern Recognit | M, RD | Zero EER relies on token secrecy | S | ✓ | VERIFIED | [10.1016/j.patcog.2005.10.025](https://doi.org/10.1016/j.patcog.2005.10.025) |
| 28 | lumini2007improved | Lumini & Nanni 2007, Pattern Recognit | M | Stolen token is the main weakness | S | | VERIFIED | [10.1016/j.patcog.2006.05.030](https://doi.org/10.1016/j.patcog.2006.05.030) |
| 29 | teoh2008cancellable | Teoh, Kuan & Lee 2008, Pattern Recognit | M | JL view of BioHash; stolen-token accuracy poorer | S | ✓ | VERIFIED | [10.1016/j.patcog.2007.12.002](https://doi.org/10.1016/j.patcog.2007.12.002) |
| 30 | lacharme2013preimage | Lacharme, Cherrier & Rosenberger 2013, SECRYPT | M | BioHash parameters; known-seed pre-image survives re-keying | S | ✓ | VERIFIED | [10.5220/0004524103630370](https://doi.org/10.5220/0004524103630370) |
| 31 | gomezbarrero2018general | Gomez-Barrero et al. 2018, TIFS | M | Unlinkability framework; reading of 24745 | S | | VERIFIED | [10.1109/TIFS.2017.2788000](https://doi.org/10.1109/TIFS.2017.2788000) |
| 32 | patel2015cancelable | Patel, Ratha & Chellappa 2015, IEEE SPM | RW | Review of cancelable schemes | S | | VERIFIED | [10.1109/MSP.2015.2434151](https://doi.org/10.1109/MSP.2015.2434151) |
| 33 | nandakumar2015biometric | Nandakumar & Jain 2015, IEEE SPM | RD | Protection properties vs accuracy gap | S | read first | Bib VERIFIED, content PLAUSIBLE | [10.1109/MSP.2015.2427849](https://doi.org/10.1109/MSP.2015.2427849) |
| 34 | rathgeb2011survey | Rathgeb & Uhl 2011, EURASIP JIS | RW | Cryptosystems vs cancelable taxonomy | S | | VERIFIED (article no. PLAUSIBLE) | [10.1186/1687-417X-2011-3](https://doi.org/10.1186/1687-417X-2011-3) |
| 35 | tapia2016gender | Tapia, Perez & Bowyer 2016, TIFS | RW, RD | Recognition bits leak gender (77–89%) | S | ✓ | VERIFIED | [10.1109/TIFS.2016.2550418](https://doi.org/10.1109/TIFS.2016.2550418) |
| 36 | melzi2025cancelable | Melzi et al. 2025, IEEE Access | RW, RD | Sex 88% with stolen key, 50% with secret user keys | R | ✓ | VERIFIED | [10.1109/ACCESS.2025.3590989](https://doi.org/10.1109/ACCESS.2025.3590989) |
| 37 | dasgupta2003elementary | Dasgupta & Gupta 2003, RSA | M | JL norm/distance preservation | S | read first | Bib VERIFIED, content PLAUSIBLE | [10.1002/rsa.10073](https://doi.org/10.1002/rsa.10073) |
| 38 | charikar2002similarity | Charikar 2002, STOC | M | Hamming distance of sign hashes estimates angle | S | ✓ | VERIFIED | [10.1145/509907.509965](https://doi.org/10.1145/509907.509965) |
| 39 | juels1999fuzzy | Juels & Wattenberg 1999, CCS | RW | Fuzzy commitment (alternative to transforms) | S | read first | Bib VERIFIED, content PLAUSIBLE | [10.1145/319709.319714](https://doi.org/10.1145/319709.319714) |
| 40 | dantcheva2016what | Dantcheva, Elia & Ross 2016, TIFS | RW | Soft-biometric survey | S | | VERIFIED | [10.1109/TIFS.2015.2480381](https://doi.org/10.1109/TIFS.2015.2480381) |
| 41 | terhorst2019suppressing | Terhörst et al. 2019, ICB | RD | Attribute suppression by variable elimination | S | | VERIFIED | [10.1109/ICB45273.2019.8987331](https://doi.org/10.1109/ICB45273.2019.8987331) |
| 42 | otroshishahreza2023benchmarking | Otroshi Shahreza et al. 2023, arXiv | RD | Normal vs stolen-key EER benchmark | R | | VERIFIED (preprint; audit ambiguous on name format) | [10.48550/arXiv.2302.13286](https://doi.org/10.48550/arXiv.2302.13286) |
| 43 | nautsch2019preserving | Nautsch et al. 2019, CSL | RW | Privacy requirements in speech biometrics | S | | VERIFIED | [10.1016/j.csl.2019.06.001](https://doi.org/10.1016/j.csl.2019.06.001) |
| 44 | iso24745 | ISO/IEC 24745:2022 | I, M | Protection goals for biometric information | St | ✓ | VERIFIED | [iso.org 75302](https://www.iso.org/standard/75302.html) |
| 45 | iso30136 | ISO/IEC 30136:2018 | M | Report accuracy, attack success, leakage | St | ✓ | VERIFIED (title prefix UNVERIFIED) | [iso.org 53256](https://www.iso.org/standard/53256.html) |
| 46 | brookshire2024data | Brookshire et al. 2024, Front Neurosci | M | Segment splits inflate EEG accuracy to near-perfect | R | ✓ | VERIFIED | [10.3389/fnins.2024.1373515](https://doi.org/10.3389/fnins.2024.1373515) |
| 47 | saeb2017need | Saeb et al. 2017, GigaScience | M | Record-wise CV overstates accuracy | S | | VERIFIED | [10.1093/gigascience/gix019](https://doi.org/10.1093/gigascience/gix019) |
| 48 | kapoor2023leakage | Kapoor & Narayanan 2023, Patterns | M | Leakage taxonomy; model info sheets | R | | VERIFIED | [10.1016/j.patter.2023.100804](https://doi.org/10.1016/j.patter.2023.100804) |
| 49 | varoquaux2018cross | Varoquaux 2018, NeuroImage | M | Large CV error bars at small N | S | | VERIFIED | [10.1016/j.neuroimage.2017.06.061](https://doi.org/10.1016/j.neuroimage.2017.06.061) |
| 50 | bolle2004error | Bolle, Ratha & Pankanti 2004, CVIU | M | Subsets bootstrap for error-rate CIs | S | ✓ | VERIFIED | [10.1016/j.cviu.2003.08.002](https://doi.org/10.1016/j.cviu.2003.08.002) |
| 51 | combrisson2015exceeding | Combrisson & Jerbi 2015, JNM | M | Finite-sample chance levels | S | | VERIFIED | [10.1016/j.jneumeth.2015.01.010](https://doi.org/10.1016/j.jneumeth.2015.01.010) |
| 52 | benjamini1995controlling | Benjamini & Hochberg 1995, JRSS-B | M | False discovery rate | S | | VERIFIED | [10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x) |
| 53 | martin1997det | Martin et al. 1997, Eurospeech | M | DET curves | S | | VERIFIED | [10.21437/Eurospeech.1997-504](https://doi.org/10.21437/Eurospeech.1997-504) |
| 54 | jas2017autoreject | Jas et al. 2017, NeuroImage | E | Automated artefact rejection | S, Sw | | VERIFIED | [10.1016/j.neuroimage.2017.06.030](https://doi.org/10.1016/j.neuroimage.2017.06.030) |
| 55 | gramfort2013meg | Gramfort et al. 2013, Front Neurosci | E | MNE-Python reference paper | S, Sw | ✓ | VERIFIED | [10.3389/fnins.2013.00267](https://doi.org/10.3389/fnins.2013.00267) |
| 56 | mnesoftware | MNE-Python release 1.13.2 (Zenodo) | E | Version-specific software citation | Sw, R | | VERIFIED (concept DOI; version DOI to fill) | [10.5281/zenodo.592483](https://doi.org/10.5281/zenodo.592483) |
| 57 | appelhoff2019mne | Appelhoff et al. 2019, JOSS | E | MNE-BIDS reader/writer | Sw | | VERIFIED | [10.21105/joss.01896](https://doi.org/10.21105/joss.01896) |
| 58 | pernet2019eeg | Pernet et al. 2019, Sci Data | E | EEG-BIDS standard | St, Sw | | VERIFIED (article no. PLAUSIBLE) | [10.1038/s41597-019-0104-8](https://doi.org/10.1038/s41597-019-0104-8) |
| 59 | markiewicz2021openneuro | Markiewicz et al. 2021, eLife | E | OpenNeuro hosting | Sw | | VERIFIED | [10.7554/eLife.71774](https://doi.org/10.7554/eLife.71774) |
| 60 | halchenko2021datalad | Halchenko et al. 2021, JOSS | E | DataLad version-controlled retrieval | Sw | | VERIFIED | [10.21105/joss.03262](https://doi.org/10.21105/joss.03262) |
| 61 | pedregosa2011scikit | Pedregosa et al. 2011, JMLR | E | scikit-learn reference | S, Sw | ✓ | VERIFIED (JMLR page; no DOI) | [JMLR v12](https://www.jmlr.org/papers/v12/pedregosa11a.html) |
| 62 | wascher2025ds005385 | Wascher et al. 2025, OpenNeuro ds005385 v1.0.3 | E | The dataset itself (CC0) | D | ✓ | VERIFIED | [10.18112/openneuro.ds005385.v1.0.3](https://doi.org/10.18112/openneuro.ds005385.v1.0.3) |
| 63 | getzmann2024resting | Getzmann et al. 2024, Sci Data | E | Dortmund data descriptor | D, R | ✓ | VERIFIED | [10.1038/s41597-024-03797-w](https://doi.org/10.1038/s41597-024-03797-w) |
| 64 | babayan2019mind | Babayan et al. 2019, Sci Data | E | LEMON descriptor | D | ✓ (complete authors) | VERIFIED (author list incomplete in notes) | [10.1038/sdata.2018.308](https://doi.org/10.1038/sdata.2018.308) |
| 65 | lemon_indi | MPI-LEMON on FCP-INDI/NITRC | E | LEMON data record (PDDL) | D | | VERIFIED (DOI redirect) | [10.15387/fcp_indi.mpi_lemon](https://doi.org/10.15387/fcp_indi.mpi_lemon) |
| 66 | hatlestadhall2022bids | Hatlestad-Hall et al. 2022, Data in Brief (SRM) | E (option A) | SRM descriptor | D, R | | VERIFIED (export) | [10.1016/j.dib.2022.108647](https://doi.org/10.1016/j.dib.2022.108647) |
| 67 | wang2022testretest | Wang et al. 2022, Sci Data (ds004148) | E (option B) | Test-retest dataset descriptor | D, R | | VERIFIED (export; article no. missing) | [10.1038/s41597-022-01607-9](https://doi.org/10.1038/s41597-022-01607-9) |
| 68 | xiang2024resting | Xiang et al. 2024, Sci Data (ds004902) | E (option) | Sleep-deprivation dataset | D, R | | VERIFIED (export; article no. missing) | [10.1038/s41597-024-03268-2](https://doi.org/10.1038/s41597-024-03268-2) |
| 69 | vandijk2022two | van Dijk et al. 2022, Sci Data (TDBRAIN) | E (option C) | TDBRAIN descriptor | D, R | | VERIFIED (export; article no. missing) | [10.1038/s41597-022-01409-z](https://doi.org/10.1038/s41597-022-01409-z) |
| 70 | popov2023test | Popov et al. 2023, Psychophysiology | E (conditional) | Zurich test-retest | D, R | | VERIFIED (export; e-number missing) | [10.1111/psyp.14268](https://doi.org/10.1111/psyp.14268) |

**Consolidated, format-neutral BibTeX.** Rules applied (course_requirements_format note, VERIFIED from both `.bst` sources): only `@article`, `@inproceedings` and `@misc`; bare `doi` plus `url = {https://doi.org/…}` because IEEEtran.bst has no `doi` field and ACM hides the URL when a DOI exists; datasets, software and standards as `@misc` with `howpublished`; acronyms and compound surnames brace-protected; access dates in `note`; article numbers in `pages`. Corrections to Scholar Sidekick exports: Höller & Uhl retyped from `@misc`+`journal` to `@inproceedings`+`booktitle`; MNE 2013 author list completed to 11 authors from the Frontiers page; article numbers added (van Putten 3069, Getzmann 988, Brookshire 1373515, Al Zoubi 184, Höller 2026 5158377); "D. L. Rocca" corrected to La Rocca; "A．Veronica" normalised; Crossref "thiry" replaced by the correct STOC edition; arXiv-year scikit-learn replaced by the 2011 JMLR record; Getzmann's initials-only export replaced by full names; Crossref's "Holler" kept as Höller (the author's spelling in the 2018 paper). **Still to complete before submission:** Babayan 2019's full author list (notes hold only the first three); article numbers for the four Scientific Data descriptors from 2022–2024 and Popov 2023; the version-specific MNE Zenodo DOI; La Rocca 2014's expanded given names (expanded from initials); the name order of Al Zoubi's co-author "Ki Wong, Chung" (kept as exported, check against the Frontiers page).

```bibtex
@inproceedings{holler2018eeg,
  author    = {H{\"o}ller, Yvonne and Uhl, Andreas},
  title     = {Do {EEG}-Biometric Templates Threaten User Privacy?},
  booktitle = {Proceedings of the 6th {ACM} Workshop on Information Hiding and Multimedia Security ({IH\&MMSec} '18)},
  address   = {Innsbruck, Austria},
  publisher = {Association for Computing Machinery},
  year      = {2018},
  pages     = {31--42},
  isbn      = {978-1-4503-5625-1},
  doi       = {10.1145/3206004.3206006},
  url       = {https://doi.org/10.1145/3206004.3206006}
}
@article{holler2019age,
  author  = {H{\"o}ller, Yvonne and Bathke, Arne C. and Uhl, Andreas},
  title   = {Age, Sex, and Pathology Effects on Stability of Electroencephalographic Biometric Features Based on Measures of Interaction},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2019}, volume = {14}, number = {2}, pages = {459--471},
  doi     = {10.1109/TIFS.2018.2854728},
  url     = {https://doi.org/10.1109/TIFS.2018.2854728}
}
@article{holler2026stability,
  author  = {H{\"o}ller, Yvonne and Bathke, Arne C. and Uhl, Andreas},
  title   = {Stability of {EEG}-Biometrics: The Role of Artifacts in Within vs. Cross Session Authentication},
  journal = {IET Biometrics},
  year    = {2026}, volume = {2026}, number = {1}, pages = {5158377},
  doi     = {10.1049/bme2/5158377},
  url     = {https://doi.org/10.1049/bme2/5158377}
}
@inproceedings{matovu2016substance,
  author    = {Matovu, Richard and Serwadda, Abdul},
  title     = {Your Substance Abuse Disorder is an Open Secret! {G}leaning Sensitive Personal Information from Templates in an {EEG}-based Authentication System},
  booktitle = {2016 {IEEE} 8th International Conference on Biometrics Theory, Applications and Systems ({BTAS})},
  year      = {2016}, pages = {1--7},
  doi       = {10.1109/BTAS.2016.7791210},
  url       = {https://doi.org/10.1109/BTAS.2016.7791210}
}
@article{campisi2014brain,
  author  = {Campisi, Patrizio and {La Rocca}, Daria},
  title   = {Brain Waves for Automatic Biometric-Based User Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2014}, volume = {9}, number = {5}, pages = {782--800},
  doi     = {10.1109/TIFS.2014.2308640},
  url     = {https://doi.org/10.1109/TIFS.2014.2308640}
}
@article{gui2019survey,
  author  = {Gui, Qiong and Ruiz-Blondet, Maria V. and Laszlo, Sarah and Jin, Zhanpeng},
  title   = {A Survey on Brain Biometrics},
  journal = {ACM Computing Surveys},
  year    = {2019}, volume = {51}, number = {6}, pages = {1--38},
  doi     = {10.1145/3230632},
  url     = {https://doi.org/10.1145/3230632}
}
@article{maiorana2016permanence,
  author  = {Maiorana, Emanuele and {La Rocca}, Daria and Campisi, Patrizio},
  title   = {On the Permanence of {EEG} Signals for Biometric Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2016}, volume = {11}, number = {1}, pages = {163--175},
  doi     = {10.1109/TIFS.2015.2481870},
  url     = {https://doi.org/10.1109/TIFS.2015.2481870}
}
@article{maiorana2018longitudinal,
  author  = {Maiorana, Emanuele and Campisi, Patrizio},
  title   = {Longitudinal Evaluation of {EEG}-Based Biometric Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2018}, volume = {13}, number = {5}, pages = {1123--1138},
  doi     = {10.1109/TIFS.2017.2778010},
  url     = {https://doi.org/10.1109/TIFS.2017.2778010}
}
@article{fallahi2026advancing,
  author  = {Fallahi, Matin and {Arias Cabarcos}, Patricia and Strufe, Thorsten},
  title   = {Advancing Brainwave-Based Biometrics: A Large-Scale, Multi-Session Evaluation},
  journal = {IEEE Transactions on Biometrics, Behavior, and Identity Science},
  year    = {2026}, volume = {8}, number = {3}, pages = {445--460},
  doi     = {10.1109/TBIOM.2026.3666044},
  url     = {https://doi.org/10.1109/TBIOM.2026.3666044}
}
@article{wang2022cancellable,
  author  = {Wang, Min and Wang, Song and Hu, Jiankun},
  title   = {Cancellable Template Design for Privacy-Preserving {EEG} Biometric Authentication Systems},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2022}, volume = {17}, pages = {3350--3364},
  doi     = {10.1109/TIFS.2022.3204222},
  url     = {https://doi.org/10.1109/TIFS.2022.3204222}
}
@article{larocca2014human,
  author  = {{La Rocca}, Daria and Campisi, Patrizio and Vegso, Balazs and Cserti, Peter and Kozmann, Gyorgy and Babiloni, Fabio and {De Vico Fallani}, Fabrizio},
  title   = {Human Brain Distinctiveness Based on {EEG} Spectral Coherence Connectivity},
  journal = {IEEE Transactions on Biomedical Engineering},
  year    = {2014}, volume = {61}, number = {9}, pages = {2406--2412},
  doi     = {10.1109/TBME.2014.2317881},
  url     = {https://doi.org/10.1109/TBME.2014.2317881}
}
@article{huang2022m3cv,
  author  = {Huang, Gan and Hu, Zhenxing and Chen, Weize and Zhang, Shaorong and Liang, Zhen and Li, Linling and Zhang, Li and Zhang, Zhiguo},
  title   = {{M3CV}: A multi-subject, multi-session, and multi-task database for {EEG}-based biometrics challenge},
  journal = {NeuroImage},
  year    = {2022}, volume = {264}, pages = {119666},
  doi     = {10.1016/j.neuroimage.2022.119666},
  url     = {https://doi.org/10.1016/j.neuroimage.2022.119666}
}
@article{vanputten2018predicting,
  author  = {van Putten, Michel J. A. M. and Olbrich, Sebastian and Arns, Martijn},
  title   = {Predicting sex from brain rhythms with deep learning},
  journal = {Scientific Reports},
  year    = {2018}, volume = {8}, number = {1}, pages = {3069},
  doi     = {10.1038/s41598-018-21495-7},
  url     = {https://doi.org/10.1038/s41598-018-21495-7}
}
@article{jochmann2023sex,
  author  = {Jochmann, Thomas and Seibel, Marc S. and Jochmann, Elisabeth and Khan, Sheraz and H{\"a}m{\"a}l{\"a}inen, Matti S. and Haueisen, Jens},
  title   = {Sex-related patterns in the electroencephalogram and their relevance in machine learning classifiers},
  journal = {Human Brain Mapping},
  year    = {2023}, volume = {44}, number = {14}, pages = {4848--4858},
  doi     = {10.1002/hbm.26417},
  url     = {https://doi.org/10.1002/hbm.26417}
}
@article{khayretdinova2024prediction,
  author  = {Khayretdinova, Mariam and Zakharov, Ilya and Pshonkovskaya, Polina and Adamovich, Timothy and Kiryasov, Andrey and Zhdanov, Andrey and Shovkun, Alexey},
  title   = {Prediction of brain sex from {EEG}: using large-scale heterogeneous dataset for developing a highly accurate and interpretable {ML} model},
  journal = {NeuroImage},
  year    = {2024}, volume = {285}, pages = {120495},
  doi     = {10.1016/j.neuroimage.2023.120495},
  url     = {https://doi.org/10.1016/j.neuroimage.2023.120495}
}
@article{bomatter2024machine,
  author  = {Bomatter, Philipp and Paillard, Joseph and Garces, Pilar and Hipp, J{\"o}rg and Engemann, Denis-Alexander},
  title   = {Machine learning of brain-specific biomarkers from {EEG}},
  journal = {eBioMedicine},
  year    = {2024}, volume = {106}, pages = {105259},
  doi     = {10.1016/j.ebiom.2024.105259},
  url     = {https://doi.org/10.1016/j.ebiom.2024.105259}
}
@article{engemann2022reusable,
  author  = {Engemann, Denis A. and Mellot, Apolline and H{\"o}chenberger, Richard and Banville, Hubert and Sabbagh, David and Gemein, Lukas and Ball, Tonio and Gramfort, Alexandre},
  title   = {A reusable benchmark of brain-age prediction from {M/EEG} resting-state signals},
  journal = {NeuroImage},
  year    = {2022}, volume = {262}, pages = {119521},
  doi     = {10.1016/j.neuroimage.2022.119521},
  url     = {https://doi.org/10.1016/j.neuroimage.2022.119521}
}
@article{alzoubi2018predicting,
  author  = {{Al Zoubi}, Obada and Ki Wong, Chung and Kuplicki, Rayus T. and Yeh, Hung-wen and Mayeli, Ahmad and Refai, Hazem and Paulus, Martin and Bodurka, Jerzy},
  title   = {Predicting Age From Brain {EEG} Signals---A Machine Learning Approach},
  journal = {Frontiers in Aging Neuroscience},
  year    = {2018}, volume = {10}, pages = {184},
  doi     = {10.3389/fnagi.2018.00184},
  url     = {https://doi.org/10.3389/fnagi.2018.00184}
}
@article{trondle2023decomposing,
  author  = {Tr{\"o}ndle, Marius and Popov, Tzvetan and Pedroni, Andreas and Pfeiffer, Christian and Bara{\'n}czuk-Turska, Zofia and Langer, Nicolas},
  title   = {Decomposing age effects in {EEG} alpha power},
  journal = {Cortex},
  year    = {2023}, volume = {161}, pages = {116--144},
  doi     = {10.1016/j.cortex.2023.02.002},
  url     = {https://doi.org/10.1016/j.cortex.2023.02.002}
}
@article{merkin2023do,
  author  = {Merkin, Ashley and Sghirripa, Sabrina and Graetz, Lynton and Smith, Ashleigh E. and Hordacre, Brenton and Harris, Richard and Pitcher, Julia and Semmler, John and Rogasch, Nigel C. and Goldsworthy, Mitchell},
  title   = {Do age-related differences in aperiodic neural activity explain differences in resting {EEG} alpha?},
  journal = {Neurobiology of Aging},
  year    = {2023}, volume = {121}, pages = {78--87},
  doi     = {10.1016/j.neurobiolaging.2022.09.003},
  url     = {https://doi.org/10.1016/j.neurobiolaging.2022.09.003}
}
@article{cesnaite2023alterations,
  author  = {Cesnaite, Elena and Steinfath, Paul and {Jamshidi Idaji}, Mina and Stephani, Tilman and Kumral, Deniz and Haufe, Stefan and Sander, Christian and Hensch, Tilman and Hegerl, Ulrich and Riedel-Heller, Steffi and R{\"o}hr, Susanne and Schroeter, Matthias L. and Witte, A. Veronica and Villringer, Arno and Nikulin, Vadim V.},
  title   = {Alterations in rhythmic and non-rhythmic resting-state {EEG} activity and their link to cognition in older age},
  journal = {NeuroImage},
  year    = {2023}, volume = {268}, pages = {119810},
  doi     = {10.1016/j.neuroimage.2022.119810},
  url     = {https://doi.org/10.1016/j.neuroimage.2022.119810}
}
@article{scally2018resting,
  author  = {Scally, Brian and Burke, Melanie Rose and Bunce, David and Delvenne, Jean-Fran{\c{c}}ois},
  title   = {Resting-state {EEG} power and connectivity are associated with alpha peak frequency slowing in healthy aging},
  journal = {Neurobiology of Aging},
  year    = {2018}, volume = {71}, pages = {149--155},
  doi     = {10.1016/j.neurobiolaging.2018.07.004},
  url     = {https://doi.org/10.1016/j.neurobiolaging.2018.07.004}
}
@article{barry2017eeg,
  author  = {Barry, Robert J. and {De Blasio}, Frances M.},
  title   = {{EEG} differences between eyes-closed and eyes-open resting remain in healthy ageing},
  journal = {Biological Psychology},
  year    = {2017}, volume = {129}, pages = {293--304},
  doi     = {10.1016/j.biopsycho.2017.09.010},
  url     = {https://doi.org/10.1016/j.biopsycho.2017.09.010}
}
@article{ratha2001enhancing,
  author  = {Ratha, Nalini K. and Connell, Jonathan H. and Bolle, Ruud M.},
  title   = {Enhancing security and privacy in biometrics-based authentication systems},
  journal = {IBM Systems Journal},
  year    = {2001}, volume = {40}, number = {3}, pages = {614--634},
  doi     = {10.1147/sj.403.0614},
  url     = {https://doi.org/10.1147/sj.403.0614}
}
@article{teoh2004biohashing,
  author  = {Teoh, Andrew Beng Jin and Ngo, David Chek Ling and Goh, Alwyn},
  title   = {Biohashing: two factor authentication featuring fingerprint data and tokenised random number},
  journal = {Pattern Recognition},
  year    = {2004}, volume = {37}, number = {11}, pages = {2245--2255},
  doi     = {10.1016/j.patcog.2004.04.011},
  url     = {https://doi.org/10.1016/j.patcog.2004.04.011}
}
@article{teoh2006random,
  author  = {Teoh, Andrew B. J. and Goh, Alwyn and Ngo, David C. L.},
  title   = {Random Multispace Quantization as an Analytic Mechanism for {BioHashing} of Biometric and Random Identity Inputs},
  journal = {IEEE Transactions on Pattern Analysis and Machine Intelligence},
  year    = {2006}, volume = {28}, number = {12}, pages = {1892--1901},
  doi     = {10.1109/TPAMI.2006.250},
  url     = {https://doi.org/10.1109/TPAMI.2006.250}
}
@article{kong2006analysis,
  author  = {Kong, Adams and Cheung, King-Hong and Zhang, David and Kamel, Mohamed and You, Jane},
  title   = {An analysis of {BioHashing} and its variants},
  journal = {Pattern Recognition},
  year    = {2006}, volume = {39}, number = {7}, pages = {1359--1368},
  doi     = {10.1016/j.patcog.2005.10.025},
  url     = {https://doi.org/10.1016/j.patcog.2005.10.025}
}
@article{lumini2007improved,
  author  = {Lumini, Alessandra and Nanni, Loris},
  title   = {An improved {BioHashing} for human authentication},
  journal = {Pattern Recognition},
  year    = {2007}, volume = {40}, number = {3}, pages = {1057--1065},
  doi     = {10.1016/j.patcog.2006.05.030},
  url     = {https://doi.org/10.1016/j.patcog.2006.05.030}
}
@article{teoh2008cancellable,
  author  = {Teoh, Andrew B. J. and Kuan, Yip Wai and Lee, Sangyoun},
  title   = {Cancellable biometrics and annotations on {BioHash}},
  journal = {Pattern Recognition},
  year    = {2008}, volume = {41}, number = {6}, pages = {2034--2044},
  doi     = {10.1016/j.patcog.2007.12.002},
  url     = {https://doi.org/10.1016/j.patcog.2007.12.002}
}
@inproceedings{lacharme2013preimage,
  author    = {Lacharme, Patrick and Cherrier, Estelle and Rosenberger, Christophe},
  title     = {Preimage Attack on {BioHashing}},
  booktitle = {Proceedings of the 10th International Conference on Security and Cryptography ({SECRYPT})},
  publisher = {SciTePress},
  year      = {2013}, pages = {363--370},
  doi       = {10.5220/0004524103630370},
  url       = {https://doi.org/10.5220/0004524103630370}
}
@article{gomezbarrero2018general,
  author  = {Gomez-Barrero, Marta and Galbally, Javier and Rathgeb, Christian and Busch, Christoph},
  title   = {General Framework to Evaluate Unlinkability in Biometric Template Protection Systems},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2018}, volume = {13}, number = {6}, pages = {1406--1420},
  doi     = {10.1109/TIFS.2017.2788000},
  url     = {https://doi.org/10.1109/TIFS.2017.2788000}
}
@article{patel2015cancelable,
  author  = {Patel, Vishal M. and Ratha, Nalini K. and Chellappa, Rama},
  title   = {Cancelable Biometrics: A review},
  journal = {IEEE Signal Processing Magazine},
  year    = {2015}, volume = {32}, number = {5}, pages = {54--65},
  doi     = {10.1109/MSP.2015.2434151},
  url     = {https://doi.org/10.1109/MSP.2015.2434151}
}
@article{nandakumar2015biometric,
  author  = {Nandakumar, Karthik and Jain, Anil K.},
  title   = {Biometric Template Protection: Bridging the performance gap between theory and practice},
  journal = {IEEE Signal Processing Magazine},
  year    = {2015}, volume = {32}, number = {5}, pages = {88--100},
  doi     = {10.1109/MSP.2015.2427849},
  url     = {https://doi.org/10.1109/MSP.2015.2427849}
}
@article{rathgeb2011survey,
  author  = {Rathgeb, Christian and Uhl, Andreas},
  title   = {A survey on biometric cryptosystems and cancelable biometrics},
  journal = {EURASIP Journal on Information Security},
  year    = {2011}, volume = {2011}, number = {1}, pages = {3},
  doi     = {10.1186/1687-417X-2011-3},
  url     = {https://doi.org/10.1186/1687-417X-2011-3}
}
@article{tapia2016gender,
  author  = {Tapia, Juan E. and Perez, Claudio A. and Bowyer, Kevin W.},
  title   = {Gender Classification From the Same Iris Code Used for Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2016}, volume = {11}, number = {8}, pages = {1760--1770},
  doi     = {10.1109/TIFS.2016.2550418},
  url     = {https://doi.org/10.1109/TIFS.2016.2550418}
}
@article{melzi2025cancelable,
  author  = {Melzi, Pietro and {Otroshi Shahreza}, Hatef and Rathgeb, Christian and Tolosana, Ruben and Vera-Rodriguez, Ruben and Fierrez, Julian and Marcel, S{\'e}bastien and Busch, Christoph},
  title   = {Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement},
  journal = {IEEE Access},
  year    = {2025}, volume = {13}, pages = {128420--128431},
  doi     = {10.1109/ACCESS.2025.3590989},
  url     = {https://doi.org/10.1109/ACCESS.2025.3590989}
}
@article{dasgupta2003elementary,
  author  = {Dasgupta, Sanjoy and Gupta, Anupam},
  title   = {An elementary proof of a theorem of {Johnson} and {Lindenstrauss}},
  journal = {Random Structures \& Algorithms},
  year    = {2003}, volume = {22}, number = {1}, pages = {60--65},
  doi     = {10.1002/rsa.10073},
  url     = {https://doi.org/10.1002/rsa.10073}
}
@inproceedings{charikar2002similarity,
  author    = {Charikar, Moses S.},
  title     = {Similarity estimation techniques from rounding algorithms},
  booktitle = {Proceedings of the 34th Annual {ACM} Symposium on Theory of Computing ({STOC})},
  publisher = {Association for Computing Machinery},
  year      = {2002}, pages = {380--388},
  doi       = {10.1145/509907.509965},
  url       = {https://doi.org/10.1145/509907.509965}
}
@inproceedings{juels1999fuzzy,
  author    = {Juels, Ari and Wattenberg, Martin},
  title     = {A fuzzy commitment scheme},
  booktitle = {Proceedings of the 6th {ACM} Conference on Computer and Communications Security ({CCS})},
  publisher = {Association for Computing Machinery},
  year      = {1999}, pages = {28--36},
  doi       = {10.1145/319709.319714},
  url       = {https://doi.org/10.1145/319709.319714}
}
@article{dantcheva2016what,
  author  = {Dantcheva, Antitza and Elia, Petros and Ross, Arun},
  title   = {What Else Does Your Biometric Data Reveal? {A} Survey on Soft Biometrics},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2016}, volume = {11}, number = {3}, pages = {441--467},
  doi     = {10.1109/TIFS.2015.2480381},
  url     = {https://doi.org/10.1109/TIFS.2015.2480381}
}
@inproceedings{terhorst2019suppressing,
  author    = {Terh{\"o}rst, Philipp and Damer, Naser and Kirchbuchner, Florian and Kuijper, Arjan},
  title     = {Suppressing Gender and Age in Face Templates Using Incremental Variable Elimination},
  booktitle = {2019 International Conference on Biometrics ({ICB})},
  year      = {2019}, pages = {1--8},
  doi       = {10.1109/ICB45273.2019.8987331},
  url       = {https://doi.org/10.1109/ICB45273.2019.8987331}
}
@misc{otroshishahreza2023benchmarking,
  author       = {{Otroshi Shahreza}, Hatef and Melzi, Pietro and Osorio-Roig, Dail{\'e} and Rathgeb, Christian and Busch, Christoph and Marcel, S{\'e}bastien and Tolosana, Ruben and Vera-Rodriguez, Ruben},
  title        = {Benchmarking of Cancelable Biometrics for Deep Templates},
  howpublished = {arXiv preprint arXiv:2302.13286},
  year         = {2023},
  doi          = {10.48550/arXiv.2302.13286},
  url          = {https://doi.org/10.48550/arXiv.2302.13286},
  note         = {Preprint; check for a peer-reviewed version before citing as peer-reviewed}
}
@article{nautsch2019preserving,
  author  = {Nautsch, Andreas and Jim{\'e}nez, Abelino and Treiber, Amos and Kolberg, Jascha and Jasserand, Catherine and Kindt, Els and Delgado, H{\'e}ctor and Todisco, Massimiliano and Hmani, Mohamed Amine and Mtibaa, Aymen and Abdelraheem, Mohammed Ahmed and Abad, Alberto and Teixeira, Francisco and Matrouf, Driss and Gomez-Barrero, Marta and Petrovska-Delacr{\'e}taz, Dijana and Chollet, G{\'e}rard and Evans, Nicholas and Schneider, Thomas and Bonastre, Jean-Fran{\c{c}}ois and Raj, Bhiksha and Trancoso, Isabel and Busch, Christoph},
  title   = {Preserving privacy in speaker and speech characterisation},
  journal = {Computer Speech \& Language},
  year    = {2019}, volume = {58}, pages = {441--480},
  doi     = {10.1016/j.csl.2019.06.001},
  url     = {https://doi.org/10.1016/j.csl.2019.06.001}
}
@misc{iso24745,
  author       = {{ISO/IEC}},
  title        = {Information security, cybersecurity and privacy protection --- Biometric information protection},
  howpublished = {International Standard ISO/IEC 24745:2022, 2nd edition, ISO/IEC JTC 1/SC 27},
  year         = {2022},
  url          = {https://www.iso.org/standard/75302.html},
  note         = {Accessed: 2026-11-28}
}
@misc{iso30136,
  author       = {{ISO/IEC}},
  title        = {Performance testing of biometric template protection schemes},
  howpublished = {International Standard ISO/IEC 30136:2018, 1st edition, ISO/IEC JTC 1/SC 37; under revision as ISO/IEC DIS 30136},
  year         = {2018},
  url          = {https://www.iso.org/standard/53256.html},
  note         = {Accessed: 2026-11-28. Confirm the full title prefix on iso.org}
}
@article{brookshire2024data,
  author  = {Brookshire, Geoffrey and Kasper, Jake and Blauch, Nicholas M. and Wu, Yunan Charles and Glatt, Ryan and Merrill, David A. and Gerrol, Spencer and Yoder, Keith J. and Quirk, Colin and Lucero, Ch{\'e}},
  title   = {Data leakage in deep learning studies of translational {EEG}},
  journal = {Frontiers in Neuroscience},
  year    = {2024}, volume = {18}, pages = {1373515},
  doi     = {10.3389/fnins.2024.1373515},
  url     = {https://doi.org/10.3389/fnins.2024.1373515}
}
@article{saeb2017need,
  author  = {Saeb, Sohrab and Lonini, Luca and Jayaraman, Arun and Mohr, David C. and Kording, Konrad P.},
  title   = {The need to approximate the use-case in clinical machine learning},
  journal = {GigaScience},
  year    = {2017}, volume = {6}, number = {5}, pages = {1--9},
  doi     = {10.1093/gigascience/gix019},
  url     = {https://doi.org/10.1093/gigascience/gix019}
}
@article{kapoor2023leakage,
  author  = {Kapoor, Sayash and Narayanan, Arvind},
  title   = {Leakage and the reproducibility crisis in machine-learning-based science},
  journal = {Patterns},
  year    = {2023}, volume = {4}, number = {9}, pages = {100804},
  doi     = {10.1016/j.patter.2023.100804},
  url     = {https://doi.org/10.1016/j.patter.2023.100804}
}
@article{varoquaux2018cross,
  author  = {Varoquaux, Ga{\"e}l},
  title   = {Cross-validation failure: Small sample sizes lead to large error bars},
  journal = {NeuroImage},
  year    = {2018}, volume = {180}, pages = {68--77},
  doi     = {10.1016/j.neuroimage.2017.06.061},
  url     = {https://doi.org/10.1016/j.neuroimage.2017.06.061}
}
@article{bolle2004error,
  author  = {Bolle, Ruud M. and Ratha, Nalini K. and Pankanti, Sharath},
  title   = {Error analysis of pattern recognition systems---the subsets bootstrap},
  journal = {Computer Vision and Image Understanding},
  year    = {2004}, volume = {93}, number = {1}, pages = {1--33},
  doi     = {10.1016/j.cviu.2003.08.002},
  url     = {https://doi.org/10.1016/j.cviu.2003.08.002}
}
@article{combrisson2015exceeding,
  author  = {Combrisson, Etienne and Jerbi, Karim},
  title   = {Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy},
  journal = {Journal of Neuroscience Methods},
  year    = {2015}, volume = {250}, pages = {126--136},
  doi     = {10.1016/j.jneumeth.2015.01.010},
  url     = {https://doi.org/10.1016/j.jneumeth.2015.01.010}
}
@article{benjamini1995controlling,
  author  = {Benjamini, Yoav and Hochberg, Yosef},
  title   = {Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  journal = {Journal of the Royal Statistical Society: Series B (Methodological)},
  year    = {1995}, volume = {57}, number = {1}, pages = {289--300},
  doi     = {10.1111/j.2517-6161.1995.tb02031.x},
  url     = {https://doi.org/10.1111/j.2517-6161.1995.tb02031.x}
}
@inproceedings{martin1997det,
  author    = {Martin, Alvin and Doddington, George and Kamm, Terri and Ordowski, Mark and Przybocki, Mark},
  title     = {The {DET} curve in assessment of detection task performance},
  booktitle = {Proceedings of the 5th European Conference on Speech Communication and Technology ({Eurospeech} 1997)},
  year      = {1997}, pages = {1895--1898},
  doi       = {10.21437/Eurospeech.1997-504},
  url       = {https://doi.org/10.21437/Eurospeech.1997-504}
}
@article{jas2017autoreject,
  author  = {Jas, Mainak and Engemann, Denis A. and Bekhti, Yousra and Raimondo, Federico and Gramfort, Alexandre},
  title   = {Autoreject: Automated artifact rejection for {MEG} and {EEG} data},
  journal = {NeuroImage},
  year    = {2017}, volume = {159}, pages = {417--429},
  doi     = {10.1016/j.neuroimage.2017.06.030},
  url     = {https://doi.org/10.1016/j.neuroimage.2017.06.030}
}
@article{gramfort2013meg,
  author  = {Gramfort, Alexandre and Luessi, Martin and Larson, Eric and Engemann, Denis A. and Strohmeier, Daniel and Brodbeck, Christian and Goj, Roman and Jas, Mainak and Brooks, Teon and Parkkonen, Lauri and H{\"a}m{\"a}l{\"a}inen, Matti},
  title   = {{MEG} and {EEG} data analysis with {MNE-Python}},
  journal = {Frontiers in Neuroscience},
  year    = {2013}, volume = {7}, pages = {267},
  doi     = {10.3389/fnins.2013.00267},
  url     = {https://doi.org/10.3389/fnins.2013.00267}
}
@misc{mnesoftware,
  key          = {MNE-Python},
  title        = {{MNE-Python}, release 1.13.2},
  howpublished = {Software, Zenodo (concept DOI shown; replace with the version-specific DOI of the release used)},
  year         = {2026},
  doi          = {10.5281/zenodo.592483},
  url          = {https://doi.org/10.5281/zenodo.592483},
  note         = {Accessed: 2026-11-28}
}
@article{appelhoff2019mne,
  author  = {Appelhoff, Stefan and Sanderson, Matthew and Brooks, Teon and {van Vliet}, Marijn and Quentin, Romain and Holdgraf, Chris and Chaumon, Maximilien and Mikulan, Ezequiel and Tavabi, Kambiz and H{\"o}chenberger, Richard and Welke, Dominik and Brunner, Clemens and Rockhill, Alexander and Larson, Eric and Gramfort, Alexandre and Jas, Mainak},
  title   = {{MNE-BIDS}: Organizing electrophysiological data into the {BIDS} format and facilitating their analysis},
  journal = {Journal of Open Source Software},
  year    = {2019}, volume = {4}, number = {44}, pages = {1896},
  doi     = {10.21105/joss.01896},
  url     = {https://doi.org/10.21105/joss.01896}
}
@article{pernet2019eeg,
  author  = {Pernet, Cyril R. and Appelhoff, Stefan and Gorgolewski, Krzysztof J. and Flandin, Guillaume and Phillips, Christophe and Delorme, Arnaud and Oostenveld, Robert},
  title   = {{EEG-BIDS}, an extension to the brain imaging data structure for electroencephalography},
  journal = {Scientific Data},
  year    = {2019}, volume = {6}, pages = {103},
  doi     = {10.1038/s41597-019-0104-8},
  url     = {https://doi.org/10.1038/s41597-019-0104-8}
}
@article{markiewicz2021openneuro,
  author  = {Markiewicz, Christopher J. and Gorgolewski, Krzysztof J. and Feingold, Franklin and Blair, Ross and Halchenko, Yaroslav O. and Miller, Eric and Hardcastle, Nell and Wexler, Joe and Esteban, Oscar and Goncalves, Mathias and Jwa, Anita and Poldrack, Russell},
  title   = {The {OpenNeuro} resource for sharing of neuroscience data},
  journal = {eLife},
  year    = {2021}, volume = {10}, pages = {e71774},
  doi     = {10.7554/eLife.71774},
  url     = {https://doi.org/10.7554/eLife.71774}
}
@article{halchenko2021datalad,
  author  = {Halchenko, Yaroslav and Meyer, Kyle and Poldrack, Benjamin and Solanky, Debanjum and Wagner, Adina and Gors, Jason and MacFarlane, Dave and Pustina, Dorian and Sochat, Vanessa and Ghosh, Satrajit and M{\"o}nch, Christian and Markiewicz, Christopher and Waite, Laura and Shlyakhter, Ilya and {de la Vega}, Alejandro and Hayashi, Soichi and H{\"a}usler, Christian and Poline, Jean-Baptiste and Kadelka, Tobias and Skyt{\'e}n, Kusti and Jarecka, Dorota and Kennedy, David and Strauss, Ted and Cieslak, Matt and Vavra, Peter and Ioanas, Horea-Ioan and Schneider, Robin and Pfl{\"u}ger, Mika and Haxby, James and Eickhoff, Simon and Hanke, Michael},
  title   = {{DataLad}: distributed system for joint management of code, data, and their relationship},
  journal = {Journal of Open Source Software},
  year    = {2021}, volume = {6}, number = {63}, pages = {3262},
  doi     = {10.21105/joss.03262},
  url     = {https://doi.org/10.21105/joss.03262}
}
@article{pedregosa2011scikit,
  author  = {Pedregosa, Fabian and Varoquaux, Ga{\"e}l and Gramfort, Alexandre and Michel, Vincent and Thirion, Bertrand and Grisel, Olivier and Blondel, Mathieu and Prettenhofer, Peter and Weiss, Ron and Dubourg, Vincent and Vanderplas, Jake and Passos, Alexandre and Cournapeau, David and Brucher, Matthieu and Perrot, Matthieu and Duchesnay, {\'E}douard},
  title   = {Scikit-learn: Machine Learning in {P}ython},
  journal = {Journal of Machine Learning Research},
  year    = {2011}, volume = {12}, number = {85}, pages = {2825--2830},
  url     = {https://www.jmlr.org/papers/v12/pedregosa11a.html}
}
@misc{wascher2025ds005385,
  author       = {Wascher, Edmund and Schneider, Daniel and Gajewski, Patrick D. and Getzmann, Stephan},
  title        = {Resting-state {EEG} data before and after cognitive activity across the adult lifespan and a 5-year follow-up},
  howpublished = {Dataset, OpenNeuro, ds005385, version 1.0.3},
  year         = {2025},
  doi          = {10.18112/openneuro.ds005385.v1.0.3},
  url          = {https://doi.org/10.18112/openneuro.ds005385.v1.0.3},
  note         = {CC0. Accessed: 2026-11-28}
}
@article{getzmann2024resting,
  author  = {Getzmann, Stephan and Gajewski, Patrick D. and Schneider, Daniel and Wascher, Edmund},
  title   = {Resting-state {EEG} data before and after cognitive activity across the adult lifespan and a 5-year follow-up},
  journal = {Scientific Data},
  year    = {2024}, volume = {11}, number = {1}, pages = {988},
  doi     = {10.1038/s41597-024-03797-w},
  url     = {https://doi.org/10.1038/s41597-024-03797-w}
}
@article{babayan2019mind,
  author  = {Babayan, A. and Erbey, M. and Kumral, D. and others},
  title   = {A mind-brain-body dataset of {MRI}, {EEG}, cognition, emotion, and peripheral physiology in young and old adults},
  journal = {Scientific Data},
  year    = {2019}, volume = {6}, pages = {180308},
  doi     = {10.1038/sdata.2018.308},
  url     = {https://doi.org/10.1038/sdata.2018.308}
}
@misc{lemon_indi,
  key          = {LEMON},
  title        = {{MPI} {L}eipzig {M}ind-{B}rain-{B}ody Dataset --- {LEMON}},
  howpublished = {Dataset, FCP-INDI, distributed via NITRC and AWS S3 (fcp-indi); Open Data Commons Public Domain Dedication and License (PDDL) 1.0},
  doi          = {10.15387/fcp_indi.mpi_lemon},
  url          = {https://doi.org/10.15387/fcp_indi.mpi_lemon},
  note         = {Accessed: 2026-11-28; cite together with babayan2019mind}
}
@article{hatlestadhall2022bids,
  author  = {Hatlestad-Hall, Christoffer and Rygvold, Trine Waage and Andersson, Stein},
  title   = {{BIDS}-structured resting-state electroencephalography ({EEG}) data extracted from an experimental paradigm},
  journal = {Data in Brief},
  year    = {2022}, volume = {45}, pages = {108647},
  doi     = {10.1016/j.dib.2022.108647},
  url     = {https://doi.org/10.1016/j.dib.2022.108647}
}
@article{wang2022testretest,
  author  = {Wang, Yulin and Duan, Wei and Dong, Debo and Ding, Lihong and Lei, Xu},
  title   = {A test-retest resting, and cognitive state {EEG} dataset during multiple subject-driven states},
  journal = {Scientific Data},
  year    = {2022}, volume = {9}, number = {1},
  doi     = {10.1038/s41597-022-01607-9},
  url     = {https://doi.org/10.1038/s41597-022-01607-9}
}
@article{xiang2024resting,
  author  = {Xiang, Chuqin and Fan, Xinrui and Bai, Duo and Lv, Ke and Lei, Xu},
  title   = {A resting-state {EEG} dataset for sleep deprivation},
  journal = {Scientific Data},
  year    = {2024}, volume = {11}, number = {1},
  doi     = {10.1038/s41597-024-03268-2},
  url     = {https://doi.org/10.1038/s41597-024-03268-2}
}
@article{vandijk2022two,
  author  = {{van Dijk}, Hanneke and {van Wingen}, Guido and Denys, Damiaan and Olbrich, Sebastian and {van Ruth}, Rosalinde and Arns, Martijn},
  title   = {The two decades brainclinics research archive for insights in neurophysiology ({TDBRAIN}) database},
  journal = {Scientific Data},
  year    = {2022}, volume = {9}, number = {1},
  doi     = {10.1038/s41597-022-01409-z},
  url     = {https://doi.org/10.1038/s41597-022-01409-z}
}
@article{popov2023test,
  author  = {Popov, Tzvetan and Tr{\"o}ndle, Marius and Bara{\'n}czuk-Turska, Zofia and Pfeiffer, Christian and Haufe, Stefan and Langer, Nicolas},
  title   = {Test-retest reliability of resting-state {EEG} in young and older adults},
  journal = {Psychophysiology},
  year    = {2023}, volume = {60}, number = {7},
  doi     = {10.1111/psyp.14268},
  url     = {https://doi.org/10.1111/psyp.14268}
}
```

**ACM-style list** (hand-formatted from the BibTeX in ACM-Reference-Format order of elements; the compiled bibliography is alphabetical and prints every author; entries with more than ten authors are shortened here with the full list in the BibTeX).

1. Yvonne Höller and Andreas Uhl. 2018. Do EEG-Biometric Templates Threaten User Privacy? In *Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (IH&MMSec '18)*. Association for Computing Machinery, Innsbruck, Austria, 31–42. https://doi.org/10.1145/3206004.3206006
2. Yvonne Höller, Arne C. Bathke, and Andreas Uhl. 2019. Age, Sex, and Pathology Effects on Stability of Electroencephalographic Biometric Features Based on Measures of Interaction. *IEEE Transactions on Information Forensics and Security* 14, 2 (2019), 459–471. https://doi.org/10.1109/TIFS.2018.2854728
3. Yvonne Höller, Arne C. Bathke, and Andreas Uhl. 2026. Stability of EEG-Biometrics: The Role of Artifacts in Within vs. Cross Session Authentication. *IET Biometrics* 2026, 1 (2026), 5158377. https://doi.org/10.1049/bme2/5158377
4. Richard Matovu and Abdul Serwadda. 2016. Your Substance Abuse Disorder is an Open Secret! Gleaning Sensitive Personal Information from Templates in an EEG-based Authentication System. In *2016 IEEE 8th International Conference on Biometrics Theory, Applications and Systems (BTAS)*. 1–7. https://doi.org/10.1109/BTAS.2016.7791210
5. Patrizio Campisi and Daria La Rocca. 2014. Brain Waves for Automatic Biometric-Based User Recognition. *IEEE Transactions on Information Forensics and Security* 9, 5 (2014), 782–800. https://doi.org/10.1109/TIFS.2014.2308640
6. Qiong Gui, Maria V. Ruiz-Blondet, Sarah Laszlo, and Zhanpeng Jin. 2019. A Survey on Brain Biometrics. *ACM Computing Surveys* 51, 6 (2019), 1–38. https://doi.org/10.1145/3230632
7. Emanuele Maiorana, Daria La Rocca, and Patrizio Campisi. 2016. On the Permanence of EEG Signals for Biometric Recognition. *IEEE Transactions on Information Forensics and Security* 11, 1 (2016), 163–175. https://doi.org/10.1109/TIFS.2015.2481870
8. Emanuele Maiorana and Patrizio Campisi. 2018. Longitudinal Evaluation of EEG-Based Biometric Recognition. *IEEE Transactions on Information Forensics and Security* 13, 5 (2018), 1123–1138. https://doi.org/10.1109/TIFS.2017.2778010
9. Matin Fallahi, Patricia Arias Cabarcos, and Thorsten Strufe. 2026. Advancing Brainwave-Based Biometrics: A Large-Scale, Multi-Session Evaluation. *IEEE Transactions on Biometrics, Behavior, and Identity Science* 8, 3 (2026), 445–460. https://doi.org/10.1109/TBIOM.2026.3666044
10. Min Wang, Song Wang, and Jiankun Hu. 2022. Cancellable Template Design for Privacy-Preserving EEG Biometric Authentication Systems. *IEEE Transactions on Information Forensics and Security* 17 (2022), 3350–3364. https://doi.org/10.1109/TIFS.2022.3204222
11. Daria La Rocca, Patrizio Campisi, Balazs Vegso, Peter Cserti, Gyorgy Kozmann, Fabio Babiloni, and Fabrizio De Vico Fallani. 2014. Human Brain Distinctiveness Based on EEG Spectral Coherence Connectivity. *IEEE Transactions on Biomedical Engineering* 61, 9 (2014), 2406–2412. https://doi.org/10.1109/TBME.2014.2317881
12. Gan Huang, Zhenxing Hu, Weize Chen, Shaorong Zhang, Zhen Liang, Linling Li, Li Zhang, and Zhiguo Zhang. 2022. M3CV: A multi-subject, multi-session, and multi-task database for EEG-based biometrics challenge. *NeuroImage* 264 (2022), 119666. https://doi.org/10.1016/j.neuroimage.2022.119666
13. Michel J. A. M. van Putten, Sebastian Olbrich, and Martijn Arns. 2018. Predicting sex from brain rhythms with deep learning. *Scientific Reports* 8, 1 (2018), 3069. https://doi.org/10.1038/s41598-018-21495-7
14. Thomas Jochmann, Marc S. Seibel, Elisabeth Jochmann, Sheraz Khan, Matti S. Hämäläinen, and Jens Haueisen. 2023. Sex-related patterns in the electroencephalogram and their relevance in machine learning classifiers. *Human Brain Mapping* 44, 14 (2023), 4848–4858. https://doi.org/10.1002/hbm.26417
15. Mariam Khayretdinova, Ilya Zakharov, Polina Pshonkovskaya, Timothy Adamovich, Andrey Kiryasov, Andrey Zhdanov, and Alexey Shovkun. 2024. Prediction of brain sex from EEG: using large-scale heterogeneous dataset for developing a highly accurate and interpretable ML model. *NeuroImage* 285 (2024), 120495. https://doi.org/10.1016/j.neuroimage.2023.120495
16. Philipp Bomatter, Joseph Paillard, Pilar Garces, Jörg Hipp, and Denis-Alexander Engemann. 2024. Machine learning of brain-specific biomarkers from EEG. *eBioMedicine* 106 (2024), 105259. https://doi.org/10.1016/j.ebiom.2024.105259
17. Denis A. Engemann, Apolline Mellot, Richard Höchenberger, Hubert Banville, David Sabbagh, Lukas Gemein, Tonio Ball, and Alexandre Gramfort. 2022. A reusable benchmark of brain-age prediction from M/EEG resting-state signals. *NeuroImage* 262 (2022), 119521. https://doi.org/10.1016/j.neuroimage.2022.119521
18. Obada Al Zoubi, Chung Ki Wong, Rayus T. Kuplicki, Hung-wen Yeh, Ahmad Mayeli, Hazem Refai, Martin Paulus, and Jerzy Bodurka. 2018. Predicting Age From Brain EEG Signals—A Machine Learning Approach. *Frontiers in Aging Neuroscience* 10 (2018), 184. https://doi.org/10.3389/fnagi.2018.00184
19. Marius Tröndle, Tzvetan Popov, Andreas Pedroni, Christian Pfeiffer, Zofia Barańczuk-Turska, and Nicolas Langer. 2023. Decomposing age effects in EEG alpha power. *Cortex* 161 (2023), 116–144. https://doi.org/10.1016/j.cortex.2023.02.002
20. Ashley Merkin, Sabrina Sghirripa, Lynton Graetz, Ashleigh E. Smith, Brenton Hordacre, Richard Harris, Julia Pitcher, John Semmler, Nigel C. Rogasch, and Mitchell Goldsworthy. 2023. Do age-related differences in aperiodic neural activity explain differences in resting EEG alpha? *Neurobiology of Aging* 121 (2023), 78–87. https://doi.org/10.1016/j.neurobiolaging.2022.09.003
21. Elena Cesnaite, Paul Steinfath, Mina Jamshidi Idaji, Tilman Stephani, Deniz Kumral, et al. (15 authors). 2023. Alterations in rhythmic and non-rhythmic resting-state EEG activity and their link to cognition in older age. *NeuroImage* 268 (2023), 119810. https://doi.org/10.1016/j.neuroimage.2022.119810
22. Brian Scally, Melanie Rose Burke, David Bunce, and Jean-François Delvenne. 2018. Resting-state EEG power and connectivity are associated with alpha peak frequency slowing in healthy aging. *Neurobiology of Aging* 71 (2018), 149–155. https://doi.org/10.1016/j.neurobiolaging.2018.07.004
23. Robert J. Barry and Frances M. De Blasio. 2017. EEG differences between eyes-closed and eyes-open resting remain in healthy ageing. *Biological Psychology* 129 (2017), 293–304. https://doi.org/10.1016/j.biopsycho.2017.09.010
24. Nalini K. Ratha, Jonathan H. Connell, and Ruud M. Bolle. 2001. Enhancing security and privacy in biometrics-based authentication systems. *IBM Systems Journal* 40, 3 (2001), 614–634. https://doi.org/10.1147/sj.403.0614
25. Andrew Beng Jin Teoh, David Chek Ling Ngo, and Alwyn Goh. 2004. Biohashing: two factor authentication featuring fingerprint data and tokenised random number. *Pattern Recognition* 37, 11 (2004), 2245–2255. https://doi.org/10.1016/j.patcog.2004.04.011
26. Andrew B. J. Teoh, Alwyn Goh, and David C. L. Ngo. 2006. Random Multispace Quantization as an Analytic Mechanism for BioHashing of Biometric and Random Identity Inputs. *IEEE Transactions on Pattern Analysis and Machine Intelligence* 28, 12 (2006), 1892–1901. https://doi.org/10.1109/TPAMI.2006.250
27. Adams Kong, King-Hong Cheung, David Zhang, Mohamed Kamel, and Jane You. 2006. An analysis of BioHashing and its variants. *Pattern Recognition* 39, 7 (2006), 1359–1368. https://doi.org/10.1016/j.patcog.2005.10.025
28. Alessandra Lumini and Loris Nanni. 2007. An improved BioHashing for human authentication. *Pattern Recognition* 40, 3 (2007), 1057–1065. https://doi.org/10.1016/j.patcog.2006.05.030
29. Andrew B. J. Teoh, Yip Wai Kuan, and Sangyoun Lee. 2008. Cancellable biometrics and annotations on BioHash. *Pattern Recognition* 41, 6 (2008), 2034–2044. https://doi.org/10.1016/j.patcog.2007.12.002
30. Patrick Lacharme, Estelle Cherrier, and Christophe Rosenberger. 2013. Preimage Attack on BioHashing. In *Proceedings of the 10th International Conference on Security and Cryptography (SECRYPT)*. SciTePress, 363–370. https://doi.org/10.5220/0004524103630370
31. Marta Gomez-Barrero, Javier Galbally, Christian Rathgeb, and Christoph Busch. 2018. General Framework to Evaluate Unlinkability in Biometric Template Protection Systems. *IEEE Transactions on Information Forensics and Security* 13, 6 (2018), 1406–1420. https://doi.org/10.1109/TIFS.2017.2788000
32. Vishal M. Patel, Nalini K. Ratha, and Rama Chellappa. 2015. Cancelable Biometrics: A review. *IEEE Signal Processing Magazine* 32, 5 (2015), 54–65. https://doi.org/10.1109/MSP.2015.2434151
33. Karthik Nandakumar and Anil K. Jain. 2015. Biometric Template Protection: Bridging the performance gap between theory and practice. *IEEE Signal Processing Magazine* 32, 5 (2015), 88–100. https://doi.org/10.1109/MSP.2015.2427849
34. Christian Rathgeb and Andreas Uhl. 2011. A survey on biometric cryptosystems and cancelable biometrics. *EURASIP Journal on Information Security* 2011, 1 (2011), 3. https://doi.org/10.1186/1687-417X-2011-3
35. Juan E. Tapia, Claudio A. Perez, and Kevin W. Bowyer. 2016. Gender Classification From the Same Iris Code Used for Recognition. *IEEE Transactions on Information Forensics and Security* 11, 8 (2016), 1760–1770. https://doi.org/10.1109/TIFS.2016.2550418
36. Pietro Melzi, Hatef Otroshi Shahreza, Christian Rathgeb, Ruben Tolosana, Ruben Vera-Rodriguez, Julian Fierrez, Sébastien Marcel, and Christoph Busch. 2025. Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement. *IEEE Access* 13 (2025), 128420–128431. https://doi.org/10.1109/ACCESS.2025.3590989
37. Sanjoy Dasgupta and Anupam Gupta. 2003. An elementary proof of a theorem of Johnson and Lindenstrauss. *Random Structures & Algorithms* 22, 1 (2003), 60–65. https://doi.org/10.1002/rsa.10073
38. Moses S. Charikar. 2002. Similarity estimation techniques from rounding algorithms. In *Proceedings of the 34th Annual ACM Symposium on Theory of Computing (STOC)*. Association for Computing Machinery, 380–388. https://doi.org/10.1145/509907.509965
39. Ari Juels and Martin Wattenberg. 1999. A fuzzy commitment scheme. In *Proceedings of the 6th ACM Conference on Computer and Communications Security (CCS)*. Association for Computing Machinery, 28–36. https://doi.org/10.1145/319709.319714
40. Antitza Dantcheva, Petros Elia, and Arun Ross. 2016. What Else Does Your Biometric Data Reveal? A Survey on Soft Biometrics. *IEEE Transactions on Information Forensics and Security* 11, 3 (2016), 441–467. https://doi.org/10.1109/TIFS.2015.2480381
41. Philipp Terhörst, Naser Damer, Florian Kirchbuchner, and Arjan Kuijper. 2019. Suppressing Gender and Age in Face Templates Using Incremental Variable Elimination. In *2019 International Conference on Biometrics (ICB)*. 1–8. https://doi.org/10.1109/ICB45273.2019.8987331
42. Hatef Otroshi Shahreza, Pietro Melzi, Dailé Osorio-Roig, Christian Rathgeb, Christoph Busch, Sébastien Marcel, Ruben Tolosana, and Ruben Vera-Rodriguez. 2023. Benchmarking of Cancelable Biometrics for Deep Templates. arXiv preprint arXiv:2302.13286. https://doi.org/10.48550/arXiv.2302.13286
43. Andreas Nautsch, Abelino Jiménez, Amos Treiber, Jascha Kolberg, Catherine Jasserand, et al. (23 authors). 2019. Preserving privacy in speaker and speech characterisation. *Computer Speech & Language* 58 (2019), 441–480. https://doi.org/10.1016/j.csl.2019.06.001
44. ISO/IEC. 2022. Information security, cybersecurity and privacy protection — Biometric information protection. International Standard ISO/IEC 24745:2022, 2nd edition, ISO/IEC JTC 1/SC 27. https://www.iso.org/standard/75302.html Accessed: 2026-11-28.
45. ISO/IEC. 2018. Performance testing of biometric template protection schemes. International Standard ISO/IEC 30136:2018, 1st edition, ISO/IEC JTC 1/SC 37; under revision as ISO/IEC DIS 30136. https://www.iso.org/standard/53256.html Accessed: 2026-11-28.
46. Geoffrey Brookshire, Jake Kasper, Nicholas M. Blauch, Yunan Charles Wu, Ryan Glatt, David A. Merrill, Spencer Gerrol, Keith J. Yoder, Colin Quirk, and Ché Lucero. 2024. Data leakage in deep learning studies of translational EEG. *Frontiers in Neuroscience* 18 (2024), 1373515. https://doi.org/10.3389/fnins.2024.1373515
47. Sohrab Saeb, Luca Lonini, Arun Jayaraman, David C. Mohr, and Konrad P. Kording. 2017. The need to approximate the use-case in clinical machine learning. *GigaScience* 6, 5 (2017), 1–9. https://doi.org/10.1093/gigascience/gix019
48. Sayash Kapoor and Arvind Narayanan. 2023. Leakage and the reproducibility crisis in machine-learning-based science. *Patterns* 4, 9 (2023), 100804. https://doi.org/10.1016/j.patter.2023.100804
49. Gaël Varoquaux. 2018. Cross-validation failure: Small sample sizes lead to large error bars. *NeuroImage* 180 (2018), 68–77. https://doi.org/10.1016/j.neuroimage.2017.06.061
50. Ruud M. Bolle, Nalini K. Ratha, and Sharath Pankanti. 2004. Error analysis of pattern recognition systems—the subsets bootstrap. *Computer Vision and Image Understanding* 93, 1 (2004), 1–33. https://doi.org/10.1016/j.cviu.2003.08.002
51. Etienne Combrisson and Karim Jerbi. 2015. Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy. *Journal of Neuroscience Methods* 250 (2015), 126–136. https://doi.org/10.1016/j.jneumeth.2015.01.010
52. Yoav Benjamini and Yosef Hochberg. 1995. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. *Journal of the Royal Statistical Society: Series B (Methodological)* 57, 1 (1995), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
53. Alvin Martin, George Doddington, Terri Kamm, Mark Ordowski, and Mark Przybocki. 1997. The DET curve in assessment of detection task performance. In *Proceedings of the 5th European Conference on Speech Communication and Technology (Eurospeech 1997)*. 1895–1898. https://doi.org/10.21437/Eurospeech.1997-504
54. Mainak Jas, Denis A. Engemann, Yousra Bekhti, Federico Raimondo, and Alexandre Gramfort. 2017. Autoreject: Automated artifact rejection for MEG and EEG data. *NeuroImage* 159 (2017), 417–429. https://doi.org/10.1016/j.neuroimage.2017.06.030
55. Alexandre Gramfort, Martin Luessi, Eric Larson, Denis A. Engemann, Daniel Strohmeier, Christian Brodbeck, Roman Goj, Mainak Jas, Teon Brooks, Lauri Parkkonen, and Matti Hämäläinen. 2013. MEG and EEG data analysis with MNE-Python. *Frontiers in Neuroscience* 7 (2013), 267. https://doi.org/10.3389/fnins.2013.00267
56. MNE-Python. 2026. MNE-Python, release 1.13.2. Software, Zenodo (concept DOI shown; replace with the version-specific DOI). https://doi.org/10.5281/zenodo.592483 Accessed: 2026-11-28.
57. Stefan Appelhoff, Matthew Sanderson, Teon Brooks, Marijn van Vliet, Romain Quentin, et al. (16 authors). 2019. MNE-BIDS: Organizing electrophysiological data into the BIDS format and facilitating their analysis. *Journal of Open Source Software* 4, 44 (2019), 1896. https://doi.org/10.21105/joss.01896
58. Cyril R. Pernet, Stefan Appelhoff, Krzysztof J. Gorgolewski, Guillaume Flandin, Christophe Phillips, Arnaud Delorme, and Robert Oostenveld. 2019. EEG-BIDS, an extension to the brain imaging data structure for electroencephalography. *Scientific Data* 6 (2019), 103. https://doi.org/10.1038/s41597-019-0104-8
59. Christopher J. Markiewicz, Krzysztof J. Gorgolewski, Franklin Feingold, Ross Blair, Yaroslav O. Halchenko, et al. (12 authors). 2021. The OpenNeuro resource for sharing of neuroscience data. *eLife* 10 (2021), e71774. https://doi.org/10.7554/eLife.71774
60. Yaroslav Halchenko, Kyle Meyer, Benjamin Poldrack, Debanjum Solanky, Adina Wagner, et al. (31 authors). 2021. DataLad: distributed system for joint management of code, data, and their relationship. *Journal of Open Source Software* 6, 63 (2021), 3262. https://doi.org/10.21105/joss.03262
61. Fabian Pedregosa, Gaël Varoquaux, Alexandre Gramfort, Vincent Michel, Bertrand Thirion, et al. (16 authors). 2011. Scikit-learn: Machine Learning in Python. *Journal of Machine Learning Research* 12, 85 (2011), 2825–2830. https://www.jmlr.org/papers/v12/pedregosa11a.html
62. Edmund Wascher, Daniel Schneider, Patrick D. Gajewski, and Stephan Getzmann. 2025. Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up. Dataset, OpenNeuro, ds005385, version 1.0.3. https://doi.org/10.18112/openneuro.ds005385.v1.0.3 CC0. Accessed: 2026-11-28.
63. Stephan Getzmann, Patrick D. Gajewski, Daniel Schneider, and Edmund Wascher. 2024. Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up. *Scientific Data* 11, 1 (2024), 988. https://doi.org/10.1038/s41597-024-03797-w
64. A. Babayan, M. Erbey, D. Kumral, et al. 2019. A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults. *Scientific Data* 6 (2019), 180308. https://doi.org/10.1038/sdata.2018.308 *(complete the author list before submission)*
65. LEMON. [n. d.]. MPI Leipzig Mind-Brain-Body Dataset — LEMON. Dataset, FCP-INDI, distributed via NITRC and AWS S3; PDDL 1.0. https://doi.org/10.15387/fcp_indi.mpi_lemon Accessed: 2026-11-28.
66. Christoffer Hatlestad-Hall, Trine Waage Rygvold, and Stein Andersson. 2022. BIDS-structured resting-state electroencephalography (EEG) data extracted from an experimental paradigm. *Data in Brief* 45 (2022), 108647. https://doi.org/10.1016/j.dib.2022.108647
67. Yulin Wang, Wei Duan, Debo Dong, Lihong Ding, and Xu Lei. 2022. A test-retest resting, and cognitive state EEG dataset during multiple subject-driven states. *Scientific Data* 9, 1 (2022). https://doi.org/10.1038/s41597-022-01607-9
68. Chuqin Xiang, Xinrui Fan, Duo Bai, Ke Lv, and Xu Lei. 2024. A resting-state EEG dataset for sleep deprivation. *Scientific Data* 11, 1 (2024). https://doi.org/10.1038/s41597-024-03268-2
69. Hanneke van Dijk, Guido van Wingen, Damiaan Denys, Sebastian Olbrich, Rosalinde van Ruth, and Martijn Arns. 2022. The two decades brainclinics research archive for insights in neurophysiology (TDBRAIN) database. *Scientific Data* 9, 1 (2022). https://doi.org/10.1038/s41597-022-01409-z
70. Tzvetan Popov, Marius Tröndle, Zofia Barańczuk-Turska, Christian Pfeiffer, Stefan Haufe, and Nicolas Langer. 2023. Test-retest reliability of resting-state EEG in young and older adults. *Psychophysiology* 60, 7 (2023). https://doi.org/10.1111/psyp.14268

**IEEE-style list** (as IEEEtran.bst v1.14 would render this `.bib`: no `doi` field, so the DOI appears as "[Online]. Available:"; full journal names because IEEEabrv is not used; more than six authors shortened to "et al." here, while the compiled list follows the style's own author limit; final numbering follows citation order).

1. Y. Höller and A. Uhl, "Do EEG-biometric templates threaten user privacy?" in *Proc. 6th ACM Workshop on Information Hiding and Multimedia Security (IH&MMSec '18)*, Innsbruck, Austria: Association for Computing Machinery, 2018, pp. 31–42. [Online]. Available: https://doi.org/10.1145/3206004.3206006
2. Y. Höller, A. C. Bathke, and A. Uhl, "Age, sex, and pathology effects on stability of electroencephalographic biometric features based on measures of interaction," *IEEE Transactions on Information Forensics and Security*, vol. 14, no. 2, pp. 459–471, 2019. [Online]. Available: https://doi.org/10.1109/TIFS.2018.2854728
3. Y. Höller, A. C. Bathke, and A. Uhl, "Stability of EEG-biometrics: The role of artifacts in within vs. cross session authentication," *IET Biometrics*, vol. 2026, no. 1, p. 5158377, 2026. [Online]. Available: https://doi.org/10.1049/bme2/5158377
4. R. Matovu and A. Serwadda, "Your substance abuse disorder is an open secret! Gleaning sensitive personal information from templates in an EEG-based authentication system," in *2016 IEEE 8th International Conference on Biometrics Theory, Applications and Systems (BTAS)*, 2016, pp. 1–7. [Online]. Available: https://doi.org/10.1109/BTAS.2016.7791210
5. P. Campisi and D. La Rocca, "Brain waves for automatic biometric-based user recognition," *IEEE Transactions on Information Forensics and Security*, vol. 9, no. 5, pp. 782–800, 2014. [Online]. Available: https://doi.org/10.1109/TIFS.2014.2308640
6. Q. Gui, M. V. Ruiz-Blondet, S. Laszlo, and Z. Jin, "A survey on brain biometrics," *ACM Computing Surveys*, vol. 51, no. 6, pp. 1–38, 2019. [Online]. Available: https://doi.org/10.1145/3230632
7. E. Maiorana, D. La Rocca, and P. Campisi, "On the permanence of EEG signals for biometric recognition," *IEEE Transactions on Information Forensics and Security*, vol. 11, no. 1, pp. 163–175, 2016. [Online]. Available: https://doi.org/10.1109/TIFS.2015.2481870
8. E. Maiorana and P. Campisi, "Longitudinal evaluation of EEG-based biometric recognition," *IEEE Transactions on Information Forensics and Security*, vol. 13, no. 5, pp. 1123–1138, 2018. [Online]. Available: https://doi.org/10.1109/TIFS.2017.2778010
9. M. Fallahi, P. Arias Cabarcos, and T. Strufe, "Advancing brainwave-based biometrics: A large-scale, multi-session evaluation," *IEEE Transactions on Biometrics, Behavior, and Identity Science*, vol. 8, no. 3, pp. 445–460, 2026. [Online]. Available: https://doi.org/10.1109/TBIOM.2026.3666044
10. M. Wang, S. Wang, and J. Hu, "Cancellable template design for privacy-preserving EEG biometric authentication systems," *IEEE Transactions on Information Forensics and Security*, vol. 17, pp. 3350–3364, 2022. [Online]. Available: https://doi.org/10.1109/TIFS.2022.3204222
11. D. La Rocca *et al.*, "Human brain distinctiveness based on EEG spectral coherence connectivity," *IEEE Transactions on Biomedical Engineering*, vol. 61, no. 9, pp. 2406–2412, 2014. [Online]. Available: https://doi.org/10.1109/TBME.2014.2317881
12. G. Huang *et al.*, "M3CV: A multi-subject, multi-session, and multi-task database for EEG-based biometrics challenge," *NeuroImage*, vol. 264, p. 119666, 2022. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2022.119666
13. M. J. A. M. van Putten, S. Olbrich, and M. Arns, "Predicting sex from brain rhythms with deep learning," *Scientific Reports*, vol. 8, no. 1, p. 3069, 2018. [Online]. Available: https://doi.org/10.1038/s41598-018-21495-7
14. T. Jochmann, M. S. Seibel, E. Jochmann, S. Khan, M. S. Hämäläinen, and J. Haueisen, "Sex-related patterns in the electroencephalogram and their relevance in machine learning classifiers," *Human Brain Mapping*, vol. 44, no. 14, pp. 4848–4858, 2023. [Online]. Available: https://doi.org/10.1002/hbm.26417
15. M. Khayretdinova *et al.*, "Prediction of brain sex from EEG: using large-scale heterogeneous dataset for developing a highly accurate and interpretable ML model," *NeuroImage*, vol. 285, p. 120495, 2024. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2023.120495
16. P. Bomatter, J. Paillard, P. Garces, J. Hipp, and D.-A. Engemann, "Machine learning of brain-specific biomarkers from EEG," *eBioMedicine*, vol. 106, p. 105259, 2024. [Online]. Available: https://doi.org/10.1016/j.ebiom.2024.105259
17. D. A. Engemann *et al.*, "A reusable benchmark of brain-age prediction from M/EEG resting-state signals," *NeuroImage*, vol. 262, p. 119521, 2022. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2022.119521
18. O. Al Zoubi *et al.*, "Predicting age from brain EEG signals—A machine learning approach," *Frontiers in Aging Neuroscience*, vol. 10, p. 184, 2018. [Online]. Available: https://doi.org/10.3389/fnagi.2018.00184
19. M. Tröndle, T. Popov, A. Pedroni, C. Pfeiffer, Z. Barańczuk-Turska, and N. Langer, "Decomposing age effects in EEG alpha power," *Cortex*, vol. 161, pp. 116–144, 2023. [Online]. Available: https://doi.org/10.1016/j.cortex.2023.02.002
20. A. Merkin *et al.*, "Do age-related differences in aperiodic neural activity explain differences in resting EEG alpha?" *Neurobiology of Aging*, vol. 121, pp. 78–87, 2023. [Online]. Available: https://doi.org/10.1016/j.neurobiolaging.2022.09.003
21. E. Cesnaite *et al.*, "Alterations in rhythmic and non-rhythmic resting-state EEG activity and their link to cognition in older age," *NeuroImage*, vol. 268, p. 119810, 2023. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2022.119810
22. B. Scally, M. R. Burke, D. Bunce, and J.-F. Delvenne, "Resting-state EEG power and connectivity are associated with alpha peak frequency slowing in healthy aging," *Neurobiology of Aging*, vol. 71, pp. 149–155, 2018. [Online]. Available: https://doi.org/10.1016/j.neurobiolaging.2018.07.004
23. R. J. Barry and F. M. De Blasio, "EEG differences between eyes-closed and eyes-open resting remain in healthy ageing," *Biological Psychology*, vol. 129, pp. 293–304, 2017. [Online]. Available: https://doi.org/10.1016/j.biopsycho.2017.09.010
24. N. K. Ratha, J. H. Connell, and R. M. Bolle, "Enhancing security and privacy in biometrics-based authentication systems," *IBM Systems Journal*, vol. 40, no. 3, pp. 614–634, 2001. [Online]. Available: https://doi.org/10.1147/sj.403.0614
25. A. B. J. Teoh, D. C. L. Ngo, and A. Goh, "Biohashing: two factor authentication featuring fingerprint data and tokenised random number," *Pattern Recognition*, vol. 37, no. 11, pp. 2245–2255, 2004. [Online]. Available: https://doi.org/10.1016/j.patcog.2004.04.011
26. A. B. J. Teoh, A. Goh, and D. C. L. Ngo, "Random multispace quantization as an analytic mechanism for BioHashing of biometric and random identity inputs," *IEEE Transactions on Pattern Analysis and Machine Intelligence*, vol. 28, no. 12, pp. 1892–1901, 2006. [Online]. Available: https://doi.org/10.1109/TPAMI.2006.250
27. A. Kong, K.-H. Cheung, D. Zhang, M. Kamel, and J. You, "An analysis of BioHashing and its variants," *Pattern Recognition*, vol. 39, no. 7, pp. 1359–1368, 2006. [Online]. Available: https://doi.org/10.1016/j.patcog.2005.10.025
28. A. Lumini and L. Nanni, "An improved BioHashing for human authentication," *Pattern Recognition*, vol. 40, no. 3, pp. 1057–1065, 2007. [Online]. Available: https://doi.org/10.1016/j.patcog.2006.05.030
29. A. B. J. Teoh, Y. W. Kuan, and S. Lee, "Cancellable biometrics and annotations on BioHash," *Pattern Recognition*, vol. 41, no. 6, pp. 2034–2044, 2008. [Online]. Available: https://doi.org/10.1016/j.patcog.2007.12.002
30. P. Lacharme, E. Cherrier, and C. Rosenberger, "Preimage attack on BioHashing," in *Proc. 10th International Conference on Security and Cryptography (SECRYPT)*. SciTePress, 2013, pp. 363–370. [Online]. Available: https://doi.org/10.5220/0004524103630370
31. M. Gomez-Barrero, J. Galbally, C. Rathgeb, and C. Busch, "General framework to evaluate unlinkability in biometric template protection systems," *IEEE Transactions on Information Forensics and Security*, vol. 13, no. 6, pp. 1406–1420, 2018. [Online]. Available: https://doi.org/10.1109/TIFS.2017.2788000
32. V. M. Patel, N. K. Ratha, and R. Chellappa, "Cancelable biometrics: A review," *IEEE Signal Processing Magazine*, vol. 32, no. 5, pp. 54–65, 2015. [Online]. Available: https://doi.org/10.1109/MSP.2015.2434151
33. K. Nandakumar and A. K. Jain, "Biometric template protection: Bridging the performance gap between theory and practice," *IEEE Signal Processing Magazine*, vol. 32, no. 5, pp. 88–100, 2015. [Online]. Available: https://doi.org/10.1109/MSP.2015.2427849
34. C. Rathgeb and A. Uhl, "A survey on biometric cryptosystems and cancelable biometrics," *EURASIP Journal on Information Security*, vol. 2011, no. 1, p. 3, 2011. [Online]. Available: https://doi.org/10.1186/1687-417X-2011-3
35. J. E. Tapia, C. A. Perez, and K. W. Bowyer, "Gender classification from the same iris code used for recognition," *IEEE Transactions on Information Forensics and Security*, vol. 11, no. 8, pp. 1760–1770, 2016. [Online]. Available: https://doi.org/10.1109/TIFS.2016.2550418
36. P. Melzi *et al.*, "Cancelable face biometrics with soft-biometric privacy enhancement," *IEEE Access*, vol. 13, pp. 128420–128431, 2025. [Online]. Available: https://doi.org/10.1109/ACCESS.2025.3590989
37. S. Dasgupta and A. Gupta, "An elementary proof of a theorem of Johnson and Lindenstrauss," *Random Structures & Algorithms*, vol. 22, no. 1, pp. 60–65, 2003. [Online]. Available: https://doi.org/10.1002/rsa.10073
38. M. S. Charikar, "Similarity estimation techniques from rounding algorithms," in *Proc. 34th Annual ACM Symposium on Theory of Computing (STOC)*. Association for Computing Machinery, 2002, pp. 380–388. [Online]. Available: https://doi.org/10.1145/509907.509965
39. A. Juels and M. Wattenberg, "A fuzzy commitment scheme," in *Proc. 6th ACM Conference on Computer and Communications Security (CCS)*. Association for Computing Machinery, 1999, pp. 28–36. [Online]. Available: https://doi.org/10.1145/319709.319714
40. A. Dantcheva, P. Elia, and A. Ross, "What else does your biometric data reveal? A survey on soft biometrics," *IEEE Transactions on Information Forensics and Security*, vol. 11, no. 3, pp. 441–467, 2016. [Online]. Available: https://doi.org/10.1109/TIFS.2015.2480381
41. P. Terhörst, N. Damer, F. Kirchbuchner, and A. Kuijper, "Suppressing gender and age in face templates using incremental variable elimination," in *2019 International Conference on Biometrics (ICB)*, 2019, pp. 1–8. [Online]. Available: https://doi.org/10.1109/ICB45273.2019.8987331
42. H. Otroshi Shahreza *et al.*, "Benchmarking of cancelable biometrics for deep templates," arXiv preprint arXiv:2302.13286, 2023. [Online]. Available: https://doi.org/10.48550/arXiv.2302.13286
43. A. Nautsch *et al.*, "Preserving privacy in speaker and speech characterisation," *Computer Speech & Language*, vol. 58, pp. 441–480, 2019. [Online]. Available: https://doi.org/10.1016/j.csl.2019.06.001
44. ISO/IEC, "Information security, cybersecurity and privacy protection — Biometric information protection," International Standard ISO/IEC 24745:2022, 2nd edition, ISO/IEC JTC 1/SC 27, 2022, accessed: 2026-11-28. [Online]. Available: https://www.iso.org/standard/75302.html
45. ISO/IEC, "Performance testing of biometric template protection schemes," International Standard ISO/IEC 30136:2018, 1st edition, ISO/IEC JTC 1/SC 37, 2018, accessed: 2026-11-28. [Online]. Available: https://www.iso.org/standard/53256.html
46. G. Brookshire *et al.*, "Data leakage in deep learning studies of translational EEG," *Frontiers in Neuroscience*, vol. 18, p. 1373515, 2024. [Online]. Available: https://doi.org/10.3389/fnins.2024.1373515
47. S. Saeb, L. Lonini, A. Jayaraman, D. C. Mohr, and K. P. Kording, "The need to approximate the use-case in clinical machine learning," *GigaScience*, vol. 6, no. 5, pp. 1–9, 2017. [Online]. Available: https://doi.org/10.1093/gigascience/gix019
48. S. Kapoor and A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science," *Patterns*, vol. 4, no. 9, p. 100804, 2023. [Online]. Available: https://doi.org/10.1016/j.patter.2023.100804
49. G. Varoquaux, "Cross-validation failure: Small sample sizes lead to large error bars," *NeuroImage*, vol. 180, pp. 68–77, 2018. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2017.06.061
50. R. M. Bolle, N. K. Ratha, and S. Pankanti, "Error analysis of pattern recognition systems—the subsets bootstrap," *Computer Vision and Image Understanding*, vol. 93, no. 1, pp. 1–33, 2004. [Online]. Available: https://doi.org/10.1016/j.cviu.2003.08.002
51. E. Combrisson and K. Jerbi, "Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy," *Journal of Neuroscience Methods*, vol. 250, pp. 126–136, 2015. [Online]. Available: https://doi.org/10.1016/j.jneumeth.2015.01.010
52. Y. Benjamini and Y. Hochberg, "Controlling the false discovery rate: A practical and powerful approach to multiple testing," *Journal of the Royal Statistical Society: Series B (Methodological)*, vol. 57, no. 1, pp. 289–300, 1995. [Online]. Available: https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
53. A. Martin, G. Doddington, T. Kamm, M. Ordowski, and M. Przybocki, "The DET curve in assessment of detection task performance," in *Proc. 5th European Conference on Speech Communication and Technology (Eurospeech 1997)*, 1997, pp. 1895–1898. [Online]. Available: https://doi.org/10.21437/Eurospeech.1997-504
54. M. Jas, D. A. Engemann, Y. Bekhti, F. Raimondo, and A. Gramfort, "Autoreject: Automated artifact rejection for MEG and EEG data," *NeuroImage*, vol. 159, pp. 417–429, 2017. [Online]. Available: https://doi.org/10.1016/j.neuroimage.2017.06.030
55. A. Gramfort *et al.*, "MEG and EEG data analysis with MNE-Python," *Frontiers in Neuroscience*, vol. 7, p. 267, 2013. [Online]. Available: https://doi.org/10.3389/fnins.2013.00267
56. "MNE-Python, release 1.13.2," Software, Zenodo (concept DOI; replace with version DOI), 2026, accessed: 2026-11-28. [Online]. Available: https://doi.org/10.5281/zenodo.592483
57. S. Appelhoff *et al.*, "MNE-BIDS: Organizing electrophysiological data into the BIDS format and facilitating their analysis," *Journal of Open Source Software*, vol. 4, no. 44, p. 1896, 2019. [Online]. Available: https://doi.org/10.21105/joss.01896
58. C. R. Pernet *et al.*, "EEG-BIDS, an extension to the brain imaging data structure for electroencephalography," *Scientific Data*, vol. 6, p. 103, 2019. [Online]. Available: https://doi.org/10.1038/s41597-019-0104-8
59. C. J. Markiewicz *et al.*, "The OpenNeuro resource for sharing of neuroscience data," *eLife*, vol. 10, p. e71774, 2021. [Online]. Available: https://doi.org/10.7554/eLife.71774
60. Y. Halchenko *et al.*, "DataLad: distributed system for joint management of code, data, and their relationship," *Journal of Open Source Software*, vol. 6, no. 63, p. 3262, 2021. [Online]. Available: https://doi.org/10.21105/joss.03262
61. F. Pedregosa *et al.*, "Scikit-learn: Machine learning in Python," *Journal of Machine Learning Research*, vol. 12, no. 85, pp. 2825–2830, 2011. [Online]. Available: https://www.jmlr.org/papers/v12/pedregosa11a.html
62. E. Wascher, D. Schneider, P. D. Gajewski, and S. Getzmann, "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up," Dataset, OpenNeuro, ds005385, version 1.0.3, 2025, CC0. Accessed: 2026-11-28. [Online]. Available: https://doi.org/10.18112/openneuro.ds005385.v1.0.3
63. S. Getzmann, P. D. Gajewski, D. Schneider, and E. Wascher, "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up," *Scientific Data*, vol. 11, no. 1, p. 988, 2024. [Online]. Available: https://doi.org/10.1038/s41597-024-03797-w
64. A. Babayan *et al.*, "A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults," *Scientific Data*, vol. 6, p. 180308, 2019. [Online]. Available: https://doi.org/10.1038/sdata.2018.308
65. "MPI Leipzig Mind-Brain-Body Dataset — LEMON," Dataset, FCP-INDI, distributed via NITRC and AWS S3; PDDL 1.0, accessed: 2026-11-28. [Online]. Available: https://doi.org/10.15387/fcp_indi.mpi_lemon
66. C. Hatlestad-Hall, T. W. Rygvold, and S. Andersson, "BIDS-structured resting-state electroencephalography (EEG) data extracted from an experimental paradigm," *Data in Brief*, vol. 45, p. 108647, 2022. [Online]. Available: https://doi.org/10.1016/j.dib.2022.108647
67. Y. Wang, W. Duan, D. Dong, L. Ding, and X. Lei, "A test-retest resting, and cognitive state EEG dataset during multiple subject-driven states," *Scientific Data*, vol. 9, no. 1, 2022. [Online]. Available: https://doi.org/10.1038/s41597-022-01607-9
68. C. Xiang, X. Fan, D. Bai, K. Lv, and X. Lei, "A resting-state EEG dataset for sleep deprivation," *Scientific Data*, vol. 11, no. 1, 2024. [Online]. Available: https://doi.org/10.1038/s41597-024-03268-2
69. H. van Dijk, G. van Wingen, D. Denys, S. Olbrich, R. van Ruth, and M. Arns, "The two decades brainclinics research archive for insights in neurophysiology (TDBRAIN) database," *Scientific Data*, vol. 9, no. 1, 2022. [Online]. Available: https://doi.org/10.1038/s41597-022-01409-z
70. T. Popov, M. Tröndle, Z. Barańczuk-Turska, C. Pfeiffer, S. Haufe, and N. Langer, "Test-retest reliability of resting-state EEG in young and older adults," *Psychophysiology*, vol. 60, no. 7, 2023. [Online]. Available: https://doi.org/10.1111/psyp.14268

**Content verified, metadata incomplete in the notes (not core; complete before citing).**

| Reference | What is missing | Label | DOI / link |
|---|---|---|---|
| Park, Lee, Kwon & Jeong 2026, Front Aging Neurosci (Dortmund alpha) | full given names, volume, article number; not audited | VERIFIED content | [10.3389/fnagi.2026.1869339](https://doi.org/10.3389/fnagi.2026.1869339) |
| Yang et al. 2025, Brain Sci 15(6):546 (Dortmund alpha/fatigue) | full author list | VERIFIED abstract | [10.3390/brainsci15060546](https://doi.org/10.3390/brainsci15060546) |
| Donoghue et al. 2020, Nat Neurosci 23(12):1655–1665 | full author list | VERIFIED abstract | [10.1038/s41593-020-00744-x](https://doi.org/10.1038/s41593-020-00744-x) |
| Klimesch 1999, Brain Res Rev 29(2–3):169–195 | given name | VERIFIED abstract | [10.1016/s0165-0173(98)00056-3](https://doi.org/10.1016/s0165-0173(98)00056-3) |
| Leroy et al. 2025; Montemurro et al. 2024; Smith et al. 2023 | full author lists, article numbers | VERIFIED abstracts | [10.3389/fnagi.2025.1540040](https://doi.org/10.3389/fnagi.2025.1540040); [10.1038/s41598-024-66049-2](https://doi.org/10.1038/s41598-024-66049-2); [10.1016/j.neurobiolaging.2023.06.004](https://doi.org/10.1016/j.neurobiolaging.2023.06.004) |
| Bučková et al. 2020; Tveter et al. 2024; Hagemann et al. 2008 | given names / volume | VERIFIED | [10.3389/fnins.2020.589303](https://doi.org/10.3389/fnins.2020.589303); [10.1186/s40708-024-00239-6](https://doi.org/10.1186/s40708-024-00239-6); [10.1016/j.clinph.2008.02.010](https://doi.org/10.1016/j.clinph.2008.02.010) |
| Gemein et al. 2024; Khayretdinova et al. 2022; Kounios et al. 2024; Hu et al. 2025 | full author lists | VERIFIED abstracts | [10.1162/imag_a_00210](https://doi.org/10.1162/imag_a_00210); [10.3389/fnagi.2022.1019869](https://doi.org/10.3389/fnagi.2022.1019869); [10.3389/fnrgo.2024.1340732](https://doi.org/10.3389/fnrgo.2024.1340732); [10.3389/fnagi.2025.1559067](https://doi.org/10.3389/fnagi.2025.1559067) |
| Plucińska et al. 2023; Chan et al. 2018; de Ataide et al. 2026; Zhang et al. 2021 (Brain Sci); Näpflin et al. 2007 | full author lists | VERIFIED abstracts | [10.3390/s23042057](https://doi.org/10.3390/s23042057); [10.3389/fninf.2018.00066](https://doi.org/10.3389/fninf.2018.00066); [10.3390/s26134045](https://doi.org/10.3390/s26134045); [10.3390/brainsci11101266](https://doi.org/10.3390/brainsci11101266); [10.1016/j.clinph.2007.07.022](https://doi.org/10.1016/j.clinph.2007.07.022) |
| Metzen et al. 2022; Xu et al. 2025 (Dortmund-related) | full author lists, volume/pages | VERIFIED abstracts | [10.1007/s00429-021-02399-1](https://doi.org/10.1007/s00429-021-02399-1); [10.1007/s11357-025-02042-5](https://doi.org/10.1007/s11357-025-02042-5) |
| Roy et al. 2019; Varma & Simon 2006; Poldrack, Huckins & Varoquaux 2020; Welch 1967; Kane et al. 2017 (has a corrigendum) | given names / full author lists | identity VERIFIED (audit) | [10.1088/1741-2552/ab260c](https://doi.org/10.1088/1741-2552/ab260c); [10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91); [10.1001/jamapsychiatry.2019.3671](https://doi.org/10.1001/jamapsychiatry.2019.3671); [10.1109/TAU.1967.1161901](https://doi.org/10.1109/TAU.1967.1161901); [10.1016/j.cnp.2017.07.002](https://doi.org/10.1016/j.cnp.2017.07.002) |
| Ojala & Garriga 2010, JMLR 11(62):1833–1863 | title not captured in the notes; no DOI | VERIFIED page | [JMLR ojala10a](https://www.jmlr.org/papers/v11/ojala10a.html) |
| ISO/IEC 19795-1:2021 | exact title | scope VERIFIED | [iso.org 73515](https://www.iso.org/standard/73515.html) |
| Rygvold et al. 2021, Eur J Neurosci 53(4):1072–1085 (required by SRM README) | not audited | DOI from README | [10.1111/ejn.14964](https://doi.org/10.1111/ejn.14964) |

**Unverified references — never in the core set.**

| Reference | Why unverified | Label | Link |
|---|---|---|---|
| "Investigating Data Protection Mechanisms for EEG Biometric Authentication", IEEE BigData 2024 | title from OpenAlex only; not opened; may be directly relevant | UNVERIFIED | doi 10.1109/bigdata62323.2024.10826073 |
| PolyCosGraph (TDSC 2022); Wang et al. 2024 (TIFS); Jalaly Bidgoly et al. 2022 (Sci Rep) | abstracts seen; DOIs from OpenAlex only, not audited | PLAUSIBLE | 10.1109/tdsc.2022.3218782; 10.1109/tifs.2024.3369405; 10.1038/s41598-022-06527-7 |
| Chaurasia et al. 2024 (NeuroIDBench); Fallahi, Strufe & Arias-Cabarcos 2023 (BrainNet, PerCom) | snippets / Crossref metadata only | PLAUSIBLE | [10.1016/j.jisa.2024.103832](https://doi.org/10.1016/j.jisa.2024.103832); 10.1109/percom56429.2023.10099367 |
| NeuroPriv 2026; Meng et al. 2023 and 2024; Jaberi et al. 2025; Fidas et al. 2023; Yang et al. 2017 (THMS) | abstracts only; no DOIs | VERIFIED abstract, reference UNVERIFIED | Consensus records in Workstream 2 |
| Azami et al. 2025 (Dortmund brain age) | conference abstract; no DOI; implausibly low MAE | VERIFIED abstract, not a full paper | [Consensus record](https://consensus.app/papers/details/w:1c209b9b-c367-461f-9b49-48ee7d6ad96f/?utm_source=claude_desktop) |
| Fan 2021; Monsy & Vinod 2020; Vaezi 2026; Valizadeh 2019; Demuru 2020; Fraschini 2019; Wang et al. 2019 (GCNN); Zhang S. et al. 2021 (CIN) | no DOIs retrieved | VERIFIED abstracts, reference UNVERIFIED | Consensus records in Workstream 2 |
| Fraschini et al. 2015 (IEEE SPL, EER 0.044) | snippet only; title and DOI not confirmed | UNVERIFIED | — |
| Das 2016; Wu 2018; Debie 2021; Maiorana 2021 | known only from Fallahi's Table X | PLAUSIBLE | [Fallahi arXiv v3](https://arxiv.org/html/2501.17866v3) |
| Four 2026 cross-session papers (Sensors ×3, Sci Rep) | titles and authors not retrieved | PLAUSIBLE | DOIs in Workstream 2 (b) |
| Ros et al. 2025 (GEDAI); Truong et al. 2021; TEMPER; Fallahi et al. 2025 (BioQuake); Otroshi Shahreza 2023 maximal leakage; MLP-Hash; IoM; Paul et al.; Shi et al.; Li 2019; Li et al. 2013 | preprints or abstract-only records not audited | VERIFIED abstract / preprint | arXiv / bioRxiv links in Workstream 2 |
| Osorio-Roig 2022 and 2023; Mirjalili & Ross 2017; Othman & Ross 2015; SensitiveNets; PrivacyNet; Yalavarthi 2024; Verheyen 2026; Garofalo 2020; Gomez-Barrero 2016; Abdullahi 2023; Bernal-Romero 2023; Belguechi 2025; Dong 2019/2024; Yang 2021 (ARM); Krivokuća 2019; Krivokuća Hahn & Marcel 2022; Jain, Nandakumar & Nagar 2008; Nanni & Lumini 2006 | abstracts seen; bibliographic records not audited | VERIFIED abstract, reference UNVERIFIED | Consensus / arXiv links in Workstream 2 |
| Kuehlkamp, Becker & Bowyer 2017; Maiorana, La Rocca & Campisi 2015; Damaševičius 2018; Teoh & Yuang 2007 | search summaries only | PLAUSIBLE | Workstream 2 (d), (e) |
| Johnson & Lindenstrauss 1984; Topcu et al. 2016; Arriaga & Vempala; Cho & Saul; Holm 1979; Cawley & Talbot 2010 | not looked up or not opened | UNVERIFIED | — |
| Poh 2007; Li 2009; Del Pup 2025; Aggul 2026; Ugail 2026; Geethapriya 2026; Shackman 2010; Groppe 2013; Babiloni 2019 and 2021; Newson & Thiagarajan 2019 | abstracts only; no DOIs | VERIFIED abstract, reference UNVERIFIED | Workstream 2 (g) |
| Park J. et al. 2024 (NeuroImage); Yao 2005; Hagemann 2001; Lei 2017; Polich 1997; Babiloni 2006; Leroy 2024 preprint; Kang 2024 review claim; Politanskaia 2026 (dataset); Du 2026 | no DOI, secondhand, or dataset unconfirmed | PLAUSIBLE / UNVERIFIED | Workstream 2 (f) |
| Svetlakov 2021; Hajhassani 2026; Mellot 2023; Langer 2017 (MIPDB) | abstract records or citations only | PLAUSIBLE | Workstream 1 / 4 links |

#### D. Methodology justification table

| Choice | Chosen | Reason | Source | Rejected alternative (why) | Label |
|---|---|---|---|---|---|
| Epoch length | 2 s, no overlap; median over ≈ 85 epochs of a 170-s crop | 0.5-Hz resolution; same epoching as the closest Dortmund alpha study and the 2-s sex benchmark | [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339); [van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7) | 20.5-s epochs averaged in threes (Höller & Uhl): too few templates per person for 3-min files; 0.5–1 s epochs: coarse spectra | VERIFIED / design |
| Features | log10 absolute band power per channel (60 × 5 = 300), relative power secondary | Log-power models are near deep-net level for sex/age; simple, interpretable, transferable | [Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259) | MVAR connectivity (Höller & Uhl's best sex features): heavier, order-41 models on 3-min files; deep embeddings: out of scope and need training subjects | VERIFIED / design |
| Bands | δ 1–4, θ 4–8, α 8–13, β 13–30, γ 30–45 Hz | Common definitions; γ capped below EMG-dominated range and notch | [Kane 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123891/); [Shackman 2010](https://consensus.app/papers/details/w:0d56b360-9561-412c-bdf5-3e5e43905365/?utm_source=claude_desktop) | γ to 80 Hz (EMG); IAF-anchored bands as primary (only as alpha-check sensitivity) | VERIFIED (δ/γ) / PLAUSIBLE (θ/α/β edges) |
| Projection dimension | m = n = 300, QR-orthonormal (Haar); sweep m ∈ {75, 150, 300} + 600 Gaussian | Classic BioHashing; exact distance preservation makes KK/SS predictions testable; longer codes help stolen-token EER | [Lacharme 2013](https://doi.org/10.5220/0004524103630370); [Krivokuća 2019](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop) | Underdetermined projection (Wang 2022): changes invertibility and confounds the KK test; m ≪ n only: loses EER | VERIFIED / ANALYSIS |
| Threshold | P2: training-population median per feature; P3: 0 after centring | Maximum-entropy bits; exact uniformity under PU for P3 | template_protection note (ANALYSIS); [Lacharme 2013](https://doi.org/10.5220/0004524103630370) | 0 on raw powers (all-ones bits); per-template mean (removes level, a different scheme); per-user stored thresholds (stores the mean template) | ANALYSIS |
| Matching rule | Cosine (P0/P1); 1 − d_H/m (P2/P3); one enrollment template vs one probe | Hamming estimates angle, so P1 and P3 scores are comparable | [Charikar 2002](https://doi.org/10.1145/509907.509965) | Euclidean on z (norm-sensitive under PU); learned matchers (need training identities) | VERIFIED |
| Attacker models | LR, linear SVM, kNN voting, XGBoost, ‖t‖-only, Hamming-weight-only, KK inversion; strongest per cell | Rotation-invariant and axis-aligned learners behave differently under P1; invariant statistics are the only PU channel | [TEMPER](https://arxiv.org/abs/2604.11250) (preprint); [Osorio-Roig 2022](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop) | A single classifier (understates leakage); deep attackers (data-hungry, out of scope) | VERIFIED abstract / ANALYSIS |
| Split scheme | Attackers: 5-fold StratifiedGroupKFold on subjects (sex × age decade), same folds for all 12 cells; login: dev pool 400, eval pool 208 | Subject leakage turns attribute inference into re-identification; paired comparisons | [Brookshire 2024](https://doi.org/10.3389/fnins.2024.1373515); [sklearn](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html) | Epoch- or recording-level KFold (inflation); different folds per condition (unpaired) | VERIFIED |
| Metrics | Sex: balanced accuracy, AUC; age: MAE, R² (1 − SS_res/SS_tot) vs dummies; login: EER, FNMR@FMR 1%, DET | 61.8% female majority; MAE depends on age distribution | [Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521); [Martin 1997](https://doi.org/10.21437/Eurospeech.1997-504) | Raw accuracy (Höller & Uhl style); bias-corrected r (Kounios) | VERIFIED |
| Bootstrap | Subject-cluster bootstrap B ≥ 2000 (attackers, paired across cells); Bolle subsets bootstrap for EER | Scores sharing a person are dependent | [Bolle 2004](https://doi.org/10.1016/j.cviu.2003.08.002); [Varoquaux 2018](https://doi.org/10.1016/j.neuroimage.2017.06.061) | Fold SE (underestimates); epoch-level resampling (anti-conservative) | VERIFIED |
| Significance | Subject-level label permutation ≥ 1000; Holm (confirmatory) / BH (exploratory) | Group-restricted `permutation_test_score` is degenerate for subject labels | [permutation_test_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html); [Combrisson 2015](https://doi.org/10.1016/j.jneumeth.2015.01.010) | statsmodels default Holm–Šidák without stating it; nominal 50% chance | VERIFIED |

#### E. Comparison plan: published numbers and their conditions

| Our quantity | Published number | Conditions | Compare with which of our cells | How to compare honestly | Label | Source |
|---|---|---|---|---|---|---|
| P0 sex | .70 raw accuracy (template, full band) | 60, mostly clinical, 27 ch, max over 16 features × 3 sessions × 2 bands, majority .60 | P0, all keys | Qualitative only; convert nothing; note our balanced accuracy and single pre-registered config | VERIFIED | [Höller & Uhl 2018](https://doi.org/10.1145/3206004.3206006) |
| P0 sex | 70% (β power + LR); 81% (CNN) | 1308 healthy, 2-s EC epochs, 24 ch, held-out 308 | P0 | Closest anchor for band-power templates | VERIFIED | [van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7) |
| P0 sex | 80% balanced (LightGBM, 4298 features); 84.1% (DCNN) | TDBRAIN 1051, mostly psychiatric | P0 | Upper anchor for feature attackers | VERIFIED | [Khayretdinova 2024](https://doi.org/10.1016/j.neuroimage.2023.120495) |
| P0 sex | ≈ 75–85% balanced; AUC ≈ 0.9 | TUAB / TDBRAIN, > 2600 recordings, log-power models | P0 | Upper anchor; artefact handling differs | VERIFIED | [Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259) |
| P0 age | MAE 6.87 y, R² 0.37 | 468, 18–58 y, EEG inside MRI | P0 | Compare R², not MAE (different range) | VERIFIED | [Al Zoubi 2018](https://doi.org/10.3389/fnagi.2018.00184) |
| P0 age (LEMON) | dummy MAE 18.70; RF 10.23 / R² 0.51; deep 7.75 / 0.69 | LEMON 227, EC+EO pooled, bimodal | LEMON transfer (context only) | We classify young/old on LEMON; cite to explain why regression is not used | VERIFIED | [Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521) |
| P0 young vs old | .81 (.84 θ–β) raw accuracy | 8 young vs 27 old; majority ≈ .77 | LEMON young/old | Expect near-ceiling; Höller's value is barely above majority | VERIFIED | [Höller & Uhl 2018](https://doi.org/10.1145/3206004.3206006) |
| Protected sex | BioHashing 92% → 88% (stolen shared key) → 50% (secret user keys); IoM 70/49; MLP-Hash 75/53 | Face, ArcFace 512-d, DiveFace | P3 under SS/KK vs PU | Compare the ratio protected/unprotected, not absolute values | VERIFIED | [Melzi 2025](https://doi.org/10.1109/ACCESS.2025.3590989) |
| Bits leak gender | 77.33% (all bits) → 89% (selected + fused) | Iris, 1500 subjects, person-disjoint | P2 | Analogue for "binary codes still leak" | VERIFIED | [Tapia 2016](https://doi.org/10.1109/TIFS.2016.2550418) |
| P0 EER | 5.34% within one EEG; 9.70% pooled; 22% cross-session | 60, 2 sessions 2 weeks apart | L0/L1 vs L3 | Same protocol family; tag within vs cross | VERIFIED (abstract) | [Höller 2019](https://doi.org/10.1109/TIFS.2018.2854728) |
| P0 EER | within 6.24–14.49% vs cross 21.17–26.27% | 90 patients, tasks, ≤ 6 sessions over 3 days | L1 vs L3 gap | Gap size, not level | VERIFIED | [Höller 2026](https://doi.org/10.1049/bme2/5158377) |
| P0 EER | 10.28% (1 probe), 6.22% (4 probes); 6.7% at 1 day, 14.3% at 1 year | 345 (100 unseen), task EEG, deep embeddings | L1, L3 | Context; their model is learned and task-based | VERIFIED | [Fallahi 2026](https://arxiv.org/html/2501.17866v3) |
| P0 EER | 6.6–10.7% | 45, 6 sessions over 36 months, 5-s probes | L3 | Context only | PLAUSIBLE (secondary) | [Fallahi Table X](https://arxiv.org/html/2501.17866v3) |
| P0 EER (single session) | 0.18%, 0.39%, 0% | PhysioNet 109, one visit | L0 only | Shows the optimism of same-visit splits | VERIFIED (abstracts) | [Fan](https://consensus.app/papers/details/w:02ddba39-155a-447b-b90f-b6ad24f6b5e0/?utm_source=claude_desktop); [Monsy](https://consensus.app/papers/details/w:58942740-9d48-4399-ac05-3ba469542c7a/?utm_source=claude_desktop) |
| Protected EER | EO 5.19% → 11.31%; EC 11.27% → 15.90%; fused 8.58% | PhysioNet 109, graph features, key-seeded transform | P1/P3 EER cost | Direction and size of the cost | VERIFIED (extraction) | [Wang 2022](https://arxiv.org/pdf/2203.16730) |
| PU normal vs stolen EER | Voice 6.4% → 5.28% (normal) / 7.64% (stolen); iris 2.05% → 0.14% / 2.77% | BioHash on deep templates, 4 modalities | PU normal vs PU stolen-token | Shows the token artefact and stolen-token cost | VERIFIED (preprint tables) | [Otroshi Shahreza 2023](https://arxiv.org/abs/2302.13286) |
| Alpha check (LEMON) | d = 0.63 total, 0.39 aperiodic-adjusted | LEMON 153 young / 74 old, EC, average reference | Dataset check | Our d should fall near 0.5–0.7 | VERIFIED | [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002) |
| Alpha check (Dortmund) | β = −0.0537 per SD of age (relative occipital alpha); EO −0.2197 | Dortmund 608, 2-s epochs | Dataset check | Use relative alpha at O1/Oz/O2 for a like-for-like check | VERIFIED | [Park 2026](https://doi.org/10.3389/fnagi.2026.1869339) |

#### F. Figure, table and algorithm plan

| ID | Type | Content | Required data | Caption message (one idea) | Section | Basis / label |
|---|---|---|---|---|---|---|
| F1 | Diagram | Raw EEG → loader → preprocessing → template x/z → P0–P3 under KK/PU/SS → matcher (EER) and attacker (sex/age) | none (schematic from config) | Every condition shares one frozen template; only protection and key situation change | M | design |
| T1 | Table | Dortmund vs LEMON: N, ages, sex, sessions, format, sfreq, channels, reference, licence | Workstream 1 tables | LEMON matches channels and reference, not sessions, age resolution or sampling | E | VERIFIED |
| T2 | Table | 4×3 matrix with what is measured and which cells are identical by construction | config | Only six of twelve cells can differ; P0 and P2 rows are controls | M | ANALYSIS |
| T3 | Table | EER (95% CI) per protection (+ m sweep) × L0/L1/L2/L3; PU split into normal / stolen-token; FNMR@FMR 1% | genuine/impostor scores, eval pool 208; subsets bootstrap | Protection costs little at L1 but L3 dominates; PU-normal near zero is a token artefact | RD | design |
| T4 | Table | Sex balanced accuracy, AUC; age MAE, R²; strongest attacker family; Holm-adjusted p — 12 cells + dummy baselines | out-of-fold predictions, 608 subjects; cluster bootstrap; permutations | Leakage survives known or shared keys; only per-user secret keys remove it | RD | design |
| F2 | Scatter | x = EER (L3 and L1 panels), y = attacker advantage (bal. acc. − 0.5; ΔMAE), one point per cell with 2-D CIs | T3 + T4 | No cell is both private and accurate unless the key is a per-user secret | RD | design |
| F3 | Scatter + box | Dortmund age vs log EC alpha (Pz/O1/O2) with Spearman r and CI; LEMON young vs old with d | P0 features, EC pre | The pipeline reproduces the known alpha–age decline (sanity check) | E | VERIFIED expectations |
| F4 | DET / ROC | DET for P0–P3 at L3 (PU normal vs stolen shown); ROC for best sex attacker per key situation | scores; attacker probabilities | Stolen-token DET overlaps unprotected; PU attacker ROC sits on the diagonal | RD | design |
| F5 (optional) | Density | ‖t‖ (PU-P1) and Hamming weight (PU-P3) by sex and age tertile | protected templates | Invariant statistics carry little or no attribute signal | RD | ANALYSIS |
| Alg 1–4 | Pseudo-code | Template extraction; keyed projection and binarization; enroll/verify; attacker train/test | config | Makes the protocol reproducible | M | design |

```text
Algorithm 1  ExtractTemplate(recording, cfg, stats)
  raw ← load(recording); assert sfreq, channel names, amplitude scale
  raw ← crop to cfg.crop_s; mark extra discontinuities as BAD
  raw ← keep cfg.channels (60 shared); add FCz; average reference
  raw ← high-pass 1 Hz; notch 50, 100 Hz; resample to 250 Hz
  E ← 2-s epochs; drop if peak-to-peak > 150 µV or < 1 µV; require |E| ≥ 30
  for each epoch e: P_e ← Welch(n_fft = 500); B_e[c, b] ← log10(band power of P_e[c] in band b)
  x ← median over e of B_e            # 300 values
  z ← (x − stats.mu) / stats.sigma    # stats fitted on training subjects only
  return x, z

Algorithm 2  Protect(x, z, scheme, key, m)
  P0: return z
  P1: G ← N(0,1)^{n×n} from PRNG(key); (Q, R) ← QR(G); Q ← Q · diag(sign(diag R)); return Q z
  P2: return 1[x > stats.median]      # no key
  P3: Q ← first m rows as in P1 (Gaussian rows if m > n); return 1[Q z > 0]

Algorithm 3  Enroll(u) / Verify(claimed u, probe person v, mode)
  Enroll: k_u ← key(u, situation); T_u ← Protect(enrollment template of u, k_u)
  Verify: k ← k_u if situation ∈ {KK, SS} or mode = stolen-token, else k_v   # PU normal: impostor's own key
          T' ← Protect(probe template of v, k)
          s ← cosine(T_u, T') for P0/P1;  1 − Hamming(T_u, T')/m for P2/P3
  EER from all genuine (u = v) and impostor (u ≠ v) scores; report PU normal and stolen-token

Algorithm 4  AttackerCV(cell = protection × situation)
  for each outer fold (S_tr, S_te), identical for all 12 cells:
    fit mu, sigma, medians on S_tr
    P0/P2: train on templates/bits of S_tr; test on S_te
    SS: one secret key k; train on Protect(S_tr, k); test on Protect(S_te, k)
    PU: train on Protect(i, k_i) for i ∈ S_tr; test on Protect(v, k_v) for v ∈ S_te; add ‖t‖ and Hamming-weight attackers
    KK: (a) invert each victim template with its key, apply P0 model trained on S_tr;
        (b) train on S_tr pushed through the victim's (or global) key
    inner group-aware CV selects hyperparameters; store out-of-fold predictions
  report strongest attacker per cell; subject bootstrap; subject→label permutations; Holm/BH
```

#### G. GitHub code and repository plan

```text
SecInsiderLab-1/                      # existing repo, MIT LICENSE at root
└── Lab5/eeg-template-privacy/
    README.md                         # steps below, ethics paragraph, citations
    environment.yml / requirements.txt
    config/config.yaml                # the single pre-committed config (tagged before results)
    data/README.md                    # download instructions; data/ itself is git-ignored
    scripts/  download_dortmund.sh  download_lemon.sh  dataset_check.py
              extract_features.py  run_login.py  run_attacks.py  make_figures.py
    src/eegpriv/  io_dortmund.py  io_lemon.py  features.py  protect.py
                  match.py  attack.py  stats.py  seeds.py
    tests/   test_units.py  test_flat.py  test_protect.py  test_splits.py  test_eer.py
    results/ aggregate CSV + figures only (results/cache/ ignored)
```

| Item | Plan | Label / source |
|---|---|---|
| README steps | 1 create environment; 2 download a subject list (`scripts/download_dortmund.sh subjects.txt`, ≈ 1.94 GB pilot); 3 `dataset_check.py` (Deliverable 1); 4 `extract_features.py` (cached); 5 `run_login.py`; 6 `run_attacks.py`; 7 `make_figures.py`; expected sizes and runtimes per step | design |
| Pinned environment | Python 3.11/3.12; `mne==1.13.2`, `mne-bids==0.20.0`, `scikit-learn==1.9.1`, `autoreject==0.5.2` (optional); joblib and statsmodels pinned at install time (docs at 1.6.0 and 0.15.0); numpy, scipy, pandas, pyarrow, xgboost pins fixed after a clean test install; `openneuro-py` 2026.9.1; record `mne.sys_info()` | VERIFIED versions ([PyPI mne](https://pypi.org/project/mne/)); other pins UNVERIFIED |
| Single config | All data, preprocessing, protection, model, statistics and seed settings in `config.yaml`; commit and tag before any full run; write git hash and `cfg_sha` into every results file; optional model info sheet | VERIFIED idea ([Kapoor & Narayanan 2023](https://doi.org/10.1016/j.patter.2023.100804)) |
| Seeds | `SeedSequence(MASTER).generate_state(8)` → outer CV, inner CV, bootstrap, permutations, keys; ints to sklearn; no global seeding | VERIFIED guidance ([sklearn pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)); SeedSequence PLAUSIBLE |
| Download script | Dortmund: AWS CLI include/exclude or `datalad get` on the GitHub mirror for a subject list (commands in Workstream 1); LEMON: curl loop on S3 tarballs or GWDG originals; write sizes and ETags to a manifest | VERIFIED URLs; commands not executed |
| Feature caching | `joblib.Memory(location=cache/<cfg_sha>)` + `.npz` per recording (band powers, channel names, band edges, kept epochs, drop log); never MNE `preload="auto"` without cleanup | VERIFIED ([joblib.Memory](https://joblib.readthedocs.io/en/stable/generated/joblib.Memory.html)) |
| Unit tests | `test_units`: synthetic 10-µV signal → SD in range; ×1e6 mis-scaling detected. `test_flat`: zero or constant channel flagged by the 1-µV rule. `test_protect`: QᵀQ = I; KK inversion recovers z; P3 bit balance ≈ 0.5 under PU; same key at enroll and probe. `test_splits`: no subject in two folds. `test_eer`: known EER on synthetic Gaussian scores. `test_perm`: permutation changes subject labels | design |
| No raw data or large files | `.gitignore`: `data/ raw/ derivatives/ *.edf *.bdf *.vhdr *.vmrk *.eeg *.set *.fdt *.fif *.npy *.npz *.h5 *.pkl *.joblib mne_data/ results/cache/` with `!data/README.md`; GitHub warns at 50 MiB, blocks > 100 MiB, recommends < 1 GB | VERIFIED ([GitHub large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)) |
| Privacy of derived data | Do not publish per-subject templates, features or trained models with labels; publish aggregate results and regeneration code (CC0 itself does not waive privacy rights) | VERIFIED ([CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/)); inference |
| Licence | Keep the existing MIT licence for code; CC0 (Dortmund) and PDDL (LEMON) are public-domain dedications for the data and impose no restriction on MIT code; still cite datasets and state no re-identification | VERIFIED ([PDDL](https://opendatacommons.org/licenses/pddl/)) |

#### H. 12-minute presentation plan

| # | Slide | One message | Figure | Minutes |
|---|---|---|---|---|
| 1 | Title and question | Do keyed protections hide sex and age in EEG login templates? | — | 0:20 |
| 2 | Why it matters | EEG templates leak attributes; protections were never tested for this | E-table excerpt (Höller & Uhl, Melzi) | 1:00 |
| 3 | Threat model | Who holds the key decides what the attacker can learn | simplified threat-model table | 1:00 |
| 4 | Data | 608 adults with a 5-year retest, plus LEMON | T1 | 1:00 |
| 5 | Pipeline | One frozen template, four protections, three key situations | F1 | 1:00 |
| 6 | Design and predictions | Six cells can differ; theory predicts which | T2 | 1:00 |
| 7 | Sanity checks | Alpha falls with age; P0 beats both baselines | F3 + baseline row | 1:00 |
| 8 | Login | Stolen-token EER, not PU-normal, is the honest number; L3 ≫ L1 | T3 / F4 | 1:00 |
| 9 | Attacker | Leakage survives known/shared keys | T4 | 1:00 |
| 10 | Trade-off | Only per-user secret keys reach the private corner | F2 | 1:00 |
| 11 | LEMON and limits | Transfer works behind a loader; within-session only; band power only | T1 excerpt | 0:45 |
| 12 | Take-home | Report key situation, stolen-token EER, strongest attacker | — | 0:30 |
| | **Total / buffer** | | | **10:35 / 1:25** |

Basis: exactly 12 minutes and demo inside the limit (`Lab5/Lab_5.pptx` slides 8–9, VERIFIED); about one minute or less per slide, one idea per slide ([Naegle 2021](https://doi.org/10.1371/journal.pcbi.1009554), VERIFIED). **Demo variant:** replace slides 5 and 7 (2:00) with the 2-minute video; total stays 10:35. **Rehearsal checklist:** full timed run with the video at least twice; no slide over its minute; one message per slide stated in its title; figure fonts readable from the back; CIs visible on every result; standalone `.mp4` copy alongside the deck; video already e-mailed as the slides require; speaker hand-offs fixed; prepared answers for "why is PU-normal EER near zero?", "why band power and not deep templates?", "why is LEMON EER not comparable to the 5-year test?".

#### I. Optional 2–3 minute pre-recorded demo

| Segment | What to record | Tools / assets | Label / source |
|---|---|---|---|
| 0:00–0:20 | The question and the cached subset (3 Dortmund subjects, 0.39 GB raw, plus cached templates of the evaluation pool) | Terminal or notebook; subset sizes from the S3 listing | VERIFIED sizes |
| 0:20–0:50 | Template extraction on one recording: PSD and the 300-value template, with the unit assertion passing | `extract_features.py` on cached data | design |
| 0:50–1:30 | P1/P3 with a key: genuine vs impostor score histograms and EER, PU normal vs stolen-token side by side | precomputed scores | design |
| 1:30–2:15 | Attacker bars: sex balanced accuracy for SS vs PU against the 0.5 line | precomputed out-of-fold predictions | design |
| 2:15–2:30 | Take-home sentence | — | design |
| Format | Any screen recorder; export `.mp4` with H.264 video and AAC audio; add captions; embed in the deck and keep a standalone copy; send by e-mail before the presentation | [Microsoft video embedding](https://support.microsoft.com/en-us/powerpoint/insert-and-play-a-video-file-from-your-computer); `Lab5/Lab_5.pptx` slide 9 | VERIFIED |

No live computation, no raw-data download and no per-subject labels on screen.

#### J. Quality-checklist audit

| Checklist item (slide 7) | Covered by | Still missing | Owner | Label / source |
|---|---|---|---|---|
| Paper follows ACM format | 6.2 recommendation; `sigconf` template | Written decision on ACM vs IEEE and on `nonacm`; page limit | [owner] | VERIFIED (`Lab5/Lab_5.pptx`) |
| ≥ 10–15 relevant academic references | Output C: 26 core, 65 verified candidates, format-neutral BibTeX | Babayan authors; Sci Data article numbers; MNE version DOI; read the "read first" five before citing | [owner] | VERIFIED |
| Clear problem statement | Output B | Students' own wording | [owner] | design |
| Well-structured methodology | Workstream 3; Outputs A, D, Alg 1–4 | Config v1 committed; supervisor sign-off on ambiguities | [owner] | design |
| Visuals (figures, graphs, tables) | Output F | Real data for T3, T4, F2–F4 | [owner] | design |
| Results analysed properly | Bootstrap, permutations, equivalence margins; Output E comparisons | Results themselves | [owner] | VERIFIED methods |
| Conclusion summarises contributions | Output A (Conclusion row); B contributions | Final wording after results | [owner] | design |
| Overleaf shared in time | Milestone L, week 2 | Create project from the ACM template and share | [owner] | VERIFIED (slide 4) |
| Code on GitHub, link shared | Output G | Repository skeleton, tests, README | [owner] | VERIFIED (slide 8) |
| 12-minute talk; demo video e-mailed in advance | Outputs H, I | Recording, rehearsal | [owner] | VERIFIED (slides 8–9) |
| No copying; paraphrase and cite | Output K | Self-check before submission | [owner] | VERIFIED (slide 6) |

#### K. Plagiarism and citation hygiene (half page)

Write every paragraph from your own notes, not with a source open beside you, and cite at the point where an idea, number, figure, dataset or method is used; ACM counts verbatim or near-verbatim copying, intentionally close paraphrase, and unattributed use of automated rephrasing tools as plagiarism, and it classes manufactured or irrelevant citations as falsification ([ACM policy](https://www.acm.org/publications/policies/plagiarism-overview), VERIFIED), while IEEE calls reuse of others' processes, results or words without explicit acknowledgement unacceptable at any level ([IEEE guidelines](https://www.ieee.org/publications/rights/plagiarism/plagiarism), VERIFIED). A short quotation is acceptable only when the exact wording is itself the point — for example a standard's defined term or a requirement you then analyse — and it must sit in quotation marks with a citation; everything else is paraphrased. Höller & Uhl will be the paper you lean on most, so describe their design in your own structure (cohort, recording, features, classifier, evaluation), redraw any table you adapt with "adapted from" and never reuse their sentences or abstract phrasing. Cite datasets twice: the versioned dataset DOI (ds005385 v1.0.3; LEMON's INDI DOI) and the data-descriptor article (Getzmann 2024; Babayan 2019), and state the licence and that no re-identification was attempted. Cite software by version and paper: the MNE release's Zenodo DOI plus Gramfort et al. 2013, MNE-BIDS, scikit-learn's JMLR paper, and DataLad's JOSS paper if you used it ([MNE cite page](https://mne.tools/stable/documentation/cite.html); [datalad.org](https://www.datalad.org/), VERIFIED). Cite ISO/IEC standards as `@misc` with number, year and edition, cite only what the public abstract page shows, and never cite clause numbers you have not read. Cite only papers you have opened and that support the specific sentence; do not pad to reach 15 references. Report every exclusion, crop and resampling step; disclose any AI-assisted drafting as the instructor requires; and re-cite your own earlier lab reports if you reuse their text.

#### L. Milestone map in relative weeks

| Week | Supervisor step | Course deliverable | Depends on | Parallel writing | Done when | Basis / label |
|---|---|---|---|---|---|---|
| W1 | Dataset check (pilot download, code-level checks, alpha check) | — | download script; MNE environment | Related Work notes from Workstream 2 | Deliverable 1 tables/figures regenerate from code | VERIFIED facts; design |
| W2 | One-page plan; supervisor decisions on open questions | Overleaf project from ACM template, shared | W1 results | Introduction and problem statement drafts | Plan signed off; `config.yaml` v1 tagged | VERIFIED (slide 4) |
| W3 | Features for all needed recordings (cached) | Repository skeleton public, tests green | config v1 | Methodology: data and template sections | Templates for 608 + 208 ses-2 cached with drop logs | design |
| W4 | Login test (P0, L0–L3) | — | W3 | Methodology: evaluation protocol | EER table P0 with CIs | design |
| W5 | Attacker control (P0 vs majority-sex and mean-age baselines, permutations) | — | W3 | Experiments section | P0 row of T4 with CIs and p | design |
| W6–W7 | Protections P1–P3 × KK/PU/SS (attacker and EER, m sweep) | — | W4, W5 | Results skeleton with placeholder tables | All 12 cells + sensitivity runs | design |
| W8 | LEMON transfer (loader adapter, W1–W4 EER, young/old and sex attacks) | — | W3 code; LEMON download | Discussion: transfer and limitations | T1 completed; LEMON rows in T3/T4 | design |
| W9 | Paper | Full paper draft in Overleaf; figures F1–F4 | W6–W8 | Abstract and Conclusion last | Checklist (J) all green except final polish | VERIFIED (slides 3, 5, 7) |
| W10 | — | Presentation, optional demo video sent ahead, code release with README | W9 | Final proofreading | Two timed rehearsals ≤ 11 min | VERIFIED (slides 8–9) |

Relative weeks are placeholders to align with the actual course calendar (no dates were copied from the slides). Critical path: W1 → W2 (config freeze) → W3 → W6–W7; writing runs in parallel from W1 so that W9 is assembly, not drafting.

## Open questions for the supervisor

1. **ACM or IEEE?** The slides require ACM in three graded places (template, citation style, checklist) and never mention IEEE, while the project description links the IEEE Conference Template ([Overleaf IEEE](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn); `Lab5/Lab_5.pptx`, VERIFIED). Recommendation: ACM `sigconf` for the course paper, with a format-neutral `.bib` so an IEEE version can be compiled if needed; ask whether `nonacm` is acceptable to drop the placeholder ACM rights block and conference footer, and whether a page limit applies.
2. **"Attacker knows the key":** the victim's own key, or one known global key? (Predictions are the same; the paper must state which.)
3. **Per-user secret keys:** is the attacker trained on other users' templates under their own unknown keys (recommended), and is the headline login result the stolen-token EER (recommended) rather than the impostor-own-key EER?
4. **Headline login test:** L3 (ses-1 → ses-2, 208 people, 4–8 years) as headline with L1 (pre → post) as same-day figure, or the reverse?
5. **Template definition:** absolute log band power as primary (recommended, exposes norm leakage) or relative power? 60 shared channels (n = 300) acceptable?
6. **Projection dimension:** may m differ from n for a sensitivity sweep?
7. **Age target:** baseline-age regression on Dortmund and young/old classification on LEMON acceptable, given LEMON's 5-year bins?
8. **"No changes" on LEMON:** is a documented loader adapter (DataFile override, marker segmentation, resampling) compatible with the intended meaning?
9. **Ethics framing:** OK to present sex/age inference as a privacy attack under OpenNeuro's no-re-identification rule and LEMON's data-usage request, with no per-subject outputs published?
10. **Second dataset:** stay with Dortmund + LEMON, or add option A (SRM, CC0, ~1-year retest)?
11. **Equivalence margins:** are AUC 0.5 ± 0.05 and ΔEER ≤ 1 point acceptable thresholds for "hides" and "keeps login usable"?

## Top 5 risks

| # | Risk | Effect | Mitigation | Label / source |
|---|---|---|---|---|
| 1 | Evaluation leakage (subject overlap, test-fitted statistics, keys visible to attacker code) | Inflated leakage or EER; invalid privacy claims | Subject-level folds, in-fold fitting, separate key stream, unit tests | VERIFIED ([Brookshire 2024](https://doi.org/10.3389/fnins.2024.1373515)) |
| 2 | Invalid EDF physical ranges mis-scale channels | Amplitude fingerprints or noise in log power | Header-range log, amplitude sanity per channel, alpha check | VERIFIED ([README](https://s3.amazonaws.com/openneuro.org/ds005385/README.md); [edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py)) |
| 3 | PU token artefact reported as login gain | False "protection improves login" conclusion | Report stolen-token EER as headline | VERIFIED ([Kong 2006](https://doi.org/10.1016/j.patcog.2005.10.025)) |
| 4 | Confounds masquerade as leakage (age–sex imbalance, recording year, ECG/EMG, duration) | Wrong attribution of what templates reveal | Age-matched subsamples, fixed crop, artefact sensitivity, year check | VERIFIED (computed tables; [Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259)) |
| 5 | LEMON transfer friction and non-comparable EER (stale DataFile, mixed sfreq, one session, binned ages) | Delays in W8; misleading cross-dataset comparison | Loader adapter early (W3), compare only with L0/L1, young/old classification | VERIFIED (header and marker surveys) |

## Recommended next 3 actions

1. **Get written decisions** on open questions 1–4 from the supervisor and the instructor in one message, before freezing anything.
2. **Run the dataset check on the 20-person two-session EC pilot (≈ 1.94 GB)**, including the EDF header byte-range read, the code-level assertions and the alpha check, and produce Deliverable 1 from code.
3. **Commit the repository skeleton and `config.yaml` v1** (60 channels, 2-s Welch log band power, P1–P3 settings, keys, splits, statistics, seeds) with unit tests for units, flat channels, protection math and subject-disjoint splits — and tag it before computing any result.
