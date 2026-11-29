# Dortmund Vital Study resting-state EEG (OpenNeuro ds005385, v1.0.3): verified fact sheet

**Tools used / failed** (access date for every source below: 2026-11-28)
- Used OK: Read (researcher instructions); Bash + curl against the OpenNeuro S3 bucket (GET of small metadata files and the full S3 ListObjectsV2 listing, 18 pages); OpenNeuro GraphQL API (`https://openneuro.org/crn/graphql`); GitHub REST API and raw.githubusercontent.com for the OpenNeuroDatasets/ds005385 mirror (tags, branches, git tree, compare, git-annex branch); Python run with `python -I` (scripts in `...\scratchpad\scripts_dortmund\`: `s3_list.py`, `analyze_listing.py`, `fetch_meta.py`, `participants_stats.py`, `events_and_sizes.py`, `order_check.py`); Firecrawl `firecrawl_scrape` (OpenNeuro dataset page with waitFor=8000 ms, OpenNeuro download page, Nature paper, docs.openneuro.org git + CLI pages, AWS CLI s3 reference, DataLad `get` manual, openneuro-py README); Firecrawl `firecrawl_developer_search` (2 queries, MNE EDF reader); Firecrawl `firecrawl_research_search_papers` (2 queries, EEG-biometrics literature); WebSearch (1 query, no relevant hits); ToolSearch (loading deferred tools).
- Failed / errored: first GraphQL query (`license` is not a field of `Metadata`; corrected query worked); Firecrawl scrape of `https://openneuro-py.readthedocs.io/en/latest/` (HTTP 404, project not on Read the Docs) and `https://docs.openneuro.org/user-guide/git.html` (HTTP 404; the right page is `https://docs.openneuro.org/git`); `update_plan` (not allowed for subagents). The Nature paper scrape returned too much text inline and was read from the saved file instead.
- Not used: Perplexity (not available in this session); Playwright / in-app browser (excluded by the brief).
- Downloads: metadata only, into `C:\Users\k44aa\AppData\Local\Temp\claude\2bc4489dfb095c9e\f33120bd-02b3-499b-969d-a06c771733a3\scratchpad\dl_dortmund\` (top-level JSON/TSV/README/CHANGES; all 608 `*_sessions.tsv`; all 3,264 `*_events.tsv`; sample `*_eeg.json` / `*_channels.tsv` / `*_events.json`; `.datalad/config`; `.gitattributes`; MNE and openneuro-py source files used as text). No EDF file and no EDF byte range was downloaded. No `datalad get`, no clone.

Label key: **VERIFIED** = seen in a primary source I opened (or computed by me from primary files); **PLAUSIBLE** = secondary source, abstract only, or a strong inference from primary data; **UNVERIFIED** = could not confirm.

Short source aliases used in the tables (all full URLs):
- [S3-dd] https://s3.amazonaws.com/openneuro.org/ds005385/dataset_description.json
- [S3-README] https://s3.amazonaws.com/openneuro.org/ds005385/README.md
- [S3-CHANGES] https://s3.amazonaws.com/openneuro.org/ds005385/CHANGES
- [S3-ptsv] https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv
- [S3-pjson] https://s3.amazonaws.com/openneuro.org/ds005385/participants.json
- [S3-sess] https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.tsv (and the same path for all 608 subjects; JSON: https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/sub-001_sessions.json)
- [S3-eegjson] https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.json
- [S3-chan] https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_channels.tsv
- [S3-events] https://s3.amazonaws.com/openneuro.org/ds005385/sub-008/ses-1/eeg/sub-008_ses-1_task-EyesClosed_acq-pre_events.tsv (example; all 3,264 events files fetched)
- [S3-list] https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/
- [GQL] https://openneuro.org/crn/graphql (queries `dataset(id:"ds005385")`, `snapshot(datasetId:"ds005385", tag:"1.0.3")` incl. `summary`, `validation`, `analytics`)
- [ON-page] https://openneuro.org/datasets/ds005385/versions/1.0.3 (HTTP 200, final URL unchanged)
- [ON-dl] https://openneuro.org/datasets/ds005385/versions/1.0.3/download (rendered at the 1.0.3 page URL)
- [GH] https://github.com/OpenNeuroDatasets/ds005385 ; tags https://api.github.com/repos/OpenNeuroDatasets/ds005385/tags ; tree https://api.github.com/repos/OpenNeuroDatasets/ds005385/git/trees/1.0.3?recursive=1 ; compare https://api.github.com/repos/OpenNeuroDatasets/ds005385/compare/1.0.2...1.0.3 ; annex remote https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/git-annex/remote.log
- [Paper] https://www.nature.com/articles/s41597-024-03797-w (HTTP 200, final URL unchanged; Getzmann et al., Sci Data 11, 988, published 2024-09-10, DOI 10.1038/s41597-024-03797-w)

---

## Supervisor claims: verdicts

### Takeaway
Most claims hold, but three need correcting: "74 GB" is 74.07 GiB (79.5 GB decimal); "~120 MB per person / 20 people ≈ 2.5 GB" depends on how many people have two sessions (98 MB vs 195 MB per person); and there is no exact recording date, only a recording year per session, which also comes from `sub-*/sub-*_sessions.tsv`, not from participants.tsv.

### Cited Findings

| # | Supervisor claim | Verdict | Evidence | Label | Source |
|---|---|---|---|---|---|
| 1 | 608 participants | **Confirmed** | participants.tsv has 608 rows, 608 unique IDs; S3 has 608 `sub-*` folders; GraphQL `summary.subjects` has 608 entries; OpenNeuro page shows Participants 608; paper says 608 | VERIFIED (4 independent sources) | [S3-ptsv]; [S3-list]; [GQL]; [ON-page]; [Paper] |
| 2 | License CC0 | **Confirmed** (one wording caveat) | `"License": "CC0"` in dataset_description.json (identical at 1.0.0, 1.0.2 and 1.0.3); OpenNeuro page lists License CC0; GraphQL `description.License` = CC0. README's "data user agreement" line repeats OpenNeuro's boilerplate (CC0 after a 36-month grace period); the dataset is already public (`public: true`) | VERIFIED | [S3-dd]; [ON-page]; [GQL]; [S3-README] |
| 3 | 74 GB in about 17,500 files | **Confirmed, with unit caveat** | Snapshot size 79,529,430,433 bytes = 74.07 GiB = 79.53 GB (decimal); OpenNeuro shows "Files: 17541 Size: 74.07GB" (GiB shown as GB); GraphQL `totalFiles` 17,541; S3 has 17,543 objects (the 2 extra are `.datalad/config` and `.gitattributes`, 490 bytes); GitHub tree at tag 1.0.3 has 17,543 blobs | VERIFIED (3 tools) | [GQL]; [ON-page]; [S3-list]; [GH] tree |
| 4 | ~120 MB per person, so 20 people ≈ 2.5 GB | **Partly correct** | Mean per subject 130.8 MB, but bimodal: 97.5 MB for the 400 one-session people, 194.8 MB for the 208 two-session people (range 94.1 to 214.5 MB). The first 20 IDs (sub-001..sub-020) total 2.163 GB; 20 two-session people (sub-001..sub-075) total 3.883 GB; 20 × mean = 2.6 GB | VERIFIED (computed from S3 listing; one size cross-checked against the git-annex key `SHA256E-s23936896--…` on GitHub) | [S3-list]; [GH] tree |
| 5 | Set up for DataLad so selected subjects can be fetched | **Confirmed** | Repo is a git-annex/DataLad dataset (`.datalad/config` with dataset id 39317c19-…; EDFs are annex symlinks, mode 120000, 3,264 of them); git-annex branch registers an S3 special remote `s3-PUBLIC` with `autoenable=true`, bucket `openneuro.org`, prefix `ds005385/`; the location log of a sample EDF key lists that remote. OpenNeuro docs say public annexed objects are served from a preconfigured S3 remote | VERIFIED (config); not exercised (no `datalad get` run) | [GH] annex remote; [GH] tree; https://docs.openneuro.org/git |
| 6 | participants.tsv and participants.json at top level | **Confirmed** | Both at the dataset root (19,398 B and 962 B); byte-identical on S3 and on GitHub tag 1.0.3 | VERIFIED (2 sources) | [S3-ptsv]; [S3-pjson]; https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/1.0.3/participants.tsv |
| 7 | Raw recordings at 1000 Hz | **Confirmed** | `SamplingFrequency: 1000` in every sampled `_eeg.json`; README and paper state 1000 Hz with a 250 Hz online low-pass and no online high-pass; EDF byte sizes fit exactly 64 ch × 1000 samples/s (+1 extra signal) per 1-s record for all 3,264 files | VERIFIED (sidecar + paper + size arithmetic) | [S3-eegjson]; [S3-README]; [Paper]; [S3-list] |
| 8 | EDF headers may contain invalid physical min/max values that should be ignored | **Confirmed that the authors say so**; impact unverified | README Notes section says this; the note was **added in 1.0.3** (2025-05-05) and is absent from 1.0.2 and from the paper. The EDF files themselves did not change in 1.0.3 (only CHANGES, README.md, dataset_description.json changed). MNE cannot simply "ignore" physical min/max: it uses them to scale every sample (see Known issues) | VERIFIED (README, diff); impact UNVERIFIED (no EDF header read) | [S3-README]; https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/1.0.2/README.md ; [GH] compare |
| 9 | "Later recordings" per person usable for login testing | **Confirmed** | Every subject has 4 resting files in ses-1 (EC/EO × pre/post, about 2 h apart); 208 also have the same 4 files in ses-2, 4–8 years later (mode 5 years) | VERIFIED | [S3-list]; [S3-sess]; [Paper] |
| 10 | Recording year is available so age and sex can be tabulated by recording year | **Confirmed, but location differs** | Year only (no month/day), per session, in `sub-XXX/sub-XXX_sessions.tsv` (columns `session_id`, `recording_year`); none missing. Not in participants.tsv. Tables below | VERIFIED | [S3-sess]; [S3-README] |

### Inferences
- The supervisor's per-person estimate seems to have been derived from the overall mean; for planning, use 98 MB for one-session people and 195 MB for two-session people.

### Gaps
- Whether the "invalid" physical min/max actually distort amplitudes is not known (see Known issues).

---

## License, access conditions, URLs and ethics

### Takeaway
All machine-readable metadata say CC0, and anonymous S3/GitHub access works without registration. The paper itself is CC BY 4.0 (that is the article licence, not the data licence) and has no separate data-licence statement. No discrepancy about the data licence, only wording differences.

### Cited Findings

| Item | Value | Label | Source |
|---|---|---|---|
| `License` field in dataset_description.json | `CC0` (same in v1.0.0, v1.0.2, v1.0.3) | VERIFIED | [S3-dd]; https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/1.0.0/dataset_description.json |
| License on OpenNeuro page | CC0 | VERIFIED | [ON-page] |
| GraphQL snapshot description License | CC0 | VERIFIED | [GQL] |
| README "data user agreement" | CC0 after a 36-month grace period (this mirrors OpenNeuro's standard upload terms; dataset is public since 2024) | VERIFIED | [S3-README]; [ON-page] (upload terms text) |
| Paper data statement | "Data Records" section points to OpenNeuro ds005385 with DOI of **v1.0.2**; no explicit data-licence sentence; "Code availability: n/a" | VERIFIED | [Paper] |
| Paper (article) licence | Creative Commons Attribution 4.0 (CC BY 4.0) for the article text/figures | VERIFIED | [Paper] |
| OpenNeuro user agreement | Signing in on OpenNeuro asks users to affirm they will not try to re-identify participants and will not recontact them; anonymous S3 downloads do not show this, but the rule is good practice | VERIFIED (text on page) | [ON-page]; [ON-dl] |
| Registration needed? | No: all metadata here was fetched anonymously from S3 and GitHub | VERIFIED | [S3-list]; [GH] |
| Ethics | Written informed consent; Declaration of Helsinki; approved by the IfADo ethics committee, approval numbers A93-1 (baseline) and A93-3 (follow-up) | VERIFIED | [Paper] |
| Trial registration | ClinicalTrials.gov NCT05155397 (study registry entry; not opened) | VERIFIED as cited; registry page not opened | [S3-README]; [Paper] |
| OpenNeuro "Ethics Approvals" field | Empty on the page | VERIFIED | [ON-page] |
| Dataset DOI (current) | doi:10.18112/openneuro.ds005385.v1.0.3 (README text still cites the v1.0.0 DOI; paper cites v1.0.2) | VERIFIED | [S3-dd]; [S3-README]; [Paper] |
| Citation suggested by OpenNeuro | Wascher, Schneider, Gajewski, Getzmann (2025), OpenNeuro dataset, DOI above; also cite the paper | VERIFIED | [ON-page] |
| URL checks | OpenNeuro 1.0.3 page and Nature article both returned HTTP 200 at the requested URL (no redirect), accessed 2026-11-28 | VERIFIED | [ON-page]; [Paper] |
| Usage statistics | 1,839 downloads, 36,273 views (GraphQL `analytics`) | VERIFIED | [GQL] |

### Inferences
- For the student's report: cite the dataset DOI v1.0.3 plus the paper; CC0 needs no attribution legally, but academic citation is still expected.

### Gaps
- The ClinicalTrials.gov entry and the JMIR protocol paper (Gajewski et al. 2022, doi 10.2196/32352) were not opened.

---

## Versions and CHANGES

### Takeaway
1.0.3 (2025-05-05) is the latest snapshot and equals the GitHub `main` head (commit 6a558cd); all four versions have the same EEG files, and later versions only changed README/funding/DOI text.

### Cited Findings

| Version | Created | CHANGES entry (paraphrased) | Size (bytes) / files | Label | Source |
|---|---|---|---|---|---|
| 1.0.0 | 2024-07-31 | first snapshot, made to obtain a DOI | 79,529,430,161 / 17,541 | VERIFIED | [S3-CHANGES]; [GQL] |
| 1.0.1 | 2024-07-31 | README.md updated (filled in accession number and DOI) | 79,529,430,227 / 17,541 | VERIFIED | [S3-CHANGES]; [GQL]; GitHub raw README at 1.0.0 vs 1.0.2 |
| 1.0.2 | 2024-07-31 | funding text corrected (version cited by the paper) | 79,529,430,263 / 17,541 | VERIFIED | [S3-CHANGES]; [GQL]; [Paper] |
| 1.0.3 | 2025-05-05 | README.md updated: adds the EDF physical min/max note; DOI bumped | 79,529,430,433 / 17,541 | VERIFIED | [S3-CHANGES]; [GQL]; [GH] compare (only CHANGES, README.md, dataset_description.json modified) |
| Latest? | GraphQL `latestSnapshot.tag` = 1.0.3; GitHub tags 1.0.0–1.0.3; `main` head = tag 1.0.3 = 6a558cd585; OpenNeuro page also lists a "Draft 2025-05-05" (no newer snapshot) | | | VERIFIED | [GQL]; [GH] tags; https://api.github.com/repos/OpenNeuroDatasets/ds005385/branches/main ; [ON-page] |
| Deprecated? | `deprecated: null` for 1.0.3 | | | VERIFIED | [GQL] |

### Inferences
- Because EEG files are unchanged since 1.0.0, any of the four versions gives identical signals; S3 (which serves the latest files) therefore matches 1.0.3. S3 LastModified for README/CHANGES/dataset_description is 2025-05-05, consistent with 1.0.3 [S3-list].

### Gaps
- None.

---

## participants.tsv / participants.json and computed tables

### Takeaway
608 rows, 8 columns; age is exact integer years (20–70), sex is F/M with no missing values; the only missing values are 2 handedness entries and `late_ses2` for the 400 one-session people. `age` is age at **baseline (session 1)**: this is not stated in the JSON, but is strongly supported by the data (below).

### Cited Findings

**Columns (participants.json, paraphrased descriptions)** — VERIFIED — [S3-pjson]; [S3-ptsv]

| Column | Description (paraphrase) | Coding | Missing |
|---|---|---|---|
| participant_id | subject ID | `sub-001`…`sub-608` | 0 |
| sex | sex of participant | `F` = female, `M` = male | 0 |
| age | age of participant, unit years | integer, 51 distinct values 20…70 (not binned) | 0 |
| handedness | from Edinburgh Handedness Inventory; left if laterality quotient ≤ 0, right if > 0 | `right` 566 / `left` 40 / `n/a` 2 (sub-074, sub-518) | 2 |
| session1 | took part in session 1 | `yes` for all 608 | 0 |
| late_ses1 | count of "late triggers" in session-1 files; authors say such files are probably not continuous | integer; 91 subjects non-zero, max 2,370 | 0 |
| session2 | took part in session 2 | `yes` 208 / `no` 400 | 0 |
| late_ses2 | as above for session 2 | integer; 10 of 208 non-zero, max 136 | 400 (`n/a` = no ses-2) |

No session, date, or year column in participants.tsv. No `*_scans.tsv` files exist. Per-subject `sub-XXX/sub-XXX_sessions.tsv` has `session_id` and `recording_year` (sessions.json: "year of recording", unit year) — VERIFIED — [S3-sess]; [S3-list]. `session2` flag agrees with sessions.tsv for 608/608 subjects (computed).

**Is `age` the age at session 1 or session 2? → session 1 (baseline).** Label: PLAUSIBLE (strong inference; no file states it explicitly).
- participants.json just says age in years, with no session reference [S3-pjson].
- The paper's baseline sample description (N 608, range 20–70, mean 44.1, SD 14.5) matches participants.tsv exactly (mean 44.07, SD 14.51) [Paper]; computed from [S3-ptsv].
- If `age` were the session-2 age, 8 of the 208 follow-up subjects (e.g., sub-105: age 22, ses-1 2019, ses-2 2024) would have been under 20 at baseline, contradicting the 20–70 inclusion range [S3-ptsv]; [S3-sess]; [Paper].
- Approximate age at session 2 = age + (year2 − year1): range 27–75, mean 52.2 (year precision only, so ±1 year) — computed.

**Overall age (N = 608)** — VERIFIED (computed; matches paper) — [S3-ptsv]; [Paper]

| Stat | All | Female (n=376) | Male (n=232) |
|---|---|---|---|
| min / max | 20 / 70 | 20 / 70 | 20 / 70 |
| mean | 44.07 | 42.95 | 45.88 |
| SD (sample) | 14.51 | 14.36 | 14.60 |
| median | 46 | 45 | 47 |

**Age decade × sex (all 608, baseline age)** — VERIFIED (computed) — [S3-ptsv]. Note that the "70" bin holds only 70-year-olds.

| Age bin | F | M | Total | % F |
|---|---|---|---|---|
| 20–29 | 98 | 39 | 137 | 71.5 |
| 30–39 | 59 | 52 | 111 | 53.2 |
| 40–49 | 73 | 38 | 111 | 65.8 |
| 50–59 | 92 | 48 | 140 | 65.7 |
| 60–69 | 48 | 47 | 95 | 50.5 |
| 70 | 6 | 8 | 14 | 42.9 |
| **Total** | **376** | **232** | **608** | **61.8** |

**Two-session subset (n = 208)** — VERIFIED (computed; matches paper's 130 F / 78 M, 201 right / 7 left) — [S3-ptsv]; [Paper]

| Group | n | % F | baseline age mean (SD), range |
|---|---|---|---|
| two sessions | 208 | 62.5 | 47.00 (13.74), 20–70 |
| one session | 400 | 61.5 | 42.54 (14.68), 20–70 |

| Age bin (two-session) | 20–29 | 30–39 | 40–49 | 50–59 | 60–69 | 70 |
|---|---|---|---|---|---|---|
| F | 24 | 20 | 33 | 31 | 18 | 4 |
| M | 8 | 13 | 15 | 20 | 19 | 3 |

**Session-1 recording year × sex and age** — VERIFIED (computed from all 608 sessions.tsv) — [S3-sess]; [S3-ptsv]

| ses-1 year | n | F | M | % F | age mean | age SD | age min–max |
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

**Session-1 year × age decade (counts)** — VERIFIED (computed) — [S3-sess]; [S3-ptsv]

| year | 20–29 | 30–39 | 40–49 | 50–59 | 60–69 | 70 |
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

**Session-2 year (n = 208)** — VERIFIED (computed) — [S3-sess]

| ses-2 year | n | F | M | baseline-age mean |
|---|---|---|---|---|
| 2021 | 15 | 10 | 5 | 43.67 |
| 2022 | 73 | 45 | 28 | 46.88 |
| 2023 | 62 | 38 | 24 | 43.84 |
| 2024 | 58 | 37 | 21 | 51.40 |

Gap ses-2 − ses-1 (years): 4 → 6 people, 5 → 166, 6 → 31, 7 → 4, 8 → 1; mean 5.17 — VERIFIED (computed) — [S3-sess].

Minor discrepancy: README and paper say baselines ran 2016–2023, but sub-163 has ses-1 year 2024 [S3-README]; [Paper]; https://s3.amazonaws.com/openneuro.org/ds005385/sub-163/sub-163_sessions.tsv — VERIFIED.

### Inferences
- Subject IDs are not in chronological order (each block of 100 IDs mixes all years 2016–2023), so taking "the first N IDs" does not bias toward early years — computed from [S3-sess].

### Gaps
- No month/day of recording, education, or other covariates in the public files.

---

## Recording inventory per person

### Takeaway
Per session: 4 EDF recordings (EyesClosed/EyesOpen × acq-pre/acq-post), always EC before EO, pre and post about 2 hours apart; ~3 min each (median 184 s). 64 EEG channels, FCz reference, AFz ground, 1000 Hz, 50 Hz mains, BrainAmp DC; sidecars show no device change across 2016–2024. No derivatives, no EOG channels, no electrode coordinates.

### Cited Findings

| Item | Value | Label | Source |
|---|---|---|---|
| Sessions | `ses-1` for 608; `ses-2` for 208; no other sessions | VERIFIED | [S3-list]; [GQL] (`sessions` 1,2) |
| Tasks (file labels) | `task-EyesClosed`, `task-EyesOpen`; `acq-pre`, `acq-post`; no `run-` entity | VERIFIED | [S3-list] |
| TaskName in sidecar | `RestingState` (OpenNeuro lists this as the only task; this does not match the filename task labels, a BIDS inconsistency) | VERIFIED | [S3-eegjson]; [ON-page] |
| Files per condition | 5: `_eeg.edf`, `_eeg.json`, `_channels.tsv`, `_events.tsv`, `_events.json` → 20 per session folder (paper says 16 and names `_channel.tsv`/`_event.tsv`; actual names are plural and `_events.json` exists) | VERIFIED | [S3-list]; [Paper] |
| Order and timing | EC always first, then EO; pre block, ~2 h cognitive battery (5 tasks), post block; testing in the morning | VERIFIED | [Paper]; [S3-README] |
| Counts | 3,264 EDF = 608×4 (ses-1) + 208×4 (ses-2); 400 people have 4 files, 208 have 8 | VERIFIED | [S3-list] |
| Duration | Planned 3 min; `RecordingDuration` e.g. 184 s (sub-001 ses-1 EC pre), 60 s (sub-230 ses-1 EC pre), 293 s (sub-008 ses-1 EC post). From EDF sizes for all files: EC median 184 s, mean 188.0, range 60–294 (128 files > 200 s); EO median 184 s, mean 186.6, range 173–261; only 1 file < 120 s (sub-230 ses-1 EC pre, 60 s) | VERIFIED for sidecars; PLAUSIBLE for the size-derived values (formula below, checked against 6 sidecars) | [S3-eegjson]; https://s3.amazonaws.com/openneuro.org/ds005385/sub-230/ses-1/eeg/sub-230_ses-1_task-EyesClosed_acq-pre_eeg.json ; [S3-list] |
| EDF layout (derived) | Every EDF size = 16,896 + n × 130,000 bytes (all 3,264 files). This fits a 256×(1+65)-byte header and 1-s records of 65 signals × 1000 samples × 2 bytes, i.e. 64 EEG + 1 extra signal (probably an EDF+ annotations signal) | PLAUSIBLE (arithmetic inference; header not read) | [S3-list] |
| Channels | 64 EEG, all `EEG`, unit µV, 10-20 labels Fp1…PO8 incl. TP9/TP10, FT9/FT10, PO9/PO10, CPz, POz; FCz absent (reference); `EOGChannelCount` 0; no `status` column (no bad-channel marks) | VERIFIED | [S3-chan]; [S3-eegjson] |
| Channel filters | `low_cutoff` DC, `high_cutoff` 250 in 3,242 files; `n/a` in 22 files (e.g., sub-007 ses-1 EO post) | VERIFIED | [S3-chan]; https://s3.amazonaws.com/openneuro.org/ds005385/sub-007/ses-1/eeg/sub-007_ses-1_task-EyesOpen_acq-post_channels.tsv ; [S3-list] |
| Montage files | No `*_electrodes.tsv` or `*_coordsystem.json` anywhere | VERIFIED | [S3-list] |
| Reference / ground | `EEGReference` FCz; `EEGGround` AFz | VERIFIED | [S3-eegjson]; [Paper] |
| Sampling / filters | 1000 Hz; online 250 Hz low-pass; no online high-pass; `SoftwareFilters` n/a; impedances < 10 kΩ | VERIFIED | [S3-eegjson]; [Paper] |
| PowerLineFrequency | 50 Hz | VERIFIED | [S3-eegjson] |
| Amplifier / cap | `Manufacturer` BrainProducts, `ManufacturersModelName` BrainAmp DC; sidecar `CapManufacturer` EasyCap with model "actiCAP 64", while README/paper describe an actiCap system from Brain Products (metadata inconsistency in the cap maker field) | VERIFIED | [S3-eegjson]; [S3-README]; [Paper] |
| Device change over time? | Sidecars from sub-001 (2017, 2022), sub-008, sub-230, sub-498 ses-2, sub-600 are identical except `RecordingDuration`; 3,263 of 3,264 `_eeg.json` are 1,087 bytes (the other 1,086 bytes = 2-digit duration). No device change is documented; procedure at follow-up stated to be identical | VERIFIED for sampled files; PLAUSIBLE for all (size evidence) | [S3-eegjson]; [S3-list]; [Paper] |
| Format | EDF (`.edf`), raw, not preprocessed | VERIFIED | [S3-list]; [Paper] |
| Derivatives | None (no `derivatives/` folder; GraphQL `dataProcessed` null/false) | VERIFIED | [S3-list]; [GQL] |
| Recording type | `continuous` in sidecar, but see discontinuities below | VERIFIED | [S3-eegjson] |

### Inferences
- With no electrodes file, the student must set a standard template montage (e.g., a 10-20/10-05 template in MNE) and add FCz as the reference when re-referencing.

### Gaps
- Exact EDF signal labels, the identity of the 65th signal, and header physical/digital ranges were not checked (that would require reading EDF bytes).

---

## Sizes and download estimates

### Takeaway
One resting file is about 24 MB (median 23.9 MB); one session is about 97 MB; the whole dataset is 74.07 GiB. Eyes-closed files alone are 39.9 GB.

### Cited Findings
All VERIFIED (computed from the full S3 listing, 17,543 objects; one key size cross-checked against the GitHub annex key) — [S3-list]; [GH] tree; [GQL].

| Quantity | Value |
|---|---|
| Total (snapshot) | 79,529,430,433 B = 74.07 GiB = 79.53 GB; 17,541 files (OpenNeuro); 17,543 S3 objects |
| EDF files | 3,264 files, 79.52 GB total; mean 24.36 MB, median 23.94 MB, SD 1.30 MB, min 7.82 MB (sub-230 ses-1 EC pre), max 38.24 MB (sub-008 ses-1 EC post) |
| Sidecars | channels.tsv 1.2 KB, eeg.json 1.1 KB, events.tsv 35 B–15 KB, events.json 237 B; sessions.tsv 37–48 B |
| Per condition (all subjects) | ses-1 EC pre 14.84 GB, EC post 14.97, EO pre 14.77, EO post 14.81; ses-2 EC pre 5.04, EC post 5.06, EO pre 5.01, EO post 5.02 |
| Per subject | mean 130.8 MB; median 98.4 MB; one-session 97.5 MB (n=400); two-session 194.8 MB (n=208) |
| 3 subjects (sub-001..003; 1 has ses-2) | everything 0.390 GB; EC only 0.197 GB; ses-1 EC pre+post 0.150 GB |
| 20 subjects (sub-001..020; 2 have ses-2) | everything 2.163 GB; EC only 1.091 GB; ses-1 EC pre+post 0.995 GB |
| 3 two-session subjects (sub-001, 005, 028) | everything 0.584 GB; EC pre ses-1 + ses-2 0.145 GB; all EC 0.290 GB |
| 20 two-session subjects (sub-001…sub-075, list in commands section) | everything 3.883 GB; EC pre ses-1 + ses-2 0.975 GB; all EC 1.939 GB |
| All eyes-closed EDFs | 1,632 files, 39.91 GB |
| All ses-1 EC pre | 608 files, 14.84 GB |

### Inferences
- A full cross-session EC study on all 208 two-session people (EC pre+post, both sessions) would be about 208 × 4 × 24.4 MB ≈ 20 GB; EC pre only in both sessions ≈ 10 GB (= 5.04 + share of ses-1 EC pre for those 208; derived, not separately summed).

### Gaps
- None for sizes.

---

## Known issues (EDF header, discontinuities, validator, MNE behaviour)

### Takeaway
The authors warn that EDF physical min/max may be invalid (note added in v1.0.3), but MNE's `read_raw_edf` always uses those fields to scale data and only patches a zero physical range, so "ignoring" them is not automatic. About 1.5% of recordings are discontinuous (multiple `boundary` events) and 140 files contain stray trigger codes. The validator reports 0 errors and 50,000 warnings (warnings only, none about EDF ranges).

### Cited Findings

| Issue | Finding | Label | Source |
|---|---|---|---|
| EDF physical min/max | README Notes say header physical max/min may hold invalid values that should be ignored; added in 1.0.3 (absent in 1.0.2 README and in the paper); data files unchanged since 1.0.0 | VERIFIED | [S3-README]; https://raw.githubusercontent.com/OpenNeuroDatasets/ds005385/1.0.2/README.md ; [GH] compare; [Paper] |
| What the EDF+ spec requires | Physical max must differ from physical min (also for the annotations signal) | VERIFIED | https://www.edfplus.info/specs/edfplus.html |
| MNE `read_raw_edf` behaviour | Scale factor per channel = (physical_max − physical_min)/(digital_max − digital_min), offset = physical_min − digital_min × scale. Only if the physical range is exactly 0 does MNE warn ("Physical range is not defined…") and set the range to 1; a non-finite or zero digital range likewise triggers a warning and range 1. Otherwise header values are trusted as-is. No reader option to override physical ranges is documented | VERIFIED (current `main` source, latest edf.py commit 2026-09-18, roughly lines 998–1015 and 1172–1178; reader docs list no such option) | https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py ; https://mne.tools/stable/generated/mne.io.read_raw_edf.html |
| MNE: record count mismatch | If the header record count disagrees with the file size, MNE warns and infers the count from file size | VERIFIED | https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py |
| Discontinuities | events.tsv has a `boundary` at onset 1 ms in every file; 50 of 3,264 files have >1 boundary (36 with 2; max 23), e.g., sub-005 ses-2 EC pre has 6. By condition: ses-1 EC post 10, EC pre 8, EO post 8, EO pre 15; ses-2 2–3 each | VERIFIED (computed from all events.tsv) | [S3-events]; https://s3.amazonaws.com/openneuro.org/ds005385/sub-005/ses-2/eeg/sub-005_ses-2_task-EyesClosed_acq-pre_events.tsv |
| Stray triggers | 140 files contain non-boundary events (codes `S  1`…`S255`, e.g., sub-008 ses-1 EC pre); participants.tsv `late_ses1` non-zero for 91 subjects, `late_ses2` for 10; participants.json says such datasets are probably not continuous | VERIFIED | [S3-events]; [S3-pjson]; [S3-ptsv] |
| Duration outliers | 1 file of 60 s (sub-230 ses-1 EC pre); 192 files > 200 s (max 294 s) | VERIFIED (sidecars) / PLAUSIBLE (size-derived for all) | [S3-eegjson]; [S3-list] |
| BIDS validator | Valid, 0 errors, 50,000 warnings (looks capped): SIDECAR_KEY_RECOMMENDED 43,262; TSV_COLUMN_TYPE_REDEFINED 3,667 (sessions.tsv); TSV_VALUE_INCORRECT_TYPE_NONREQUIRED 3,068 (channels.tsv, likely "DC" in a numeric cutoff column); JSON_KEY_RECOMMENDED 3. Nothing about EDF ranges | VERIFIED | [GQL] `validation`; [ON-page] |
| Bad / flat channels | Not annotated (no `status` column, no derivatives); paper's validation is reliability only (alpha-power ICC 0.92–0.94 EC, 0.87–0.90 EO in 370 people; microstate retest reliability in 583) | VERIFIED (absence) | [S3-chan]; [Paper] |
| Line noise | Mains 50 Hz; no notch applied online; no measurement reported | VERIFIED (metadata); no line-noise analysis found | [S3-eegjson]; [Paper] |
| Public issue trackers | GitHub mirror has no issues; no dataset-specific MNE or forum report found; one web search returned nothing relevant | VERIFIED (GitHub); search negative | https://api.github.com/repos/OpenNeuroDatasets/ds005385/issues?state=all |

### Inferences
- If a header has a wrong but non-zero physical range, MNE will silently produce wrongly scaled µV values for that channel. Because biometric templates often use log band power, a per-channel constant gain error turns into an additive offset per channel. That could act as a recording-specific "fingerprint" (helping same-recording matching) or as noise (hurting cross-session matching). Sanity check before feature extraction: per channel and per file, compare robust amplitude (median absolute value, or 1–40 Hz RMS) against typical scalp EEG (tens of µV), and flag channels that are orders of magnitude off or clipped at the header limits.
- A cheap header-only check (not run here, out of scope) would be an HTTP Range request for bytes 0–16,895 of one EDF from S3, then parse the 64 physical/digital min/max fields.

### Gaps
- Actual header values, and whether invalid ranges also clip samples, are UNVERIFIED.

---

## Selective download commands (verified flags, real file names)

### Takeaway
All three routes work without an account. AWS CLI and openneuro-py fetch files directly; DataLad clones the small git repo and then `datalad get` pulls only the chosen EDFs from the auto-enabled public S3 remote.

### Cited Findings

| Tool | Facts confirmed | Label | Source |
|---|---|---|---|
| AWS CLI | `--exclude`/`--include` can repeat; later filters win; to fetch a subset, exclude everything first and then include; patterns support `*`, `?`, `[seq]`, `[!seq]` and match against the full path under the source prefix | VERIFIED | https://docs.aws.amazon.com/cli/latest/reference/s3/ |
| AWS CLI anonymous access | `--no-sign-request` for public bucket `s3://openneuro.org` | PLAUSIBLE (standard global AWS CLI flag; not on the page I opened; bucket is anonymously listable, as shown by my curl listing) | [S3-list] |
| openneuro-py | CLI `openneuro-py download` with `--dataset`, `--tag`, `--target-dir`, `--include` (repeatable), `--exclude` (repeatable), plus `--source` (openneuro or nemar), `--max-concurrent-downloads`, `--verify-hash/--verify-size`; a few essential BIDS files are always added; resumes interrupted downloads; PyPI latest 2026.9.1; runnable via `uvx openneuro-py@latest` | VERIFIED (source `_cli.py` on main + README) | https://raw.githubusercontent.com/openneuro-py/openneuro-py/main/src/openneuro/_cli.py ; https://github.com/hoechenberger/openneuro-py (README) ; https://pypi.org/pypi/openneuro-py/json |
| openneuro-py patterns | Glob with gitignore-style rules (bare pattern matches basenames at any depth; a directory pattern includes everything under it; leading `/` anchors to the root) | VERIFIED for current main source; PLAUSIBLE for the released 2026.9.1 | https://raw.githubusercontent.com/openneuro-py/openneuro-py/main/src/openneuro/_glob.py |
| DataLad | `datalad get PATH…` fetches the content of the named files or directories (recursive inside a dataset); `-J` for parallel jobs; `-n` gets dataset handles only; clone is a separate command | VERIFIED | https://docs.datalad.org/en/stable/generated/man/datalad-get.html |
| GitHub mirror | Clone URL `https://github.com/OpenNeuroDatasets/ds005385.git`, tag `1.0.3` = `main` head 6a558cd; annex S3 remote `s3-PUBLIC` autoenable=true | VERIFIED | [ON-page]; [GH] tags; [GH] annex remote |
| OpenNeuro git endpoint | `openneuro.org/api/git/...` needs authentication (anonymous clones are described as a future feature), so use the GitHub mirror | VERIFIED | https://docs.openneuro.org/git |
| OpenNeuro CLI (Deno) | `openneuro download <accession> <dir>` creates a DataLad dataset; then `datalad get`/`git-annex get` on chosen paths; needs `openneuro login` with an API key; no per-file include flag documented | VERIFIED | https://docs.openneuro.org/packages/openneuro-cli.html |

**Commands** (file names taken from the S3 listing; bash/zsh syntax; PowerShell users should put each glob in quotes for AWS/openneuro-py, and run DataLad from Git Bash/WSL). Commands are built from the docs above; I did not run any of them (no data download allowed).

AWS CLI, 3 subjects, everything:
```bash
aws s3 sync --no-sign-request s3://openneuro.org/ds005385 ds005385 \
  --exclude "*" \
  --include "dataset_description.json" --include "participants.*" --include "README.md" --include "CHANGES" \
  --include "sub-001/*" --include "sub-002/*" --include "sub-003/*"
```
AWS CLI, eyes-closed only (all sessions) plus sessions files, for the first 20 two-session people:
```bash
SUBS="sub-001 sub-005 sub-028 sub-033 sub-038 sub-041 sub-044 sub-046 sub-047 sub-048 sub-049 sub-050 sub-051 sub-052 sub-053 sub-054 sub-059 sub-060 sub-073 sub-075"
ARGS=(--exclude "*" --include "participants.*" --include "dataset_description.json")
for s in $SUBS; do ARGS+=(--include "$s/${s}_sessions.*" --include "$s/ses-*/eeg/${s}_ses-*_task-EyesClosed_*"); done
aws s3 sync --no-sign-request s3://openneuro.org/ds005385 ds005385 "${ARGS[@]}"
```
(about 1.94 GB; EC pre only in both sessions: replace `task-EyesClosed_*` by `task-EyesClosed_acq-pre_*`, about 0.98 GB). Note that S3 holds the latest snapshot, which equals 1.0.3 for all EEG files.

openneuro-py, pinned to 1.0.3:
```bash
openneuro-py download --dataset=ds005385 --tag=1.0.3 --target-dir=ds005385 \
  --include=sub-001 --include=sub-002 --include=sub-003
openneuro-py download --dataset=ds005385 --tag=1.0.3 --target-dir=ds005385 \
  --include="sub-001/ses-*/eeg/*task-EyesClosed*" --include="sub-005/ses-*/eeg/*task-EyesClosed*"
```
DataLad from the GitHub mirror:
```bash
datalad clone https://github.com/OpenNeuroDatasets/ds005385.git ds005385   # metadata + annex pointers only
cd ds005385
git checkout 1.0.3        # optional: main already equals tag 1.0.3 (6a558cd)
datalad get -J 4 sub-001 sub-005 sub-028                                         # whole subjects
datalad get sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.edf \
            sub-001/ses-2/eeg/sub-001_ses-2_task-EyesClosed_acq-pre_eeg.edf      # single files
datalad get sub-00[1-3]/ses-*/eeg/*task-EyesClosed*_eeg.edf                      # shell glob over annex symlinks
```

### Inferences
- On Windows, git-annex usually puts clones into an "adjusted" branch; checking out a tag there can be awkward. Since `main` already equals 1.0.3, skipping the checkout avoids the problem. Not tested.

### Gaps
- None of the commands were executed. `--no-sign-request` was not confirmed on an AWS page I opened.

---

## Metadata confounds (age, sex, recording year, device)

### Takeaway
The cohort is 61.8% female, with more women in 20–29 (71.5%) and fewer in 60–70. Age and sex are only weakly related overall (r ≈ 0.10). Recording year is confounded with age: late baselines (2021–2023, n = 38) are mostly young adults and 2019 is the oldest year. No device change is documented.

### Cited Findings

| Confound | Value | Label | Source |
|---|---|---|---|
| Majority-sex baseline | always predicting "F" gives accuracy 376/608 = 0.618 (balanced accuracy 0.5) | VERIFIED (computed) | [S3-ptsv] |
| Mean-age baseline | predicting mean 44.07 gives MAE 12.76 y, RMSE 14.50 y; median predictor (46) MAE 12.71 y | VERIFIED (computed) | [S3-ptsv] |
| Age–sex relationship | males slightly older (45.9 vs 43.0 y); point-biserial r(age, male) = 0.098; % female by decade: 71.5, 53.2, 65.8, 65.7, 50.5, 42.9 | VERIFIED (computed) | [S3-ptsv] |
| Age × recording year | ses-1 mean age by year: 40.4 (2016), 44.7, 42.0, 49.5 (2019), 46.2, 27.6 (2021), 33.2, 32.5 (2023); 2021–2024 baselines: 26 of 39 aged 20–29 | VERIFIED (computed) | [S3-sess]; [S3-ptsv] |
| Sex × recording year | % F ranges 46–69% by year (small years noisy) | VERIFIED (computed) | [S3-sess]; [S3-ptsv] |
| Follow-up selection | two-session people are older at baseline (47.0 vs 42.5 y) with similar sex ratio (62.5% vs 61.5% F) | VERIFIED (computed) | [S3-ptsv] |
| Recording-quality markers | discontinuities/late triggers (see above) are per file and could correlate with year | VERIFIED (existence); correlation not checked | [S3-ptsv]; [S3-events] |
| Device / site | single site (IfADo Dortmund); same amplifier model and identical sidecars across years; follow-up said to use the same procedure | VERIFIED (metadata) | [S3-eegjson]; [Paper] |
| Recording duration | varies 60–294 s; could leak identity or condition if not cropped to a fixed length | PLAUSIBLE (derived sizes) | [S3-list] |

### Inferences
- For "do protections hide sex/age?" attacks, report balanced accuracy (or AUC) for sex and MAE vs the 12.7-year baseline for age; plain accuracy below 0.62 is no better than guessing "female".
- Stratify or match on age when testing sex inference (and the reverse), because both classes differ slightly in age. If recording year is used as a split, note the young 2021–2024 baseline subgroup.
- Crop every recording to a fixed length (e.g., the first 170 s; only one file is shorter, 60 s) so duration cannot leak.

### Gaps
- Day-level timing, time of day per session (only "morning" stated), and per-year hardware serials are not available.

---

## Login-test (EER) feasibility

### Takeaway
A realistic login test is possible: 608 people offer same-session, different-time probes (pre vs post, about 2 h apart, after a fatiguing 2-h battery), and 208 offer true long-term probes (session 2, 4–8 years later). Same-recording splits will give strongly optimistic EERs; the literature consistently reports large losses across sessions.

### Cited Findings

| "Later recording" type | Gap | People | Label | Source |
|---|---|---|---|---|
| Same recording, later time window (time split) | seconds–minutes | 608 (all, both conditions) | VERIFIED (structure) | [S3-list] |
| EC → EO in same block | ~3 min | 608 | VERIFIED | [Paper] |
| acq-pre → acq-post (same condition, same cap mounting) | ~2 h, after 2-h cognitive battery | 608 (ses-1); 208 (ses-2) | VERIFIED | [Paper]; [S3-list] |
| ses-1 → ses-2 (new cap mounting) | 4–8 years (mode 5) | 208 | VERIFIED | [S3-sess] |

Literature on cross-session effects (abstracts only, so labelled PLAUSIBLE):
- In the M3CV database (106 people, 95 with two sessions on different days), the authors show performance drops for cross-session and cross-task tests compared with within-session — PLAUSIBLE — https://doi.org/10.1016/j.neuroimage.2022.119666
- Training and testing on the same single recording can overestimate EEG verification performance; using several distinct sessions for training improves robustness (resting EO, 29 people × 20 sessions) — PLAUSIBLE — https://doi.org/10.3390/s23042057
- Strict zero-shot cross-session transfer on M3CV dropped Rank-1 accuracy to about 2–5% and verification AUC to about 0.53–0.56 for all model families tested, despite near-perfect within-session results — PLAUSIBLE — https://doi.org/10.3390/s26175471
- With a small amount of target-session calibration, cross-day verification EER of about 1% was reported; the same authors stress window-level leakage as a source of optimistic results — PLAUSIBLE — https://doi.org/10.3390/s26154811
- Spectral band-power features carry stable subject identity that supports cross-session recognition over months, and naive segment-level splits inflate downstream classification through identity leakage — PLAUSIBLE — https://doi.org/10.3390/s26196180
- A cross-session test dropped accuracy from about 97% (in-session) to about 34%, with eyes-closed rest the most stable paradigm — PLAUSIBLE — https://doi.org/10.1038/s41598-026-36840-4
- Review: temporal stability and psychological/physiological state changes are main obstacles for EEG biometrics — PLAUSIBLE — https://doi.org/10.3389/fninf.2018.00066
- Within this dataset, alpha-power ICC across the four session-1 recordings is 0.92–0.94 (EC) and 0.87–0.90 (EO), and microstate measures remain reliable across sessions — VERIFIED as reported by the authors (underlying studies Metzen 2022, doi 10.1007/s00429-021-02399-1, and Kleinert 2024, doi 10.1007/s10548-023-00982-9, not opened) — [Paper]; [S3-README]

**Proposed enrollment/probe protocols** (expected EER ordering is my inference from the sources above)

| ID | Enrollment | Probe | N | Expected effect on EER |
|---|---|---|---|---|
| P0 (sanity only) | first half of ses-1 EC pre | second half of same file (non-overlapping windows, no shared epochs) | 608 | Lowest, optimistic: same cap, impedances, state. Report only as an upper bound |
| P1 | ses-1 EC pre | ses-1 EC post (~2 h later, post battery) | 608 | Higher than P0: same mounting but fatigue/arousal shift after the battery; a fair "same-day login" |
| P2 | ses-1 EC pre | ses-1 EO pre (or EO post) | 608 | Condition shift (alpha blocking with eyes open) usually costs more than P1; tests robustness to user state |
| P3 (main realistic test) | ses-1 EC pre (+ optionally EC post) | ses-2 EC pre | 208 | Highest: new cap placement, 4–8 years of aging; closest to real long-term login. Training any feature extractor must exclude probe subjects |

### Inferences
- Use P3 as the headline EER and P1 as the same-day figure; report P0 only to show the optimism gap. Keep the impostor and genuine sets subject-disjoint from any trained model (e.g., train on the 400 one-session people, evaluate on the 208).
- For privacy tests, the same split works: train sex/age attackers on protected templates from the 400 one-session people and test on the 208, so attacker and login evaluations do not share subjects.
- Over 4–8 years, participants age; age attackers should target baseline age (ses-1) or age + year gap (ses-2), with ±1-year error.

### Gaps
- No published EER exists for this specific dataset as far as I found. The literature items were seen as abstracts or matched passages only.

---

## Study background (from the paper and README)

### Takeaway
Single-site lifespan cohort (Dortmund Vital Study, IfADo, Dortmund, Germany): healthy adults aged 20–70, resting EEG before and after a ~2-h cognitive battery, baseline 2016–2023 and follow-up after about 5 years from 2021 (ongoing).

### Cited Findings

| Item | Value | Label | Source |
|---|---|---|---|
| Study | Dortmund Vital Study, longitudinal cohort on cognitive aging, run by IfADo (Leibniz Research Centre for Working Environment and Human Factors, TU Dortmund); ClinicalTrials.gov NCT05155397; protocol: Gajewski et al. 2022, JMIR Res Protoc 11(3) e32352 | VERIFIED (as stated) | [Paper]; [S3-dd] |
| Recruitment | local companies, public institutions, newspaper/media ads | VERIFIED | [Paper] |
| Exclusion | history of severe neurological, cardiovascular, oncological, eye, psychiatric/affective disease; head injury/surgery/implants; psychotropic drugs or neuroleptics; limited fitness/mobility. Some medications (e.g., blood thinners, hormones, antihypertensives, statins) did not exclude | VERIFIED | [Paper] |
| Sample | 608 (mean age 44.1, SD 14.5; 61.8% F; 93.1% right-handed); follow-up 208 (62.5% F, 96.6% right-handed), session 2 in 2021–2024 | VERIFIED (matches my counts) | [Paper]; [S3-ptsv] |
| Representativeness | authors call it representative for age, genetics, cognition and occupation, but not for gender and education compared with Germany | VERIFIED | [Paper] |
| Battery (between pre and post) | 5 tasks, about 2 h: visual attention (luminance-change task), 10-min psychomotor vigilance, Simon task, AX-CPT, multi-speaker listening task | VERIFIED | [Paper] |
| Protocol | 3 min EC then 3 min EO, before and after the battery; morning testing at a fixed time; sitting quietly in a lab room | VERIFIED | [Paper]; [S3-README] |
| Recording | 64-channel elastic cap, 10-20 layout, FCz reference, BrainAmp DC amplifier + BrainVision Recorder, 1000 Hz, 250 Hz online low-pass, no online high-pass, impedance < 10 kΩ | VERIFIED | [Paper] |
| Intended uses (authors) | lifespan cross-sectional analysis, norm data, task-aftereffect and fatigue studies, 5-year intra-individual change | VERIFIED | [Paper] |
| Funding | institute budget, no grant number | VERIFIED | [S3-dd]; [Paper] |

### Inferences
- Biometric or attribute-inference use is not among the authors' stated purposes; CC0 permits it, and the student should still follow the OpenNeuro no-re-identification rule.

### Gaps
- Protocol paper and trial registry not opened.
