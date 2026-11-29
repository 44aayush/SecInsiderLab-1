# REVIEW.md: Lab 4 (DDoS defense with eBPF/XDP): code, outputs and group report

| | |
|---|---|
| Reviewer role | Research-paper reviewer: DDoS, ML for intrusion detection, Linux kernel / eBPF / XDP |
| Date | 2026-11-29 |
| Reviewed state | branch `lab4_realtime` @ `bc0413d` (clean working tree) |
| Scope | `Lab4/`: code (`xdp/ script/ web/ docker/ tests/ xdp_tools/`), generated files (`outputs/ models/`), docs (`README.md CLAUDE.md TASKS.md REALTIME.md USER_COMMANDS_RUN.md`), the report `report/G8.Report4.pdf` (20 pages) with its LaTeX sources, and the screenshots in `SS/` |
| Spec | `Lab-4.pptx`, 12 slides (tasks on slides 7–11, submission on slide 12). The deck is no longer in the working tree. I recovered it from commit `0b9ed2c` (see RV-02) |
| **Status update** | **2026-11-29: fix loop done; see §12 (final review: implementation and evaluation accepted; only user actions remain)** |
| Deadlines (slide 12) | report 2026-12-09 · code (GitHub link with reproduction instructions) 2026-12-10 · presentation 2026-12-16 |

---

## 0. Verdict

**Implementation: accept. Evaluation and report claims: major revision before submission.**

> **Update 2026-11-29:** every task in §10 that an agent could do has been done, reviewed and pushed. The final review is in §12. Implementation and evaluation are accepted; the remaining items are user actions (§12.5).

The group built the **best case** of slide 9. One XDP program (`xdp_ids`) captures packets, meters flows, classifies them with a Decision Tree and a 20-tree XGBoost model held in BPF maps, and drops malicious sources. The engineering is good:

- The kernel reproduces the Python integer model exactly.
- The Python integer model reproduces the float models on all 33,463 test rows.
- Every test suite passes.
- I re-created every committed number from the CSV, bit for bit, on a different kernel (6.8 instead of 7.0).

The weak part is what the classifier has actually learned and what the evaluation claims for it. The analyses in §3 and §5 show five problems:

1. **The model is a signature of the attack tool's 20-byte request.**
   - Every DDoS row in the CSV has `Fwd Packet Length Max` = 6 or 20. No BENIGN row has 20 or 21.
   - The deployed tree's root split is `Fwd Packet Length Max <= 21`, and its right branch is a Normal leaf.
   - In the kernel, an HTTP-like flow is Malicious **only if its request payload is 20 or 21 bytes**.
   - A 5-node tree already reaches test F1 0.9984.
   - An HTTP flood with a realistic request size passes the filter.
2. **The kernel features do not mean what the training features mean.**
   - CICFlowMeter counted the 6-byte Ethernet padding of bare TCP segments as payload and split flows at the first FIN. The kernel does neither.
   - 36.9 % of the DDoS test rows are padding-only "TCP appendix" flows, which the kernel can never produce.
   - The replay rebuilds that padding as real payload bytes, so it cannot reveal the mismatch.
3. **The filter can be turned against legitimate clients.**
   - Three spoofed segments (20-byte payload, then FIN) block any IPv4 source for 60 s in every model mode. In XGB mode one segment is enough.
   - Volumetric floods (SYN, short UDP, ICMP) are never classified.
4. **A fresh clone is not reproducible** (slide 12). `Lab4/Friday-WorkingHours-Afternoon-DDos.csv` is a git-lfs pointer that no `.gitattributes` rule covers, so `git lfs pull` does not fetch it and `run.sh` stops.
5. **The report gets its numbers right but over-reads them.** It needs the qualifiers above, a variance estimate, the false-positive rate and a short related-work paragraph.

None of this needs a redesign. **The in-kernel classifier plus XDP filter is the right architecture and should stay** (§9). §10 lists the changes:

- 10 P0 tasks to complete and submit the lab.
- 5 P1 tasks that make the best case defensible to a reviewer.
- 6 P2 items for future work or the report's discussion.

---

## 1. What was asked

| Slide | Task | Requirement (essentials, from the deck) |
|---|---|---|
| 7 | Task 1: Configuration of eBPF/XDP | Download xdp-tools and configure it completely; consider xdp-filter and xdp-dump; try the example commands; add screenshots to the report |
| 8 | Task 2: Real-time cycle | Capture packets → flowmeter → classifier for detection → any filtration mechanism. *No attacking tools in real-time testing. The interface may show normal traffic only. Classifier performance against malicious real-time traffic need not be checked.* |
| 9 | Task 2 cases | Acceptable: classifier in user space + XDP filter in the kernel. **Best: classifier in the kernel + XDP filter in the kernel.** Also acceptable: any classifier + any filtering technique |
| 10 | Task 3: Front end (sample) | Sample screenshot: interface dropdown, timespan, "Start Packet Capture", and an "Algorithm Output" table with Src IP, Src Port, Dst IP, Dst Port, Timestamp, Result |
| 11 | Task 4: Containerization & orchestration | Docker containers for Nginx and Apache, plus a container that pings both; check whether they can communicate. Optional if the best case is reached |
| 12 | Submission | `GX.ReportY.pdf`, 15–20 pages, by 2026-12-09; a GitHub repo with all labs and clear reproduction instructions by 2026-12-10; presentation on 2026-12-16 |
| 2–4 | General | At most 2 members; document everything with screenshots; each member presents their own task (10 + 2 min) |

The group's binding decisions (`CLAUDE.md` §2) are respected throughout this review:

- **D1** best case only.
- **D2** Decision Tree and XGBoost, with `--model DT|XGB|ALL`.
- **D3** Docker is required.
- **D6** XGBoost uses 20 trees.
- **D8** the UI shows at least 20 rows with a Normal/Malicious mix, produced by dataset replay.
- **No Wednesday data.**

A recommendation that changes an Opus design decision (O1–O13) or a §5 contract is marked **needs approval**.

---

## 2. Asked vs. delivered

| # | Requirement | Status | Evidence | Gap / comment |
|---|---|---|---|---|
| T1.a | xdp-tools downloaded, built, installed | Met, evidence partial | report §2.1; `xdp_tools/README.md` | `xdp_tools/logs/install_verify.log` is referenced but missing (TASKS T1.2 open) → RV-03 |
| T1.b | xdp-filter example commands | Met | `xdp_tools/task1_demo.sh` sections 2–6, 9, 10; `logs/task1_demo.log`; SS_T1_2–6, 9, 10 | `xdp-filter poll` (section 9) runs after every rule has been removed, so it shows 0 pps drops; run it while a rule is active (RV-08) |
| T1.c | xdpdump example commands | Met | sections 1, 2, 5, 7, 8; SS_T1_1, 5, 7_1, 7_2, 8 | – |
| T1.d | Screenshots in the report | Met | report chapter 2 | – |
| T2.a | Capture | Met | `xdp_ids` on `ext0`, generic (skb) mode | native mode is not measured (K5) |
| T2.b | Flowmeter | Met, with a fidelity issue | LRU map `flows`, 10 forward features (`xdp/lab4_common.h`) | **K1**: padding and flow-termination semantics differ from CICFlowMeter |
| T2.c | Classifier in the kernel | Met | DT depth 6 + XGB 20 trees × depth 4 in the `nodes`/`roots` maps; exact parity (`outputs/metrics/parity.json`, `test_kernel_parity`) | **M1**: the learned rule is a 20-byte payload signature |
| T2.d | Filtration in the kernel | Met | blocklist + `XDP_DROP`; stub-model demo (55 drops); replay | **S1**: spoofable; **S2**: blind to volumetric floods |
| T2.e | Best case of slide 9 | **Met** | classifier and filter in one XDP program; user space uses bpftool only | – |
| T2.f | No attack tools; normal live traffic | Met | `wget` client loop; replay through `BPF_PROG_TEST_RUN` | – |
| T3 | UI like the sample | Met, plus Model, Replay, Stop and a status line | `web/index.html`, `script/webui.py`; SS_T3_3 | no CSRF protection (S3, minor) |
| T4 | Nginx, Apache, pinger; communication check | Met | `docker-compose.yml`, `docker/task4_check.sh` (all PASS); SS_T4_1/2 | – |
| Sub.1 | `G8.Report4.pdf`, 15–20 pages | Met: exactly 20 pages including front matter | `report/G8.Report4.pdf` | every addition must be paid for with a cut |
| Sub.2 | Reproducible GitHub repo | **Not met for a fresh clone** | `run.sh`, `README.md` | **P1** LFS pointer not covered; **P2** spec deck dropped by merge `24b1879`; **P3** no Lab 4 row in the root README (T8.1 open) |
| Sub.3 | Presentation | Open | TASKS T9.3 | – |

---

## 3. Independent verification done for this review

All runs used a throw-away copy in a scratch directory; nothing in the repository was modified. The verification host ran kernel 6.8.0-151-generic and Docker 29.10.1; the authors' runs used kernel 7.0.0-43. git-lfs is not installed on the verification host, so I took the CSV from `Lab2/` (same sha256, `646fd128…793d`).

| Check | Result |
|---|---|
| `uv venv --python 3.12` + `requirements.txt` | 30 packages at the pinned versions; `uv pip check` OK |
| `pytest -m "not kernel and not docker"` (unit tests + e2e on the full CSV) | **153 passed, 3 skipped** in 23.9 s |
| `pylint script tests` · `radon cc -n C script tests` | 10.00/10 · no function at rank C or worse |
| Re-run `train.py`, diff against the committed files | Identical: `depth_selection.json`, `parity.json`, `parity_mismatches.csv`, `feature_importance.md`, `preprocess_summary.json`, `test_vectors.json`, `replay_flows.json`. `kernel_model.json` differs only in `meta.created`; the metrics files only in train/predict times |
| `docker compose build ids`, then the kernel tests in the image | build OK; **18/18 kernel tests pass**, including exact parity on the 1,024 vectors and both replay tests; the verifier accepts `xdp_ids` and `classify_test` |
| Compose stack, `docker/task4_check.sh` | all PASS |
| Live ALL capture, 25 s, `--replay 20` | 68 rows. The 48 live client flows were all Normal. The 10 replayed DDoS flows were all Malicious and blocked; the 10 replayed BENIGN flows were all Normal. Client log: 96 OK / 0 FAIL. No XDP program left on `ext0` afterwards |
| `pytest -m docker` | 6/6 pass |

**Conclusion: everything the group says it built works and reproduces bit for bit.** The findings below concern what the numbers mean, not whether they are correct.

### 3.1 Additional analyses for this review

These ran from scratch scripts; RV-06 turns them into a tracked `script/analysis.py`. Rows use the test split unless stated.

| Analysis | Result |
|---|---|
| `Fwd Packet Length Max` over all 128,027 DDoS rows (raw CSV) | Only two values: **20** (81,367 rows, 63.6 %) and **6** (46,660 rows, 36.4 %). No BENIGN row has 20 or 21. 6 is the most common BENIGN value (23,507 rows). DDoS `Total Length of Fwd Packets`: 26 (56,780), 24 (22,974), 30 (22,282), 56 (18,059) |
| One rule, `Fwd Packet Length Max <= 21` (= a depth-1 tree) | F1 0.9026, FN 0, **FPR 29.1 %** |
| DT by depth (val F1 → test F1, FP, FN, nodes) | d2: 0.99849 → **0.9984**, 23, 38, **5 nodes** · d3: 0.99867 → 0.9986, 15, 38, 9 · d4: 0.99904 → 0.9989, 10, 31, 17 · d6 (deployed): 0.99904 → 0.9991, 4, 32, 47 |
| Feature-group ablation, test F1 for DT d6 / XGB 20×d4 | all 10: 0.9991 / 0.9989 · size and count only [0–4, 9]: 0.9988 / 0.9987 · **without the size features** [0, 5–8]: 0.9502 / 0.9565 (FPR 12.9 % / 9.8 %) · IAT only [5–8]: 0.9153 / 0.9379 |
| Test rows with an exact duplicate in train | on the 10 features: 34.5 % (DDoS 16.7 %, BENIGN 58.5 %) · on the six size/count features: **96.0 %** (DDoS 99.99 %) |
| Five split seeds (1, 7, 42, 123, 2026), same cleaning | DT d6 F1 **0.99902 ± 0.00027**; XGB F1 **0.99896 ± 0.00024**. The DT–XGB gap (0.0002) is within noise |
| Subgroups, DT d6 | DDoS rows with max 20 B: 12,114, 100 % detected · DDoS rows with max 6 B: 7,088 (**36.9 %** of the DDoS test rows), 99.55 % detected · BENIGN rows with max 6 B: 3,397, 0.12 % flagged |
| Kernel-domain probes (`kmodel`, bit-exact with the kernel) | see the table in §5.1 |
| Python integer evaluator (verification VM) | DT 0.27 µs, XGB 4.06 µs per classification; `xgboost` single-row `predict`: 137 µs |

---

## 4. Kernel / XDP program (`xdp/lab4_xdp.bpf.c`)

### 4.1 Strengths

- **Verifier-friendly code.**
  - Every pointer is checked against `data_end`.
  - The tree walk is bounded (`MAX_TREE_DEPTH + 1` steps), with an explicit `f < N_FEATURES` bound on the feature index.
  - `bpf_loop` keeps the 20-tree sum flat in instruction count.
  - Helpers are `__always_inline`.
  - The object carries BTF, so `bpftool -j` dumps describe themselves.
- **The model is data.** The trees live in ARRAY maps and load in one `bpftool batch` call, so a new model needs no recompilation and no reload. This is the right design for an in-kernel classifier, and it goes beyond trees compiled into the program [Bachl et al.][bachl].
- **Exact integer conversion.**
  - sklearn's `x <= t` becomes `T = floor(t·s)`.
  - XGBoost's float32 `x < t` becomes `T = ceil(t·s) − 1`.
  - Leaves become fixed point at 2^16.
  - All of it is verified end to end by a second program (`classify_test`) run through `BPF_PROG_TEST_RUN`.
- **Fails open.** Every internal error passes the packet. Unsupported or malformed packets pass and are counted. Mode 0 only meters, which is a safe default before the configuration is written.
- **Safe lifecycle.**
  - The program is attached only after the model is in the maps.
  - A per-interface `flock` allows one capture per interface.
  - Detach and unpin run in `finally` and on SIGTERM.
  - Everything happens inside the IDS container's network namespace, never on the host uplink.

### 4.2 Findings

**K1 (Major): the flowmeter's semantics differ from the training data.**

- **Padding.** CICFlowMeter counted Ethernet padding as payload. The data shows it:
  - DDoS `Total Length of Fwd Packets` values are 26 = 20 + 6, 24 = 4 × 6 and 30 = 5 × 6.
  - Bare segments therefore carry "6 bytes": the padding of a 54-byte frame up to the 60-byte Ethernet minimum. This fits attackers that send no TCP timestamp option.
  - The kernel computes `tot_len − IHL − L4 header` and gets 0, and veth frames are never padded anyway.
  - Report §3.2 presents "Ethernet padding is not counted" as fidelity. It is the opposite of the dataset's definition.
- **Flow termination.** CICFlowMeter ends a flow at the first FIN and turns the remaining packets into a new flow, the "TCP appendix" problem described by [Engelen et al.][engelen]. The kernel keeps one entry per 5-tuple until LRU eviction.
- **Consequence.**
  - The 36.9 % of DDoS test rows with a 6-byte maximum are teardown fragments of padded bare segments.
  - In the kernel they become all-zero-payload vectors, which the model classifies **Normal** for every probed packet count (1–9) and gap (10 µs–5 s). The same flows with 6-byte padding are **Malicious** for 4–9 packets at 1–100 ms gaps.
  - So the row-level F1 is not the kernel's detection rate. Per *connection*, LOIC is still caught, because every attack connection carries the 20-byte request. The 20-byte subgroup is the one that matters, and the report should say so.
- **Fix (RV-11, needs approval because it changes the §5.1 contract).** Pick one, then state the semantics in the report and evaluate in the kernel domain:
  - make the flowmeter CICFlowMeter-compatible: `frame = max(data_end − data, 60)`, `payload = frame − 14 − IHL·4 − L4 header`, and close the flow record at the first FIN; or
  - keep the correct payload and train on artefact-free rows.

**K2 (Moderate, bug): `--xdp-mode native` leaves the program attached.**

- `bpf_ctl.detach()` only runs `bpftool net detach xdpgeneric`, while `attach(mode="native")` uses `xdpdrv`.
- `Session.stop()` therefore unpins the maps but leaves a native-mode program attached to the interface.
- This breaks Review Focus 3 of `TASKS.md` for the non-default mode. Fix in RV-05.

**K3 (Moderate): classification needs FIN, RST or ≥ 8 packets.** SYN-only flows, short UDP exchanges and other partial flows are never classified; the report documents this. Together with S2 this is the main coverage gap. A `bpf_timer` idle sweep (RV-19) or a stage-0 rate limiter (RV-16) closes it.

**K4 (Moderate): only the forward direction is visible.**

- XDP sees `ext0` ingress only.
- The return path is visible at TC egress of `ext0`: after de-NAT, the reply carries the client as its destination.
- A `clsact`/`tcx` egress program sharing the `flows` map would give three things:
  - the backward features the report says are missing;
  - the true flow duration;
  - the server's SYN-ACK, which the handshake verification in S1 needs.
- This is RV-18 (P2).

**K5 (Minor): generic mode only; timings come from single `BPF_PROG_TEST_RUN` runs.**

- In generic (skb) mode XDP runs after the skb has been allocated. The introduction's "before the network stack allocates its packet structures" and the abstract's "at the network driver hook" do not hold for this deployment.
- veth supports native XDP, so `--xdp-mode native` on `ext0` is worth measuring once K2 is fixed.
- Measure the attached program under live traffic with `kernel.bpf_stats_enabled=1`: `bpftool prog show` then reports `run_time_ns` and `run_cnt`.
- Report the median and IQR of at least 10 test runs. Single runs disagree with each other: ALL mid-flow (60 ns) is faster than DT (61 ns), and ALL classification (542 ns) is slower than DT + XGB (486 ns).
- This is RV-15.

**K6 (Minor): per-flow updates are not atomic.** This is accepted and documented, and with RSS a flow normally stays on one CPU. If native mode on a multi-queue NIC is ever used, add a `bpf_spin_lock` to `flow_state` or bound the error.

---

## 5. Machine-learning review

### 5.1 M1 (Major): what the classifier has learned

The deployed Decision Tree (depth 6, 47 nodes) starts like this:

```
[0] Fwd Packet Length Max <= 21
    [1] Total Length of Fwd Packets <= 19   -> small subtree (IAT and mean splits)
    else                                     -> subtree on IATs and packet count
else -> leaf Normal
```

Kernel-domain probes. Each vector is built exactly as the kernel builds it, and `kmodel` is bit-exact with the kernel, so the verdicts are the kernel's verdicts:

| Probe (forward payload per packet) | DT | XGB | ALL |
|---|---|---|---|
| HTTP-like flow, 5–7 packets `[0, 0, P, 0, …]`, gaps 0.2–50 ms | Malicious **only for P ∈ {20, 21}** | same | same |
| Upload: 8 or 16 packets of 536–1448 B | Normal | Normal | Normal |
| Download: 8–64 packets (a 120 B GET plus ACKs) | Normal | Normal | Normal |
| Zero-payload flows, 1–9 packets, gaps 10 µs–5 s | Normal | Normal | Normal |
| The same flows with CIC-style 6 B "payload" per segment, 4–9 packets, gaps 1–100 ms | Malicious | Malicious | Malicious |
| 3 spoofed segments `[0, 0, 20 + FIN]`, 1 ms apart | Malicious | Malicious | Malicious |
| A single 20–21 B segment with FIN | Normal | **Malicious** | Normal |

**Reading.**

- The deployed model is a near-exact signature of the attack tool's 20-byte request, plus the padding artefacts.
- That explains why live `wget` traffic is always Normal (busybox requests are far above 21 B) and why the replay is 100 % correct.
- It also means that:
  - any HTTP flood with a realistic request size passes;
  - an *ordinary* 20-byte HTTP/1.0 request (`GET /ab HTTP/1.0\r\n\r\n`) is enough to get a legitimate client blocked (RV-13).
- The Discussion's "payload-size rule" is right in spirit but understates the point: the rule is a two-byte window.
- Excluding Destination Port and `Init_Win_bytes_forward` (O1) was good practice, but the strongest shortcut is still in the feature set.
- Report this as a finding, not as a failure of the lab. Show the root split, the probe table and the shallow-tree and ablation numbers of §3.1, and cite the general pitfall [Arp et al.][arp].

### 5.2 M2 (Major): the evaluation measures memorisation of one 20-minute attack

- **Duplicates.** The split is random at row level, over one capture with one victim and all DDoS traffic to port 80. After it, 96 % of the test rows have an exact duplicate in train on the size/count features (99.99 % of the DDoS rows). The F1 is an in-distribution number and must be labelled as one [Arp et al.][arp], [Engelen et al.][engelen], [Lanvin et al.][lanvin].
- **No variance estimate.** Over five split seeds, DT F1 is 0.99902 ± 0.00027 and XGB F1 is 0.99896 ± 0.00024. The report must not rank DT above XGB, and "within 0.001 of Lab 3" is also within noise.
- **Cheap fixes that respect the "no Wednesday data" decision** (RV-06):
  - report the mean ± std over seeds;
  - report recall per subgroup (20 B request flows vs 6 B appendix flows);
  - de-duplicate on the 10-feature projection before splitting, and give the counts;
  - put the depth-1/2/3 baselines next to the deployed model.

### 5.3 M3 (Major): dataset artefacts inflate the scores

- The DDoS rows with a 6-byte maximum (36.4 % of all DDoS rows) are CICFlowMeter's "TCP appendix" artefact, with padding counted as payload (K1).
- [Engelen et al.][engelen] relabel or remove such rows; [Lanvin et al.][lanvin] document further CICIDS2017 labelling and capture errors.
- The report should state this and break the metrics down by subgroup (RV-06).
- Training on the corrected CICIDS2017 of Engelen et al. is a P2 option that needs the user's approval (RV-21).

### 5.4 M4 (Moderate): the kernel model is larger than the data justifies

- DT depth 4 (17 nodes) has the same validation F1 as depth 6 (0.99904).
- DT depth 3 (9 nodes) is within the 0.0005 tolerance of the best validation F1 (0.99914, depth 8). The O4 rule would pick depth 3 if the grid contained it; the grid {6, 8, 10} rules it out by construction.
- XGB with 20 trees at depth 4 (340 nodes) gains nothing over DT depth 4 here and costs three times as much per classification (366 ns vs 120 ns).
- **Recommendation (RV-12, needs approval for O4).**
  - Use the grid {2, 3, 4, 6, 8, 10} and keep the selection rule.
  - Keep XGB for D2 (`--model XGB` / `ALL`).
  - A 9-node tree is cheaper, easier to verify and can be printed whole in the report.

### 5.5 M5 (Moderate): the metrics that matter for a dropping filter are missing

A false positive blocks a legitimate source for 60 s, so the operating metric is the false-positive rate (FPR), not F1.

- **FPR on the test split:** DT 2.8 × 10⁻⁴ (4 of 14,261); XGB 7.7 × 10⁻⁴.
- **Expected false blocks:** at the live client's 118 flows/min, about 2 (DT) to 5.5 (XGB) per hour, *if* live traffic followed the dataset's benign distribution.
  - It does not: live requests are far from the 20-byte window. That is why 0 of 354 live flows were flagged, and the report should say so.
- **Also report:**
  - PR-AUC.
  - Detection latency: how many packets of a malicious source pass before its first block. Here that is every packet up to the first FIN of the first attack flow.
- **Drop the DT's ROC-AUC on hard labels** (0.9990): it is not meaningful. Use the leaf probability instead, or leave it out.

### 5.6 M6 (Minor): the replay is a pipeline test, not a detection test

- The pool keeps only rows that can be rebuilt exactly with at most 32 packets. As a result, 499 of the 500 DDoS entries have a 20-byte maximum, against 63 % in the test split.
- The rebuilt payload lists contain synthetic 1-byte filler packets and 6-byte "payloads" (the CIC padding), and no SYN.
- The replay therefore pushes dataset feature vectors through the real flowmeter, model and blocklist. That is valuable as an integration test, but 30 of 30 detected adds no evidence about detection. Say so next to the replay table (report §3.9).

---

## 6. Security of the filter

**S1 (Major): the blocklist can be poisoned with spoofed sources.**

- **The problem.** The program trusts the IPv4 source of any parsed TCP segment and does not track the handshake. Three spoofed segments (a 20 B payload, then FIN, 1 ms apart) from address X are classified Malicious in all modes and block X for `block_ns` (60 s). In XGB mode a single 20–21 B FIN segment is enough (§5.1).
- **The consequence.** An off-path attacker can cut a legitimate client off with a handful of packets per minute: the defence becomes the denial of service. XDP on ingress alone cannot authenticate a TCP source.
- **Fix, step 1 (P1, RV-14).** Drop only the offending 5-tuple at first. Escalate to a *source* block only after k ≥ 3 malicious flows from that source within a time window. This also stops a single false positive from blocking a client for 60 s.
- **Fix, step 2 (P2, RV-18).** Allow source blocks only for handshake-verified flows. Either record the server's ISN at TC egress and check `ack_seq == ISN + 1` at XDP ingress, or use the XDP SYN-cookie helpers (`bpf_tcp_raw_gen_syncookie_ipv4` / `bpf_tcp_raw_check_syncookie_ipv4`, kernel ≥ 6.0; the kernel selftest `xdp_synproxy_kern.c` shows how).
- **Test.** Add a kernel test, run through `BPF_PROG_TEST_RUN` with no wire traffic, asserting that a spoofed flow from X does not block X.

**S2 (Moderate): blind to volumetric DDoS, and the flow table can be exhausted.**

- **Never classified, always passed:**
  - SYN floods (1-packet flows with no FIN);
  - UDP floods with fewer than 8 packets per 5-tuple;
  - ICMP;
  - fragments.
- **Flow-table exhaustion.** A spoofed SYN flood also fills the 65,536-entry LRU `flows` map and evicts legitimate flows before they are classified.
- The report mentions partial flows but not that the most common DDoS vectors bypass the system.
- **Fix (P2, RV-16).**
  - Add a stage-0 per-source token bucket that runs before any flow state is created. Port the Lab 3 XDP rate limiter (`Lab3/xdp/ratelimit/xdp_ratelimit.bpf.c`), following the lab's "port, don't import" rule.
  - Create flow state only for TCP SYNs or for sources under the rate threshold.
- **Minimum for now.** State the limitation in the report and test it with crafted SYN-only frames through `BPF_PROG_TEST_RUN`.

**S3 (Minor): the UI has no CSRF protection.**

- `POST /api/start` accepts any Content-Type, so any web page open in the host browser can start or stop captures with a cross-origin "simple" request.
- Exposure is low, because only the host can reach the management network.
- **Fix (RV-20).** Require `Content-Type: application/json`, which forces a CORS preflight that the server never answers, and check `Origin`/`Host`.

**S4 (Info): privileged container.** It is root-equivalent through the `docker` group, and the README and report document this. That is acceptable on a lab VM.

---

## 7. User space, Docker, repository

| ID | Severity | Finding | Task |
|---|---|---|---|
| P1 | **Blocker** (slide 12) | `Lab4/Friday-WorkingHours-Afternoon-DDos.csv` is committed as a git-lfs pointer, but the root `.gitattributes` only covers `Lab3/…csv`. After a fresh clone, `git lfs pull` leaves the Lab 4 file as a 133-byte pointer, and `run.sh` stops with "run: git lfs pull", which does not help. `CLAUDE.md` §3.1 planned the Lab 4 line (T3.1), but it is missing | RV-01 |
| P2 | Major | `Lab4/Lab-4.pptx` (the spec), `Security_Insider_lab_4_12.pptx` (another version of the deck) and `DOCKER_TASK.md` were added in `0b9ed2c` and dropped by the merge `24b1879`. `README.md` and `CLAUDE.md` still reference `Lab-4.pptx` | RV-02 |
| P3 | Major | The root `README.md` has no Lab 4 row and no Lab 4 requirements (Docker Engine ≥ 28.1, git-lfs, kernel ≥ 5.17 for `bpf_loop`); TASKS T8.1 is open | RV-02 |
| P4 | Moderate | The Task 2 timings in `README.md` (untracked 11; mid-flow 84/69/65; classify 92/377/384 ns) disagree with `outputs/kernel/timing.json` and the report (18; 61/82/60; 120/366/542) | RV-04 |
| P5 | Minor | `report/t.txt` is a stale text dump of an older 27-page build, and `report/thesis.pdf` is a copy of `G8.Report4.pdf` | RV-04 |
| P6 | Minor | `xdp_tools/logs/install_verify.log` is referenced but absent (T1.2) | RV-03 |
| U1 | Minor | `agent.py` and `webui.py` dump the whole `flows` map with `bpftool -j map dump` every second: one subprocess plus up to tens of MB of JSON at 65,536 entries. That is fine for the demo, but the UI will lag under load, which is the very situation the system is for. A `PERF_EVENT_ARRAY` written on each classification and read with `bpftool map event_pipe` keeps O8 ("bpftool only") | RV-17 |
| U2 | Info | The UI counters mix live and replayed packets: the drops in SS_T3_3 come from replayed flows, since the live client is never blocked | label it in the UI and the report (RV-08) |
| U3 | Info | The report's `\lstinputlisting` line ranges (108–129, 168–188, 310–317, 353–361) are correct today but hard-coded. Any change to the C file (RV-11, RV-14) shifts them silently | RV-08 |

---

## 8. Report review (`report/G8.Report4.pdf`, 20 pages)

**Strengths:**

- a clear structure per task, with an architecture figure;
- every number is traced to a file in `outputs/`, and I verified them;
- an honest Discussion (payload-size rule, ingress only, partial flows, no attack tools);
- listings come from the real source files;
- a reproduction appendix.

**Required changes** (RV-08), most important first:

1. **Qualify the detection claims** in the abstract, §3.8, §3.9 and the conclusion. Give the root split, and say that the deployed model flags only 20–21 B requests (M1). Say that replayed flows contain the dataset's padding artefacts and that the replay is an integration test (M6).
2. **Correct "Ethernet padding is not counted" in §3.2.** Describe the mismatch with CICFlowMeter (padding, FIN-split flows) and its effect on the 36.9 % appendix subgroup (K1, M3).
3. **Add variance and operating metrics:**
   - F1 mean ± std over seeds;
   - FPR, plus false blocks per hour at the live rate;
   - recall per subgroup;
   - the depth-1/2/3 baselines;
   - and do not rank DT above XGB (M2, M4, M5).
4. **Add a short Related Work paragraph** (5–6 lines). The report currently cites three sources.
   - In-kernel ML-based IDS: [Bachl et al.][bachl], [Anand et al.][anand], [Alnattaf et al.][alnattaf].
   - CICIDS2017 critiques: [Engelen et al.][engelen], [Lanvin et al.][lanvin].
5. **Add the security limits** S1 (spoofed blocks) and S2 (volumetric blind spots, flow-table exhaustion) to the Discussion.
6. **Generic mode** (K5):
   - Fix "at the network driver hook" (abstract) and "before the network stack allocates its packet structures" (introduction).
   - Report timings as medians of repeated runs, plus the live `bpf_stats` cost if RV-15 is done.
7. **Task 1:** run `xdp-filter poll` while a rule is active and a ping is running, so the drop rate is non-zero. Cite the install verification log (RV-03).
8. **Cosmetics:** crop the shell's "Found existing alias for docker compose exec" line out of SS_T2_3 and SS_K_6.
9. **Page budget.** The PDF already has 20 pages. Pay for items 1–5 by:
   - dropping the List of Tables and the List of Listings;
   - merging the three kernel-proof figure groups into two;
   - putting SS_T1_7_1 and SS_T1_7_2 into one panel.

---

## 9. Recommended best approach: kernel classifier + XDP filter

**Keep the architecture.** For a DDoS filter that drops packets, a classifier in the kernel is the right best case:

- **It acts immediately.** The verdict acts on the very packet that triggered it, with no copy to user space and no polling delay. A user-space classifier has to wait for the poll interval (1 s here) plus a map update.
- **Raw compute is not the bottleneck.** A DT walk takes 120 ns in the kernel and 0.27 µs in pure Python; `xgboost.predict` takes 137 µs per row. The kernel wins on detection-to-mitigation latency and on per-packet cost under load. Measure and report both (RV-15).
- **It matches prior work.** [Bachl et al.][bachl] report a throughput gain of more than 20 % for the same kind of DT in eBPF compared with user space.

**Target design.** P1 items are feasible before 2026-12-09; P2 items are future work and belong in the report's Discussion.

```
ext0 ingress ── XDP xdp_ids (native where possible, generic as fallback)
  0 parse IPv4 TCP/UDP; everything else passes and is counted                          [as now]
  1 source blocklist: drop if blocked                                                   [as now]
  2 per-source token bucket (port of the Lab 3 rate limiter): SYN/UDP floods            [P2  RV-16]
  3 flowmeter with CIC-compatible semantics (60-byte padding rule, FIN closes record);
    flow state only for TCP SYN or for sources under the rate limit                    [P1  RV-11 · P2 guard]
  4 classifier: shallow DT (depth 3–4, ≤ 17 nodes) by default, XGB 20 trees optional,
    ALL = AND; trees in maps, swapped with one bpftool batch                            [P1  RV-12]
  5 action: Malicious → drop the 5-tuple; source block only after k malicious flows
    in T seconds (P1), and only for handshake-verified flows (P2)                      [P1  RV-14 · P2 RV-18]
  6 event: one perf event per classification → bpftool map event_pipe → agent/UI       [P2  RV-17]
ext0 egress ── TC/tcx program, same maps: server SYN-ACK ISN (handshake check),
  backward counters (bidirectional features)                                            [P2  RV-18]
bpf_timer idle sweep: classify partial flows after an idle timeout                       [P2  RV-19]
```

**Why this is the best approach:**

- It keeps the slide-9 best case: the classifier and the filter both run in the kernel.
- It closes the three gaps a reviewer will raise first:
  - fidelity to the training data;
  - spoof resistance of the blocking action;
  - coverage of volumetric floods.
- It makes the model smaller and explainable.
- Item 2 reuses Lab 3 work, which ties the labs together in the presentation.

---

## 10. Tasks for completion

**Owner tags** are those of `TASKS.md`:

- **[O]** Opus: review, gates.
- **[S]** Sonnet: code, tests, docs.
- **[H]** Haiku: commands and runs.
- **[U]** the user.

**Effort:** S ≤ 2 h, M ≈ half a day, L ≈ 1–2 days.

**Needs approval** means the task changes an O-decision or a §5 contract, so ask the user first. The quality gate of `TASKS.md` applies to every [S] task: pylint 10.00/10, radon ≤ B, docstrings, `-Wall -Werror`, stdlib-only modules stay stdlib-only.

### 10.1 Summary

| ID | Pri | Owner | Effort | Task | Closes |
|---|---|---|---|---|---|
| RV-01 | P0 | S → H | S | git-lfs rule for the Lab 4 CSV; verify a fresh clone | P1 |
| RV-02 | P0 | S | S | Restore the spec deck; Lab 4 row and requirements in the root README | P2, P3, T8.1 |
| RV-03 | P0 | H → U | S | xdp-tools install verification log | P6, T1.2 |
| RV-04 | P0 | S | S | Docs housekeeping: README numbers, stale report files | P4, P5 |
| RV-05 | P0 | S → H | S | Fix detach in native mode, with a test | K2 |
| RV-06 | P0 | S → H | M | `script/analysis.py` → `outputs/metrics/analysis.{json,md}` | M2–M5 |
| RV-07 | P0 | S → H | M | Kernel robustness tests → `outputs/kernel/robustness.json` | M1, S1 evidence |
| RV-08 | P0 | S → O | M | Report revision (§8), staying within 20 pages | §8 |
| RV-09 | P0 | O | S | Final gate: report numbers equal the outputs; tick `TASKS.md` | – |
| RV-10 | P0 | U | – | Submit the report (2026-12-09) and the code link (2026-12-10); present (2026-12-16) | T8.3, T9.2, T9.3 |
| RV-11 | P1 | S → H | M | CIC-compatible flowmeter semantics (**needs approval**: §5.1) | K1 |
| RV-12 | P1 | S → H | S | DT depth grid {2, 3, 4, 6, 8, 10} (**needs approval**: O4) | M4 |
| RV-13 | P1 | H | S | Live false-positive check with a normal 20-byte HTTP/1.0 request | M1 evidence |
| RV-14 | P1 | S → H | M | Escalate to a source block after k malicious flows (**needs approval**: O7) | S1 (partly), FP tolerance |
| RV-15 | P1 | H (+U) | S | Measurements: timing medians, live `bpf_stats` cost, native vs generic | K5 |
| RV-16 | P2 | S | M | Stage-0 per-source token bucket (port of Lab 3), flow-creation guard | S2, K3 |
| RV-17 | P2 | S | M | Perf-event export through `bpftool map event_pipe` | U1 |
| RV-18 | P2 | S | L | TC egress program: handshake verification and backward features | S1, K4 |
| RV-19 | P2 | S | M | `bpf_timer` idle-timeout classification | K3 |
| RV-20 | P2 | S | S | UI CSRF hardening | S3 |
| RV-21 | P2 | U decides | L | Train and evaluate on the artefact-corrected CICIDS2017 | M3 |

**Recommended order:**

1. Quick fixes: RV-01, RV-02, RV-04, RV-05.
2. Evidence: RV-06, RV-07, RV-13.
3. User decisions on RV-11, RV-12 and RV-14, then their implementation.
4. Report: RV-08.
5. Gate and submission: RV-09, then RV-10.

RV-15 can run in parallel with all of these.

### 10.2 P0: required to complete and submit

**RV-01 [S → H] git-lfs coverage of the Lab 4 CSV.**
- Add `Lab4/Friday-WorkingHours-Afternoon-DDos.csv filter=lfs diff=lfs merge=lfs -text` to the root `.gitattributes`. The pointer's oid (`646fd128…793d`) is the same object as Lab 3's CSV, so it is already on the LFS server.
- In `run.sh`, make the error message point to `../Lab3/` when that copy is materialised.
- *AC:* after the push (T8.3), [H] clones from GitHub into a temporary directory and runs `git lfs pull`. Then `sha256sum Lab4/Friday-WorkingHours-Afternoon-DDos.csv` prints `646fd1282cf584bd330caf4dab51c689799b223425cf643edde172a1a655793d`, and `bash Lab4/run.sh --quick` exits 0 in that clone.

**RV-02 [S] Spec deck and root README.**
- Run `git checkout 0b9ed2c -- Lab4/Lab-4.pptx`. The user decides whether `Security_Insider_lab_4_12.pptx` and `DOCKER_TASK.md` come back too.
- Root `README.md`:
  - a Lab 4 row in the lab table (title, description, `Lab4/README.md`, `Lab4/Lab-4.pptx`);
  - `bash Lab4/run.sh --quick` in the Quick start;
  - the Lab 4 requirements: Docker Engine ≥ 28.1 with Compose and the user in the `docker` group, git-lfs, kernel ≥ 5.17, and host sudo only for Task 1.
- *AC:* every link in both READMEs resolves; [O] ticks T8.1.

**RV-03 [H → U] Install verification (T1.2).**
- [H] runs the T1.2 commands, appending each to `xdp_tools/logs/install_verify.log` with `tee -a`: `command -v xdp-loader xdp-filter xdpdump xdp-bench`, `xdp-filter help | head -5`, `xdpdump --version`, `ldconfig -p | grep libxdp`, `pkg-config --modversion libxdp`.
- [U] adds `sudo xdp-loader status` and `sudo xdp-loader features lo` to the same log.
- Optional: a screenshot `SS_T1_0`.
- *AC:* the log exists and shows the binaries in `/usr/local/sbin`; report §2.1 cites it.

**RV-04 [S] Docs housekeeping.**
- Take the `README.md` Task 2 timings from `outputs/kernel/timing.json`.
- Delete `report/t.txt`.
- Delete `report/thesis.pdf` or git-ignore it; keep `G8.Report4.pdf`.
- *AC:* no number in `README.md` differs from `outputs/`.

**RV-05 [S → H] Detach in native mode.**
- `bpf_ctl.detach()` tries both `xdpgeneric` and `xdpdrv` and ignores each error.
- `Session.stop()` then checks with `bpftool -j net show dev <if>` that no XDP program is left, and logs a warning if one is.
- Tests:
  - a unit test with a fake `run` that records both detach calls;
  - a docker test: `agent.py --xdp-mode native --timespan 5`, after which `bpftool net show dev ext0` shows no XDP program.
- *AC:* the quality gate passes; Review Focus 3 holds in both modes.

**RV-06 [S → H] `script/analysis.py` (host; the numbers for the report).**
- It reads the same splits as `train.py` and writes `outputs/metrics/analysis.json` and `analysis.md` with:
  1. DT at depths 1, 2, 3, 4 and 6: validation F1, test F1, FP, FN, FPR and node count.
  2. A feature-group ablation for DT depth 6 and XGB 20 trees × depth 4: all 10 features; size and count only [0–4, 9]; no size features [0, 5–8]; IAT only [5–8].
  3. Five split seeds (1, 7, 42, 123, 2026): mean ± std of F1 and FPR.
  4. The share of test rows with an exact duplicate in train, on the 10 features and on the six size/count features.
  5. Recall per subgroup (DDoS rows with a 20 B vs a 6 B maximum) and the share of BENIGN rows flagged.
  6. The FPR, and the expected false blocks per hour at the live client rate.
  7. The DT as text (`sklearn.tree.export_text`) for the report.
- Tests:
  - a smoke test on the fixture CSV;
  - a split of unique rows gives a duplicate share of 0.
- *AC:* it reproduces the numbers of §3.1 up to rounding; the quality gate passes.

**RV-07 [S → H] Kernel robustness tests (`tests/test_kernel.py`; no wire traffic).**
- All three tests use `pktbuild` and `bpf_ctl.prog_run` on `xdp_ids` with the real model:
  1. `test_request_size_sweep`:
     - HTTP-like flows (SYN, ACK, PSH with P bytes, FIN), with P in 0..1460: step 1 for P ≤ 64, step 16 above.
     - It records every verdict and asserts Malicious ⇔ P ∈ {20, 21} for the current model. This documents M1; update the assertion when the model changes.
  2. `test_zero_payload_flows_normal`.
  3. `test_spoofed_source_is_blocked`. It documents S1 as it stands today; after RV-14 it becomes `test_spoofed_source_not_blocked_before_k`.
- The tests write `outputs/kernel/robustness.json`.
- *AC:* the kernel suite is green; the JSON file exists; the report uses its numbers.

**RV-08 [S → O] Report revision.**
- Apply items 1–9 of §8.
- Every new number comes from `outputs/metrics/analysis.*` or `outputs/kernel/robustness.json`.
- Add [engelen], [lanvin], [bachl], [anand] and [arp] to the bibliography, and optionally [alnattaf].
- Re-check the `\lstinputlisting` line ranges after any C change.
- Rebuild with the Lab 3 rule (`latexmkrc_2`).
- *AC:* `G8.Report4.pdf` has at most 20 pages, and [O] checks every claim against the outputs.

**RV-09 [O] Gate.**
- [H] re-runs the T7.1 verification after the changes.
- The numbers in the report and the READMEs equal those in `outputs/`.
- Tick T1.2, T8.1 and T9.1 in `TASKS.md`, and add review-log rows.

**RV-10 [U] Submission.**
- The report goes to the slide-12 address by 2026-12-09. Reply in the same email thread as the earlier reports, with the subject `Lab-2026: <matr-1>, <matr-2>` (slide 3).
- Push the code (T8.3) and send the GitHub link by 2026-12-10.
- Present on 2026-12-16: 10 + 2 min, each member presenting their own task (T9.3).

### 10.3 P1: make the best case scientifically defensible (recommended before 2026-12-09)

**RV-11 [S → H] CIC-compatible flowmeter (needs approval: changes the §5.1 contract).**
- **Option A, recommended for fidelity to the training data:**
  - In `parse_pkt`, set `frame = max(data_end − data, 60)` and `payload = frame − ETH_HLEN − IHL·4 − L4 header`.
  - In `xdp_ids`, close the flow record at the first FIN, after classification: reset the entry so that later packets start a new record, as CICFlowMeter does.
  - Update `pktbuild` and `replay` so that replayed bare segments are 0-byte segments and the padding comes from the kernel rule instead of fake payload.
  - Re-run the parity chain and RV-07.
- **Option B:** keep the correct payload semantics, document the mismatch and report kernel-domain subgroup metrics only (RV-06).
- *AC:*
  - A kernel test shows a bare 54-byte ACK counted as 6 B (Option A) or as 0 B (Option B).
  - The report states which option was chosen and why.
  - The live client still has no false positives.
  - RV-07 has been re-run.

**RV-12 [S → H] Depth grid (needs approval: O4).**
- Set `DT_DEPTHS = (2, 3, 4, 6, 8, 10)` and keep the selection rule. With the current validation scores, depth 3 (9 nodes) should be selected.
- Re-run `train.py`, the parity check, the kernel tests and the live check; update the report's tables.
- *AC:* `depth_selection.json` lists all six depths; parity is 100 %; the live client has 0 false positives.

**RV-13 [H] Live false-positive check with normal traffic (no attack tool).**
- With the stack up and `agent.py --model ALL --timespan 30` running, send one valid 20-byte HTTP/1.0 request from the client:
  `docker compose exec client sh -c "printf 'GET /ab HTTP/1.0\r\n\r\n' | nc -w 3 172.28.2.10 80"`
- Expected with the current model: the flow is classified Malicious, 172.28.1.20 is blocked, and the client log shows FAIL lines for 60 s.
- Save the summary JSON and a screenshot (`SS_T2_6`).
- *AC:* the result is recorded either way. If the flow comes out Normal, RV-07 explains why. The report's Discussion uses it as the concrete demonstration of M1.

**RV-14 [S → H] Escalation to a source block (needs approval: O7).**
- Add a map `src_score` (LRU hash, saddr → {count, window_start_ns}), plus a config field `block_after` (default 3) and a window `ESCALATE_NS` (e.g. 10 s).
- A Malicious flow drops its own packet and marks its 5-tuple, so its later packets are dropped too. The source enters `blocklist` only when `count >= block_after` within the window.
- Update the contracts: §5.3 structs and maps, `kmodel.config_line`, and the consistency test.
- Kernel tests:
  - one spoofed malicious flow does not block its source, and three do;
  - the stub-model demo still blocks.
- *AC:* the quality gate passes; the kernel suite is green; the report states the residual risk (k spoofed flows still block a source) and the P2 fix.

**RV-15 [H (+U)] Measurements.**
- Run the `classify_fin_*` and `mid_flow_*` timings 10 times and report the median and IQR.
- Measure the live per-packet cost: `sysctl -w kernel.bpf_stats_enabled=1` (on the host as [U], or from the privileged container), a 60 s ALL capture, then `bpftool prog show name xdp_ids` (`run_time_ns / run_cnt`).
- After RV-05, repeat the measurement with `--xdp-mode native` on `ext0`.
- Time the Python integer evaluator on the same machine, for the kernel vs user-space comparison.
- *AC:* `outputs/kernel/timing_stats.json` exists, and the report's timing table is updated.

### 10.4 P2: future work, or the report's future-work paragraph

- **RV-16: stage-0 per-source token bucket.**
  - Add it to `xdp_ids`, ported from `Lab3/xdp/ratelimit/xdp_ratelimit.bpf.c` (name the source in a comment).
  - Create flow state only for TCP SYNs or for sources under the limit.
  - Add kernel tests with crafted SYN-only and UDP frames.
- **RV-17: perf-event export.** Emit one `BPF_MAP_TYPE_PERF_EVENT_ARRAY` event per classification and read it with `bpftool -j map event_pipe` in `agent.py` and `webui.py`, instead of dumping 65,536 entries every second.
- **RV-18: TC/tcx egress program on `ext0`, sharing `flows`.**
  - It records the server ISN and the backward counters.
  - Source blocks are allowed only for flows whose client ACK matches ISN + 1. This is the real anti-spoofing fix.
  - Bidirectional features become optional. Retrain with care: backward sizes describe the victim server and are prone to shortcuts too.
- **RV-19: `bpf_timer` idle sweep** (kernel ≥ 5.15). It classifies flows that have been idle for longer than T, mirroring CICFlowMeter's flow and activity timeouts, so short UDP and SYN-only flows get a verdict.
- **RV-20: UI CSRF hardening.** Require `Content-Type: application/json`, check `Origin`, and add tests.
- **RV-21 (user decision): the artefact-corrected CICIDS2017** of [Engelen et al.][engelen].
  - Re-train and evaluate on it to measure how much of the F1 comes from artefacts.
  - It is the same Friday capture processed with a fixed CICFlowMeter, not the excluded Wednesday data.

---

## 11. References

- [Sharafaldin et al. 2018] I. Sharafaldin, A. H. Lashkari, A. A. Ghorbani. *Toward Generating a New Intrusion Detection Dataset and Intrusion Traffic Characterization.* ICISSP 2018. [link][sharafaldin]
- [Engelen et al. 2021] G. Engelen, V. Rimmer, W. Joosen. *Troubleshooting an Intrusion Detection Dataset: the CICIDS2017 Case Study.* IEEE Security and Privacy Workshops (SPW), 2021. [link][engelen]
- [Lanvin et al. 2023] M. Lanvin et al. *Errors in the CICIDS2017 Dataset and the Significant Differences in Detection Performances It Makes.* LNCS, 2023. [link][lanvin]
- [Bachl et al. 2021] M. Bachl et al. *A flow-based IDS using Machine Learning in eBPF.* arXiv, 2021. [link][bachl]
- [Anand et al. 2025] N. Anand et al. *Enhancing intrusion detection against denial of service and distributed denial of service attacks: Leveraging extended Berkeley packet filter and machine learning algorithms.* IET Communications, 2025. [link][anand]
- [Alnattaf et al. 2026] Y. Alnattaf et al. *A hybrid eBPF/ML intrusion detection system with two-model heterogeneous ensemble learning and real-time gateway-mode network blocking.* Journal of King Saud University – Computer and Information Sciences, 2026. [link][alnattaf]
- [Arp et al. 2024] D. Arp et al. *Pitfalls in Machine Learning for Computer Security.* Communications of the ACM, 2024 (the CACM version of "Dos and Don'ts of Machine Learning in Computer Security", USENIX Security 2022). [link][arp]
- [Høiland-Jørgensen et al. 2018] *The eXpress Data Path: Fast Programmable Packet Processing in the Operating System Kernel.* CoNEXT 2018, doi:10.1145/3281411.3281443 (already in the report).
- Further reading:
  - Hara et al., *Practicality of in-kernel/user-space packet processing empowered by lightweight neural network and decision tree*, Computer Networks 2024 ([link][hara]).
  - Cantone et al., *Machine Learning in Network Intrusion Detection: A Cross-Dataset Generalization Study*, IEEE Access 2024 ([link][cantone]).

[sharafaldin]: https://consensus.app/papers/details/w:abdf7d33-71fd-4189-8873-eb355098edec/?utm_source=claude_desktop
[engelen]: https://consensus.app/papers/details/w:4108e844-c716-4924-a490-300156e35d71/?utm_source=claude_desktop
[lanvin]: https://consensus.app/papers/details/w:9fa5aabb-f2d2-49be-8a95-b655875b4174/?utm_source=claude_desktop
[bachl]: https://consensus.app/papers/details/w:fa5867f3-1442-4c67-8a46-9d8cddd8ccce/?utm_source=claude_desktop
[anand]: https://consensus.app/papers/details/w:176cf24c-90c6-425e-a235-c5f08d3cd1fe/?utm_source=claude_desktop
[alnattaf]: https://consensus.app/papers/details/w:2c3b8efa-916e-47a1-8fe6-ee246f662043/?utm_source=claude_desktop
[arp]: https://consensus.app/papers/details/w:b16546c8-8f2a-482b-91e8-be1da4b13bf4/?utm_source=claude_desktop
[hara]: https://consensus.app/papers/details/w:33a40fb3-61c9-4384-8d58-d2e599f82938/?utm_source=claude_desktop
[cantone]: https://consensus.app/papers/details/w:a82897c7-b284-4a65-9be3-abc88eb4af7d/?utm_source=claude_desktop

---

## Appendix A: the probe behind §5.1 (stdlib only; run from `Lab4/`)

```python
import sys
sys.path.insert(0, "script")
import kmodel

m = kmodel.load("models/kernel_model.json")


def vec(sizes, gaps_ns):
    """Kernel feature vector (CLAUDE.md 5.1) from forward payload sizes and inter-packet gaps."""
    n, tot, span = len(sizes), sum(sizes), sum(gaps_ns)
    return [n, tot, max(sizes), min(sizes), tot * 1000 // n, span,
            span // (n - 1) if n > 1 else 0, max(gaps_ns, default=0), min(gaps_ns, default=0),
            sum(s > 0 for s in sizes)]


def verdicts(x):
    """(DT, XGB, ALL) verdicts exactly as the kernel computes them."""
    dt = kmodel.dt_verdict(m, x)
    xgb = int(kmodel.xgb_margin(m, x) > 0)
    return dt, xgb, int(dt and xgb)


# HTTP-like flow: SYN, ACK, request of p bytes, ACK, FIN; 0.2 ms apart
print([p for p in range(1461) if verdicts(vec([0, 0, p, 0, 0], [200_000] * 4))[2]])  # -> [20, 21]
print(verdicts(vec([0, 0, 20], [1_000_000] * 2)))   # 3 spoofed segments -> (1, 1, 1)
print(verdicts(vec([20], [])))                      # 1 segment with FIN -> (0, 1, 0)
```


---

## 12. Final review after the fix loop (2026-11-29)

**Reviewed state:** branch `lab4_realtime` @ `d2d0b66`. The fix loop added 37 commits after `0a38f74` (the commit that added this review). Each task had an implementer, a task review and a fix round where needed. A whole-branch review of `0a38f74..2f64b56` was followed by one fix wave and one small follow-up pass. Each was re-reviewed, and every one ended with no Critical or Important findings left.

### 12.1 Verdict

**Implementation: accept. Evaluation and report: accept, once the user actions in §12.5 are done.** The kernel classifier and XDP filter design of §9 is in place:

- the flowmeter measures what CICFlowMeter measured;
- a 9-node Decision Tree (depth 3) plus a 20-tree XGBoost model;
- a per-5-tuple drop with source-block escalation;
- a stage-0 per-source token bucket.

The report now states what the model has learned and where it fails, with evidence. Remaining items are user actions (sudo on the authors' VM, screenshots, submission), future work that the report documents, and one user decision.

### 12.2 Verification at `d2d0b66` (this host: kernel 6.8, Docker 29.10)

| Check | Result |
|---|---|
| Host unit suite | 191 passed, 3 skipped |
| e2e on the full CSV (`LAB4_CSV=../Lab2/…`) | 2 passed; without the variable, both skip, saying the CSV is a git-lfs pointer |
| pylint · radon `-n C` · shellcheck | 10.00/10 · empty · clean |
| Kernel suite in the IDS image (full model) | **40 passed** |
| Compose stack: `task4_check.sh` · docker tests | all PASS · 7 passed |
| Fresh clone with git-lfs → `git lfs pull` → `run.sh --quick` | CSV sha256 matches, `git status` clean, **exit 0** (unit 191 passed; kernel 38 passed + 2 skipped, the full-model-only spoof tests; Task 4 PASS; 8/8 Done) |
| Fresh clone **without** git-lfs → `run.sh --quick` | **exit 0**; prints a note and uses the fixture CSV |
| Retrain on the full CSV | reproduces the committed models and metrics (checked in every model task) |
| Report | `report/G8.Report4.pdf`, 20 pages, clean LaTeX pass |

### 12.3 Status of every finding

| ID | Status | Where |
|---|---|---|
| K1 flowmeter semantics | **Fixed** (RV-11 Option A) | payload = `max(frame_len, 60)` − 14 − IHL·4 − L4, with headers validated against the real frame. FIN/RST closes the record. The `results` map holds verdicts. Tests: `test_padding_rule`, `test_fin_rst_closes_record`, and the NOT_TRACKED cases `doff_overrun`, `tot_len_short` and `tot_len_long` |
| K2 native-mode detach | **Fixed** (RV-05) | `bpf_ctl.detach` tries both modes; `xdp_attached` check; docker test `test_agent_native_mode_detaches` |
| K3 partial flows | **Partly fixed, documented** | token bucket (RV-16) limits per-source floods; `bpf_timer` idle classification is future work (RV-19, report Discussion) |
| K4 forward direction only | **Documented** | Discussion "Ingress only"; TC-egress program is future work (RV-18) |
| K5 generic mode, single-run timings | **Fixed / documented** | medians and IQR over 10 runs (`timing_stats.json`); wording corrected. Live `bpf_stats` cost and native-vs-generic throughput not measured (stated) |
| K6 non-atomic updates | **Documented**; escalation score uses an atomic add | REALTIME.md §10 |
| M1 size signature | **Documented with evidence** | the deployed DT is printed whole in the report. `robustness.json`: Linux-profile clients are flagged only at 20–21 B, padded-profile clients at every request ≤ 21 B. RV-13: three normal 20-byte HTTP/1.0 requests blocked the group's own client |
| M2 in-distribution evaluation | **Fixed** (RV-06) | seeds: DT F1 0.99861 ± 0.00026, XGB 0.99896 ± 0.00022 (XGB better on 5/5 seeds). 96.0 % of test rows have a size/count duplicate in train. On the 21,914 rows without a train duplicate, F1 holds (DT 0.9990, XGB 0.9993) but FPR roughly doubles (DT 0.22 %, XGB 0.15 %) |
| M3 dataset artefacts | **Documented**; corrected dataset is a user decision (RV-21) | subgroup table: 7,088 DDoS test rows (36.9 %) have a 6-byte maximum; 99.5 % of them are detected |
| M4 model size | **Fixed** (RV-12) | grid {2, 3, 4, 6, 8, 10}; the unchanged rule picks DT depth 3 (9 nodes). Trade-off: test FPR 0.105 % against 0.028 % at depth 6, stated in the report |
| M5 operating metrics | **Fixed** | FPR; expected false *flow drops* per hour (DT 7.4, XGB 5.5, ALL 5.0; a source block needs 3 false positives within 10 s); PR-AUC DT 0.9990, XGB 0.9997; block latency (6, 16 and 11 packets passed before the three replayed DDoS sources were blocked) |
| M6 replay is a pipeline test | **Documented** | report, "Replay of dataset flows", Limit paragraph: pool selection bias (499/500 DDoS flows have a 20-byte maximum; 363/500 are `[20, 0, 6]`) |
| S1 blocklist poisoning | **Step 1 fixed** (RV-14), **step 2 future work** | one spoofed malicious flow drops only its own 5-tuple; a source is blocked after 3 malicious flows within 10 s (spoof tests, stub variant). Handshake verification (RV-18) remains open and documented |
| S2 volumetric blind spots | **Partly fixed** (RV-16), **rest documented** | per-source token bucket (1,000 pps, burst 2,000) runs before any flow state. Spoofed random-source floods, ICMP, flow-table exhaustion, and the bucket being keyed on a spoofable address are all stated in the Discussion |
| S3 UI CSRF | **Fixed** (RV-20) | 415 on non-JSON POSTs. Normalised Origin check (scheme http, bound host and port, an absent port means 80). Every Origin is refused when bound to 0.0.0.0 |
| S4 privileged container | **Documented** | README security note |
| P1 LFS pointer | **Fixed** (RV-01, N1, N5) | `.gitattributes` rule. `run.sh` skips the host BPF build without clang and `--quick` does not need the full CSV. Fresh-clone result in §12.2 |
| P2 spec deck | **Fixed** (RV-02) | `Lab4/Lab-4.pptx` restored |
| P3 root README | **Fixed** (RV-02) | Lab 4 row, quick start, requirements |
| P4 / P5 stale numbers and files | **Fixed** (RV-04) | numbers re-synchronised in every task; `report/t.txt` removed; `thesis.pdf` git-ignored |
| P6 install log | **User action** (RV-03) | needs sudo and the installed xdp-tools on the authors' VM; the report marks it as pending |
| U1 map polling | **Future work** (RV-17) | report future-work paragraph |
| U2 counters mix live and replay | **Fixed** | the UI status line labels the counters |
| U3 hard-coded listing ranges | **Re-checked** | all `\lstinputlisting` ranges match the current `xdp/lab4_xdp.bpf.c` |
| N1–N5 (found during the loop) | **Fixed** | N1 run.sh without clang; N2 Lab2 LFS rule; N3 e2e skip on an LFS pointer; N4 `false_flow_drops_per_hour`; N5 `run.sh --quick` kernel tests (replay count; full-model checks skipped for the fixture model) |

### 12.4 New observations from the final review (not defects)

- **Clients without TCP timestamps can be flagged.** The CICFlowMeter-compatible counting (K1) reproduces the dataset's 6-byte padding artefact. Such clients sending short or empty connections (bare segments counted as 6 B, at most 21 B of request) are classified Malicious. Escalation (k = 3 in 10 s) keeps a single false positive from blocking a source, but the risk remains. The report states it (Discussion, `robustness.json`). The real fix is training data without the artefacts (RV-21).
- **Seed comparison.** At depth 3 the Decision Tree is consistently, if slightly, behind XGBoost: F1 −0.0004 and about 5 more false positives per 14k benign flows on every seed. The report now says so rather than "within noise".
- **Report font.** The report uses 10 pt to stay within 20 pages; 11 pt gives 23. The course sets no font rule, but Labs 2 and 3 used 11 pt.

### 12.5 Remaining actions for the group (cannot be done by an agent on this host)

The step-by-step checklist with all commands is `Lab4/USER.md`. Since this review, the report no longer mentions any Markdown file or review task ID (the reproduction appendix lists the commands), and the Abstract starts on its own page (still 20 pages).


1. **RV-03:** on the authors' VM, run the install-verification commands of §10.2, which write `xdp_tools/logs/install_verify.log`. Then remove the "pending" sentence from report §2.1 (chapter "Task 1: xdp-tools", Installation).
2. **Re-run Task 1 and retake the screenshots.**
   - Task 1 needs sudo: `sudo bash xdp_tools/task1_demo.sh 2>&1 | tee xdp_tools/logs/task1_demo.log`. It now runs `xdp-filter poll` with an active rule.
   - Retake the screenshots listed in `USER_COMMANDS_RUN.md` ("Retakes after the 2026-11-29 changes"). That covers SS_T1_9, the kernel-proof SS_K_* shots (current program and 9-node tree, alias line cropped), SS_T2_3, SS_T2_5, SS_T3_3, SS_DOCKER_IDS and the new SS_T2_6 (RV-13).
   - After the retakes, drop the "taken before the RV changes" caveats and rebuild the PDF from `Lab4/`: `docker run --rm -u $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/work -w /work/report texlive/texlive:latest latexmk -r latexmkrc_2 thesis.tex`, then `cp report/thesis.pdf report/G8.Report4.pdf`.
3. **RV-10:** email the report by 2026-12-09, the GitHub link by 2026-12-10, and present on 2026-12-16.
4. **RV-21 (decision):** whether to evaluate on the artefact-corrected CICIDS2017 of [Engelen et al.][engelen].
5. **Optional:** keep or drop `Security_Insider_lab_4_12.pptx` and `DOCKER_TASK.md` (not restored); 10 pt vs 11 pt.

### 12.6 Decisions taken during the loop on the user's behalf

Each was recorded, with what it costs if wrong, in the loop's working ledger (deleted in the final clean-up; the list below is the record):

- The "needs approval" items RV-11 (Option A), RV-12 and RV-14 were treated as approved by the user's instruction to fix all issues.
- RV-11 added a `results` map (the UI reads verdicts from it), and replay frames carry the TCP timestamp option so replayed payloads stay exact.
- RV-14: the escalation window is a config field (`escalate_ns`, which makes `ids_config` 40 B, later 48 B). Replayed DDoS flows are grouped per source so the UI shows blocks. This replaced the earlier ruling to keep one source per flow.
- RV-12 was implemented as written. The depth-3 tree has a higher FPR than depth 6; the report shows the trade-off.
- RV-15: the host-global `bpf_stats` sysctl and a load generator were not used, so there is no live per-packet cost and no native-vs-generic throughput number.
- P2 scope: RV-16 and RV-20 were implemented. RV-17, RV-18 and RV-19 are documented as future work.
- N2: Lab 2's CSV stays a raw blob, and its LFS rule was removed (installing git-lfs on this host was denied, and Lab 2 then works without LFS).
- Sonnet implementers ran docker builds and kernel tests, because the host lacks clang. Official verification runs were done separately.
- The report keeps 10 pt.
- One extra small fix pass ran after the final fix wave, because the loop instruction asks for "until no issues are found".
