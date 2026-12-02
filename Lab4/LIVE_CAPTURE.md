# Live capture: Wireshark pcap -> CICFlowMeter -> kernel classification

Status: the code and fixture tests are written; **nothing in this guide has been run against a real capture yet** ("not run yet" below). Commands run from `Lab4/` unless noted. `[sudo]` marks commands that need root on the host.

## Purpose and pipeline

You capture normal traffic (Lab-4 slide 8: no attack tools), convert the pcap to a flow CSV with CICFlowMeter, and classify every flow with the Decision Tree and XGBoost **inside the kernel**.

```
Wireshark/dumpcap pcap -> editcap -F pcap -> CICFlowMeter V4 (x_Flow.csv)
  -> 10 kernel features (floor(value * scale), CLAUDE.md 5.1/5.2)
  -> classify_test XDP program in the IDS image (BPF_PROG_TEST_RUN, 1,024 flows per run)
  -> DT / XGB / ALL verdicts (outputs/live_csv/<name>_ALL.csv + summary.json)
```

## 1. Capture normal traffic

Start the stack (client generates normal HTTP to nginx and apache):

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f client        # Ctrl-C to leave; lines show OK
```

Find the front bridge (client <-> IDS, 172.28.1.0/24):

```bash
BR=br-$(docker network inspect lab4_front -f '{{.Id}}' | cut -c1-12); echo "$BR"
ip -br link | grep "$BR"
tshark -D | grep "$BR"
```

Optional extra traffic while capturing:

```bash
docker compose exec client wget -q -O /dev/null http://172.28.2.10/
docker compose exec client wget -q -O /dev/null http://172.28.2.11/
```

Capture 60 s with dumpcap `[sudo]`:

```bash
sudo dumpcap -i "$BR" -f "net 172.28.1.0/24" -a duration:60 -w ~/lab4_live.pcapng
sudo chown "$USER" ~/lab4_live.pcapng
```

Wireshark GUI instead: select `$BR`, Capture Options -> capture filter `net 172.28.1.0/24`, Start, wait, Stop, File > Save As > "Wireshark/tcpdump - pcap" (or save pcapng and convert below).

Alternative: capture inside the IDS network namespace on `ext0` `[sudo]` (the IDS image has no tcpdump; this runs the host's tcpdump in the container namespace). Generic XDP runs before the taps, so dropped frames never show up (nothing is dropped on normal traffic):

```bash
sudo nsenter --target "$(docker inspect -f '{{.State.Pid}}' "$(docker compose ps -q ids)")" --net \
    timeout 60 tcpdump -ni ext0 -w ~/lab4_live.pcap
```

Convert (CICFlowMeter needs classic pcap, not pcapng) and check:

```bash
editcap -F pcap ~/lab4_live.pcapng ~/lab4_live.pcap
capinfos ~/lab4_live.pcap
tshark -r ~/lab4_live.pcap -q -z conv,tcp | head
```

## 2. CICFlowMeter (manual; the tool is provided later)

**To be confirmed when the tool is provided**; expected shape for the Java V4 tool:

```bash
mkdir -p ~/cfm_in ~/cfm_out && cp ~/lab4_live.pcap ~/cfm_in/
./cfm ~/cfm_in ~/cfm_out            # not run yet; output: ~/cfm_out/lab4_live.pcap_Flow.csv
```

Requirements: Label stays `NeedManualLabel`; IAT columns in **microseconds** (as in the training data). Verify the output has the columns the kernel needs:

```bash
CSV=~/cfm_out/lab4_live.pcap_Flow.csv
head -1 "$CSV" | tr ',' '\n' | grep -n -E 'Total Fwd Packet|Total Length of Fwd Packet|Fwd Packet Length|Fwd IAT|Fwd Act Data'
wc -l "$CSV"
```

Both naming schemes are accepted (Friday CSV names and V4 names such as `Total Fwd Packet`, `Fwd Act Data Pkts`). A missing feature column stops the run with an error naming it. Rows with empty, NaN or infinite feature values are skipped and counted.

## 3. Classify in the kernel

Whole pipeline (trains, tests, builds, then classifies; a relative CSV path is resolved from the directory you run it in):

```bash
bash run.sh "$CSV"
bash run.sh --quick "$CSV"       # fixture-trained models (models_quick/), output in outputs_quick/
```

Standalone (models already trained in `models/`; image rebuilt first):

```bash
docker compose build ids
for M in DT XGB ALL; do
docker run --rm --privileged -e LAB4_UID="$(id -u)" -e LAB4_GID="$(id -g)" \
  -v "$PWD/models:/lab4/models:ro" -v "$PWD/outputs:/lab4/outputs" -v "$CSV:/data/input.csv:ro" \
  lab4-ids:latest python3 script/csv_kernel.py --csv /data/input.csv --name lab4_live --model "$M"
done
```

Docker runs without sudo (your user is in the `docker` group). Fixture smoke test (not run yet): `bash run.sh --quick tests/fixtures/live_cicflowmeter.csv`.

## 4. Read the results

```bash
column -s, -t < outputs/live_csv/lab4_live_ALL.csv | head -25
python3 -m json.tool outputs/live_csv/lab4_live_ALL_summary.json
grep -c ',Malicious,' outputs/live_csv/lab4_live_ALL.csv     # rows with DT/XGB/final Malicious
```

Output columns: Src IP, Src Port, Dst IP, Dst Port, Timestamp, DT, XGB, Result, Label. `Result` follows `--model` (ALL = Malicious only if DT and XGB agree). The summary lists rows read/classified/skipped, counts per model, the sha256 of the input and `kernel_python_agreement` (must be 1.0; the Python integer model re-checks every kernel answer). Confusion matrices appear only if every Label is BENIGN or DDoS (e.g. the Friday CSV, whose rows include the training data, so those are not held-out scores).

Cleanup:

```bash
docker compose down
rm -f ~/lab4_live.pcapng ~/lab4_live.pcap
```

## 5. Limits

- Only the shared classify code (`classify()`/tree walk, same as `xdp_ids`) runs on this path. The in-kernel flowmeter (`flows` map) and the blocklist are **not** exercised, because CICFlowMeter already computed the features; nothing is dropped.
- CICFlowMeter's forward direction and flow timeout differ from the in-kernel flowmeter, so features can differ for the same traffic.
- Domain shift (CLAUDE.md 9): the models learned the 2017 testbed. Expect no Malicious verdict on normal traffic; a Malicious verdict is a false positive or shift.
- Not run yet: a real Wireshark capture, CICFlowMeter, the docker run on a CICFlowMeter CSV.
