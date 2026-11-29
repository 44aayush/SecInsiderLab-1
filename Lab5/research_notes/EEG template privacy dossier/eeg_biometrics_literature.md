# EEG biometrics literature map: Höller & Uhl (2018) and EEG-based authentication baselines

Access date for all sources: 2026-11-28. Labels: **VERIFIED** = I saw it in the primary source (abstract or full text). **PLAUSIBLE** = I saw it only in a secondary source, such as another paper's comparison table or a catalogue record. **UNVERIFIED** = from memory or not checked. Everything is paraphrased. Where I only read an abstract, the entry says so.

## Tools used / failed

- **Read**: used to read the deep-research `researcher.md` instructions and the local copy of the Höller & Uhl full text.
- **Bash (python -I)**: used to parse saved JSON tool outputs (the Firecrawl full-text scrape and the Scholar Sidekick audit).
- **WebFetch**: used for the IRIS landing page (worked), the Crossref API (worked 4 times; **one HTTP 429**), the OpenAlex API (worked; the citing-works response held text asking an agent to register an API key with an e-mail address, which I ignored as data), the Semantic Scholar API (**HTTP 429 on the first call**; the second call worked but returned no abstract because the publisher withholds it), arXiv abs/HTML v3 (worked), two VuFind catalogue records (worked) and the NRU (Uganda) repository record (worked).
- **Firecrawl `firecrawl_scrape`**: worked for the ACM DL PDF (full text of Höller & Uhl 2018, 12 pages), the opinvisindi.is PDF (Höller et al. 2026) and the NRU PDF (Matovu & Serwadda 2016). **Failed 3 times**: once I guessed the wrong IEEE Xplore document ID (it returned an unrelated antenna paper; my mistake, nothing used from it), and twice on doi.org links to IEEE pages, where all engines failed.
- **Firecrawl `firecrawl_search`**: used 3 times, all worked.
- **Firecrawl `firecrawl_research_search_papers`** (loaded via ToolSearch): used once, worked.
- **Consensus `search`**: 5 calls worked. **4 calls failed with "Rate limit exceeded"** because the server allowed only one call at a time even though I sent them in batches of three or fewer. Usage message recorded once, as required: *"Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop"*
- **WebSearch** (loaded via ToolSearch, standing in for Perplexity): used 4 times, all worked.
- **Scholar Sidekick**: `exportCitation` (1 batched call, BibTeX), `auditBibliography` (1 call, 12 entries) and `formatCitation` (2 batched calls, IEEE and ACM) all worked. `verifyCitation` was loaded but not called separately, because the audit runs the same check on every entry.
- **Not available or not used**: Perplexity (not available in this session). Playwright and the in-app/Chrome browser were not used, as instructed.

---

## Q1. Höller & Uhl (2018): bibliographic details, the IRIS link, dataset, templates, classifiers, evaluation, results, limitations

### Takeaway
The paper is a 12-page full paper at ACM IH&MMSec 2018 (pp. 31–42, DOI 10.1145/3206004.3206006). It used **60 participants** (20 healthy controls and 40 neurological patients). Recordings were **eyes-closed resting EEG from 27 channels, in two sessions two weeks apart**. Linear SVMs with nested, **subject-disjoint** 5-fold cross-validation predicted **sex with at best 0.70 accuracy** and **young vs. old with 0.81 accuracy (0.84 when the band was restricted)**. The templates were not protected, and the paper reports no authentication EER (that appears in the companion TIFS paper, Q3).

### Cited Findings

**Bibliographic details (VERIFIED)**
- Authors and affiliations: Yvonne Höller (Department of Neurology, Paracelsus Medical University, Salzburg) and Andreas Uhl (Department of Computer Sciences, University of Salzburg). Title: "Do EEG-Biometric Templates Threaten User Privacy?" (the ACM reference line adds the subtitle "Full Paper"). Published in the *Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (IH&MMSec '18)*, Innsbruck, Austria, 20–22 June 2018, ACM, pp. 31–42. DOI 10.1145/3206004.3206006, ISBN 978-1-4503-5625-1, published 14 June 2018 — [full text, ACM DL PDF](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006); [Crossref](https://api.crossref.org/works?query.bibliographic=Do+EEG-biometric+templates+threaten+user+privacy+Holler+Uhl&rows=3); [OpenAlex](https://api.openalex.org/works/doi:10.1145/3206004.3206006)
- Minor inconsistency: the ACM reference-format line inside the PDF says "10 pages", while Crossref, OpenAlex and IRIS all give pp. 31–42 (12 pages). Use 31–42 — [ACM PDF](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)
- OpenAlex lists the paper as open access ("bronze") at the ACM DL PDF and counts 25 citing works (24 returned by the cites: filter) — [OpenAlex](https://api.openalex.org/works/doi:10.1145/3206004.3206006)

**The IRIS link (VERIFIED)**
- https://iris.landsbokasafn.is/en/publications/do-eeg-biometric-templates-threaten-user-privacy/ resolves to a publication record on Iceland's national research portal (Rannsóknargáttin IRIS). The record gives the same title, authors, venue (IH and MMSec 2018, Innsbruck), pages 31–42, DOI, ISBN 9781450356251 and abstract, plus the keywords EEG-Biometrics, multivariate autoregressive model and user privacy. It marks the item as peer-reviewed and "externally published". It has no full text and no affiliations — [IRIS record](https://iris.landsbokasafn.is/en/publications/do-eeg-biometric-templates-threaten-user-privacy/)

**Dataset: the supervisor's "60 people" is confirmed (VERIFIED, full text)**
- The 60 participants are those who remained after 3 with poor-quality EEG were excluded. Groups: 27 with mild cognitive impairment or subjective cognitive complaints (MCI/SCC; median age 64, range 48–76, 13 women), 13 with temporal lobe epilepsy (TLE; median age 48, range 21–66, 9 women) and 20 healthy controls (median age 61.5, range 23–74, 14 women). That makes 36 women and 24 men. All 13 TLE patients and 3 MCI/SCC patients took CNS-active medication — [ACM PDF, Sec. 2.7 and Table 1](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)
- Age bins were <36 (N=8), 36–62 (N=27) and ≥63 (N=27). These counts add up to 62, not 60, which is an internal inconsistency in the paper — [ACM PDF, Sec. 2.7.1](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

**Recording conditions (VERIFIED, full text)**
- Each participant had two sessions two weeks apart, at about the same time of day (mostly around 1 pm; for 6 participants the gap was 4–11 h). The room was quiet and participants had their eyes closed while staying awake. Recordings lasted 2–3 min.
- Hardware and channels: BrainCap 10-20 cap and BrainAmp 16-bit amplifier, 500 Hz sampling, 32 channels recorded. After removing EOG, ECG and two earlobe channels, 27 EEG channels were analysed. Data were re-referenced from FCz to the mean of the earlobes.
- Preprocessing: 1 Hz high-pass filter, 50 Hz notch and automatic artefact marking in Brain Vision Analyzer.
- Each session was cut to 123 s, giving 6 epochs of 20.5 s (12 epochs per participant) — [ACM PDF, Sec. 2.7.2–2.7.3](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

**Template definition (VERIFIED, full text)**
- There were 16 feature types. One was the PSD (FFT amplitude spectrum). Another was the multivariate autoregressive (MVAR) coefficients, with model order 41 estimated with the BioSig `mvar` function. The other 14 were MVAR-derived interaction measures: DC, S, hh, AF, COH, iCOH, pCOH, PDC, PDCF, GPDC, DTF, dDTF, ffDTF and GGC.
- Frequency-dependent measures were averaged in δ 2–4, θ 5–7, α 8–13, β 14–30 and γ 31–80 Hz. A second variant used only θ–β.
- Vector lengths ran from 729 (27×27) to 3645 (27×27×5). The PSD vector was 27×5 and the AR vector 27×27×41.
- A "template" was the mean of the z-scored feature vectors of 3 epochs, giving 2 templates per session — [ACM PDF, Sec. 2.1–2.3](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

**Classifier and evaluation (VERIFIED, full text)**
- The classifier was a linear-kernel soft-margin SVM (MATLAB `svmtrain`). Features were ranked by t-test and added one at a time by a wrapper (forward) selection, capped at 30–31 features.
- Selection ran inside a three-layer nested 5-fold cross-validation (outer test, middle left-out and inner validation folds).
- **All splits were subject-wise**: all epochs or templates of a participant stayed in one fold. Folds were stratified to keep the group proportions.
- The paper also mentions ROC/AUC with bootstrap confidence intervals, but the results tables report accuracies — [ACM PDF, Sec. 2.3–2.5](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

**Results: best accuracies (Table 2, VERIFIED, full text)**

Each value is the maximum over the 16 features and the three session scenarios (session 1, session 2, both pooled). Column order: single epoch with full band / single epoch with θ–β / template with full band / template with θ–β — [ACM PDF, Table 2](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

| Attribute | Single epoch, full band | Single epoch, θ–β | Template, full band | Template, θ–β |
|---|---|---|---|---|
| Sex | .68 | .65 | .70 | .70 |
| Young (<36) vs. old (≥63) | .77 | .79 | .81 | .84 |
| Young vs. middle | .74 | .75 | .74 | .78 |
| Middle vs. old | .61 | .67 | .61 | .63 |
| TLE vs. MCI/SCC | .76 | .77 | .86 | .82 |
| TLE vs. controls | .78 | .75 | .85 | .77 |
| MCI/SCC vs. controls | .64 | .60 | .66 | .66 |
| CNS-active drugs | .76 | .75 | .82 | .75 |
| Hippocampal pathology | .63 | .63 | .63 | .67 |

- The abstract's headline values (.70 sex, .86 epilepsy, .81 young/old, .82 drugs) are the full-band template column. The restricted-band template result for young vs. old (.84) is higher than the abstract's figure — [ACM PDF](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)
- Per feature, the plain PSD templates carried little sex information (about 0.46–0.57 across the four configurations). The best sex values came from coherence-type and AR-polynomial measures (iCOH about 0.71, AF about 0.71). For age, the most informative measures were connectivity measures such as pCOH, DTF and ffDTF, and AF, hh and AR were most informative for TLE and drugs. *Caution*: these per-feature numbers come from the figure data in the parsed PDF, and the parsed version does not make clear which session scenario each value belongs to — [ACM PDF, Figs. 3–6 and Sec. 3](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)
- Using session 1, session 2 or both pooled gave broadly similar accuracies. Averaged templates beat single epochs despite the smaller sample — [ACM PDF, Sec. 3](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

**Limitations the authors state (VERIFIED, full text)**
- They call N=60 quite small and recommend larger samples. Because TLE and CNS medication overlapped completely, the diagnosis signal cannot be separated from the drug signal — [ACM PDF, Sec. 3–4](https://dl.acm.org/doi/pdf/10.1145/3206004.3206006)

### Inferences
- **Chance levels matter**. The tables report raw accuracy, not balanced accuracy. With 36 women and 24 men, always guessing the majority class already scores 0.60 for sex, so 0.70 is only 10 points above it. For young (N=8) vs. old (N=27), the majority baseline is 27/35 ≈ 0.77, so 0.81 is barely above it. The student should report balanced accuracy or AUC with permutation-based chance levels and should not compare their raw accuracies with these numbers.
- **Selection bias**. Each "best accuracy" is the maximum over 16 features × 3 session scenarios × 2 band configurations, with no correction for multiple comparisons. The headline numbers are therefore optimistic upper bounds.
- **Confounding**. The sample is mostly clinical, and age is tied to diagnosis (the MCI/SCC group is older). A large healthy cohort such as Dortmund or LEMON gives a cleaner test of sex and age leakage, but the student should not present it as a like-for-like replication.
- **Templates were unprotected** (feature means), and the paper evaluates no protection. The student's question, whether random projection or binarization removes this leakage, is therefore not covered by Höller & Uhl; it is the gap the student's project fills.
- The student can describe the study design (subject-disjoint, nested cross-validation) in their own words and cite it as the methodological precedent for attribute-inference attacks on EEG templates.

### Gaps
- I could not tell from the parsed PDF which session scenario each per-feature value in Figs. 3–6 belongs to, because the figure markers were flattened. Check the original PDF figures before quoting per-feature numbers.
- I found no author-hosted (WaveLab) copy. The ACM DL PDF is open access.

---

## Q2. Later papers citing or extending Höller & Uhl, especially attribute leakage from EEG templates or protected templates

### Takeaway
Several papers repeat the claim that EEG templates leak age, sex and health information, and some propose cancellable or protected EEG templates. I found **no paper that measures sex or age leakage from cancellable, randomly projected or binarized EEG templates while also reporting EER**. Recent BCI-privacy work does test attribute suppression on raw EEG or learned features, with numbers (NeuroPriv 2026; Meng et al. 2023 and 2024), and the closest predecessor of Höller & Uhl is Matovu & Serwadda (BTAS 2016), which inferred alcoholism.

### Cited Findings
- **Citing works (OpenAlex cites: filter, 24 works; metadata only, PLAUSIBLE where not opened)**. The relevant ones include: Bidgoly et al. 2022 *Sci Rep* (10.1038/s41598-022-06527-7); Wang, Wang & Hu 2022 *IEEE TIFS* cancellable templates (10.1109/tifs.2022.3204222); Wang et al. 2022 *IEEE TDSC* PolyCosGraph (10.1109/tdsc.2022.3218782); Wang et al. 2024 *IEEE TIFS* cancellable deep learning framework (10.1109/tifs.2024.3369405); the 2024 NeuroIDBench paper in *J. Inf. Sec. Appl.* (10.1016/j.jisa.2024.103832); "Investigating Data Protection Mechanisms for EEG Biometric Authentication", IEEE BigData 2024 (10.1109/bigdata62323.2024.10826073; not opened); Höller, Bathke & Uhl 2026 *IET Biometrics* (10.1049/bme2/5158377); a 2020 survey in *Computers & Security* (10.1016/j.cose.2020.101788); and a 2022 privacy-preserving BCI review in *IEEE TCSS* (10.1109/tcss.2022.3184818) — [OpenAlex citing list](https://api.openalex.org/works?filter=cites:W2809578161&per-page=50&select=id,doi,title,publication_year,primary_location,cited_by_count)
- **Matovu & Serwadda 2016 (BTAS, DOI 10.1109/BTAS.2016.7791210)**, the predecessor (VERIFIED full text via query extraction). They used 50 subjects (25 alcoholic, 25 control) from the UCI/SUNY alcoholism EEG set, in which subjects responded to a picture-matching stimulus while 64 channels were recorded. Their two templates were alpha/beta PSD statistics from 6 electrodes (template 1) and from FP1 alone (template 2). Authentication HTER was 0.155 (template 1, random forest). The same templates revealed alcoholism with an HTER of about 0.245 (random forest, template 1, disjoint 25/25 train/test users). This happened two years before Höller & Uhl wrote that template leakage had never been assessed — [author PDF (NRU repository)](https://nru.uncst.go.ug/bitstreams/a49ef913-e8b6-4579-b723-c820474f4641/download); [Crossref](https://api.crossref.org/works?query.bibliographic=Matovu+Serwadda+substance+abuse+open+secret+EEG+authentication+templates&rows=2&select=DOI,title,author,container-title,page,issued)
- **Wang, Wang & Hu 2022 (IEEE TIFS 17:3350–3364)**. They propose what they describe as the first cancellable EEG template, built from graph features with a non-invertible transform. They report 8.58% EER on a public database, the same as without the transform. The abstract reports no attribute-leakage test (VERIFIED, arXiv abstract) — [arXiv 2203.16730](https://arxiv.org/abs/2203.16730)
- **PolyCosGraph (Wang et al. 2022, IEEE TDSC)**. The motivation cites evidence that EEG templates contain age, gender, cognitive and health information. The method is a cancellable polynomial-cosine transform of graph features, with EER of 1.49% (resting state), 0.68% (motor imagery) and 0.46% (movie watching), described as equal to the unprotected domain. The evaluation covers EER and attacks only; the abstract mentions no attribute-inference test (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:e2eb2947-e306-40d7-a471-ea216b3528ba/?utm_source=claude_desktop)
- **Cancellable deep learning framework (Wang et al. 2024, IEEE TIFS)**. It defends model-based EEG verification against model-inversion and hill-climbing attacks with a GAN-approximated non-invertible transform. The abstract gives no attribute-leakage numbers (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:630db212-6530-4a00-b4d8-ce6933cbd4c1/?utm_source=claude_desktop)
- **Bidgoly et al. 2022 (Sci Rep)**. A deep "EEG fingerprint" is stored in place of raw EEG, which the authors present as privacy-preserving by analogy with password hashing. It authenticates users unseen in training at about 98% accuracy with only Oz, T7 and Cz. The abstract does not test attribute leakage, so "privacy-preserving" here means only that raw EEG is not stored (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:964a0b3e-ae21-4dbb-ab9f-22545820ab57/?utm_source=claude_desktop)
- **NeuroPriv (Gomasta et al. 2026, workshop on mobile and wireless systems for health)**. On EEGMAT, compact spectral and spatial EEG features gave balanced accuracies of 0.858 for gender, 0.789 for age and 0.692 for identity. An adversarial privacy-aware representation lowered these to 0.563, 0.467 and 0.206 while the task accuracy stayed at 0.781 (originally 0.788). This is the closest analogue to the student's leakage-versus-utility trade-off, but the "utility" is a task classifier, not EER (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:7e682b47-785d-402d-b878-1f25d242a0e6/?utm_source=claude_desktop)
- **Meng et al. 2024 (IEEE SMC)**. Perturbations of raw EEG hid user identity, gender and BCI experience while leaving the primary BCI task almost unaffected. The abstract gives no numbers (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:dacfd9f8-1d10-4102-a48a-21ff692da6ff/?utm_source=claude_desktop)
- **Meng et al. 2023 (IEEE TNSRE)**. "Identity-unlearnable" EEG lowered user-identification accuracy from 70.01% to at most 21.36% across seven datasets while keeping BCI-task performance (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:4afbc424-e945-4b7d-bafd-818893dcd057/?utm_source=claude_desktop)
- **Jaberi et al. 2025 (IEEE SMC)**. EEG recorded during a VR memory task leaked biological sex, age and identity; end-to-end deep models did best. The abstract gives no numbers (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:4e869cc6-287b-40d3-90d0-34f0882097e0/?utm_source=claude_desktop)
- **Fidas et al. 2023 (IEEE Access)**. This review of 108 EEG-authentication experiments (1998–2022) recommends homomorphically encrypted templates to prevent information leakage, which shows that leakage is recognised but rarely measured (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:f0b76a0a-96e9-4b25-92aa-85b923cf05cc/?utm_source=claude_desktop)

**Context: sex and age are strongly decodable from resting EEG at large N (VERIFIED, abstracts)**
- van Putten, Olbrich & Arns 2018 (*Sci Rep*): a deep CNN predicted sex from scalp EEG with more than 80% accuracy, with fast beta (20–25 Hz) as a main cue. The sample size is not in the abstract — [Consensus record](https://consensus.app/papers/details/w:8c25d821-da93-42dd-b54f-66adea099035/?utm_source=claude_desktop)
- Khayretdinova et al. 2023 (*NeuroImage*): on TDBRAIN, sex prediction reached 85% accuracy and AUC 0.89. The authors note that the cohort is mostly clinical — [Consensus record](https://consensus.app/papers/details/w:9763b78e-59ac-4b5b-9297-d0686771c6d2/?utm_source=claude_desktop)
- Engemann et al. 2022 (*NeuroImage*): a reusable brain-age benchmark on 4 M/EEG cohorts with more than 2500 participants found R² of 0.60–0.74, best with spatially aware representations, while hand-crafted features with random forests were robust baselines — [Consensus record](https://consensus.app/papers/details/w:17ee64e1-3c48-43c4-a5c6-982914cb8d06/?utm_source=claude_desktop)
- Bomatter et al. 2024 (*EBioMedicine*): in more than 2600 recordings (TUAB, TDBRAIN), peripheral and artefact signals in the EEG supported age and sex prediction, but explained only part of what the brain signals provided. Basic artefact rejection helped, whereas removing more with ICA hurt — [Consensus record](https://consensus.app/papers/details/w:d97881b4-85c6-4253-b142-57843c54701e/?utm_source=claude_desktop)
- Azami et al. 2025 (*Alzheimer's & Dementia*, conference abstract): this is the **Dortmund Vital Study** sample, with 608 healthy participants (376 women) aged 20–70. EEG was recorded with 64 channels for 3 min eyes open and 3 min eyes closed. Age was predicted with an MAE of 2.24 y using EO and EC together, 2.92 y with EC only and 4.14 y with EO only, using 10-fold cross-validation — [Consensus record](https://consensus.app/papers/details/w:1c209b9b-c367-461f-9b49-48ee7d6ad96f/?utm_source=claude_desktop)

### Inferences
- The student's project (keyed random projection and binarization tested against sex and age inference, with EER as the utility measure, on about 600 subjects) has **no direct published precedent for EEG** among the works I could find. Cancellable-EEG papers report EER and security analyses but not soft-biometric leakage after protection. Attribute-suppression papers (NeuroPriv, Meng et al.) report task accuracy, not EER, and they modify the signal or learn adversarial features rather than applying key-based template transforms.
- Large-N evidence suggests that unprotected templates of a 600-subject healthy cohort may leak age much more strongly (MAE of about 2–3 y in Dortmund, from a brain-age regressor rather than templates) than Höller & Uhl's 0.70/0.81 accuracies suggest. The student should expect strong age leakage from band-power templates, and EC may leak more than EO.
- Bomatter et al. imply that part of any measured leakage may come from ECG, EOG or muscle content rather than brain activity. The student should report the preprocessing and artefact handling, and could run a sensitivity check.
- A distance-preserving random projection (Johnson–Lindenstrauss type) should, in theory, keep most of the linear information an attacker needs if the attacker can train on projected templates made with the same key. This is my inference and needs the student's experiment. It is a strong argument for testing a "known-key" attacker, or an attacker who has projected training data.

### Gaps
- I did not open "Investigating Data Protection Mechanisms for EEG Biometric Authentication" (IEEE BigData 2024, DOI 10.1109/bigdata62323.2024.10826073). It might test leakage after protection, so the student should check it.
- I found no published EEG-biometrics EER on LEMON or on the Dortmund Vital Study. A WebSearch for LEMON with EER returned nothing relevant.
- For NeuroPriv, Jaberi et al. and Azami et al., I have no DOI. Their numbers come from abstracts only.

---

## Q3. EEG authentication: typical features, cross-session EER and session gap, EO vs. EC, channels, epoch length, matchers, large-N benchmarks, same-session inflation

### Takeaway
On public single-session data (PhysioNet EEGMMIDB, about 109 subjects), resting-state EEG authentication EERs are often below 1%. **These numbers are inflated**: enrollment and probe come from the same visit. When the probe comes from another day, EER rises to about 5–25%. Höller's own group shows 5.3% EER within one session against 22% across sessions on the same 60 subjects, and the largest multi-session study (Fallahi et al., 345 subjects, 100 unseen at test) found 6.7% at 1 day and 14.3% at 1 year. Typical features are band power or PSD, AR coefficients, connectivity (coherence, PLV, MVAR measures) and, increasingly, deep embeddings matched by Euclidean or cosine distance.

### Cited Findings

**Same-session vs. cross-session (inflation)**
- Höller, Bathke & Uhl 2019 (*IEEE TIFS* 14(2):459–471), on the 60-subject, two-session MVAR design: the best AUC/EER was 98.85/5.34% within a single EEG, 95.51/9.70% when the two sessions were pooled, and **85.34/22% with cross-session cross-validation**. Age, sex and pathology interacted significantly with feature stability (p<.001). The authors criticise most earlier work for ignoring stability (VERIFIED, abstract only) — [Consensus record](https://consensus.app/papers/details/w:439c0240-b66f-40e6-a772-d61d5f5d4a2c/?utm_source=claude_desktop); [Crossref metadata](https://api.crossref.org/works?query.bibliographic=Age+Sex+and+Pathology+Effects+on+Stability+of+Electroencephalographic+Biometric+Features+Based+on+Measures+of+Interaction&rows=2&select=DOI,title,author,container-title,page,volume,issue,issued)
- Höller, Bathke & Uhl 2026 (*IET Biometrics*, art. 5158377): 90 epilepsy-monitoring-unit patients (106 recruited), up to 6 sessions over 3 days, each at least 10 h apart. The tasks were finger tapping, VR and word-pair learning (not rest). EEG had 17 channels at 1024 Hz. Templates used 15 MVAR and PSD features, matched by Pearson correlation, in subject-disjoint 5-fold cross-validation. **With artefacts excluded, mean EER was 6.24–14.49% within session against 21.17–26.27% across sessions.** The best within-session EERs came down to about 0.01%, while cross-session EERs exceeded 30% for the same feature. The authors conclude that within-session cross-validation overestimates performance and that small samples give unreliable results (VERIFIED, full text via query extraction) — [open-access PDF (opinvisindi.is)](https://opinvisindi.is/server/api/core/bitstreams/b27af977-2537-444d-a75c-a8e46ad03015/content)
- Plucińska et al. 2023 (*Sensors*): 29 participants with 20 resting sessions each, plus 23 one-session impostors. Spectral (PSD) features went into a shallow network. Accuracy was 96.7% ± 4.2% with 15 training sessions, and impostors succeeded 3.1% of the time; more than 8 training sessions did not help. The authors warn that evaluating on one session overestimates performance (VERIFIED, abstract) — [DOI 10.3390/s23042057](https://doi.org/10.3390/s23042057)

**Session gap / longitudinal**
- Fallahi, Arias-Cabarcos & Strufe 2026 (*IEEE T-BIOM* 8(3):445–460; arXiv 2501.17866 v3). The dataset is **PEERS**: 345 subjects and 6,007 sessions (about 17 per subject) over about 5 years, recorded with 3 headsets of 128–129 channels mapped to 93. The task was **word memorisation, not rest**. Samples were 1 s.
- Their best pipeline was a ResNet1D trained with a supervised-contrastive loss, matched by Euclidean distance. Training used 230 subjects, validation 15 and testing **100 unseen subjects**, with the first session as enrollment.
- Results: **EER 10.28%** with 1 enrollment and 1 probe sample, 6.22% with 4 probe samples. By gap, EER was 6.7% at 1 day, 7.6% at 7 days, 7.2% in month 2 and 14.3% at 1 year; years 4–5 were unreliable because little data remained. By channels, EER was 13.37% with 14 channels, 16.61% with 7 and 18.18% with 4. Deep embeddings beat PSD and AR features (VERIFIED, full text) — [arXiv HTML v3](https://arxiv.org/html/2501.17866v3); [Crossref](https://api.crossref.org/works?query.bibliographic=Fallahi+Arias-Cabarcos+Strufe+Advancing+Brainwave-Based+Biometrics+Large-Scale+Multi-Session+Evaluation&rows=3&select=DOI,title,author,container-title,page,volume,issue,issued)
- Maiorana, La Rocca & Campisi 2016 (*IEEE TIFS* 11(1):163–175): 50 healthy subjects, 3 resting-state recordings over about 1.5 months. They concluded that a significant level of permanence can be achieved (VERIFIED, abstract; EER values not in the abstract) — [VuFind record with abstract](https://vufind.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c326t-5b5a1145a1c79f58715d1c4e356bfd9076936aafe57dc4bc5f96e8c22cf0c01f3). A secondary report says the recordings used 19 channels, both EC and EO, and a mean gap of 34 days between the first and third recordings (PLAUSIBLE) — [WebSearch summary of a related report](https://dl.gi.de/items/32b42b36-1b7d-49ef-a8b1-102021a1dff0/full)
- Maiorana & Campisi 2018 (*IEEE TIFS* 13(5):1123–1138): 45 subjects, 5–6 sessions over 3 years, 4 elicitation protocols, several EEG features and HMM classifiers, with a per-channel ranking by uniqueness and permanence and countermeasures against ageing (VERIFIED, catalogue abstract summary) — [VuFind record](https://vufind.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c265t-ffc96fb4accee1e5853607e3e3314806d22fdbe0ad7d452fc358f3b3ccde7c5b3). Fallahi et al.'s comparison table credits it with **6.6% ≤ EER ≤ 10.7%** on 5 s probes over up to 36 months, 6 sessions (PLAUSIBLE, secondary) — [arXiv HTML v3, Table X](https://arxiv.org/html/2501.17866v3)
- Fallahi et al.'s Table X also lists the following (all PLAUSIBLE, secondary):
  - Das et al. 2016: 50 subjects, 3 sessions up to 49 days, 30 s probes, EER 10–22%.
  - Wu et al. 2018: 40 subjects, 2 sessions 30 days apart, 6 s, EER 5.75–7.07%.
  - Maiorana 2021: 45 subjects, 5 sessions up to 15 months, 5 s, subject-disjoint, EER 4.8–10.7%.
  - Debie et al. 2021: 54 subjects, 2 sessions on different days, 7.3 s, EER 1.16–1.93%.
  - Chaurasia et al. 2024 (NeuroIDBench): 54 subjects, 2 sessions, 1 s, subject-disjoint, EER 11.99%.
  - Source: [arXiv HTML v3](https://arxiv.org/html/2501.17866v3)
- Fallahi et al. also note that most earlier work relied on single or few sessions with fewer than 55 subjects (VERIFIED, abstract) — [arXiv abs](https://arxiv.org/abs/2501.17866)
- Ozdenizci et al. 2019 (arXiv): adversarial training learns session-invariant person features from half-second epochs, motivated by the session-specific variability that single-session evaluations exploit (VERIFIED, abstract) — [arXiv 1903.11673](https://arxiv.org/abs/1903.11673)
- Zhang et al. 2021 (*Brain Sciences*): resting EEG functional connectivity, 6 recordings over 6 months, identification accuracy above 90%, stable after 6 months, driven mainly by frontal connectivity (VERIFIED, abstract) — [DOI 10.3390/brainsci11101266](https://doi.org/10.3390/brainsci11101266)
- Näpflin et al. 2007 (*Clin. Neurophysiol.*): resting EEG spectra in 55 healthy adults were stable within individuals over more than a year (VERIFIED, truncated abstract) — [DOI 10.1016/j.clinph.2007.07.022](https://doi.org/10.1016/j.clinph.2007.07.022)

**Public benchmarks and large-N datasets**
- M3CV (Huang et al. 2022, *NeuroImage*): 106 subjects, 95 of them with 2 sessions on different days, 6 paradigms including resting state, about 120,000 epochs. It was released as a biometric competition with identification and verification tasks. The authors note that most earlier studies used fewer than 50 subjects (VERIFIED, abstract) — [DOI 10.1016/j.neuroimage.2022.119666](https://doi.org/10.1016/j.neuroimage.2022.119666)
- NeuroIDBench (Chaurasia et al. 2024, *J. Inf. Sec. Appl.*, 10.1016/j.jisa.2024.103832): an open-source benchmarking framework for brainwave authentication. A search snippet reports a 37.6% relative EER reduction for some setting (PLAUSIBLE, snippet only) — [arXiv 2402.08656](https://arxiv.org/abs/2402.08656)
- PhysioNet EEGMMIDB (109 subjects, 1-min EO and EC baselines, one visit) is the most common resting-state benchmark (dataset details PLAUSIBLE, from multiple abstracts):
  - La Rocca et al. 2014 (*IEEE TBME*): on N=108 resting EC and EO, spectral-coherence connectivity gave **100% identification** in both EC and EO with frontal connections, against 97.5% (EC) and 96.26% (EO) for parieto-occipital or centro-parietal power spectra (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:7e2343a6-56cd-4b59-a0cd-417ae302e503/?utm_source=claude_desktop)
  - Fan et al. 2021 (*Comput. Intell. Neurosci.*): a CNN with data augmentation on 109 subjects reached **EER 0.18%** and 99.32% accuracy with 14 channels and 0.5 s windows (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:02ddba39-155a-447b-b90f-b6ad24f6b5e0/?utm_source=claude_desktop)
  - Monsy & Vinod 2020 (*IET Biometrics*): a frequency-weighted power feature with a correlation classifier reached **EER 0.0039 (0.39%)** on PhysioNet EC with 20 electrodes (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:58942740-9d48-4399-ac05-3ba469542c7a/?utm_source=claude_desktop)
  - Vaezi et al. 2026 (*iScience*): beta- and gamma-band synchronisation modes reached 100% identification and **0% EER** on the 109-subject dataset (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:c7b05f24-dbe8-4a16-a782-d9b7c0353413/?utm_source=claude_desktop)
  - Fraschini et al. 2015 (*IEEE SPL*): eigenvector centrality of resting networks reportedly gave EER 0.044 on 109 subjects (PLAUSIBLE, WebSearch snippet only) — [WebSearch result list](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6589242/)

**Features (VERIFIED, abstracts or full text as cited)**
- Band power and PSD: Matovu & Serwadda 2016; Höller & Uhl 2018; PSD and AR baselines in Fallahi et al. 2026; Plucińska et al. 2023.
- AR / MVAR coefficients and MVAR-derived connectivity: Höller & Uhl 2018 and Höller et al. 2019 and 2026.
- Coherence and other connectivity: La Rocca et al. 2014; Valizadeh et al. 2019, *NeuroImage*, identification accuracy 0.98–1 across functional connectivity metrics, with volume-conducted (instantaneous) metrics scoring higher than lagged ones — [Consensus record](https://consensus.app/papers/details/w:aeb22277-7250-4782-ace2-9ba91d78c7bf/?utm_source=claude_desktop); Fraschini et al. 2019, *Pattern Recognit. Lett.*, compares connectivity metrics by EER and warns that spurious connectivity and frequency content may drive the identification — [Consensus record](https://consensus.app/papers/details/w:1fbce0c7-2b40-475f-bfdc-951f551ca1d0/?utm_source=claude_desktop)
- Aperiodic 1/f slope and offset: Demuru et al. 2020 found these subject-specific, consistent across EO and EC, and better than canonical bands — [Consensus record](https://consensus.app/papers/details/w:fd63e3c8-5a1d-4be3-aeb3-6c5195b6793a/?utm_source=claude_desktop)
- Graph CNNs on connectivity: Wang et al. 2019 (*IEEE TIFS*) found these robust across EO, EC and four tasks — [Consensus record](https://consensus.app/papers/details/w:d898c795-8e8b-4023-84d3-5af15ec3404a/?utm_source=claude_desktop)
- Deep or contrastive embeddings: Fallahi et al. 2026 (ResNet1D with SupCon); Bidgoly et al. 2022; BrainNet (Siamese networks, Fallahi et al., PerCom 2023, DOI 10.1109/percom56429.2023.10099367; metadata only, PLAUSIBLE) — [Crossref](https://api.crossref.org/works?query.bibliographic=Fallahi+Arias-Cabarcos+Strufe+Advancing+Brainwave-Based+Biometrics+Large-Scale+Multi-Session+Evaluation&rows=3&select=DOI,title,author,container-title,page,volume,issue,issued)
- Transformer embeddings: Gharleghi et al. 2025 (ICFSP) used transformer embeddings with distance-based matching and threshold tuning across sessions and datasets, reaching above 80% accuracy (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:50b1c867-d503-4b5d-ba6c-05c4256759d8/?utm_source=claude_desktop)

**Matchers**
- Euclidean (selected), cosine and Manhattan distances and shallow classifiers were compared in Fallahi et al. 2026 (VERIFIED) — [arXiv HTML v3](https://arxiv.org/html/2501.17866v3)
- Pearson correlation between template vectors in Höller et al. 2026 (VERIFIED) — [PDF](https://opinvisindi.is/server/api/core/bitstreams/b27af977-2537-444d-a75c-a8e46ad03015/content)
- Correlation classifier in Monsy & Vinod 2020; HMMs in Maiorana & Campisi 2018; random forest and naive Bayes in Matovu & Serwadda 2016; SVM with AdaBoost in TajDini et al. 2023 (50 volunteers, task-based, EER 0.52%) (VERIFIED, abstracts) — [TajDini Consensus record](https://consensus.app/papers/details/w:16f141f9-5adc-4ecd-b87c-b70d2370a350/?utm_source=claude_desktop)

**Eyes open vs. eyes closed**
- La Rocca et al. 2014: connectivity features were equally perfect in EO and EC, while spectral features did slightly better in EC (97.5% vs 96.26%) (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:7e2343a6-56cd-4b59-a0cd-417ae302e503/?utm_source=claude_desktop)
- Demuru et al. 2020: aperiodic features were consistent across EO and EC (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:fd63e3c8-5a1d-4be3-aeb3-6c5195b6793a/?utm_source=claude_desktop)
- In the Dortmund data, EC carried more age information than EO (MAE 2.92 vs 4.14 y), and combining both did best (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:1c209b9b-c367-461f-9b49-48ee7d6ad96f/?utm_source=claude_desktop)

**Epoch length (as reported)**
- 0.5 s (Fan et al. 2021); 1 s (Fallahi et al. 2026; Chaurasia et al. 2024); 5 s (Maiorana et al. 2018 and 2021, PLAUSIBLE); 6–7.3 s (Wu 2018, Debie 2021, PLAUSIBLE); 20.5 s epochs averaged over 3 epochs into templates (Höller & Uhl 2018, VERIFIED); 30 s (Das 2016, PLAUSIBLE).

### Inferences
- The student should label their EER by protocol. "Same recording split into enrollment and probe" is within-session. "Enrollment EO, probe EC from the same visit" is cross-condition but still the same visit. Only a probe from another day counts as cross-session. A within-session EER below about 2% on Dortmund or LEMON compares with the PhysioNet-style results (0–1.5%), not with the cross-session numbers of 5–22%.
- The fairest published comparators for a resting-state, subject-disjoint, large-N EER are:
  - Höller et al. 2019: within-session 5.34% against cross-session 22% (same paradigm family as Höller & Uhl).
  - Fallahi et al. 2026: 10.28% at 1 s with unseen test subjects, though it is task EEG.
  - Maiorana's multi-session resting-state results: about 5–11% (secondary).
- Because template protection (random projection or binarization) usually costs some EER, the student should report the unprotected and protected EER under the same protocol. PolyCosGraph and Wang et al. 2022 claim no loss, but on single-session PhysioNet data (inference: dataset assumed, not verified for Wang et al. 2022).
- Epoch length and averaging change EER strongly (1 s vs 4 averaged probes: 10.28% vs 6.22% in Fallahi et al.), so the student should state the epoch length and the number of epochs averaged per template.

### Gaps
- I could not open the full texts of Maiorana 2016 and 2018 (IEEE paywall; the doi.org scrape failed). Their EER values in the table are secondary.
- I did not verify which public database Wang et al. 2022 (8.58% EER) used, nor which data Bidgoly et al. 2022 used.
- I found no EEG authentication results on LEMON or Dortmund to compare with directly.
- I did not verify the PEERS dataset paper itself.

---

## Q4. Comparison table of published authentication results, with their conditions

### Takeaway
Use this table to place the student's Dortmund and LEMON EER. Most values below 2% come from single-session or within-session protocols. Cross-session values cluster at about 5–25%.

### Cited Findings

Abbreviations: subj = subjects; sess = sessions; ch = channels; EC/EO = eyes closed/open; xval = cross-validation; disj = test subjects unseen in training; V/P = VERIFIED/PLAUSIBLE.

| Paper | Dataset | N subj | Sessions and gap | Condition | Ch | Epoch | Features | Matcher | EER (or acc.) | Label |
|---|---|---|---|---|---|---|---|---|---|---|
| Höller, Bathke & Uhl 2019, IEEE TIFS — [src](https://consensus.app/papers/details/w:439c0240-b66f-40e6-a772-d61d5f5d4a2c/?utm_source=claude_desktop) | Salzburg clinical (HC + MCI/SCC + TLE), apparently the same cohort as Höller & Uhl 2018 | 60 | 2 sess, 2 weeks | Rest EC | 27 (inferred from 2018 cohort) | 20.5 s epochs (inferred from 2018 cohort) | MVAR, PSD and 14 MVAR measures with wrapper selection | Score-based ROC (abstract) | **5.34% single session; 9.70% pooled; 22% cross-session** (AUC 98.85/95.51/85.34) | V (abstract) |
| Höller, Bathke & Uhl 2026, IET Biometrics — [src](https://opinvisindi.is/server/api/core/bitstreams/b27af977-2537-444d-a75c-a8e46ad03015/content) | Epilepsy monitoring unit, Salzburg | 90 | Up to 6 sess over 3 days (≥10 h apart) | Tasks (finger tapping, VR, word pairs) | 17 | Trial-averaged templates (event-locked) | 15 MVAR/PSD measures | Pearson correlation; subject-disjoint 5-fold | Mean within 6.24–14.49% vs **cross 21.17–26.27%** (artefacts excluded) | V (full text) |
| Fallahi et al. 2026, IEEE T-BIOM — [src](https://arxiv.org/html/2501.17866v3) | PEERS (public) | 345 (100 test, disj) | ~17 sess per subject, up to 66 months | Word-memorisation task | 93 (also 14/7/4) | 1 s | ResNet1D with SupCon (also PSD, AR) | Euclidean | **10.28%** (1 probe); 6.22% (4 probes); 6.7% at 1 day, 14.3% at 1 year | V (full text) |
| Maiorana & Campisi 2018, IEEE TIFS — [src](https://arxiv.org/html/2501.17866v3) | Roma Tre (private) | 45 | 6 sess, up to 36 months | 4 protocols incl. rest (P) | n/r | 5 s | Several features | HMM | 6.6–10.7% | N and sessions V (abstract); EER P |
| Maiorana 2021 (per Fallahi Table X) — [src](https://arxiv.org/html/2501.17866v3) | Roma Tre | 45 | 5 sess, up to 15 months | n/r | n/r | 5 s | Deep | Subject-disjoint | 4.8–10.7% | P |
| Maiorana, La Rocca & Campisi 2016, IEEE TIFS — [src](https://vufind.katalog.k.utb.cz/SummonRecord/FETCH-LOGICAL-c326t-5b5a1145a1c79f58715d1c4e356bfd9076936aafe57dc4bc5f96e8c22cf0c01f3) | Roma Tre | 50 | 3 sess, ~1.5 months | Rest (EC and EO, P) | 19 (P) | n/r | Several | Several | Not in abstract | V (abstract) |
| Das et al. 2016 (per Fallahi) — [src](https://arxiv.org/html/2501.17866v3) | Private | 50 | 3 sess, up to 49 days | n/r | n/r | 30 s | n/r | n/r | 10–22% | P |
| Wu et al. 2018 (per Fallahi) — [src](https://arxiv.org/html/2501.17866v3) | Private | 40 | 2 sess, 30 days | n/r | n/r | 6 s | n/r | n/r | 5.75–7.07% | P |
| Debie et al. 2021 (per Fallahi) — [src](https://arxiv.org/html/2501.17866v3) | Public | 54 | 2 sess, different days | n/r | n/r | 7.3 s | n/r | n/r | 1.16–1.93% | P |
| Chaurasia et al. 2024, NeuroIDBench (per Fallahi) — [src](https://arxiv.org/html/2501.17866v3) | Public | 54 | 2 sess | n/r | n/r | 1 s | Deep | Subject-disjoint | 11.99% | P |
| Plucińska et al. 2023, Sensors — [src](https://doi.org/10.3390/s23042057) | Own | 29 (+23 impostors) | 20 sess each | Rest | n/r | n/r | PSD | Shallow NN | 96.7% accuracy; 3.1% impostor success | V (abstract) |
| Matovu & Serwadda 2016, BTAS — [src](https://nru.uncst.go.ug/bitstreams/a49ef913-e8b6-4579-b723-c820474f4641/download) | UCI alcoholism EEG | 50 (of 122) | Single session (P) | Picture-matching ERP task | 6 (and 1) | n/r | α/β PSD statistics | RF, NB | HTER 0.155 (RF) | V (full text, extracted) |
| La Rocca et al. 2014, IEEE TBME — [src](https://consensus.app/papers/details/w:7e2343a6-56cd-4b59-a0cd-417ae302e503/?utm_source=claude_desktop) | PhysioNet (P) | 108 | **Single session** | Rest EC and EO | n/r | n/r | Spectral coherence | Identification | 100% identification accuracy | V (abstract) |
| Fan et al. 2021, CIN — [src](https://consensus.app/papers/details/w:02ddba39-155a-447b-b90f-b6ad24f6b5e0/?utm_source=claude_desktop) | PhysioNet | 109 | **Single session** | Rest | 14 | 0.5 s | CNN with augmentation | CNN | **0.18%** (99.32% acc.) | V (abstract) |
| Monsy & Vinod 2020, IET Biometrics — [src](https://consensus.app/papers/details/w:58942740-9d48-4399-ac05-3ba469542c7a/?utm_source=claude_desktop) | PhysioNet + 16 lab subjects | 109 + 16 | **Single session** (P) | Rest EC | 20 | n/r | Frequency-weighted power | Correlation | **0.39%** | V (abstract) |
| Wang, Wang & Hu 2022, IEEE TIFS (protected) — [src](https://arxiv.org/abs/2203.16730) | "Public database" (PhysioNet? unverified) | n/r | n/r | Protocol fusion | n/r | n/r | Graph features with a non-invertible transform | Template matching | **8.58%** (same as unprotected) | V (abstract) |
| PolyCosGraph 2022, IEEE TDSC (protected) — [src](https://consensus.app/papers/details/w:e2eb2947-e306-40d7-a471-ea216b3528ba/?utm_source=claude_desktop) | n/r | n/r | n/r | Rest / motor imagery / movie | n/r | n/r | Graph features with polynomial-cosine transform | Custom | **1.49% rest**; 0.68% MI; 0.46% movie | V (abstract) |
| Bidgoly et al. 2022, Sci Rep — [src](https://consensus.app/papers/details/w:964a0b3e-ae21-4dbb-ab9f-22545820ab57/?utm_source=claude_desktop) | n/r (PhysioNet? unverified) | n/r | n/r | n/r | 3 (Oz, T7, Cz) | n/r | Deep "fingerprint" | Subject-disjoint (unseen users) | ~98% accuracy | V (abstract) |
| Vaezi et al. 2026, iScience — [src](https://consensus.app/papers/details/w:c7b05f24-dbe8-4a16-a782-d9b7c0353413/?utm_source=claude_desktop) | Public, 109 subjects | 109 | Single session (P) | Rest EO and EC | n/r | Duration-dependent | β/γ synchronisation modes | Parameter-free | **0%** | V (abstract) |

(n/r = not reported in the source I opened.)

**Per-paper literature map: how to use each paper**

| Paper | One-sentence finding (paraphrased) | Use as |
|---|---|---|
| Höller & Uhl 2018 | With 60 mostly clinical participants, unprotected MVAR and PSD templates predicted sex (≤0.70), age group (≤0.81–0.84), epilepsy (≤0.86) and CNS medication (≤0.82) above chance. | Introduction (motivation), Related Work (first EEG template-privacy study at ACM IH&MMSec); **caution** about raw-accuracy chance levels, max-over-configurations selection and small N |
| Matovu & Serwadda 2016 | PSD-statistic templates from an authentication system also revealed alcoholism (HTER about 0.245). | Related Work (earliest template-leakage precedent) |
| Höller et al. 2019 (TIFS) | On the same kind of 60-subject data, EER rose from 5.3% within a session to 22% across sessions, and stability depended on age, sex and pathology. | **Baseline** (cross-session EER); **caution** (same-session inflation); Methodology (report demographics) |
| Höller et al. 2026 (IET Biometrics) | In 90 patients, within-session cross-validation EERs fell close to 0 while cross-session EERs stayed around 21–26%, and artefact handling helped frequency features. | **Caution** for evaluation protocol; Methodology (artefacts) |
| Fallahi et al. 2026 (T-BIOM) | In 345 subjects, deep embeddings with Euclidean matching gave 10.3% EER for unseen users, rising from 6.7% (1 day) to 14.3% (1 year); fewer channels cost a few EER points. | **Baseline** (large-N, subject-disjoint); Results comparison |
| Maiorana et al. 2016 / Maiorana & Campisi 2018 | Resting and task EEG traits keep useful permanence over 1.5 months and up to 3 years, though ageing degrades them. | Related Work (permanence); Results comparison (secondary EERs) |
| La Rocca et al. 2014; Fan et al. 2021; Monsy & Vinod 2020; Vaezi et al. 2026 | Single-session PhysioNet resting EEG gives near-perfect identification and EER ≤0.4%. | **Caution** (inflated upper bound); Related Work (features: coherence, CNN, band power) |
| Wang et al. 2022 (TIFS); PolyCosGraph 2022 | Cancellable transforms of EEG graph features kept EER unchanged (8.58%; 1.49% at rest) but did not test attribute leakage. | **Method** (comparable cancellable designs); gap statement |
| NeuroPriv 2026; Meng et al. 2023/2024 | Learned or perturbation-based defences cut gender, age and identity inference sharply while keeping task utility. | Related Work (attribute suppression); design of a leakage-vs-utility evaluation |
| van Putten 2018; Khayretdinova 2023; Engemann 2022; Azami 2025; Bomatter 2024 | Sex (80–85%) and age (R² 0.6–0.9; MAE about 2–6 y) are decodable from resting EEG at large N, partly through peripheral artefacts. | Introduction (threat realism); **caution** (artefacts); Azami for Dortmund dataset facts |

### Inferences
- When comparing, give each EER with three tags: (a) within- vs. cross-session, (b) subject-disjoint training or not, (c) probe length and averaging.
- A Dortmund or LEMON resting-state EER that is within-session or cross-condition sits between the PhysioNet group (≤1.5%) and the cross-session group (5–25%), depending on the protocol.

### Gaps
- Channel counts and epoch lengths are missing for several entries, because I read abstracts only.
- The PhysioNet details (single visit, 64 channels, 1-min EO and EC baselines) come from multiple abstracts and from memory, not from the dataset paper, so they are PLAUSIBLE.

---

## Q5. Seminal and recent surveys (verified)

### Takeaway
The two requested surveys exist and their metadata are verified: Campisi & La Rocca 2014 (*IEEE TIFS* 9(5):782–800) and Gui et al. 2019 (*ACM Computing Surveys* 51(6):1–38). Useful additional surveys are Yang et al. 2017 (*IEEE THMS*), Chan et al. 2018 (*Front. Neuroinform.*), Fidas et al. 2023 (*IEEE Access*) and de Ataide et al. 2026 (*Sensors*).

### Cited Findings
- Campisi & La Rocca 2014, *IEEE TIFS* 9(5):782–800, DOI 10.1109/TIFS.2014.2308640. A critical review of EEG-based recognition covering uniqueness, permanence, elicitation protocols and acquisition invasiveness, together with the claimed advantages (privacy compliance, spoofing resistance, continuous identification, liveness, universality) (VERIFIED, abstract and Scholar Sidekick metadata) — [Consensus record](https://consensus.app/papers/details/w:bac4497a-2acb-44ad-9180-91254364328d/?utm_source=claude_desktop)
- Gui, Ruiz-Blondet, Laszlo & Jin 2019, *ACM Comput. Surv.* 51(6):1–38, DOI 10.1145/3230632. A survey of acquisition, public databases, features and classifiers, with open problems in security, permanence and stability (VERIFIED, abstract and metadata) — [Consensus record](https://consensus.app/papers/details/w:8051290e-84a9-47bb-950e-f6fac869c6bc/?utm_source=claude_desktop)
- Yang et al. 2017, *IEEE Trans. Human-Machine Systems*. A usability-focused survey with a scoring framework, suggested for extension to ageing effects (VERIFIED, abstract; DOI not retrieved) — [Consensus record](https://consensus.app/papers/details/w:26007583-0458-4ca8-99ad-38ee7377c66d/?utm_source=claude_desktop)
- Chan et al. 2018, *Front. Neuroinform.*, DOI 10.3389/fninf.2018.00066. Reviews barriers to deployment such as temporal stability, physiological and psychological changes, protocol design and evaluation (VERIFIED, abstract) — [DOI](https://doi.org/10.3389/fninf.2018.00066)
- Fidas et al. 2023, *IEEE Access*. Reviews 108 EEG user-authentication experiments, including privacy aspects (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:f0b76a0a-96e9-4b25-92aa-85b923cf05cc/?utm_source=claude_desktop)
- Zhang et al. 2021, *Comput. Intell. Neurosci.* Reviews EEG authentication and EEG biometric cryptosystems (VERIFIED, abstract) — [Consensus record](https://consensus.app/papers/details/w:120490fd-c2df-41eb-a025-aadb92f7c19c/?utm_source=claude_desktop)
- de Ataide et al. 2026, *Sensors* (DOI 10.3390/s26134045). A comprehensive survey that notes most studies use young, healthy participants (usually under 30) while older adults show more intra-subject variability (VERIFIED, abstract and passage) — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13363992/)
- A 2020 *Computers & Security* survey (DOI 10.1016/j.cose.2020.101788) cites Höller & Uhl and is highly cited (216). I only saw its OpenAlex metadata (PLAUSIBLE) — [OpenAlex citing list](https://api.openalex.org/works?filter=cites:W2809578161&per-page=50&select=id,doi,title,publication_year,primary_location,cited_by_count)

### Inferences
- Cite Campisi & La Rocca 2014 and Gui et al. 2019 as the seminal surveys in the Introduction. Cite de Ataide et al. 2026 or Fidas et al. 2023 for recent coverage. The age-bias remark in de Ataide et al. supports using a cohort with a wide age range, such as Dortmund (20–70 y).

### Gaps
- I did not retrieve the DOI of Yang et al. 2017, and I did not open the full texts of the surveys.

---

## Verified references (Scholar Sidekick: exportCitation → auditBibliography → formatCitation)

Audit summary: 12 entries, 12 **matched** (high confidence), 0 mismatch, 0 ambiguous, 0 not found, 0 retracted, and no corrections or expressions of concern. BibTeX fields come from the Scholar Sidekick export, checked against Crossref. I adjusted entry types (inproceedings) and cite keys.

### holler2018eeg — tags: seminal; core
```bibtex
@inproceedings{holler2018eeg,
  author    = {H{\"o}ller, Yvonne and Uhl, Andreas},
  title     = {Do {EEG}-Biometric Templates Threaten User Privacy?},
  booktitle = {Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (IH\&MMSec '18)},
  address   = {Innsbruck, Austria},
  publisher = {ACM},
  year      = {2018},
  pages     = {31--42},
  doi       = {10.1145/3206004.3206006}
}
```
- IEEE: Y. Höller, A. Uhl, "Do EEG-Biometric Templates Threaten User Privacy?", Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security, pp. 31–42, 2018. doi: 10.1145/3206004.3206006.
- ACM: Yvonne Höller and Andreas Uhl. 2018. Do EEG-Biometric Templates Threaten User Privacy? Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (2018), 31–42. https://doi.org/10.1145/3206004.3206006
- Verdict: matched (high); not retracted.
- Takeaway: Unprotected MVAR and PSD templates of 60 participants allowed above-chance inference of sex, age group, epilepsy and CNS medication.
- Supports: Introduction; Related Work.

### holler2019age — tags: seminal; baseline
```bibtex
@article{holler2019age,
  author  = {H{\"o}ller, Yvonne and Bathke, Arne C. and Uhl, Andreas},
  title   = {Age, Sex, and Pathology Effects on Stability of Electroencephalographic Biometric Features Based on Measures of Interaction},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2019},
  volume  = {14},
  number  = {2},
  pages   = {459--471},
  doi     = {10.1109/TIFS.2018.2854728}
}
```
- IEEE: Y. Holler, A. C. Bathke, A. Uhl, "Age, Sex, and Pathology Effects on Stability of Electroencephalographic Biometric Features Based on Measures of Interaction", IEEE Trans.Inform.Forensic Secur., vol. 14, no. 2, pp. 459–471, 2019. doi: 10.1109/TIFS.2018.2854728.
- ACM: Yvonne Holler, Arne C. Bathke, and Andreas Uhl. 2019. Age, Sex, and Pathology Effects on Stability of Electroencephalographic Biometric Features Based on Measures of Interaction. IEEE Trans.Inform.Forensic Secur. 14, 2 (2019), 459–471. https://doi.org/10.1109/TIFS.2018.2854728
- Verdict: matched (high); not retracted. Note: Crossref spells the name "Holler" without the umlaut; the early-access version is dated 2018 in some indexes.
- Takeaway: EER rises from 5.34% (single session) to 22% (cross-session), and age, sex and pathology affect feature stability.
- Supports: Results comparison; Methodology.

### holler2026stability — tags: recent (2022+)
```bibtex
@article{holler2026stability,
  author  = {H{\"o}ller, Yvonne and Bathke, Arne C. and Uhl, Andreas},
  title   = {Stability of {EEG}-Biometrics: The Role of Artifacts in Within vs. Cross Session Authentication},
  journal = {IET Biometrics},
  year    = {2026},
  volume  = {2026},
  number  = {1},
  pages   = {5158377},
  note    = {Article number 5158377},
  doi     = {10.1049/bme2/5158377}
}
```
- IEEE: Y. Höller, A. C. Bathke, A. Uhl, "Stability of EEG‐Biometrics: The Role of Artifacts in Within vs. Cross Session Authentication", IET Biometrics, vol. 2026, no. 1, 2026. doi: 10.1049/bme2/5158377.
- ACM: Yvonne Höller, Arne C. Bathke, and Andreas Uhl. 2026. Stability of EEG‐Biometrics: The Role of Artifacts in Within vs. Cross Session Authentication. IET Biometrics 2026, 1 (2026). https://doi.org/10.1049/bme2/5158377
- Verdict: matched (high); not retracted.
- Takeaway: Within-session cross-validation drastically overestimates EEG authentication performance compared with cross-session evaluation, and artefact exclusion tends to lower EER for frequency features.
- Supports: Methodology; Results comparison.

### matovu2016substance — tags: seminal
```bibtex
@inproceedings{matovu2016substance,
  author    = {Matovu, Richard and Serwadda, Abdul},
  title     = {Your Substance Abuse Disorder is an Open Secret! Gleaning Sensitive Personal Information from Templates in an {EEG}-based Authentication System},
  booktitle = {2016 IEEE 8th International Conference on Biometrics Theory, Applications and Systems (BTAS)},
  year      = {2016},
  pages     = {1--7},
  doi       = {10.1109/BTAS.2016.7791210}
}
```
- IEEE: R. Matovu, A. Serwadda, "Your substance abuse disorder is an open secret! Gleaning sensitive personal information from templates in an EEG-based authentication system", 2016 IEEE 8th International Conference on Biometrics Theory, Applications and Systems (BTAS), pp. 1–7, 2016. doi: 10.1109/BTAS.2016.7791210.
- ACM: Richard Matovu and Abdul Serwadda. 2016. Your substance abuse disorder is an open secret! Gleaning sensitive personal information from templates in an EEG-based authentication system. 2016 IEEE 8th International Conference on Biometrics Theory, Applications and Systems (BTAS) (2016), 1–7. https://doi.org/10.1109/BTAS.2016.7791210
- Verdict: matched (high); not retracted.
- Takeaway: Templates designed only for authentication also revealed alcoholism in a 50-subject public dataset.
- Supports: Related Work.

### campisi2014brain — tags: seminal; survey
```bibtex
@article{campisi2014brain,
  author  = {Campisi, Patrizio and La Rocca, Daria},
  title   = {Brain Waves for Automatic Biometric-Based User Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2014},
  volume  = {9},
  number  = {5},
  pages   = {782--800},
  doi     = {10.1109/TIFS.2014.2308640}
}
```
- IEEE: P. Campisi, D. La Rocca, "Brain waves for automatic biometric-based user recognition", IEEE Trans.Inform.Forensic Secur., vol. 9, no. 5, pp. 782–800, 2014. doi: 10.1109/TIFS.2014.2308640.
- ACM: Patrizio Campisi and Daria La Rocca. 2014. Brain waves for automatic biometric-based user recognition. IEEE Trans.Inform.Forensic Secur. 9, 5 (2014), 782–800. https://doi.org/10.1109/TIFS.2014.2308640
- Verdict: matched (high); not retracted.
- Takeaway: A foundational critical review of EEG biometrics covering its advantages and open problems (uniqueness, permanence, protocols).
- Supports: Introduction; Related Work.

### gui2019survey — tags: seminal; survey
```bibtex
@article{gui2019survey,
  author  = {Gui, Qiong and Ruiz-Blondet, Maria V. and Laszlo, Sarah and Jin, Zhanpeng},
  title   = {A Survey on Brain Biometrics},
  journal = {ACM Computing Surveys},
  year    = {2019},
  volume  = {51},
  number  = {6},
  pages   = {1--38},
  doi     = {10.1145/3230632}
}
```
- IEEE: Q. Gui, M. V. Ruiz-Blondet, S. Laszlo, Z. Jin, "A Survey on Brain Biometrics", ACM Comput. Surv., vol. 51, no. 6, pp. 1–38, 2019. doi: 10.1145/3230632.
- ACM: Qiong Gui, Maria V. Ruiz-Blondet, Sarah Laszlo, and Zhanpeng Jin. 2019. A Survey on Brain Biometrics. ACM Comput. Surv. 51, 6 (2019), 1–38. https://doi.org/10.1145/3230632
- Verdict: matched (high); not retracted.
- Takeaway: A broad survey of acquisition, databases, features and classifiers, naming security and permanence as open problems.
- Supports: Introduction; Related Work.

### maiorana2016permanence — tags: seminal
```bibtex
@article{maiorana2016permanence,
  author  = {Maiorana, Emanuele and La Rocca, Daria and Campisi, Patrizio},
  title   = {On the Permanence of {EEG} Signals for Biometric Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2016},
  volume  = {11},
  number  = {1},
  pages   = {163--175},
  doi     = {10.1109/TIFS.2015.2481870}
}
```
- IEEE: E. Maiorana, D. La Rocca, P. Campisi, "On the Permanence of EEG Signals for Biometric Recognition", IEEE Trans.Inform.Forensic Secur., vol. 11, no. 1, pp. 163–175, 2016. doi: 10.1109/TIFS.2015.2481870.
- ACM: Emanuele Maiorana, Daria La Rocca, and Patrizio Campisi. 2016. On the Permanence of EEG Signals for Biometric Recognition. IEEE Trans.Inform.Forensic Secur. 11, 1 (2016), 163–175. https://doi.org/10.1109/TIFS.2015.2481870
- Verdict: matched (high); not retracted.
- Takeaway: Resting-state EEG from 50 subjects over 3 sessions in about 1.5 months kept a significant level of permanence.
- Supports: Related Work; Results comparison.

### maiorana2018longitudinal — tags: seminal
```bibtex
@article{maiorana2018longitudinal,
  author  = {Maiorana, Emanuele and Campisi, Patrizio},
  title   = {Longitudinal Evaluation of {EEG}-Based Biometric Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2018},
  volume  = {13},
  number  = {5},
  pages   = {1123--1138},
  doi     = {10.1109/TIFS.2017.2778010}
}
```
- IEEE: E. Maiorana, P. Campisi, "Longitudinal Evaluation of EEG-Based Biometric Recognition", IEEE Trans.Inform.Forensic Secur., vol. 13, no. 5, pp. 1123–1138, 2018. doi: 10.1109/TIFS.2017.2778010.
- ACM: Emanuele Maiorana and Patrizio Campisi. 2018. Longitudinal Evaluation of EEG-Based Biometric Recognition. IEEE Trans.Inform.Forensic Secur. 13, 5 (2018), 1123–1138. https://doi.org/10.1109/TIFS.2017.2778010
- Verdict: matched (high); not retracted.
- Takeaway: In 45 subjects over 5–6 sessions spanning 3 years, recognition degraded with ageing but stayed usable (EER about 6.6–10.7%, per a secondary source).
- Supports: Related Work; Results comparison.

### fallahi2026advancing — tags: recent (2022+); baseline
```bibtex
@article{fallahi2026advancing,
  author  = {Fallahi, Matin and Arias-Cabarcos, Patricia and Strufe, Thorsten},
  title   = {Advancing Brainwave-Based Biometrics: A Large-Scale, Multi-Session Evaluation},
  journal = {IEEE Transactions on Biometrics, Behavior, and Identity Science},
  year    = {2026},
  volume  = {8},
  number  = {3},
  pages   = {445--460},
  doi     = {10.1109/TBIOM.2026.3666044}
}
```
- IEEE: M. Fallahi, P. Arias Cabarcos, T. Strufe, "Advancing Brainwave-Based Biometrics: A Large-Scale, Multi-Session Evaluation", IEEE Trans. Biom. Behav. Identity Sci., vol. 8, no. 3, pp. 445–460, 2026. doi: 10.1109/TBIOM.2026.3666044.
- ACM: Matin Fallahi, Patricia Arias Cabarcos, and Thorsten Strufe. 2026. Advancing Brainwave-Based Biometrics: A Large-Scale, Multi-Session Evaluation. IEEE Trans. Biom. Behav. Identity Sci. 8, 3 (2026), 445–460. https://doi.org/10.1109/TBIOM.2026.3666044
- Verdict: matched (high); not retracted. Note: Crossref and the IEEE string give "Arias Cabarcos" without a hyphen; arXiv uses "Arias-Cabarcos". Numbers above come from arXiv v3; check them against the published version.
- Takeaway: The largest multi-session study (345 subjects, 100 unseen at test) reports 10.3% EER, rising from 6.7% at 1 day to 14.3% at 1 year.
- Supports: Results comparison; Related Work.

### wang2022cancellable — tags: recent (2022+); method
```bibtex
@article{wang2022cancellable,
  author  = {Wang, Min and Wang, Song and Hu, Jiankun},
  title   = {Cancellable Template Design for Privacy-Preserving {EEG} Biometric Authentication Systems},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2022},
  volume  = {17},
  pages   = {3350--3364},
  doi     = {10.1109/TIFS.2022.3204222}
}
```
- IEEE: M. Wang, S. Wang, J. Hu, "Cancellable Template Design for Privacy-Preserving EEG Biometric Authentication Systems", IEEE Trans.Inform.Forensic Secur., vol. 17, pp. 3350–3364, 2022. doi: 10.1109/TIFS.2022.3204222.
- ACM: Min Wang, Song Wang, and Jiankun Hu. 2022. Cancellable Template Design for Privacy-Preserving EEG Biometric Authentication Systems. IEEE Trans.Inform.Forensic Secur. 17, (2022), 3350–3364. https://doi.org/10.1109/TIFS.2022.3204222
- Verdict: matched (high); not retracted.
- Takeaway: A non-invertible, revocable transform of EEG graph features keeps EER (8.58%) unchanged, but the paper does not measure soft-biometric leakage.
- Supports: Related Work; Methodology (protected-template comparison).

### larocca2014human — tags: seminal
```bibtex
@article{larocca2014human,
  author  = {La Rocca, Daria and Campisi, Patrizio and Vegso, Balazs and Cserti, Peter and Kozmann, Gyorgy and Babiloni, Fabio and De Vico Fallani, Fabrizio},
  title   = {Human Brain Distinctiveness Based on {EEG} Spectral Coherence Connectivity},
  journal = {IEEE Transactions on Biomedical Engineering},
  year    = {2014},
  volume  = {61},
  number  = {9},
  pages   = {2406--2412},
  doi     = {10.1109/TBME.2014.2317881}
}
```
- IEEE: D. L. Rocca, et al., "Human Brain Distinctiveness Based on EEG Spectral Coherence Connectivity", IEEE Trans. Biomed. Eng., vol. 61, no. 9, pp. 2406–2412, 2014. doi: 10.1109/TBME.2014.2317881. (Formatter quirk: correct the surname to "D. La Rocca".)
- ACM: D. La Rocca, P. Campisi, B. Vegso, P. Cserti, G. Kozmann, F. Babiloni, and F. De Vico Fallani. 2014. Human Brain Distinctiveness Based on EEG Spectral Coherence Connectivity. IEEE Trans. Biomed. Eng. 61, 9 (2014), 2406–2412. https://doi.org/10.1109/TBME.2014.2317881
- Verdict: matched (high); not retracted. Author given names in the BibTeX were expanded from the exported initials (B., P., G., F.). Check them against the IEEE record if exact first names are needed.
- Takeaway: Coherence connectivity identified 108 subjects perfectly in single-session EO and EC rest, better than power spectra.
- Supports: Related Work (features); Results comparison (single-session upper bound).

### vanputten2018predicting — tags: context
```bibtex
@article{vanputten2018predicting,
  author  = {van Putten, Michel J. A. M. and Olbrich, Sebastian and Arns, Martijn},
  title   = {Predicting Sex from Brain Rhythms with Deep Learning},
  journal = {Scientific Reports},
  year    = {2018},
  volume  = {8},
  number  = {1},
  note    = {Article number not retrieved; check on publisher page},
  doi     = {10.1038/s41598-018-21495-7}
}
```
- IEEE: M. J. A. M. van Putten, S. Olbrich, M. Arns, "Predicting sex from brain rhythms with deep learning", Sci Rep, vol. 8, no. 1, 2018. doi: 10.1038/s41598-018-21495-7.
- ACM: Michel J. A. M. van Putten, Sebastian Olbrich, and Martijn Arns. 2018. Predicting sex from brain rhythms with deep learning. Sci Rep 8, 1 (2018). https://doi.org/10.1038/s41598-018-21495-7
- Verdict: matched (high); not retracted. (The audited BibTeX included pages = {3069} from memory. The audit does not validate pages, so I removed it here. Treat the article number as UNVERIFIED.)
- Takeaway: A deep CNN predicts sex from scalp EEG with more than 80% accuracy, mainly from fast beta activity.
- Supports: Introduction (threat realism); Results comparison (leakage upper bound).

---

## Unverified or partially verified references (not run through Scholar Sidekick, or missing a DOI)

- Wang, M. et al. 2022, "PolyCosGraph: A Privacy-Preserving Cancelable EEG Biometric System," *IEEE TDSC*, DOI 10.1109/tdsc.2022.3218782. Abstract VERIFIED via Consensus; DOI from OpenAlex only (not audited).
- Wang, M. et al. 2024, "Cancellable Deep Learning Framework for EEG Biometrics," *IEEE TIFS*, DOI 10.1109/tifs.2024.3369405. Abstract VERIFIED; DOI from OpenAlex only.
- Jalaly Bidgoly, A. et al. 2022, "Towards a universal and privacy preserving EEG-based authentication system," *Sci Rep*, DOI 10.1038/s41598-022-06527-7. Abstract VERIFIED; DOI from OpenAlex only; dataset not confirmed.
- Chaurasia, A. K. et al. 2024, "NeuroIDBench…," *J. Inf. Sec. Appl.*, DOI 10.1016/j.jisa.2024.103832. Metadata from OpenAlex and ScienceDirect snippets; numbers PLAUSIBLE.
- Fallahi, M., Strufe, T., Arias-Cabarcos, P. 2023, "BrainNet: Improving Brainwave-based Biometric Recognition with Siamese Networks," IEEE PerCom, pp. 53–60, DOI 10.1109/percom56429.2023.10099367. Crossref metadata only; results not opened.
- "Investigating Data Protection Mechanisms for EEG Biometric Authentication," IEEE BigData 2024, DOI 10.1109/bigdata62323.2024.10826073. OpenAlex title only; **not opened**, but possibly directly relevant.
- Gomasta, S. S. et al. 2026, "NeuroPriv: Adversarial Representation Learning for Privacy in Wearable EEG Systems." Abstract VERIFIED; **no DOI found**.
- Meng, L. et al. 2023, "User Identity Protection in EEG-Based Brain–Computer Interfaces," *IEEE TNSRE*; and Meng, L. et al. 2024, "Protecting Multiple Types of Privacy Simultaneously in EEG-Based BCIs," IEEE SMC. Abstracts VERIFIED; DOIs not retrieved.
- Jaberi, M. et al. 2025, IEEE SMC (EEG-VR leakage). Abstract VERIFIED; no DOI.
- Engemann, D. A. et al. 2022, "A reusable benchmark of brain-age prediction from M/EEG resting-state signals," *NeuroImage*. Abstract VERIFIED; DOI not retrieved; **whether LEMON is one of the 4 cohorts is UNVERIFIED** (likely, but check the paper).
- Bomatter, P. et al. 2024, *EBioMedicine*; Khayretdinova, M. et al. 2023, *NeuroImage*. Abstracts VERIFIED; DOIs not retrieved.
- Azami, H. et al. 2025, *Alzheimer's & Dementia* (conference abstract, Dortmund Vital Study, N=608). Abstract VERIFIED; no DOI; it is not a full peer-reviewed paper.
- Huang, G. et al. 2022, M3CV, *NeuroImage*, DOI 10.1016/j.neuroimage.2022.119666. Abstract VERIFIED via the Firecrawl research index; not audited.
- Plucińska, R. et al. 2023, *Sensors* 23:2057, DOI 10.3390/s23042057; Zhang, Y. et al. 2021, *Brain Sci.*, DOI 10.3390/brainsci11101266; Chan, H.-L. et al. 2018, *Front. Neuroinform.*, DOI 10.3389/fninf.2018.00066; de Ataide, M. L. et al. 2026, *Sensors*, DOI 10.3390/s26134045. Abstracts VERIFIED via the research index; not audited.
- Fan, Y. et al. 2021 (*CIN*); Monsy & Vinod 2020 (*IET Biometrics*); Vaezi et al. 2026 (*iScience*); Valizadeh et al. 2019 (*NeuroImage*); Demuru et al. 2020 (*Comput. Biol. Med.*); Fraschini et al. 2019 (*Pattern Recognit. Lett.*); Wang, M. et al. 2019 (*IEEE TIFS*, GCNN); Yang, S. et al. 2017 (*IEEE THMS*); Fidas, C. A. et al. 2023 (*IEEE Access*); Zhang, S. et al. 2021 (*CIN*). Abstracts VERIFIED via Consensus; DOIs not retrieved.
- Fraschini, M. et al. 2015, *IEEE SPL* (eigenvector centrality, EER about 0.044 on PhysioNet). **UNVERIFIED**: snippet only; title and DOI not confirmed.
- Das et al. 2016; Wu et al. 2018; Debie et al. 2021; Maiorana 2021. Known only from Fallahi et al.'s Table X. **PLAUSIBLE**; full citations not retrieved.
- Dataset papers for **LEMON** (Babayan et al., *Sci Data*, 2019) and the **Dortmund Vital Study** protocol, and the PhysioNet EEGMMIDB description: **not verified in this session**. The student or another researcher should export and audit them before citing.
