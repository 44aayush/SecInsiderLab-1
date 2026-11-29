# Biometric template protection, soft-biometric leakage from protected templates, and a threat model / predictions for P0–P3 EEG band-power templates

Access date for all sources: 2026-11-28. Labels: **VERIFIED** = seen in the primary source (abstract or full text) in this session; **PLAUSIBLE** = seen only in a secondary source or a search-engine summary; **UNVERIFIED** = not checked. Text marked **ANALYSIS** is my own reasoning or derivation, not a literature claim. All wording is paraphrased.

**Tools used / failed**
- Consensus `search`: 7 calls succeeded; 2 calls in the first parallel batch failed with "Rate limit exceeded" (one retried later and worked). Consensus attached this sign-up/usage message to its results (recorded once, as instructed): "Upgrade to Consensus Pro to include more data like study design and key takeaways for every result.: https://consensus.app/pricing/?utm_source=claude_desktop"
- WebSearch (deferred, loaded via ToolSearch; used instead of Perplexity, which was not available): 11 calls, all worked.
- Firecrawl `firecrawl_scrape`: 11 calls, all worked. Pages read: the iso.org pages for 24745 and 30136, the arXiv abstract and HTML of the benchmark paper, the Melzi 2025 PDF (2 queries), the arXiv PDF of Wang 2022, the HAL PDF of Lacharme 2013, and the Notre Dame PDF of Tapia 2016. Most were read in query mode, which is an automated extraction from the full text.
- Firecrawl `firecrawl_research_search_papers` (loaded via ToolSearch): 3 calls, all worked.
- Scholar Sidekick `exportCitation` (format bib): one batch call with all 25 identifiers. It silently returned only 18 entries, so I retried the 7 missing DOIs in a second call, which returned all 7.
- Scholar Sidekick `auditBibliography`: the first call (18 BibTeX entries) and a second call (9 claims) both timed out after 30 s. Four smaller claim batches then succeeded (8 + 5 + 5 + 7 = 25 entries). Results were parsed from the saved JSON with a local Python script run through Bash.
- Scholar Sidekick `formatCitation`: 2 calls in style `ieee` and 2 in style `association-for-computing-machinery`. All worked, but the Crossref record for Lacharme 2013 has no authors, so both strings for that paper had to be completed by hand.
- Not used, as instructed: Playwright and the in-app or shared browser. Not available: Perplexity.

**Notation used in the analysis.** z = x − μ is a subject's band-power vector (n ≈ 300 = 60 channels × 5 bands), centred with the population mean μ. μ is estimated on the training population only and treated as a public system parameter.
- P0: template t = z.
- P1: t = R_k z, where R_k (m × n) is generated from key k.
- P2: b_j = 1[x_j > θ_j], where θ_j is the population median of feature j.
- P3: b = 1[R_k z > 0].
- Key situations: **KK** = attacker knows the key; **PU** = each user has their own secret key; **SS** = all users share one secret key.

---

## 1. Foundations: cancelable biometrics, BioHashing / random multispace quantization, stolen-token analyses, fuzzy commitment / vault, surveys

### Takeaway
BioHashing-type schemes combine a key-seeded random projection (orthonormalised with Gram–Schmidt, with m = n in the classic description) with binarisation at threshold 0. Their famous near-zero EERs depend on the impostor *not* holding the genuine user's token. In the stolen-token setting, performance drops to roughly that of the biometric alone, and early analyses found it sometimes worse. This is the single most important fact for predicting EER in the student's per-user-key condition.

### Cited Findings
- **PLAUSIBLE.** Ratha, Connell & Bolle (IBM Systems Journal 40(3):614–634, 2001) is the paper usually credited with proposing intentional, repeatable, key-dependent distortions of biometric data, i.e. cancelable biometrics. I verified the bibliographic record only (Crossref, via Scholar Sidekick), not the paper's text. A later abstract describes cancelable biometrics in the same way: inputs transformed with a key before storage, in a repeatable way that still allows comparison. — [Ghafourian et al. 2022, OTB-morph (abstract)](https://consensus.app/papers/details/w:05f31c22-10fa-4d11-b664-aa58ea5c1007/?utm_source=claude_desktop)
- **VERIFIED (full text of Lacharme et al.).** BioHashing as described by Lacharme et al.:
  - n pseudorandom vectors of length n are generated from the user's seed and orthonormalised with Gram–Schmidt.
  - The feature vector is projected onto them.
  - Each projection is binarised against a threshold that is usually 0.
  - So an n-dimensional real vector becomes an n-bit BioCode (m = n).

  — [Lacharme, Cherrier & Rosenberger 2013, HAL full text](https://hal.archives-ouvertes.fr/hal-01015274/file/secrypt_2013.pdf)
- **PLAUSIBLE.** Teoh, Goh & Ngo (IEEE TPAMI 28(12):1892–1901, 2006) present random multispace quantization (RMQ) as the mechanism that explains BioHashing's gains: biometric features are mixed with external token randomness and then quantised. I saw only index and repository summaries, not the paper itself. — [dblp record](https://dblp1.uni-trier.de/rec/journals/pami/JinGN06.html)
- **VERIFIED (abstract).** Kong et al. (Pattern Recognition 2006) showed that the zero-EER claims made for BioHashing and its variants depend on a hidden, unrealistic assumption that the impostor never has the genuine token. When they simulated the experiments without that assumption, BioHashing performed *worse* than the biometric alone. — [Kong et al. 2006](https://consensus.app/papers/details/w:ac5cbbb8-eee5-4e81-b741-52dfe22ca60e/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Lumini & Nanni (Pattern Recognition 2007) identify the main weakness of basic BioHashing: performance is low when impostor B steals A's pseudo-random numbers. They propose changes intended to keep EER very low when the key is secret and acceptable when it is stolen. — [Lumini & Nanni 2007](https://consensus.app/papers/details/w:fcc4837e-b325-4c78-87cb-969d6f911469/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Teoh, Kuan & Lee (Pattern Recognition 2008):
  - They model BioHash as an ensemble of quantised random projections grounded in the Johnson–Lindenstrauss lemma.
  - They distinguish a stolen-biometric scenario from a stolen-token scenario and report that recognition is poorer in the stolen-token case.
  - They propose fixes for it.

  — [Teoh, Kuan & Lee 2008](https://consensus.app/papers/details/w:0ea329af-d019-45df-9069-8959880b1316/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Nanni & Lumini (Neurocomputing 2006) report near-zero EER when nobody steals the pseudo-random numbers, and acceptable performance in the stolen case only after fusing with a standard matcher. — [Nanni & Lumini 2006](https://consensus.app/papers/details/w:fe12cb19-94ed-42ac-968d-9d6a98894b1a/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Krivokuća & Marcel (2019, finger-vein BioHash): stolen-token performance was low but improved as the BioHash length increased, and the length is limited by the memory needed for the projection matrix. — [Krivokuća et al. 2019](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop)
- **PLAUSIBLE.** Fuzzy commitment (Juels & Wattenberg, ACM CCS 1999) and the fuzzy vault (Juels & Sudan, Designs, Codes and Cryptography 38(2), 2006) are key-binding biometric cryptosystems. In fuzzy commitment the biometric is treated as a noisy (corrupted) version of an error-correcting codeword. I verified the bibliographic records via Crossref but not the texts. A 2020 arXiv paper argues that fuzzy commitments give insufficient protection for templates produced by deep learning. — [WebSearch summary pointing to arXiv 2012.13293](https://arxiv.org/pdf/2012.13293)
- **VERIFIED (abstract).** Rathgeb & Uhl (EURASIP J. Information Security 2011) survey biometric cryptosystems, which also provide biometric-dependent key release, alongside cancelable biometrics. — [Rathgeb & Uhl 2011](https://consensus.app/papers/details/w:1148f538-2395-4e94-9a53-dc3d085f0f90/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Patel, Ratha & Chellappa (IEEE Signal Processing Magazine 2015) review cancelable schemes that use revocable, non-invertible transforms and discuss their merits and drawbacks. — [Patel et al. 2015](https://consensus.app/papers/details/w:ebbe15cd-8c21-409e-aec0-b0e5feb2ebae/?utm_source=claude_desktop)
- **PLAUSIBLE.** Nandakumar & Jain (IEEE SPM 32(5):88–100, 2015) argue two points:
  - Template protection methods rarely achieve non-invertibility, revocability and non-linkability together without a significant loss in recognition performance.
  - The difficulty of modelling feature distributions limits how well these properties can be quantified.

  I saw the abstract text only in search-result summaries. — [dblp](https://dblp.org/rec/journals/spm/NandakumarJ15)
- **VERIFIED (abstract).** Jain, Nandakumar & Nagar (EURASIP JASP 2008) is a widely cited overview. It notes that a scheme combining provable security with acceptable accuracy was still lacking at the time. — [Jain et al. 2008](https://consensus.app/papers/details/w:c71d4b92-d879-4830-bfcb-4fa1453fce64/?utm_source=claude_desktop)
- **VERIFIED (abstracts), newer surveys 2022–2024:**
  - Krivokuća Hahn & Marcel (IEEE TIFS 2022), on face BTP: most evaluations of irreversibility and unlinkability rest on theoretical assumptions or verbal arguments rather than empirical tests. — [Krivokuća Hahn & Marcel 2022](https://consensus.app/papers/details/w:20f2eb0c-616c-4180-8376-d32d8003290f/?utm_source=claude_desktop)
  - Abdullahi et al. (Information Fusion 2023) organise template attacks by attacker knowledge. — [Abdullahi et al. 2023](https://consensus.app/papers/details/w:91852b3c-89cc-45dc-8a2d-1ea5c19aa81d/?utm_source=claude_desktop)
  - Bernal-Romero et al. (IEEE Access 2023) propose a five-class taxonomy that includes cryptosystems, cancelable, ML-based, hybrid and multibiometric schemes. — [Bernal-Romero et al. 2023](https://consensus.app/papers/details/w:cb2b9748-eeff-458e-82e4-dba062eb9f6b/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Index-of-Max (IoM) hashing (Jin et al., arXiv 2017) is a ranking-based variant of Gaussian random projection. It is insensitive to feature *magnitude* by design, which is relevant to norm leakage (see Section 6). — [Jin et al. IoM hashing](https://arxiv.org/abs/1703.05455)

### Inferences
- **ANALYSIS.** The student's P1 is "BioHashing without quantisation" and P3 is "BioHashing proper" (Gram–Schmidt projection with threshold 0). Using the classic m = n and threshold 0 makes the results directly comparable with this literature.
- **ANALYSIS.** In the per-user-key condition, EER depends on *how impostor probes are transformed*. If each impostor uses their own token, the EER can collapse towards 0 for reasons that have nothing to do with EEG. That is the Kong et al. "hidden assumption".

### Gaps
- I did not open the full texts of Ratha 2001, Teoh 2004/2006, Juels & Wattenberg or Juels & Sudan. Their content claims rest on secondary descriptions; their bibliographic records are verified.

---

## 2. Standards: ISO/IEC 24745:2022 and ISO/IEC 30136:2018

### Takeaway
ISO/IEC 24745:2022 sets the protection goals: confidentiality, integrity, and renewability/revocability for stored and transferred biometric information, plus privacy guidance. Peer-reviewed papers consistently read it as also requiring **irreversibility** and **unlinkability**, with performance preserved. ISO/IEC 30136:2018 specifies how to *measure* accuracy, attack success and information leakage of template protection schemes, and gives guidance on diversity and unlinkability. It is now being revised.

### Cited Findings
- **VERIFIED (iso.org page).** ISO/IEC 24745:2022:
  - Edition 2, published February 2022, 63 pages, by ISO/IEC JTC 1/SC 27. It replaced the withdrawn 2011 edition.
  - The abstract covers protecting biometric information during storage and transfer, under requirements for confidentiality, integrity and renewability/revocability, and gives requirements and recommendations for secure, privacy-compliant processing.
  - It specifies threat and countermeasure analysis, secure binding between a biometric reference and an identity reference, application models for storing and comparing references, and privacy guidance.
  - It explicitly leaves out key management for cryptographic techniques.

  — [iso.org 24745:2022](https://www.iso.org/standard/75302.html)
- **VERIFIED (abstracts).** Peer-reviewed papers on what 24745 requires:
  - Gomez-Barrero et al. (TIFS 2018) state that ISO/IEC 24745 sets two main requirements for protected templates: irreversibility and unlinkability. — [Gomez-Barrero et al. 2018](https://consensus.app/papers/details/w:8d3b4258-c63e-420a-b3bf-15e7a9771449/?utm_source=claude_desktop)
  - Otroshi Shahreza et al. (2023) evaluate unlinkability, irreversibility and recognition performance, which they describe as the criteria required by ISO/IEC 24745. — [arXiv 2302.13286](https://arxiv.org/abs/2302.13286)
  - Dong et al. (2024) list four criteria for an ideal cancelable algorithm: irreversibility, revocability, unlinkability and performance preservation. — [Dong et al. 2024](https://consensus.app/papers/details/w:53bc8986-3e9e-4be8-bb5b-76c90064e2c6/?utm_source=claude_desktop)
- **VERIFIED (iso.org page).** ISO/IEC 30136:2018, "Performance testing of biometric template protection schemes":
  - Edition 1, March 2018, 23 pages, ISO/IEC JTC 1/SC 37.
  - It supports evaluating the *accuracy, secrecy and privacy* of BTP schemes and defines terms and metrics.
  - It sets requirements for measuring and reporting: (i) theoretical and empirical accuracy; (ii) theoretical and empirical probability of a successful attack on one or several schemes; (iii) information leaked about the original biometric when one or more schemes are compromised.
  - It gives guidance on measuring diversity and unlinkability, and does not cover testing of traditional encryption.
  - Its status is "to be revised" (stage 90.92), and a replacement, ISO/IEC DIS 30136 "Evaluation and testing of biometric template protection schemes", is listed as under development.

  — [iso.org 30136:2018](https://www.iso.org/standard/53256.html); [DIS 30136](https://www.iso.org/standard/88841.html)
- **VERIFIED (abstract).** MLP-Hash (Otroshi Shahreza, Krivokuća Hahn & Marcel 2022) evaluates unlinkability, irreversibility and accuracy in order to meet the ISO/IEC 30136 requirements. — [arXiv 2204.11054](https://arxiv.org/abs/2204.11054)

### Inferences
- **ANALYSIS.** Mapping the student's design onto the standards:
  - **Attribute inference counts as "information leaked about the original biometric when compromised".** That falls under 30136's reporting requirement (iii). Sex/age inference is therefore a legitimate way to measure privacy leakage under 30136.
  - **Recognition accuracy is the "performance preservation" criterion.** EER before and after protection measures it.
  - **P2 has no key.** It cannot be renewed or revoked and gives no unlinkability, since the same person produces the same bits in every system. So by the 24745 criteria it is not a template protection scheme; it is a lossy encoding.

### Gaps
- **UNVERIFIED.** I could not see clause numbers, or how 30136 names or defines attacker-knowledge levels (for example naive vs. informed attackers, or an "attacker with full knowledge"), because the text is paywalled and the iso.org abstract does not say. Do not cite clause numbers. The DIS revision may change this.

---

## 3. Attacks: stolen key/token, linkability / cross-matching, pre-image / inversion, similarity / hill-climbing

### Takeaway
Distance-preserving cancelable schemes are vulnerable *because* they preserve distance:
- With a known key, pre-image attacks (genetic algorithms, similarity-based optimisation) reconstruct a feature vector that is accepted by the system.
- For linear projections, several templates together with their keys can be solved as a linear system.
- Linkability needs to be measured with score-distribution frameworks (Gomez-Barrero D↔), not just asserted.

### Cited Findings
- **VERIFIED (full text).** Lacharme et al. (SECRYPT 2013):
  - The attacker knows the seed and the BioCode.
  - A genetic algorithm approximates the original FingerCode (FVC2002 data, two feature extractors of dimension 152 and 256).
  - The approximation was close enough that BioCodes regenerated from it with a *new* seed lay close to those of the true FingerCode. In other words, the pre-image survives renewal.

  — [HAL full text](https://hal.archives-ouvertes.fr/hal-01015274/file/secrypt_2013.pdf)
- **VERIFIED (abstract).** Dong, Jin & Teoh (2019) present a genetic-algorithm similarity-based attack framework (GASAF). Any cancelable scheme that preserves similarity is highly exposed to pre-images usable for impersonation *and cross-matching*; they demonstrate it on BioHashing and Bloom filters. — [arXiv 1905.03021](https://arxiv.org/abs/1905.03021)
- **VERIFIED (abstract).** Dong et al. (2024):
  - Under Kerckhoffs's assumption, the scores computed from distances between cancelable templates greatly weaken BioHashing, IoM, Bloom filters and other schemes.
  - They add a leakage estimate based on mutual information.

  — [Dong et al. 2024](https://consensus.app/papers/details/w:53bc8986-3e9e-4be8-bb5b-76c90064e2c6/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Belguechi et al. (EURASIP JIS 2025) identify the distance score returned by the matcher as the weak point that similarity attacks exploit, and propose ratio-based scores as a countermeasure. — [Belguechi et al. 2025](https://consensus.app/papers/details/w:97b51a39-8780-4212-bc3b-829a8fb067bd/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Yang et al. (JISA 2021) describe the attack via record multiplicity (ARM) on random-projection templates: an adversary with several transformed templates *and their keys* stacks them into a full-rank linear system and recovers the original feature vector. — [Yang et al. 2021](https://consensus.app/papers/details/w:9e964cb5-7b64-4d7d-be55-93c605b07777/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Gomez-Barrero et al. (IEEE TIFS 13(6):1406–1420, 2018) propose a general framework for quantifying unlinkability and apply it to biometric salting, Bloom filters, homomorphic encryption and block re-mapping. — [Gomez-Barrero et al. 2018](https://consensus.app/papers/details/w:8d3b4258-c63e-420a-b3bf-15e7a9771449/?utm_source=claude_desktop)
  - **PLAUSIBLE.** The framework has a local score-wise measure D↔(s) and a global measure D↔^sys in [0, 1], where 0 means fully unlinkable. Both come from comparing the score distributions of mated and non-mated cross-system template pairs. The details are from my background knowledge and from a secondary use: one palmprint paper reports D↔^sys = 0.01 as evidence of unlinkability. — [Ali et al. 2024](https://consensus.app/papers/details/w:1c1ca32c-cd5d-48be-bfed-60726e5b4b8c/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Otroshi Shahreza et al. (TIFS 2023) propose a linkability measure based on maximal leakage, with an interpretation as a hypothesis test, and compare it with the earlier measure and with a measure based on differential privacy. — [Otroshi Shahreza et al. 2023, maximal leakage](https://consensus.app/papers/details/w:032854f4-1d98-493c-9016-50cda118fdcc/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Gomez-Barrero et al. (Information Sciences 2016) found that the original Bloom-filter scheme was vulnerable to cross-matching. Their improved scheme resists cross-matching even when the attacker holds secret credentials. — [Gomez-Barrero et al. 2016](https://consensus.app/papers/details/w:1545907b-ad16-4941-98e1-4cd338576345/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Verheyen et al. (IEEE EuroS&P 2026) present Inter-Template-Space Matching (ITSM). It reconstructs biometric inputs from leaked templates using only a small set of known template–identity pairs. In a user study, people recognised the individuals and inferred gender, age and ethnicity from the reconstructions. — [Verheyen et al. 2026](https://consensus.app/papers/details/w:4387cc17-e7d2-4c17-9633-deeacb31783f/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Hill-climbing and second attacks are treated as standard threats in EEG cancelable work; see Section 4. — [Wang et al. 2022](https://consensus.app/papers/details/w:36ce8d49-fbd5-4246-a301-59444ec0d830/?utm_source=claude_desktop)

### Inferences
- **ANALYSIS.** P1 with m = n, a full-rank R and a known key is *trivially invertible*: x = μ + R⁻¹t. No genetic algorithm is needed. So P1 under KK is equivalent to P0 for every privacy question. For P3 with a known key, a cheap pre-image of the direction of z is ẑ ∝ Rᵀ(2b − 1), which correlates positively with z because sign projections preserve angles (Section 6). Lacharme-style genetic-algorithm refinement can improve on it.
- **ANALYSIS.** Per-user keys with renewal (several keys per subject over time) open the door to ARM if the keys leak. This lies outside the student's three situations, but it is worth a sentence in the threat model.

### Gaps
- I did not verify Topcu et al. (2016, sparse-recovery attacks on biometric hashing) or other inversion attacks on BioHashing from 2015 onwards beyond those listed.

---

## 4. EEG-specific template protection and EER before vs. after protection

### Takeaway
Cancelable EEG templates are a recent and still small research thread, led mainly by Wang, Wang & Hu from 2022. Their first scheme (TIFS 2022) made EER *worse* in the protected domain for single protocols, for example 5.19% → 11.31% with eyes open. Fusing protocols recovered part of the loss. EEG-specific claims that protection is "equivalent to the unprotected domain" exist (PolyCosGraph) but depend on the scheme and protocol. Earlier EEG biometric cryptosystems (fuzzy-commitment-like, turbo codes) are attributed to Maiorana, La Rocca & Campisi, but I could verify them only through secondary sources.

### Cited Findings
- **VERIFIED (full text, automated extraction; numbers worth re-checking against Tables I and II).** Wang, Wang & Hu, IEEE TIFS 17:3350–3364 (2022):
  - **Data.** PhysioNet EEG Motor Movement/Imagery DB, 109 subjects, resting state with eyes open (EO) and eyes closed (EC). Features: functional-connectivity graph features from the beta band, dimension N + 6 = 70 for 64 channels.
  - **Transform.** The user key seeds a PRNG that generates a random permutation, then a Hadamard product, then a random projection shaped so that the resulting linear system is underdetermined (non-invertible), then 8-bit Gray coding.
  - **EER, unprotected → protected.** EO 5.19% → 11.31%; EC 11.27% → 15.90%. In the protected domain, fusing EO + EC gives 8.58%.
  - **Scenario.** The evaluation includes a lost-key scenario in which all users share the same key.
  - **Attacks analysed.** ARM, pre-image, hill-climbing, second attacks (a second-attack rate of 0% was reported) and brute force.

  — [arXiv full text](https://arxiv.org/pdf/2203.16730); [abstract](https://consensus.app/papers/details/w:36ce8d49-fbd5-4246-a301-59444ec0d830/?utm_source=claude_desktop)
- **VERIFIED (abstract).** PolyCosGraph (Wang et al., IEEE TDSC 2022) combines a polynomial transform that embeds cosine functions with EEG graph features. Reported EER: 1.49% at rest, 0.68% for motor imagery, 0.46% while watching a movie, stated to be equivalent to the non-encrypted domain. The abstract also says EEG templates contain age, gender, cognitive and health information. — [PolyCosGraph](https://consensus.app/papers/details/w:e2eb2947-e306-40d7-a471-ea216b3528ba/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Wang et al. (IEEE TIFS 2024) show that model-based EEG verification (deep models) is open to model-inversion attacks. They propose a cancellable framework in which a GAN approximates a non-invertible, key-changeable transform. — [Wang et al. 2024](https://consensus.app/papers/details/w:630db212-6530-4a00-b4d8-ce6933cbd4c1/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Höller & Uhl (ACM IH&MMSec 2018) asked whether EEG biometric templates reveal private traits:
  - 60 healthy subjects and neurological patients; 16 feature types, including the classical power spectrum and multivariate autoregressive features.
  - Accuracy up to 0.70 for sex, 0.81 for young vs. old, 0.86 for epilepsy vs. others, and 0.82 for intake of CNS medication.
  - This is the closest published analogue to the student's P0 attack.

  — [Höller & Uhl 2018](https://consensus.app/papers/details/w:bb2517fc-d8ec-4285-88df-e0eec6d62b6c/?utm_source=claude_desktop)
- **PLAUSIBLE.** Maiorana, La Rocca & Campisi (2015) proposed "cognitive biometric cryptosystems" for EEG. Earlier Maiorana et al. work applied turbo codes to EEG secret generation. A EUSIPCO 2017 paper used a fuzzy-commitment-like scheme on wearable motor-imagery EEG with 10 subjects. All of this comes from search summaries; I did not open full texts. — [EUSIPCO 2017 PDF (secondary)](https://new.eurasip.org/Proceedings/Eusipco/Eusipco2017/papers/1570347072.pdf)
- **PLAUSIBLE.** Damaševičius et al. (Computational Intelligence and Neuroscience 2018) built an EEG cryptographic authentication scheme on a commitment scheme, using 42 subjects. This is from a search summary only. — [DOI link from search](https://www.doi.org/10.1155/2018/1867548)
- **VERIFIED (abstracts).** Other EEG cancelable work, mostly in lower-tier venues:
  - Salama et al. (Journal of Optics 2023 and others) use double-random-phase-encoding cancelable EEG templates and report EER close to 0. — [Salama et al. 2023](https://consensus.app/papers/details/w:c23bc142-9007-4f78-92f3-2a3156e9b8f5/?utm_source=claude_desktop)
  - Zhang et al. (2021) review EEG biometric cryptosystems. — [Zhang et al. 2021](https://consensus.app/papers/details/w:120490fd-c2df-41eb-a025-aadb92f7c19c/?utm_source=claude_desktop)

### Inferences
- **ANALYSIS.** For a realistic EEG baseline (E0 roughly 5–15% at rest), a P3-style binarised projection evaluated in the stolen-token or shared-key scenario should be expected to *raise* EER by a few percentage points. Wang 2022 lost about 4–6 pp on single protocols with a more complex transform. The near-zero EEG EERs in the literature come from schemes or protocols where the key acts as a second factor, and they should not be used as baselines.
- **ANALYSIS.** I found no EEG paper that applies a plain keyed Gaussian or orthonormal random projection with sign binarisation (BioHashing) to *band-power* vectors and then tests sex/age inference. The student's experiment appears to fill a real gap, but treat this as a search result rather than proof of absence.

### Gaps
- I did not open full texts of the Maiorana/Campisi cryptosystem papers, so their EERs before and after protection are not reported here.
- **UNVERIFIED.** Whether the 2022 TIFS protected-domain EERs are lost-key numbers or numbers with per-user keys (the extraction suggests lost-key for the evaluation). Check Table II.

---

## 5. Soft-biometric leakage from unprotected and protected templates (face, iris, voice, gait, EEG) and attribute suppression

### Takeaway
Unprotected templates in every modality checked leak sex/gender, and usually age and ethnicity. Binary codes used for recognition also leak: gender was predicted from iris codes with 89% accuracy on a person-disjoint split, with confound caveats. The most directly relevant study, Melzi et al. 2025 (face), tested attribute leakage *after* cancelable transforms:
- With the key stolen (one key for all users), BioHashing still allowed 88% sex estimation against 92% unprotected.
- With secret user-specific keys, estimation was at chance: 50% for sex, 33% for three ethnicity groups.

This is the empirical counterpart of the theoretical predictions in Section 6.

### Cited Findings
- **VERIFIED (full text, automated extraction).** Melzi et al., "Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement", IEEE Access 13:128420–128431 (2025):
  - **Setup.** BioHashing (user-specific orthogonal matrix, then binarisation, compared with Hamming distance), MLP-Hash (binary) and IoM-GRP (integer). Templates have 512 features (ArcFace). The attribute estimator is an MLP with one hidden layer of 1,000 nodes. Multi-IVE was trained on Color FERET and evaluation used DiveFace.
  - **Scenarios.** In the "stolen" scenario the attacker knows the keys, and the extraction indicates that the same key is used for every individual. In the "normal" scenario the user-specific keys are unknown.
  - **BioHashing results, 0 features eliminated.** Sex estimation: 92% unprotected, 88% stolen, 50% normal. Ethnicity: 88% unprotected, 79% stolen, 33% normal.
  - **IoM-GRP sex estimation.** 70% stolen, 49% normal.
  - **MLP-Hash sex estimation.** 75% stolen, 53% normal.
  - **Conclusion.** The authors conclude that cancelable schemes cannot stop soft-biometric extraction once the keys are stolen. Adding Multi-IVE lowers attribute accuracy without hurting recognition.

  — [Melzi et al. 2025 PDF](https://publications.idiap.ch/attachments/papers/2025/Melzi_ACCESS_2025.pdf); [abstract](https://consensus.app/papers/details/w:96e0b94e-76b7-4e31-a003-61d4a301a648/?utm_source=claude_desktop)
- **VERIFIED (full text).** Tapia, Perez & Bowyer (IEEE TIFS 11(8):1760–1770, 2016):
  - Gender was predicted from the *same binary iris code used for recognition*.
  - Data: 1,500 subjects and 3,000 images, with a person-disjoint split.
  - Using all bits: 77.33% (left eye) and 74.66% (right eye). Using bits selected by conditional mutual information: 85.33% and 84.33%. Fusing left and right: 89%. The classifier was an SVM with a Gaussian kernel.
  - Gender information is spread across the iris.
  - The authors list confounds, including mascara and eyelash occlusion, contact lenses and imaging conditions. They note that splits that are not person-disjoint inflate accuracy by roughly 5 percentage points.

  — [Tapia et al. 2016 PDF](https://www3.nd.edu/~kwb/Tapia_Perez_Bowyer_TIFS_2016.pdf)
- **PLAUSIBLE.** Kuehlkamp, Becker & Bowyer (WACV 2017) controlled for mascara and averaged over several person-disjoint splits. They found a *much weaker* ability to predict gender from iris texture than earlier work had suggested. A follow-up located the information mainly in the periocular region. This is from search summaries of the arXiv abstract. — [arXiv 1702.01304](https://arxiv.org/pdf/1702.01304)
- **VERIFIED (abstract).** Dantcheva, Elia & Ross (IEEE TIFS 11(3):441–467, 2016) survey soft biometrics, such as gender, age and ethnicity, extracted from face, fingerprint, hand and iris. — [Dantcheva et al. 2016](https://consensus.app/papers/details/w:33732475-26aa-41b5-8017-77d0a5acd84a/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Terhörst et al. (ICB 2019) propose incremental variable elimination (IVE):
  - A decision-tree ensemble ranks how important each template variable is for predicting attributes.
  - The most important variables are removed step by step.
  - In many cases gender and age were suppressed strongly with negligible loss in recognition.
  - The attacker is assumed to know the privacy mechanism (a function-creep attacker).

  — [Terhörst et al. 2019](https://consensus.app/papers/details/w:d3a82653-4dec-4588-a314-4475291af000/?utm_source=claude_desktop)
- **VERIFIED (abstracts).** Image-level face suppression:
  - Mirjalili & Ross (IJCB 2017) perturb face images to confuse a gender classifier while keeping matcher utility. — [Mirjalili & Ross 2017](https://consensus.app/papers/details/w:31392d85-7415-4a76-a914-921fb9e37022/?utm_source=claude_desktop)
  - Othman & Ross (2015) suppress gender with morphing. — [Othman & Ross 2015](https://consensus.app/papers/details/w:fa1ab52f-f176-4414-a192-245f117e8a6c/?utm_source=claude_desktop)
  - PrivacyNet (Mirjalili, Raschka & Ross) handles several attributes with semi-adversarial networks. — [arXiv 2001.00561](https://arxiv.org/abs/2001.00561)
- **VERIFIED (abstract).** SensitiveNets (Morales, Fierrez, Vera-Rodriguez & Tolosana) adds an adversarial regulariser that strips sensitive attributes from learned face representations. — [arXiv 1902.00334](https://arxiv.org/abs/1902.00334)
- **VERIFIED (abstract).** Osorio-Roig et al. (IEEE T-BIOM 2022) attack face templates protected by soft-biometric privacy enhancement:
  - The attacker needs only the black-box privacy method and a small labelled database.
  - The probe is compared against that database and the attribute is inferred from the most similar entries.
  - Gender was recovered with up to about 90% accuracy.

  — [Osorio-Roig et al. 2022](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Osorio-Roig et al. (arXiv 2023) report that privacy-enhanced face embeddings could be reconstructed with up to about 98% accuracy, depending on how complex the protection is. — [arXiv 2310.03005](https://arxiv.org/abs/2310.03005)
- **VERIFIED (abstract).** Yalavarthi et al. (FG 2024) state that template protection schemes may still leak age, gender and race, and combine fully homomorphic encryption (FHE) with PolyProtect to prevent this. — [Yalavarthi et al. 2024](https://consensus.app/papers/details/w:bf0114ce-b272-41b1-9140-d1e00f86e32d/?utm_source=claude_desktop)
- **VERIFIED (abstract; preprint dated 2026-11, not peer-reviewed).** TEMPER (Öztürk et al.) measures leakage as the balanced accuracy of the *strongest of four attacker families*, trained on transformed templates. This is a useful methodological template for the student. — [arXiv 2604.11250](https://arxiv.org/abs/2604.11250)
- **VERIFIED (abstract).** Nautsch et al. (Computer Speech & Language 58:441–480, 2019) survey privacy for speaker and speech characterisation. The requirements they set are unlinkability, irreversibility and renewability, and they discuss function creep. — [Nautsch et al. 2019](https://consensus.app/papers/details/w:dd1a1b39-f49e-4a65-aa6c-3154adef45cf/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Garofalo et al. (2020, gait or accelerometer data): adversarial suppression reduced gender inference from 73% to 52% at a cost of about 6% in verification. — [Garofalo et al. 2020](https://consensus.app/papers/details/w:7bc61cb6-4009-4a2c-ae41-9a48bfc9cba0/?utm_source=claude_desktop)
- **VERIFIED (abstract).** EEG: Höller & Uhl 2018 obtained up to 0.70 accuracy for sex and 0.81 for young vs. old from template features that included the power spectrum (see Section 4). — [Höller & Uhl 2018](https://consensus.app/papers/details/w:bb2517fc-d8ec-4285-88df-e0eec6d62b6c/?utm_source=claude_desktop)

### Inferences
- **ANALYSIS.** Tapia 2016 is the closest analogue to P2 and P3. Recognition-oriented binary codes keep enough between-subject structure for an attribute classifier, and selecting informative bits helps. The Kuehlkamp critique carries over to EEG: an attribute classifier may exploit *nuisance* correlates such as session, cap or impedance effects, or head and skull size affecting absolute amplitude. The student should check that the leakage is not explained by recording site or session, and must use subject-disjoint splits.
- **ANALYSIS.** Melzi 2025 at chance in the "normal" scenario agrees with the exact-uniformity result for sign projections under unknown per-user keys (Section 6), and their stolen, single-key result agrees with the linear-separability argument.

### Gaps
- Melzi 2025 does not say clearly (in the extracted text) what the attacker trains on in the "normal" scenario. It could be templates under other users' keys or under the attacker's own keys. The student should define this explicitly.
- I found no verified source on gender or age leakage from protected *fingerprint* templates in this session.
- I found no study on leakage after cancelable transforms in *EEG*.

---

## 6. Theory: JL, sign random projections, thresholds, and key-invariant statistics

### Takeaway
- **Shared or known key.** A fixed random projection is (approximately) an isometry, so attribute classifiers trained under the same key perform almost exactly as on raw data. Sign projections preserve angles (Charikar), so P3 behaves like 1-bit cosine geometry.
- **Per-user secret keys.** A single P1 template reveals essentially only its norm, and a single P3 template (threshold 0, centred data) is uniformly random and reveals *nothing*. Hamming weight and norm are the main invariant statistics to test.

### Cited Findings
- **PLAUSIBLE.** Dasgupta & Gupta (Random Structures & Algorithms 22(1):60–65, 2003) give an elementary probabilistic proof that a random projection to about O(log N / ε²) dimensions keeps all pairwise distances within a factor of 1 ± ε. The content comes from search summaries; the bibliographic record is verified. — [author PDF copy](https://cse.hkust.edu.hk/mjg_lib/bibs/EmbeddingsCourse/Papers/Dimension/Dasgupta.pdf)
- **PLAUSIBLE.** Achlioptas (JCSS 66(4):671–687, 2003) shows that the Gaussian entries can be replaced by ±1 (or sparse {−1, 0, +1}) entries with the same JL guarantees ("database-friendly"). The content comes from search summaries; the bibliographic record is verified. — [copy](https://infolab.usc.edu/csci599/Fall2002/paper/DR3_jl.pdf)
- **VERIFIED (abstract).** Charikar (STOC 2002) shows that rounding schemes for linear and semidefinite programs act as locality-sensitive hashes. For vectors, a random-hyperplane hash disagrees on two vectors u and v with probability equal to their angle θ(u, v) divided by π, giving a sketch that estimates cosine similarity. — [Charikar 2002](https://consensus.app/papers/details/w:33469659-7517-4ccb-a8cb-8a31ca7036b2/?utm_source=claude_desktop)
- **PLAUSIBLE.** Goemans & Williamson (J. ACM 42(6), 1995) introduced random-hyperplane rounding of SDP solutions for MAX-CUT. Its separation probability is the same θ/π fact. Content from background knowledge; bibliographic record verified.
- **VERIFIED (abstract).** Li (AAAI 2019): for 1-bit (sign) random projections, E[sgn(x)·y] = √(2/π)·ρ, where ρ is the cosine similarity. This quantifies the shrinkage caused by 1-bit quantisation. — [Li 2019](https://consensus.app/papers/details/w:9a64e23b-cac3-44a8-9a9b-85d83179b444/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Li, Mitzenmacher & Shrivastava (2013) show that the choice of coding scheme (bits per projected value) for random projections strongly affects similarity estimation and the training of linear SVMs, and that a small number of bits is often enough. — [arXiv 1308.2218](https://arxiv.org/abs/1308.2218)
- **VERIFIED (abstracts).** Margin preservation under random projection:
  - Paul et al. prove that random projections preserve the SVM margin to within relative error ε with high probability. — [arXiv 1211.6085](https://arxiv.org/abs/1211.6085)
  - Shi et al. analyse the conditions for margin preservation in binary and multiclass problems. — [arXiv 1206.4651](https://arxiv.org/abs/1206.4651)
- **VERIFIED (abstract).** Teoh et al. (2008) model BioHash explicitly as a JL-based ensemble of quantised random projections. — [Teoh et al. 2008](https://consensus.app/papers/details/w:0ea329af-d019-45df-9069-8959880b1316/?utm_source=claude_desktop)
- **VERIFIED (abstract).** IoM hashing is magnitude-independent by design, a property its authors present as useful for robustness. — [arXiv 1703.05455](https://arxiv.org/abs/1703.05455)

### Inferences
All points below are **ANALYSIS** (my derivations; standard probability, not taken from a cited paper unless noted).

1. **Shared or known key keeps linear separability (P1).** For an invertible R (m = n), any linear rule wᵀz + c equals (R⁻ᵀw)ᵀt + c. So the best linear risk on t equals that on z.
   - For orthonormal R (Gram–Schmidt or QR), Euclidean and cosine distances are preserved exactly. kNN, RBF-SVM and L2-regularised logistic regression give the *same* result as on P0.
   - For Gaussian R with entries N(0, 1/m), distances are preserved only approximately (JL; margin results of Paul and Shi).
   - Axis-aligned learners (decision trees, XGBoost) are *not* rotation-invariant and may lose accuracy, because band-power features are informative along their own axes (specific channel × band). **Prediction:** under SS/KK, LR, linear SVM and kNN reach P0-level leakage; tree ensembles fall somewhat below. Include both learner families.
2. **Shared or known key and P3: angles survive.** By Charikar, normalised Hamming distance d_H/m is an unbiased estimate of θ/π, with variance p(1 − p)/m where p = θ/π. With m = 300 the standard error is at most about 0.029. Similarity-voting attribute attacks of the Osorio-Roig kind, and linear models on the bits, therefore keep most of the P0 signal. 1-bit quantisation shrinks correlations by a factor of about √(2/π) ≈ 0.80 (Li 2019 abstract). P3 is also invariant to positive rescaling of z, so any attribute signal carried by the **norm** ‖z‖ is lost in P3 (and in IoM, consistent with its stated magnitude independence).
3. **Per-user secret key, P1: only the norm survives.** Let the rows of R be i.i.d. N(0, I/m) and independent of z. Conditionally on z, t ~ N(0, (‖z‖²/m) I_m). The template's distribution depends on z *only through ‖z‖*, so ‖t‖² ~ (‖z‖²/m)·χ²_m. This gives E‖t‖² = ‖z‖² and a relative standard deviation of √(2/m) ≈ 0.08 for m = 300; this chi-square fact is what the Dasgupta–Gupta proof rests on. For a Haar-random orthonormal R, ‖t‖ = ‖z‖ exactly and t/‖t‖ is uniform on the sphere.
   - **Consequence:** a classifier trained on templates from other people, each under its own unknown key, can learn at most a function of ‖t‖.
   - Residual leakage equals the attribute information carried by the norm. This is plausibly non-zero if features are absolute log band powers whose overall level differs by age or sex. It is smaller if features are relative power or per-subject normalised.
   - The norm is also a **cross-key linking statistic**. Two P1 templates of one person under independent keys share ‖z‖ (approximately for Gaussian R, exactly for orthonormal R). A comparator based on norms can therefore link them even though cosine scores between them sit near 0. Test this with the Gomez-Barrero D↔^sys, using a norm-difference score as the linker.
4. **Per-user secret key, P3: exactly zero information from a single template.** If the threshold is 0 and z ≠ 0:
   - With Gaussian R, each projection is a zero-mean symmetric Gaussian, so the bits are i.i.d. Bernoulli(1/2) for *every* z. For Haar-random orthonormal R, the sign pattern of a uniform point on the sphere is uniform over the 2^m orthants.
   - So b is uniform on {0,1}^m and independent of z, and the Hamming weight ~ Binomial(m, 1/2) carries no information.
   - Expected attacker performance is exactly chance, and two templates of one person under independent keys are independent. That means unlinkability holds as well.
   - **Caveat 1.** With a non-zero threshold τ, or projected data that are not centred, P(b_i = 1) = Φ(−τ√m/‖z‖) for Gaussian rows. The Hamming weight then leaks ‖z‖.
   - **Caveat 2.** Several templates of the same person under the *same* key reveal their pairwise angles through Hamming distances, i.e. within-subject variability. This is a weak second-order channel, which might correlate with age.
   - **Caveat 3.** If the "secret" seed is derived from the subject ID and the attacker knows the seeding rule, the situation is actually KK.
5. **P2 (no key) and the data-processing inequality.** b = f(x) is deterministic, so I(S; b) ≤ I(S; x) for any attribute S. A Bayes-optimal attacker on P2 can do no better than on P0. In finite samples a learned classifier can occasionally do slightly better on bits, as a regularisation effect.
   - Threshold choice matters a great deal:
     - **Population median per feature** (equivalently, 0 after centring) gives maximum-entropy bits and keeps between-subject contrasts.
     - **0 on raw positive band powers** gives all-ones bits and destroys information. Never use it.
     - **Per-template mean** (thresholding each vector against its own mean over the 300 features) keeps the topographic and spectral *shape* but removes the overall level, so any norm or level-carried attribute signal disappears.
     - **Per-user enrollment mean as stored helper data** removes between-subject contrast from the bits. Recognition and attribute leakage then both collapse, *but* the stored thresholds are the user's mean template, which is a leak in its own right. Avoid this option or treat it as a separate scheme.
   - P2 offers no renewability and no unlinkability (Section 2).
6. **Centring is essential for P1 and P3.** Raw band powers are positive, so all vectors lie in one orthant, cosines between any two subjects are high, and sign projections give similar codes for everyone. Centre (and preferably z-score) with training-population statistics *before* projection.

### Gaps
- I did not verify a peer-reviewed source on age or sex differences in absolute EEG power, which would make the norm-leakage hypothesis concrete. That is presumably covered by the EEG-physiology part of the dossier; otherwise treat it as an empirical question.
- Johnson & Lindenstrauss (1984) itself was not looked up.

---

## 7. Threat-model table and ambiguities the student must resolve

### Takeaway
"Attacker knows the key" and "all users share one secret key" give the *same* EER, because impostor comparisons use the same key either way. They differ only in what the attacker can do: invert, or train in the transformed space. "Per-user secret keys" is the only situation in which the key acts as a real second secret for the attribute attacker. Its EER depends on an evaluation choice (impostor's own key vs. stolen token) that must be fixed before running anything.

### Cited Findings
- **VERIFIED (abstract).** The literature treats the stolen-token scenario (impostor holds the genuine key) as the worst case that must be reported alongside the normal scenario. — [Teoh et al. 2008](https://consensus.app/papers/details/w:0ea329af-d019-45df-9069-8959880b1316/?utm_source=claude_desktop); [Kong et al. 2006](https://consensus.app/papers/details/w:ac5cbbb8-eee5-4e81-b741-52dfe22ca60e/?utm_source=claude_desktop)
- **VERIFIED (full text extraction).** In the benchmark by Otroshi Shahreza et al., the normal scenario uses user-specific keys, while the stolen scenario evaluates recognition with the same key for every user. — [arXiv 2302.13286 PDF](https://arxiv.org/pdf/2302.13286)
- **VERIFIED (abstract).** Abdullahi et al. (2023) classify template attacks by what the attacker knows. — [Abdullahi et al. 2023](https://consensus.app/papers/details/w:91852b3c-89cc-45dc-8a2d-1ea5c19aa81d/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Osorio-Roig et al. (2022) attack with black-box access to the transform plus a small labelled database, which is a realistic, limited attacker. — [Osorio-Roig et al. 2022](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop)
- **VERIFIED (full text extraction).** Wang et al. 2022 also use the key as a PRNG seed. — [arXiv 2203.16730](https://arxiv.org/pdf/2203.16730)

### Inferences (ANALYSIS) — threat-model table

| Situation | Attacker has | What the attacker trains on | Natural attacks | What the key protects |
|---|---|---|---|---|
| P0 (any) | Victim template; labelled templates of other people (same pipeline); optionally an auxiliary labelled EEG dataset | Raw templates of other people | Any classifier or regressor | Nothing |
| KK (known key, P1/P3) | Victim template + victim key (or a public/stolen global key); labelled data | (a) Invert: P1 x̂ = μ + R⁻¹t; P3 ẑ ∝ Rᵀ(2b−1) or a GA pre-image, then apply the P0 model; or (b) push the attacker's labelled raw/auxiliary data through the victim's key and train in that space | Inversion + P0 classifier; train-through-key; similarity voting | Nothing for attributes |
| SS (shared secret key) | Victim template; labelled templates of other people **under the same unknown key** (e.g. a leaked database with partial labels) | Protected templates directly (key never needed) | LR, linear SVM, kNN-cosine/Hamming, trees, similarity voting | Only against attackers *without* labelled protected data |
| PU (per-user secret keys) | Victim template under unknown k_victim; labelled templates of others, each under its own unknown key | Protected templates under heterogeneous keys | Generic classifiers (expected to fail); **invariant-statistic attacks**: ‖t‖ for P1, Hamming weight for P2/P3; norm-based cross-key linking | Everything except key-invariant statistics |
| P2 (any) | Victim bits; labelled bits of others | Bits directly | Bit-selection + SVM (Tapia), LR, trees | Nothing (no key) |

**Ambiguities to resolve and pre-register:**
1. **Per-user keys, attacker training data.** Is the attacker trained on (i) other users' templates under *their own* unknown keys (the default reading, giving chance or norm-only leakage)? (ii) the attacker's auxiliary data under the *victim's* key? That requires the key, so it is KK. (iii) data under one attacker-chosen key? That is useless against the victim. State which, and report (i) as PU and (ii) as KK.
2. **Key consistency.** The per-user key must be the *same* seed at enrollment and probe; otherwise genuine scores collapse and EER approaches 50%. Seeds must be secret random values (e.g. from os.urandom), not derived from the subject ID.
3. **KK: invert or train-through-key?** Report both. For orthonormal m = n they should give identical P1 results, which is a useful sanity check.
4. **EER protocol for PU.** Is the impostor's probe transformed with (a) the impostor's *own* key (normal, two-factor scenario, which gives near-0 EER), or (b) the claimed user's key (stolen token)? Report both, with (b) as the main biometric result.
5. **Preprocessing statistics.** μ, the z-scoring parameters and the P2 medians must be fitted on the training subjects only and frozen. They are public parameters under Kerckhoffs's principle.
6. **Splits.** Use subject-disjoint splits for both attribute attacks and EER. Tapia reports roughly 5 pp optimistic bias otherwise. Decide whether templates are per epoch, averaged per session or averaged per subject.
7. **Attribute targets.** Is age a regression target (MAE, Pearson r, against a predict-the-mean baseline) or binned into classes (balanced accuracy)? Sex uses balanced accuracy or AUC, and chance is 0.5 balanced accuracy. Add permutation tests.
8. **Attacker strength.** Following TEMPER, report the strongest of several attacker families. Include one rotation-invariant model (LR or kNN), one tree ensemble, and the invariant-statistic attackers.
9. **Feature definition.** Absolute vs. relative band power. This determines how much norm leakage to expect under PU-P1.

### Gaps
- Whether the course's definition of "attacker knows the key" means one known global key or known per-user keys. Both give the same predictions, but state which one is used.

---

## 8. Theory-based predictions per P0–P3 × key situation (attacker performance and EER)

### Takeaway
Leakage should be high for P0, for P1 under KK/SS, and for P3 under KK/SS. It should be reduced but clearly above chance for P2. It should be at chance or norm-only for P1-PU, and exactly at chance for P3-PU. EER should be unchanged for P1 with an orthonormal key, a few points higher for P2/P3 in the stolen-token, shared or known-key cases, and close to 0 for PU when impostors use their own keys. That last result is an artefact of the token.

### Cited Findings
- **VERIFIED (arXiv HTML tables, automated extraction; numbers worth re-checking).** Otroshi Shahreza et al. 2023 benchmark, EER in %. "Normal" = user-specific secret keys; "stolen" = same key for all users.

  | Modality | Unprotected | BioHash normal | BioHash stolen | Rand-Hash normal | Rand-Hash stolen |
  |---|---|---|---|---|---|
  | Face | 0.02 | 0.02 | 0.04 | 0.02 | 0.08 |
  | Voice | 6.4 | 5.28 | 7.64 | 5.70 | 8.35 |
  | Finger vein | 0.32 | 0.00 | 0.35 | 0.00 | 0.00 |
  | Iris | 2.05 | 0.14 | 2.77 | 0.00 | 19.76 |

  Rand-Hash is a user-specific random permutation, scaling and sign flip followed by binarisation; it is not a dense projection. The paper also reports that mutual information between protected and unprotected templates is higher in the stolen scenario. — [arXiv HTML](https://arxiv.org/html/2302.13286v1); [abstract](https://arxiv.org/abs/2302.13286)
- **VERIFIED (full text extraction).** Melzi et al. 2025 sex estimation: BioHashing 92% → 88% stolen → 50% normal; IoM-GRP 70% stolen / 49% normal; MLP-Hash 75% / 53%. — [Melzi et al. 2025 PDF](https://publications.idiap.ch/attachments/papers/2025/Melzi_ACCESS_2025.pdf)
- **VERIFIED (full text extraction).** EEG cancelable template: EER 5.19% → 11.31% with eyes open and 11.27% → 15.90% with eyes closed. — [Wang et al. 2022](https://arxiv.org/pdf/2203.16730)
- **VERIFIED (full text).** Binary recognition codes leak gender (iris: 77% with all bits, 89% with selected bits and fusion). — [Tapia et al. 2016](https://www3.nd.edu/~kwb/Tapia_Perez_Bowyer_TIFS_2016.pdf)

### Inferences (ANALYSIS) — prediction tables
Notation: A0 = P0 attacker performance (sex balanced accuracy; for age, MAE improvement over the predict-the-mean baseline); E0 = P0 EER (cosine).

**Attacker performance (sex and age):**

| | KK (attacker knows key) | PU (own secret key per user) | SS (one shared secret key) |
|---|---|---|---|
| **P0** | A0 (no key) | A0 | A0 |
| **P1** (orthonormal, m=n) | ≈ A0 (exact inversion, or train-through-key) | ≈ chance + norm-only residual; generic classifiers ≈ chance, the dedicated ‖t‖ attacker is the upper bound | ≈ A0 for LR/kNN/RBF (identical for orthonormal R); slightly < A0 for trees |
| **P2** (median threshold) | A2, with chance < A2 ≤ A0 (no key; same in all columns) | A2 | A2 |
| **P3** (Gram–Schmidt + sign at 0) | A3 ≈ A2 (somewhat below A0; norm signal lost) | **chance** (exact, for a single template, if centred and τ = 0); Hamming-weight attacker at chance | A3 ≈ A2 (cf. Melzi: 88% vs 92%) |

**EER:**

| | KK | PU, normal (impostor uses own key) | PU, stolen token (impostor uses claimed user's key) | SS |
|---|---|---|---|---|
| **P0** | E0 | E0 | E0 | E0 |
| **P1** orthonormal | = E0 | ≈ 0 (token artefact) | = E0 | = E0 |
| **P1** Gaussian (not orthonormalised) | ≈ E0 (small JL distortion) | ≈ 0 | ≈ E0 | ≈ E0 |
| **P2** | E2 > E0 (quantisation loss) | E2 | E2 | E2 |
| **P3** (m = n) | E3 ≳ E0, ~E2 | ≈ 0 | E3 | E3 |

Additional predictions:
- **Direction of the P2 vs. P3 difference (uncertain).** Both are 1-bit with m = n. P3 loses the norm and spreads axis-specific information across bits. Expect A3 ≤ A2 for tree attackers and A3 ≈ A2 for kNN/linear attackers. E3 vs. E2 is an empirical question. Increasing m for P3 (Gaussian, m > n) should lower E3 (Krivokuća 2019 trend).
- **Statistical framing.** Pre-register two kinds of test:
  - *Equivalence tests* (within a margin, e.g. ±2 pp balanced accuracy) for the cells predicted to be ≈ A0 or ≈ chance.
  - *Superiority tests* against chance for P2 and for P3 under KK/SS.

### Gaps
- No EEG result exists to anchor A3/A0 quantitatively. The face ratio (88/92) may not transfer, because EEG attribute signal is weaker (sex ≈ 0.70 in Höller & Uhl).

---

## 9. Parameters to fix in advance (with literature support)

### Takeaway
Use classic BioHashing settings for comparability: Gram–Schmidt-orthonormalised Gaussian matrix, m = n, threshold 0 after centring with training-population statistics, cosine similarity for real-valued templates and normalised Hamming distance for bits. Run a small sensitivity sweep over m. Report EER for both the normal and stolen-token scenarios.

### Cited Findings
- **VERIFIED (full text).** BioHashing uses Gram–Schmidt orthonormalisation of n seed-derived vectors, m = n, and a threshold generally 0. — [Lacharme et al. 2013](https://hal.archives-ouvertes.fr/hal-01015274/file/secrypt_2013.pdf)
- **VERIFIED (full text extraction).** BioHashing in Melzi 2025 uses a user-specific orthogonal matrix, binarisation and Hamming-distance comparison. — [Melzi et al. 2025](https://publications.idiap.ch/attachments/papers/2025/Melzi_ACCESS_2025.pdf)
- **VERIFIED (abstract).** Longer BioHashes improve stolen-token performance, limited by the memory needed for the matrix. — [Krivokuća et al. 2019](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop)
- **VERIFIED (abstract).** Gaussian entries can be replaced by ±1 entries; that is Achlioptas's result, verified at the bibliographic level only. Margins are preserved under random projection. — [Paul et al.](https://arxiv.org/abs/1211.6085)
- **VERIFIED (abstract).** Hamming distance between sign projections estimates the angle, i.e. cosine similarity. — [Charikar 2002](https://consensus.app/papers/details/w:33469659-7517-4ccb-a8cb-8a31ca7036b2/?utm_source=claude_desktop)
- **VERIFIED (iso.org page).** ISO/IEC 30136 requires reporting both empirical accuracy and attack success / leaked information. — [iso.org 30136](https://www.iso.org/standard/53256.html)

### Inferences (ANALYSIS) — recommended pre-registered settings
1. **Features.** Use log band power. z-score each feature with training-subject statistics, which gives μ and σ. State whether power is absolute or relative.
2. **P1 projection.** Draw G ∈ ℝ^{n×n} with i.i.d. N(0,1) entries from a PRNG seeded by the key, then take Q from the QR decomposition of G (numerically equivalent to Gram–Schmidt; multiply by the sign of the diagonal of R to get a Haar distribution), so m = n = 300. Main matcher: cosine. As a secondary check, use unnormalised Gaussian N(0, 1/m) to show the JL approximation.
3. **P3.** Apply sign(Q z) with threshold 0 to the centred, z-scored data. Use normalised Hamming distance d_H/m and report similarity as 1 − d_H/m. Sensitivity sweep: m ∈ {75, 150, 300}, plus m = 600 with Gaussian non-orthogonal rows, since there can be at most n orthonormal rows.
4. **P2.** Threshold each feature at its training-population median, equivalent to 0 after centring. Use normalised Hamming distance. Do *not* threshold raw positive powers at 0, and do not store per-user thresholds.
5. **Keys.** PU: one secret random 128-bit seed per subject, the same at enrollment and probe. SS: one secret seed for everyone. KK: the attacker receives the relevant seed(s).
6. **EER.** Report EER and FNMR at FMR = 1% for: normal-PU (impostor's own key), stolen-token-PU (claimed user's key), SS and KK. Under SS and KK the EER is identical by construction; say so.
7. **Attacker suite.** Logistic regression and linear SVM, kNN with cosine/Hamming similarity voting (Osorio-Roig style), XGBoost (matching the student's existing toolchain), ‖t‖-only and Hamming-weight-only attackers, and KK inversion followed by the P0 model. Report the strongest attacker per cell, as in TEMPER.
8. **Optional unlinkability check.** Gomez-Barrero D↔^sys for PU-P1 and PU-P3 across two keys per subject, using both the system comparator and a norm-difference linker.

### Gaps
- Whether the course permits m ≠ n. If not, keep m = n and drop the sweep.

---

## Verified references

Scholar Sidekick verdict summary for 25 audited entries: **23 matched, 1 mismatch, 1 ambiguous, 0 not found, 0 retracted, and no corrections or expressions of concern flagged.**
- The mismatch is *teoh2004biohashing*, on the first-author field only. Crossref records the family name as "Jin" (Andrew Teoh Beng Jin) while the claim used "Teoh". The title matched, so this is a name-order artefact and not a fabrication.
- The ambiguous entry is *otroshishahreza2023benchmarking*: the first-author string has a compound-surname format difference.

The first 15 entries below are the most-recommended set. IEEE and ACM strings are copied from formatCitation output. Where the Crossref metadata had no authors (Lacharme), I completed the strings by hand and marked them.

### 1. ratha2001enhancing — tags: seminal
```bibtex
@article{ratha2001enhancing,
  author  = {Ratha, Nalini K. and Connell, Jonathan H. and Bolle, Ruud M.},
  title   = {Enhancing security and privacy in biometrics-based authentication systems},
  journal = {IBM Systems Journal},
  year    = {2001},
  volume  = {40},
  number  = {3},
  pages   = {614--634},
  doi     = {10.1147/sj.403.0614}
}
```
- IEEE: N. K. Ratha, J. H. Connell, R. M. Bolle, "Enhancing security and privacy in biometrics-based authentication systems", IBM Syst. J., vol. 40, no. 3, pp. 614–634, 2001. doi: 10.1147/sj.403.0614.
- ACM: N. K. Ratha, J. H. Connell, and R. M. Bolle. 2001. Enhancing security and privacy in biometrics-based authentication systems. IBM Syst. J. 40, 3 (2001), 614–634. https://doi.org/10.1147/sj.403.0614
- Verdict: matched (high), not retracted. Takeaway: origin of key-based, repeatable, intentional distortion (cancelable) templates (content PLAUSIBLE). Supports: Related work, foundations.

### 2. teoh2006random — tags: seminal
```bibtex
@article{teoh2006random,
  author  = {Teoh, Andrew B. J. and Goh, Alwyn and Ngo, David C. L.},
  title   = {Random Multispace Quantization as an Analytic Mechanism for BioHashing of Biometric and Random Identity Inputs},
  journal = {IEEE Transactions on Pattern Analysis and Machine Intelligence},
  year    = {2006},
  volume  = {28},
  number  = {12},
  pages   = {1892--1901},
  doi     = {10.1109/TPAMI.2006.250}
}
```
- IEEE: A. Teoh, A. Goh, D. Ngo, "Random Multispace Quantization as an Analytic Mechanism for BioHashing of Biometric and Random Identity Inputs", IEEE Trans. Pattern Anal. Mach. Intell., vol. 28, no. 12, pp. 1892–1901, 2006. doi: 10.1109/TPAMI.2006.250.
- ACM: A.B.J. Teoh, A. Goh, and D.C.L. Ngo. 2006. Random Multispace Quantization as an Analytic Mechanism for BioHashing of Biometric and Random Identity Inputs. IEEE Trans. Pattern Anal. Mach. Intell. 28, 12 (2006), 1892–1901. https://doi.org/10.1109/TPAMI.2006.250
- Verdict: matched (high), not retracted. Takeaway: BioHashing explained as random multispace quantisation of biometric plus token randomness. Supports: Methods (P1/P3 design).

### 3. kong2006analysis — tags: seminal
```bibtex
@article{kong2006analysis,
  author  = {Kong, Adams and Cheung, King-Hong and Zhang, David and Kamel, Mohamed and You, Jane},
  title   = {An analysis of BioHashing and its variants},
  journal = {Pattern Recognition},
  year    = {2006},
  volume  = {39},
  number  = {7},
  pages   = {1359--1368},
  doi     = {10.1016/j.patcog.2005.10.025}
}
```
- IEEE: A. Kong, K. H. Cheung, D. Zhang, M. Kamel, J. You, "An analysis of BioHashing and its variants", Pattern Recognition, vol. 39, no. 7, pp. 1359–1368, 2006. doi: 10.1016/j.patcog.2005.10.025.
- ACM: Adams Kong, King-Hong Cheung, David Zhang, Mohamed Kamel, and Jane You. 2006. An analysis of BioHashing and its variants. Pattern Recognition 39, 7 (2006), 1359–1368. https://doi.org/10.1016/j.patcog.2005.10.025
- Verdict: matched (high), not retracted. Takeaway: zero-EER claims rely on the impostor never holding the token; without that assumption BioHashing can be worse than the bare biometric. Supports: Threat model, EER protocol (normal vs. stolen-token).

### 4. teoh2008cancellable — tags: seminal
```bibtex
@article{teoh2008cancellable,
  author  = {Teoh, Andrew B. J. and Kuan, Yip Wai and Lee, Sangyoun},
  title   = {Cancellable biometrics and annotations on BioHash},
  journal = {Pattern Recognition},
  year    = {2008},
  volume  = {41},
  number  = {6},
  pages   = {2034--2044},
  doi     = {10.1016/j.patcog.2007.12.002}
}
```
- IEEE: A. B. Teoh, Y. W. Kuan, S. Lee, "Cancellable biometrics and annotations on BioHash", Pattern Recognition, vol. 41, no. 6, pp. 2034–2044, 2008. doi: 10.1016/j.patcog.2007.12.002.
- ACM: Andrew B.J. Teoh, Yip Wai Kuan, and Sangyoun Lee. 2008. Cancellable biometrics and annotations on BioHash. Pattern Recognition 41, 6 (2008), 2034–2044. https://doi.org/10.1016/j.patcog.2007.12.002
- Verdict: matched (high), not retracted. Takeaway: BioHash formalised via JL as quantised random projections; stolen-token accuracy is poorer. Supports: Theory and EER predictions.

### 5. lacharme2013preimage — tags: seminal (attack)
```bibtex
@inproceedings{lacharme2013preimage,
  author    = {Lacharme, Patrick and Cherrier, Estelle and Rosenberger, Christophe},
  title     = {Preimage Attack on {BioHashing}},
  booktitle = {Proceedings of the 10th International Conference on Security and Cryptography (SECRYPT)},
  year      = {2013},
  pages     = {363--370},
  publisher = {SciTePress},
  doi       = {10.5220/0004524103630370}
}
```
- IEEE (author names added by hand; the Crossref record has none): P. Lacharme, E. Cherrier, C. Rosenberger, "Preimage Attack on BioHashing", Proceedings of the 10th International Conference on Security and Cryptography, pp. 363–370, 2013. doi: 10.5220/0004524103630370.
- ACM (author names added by hand): Patrick Lacharme, Estelle Cherrier, and Christophe Rosenberger. 2013. Preimage Attack on BioHashing. Proceedings of the 10th International Conference on Security and Cryptography (2013), 363–370. https://doi.org/10.5220/0004524103630370
- Verdict: matched (high), not retracted. Authors confirmed from the HAL full text and dblp. Takeaway: with seed and BioCode known, a GA reconstructs a feature vector that survives re-keying; also documents Gram–Schmidt, m = n and threshold 0. Supports: Attacks; parameter choices.

### 6. gomezbarrero2018general — tags: seminal (evaluation)
```bibtex
@article{gomezbarrero2018general,
  author  = {Gomez-Barrero, Marta and Galbally, Javier and Rathgeb, Christian and Busch, Christoph},
  title   = {General Framework to Evaluate Unlinkability in Biometric Template Protection Systems},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2018},
  volume  = {13},
  number  = {6},
  pages   = {1406--1420},
  doi     = {10.1109/TIFS.2017.2788000}
}
```
- IEEE: M. Gomez-Barrero, J. Galbally, C. Rathgeb, C. Busch, "General Framework to Evaluate Unlinkability in Biometric Template Protection Systems", IEEE Trans.Inform.Forensic Secur., vol. 13, no. 6, pp. 1406–1420, 2018. doi: 10.1109/TIFS.2017.2788000.
- ACM: Marta Gomez-Barrero, Javier Galbally, Christian Rathgeb, and Christoph Busch. 2018. General Framework to Evaluate Unlinkability in Biometric Template Protection Systems. IEEE Trans.Inform.Forensic Secur. 13, 6 (2018), 1406–1420. https://doi.org/10.1109/TIFS.2017.2788000
- Verdict: matched (high), not retracted. Takeaway: quantitative unlinkability from mated vs. non-mated cross-system score distributions; reads ISO/IEC 24745 as requiring irreversibility and unlinkability. Supports: Standards; optional unlinkability evaluation.

### 7. patel2015cancelable — tags: seminal (survey)
```bibtex
@article{patel2015cancelable,
  author  = {Patel, Vishal M. and Ratha, Nalini K. and Chellappa, Rama},
  title   = {Cancelable Biometrics: A review},
  journal = {IEEE Signal Processing Magazine},
  year    = {2015},
  volume  = {32},
  number  = {5},
  pages   = {54--65},
  doi     = {10.1109/MSP.2015.2434151}
}
```
- IEEE: V. M. Patel, N. K. Ratha, R. Chellappa, "Cancelable Biometrics: A review", IEEE Signal Process. Mag., vol. 32, no. 5, pp. 54–65, 2015. doi: 10.1109/MSP.2015.2434151.
- ACM: Vishal M. Patel, Nalini K. Ratha, and Rama Chellappa. 2015. Cancelable Biometrics: A review. IEEE Signal Process. Mag. 32, 5 (2015), 54–65. https://doi.org/10.1109/MSP.2015.2434151
- Verdict: matched (high), not retracted. Takeaway: overview of revocable, non-invertible transform schemes. Supports: Related work.

### 8. nandakumar2015biometric — tags: seminal (survey)
```bibtex
@article{nandakumar2015biometric,
  author  = {Nandakumar, Karthik and Jain, Anil K.},
  title   = {Biometric Template Protection: Bridging the performance gap between theory and practice},
  journal = {IEEE Signal Processing Magazine},
  year    = {2015},
  volume  = {32},
  number  = {5},
  pages   = {88--100},
  doi     = {10.1109/MSP.2015.2427849}
}
```
- IEEE: K. Nandakumar, A. K. Jain, "Biometric Template Protection: Bridging the performance gap between theory and practice", IEEE Signal Process. Mag., vol. 32, no. 5, pp. 88–100, 2015. doi: 10.1109/MSP.2015.2427849.
- ACM: Karthik Nandakumar and Anil K. Jain. 2015. Biometric Template Protection: Bridging the performance gap between theory and practice. IEEE Signal Process. Mag. 32, 5 (2015), 88–100. https://doi.org/10.1109/MSP.2015.2427849
- Verdict: matched (high), not retracted. Takeaway: protection properties are rarely achieved without an accuracy loss, and are hard to quantify (content PLAUSIBLE). Supports: Introduction and Discussion (performance trade-off).

### 9. rathgeb2011survey — tags: seminal (survey)
```bibtex
@article{rathgeb2011survey,
  author  = {Rathgeb, Christian and Uhl, Andreas},
  title   = {A survey on biometric cryptosystems and cancelable biometrics},
  journal = {EURASIP Journal on Information Security},
  year    = {2011},
  volume  = {2011},
  number  = {1},
  pages   = {3},
  doi     = {10.1186/1687-417X-2011-3}
}
```
- IEEE: C. Rathgeb, A. Uhl, "A survey on biometric cryptosystems and cancelable biometrics", EURASIP J. on Info. Security, vol. 2011, no. 1, 2011. doi: 10.1186/1687-417X-2011-3.
- ACM: Christian Rathgeb and Andreas Uhl. 2011. A survey on biometric cryptosystems and cancelable biometrics. EURASIP J. on Info. Security 2011, 1 (2011). https://doi.org/10.1186/1687-417X-2011-3
- Verdict: matched (high), not retracted. Note: `pages = {3}` is the article number implied by the DOI, not taken from Crossref. Takeaway: taxonomy of cryptosystems (key binding/generation) vs. cancelable transforms. Supports: Related work.

### 10. tapia2016gender — tags: seminal (leakage from binary codes)
```bibtex
@article{tapia2016gender,
  author  = {Tapia, Juan E. and Perez, Claudio A. and Bowyer, Kevin W.},
  title   = {Gender Classification From the Same Iris Code Used for Recognition},
  journal = {IEEE Transactions on Information Forensics and Security},
  year    = {2016},
  volume  = {11},
  number  = {8},
  pages   = {1760--1770},
  doi     = {10.1109/TIFS.2016.2550418}
}
```
- IEEE: J. E. Tapia, C. A. Perez, K. W. Bowyer, "Gender Classification From the Same Iris Code Used for Recognition", IEEE Trans.Inform.Forensic Secur., vol. 11, no. 8, pp. 1760–1770, 2016. doi: 10.1109/TIFS.2016.2550418.
- ACM: Juan E. Tapia, Claudio A. Perez, and Kevin W. Bowyer. 2016. Gender Classification From the Same Iris Code Used for Recognition. IEEE Trans.Inform.Forensic Secur. 11, 8 (2016), 1760–1770. https://doi.org/10.1109/TIFS.2016.2550418
- Verdict: matched (high), not retracted. Takeaway: recognition bits leak gender (77% all bits, 89% selected plus fusion, person-disjoint); confounds noted. Supports: Hypotheses for P2/P3; Discussion of confounds.

### 11. melzi2025cancelable — tags: recent (2022+)
```bibtex
@article{melzi2025cancelable,
  author  = {Melzi, Pietro and Otroshi Shahreza, Hatef and Rathgeb, Christian and Tolosana, Ruben and Vera-Rodriguez, Ruben and Fierrez, Julian and Marcel, S{\'e}bastien and Busch, Christoph},
  title   = {Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement},
  journal = {IEEE Access},
  year    = {2025},
  volume  = {13},
  pages   = {128420--128431},
  doi     = {10.1109/ACCESS.2025.3590989}
}
```
- IEEE: P. Melzi, et al., "Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement", IEEE Access, vol. 13, pp. 128420–128431, 2025. doi: 10.1109/ACCESS.2025.3590989.
- ACM: Pietro Melzi, Hatef Otroshi Shahreza, Christian Rathgeb, Ruben Tolosana, Ruben Vera-Rodriguez, Julian Fierrez, Sébastien Marcel, and Christoph Busch. 2025. Cancelable Face Biometrics With Soft-Biometric Privacy Enhancement. IEEE Access 13, (2025), 128420–128431. https://doi.org/10.1109/ACCESS.2025.3590989
- Verdict: matched (high), not retracted. Takeaway: after BioHashing, sex is estimable at 88% with a stolen shared key (vs. 92% unprotected) and at chance (50%) with secret user keys. Supports: Hypotheses and Discussion (closest prior experiment).

### 12. holler2018do — tags: seminal for EEG privacy
```bibtex
@inproceedings{holler2018do,
  author    = {H{\"o}ller, Yvonne and Uhl, Andreas},
  title     = {Do {EEG}-Biometric Templates Threaten User Privacy?},
  booktitle = {Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (IH\&MMSec)},
  year      = {2018},
  pages     = {31--42},
  publisher = {ACM},
  doi       = {10.1145/3206004.3206006}
}
```
- IEEE: Y. Höller, A. Uhl, "Do EEG-Biometric Templates Threaten User Privacy?", Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security, pp. 31–42, 2018. doi: 10.1145/3206004.3206006.
- ACM: Yvonne Höller and Andreas Uhl. 2018. Do EEG-Biometric Templates Threaten User Privacy? Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security (2018), 31–42. https://doi.org/10.1145/3206004.3206006
- Verdict: matched (high), not retracted. Takeaway: EEG template features, including the power spectrum, predicted sex (up to 0.70) and young vs. old (0.81). Supports: Motivation; P0 expectations.

### 13. wang2022cancellable — tags: recent (2022+)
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
- Verdict: matched (high), not retracted. Takeaway: the first cancellable EEG template (key-seeded permutation, Hadamard product, underdetermined projection); EER rose from 5.19% to 11.31% with eyes open. Supports: Related work (EEG); EER predictions.

### 14. dasgupta2003elementary — tags: seminal (theory)
```bibtex
@article{dasgupta2003elementary,
  author  = {Dasgupta, Sanjoy and Gupta, Anupam},
  title   = {An elementary proof of a theorem of {Johnson} and {Lindenstrauss}},
  journal = {Random Structures \& Algorithms},
  year    = {2003},
  volume  = {22},
  number  = {1},
  pages   = {60--65},
  doi     = {10.1002/rsa.10073}
}
```
- IEEE: S. Dasgupta, A. Gupta, "An elementary proof of a theorem of Johnson and Lindenstrauss", Random Struct Algorithms, vol. 22, no. 1, pp. 60–65, 2002. doi: 10.1002/rsa.10073. Crossref gives 2002, the online date; the volume is from 2003.
- ACM: Sanjoy Dasgupta and Anupam Gupta. 2002. An elementary proof of a theorem of Johnson and Lindenstrauss. Random Struct Algorithms 22, 1 (2002), 60–65. https://doi.org/10.1002/rsa.10073
- Verdict: matched (high), not retracted. Takeaway: Gaussian random projection preserves norms and distances within 1 ± ε at O(log N/ε²) dimensions; this is the basis of the norm-survival argument. Supports: Theory.

### 15. charikar2002similarity — tags: seminal (theory)
```bibtex
@inproceedings{charikar2002similarity,
  author    = {Charikar, Moses S.},
  title     = {Similarity estimation techniques from rounding algorithms},
  booktitle = {Proceedings of the 34th Annual ACM Symposium on Theory of Computing (STOC)},
  year      = {2002},
  pages     = {380--388},
  publisher = {ACM},
  doi       = {10.1145/509907.509965}
}
```
- IEEE: M. S. Charikar, "Similarity estimation techniques from rounding algorithms", Proceedings of the thiry-fourth annual ACM symposium on Theory of computing, pp. 380–388, 2002. doi: 10.1145/509907.509965. ("thiry" is the misspelling in the Crossref record.)
- ACM: Moses S. Charikar. 2002. Similarity estimation techniques from rounding algorithms. Proceedings of the thiry-fourth annual ACM symposium on Theory of computing (2002), 380–388. https://doi.org/10.1145/509907.509965
- Verdict: matched (high), not retracted. Takeaway: random-hyperplane sign hashes collide with probability 1 − θ/π, so Hamming distance in P3 estimates angle (cosine). Supports: Theory; matching-rule choice.

### Additional audited references (all matched unless noted)
- **teoh2004biohashing** — tags: seminal. Verdict: *mismatch on the first-author field only* (Crossref family name "Jin"); title, venue and year matched.
  ```bibtex
  @article{teoh2004biohashing,
    author  = {Teoh, Andrew Beng Jin and Ngo, David Chek Ling and Goh, Alwyn},
    title   = {Biohashing: two factor authentication featuring fingerprint data and tokenised random number},
    journal = {Pattern Recognition}, year = {2004}, volume = {37}, number = {11}, pages = {2245--2255},
    doi     = {10.1016/j.patcog.2004.04.011}
  }
  ```
  IEEE: A. T. B. Jin, D. N. C. Ling, A. Goh, "Biohashing: two factor authentication featuring fingerprint data and tokenised random number", Pattern Recognition, vol. 37, no. 11, pp. 2245–2255, 2004. doi: 10.1016/j.patcog.2004.04.011. ACM: Andrew Teoh Beng Jin, David Ngo Chek Ling, and Alwyn Goh. 2004. Biohashing: two factor authentication featuring fingerprint data and tokenised random number. Pattern Recognition 37, 11 (2004), 2245–2255. https://doi.org/10.1016/j.patcog.2004.04.011. Takeaway: original BioHashing (token × fingerprint features). Supports: Methods.
- **lumini2007improved** — seminal.
  ```bibtex
  @article{lumini2007improved, author={Lumini, Alessandra and Nanni, Loris}, title={An improved BioHashing for human authentication}, journal={Pattern Recognition}, year={2007}, volume={40}, number={3}, pages={1057--1065}, doi={10.1016/j.patcog.2006.05.030} }
  ```
  IEEE: A. Lumini, L. Nanni, "An improved BioHashing for human authentication", Pattern Recognition, vol. 40, no. 3, pp. 1057–1065, 2007. doi: 10.1016/j.patcog.2006.05.030. ACM: Alessandra Lumini and Loris Nanni. 2007. An improved BioHashing for human authentication. Pattern Recognition 40, 3 (2007), 1057–1065. https://doi.org/10.1016/j.patcog.2006.05.030. Takeaway: names stolen-token as BioHashing's main weakness. Supports: Threat model.
- **juels1999fuzzy** — seminal.
  ```bibtex
  @inproceedings{juels1999fuzzy, author={Juels, Ari and Wattenberg, Martin}, title={A fuzzy commitment scheme}, booktitle={Proceedings of the 6th ACM Conference on Computer and Communications Security (CCS)}, year={1999}, pages={28--36}, doi={10.1145/319709.319714} }
  ```
  IEEE: A. Juels, M. Wattenberg, "A fuzzy commitment scheme", Proceedings of the 6th ACM conference on Computer and communications security, pp. 28–36, 1999. doi: 10.1145/319709.319714. ACM: Ari Juels and Martin Wattenberg. 1999. A fuzzy commitment scheme. Proceedings of the 6th ACM conference on Computer and communications security (1999), 28–36. https://doi.org/10.1145/319709.319714. Takeaway: key binding via an error-correcting code (content PLAUSIBLE). Supports: Related work (alternatives to P1–P3).
- **juels2006fuzzy** — seminal.
  ```bibtex
  @article{juels2006fuzzy, author={Juels, Ari and Sudan, Madhu}, title={A Fuzzy Vault Scheme}, journal={Designs, Codes and Cryptography}, year={2006}, volume={38}, number={2}, pages={237--257}, doi={10.1007/s10623-005-6343-z} }
  ```
  IEEE: A. Juels, M. Sudan, "A Fuzzy Vault Scheme", Des Codes Crypt, vol. 38, no. 2, pp. 237–257, 2006. doi: 10.1007/s10623-005-6343-z. ACM: Ari Juels and Madhu Sudan. 2006. A Fuzzy Vault Scheme. Des Codes Crypt 38, 2 (2006), 237–257. https://doi.org/10.1007/s10623-005-6343-z. Takeaway: set-based key binding (content PLAUSIBLE). Supports: Related work.
- **achlioptas2003database** — seminal (theory).
  ```bibtex
  @article{achlioptas2003database, author={Achlioptas, Dimitris}, title={Database-friendly random projections: Johnson-Lindenstrauss with binary coins}, journal={Journal of Computer and System Sciences}, year={2003}, volume={66}, number={4}, pages={671--687}, doi={10.1016/S0022-0000(03)00025-4} }
  ```
  IEEE: D. Achlioptas, "Database-friendly random projections: Johnson-Lindenstrauss with binary coins", Journal of Computer and System Sciences, vol. 66, no. 4, pp. 671–687, 2003. doi: 10.1016/S0022-0000(03)00025-4. ACM: Dimitris Achlioptas. 2003. Database-friendly random projections: Johnson-Lindenstrauss with binary coins. Journal of Computer and System Sciences 66, 4 (2003), 671–687. https://doi.org/10.1016/S0022-0000(03)00025-4. Takeaway: ±1 entries suffice for JL. Supports: Methods (matrix choice).
- **goemans1995improved** — seminal (theory).
  ```bibtex
  @article{goemans1995improved, author={Goemans, Michel X. and Williamson, David P.}, title={Improved approximation algorithms for maximum cut and satisfiability problems using semidefinite programming}, journal={Journal of the ACM}, year={1995}, volume={42}, number={6}, pages={1115--1145}, doi={10.1145/227683.227684} }
  ```
  IEEE: M. X. Goemans, D. P. Williamson, "Improved approximation algorithms for maximum cut and satisfiability problems using semidefinite programming", J. ACM, vol. 42, no. 6, pp. 1115–1145, 1995. doi: 10.1145/227683.227684. ACM: Michel X. Goemans and David P. Williamson. 1995. Improved approximation algorithms for maximum cut and satisfiability problems using semidefinite programming. J. ACM 42, 6 (1995), 1115–1145. https://doi.org/10.1145/227683.227684. Takeaway: random-hyperplane rounding; separation probability θ/π (content PLAUSIBLE). Supports: Theory.
- **dantcheva2016what** — seminal (survey).
  ```bibtex
  @article{dantcheva2016what, author={Dantcheva, Antitza and Elia, Petros and Ross, Arun}, title={What Else Does Your Biometric Data Reveal? A Survey on Soft Biometrics}, journal={IEEE Transactions on Information Forensics and Security}, year={2016}, volume={11}, number={3}, pages={441--467}, doi={10.1109/TIFS.2015.2480381} }
  ```
  IEEE: A. Dantcheva, P. Elia, A. Ross, "What Else Does Your Biometric Data Reveal? A Survey on Soft Biometrics", IEEE Trans.Inform.Forensic Secur., vol. 11, no. 3, pp. 441–467, 2016. doi: 10.1109/TIFS.2015.2480381. ACM: Antitza Dantcheva, Petros Elia, and Arun Ross. 2016. What Else Does Your Biometric Data Reveal? A Survey on Soft Biometrics. IEEE Trans.Inform.Forensic Secur. 11, 3 (2016), 441–467. https://doi.org/10.1109/TIFS.2015.2480381. Takeaway: soft-biometric taxonomy across modalities. Supports: Related work (leakage).
- **terhorst2019suppressing** — seminal (suppression).
  ```bibtex
  @inproceedings{terhorst2019suppressing, author={Terh{\"o}rst, Philipp and Damer, Naser and Kirchbuchner, Florian and Kuijper, Arjan}, title={Suppressing Gender and Age in Face Templates Using Incremental Variable Elimination}, booktitle={2019 International Conference on Biometrics (ICB)}, year={2019}, pages={1--8}, doi={10.1109/ICB45273.2019.8987331} }
  ```
  IEEE: P. Terhörst, N. Damer, F. Kirchbuchner, A. Kuijper, "Suppressing Gender and Age in Face Templates Using Incremental Variable Elimination", 2019 International Conference on Biometrics (ICB), pp. 1–8, 2019. doi: 10.1109/ICB45273.2019.8987331. ACM: Philipp Terhörst, Naser Damer, Florian Kirchbuchner, and Arjan Kuijper. 2019. Suppressing Gender and Age in Face Templates Using Incremental Variable Elimination. 2019 International Conference on Biometrics (ICB) (2019), 1–8. https://doi.org/10.1109/ICB45273.2019.8987331. Takeaway: tree-importance-based removal of attribute-carrying variables. Supports: Discussion (mitigation).
- **otroshishahreza2023benchmarking** — recent (2022+). Verdict: *ambiguous* (format of the compound surname); title matched.
  ```bibtex
  @misc{otroshishahreza2023benchmarking, author={Otroshi Shahreza, Hatef and Melzi, Pietro and Osorio-Roig, Dail{\'e} and Rathgeb, Christian and Busch, Christoph and Marcel, S{\'e}bastien and Tolosana, Ruben and Vera-Rodriguez, Ruben}, title={Benchmarking of Cancelable Biometrics for Deep Templates}, year={2023}, eprint={2302.13286}, archivePrefix={arXiv}, doi={10.48550/arXiv.2302.13286} }
  ```
  IEEE: Shahreza, Hatef Otroshi, et al., "Benchmarking of Cancelable Biometrics for Deep Templates", 2023. ACM: Shahreza, Hatef Otroshi, Melzi, Pietro, Osorio-Roig, Dailé, Rathgeb, Christian, Busch, Christoph, Marcel, Sébastien, Tolosana, Ruben, and Vera-Rodriguez, Ruben. 2023. Benchmarking of Cancelable Biometrics for Deep Templates. Retrieved from https://arxiv.org/abs/2302.13286. (The tool's strings use the arXiv metadata name order. The correct form is "H. Otroshi Shahreza et al.", arXiv:2302.13286.) Takeaway: EER under normal vs. stolen keys for BioHash and a random-transform-plus-binarisation baseline across four modalities. Supports: EER predictions. Note: it is an arXiv preprint, so check whether a peer-reviewed version exists before citing it as peer-reviewed.
- **nautsch2019preserving** — seminal (speech privacy).
  ```bibtex
  @article{nautsch2019preserving, author={Nautsch, Andreas and Jim{\'e}nez, Abelino and Treiber, Amos and Kolberg, Jascha and Jasserand, Catherine and Kindt, Els and Delgado, H{\'e}ctor and Todisco, Massimiliano and Hmani, Mohamed Amine and Mtibaa, Aymen and Abdelraheem, Mohammed Ahmed and Abad, Alberto and Teixeira, Francisco and Matrouf, Driss and Gomez-Barrero, Marta and Petrovska-Delacr{\'e}taz, Dijana and Chollet, G{\'e}rard and Evans, Nicholas and Schneider, Thomas and Bonastre, Jean-Fran{\c{c}}ois and Raj, Bhiksha and Trancoso, Isabel and Busch, Christoph}, title={Preserving privacy in speaker and speech characterisation}, journal={Computer Speech \& Language}, year={2019}, volume={58}, pages={441--480}, doi={10.1016/j.csl.2019.06.001} }
  ```
  IEEE: A. Nautsch, et al., "Preserving privacy in speaker and speech characterisation", Computer Speech & Language, vol. 58, pp. 441–480, 2019. doi: 10.1016/j.csl.2019.06.001. ACM: Andreas Nautsch, Abelino Jiménez, Amos Treiber, et al. (23 authors) 2019. Preserving privacy in speaker and speech characterisation. Computer Speech & Language 58, (2019), 441–480. https://doi.org/10.1016/j.csl.2019.06.001. Takeaway: privacy requirements for speech biometrics and evaluation metrics. Supports: Related work (other modalities).

### Standards (no DOI; hand-built entries)
- **iso2022information** — tags: standard — verified on iso.org (page opened 2026-11-28).
  ```bibtex
  @techreport{iso2022information,
    organization = {ISO/IEC JTC 1/SC 27},
    institution  = {International Organization for Standardization and International Electrotechnical Commission},
    title        = {Information security, cybersecurity and privacy protection -- Biometric information protection},
    number       = {ISO/IEC 24745:2022},
    type         = {International Standard},
    edition      = {2},
    year         = {2022},
    month        = feb,
    url          = {https://www.iso.org/standard/75302.html},
    note         = {Accessed 2026-11-28}
  }
  ```
  IEEE (hand-built): *Information security, cybersecurity and privacy protection — Biometric information protection*, ISO/IEC 24745:2022, ISO/IEC, Feb. 2022. [Online]. Available: https://www.iso.org/standard/75302.html. ACM (hand-built): ISO/IEC. 2022. ISO/IEC 24745:2022 Information security, cybersecurity and privacy protection — Biometric information protection. International Standard (2nd ed.). https://www.iso.org/standard/75302.html. Takeaway: protection goals (confidentiality, integrity, renewability/revocability) and application models. Supports: Standards / requirements.
- **iso2018information** — tags: standard — verified on iso.org (page opened 2026-11-28; status: to be revised, with DIS 30136 under development).
  ```bibtex
  @techreport{iso2018information,
    organization = {ISO/IEC JTC 1/SC 37},
    institution  = {International Organization for Standardization and International Electrotechnical Commission},
    title        = {Information technology -- Performance testing of biometric template protection schemes},
    number       = {ISO/IEC 30136:2018},
    type         = {International Standard},
    edition      = {1},
    year         = {2018},
    month        = mar,
    url          = {https://www.iso.org/standard/53256.html},
    note         = {Accessed 2026-11-28; under revision as ISO/IEC DIS 30136}
  }
  ```
  IEEE (hand-built): *Information technology — Performance testing of biometric template protection schemes*, ISO/IEC 30136:2018, ISO/IEC, Mar. 2018. [Online]. Available: https://www.iso.org/standard/53256.html. ACM (hand-built): ISO/IEC. 2018. ISO/IEC 30136:2018 Information technology — Performance testing of biometric template protection schemes. International Standard (1st ed.). https://www.iso.org/standard/53256.html. Takeaway: metrics and reporting for accuracy, attack success and leakage; guidance on unlinkability and diversity. Supports: Evaluation methodology.

---

## References not verified through Scholar Sidekick (content status given; use with care)

### Takeaway
The items below were seen at abstract level (VERIFIED content) but not exported or audited, or were seen only in secondary sources (PLAUSIBLE), or not looked up (UNVERIFIED). Their DOIs are not given unless a source showed them.

### Cited Findings
- **Content VERIFIED (abstract); bibliographic record not audited:**
  - Osorio-Roig et al., "An Attack on Facial Soft-Biometric Privacy Enhancement," IEEE T-BIOM 2022 — [abstract](https://consensus.app/papers/details/w:41316473-c52a-4e52-9499-9a7d51a704cd/?utm_source=claude_desktop)
  - Mirjalili & Ross, IJCB 2017 — [abstract](https://consensus.app/papers/details/w:31392d85-7415-4a76-a914-921fb9e37022/?utm_source=claude_desktop)
  - Morales et al., SensitiveNets — [arXiv 1902.00334](https://arxiv.org/abs/1902.00334). The TPAMI version's DOI was not checked.
  - Krivokuća & Marcel 2019, BioHash finger vein — [abstract](https://consensus.app/papers/details/w:a4cf7849-2cd2-4555-94ea-1bc45cb5094c/?utm_source=claude_desktop)
  - Krivokuća Hahn & Marcel, IEEE TIFS 2022 survey — [abstract](https://consensus.app/papers/details/w:20f2eb0c-616c-4180-8376-d32d8003290f/?utm_source=claude_desktop)
  - Yang et al., JISA 2021 (ARM) — [abstract](https://consensus.app/papers/details/w:9e964cb5-7b64-4d7d-be55-93c605b07777/?utm_source=claude_desktop)
  - Dong, Jin & Teoh 2019 (GASAF) — [arXiv](https://arxiv.org/abs/1905.03021)
  - Dong et al. 2024 — [abstract](https://consensus.app/papers/details/w:53bc8986-3e9e-4be8-bb5b-76c90064e2c6/?utm_source=claude_desktop)
  - Otroshi Shahreza et al., TIFS 2023, maximal leakage — [abstract](https://consensus.app/papers/details/w:032854f4-1d98-493c-9016-50cda118fdcc/?utm_source=claude_desktop)
  - PolyCosGraph, TDSC 2022 — [abstract](https://consensus.app/papers/details/w:e2eb2947-e306-40d7-a471-ea216b3528ba/?utm_source=claude_desktop)
  - Wang et al., TIFS 2024 — [abstract](https://consensus.app/papers/details/w:630db212-6530-4a00-b4d8-ce6933cbd4c1/?utm_source=claude_desktop)
  - Paul et al. (random projections for SVMs) — [arXiv 1211.6085](https://arxiv.org/abs/1211.6085)
  - Shi et al. 2012 — [arXiv 1206.4651](https://arxiv.org/abs/1206.4651)
  - Li 2019, sign-full random projections — [abstract](https://consensus.app/papers/details/w:9a64e23b-cac3-44a8-9a9b-85d83179b444/?utm_source=claude_desktop)
  - Li, Mitzenmacher & Shrivastava 2013 — [arXiv 1308.2218](https://arxiv.org/abs/1308.2218)
  - IoM hashing (Jin et al.) — [arXiv 1703.05455](https://arxiv.org/abs/1703.05455)
  - MLP-Hash — [arXiv 2204.11054](https://arxiv.org/abs/2204.11054)
  - Yalavarthi et al. 2024 — [abstract](https://consensus.app/papers/details/w:bf0114ce-b272-41b1-9140-d1e00f86e32d/?utm_source=claude_desktop)
  - Verheyen et al., EuroS&P 2026 — [abstract](https://consensus.app/papers/details/w:4387cc17-e7d2-4c17-9633-deeacb31783f/?utm_source=claude_desktop)
  - TEMPER (preprint) — [arXiv 2604.11250](https://arxiv.org/abs/2604.11250)
  - Garofalo et al. 2020 — [abstract](https://consensus.app/papers/details/w:7bc61cb6-4009-4a2c-ae41-9a48bfc9cba0/?utm_source=claude_desktop)
  - Othman & Ross 2015 — [abstract](https://consensus.app/papers/details/w:fa1ab52f-f176-4414-a192-245f117e8a6c/?utm_source=claude_desktop)
  - Gomez-Barrero et al. 2016, Bloom filters — [abstract](https://consensus.app/papers/details/w:1545907b-ad16-4941-98e1-4cd338576345/?utm_source=claude_desktop)
  - Abdullahi et al. 2023 — [abstract](https://consensus.app/papers/details/w:91852b3c-89cc-45dc-8a2d-1ea5c19aa81d/?utm_source=claude_desktop)
  - Belguechi et al. 2025 — [abstract](https://consensus.app/papers/details/w:97b51a39-8780-4212-bc3b-829a8fb067bd/?utm_source=claude_desktop)
  - Jain, Nandakumar & Nagar 2008 — [abstract](https://consensus.app/papers/details/w:c71d4b92-d879-4830-bfcb-4fa1453fce64/?utm_source=claude_desktop)
  - Nanni & Lumini 2006 — [abstract](https://consensus.app/papers/details/w:fe12cb19-94ed-42ac-968d-9d6a98894b1a/?utm_source=claude_desktop)
- **PLAUSIBLE (secondary or search summary only):**
  - Kuehlkamp, Becker & Bowyer, WACV 2017. A search snippet listed DOI 10.1109/WACV.2017.133, which was not resolved. — [arXiv 1702.01304](https://arxiv.org/pdf/1702.01304)
  - Maiorana, La Rocca & Campisi 2015, cognitive biometric cryptosystems (EEG), and earlier turbo-code EEG work — [EUSIPCO 2017 PDF, secondary](https://new.eurasip.org/Proceedings/Eusipco/Eusipco2017/papers/1570347072.pdf)
  - Damaševičius et al. 2018 (EEG commitment scheme) — [DOI link from search](https://www.doi.org/10.1155/2018/1867548)
  - Teoh & Yuang 2007, multispace random projections, IEEE TSMC-B (DOI 10.1109/TSMCB.2007.903538 appeared in an index record; not resolved).
- **UNVERIFIED (not looked up in this session):**
  - Johnson & Lindenstrauss 1984 (Contemporary Mathematics 26).
  - Topcu et al. 2016 (sparse-recovery attacks on biometric hashing).
  - Arriaga & Vempala (margin preservation under random projection).
  - Cho & Saul (arc-cosine kernels, which would formalise "sign random features").
  - ISO/IEC 30136 attacker-knowledge levels and any clause numbers in 24745 or 30136.

### Inferences
- **ANALYSIS.** For the student's paper, the 15 most-recommended entries plus the two ISO standards are enough to cover related work, threat model, method and predictions. Everything else is optional support.

### Gaps
- If the course requires every citation to pass the Scholar Sidekick audit, the abstract-verified items above need a further export and audit run, at most 25 per call. That run failed for some batches today because of 30-second timeouts, and batches of 5–8 worked.
