# Sex, age / brain-age and alpha–age effects in resting-state EEG: literature map, expected numbers, and pipeline-bug checklist

Access date for all sources: 2026-11-28. Scope: (c) sex classification and age / brain-age prediction from resting-state EEG; (f) resting alpha power vs age. Context: attackers infer sex and age from per-channel delta/theta/alpha/beta/gamma band-power templates (2-s epochs); "alpha check" = eyes-closed (EC) alpha at Pz, O1, O2, young vs old, on Dortmund Vital Study (ds005385, ages 20-70) and LEMON (young/old groups).

**Tools used / failed**
- Consensus `search`: first batch of 3 calls failed with "Rate limit exceeded"; 2 later calls succeeded (alpha-age query; EEG-reference query). Usage message recorded once (as instructed): "Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop"
- Firecrawl `firecrawl_research_search_papers` (4 calls, all OK); `firecrawl_research_read_paper` (10 calls; 8 returned full-text passages, 2 returned nothing: Khayretdinova 2024 and Cesnaite 2023, which are paywalled); `firecrawl_scrape` (bioRxiv: HTTP 403 failed; ScienceDirect pages for Engemann 2022, Khayretdinova 2024, Cesnaite 2023, Tröndle 2023 OK via query extraction; OpenNeuro ds005385 OK); `firecrawl_search` with developer category (MNE docs, OK).
- WebFetch: PubMed (2 calls failed with a cookie wall); bioRxiv (HTTP 429, failed); Europe PMC REST API (4 calls OK, used for abstracts/metadata); Semantic Scholar API (OK); MNE-Python documentation pages (6 calls OK).
- WebSearch: loaded via ToolSearch, not called (Consensus/Firecrawl/Europe PMC were enough). Perplexity: not available in this session. Playwright / in-app browser: not used.
- Scholar Sidekick: `exportCitation` (1 call, 12 DOIs, BibTeX, OK); `auditBibliography` (1 call, 12 entries, OK; I parsed the large JSON output with a local Python one-liner); `formatCitation` IEEE (1 batched call, OK) and ACM (1 batched call, OK).

**Labels used:** VERIFIED = I saw it in the primary source (abstract or full text; noted which). PLAUSIBLE = only seen in a secondary source. UNVERIFIED = not confirmed in this session. "Publisher full text (automated extraction)" means a Firecrawl query extracted the value from the publisher's article page. That counts as primary, but a human should check the table cell before quoting it in the final report.

---

## Key question 1: Sex classification from resting EEG (accuracy, N, features, bands/regions, confounds)

### Takeaway
Sex can be decoded from resting EEG at about 70–80% (balanced) accuracy with band-power and other hand-crafted features plus linear or tree models, and at about 80–91% with deep nets on raw signals in large datasets. Reported AUCs run from 0.72 (one spectral feature) to about 0.89–0.95 (deep nets, large N). The information is spread over bands and the scalp. A big part of it looks topographic or anatomical (volume conduction, skull, heart artifacts) rather than "neural". Results that depend on a single band, such as beta, do not replicate consistently. For a band-power template attacker, about 70–80% balanced accuracy is realistic. Accuracy above about 90% from band power alone on a few hundred subjects should be checked for leakage or confounds.

### Cited Findings

**Literature map: sex**

| Paper (DOI) | Dataset & N | Paraphrased finding | How to use | Status |
|---|---|---|---|---|
| van Putten, Olbrich, Arns 2018, *Sci Rep* 8:3069, [10.1038/s41598-018-21495-7](https://doi.org/10.1038/s41598-018-21495-7) | Brain Resource International Database, 6 labs on one standardized platform; N = 1308 healthy adults (18–98 y, mean 43.4 ± 18.4, 47% male); EC, 2-s epochs, 24 ch, averaged-mastoid reference, 0.5–25 Hz, 128 Hz | A 6-layer CNN on raw 2-s EC epochs classified sex with 81% subject-level accuracy on a held-out test set of 308 (chance threshold 63% by simulation). Logistic regression on beta power from all channels reached only 70%. Females had slightly higher power at all frequencies, most visibly in beta (12–25 Hz). | **Baseline** (closest match to the 2-s EC template design): ~70% for band power with a linear model, ~81% for a deep net. **Caution:** gamma was filtered out (0.5–25 Hz). | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1038/s41598-018-21495-7) |
| Jochmann et al. 2023, *Hum Brain Mapp* 44(14):4848–4858, [10.1002/hbm.26417](https://doi.org/10.1002/hbm.26417) | TUH EEG corpus, clinically "normal" recordings; 1140 patients, separate evaluation set of 142 (57% female) | A shallow CNN reached 78% ± 2% balanced accuracy on raw data, 74% after ICA, and 81% as an ensemble. Each single band (δ…γ) gave 70–75%, so no band stood out. Sex was still decodable (68%) after time-shuffling, which leaves only topography, and dropped to chance (61%, n.s.) once topography was destroyed. In raw data, relevance clustered on cardiac QRS complexes, and the authors point to anatomy and volume conduction as likely sources. | **Caution / confounds:** ECG leakage, topography and anatomy; ~80% looks like a ceiling across methods. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1002/hbm.26417) |
| Khayretdinova et al. 2024, *NeuroImage* 285:120495, [10.1016/j.neuroimage.2023.120495](https://doi.org/10.1016/j.neuroimage.2023.120495) | TDBRAIN; N = 1051 (527 M / 524 F), 18–88 y (mean 46.0 ± 15.5); EC + EO, 4-s epochs; mostly psychiatric patients | LightGBM on 4298 qEEG features (absolute and relative power, connectivity, signal statistics) reached 80% ± 4.2 balanced accuracy (AUC 0.880). A DCNN on raw data reached 84.1% ± 4.3 (AUC 0.891). The important LightGBM features involved left fronto-central/parietal connectivity and both slow (δ, θ) and fast (β, γ) bands. | **Baseline** for a feature-based attacker (~80% bal. acc.). **Caution:** clinical sample. | VERIFIED (abstract via Europe PMC + publisher full text, automated extraction) — [Source](https://doi.org/10.1016/j.neuroimage.2023.120495) |
| Bomatter et al. 2024, *eBioMedicine* 106:105259, [10.1016/j.ebiom.2024.105259](https://doi.org/10.1016/j.ebiom.2024.105259) | TUAB normal recordings, N = 1363 (56% F), 0–95 y, average reference; TDBRAIN; >2600 recordings in total | Across models (log-power "log-diagonal", SPoC, Riemann, ShallowNet), sex balanced accuracy was ~75–85% on TDBRAIN and ~84% on TUAB with basic artifact rejection (~80% without). Combining all frequencies gave AUC near 0.9; single frequency regions peaked near AUC 0.8 (8–16 Hz on TDBRAIN, >16 Hz on TUAB). Autoreject raised sex AUC by 0.071, while ICA lowered it by 0.047, which suggests that peripheral (non-brain) signals carry part of the sex information. | **Method + caution:** a simple log band-power ridge model is competitive with deep nets; artifacts (ECG, EMG, eyes) feed the attacker. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1016/j.ebiom.2024.105259) |
| Bučková et al. 2020, *Front Neurosci* 14:589303, [10.3389/fnins.2020.589303](https://doi.org/10.3389/fnins.2020.589303) | 134 patients with major depression; 19 ch, average reference; relative beta 12–25 Hz | Women had higher relative beta at all 19 electrodes. One feature (mean relative beta) gave AUC 0.72–0.74 and up to 77% accuracy at the best threshold. The 19-channel logistic model dropped to AUC 0.64–0.72 under leave-one-out, i.e., it overfitted. | **Baseline + caution:** one spectral feature reaches AUC ~0.72; multichannel band-power models with small N overfit. Accuracies are threshold-optimised and therefore optimistic. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.3389/fnins.2020.589303) |
| Tveter et al. 2024, *Brain Informatics*, [10.1186/s40708-024-00239-6](https://doi.org/10.1186/s40708-024-00239-6) | Child Mind Institute HBN, 5–21 y, 1780 subjects (sex-balanced), 129 ch, 2-s epochs, subject-disjoint folds | InceptionNetwork reached 90.7% accuracy (AUC 0.947), and an ensemble 91.1%. Every frequency band alone still classified sex well. | **Upper bound** for raw-signal deep learning with large N; children, so not directly comparable. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1186/s40708-024-00239-6) |
| Truong, Milham, Makeig, Delorme 2021, arXiv:2105.04762 (preprint) | Child Mind Institute, 1574 participants, 24 ch | CNNs on raw EEG beat CNNs on spectral features for sex classification. | **Method:** raw-signal models outperform spectral templates, so a band-power attacker is a lower bound. | VERIFIED (abstract; preprint, not peer-reviewed) — [Source](https://arxiv.org/abs/2105.04762) |
| Park, Lee, Kwon, Jeong 2026, *Front Aging Neurosci*, [10.3389/fnagi.2026.1869339](https://doi.org/10.3389/fnagi.2026.1869339) | Dortmund Vital Study ds005385, 608 adults, 3229 recordings | Male vs female had no effect on occipital relative alpha (β = −0.0035, p = .78). The global theta/alpha ratio was slightly higher in males (β = 0.076, p = .016, FDR p = .032). | **Caution:** do not expect sex signal in posterior relative alpha; look at other bands and topography. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.3389/fnagi.2026.1869339) |
| Hagemann et al. 2008, *Clin Neurophysiol* 119(6):1271–1280, [10.1016/j.clinph.2008.02.010](https://doi.org/10.1016/j.clinph.2008.02.010) | 49 subjects, 58-ch resting EEG on 3 occasions, skull thickness from 1.5 T MRI | Alpha power at frontal, temporal and parietal sites correlated only moderately with local skull thickness (r between −.36 and .10). The authors conclude skull thickness is a source of error in alpha-magnitude measures. | **Confound:** head and skull anatomy differ by sex and modulate absolute amplitude. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1016/j.clinph.2008.02.010) |

**Specific numbers and confounds**
- Same-dataset feature vs deep comparison: band power with logistic regression gave 70%, the CNN 81%, and models trained on one hemisphere only 75–76% ([van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7)). VERIFIED.
- Jochmann et al. note that van Putten (deep net), a naive-Bayes/random-forest study, and their shallow CNN all land near 80%. They read this recurring ~80% as a possible limit set by overlapping male/female distributions ([Jochmann 2023](https://doi.org/10.1002/hbm.26417)). VERIFIED (their interpretation).
- Band specificity is contested. Beta was emphasised by [van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7) and replicated as relative beta by [Bučková 2020](https://doi.org/10.3389/fnins.2020.589303). It was contradicted by [Jochmann 2023](https://doi.org/10.1002/hbm.26417) (no band stands out) and [Tveter 2024](https://doi.org/10.1186/s40708-024-00239-6) (all bands work). [Khayretdinova 2024](https://doi.org/10.1016/j.neuroimage.2023.120495) found both low and high bands important. VERIFIED.
- Regions: frontal single channels were most accurate in Jochmann et al. A greedy selection of six channels (F4, Fp2, C4, T6, Pz, O1) already exceeded 70%, and the authors found no focal region ([Jochmann 2023](https://doi.org/10.1002/hbm.26417)). VERIFIED.
- ECG artifact confound: in raw clinical EEG the CNN relied on QRS-locked cardiac activity. ICA reduced this and cost about 4% accuracy, yet sex stayed decodable ([Jochmann 2023](https://doi.org/10.1002/hbm.26417)). Peripheral signals enabled sex and age prediction but explained only part of the performance ([Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259)). VERIFIED.
- Head size, skull thickness, volume conduction: sex was decodable from topography alone, and the authors argue that brain-size-related tissue differences change how signals propagate ([Jochmann 2023](https://doi.org/10.1002/hbm.26417)). Skull thickness relates to alpha amplitude ([Hagemann 2008](https://doi.org/10.1016/j.clinph.2008.02.010)). Tveter et al. cite thinner female skulls as a possible source of higher female amplitude ([Tveter 2024](https://doi.org/10.1186/s40708-024-00239-6)); that is PLAUSIBLE (secondary claim inside Tveter).
- Recording site and device: van Putten pooled 6 labs, but on one standardized platform with the same amplifiers ([van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7)). In the Engemann benchmark, CHBP mixed 64- and 128-channel caps, which may have changed covariance structure and hurt spatial models ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- Age–sex imbalance confound in LEMON: young group N = 153 (45 female, 20–35 y), elderly N = 74 (37 female, 59–77 y) ([Babayan 2019](https://doi.org/10.1038/sdata.2018.308)). Engemann et al. report 82 females (mean age 44.2) vs 145 males (mean age 36) and explicitly flag the sex imbalance ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). In LEMON, a sex classifier can partly succeed by detecting age. VERIFIED.
- Dortmund class balance: 376 female (61.8%) vs 232 male ([Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w)). Always predicting "female" scores 61.8% accuracy, so report balanced accuracy or AUC. VERIFIED.

### Inferences
- Expected result for the Lab-5 sex attacker (per-channel 5-band power from 2-s epochs, averaged per subject, linear or tree model, subject-disjoint CV): balanced accuracy ≈ 0.65–0.80, AUC ≈ 0.70–0.85 on Dortmund (N = 608). Basis: band-power baselines of 70% ([van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7)), AUC 0.72 ([Bučková 2020](https://doi.org/10.3389/fnins.2020.589303)), 80% bal. acc. with 4298 features ([Khayretdinova 2024](https://doi.org/10.1016/j.neuroimage.2023.120495)), and log-power ridge near deep-net level ([Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259)).
- Red flags: >90% bal. acc. from band power alone on a few hundred subjects, or a big drop when switching from epoch-level to subject-level CV. Either points to leakage (epochs of one subject in both train and test), device/session confounds, or an age-matched-sex imbalance (especially in LEMON).
- To make the privacy claim robust, attackers should also be tested on age-matched sex subsamples and after ECG/EOG cleaning. If accuracy survives, the claim is "sex inferable from the template", even if part of the signal is anatomical rather than neural.

### Gaps
- No peer-reviewed sex-classification accuracy on the Dortmund Vital Study itself was found. The Dortmund papers found analyse age, alpha, asymmetry, small-world networks, fatigue and fingerprinting.
- The Jochmann/van Putten "~80% ceiling" is an interpretation, not a formal bound.
- A quantitative paper isolating head size or intracranial volume as a mediator of EEG sex decoding (EEG + MRI in the same people) was not found in this session. Hagemann 2008 covers skull thickness vs alpha, not sex decoding.

---

## Key question 2: Age and brain-age prediction from resting EEG (MAE, R², age ranges, features, realistic expectations)

### Takeaway
Resting-EEG brain-age models in adults typically reach MAE ≈ 6–11 years and R² ≈ 0.3–0.75. Hand-crafted features with a random forest give R² ≈ 0.2–0.5 (MAE ≈ 10–11 y on wide-range sets). MAE depends strongly on the age range and its distribution, so it must be compared against a dummy predictor: in the Engemann benchmark the dummy MAE is 18.7 y on bimodal LEMON but 7.3 y on young-skewed CHBP. On Dortmund (20–70, roughly flat) a band-power linear or tree model should beat a dummy MAE of about 12 y and land near MAE 8–10 y (R² ≈ 0.3–0.5). LEMON's two groups make R² misleading, but make young-vs-old classification easy.

### Cited Findings

**Literature map: age / brain-age**

| Paper (DOI) | Dataset & N, age range | Paraphrased finding | How to use | Status |
|---|---|---|---|---|
| Engemann et al. 2022, *NeuroImage* 262:119521, [10.1016/j.neuroimage.2022.119521](https://doi.org/10.1016/j.neuroimage.2022.119521) | Cam-CAN MEG (646, 18.5–88.9 y); LEMON EEG (227, 20–77, bimodal, EC + EO pooled, 62-ch, data in V, SD 9.1 µV); CHBP EEG (282, 18–68, mean 32 ± 9.3); TUAB EEG (1385, ~0–95 y) | Reusable BIDS/MNE benchmark of 5 pipelines with 10-fold CV. Spatially aware models (Riemann filterbank, source filterbank, ShallowNet/Deep) gave the best R², about 0.60–0.71 on EEG. Hand-crafted features with a random forest were weaker but robust and never failed. MAE must be read against the dummy predictor because it depends on the age distribution. | **Baseline + method** (the reference benchmark). Values in the table below. | VERIFIED (abstract + publisher Table 1, automated extraction) — [Source](https://doi.org/10.1016/j.neuroimage.2022.119521) |
| Al Zoubi et al. 2018, *Front Aging Neurosci* 10:184, [10.3389/fnagi.2018.00184](https://doi.org/10.3389/fnagi.2018.00184) | Tulsa-1000, N = 468 (297 F; healthy plus mood/anxiety/eating/substance-use disorders), 18–58 y (mean ≈ 35 ± 10.5); EEG recorded inside the MRI scanner | A stacked ensemble on 5 EEG feature families reached R² = 0.37, MAE = 6.87 y, RMSE = 8.46 y and r = 0.6 in nested CV; the best single learner (SVR) got R² 0.34. The top single features correlated with age at only r ≤ 0.34. Spectral features gave 46% of importance. MAE was similar for women (6.99) and men (6.66). | **Baseline** for heterogeneous hand-crafted features on a 40-year range. **Caution:** EEG recorded during fMRI (residual artifact). | VERIFIED (full text, PMC) — [Source](https://doi.org/10.3389/fnagi.2018.00184) |
| Bomatter et al. 2024, *eBioMedicine* 106:105259, [10.1016/j.ebiom.2024.105259](https://doi.org/10.1016/j.ebiom.2024.105259) | TUAB normal (1363, 0–95 y); TDBRAIN | With all wavelet frequencies combined, age R² ≈ 0.8 (TDBRAIN) and ≈ 0.6 (TUAB). Models restricted to single frequencies peaked at 8–16 Hz (R² ≈ 0.6 and ≈ 0.4). Autoreject raised age R² by 0.151; ICA lowered it by 0.036. | **Method:** combine frequencies rather than averaging them; clean high-amplitude artifacts. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1016/j.ebiom.2024.105259) |
| Gemein et al. 2024, *Imaging Neuroscience* 2, [10.1162/imag_a_00210](https://doi.org/10.1162/imag_a_00210) | TUEG/TUAB clinical EEG (non-pathological) | A temporal CNN reached MAE 6.6 y and R² 0.73 on non-pathological TUAB. The brain-age gap behaved more like a stable trait than a state marker. | **Upper reference** for deep nets on large clinical data. | VERIFIED (abstract) — [Source](https://doi.org/10.1162/imag_a_00210) |
| Khayretdinova et al. 2022, *Front Aging Neurosci* 14:1019869, [10.3389/fnagi.2022.1019869](https://doi.org/10.3389/fnagi.2022.1019869) | TD-BRAIN, 1274 subjects / 1335 sessions (healthy + psychiatric); age range 5–88 per a secondary source | A DCNN on raw EEG reached MAE 5.96 y (10-fold, subject-disjoint). EO + EC together worked best, and fronto-central electrodes mattered most. Absolute power declined with age in all bands, delta most strongly. | **Upper reference** (deep, wide age range). | VERIFIED (abstract + passage); age range PLAUSIBLE (from [Hu 2025](https://doi.org/10.3389/fnagi.2025.1559067)) — [Source](https://doi.org/10.3389/fnagi.2022.1019869) |
| Sun et al. 2019, *Neurobiol Aging* 74:112–120, [10.1016/j.neurobiolaging.2018.10.016](https://doi.org/10.1016/j.neurobiolaging.2018.10.016) | Large clinical sleep EEG: MGH N = 2532 (18–80), SHHS N = 1974 (40–80) | Sleep-EEG brain age had a mean absolute deviation of 7.6 y in healthy MGH participants. The brain-age index was raised in neurological/psychiatric disease and in hypertension + diabetes. | **Large-clinical reference.** **Caution:** sleep, not resting wake. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1016/j.neurobiolaging.2018.10.016) |
| Sabbagh et al. 2023, *BJA Open*, [10.1016/j.bjao.2023.100145](https://doi.org/10.1016/j.bjao.2023.100145) | 4-electrode EEG under propofol, N = 323 | Spatial patterns across the whole spectrum gave MAE 8.2 y and R² 0.65. Alpha-band power alone was informative but weaker. | Shows that few-channel spectra already carry age. | VERIFIED (abstract) — [Source](https://doi.org/10.1016/j.bjao.2023.100145) |
| Hu et al. 2025, *Front Aging Neurosci* 17:1559067, [10.3389/fnagi.2025.1559067](https://doi.org/10.3389/fnagi.2025.1559067) | Multinational cross-spectral (MNCS), 5–97 y | Aperiodic, periodic and relative-power features fed to a fully connected net gave MAE 2.95 y and R² 0.86 (3.44 / 0.84 without inter-oscillatory coefficients). | **Caution:** includes childhood, where EEG changes fast, so not comparable with adult MAE. | VERIFIED (abstract) — [Source](https://doi.org/10.3389/fnagi.2025.1559067) |
| Kounios et al. 2024, *Front Neuroergon* 5:1340732, [10.3389/fnrgo.2024.1340732](https://doi.org/10.3389/fnrgo.2024.1340732) | Low-cost EMOTIV EPOC X headset, healthy adults | Predicted vs chronological age correlated at r = 0.582 on an independent test set. The quoted r = 0.963 is after statistical bias correction. | **Caution:** bias-corrected correlations are inflated and should not be compared with raw MAE/R². | VERIFIED (abstract) — [Source](https://doi.org/10.3389/fnrgo.2024.1340732) |

**Engemann 2022 Table 1 (mean over 10 CV folds; EEG datasets plus Cam-CAN MEG for reference)** — VERIFIED (publisher full text, automated extraction) — [Source](https://doi.org/10.1016/j.neuroimage.2022.119521)

| Dataset (age range) | Dummy MAE / R² | Hand-crafted + RF MAE / R² | Filterbank-Riemann (ridge) MAE / R² | Best model MAE / R² |
|---|---|---|---|---|
| LEMON EEG (20–77, bimodal) | 18.70 / −0.13 | 10.23 / 0.51 | 10.78 / 0.54 | deep 7.75 / 0.69 |
| TUAB EEG (~0–95) | 13.55 / −0.01 | 10.75 / 0.33 | 8.25 / 0.56 | shallow 7.80 / 0.61; deep 7.75 / 0.60 |
| CHBP EEG (18–68, young-skewed) | 7.33 / −0.04 | 6.48 / 0.18 | 7.17 / −0.01 | hand-crafted best; spatial models failed |
| Cam-CAN MEG (18.5–88.9) | 15.90 / −0.02 | 10.68 / 0.49 | 7.30 / 0.74 | Riemann 7.30 / 0.74 |

- Engemann et al. explain that the same MAE (e.g., 10 y) can be far above chance on Cam-CAN yet below chance on CHBP, and suggest reporting several metrics, possibly MAE normalised by the age range ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- On LEMON, the bimodal age distribution makes the mean a poor guess, so dummy R² is below zero and R² is poorly calibrated, although the ranking of models is unaffected ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- Top EEG MAEs of 7–8 y match earlier EEG/MEG reports, and M/EEG brain age is somewhat weaker than MRI brain age ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- Brain-age bias: weaker models regress toward the mean (old under-predicted, young over-predicted), so analyses should residualise or deconfound for chronological age ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- The MAE metric itself is questionable when a true brain-age gap is expected ([Gemein 2024](https://doi.org/10.1162/imag_a_00210)). VERIFIED (passage).
- A review states that a self-supervised ResNet-18 reached AUC 0.987 for binary young/old classification on LEMON ([Kang, Bae, Jeon 2024](https://doi.org/10.3390/bioengineering11050418)). PLAUSIBLE (secondary; original paper not opened).
- Dortmund age distribution: 20–29 y 22.5%, 30–39 y 18.3%, 40–49 y 18.3%, 50–59 y 23.0%, ≥60 y 17.9%; mean 44.1 ± 14.5 ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339); [Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w)). VERIFIED.

### Inferences
- **Dummy baseline for Dortmund:** for a roughly flat distribution over 20–70 y, the mean absolute deviation is about (70 − 20)/4 ≈ 12.5 y. So a dummy median predictor should give MAE ≈ 12 y (arithmetic based on the verified age distribution).
- **Expected Dortmund regression with band-power templates plus ridge or RF:** R² ≈ 0.3–0.5 and MAE ≈ 8–10 y. Basis: hand-crafted RF R² 0.33–0.51 and MAE ≈ 10–11 y in Engemann; Al Zoubi R² 0.37. With Gaussian residuals, MAE ≈ 0.8 × SD × √(1 − R²) ≈ 0.8 × 14.5 × √(1 − R²), which is ≈ 9.7 y at R² = 0.3 and ≈ 8.2 y at R² = 0.5. An MAE < 6 y from band power alone would be suspicious (check for leakage). MAE ≥ 12 y means nothing was learned.
- **LEMON:** prefer young-vs-old classification (balanced accuracy, AUC) over regression. Expect near-ceiling classification, because a 25+-year gap separates the two groups. Within-group age (20–35 or 59–77) will be near chance, as in the narrow-range CHBP case.
- **Al Zoubi in context:** their age SD ≈ 10.5 y gives a dummy MAE ≈ 8.4 y, so MAE 6.87 is only about 18% better than chance. This shows why MAE must be normalised by range.

### Gaps
- No published brain-age MAE specifically on Dortmund ds005385 was found.
- Engemann 2022 does not report a pure "band power + linear model" pipeline. Their hand-crafted set mixes many features. The closest band-power analogue is the log-diagonal model in Bomatter 2024 (R² near SPoC levels), but exact Dortmund-like numbers are missing.
- The original LEMON SSL young/old classification paper was not opened (only the review's claim).

---

## Key question 3: Alpha power vs age (effect sizes, topography, absolute vs relative, IAPF, aperiodic, EC/EO, Dortmund analyses)

### Takeaway
In EC data, total (uncorrected) posterior alpha power is lower in older adults with a moderate effect: young-vs-old Cohen's d ≈ 0.5–0.65 parieto-occipitally, and continuous correlations r ≈ −0.27 to −0.42 in older reports. That is a weak-to-moderate trend with heavy overlap: roughly 75–80% of the young and old distributions overlap. Part of this decline is a broadband downward shift and flattening of the aperiodic 1/f component. After aperiodic correction, the effect shrinks (d ≈ 0.4) or disappears, depending on the study. The individual alpha peak frequency (IAPF) slows with age more consistently (about 0.015 Hz per year). EC→EO reactivity is preserved in ageing. On Dortmund, occipital relative alpha decreases with age (β ≈ −0.054 per SD of age) and is far smaller in EO than EC (−0.22), so the eye condition matters about four times more than age.

### Cited Findings

**Literature map: alpha vs age**

| Paper (DOI) | Dataset & N | Paraphrased finding | How to use | Status |
|---|---|---|---|---|
| Tröndle et al. 2023, *Cortex* 161:116–144, [10.1016/j.cortex.2023.02.002](https://doi.org/10.1016/j.cortex.2023.02.002) | Registered report; pilot (63 young / 55 old, EGI 256), main (100 young 18–35 / 100 old 60–80, EGI 128), validation = LEMON (153 young / 74 old; Babayan 2019); EC, common average reference; parieto-occipital cluster Pz/POz/PO3/PO4/Oz; abstract total N = 533 | Lower total alpha with age was replicated. Aperiodic intercept and exponent also decreased, and this broadband shift inflates conventional alpha age effects. Aperiodic-adjusted alpha still decreased with age. Cohen's d for parieto-occipital canonical alpha: total 0.53 (main) / 0.63 (LEMON); aperiodic-adjusted 0.41 / 0.39. Lower alpha: total 0.54 / 0.68, adjusted 0.54 / 0.54. Upper alpha: total 0.48 / 0.64, adjusted 0.44 / 0.54. | **Main effect-size anchor for the LEMON young/old alpha check.** | VERIFIED (abstract + publisher full text, automated extraction for Table 4) — [Source](https://doi.org/10.1016/j.cortex.2023.02.002) |
| Merkin et al. 2023, *Neurobiol Aging* 121:78–87, [10.1016/j.neurobiolaging.2022.09.003](https://doi.org/10.1016/j.neurobiolaging.2022.09.003) | 85 younger and 92 older adults; specparam | Older adults had a smaller aperiodic exponent and offset (flatter, lower spectra) across the scalp. After aperiodic correction, peak alpha frequency was still slower in older adults, but peak alpha power no longer differed significantly. | **Caution:** part of the "alpha loss" is 1/f. | VERIFIED (abstract) — [Source](https://doi.org/10.1016/j.neurobiolaging.2022.09.003) |
| Cesnaite et al. 2023, *NeuroImage* 268:119810, [10.1016/j.neuroimage.2022.119810](https://doi.org/10.1016/j.neuroimage.2022.119810) | **LIFE-Adult (Leipzig), not LEMON**: N = 1703 (880 F), 60–80 y (mean 70 ± 4.7); EC, 31 ch, common average reference, first 5 of 20 min | Within this narrow older range, uncorrected alpha power fell with age only weakly (frontal cluster p = .055, occipital p = .038), and the effect vanished after controlling for the 1/f slope. IAF fell with age everywhere (strongest source ROI r = −0.22). The 1/f slope changed with age fronto-centrally (source r = −0.08). | **Caution:** within a narrow age band the alpha–age relationship is weak. **Correction:** this study did not use LEMON. | VERIFIED (abstract via Europe PMC + publisher full text, automated extraction) — [Source](https://doi.org/10.1016/j.neuroimage.2022.119810) |
| Donoghue et al. 2020, *Nat Neurosci* 23(12):1655–1665, [10.1038/s41593-020-00744-x](https://doi.org/10.1038/s41593-020-00744-x) | Method paper (FOOOF/specparam) with an EEG ageing application | Fixed-band power conflates periodic peaks with the aperiodic background; the algorithm fits a 1/f component plus peaks, and the aperiodic component changes with age. Tröndle et al. describe the ageing sample as 16 younger vs 14 older adults. | **Method** for separating alpha peak from 1/f. | VERIFIED (abstract via Europe PMC); sample size PLAUSIBLE (from [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002)) — [Source](https://doi.org/10.1038/s41593-020-00744-x) |
| Scally et al. 2018, *Neurobiol Aging* 71:149–155, [10.1016/j.neurobiolaging.2018.07.004](https://doi.org/10.1016/j.neurobiolaging.2018.07.004) | EC, 37 young vs 32 older adults | IAPF was slower in older adults. Older adults had lower global power and connectivity in the conventional upper alpha band (10–12 Hz), but the groups were equivalent when power was taken at each person's IAPF. Fixed bands therefore bias against people with slower alpha. | **Caution:** with fixed 8–13 Hz bands, part of the "power drop" is a frequency shift. Consider IAF-anchored bands. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1016/j.neurobiolaging.2018.07.004) |
| Barry & De Blasio 2017, *Biol Psychol* 129:293–304, [10.1016/j.biopsycho.2017.09.010](https://doi.org/10.1016/j.biopsycho.2017.09.010) | 20 young (mean 20.4 y) vs 20 gender-matched older (mean 68.2 y); 3 min EC then 3 min EO | Older adults had less delta and theta, somewhat less alpha, and more beta. Opening the eyes reduced global power in all bands by the same amount in both age groups, but older adults showed more focal (especially beta) changes. | **Method/caution:** EC→EO reactivity is preserved, so mixing conditions shifts levels in both groups. Beta rises with age, which affects relative power. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1016/j.biopsycho.2017.09.010) |
| Park, Lee, Kwon, Jeong 2026, *Front Aging Neurosci*, [10.3389/fnagi.2026.1869339](https://doi.org/10.3389/fnagi.2026.1869339) | **Dortmund Vital Study** ds005385, 608 adults (20–70), 3229 recordings (EC/EO × pre/post × baseline/follow-up); MNE-like pipeline: 50 Hz notch, 1–45 Hz band-pass, average reference, 2-s epochs, 150 µV p-p rejection, Welch PSD (≈0.98 Hz resolution) | Occipital (O1/Oz/O2) alpha relative to 1–30 Hz power decreased with age: β = −0.0537 per SD of age, p < .001. EO was lower than EC by β = −0.2197. Pre-task was lower than post-task by −0.026, and follow-up was slightly lower than baseline. The age × EO interaction was not significant after FDR. Theta/alpha ratio rose with age. Occipital peak frequency showed weaker, condition-dependent decreases. The results held under winsorising. | **Closest baseline for the Dortmund alpha check** (same data, 2-s epochs). | VERIFIED (full text, PMC) — [Source](https://doi.org/10.3389/fnagi.2026.1869339) |
| Yang et al. 2025, *Brain Sci* 15(6):546, [10.3390/brainsci15060546](https://doi.org/10.3390/brainsci15060546) | Dortmund ds005385 (younger N = 198, older N = 227), pre/post 2-h task | After aperiodic correction, high alpha still decreased with age. Aperiodic offset and exponent decreased with age, and mental fatigue (post-task) mainly affected low alpha in younger people. | **Dortmund-specific:** use pre-task EC; expect aperiodic-corrected high-alpha decrease. | VERIFIED (abstract) — [Source](https://doi.org/10.3390/brainsci15060546) |
| Getzmann et al. 2024, *Sci Data* 11:988, [10.1038/s41597-024-03797-w](https://doi.org/10.1038/s41597-024-03797-w) | Dortmund Vital Study, 608 (20–70 y, 61.8% F), 64 ch, BrainAmp DC, **FCz online reference**, 1000 Hz, 250 Hz online low-pass, no online high-pass; 3 min EC then 3 min EO, pre and post a 2-h task battery; 208 with 5-y follow-up; raw EDF in BIDS | Dataset description. Absolute alpha (8–13 Hz) reliability in a subgroup of 370 was ICC 0.92–0.94 in EC and 0.87–0.90 in EO. | **Dataset facts** for the methods section. | VERIFIED (full text, PMC) — [Source](https://doi.org/10.1038/s41597-024-03797-w) |
| Babayan et al. 2019, *Sci Data* 6:180308, [10.1038/sdata.2018.308](https://doi.org/10.1038/sdata.2018.308) | LEMON: 227 healthy; young N = 153 (25.1 ± 3.1, 20–35, 45 F); old N = 74 (67.6 ± 4.7, 59–77, 37 F); 62-ch resting EEG | Dataset description. | **Dataset facts** for LEMON young/old. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1038/sdata.2018.308) |
| Leroy et al. 2025, *Front Aging Neurosci* 17:1540040, [10.3389/fnagi.2025.1540040](https://doi.org/10.3389/fnagi.2025.1540040) | 532 physiological clinical EEGs, 8–92 y, multitaper | The periodic alpha peak frequency fell by about 0.015 Hz/year and the aperiodic exponent also changed with age. Other periodic parameters changed only regionally or not at all. | **Expected IAPF slope:** ≈0.75 Hz over 20→70 y. | VERIFIED (abstract) — [Source](https://doi.org/10.3389/fnagi.2025.1540040) |
| Park J. et al. 2024, *NeuroImage* (source-localised; DOI not retrieved) | 28 young vs 26 elderly, high-density EC EEG, ICA dipole clusters | Older adults had slower peak alpha and less power at the peak. PAF effects were largest occipitally (g = 1.04); power-at-PAF effects were g = 0.80 parietal and 0.84 sensorimotor. | Topography of effects. | VERIFIED (abstract via Consensus); DOI UNVERIFIED — [Source](https://consensus.app/papers/details/w:9b8480b6-c885-44b3-bda3-340cffa5a9f3/?utm_source=claude_desktop) |
| Montemurro et al. 2024, *Sci Rep* 14, [10.1038/s41598-024-66049-2](https://doi.org/10.1038/s41598-024-66049-2) | **LEMON**, N = 179 | Older adults had a lower aperiodic exponent, lower offset and lower IAPF than younger adults. | Confirms the LEMON aperiodic + IAPF direction. | VERIFIED (abstract) — [Source](https://doi.org/10.1038/s41598-024-66049-2) |
| Smith et al. 2023, *Neurobiol Aging*, [10.1016/j.neurobiolaging.2023.06.004](https://doi.org/10.1016/j.neurobiolaging.2023.06.004) | 86 adults aged 50–80 | Alpha peak frequency fell with age, but the aperiodic slope was not age-related within 50–80. | **Caution:** narrow-range samples weaken age effects. | VERIFIED (abstract, preprint version in index) — [Source](https://doi.org/10.1016/j.neurobiolaging.2023.06.004) |
| Klimesch 1999, *Brain Res Rev* 29(2–3):169–195, [10.1016/s0165-0173(98)00056-3](https://doi.org/10.1016/s0165-0173(98)00056-3) | Review | Seminal review linking alpha and theta to cognitive and memory performance. It proposes the individual alpha frequency as an anchor for defining alpha and theta sub-bands. | **Seminal background**, plus the IAF-anchored band method. | VERIFIED (abstract via Europe PMC) — [Source](https://doi.org/10.1016/s0165-0173(98)00056-3) |

**Effect size in numbers**
- Young-vs-old (EC, parieto-occipital, total alpha): d = 0.53–0.63; after aperiodic adjustment d = 0.39–0.41 ([Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002)). VERIFIED.
- Continuous correlations quoted by Tröndle from older studies: Polich 1997, upper alpha at Pz vs age, r = −0.27; Babiloni et al. 2006 (source space), upper alpha occipital r² = 0.18 (|r| ≈ 0.42) and parietal r² = 0.10 (|r| ≈ 0.32). Tröndle converted the smallest of these (r = −0.27) to d = 0.56 for power analysis ([Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002)). PLAUSIBLE (secondary; Polich and Babiloni not opened).
- Aperiodic effects are much larger than alpha effects: d ≈ 2.45 (offset) and 2.63 (exponent) in Donoghue et al., and r ≈ 0.66–0.82 for slope vs age in other studies, as summarised by [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002). PLAUSIBLE (secondary).
- In a narrow old range (60–80, N = 1703), IAF vs age was only r = −0.22 and alpha power was n.s. after 1/f control ([Cesnaite 2023](https://doi.org/10.1016/j.neuroimage.2022.119810)). VERIFIED.
- Dortmund: occipital relative alpha −0.054 per SD of age (SD ≈ 14.5 y), i.e., about 0.037 relative-power units (3.7 percentage points) per decade; EO vs EC −0.22 ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)). VERIFIED (per-decade figure is my arithmetic).
- Conflict: [Merkin 2023](https://doi.org/10.1016/j.neurobiolaging.2022.09.003) and [Cesnaite 2023](https://doi.org/10.1016/j.neuroimage.2022.119810) find no significant aperiodic-adjusted alpha age effect. [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002) (N > 500, three datasets) and [Yang 2025](https://doi.org/10.3390/brainsci15060546) (Dortmund, high alpha) find a remaining decrease. A preprint by Leroy et al. claims that age-related alpha and theta changes come from aperiodic flattening ([Leroy 2024 preprint](https://doi.org/10.1101/2024.06.18.24308910); PLAUSIBLE, highlights only). All studies agree on IAF slowing and aperiodic offset/exponent decreases.
- Topography: Tröndle found total-alpha age decreases at frontal, central, parietal and occipital electrodes but not temporal ones. Aperiodic-adjusted canonical alpha showed no significant single-electrode effects, while lower alpha kept a widespread decrease ([Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002)). VERIFIED. Source-level effects on power at PAF were largest in sensorimotor/parietal regions ([Park J. 2024](https://consensus.app/papers/details/w:9b8480b6-c885-44b3-bda3-340cffa5a9f3/?utm_source=claude_desktop)). VERIFIED (abstract).
- Other Dortmund analyses found: alpha-asymmetry reliability in 370 participants, recorded on two systems (64-ch actiCap at 1000 Hz on day 1, 32-ch BioSemi at 2048 Hz on day 2) ([Metzen 2022](https://doi.org/10.1007/s00429-021-02399-1), VERIFIED abstract + passage); age effects on right-hemisphere small-world networks in EC and EO (N = 539 analysed of 608) ([Xu 2025](https://doi.org/10.1007/s11357-025-02042-5), VERIFIED abstract); EEG fingerprinting benchmark on ds005385 ([Ros et al. 2025 preprint](https://doi.org/10.1101/2025.10.04.680449), VERIFIED passage, preprint). A 2026 *Cerebral Cortex* 5-year follow-up of 20–70-year-olds found IAPF decreasing and parameterized alpha power stable ([Politanskaia 2026](https://doi.org/10.1093/cercor/bhag113)); that it used Dortmund data is PLAUSIBLE but not confirmed.

### Inferences
- **LEMON alpha check (EC, average reference, Pz/O1/O2 log total alpha):** expect old < young with d ≈ 0.5–0.7. With n = 153 vs 74, t ≈ 0.63 × √(153 × 74 / 227) ≈ 4.4, so p ≈ 10⁻⁵. A d near 0, or old > young, very likely indicates a pipeline bug (wrong condition, units, channel mapping).
- **Dortmund alpha check (continuous age 20–70, N ≈ 600):** expect Spearman r ≈ −0.2 to −0.4 between age and posterior log alpha (total power). Even at r = −0.2 the p-value is about 10⁻⁶ with N = 600. Explained variance is only 4–16%, so the scatter plot will look like a cloud with a gentle downward slope ("weak-to-moderate trend with lots of scatter").
- **Overlap:** d = 0.5–0.65 means the young and old distributions overlap by about 75–80% (overlapping coefficient 2Φ(−d/2)). Many older individuals will have more alpha than many young ones.
- **IAPF** is the more robust age marker: about −0.75 Hz over 50 years. It requires the 0.5 Hz resolution that 2-s epochs give, plus a peak finder.

### Gaps
- No study found reports a Pearson r for age vs absolute EC alpha at exactly Pz/O1/O2 on Dortmund. Park 2026 reports relative occipital alpha (O1/Oz/O2) only, and the SD needed to convert β to r is not given.
- Polich 1997 and Babiloni 2006 were not opened; their r values are second-hand via Tröndle.
- Dataset counts differ slightly within Tröndle 2023 (abstract N = 533; text "514 subjects"; sum of groups 545), probably because of exclusions. Not resolved.
- The bioRxiv full text of Cesnaite 2021 was not reachable (bioRxiv 403/429); the published version was used.

---

## Key question 4: Pipeline bugs that hide or fake the alpha–age trend (with MNE-Python documentation)

### Takeaway
The trend is moderate, so ordinary bugs can easily erase or invert it: scaling/units, log choices, channel mapping, EC/EO mix-ups, filtering or resampling before the PSD, reference changes, relative-power normalisation, coarse frequency resolution, fixed bands vs IAF, and outliers or artifacts. MNE stores EEG in volts, so PSDs come out in V²/Hz. `Raw/Epochs.compute_psd` and the standalone `psd_array_welch` have different Welch defaults, and `Epochs.compute_psd` defaults to multitaper. The Dortmund EDF headers may contain invalid physical min/max values.

### Cited Findings
- **Units:** MNE-Python stores EEG internally in volts and converts imported data to its standard units whatever the file format. Its plotting functions rescale to µV for display only ([MNE implementation details](https://mne.tools/stable/documentation/implementation.html)). VERIFIED.
- **PSD scaling in plots:** `Spectrum.plot(dB=True)` (default) shows 10·log10 of power per Hz; with `amplitude=True` it shows 20·log10 of amplitude per √Hz. Since MNE 1.8 the default is `amplitude=False`. `Spectrum.units()` reports the units per channel type ([MNE Spectrum](https://mne.tools/stable/generated/mne.time_frequency.Spectrum.html)). VERIFIED. That PSD values are V²/Hz for EEG follows from volts storage plus "power per Hz". PLAUSIBLE (implied by the docs; I did not see the `units()` string printed).
- **Welch defaults differ:** `psd_array_welch` defaults to `n_fft=256`, `n_overlap=0`, `window='hamming'`, `average='mean'`, and `n_per_seg` equals `n_fft` when unset ([MNE psd_array_welch](https://mne.tools/stable/generated/mne.time_frequency.psd_array_welch.html)). For `compute_psd` with Welch and no `n_fft`, the default is min(2048, available samples), not 256 ([MNE Spectrum](https://mne.tools/stable/generated/mne.time_frequency.Spectrum.html); [MNE EpochsSpectrum](https://mne.tools/stable/generated/mne.time_frequency.EpochsSpectrum.html)). VERIFIED.
- **Default method:** `Raw.compute_psd` defaults to `method='welch'` ([MNE Raw](https://mne.tools/stable/generated/mne.io.Raw.html)), whereas `Epochs.compute_psd` defaults to `method='multitaper'` in the current docs ([MNE Epochs, dev docs](https://mne.tools/dev/generated/mne.Epochs.html)). Multitaper smooths the spectrum and can flatten a narrow alpha peak in 2-s epochs. VERIFIED (defaults); the smoothing remark is my inference.
- **Bad channels:** `picks=None` selects good data channels only, and channels in `info['bads']` are included only if named explicitly ([MNE Raw](https://mne.tools/stable/generated/mne.io.Raw.html); [MNE Epochs](https://mne.tools/dev/generated/mne.Epochs.html)). VERIFIED.
- **EDF channel naming/types:** EDF labels may carry a type prefix such as "EEG Fz". With `infer_types=True` MNE strips known prefixes and sets the type; otherwise every channel is EEG, and unknown prefixes default to EEG ([MNE read_raw_edf](https://mne.tools/stable/generated/mne.io.read_raw_edf.html)). VERIFIED.
- **Dortmund EDF caveat:** the OpenNeuro page says the physical max/min fields in the EDF headers may hold invalid values and should be ignored ([OpenNeuro ds005385](https://openneuro.org/datasets/ds005385)). VERIFIED. The same page and the data paper give FCz as online reference, 1000 Hz, 64 ch, and EC always recorded before EO ([Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w)). VERIFIED.
- **Sanity amplitude:** LEMON and CHBP data are supplied in volts with raw standard deviations of 9.1 µV and 6.6 µV ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED. A raw SD far from about 10⁻⁵ V signals a scaling bug.
- **Channel order/name harmonisation:** in TUAB, channel counts and order varied between recordings, so Bomatter et al. took 21 common channels, re-referenced them to the average and reordered them explicitly ([Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259)). VERIFIED. TUH-style labels such as "EEG FP1-REF": UNVERIFIED in this session (not seen in a primary page).
- **Reference choice changes alpha maps:** relative to an infinity (REST) reference, linked-mastoid and single-mastoid references gave larger total alpha power and shifted the alpha weight centre frontally and superficially, while the average reference gave the smallest total power ([Yao et al. 2005, *Physiol Meas*](https://consensus.app/papers/details/w:33a50d64-9d78-4874-83f4-ed7a4e38f5d1/?utm_source=claude_desktop), N = 11, EO). There is substantial alpha at common reference sites (Cz, ears, average). Posterior alpha measures agreed well across reference schemes, anterior ones poorly ([Hagemann et al. 2001, *Psychophysiology*](https://consensus.app/papers/details/w:bc666d28-9efe-4ac1-b75e-19e66dbc30c3/?utm_source=claude_desktop)). In simulations, relative error ranked REST < average < mastoids < FCz or Oz references ([Lei et al. 2017, *Front Neurosci*](https://consensus.app/papers/details/w:5ba5fa47-ab40-4bbc-95d3-da82e9897e79/?utm_source=claude_desktop)). VERIFIED (abstracts); DOIs not retrieved.
- **MNE reference handling:** whatever signal is at the reference appears, subtracted, in every channel. If the original reference (e.g., FCz) was not stored, re-referencing cannot recover it, so add it back as a flat channel with `add_reference_channels()` before an average reference. Average reference can also be applied as a projector ([MNE re-referencing tutorial](https://mne.tools/stable/auto_tutorials/preprocessing/55_setting_eeg_reference.html)). VERIFIED.
- **Condition mix-ups:** on Dortmund, EO lowers occipital relative alpha about four times more than one SD of age does (−0.22 vs −0.054), and pre- vs post-task also differs (−0.026) ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)). VERIFIED. Engemann et al. pooled EC and EO for LEMON ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED. That pooling is fine for brain-age prediction but not for an EC alpha check.
- **Fixed bands vs IAF:** older adults' upper-alpha (10–12 Hz) deficit disappears at the individual peak ([Scally 2018](https://doi.org/10.1016/j.neurobiolaging.2018.07.004)). IAF slows about 0.015 Hz/year ([Leroy 2025](https://doi.org/10.3389/fnagi.2025.1540040)). VERIFIED.
- **Aperiodic and relative power:** aperiodic offset and exponent fall with age, giving a broadband downward shift ([Merkin 2023](https://doi.org/10.1016/j.neurobiolaging.2022.09.003); [Tröndle 2023](https://doi.org/10.1016/j.cortex.2023.02.002)). Beta increases in older adults ([Barry 2017](https://doi.org/10.1016/j.biopsycho.2017.09.010)). VERIFIED. Park 2026 normalised by 1–30 Hz power to reduce amplitude differences and lists the unseparated aperiodic component as a limitation ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)). VERIFIED.
- **Artifact handling:** autoreject-style rejection of high-amplitude segments improved age and sex prediction, whereas ICA removal of physiological components lowered it ([Bomatter 2024](https://doi.org/10.1016/j.ebiom.2024.105259)). Park 2026 rejected 2-s epochs above 150 µV peak-to-peak, dropped recordings with fewer than 5 clean epochs, and checked robustness with winsorising ([Park 2026](https://doi.org/10.3389/fnagi.2026.1869339)). In CHBP, a single outlier fold produced R² = −15 for one model ([Engemann 2022](https://doi.org/10.1016/j.neuroimage.2022.119521)). VERIFIED.
- **Filtering/resampling:** van Putten et al. downsampled to 128 Hz and band-passed 0.5–25 Hz, so no gamma was available ([van Putten 2018](https://doi.org/10.1038/s41598-018-21495-7)). A preprint describes the ds005385 files it used as 62 channels at 100 Hz ([Ros et al. 2025 preprint](https://doi.org/10.1101/2025.10.04.680449)), which conflicts with the 1000 Hz in the data paper ([Getzmann 2024](https://doi.org/10.1038/s41597-024-03797-w)). VERIFIED (both statements); the conflict is unresolved, so check `raw.info['sfreq']`.

**Practical checklist for the student pipeline** (the items are my inferences, grounded in the findings above)
1. **Units:** assert that the median raw channel SD is about 5–20 µV (5e-6 to 2e-5 V) after `read_raw_edf`. Report PSD in V²/Hz (or convert once to µV²/Hz = V²/Hz × 1e12) and document which. Never mix datasets read with different scalings: a ×1e12 offset becomes a constant shift in log power that a classifier will exploit. For Dortmund, check that the EDF physical min/max issue has not clipped or mis-scaled the signal (compare amplitude histograms across subjects).
2. **Log/dB:** compute log10 (or dB) per epoch and then average, or average linear power and then take the log, but do the same for every subject. Do not add a large epsilon (e.g., 1e-6) before logging V²/Hz values of about 1e-12, because it wipes out the signal. Use Spearman or a log scale for age correlations.
3. **Channel names:** normalise case and strip "EEG " prefixes and "-REF"-style suffixes; map 'T3/T4/T5/T6' to 'T7/T8/P7/P8' if required. Assert that Pz, O1 and O2 exist in every file, and fail loudly rather than silently dropping a channel or picking the wrong index. Reorder channels explicitly before stacking feature vectors, as Bomatter et al. did.
4. **Condition:** select EC only, using the BIDS `task-EyesClosed` and `acq-pre` labels in ds005385. Do not let EO or post-task runs leak in. For LEMON, use the EC segments, not the EC+EO pooling used by Engemann.
5. **Filtering/resampling:** compute the PSD from data filtered no more than about 1–45 Hz. Do not band-pass below 30 Hz if you report gamma, and do not resample below about 100 Hz (Nyquist 50 Hz) when the gamma band extends to 45 Hz. Notch at 50 Hz (Germany).
6. **Reference:** Dortmund is recorded against FCz. Add FCz back with `add_reference_channels('FCz')` and then use an average reference, and use the same reference for both datasets. Average and FCz references change absolute posterior alpha levels, so do not compare across references.
7. **Absolute vs relative:** report both absolute log alpha and relative alpha. Because offset and broadband power fall with age and beta rises, relative alpha can show a weaker, or occasionally stronger, trend than absolute alpha. Optionally add specparam (aperiodic-adjusted) alpha and IAF.
8. **Frequency resolution:** 2-s epochs give 0.5 Hz bins. With MNE, call `epochs.compute_psd(method='welch', n_fft=n_times, n_per_seg=n_times)` explicitly. Do not call `psd_array_welch` with its default `n_fft=256`, which at 1000 Hz gives 3.9 Hz bins. Remember that `Epochs.compute_psd` defaults to multitaper.
9. **Bands:** use fixed 8–13 Hz as the primary measure, plus an IAF-anchored band as a check. Older subjects' alpha peaks sit lower, so 10–12 Hz "upper alpha" exaggerates the drop.
10. **Outliers/artifacts:** reject epochs above about 150 µV peak-to-peak and require at least N clean epochs per subject. Use the median over epochs, inspect subjects with flat or absent alpha peaks, winsorise, and report how many subjects were dropped. Watch out for eyes-open-like recordings (drowsiness or eyes opening during EC).
11. **Leakage (attacker side):** use subject-level CV folds, never epoch-level. Stratify by sex × age group. For LEMON, report balanced accuracy and an age-matched sex subsample.

### Inferences
- If the alpha check shows d ≈ 0 on LEMON or r ≈ 0 on Dortmund, debug in this order: condition selection, channel mapping, units/scaling (EDF header), PSD resolution, reference, outliers.
- If the trend comes out much stronger than in the literature (e.g., r < −0.6 for total alpha), suspect a confound: EO/EC imbalance by age, site or device differences, or the aperiodic offset dominating absolute power.

### Gaps
- I did not open MNE docs for `set_montage(match_case=..., match_alias=...)` or `Raw.get_data(units=...)` in this session, so those options are UNVERIFIED here.
- No primary source was found that quantifies how much average vs FCz referencing changes the age effect on posterior alpha. The reference studies above quantify map and total-power changes only (N = 11 in Yao 2005).
- The Dortmund channel list (62 vs 64 names, presence of FCz, EOG labels) was not retrieved from `channels.tsv`.

---

## Verified references

Cite-key convention: firstauthorYEARfirstword, lowercase, skipping a leading article ("A") (e.g., engemann2022reusable). Scholar Sidekick `auditBibliography` result for all 12 entries: **matched, high confidence, 0 mismatches, no retraction / correction / expression-of-concern flags** (summary: total 12, matched 12, retracted 0). Article numbers missing from the Sidekick export (van Putten 3069, Al Zoubi 184, Getzmann 988) were added from Europe PMC metadata. The IEEE/ACM strings below are Sidekick output verbatim, so they lack those article numbers.

### 1. vanputten2018predicting — tags: seminal
```bibtex
@article{vanputten2018predicting,
  author  = {van Putten, Michel J. A. M. and Olbrich, Sebastian and Arns, Martijn},
  title   = {Predicting sex from brain rhythms with deep learning},
  journal = {Scientific Reports},
  year    = {2018},
  volume  = {8},
  number  = {1},
  pages   = {3069},
  doi     = {10.1038/s41598-018-21495-7}
}
```
- IEEE: M. J. A. M. van Putten, S. Olbrich, M. Arns, "Predicting sex from brain rhythms with deep learning", Sci Rep, vol. 8, no. 1, 2018. doi: 10.1038/s41598-018-21495-7.
- ACM: Michel J. A. M. van Putten, Sebastian Olbrich, and Martijn Arns. 2018. Predicting sex from brain rhythms with deep learning. Sci Rep 8, 1 (2018). https://doi.org/10.1038/s41598-018-21495-7
- Verdict: matched (high); not retracted.
- Takeaway: a CNN on 2-s EC epochs reached 81% sex accuracy, against 70% for beta band power with logistic regression (N = 1308).
- Supports: background on sex inference; expected-results baseline for the sex attacker.

### 2. jochmann2023sex — tags: recent (2022+)
```bibtex
@article{jochmann2023sex,
  author  = {Jochmann, Thomas and Seibel, Marc S. and Jochmann, Elisabeth and Khan, Sheraz and H{\"a}m{\"a}l{\"a}inen, Matti S. and Haueisen, Jens},
  title   = {Sex-related patterns in the electroencephalogram and their relevance in machine learning classifiers},
  journal = {Human Brain Mapping},
  year    = {2023},
  volume  = {44},
  number  = {14},
  pages   = {4848--4858},
  doi     = {10.1002/hbm.26417}
}
```
- IEEE: T. Jochmann, M. S. Seibel, E. Jochmann, S. Khan, M. S. Hämäläinen, J. Haueisen, "Sex‐related patterns in the electroencephalogram and their relevance in machine learning classifiers", Human Brain Mapping, vol. 44, no. 14, pp. 4848–4858, 2023. doi: 10.1002/hbm.26417.
- ACM: Thomas Jochmann, Marc S. Seibel, Elisabeth Jochmann, Sheraz Khan, Matti S. Hämäläinen, and Jens Haueisen. 2023. Sex‐related patterns in the electroencephalogram and their relevance in machine learning classifiers. Human Brain Mapping 44, 14 (2023), 4848–4858. https://doi.org/10.1002/hbm.26417
- Verdict: matched (high); not retracted.
- Takeaway: sex was decodable at about 74–81% balanced accuracy from clinical EEG, mainly from topography rather than any one band, with ECG artifacts leaking in.
- Supports: threats to validity / confounds (sex).

### 3. khayretdinova2024prediction — tags: recent (2022+)
```bibtex
@article{khayretdinova2024prediction,
  author  = {Khayretdinova, Mariam and Zakharov, Ilya and Pshonkovskaya, Polina and Adamovich, Timothy and Kiryasov, Andrey and Zhdanov, Andrey and Shovkun, Alexey},
  title   = {Prediction of brain sex from {EEG}: using large-scale heterogeneous dataset for developing a highly accurate and interpretable {ML} model},
  journal = {NeuroImage},
  year    = {2024},
  volume  = {285},
  pages   = {120495},
  doi     = {10.1016/j.neuroimage.2023.120495}
}
```
- IEEE: M. Khayretdinova, et al., "Prediction of brain sex from EEG: using large-scale heterogeneous dataset for developing a highly accurate and interpretable ML model", NeuroImage, vol. 285, p. 120495, 2024. doi: 10.1016/j.neuroimage.2023.120495.
- ACM: Mariam Khayretdinova, Ilya Zakharov, Polina Pshonkovskaya, Timothy Adamovich, Andrey Kiryasov, Andrey Zhdanov, and Alexey Shovkun. 2024. Prediction of brain sex from EEG: using large-scale heterogeneous dataset for developing a highly accurate and interpretable ML model. NeuroImage 285, (2024), 120495. https://doi.org/10.1016/j.neuroimage.2023.120495
- Verdict: matched (high); not retracted.
- Takeaway: on TDBRAIN (N = 1051), qEEG features with LightGBM reached 80% balanced accuracy and a DCNN 84%; both slow and fast bands contributed.
- Supports: expected results (feature-based sex attacker baseline).

### 4. bomatter2024machine — tags: recent (2022+)
```bibtex
@article{bomatter2024machine,
  author  = {Bomatter, Philipp and Paillard, Joseph and Garces, Pilar and Hipp, J{\"o}rg and Engemann, Denis-Alexander},
  title   = {Machine learning of brain-specific biomarkers from {EEG}},
  journal = {eBioMedicine},
  year    = {2024},
  volume  = {106},
  pages   = {105259},
  doi     = {10.1016/j.ebiom.2024.105259}
}
```
- IEEE: P. Bomatter, J. Paillard, P. Garces, J. Hipp, D. A. Engemann, "Machine learning of brain-specific biomarkers from EEG", eBioMedicine, vol. 106, p. 105259, 2024. doi: 10.1016/j.ebiom.2024.105259.
- ACM: Philipp Bomatter, Joseph Paillard, Pilar Garces, Jörg Hipp, and Denis-Alexander Engemann. 2024. Machine learning of brain-specific biomarkers from EEG. eBioMedicine 106, (2024), 105259. https://doi.org/10.1016/j.ebiom.2024.105259
- Verdict: matched (high); not retracted.
- Takeaway: log-power models predict age (R² ≈ 0.6–0.8) and sex (AUC ≈ 0.9) almost as well as deep nets, and peripheral, non-brain signals contribute.
- Supports: methods (band-power models), confounds.

### 5. engemann2022reusable — tags: recent (2022+)
```bibtex
@article{engemann2022reusable,
  author  = {Engemann, Denis A. and Mellot, Apolline and H{\"o}chenberger, Richard and Banville, Hubert and Sabbagh, David and Gemein, Lukas and Ball, Tonio and Gramfort, Alexandre},
  title   = {A reusable benchmark of brain-age prediction from {M/EEG} resting-state signals},
  journal = {NeuroImage},
  year    = {2022},
  volume  = {262},
  pages   = {119521},
  doi     = {10.1016/j.neuroimage.2022.119521}
}
```
- IEEE: D. A. Engemann, et al., "A reusable benchmark of brain-age prediction from M/EEG resting-state signals", NeuroImage, vol. 262, p. 119521, 2022. doi: 10.1016/j.neuroimage.2022.119521.
- ACM: Denis A. Engemann, Apolline Mellot, Richard Höchenberger, Hubert Banville, David Sabbagh, Lukas Gemein, Tonio Ball, and Alexandre Gramfort. 2022. A reusable benchmark of brain-age prediction from M/EEG resting-state signals. NeuroImage 262, (2022), 119521. https://doi.org/10.1016/j.neuroimage.2022.119521
- Verdict: matched (high); not retracted.
- Takeaway: EEG brain-age R² is 0.60–0.71 for the best models (MAE ≈ 7.8 y on LEMON and TUAB). Hand-crafted features with a random forest give R² 0.18–0.51, and MAE must be read against a dummy predictor (18.7 y on LEMON).
- Supports: expected results (age attacker), metrics discussion.

### 6. alzoubi2018predicting — tags: established (pre-2022)
```bibtex
@article{alzoubi2018predicting,
  author  = {Al Zoubi, Obada and Ki Wong, Chung and Kuplicki, Rayus T. and Yeh, Hung-wen and Mayeli, Ahmad and Refai, Hazem and Paulus, Martin and Bodurka, Jerzy},
  title   = {Predicting Age From Brain {EEG} Signals---A Machine Learning Approach},
  journal = {Frontiers in Aging Neuroscience},
  year    = {2018},
  volume  = {10},
  pages   = {184},
  doi     = {10.3389/fnagi.2018.00184}
}
```
- IEEE: O. Al Zoubi, et al., "Predicting Age From Brain EEG Signals—A Machine Learning Approach", Front. Aging Neurosci., vol. 10, 2018. doi: 10.3389/fnagi.2018.00184.
- ACM: Obada Al Zoubi, Chung Ki Wong, Rayus T. Kuplicki, Hung-wen Yeh, Ahmad Mayeli, Hazem Refai, Martin Paulus, and Jerzy Bodurka. 2018. Predicting Age From Brain EEG Signals—A Machine Learning Approach. Front. Aging Neurosci. 10, (2018). https://doi.org/10.3389/fnagi.2018.00184
- Verdict: matched (high); not retracted.
- Takeaway: hand-crafted EEG features with a stacked ensemble gave R² 0.37 and MAE 6.87 y over 18–58 y (N = 468). Single features correlate with age at r ≤ 0.34.
- Supports: expected results (simple-feature age baseline).

### 7. trondle2023decomposing — tags: recent (2022+)
```bibtex
@article{trondle2023decomposing,
  author  = {Tr{\"o}ndle, Marius and Popov, Tzvetan and Pedroni, Andreas and Pfeiffer, Christian and Bara{\'n}czuk-Turska, Zofia and Langer, Nicolas},
  title   = {Decomposing age effects in {EEG} alpha power},
  journal = {Cortex},
  year    = {2023},
  volume  = {161},
  pages   = {116--144},
  doi     = {10.1016/j.cortex.2023.02.002}
}
```
- IEEE: M. Tröndle, T. Popov, A. Pedroni, C. Pfeiffer, Z. Barańczuk-Turska, N. Langer, "Decomposing age effects in EEG alpha power", Cortex, vol. 161, pp. 116–144, 2023. doi: 10.1016/j.cortex.2023.02.002.
- ACM: Marius Tröndle, Tzvetan Popov, Andreas Pedroni, Christian Pfeiffer, Zofia Barańczuk-Turska, and Nicolas Langer. 2023. Decomposing age effects in EEG alpha power. Cortex 161, (2023), 116–144. https://doi.org/10.1016/j.cortex.2023.02.002
- Verdict: matched (high); not retracted.
- Takeaway: EC parieto-occipital total alpha is lower in old adults (d ≈ 0.53–0.63, including LEMON). The effect shrinks but persists after aperiodic adjustment (d ≈ 0.4).
- Supports: alpha-check expected effect size; aperiodic discussion.

### 8. merkin2023do — tags: recent (2022+)
```bibtex
@article{merkin2023do,
  author  = {Merkin, Ashley and Sghirripa, Sabrina and Graetz, Lynton and Smith, Ashleigh E. and Hordacre, Brenton and Harris, Richard and Pitcher, Julia and Semmler, John and Rogasch, Nigel C. and Goldsworthy, Mitchell},
  title   = {Do age-related differences in aperiodic neural activity explain differences in resting {EEG} alpha?},
  journal = {Neurobiology of Aging},
  year    = {2023},
  volume  = {121},
  pages   = {78--87},
  doi     = {10.1016/j.neurobiolaging.2022.09.003}
}
```
- IEEE: A. Merkin, et al., "Do age-related differences in aperiodic neural activity explain differences in resting EEG alpha?", Neurobiology of Aging, vol. 121, pp. 78–87, 2023. doi: 10.1016/j.neurobiolaging.2022.09.003.
- ACM: Ashley Merkin, Sabrina Sghirripa, Lynton Graetz, Ashleigh E. Smith, Brenton Hordacre, Richard Harris, Julia Pitcher, John Semmler, Nigel C. Rogasch, and Mitchell Goldsworthy. 2023. Do age-related differences in aperiodic neural activity explain differences in resting EEG alpha? Neurobiology of Aging 121, (2023), 78–87. https://doi.org/10.1016/j.neurobiolaging.2022.09.003
- Verdict: matched (high); not retracted.
- Takeaway: in 85 young and 92 old adults, the alpha power difference vanished after 1/f correction while peak-frequency slowing remained.
- Supports: caution on interpreting a band-power alpha drop.

### 9. cesnaite2023alterations — tags: recent (2022+)
```bibtex
@article{cesnaite2023alterations,
  author  = {Cesnaite, Elena and Steinfath, Paul and Jamshidi Idaji, Mina and Stephani, Tilman and Kumral, Deniz and Haufe, Stefan and Sander, Christian and Hensch, Tilman and Hegerl, Ulrich and Riedel-Heller, Steffi and R{\"o}hr, Susanne and Schroeter, Matthias L. and Witte, A. Veronica and Villringer, Arno and Nikulin, Vadim V.},
  title   = {Alterations in rhythmic and non-rhythmic resting-state {EEG} activity and their link to cognition in older age},
  journal = {NeuroImage},
  year    = {2023},
  volume  = {268},
  pages   = {119810},
  doi     = {10.1016/j.neuroimage.2022.119810}
}
```
- IEEE: E. Cesnaite, et al., "Alterations in rhythmic and non‐rhythmic resting‐state EEG activity and their link to cognition in older age", NeuroImage, vol. 268, p. 119810, 2023. doi: 10.1016/j.neuroimage.2022.119810.
- ACM: Elena Cesnaite, Paul Steinfath, Mina Jamshidi Idaji, Tilman Stephani, Deniz Kumral, Stefan Haufe, Christian Sander, Tilman Hensch, Ulrich Hegerl, Steffi Riedel-Heller, Susanne Röhr, Matthias L. Schroeter, A．Veronica Witte, Arno Villringer, and Vadim V. Nikulin. 2023. Alterations in rhythmic and non‐rhythmic resting‐state EEG activity and their link to cognition in older age. NeuroImage 268, (2023), 119810. https://doi.org/10.1016/j.neuroimage.2022.119810 (Sidekick output contains a full-width "．" in "A．Veronica"; normalise to "A. Veronica".)
- Verdict: matched (high); not retracted.
- Takeaway: in LIFE-Adult (N = 1703, 60–80 y; **not LEMON**), alpha power had no age relationship once the 1/f slope was controlled, while IAF declined (r ≈ −0.22).
- Supports: narrow-range caution; correction of the LEMON attribution.

### 10. scally2018resting — tags: established (pre-2022)
```bibtex
@article{scally2018resting,
  author  = {Scally, Brian and Burke, Melanie Rose and Bunce, David and Delvenne, Jean-Fran{\c{c}}ois},
  title   = {Resting-state {EEG} power and connectivity are associated with alpha peak frequency slowing in healthy aging},
  journal = {Neurobiology of Aging},
  year    = {2018},
  volume  = {71},
  pages   = {149--155},
  doi     = {10.1016/j.neurobiolaging.2018.07.004}
}
```
- IEEE: B. Scally, M. R. Burke, D. Bunce, J. F. Delvenne, "Resting-state EEG power and connectivity are associated with alpha peak frequency slowing in healthy aging", Neurobiology of Aging, vol. 71, pp. 149–155, 2018. doi: 10.1016/j.neurobiolaging.2018.07.004.
- ACM: Brian Scally, Melanie Rose Burke, David Bunce, and Jean-Francois Delvenne. 2018. Resting-state EEG power and connectivity are associated with alpha peak frequency slowing in healthy aging. Neurobiology of Aging 71, (2018), 149–155. https://doi.org/10.1016/j.neurobiolaging.2018.07.004
- Verdict: matched (high); not retracted.
- Takeaway: IAPF slows with age, and the upper-alpha (10–12 Hz) power deficit in older adults disappears when power is measured at each person's IAPF.
- Supports: band-definition pitfall; IAF method.

### 11. barry2017eeg — tags: established (pre-2022)
```bibtex
@article{barry2017eeg,
  author  = {Barry, Robert J. and De Blasio, Frances M.},
  title   = {{EEG} differences between eyes-closed and eyes-open resting remain in healthy ageing},
  journal = {Biological Psychology},
  year    = {2017},
  volume  = {129},
  pages   = {293--304},
  doi     = {10.1016/j.biopsycho.2017.09.010}
}
```
- IEEE: R. J. Barry, F. M. De Blasio, "EEG differences between eyes-closed and eyes-open resting remain in healthy ageing", Biological Psychology, vol. 129, pp. 293–304, 2017. doi: 10.1016/j.biopsycho.2017.09.010.
- ACM: Robert J. Barry and Frances M. De Blasio. 2017. EEG differences between eyes-closed and eyes-open resting remain in healthy ageing. Biological Psychology 129, (2017), 293–304. https://doi.org/10.1016/j.biopsycho.2017.09.010
- Verdict: matched (high); not retracted.
- Takeaway: older adults show less delta/theta, somewhat less alpha and more beta, while global EC→EO reactivity is preserved (20 vs 20).
- Supports: EC/EO condition discussion; relative-power caveat.

### 12. getzmann2024resting — tags: recent (2022+)
```bibtex
@article{getzmann2024resting,
  author  = {Getzmann, Stephan and Gajewski, Patrick D. and Schneider, Daniel and Wascher, Edmund},
  title   = {Resting-state {EEG} data before and after cognitive activity across the adult lifespan and a 5-year follow-up},
  journal = {Scientific Data},
  year    = {2024},
  volume  = {11},
  number  = {1},
  pages   = {988},
  doi     = {10.1038/s41597-024-03797-w}
}
```
- IEEE: S. Getzmann, P. D. Gajewski, D. Schneider, E. Wascher, "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up", Sci Data, vol. 11, no. 1, 2024. doi: 10.1038/s41597-024-03797-w.
- ACM: Stephan Getzmann, Patrick D. Gajewski, Daniel Schneider, and Edmund Wascher. 2024. Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up. Sci Data 11, 1 (2024). https://doi.org/10.1038/s41597-024-03797-w
- Verdict: matched (high); not retracted.
- Takeaway: Dortmund Vital Study EEG: 608 adults aged 20–70, 64 ch, FCz reference, 1000 Hz, 3 min EC then EO before and after a 2-h task battery, with good alpha reliability (EC ICC 0.92–0.94).
- Supports: dataset / methods section.

---

## References not verified with Scholar Sidekick (metadata from Europe PMC, the Firecrawl research index or the publisher; or partially unverified)

These were not in the single Sidekick export/audit batch, which was capped at the 12 most-recommended references. The verification level of each is stated.

- Donoghue T, Haller M, Peterson EJ, et al. (2020). Parameterizing neural power spectra into periodic and aperiodic components. *Nature Neuroscience* 23(12):1655–1665. doi:10.1038/s41593-020-00744-x — metadata + abstract VERIFIED via Europe PMC; ageing-sample N (16 vs 14) PLAUSIBLE (via Tröndle). Tag: seminal (method).
- Klimesch W (1999). EEG alpha and theta oscillations reflect cognitive and memory performance: a review and analysis. *Brain Research Reviews* 29(2–3):169–195. doi:10.1016/s0165-0173(98)00056-3 — metadata VERIFIED via Europe PMC. Tag: seminal.
- Babayan A, Erbey M, Kumral D, et al. (2019). A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults. *Scientific Data* 6:180308. doi:10.1038/sdata.2018.308 — VERIFIED (Europe PMC abstract). The LEMON EEG protocol details (reference electrode, interleaved EC/EO block structure, sampling rate in the raw files) were **not verified** in this session; Engemann 2022 gives 62 ch and 2500 Hz (VERIFIED).
- Hagemann D, Hewig J, Walter C, Naumann E (2008). Skull thickness and magnitude of EEG alpha activity. *Clinical Neurophysiology* 119(6):1271–1280. doi:10.1016/j.clinph.2008.02.010 — VERIFIED (abstract).
- Bučková B, Brunovský M, Bareš M, Hlinka J (2020). Predicting sex from EEG: validity and generalizability of deep-learning-based interpretable classifier. *Frontiers in Neuroscience* 14:589303. doi:10.3389/fnins.2020.589303 — VERIFIED (full text).
- Tveter M, Tveitstøl T, Hatlestad-Hall C, et al. (2024). Advancing EEG prediction with deep learning and uncertainty estimation. *Brain Informatics*. doi:10.1186/s40708-024-00239-6 — VERIFIED (full text); volume/article number not retrieved.
- Park Y-J, Lee H-J, Kwon B-J, Jeong J-H (2026). Normative age-related changes in resting-state EEG alpha power and theta/alpha ratio across eyes-open and eyes-closed conditions. *Frontiers in Aging Neuroscience*. doi:10.3389/fnagi.2026.1869339 — VERIFIED (full text); volume not retrieved.
- Yang X, Liu K, Liu L, et al. (2025). The differential and interactive effects of aging and mental fatigue on alpha oscillations: a resting-state EEG study. *Brain Sciences* 15(6):546. doi:10.3390/brainsci15060546 — VERIFIED (abstract).
- Gemein LAW, Schirrmeister RT, Boedecker J, Ball T (2024). Brain age revisited: investigating the state vs. trait hypotheses of EEG-derived brain-age dynamics with deep learning. *Imaging Neuroscience* 2. doi:10.1162/imag_a_00210 — VERIFIED (abstract).
- Khayretdinova M, Shovkun A, Degtyarev V, et al. (2022). Predicting age from resting-state scalp EEG signals with deep convolutional neural networks on TD-brain dataset. *Frontiers in Aging Neuroscience* 14:1019869. doi:10.3389/fnagi.2022.1019869 — VERIFIED (abstract).
- Sun H, Paixao L, Oliva JT, et al. (2019). Brain age from the electroencephalogram of sleep. *Neurobiology of Aging* 74:112–120. doi:10.1016/j.neurobiolaging.2018.10.016 — VERIFIED (abstract).
- Sabbagh D, Cartailler J, Touchard C, et al. (2023). Repurposing electroencephalogram monitoring of general anaesthesia for building biomarkers of brain ageing: an exploratory study. *BJA Open*. doi:10.1016/j.bjao.2023.100145 — VERIFIED (abstract).
- Hu S, Xiang X, Huang X, et al. (2025). Lifespan brain age prediction based on multiple EEG oscillatory features and sparse group lasso. *Frontiers in Aging Neuroscience* 17:1559067. doi:10.3389/fnagi.2025.1559067 — VERIFIED (abstract).
- Kounios J, Fleck JI, Zhang F, Oh Y (2024). Brain-age estimation with a low-cost EEG-headset. *Frontiers in Neuroergonomics* 5:1340732. doi:10.3389/fnrgo.2024.1340732 — VERIFIED (abstract).
- Leroy S, Bublitz V, von Dincklage F, Antonenko D, Fleischmann R (2025). Normative characterization of age-related periodic and aperiodic activity in resting-state real-world clinical EEG recordings. *Frontiers in Aging Neuroscience* 17:1540040. doi:10.3389/fnagi.2025.1540040 — VERIFIED (abstract). The 2024 medRxiv preprint highlight (doi:10.1101/2024.06.18.24308910), which says alpha/theta changes come from aperiodic flattening, is PLAUSIBLE only.
- Montemurro S, Borek D, Marinazzo D, et al. (2024). Aperiodic component of EEG power spectrum and cognitive performance are modulated by education in aging. *Scientific Reports* 14. doi:10.1038/s41598-024-66049-2 — VERIFIED (abstract; LEMON N = 179).
- Smith AE, Chau A, Greaves D, Keage H, Feuerriegel D (2023). Resting EEG power spectra across middle to late life: associations with age, cognition, APOE-ε4 carriage and cardiometabolic burden. *Neurobiology of Aging*. doi:10.1016/j.neurobiolaging.2023.06.004 — VERIFIED (abstract of the preprint version in the index).
- Metzen D, Genç E, Getzmann S, et al. (2022). Frontal and parietal EEG alpha asymmetry: a large-scale investigation of short-term reliability on distinct EEG systems. *Brain Structure and Function*. doi:10.1007/s00429-021-02399-1 — VERIFIED (abstract + passage).
- Xu C, Li C, Cui T, et al. (2025). Age-dependent modulations of hemispheric small-world networks in different eye states. *GeroScience*. doi:10.1007/s11357-025-02042-5 — VERIFIED (abstract).
- Hashemi A, Pino LJ, Moffat G, et al. (2016). Characterizing population EEG dynamics throughout adulthood. *eNeuro* 3(6):ENEURO.0275-16.2016. doi:10.1523/ENEURO.0275-16.2016 — metadata VERIFIED (6029 subjects, 18–88 y, 4-ch Muse); the reported peak-alpha slowing is PLAUSIBLE (described in Al Zoubi 2018).
- Truong D, Milham M, Makeig S, Delorme A (2021). Deep convolutional neural network applied to electroencephalography: raw data vs spectral features. arXiv:2105.04762 — preprint; abstract VERIFIED; not peer-reviewed.
- Kang J-H, Bae J-H, Jeon Y-J (2024). Age-related characteristics of resting-state EEG signals and the corresponding analytic approaches: a review. *Bioengineering* 11(5):418. doi:10.3390/bioengineering11050418 — VERIFIED (abstract); its LEMON AUC 0.987 claim is secondary.
- Ros T, et al. (2025). Return of the GEDAI: unsupervised EEG denoising based on leadfield filtering. bioRxiv. doi:10.1101/2025.10.04.680449 — preprint; passage VERIFIED (ds005385 use); the 62-ch/100 Hz description conflicts with the data paper.
- Politanskaia P, et al. (2026). Long-term reliability and stability of parameterized resting state EEG: evidence from a five-year follow-up. *Cerebral Cortex*. doi:10.1093/cercor/bhag113 — VERIFIED (abstract); whether the dataset is Dortmund is **UNVERIFIED**.
- Du Y (2026). Resting EEG as a condition-dependent ageing phenotype. *Neurobiology of Aging*. doi:10.1016/j.neurobiolaging.2026.10.003 — only a truncated abstract was seen; dataset and results **UNVERIFIED**.
- Park J, et al. (2024). The effect of age on alpha rhythms in the human brain derived from source localized resting-state electroencephalography. *NeuroImage* — abstract VERIFIED via Consensus; **DOI not retrieved**.
- Yao D, et al. (2005). A comparative study of different references for EEG spectral mapping: the issue of the neutral reference and the use of the infinity reference. *Physiological Measurement* — abstract VERIFIED via Consensus; **DOI/volume/pages not retrieved**.
- Hagemann D, Naumann E, Thayer JF (2001). The quest for the EEG reference revisited: a glance from brain asymmetry research. *Psychophysiology* — abstract VERIFIED via Consensus; **DOI/volume/pages not retrieved**.
- Lei X, et al. (2017). Understanding the influences of EEG reference: a large-scale brain network perspective. *Frontiers in Neuroscience* — abstract VERIFIED via Consensus (record lists only "Xu Lei et al."); **DOI and co-authors not retrieved**.
- Polich J (1997) and Babiloni C et al. (2006): cited only through Tröndle 2023 (r = −0.27; r² = 0.18 / 0.10). **Primary sources not opened**, so PLAUSIBLE only.
