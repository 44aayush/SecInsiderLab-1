# Course requirements, paper format (ACM vs IEEE), link validity, citation and repository hygiene: Lab 5 EEG template-privacy mini-project

All sources accessed 2026-11-28. Labels: **VERIFIED** = seen in the primary source opened in this session; **PLAUSIBLE** = secondary source, search summary, or general knowledge only; **UNVERIFIED** = not confirmed.

**Tools used / failed**
- Bash + `python -I` (stdlib `zipfile`/`re`) to extract slide text from a *copy* of `Lab_5.pptx` in the scratchpad. The original was not opened or modified. python-pptx is **not installed**, so I did not use it.
- Read / Grep on local files (`LICENSE`, `Security mini project ideas.md`).
- Playwright MCP (`browser_navigate`, `browser_evaluate`, `browser_close`) for: both Overleaf template pages (including "View Source"), acm.org proceedings-template page, ACM plagiarism policy, OpenNeuro ds005385 page (including the BibTeX tab), IEEE conference-templates page, IEEE plagiarism page. **Failed:** iso.org (`/standard/75302.html`) returned a Cloudflare "Just a moment..." bot challenge (HTTP 403). I did not try to bypass it. Side effect: Playwright wrote snapshot and console files to `D:\Masters\WiSe 26-27\Sec Insider Lab 1\.playwright-mcp\`. I moved them to the scratchpad (`...\scratchpad\course\playwright-artefacts\`) and removed the folder, so the course folders are back to their original state. The browser is closed.
- curl (`-L`, with status, final URL and title) for link checks, DataCite REST API, CTAN, GitHub raw files (`ACM-Reference-Format.bst`, `acmart.dtx`, `IEEEtran.bst`, `IEEEtran.cls`, `Python.gitignore`), the IEEEtran_bst_HOWTO PDF (read with `pdftotext`), MNE/scikit-learn/DataLad cite pages, GitHub Docs, the IEC Webstore, Nature pages, the CC0 deed and the PDDL page. **Failed or blocked with curl:** iso.org (403), scc-ccn.ca (403), acm.org plagiarism page (403 to curl, then fetched with Playwright), ieee.org pages (HTTP 202 shell to curl, then fetched with Playwright).
- WebSearch, used as a stand-in for Perplexity (not available), for 4 queries: the ISO/IEC 24745 and 30136 metadata, talk pacing, and PowerPoint video embedding.
- Scholar Sidekick `exportCitation` (format `bib`) for 7 DOIs. Its output has errors, described in section 4.
- Not used: Firecrawl (not needed because Playwright worked), the anthropic-skills:pptx skill.

---

## 1. What the Lab 5 slides actually require (and differences from the supplied summary)

### Takeaway
The slides require a **research paper written with the "official ACM SIG Proceedings LaTeX template" on Overleaf, with ACM citation style**. The Overleaf project must be shared with the instructor. The paper is graded as a research paper (writing, citations, background, academic figures/tables/algorithms) against a checklist that includes at least 10–15 relevant academic references. The talk lasts exactly 12 minutes. Code goes on GitHub and the repository link is shared. A demo is optional but "highly recommended", and any live demo must be a pre-recorded video that is **also emailed before the presentation** and fits inside the 12 minutes. The supplied summary is accurate but leaves out several requirements (listed below). The slides say **nothing** about IEEE, page limits, column format, anonymity or licences.

### Cited Findings
Source for all items in this section: `Lab5\Lab_5.pptx`, 9 slides, text extracted read-only from a copy. Dates, deadlines, names and email addresses on the slides are deliberately left out.
- Slide 3, "Final Report Format": the project must be a research paper, not the earlier lab-report template, using "the official ACM SIG Proceedings LaTeX template" with a hyperlink to `https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty`. Required structure: Title & Authors; Abstract; Introduction; Related Work / Literature Review; Methodology; Experiments / Implementation; Results & (Discussion if necessary); Conclusion; References (ACM citation style). — **VERIFIED**
- Slide 4, "Overleaf Requirements": each group creates an Overleaf project *using the ACM template* and shares it with the instructor by a sharing deadline (date omitted). — **VERIFIED**
- Slide 5, "Final Submission": evaluated as a research paper. Writing must be clear and formal, citations properly formatted, research background well developed, and figures, tables and algorithms in academic style. Students are told to read relevant research papers. — **VERIFIED**
- Slide 6, "Research Expectations": read papers on the topic, follow scientific writing standards, justify the approach, give evidence, results and comparison, and do not copy text (paraphrase and cite, no plagiarism). — **VERIFIED**
- Slide 7, "Quality Checklist": paper follows ACM format; at least 10–15 relevant academic references (according to the topic); clear problem statement; well-structured methodology; visuals (figures, graphs, tables); results analysed properly; conclusion summarises contributions; Overleaf shared by the deadline. — **VERIFIED**
- Slide 8, "Presentation session and code Submission": each group has exactly 12 minutes and should practise to stay within time. Code must be uploaded to GitHub and the repository link shared with the instructors. — **VERIFIED**
- Slide 9, "Demonstrations": highly recommended but optional. A project with a live demonstration MUST prepare a pre-recorded video, **submitted by email before the presentation**. The video may be played during the talk but must fit within the 12-minute limit. A well-made demo video can replace many slides. — **VERIFIED**
- Compared with the supplied summary:
  - Matches: research paper rather than the lab-report template; the ACM SIG Proceedings template on Overleaf at that exact URL; ACM citation style; the section list; sharing with the instructor; the four grading points; 10–15 references; 12 minutes; GitHub; optional demo as a video within 12 minutes. — **VERIFIED**
  - Left out of the summary:
    - the video must be **emailed before** the talk;
    - demos are "highly recommended";
    - the GitHub **link must be shared**;
    - the "Research Expectations" items (justify the approach, give evidence and comparison, paraphrase and cite);
    - the rest of the checklist: clear problem statement, structured methodology, visuals, properly analysed results, a conclusion that summarises contributions, and the ACM format check;
    - the reference requirement is for *relevant academic* references.
    — **VERIFIED**
  - Wording detail: the slides call the template "ACM SIG Proceedings". As section 2 shows, the linked page now serves the modern `acmart`/`sigconf` class, not the legacy SIG classes. — **VERIFIED**
- Not stated anywhere on the slides: page limit, word count, one- or two-column requirement, anonymised submission, submission file format (PDF upload vs Overleaf share), code licence, or whether IEEE format is acceptable. — **VERIFIED** (absence, in all 9 slides and their notes; the notes slides contain no text)
- Context from `Security mini project ideas.md`: the file describes five other project ideas (MCP-Sentinel, ChainScan, QuantumReady, RED-Check, AgentTrap) and contains **no EEG or biometric project**. The only relevant context is general:
  - every idea's plan ends with "report, demo (video) and slides" plus a GitHub repository;
  - ethics and law notes stress testing only on your own systems;
  - the file's authors argue for avoiding ML-heavy designs because other course labs already cover ML detection.

  That last point is a recommendation in a brainstorming file, not a course rule. — **VERIFIED** (local file)

### Inferences
- The slides tie *three* items to ACM: the template, the citation style, and the "Paper follows ACM format" check. Delivering an IEEE paper without approval would visibly fail one checklist item. The student should get a written decision from **both** the course instructor and the project supervisor before choosing, for example: "ACM `sigconf` on Overleaf for the course deliverable. Is an IEEE version also needed for the supervisor?"
- The EEG project is ML-based (inferring attributes from templates). The "justify your approach" and "comparison" expectations suggest including a baseline comparison and explaining why ML-based attribute inference is the right threat model.

### Gaps
- The slides do not resolve the ACM-vs-IEEE conflict. Only the instructor or supervisor can.
- No page limit is stated. ACM `sigconf` has no built-in limit, so this must be asked.

---

## 2. ACM vs IEEE template facts and official guidance

### Takeaway
The Overleaf "ACM SIG Proceedings Template" in the slides is ACM's **current `acmart` class with the `sigconf` option** (v2.19), using `ACM-Reference-Format.bst`. It is **not** the legacy `sig-alternate`/`acm_proc_article-sp` classes. ACM's own page says `acmart` replaces all earlier class files and that proceedings must use `sigconf` (or SIGPLAN). The Overleaf "IEEE Conference Template" is an older (about 7 years) official IEEE starter using `\documentclass[conference]{IEEEtran}` with a **hand-typed `thebibliography`** (no `.bst` set). IEEE's official page points to IEEEtran in conference mode and to a separate BibTeX bundle (IEEEtran.bst).

### Cited Findings
**ACM Overleaf template.** Opened with Playwright; final URL unchanged: `https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty`.
- Title "Association for Computing Machinery (ACM) - SIG Proceedings Template". Badge "Official". Author: Association for Computing Machinery (ACM). Last updated "4 months ago" (relative, as displayed on 2026-11-28). Licence: "Other (as stated in the work)". Tags: Conference Paper, Two-column, ACM Official Sample Papers. — **VERIFIED** ([Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty))
- The abstract says it is a sample for ACM SIG conference proceedings (except SIGPLAN) using **acmart.cls v2.19 (2026/07/02)**, and that most proceedings authors use `sigconf`. It also says ACM review submissions should use the `manuscript` option. — **VERIFIED** ([Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty))
- "Open as Template" parameters: `mainFile=sigconf.tex`, `latexEngine=pdflatex`, `texImage=texlive-full:2026.1`. — **VERIFIED** (link on the same page)
- View Source (sigconf.tex):
  - line 47 `\documentclass[sigconf]{acmart}`;
  - `\setcopyright{acmlicensed}`, placeholder `\acmDOI{XXXXXXX.XXXXXXX}`, and an `\acmConference[Conference acronym 'XX]...` placeholder;
  - `\bibliographystyle{ACM-Reference-Format}` with `\bibliography{sample-base}`;
  - author-year citation is an optional switch (`\citestyle{acmauthoryear}`, shown in the guidance text).
  - No `sig-alternate`, `sig-alternate-05-2015` or `acm_proc_article-sp` class is used.
  — **VERIFIED** ([Overleaf ACM](https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty))
- Column/page format: two-column (Overleaf tag "Two-column"; `sigconf` is the proceedings format). — **VERIFIED** (tag); paper size not checked.

**ACM official guidance.** Opened with Playwright: `https://www.acm.org/publications/proceedings-template`, page title "ACM Primary Article Template".
- `acmart.cls` is the official ACM Primary Article template for LaTeX and consolidates 8 earlier journal and proceedings templates. The LaTeX package is listed as **Version 2.21** with "last update November 3, 2026". — **VERIFIED** ([ACM template page](https://www.acm.org/publications/proceedings-template))
- The page says the consolidated package **replaces all previous independent class files and packages**. It also says conference proceedings must use either the "sigconf" or the "SIGPLAN" proceedings template, with most authors using sigconf. — **VERIFIED** ([ACM template page](https://www.acm.org/publications/proceedings-template)). The word "deprecated" does not appear; calling the old SIG classes "superseded" is my paraphrase of "replaces". — **PLAUSIBLE** wording
- The template requires the Libertine font set, does not allow font substitution or margin changes, links to the Overleaf ACM-official gallery, and asks authors to follow ACM reference formats. Its download is `portalparts.acm.org/hippo/latex_templates/acmart-primary.zip` and its guide is `acmart.pdf`. — **VERIFIED** ([ACM template page](https://www.acm.org/publications/proceedings-template))
- ACM reference-format page: using your .bib with the ACM .bst should need minimal editing, and ACM prefers full author names to initials. — **VERIFIED** ([ACM reference formatting](https://www.acm.org/publications/authors/reference-formatting))
- CTAN `acmart`: Version **2.22, 2026-11-25**, LPPL 1.3, maintainer Boris Veytsman, included in TeX Live and MiKTeX. — **VERIFIED** ([CTAN acmart](https://ctan.org/pkg/acmart))
- `acmart.dtx` (GitHub master): the option `nonacm` typesets a non-ACM document without the conference/journal headers and footers (currently Creative Commons licence only). Options `review` and `anonymous` exist; `manuscript` is the default format. — **VERIFIED** ([acmart.dtx](https://raw.githubusercontent.com/borisveytsman/acmart/master/acmart.dtx))
- Version drift: the Overleaf copy is 2.19, the ACM page lists 2.21, and CTAN lists 2.22. — **VERIFIED** (three sources above)

**IEEE Overleaf template.** Opened with Playwright; final URL unchanged: `https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn`.
- Title "IEEE Conference Template". Badge "Official". Author: IEEE. Last updated "7 years ago". Licence: "Other (as stated in the work)". Tags: Conference Paper, IEEE Official Templates, IEEE (all). Described as a "starter file" for IEEE conference papers. — **VERIFIED** ([Overleaf IEEE](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn))
- `mainFile=conference_101719.tex`, pdflatex, TeX Live 2026.1. The source starts with `\documentclass[conference]{IEEEtran}` and `\IEEEoverridecommandlockouts`, and loads `cite`, `amsmath,amssymb,amsfonts`, `algorithmic`, `graphicx`, `textcomp` and `xcolor`. The references are a manual `\begin{thebibliography}{00}` with `\bibitem{b1}` to `{b7}`; **no `\bibliographystyle` or `.bib` is set up**. The source ends with a red warning to remove all template guidance text before submission. — **VERIFIED** ([Overleaf IEEE](https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn))
- IEEEtran.cls (CTAN) defaults: US letter paper, 10 pt, two-column; `conference` is one of its mode options. — **VERIFIED** ([IEEEtran.cls on CTAN](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/IEEEtran.cls))
- CTAN `IEEEtran`: class version **1.8b**, LPPL 1.3, © 2001–2015 Michael Shell. — **VERIFIED** ([CTAN IEEEtran](https://ctan.org/pkg/ieeetran)). `IEEEtran.bst` header: **Version 1.14 (2015/08/26)**. — **VERIFIED** ([IEEEtran.bst](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran.bst))

**IEEE official guidance.** Opened with Playwright: `https://www.ieee.org/conferences/publishing/templates.html`, which redirects to `https://www.ieee.org/conferences/publishing/templates`, page title "Manuscript Templates for Conference Proceedings | IEEE".
- IEEE strongly encourages its conference templates and warns that guidance text must be removed. It offers:
  - Word templates (US letter and A4, updated 2024);
  - "LaTeX Template Instructions", linking to CTAN `IEEEtran_HOWTO.pdf`, with a reminder to use the template's conference mode;
  - a LaTeX template ZIP (updated 2024);
  - "LaTeX Bibliography Files" (`IEEEtranBST2.zip`);
  - the Overleaf gallery `ieee-official`;
  - a link to the IEEE Template Selector (`template-selector.ieee.org`).
  — **VERIFIED** ([IEEE templates](https://www.ieee.org/conferences/publishing/templates))
- I did not navigate the IEEE Template Selector or the Author Center (journal-oriented). — gap

### Inferences
- The "legacy vs current" question is settled: the slide link already gives the current `acmart`/`sigconf`. Old tutorials about `sig-alternate.cls` do not apply.
- For a course paper that will not be published by ACM, `\documentclass[sigconf,nonacm]{acmart}` (or deleting the placeholder rights/DOI/conference block) avoids printing a fake "Conference acronym 'XX" footer and an ACM copyright notice. Whether the instructor accepts `nonacm` is an assumption to check with them.
- An IEEE version would need `\bibliographystyle{IEEEtran}` plus `\bibliography{refs}` added to the Overleaf starter, which currently uses hand-typed references. The Overleaf IEEE starter is about 7 years old, while IEEE's ZIP is marked "updated 2024", so the two may differ slightly.
- Both formats are two-column, so figures, tables and algorithm floats sized for one transfers reasonably to the other. Section headings and the bibliography are where they differ.

### Gaps
- Exact absolute "last updated" dates for both Overleaf templates. The pages show only relative times.
- Whether the Overleaf IEEE project bundles its own `IEEEtran.cls`, and which version. This needs opening the project, which requires an Overleaf login.

---

## 3. Link validity

### Takeaway
All 7 links from the project description and course slides resolve (HTTP 200), as does the dataset DOI. The Nature final URLs carry a `?error=cookies_not_supported` parameter only because curl does not keep cookies; they are not broken.

### Cited Findings
| # | URL (as given) | HTTP (curl -L) | Final URL | Page title (abridged) | Method | Accessed | Label |
|---|---|---|---|---|---|---|---|
| 1 | https://iris.landsbokasafn.is/en/publications/do-eeg-biometric-templates-threaten-user-privacy/ | 200, 0 redirects | same | "Do EEG-biometric templates threaten user privacy? - … IRIS / The Iceland Research Information System" | curl | 2026-11-28 | VERIFIED |
| 2 | https://openneuro.org/datasets/ds005385/versions/1.0.3 | 200, 0 redirects | same | curl sees the app shell "OpenNeuro". The rendered title (Playwright) is "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up - OpenNeuro" | curl + Playwright | 2026-11-28 | VERIFIED |
| 3 | https://www.nature.com/articles/s41597-024-03797-w | 200, 3 redirects | same path + cookie-check query | "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up \| Scientific Data" | curl | 2026-11-28 | VERIFIED |
| 4 | https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html | 200, 0 redirects | same | "Max Planck Institut Leipzig Mind-Brain-Body Dataset - LEMON" | curl | 2026-11-28 | VERIFIED |
| 5 | https://doi.org/10.1038/sdata.2018.308 | 200, 4 redirects | https://www.nature.com/articles/sdata2018308 (+ cookie query) | "A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults \| Scientific Data" | curl | 2026-11-28 | VERIFIED |
| 6 | https://www.overleaf.com/latex/templates/association-for-computing-machinery-acm-sig-proceedings-template/bmvfhcdnxfty | 200, 0 redirects | same | "Association for Computing Machinery (ACM) - SIG Proceedings Template - Overleaf, Online LaTeX Editor" | curl + Playwright | 2026-11-28 | VERIFIED |
| 7 | https://www.overleaf.com/latex/templates/ieee-conference-template/grfzhhncsfqn | 200, 0 redirects | same | "IEEE Conference Template - Overleaf, Online LaTeX Editor" | curl + Playwright | 2026-11-28 | VERIFIED |
| 8 | https://doi.org/10.18112/openneuro.ds005385.v1.0.3 (dataset DOI) | 200, 1 redirect | https://openneuro.org/datasets/ds005385/versions/1.0.3 | (OpenNeuro, as #2) | curl | 2026-11-28 | VERIFIED |

- Link 1 content: the IRIS record is Höller, Y. & Uhl, A., "Do EEG-biometric templates threaten user privacy?", *IH&MMSec 2018 – Proceedings of the 6th ACM Workshop on Information Hiding and Multimedia Security*, ACM, pp. 31–42, ISBN 9781450356251, DOI 10.1145/3206004.3206006, published 14 Jun 2018, peer-reviewed conference contribution. The abstract reports 60 subjects, 16 feature vectors (one power spectrum and 15 multivariate-autoregressive features), and classification of sex, age, epilepsy and CNS medication from templates. — **VERIFIED** ([IRIS](https://iris.landsbokasafn.is/en/publications/do-eeg-biometric-templates-threaten-user-privacy/))
- Other pages checked for this dossier:
  - acm.org pages: curl got 403 on the plagiarism page; Playwright loaded both acm.org pages fine. — **VERIFIED**
  - ieee.org pages: curl got HTTP 202 shells; Playwright loaded them fine. — **VERIFIED**
  - iso.org `/standard/75302.html` and `/standard/53256.html`: 403 behind a Cloudflare challenge for both curl and Playwright. Not bypassed. — **VERIFIED** (that they are blocked to automation)

### Inferences
- The key paper (link 1) is itself an **ACM** venue paper (IH&MMSec, DOI prefix 10.1145). Cite it as `@inproceedings` with the DOI rather than the IRIS URL.

### Gaps
- I did not confirm that iso.org pages work in a normal browser. They are very likely fine for humans (bot protection only), but this is **UNVERIFIED** here.

---

## 4. Format-neutral BibTeX, citing datasets/software/standards, and plagiarism hygiene

### Takeaway
Use only entry types that **both** `ACM-Reference-Format.bst` and `IEEEtran.bst` define: `@article`, `@inproceedings`, `@book`, `@incollection`, `@techreport`, `@manual`, `@misc`, `@online`, theses. Cite **datasets, software and standards as `@misc`** with `howpublished`, `year`, `doi` and `url`. Give a **bare DOI** in `doi` *and* `url = {https://doi.org/<DOI>}`. ACM prints the DOI (and hides the URL), while IEEEtran.bst **has no `doi` field** and prints only the URL. Put access dates in `note`. Do not paste the BibTeX exported by OpenNeuro or Scholar Sidekick without editing it.

### Cited Findings
**Entry types and fields (read from the .bst sources).**
- `ACM-Reference-Format.bst` (GitHub master; header version 2.2, acmart-version 2.22) defines these entry types: article, underreview, book, booklet, inbook, incollection, inproceedings, presentation, conference, manual, mastersthesis, misc, online, game, video, artifactsoftware, artifactdataset, **software, dataset**, preprint, phdthesis, periodical, proceedings, collection, techreport, unpublished. `default.type` is `misc`. There is **no `standard` type**. — **VERIFIED** ([ACM-Reference-Format.bst](https://raw.githubusercontent.com/borisveytsman/acmart/master/ACM-Reference-Format.bst))
- ACM fields include `doi`, `url`, `howpublished`, `note`, `lastaccessed`, `distinctURL`, `archived`, `eprint`/`primaryclass`, `isbn`, `issn`, `articleno`, `numpages`. The URL is suppressed when a DOI is present unless `distinctURL` is set. `strip.doi` removes only `http://` / `https://` prefixes from DOIs. — **VERIFIED** ([ACM-Reference-Format.bst](https://raw.githubusercontent.com/borisveytsman/acmart/master/ACM-Reference-Format.bst); [acmart.dtx](https://raw.githubusercontent.com/borisveytsman/acmart/master/acmart.dtx))
- The acmart documentation says ACM prefers DOIs to URLs. It offers `lastaccessed` and `archived` for URLs, `@online` and `@game` for web pages and games, and `@ArtifactSoftware` / `@ArtifactDataset` (synonyms `software` / `dataset`) for software and datasets. — **VERIFIED** ([acmart.dtx](https://raw.githubusercontent.com/borisveytsman/acmart/master/acmart.dtx); [ACM BibTeX formatting](https://www.acm.org/publications/authors/bibtex-formatting)). The bst I inspected is newer (2.22) than the Overleaf template's 2.19. ACM's own BibTeX page already shows `@ArtifactSoftware` examples, so it is **PLAUSIBLE** that 2.19 supports these types too.
- `IEEEtran.bst` v1.14 defines these entry types: article, book, booklet, electronic, inbook, incollection, inproceedings, manual, mastersthesis, misc, patent, periodical, phdthesis, proceedings, **standard**, techreport, unpublished, conference, and aliases online / internet / webpage / www (all mapped to electronic), plus IEEEtranBSTCTL. `default.type` is `misc`. There is **no `software` or `dataset` type**. — **VERIFIED** ([IEEEtran.bst](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran.bst))
- The IEEEtran.bst ENTRY field list contains `url`, `howpublished`, `note`, `organization`, `language` and others, but **no `doi`** and no `lastaccessed`. — **VERIFIED** ([IEEEtran.bst](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran.bst)). URLs are printed with the prefix "[Online]. Available:". — **VERIFIED** (same file)
- IEEEtran_bst_HOWTO:
  - unsupported fields are silently ignored, but a cited entry *type* the style does not support makes BibTeX complain, so non-standard types should go in a separate .bib file;
  - `howpublished` is extended to electronic, manual, standard and techreport;
  - `@standard` is for published standards, with `@misc` + `howpublished` as an alternative;
  - for software, cite the user manual, or use `electronic` for online software, with `misc` as a last resort;
  - laws use `misc`.
  — **VERIFIED** ([IEEEtran_bst_HOWTO.pdf](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran_bst_HOWTO.pdf))
- The HOWTO calls an unsupported cited entry type an error. In practice classic BibTeX prints a warning ("entry type … isn't style-file defined") and falls back to `default.type` (misc in both styles). — **PLAUSIBLE** (general BibTeX behaviour, not tested here). Either way, `@dataset`/`@software` under IEEE and `@standard` under ACM would not format as intended.
- The IEEE HOWTO uses `\bibliography{IEEEabrv,mybibfile}`. IEEEabrv supplies IEEE journal-name string macros, which ACM's bst does not provide. — **VERIFIED** ([HOWTO](https://mirrors.ctan.org/macros/latex/contrib/IEEEtran/bibtex/IEEEtran_bst_HOWTO.pdf))

**Exported BibTeX quality (checked this session).**
- OpenNeuro's "How To Cite → BibTeX" for ds005385 produces `@dataset{ds005385:1.0.3, … doi = {doi:10.18112/openneuro.ds005385.v1.0.3}, publisher = {OpenNeuro}}` with a title wrapped in literal double quotes. — **VERIFIED** ([OpenNeuro ds005385](https://openneuro.org/datasets/ds005385/versions/1.0.3)). Problems: `@dataset` is unknown to IEEEtran; the `doi:` prefix is not stripped by ACM's `strip.doi` (it strips only URL prefixes, **VERIFIED**), so the printed link would become `https://doi.org/doi:10…` (**PLAUSIBLE** effect); and the quotes would print literally.
- Scholar Sidekick `exportCitation` returned:
  - Höller & Uhl as `@misc` carrying a `journal` field. It should be `@inproceedings` with `booktitle`.
  - MNE's 2013 paper with **only the first author**.
  - The OpenNeuro dataset with each author double-braced, so they are treated as corporate names, which breaks sorting and initials.
  — **VERIFIED** (tool output). These exports need hand correction.

**Verified metadata for the project's key sources.**
- **Dortmund dataset (OpenNeuro ds005385 v1.0.3).** DOI **10.18112/openneuro.ds005385.v1.0.3** is confirmed. DataCite lists creators Edmund Wascher, Daniel Schneider, Patrick D. Gajewski and Stephan Getzmann; publisher OpenNeuro; year 2025; resourceTypeGeneral Dataset; state findable. Its `rightsList` is empty. — **VERIFIED** ([DataCite API](https://api.datacite.org/dois/10.18112/openneuro.ds005385.v1.0.3)). The OpenNeuro page shows the same DOI, **License CC0**, version 1.0.3 created 2025-05-05 (versions 1.0.0–1.0.2 dated 2024-07-31), and a size of **74.07 GB**. — **VERIFIED** ([OpenNeuro](https://openneuro.org/datasets/ds005385/versions/1.0.3)). The dataset README text cites the **v1.0.0** DOI, so cite the version actually downloaded (1.0.3). — **VERIFIED**
- **Dortmund data descriptor.** Getzmann, S., Gajewski, P. D., Schneider, D., Wascher, E. (2024). "Resting-state EEG data before and after cognitive activity across the adult lifespan and a 5-year follow-up." *Scientific Data* 11, 988, doi:10.1038/s41597-024-03797-w. Online 2024-09-10, CC BY 4.0. The author order differs from the dataset record (Wascher first there). — **VERIFIED** ([Nature](https://www.nature.com/articles/s41597-024-03797-w))
- **LEMON.** The page states "Data Sharing License PDDL". Data is served from the AWS S3 bucket `fcp-indi/data/Projects/INDI/MPI-LEMON`. Users are pointed to the data descriptor (Babayan et al., 2019). — **VERIFIED** ([LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html)). Descriptor: Babayan, A. et al. (2019). "A mind-brain-body dataset of MRI, EEG, cognition, emotion, and peripheral physiology in young and old adults." *Scientific Data* 6, 180308, doi:10.1038/sdata.2018.308. — **VERIFIED** ([Nature](https://www.nature.com/articles/sdata2018308))
- **MNE-Python** (docs for 1.13.2). Cite the version-specific Zenodo DOI of the release you used (the concept DOI is 10.5281/zenodo.592483) **and** Gramfort et al. (2013), "MEG and EEG data analysis with MNE-Python", *Frontiers in Neuroscience* 7(267):1–13, doi:10.3389/fnins.2013.00267. The page gives an `@article` BibTeX with all 11 authors. — **VERIFIED** ([MNE cite](https://mne.tools/stable/documentation/cite.html))
- **DataLad.** Cite Halchenko, Y. O. et al. (2021), "DataLad: distributed system for joint management of code, data, and their relationship", *Journal of Open Source Software* 6(63), 3262, doi:10.21105/joss.03262. — **VERIFIED** ([datalad.org](https://www.datalad.org/))
- **scikit-learn** (docs 1.9.1). Cite Pedregosa et al., "Scikit-learn: Machine Learning in Python", *JMLR* 12, pp. 2825–2830, 2011, given as `@article`. No DOI is given. — **VERIFIED** ([scikit-learn About](https://scikit-learn.org/stable/about.html))
- **ISO/IEC 24745:2022.**
  - Metadata: "Information security, cybersecurity and privacy protection — Biometric information protection", Edition 2.0, published 2022-02-08, 63 pp., ISO/IEC JTC 1/SC 27, ICS 35.030. — **VERIFIED** on the co-publisher's IEC Webstore ([IEC Webstore](https://webstore.iec.ch/en/publication/74235)).
  - ISO page URL `https://www.iso.org/standard/75302.html`: **PLAUSIBLE**. It appears in search results and is the URL I tried, but it was blocked (403) to automation.
- **ISO/IEC 30136:2018.**
  - Metadata: "… Performance testing of biometric template protection schemes", edition 1, March 2018, JTC 1/SC 37. A search summary says ISO lists it as "to be revised", with a DIS successor titled "Evaluation and testing of biometric template protection schemes". — **PLAUSIBLE** (WebSearch only).
  - The title prefix "Information technology —" is **UNVERIFIED**.
  - ISO page `https://www.iso.org/standard/53256.html`: **PLAUSIBLE** (search result; 403 to curl). **Correction:** the ID 53227 I initially guessed is not the right page. Do not use it.

**Plagiarism policies (summarised in my own words).**
- ACM Policy on Plagiarism, Misrepresentation, and Falsification (updated by the ACM Publications Board on 23 Feb 2023):
  - Plagiarism means presenting someone else's writing, ideas, data, code or other creative work as your own, published or not.
  - Forms include verbatim or near-verbatim copying; intentionally close paraphrasing; using automated rephrasing tools without attribution; copying figures, tables, equations or charts without citation; and copying with an incorrect source citation.
  - Reusing your own published text without citing it counts as self-plagiarism.
  - *Content falsification* includes manufactured citations, citations with no real relevance, and undisclosed adjustment of data or outputs. Using generative tools without disclosure is also classed as falsification.
  — **VERIFIED** ([ACM policy](https://www.acm.org/publications/policies/plagiarism-overview))
- IEEE defines plagiarism as reusing someone else's prior processes, results or words without explicitly acknowledging the author and source. It calls plagiarism at any level unacceptable and a serious breach of professional conduct. Its PSPB Operations Manual §8.2.4 grades five levels with matching corrective actions. — **VERIFIED** ([IEEE plagiarism guidelines](https://www.ieee.org/publications/rights/plagiarism/plagiarism))

### Inferences
**Recommended format-neutral rules** (my synthesis from the verified bst behaviour above):
1. Use only shared types: `@article`, `@inproceedings`, `@book`, `@incollection`, `@techreport`, `@manual`, `@misc`, `@phdthesis`/`@mastersthesis`. Avoid `@dataset`, `@software`, `@standard`, `@electronic` and `@patent`, and biblatex-only fields such as `date`, `urldate` and `journaltitle`.
2. For any item with a DOI, write `doi = {10.xxxx/...}` with no prefix, **and** `url = {https://doi.org/10.xxxx/...}`. ACM shows the DOI and IEEE shows the URL.
3. Put access dates in `note = {Accessed: 2026-11-28}`. Both styles print `note`; IEEE ignores `lastaccessed`.
4. Brace-protect acronyms and corporate authors: `title = {{EEG}-biometric …}`, `author = {{ISO/IEC}}`. Use full given names (ACM preference). Spell out journal names; do not use IEEEabrv strings.
5. Cite *both* the dataset (versioned DOI) and its data-descriptor article, and both the software release (Zenodo version DOI) and the canonical paper.
6. Hand-check every auto-exported entry against the landing page.

Example skeletons (fields taken from the verified metadata above):
```bibtex
@misc{wascher2025ds005385,
  author = {Wascher, Edmund and Schneider, Daniel and Gajewski, Patrick D. and Getzmann, Stephan},
  title = {Resting-state {EEG} data before and after cognitive activity across the adult lifespan and a 5-year follow-up},
  howpublished = {Dataset, OpenNeuro, ds005385, version 1.0.3},
  year = {2025},
  doi = {10.18112/openneuro.ds005385.v1.0.3},
  url = {https://doi.org/10.18112/openneuro.ds005385.v1.0.3},
  note = {CC0. Accessed: 2026-11-28}
}
@inproceedings{holler2018eeg,
  author = {H{\"o}ller, Yvonne and Uhl, Andreas},
  title = {Do {EEG}-biometric templates threaten user privacy?},
  booktitle = {Proceedings of the 6th {ACM} Workshop on Information Hiding and Multimedia Security ({IH\&MMSec})},
  publisher = {Association for Computing Machinery},
  pages = {31--42}, year = {2018},
  doi = {10.1145/3206004.3206006},
  url = {https://doi.org/10.1145/3206004.3206006}
}
@misc{iso24745_2022,
  author = {{ISO/IEC}},
  title = {Information security, cybersecurity and privacy protection --- Biometric information protection},
  howpublished = {International Standard ISO/IEC 24745:2022, 2nd edition},
  year = {2022},
  url = {https://www.iso.org/standard/75302.html},
  note = {Accessed: 2026-11-28}
}
```

**Half-page hygiene guide** (my wording, combining the slides, ACM and IEEE):
- Write from your own notes, not from open source text. When you reuse an idea, figure, table, equation or dataset, cite it where it is used.
- Do not run source text through rewording tools. ACM treats unattributed automated paraphrasing as plagiarism.
- Cite only papers you have read and that support the specific claim. Padding the list to reach the 10–15 references is a falsification risk under ACM policy.
- Redraw figures yourself and add "adapted from [x]" where relevant. Do not paste screenshots of other papers.
- Report every data exclusion, resampling or trimming step in the Methodology section.
- Disclose any AI-assisted writing as the venue or instructor requires.
- Re-cite your own earlier lab reports if you reuse text from them.

### Gaps
- I did not compile a test document under both styles to observe the actual output. The behaviour above is read from bst source and docs.
- ISO/IEC 30136:2018 metadata could not be verified on a primary page (iso.org was blocked, and I could not find an IEC Webstore ID for it).
- I did not check whether Overleaf's bundled ACM-Reference-Format.bst (2.19) is byte-identical to the 2.22 copy I inspected.

---

## 5. Code licence and GitHub repository constraints

### Takeaway
The repository is **MIT-licensed**. CC0 (Dortmund) and PDDL (LEMON) are public-domain dedications that apply to the *data*, so neither restricts MIT code. The real constraints are **size**: the Dortmund dataset is 74 GB, while GitHub warns at 50 MiB per file, blocks files over 100 MiB, and recommends repositories under 1 GB. There is also a **privacy** constraint: the project's own thesis is that derived templates leak personal attributes. Keep raw EEG and derived per-subject features out of Git, and ship download and regeneration scripts instead.

### Cited Findings
- `SecInsiderLab-1\LICENSE` is the standard **MIT License** text (copyright 2026; the holder line is not repeated here). — **VERIFIED** (local file)
- CC0 1.0 deed: the affirmer waives all copyright and related rights worldwide, so the work can be copied, modified and distributed, including commercially, without permission. CC0 does not affect other people's patent, trademark, publicity or **privacy** rights. — **VERIFIED** ([CC0 deed](https://creativecommons.org/publicdomain/zero/1.0/))
- The PDDL places the data(base) in the public domain, waiving all rights. Users may attach optional "Community Norms", such as attribution expectations. — **VERIFIED** ([PDDL](https://opendatacommons.org/licenses/pddl/))
- Dortmund ds005385 is CC0 and 74.07 GB. — **VERIFIED** ([OpenNeuro](https://openneuro.org/datasets/ds005385/versions/1.0.3)). OpenNeuro's upload conditions require that datasets contain no identifiable personal health information. — **VERIFIED** (same page, upload dialog text). LEMON is PDDL and is distributed via S3. — **VERIFIED** ([LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html))
- GitHub file and repository limits:
  - Git warns on files over **50 MiB**; the push still succeeds.
  - Browser uploads are limited to **25 MiB**.
  - GitHub **blocks files over 100 MiB**; beyond that you must use Git LFS.
  - Releases are suggested for distributing large binaries.
  - Repositories should ideally stay **under 1 GB**, and under **5 GB** is strongly recommended.
  — **VERIFIED** ([GitHub Docs: large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github))
- Git LFS maximum file size per plan: GitHub Free 2 GB, Pro 2 GB, Team 4 GB, Enterprise Cloud 5 GB. Files over the limit are rejected. — **VERIFIED** ([GitHub Docs: Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage))
- GitHub's official `Python.gitignore` template already includes `__pycache__/`, `.ipynb_checkpoints`, `.env`, `.venv` and `venv/`. — **VERIFIED** ([github/gitignore Python](https://raw.githubusercontent.com/github/gitignore/main/Python.gitignore))
- Scholarly norms still require citation even though CC0 and PDDL do not legally require attribution. OpenNeuro shows "How to Cite" and "How to Acknowledge" for ds005385, and the LEMON page points to the Babayan et al. descriptor. — **VERIFIED** ([OpenNeuro](https://openneuro.org/datasets/ds005385/versions/1.0.3); [LEMON](https://fcon_1000.projects.nitrc.org/indi/retro/MPI_LEMON.html))

### Inferences
- Code and data licences are independent. MIT code that downloads and processes CC0 or PDDL data raises no licence-compatibility problem. Republishing derived data (feature matrices, templates, trained models) is *legally* allowed by CC0 and PDDL. However, CC0 itself notes that privacy rights are not waived, and the paper argues that templates reveal age, sex and diagnosis. The safest course is not to publish per-subject templates or models with labels. Publish aggregate results plus regeneration code, and say so in the README and the paper's ethics paragraph.
- Git LFS does not fix a 74 GB dataset (free-plan quotas are not covered here). Use DataLad or OpenNeuro download scripts that fetch only the needed subjects into a git-ignored `data/` directory, or keep the DataLad dataset outside the code repository.
- Suggested `.gitignore` additions beyond the Python template. These are my recommendation and cover common BIDS EEG formats; check them against the real file types once downloaded:
  ```
  data/
  raw/
  derivatives/
  *.edf
  *.bdf
  *.vhdr
  *.vmrk
  *.eeg
  *.set
  *.fdt
  *.fif
  *.npy
  *.npz
  *.h5
  *.pkl
  *.joblib
  mne_data/
  results/cache/
  ```
  Put a `data/README.md` with download instructions. If `data/` is ignored, add the exception `!data/README.md`.

### Gaps
- The exact raw file format inside ds005385 and LEMON EEG (e.g., BrainVision vs EEGLAB) was not checked.
- Git LFS storage and bandwidth quotas for free accounts were not retrieved.
- I did not check whether the course wants a specific licence. The slides are silent.

---

## 6. Pacing a 12-minute talk with an optional pre-recorded demo video

### Takeaway
Plan for about 1 minute per content slide, which gives roughly 8–10 slides plus title and closing slides. Target about 10.5–11 minutes so there is a buffer within the "exactly 12 minutes". Any demo video counts against the time and must be emailed in advance. Embed it as H.264/AAC `.mp4`.

### Cited Findings
- Naegle (2021), "Ten simple rules for effective presentation slides" (PLOS Computational Biology, doi:10.1371/journal.pcbi.1009554): use one idea per slide, and each slide should take about 1 minute or less, so a 20-minute talk has roughly 20 slides. If rehearsal runs over a minute on a slide, split or cut it. — **VERIFIED** ([PLOS](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1009554))
- Some advice sources propose a slower pace of about 2 minutes per slide (e.g., Hill, UW–Madison conference-talk advice). — **PLAUSIBLE** (search summary only; [Hill PDF](https://www.stat.cmu.edu/~brian/303-2012-full/303-2011/303-2010/giving-talks/Oral_Presentation_Advice_Hill.pdf))
- Lab 5 slides: exactly 12 minutes, practise to stay within time. A demo video must fit inside the 12 minutes, be emailed beforehand, and may replace many slides. — **VERIFIED** (Lab_5.pptx slides 8–9)
- Microsoft: PowerPoint embeds video by default. Embedding is convenient but makes the file larger; linking keeps it small but links can break, so store the presentation and linked videos in the same folder. Use `.mp4` with H.264 video and AAC audio. Newer versions support embedded captions and subtitles. — **VERIFIED** ([Microsoft Support](https://support.microsoft.com/en-us/powerpoint/insert-and-play-a-video-file-from-your-computer))

### Inferences
- Suggested 12-minute budget:
  - problem and threat model: about 1.5 min
  - background / Höller & Uhl: about 1.5 min
  - method and pipeline: about 2 min
  - demo video: about 2–2.5 min
  - results: about 2 min
  - limitations and conclusion: about 1 min
  - buffer: about 1 min
- Keep the video short, captioned and self-explanatory. Embed it in the deck and bring a standalone `.mp4` copy as well. Rehearse with a timer including the video.

### Gaps
- No primary source on how long a demo video should be within a short research talk. The budget above is my own judgement.
