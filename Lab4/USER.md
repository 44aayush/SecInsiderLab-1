# Lab 4: your task list (sudo, end-to-end run, screenshots, submission)

Status on 2026-11-29: code, tests, models, kernel evidence and the report draft (`report/G8.Report4.pdf`, 20 pages) are done and reviewed. What is left needs your Ubuntu machine, `sudo`, a browser or your email, so an agent cannot do it. Work through the boxes in order. Steps marked **[SUDO]** need root. All paths are relative to `Lab4/` unless stated.

Screenshots go to `Lab4/SS/` as `<name>.png` (for example `SS_T1_9.png`). Overwrite the old file when you retake one. Crop shell noise such as the line "Found existing alias for docker compose exec".

## 1. Get the code on Ubuntu

- [ ] Clone or update the branch, then fetch the dataset with git-lfs.

```bash
git clone -b lab4_realtime git@github.com:44aayush/SecInsiderLab-1.git   # or: git pull in an existing clone
cd SecInsiderLab-1
sudo apt-get install -y git-lfs && git lfs install    # [SUDO] only if git-lfs is missing
git lfs pull
cd Lab4
sha256sum Friday-WorkingHours-Afternoon-DDos.csv
```

Expect: the hash `646fd1282cf584bd330caf4dab51c689799b223425cf643edde172a1a655793d` and a file of about 77 MB (not a pointer file of a few bytes).

## 2. Check the prerequisites

- [ ] Run the checks (all from `Lab4/`).

```bash
docker version && docker compose version     # Engine >= 28.1, Compose plugin present
id -nG | grep -w docker                      # you are in the docker group
uv --version                                 # else: curl -LsSf https://astral.sh/uv/install.sh | sh
uname -r                                     # kernel >= 5.17
which xdp-loader xdp-filter xdpdump          # expect /usr/local/sbin/...
```

If xdp-tools is missing, install it from source (**[SUDO]**; do not also apt-install xdp-tools). Details: `xdp_tools/README.md`.

```bash
sudo apt-get install -y git clang llvm libelf-dev libpcap-dev zlib1g-dev pkg-config m4 make gcc-multilib tcpdump libbpf-dev python3   # [SUDO]
[ -d ~/src/xdp-tools ] || git clone --recurse-submodules https://github.com/xdp-project/xdp-tools ~/src/xdp-tools
cd ~/src/xdp-tools && ./configure && make && sudo make install && sudo ldconfig   # [SUDO for the last two]
cd -
```

## 3. [SUDO] xdp-tools install verification log

- [ ] Write the install verification log (evidence for the report's Task 1 Installation section).

```bash
mkdir -p xdp_tools/logs
{ command -v xdp-loader xdp-filter xdpdump xdp-bench; } 2>&1 | tee -a xdp_tools/logs/install_verify.log
xdp-filter help 2>&1 | head -5 | tee -a xdp_tools/logs/install_verify.log
xdpdump --version 2>&1 | tee -a xdp_tools/logs/install_verify.log
ldconfig -p | grep libxdp | tee -a xdp_tools/logs/install_verify.log
pkg-config --modversion libxdp 2>&1 | tee -a xdp_tools/logs/install_verify.log
sudo xdp-loader status 2>&1 | tee -a xdp_tools/logs/install_verify.log          # [SUDO]
sudo xdp-loader features lo 2>&1 | tee -a xdp_tools/logs/install_verify.log     # [SUDO]
```

Expect: binaries under `/usr/local/sbin`, a libxdp version, no program loaded in `xdp-loader status`.
## 4. [SUDO] Task 1 demo and screenshots

- [ ] Run the demo (it uses its own namespace `lab4t1` and a veth pair, never your real interface, and cleans up on exit).

```bash
sudo bash xdp_tools/task1_demo.sh 2>&1 | tee xdp_tools/logs/task1_demo.log      # [SUDO]
ip netns list        # must not contain lab4t1 afterwards
```

- [ ] Take one screenshot per section (scroll the terminal, or `less -R xdp_tools/logs/task1_demo.log`).

| Screenshot | Section |
|---|---|
| SS_T1_1 | `xdpdump -D`, nothing loaded |
| SS_T1_2 | `xdp-filter load`, then `xdpdump -D` shows `xdp_dispatcher` |
| SS_T1_3 | ping passes, 0% loss |
| SS_T1_4 | IP rule: ping 100% loss, `xdp-filter status` with hits |
| SS_T1_5 | `xdpdump` shows `XDP_DROP`; after removing the rule the ping works |
| SS_T1_6 | port filter: HTTP 200, timeout, status, 200 again |
| SS_T1_7_1, SS_T1_7_2 | `xdpdump -x` hex dump (two images) |
| SS_T1_8 | `xdpdump -w - \| tcpdump -r - -n` |
| SS_T1_9 | `xdp-filter poll -i 1000` rates: **must now show a non-zero `XDP_DROP` rate** |
| SS_T1_10 | `xdp-filter unload`, `xdpdump -D` empty again |

## 5. End-to-end run

- [ ] Run everything in one go (about 8 steps: venv, training, unit tests, BPF build, image build, kernel tests, Docker stack with Task 4 check, 10 s agent run).

```bash
bash run.sh                # full run on the real CSV
echo "exit: $?"            # expect 0, and the last section line "== 8/8 Done"
```

Faster check on the small fixture (needs no CSV):

```bash
bash run.sh --quick
```

Expect: unit tests pass, kernel tests pass, `task4_check.sh` ends with `RESULT: all checks PASSED`. The stack stays up for step 6.

## 6. Screenshots of the live system

Set this once per new shell (files written by the privileged container are then owned by you):

```bash
export LAB4_UID=$(id -u) LAB4_GID=$(id -g)
```

- [ ] **SS_DOCKER_IDS**: kernel tests in the IDS image. Expect 40 passed.

```bash
docker run --rm --privileged -v "$PWD/models:/lab4/models:ro" lab4-ids:latest \
  python3 -m pytest tests/test_kernel.py -m kernel -q
```

- [ ] **SS_T4_1** and **SS_T4_2**: containers and the check.

```bash
docker compose ps                  # SS_T4_1: all 5 services Up
bash docker/task4_check.sh         # SS_T4_2: ends with "RESULT: all checks PASSED"
```

- [ ] **SS_T2_3**: the CLI with both models (30 s; expect Malicious 0, no drops).

```bash
docker compose exec ids python3 script/agent.py --iface ext0 --model ALL --timespan 30
```

- [ ] **SS_T2_5**: filter demo with the always-Malicious stub model. Terminal A starts it, Terminal B shows the client failing and recovering (FAIL lines, then OK).

```bash
# Terminal A
docker compose exec ids python3 script/agent.py --iface ext0 --model DT \
  --model-file tests/fixtures/always_malicious.json --timespan 30 --block-seconds 20 --block-after 1
# Terminal B, while A runs
docker compose logs -f client
```

Expect in A's summary: drops greater than 0 and 2 blocks.

- [ ] **SS_T2_6** (new, optional for the report): a normal 20-byte HTTP/1.0 request is classified Malicious. Terminal A first, Terminal B within the 45 s.

```bash
# Terminal A
docker compose exec ids python3 script/agent.py --iface ext0 --model ALL --timespan 45
# Terminal B
for i in 1 2 3; do docker compose exec client sh -c "printf 'GET /ab HTTP/1.0\r\n\r\n' | nc -w 3 172.28.2.10 80"; sleep 1; done
docker compose logs --tail 20 client
```

Expect: three flows from 172.28.1.20 with `DT: Malicious, XGB: Malicious`; the third blocks the client, later client requests fail. Reference run: `outputs/realtime/20261129-050514_ext0_ALL_summary.json`. The report does not include this image yet; share it so a caption can be added.

- [ ] **SS_T3_3**: the web UI.

```bash
xdg-open http://172.28.0.2:8080
```

In the page: interface `ext0`, timespan `30`, model **ALL**, Replay dataset flows `20` (default), click Start Packet Capture. Screenshot when the table shows Normal and Malicious rows and the counters. Only one capture per interface: do not start the UI while a CLI run is active.

- [ ] **SS_K_1 .. SS_K_7**: kernel proof. Two terminals in `Lab4/`. Terminal B only works while A runs.

```bash
# Terminal A (keep running)
docker compose exec ids python3 script/agent.py --iface ext0 --model ALL --timespan 120 --replay 60
```

```bash
# Terminal B, while A runs
# SS_K_1: XDP attached (expect "ext0(3) generic id <N>" under xdp:)
docker compose exec ids bpftool net show dev ext0

# SS_K_2: verified, JIT-compiled program (expect xlated 6712B, jited 3901B)
docker compose exec ids bpftool prog show name xdp_ids

# SS_K_3: model and config in kernel maps
docker compose exec ids sh -c 'P=/sys/fs/bpf/lab4/ext0; echo "== maps =="; ls $P/maps; echo "== programs =="; ls $P/progs; echo "== config (mode 3 = ALL) =="; bpftool map lookup pinned $P/maps/config key 0 0 0 0; echo "== first node of the decision tree =="; bpftool map lookup pinned $P/maps/nodes key 0 0 0 0'

# SS_K_4: counters kept inside the XDP program
docker compose exec ids python3 -c "import sys; sys.path.insert(0, 'script'); import bpf_ctl, flowview; print(flowview.parse_stats(bpf_ctl.dump('stats', '/sys/fs/bpf/lab4/ext0')))"

# SS_K_5: the kernel blocklist (keys are source IPs as little-endian u32, all 10.99.x.y)
docker compose exec ids bpftool map dump pinned /sys/fs/bpf/lab4/ext0/maps/blocklist
```

Expected values for the current program: DT root node `feature 2, threshold 21, left 1, right 8`; config `mode 3`, `n_xgb_trees 20`, `block_after 3`; in SS_K_4, `ST_FLOWS_MALICIOUS`, `ST_BLOCKS_ADDED` and `ST_DROP` all above 0. Decode one blocklist key: `python3 -c "import socket,struct; print(socket.inet_ntoa(struct.pack('<I', 182543114)))"`.

- **SS_K_6**: Terminal A with the Malicious rows, taken while A still runs.
- **SS_K_7**: after A finishes, run `docker compose exec ids bpftool net show dev ext0` again. Expect no `xdp:` entry (cleanly detached).

## 7. Teardown

- [ ] Stop everything and check nothing is left.

```bash
docker compose down --volumes --remove-orphans
docker compose down --rmi all --volumes --remove-orphans   # optional: also removes the lab images
docker ps -a; docker network ls; ip netns list
sudo xdpdump -D                                            # [SUDO] no XDP program anywhere
```

## 8. Hand over the screenshots

- [ ] Copy the PNGs into `Lab4/SS/` with exactly the names above (overwrite the old ones). Names the report uses: SS_T1_1 .. SS_T1_10 (with SS_T1_7_1, SS_T1_7_2), SS_T2_3, SS_T2_5, SS_T3_3, SS_T4_1, SS_T4_2, SS_DOCKER_IDS, SS_K_1 .. SS_K_7. SS_T2_6 is new.
- [ ] Either share the images with Claude to update the report captions, or do it yourself. Captions that say "taken on 2026-11-26, before the final revision" must be updated.

## 9. Rebuild the report

- [ ] From `Lab4/` (must stay at 20 pages or fewer):

```bash
docker run --rm -u $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/work -w /work/report texlive/texlive:latest latexmk -r latexmkrc_2 thesis.tex
cp report/thesis.pdf report/G8.Report4.pdf
pdfinfo report/G8.Report4.pdf | grep Pages     # expect <= 20 (sudo apt-get install -y poppler-utils if missing)
```

## 10. Commit and push the new evidence

- [ ] Explicit paths only (no `git add -A`):

```bash
git add SS/*.png xdp_tools/logs/*.log outputs/realtime report/G8.Report4.pdf
git status --short
git commit -m "Lab4: retaken screenshots, install and Task 1 logs, final report"
git push origin lab4_realtime
```

Then open or merge a pull request to `main` if the course takes `main`.

## 11. Submission

- [ ] **2026-12-09**: email `G8.Report4.pdf` to tf@sec.uni-passau.de (and aeg@sec.uni-passau.de), replying in the same thread as the earlier reports, subject `Lab-2026: <matriculation ID-1>, <matriculation ID-2>`.
- [ ] **2026-12-10**: send the GitHub link; the repository has reproduction instructions (`README.md`, `run.sh`).
- [ ] **2026-12-16**: presentation, 10 min plus 2 min discussion; each member presents their own task.

## 12. Optional decisions

- [ ] Evaluate on the artefact-corrected CICIDS2017 (Engelen et al.)? Future work otherwise.
- [ ] Keep the report at 10 pt, or go to 11 pt (needs cuts to stay within 20 pages).
- [ ] Restore the second slide deck and `DOCKER_TASK.md` from commit `0b9ed2c`?

## Where the details live

- [USER_COMMANDS_RUN.md](USER_COMMANDS_RUN.md): every command with expected output (sections 0 to 9), including the retake table.
- [README.md](README.md): architecture and reproduction. [xdp_tools/README.md](xdp_tools/README.md): Task 1.
- [REVIEW.md](REVIEW.md) section 12: final review and the remaining actions. [CLAUDE.md](CLAUDE.md) section 10: deadlines and submission rules.
