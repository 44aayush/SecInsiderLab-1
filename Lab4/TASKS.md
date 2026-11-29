# TASKS.md: Lab 4 (DDoS defense with eBPF/XDP: xdp-tools, real-time cycle, front end, Docker)

Source: `Security_Insider_lab_4_12.pptx` (12 slides). The tasks are on slides 7–11; the rules are on slides 2–4 and 12.

**Where this runs:** the Ubuntu VM (50 GB disk, 8 GB RAM, 2 cores), on a clone of this repo. xdp-tools is already built in `~/src/xdp-tools`. XDP and eBPF need Linux, so the Windows host is not used for Tasks 1–3. Task 4 (Docker) is done by hand, from `DOCKER_TASK.md`.

Legend: **[O]** Opus 5.5 (main session) · **[F]** Fable 5.2 (doc review) · **[S]** Sonnet 5.5 (code, tests, docs, LaTeX) · **[H]** Haiku 5.5 (commands, browser, light tasks) · **[U]** the user (sudo, screenshots, decisions, email).

Only Opus ticks boxes, and only after checking the acceptance criteria (AC). Unless a task says otherwise, every command runs from `Lab4/` with `.venv` active.

---

## Session rules (they apply until T0.2 writes `Lab4/CLAUDE.md`, which then takes over)

1. **Model routing** (same as `../Lab3/CLAUDE.md` §1):

   | Work | Model | How |
   |---|---|---|
   | Planning, design decisions, analysis, reviewing code and outputs, writing `CLAUDE.md` and `TASKS.md` | Opus 5.5 | inline |
   | Review of `CLAUDE.md` and `TASKS.md` | Fable 5.2 | `Agent(model="fable")`, read-only; Opus applies the findings |
   | Code (Python, eBPF C, user-space C, shell), tests, debugging, README, report LaTeX, deck | Sonnet 5.5 | `Agent(model="sonnet")` |
   | Running commands, env checks, collecting output verbatim, file inventory | Haiku 5.5 | `Agent(model="haiku")` |

2. Subagents start cold. Every prompt gives the task ID, says to read this file (and `CLAUDE.md` once it exists), and lists the exact output paths and the AC.
3. **`sudo` is not available non-interactively.** Every root step goes to the user as a `! sudo ...` command: attaching or detaching XDP, test-bed setup, `make install`, `hping3`, `tcpdump`, `xdpdump`, `bpftool map`. Haiku reports the outputs verbatim and edits no files.
4. **Scope rule:** implement only what the deck asks for, plus the tests needed to trust the results. Ask the user before adding features, tasks or demos.
5. **Quality gate** for every [S] code task:
   - Python: pylint 10.00/10 and `radon cc -n C` prints nothing for the touched files; every function has a docstring and type hints; the task's tests pass.
   - eBPF C: builds with `clang -O2 -g -Wall -Werror -target bpf`.
   - User-space C: builds with `-Wall -Wextra -Werror`.
6. **Honest reporting.** Report false positives, domain shift and anything you could not verify. Never invent numbers; every number in the report comes from a log or a metrics file in `outputs/`.
7. Commit or push only when the user asks.

---

## Dates and submission rules (slides 3, 4, 12)

| What | When | Rule |
|---|---|---|
| Report | **2026-12-09** | Email it to tf@sec.uni-passau.de. Reply in the **same email thread** as the earlier reports, with the subject `Lab-2026: matriculation ID-1, matriculation ID-2`. Name the file `G8.Report4.pdf`. **15–20 pages** for this lab (slide 12; the general rule on slide 3 says 10–15). Keep it short and clear, with screenshots. |
| Code | **2026-12-10** | Push to the GitHub repo and submit the link, with **clear instructions on how to reproduce the setup**. |
| Presentation | **2026-12-16** | About 10 min plus 2 min discussion. Each member presents their own task. Both members must attend every presentation session. Use standard slide design. |
| Lab 5 (mini project) | 2027-01-13 | Code and report are due together; see the Lab 5 instructions on StudIP. |

- **Mismatch to check [U]:** slide 12 names only tf@sec.uni-passau.de. Slide 3 (the general rules) names tf@ and aeg@sec.uni-passau.de and says to use the same thread. Keep the thread, and decide whether to CC aeg@.
- **Grading note (slide 11):** a group that reaches the **Best case** in Task 2 gets the full grade even without Task 4.

---

## User decisions (2026-11-25)

- **D1 Target: the Best case.** The classifier for detection runs in the kernel, and so does the XDP filter. Milestone A (the Acceptable case: user-level classifier plus XDP filter) is built first, as a fallback and a baseline for comparison.
- **D2 Kernel models: Decision Tree and XGBoost**, chosen with a `--model DT|XGB|ALL` flag. In `ALL` mode both models run on every flow, both verdicts are logged, and a source is blocked if **either** model says DDoS. This default can be changed; record any change here.
- **D3 Task 4 (Docker) is manual.** Docker does not work on the Windows host. The user follows `DOCKER_TASK.md` later, on Windows or on the VM.
- **D4 Member split: open [U].** Each member presents their own task (slide 4).

---

## Planned layout

```
Lab4/
├── TASKS.md  DOCKER_TASK.md  CLAUDE.md (T0.2)  README.md (T7.3)
├── Security_Insider_lab_4_12.pptx
├── requirements.txt  .python-version  .pylintrc  pytest.ini  .gitignore
├── scripts/     testbed.sh (up|down), traffic helpers (attack / benign)
├── ml/          kernel_features.py  train_kernel_models.py  export_c.py  emulate.py
├── kernel/      xdp_ids.bpf.c  xdp_ids_user.c  dt_model.h  xgb_model.h  Makefile
├── userspace/   Milestone A pipeline (capture → flowmeter → classifier → xdp-filter)
├── frontend/    Flask app (Task 3)
├── tests/       pytest: features, export parity, front-end helpers
├── outputs/     metrics/, logs/, events/
├── SS/          screenshots (T1_*, T2A_*, T2B_*, T3_*, T4_*)
└── report/      LaTeX report (template copied from ../Lab3/report/) + ppt/
```

The dataset is `../Lab3/Friday-WorkingHours-Afternoon-DDos.csv` (CIC-IDS2017 Friday DDoS, 225,745 rows). Always pass its path as a CLI argument and never copy it into `Lab4/`.

---

## P0: Planning

- [x] **T0.1 [O] Analyse the spec.** All 12 slides were read, including the slide-10 front-end sample: an interface dropdown, a timespan input, a "Start Packet Capture" button, and a table with Src IP, Src Port, Dst IP, Dst Port, Timestamp, Result (Normal/Malicious).

  *AC:* this file.
- [ ] **T0.2 [O] Write `Lab4/CLAUDE.md`** on the VM. It holds the routing (from the session rules above), the design (P3/P4), the verified environment facts from T1.1, the commands, and the gotchas.

  *AC:* every decision D1–D4 and every design choice made in T3.x and T4.1 is recorded.
- [ ] **T0.3 [F → O] Review** `CLAUDE.md` and `TASKS.md`.

  *AC:* no blocker or major finding is left open. Record the findings in the review log.

---

## P1: Environment on the VM (check what is there; install only what is missing)

- [ ] **T1.1 [H] Check the environment.** Report every output verbatim:
  - `uname -r` (≥ 5.15), `ls /sys/kernel/btf/vmlinux`, `nproc`, `free -h`, `df -h ~`
  - `clang --version`, and `llc --version | grep bpf`
  - `dpkg -l libbpf-dev libelf-dev libpcap-dev | tail -n +6`, and `bpftool version`
  - `git -C ~/src/xdp-tools rev-parse HEAD` (Lab 3 used `92a98287fd59ec9392b8c609a09f4e36978cbd5d`), and `git -C ~/src/xdp-tools submodule status`
  - `which xdp-loader xdp-filter xdpdump`, and `xdp-filter --help | head -5`
  - `which hping3 tcpdump nstat curl python3`, and `python3 --version`
  - if anything is missing: [U] runs `! sudo apt install <pkgs>`

  If `which` finds no xdp-tools binaries, the tools were built but never installed. In that case [U] runs `! cd ~/src/xdp-tools && sudo make install && sudo ldconfig`. Without the install, `xdp-filter load` fails with `Couldn't find a BPF file with name xdpfilt_*.o` (the Lab 3 T7.4 finding) and needs `LIBXDP_OBJECT_PATH`.

  *AC:* every check passes, or the missing piece is named and fixed. Record the facts in `CLAUDE.md`.
- [ ] **T1.2 [H + S] Python project.**
  - [H] `uv venv --python 3.12 .venv`, then install the packages.
  - [S] `requirements.txt` with direct dependencies pinned (`==`): numpy, pandas, scikit-learn, xgboost, joblib, flask, pytest, pylint, radon.
  - [S] `.python-version`, `.pylintrc`, `pytest.ini`, `.gitignore`, adapted from `../Lab3`. The `.gitignore` covers `.venv/`, `__pycache__/`, `*.o`, `*.skel.h`, the binaries and `*.pcap`.

  *AC:* `pytest --collect-only -q` exits 0 or 5, and `pylint --rcfile=.pylintrc` shows no option errors.
- [ ] **T1.3 [S → U] Test bed script `scripts/testbed.sh up|down`,** following `../Lab3/xdp/ratelimit/README.md`:
  - netns `atk` holds `veth1`, with the attacker at 10.0.0.2/24 and the benign client at 10.0.0.3/24
  - the host side is `veth0`, at 10.0.0.1/24, as the victim
  - the victim runs a web server on port 80 (`python3 -m http.server 80`, started by `up` and stopped by `down`)
  - `down` removes everything and is safe to run twice

  Also write traffic helpers:
  - attack, from 10.0.0.2: `hping3 -S -p 80 --flood` and an HTTP flood (see the T4.1 note on flow shape)
  - benign, from 10.0.0.3: a slow `curl` loop

  [U] runs `! sudo scripts/testbed.sh up`.

  *AC:* `ping 10.0.0.2` works, `curl http://10.0.0.1/` works from both source IPs, and `down` leaves no `atk` netns and no `veth0`.

---

## P2: Task 1, configuration of eBPF/XDP (slide 7)

Spec: get xdp-tools from https://github.com/xdp-project/xdp-tools, configure it completely, cover xdp-filter and xdp-dump, run the example commands, and put screenshots of the results in the report. READMEs: `.../tree/master/xdp-filter` and `.../tree/master/xdp-dump`.

- [ ] **T2.1 [H] Collect the example commands** from both READMEs (the copies in `~/src/xdp-tools/xdp-filter/README.org` and `~/src/xdp-tools/xdp-dump/README.org`), plus each `--help`. Write them as a numbered list with the expected result, adapted to `veth0` and the test-bed IPs.

  *AC:* the list covers every subcommand of both tools.
- [ ] **T2.2 [U + H] xdp-filter.** On `veth0`, one screenshot per step:
  - `load` in skb mode with the default allow policy and `-f` feature selection
  - `load -p deny`
  - `port 80`, plus a check that `curl` fails and then works again after `port 80 -r`
  - `ip 10.0.0.2 -m src`, plus a ping check: 10.0.0.3 works, 10.0.0.2 gets 100% loss
  - `ether <mac>`
  - `status` (counters)
  - `poll`
  - `unload`
  - `xdp-loader status` before and after

  *AC:* every step has a screenshot `SS/T1_filter_*.png` and the expected result.
- [ ] **T2.3 [U + H] xdpdump.**
  - `xdpdump -D`
  - `xdpdump -i veth0` while traffic runs
  - `-w outputs/t1.pcap`, then read it back with `tcpdump -r`
  - `--rx-capture entry,exit` attached to a loaded xdp-filter, showing the dropped packets at exit

  *AC:* each step has a screenshot `SS/T1_dump_*.png`.
- [ ] **T2.4 [O] Review** the screenshots against T2.1. Record in the review log what each one proves.

---

## P3: Task 2, real-time cycle, Milestone A (Acceptable: user-level classifier + XDP filter)

Spec (slides 8–9): capture packets → flowmeter → classifier for detection → a filtration mechanism.

- [ ] **T3.1 [O] Design.**
  - Pick the flowmeter: CICFlowMeter V4 (Java, as in Lab 2, with `../Lab2/Friday_Dataset/src/ddosids/colmap.py`), or the Python `cicflowmeter` package in live-interface mode.
  - Choose the capture window and the trigger for classification.

  *AC:* the decision is recorded in `CLAUDE.md`, with the reason.
- [ ] **T3.2 [S] Capture:** rolling capture on `veth0` with tcpdump or xdpdump (window length as a CLI argument), or live capture by the flowmeter.
- [ ] **T3.3 [S] Flowmeter → features:** map the columns to the ISCX names, set inf/NaN to 0, drop the metadata columns. Reuse the Lab 2 approach (copy and adapt; never import across labs).
- [ ] **T3.4 [S] User-space classifier, `--model DT|XGB|ALL`:** a DT and an XGBoost trained on the full Friday feature set, with the cleaning of `../Lab3/script/preprocess.py`. It saves models with joblib and prints a verdict per flow.
- [ ] **T3.5 [S] Filter:** for each source IP flagged as DDoS, run `xdp-filter ip <src> -m src` (xdp-filter loaded on `veth0`). Log every block with its time.
- [ ] **T3.6 [S] Tests:** column mapping, the verdict on known benign and DDoS rows from the CSV, and the block-command builder.
- [ ] **T3.7 [U + H] End-to-end demo:** benign traffic, then an attack, then detection, block and drop. Collect `xdp-filter status` counters and `nstat IpInReceives` before and after.

  *AC:* screenshots `SS/T2A_*.png`; `outputs/logs/milestoneA_*.log`; the detection latency (from the first attack packet to the block) is measured.

---

## P4: Task 2, Milestone B (Best case: classifier in the kernel + XDP filter in the kernel)

Pipeline, all in one XDP program on `veth0`:

```
packet ─► parse eth/IPv4/TCP|UDP (bounds-checked)
       ─► src IP in blocklist?  yes ─► XDP_DROP  (fast path)
       ─► update flow state (LRU hash, key = 5-tuple): integer counters
       ─► after N packets (and again every K): run DT and/or XGB (model_sel)
       ─► DDoS? ─► insert src IP into blocklist (with timestamp) ─► XDP_DROP
       ─► push a verdict event to the ring buffer ─► user-space loader ─► JSON lines ─► front end
```

eBPF limits that shape the design:
- **No floating point.** Use integers or fixed point.
- **No sqrt, exp or log.** So no standard deviation, and no sigmoid.
- **Loops must be bounded.**
- **The stack is 512 bytes.**
- **The verifier caps a program at about 1M checked instructions.**
- **XDP sees ingress only.**

- [ ] **T4.1 [O] Kernel feature set and flow design.** Pick features that can be kept per packet with integer math, from ingress (forward-direction) packets only:
  - Destination Port, protocol
  - Total Fwd Packets, Total Length of Fwd Packets
  - Fwd Packet Length Min/Max/Mean
  - Flow Duration
  - Fwd IAT Min/Max/Mean (µs, from `bpf_ktime_get_ns()/1000`)
  - SYN/ACK/FIN/RST/PSH/URG counts
  - Init_Win_bytes_forward

  No Std or Variance columns (they need sqrt). If spread is needed, use the mean absolute deviation (Bachl et al., 2021). Means need a division; prefer comparing `sum <= t·count`. Decide and record:
  - **N** (packets before the first classification) and the re-check interval.
  - **Flow shape of the test attack.** `hping3 -S --flood` changes the source port on every packet, so every packet is a new 1-packet flow. The CIC-IDS2017 Friday DDoS is an HTTP flood (LOIC) made of complete TCP connections to port 80. Either set N = 1 for SYN floods, or also generate an HTTP flood (many `curl`/`ab` connections from 10.0.0.2), so the test flows look like the training data. Report the effect.
  - **Destination Port as a feature.** In the dataset, every DDoS flow goes to port 80, so the model may learn "port 80 = attack". The benign `curl` traffic in the test bed also goes to port 80, which tests exactly this. Decide whether to drop the feature.
  - **Domain shift.** The CSV features describe whole flows (CICFlowMeter, 120 s timeout); the kernel sees the first N packets. Note it, and measure it in T4.8.

  *AC:* the feature list, the units, N, and the flow key are recorded in `CLAUDE.md`.
- [ ] **T4.2 [S] `ml/train_kernel_models.py --csv <path> --model DT|XGB|ALL`.**
  - Clean the data like `../Lab3/script/preprocess.py`: drop inf/NaN rows and duplicates; binary label BENIGN=0, DDoS=1; stratified 70/15/15 split, `random_state=42`. **No scaler** (trees don't need one).
  - Keep only the T4.1 features, in kernel units.
  - Train:
    - DT: `max_depth` ≤ 10 and a capped `max_leaf_nodes`.
    - XGB: ≤ 20 trees, `max_depth` 4–6, `n_jobs=2`.
  - Save the models and `outputs/metrics/kernel_models.json` with test accuracy, precision, recall, F1, the confusion matrix, the tree size, and the number of nodes.
  - Compare with Lab 3 (`../Lab3/outputs/metrics/comparison_test.md`).

  *AC:* runs for all three `--model` values; the metrics are written; the pylint and radon gate passes.
- [ ] **T4.3 [S] `ml/export_c.py --model DT|XGB|ALL`** writes `kernel/dt_model.h` and `kernel/xgb_model.h`:
  - flat node arrays: feature index, integer threshold, left child, right child, leaf class or value
  - integer features: threshold = `floor(t)`
  - mean and ratio features: fixed point ×2¹⁶ (int64), or the `sum <= t·count` form
  - **sklearn splits on `x <= t`; XGBoost splits on `x < t`.** Export each one correctly.
  - XGB: the leaf values are fixed point; the decision is `base_margin + Σ leaves > 0`, so no sigmoid. Read `base_score` from the booster config.
  - `#define DT_MAX_DEPTH`, `XGB_N_TREES`, `XGB_MAX_DEPTH` give the loop bounds.

  *AC:* both headers are generated, and a header compiles standalone with `clang -target bpf`.
- [ ] **T4.4 [S] Parity tests, `tests/test_export_parity.py`:**
  - `ml/emulate.py` runs the exported arrays with exactly the kernel's integer arithmetic.
  - On the full test split it must match `DecisionTreeClassifier.predict` exactly, and the sign of XGBoost's `output_margin` exactly.

  *AC:* 100% agreement for DT and for XGB. Any mismatch is a bug in the export, not a tolerance to accept.
- [ ] **T4.5 [S] `kernel/xdp_ids.bpf.c`:**
  - Parsing and blocklist as in `../Lab3/xdp/xdp_filter.c`, plus TCP/UDP header parsing with bounds checks.
  - Maps:
    - `flows`: LRU hash, 5-tuple → feature state
    - `blocklist`: LRU hash, src IPv4 → block timestamp
    - `stats`: per-CPU array: pass, drop, DT detections, XGB detections
    - `events`: ring buffer
  - `const volatile __u32 model_sel` (1 = DT, 2 = XGB, 3 = ALL) is set by the loader before load.
  - In ALL mode, block if either model flags the flow (D2).
  - Tree walks are bounded loops (`DT_MAX_DEPTH`, `XGB_N_TREES × XGB_MAX_DEPTH`).
  - Non-IPv4 traffic passes.

  *AC:* builds with `-Wall -Werror`, no warnings.
- [ ] **T4.6 [S] Loader `kernel/xdp_ids_user.c`** (libbpf skeleton from `bpftool gen skeleton`) and a `Makefile` (targets: build, skel, clean):
  - `sudo ./xdp_ids --iface veth0 --model DT|XGB|ALL [--mode skb|native] [--block-ttl S] [--events outputs/events/events.jsonl]`
  - sets `model_sel`, attaches, and streams ring-buffer events as JSON lines: src, sport, dst, dport, proto, timestamp, DT verdict, XGB verdict, final action
  - expires blocklist entries after the TTL
  - detaches cleanly on Ctrl-C or SIGTERM

  *AC:* builds with `-Wall -Wextra -Werror`, and `--help` prints the usage.
- [ ] **T4.7 [U + H] Verifier and attach check,** for `--model DT`, `XGB` and `ALL` in turn:
  - [U] `! sudo ./kernel/xdp_ids --iface veth0 --model <M>`
  - `! sudo bpftool prog show`, `! sudo xdp-loader status veth0`

  *AC:* the verifier accepts the program in all three modes. Screenshot `SS/T2B_attach_<M>.png`. If the verifier rejects it, save the log and route the fix to [S].
- [ ] **T4.8 [U + H] Evaluation.** For each of DT, XGB, ALL, and Milestone A:
  - a benign-only run: false positives
  - an attack run (SYN flood and HTTP flood) with benign traffic in parallel:
    - detection latency
    - attack packets dropped / sent
    - benign requests that still succeed
    - `nstat IpInReceives` with and without the filter
    - the `stats` map

  Write `outputs/metrics/realtime_eval.md`, with one row per mode.

  *AC:* every number comes from a saved log in `outputs/logs/`; screenshots `SS/T2B_*.png`; the domain-shift effect from T4.1 is stated honestly.

---

## P5: Task 3, front end (slide 10)

- [ ] **T5.1 [S] `frontend/` (Flask, one page, dark style like the sample):**
  - a dropdown of the local interfaces (from `/sys/class/net`)
  - a timespan input (seconds)
  - a model selector (DT / XGB / ALL)
  - a "Start Packet Capture" button
  - the "Algorithm Output" table: Src IP, Src Port, Dst IP, Dst Port, Timestamp, Result (Normal/Malicious). In ALL mode, show one Result column per model.

  The data comes from the T4.6 JSON events. Attaching XDP needs root: either the user starts the back end with sudo, or the user starts the loader and the page reads its event file. Decide in T0.2 and document it.

  *AC:* tests for the event parser and the interface list; quality gate passes.
- [ ] **T5.2 [U] Screenshot** of a live run with both Normal and Malicious rows: `SS/T3_frontend.png`.

---

## P6: Task 4, containerization and orchestration (slide 11; optional under D1)

Spec: deploy a Docker container for an Nginx server, one for an Apache server, and one more that pings both; check whether the communication works.

- [ ] **T6.1 [U] Follow `DOCKER_TASK.md`** (manual, D3) on Windows or the VM. Save the screenshots as `SS/T4_*.png`.
- [ ] **T6.2 [O] Review** the screenshots. The report must show both outcomes: communication **works** (same network) and **fails** (default-bridge name lookup; isolated network).

---

## P7: Report, GitHub, presentation

- [ ] **T7.1 [S] LaTeX report `report/G8.Report4.pdf`** (15–20 pages). Copy the template and the build rule from `../Lab3/report/`. Chapters:
  - introduction
  - Task 1 (xdp-tools)
  - Task 2A (user level)
  - Task 2B (kernel DT/XGB, the `--model` modes, parity, evaluation)
  - Task 3 (front end)
  - Task 4 (Docker), if done
  - discussion and limitations

  *AC:* builds clean, with no `??` and no overfull boxes; every number matches `outputs/metrics/`; it is 15–20 pages.
- [ ] **T7.2 [U] Email the report** by **2026-12-09** to tf@sec.uni-passau.de, in the same thread as before, with subject `Lab-2026: matriculation ID-1, matriculation ID-2` (see the mismatch note above).
- [ ] **T7.3 [S] `Lab4/README.md`:** step-by-step reproduction (VM prerequisites, xdp-tools install, venv, testbed, training/export with `--model`, build, attach, front end, evaluation, teardown). [U] pushes it and sends the GitHub link by **2026-12-10**.

  *AC:* a fresh clone on the VM can follow it without any knowledge that is not written down.
- [ ] **T7.4 [S] Presentation deck plus `Presentation.md` (speaker script)**, Lab 3 style (`../Lab3/report/ppt/`): 10 min plus 2 min, each member presents their own task (D4), and the figures match the report. Due **2026-12-16**.

---

## Review log

| Date | Reviewer / task | Finding | Outcome |
|---|---|---|---|
| | | | |
