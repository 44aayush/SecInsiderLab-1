# Evaluation methodology pitfalls in EEG ML and a concrete MNE-Python band-power pipeline (research strand g)

Access date for every web source below: 2026-11-28.

**Tools used / failed**
- `Read`: read the deep-research researcher instructions. OK.
- `ToolSearch`: loaded the Scholar Sidekick, Consensus, WebSearch and Firecrawl developer-search schemas. OK.
- Consensus `search`: 6 calls. 3 worked (subsets bootstrap, EEG leakage, EEG band definitions) and 3 hit "Rate limit exceeded" errors (2 in the first parallel batch, 1 retry). The usage message, recorded once as asked: "Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop"
- Firecrawl `firecrawl_scrape`: about 30 calls, all HTTP 200. Most used `formats: ["query"]`. Some answers are in directQuote mode (exact page text) and some in freeform mode (an LLM summary of the page). Numbers that came only from freeform answers are marked "(freeform extraction)". Three scrapes came back empty or partial: PubMed 28327985 had no abstract text, so I used PMC instead; PMC5803607 was the wrong article (my ID guess was wrong), so I used PMC6123891; PubMed 28645840 returned metadata and the description only.
- Firecrawl `firecrawl_search`: 2 calls. The first returned only low-quality Pinterest/Scribd pages and none were used. The second found the Kane 2017 glossary on PMC.
- Firecrawl `firecrawl_developer_search`: 2 calls. OK (MNE EDF source code and GitHub issues).
- `WebSearch`: 1 call (Dortmund Vital Study on OpenNeuro). OK. This was a substitute for Perplexity, which was not available in this session.
- Scholar Sidekick `exportCitation` (bib): 1 batched call with 23 identifiers. It silently returned only 16 entries, so I made 1 retry call for the 7 missing identifiers, and that worked.
- Scholar Sidekick `auditBibliography`: 1 call with 23 entries timed out after 30 s. I re-ran it as 3 calls of 8, 8 and 7 entries, and all succeeded. The outputs were too large to display, so they were saved to tool-result files and parsed with `Bash`/python.
- Scholar Sidekick `formatCitation`: 2 batched calls (style `ieee`, style `association-for-computing-machinery`), 15 identifiers each. OK.
- `Bash`: used only to parse the saved audit JSON.
- Not used: Playwright and the in-app browser (as instructed), Perplexity (not available).

Labels: **VERIFIED** means seen in the primary source or doc page that I opened this session. **PLAUSIBLE** means secondary, abstract-only, or from my background knowledge without opening the page. **UNVERIFIED** means not checked. Items labelled **RECOMMENDATION** are my own design advice, not documented facts.

---

## 1. Subject leakage: evidence, and how to implement subject-disjoint splits in scikit-learn

### Takeaway
If epochs of the same person appear in both training and test sets, EEG classifiers pick up identity-specific patterns and their scores can rise from chance to near-perfect. The project must therefore split by subject at every level: outer CV, inner CV, scaling, and attacker-training versus victim populations. In scikit-learn this means `StratifiedGroupKFold` (sex) or `GroupKFold` (age) with `groups=subject_id`, all preprocessing inside a `Pipeline`, and a nested CV loop in which the inner splitter also receives the groups.

### Cited Findings
- **VERIFIED** (freeform extraction). Brookshire et al. 2024 compared segment-based holdout, where segments of one subject can sit in both train and test, with subject-based holdout. For Alzheimer's classification, segment-based holdout gave about 99.8% test accuracy and subject-based holdout gave about 53.0%, which is indistinguishable from the 50% chance level. For seizure detection the figures were 79.1% and 65.1%. In their literature survey, 46 of 63 translational DNN-EEG papers (73%) used segment-based splits, unclear splits, or both, and only 17 (27%) clearly avoided the leak. Their core recommendation is that each subject's data must sit only in train or only in test. — [Brookshire et al. 2024, Front. Neurosci. 18:1373515](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2024.1373515/full)
- **VERIFIED** (freeform extraction from PMC full text). Saeb et al. 2017 used a public activity-recognition dataset and a simulation. They found that record-wise CV, where records of the same subject are spread across folds, often greatly overestimates accuracy. Record-wise error stayed near 2% even with only 2 subjects, while subject-wise error was about 7 to 9%. About 45% (28 of 62) of the papers they reviewed used record-wise CV. GigaScience 6(5):1–9. — [Saeb et al. 2017 (PMC5441397)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5441397/)
- **VERIFIED** (arXiv abstract page). Kapoor & Narayanan surveyed ML-based science and found leakage-related errors in 17 fields affecting 329 papers. They propose a taxonomy of 8 leakage types and "model info sheets" as a reporting remedy. The published version is Patterns 4(9):100804 (2023), confirmed by the Scholar Sidekick audit. — [arXiv:2207.07048](https://arxiv.org/abs/2207.07048)
- **VERIFIED** (arXiv abstract page). Roy et al. 2019 reviewed 156 DL-EEG papers from January 2010 to July 2018. Most would be hard or impossible to reproduce because data and code were unavailable, and the authors list recommendations for future studies. The abstract does not quantify intra- versus inter-subject splitting. — [Roy et al. 2019 (arXiv:1901.05498)](https://arxiv.org/abs/1901.05498)
- **VERIFIED** (abstracts via Consensus). Recent replications of the leakage effect:
  - Aggul 2026 reports random-window balanced accuracy of 95.6% for ADHD and 92.0% for Parkinson's, falling to 61.0% and 56.2% under participant-disjoint evaluation. It also notes that participant-bootstrap intervals stayed wide despite tens of thousands of windows, meaning precision is governed by the number of participants. — [Window leakage in clinical EEG ML (Aggul 2026, Front. Neuroinform.)](https://consensus.app/papers/details/w:defd873f-7d2c-41c6-ba8a-f157055dcdb6/?utm_source=claude_desktop)
  - Del Pup et al. 2025 compared over 100,000 trained models. Subject-based CV was needed for cross-subject tasks, and nested schemes (for example N-LNSO) were more reliable than non-nested ones. — [Del Pup et al. 2025, Comput. Biol. Med.](https://consensus.app/papers/details/w:bf6a1a0f-ce45-4e28-b865-e46e179b067e/?utm_source=claude_desktop)
  - Ugail et al. 2026 found that subject identity explains more variance in spectral band-power features than session drift, and that this identity structure inflates clinical classification under segment-level splits. — [Ugail et al. 2026, Sensors](https://consensus.app/papers/details/w:8470d2bf-9d02-48d6-ac76-032132ecf973/?utm_source=claude_desktop)
  - Geethapriya & Pattabiraman 2026 found that an SVM on PSD features dropped from 90.0% to 65.6% when moving from segment-wise to subject-wise CV. — [Geethapriya & Pattabiraman 2026, Front. Neurosci.](https://consensus.app/papers/details/w:34d87cee-b1b5-4ebc-a7dc-0441dffb7369/?utm_source=claude_desktop)
- **VERIFIED** (sklearn 1.9.1 user guide, directQuote).
  - The guide's motivating example is data from several subjects with many samples each, where a flexible model can learn person-specific features and fail on new subjects. `GroupKFold` is presented as the way to detect this kind of overfitting. — [scikit-learn 3.1 Cross-validation](https://scikit-learn.org/stable/modules/cross_validation.html)
  - With `shuffle=False`, `GroupKFold` aims for an equal number of samples per fold. With `shuffle=True`, it aims for an equal number of distinct groups per fold and ignores group sizes. Its test sets form a complete partition. When class proportions must be balanced, `StratifiedGroupKFold` is the better option. — [scikit-learn 3.1](https://scikit-learn.org/stable/modules/cross_validation.html)
- **VERIFIED** (class page). The signature is `StratifiedGroupKFold(n_splits=5, shuffle=False, random_state=None)`. Groups never overlap between folds. Each group appears in the test set exactly once, so the number of groups must be at least the number of folds. Shuffling only reorders groups with similar class distributions, and there is no global shuffle. When there are few, large groups, stratification may not be achievable and the splitter behaves close to `GroupKFold`. `random_state` accepts an int or a RandomState instance. — [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html)
- **VERIFIED** (user guide). `LeaveOneGroupOut` equals `GroupKFold` with `n_splits` set to the number of groups. `GroupShuffleSplit` behaves like `LeavePGroupsOut` and is meant for cases where the number of groups makes enumerating all partitions prohibitively expensive. — [scikit-learn 3.1](https://scikit-learn.org/stable/modules/cross_validation.html)
- **VERIFIED** (common pitfalls page, directQuote). Leakage is defined as using information at fit time that would not be available at prediction time, which yields overly optimistic CV estimates. Preprocessing such as normalisation must be learned on the training subset only. A `Pipeline` prevents this and is "ideal for use in cross-validation and hyper-parameter tuning". Feature selection on all data is shown to give above-chance accuracy on pure noise. — [scikit-learn Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
- **VERIFIED** (nested CV example). Choosing hyperparameters that maximise non-nested CV biases the model towards the dataset and gives an overly optimistic score. Nested CV runs an inner loop (`GridSearchCV`) for selection and an outer loop (`cross_val_score`) for estimation, and the example cites Cawley & Talbot. — [Nested versus non-nested CV](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html)
- **VERIFIED** (identity only, via Scholar Sidekick audit). Varma & Simon 2006, "Bias in error estimation when using cross-validation for model selection", BMC Bioinformatics 7:91. The content claim that it shows the optimistic bias of non-nested CV is **PLAUSIBLE**, from background knowledge. — [doi:10.1186/1471-2105-7-91](https://doi.org/10.1186/1471-2105-7-91)

### Inferences
- **Inference.** Band-power templates are by design identity-rich (the biometric premise, and Ugail 2026). That makes them exactly the feature type for which identity leakage inflates attribute inference. Any epoch-level attacker trained with epochs from the victim subject would be measuring re-identification, not sex or age inference.
- **RECOMMENDATION.** Fix the unit of analysis as one template per recording, with `groups = participant_id` (not session ID). If the 208 five-year follow-up sessions or the 4 resting blocks (EC/EO × pre/post) are used, all recordings of a participant must land in the same fold.
- **RECOMMENDATION.** For sex, use `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)`. DVS is 61.8% female, so stratification matters (see Section 3). For age, use `StratifiedGroupKFold` on age bins (for example deciles) so that each fold covers the full 20–70 range. Reject plain `KFold` or `StratifiedKFold` on epochs or recordings whenever a subject contributes more than one row.
- **RECOMMENDATION.** Write the nested loop by hand so that the groups reach the inner splitter, for example `GridSearchCV(pipe, grid, cv=StratifiedGroupKFold(...)).fit(X[tr], y[tr], groups=g[tr])`. Calling `cross_val_score(GridSearchCV(..., cv=GroupKFold()), X, y, groups=g)` passes the groups to the outer splitter only, unless metadata routing is configured. The fact that `GridSearchCV.fit` accepts `groups` without routing is **PLAUSIBLE** (signature not opened this session). The `permutation_test_score` page itself says that with routing enabled, `groups` must go through `params` (**VERIFIED**).
- **RECOMMENDATION.** Partition subjects into roles with fixed, disjoint IDs. (a) A development pool: fit any population statistics the protection scheme needs, such as normalisation means and standard deviations or projection whitening. (b) The attacker's auxiliary training population. (c) Evaluation victims. Rotate the roles by outer CV. Fitting a `StandardScaler` or the protection's normaliser on the victims is the same leak as test-set normalisation.
- **RECOMMENDATION.** Use the same integer `random_state` for the outer splitter in all 12 conditions (4 protections × 3 key situations). Every condition then sees identical subject folds, and comparisons between conditions are paired. sklearn's guidance that integer seeds for CV splitters are "usually safer" supports this (**VERIFIED**, common pitfalls page).

### Gaps
- I did not open the full Kapoor & Narayanan paper, so the names of the 8 leakage categories are not verified here (the abstract gives only the count).
- I did not open the Roy et al. 2019 full text, so their specific recommendations on subject-wise evaluation are not verified.
- I did not open the Cawley & Talbot 2010 JMLR paper (it is cited by the sklearn example).

---

## 2. Error bars and statistics: CV variance, subject-level bootstrap, EER CIs, chance level, permutation tests, baselines, metrics, multiple comparisons, DET/EER

### Takeaway
With about 600 subjects, CV estimates still carry error bars of a few percentage points, and the fold-to-fold standard error understates them. Resample subjects, not epochs, for all CIs: a cluster bootstrap for attacker metrics, and Bolle's subsets bootstrap for EER. Test "better than chance" with label permutations done at subject level. Report balanced accuracy and ROC AUC for sex, and MAE and R² for age, against dummy baselines. Correct the family of 12+ condition tests with Holm (for the confirmatory family) or Benjamini–Hochberg (for the exploratory family), and pass the method explicitly, because the statsmodels default is Holm–Šidák.

### Cited Findings
- **VERIFIED** (arXiv abstract page). Varoquaux 2018 shows that typical neuroimaging sample sizes give large CV error bars, about ±10% for 100 samples, and that the standard error across folds strongly underestimates them. Published as NeuroImage 180:68–77 (confirmed by audit). — [arXiv:1706.07581](https://arxiv.org/abs/1706.07581)
- **VERIFIED** (abstract via Consensus, identity via audit). Bolle, Ratha & Pankanti propose the "subsets bootstrap" for confidence regions of biometric error rates and ROC curves. It resamples, with replacement, whole subsets of match scores (blocks that share a subject), inspired by the moving-blocks bootstrap, to respect dependence among scores. They argue that ROC curves should always come with confidence intervals. CVIU 93(1):1–33, 2004. — [Bolle et al.](https://consensus.app/papers/details/w:0bdb5f32-7b79-45cf-8202-39344e4b17a1/?utm_source=claude_desktop)
- **VERIFIED** (abstract only, via Consensus).
  - Poh et al. 2007 (IEEE TPAMI) extend Bolle's method to a two-level bootstrap over users and samples. They show that DET curves depend on the sample choice, the demographic composition and the number of users. — [Poh et al. 2007](https://consensus.app/papers/details/w:b2456865-2598-494a-af37-0d0318573a46/?utm_source=claude_desktop)
  - Li et al. 2009 show that subset-bootstrap FAR intervals undercover because impostor scores from pairs that share an individual are dependent. They propose a second-level partition. — [Li et al. 2009](https://consensus.app/papers/details/w:a7d8010c-9f54-4817-99c4-fbd65f2577ea/?utm_source=claude_desktop)
  - Fallahi et al. 2025 (arXiv preprint, BioQuake) analyse 62 biometric datasets, including EEG, and conclude that reported state-of-the-art error rates often deviate considerably from actual ones because uncertainty is rarely reported. — [Fallahi et al. 2025](https://consensus.app/papers/details/w:da013353-8952-44bb-82e2-6f48b87a4ba2/?utm_source=claude_desktop)
- **VERIFIED** (iso.org). ISO/IEC 19795-1:2021, Edition 2, published 2021-05, from JTC 1/SC 37. It sets general principles for testing biometric error and throughput rates, specifies performance metrics, gives requirements for recording test data and reporting results, and sets test-protocol requirements meant to reduce bias. It explicitly excludes deliberate subversion such as presentation attacks. — [ISO/IEC 19795-1:2021](https://www.iso.org/standard/73515.html)
- **VERIFIED** (PubMed abstract). Combrisson & Jerbi 2015: theoretical chance levels (50% for two classes) hold only for infinite samples. With small samples, classifiers applied to Gaussian noise can reach 70% or more. They recommend binomial-based significance thresholds or permutation tests that account for sample size. J Neurosci Methods 250:126–136. — [PubMed 25596422](https://pubmed.ncbi.nlm.nih.gov/25596422/)
- **VERIFIED** (JMLR page). Ojala & Garriga 2010, JMLR 11(62):1833–1863. Test 1 permutes labels to check whether the classifier found real class structure. Test 2 permutes features within classes to check whether the classifier uses dependencies between features. — [JMLR v11 ojala10a](https://www.jmlr.org/papers/v11/ojala10a.html)
- **VERIFIED** (sklearn 1.9.1). The signature is `permutation_test_score(estimator, X, y, *, groups=None, cv=None, n_permutations=100, n_jobs=None, random_state=0, verbose=0, scoring=None, params=None)`. `groups` restricts permutation to within groups, meaning y is shuffled only among samples that share a group ID. The p-value is (C+1)/(n_permutations+1), so the smallest possible value is 1/(n_permutations+1). It implements Ojala & Garriga's Test 1. — [permutation_test_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html)
- **VERIFIED** (sklearn 1.9.1). `r2_score(y_true, y_pred, *, sample_weight=None, multioutput='uniform_average', force_finite=True)`. The best score is 1.0. The score can be negative because a model can be arbitrarily worse than the mean, and a constant prediction of the mean of y scores 0.0. — [r2_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.r2_score.html)
- **VERIFIED** (sklearn 1.9.1). `det_curve(y_true, y_score, pos_label=None, sample_weight=None, drop_intermediate=False)` returns `fpr`, `fnr` (also called false rejection or miss rate) and `thresholds`. It supports binary problems only. — [det_curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.det_curve.html)
- **VERIFIED** (ISCA archive page). Martin, Doddington, Kamm, Ordowski & Przybocki, "The DET curve in assessment of detection task performance", Eurospeech 1997, pp. 1895–1898, doi:10.21437/Eurospeech.1997-504. The paper presents the DET curve for detection tasks that trade off two error types and explains why the authors prefer it to the ROC curve. The detail that the axes use a normal-deviate scale is **PLAUSIBLE** (not on the abstract page). — [ISCA archive](https://www.isca-archive.org/eurospeech_1997/martin97b_eurospeech.html)
- **VERIFIED** (statsmodels 0.15.0 doc). `multipletests(pvals, alpha=0.05, method='hs', maxiter=1, is_sorted=False, returnsorted=False)`. The default `'hs'` is Holm–Šidák. `'holm'` is the step-down Bonferroni procedure and `'fdr_bh'` is Benjamini/Hochberg. It returns `reject`, `pvals_corrected` and corrected alphas. — [statsmodels multipletests](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)
- **VERIFIED** (identity via audit; DOI and title matched). Benjamini & Hochberg 1995, "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing", JRSS-B 57(1):289–300. — [doi:10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)
- **PLAUSIBLE** (identity verified via audit, content from background knowledge). Poldrack, Huckins & Varoquaux 2020 (JAMA Psychiatry 77(5):534–540) recommend reporting out-of-sample prediction metrics rather than in-sample correlations, and computing R² as 1 − SS_res/SS_tot rather than as a squared correlation. — [doi:10.1001/jamapsychiatry.2019.3671](https://doi.org/10.1001/jamapsychiatry.2019.3671)
- **VERIFIED** (PMC). The Dortmund Vital Study cohort is 61.8% female. A majority-class predictor therefore reaches about 61.8% plain accuracy, which is why balanced accuracy or AUC is needed. — [Getzmann et al. 2024 (PMC11387823)](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387823/)

### Inferences
- **Inference (my arithmetic).** A binomial 95% CI for an accuracy near 0.70 has half-width 1.96·√(0.21/n). That is ±9.0 points at n=100, matching Varoquaux's ±10%, and ±3.7 points at n=600. A one-sided p<.05 binomial chance threshold for a balanced two-class problem at n=600 is about 50 + 1.645·√(0.25/600)·100 ≈ 53.4%. Even with the whole DVS cohort, "slightly above chance" claims need formal tests.
- **RECOMMENDATION (attacker metrics).**
  - Sex: report balanced accuracy and ROC AUC, with `DummyClassifier(strategy="most_frequent")` and `"stratified"` as baselines.
  - Age: report MAE in years and R², against `DummyRegressor(strategy="mean")` and `"median"` fitted on the training fold.
  - These four sklearn APIs exist in the library (**PLAUSIBLE**; their pages were not opened this session). On held-out folds the mean baseline usually gives a slightly negative R², because the training mean differs from the test mean.
  - An attacker with R² < 0 predicts age worse than always guessing the population mean. Report that as "no information extracted", not as a small effect.
- **RECOMMENDATION (CIs).**
  - Use a cluster (subject) bootstrap with B ≥ 2000 on the pooled out-of-fold predictions: resample subject IDs with replacement and carry along every row of each drawn subject.
  - Use percentile or BCa intervals.
  - Never resample epochs or recordings independently.
  - For differences between conditions, draw one bootstrap sample of subjects and evaluate all 12 conditions on it. The CI of each difference then reflects the paired design.
- **RECOMMENDATION (EER CI).**
  - Use Bolle's subsets bootstrap: resample subjects, and include all genuine scores of each drawn subject plus impostor scores between drawn subjects.
  - Exclude comparisons between two bootstrap copies of the same subject, which would otherwise be counted as impostors.
  - Because of the dependence that Li et al. describe, treat the interval as approximate. Report the number of subjects, genuine comparisons and impostor comparisons next to it, as ISO/IEC 19795-1 asks for test-data reporting.
  - Fix the EER computation before running. A sensible definition takes the `det_curve` output and linearly interpolates FPR and FNR at the crossing; minimising |FPR − FNR| is the alternative. Report which one is used.
- **RECOMMENDATION (permutation tests).**
  - Sex and age are subject-level labels, so they are constant within each `groups` value. `permutation_test_score(..., groups=subject)` would then shuffle y only among identical values and never change the labels, so the test would be degenerate. This follows from the VERIFIED doc semantics.
  - Either use one row per subject with `groups=None` (and a group-aware `cv`), or write a custom loop that permutes the subject-to-label map.
  - With 24 tests (12 conditions × 2 attributes) under Holm at α = 0.05, the smallest p-value must reach about 0.0021. That needs n_permutations ≥ 479, since 1/(n+1) is the floor. Use at least 1000.
- **RECOMMENDATION (multiplicity).**
  - Pre-register a small confirmatory family, for example per protection setup: (i) sex AUC exceeds 0.5, (ii) age R² exceeds 0, (iii) EER is within a pre-set margin of the unprotected EER. Correct it with `multipletests(p, method="holm")`.
  - Apply `method="fdr_bh"` to the exploratory remainder.
  - Report every point estimate with its CI regardless of significance.
  - Do not rely on the statsmodels default (`'hs'`).
- **RECOMMENDATION.** "Protection removes the attack" and "protection keeps login performance" are both claims of no difference. A non-significant p-value cannot support them. Use pre-set equivalence margins (for example AUC within 0.5 ± 0.05, ΔEER ≤ 1 point) and check whether the 95% bootstrap CI lies inside the margin. That is TOST-style reasoning; I opened no source for it, so it is a gap.

### Gaps
- I could not open the ISO/IEC 19795-1 text (paywalled), so its exact metric definitions (FMR/FNMR versus FAR/FRR) and any uncertainty or CI guidance remain **UNVERIFIED**. Only the scope is verified.
- Bolle et al., Poh et al. and Li et al. were seen as abstracts only; I did not read their procedural details or recommended B.
- I did not open Holm 1979 (Scand. J. Statist. 6(2):65–70; no DOI; JSTOR). Its procedure is verified only indirectly through the statsmodels description.
- I opened no primary source on equivalence testing (TOST) for ML metrics.
- I did not open the doc pages for `DummyClassifier`, `DummyRegressor`, `balanced_accuracy_score` and `roc_auc_score`.

---

## 3. Pipeline in MNE-Python: reading, filtering and resampling order, epoching, artifacts, Welch PSD, bands, absolute vs relative power, log transform, aggregation, normalisation, caching

### Takeaway
A defensible fixed pipeline for the DVS data (64 channels, 1000 Hz, DC-coupled, EDF):
1. `read_raw_bids`, then load the data and check that units are volts.
2. High-pass at 1 Hz and notch at 50 Hz on the continuous data.
3. Resample with `method="polyphase"` to 250 Hz (the integer factor is 4 for DVS and 10 for LEMON).
4. `make_fixed_length_epochs(duration=2.0, overlap=0.0)`.
5. Peak-to-peak and flat rejection with thresholds fixed in the config, or autoreject fitted within each recording.
6. `epochs.compute_psd(method="welch", n_fft=500, n_per_seg=500, fmin=1, fmax=45)`, which gives 0.5 Hz bins. The `method` must be set explicitly because the Epochs default is multitaper.
7. Integrate fixed bands, take log10, and aggregate across epochs with the median, giving one template per recording.
8. Standardise only inside an sklearn `Pipeline` fitted on training subjects.
9. Cache per-recording outputs under a directory named by the config hash.

### Cited Findings
**Reading**
- **VERIFIED** (MNE 1.13.2). The signature is `mne.io.read_raw_edf(input_fname, eog=None, misc=None, stim_channel='auto', exclude=(), infer_types=False, include=None, preload=False, units=None, encoding='utf8', exclude_after_unique=False, *, verbose=None)`.
  - `units` is meant only for files whose unit fields are missing. It takes a dict mapping channel name to unit, or a single string for all channels.
  - `preload=True` loads into RAM. A string value means a memory-mapped file. New in 1.13: `preload="auto"` reuses decoded data cached under `mne.set_cache_dir()`, and those cache entries never expire and have no size limit.
  - If channels have mixed sampling rates, everything is upsampled to the highest rate.
  - With `infer_types=False`, all channels are typed as EEG.
  - [read_raw_edf](https://mne.tools/stable/generated/mne.io.read_raw_edf.html)
- **VERIFIED** (MNE source on GitHub `main`, via developer search). The EDF reader maps the unit strings µV/μV/uV to a factor of 1e-6 and mV to 1e-3. Any other unit string gets a factor of 1. It reads physical_min/max and digital_min/max per channel from the header. — [mne/io/edf/edf.py](https://github.com/mne-tools/mne-python/blob/main/mne/io/edf/edf.py)
- **PLAUSIBLE** (maintainer discussion in a 2020 GitHub issue; the current code may differ). The scaling is gain = (phys_max − phys_min)/(dig_max − dig_min) and offset = phys_min − dig_min·gain. — [mne-python issue #8349](https://github.com/mne-tools/mne-python/issues/8349)
- **VERIFIED** (MNE dev Raw docs). MNE assumes data are in SI base units, and `rescale()` should be used only to fix a wrong scaling factor. — [mne.io.Raw](https://mne.tools/dev/generated/mne.io.Raw.html)
- **VERIFIED** (MNE-BIDS 0.20.0). The signature is `mne_bids.read_raw_bids(bids_path, extra_params=None, *, return_event_dict=False, on_ch_mismatch='raise', verbose=None)`.
  - It reads `events.tsv` into `raw.annotations` and `channels.tsv` into `raw.info['bads']`.
  - `extra_params` is passed on to the underlying `read_raw_*` reader, but `exclude` is not supported there; channels must be dropped after reading.
  - `on_ch_mismatch` takes `'raise'` (the default), `'warn'`, `'reorder'` or `'rename'`.
  - [read_raw_bids](https://mne.tools/mne-bids/stable/generated/mne_bids.read_raw_bids.html)

**Filtering and resampling**
- **VERIFIED** (MNE 1.13.2 filtering tutorial).
  - `raw.resample()` applies an anti-aliasing low-pass automatically: a frequency-domain brick-wall filter at the new Nyquist. The default `method="fft"` assumes periodicity and treats the signal as one block. `method="polyphase"` can be faster when the rate ratio is an integer.
  - Resampling Raw causes event jitter, and resampling Epochs causes edge artifacts on every epoch.
  - The recommended alternative is to low-pass the Raw data at ≤ 1/3 of the target rate and then decimate. That rule of thumb assumes default filter settings, and manual decimation is exact only for integer ratios.
  - The tutorial also shows how to choose a high-pass from the drift period, `notch_filter(freqs=...)` for line noise and its harmonics, and a `method="spectrum_fit"` option.
  - [Filtering and resampling data](https://mne.tools/stable/auto_tutorials/preprocessing/30_filtering_resampling.html)
- **VERIFIED** (MNE dev Raw docs). The signature is `filter(l_freq, h_freq, picks=None, filter_length='auto', l_trans_bandwidth='auto', h_trans_bandwidth='auto', n_jobs=None, method='fir', iir_params=None, phase='zero', fir_window='hamming', fir_design='firwin', skip_by_annotation=('edge','bad_acq_skip'), pad='reflect_limited', verbose=None)`.
  - The automatic `l_trans_bandwidth` is min(max(0.25·l_freq, 2), l_freq).
  - The automatic `h_trans_bandwidth` is min(max(0.25·h_freq, 2), sfreq/2 − h_freq).
  - The automatic FIR length is 6.6/transition bandwidth for `firwin2` and half that for `firwin`.
  - `l_freq` and `h_freq` are passband edges for FIR filters.
  - [mne.io.Raw](https://mne.tools/dev/generated/mne.io.Raw.html)
- **VERIFIED** (PMC). DVS recording details:
  - 64-channel cap (10–20 layout) with FCz as online reference.
  - BrainAmp DC amplifier, 1000 Hz sampling, 250 Hz online low-pass, and no online high-pass.
  - Data on OpenNeuro as EDF in BIDS (ds005385).
  - 3-minute eyes-closed and eyes-open blocks, recorded before and after a roughly 2-hour cognitive task session.
  - 608 participants aged 20–70 at baseline, and 208 at the roughly 5-year follow-up.
  - `participants.tsv` holds age, sex and handedness.
  - The raw EEG is not preprocessed.
  - [Getzmann et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387823/)
- **VERIFIED** (Nature page, freeform extraction). LEMON recording details:
  - 216 participants with EEG (203 preprocessed), in two age groups: 20–35 and 59–77.
  - 62 channels (61 scalp plus VEOG), 2500 Hz, BrainAmp MR plus, 0.015–1000 Hz online band-pass, FCz reference.
  - 16 minutes of rest in alternating 60-s blocks (8 eyes-closed, 8 eyes-open).
  - BrainVision files, with a preprocessed version at 250 Hz.
  - [Babayan et al. 2019](https://www.nature.com/articles/sdata2018308)

**Epoching and artifacts**
- **VERIFIED** (MNE 1.13.2). The signature is `mne.make_fixed_length_epochs(raw, duration=1.0, preload=False, reject_by_annotation=True, proj=True, overlap=0.0, id=1, verbose=None)`. With `reject_by_annotation=True`, epochs that overlap annotations starting with "bad" are dropped. `overlap` must be at least 0 and less than `duration`. — [make_fixed_length_epochs](https://mne.tools/stable/generated/mne.make_fixed_length_epochs.html)
- **VERIFIED** (MNE tutorial). `reject` sets a maximum and `flat` a minimum peak-to-peak amplitude per channel type. The example values are `eeg=100e-6` (100 µV) for reject, `eog=200e-6`, and `eeg=1e-6` (1 µV) for flat. The tutorial says suitable values depend on the dataset and hardware, so some trial and error is needed. Rejection can be applied later with `epochs.drop_bad(reject=...)` and inspected with `plot_drop_log()`. — [Rejecting bad data](https://mne.tools/stable/auto_tutorials/preprocessing/20_rejecting_bad_data.html)
- **VERIFIED** (autoreject 0.5.2 API page). The signature is `autoreject.AutoReject(n_interpolate=None, consensus=None, thresh_func=None, cv=10, picks=None, thresh_method='bayesian_optimization', n_jobs=1, random_state=None, verbose=True)`. It searches for `n_interpolate` and `consensus` efficiently, and computes separate solutions per channel type when `picks` is not given. — [autoreject.AutoReject](https://autoreject.github.io/stable/generated/autoreject.AutoReject.html)
- **VERIFIED** (PubMed description). Jas et al. 2017 use cross-validation with a robust evaluation metric to estimate optimal peak-to-peak thresholds for rejecting and repairing bad trials. NeuroImage 159:417–429. — [PubMed 28645840](https://pubmed.ncbi.nlm.nih.gov/28645840/)
- **VERIFIED** (abstract via Consensus). Shackman et al. 2010 found that residual ocular and muscle artifact was the main source of resting-state delta and gamma activity even after threshold rejection or ICA correction. — [Shackman et al. 2010, NeuroImage](https://consensus.app/papers/details/w:0d56b360-9561-412c-bdf5-3e5e43905365/?utm_source=claude_desktop)

**PSD**
- **VERIFIED** (MNE 1.13.2 Epochs page). The signature is `Epochs.compute_psd(method='multitaper', fmin=0, fmax=inf, tmin=None, tmax=None, picks=None, proj=False, remove_dc=True, exclude=(), *, n_jobs=1, verbose=None, **method_kw)`.
  - The Epochs default is multitaper.
  - Welch settings (`n_fft`, `n_overlap`, `n_per_seg`, `average`, `window`) go through `**method_kw`.
  - For Welch, an unspecified `n_fft` defaults to the smaller of 2048 and the number of samples, not 256.
  - `exclude='bads'` drops channels listed in `info['bads']`.
  - The method returns an `EpochsSpectrum`.
  - [mne.Epochs](https://mne.tools/stable/generated/mne.Epochs.html)
- **VERIFIED** (MNE 1.13.2). The signature is `psd_array_welch(x, sfreq, fmin=0, fmax=inf, n_fft=256, n_overlap=0, n_per_seg=None, n_jobs=None, average='mean', window='hamming', remove_dc=True, *, output='power', verbose=None)`. Segments are zero-padded when n_fft > n_per_seg, and n_per_seg defaults to n_fft. `average='median'` applies a bias correction relative to the mean. — [psd_array_welch](https://mne.tools/stable/generated/mne.time_frequency.psd_array_welch.html)
- **VERIFIED** (identity via audit). Welch 1967, IEEE Trans. Audio Electroacoust. 15(2):70–73. As the title states, the method averages short, modified periodograms over time. — [doi:10.1109/TAU.1967.1161901](https://doi.org/10.1109/TAU.1967.1161901)

**Bands**
- **VERIFIED** (directQuote from PMC6123891). The IFCN 2017 revised glossary (Kane et al., Clin. Neurophysiol. Pract. 2:170–185) defines delta as 0.1 to <4 Hz and gamma as >30 to 80 Hz. — [Kane et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123891/)
- **PLAUSIBLE.** The same glossary's theta (4 to <8 Hz), alpha (8–13 Hz) and beta (14–30 Hz) entries come from background knowledge; the directQuote extraction did not return them. The audit flagged that a correction exists for this paper (`hasCorrections=True`), and a 2019 corrigendum appeared in search results. — [Kane et al. 2017](https://pmc.ncbi.nlm.nih.gov/articles/PMC6123891/)
- **VERIFIED** (abstracts via Consensus).
  - An Alzheimer's expert panel (Babiloni et al. 2021) uses delta < 4 Hz, theta 4–8 Hz and alpha 8–12 Hz. — [Babiloni et al. 2021](https://consensus.app/papers/details/w:d1e0c7c7-bd1b-4807-b049-c5516f2fef7b/?utm_source=claude_desktop)
  - An ECoG resting study (Groppe et al. 2013) uses theta 4–8, alpha 8–13, beta 13–30 and gamma 30+ Hz. — [Groppe et al. 2013](https://consensus.app/papers/details/w:5f91c995-0b31-4641-984a-837869b8652a/?utm_source=claude_desktop)
  - Newson & Thiagarajan 2019 reviewed 184 resting-state band studies and discuss methodological inconsistency across the literature. — [Newson & Thiagarajan 2019](https://consensus.app/papers/details/w:97f76db1-01c4-41fa-b820-a6bf4506ba7c/?utm_source=claude_desktop)

**Normalisation and caching**
- **VERIFIED** (sklearn common pitfalls). Normalisation statistics must come from the training subset, and a Pipeline enforces this. — [Common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html)
- **VERIFIED** (joblib 1.6.0). The signature is `joblib.Memory(location=None, backend='local', mmap_mode=None, compress=False, verbose=1, backend_options=None)`. It caches a function's return value on disk for repeated calls with the same input arguments. — [joblib.Memory](https://joblib.readthedocs.io/en/stable/generated/joblib.Memory.html)

### Inferences

**Pipeline decision table.** Every entry in the "chosen" column is a RECOMMENDATION. Sources are those cited above.

| Step | Chosen setting | Justification (source) | Alternative to reject, and why |
|---|---|---|---|
| Load | `read_raw_bids(bids_path, on_ch_mismatch="raise")`, then `raw.load_data()` | BIDS sidecars bring in bads and annotations (MNE-BIDS doc) | Calling `read_raw_edf` directly on the files: loses `channels.tsv` bads and `events.tsv` |
| Unit check | Assert that the per-channel standard deviation after high-pass is roughly 1e-6 to 1e-4 V. If it is about 1e6 times larger, the EDF unit field was not recognised, so re-read with `units="uV"` | EDF unit-string mapping (edf.py); MNE assumes SI units | Trusting the scale blindly. A missed µV factor changes absolute power by 1e12, and some thresholds silently reject everything or nothing |
| Odd physical min/max | Log phys/dig ranges per channel. Treat channels with zero range as flat and those with inverted range as polarity-flipped. A flip does not change PSD, but time-domain rejection is still valid | Scaling formula (issue #8349, PLAUSIBLE) | Ignoring the warnings |
| Channels and reference | Keep the 64 scalp channels. Exclude bads from the PSD (`exclude="bads"`) or interpolate them, decided a priori. Choose either the original FCz reference or an average reference once and keep it fixed | DVS FCz reference (PMC); average reference is per-recording, so no cross-subject leak (inference) | Switching reference per analysis after seeing results |
| High-pass | `raw.filter(l_freq=1.0, h_freq=None)` on continuous data. The automatic transition is 1 Hz, giving roughly 3.3 s or 3300 taps at 1000 Hz with firwin | DC amplifier with no online high-pass (PMC); filter defaults (MNE docs) | 0.1 Hz: the tutorial shows 0.1 Hz can leave drifts. Filtering each 2-s epoch separately: edge artifacts on every epoch |
| Notch | `raw.notch_filter(freqs=[50, 100])` before resampling (100 Hz is still below the 125 Hz Nyquist at 250 Hz) | Line-noise section of the MNE tutorial | Omitting it. With 0.5 Hz bins and a Hamming window, leakage from 50 Hz into the 30–45 Hz band is small but non-zero, and the choice should be fixed |
| Downsample | `raw.resample(sfreq=250, method="polyphase")`, applied to Raw after filtering. Resampling Raw is safe here because fixed-length epochs use no events, so event jitter does not matter | MNE resampling section | Naive slicing (`data[:, ::4]`) without anti-aliasing. EMG and line harmonics between 125 and 500 Hz would fold down, e.g. 200 Hz aliases to 50 Hz. Also reject 100 Hz targets (the Nyquist would sit at the line frequency) and 200 Hz targets (2500/200 is not an integer for LEMON) |
| Epoching | `make_fixed_length_epochs(raw, duration=2.0, overlap=0.0, preload=True, reject_by_annotation=True)`, giving 90 epochs per 3-min block | MNE doc | Overlapping epochs counted as independent samples in statistics |
| Rejection | `epochs.drop_bad(reject=dict(eeg=150e-6), flat=dict(eeg=1e-6))` with the threshold fixed in the config (the MNE example uses 100 µV). Require at least 30 clean epochs (60 s) per recording, otherwise exclude it, decided a priori | MNE tutorial; values depend on the dataset | Tuning thresholds per condition after seeing attack results |
| Optional automatic rejection | `AutoReject(cv=10, random_state=SEED)` fitted per recording. It uses no labels, so no cross-subject leak. Needs a montage for interpolation (PLAUSIBLE) | Jas et al. 2017; autoreject docs | Fitting autoreject on pooled data across subjects; much more compute (Section 4) |
| PSD | `epochs.compute_psd(method="welch", fmin=1.0, fmax=45.0, n_fft=500, n_per_seg=500, n_overlap=0, window="hamming", exclude="bads")`. Resolution Δf = 250/500 = 0.5 Hz, giving 89 bins from 1 to 45 Hz | MNE Epochs and Welch docs | Leaving `method` at its default (multitaper is silently used, which makes the Welch configuration meaningless) |
| Bands | δ 1–4, θ 4–8, α 8–13, β 13–30, γ 30–45 Hz, as half-open intervals [lo, hi) on the 0.5 Hz grid | IFCN glossary, Groppe 2013, Babiloni 2021; upper limit set by the notch and EMG (Shackman 2010) | Individualised bands such as individual alpha frequency, unless pre-registered. Gamma up to 80 Hz, which is dominated by EMG at rest |
| Power type | Store both absolute power (V²/Hz integrated over the band, times Δf) and relative power (band divided by the 1–45 Hz total). Pre-register which is the template and which is secondary | Inference: absolute power carries scale differences such as skull, impedance and gain, which may correlate with sex and age; relative power removes overall scale | Choosing the power type after seeing which leaks more |
| Transform | log10 of absolute band power (PLAUSIBLE: power is positive and right-skewed). Relative power can be logit-transformed or left as is | — | Raw power fed to linear models |
| Aggregation | Median across clean epochs of log10 band power, giving one template of 64 × 5 = 320 values per recording (640 with relative power) | Robust to residual artifacts (inference) | Treating epochs as samples in attacker training without subject grouping |
| Normalisation | `Pipeline([("scale", StandardScaler()), ("clf", ...)])` inside each training fold | sklearn pitfalls | z-scoring features over the full dataset before splitting |
| Caching | `joblib.Memory(location=cache_dir/<config_sha>)` around `compute_features(bids_path_str, cfg_json)`, plus explicit `.npz` per recording | joblib doc | A cache keyed only on the file name: a stale cache survives config changes |

- **RECOMMENDATION (cache key).** `cfg_sha = sha256(json.dumps(cfg, sort_keys=True) + mne.__version__ + mne_bids.__version__ + numpy.__version__ + scipy.__version__ + dataset_version)[:12]`.
  - Store `features/<cfg_sha>/sub-XXX_ses-Y_task-Z.npz` with `np.savez_compressed`, holding the band-power array, `ch_names`, band edges, the number of kept epochs, and the drop log.
  - Also store one consolidated Parquet or CSV template table per hash (Parquet needs pyarrow).
  - Do not use `preload="auto"` in MNE 1.13 without a cleanup plan, because that cache has no size limit (VERIFIED).
- **Inference.** Because there are no events, MNE's warning about event jitter from resampling Raw does not apply. Filtering and resampling the continuous Raw is therefore both safe and cheaper than processing each epoch, and it avoids the per-epoch edge artifacts that MNE warns about.
- **Inference.** With `n_per_seg = n_fft = 500`, Welch reduces to a single Hamming-windowed periodogram per 2-s epoch. The variance reduction comes from aggregating across the 90 epochs. The alternative (`n_per_seg=250`, `n_overlap=125`) gives 1 Hz resolution with averaging inside each epoch. Both are legitimate, but the choice must be fixed in advance.
- **Inference.** The delta and gamma bands are where Shackman et al. found residual ocular and muscle activity. An attacker that infers sex or age mainly from frontal delta or temporal gamma may be exploiting EOG or EMG rather than neural signals. Add a pre-registered sensitivity analysis that drops these two bands.
- **Inference.** LEMON's age distribution is bimodal (20–35 and 59–77). Age regression there is close to a two-group problem, so R² will look larger and MAE will not be comparable with DVS (20–70, continuous). Use LEMON's own raw 2500 Hz data with the same pipeline (resampled by a factor of 10) rather than its 250 Hz preprocessed release, which uses a different pipeline. Restrict to the channels that both montages share.

Minimal code sketch (**RECOMMENDATION**). Names and parameters marked VERIFIED were checked in the docs above. `raw.pick("eeg")` and `spectrum.get_data(return_freqs=True)` were not opened this session and are **PLAUSIBLE**.
```python
raw = mne_bids.read_raw_bids(bids_path, on_ch_mismatch="raise")      # VERIFIED
raw.load_data()
raw.pick("eeg")                                                       # PLAUSIBLE
raw.filter(l_freq=1.0, h_freq=None)                                   # VERIFIED params
raw.notch_filter(freqs=[50.0, 100.0])                                 # VERIFIED usage
raw.resample(sfreq=250.0, method="polyphase")                         # VERIFIED usage
ep = mne.make_fixed_length_epochs(raw, duration=2.0, overlap=0.0,
                                  preload=True, reject_by_annotation=True)  # VERIFIED
ep.drop_bad(reject=dict(eeg=cfg.reject_uv*1e-6), flat=dict(eeg=1e-6)) # VERIFIED usage
spec = ep.compute_psd(method="welch", fmin=1.0, fmax=45.0, n_fft=500,
                      n_per_seg=500, n_overlap=0, window="hamming",
                      exclude="bads")                                 # VERIFIED
psd, freqs = spec.get_data(return_freqs=True)                         # PLAUSIBLE
```

### Gaps
- MNE's documentation does not describe what `read_raw_edf` does when physical min equals physical max, or when the two are swapped. Only the source code and a 2020 issue were checked. The real DVS EDF headers (physical range, unit strings, number of channels including any EOG) were not inspected.
- I did not check DVS-specific BIDS details: task, run and session naming, whether FCz is included as a channel, and the dataset version (1.0.2 comes from a WebSearch summary only, so it is PLAUSIBLE).
- I did not open MNE's doc pages for `Raw.notch_filter`, `Raw.resample`, `set_eeg_reference` or `EpochsSpectrum.get_data`; the parameter names come from the tutorial snippets.
- The autoreject `fit_transform` API and its montage requirement were not checked.
- I found no single primary source that justifies log-transforming band power for ML. This is common practice (PLAUSIBLE).

---

## 4. Compute and storage estimates (formula-based; all numbers are my own arithmetic, so the inputs are labelled)

### Takeaway
Raw DVS EEG is about 92 MB per 3-minute block in float64 at 1000 Hz, and the full EDF corpus is roughly 75 GB if all 4 blocks of all 816 sessions are downloaded. Templates are tiny: about 17 MB for every recording. Single-core preprocessing is roughly 1–2 hours without autoreject. Autoreject and nested-CV permutation tests are what can blow up the compute budget.

### Cited Findings
- **VERIFIED** (PMC). DVS: 608 baseline participants and 208 follow-up, 64 channels, 1000 Hz, 3-minute EC and EO blocks recorded pre and post (4 blocks per session), EDF. — [Getzmann et al. 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11387823/)
- **VERIFIED** (Nature page). LEMON: 62 channels, 2500 Hz, 16 minutes of rest, about 216 participants with EEG, and a 250 Hz preprocessed release. — [Babayan et al. 2019](https://www.nature.com/articles/sdata2018308)
- **VERIFIED** (MNE filter doc). FIR length rule: 6.6/transition for firwin2, half that for firwin. The automatic high-pass transition is min(max(0.25·l_freq, 2), l_freq). — [mne.io.Raw.filter](https://mne.tools/dev/generated/mne.io.Raw.html)
- **VERIFIED** (permutation_test_score doc). The smallest attainable p-value is 1/(n_permutations+1). — [permutation_test_score](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.permutation_test_score.html)

### Inferences
Assumptions: C = 64 channels, f_s = 1000 Hz, T = 180 s per block, 4 blocks per session, EDF stored as 16-bit integers (2 B per value, the EDF standard), MNE in memory as float64 (8 B), target rate 250 Hz, 2-s epochs, 5 bands.

| Quantity | Formula | DVS value |
|---|---|---|
| Samples per block | C·f_s·T | 64·1000·180 = 11.52 M |
| RAM per block, float64 at 1000 Hz | ×8 B | **92.2 MB**. Expect a peak of about 3× (≈ 0.3 GB) during filtering because of copies (assumption) |
| EDF on disk per block | ×2 B | 23.0 MB, or 92.2 MB per 4-block session |
| Whole corpus on disk (upper bound) | 816 sessions × 92.2 MB | ≈ **56 GB baseline + 19 GB follow-up ≈ 75 GB** (not checked against the OpenNeuro listing) |
| RAM per block after resampling to 250 Hz | C·250·T·8 B | 23.0 MB |
| Epochs per block | T/2 s | 90 (non-overlapping) |
| Welch bins in 1–45 Hz at Δf = 0.5 Hz | (45−1)/0.5+1 | 89 |
| Per-epoch PSD cache, float32 | 90·64·89·4 B | 2.05 MB per block; ≈ 6.7 GB for all 3264 recordings (only if kept) |
| Per-recording mean PSD, float32 | 64·89·4 B | 22.8 KB; ≈ 74 MB total |
| Per-epoch band powers (5 absolute + 5 relative), float32 | 90·64·10·4 B | 230 KB; ≈ 0.75 GB total |
| Template features | C·B | 320 (absolute) or 640 (absolute + relative) |
| All templates, float64 | 3264·640·8 B | ≈ **16.7 MB** |
| LEMON raw in RAM, float64 at 2500 Hz | 62·2500·960·8 B | **1.19 GB per subject**. Resample on load, or process per 60-s block; 119 MB at 250 Hz |

- **Estimate (UNVERIFIED; benchmark on 5–10 subjects first).** Per DVS block on a 4-core laptop:
  - Reading the EDF: under 1 s.
  - 1 Hz FIR high-pass at 1000 Hz (about 3300 taps, overlap-add FFT, 64 channels): about 0.2–1 s.
  - Notch: a similar amount.
  - Polyphase resampling by a factor of 4: under 0.5 s.
  - Epoching, rejection and Welch (5760 FFTs of 500 points): under 0.2 s.
  - So about 1–3 s per block, or 5–12 s per session. That is about 1–2.5 hours single-process for all 2432 baseline blocks, or 20–40 minutes with 4 parallel jobs across subjects.
- **Estimate (UNVERIFIED).** Autoreject (10-fold CV, Bayesian optimisation over thresholds, and interpolation candidates) is likely to dominate, at tens of seconds to minutes per block. Budget up to a day of CPU for 2432 blocks, or apply it only as a pre-registered sensitivity analysis.
- **Estimate (UNVERIFIED; formula given).**
  - Attacker CV cost is n_outer·(n_inner·n_grid + 1)·t_fit. With 5·(5·6+1) = 155 fits and t_fit ≈ 0.1 s (logistic regression on about 2000 × 640), one nested CV takes about 15 s.
  - Permutation tests multiply this by n_perm. 1000 permutations take about 4 hours per test, and 24 tests take about 100 core-hours.
  - Mitigations: fix the hyperparameters a priori for the permutation runs (non-nested, about 6 fits per permutation), use ridge or logistic regression with warm starts, run with `n_jobs=-1`, or make bootstrap CIs the primary inference and use permutations only for the confirmatory family.
- **Estimate.** EER bootstrap: about 608 × 608 ≈ 370k scores per condition. With `det_curve` at roughly 0.1 s per evaluation, 2000 resamples × 12 conditions comes to about 40 minutes.

### Gaps
- I did not obtain the real OpenNeuro size of ds005385 or the actual EDF channel count and digital resolution, so the disk numbers are formula upper bounds.
- I found no published runtime benchmarks for MNE filtering or autoreject on hardware like this. All CPU times are guesses to be replaced by a pilot run.

---

## 5. Reproducibility: seeds, single pre-committed config, environment pinning, current versions

### Takeaway
Pin `mne==1.13.2`, `mne-bids==0.20.0`, `scikit-learn==1.9.1` and `autoreject==0.5.2`; all four need Python ≥ 3.11. Put every parameter in one versioned config file and commit it before any result is computed. Give sklearn integer seeds derived from a single master seed, use the same integer seed for CV splitters in all conditions, and never call the global `np.random.seed`.

### Cited Findings
- **VERIFIED** (PyPI, live fetch):
  - mne 1.13.2, released 2026-09-11, Python ≥ 3.11 — [PyPI mne](https://pypi.org/project/mne/)
  - mne-bids 0.20.0, released 2026-09-28, Python ≥ 3.11 — [PyPI mne-bids](https://pypi.org/project/mne-bids/)
  - scikit-learn 1.9.1, released 2026-09-10, Python ≥ 3.11 — [PyPI scikit-learn](https://pypi.org/project/scikit-learn/)
  - autoreject 0.5.2, released 2026-11-04, Python ≥ 3.11 — [PyPI autoreject](https://pypi.org/project/autoreject/)
- **VERIFIED** (doc page titles). joblib documentation is at 1.6.0 and statsmodels documentation at 0.15.0 (PyPI not checked for these two). — [joblib.Memory](https://joblib.readthedocs.io/en/stable/generated/joblib.Memory.html); [statsmodels](https://www.statsmodels.org/stable/generated/statsmodels.stats.multitest.multipletests.html)
- **VERIFIED** (sklearn common pitfalls).
  - For results that repeat across runs, remove every `random_state=None`.
  - Declare one RNG at the top of the script and pass it down.
  - Integers give identical randomness in every `fit`/`split` call, whereas RandomState instances advance on every call.
  - For CV splitters, integers are usually safer because they allow fold-to-fold comparison.
  - For estimators, an instance lets the RNG vary across folds and gives more robust CV.
  - Global `np.random.seed(0)` is not recommended.
  - [Common pitfalls §12.3](https://scikit-learn.org/stable/common_pitfalls.html)
- **VERIFIED** (arXiv abstract). Model info sheets were proposed to catch leakage before publication. — [Kapoor & Narayanan](https://arxiv.org/abs/2207.07048)

### Inferences
- **RECOMMENDATION.** Keep one `config.yaml` (or JSON) that covers:
  - Data: dataset and version, blocks used for enrolment and probe, inclusion and exclusion rules, minimum clean epochs.
  - Preprocessing: reference, filter edges, notch, target rate, epoch length and overlap, reject and flat thresholds, autoreject on or off, Welch parameters, band edges, power type, transform and aggregation.
  - Models: models and hyperparameter grids, CV folds.
  - Statistics: bootstrap B, number of permutations, CI type, EER interpolation rule, correction method and family definitions, equivalence margins.
  - Seeds.

  Commit the config (and optionally tag it, or post an OSF pre-registration) before running the full analysis. Write its git hash and `cfg_sha` into every results file.
- **RECOMMENDATION.**
  - Seeds: `ss = np.random.SeedSequence(MASTER_SEED)` and `seeds = ss.generate_state(8)` (both **PLAUSIBLE**; numpy docs not opened). Assign `seeds[0]` to the outer CV splitter (shared by all 12 conditions), `seeds[1]` to the inner splitter, `seeds[2]` to bootstrap resampling, `seeds[3]` to permutations, and `seeds[4]` to key generation for the protection schemes, each converted with `int(...)`.
  - sklearn's `random_state` takes an int or a RandomState instance (VERIFIED on the StratifiedGroupKFold page). Pass ints rather than numpy `Generator` objects.
- **RECOMMENDATION.** Ship both `environment.yml` (conda-forge, Python 3.11 or 3.12) and `requirements.txt` with `==` pins for mne, mne-bids, scikit-learn, autoreject, numpy, scipy, pandas, pyarrow, joblib and statsmodels. Record `mne.sys_info()` output (PLAUSIBLE function) in the results folder. Pin the dataset with DataLad (`datalad install` of the OpenNeuro ds005385 sibling at a tag) or record its OpenNeuro version and snapshot.
- **RECOMMENDATION.** Use a model info sheet in the Kapoor & Narayanan style as the reporting checklist. It should record, per condition: split unit, where preprocessing was fitted, hyperparameter selection, whether any test data was seen, and the baselines.

### Gaps
- I did not open the numpy `SeedSequence`/`Generator` docs or check whether sklearn 1.9 accepts numpy Generators.
- I did not check the exact pinned versions of numpy and scipy compatible with mne 1.13.2.
- I did not check whether an OpenNeuro-hosted DataLad sibling exists for ds005385, or under what URL.

---

## 6. Software and data-infrastructure citations

### Takeaway
All requested software and data references, plus the methods papers, resolved to the correct records: 23 of 23 matched in the Scholar Sidekick audit, with no retractions. Two caveats. Crossref holds only the first author for Gramfort 2013, so the full list was taken from the Frontiers page. The scikit-learn JMLR paper has no DOI; it was verified through its JMLR page and audited through its arXiv version, giving a year mismatch of 2012 versus 2011.

### Cited Findings
- **VERIFIED** (Frontiers page). Gramfort, Luessi, Larson, Engemann, Strohmeier, Brodbeck, Goj, Jas, Brooks, Parkkonen, Hämäläinen, "MEG and EEG data analysis with MNE-Python", Front. Neurosci. 7:267 (2013). — [Frontiers](https://www.frontiersin.org/journals/neuroscience/articles/10.3389/fnins.2013.00267/full)
- **VERIFIED** (JMLR page). Pedregosa et al., "Scikit-learn: Machine Learning in Python", JMLR 12(85):2825–2830 (2011), 16 authors. — [JMLR v12 pedregosa11a](https://www.jmlr.org/papers/v12/pedregosa11a.html)
- **VERIFIED** (audit and Crossref metadata via exportCitation):
  - Appelhoff et al. 2019, JOSS 4(44):1896
  - Pernet et al. 2019, Sci. Data 6 (article 103; the article number comes from background knowledge and is PLAUSIBLE)
  - Markiewicz et al. 2021, eLife 10:e71774
  - Halchenko et al. 2021, JOSS 6(63):3262
  - Jas et al. 2017, NeuroImage 159:417–429
  - Getzmann et al. 2024, Sci. Data 11:988 (article number from PMC metadata)
  - Babayan et al. 2019, Sci. Data 6:180308
  - [MNE-BIDS](https://doi.org/10.21105/joss.01896); [EEG-BIDS](https://doi.org/10.1038/s41597-019-0104-8); [OpenNeuro](https://doi.org/10.7554/eLife.71774); [DataLad](https://doi.org/10.21105/joss.03262); [autoreject](https://doi.org/10.1016/j.neuroimage.2017.06.030)

### Inferences
- **RECOMMENDATION.** In the paper's "Software and data" paragraph, cite the following. MNE-Python and MNE-BIDS for preprocessing and I/O. EEG-BIDS for the data format. OpenNeuro (plus the ds005385 accession and version) for hosting. DataLad, if used for retrieval. scikit-learn for models and CV. autoreject, only if it is used. Also give the Getzmann 2024 dataset paper and the LEMON paper (Babayan 2019) as the data descriptors.

### Gaps
- See the "References that could not be verified" section below.

---

## Verified references

Audit verdicts come from Scholar Sidekick `auditBibliography`: 23 entries in 3 calls, 23 matched, 0 mismatched, 0 not found, 0 retracted. IEEE and ACM strings below are copied verbatim from `formatCitation`. Where the tool output is incomplete, a manual correction note follows. Tags: seminal / recent (2022+) / software.

### 1. brookshire2024data
```bibtex
@article{brookshire2024data,
  author  = {Brookshire, Geoffrey and Kasper, Jake and Blauch, Nicholas M. and Wu, Yunan Charles and Glatt, Ryan and Merrill, David A. and Gerrol, Spencer and Yoder, Keith J. and Quirk, Colin and Lucero, Ch{\'e}},
  title   = {Data leakage in deep learning studies of translational {EEG}},
  journal = {Frontiers in Neuroscience},
  year    = {2024}, volume = {18}, pages = {1373515},
  doi     = {10.3389/fnins.2024.1373515}
}
```
- IEEE (tool): G. Brookshire, et al., "Data leakage in deep learning studies of translational EEG", Front. Neurosci., vol. 18, 2024. doi: 10.3389/fnins.2024.1373515. *(Manual note: add "Art. no. 1373515".)*
- ACM (tool): Geoffrey Brookshire, Jake Kasper, Nicholas M. Blauch, Yunan Charles Wu, Ryan Glatt, David A. Merrill, Spencer Gerrol, Keith J. Yoder, Colin Quirk, and Ché Lucero. 2024. Data leakage in deep learning studies of translational EEG. Front. Neurosci. 18, (2024). https://doi.org/10.3389/fnins.2024.1373515
- Verdict: matched (high), not retracted.
- Takeaway: if segments of the same subject sit in both train and test, DNN-EEG accuracy jumps from chance to near-perfect, and most surveyed papers split this way.
- Supports: Methods, evaluation protocol (subject-disjoint splits). Tags: recent.

### 2. saeb2017need
```bibtex
@article{saeb2017need,
  author  = {Saeb, Sohrab and Lonini, Luca and Jayaraman, Arun and Mohr, David C. and Kording, Konrad P.},
  title   = {The need to approximate the use-case in clinical machine learning},
  journal = {GigaScience},
  year    = {2017}, volume = {6}, number = {5}, pages = {1--9},
  doi     = {10.1093/gigascience/gix019}
}
```
- IEEE (tool): S. Saeb, L. Lonini, A. Jayaraman, D. C. Mohr, K. P. Kording, "The need to approximate the use-case in clinical machine learning", GigaScience, vol. 6, no. 5, 2017. doi: 10.1093/gigascience/gix019. *(Manual note: pp. 1–9 per PMC.)*
- ACM (tool): Sohrab Saeb, Luca Lonini, Arun Jayaraman, David C. Mohr, and Konrad P. Kording. 2017. The need to approximate the use-case in clinical machine learning. GigaScience 6, 5 (2017). https://doi.org/10.1093/gigascience/gix019
- Verdict: matched (high), not retracted.
- Takeaway: record-wise CV greatly overstates accuracy compared with subject-wise CV, and close to half of the surveyed papers used it.
- Supports: Methods, evaluation protocol. Tags: seminal.

### 3. kapoor2023leakage
```bibtex
@article{kapoor2023leakage,
  author  = {Kapoor, Sayash and Narayanan, Arvind},
  title   = {Leakage and the reproducibility crisis in machine-learning-based science},
  journal = {Patterns},
  year    = {2023}, volume = {4}, number = {9}, pages = {100804},
  doi     = {10.1016/j.patter.2023.100804}
}
```
- IEEE (tool): S. Kapoor, A. Narayanan, "Leakage and the reproducibility crisis in machine-learning-based science", Patterns, vol. 4, no. 9, p. 100804, 2023. doi: 10.1016/j.patter.2023.100804.
- ACM (tool): Sayash Kapoor and Arvind Narayanan. 2023. Leakage and the reproducibility crisis in machine-learning-based science. Patterns 4, 9 (2023), 100804. https://doi.org/10.1016/j.patter.2023.100804
- Verdict: matched (high), not retracted.
- Takeaway: leakage is widespread across 17 fields and 329 papers; an 8-type taxonomy and model info sheets are proposed as a remedy.
- Supports: Threats to validity, reporting checklist. Tags: recent.

### 4. varoquaux2018cross
```bibtex
@article{varoquaux2018cross,
  author  = {Varoquaux, Ga{\"e}l},
  title   = {Cross-validation failure: Small sample sizes lead to large error bars},
  journal = {NeuroImage},
  year    = {2018}, volume = {180}, pages = {68--77},
  doi     = {10.1016/j.neuroimage.2017.06.061}
}
```
- IEEE (tool): G. Varoquaux, "Cross-validation failure: Small sample sizes lead to large error bars", NeuroImage, vol. 180, pp. 68–77, 2018. doi: 10.1016/j.neuroimage.2017.06.061.
- ACM (tool): Gaël Varoquaux. 2018. Cross-validation failure: Small sample sizes lead to large error bars. NeuroImage 180, (2018), 68–77. https://doi.org/10.1016/j.neuroimage.2017.06.061
- Verdict: matched (high), not retracted.
- Takeaway: CV accuracy at around 100 samples is uncertain by roughly ±10%, and the fold standard error hides this.
- Supports: Statistical analysis (CIs, sample-size caveats). Tags: seminal.

### 5. bolle2004error
```bibtex
@article{bolle2004error,
  author  = {Bolle, Ruud M. and Ratha, Nalini K. and Pankanti, Sharath},
  title   = {Error analysis of pattern recognition systems---the subsets bootstrap},
  journal = {Computer Vision and Image Understanding},
  year    = {2004}, volume = {93}, number = {1}, pages = {1--33},
  doi     = {10.1016/j.cviu.2003.08.002}
}
```
- IEEE (tool): R. M. Bolle, N. K. Ratha, S. Pankanti, "Error analysis of pattern recognition systems—the subsets bootstrap", Computer Vision and Image Understanding, vol. 93, no. 1, pp. 1–33, 2004. doi: 10.1016/j.cviu.2003.08.002.
- ACM (tool): Ruud M. Bolle, Nalini K. Ratha, and Sharath Pankanti. 2004. Error analysis of pattern recognition systems—the subsets bootstrap. Computer Vision and Image Understanding 93, 1 (2004), 1–33. https://doi.org/10.1016/j.cviu.2003.08.002
- Verdict: matched (high), not retracted.
- Takeaway: confidence regions for biometric error rates should be computed by resampling whole subject-wise subsets of scores, so that score dependence is respected.
- Supports: Statistical analysis (EER CIs). Tags: seminal.

### 6. combrisson2015exceeding
```bibtex
@article{combrisson2015exceeding,
  author  = {Combrisson, Etienne and Jerbi, Karim},
  title   = {Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy},
  journal = {Journal of Neuroscience Methods},
  year    = {2015}, volume = {250}, pages = {126--136},
  doi     = {10.1016/j.jneumeth.2015.01.010}
}
```
- IEEE (tool): E. Combrisson, K. Jerbi, "Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy", Journal of Neuroscience Methods, vol. 250, pp. 126–136, 2015. doi: 10.1016/j.jneumeth.2015.01.010.
- ACM (tool): Etienne Combrisson and Karim Jerbi. 2015. Exceeding chance level by chance: The caveat of theoretical chance levels in brain signal classification and statistical assessment of decoding accuracy. Journal of Neuroscience Methods 250, (2015), 126–136. https://doi.org/10.1016/j.jneumeth.2015.01.010
- Verdict: matched (high), not retracted.
- Takeaway: nominal chance levels mislead at finite n; use binomial or permutation thresholds.
- Supports: Statistical analysis (chance level, permutation tests). Tags: seminal.

### 7. benjamini1995controlling
```bibtex
@article{benjamini1995controlling,
  author  = {Benjamini, Yoav and Hochberg, Yosef},
  title   = {Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing},
  journal = {Journal of the Royal Statistical Society: Series B (Methodological)},
  year    = {1995}, volume = {57}, number = {1}, pages = {289--300},
  doi     = {10.1111/j.2517-6161.1995.tb02031.x}
}
```
- IEEE (tool): Y. Benjamini, Y. Hochberg, "Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing", Journal of the Royal Statistical Society Series B: Statistical Methodology, vol. 57, no. 1, pp. 289–300, 1995. doi: 10.1111/j.2517-6161.1995.tb02031.x.
- ACM (tool): Yoav Benjamini and Yosef Hochberg. 1995. Controlling the False Discovery Rate: A Practical and Powerful Approach to Multiple Testing. Journal of the Royal Statistical Society Series B: Statistical Methodology 57, 1 (1995), 289–300. https://doi.org/10.1111/j.2517-6161.1995.tb02031.x
- Verdict: matched (high), not retracted.
- Takeaway: the FDR step-up procedure is used for the exploratory family of condition tests.
- Supports: Statistical analysis (multiple comparisons). Tags: seminal.

### 8. martin1997det
```bibtex
@inproceedings{martin1997det,
  author    = {Martin, Alvin and Doddington, George and Kamm, Terri and Ordowski, Mark and Przybocki, Mark},
  title     = {The {DET} curve in assessment of detection task performance},
  booktitle = {Proc. 5th European Conference on Speech Communication and Technology (Eurospeech 1997)},
  year      = {1997}, pages = {1895--1898},
  doi       = {10.21437/Eurospeech.1997-504}
}
```
- IEEE (tool): A. Martin, G. Doddington, T. Kamm, M. Ordowski, M. Przybocki, "The DET curve in assessment of detection task performance", 5th European Conference on Speech Communication and Technology (Eurospeech 1997), pp. 1895–1898, 1997. doi: 10.21437/Eurospeech.1997-504.
- ACM (tool): Alvin Martin, George Doddington, Terri Kamm, Mark Ordowski, and Mark Przybocki. 1997. The DET curve in assessment of detection task performance. 5th European Conference on Speech Communication and Technology (Eurospeech 1997) (1997), 1895–1898. https://doi.org/10.21437/Eurospeech.1997-504
- Verdict: matched (high). The only mismatch was cosmetic: the container name has a "Proc." prefix. Not retracted.
- Takeaway: DET curves show the trade-off between false accepts and false rejects and are preferred to ROC curves for detection tasks; the EER is read off where the two error rates are equal.
- Supports: Metrics (EER/DET). Tags: seminal.

### 9. jas2017autoreject
```bibtex
@article{jas2017autoreject,
  author  = {Jas, Mainak and Engemann, Denis A. and Bekhti, Yousra and Raimondo, Federico and Gramfort, Alexandre},
  title   = {Autoreject: Automated artifact rejection for {MEG} and {EEG} data},
  journal = {NeuroImage},
  year    = {2017}, volume = {159}, pages = {417--429},
  doi     = {10.1016/j.neuroimage.2017.06.030}
}
```
- IEEE (tool): M. Jas, D. A. Engemann, Y. Bekhti, F. Raimondo, A. Gramfort, "Autoreject: Automated artifact rejection for MEG and EEG data", NeuroImage, vol. 159, pp. 417–429, 2017. doi: 10.1016/j.neuroimage.2017.06.030.
- ACM (tool): Mainak Jas, Denis A. Engemann, Yousra Bekhti, Federico Raimondo, and Alexandre Gramfort. 2017. Autoreject: Automated artifact rejection for MEG and EEG data. NeuroImage 159, (2017), 417–429. https://doi.org/10.1016/j.neuroimage.2017.06.030
- Verdict: matched (high), not retracted.
- Takeaway: peak-to-peak rejection and repair thresholds are learned by cross-validation instead of being hand-set.
- Supports: Preprocessing (artifact handling). Tags: software, seminal.

### 10. gramfort2013meg
```bibtex
@article{gramfort2013meg,
  author  = {Gramfort, Alexandre and Luessi, Martin and Larson, Eric and Engemann, Denis A. and Strohmeier, Daniel and Brodbeck, Christian and Goj, Roman and Jas, Mainak and Brooks, Teon and Parkkonen, Lauri and H{\"a}m{\"a}l{\"a}inen, Matti},
  title   = {{MEG} and {EEG} data analysis with {MNE-Python}},
  journal = {Frontiers in Neuroscience},
  year    = {2013}, volume = {7}, pages = {267},
  doi     = {10.3389/fnins.2013.00267}
}
```
- IEEE (tool): A. Gramfort, "MEG and EEG data analysis with MNE-Python", Front. Neurosci., vol. 7, 2013. doi: 10.3389/fnins.2013.00267. *(Manual correction, author list from the Frontiers page: A. Gramfort, M. Luessi, E. Larson, D. A. Engemann, D. Strohmeier, C. Brodbeck, R. Goj, M. Jas, T. Brooks, L. Parkkonen, and M. Hämäläinen, "MEG and EEG data analysis with MNE-Python," Front. Neurosci., vol. 7, Art. no. 267, 2013, doi: 10.3389/fnins.2013.00267.)*
- ACM (tool): Alexandre Gramfort. 2013. MEG and EEG data analysis with MNE-Python. Front. Neurosci. 7, (2013). https://doi.org/10.3389/fnins.2013.00267 *(Same correction: Crossref record lists only the first author.)*
- Verdict: matched (high), not retracted.
- Takeaway: the reference paper for the open-source MNE-Python M/EEG analysis package.
- Supports: Software and preprocessing. Tags: software, seminal.

### 11. appelhoff2019mne
```bibtex
@article{appelhoff2019mne,
  author  = {Appelhoff, Stefan and Sanderson, Matthew and Brooks, Teon and van Vliet, Marijn and Quentin, Romain and Holdgraf, Chris and Chaumon, Maximilien and Mikulan, Ezequiel and Tavabi, Kambiz and H{\"o}chenberger, Richard and Welke, Dominik and Brunner, Clemens and Rockhill, Alexander and Larson, Eric and Gramfort, Alexandre and Jas, Mainak},
  title   = {{MNE-BIDS}: Organizing electrophysiological data into the {BIDS} format and facilitating their analysis},
  journal = {Journal of Open Source Software},
  year    = {2019}, volume = {4}, number = {44}, pages = {1896},
  doi     = {10.21105/joss.01896}
}
```
- IEEE (tool): S. Appelhoff, et al., "MNE-BIDS: Organizing electrophysiological data into the BIDS format and facilitating their analysis", JOSS, vol. 4, no. 44, p. 1896, 2019. doi: 10.21105/joss.01896.
- ACM (tool): Stefan Appelhoff, Matthew Sanderson, Teon Brooks, Marijn van Vliet, Romain Quentin, Chris Holdgraf, Maximilien Chaumon, Ezequiel Mikulan, Kambiz Tavabi, Richard Höchenberger, Dominik Welke, Clemens Brunner, Alexander Rockhill, Eric Larson, Alexandre Gramfort, and Mainak Jas. 2019. MNE-BIDS: Organizing electrophysiological data into the BIDS format and facilitating their analysis. JOSS 4, 44 (2019), 1896. https://doi.org/10.21105/joss.01896
- Verdict: matched (high), not retracted.
- Takeaway: the Python bridge that reads and writes BIDS-formatted M/EEG into MNE.
- Supports: Software and data loading. Tags: software.

### 12. pernet2019eeg
```bibtex
@article{pernet2019eeg,
  author  = {Pernet, Cyril R. and Appelhoff, Stefan and Gorgolewski, Krzysztof J. and Flandin, Guillaume and Phillips, Christophe and Delorme, Arnaud and Oostenveld, Robert},
  title   = {{EEG-BIDS}, an extension to the brain imaging data structure for electroencephalography},
  journal = {Scientific Data},
  year    = {2019}, volume = {6}, pages = {103},
  doi     = {10.1038/s41597-019-0104-8}
}
```
- IEEE (tool): C. R. Pernet, et al., "EEG-BIDS, an extension to the brain imaging data structure for electroencephalography", Sci Data, vol. 6, no. 1, 2019. doi: 10.1038/s41597-019-0104-8.
- ACM (tool): Cyril R. Pernet, Stefan Appelhoff, Krzysztof J. Gorgolewski, Guillaume Flandin, Christophe Phillips, Arnaud Delorme, and Robert Oostenveld. 2019. EEG-BIDS, an extension to the brain imaging data structure for electroencephalography. Sci Data 6, 1 (2019). https://doi.org/10.1038/s41597-019-0104-8
- Verdict: matched (high), not retracted. (The article number 103 is PLAUSIBLE; it is not in the tool record.)
- Takeaway: the community standard for organising EEG data with sidecar metadata.
- Supports: Data description. Tags: software (standard).

### 13. markiewicz2021openneuro
```bibtex
@article{markiewicz2021openneuro,
  author  = {Markiewicz, Christopher J. and Gorgolewski, Krzysztof J. and Feingold, Franklin and Blair, Ross and Halchenko, Yaroslav O. and Miller, Eric and Hardcastle, Nell and Wexler, Joe and Esteban, Oscar and Goncalves, Mathias and Jwa, Anita and Poldrack, Russell},
  title   = {The {OpenNeuro} resource for sharing of neuroscience data},
  journal = {eLife},
  year    = {2021}, volume = {10}, pages = {e71774},
  doi     = {10.7554/eLife.71774}
}
```
- IEEE (tool): C. J. Markiewicz, et al., "The OpenNeuro resource for sharing of neuroscience data", eLife, vol. 10, 2021. doi: 10.7554/eLife.71774.
- ACM (tool): Christopher J Markiewicz, Krzysztof J Gorgolewski, Franklin Feingold, Ross Blair, Yaroslav O Halchenko, Eric Miller, Nell Hardcastle, Joe Wexler, Oscar Esteban, Mathias Goncalves, Anita Jwa, and Russell Poldrack. 2021. The OpenNeuro resource for sharing of neuroscience data. eLife 10, (2021). https://doi.org/10.7554/eLife.71774
- Verdict: matched (high), not retracted.
- Takeaway: the open repository that hosts ds005385 in BIDS form.
- Supports: Data availability. Tags: software (infrastructure).

### 14. halchenko2021datalad
```bibtex
@article{halchenko2021datalad,
  author  = {Halchenko, Yaroslav and Meyer, Kyle and Poldrack, Benjamin and Solanky, Debanjum and Wagner, Adina and Gors, Jason and MacFarlane, Dave and Pustina, Dorian and Sochat, Vanessa and Ghosh, Satrajit and M{\"o}nch, Christian and Markiewicz, Christopher and Waite, Laura and Shlyakhter, Ilya and de la Vega, Alejandro and Hayashi, Soichi and H{\"a}usler, Christian and Poline, Jean-Baptiste and Kadelka, Tobias and Skyt{\'e}n, Kusti and Jarecka, Dorota and Kennedy, David and Strauss, Ted and Cieslak, Matt and Vavra, Peter and Ioanas, Horea-Ioan and Schneider, Robin and Pfl{\"u}ger, Mika and Haxby, James and Eickhoff, Simon and Hanke, Michael},
  title   = {{DataLad}: distributed system for joint management of code, data, and their relationship},
  journal = {Journal of Open Source Software},
  year    = {2021}, volume = {6}, number = {63}, pages = {3262},
  doi     = {10.21105/joss.03262}
}
```
- IEEE (tool): Y. Halchenko, et al., "DataLad: distributed system for joint management of code, data, and their relationship", JOSS, vol. 6, no. 63, p. 3262, 2021. doi: 10.21105/joss.03262.
- ACM (tool): Yaroslav Halchenko, Kyle Meyer, Benjamin Poldrack, Debanjum Solanky, Adina Wagner, Jason Gors, Dave MacFarlane, Dorian Pustina, Vanessa Sochat, Satrajit Ghosh, Christian Mönch, Christopher Markiewicz, Laura Waite, Ilya Shlyakhter, Alejandro de la Vega, Soichi Hayashi, Christian Häusler, Jean-Baptiste Poline, Tobias Kadelka, Kusti Skytén, Dorota Jarecka, David Kennedy, Ted Strauss, Matt Cieslak, Peter Vavra, Horea-Ioan Ioanas, Robin Schneider, Mika Pflüger, James Haxby, Simon Eickhoff, and Michael Hanke. 2021. DataLad: distributed system for joint management of code, data, and their relationship. JOSS 6, 63 (2021), 3262. https://doi.org/10.21105/joss.03262
- Verdict: matched (high), not retracted.
- Takeaway: version-controlled data retrieval that pins the exact dataset state used.
- Supports: Reproducibility. Tags: software, recent-adjacent (2021).

### 15. pedregosa2011scikit
```bibtex
@article{pedregosa2011scikit,
  author  = {Pedregosa, Fabian and Varoquaux, Ga{\"e}l and Gramfort, Alexandre and Michel, Vincent and Thirion, Bertrand and Grisel, Olivier and Blondel, Mathieu and Prettenhofer, Peter and Weiss, Ron and Dubourg, Vincent and Vanderplas, Jake and Passos, Alexandre and Cournapeau, David and Brucher, Matthieu and Perrot, Matthieu and Duchesnay, {\'E}douard},
  title   = {Scikit-learn: Machine Learning in {P}ython},
  journal = {Journal of Machine Learning Research},
  year    = {2011}, volume = {12}, number = {85}, pages = {2825--2830},
  note    = {No DOI; also arXiv:1201.0490}
}
```
- IEEE (tool, arXiv record): Pedregosa, Fabian, et al., "Scikit-learn: Machine Learning in Python", 2012. *(Manual correction from the JMLR page: F. Pedregosa et al., "Scikit-learn: Machine learning in Python," J. Mach. Learn. Res., vol. 12, no. 85, pp. 2825–2830, 2011.)*
- ACM (tool, arXiv record, which lists 19 authors including Müller, Nothman and Louppe): Pedregosa, Fabian, Varoquaux, Gaël, Gramfort, Alexandre, Michel, Vincent, Thirion, Bertrand, Grisel, Olivier, Blondel, Mathieu, Müller, Andreas, Nothman, Joel, Louppe, Gilles, Prettenhofer, Peter, Weiss, Ron, Dubourg, Vincent, Vanderplas, Jake, Passos, Alexandre, Cournapeau, David, Brucher, Matthieu, Perrot, Matthieu, and Duchesnay, Édouard. 2012. Scikit-learn: Machine Learning in Python. Retrieved from https://arxiv.org/abs/1201.0490 *(Manual correction: cite the JMLR 2011 version with its 16 authors, as above.)*
- Verdict: matched (medium). The only mismatch is the year (arXiv 2012 versus JMLR 2011). Not retracted.
- Takeaway: the reference for scikit-learn's estimators, Pipeline and CV splitters.
- Supports: Software and models. Tags: software, seminal.

### Additional references audited (matched, high, not retracted; no IEEE/ACM strings were generated, to stay within the rate limit)
- **roy2019deep**: Roy, Banville, Albuquerque, Gramfort, Falk, Faubert, "Deep learning-based electroencephalography analysis: a systematic review", *J. Neural Eng.* 16(5):051001, 2019, doi:10.1088/1741-2552/ab260c. Takeaway: a 156-paper DL-EEG review showing poor reproducibility. Section: Related work. Tags: seminal.
- **varma2006bias**: Varma & Simon, "Bias in error estimation when using cross-validation for model selection", *BMC Bioinformatics* 7:91, 2006, doi:10.1186/1471-2105-7-91. Takeaway: tuning and evaluating on the same CV is optimistically biased, so use nested CV (content PLAUSIBLE). Section: Evaluation protocol. Tags: seminal.
- **poldrack2020establishment**: Poldrack, Huckins & Varoquaux, "Establishment of Best Practices for Evidence for Prediction: A Review", *JAMA Psychiatry* 77(5):534–540, 2020, doi:10.1001/jamapsychiatry.2019.3671 (Crossref gives only first page 534). Takeaway: report out-of-sample metrics and use R² as defined, not squared correlation (content PLAUSIBLE). Section: Metrics.
- **welch1967use**: Welch, "The use of fast Fourier transform for the estimation of power spectra: A method based on time averaging over short, modified periodograms", *IEEE Trans. Audio Electroacoust.* 15(2):70–73, 1967, doi:10.1109/TAU.1967.1161901. Section: Feature extraction. Tags: seminal.
- **kane2017revised**: Kane et al., "A revised glossary of terms most commonly used by clinical electroencephalographers and updated proposal for the report format of the EEG findings. Revision 2017", *Clin. Neurophysiol. Pract.* 2:170–185, 2017, doi:10.1016/j.cnp.2017.07.002. The audit flagged that corrections exist (`hasCorrections=True`; a 2019 corrigendum). Section: Band definitions.
- **engemann2022reusable**: Engemann, Mellot, Höchenberger, Banville, Sabbagh, Gemein, Ball, Gramfort, "A reusable benchmark of brain-age prediction from M/EEG resting-state signals", *NeuroImage* 262:119521, 2022, doi:10.1016/j.neuroimage.2022.119521. Takeaway: a resting M/EEG brain-age benchmark, useful as an external reference for what age MAE is achievable (content not opened, PLAUSIBLE). Tags: recent.
- **getzmann2024resting**: Getzmann, Gajewski, Schneider, Wascher, "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up", *Sci. Data* 11:988, 2024, doi:10.1038/s41597-024-03797-w. The DVS dataset descriptor. Tags: recent.
- **babayan2019mind**: Babayan et al., "A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults", *Sci. Data* 6:180308, 2019, doi:10.1038/sdata.2018.308 (author list very long; complete list in the exportCitation output). The LEMON descriptor.

---

## References that could not be verified (or were verified only partially)

- **Holm, S. (1979)**, "A simple sequentially rejective multiple test procedure", *Scand. J. Statist.* 6(2):65–70. No DOI. I opened neither the JSTOR page nor the paper. The procedure is confirmed only indirectly by the statsmodels `method='holm'` description. UNVERIFIED as a citation.
- **Ojala & Garriga (2010)**, JMLR 11(62):1833–1863. VERIFIED on the JMLR page. It has no DOI, so it could not go through Scholar Sidekick.
- **ISO/IEC 19795-1:2021**. Scope VERIFIED on iso.org. Not a DOI-indexed work, so it was not audited. The full text was not accessed.
- **Cawley & Talbot (2010)**, JMLR 11:2079–2107, on over-fitting in model selection. Cited by the sklearn nested-CV example, but not opened. UNVERIFIED.
- Seen only as abstracts through Consensus; DOIs not checked with Scholar Sidekick:
  - Poh et al. 2007, IEEE TPAMI (joint user-specific and sample bootstraps)
  - Li et al. 2009, LNCS (second-level partition for FAR CIs)
  - Fallahi et al. 2025, arXiv preprint (BioQuake)
  - Del Pup et al. 2025, Comput. Biol. Med.
  - Aggul 2026, Front. Neuroinform.
  - Ugail et al. 2026, Sensors
  - Geethapriya & Pattabiraman 2026, Front. Neurosci.
  - Shackman et al. 2010, NeuroImage
  - Groppe et al. 2013, NeuroImage
  - Babiloni et al. 2021, Alzheimer's & Dementia
  - Newson & Thiagarajan 2019, Front. Hum. Neurosci.
  - Babiloni et al. 2019, Clin. Neurophysiol. (IFCN resting-state recommendations)
- **Kane et al. 2017**: theta, alpha and beta ranges not extracted from the page. Only the delta (0.1 to <4 Hz) and gamma (>30 to 80 Hz) entries are VERIFIED.
