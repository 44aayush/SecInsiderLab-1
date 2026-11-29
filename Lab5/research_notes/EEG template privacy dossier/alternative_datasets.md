# Alternative / additional public EEG datasets for attribute inference (sex, age) and login EER

Access date for every source below: 2026-11-28. Labels: **VERIFIED** = seen in a primary source I opened (dataset metadata file, repository API, dataset descriptor paper, or data-use page). **PLAUSIBLE** = secondary source only (mirror, aggregator, search snippet). **UNVERIFIED** = not confirmed. Facts tagged "(Firecrawl extract)" were read from the primary page through Firecrawl's page-query mode (an automated extraction of the page text); they come from the primary page but were not read line by line by me.

**Tools used / failed**
- Read (researcher.md instructions): OK
- Bash + curl/python: OK. OpenNeuro GraphQL `https://openneuro.org/crn/graphql`, OpenNeuro public S3 bucket (`https://s3.amazonaws.com/openneuro.org/...`, anonymous listing and small TSV/JSON/README files), Synapse REST API, OSF API v2, NCBI E-utilities, raw.githubusercontent.com (NEMAR mirror). Every response was small metadata. No EEG data was downloaded.
- mcp firecrawl_scrape: OK (Nature x4 pages, PMC, PhysioNet, brainclinics.com, TUH page + TUH form PDF, Frontiers, bioRxiv, Wiley, HuggingFace). One partial failure: the FCP-INDI MIPDB page (`fcon_1000.projects.nitrc.org/indi/cmi_eeg/`) returned no usable content.
- mcp firecrawl_search: OK (1 call)
- WebSearch (deferred, loaded via ToolSearch): OK (4 calls)
- Consensus search: OK (1 call, page_size 30)
- Scholar Sidekick exportCitation (bib, one batched call with 9 identifiers): OK. auditBibliography: loaded, not called (exportCitation already resolved each DOI to the expected title).
- Not used: Perplexity (not available), Playwright / in-app browser (not allowed).

---

## Q1. Which public adult resting-state EEG datasets have BOTH age and sex labels AND at least two recordings per person on different occasions, and how many subjects have repeated recordings?

### Takeaway
Three openly licensed (CC0) OpenNeuro datasets meet all three conditions. SRM (ds003775): 42 of 111 adults aged 17-71 have a second session 2-13 months later. Wang et al. (ds004148): 60 young adults, three sessions, the third about one month after the first. Sleep-deprivation dataset (ds004902): 71 young adults, two sessions 7-30 days apart under different sleep states. A larger and better-designed Zurich retest sample (Popov et al. 2023: 188 adults, young and older groups, one-week retest) is downloadable from OSF but carries no license, so it cannot be relied on without asking the authors. Also important: **Dortmund (ds005385) itself already contains a ~5-year retest for 208 of its 608 subjects.**

### Cited Findings

**Baseline for comparison: Dortmund Vital Study, OpenNeuro ds005385**
- VERIFIED: snapshot 1.0.3 (created 2025-05-05), named "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up". License field CC0. Snapshot size 79.53 GB, 608 subjects, sessions "1" and "2", task RestingState — [OpenNeuro GraphQL, dataset ds005385](https://openneuro.org/crn/graphql)
- VERIFIED (my own count of the public S3 file listing): **208 subjects have both ses-1 and ses-2 and 400 have ses-1 only**. Each session has EyesOpen and EyesClosed recordings, each acquired "pre" and "post" a cognitive task block (EDF files) — [OpenNeuro S3 listing ds005385](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/)
- VERIFIED: participants.tsv holds sex (M/F), age in whole years, handedness, and yes/no flags for session1/session2 — [ds005385 participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); [participants.json](https://s3.amazonaws.com/openneuro.org/ds005385/participants.json)
- PLAUSIBLE (search summary of the descriptor): 64-channel EEG, ages 20-70, about 5-year follow-up for 208 people — [WebSearch result pointing to PMC11387823](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11387823/). Descriptor DOI 10.1038/s41597-024-03797-w (Getzmann et al., Sci Data 11:988, 2024), resolved by Scholar Sidekick.
- UNVERIFIED: whether the `age` column refers to age at session 1 or session 2. participants.json only says "Age of the participant".

**1. SRM Resting-state EEG, OpenNeuro ds003775 (Hatlestad-Hall et al.; University of Oslo)**
- VERIFIED: snapshot 1.2.1, License CC0, 4.82 GB, 111 subjects, sessions t1/t2, one task "resteyesc" — [OpenNeuro GraphQL ds003775](https://openneuro.org/crn/graphql)
- VERIFIED: the README describes 64-electrode BioSemi ActiveTwo recordings (10-10 layout) of 4 minutes of continuous eyes-closed rest. It says 111 healthy controls form t1 and some were recorded again later (t2). A cleaned EEGLAB derivative is included. Age, sex and cognitive scores were collected at t1 — [ds003775 README](https://s3.amazonaws.com/openneuro.org/ds003775/README)
- VERIFIED: the sidecar lists 64 EEG channels, SamplingFrequency 1024 Hz, RecordingDuration 240 s, average reference, 50 Hz line noise. Raw format is EDF — [sub-002 eeg.json](https://s3.amazonaws.com/openneuro.org/ds003775/sub-002/ses-t1/eeg/sub-002_ses-t1_task-resteyesc_eeg.json); [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds003775/)
- VERIFIED (my count): **42 of 111 subjects have a t2 recording** — [S3 listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds003775/)
- VERIFIED (my calculation from each subject's `*_scans.tsv` acq_time): t1-to-t2 gaps run from 56 to 396 days, median 365.5 days. Two clusters: 15 subjects at 56-139 days and 27 subjects at 344-396 days. Example: sub-002 t1 2017-06-21, t2 2018-06-22 — [sub-002 t1 scans.tsv](https://s3.amazonaws.com/openneuro.org/ds003775/sub-002/ses-t1/sub-002_ses-t1_scans.tsv); [sub-002 t2 scans.tsv](https://s3.amazonaws.com/openneuro.org/ds003775/sub-002/ses-t2/sub-002_ses-t2_scans.tsv)
- VERIFIED (my calculation): participants.tsv has age in whole years (17-71, mean 37.6) and sex (69 f / 42 m) — [ds003775 participants.tsv](https://s3.amazonaws.com/openneuro.org/ds003775/participants.tsv); [participants.json](https://s3.amazonaws.com/openneuro.org/ds003775/participants.json)
- VERIFIED: the README asks any publication to cite Rygvold et al. 2021 (Eur J Neurosci, DOI 10.1111/ejn.14964) — [ds003775 README](https://s3.amazonaws.com/openneuro.org/ds003775/README). Descriptor: Hatlestad-Hall et al. 2022, Data in Brief 45:108647, DOI 10.1016/j.dib.2022.108647 (resolved by Scholar Sidekick).

**2. Test-retest resting and cognitive-state EEG, OpenNeuro ds004148 (Wang et al. 2022; Southwest University, China)**
- VERIFIED: snapshot 1.0.1, License CC0, 32.94 GB, 60 subjects, sessions session1-3, tasks eyes closed / eyes open / mathematic / memory / music — [OpenNeuro GraphQL ds004148](https://openneuro.org/crn/graphql)
- VERIFIED (my calculation): participants.tsv gives `age` in whole years (18-28, mean 20.0) and `sex` (32 f / 28 m), plus questionnaires — [ds004148 participants.tsv](https://s3.amazonaws.com/openneuro.org/ds004148/participants.tsv); [participants.json](https://s3.amazonaws.com/openneuro.org/ds004148/participants.json)
- VERIFIED: README lists a 64-electrode Brain Products system at 500 Hz. Files are BrainVision (.vhdr/.eeg/.vmrk) — [ds004148 README](https://s3.amazonaws.com/openneuro.org/ds004148/README); [S3 listing sub-01](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds004148/sub-01/)
- VERIFIED (Firecrawl extract of the descriptor): session 2 followed session 1 by about 90 minutes in the same visit, and session 3 came about one month later. All 60 completed all three sessions. Eyes-open and eyes-closed rest were 5 minutes each. FCz online reference; the data were reconstructed to 62 channels — [Wang et al. 2022, Sci Data](https://www.nature.com/articles/s41597-022-01607-9)
- VERIFIED: the descriptor abstract describes a short-term (within 90 min) and a long-term (one month apart) design — [Wang et al. 2022](https://www.nature.com/articles/s41597-022-01607-9)

**3. Resting-state EEG dataset for sleep deprivation, OpenNeuro ds004902 (Xiang et al. 2024; Southwest University)**
- VERIFIED: snapshot 1.0.8, License CC0, 8.9 GB, 71 subjects, sessions 1/2, tasks eyesopen / eyesclosed — [OpenNeuro GraphQL ds004902](https://openneuro.org/crn/graphql)
- VERIFIED: README says session 1 is normal sleep and session 2 is sleep deprivation, and session labels do not show time order (order was counterbalanced and is stored in metadata). It lists 61 electrodes (Brain Products) at 500 Hz. Files are EEGLAB .set/.fdt — [ds004902 README](https://s3.amazonaws.com/openneuro.org/ds004902/README); [S3 listing sub-01](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds004902/sub-01/)
- VERIFIED (my calculation): participants.tsv gives Gender (F/M, described as biological) and Age in years (17-23, mean 20.0; 34 F / 37 M), plus a SessionOrder column — [ds004902 participants.tsv](https://s3.amazonaws.com/openneuro.org/ds004902/participants.tsv); [participants.json](https://s3.amazonaws.com/openneuro.org/ds004902/participants.json)
- VERIFIED (Firecrawl extract): the two sessions were at least 7 days and at most one month apart. Eyes-open rest (5 min) exists for everyone. Eyes-closed rest (5 min) exists only for a subgroup of n = 38 — [Xiang et al. 2024, Sci Data](https://www.nature.com/articles/s41597-024-03268-2)

**4. Zurich young/older adult test-retest (Popov et al. 2023, Psychophysiology; data on OSF)**
- VERIFIED: 95 young (20-35 y) and 93 older (60-80 y) participants with test-retest — [PubMed abstract](https://pubmed.ncbi.nlm.nih.gov/36894751/)
- VERIFIED (Firecrawl extract): young group 56 F / 39 M, older group 52 F / 41 M. Retest one week later (7-9 days). Rest alternated EO and EC blocks (about 1 min 40 s EO and 3 min 20 s EC in total). 128-channel EGI HydroCel at 500 Hz, with 105 channels analysed. Data Availability points to OSF a759y — [Popov et al. 2023, Wiley](https://onlinelibrary.wiley.com/doi/full/10.1111/psyp.14268)
- VERIFIED: the OSF project is public, but no license is set (license embed and node_license are empty). Its osfstorage "data" folder only holds a note saying data are downloaded from the Files/Dropbox section, where the add-on lists `test.zip` and `retest.zip` — [OSF API node a759y](https://api.osf.io/v2/nodes/a759y/?embed=license); [OSF Dropbox listing](https://api.osf.io/v2/nodes/a759y/files/dropbox/); [OSF project](https://osf.io/a759y/overview)
- UNVERIFIED: whether the zips contain per-subject age and sex labels; file format; size.

**5. M3CV EEG-biometrics database (Huang et al. 2022, NeuroImage), retest yes, demographic labels apparently not released**
- VERIFIED (Firecrawl extract of the bioRxiv preprint): 106 subjects, of whom 95 did two sessions on different days. Gap 6-139 days (mean 20). Age 21.3 ± 2.2. 64 channels at 1000 Hz. EO and EC rest (durations given inconsistently in the text: 1 vs 2 min). BrainVision/BIDS. Hosted on Baidu AI Studio. No license stated in the preprint — [M3CV preprint](https://www.biorxiv.org/content/10.1101/2022.06.28.497624.full)
- PLAUSIBLE (third-party conversion): the NEMAR/EEGDash BIDS conversion nm000166 states License "CC BY 4.0" and has 95 subjects. Its participants.tsv shows age and sex as `n/a` for the rows I saw — [NEMAR mirror dataset_description.json](https://raw.githubusercontent.com/nemarDatasets/nm000166/main/dataset_description.json); [participants.tsv](https://raw.githubusercontent.com/nemarDatasets/nm000166/main/participants.tsv); [HuggingFace stub: 250 Hz resampled, 21.6 GB](https://huggingface.co/datasets/EEGDash/nm000166/raw/main/README.md)

**6. TDBRAIN (clinical, few repeat sessions)**
- VERIFIED (Firecrawl extract): 1,274 participants, 1,346 EEG sessions in total. This implies at most about 72 repeat sessions; the paper does not give the inter-session interval — [van Dijk et al. 2022](https://www.nature.com/articles/s41597-022-01409-z). Details under Q2.

**Not meeting the retest condition (checked):** PhysioNet EEGMMIDB has no demographics (see Q4). CHBMP, HBN-EEG and MIPDB are single-session as far as I could verify (see Q2/Q4). TUH has many repeat sessions but is clinical and DUA-gated (see Q2).

### Inferences
- For login-EER, the three CC0 options give different enrollment-to-probe gaps: about 90 min and about 1 month (ds004148), 1-4 weeks with a state change (ds004902), and 2-13 months (SRM). Dortmund ses-1 vs ses-2 gives about 5 years, and Dortmund pre vs post gives a short within-day gap. Together they let the student report EER as a function of time gap, which LEMON (single EEG session) cannot do.
- The number of retest subjects is small everywhere except Dortmund (208). SRM's 42 retest subjects give only 42 genuine cross-session pairs per probe condition, so EER confidence intervals will be wide. Bootstrapping over subjects is advisable.
- ds004148, ds004902 and M3CV have very narrow ages (about 17-28), so they are useless for age inference. They still have balanced sex labels (except M3CV, where labels look unavailable).
- ds004902's second session is sleep-deprived by design. EER from it measures robustness to a state change, not plain template permanence.

### Gaps
- Exact interval distribution for ds004148 session 3 (the paper says about one month; I did not check per-subject dates in scans files).
- Interval and count of TDBRAIN repeat sessions (paper gives only totals).
- Popov/OSF data contents, format, size and license: none stated. The student would need written permission from the authors.

---

## Q2. Which larger datasets (hundreds to thousands of subjects) have age and sex but only one session, useful for the attribute test only?

### Takeaway
TDBRAIN (1,274 people, 5-89 y, psychiatric) and the Cuban Human Brain Mapping Project (282 healthy adults, 18-68 y) are the most relevant adult-range options. Both need registration (TDBRAIN: ORCID login plus a DUA that bans redistribution). TUH EEG is far larger (>10k patients, clinical, many repeat sessions) but requires a signed form, and its population is mostly neurological patients. HBN-EEG is large and openly licensed (CC-BY-SA 4.0) but covers children and adolescents (5-21 y).

### Cited Findings

**TDBRAIN (van Dijk et al. 2022, Sci Data; Brainclinics Foundation, NL)**
- VERIFIED (Firecrawl extract): 1,274 participants aged 5-89, mostly psychiatric (MDD 426, ADHD 271, subjective memory complaints 119, OCD 75), plus some healthy participants (count not stated), 620 female. 26-channel EEG at 500 Hz. 2-min EO and 2-min EC rest. Released in BIDS plus BrainVision-readable and CSV formats. Access via brainclinics.com/resources (ORCID login + DUA) and Synapse (registered users, terms) — [van Dijk et al. 2022](https://www.nature.com/articles/s41597-022-01409-z)
- VERIFIED: the abstract states demographic data are included and 30% of clinical and outcome labels are held back (blinded) for replication — [van Dijk et al. 2022](https://www.nature.com/articles/s41597-022-01409-z)
- VERIFIED: Synapse project syn25671079 exists ("TD-BRAIN"). The public REST call returned no entity-level access requirement, which says nothing about file-level terms — [Synapse API entity](https://repo-prod.prod.sagebase.org/repo/v1/entity/syn25671079); [accessRequirement](https://repo-prod.prod.sagebase.org/repo/v1/entity/syn25671079/accessRequirement)
- UNVERIFIED: whether age is given with decimals or as whole years; total size in GB.

**Cuban Human Brain Mapping Project (CHBMP; Valdes-Sosa et al. 2021, Sci Data)**
- VERIFIED (Firecrawl extract): 282 healthy participants (31.9 ± 9.3 y, range 18-68), 87 F / 195 M. EEG for about 250 (170 at 64 channels, 80 at 120 channels). 200 Hz. 10 min EC and 5 min EO, plus hyperventilation and recovery. Converted from the MEDICID .plg format to BIDS. Hosted on Synapse (syn22324937, login needed) and LORIS (chbmp-open.loris.ca, by request) — [Valdes-Sosa et al. 2021, PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC7865011/)
- VERIFIED: Synapse folder syn22324937 "CHBMP_database" exists. The public API showed no entity-level access requirement — [Synapse API](https://repo-prod.prod.sagebase.org/repo/v1/entity/syn22324937)
- UNVERIFIED: a data license. The paper's CC BY 4.0 notice covers the article (metadata CC0), not clearly the data. No retest session reported.

**TUH EEG Corpus (Temple University Hospital)**
- VERIFIED (Firecrawl extract, 2016 descriptor, v0.6.0): 16,986 sessions from 10,874 patients, 51% female, ages under 1 to over 90. Mean 1.56 sessions per patient, and one patient had 37 EEGs in 8 months. Mostly 250 Hz, typically 31 EEG channels. 572 GB uncompressed — [Obeid & Picone 2016, Front Neurosci](https://www.frontiersin.org/articles/10.3389/fnins.2016.00196/full)
- VERIFIED (Firecrawl extract): the download page lists TUEG v2.0.2 and describes 26,846 clinical recordings from 2002-2017, plus subsets such as TUAB v3.0.1. Access means emailing a signed form — [NEDC TUH EEG download page](https://isip.piconepress.com/projects/nedc/html/tuh_eeg/)
- VERIFIED (2016 paper): about 87% of reports mention epilepsy-related terms. Clinical, not healthy — [Obeid & Picone 2016](https://www.frontiersin.org/articles/10.3389/fnins.2016.00196/full)
- UNVERIFIED: per-recording age/sex fields in the current release (common in TUAB-based brain-age work, but I did not open a primary source confirming it).

**Healthy Brain Network EEG (HBN-EEG), OpenNeuro ds005505-ds005516 (Releases 1-11)**
- VERIFIED: Release 1 (ds005505) License "CC-BY-SA 4.0", 110.7 GB. Release 11 (ds005516) License "CC-BY-SA 4.0", 235.3 GB. RestingState plus movie and cognitive tasks. No session entities listed — [OpenNeuro GraphQL](https://openneuro.org/crn/graphql)
- VERIFIED (my calculation, R1 only): 136 participants, age with decimals 5.16-21.67 y, 90 M / 46 F, all with RestingState. A `commercial_use` column exists ("Yes" for all R1 rows) — [ds005505 participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005505/participants.tsv)
- PLAUSIBLE: descriptor is Shirazi et al. 2024 bioRxiv "HBN-EEG: The FAIR implementation..." — [Consensus result](https://consensus.app/papers/details/w:332d4d4c-6c8c-4941-a637-cf82fdb54f99/?utm_source=claude_desktop)

### Inferences
- For a larger adult attribute test, TDBRAIN gives the widest age range and continuous ages. Psychiatric diagnoses confound age and sex prediction (for example, the ADHD share skews young and male), so the student should stratify or restrict to adults over 18.
- CHBMP is healthy and adult but small (282), recorded at 200 Hz, with mixed 64/120-channel montages. It is best used as an external test set after harmonising channels.
- HBN-EEG does not match the "adults" framing. It could serve only as an out-of-distribution or age-range stress test.

### Gaps
- TDBRAIN and CHBMP total data volume (GB).
- Whether CHBMP or TDBRAIN ages are exact or rounded.

---

## Q3. What exactly is each candidate's license, and are there access restrictions (registration, DUA, non-commercial clauses) that affect a student course project and public code release?

### Takeaway
All four OpenNeuro datasets in scope (SRM, ds004148, ds004902, Dortmund) are CC0: no registration, redistribution of derived data allowed, no attribution legally required (scholarly citation still expected; SRM's README asks for a specific citation). TDBRAIN data are CC BY 4.0, but a DUA bars redistribution and requires every team member to apply individually. TUH requires a signed form (no redistribution, no re-identification attempts). Popov/OSF has no license at all. M3CV's license is clear only for a third-party mirror (CC BY 4.0).

### Cited Findings
- VERIFIED: CC0 is the dataset_description License for ds003775, ds004148, ds004902 and ds005385 — [OpenNeuro GraphQL](https://openneuro.org/crn/graphql)
- VERIFIED: the Wang et al. article states a CC BY 4.0 license for the article. The OpenNeuro data are CC0, so the article license is not the data license — [Wang et al. 2022](https://www.nature.com/articles/s41597-022-01607-9)
- VERIFIED: the SRM README makes citing Rygvold et al. 2021 a condition for publication use — [ds003775 README](https://s3.amazonaws.com/openneuro.org/ds003775/README)
- VERIFIED (Firecrawl extract of the DUA page): TDBRAIN data are CC BY 4.0 and code is MIT. Redistribution is prohibited, including within one's own research group unless each person applies and is approved. Users must not try to establish subjects' identities or link the data to other databases in ways that could identify people. Attribution must link brainclinics.com/resources and cite van Dijk et al. 2022. The page says nothing about students or teaching — [Brainclinics DUA](https://brainclinics.com/data-use-agreement)
- VERIFIED (Firecrawl extract of the request form): TUH data are free, but the user must sign the form, may not pass data to third parties, and may make no attempt to re-identify the anonymised subjects. Students without an institutional address are told to use their advisor's or instructor's address — [TUH EEG request form PDF](https://isip.piconepress.com/projects/nedc/forms/tuh_eeg.pdf)
- VERIFIED: HBN-EEG releases are CC-BY-SA 4.0 (share-alike) — [OpenNeuro GraphQL ds005505/ds005516](https://openneuro.org/crn/graphql)
- VERIFIED: PhysioNet EEGMMIDB is under Open Data Commons Attribution License v1.0 (Firecrawl extract) — [PhysioNet EEGMMIDB](https://physionet.org/content/eegmmidb/1.0.0/)
- VERIFIED: the OSF project a759y (Popov et al.) has no license set — [OSF API](https://api.osf.io/v2/nodes/a759y/?embed=license)
- PLAUSIBLE: the M3CV NEMAR conversion lists CC BY 4.0. The original preprint states no license — [NEMAR mirror](https://raw.githubusercontent.com/nemarDatasets/nm000166/main/dataset_description.json); [preprint](https://www.biorxiv.org/content/10.1101/2022.06.28.497624.full)
- UNVERIFIED: the CHBMP data license (only the article license was found).

### Inferences
- For a course project with public code, CC0 OpenNeuro data are the safest choice. Code can be published, and even derived templates or features could be released.
- With TDBRAIN, the student can publish code, but every collaborator or grader who wants to rerun it must obtain access independently.
- The TDBRAIN and TUH re-identification clauses deserve a supervisor check. Matching a person's own recordings within the dataset (EER) and inferring sex and age are not attempts to learn real-world identity. Still, a privacy-attack framing should be cleared with the data owner or supervisor before using those two.
- Popov/OSF without a license defaults to "all rights reserved". Use it only with written permission from the authors.

### Gaps
- CHBMP data terms (the Synapse page needs login to show conditions of use; LORIS access is "by request").
- Whether Baidu AI Studio (original M3CV host) requires an account.

---

## Q4. Candidate-by-candidate screening notes (including the ones that do not fit)

### Takeaway
Of the named candidates, ds003775 (SRM) and ds004148 fit both tasks under CC0. TDBRAIN fits the attribute task at scale but with DUA friction. CHBMP fits the attribute task only. HBN fails the adult-range requirement, TUH fails the healthy-population and open-access requirements, and EEGMMIDB fails the attribute task (no demographics). MIPDB could not be verified. New finds: Popov et al. 2023 (ideal design, no license) and M3CV (biometrics design, no demographics).

### Cited Findings
- PhysioNet EEG Motor Movement/Imagery (EEGMMIDB). VERIFIED (Firecrawl extract): 109 volunteers, 64 channels at 160 Hz, EDF+. Two 1-minute baselines (eyes open, eyes closed). **No age or sex demographics on the page.** 3.4 GB, ODC-BY 1.0, DOI 10.13026/C28G6P — [PhysioNet EEGMMIDB](https://physionet.org/content/eegmmidb/1.0.0/). Number of sessions per subject: not stated on the page (UNVERIFIED; generally treated as one session).
- MIPDB (Child Mind Institute). UNVERIFIED: the FCP-INDI page returned no extractable details — [FCP-INDI MIPDB page](https://fcon_1000.projects.nitrc.org/indi/cmi_eeg/). PLAUSIBLE: descriptor is Langer et al. 2017 Sci Data, DOI 10.1038/sdata.2017.40 (cited in the M3CV preprint's reference list) — [M3CV preprint references](https://www.biorxiv.org/content/10.1101/2022.06.28.497624.full). Ages and license not verified.
- LEMON (MPI Leipzig). PLAUSIBLE: Babayan et al. 2019 Sci Data mind-brain-body dataset of young and old adults — [Consensus result](https://consensus.app/papers/details/w:f6ef3029-d077-4815-bea4-690614fdd40c/?utm_source=claude_desktop). I did not re-verify LEMON's age binning or license this session. Other dossier notes should hold those.
- Other 2022-2026 retest work found but not usable as new data. Several 2026 papers on 5-year stability (Park et al.; Politanskaia et al.) appear in the literature and likely reuse the Dortmund follow-up. A 2024 Sci Data single-subject repeated-measurement dataset (60 sessions, one person) is useless for multi-subject EER — [Consensus search results](https://consensus.app/papers/details/w:a01110e2-39d6-48fa-8ca7-504914e3b088/?utm_source=claude_desktop) (PLAUSIBLE; titles only).

### Inferences
- Of the 2022-2026 open, multi-session resting datasets I found, ds004148 and ds004902 are the only two besides Dortmund that are CC0 with age, sex and retest. Popov/OSF is the strongest design but is not licensed.

### Gaps
- No OpenNeuro-wide programmatic search was run (GraphQL search by keyword was not attempted). Other small retest datasets may exist.
- MIPDB details (ages 6-44 per memory, license) remain unverified.

---

## Q5. Size and practical access: total GB, per-subject size, format, BIDS or not

### Takeaway
SRM is tiny (4.8 GB, EDF, BIDS) and can be fetched in minutes. ds004148 is 33 GB per the snapshot, but only about 13 GB if restricted to rest files. ds004902 is 8.9 GB (EEGLAB). The Dortmund follow-up subset alone is about 20 GB. All OpenNeuro datasets can be pulled selectively from the public S3 bucket without credentials, or via DataLad/openneuro-py.

### Cited Findings
- VERIFIED (my sums over public S3 object sizes):
  - ds003775: 153 raw EDF files, 4.82 GB, about 31 MB per 4-min recording.
  - ds004148: EO+EC files for all three sessions total 13.18 GB (sessions 1+3 only: 8.78 GB). The full S3 prefix totals 100.12 GB, versus a 32.94 GB snapshot size in GraphQL; the bucket probably holds files beyond the current snapshot.
  - ds004902: 8.9 GB.
  - ds005385 (Dortmund): 79.52 GB of EDF; the ses-2 follow-up subset is 832 EDF files, 20.13 GB; eyes-closed only 39.91 GB.
  - Sources: [S3 ds004148](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds004148/); [S3 ds003775](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds003775/); [S3 ds004902](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds004902/); [S3 ds005385](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/)
- VERIFIED: formats are EDF (ds003775, ds005385), BrainVision (ds004148) and EEGLAB .set/.fdt (ds004902), all in BIDS layout (sub-/ses-/eeg/) — same S3 listings as above.
- VERIFIED: ds003775 contains `.datalad/config`, so it is a DataLad dataset — [S3 ds003775](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds003775/)
- VERIFIED (Firecrawl extract): TUH v0.6.0 is 572 GB uncompressed — [Obeid & Picone 2016](https://www.frontiersin.org/articles/10.3389/fnins.2016.00196/full). HBN R1 is 110.7 GB and R11 235.3 GB — [OpenNeuro GraphQL](https://openneuro.org/crn/graphql). EEGMMIDB is 3.4 GB — [PhysioNet](https://physionet.org/content/eegmmidb/1.0.0/)

### Inferences
- Approximate per-subject sizes (derived): SRM about 30-60 MB; ds004148 about 220 MB of rest data per subject (13.18 GB / 60); ds004902 about 125 MB; Dortmund about 130 MB; HBN R1 about 0.8 GB (all tasks).
- Sampling rates differ (SRM 1024 Hz, Dortmund and LEMON per their own metadata, ds004148 and ds004902 500 Hz, CHBMP 200 Hz, TDBRAIN 500 Hz). Channel sets also differ (64 BioSemi, 62-64 Brain Products, 61, 26). Cross-dataset experiments therefore need resampling (for example to 250 Hz) and a common channel subset (for example 19-26 standard 10-20 sites).

### Gaps
- Sizes for TDBRAIN, CHBMP and the Popov OSF zips.

---

## Overall: which datasets fit best (ranked recommendation for the supervisor)

### Takeaway
Proposed option: keep Dortmund as the main dataset (it already supports EER over a ~5-year gap for 208 subjects and within-day pre/post), and add **SRM (ds003775)** as a second, independent, CC0 adult dataset for both cross-dataset attribute inference and a ~1-year EER test. Optionally add **ds004148** for short-gap (90 min / 1 month) EER. Treat TDBRAIN as an "if time allows" large-scale attribute test under its DUA, and the Popov/Zurich data as conditional on author permission.

### Cited Findings (summary table; details and sources in Q1-Q5)

| Rank | Dataset | Subjects (retest) | Age / sex labels | Rest conditions | Sessions & gap | Channels / Hz | License (verified where) | Size | Access |
|---|---|---|---|---|---|---|---|---|---|
| 1 | SRM ds003775 | 111 (42) | whole years 17-71; f/m | EC 4 min | 2; 56-396 d, median ~1 y | 64 BioSemi / 1024 | CC0 (OpenNeuro dataset_description) | 4.82 GB | OpenNeuro / S3 / DataLad, no registration |
| 2 | Wang ds004148 | 60 (60) | whole years 18-28; f/m | EO 5 + EC 5 min | 3; ~90 min and ~1 month | 64 (62 reconstructed) Brain Products / 500 | CC0 (OpenNeuro) | 32.9 GB snapshot; ~13 GB rest-only | OpenNeuro, no registration |
| 3 | TDBRAIN | 1,274 (≤ ~72 extra sessions) | 5-89 y; sex (620 F) | EO 2 + EC 2 min | mostly 1; gap not stated | 26 / 500 | CC BY 4.0 data + DUA (no redistribution) (brainclinics DUA page) | not stated | ORCID login + DUA (Brainclinics) or Synapse |
| 4 | Xiang ds004902 | 71 (71) | years 17-23; F/M | EO 5 min (all), EC 5 min (n=38) | 2; 7-30 d, sleep-normal vs sleep-deprived | 61 / 500 | CC0 (OpenNeuro) | 8.9 GB | OpenNeuro, no registration |
| 5 (conditional) | Popov et al. 2023 (Zurich, OSF) | 188 (188) | young 20-35 / older 60-80; sex counts in paper; per-subject labels UNVERIFIED | EO ~1.7 min + EC ~3.3 min | 2; 1 week | 128 EGI (105 used) / 500 | **No license on OSF** (OSF API) | UNVERIFIED | OSF Dropbox zips; ask authors |
| (attribute-only alternative) | CHBMP | 282 (0) | 18-68; 87 F/195 M | EC 10 + EO 5 min | 1 | 64 or 120 / 200 | UNVERIFIED (only article CC BY found) | UNVERIFIED | Synapse login / LORIS request |
| (not recommended) | M3CV | 106 (95) | labels n/a in mirror | EO + EC 1-2 min | 2; 6-139 d | 64 / 1000 (mirror 250) | PLAUSIBLE CC BY 4.0 (mirror only) | 21.6 GB (mirror) | Baidu AI Studio / NEMAR |
| (not recommended) | TUH EEG | >10k patients (many) | ages <1->90, 51% F (per-file fields UNVERIFIED) | clinical routine | many; up to 37 per patient | ~31 / mostly 250 | signed form; no redistribution, no re-identification | 572 GB (v0.6.0) | email signed form to NEDC |
| (not recommended) | HBN-EEG | thousands (R1: 136) | decimal 5-22 y; M/F | RestingState | 1 | (128 EGI, PLAUSIBLE) | CC-BY-SA 4.0 | 110-235 GB per release | OpenNeuro |
| (not recommended) | EEGMMIDB | 109 | **none** | EO 1 + EC 1 min | 1 | 64 / 160 | ODC-BY 1.0 | 3.4 GB | PhysioNet open |

### Inferences
- **Why SRM first:** it is the only CC0 adult dataset with a wide lifespan age range (17-71) and exact ages, independent from Dortmund (different lab, country and amplifier), and with a real months-to-a-year retest. That allows two clean additions: (a) train the attribute attacker on Dortmund and test it on SRM, which probes how transferable the attack is, and (b) compute EER on SRM's 42 retest subjects at about 2-13 months, sitting between Dortmund's same-day and 5-year gaps. Weakness: eyes-closed only, and a small retest count.
- **Why ds004148 second:** a clean short-gap EER benchmark (all 60 subjects have three sessions, EO and EC) under CC0. Useless for age; usable for sex (32/28).
- **TDBRAIN third:** the best choice if the supervisor wants a large-N attribute attack with a wide age range. The cost is DUA paperwork, a clinical confound, and no data sharing among team members.
- **ds004902 fourth:** CC0 and fully retested. Best framed as a stress test of EER under a physiological state change (sleep deprivation), not as a permanence test.
- **Popov fifth, conditional:** the design (188 adults, two age groups, 1-week retest, 128 channels) fits the project better than ds004148, but without a license it should only be proposed together with a request to the authors.
- **Suggested wording for the supervisor:** "Option A (minimal, all CC0): Dortmund (attribute training; EER pre/post and 5-year) + SRM ds003775 (cross-dataset attribute test; ~1-year EER). Option B (extended): add ds004148 for 90-min/1-month EER. Option C (scale-up, needs DUA): add TDBRAIN for a large-N attribute test."

### Gaps
- None of the alternatives was test-loaded in code. Channel-name mapping and BIDS validity are assumed from file listings only.
- LEMON comparisons rely on other dossier notes; I did not re-verify LEMON's license or age binning here.

---

### BibTeX (resolved via Scholar Sidekick exportCitation, 2026-11-28)

```bibtex
@article{HatlestadHall2022jdib2022,
  author = {Hatlestad-Hall, Christoffer and Rygvold, Trine Waage and Andersson, Stein},
  title = {BIDS-structured resting-state electroencephalography (EEG) data extracted from an experimental paradigm},
  journal = {Data in Brief}, year = {2022}, volume = {45}, pages = {108647},
  doi = {10.1016/j.dib.2022.108647}, url = {https://doi.org/10.1016/j.dib.2022.108647}
}
@article{Wang2022s4159702,
  author = {Wang, Yulin and Duan, Wei and Dong, Debo and Ding, Lihong and Lei, Xu},
  title = {A test-retest resting, and cognitive state EEG dataset during multiple subject-driven states},
  journal = {Scientific Data}, year = {2022}, volume = {9}, number = {1},
  doi = {10.1038/s41597-022-01607-9}, url = {https://doi.org/10.1038/s41597-022-01607-9}
}
@article{Xiang2024s4159702,
  author = {Xiang, Chuqin and Fan, Xinrui and Bai, Duo and Lv, Ke and Lei, Xu},
  title = {A resting-state EEG dataset for sleep deprivation},
  journal = {Scientific Data}, year = {2024}, volume = {11}, number = {1},
  doi = {10.1038/s41597-024-03268-2}, url = {https://doi.org/10.1038/s41597-024-03268-2}
}
@article{vanDijk2022s4159702,
  author = {van Dijk, Hanneke and van Wingen, Guido and Denys, Damiaan and Olbrich, Sebastian and van Ruth, Rosalinde and Arns, Martijn},
  title = {The two decades brainclinics research archive for insights in neurophysiology (TDBRAIN) database},
  journal = {Scientific Data}, year = {2022}, volume = {9}, number = {1},
  doi = {10.1038/s41597-022-01409-z}, url = {https://doi.org/10.1038/s41597-022-01409-z}
}
@article{Popov2023psyp1426,
  author = {Popov, Tzvetan and Tröndle, Marius and Baranczuk‐Turska, Zofia and Pfeiffer, Christian and Haufe, Stefan and Langer, Nicolas},
  title = {Test–retest reliability of resting‐state EEG in young and older adults},
  journal = {Psychophysiology}, year = {2023}, volume = {60}, number = {7},
  doi = {10.1111/psyp.14268}, url = {https://doi.org/10.1111/psyp.14268}
}
@article{ValdesSosa2021s4159702,
  author = {Valdes-Sosa, Pedro A. and Galan-Garcia, Lidice and Bosch-Bayard, Jorge and Bringas-Vega, Maria L. and Aubert-Vazquez, Eduardo and Rodriguez-Gil, Iris and Das, Samir and Madjar, Cecile and Virues-Alba, Trinidad and Mohades, Zia and MacIntyre, Leigh C. and Rogers, Christine and Brown, Shawn and Valdes-Urrutia, Lourdes and Evans, Alan C. and Valdes-Sosa, Mitchell J.},
  title = {The Cuban Human Brain Mapping Project, a young and middle age population-based EEG, MRI, and cognition dataset},
  journal = {Scientific Data}, year = {2021}, volume = {8}, number = {1},
  doi = {10.1038/s41597-021-00829-7}, url = {https://doi.org/10.1038/s41597-021-00829-7}
}
@article{Getzmann2024s4159702,
  author = {Getzmann, S and Gajewski, PD and Schneider, D and Wascher, E},
  title = {Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up.},
  journal = {Scientific data}, year = {2024}, volume = {11}, number = {1}, pages = {988},
  doi = {10.1038/s41597-024-03797-w}, url = {https://pubmed.ncbi.nlm.nih.gov/39256413/}
}
@article{Huang2022jneuroim,
  author = {Huang, Gan and Hu, Zhenxing and Chen, Weize and Zhang, Shaorong and Liang, Zhen and Li, Linling and Zhang, Li and Zhang, Zhiguo},
  title = {M3CV: A multi-subject, multi-session, and multi-task database for EEG-based biometrics challenge},
  journal = {NeuroImage}, year = {2022}, volume = {264}, pages = {119666},
  doi = {10.1016/j.neuroimage.2022.119666}, url = {https://doi.org/10.1016/j.neuroimage.2022.119666}
}
@article{Obeid2016fnins201,
  author = {Obeid, Iyad and Picone, Joseph},
  title = {The Temple University Hospital EEG Data Corpus},
  journal = {Frontiers in Neuroscience}, year = {2016}, volume = {10},
  doi = {10.3389/fnins.2016.00196}, url = {https://doi.org/10.3389/fnins.2016.00196}
}
```
Note: SRM's README also requires citing Rygvold et al. 2021, Eur J Neurosci 53(4):1072-1085, DOI 10.1111/ejn.14964 (DOI taken from the README; not run through Scholar Sidekick).
