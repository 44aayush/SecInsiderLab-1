# MPI Leipzig Mind-Brain-Body "LEMON" dataset (EEG part): fact sheet and Dortmund (ds005385) -> LEMON transfer constraints

Access date for every source below: **2026-11-28**. Labels: **VERIFIED** = seen in a primary source I opened or a listing/file I parsed myself; **PLAUSIBLE** = secondary source only (paper using LEMON, search excerpt, third-party code); **UNVERIFIED** = not confirmed. All numbers computed by me come from scripts run on files/listings fetched on the access date. All text is paraphrased.

**Tools used / failed**
- Read: loaded the research instructions (deep-research `researcher.md`). OK.
- Firecrawl `firecrawl_scrape`: NITRC LEMON page, EEG download page, Nature paper (the output was too large and was saved to a file, then parsed locally), NITRC project page `mpilmbb`, DISCOVER-EEG paper (query mode). All OK.
- Firecrawl `firecrawl_search` (developer category): OK.
- Consensus `search`: 4 calls. **2 failed with rate limit errors**; 2 succeeded (one of them a retry).
- WebSearch (deferred, loaded via ToolSearch): 2 calls, OK. It stands in for Perplexity, which was **not available**.
- ToolSearch: OK.
- Bash: curl for S3/GWDG/OpenNeuro listings, HEAD requests, GitHub raw/API and PyPI JSON; `python -I` scripts. Problems: pandas is not installed (I used the stdlib `csv` module instead); one `sed` in-place edit silently did not apply (fixed with Edit); one Python print failed with a cp1252 UnicodeEncodeError (rerun with `-X utf8`); the GitHub API gave "Moved Permanently" for the old repo name; `ds005385/README` returned 404 (that key does not exist).
- Write / Edit: OK.
- **aws CLI: not installed.** The aws command below was therefore **not executed**.
- Not used: PowerShell, Playwright, in-app browser (as instructed).
- Downloads (all in `C:\Users\k44aa\AppData\Local\Temp\claude\2bc4489dfb095c9e\f33120bd-02b3-499b-969d-a06c771733a3\scratchpad\dl_lemon\`; scripts in `...\scratchpad\scripts_lemon\`):
  - CSV/TSV/README-type metadata: META + INFO (S3 and GWDG copies), Participants CSVs, name_match.csv, EEG_Info, Dates CSV + info, S3 listing TSVs, Dortmund sidecars (dataset_description.json, participants.tsv/json, one channels.tsv/eeg.json/events.tsv).
  - Disclosed extra: BrainVision **header/marker text files** (no signal samples): 13 full `.vhdr` (~11 KB each), the first 800 bytes of all 215 `.vhdr` via HTTP Range, and all 215 `.vmrk` (~16 KB each, ~3.5 MB total).
  - **No `.eeg`, `.fdt`, `.set` or `.edf` file was downloaded.**

## 1. Supervisor claims: confirmed or refuted?

### Takeaway
All five claims hold, with qualifiers. Young and old adults: yes. PDDL: yes on NITRC. ~250 MB raw and ~55 MB preprocessed: yes, but these are the **compressed .tar.gz** sizes; uncompressed sizes are ~317 MB and ~59 MB. ICA was applied to the preprocessed data, along with downsampling, filtering and manual rejection. Age is published **only** in 5-year bins.

### Cited Findings
| # | Supervisor claim | Verdict | Evidence (paraphrased) | Source | Label |
|---|---|---|---|---|---|
| 1 | Contains young and old adults | **Confirmed** | NITRC: 228 participants, young N=154 (20-35 y, 45 F) and elderly N=74 (59-77 y, 37 F). The paper reports 227 participants (young N=153). My META table reproduces 154/74 and 45 F/37 F exactly, with the single 35-40 bin counted as young. | [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [Babayan 2019](https://www.nature.com/articles/sdata2018308); [META csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv) | VERIFIED |
| 2 | License is public domain (PDDL) | **Confirmed (with caveats)** | The NITRC "Data Sharing License" section names PDDL and links ODC PDDL 1.0. Caveats: (a) the paper's Usage Notes ask users to agree to data-usage terms that forbid re-identifying individuals; (b) CC BY 4.0 covers the *article*, not the data. See section 2. | [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [PDDL 1.0](https://opendatacommons.org/licenses/pddl/1-0/) | VERIFIED |
| 3 | Raw files ~250 MB per person | **Confirmed as compressed size** | Download page says each raw tar.gz is about 250 MB. S3 listing (215 tarballs): mean 243.5 MB, median 248.5 MB, range 19.0-299.3 MB. **Uncompressed** raw (.eeg+.vhdr+.vmrk): mean 316.9 MB, median 323.0 MB (1 MB = 10^6 bytes). | [EEG download page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON/downloads/download_EEG.html); [S3 listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/Compressed_tar/EEG_MPILMBB_LEMON/) | VERIFIED |
| 4a | Preprocessed ~55 MB per person | **Confirmed as compressed size** | Download page says ~55 MB. S3 (203 tarballs): mean 53.5 MB, median 54.2 MB, range 21.7-55.6 MB. Uncompressed (EC+EO .set/.fdt): mean 58.6 MB, median 59.3 MB. | same as row 3 | VERIFIED |
| 4b | ICA cleaning already applied | **Confirmed** (and much more was done) | Paper: downsampled 2500 -> 250 Hz; 1-45 Hz 8th-order Butterworth band-pass; split into EC/EO; outlier channels and extreme segments removed by visual inspection; PCA kept components explaining 95 % of variance (N≈30); Infomax ICA; eye/blink/heartbeat components removed. EEG_Info also states that ICA components were removed. | [Babayan 2019](https://www.nature.com/articles/sdata2018308); [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info) | VERIFIED |
| 5 | Age stored in coarse bins | **Confirmed: 5-year bins, no exact age anywhere public** | META INFO describes the Age column as 5-year-wide bins. Values seen: 20-25, 25-30, 30-35, 35-40, 55-60, 60-65, 65-70, 70-75, 75-80. The same bins appear in all three participant CSVs and in the GWDG META. The brain-age benchmark code comments that LEMON shares no public exact age and uses the bin midpoint. | [META INFO](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON_INFO); [benchmark convert script](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py) | VERIFIED (bins) / PLAUSIBLE (no exact age elsewhere) |

### Inferences
- When the supervisor quotes "250 MB / 55 MB", they are describing the download tarballs. For disk planning, use the uncompressed figures (~317 MB raw, ~59 MB preprocessed per person).

### Gaps
- None for the claims themselves. Whether exact ages can be obtained on request from MPI CBS was not investigated.

## 2. License and data-use terms (NITRC page, paper, download locations)

### Takeaway
The only explicit data licence is **ODC PDDL 1.0** on the NITRC/INDI page. The paper gives no data licence. It does ask users to accept data-usage terms (no re-identification, especially of behavioural data), and it licenses the article itself under CC BY 4.0. Neither download location has a licence or README file. So the "public domain" label is correct, but a no-re-identification expectation comes with it.

### Cited Findings
| Item | Finding | Source | Label |
|---|---|---|---|
| NITRC/INDI licence | "Data Sharing License" section names **PDDL** and links ODC PDDL 1.0 | [NITRC LEMON page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html) | VERIFIED |
| PDDL link | Resolves (HTTP 200) to the ODC "Public Domain Dedication and License (PDDL) v1.0" page; final URL is `/pddl/1-0/` | [opendatacommons.org](https://opendatacommons.org/licenses/pddl/1-0/) | VERIFIED |
| INDI data DOI | 10.15387/fcp_indi.mpi_lemon redirects (302) to the NITRC LEMON page | [doi.org/10.15387/fcp_indi.mpi_lemon](https://doi.org/10.15387/fcp_indi.mpi_lemon) | VERIFIED |
| INDI ID policy | Subjects are labelled with INDI IDs per FCP-INDI policy. `name_match.csv` maps original IDs (sub-010xxx) to INDI IDs (sub-032xxx): 228 rows. | [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [name_match.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/name_match.csv) | VERIFIED |
| Paper: data licence | No licence is named for the data. Usage Notes describe three access tiers and ask users to first agree to data-usage terms, which prohibit identifying individuals (stressed for behavioural data). | [Babayan 2019, Usage Notes](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Paper: article licence | The article is CC BY 4.0. CC0 applies to the *article's metadata files* (ISA-Tab), not the dataset. | [Babayan 2019, Rights and permissions](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Ethics | Approved by the ethics committee of the University of Leipzig medical faculty (ref. 154/13-ff); Declaration of Helsinki. Written informed consent included agreement to anonymous sharing. | [Babayan 2019, Participants/Recruitment](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Citation request | The paper's "How to cite" gives Babayan et al., Sci. Data 6:180308 (2019). Data citations: INDI DOI above and OpenNeuro ds000221 (MRI only). | [Babayan 2019](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| GWDG mirror | Top level has only 4 folders (Behavioural, Physio, EEG, MRI); no licence/README file. The paper's persistent ID 21.11101/0000-0007-C379-5 resolves to this folder. | [GWDG listing](https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/); [handle API](https://hdl.handle.net/api/handles/21.11101/0000-0007-C379-5) | VERIFIED |
| S3 bucket | `MPI-LEMON/` holds 2 CSVs + 5 prefixes; no licence/README object. The only EEG text file is `EEG_Info` (1,299 B; a byte-identical `EEG_Info~` also exists). | [S3 listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/&delimiter=/) | VERIFIED |
| NITRC project page | Lists behavioural zips only; no licence text seen. Shows a banner saying the repository is under review for possible modification in line with administration directives. | [nitrc.org/projects/mpilmbb](https://www.nitrc.org/projects/mpilmbb) | VERIFIED |

### Inferences
- Discrepancy flag: there is no contradiction in law (PDDL waives rights), but the paper's request for agreement to usage terms is a soft condition that PDDL does not impose. The student should cite the paper, state that no re-identification is attempted, and keep LEMON subjects anonymous (INDI IDs only). For a template-protection project this aligns with the ethics of the work.
- The NITRC "under review" banner is a sustainability risk. Record download dates and keep checksums (S3 ETags are in the listing TSVs).

### Gaps
- No standalone DUA/terms document was found at any download location; the "terms of data usage" mentioned in the paper could not be located as a file.

## 3. Metadata and labels (files, columns, N, age/sex coding, missing values)

### Takeaway
The participant metadata file is `META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv` (21 columns). It is openly downloadable without registration. The S3 copy has 228 rows with INDI IDs; the GWDG copy has 227 rows with original IDs. Sex is coded 1=female, 2=male. Age is in 5-year bins with a gap between 40 and 55. Age and sex have no missing values. Of the 228 participants, 215 have raw EEG and 203 have preprocessed EEG.

### Cited Findings
**Files**
| File | Location | Rows / ID format | Label |
|---|---|---|---|
| META csv (S3) | [S3 META](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv) (46,190 B) | 228 rows, sub-032xxx; first header cell empty | VERIFIED |
| META csv (GWDG) | [GWDG META](https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv) (39,364 B) | 227 rows, sub-010xxx; header "ID", 8th column "Unnamed: 7" | VERIFIED |
| META INFO | [S3 INFO](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON_INFO) | Byte-identical to the GWDG INFO | VERIFIED |
| Short participant files | [Participants_MPILMBB_LEMON.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Participants_MPILMBB_LEMON.csv); [MRI dir Participants_LEMON.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/MRI_MPILMBB_LEMON/Participants_LEMON.csv) | 228 rows each, ID/sex/age-bin only; 0 mismatches with META | VERIFIED |
| Dates | [Dates_LEMON.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/Medical_LEMON/Dates/Dates_LEMON.csv) + [info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/Medical_LEMON/Dates/Dates_info_LEMON) | Relative days only (DAY1, DAY1+n). EEG is on "Day 2": a median of 6 days after the MRI day, range +1 to +32, among raw-EEG participants. | VERIFIED |
| S3 vs GWDG META | After mapping IDs via name_match: 0 sex/age mismatches. The only extra S3 row is **sub-032520** (orig. sub-010313; male, 25-30), which has no EEG. 227 matches the paper's count after one exclusion. | computed from the two CSVs above | VERIFIED |

**META columns (21, S3 order):** ID (blank header) · `Gender_ 1=female_2=male` · `Age` (5-y bin) · `Handedness` · `Education` · `DRUG` · `DRUG_0=negative_1=Positive` · *(blank-named column)* · `Smoking` · `Smoking_num_(Non-smoker=1, Occasional Smoker=2, Smoker=3)` · `SKID_Diagnoses` · `SKID_Diagnoses 1` · `SKID_Diagnoses 2` · `Comments_SKID_assessment` · `Hamilton_Scale` · `BSL23_sumscore` · `BSL23_behavior` · `AUDIT` · `Standard_Alcoholunits_Last_28days` · `Alcohol_Dependence_In_1st-3rd_Degree_relative` · `Relationship_Status` — [S3 META](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/META_File_IDs_Age_Gender_Education_Drug_Smoke_SKID_LEMON.csv) — VERIFIED

**Missing values (empty cells) per column, S3 META, N=228** — computed, VERIFIED
| Column | Missing | Column | Missing |
|---|---|---|---|
| ID, Gender, Age, Handedness, Education, Smoking | 0 each | Hamilton_Scale | 9 |
| DRUG / DRUG_0=negative_1=Positive | 7 / 7 | BSL23_sumscore / BSL23_behavior | 58 / 58 |
| blank-named column 8 | 220 | AUDIT | 8 |
| Smoking_num | 1 | Standard_Alcoholunits_Last_28days | 8 |
| SKID_Diagnoses / SKID_Diagnoses 1 | 8 / 8 | Alcohol_Dependence_... | 7 |
| SKID_Diagnoses 2 | 222 | Relationship_Status | 9 |
| Comments_SKID_assessment | 185 | | |

**Age bin x sex, ALL META participants (N=228; 1=female, 2=male)** — computed, VERIFIED
| Age bin | Female | Male | Total |
|---|---|---|---|
| 20-25 | 25 | 54 | 79 |
| 25-30 | 14 | 47 | 61 |
| 30-35 | 6 | 7 | 13 |
| 35-40 | 0 | 1 | 1 |
| 55-60 | 2 | 2 | 4 |
| 60-65 | 7 | 12 | 19 |
| 65-70 | 16 | 9 | 25 |
| 70-75 | 10 | 12 | 22 |
| 75-80 | 2 | 2 | 4 |
| **Total** | **82** | **146** | **228** |

**Age bin x sex, participants WITH RAW EEG on S3 (N=215)** — computed, VERIFIED
| Age bin | Female | Male | Total |
|---|---|---|---|
| 20-25 | 24 | 50 | 74 |
| 25-30 | 14 | 44 | 58 |
| 30-35 | 6 | 5 | 11 |
| 35-40 | 0 | 1 | 1 |
| 55-60 | 2 | 2 | 4 |
| 60-65 | 6 | 12 | 18 |
| 65-70 | 16 | 9 | 25 |
| 70-75 | 9 | 11 | 20 |
| 75-80 | 2 | 2 | 4 |
| **Total** | **79** | **136** | **215** |

**Age bin x sex, participants WITH PREPROCESSED EEG on S3 (N=203)** — computed, VERIFIED
| Age bin | Female | Male | Total |
|---|---|---|---|
| 20-25 | 22 | 49 | 71 |
| 25-30 | 14 | 40 | 54 |
| 30-35 | 6 | 6 | 12 |
| 35-40 | 0 | 1 | 1 |
| 55-60 | 1 | 2 | 3 |
| 60-65 | 6 | 11 | 17 |
| 65-70 | 15 | 8 | 23 |
| 70-75 | 9 | 10 | 19 |
| 75-80 | 1 | 2 | 3 |
| **Total** | **74** | **129** | **203** |

Group split (bins 20-40 = young, 55-80 = old): all 154/74, raw EEG 144/71, preprocessed 138/65 — computed, VERIFIED. As a secondary cross-check, DISCOVER-EEG reports 213 LEMON EEG participants (143 young, 70 old, plus 1 intermediate-age male) — [DISCOVER-EEG](https://www.nature.com/articles/s41597-023-02525-0) — PLAUSIBLE.

### Inferences
- Bin endpoints overlap (20-25, 25-30 …) and the convention for boundary ages is undocumented. Treat bins as ordinal labels, not intervals.
- The blank 8th META column is probably the "Drug_Substance" field named in the INFO file (8 non-empty cells). This is not confirmed.
- The sample is male-heavy among the young (round 4 recruited 57 young males only, per the paper). Any sex-stratified or age-stratified EER on LEMON is unbalanced. Dortmund, by contrast, has exact ages and 376 F / 232 M (section 8).

### Gaps
- How boundary ages (e.g., exactly 25) were binned.
- Whether exact ages exist under a restricted tier.

## 4. Raw EEG recordings (format, channels, montage, reference, rate, amplifier, protocol, markers, sessions)

### Takeaway
Each subject has **one** BrainVision recording: `.vhdr`/`.vmrk`/`.eeg`, 62 channels (61 scalp + VEOG), INT_16 at 0.1 µV resolution, online reference FCz (not stored), ground at the sternum. The recording comprises 16 interleaved 1-minute blocks starting with EC: 8 EC (marker S210) and 8 EO (S200). Condition markers repeat every 2 s. The sampling rate is 2500 Hz for 208/215 files but **1000 Hz for 6 and 500 Hz for 1**.

### Cited Findings
| Property | Value | Source | Label |
|---|---|---|---|
| Format | BrainVision triplet, `EEG_Raw_BIDS_ID/sub-0323xx/RSEEG/sub-0323xx.{vhdr,vmrk,eeg}`; 215 subjects x 3 files = 645 objects | [S3 listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/); [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info) | VERIFIED |
| Amplifier / cap | BrainAmp MR plus; 62 active ActiCAP electrodes (Brain Products); BrainVision Recorder Professional 1.20.0506 (header comment) | [Babayan 2019 EEG methods](https://www.nature.com/articles/sdata2018308); [sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr) | VERIFIED |
| Channel count | `NumberOfChannels=62` in **all 215** headers (61 scalp, 10-10 positions, + VEOG below the right eye) | paper + header survey of all 215 `.vhdr` | VERIFIED |
| Channel names (file order) | Fp1 Fp2 F7 F3 Fz F4 F8 FC5 FC1 FC2 FC6 T7 C3 Cz C4 T8 **VEOG** CP5 CP1 CP2 CP6 **AFz** P7 P3 **Pz** P4 P8 PO9 **O1** Oz **O2** PO10 AF7 AF3 AF4 AF8 F5 F1 F2 F6 FT7 FC3 FC4 FT8 C5 C1 C2 C6 TP7 CP3 CPz CP4 TP8 P5 P1 P2 P6 PO7 PO3 POz PO4 PO8. Identical in all 13 full headers I compared (one per distinct header size). | [sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr) | VERIFIED |
| Reference / ground | Reference FCz (not recorded as a channel; the header's per-channel reference field is empty); ground at sternum; impedance < 5 kΩ | [Babayan 2019](https://www.nature.com/articles/sdata2018308); header | VERIFIED |
| Resolution / units | Every channel is 0.1 µV per bit; `BinaryFormat=INT_16` in all 215; multiplexed | header survey | VERIFIED |
| Hardware filters | Low cutoff time constant 10 s (≈0.016 Hz; the paper states 0.015 Hz); high cutoff 1000 Hz; notch off; software filters disabled | header (Amplifier Setup) + [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Sampling rate | The paper says 2500 Hz. Headers: **2500 Hz in 208**, **1000 Hz in 6** (sub-032483, -484, -485, -486, -487, -489), **500 Hz in 1** (sub-032426). The paper's preprocessing section mentions excluding files with a "different sampling rate". | header survey; [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Protocol | 16 blocks of 60 s, 8 EC + 8 EO, interleaved, starting with EC; fixation cross for EO; Presentation 16.5 software; whole EEG session about 1.5 h, including the 16-min recording | [Babayan 2019](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Marker codes | S210 = eyes closed, S200 = eyes open (paper + EEG_Info). In the `.vmrk` they appear every 5000 samples (2.0 s at 2500 Hz): 30 per block, 240 per condition in a standard file. Extra codes: `S  1` (in 180 files), `S208` (2 files). | [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info); [sub-032301.vmrk](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vmrk); survey of all 215 `.vmrk` | VERIFIED |
| EC/EO order | **The paper says EC first; EEG_Info says half started with EO.** Marker survey: 212 files start with S210 (EC). 1 file (sub-032385) has only S200 markers. 2 files (sub-032419, sub-032492) have no condition markers. EEG_Info's claim is therefore refuted by the data. | survey of all 215 `.vmrk`; [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info) | VERIFIED |
| File duration | Derived from `.eeg` size / (62 ch x 2 B x fs): median 17.42 min, range 1.33-21.06 min. The recording runs slightly longer than the 16 min of blocks. | S3 listing + header survey | VERIFIED (computed) |
| Sessions per person | **One** EEG recording per participant (single RSEEG folder per subject; EEG on assessment Day 2 only) | [paper Procedure](https://www.nature.com/articles/sdata2018308); S3 listing; [Dates info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Behavioural_Data_MPILMBB_LEMON/Medical_LEMON/Dates/Dates_info_LEMON) | VERIFIED |
| Electrode digitisation | Polhemus PATRIOT + Brainstorm, from round 2 onwards (about the 54th participant): `.mat` files for **145** subjects (~3.3 KB each) | [paper](https://www.nature.com/articles/sdata2018308); [S3 localizer listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Localizer_BIDS_ID/) | VERIFIED |

### Inferences
- The 16 x 60 s block structure means EC and EO each total 8 min. EC blocks sit at minutes 0-1, 2-3, …, 14-15 of the paradigm.
- INT_16 at 0.1 µV gives a ±3276.8 µV range. Clipping is unlikely for scalp EEG but possible during large artefacts.

### Gaps
- The `S  1` and `S208` codes are undocumented in the paper and EEG_Info.
- The 8 files with 2 "New Segment" markers and the 1 file with 4 were not individually inspected (they likely mark recording pauses).

## 5. Preprocessed EEG (format, rate, filters, ICA, removed channels/segments, file naming)

### Takeaway
The preprocessed data are EEGLAB `.set`+`.fdt` files, one EC pair and one EO pair per subject (203 subjects, 812 files). They are 250 Hz, 1-45 Hz band-passed, and PCA+Infomax-ICA cleaned (ocular and cardiac components removed). Bad channels and bad segments were removed by visual inspection, so channel sets and lengths vary per subject.

### Cited Findings
| Property | Value | Source | Label |
|---|---|---|---|
| Format / naming | `EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/sub-0323xx/sub-0323xx_EC.set/.fdt` and `_EO.set/.fdt` (S3). GWDG has a flat folder with `sub-010xxx_EC.fdt` etc. | [S3 listing](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/); [GWDG](https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/) | VERIFIED |
| N | Paper and S3 listing: **203** (4 files each, none incomplete). EEG_Info says 202; the download-page heading says 204. GWDG also has 203 subjects. | [paper Data Records](https://www.nature.com/articles/sdata2018308); listings; [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info); [download page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON/downloads/download_EEG.html) | VERIFIED (discrepancy flagged) |
| Sampling rate | 250 Hz (downsampled from 2500 Hz) | [paper](https://www.nature.com/articles/sdata2018308); a LEMON user paper reports 250 Hz EC data from 203 subjects ([arXiv 2610.02220](https://arxiv.org/pdf/2610.02220), search excerpt) | VERIFIED (paper) / PLAUSIBLE (2nd source) |
| Filters | 1-45 Hz, 8th-order Butterworth band-pass | [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Channel rejection | Outlier channels rejected after visual inspection (jumps/shifts, poor signal). Whether they were interpolated back is **not stated**. | [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED (rejection) / UNVERIFIED (interpolation) |
| Segment rejection | Intervals with extreme peak-to-peak deflections or high-frequency bursts were removed visually; blinks were left for ICA | [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| ICA | EEGLAB 14.1.1b. PCA reduction keeping 95 % variance (N≈30 PCs), then Infomax (runica). Eye movement, blink and heartbeat components removed. Retained ICs: EO mean 19.7 (range 9-30), EC mean 21.4 (range 14-28). | [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| EC/EO separate? | Yes: separate `_EC` and `_EO` files | [paper](https://www.nature.com/articles/sdata2018308); [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info); listing | VERIFIED |
| Sizes | `.fdt` ≈ 28-29 MB per condition, `.set` ≈ 0.7-1.2 MB | S3 listing | VERIFIED |
| Prior use | The paper cites an earlier EEG study on the non-sinusoidal nature of oscillations that used these files. Third-party code (neurokit, citing pycrostates) downloads the GWDG preprocessed set. | [paper](https://www.nature.com/articles/sdata2018308); [neurokit download_lemon.py](https://github.com/neuropsychology/neurokit/blob/f49ad489fd291d99b22df5dac3ad13951ab9cdef/data/lemon/download_lemon.py) | VERIFIED / PLAUSIBLE |

### Inferences
- A 28 MB `.fdt` at 250 Hz float32 with ~60 channels corresponds to about 7.7 min, which is consistent with 8 min of EC minus rejected segments. This is an estimate, not read from the files.
- After PCA to ~30 dimensions and removal of components, the data covariance is rank-deficient (rank ≤ retained ICs, i.e. 9-30). Any covariance or Riemannian feature in the Dortmund pipeline may behave differently on these files.

### Gaps
- Per-file channel count, channel names, reference after preprocessing, and whether VEOG is retained were not checked. They are stored inside the `.set` files, which I did not download. To fill this, read one `.set` header with `mne.io.read_raw_eeglab(..., preload=False)`.

## 6. Sizes, locations and fetch commands (about 20 subjects)

### Takeaway
S3 (INDI IDs) and GWDG (original IDs) both serve per-subject files. S3 additionally serves per-subject `.tar.gz` bundles. For the first 20 subjects that have both variants, the HEAD-verified download is **4.88 GB raw tar.gz** plus **1.07 GB preprocessed tar.gz**.

### Cited Findings
**Totals and per-subject sizes (1 MB = 10^6 B, 1 GB = 10^9 B)** — computed from listings, VERIFIED
| Variant | Location (prefix) | N subj | Objects | Total | Per subject mean / median (min-max) |
|---|---|---|---|---|---|
| Raw, uncompressed | `s3://fcp-indi/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/` | 215 | 645 | 68.14 GB | 316.9 / 323.0 MB (24.8-391.7) |
| Raw, tar.gz | `.../Compressed_tar/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-0323xx.tar.gz` | 215 | 215 | 52.36 GB | 243.5 / 248.5 MB (19.0-299.3) |
| Preprocessed, uncompressed | `.../EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/` | 203 | 812 | 11.89 GB | 58.6 / 59.3 MB (23.9-60.8) |
| Preprocessed, tar.gz | `.../Compressed_tar/EEG_MPILMBB_LEMON/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/sub-0323xx.tar.gz` | 203 | 203 | 10.87 GB | 53.5 / 54.2 MB (21.7-55.6) |
| Localizer | `.../EEG_Localizer_BIDS_ID/` (.mat) | 145 | 145 | 0.49 MB | ~3.3 KB |

Listing endpoint used: `https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=<prefix>` (paginated, anonymous) — [example](https://fcp-indi.s3.amazonaws.com/?list-type=2&prefix=data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/) — VERIFIED.

**Locations**
| Location | Notes | Source | Label |
|---|---|---|---|
| S3 `s3://fcp-indi/data/Projects/INDI/MPI-LEMON/` (HTTP: `https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/...`) | Anonymous HTTP. NITRC notes that files must be requested by literal name (no wildcards over HTTP); Cyberduck with anonymous S3 login is suggested. | [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html) | VERIFIED |
| GWDG `https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/` | Browsable HTTP index (also FTP per the paper). Uses **original IDs** (`sub-010002/RSEEG/sub-010002.eeg` = 316,820,000 B, identical to S3 sub-032301). 220 raw folders, of which 5 show no files (orig. sub-010235, -237, -281, -293, -259). | [GWDG raw index](https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/); [paper Usage Notes](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| NITRC download page | 215 raw, 145 localizer and **215 "preprocessed" links, 13 of which are dead** (no S3 object; e.g. sub-032309 returns HTTP 404) | [download page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON/downloads/download_EEG.html) | VERIFIED |

**20-subject selection (both variants available):** sub-032301…032308, 032310…032321 (sub-032309 has no preprocessed data).
| Download | Expected size | How verified | Label |
|---|---|---|---|
| Raw tar.gz x20 | **4,883,688,689 B ≈ 4.88 GB** (uncompressed ≈ 6.34 GB) | HEAD Content-Length on all 20 URLs (0 missing) | VERIFIED |
| Preprocessed tar.gz x20 | **1,070,917,924 B ≈ 1.07 GB** (uncompressed ≈ 1.17 GB) | HEAD on all 20 URLs (0 missing) | VERIFIED |

Command A, curl (all URLs HEAD-verified; this exact loop was not run, to avoid downloading EEG):
```bash
B=https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/Compressed_tar/EEG_MPILMBB_LEMON
for i in 032301 032302 032303 032304 032305 032306 032307 032308 032310 032311 \
         032312 032313 032314 032315 032316 032317 032318 032319 032320 032321; do
  curl -fSL -o raw_sub-$i.tar.gz  "$B/EEG_Raw_BIDS_ID/sub-$i.tar.gz"
  curl -fSL -o prep_sub-$i.tar.gz "$B/EEG_Preprocessed_BIDS_ID/EEG_Preprocessed/sub-$i.tar.gz"
done
```
Label: VERIFIED (URL pattern and sizes).

Command B, aws CLI (uncompressed files; **not executed because the aws CLI is not installed**):
```bash
aws s3 cp --no-sign-request --recursive \
  s3://fcp-indi/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/ ./lemon_raw \
  --exclude "*" --include "sub-0323[01][0-9]/*" --include "sub-03232[01]/*" --exclude "sub-032309/*"
# add --dryrun first to list what would be copied
```
Label: UNVERIFIED. The prefix is verified, but the filter syntax was not run. The expected size is about 6.3 GB raw, or ≈6.4 GB if the final exclude fails and sub-032309 (≈121 MB) is included.

Command C, GWDG with original IDs (file names match the header DataFile, see section 8):
`https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-010002/RSEEG/sub-010002.{eeg,vhdr,vmrk}`. Map IDs with [name_match.csv](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/name_match.csv). The URL pattern is VERIFIED from the index; the brain-age benchmark's `download_data_lemon.py` uses the same pattern ([code](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/download_data_lemon.py), PLAUSIBLE).

### Inferences
- For a Dortmund-comparable run, fetch raw (≈4.9 GB compressed for 20 subjects). Add preprocessed (≈1.1 GB) only as a sensitivity check.

### Gaps
- The aws filter command was not executed.

## 7. Login-test feasibility (sessions, within-session splits, EER comparability with Dortmund)

### Takeaway
LEMON has **one EEG session per person**: a single ~17-min file recorded on one day, with no retest. Enrollment/probe tests must therefore use within-session splits (block halves, interleaved blocks, or EC vs EO). These are minutes apart and give optimistic EERs. Dortmund offers pre/post on the same day (~2 h apart) and ses-1/ses-2 about 5 years apart. LEMON EERs are comparable at most to Dortmund within-recording or pre/post EERs, never to its 5-year cross-session EER.

### Cited Findings
| Fact | Source | Label |
|---|---|---|
| LEMON: rs-EEG only on assessment Day 2, one 16-min paradigm; one RSEEG file per subject | [paper](https://www.nature.com/articles/sdata2018308); S3 listing | VERIFIED |
| LEMON: 8 EC + 8 EO blocks of 60 s, interleaved, EC first; markers every 2 s | paper; `.vmrk` survey | VERIFIED |
| LEMON: 212/215 files have the clean 16-block structure. Exceptions: sub-032385 (EO markers only), sub-032419 and sub-032492 (no condition markers). sub-032347, -366 and -369 have 36/24/34 markers in the first EC block instead of 30. | `.vmrk` survey | VERIFIED |
| Dortmund ds005385: per session, separate EC and EO files before (acq-pre) and after (acq-post) a ~2 h cognitive battery; each ~3 min (RecordingDuration 184 s); ses-2 about 5 years later | [ds005385 eeg.json](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_eeg.json); [file listing](https://s3.amazonaws.com/openneuro.org?list-type=2&prefix=ds005385/sub-001/) | VERIFIED |
| Dortmund: 608 participants, all with ses-1; **208 with ses-2** | [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); [Getzmann et al. 2024, Sci Data](https://consensus.app/papers/details/w:26534b2e-6b59-45ff-88e4-bca2dbc9f4c2/?utm_source=claude_desktop) | VERIFIED / PLAUSIBLE (paper via Consensus abstract) |
| EEG-biometrics work generally reports performance loss across sessions (temporal variability); EC rest was reported as the most stable paradigm in one 2026 study | [Usman et al. 2026, Sci Rep](https://consensus.app/papers/details/w:7e5807ac-4de2-48bb-abcb-20d8213afb67/?utm_source=claude_desktop) | PLAUSIBLE |
| LEMON has already been used for EEG person identification (EO and EC; shallow classifier). Accuracy fell as the number of subjects grew and rose with age. | [Svetlakov et al. 2021, USBEREIT](https://consensus.app/papers/details/w:dd5de370-3de2-4701-ab9c-535e0bf040a3/?utm_source=claude_desktop) | PLAUSIBLE |

**Candidate LEMON enrollment/probe splits** (my design; inference)
| Split | Enrollment | Probe | Gap | Closest Dortmund analogue | Expected bias |
|---|---|---|---|---|---|
| S1 EC halves | EC blocks 1-4 (min 0-7, 4 min of EC) | EC blocks 5-8 (min 8-15) | ~1-15 min | Within one 3-min file (first vs second half) | Optimistic |
| S2 EC interleaved | odd EC blocks | even EC blocks | ~2 min | Within one file | Most optimistic |
| S3 cross-condition | EC blocks | EO blocks | ~1 min | task-EyesClosed vs task-EyesOpen, same acq | State change, no time gap |
| S4 duration-matched | 3 EC blocks (3 min, like a Dortmund file) | 3 other EC blocks | minutes | Dortmund pre vs post (~2 h, same cap session) | Still optimistic vs Dortmund ses-1/ses-2 |

### Inferences
- To keep EER comparable, run the Dortmund pipeline in the same within-session mode (e.g., Dortmund acq-pre first half vs second half, or pre vs post) as a reference row next to LEMON. Report Dortmund's 5-year ses-1/ses-2 EER separately, labelled "not reproducible on LEMON".
- LEMON blocks are 1 min each, so any template needing more than 60 s of continuous EEG must either concatenate non-adjacent blocks (adding boundaries) or use fewer, shorter windows than Dortmund's 3-min files.
- 212 raw files carry EC markers. Two of them are shorter than the full paradigm: sub-032309 (6.5 min) and sub-032382 (13.9 min). A balanced EC-halves split is therefore feasible for about 210 subjects (section 9).

### Gaps
- No published LEMON EER under a within-session split was found to benchmark against.

## 8. Dortmund -> LEMON transfer "with no changes": concrete constraints

### Takeaway
Shared basics: 60 channels including Pz, O1 and O2 (identical names), the same online reference (FCz, not stored in either dataset), and the Brain Products amplifier family. What differs: **file format** (EDF vs BrainVision/EEGLAB), **sampling rate** (1000 vs 2500/1000/500 vs 250 Hz), **condition layout** (separate 3-min files vs interleaved 1-min blocks defined by markers), **VEOG channel**, and **DataFile name mismatch** in every S3 header. The raw BrainVision data is the fair counterpart of Dortmund raw. A strict "no changes" run is only possible if the pipeline already reads sfreq from the file, selects channels by name, and gets EC/EO segments from a loader layer.

### Cited Findings
| Aspect | Dortmund ds005385 | LEMON raw | LEMON preprocessed | Source | Label |
|---|---|---|---|---|---|
| Licence | CC0 | PDDL | PDDL | [ds005385 dataset_description](https://s3.amazonaws.com/openneuro.org/ds005385/dataset_description.json); [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html) | VERIFIED |
| Format | EDF (`*_eeg.edf`), BIDS | BrainVision | EEGLAB .set/.fdt | listings | VERIFIED |
| Channels | 64 EEG, no EOG | 61 scalp + VEOG | variable (bad channels removed) | [ds005385 channels.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/sub-001/ses-1/eeg/sub-001_ses-1_task-EyesClosed_acq-pre_channels.tsv); vhdr; paper | VERIFIED |
| Shared channels | **60**: Fp1 Fp2 F7 F3 Fz F4 F8 FC5 FC1 FC2 FC6 T7 C3 Cz C4 T8 CP5 CP1 CP2 CP6 P7 P3 **Pz** P4 P8 PO9 **O1** Oz **O2** PO10 AF7 AF3 AF4 AF8 F5 F1 F2 F6 FT7 FC3 FC4 FT8 C5 C1 C2 C6 TP7 CP3 CPz CP4 TP8 P5 P1 P2 P6 PO7 PO3 POz PO4 PO8 (same relative order in both) | | | computed from the two channel lists | VERIFIED |
| Only in one dataset | Dortmund-only: TP9, TP10, FT9, FT10 | LEMON-only: AFz, VEOG | | computed | VERIFIED |
| Naming | Identical 10-10 labels and case for the shared 60; no renaming needed | | | computed | VERIFIED |
| Online reference | FCz | FCz | not stated | eeg.json; [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED / UNVERIFIED (prep) |
| Ground | AFz (so AFz is not a channel in Dortmund) | sternum | n/a | eeg.json; paper | VERIFIED |
| Amplifier / cap | BrainAmp DC; actiCAP 64 (cap manufacturer listed as EasyCap) | BrainAmp MR plus; ActiCAP | n/a | eeg.json; paper | VERIFIED |
| Sampling rate | 1000 Hz | 2500 Hz (208), 1000 Hz (6), 500 Hz (1) | 250 Hz | eeg.json; header survey; paper | VERIFIED |
| Hardware band | DC to 250 Hz (channels.tsv) | 10 s time constant (~0.016 Hz) to 1000 Hz | 1-45 Hz | channels.tsv; vhdr; paper | VERIFIED |
| Line frequency | 50 Hz | (Germany; not stated in files) | removed by 45 Hz low-pass | eeg.json | VERIFIED / inference |
| Condition layout | separate EC and EO files, ~3 min each, pre and post, ses-1/ses-2 | one file, 8 x 60 s EC (S210) + 8 x 60 s EO (S200) interleaved | separate _EC and _EO files, segments removed | listings; vmrk; paper | VERIFIED |
| Units in file | µV (channels.tsv) | 0.1 µV/bit, unit µV in header | EEGLAB µV | channels.tsv; vhdr; MNE source | VERIFIED |
| Units in MNE | (EDF reader scales by physical dimension; not checked in source) | `read_raw_brainvision` maps "µV" to 1e-6, so data come out in **volts** | `read_raw_eeglab` applies `CAL = 1e-6` (assumes µV), so **volts** | [MNE brainvision.py (main)](https://github.com/mne-tools/mne-python/blob/main/mne/io/brainvision/brainvision.py); [MNE eeglab.py (main)](https://github.com/mne-tools/mne-python/blob/main/mne/io/eeglab/eeglab.py) | UNVERIFIED (EDF) / VERIFIED (BV, EEGLAB) |
| Age / sex labels | exact age 20-70 y; sex M/F (376 F, 232 M) | 5-year bins; 1=female, 2=male | same | [participants.tsv](https://s3.amazonaws.com/openneuro.org/ds005385/participants.tsv); META | VERIFIED |

**MNE reading pitfalls specific to LEMON**
| Issue | Evidence | Source | Label |
|---|---|---|---|
| **DataFile mismatch on S3**: in all 215 S3 headers, `DataFile=`/`MarkerFile=` still name the original file (211 x `sub-010xxx.eeg`; also `Untitled.eeg`, `sub-010044eeg.eeg`, `lemon_037.eeg`, and one `LEMON###.#.eeg`), while S3 objects are named `sub-0323xx.eeg` | header survey of all 215 | [sub-032301.vhdr](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-032301/RSEEG/sub-032301.vhdr) | VERIFIED |
| MNE builds the `.eeg` path from the header's DataFile. Up to v1.12.0 there is no override. From v1.13 an `overrides={"data_fname": ...}` option exists, and a stale MarkerFile automatically falls back to the sibling `.vmrk` with a warning. There is **no automatic fallback for a stale DataFile**. | source code at tags v1.12.0, v1.13.2 and main | [v1.12.0](https://github.com/mne-tools/mne-python/blob/v1.12.0/mne/io/brainvision/brainvision.py); [v1.13.2](https://github.com/mne-tools/mne-python/blob/v1.13.2/mne/io/brainvision/brainvision.py); [docs](https://mne.tools/stable/generated/mne.io.read_raw_brainvision.html) | VERIFIED (code) |
| Latest MNE on PyPI is 1.13.2 | [PyPI JSON](https://pypi.org/pypi/mne/json) | | VERIFIED |
| MNE documentation warns that renaming BrainVision files breaks their internal links; MNE-BIDS `copyfile_brainvision` repairs them | [MNE tutorial](https://mne.tools/stable/auto_tutorials/io/20_reading_eeg_data.html); [MNE-BIDS example](https://mne.tools/mne-bids/stable/auto_examples/rename_brainvision_files.html) | | PLAUSIBLE (search excerpts of primary docs) |
| GWDG files keep their original names, so stock MNE reads 211/215 of them. For example, orig. sub-010020 (= sub-032313) is stored as `sub-010020.eeg` but its header says `Untitled.eeg`, so it still fails. | GWDG index + header survey | [GWDG sub-010020](https://ftp.gwdg.de/pub/misc/MPI-Leipzig_Mind-Brain-Body-LEMON/EEG_MPILMBB_LEMON/EEG_Raw_BIDS_ID/sub-010020/RSEEG/) | VERIFIED |
| VEOG is read as an EEG channel by default. MNE's default `eog` names are HEOGL/HEOGR/VEOGb, so LEMON's "VEOG" is not matched; the benchmark sets it to "eog" explicitly. | [MNE docs signature](https://mne.tools/stable/generated/mne.io.read_raw_brainvision.html); [benchmark code](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py) | | PLAUSIBLE (docs excerpt + third-party code) |
| `read_raw_eeglab` falls back to `<set basename>.fdt` if the `.fdt` named inside the `.set` is missing, so renamed preprocessed files still load (with a warning) | [MNE eeglab.py v1.13.2](https://github.com/mne-tools/mne-python/blob/v1.13.2/mne/io/eeglab/eeglab.py) | | VERIFIED (code) |
| Sex-coding trap: LEMON's 1=female/2=male is the reverse of MNE `subject_info` (1=male, 2=female); the benchmark remaps it | [benchmark code](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/convert_lemon_to_bids.py) | | VERIFIED (code read) |
| Cross-dataset precedent: an automated-artifact-removal benchmark trained on TUEG and evaluated on ds005385, LEMON and TDBRAIN without target fitting; a separate study found covariance re-centering necessary to generalise brain-age models to an independent dataset recorded with a different device (LEMON n=213 was one of its datasets) | [Hajhassani et al. 2026, arXiv](https://consensus.app/papers/details/w:79564b88-aad1-495b-88d6-921d8ae1192f/?utm_source=claude_desktop); [Mellot et al. 2023](https://consensus.app/papers/details/w:1767c2b3-0235-499d-be95-d6954e43e3a4/?utm_source=claude_desktop) | | PLAUSIBLE |

### Inferences
- **Fair match:** LEMON **raw** BrainVision is the counterpart of Dortmund raw EDF: unprocessed, FCz reference, wide-band. The preprocessed variant has already been ICA-cleaned, PCA-reduced, 1-45 Hz filtered, resampled to 250 Hz and visually pruned. Running the Dortmund pipeline on it would double-clean the data and hand LEMON an advantage that Dortmund does not get, so EERs would not be comparable. Use preprocessed data only as a labelled sensitivity analysis.
- **Minimum adapter layer** (outside the pipeline proper; document it as "loader, not pipeline change"):
  1. Fix DataFile: either pass `overrides={"data_fname": "<file>.eeg"}` (MNE ≥ 1.13), or patch the `DataFile=`/`MarkerFile=` lines, or download from GWDG and handle the 4 odd headers.
  2. Set VEOG to type eog, or drop it.
  3. Cut EC (S210) and EO (S200) blocks from the markers into per-condition segments, mirroring Dortmund's task-EyesClosed/EyesOpen files.
  4. Resample to the pipeline's working rate. Dortmund raw is 1000 Hz; LEMON is mostly 2500 Hz with 7 exceptions.
- **Re-referencing:** the online references match (FCz in both, unstored). If the pipeline re-references to the average, compute the average over the 60 shared channels in both datasets. Otherwise the reference differs: 64 channels including TP9/TP10/FT9/FT10 in Dortmund versus 61 including AFz in LEMON. Electrode-wise features at Pz/O1/O2 under FCz reference transfer without change.
- **Montage:** if the pipeline applies a standard montage by name, all 60 shared names exist in standard_1005. That montage call is used in the benchmark config ([config](https://github.com/meeg-ml-benchmarks/brain-age-benchmark-paper/blob/main/config_lemon_eeg.py), PLAUSIBLE).
- **Hard-coded assumptions that would break** a no-change run: a fixed 64-channel count or index-based channel picks; a fixed sfreq=1000; expecting one file per condition; EDF-only readers; reading age as a number (LEMON has strings such as "20-25"); sex coded as M/F.
- **Amplitude units:** all three MNE readers return volts, so thresholds written in volts transfer unchanged. A Dortmund-specific absolute-amplitude rejection threshold may reject differently on LEMON because hardware band and electrode type differ (inference).

### Gaps
- MNE's EDF unit handling for ds005385 files was not checked in source.
- The reference, channel set and VEOG status inside the preprocessed `.set` files are unverified.

## 9. Known issues (missing/corrupt EEG, channels, markers, count discrepancies)

### Takeaway
12 of 215 raw files have a serious defect: non-2500 Hz (7), truncated (3), or no EC markers (3), with overlap. Another 3 have an irregular first block. Most overlap with the 13 the authors excluded from preprocessing. Published counts disagree across the paper, EEG_Info, the download page and the listings. No EEG technical-validation section exists in the paper.

### Cited Findings
| Issue | Subjects / numbers | Source | Label |
|---|---|---|---|
| Authors excluded 13 raw datasets from preprocessing, citing missing event information, different sampling rate, mismatching headers or insufficient quality | Raw but not preprocessed on S3: sub-032309, -365, -366, -374, -382, -410, -419, -426, -485, -486, -487, -489, -492 | [paper](https://www.nature.com/articles/sdata2018308); listings | VERIFIED |
| Different sampling rate | 500 Hz: sub-032426. 1000 Hz: sub-032483, -484, -485, -486, -487, -489 (-483 and -484 nevertheless have preprocessed files) | header survey | VERIFIED |
| Truncated / short files | sub-032492 1.33 min, sub-032309 6.48 min, sub-032382 13.87 min (all others ≥ 16.65 min) | sizes + headers | VERIFIED (computed) |
| Missing or odd condition markers | none: sub-032419, sub-032492. EO only: sub-032385 (still has preprocessed EC/EO files). First block of 36/24/34 markers: sub-032347, -366, -369. Codes `S  1` in 180 files and `S208` in 2. | `.vmrk` survey | VERIFIED |
| Secondary confirmation | DISCOVER-EEG discarded 2 LEMON recordings as truncated in both conditions and 1 more for lacking EC markers, leaving 210 EC / 211 EO | [DISCOVER-EEG, Sci Data 2023](https://www.nature.com/articles/s41597-023-02525-0) | PLAUSIBLE |
| Preprocessed without raw | sub-032437 has `_EC/_EO` files on S3 but no raw file in the S3 raw folder | listings | VERIFIED |
| Header DataFile names stale | all 215 on S3; 4 odd names even on GWDG | section 8 | VERIFIED |
| Count discrepancies | Participants: paper 227 vs NITRC/S3 META 228 (extra sub-032520, no EEG) vs GWDG META 227. EEG: paper says rs-EEG obtained in 216 participants vs 215 raw files publicly. Preprocessed: paper/S3/GWDG 203 vs EEG_Info 202 vs download page 204 (with 215 links, 13 dead). | paper; [NITRC](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html); [EEG_Info](https://fcp-indi.s3.amazonaws.com/data/Projects/INDI/MPI-LEMON/EEG_MPILMBB_LEMON/EEG_Info); [download page](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON/downloads/download_EEG.html) | VERIFIED |
| Protocol description conflict | Paper: all recordings start with EC. EEG_Info: half start with EO. Data: 212/213 marker-bearing files start EC. | section 4 | VERIFIED |
| Technical validation | The paper's Technical Validation covers MRI and behaviour only. For EEG it says only that all datasets were manually double-checked for missing/corrupt data. | [paper](https://www.nature.com/articles/sdata2018308) | VERIFIED |
| Empty GWDG folders | 5 raw folders without files (orig. sub-010235, -237, -259, -281, -293; the first four map to sub-032443, -445, -488, -500) | GWDG index | VERIFIED |
| Localizer coverage | 145/215 only (digitisation started in round 2) | paper; listing | VERIFIED |

### Inferences
- Recommended LEMON raw exclusion list for an EC login test: the 3 short files plus the 3 files without EC markers. sub-032492 is in both groups, so 5 unique files are removed, leaving 210 subjects. Also dropping the 7 non-2500 Hz files (for a pipeline that cannot resample) leaves 203.

### Gaps
- No later paper reporting channel-level problems in LEMON raw (e.g., specific bad electrodes) was found within the search budget.

## 10. URL resolution and access dates

### Takeaway
Both required URLs resolve (HTTP 200) on 2026-11-28.

### Cited Findings
| Requested URL | Final URL | Status | Access date | Label |
|---|---|---|---|---|
| https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html | same (no redirect); page title "Max Planck Institut Leipzig Mind-Brain-Body Dataset - LEMON" | 200 (curl + Firecrawl) | 2026-11-28 | VERIFIED |
| https://doi.org/10.1038/sdata.2018.308 | https://www.nature.com/articles/sdata2018308 (handle API value; curl final URL adds a cookie-check query string) | 200 | 2026-11-28 | VERIFIED |
| Paper identity | Babayan et al., "A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults", Sci. Data 6:180308, published 2019-02-12 | [nature.com](https://www.nature.com/articles/sdata2018308) | 2026-11-28 | VERIFIED |

### Inferences
- None.

### Gaps
- None.
