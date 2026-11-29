# Lab 4: DDoS defense with eBPF/XDP (in-kernel detection and filtering)

Group G8. One XDP program (`xdp/lab4_xdp.bpf.c`) captures packets, computes flow features, classifies each flow with a Decision Tree and/or XGBoost (trees stored in BPF maps) and drops Malicious flows and blocks a source after repeated Malicious flows. User space only trains offline, loads the model, configures the program and displays results. Spec: `Lab-4.pptx`. Design details and decisions: `CLAUDE.md`.

Your remaining steps (Task 1 with sudo, screenshots, submission): [USER.md](USER.md).

## Architecture

```
client (172.28.1.20) --front--> ext0 [IDS container: XDP program xdp_ids]
                                  1 capture   : XDP hook, ingress of ext0 (before the kernel stack)
                                  2 blocklist : source IPv4 blocked? -> XDP_DROP; a Malicious 5-tuple in "results" stays dropped for block_ns
                                  3 flowmeter : LRU map "flows" (5-tuple -> counters, sizes, IATs); "results" keeps the last verdicts
                                  4 classify  : DT / XGB tree walk over maps "nodes"/"roots" (integer)
                                  5 filter    : Malicious -> XDP_DROP of this flow; after --block-after Malicious flows from one source within 10 s: blocklist[src] = now + block_ns
                               PASS -> ip_forward -> int0 (MASQUERADE) --back--> nginx 172.28.2.10 / apache 172.28.2.11
user space (same container): agent.py / webui.py -> bpftool: load, map batch, attach, dump every 1 s
browser on the host -> http://172.28.0.2:8080 (mgmt0 only)
```

## Prerequisites

- Linux with Docker (Engine 28.1 or newer, for `interface_name` in compose) and the Compose plugin; your user in the `docker` group.
- [uv](https://docs.astral.sh/uv/) (installs CPython 3.12), git-lfs, make. Optional: clang and libbpf-dev (only for the host `make -C xdp`; run.sh skips that step without clang because the IDS image builds the BPF object).
- Task 1 only: xdp-tools installed on the host (see Task 1 below). Nothing else is needed on the host: the BPF build and runtime for Tasks 2-4 live in the IDS image.
- The dataset `Friday-WorkingHours-Afternoon-DDos.csv` is stored with git-lfs: run `git lfs pull` after cloning.

## Reproduce everything

```bash
cd Lab4
bash run.sh --quick    # fixture CSV into outputs_quick/ and models_quick/ (kernel/docker steps still run)
bash run.sh            # full CSV into outputs/ and models/
```

`run.sh` checks the CSV, creates the venv, trains, runs the unit tests, builds the BPF object and the IDS image, runs the kernel tests in the image, starts the compose stack, runs the Task 4 check and a 10 s agent run, then prints the UI URL and the Task 1 sudo command. It exports `LAB4_UID`/`LAB4_GID` so files written by the privileged container belong to you. The stack stays up; stop it with `docker compose down`.

## Task 1: xdp-tools (xdp-filter, xdpdump)

Install from source (once, needs sudo; do not also apt-install xdp-tools):

```bash
cd ~/src/xdp-tools && make && sudo make install && sudo ldconfig
```

Run the example commands in a netns/veth sandbox (never touches a real interface):

```bash
sudo bash xdp_tools/task1_demo.sh 2>&1 | tee xdp_tools/logs/task1_demo.log
```

Details and the screenshot list: `xdp_tools/README.md`.

## Task 2: real-time cycle (capture, flowmeter, classifier, filter)

The flowmeter measures flows the way CICFlowMeter did for the training CSV: payload is the bytes after the TCP/UDP header in the frame as padded to the 60-byte Ethernet minimum (a bare 54-byte ACK counts 6 bytes, a 66-byte one with the timestamp option counts 0), and a FIN or RST closes the flow record (the next packet of that 5-tuple starts a new one). The verdicts of every classification are kept in the `results` map, which the agent and UI read.

Offline training and export (also run by `run.sh`):

```bash
.venv/bin/python script/train.py     # clean, split, depth selection, train DT + XGB, export, parity
make -C xdp                          # compile the BPF object (no root)
```

Live CLI, inside the IDS container (the stack must be up):

```bash
docker compose up -d
docker compose exec ids python3 script/agent.py --iface ext0 --model ALL --timespan 30
```

Flags: `--iface` (default `ext0`), `--model {DT,XGB,ALL}` (default ALL), `--timespan` seconds, `--block-seconds` (default 60), `--block-after` (1..100, default 3), `--rate-pps` (0..1000000, default 1000; per-source stage-0 token bucket, 0 = off), `--burst` (1..1000000, default 2000), `--model-file`, `--xdp-mode {skb,native}` (default skb), `--replay N` (0..100, default 0; dataset flows replayed through the kernel program), `--out`. Output: one JSON line per classified flow and `outputs/realtime/<time>_<iface>_<model>.jsonl` plus `_summary.json`.

ALL runs both models in the kernel; a flow is Malicious only if DT and XGB agree. A Malicious verdict first drops only its own 5-tuple (for `--block-seconds`, even after a FIN closed the record); the source IPv4 is blocked for `--block-seconds` only after `--block-after` Malicious flows within a 10 s window (the counter counts Malicious verdicts: with `--block-seconds` below 10 a 5-tuple re-classified after its drop expired can count again), so one spoofed flow cannot block a source (`--block-after 1` blocks at the first one). A stage-0 per-source token bucket (`--rate-pps`, `--burst`) drops packets of a source that exceeds its rate before any flow state is created: it covers per-source floods of tracked TCP/UDP (including SYN floods from one source), not floods with spoofed random sources and not ICMP (SYN cookies / handshake check, RV-18, are future work). Only IPv4 TCP/UDP is classified; everything else passes. XDP sees ingress only, so only forward-direction features are used.

Evidence tables for the report (shallow-tree baselines, feature ablation, split-seed variance, duplicate share, subgroup recall, operating FPR) are in `outputs/metrics/analysis.md` (and `analysis.json`). Run it after `train.py`; it reads the deployed depths from `models/kernel_model.json`:

```bash
.venv/bin/python script/analysis.py   # about 10 s on the full CSV
```

Results (test split, 33,463 flows; `outputs/metrics/`):

| Model | Acc | Prec | Rec | F1 | ROC-AUC | FP | FN |
|---|---|---|---|---|---|---:|---:|
| Decision Tree (depth 3) | 0.9984 | 0.9992 | 0.9980 | 0.9986 | 0.9993 | 15 | 38 |
| XGBoost (20 trees, depth 4) | 0.9987 | 0.9994 | 0.9984 | 0.9989 | 0.9998 | 11 | 31 |

The depth rule (smallest depth within 0.0005 validation F1 of the best, `outputs/metrics/depth_selection.json`) now chooses a depth-3 Decision Tree (9 nodes; the kernel model has 349 nodes in total with the 340-node XGBoost): its validation F1 is 0.99867 against 0.99914 for depth 8. The price is a higher false-positive rate on the test split, 15 FP of 14,261 benign flows (0.105 %) against 4 FP (0.028 %) for depth 6 (`outputs/metrics/analysis.md`); the integer DT ROC-AUC is 0.9985 because the kernel DT outputs hard classes.

The kernel C code matches the integer model exactly on 1,024 test vectors; the integer model matches the float model on all 33,463 test rows (100 %). Kernel cost, median ns per packet over 10 runs of 100,000 repeats (rounded half up, as in `timing.json`), with the quartile range [q1–q3] from `outputs/kernel/timing_stats.json`: untracked packet 6 [6–6]; mid-flow 52 [51.25–53.75] (DT), 53 [52–71] (XGB), 53 [52–53.75] (ALL), 58 [57–59] (DT, stage-0 rate limiter on with `rate_pps` = 1,000,000); classifying packet 210 [206.25–210.75] (DT), 383 [382–383.75] (XGB), 382 [381–384.5] (ALL). The pure-Python integer evaluator needs about 4.6 us per classification (`python_eval_us` in `outputs/metrics/analysis.json`). `xdp_ids` is 6,712 B translated, 3,901 B JIT. Robustness evidence (request-size sweep, zero-payload flows, spoofed flows against escalation; kernel equals the Python twin) is in `outputs/kernel/robustness.json`.

Live normal traffic, 60 s per model: DT, XGB and ALL each classified 118 flows, 0 Malicious, 0 drops. Filter demo with an always-Malicious stub model (no attack tools, `--block-seconds 20 --block-after 1`, the pre-RV-14 behaviour): 57 drops, 2 blocks in 30 s (`outputs/realtime/20261129-050330_ext0_DT_summary.json`).

## Task 3: front end

The UI starts with the stack (the IDS container's default command). Open it from the host:

```bash
xdg-open http://172.28.0.2:8080
```

Controls: Available Local Interfaces, Enter Timespan, Model (DT/XGB/ALL), Replay dataset flows (0..100, default 20), Start Packet Capture, and the Algorithm Output table (Src IP, Src Port, Dst IP, Dst Port, Timestamp, Result). The UI listens only on `mgmt0`.

**Dataset replay.** To show a random mix of Normal and Malicious rows without attack tools, each start replays N flows (half BENIGN, half DDoS) from the CIC-IDS2017 test split through the real kernel program: `train.py` writes `models/replay_flows.json` (rows whose forward packets can be rebuilt exactly), the packets run through `bpftool prog run`. BENIGN flows come from one random 10.99.x.y source each; DDoS flows share a source in groups of `--block-after` (3) with distinct source ports, like one attacking host with several flows, so with the default settings the escalation is visible: a 20-flow replay (10 DDoS) blocks 3 sources and leaves the fourth (one flow) unblocked. Nothing is sent on the wire. Inter-arrival times are not reproduced (the IAT features carry under 0.5 % of the importance). The ground-truth labels are in `outputs/realtime/*_replay.json` (CLI) and in the `replay` key of `/api/flows`. Details: `REALTIME.md` section 7.4.

## Task 4: containers (Nginx, Apache, ping)

```bash
docker compose up -d
bash docker/task4_check.sh     # ping nginx/apache by name and IP, HTTP GET to both; log in outputs/task4/
docker compose down
```

Services: nginx (172.28.2.10), apache (172.28.2.11), pinger (172.28.2.30), client (172.28.1.20, steady normal traffic), ids (gateway, 172.28.1.2 / 172.28.2.2 / mgmt 172.28.0.2). All checks pass.

## Tests

The e2e tests skip when `Friday-WorkingHours-Afternoon-DDos.csv` is a git-lfs pointer (`git lfs pull`); `LAB4_CSV=<path>` points them at another copy.

```bash
.venv/bin/pytest -m "not e2e and not kernel and not docker" -q   # unit tests, no root
.venv/bin/pytest -m e2e -q                                        # full CSV
docker run --rm --privileged -v "$PWD/models:/lab4/models:ro" lab4-ids:latest \
    python3 -m pytest tests/test_kernel.py -m kernel -q            # kernel tests
.venv/bin/pytest -m docker -q                                     # needs the stack up
```

## Security note

The web UI refuses cross-site requests (RV-20): `POST /api/start` and `/api/stop` need `Content-Type: application/json` (415 otherwise) and, if an `Origin` header is sent, it must be the server's own origin (scheme `http`, the bound host, the bound port; an absent port means 80; 403 otherwise). When bound to `0.0.0.0` (not the supported setup) every request with an `Origin` header is refused.

The IDS container runs `privileged` (it loads BPF programs, mounts bpffs, changes sysctls) and Docker access via the `docker` group is root-equivalent on the host. Use this on a lab VM only. Task 1 never attaches to a real interface.

## Troubleshooting

- `git lfs pull` if `run.sh` reports a git-lfs pointer.
- `ip -br addr` in the ids container shows `eth0/eth1/eth2` instead of `mgmt0/ext0/int0`: Docker Engine is older than 28.1.
- Open the UI at the address it binds, `http://172.28.0.2:8080`; another host name (for example `localhost`) makes the POSTs fail with 403 (Origin rule).
- Subnets 172.28.0-2.0/24 collide with an existing network: check `docker network ls` and `docker network rm` the stale one.
- Output files owned by root: run through `run.sh` (exports `LAB4_UID`/`LAB4_GID`) or `chown` them.
- Partial flows (fewer than 8 packets and no FIN/RST) are never classified: a documented limitation.
- Do not attach xdp-filter to your real interface (`enp0s3`): it can lock you out of remote access.
