"""Kernel tests: load the BPF object and drive it with BPF_PROG_TEST_RUN (stdlib only, root).

Run inside the IDS image (CLAUDE.md 7): `python3 -m pytest tests/test_kernel.py -m kernel`.
bpftool JSON: every map element carries a "formatted" dict with the BTF-decoded key and value.
"""
from __future__ import annotations

import itertools
import json
import math
import random
import socket
import statistics
import struct
import time
import uuid
from typing import Any, Callable, Iterator

import pytest

import bpf_ctl
import kmodel
import pktbuild
import replay
from common import (BPF_OBJ, DEFAULT_BLOCK_AFTER, DEFAULT_BURST, DEFAULT_ESCALATE_S,
                    ETH_MIN_FRAME, FULL_CSV_SHA256, KERNEL_MODEL_PATH, LAB4_DIR, MAX_RATE_PPS,
                    MODE_ALL, MODE_DT, MODE_XGB, N_FEATURES, N_TEST_VECS, NEGATIVE_LABEL, NS_PER_S,
                    POSITIVE_LABEL, REPLAY_MAX_PAYLOAD, REPLAY_POOL_PATH, RESULTS_MAP, STAT_NAMES,
                    TEST_VECTORS_PATH)
from conftest import FIXTURES

pytestmark = pytest.mark.kernel

PASS, DROP = 2, 1  # XDP_PASS, XDP_DROP
SRC, SRC2, DST = "10.0.0.2", "10.0.0.3", "10.0.0.1"
SPORT, DPORT = 40000, 80
BLOCK_NS = 60 * 10**9
ESCALATE_NS = DEFAULT_ESCALATE_S * NS_PER_S
# window restart test: the window must outlast the four bpftool runs of two flows
WINDOW_NS, WINDOW_SLEEP_S = NS_PER_S // 2, 0.6
STUB = FIXTURES / "always_malicious.json"
VECTORS_PATH = TEST_VECTORS_PATH
EVIDENCE_DIR = LAB4_DIR / "outputs" / "kernel"
TIMING_REPEAT = 100_000
TIMING_RUNS = 10  # every timing entry is measured this many times (RV-15)
TIMING_NET = 100  # timing sources are 10.(TIMING_NET + slot).run.1
QUARTILES = 4
HALF = 0.5
NS_PER_MS = 1_000_000
ROBUSTNESS_PATH = EVIDENCE_DIR / "robustness.json"
MILLI = 1000  # the mean feature is in milli-bytes
# RV-07: client profiles by the payload a bare TCP segment measures (padding rule): Linux sends
# the timestamp option (66-byte frames, 0 B); the 2017 capture had 54-byte frames padded to 60.
BARE_PAYLOAD = {"linux": 0, "padded": ETH_MIN_FRAME - (14 + pktbuild.IP_HDR + pktbuild.TCP_HDR)}
SWEEP_SIZES = [*range(0, 65), *range(80, REPLAY_MAX_PAYLOAD + 1, 16)]
SWEEP_GAPS_NS = {"0.2ms": NS_PER_MS // 5, "1ms": NS_PER_MS, "50ms": 50 * NS_PER_MS}
ZERO_PACKETS = range(1, 10)
ZERO_GAPS_NS = {"10us": NS_PER_MS // 100, "1ms": NS_PER_MS, "100ms": 100 * NS_PER_MS,
                "1s": NS_PER_S, "5s": 5 * NS_PER_S}
SPOOF_BYTES = 20
VECTOR_NOTE = ("Feature vectors built from the CLAUDE.md 5.1 formulas are fed to classify_test: "
               "they bypass the flowmeter, so this shows what the model decides, not what the "
               "flowmeter measures. The spoofed-flow sections are the end-to-end path (xdp_ids).")
needs_model = pytest.mark.skipif(not KERNEL_MODEL_PATH.exists(), reason="kernel model not built")


def _is_full_model() -> bool:
    """Return True if the mounted kernel model was trained on the full Friday CSV, not a fixture."""
    if not KERNEL_MODEL_PATH.exists():
        return False
    meta = json.loads(KERNEL_MODEL_PATH.read_text(encoding="utf-8")).get("meta", {})
    return meta.get("csv_sha256") == FULL_CSV_SHA256


needs_full_model = pytest.mark.skipif(
    not _is_full_model(),
    reason="mounted model was not trained on the full CSV (quick mode): its verdicts on the "
           "spoofed flows are not the deployed model's, so the pipeline is tested without them")
REPLAY_EVIDENCE_FLOWS = 100
EXPIRY_SLEEP_S = 0.05
UDP_PKTS_BELOW, UDP_PAYLOAD = 7, 10
MID_PAYLOAD, FIN_FLAGS = 100, pktbuild.FIN | pktbuild.ACK
LEAF_ONE = 1 << 16
# doff 8: 66-byte frames, no Ethernet padding
TS_DOFF = pktbuild.TCP_HDR // pktbuild.WORD + pktbuild.TCP_TS_WORDS
BARE_TCP_FRAME = 14 + pktbuild.IP_HDR + pktbuild.TCP_HDR  # Ethernet + IPv4 + TCP, no payload
PAD_BYTES = ETH_MIN_FRAME - BARE_TCP_FRAME  # a bare TCP frame counts this many payload bytes
FLOW_PKTS_AT_FIN, UDP_RECHECK_PKTS = 3, 8
SHORT_FRAME, DUMMY_FRAME = 20, bytes(64)
NORMAL = {"nodes": [[-1, 0, 0, 0, 0]], "dt_root": 0, "xgb_roots": [0], "xgb_base_margin": 0}
# DT says Malicious, XGB margin is negative: ALL must not drop.
SPLIT = {"nodes": [[-1, 0, 0, 0, 1], [-1, 0, 0, 0, -LEAF_ONE]], "dt_root": 0, "xgb_roots": [1],
         "xgb_base_margin": 0}


def _ip_key(ip: str) -> int:
    """Return an address as bpftool prints the u32 key (network-order bytes read little-endian)."""
    return int.from_bytes(socket.inet_aton(ip), "little")


def _send(pin: str, frame: bytes, repeat: int = 1) -> int:
    """Run xdp_ids on one frame and return its XDP action."""
    return bpf_ctl.prog_run("xdp_ids", pin, frame, repeat)[0]


def _configure(  # pylint: disable=too-many-arguments,too-many-positional-arguments  # config knobs
        pin: str, model: dict[str, Any], mode: int, block_ns: int = BLOCK_NS,
        block_after: int = DEFAULT_BLOCK_AFTER, escalate_ns: int = ESCALATE_NS,
        rate_pps: int = 0, burst: int = DEFAULT_BURST) -> None:
    """Write the model into the maps and set mode, escalation and the stage-0 limiter.

    The limiter is off (rate_pps 0) unless a test asks for it, so tests that send many packets
    from one source see the classifier only. Config is a single batch.
    """
    bpf_ctl.batch(kmodel.batch_lines(model, pin)
                  + [kmodel.config_line(mode, model, block_ns, pin, block_after, escalate_ns,
                                        rate_pps, burst)])


def _stats(pin: str) -> dict[str, int]:
    """Return the per-CPU stats summed over CPUs, by name."""
    out = dict.fromkeys(STAT_NAMES, 0)
    for entry in bpf_ctl.dump("stats", pin):
        fmt = entry["formatted"]
        out[STAT_NAMES[fmt["key"]]] = sum(v["value"] for v in fmt["values"])
    return out


def _map_values(name: str, pin: str, src: str | None = None) -> list[dict[str, Any]]:
    """Return the decoded values of a flow-keyed map, optionally only those of one source."""
    return [e["formatted"]["value"] for e in bpf_ctl.dump(name, pin)
            if src is None or e["formatted"]["key"]["saddr"] == _ip_key(src)]


def _flows(pin: str, src: str | None = None) -> list[dict[str, Any]]:
    """Return the decoded values of the flow map (open records)."""
    return _map_values("flows", pin, src)


def _results(pin: str, src: str | None = None) -> list[dict[str, Any]]:
    """Return the decoded values of the results map (last verdicts, kept after FIN/RST)."""
    return _map_values(RESULTS_MAP, pin, src)


def _scores(pin: str) -> list[int]:
    """Return the escalation counts of all sources that have a score entry."""
    return [e["formatted"]["value"]["count"] for e in bpf_ctl.dump("src_score", pin)]


def _mal_flow(pin: str, sport: int, src: str = SRC) -> int:
    """Send SYN then FIN/ACK of one flow (own sport); return the action of the classifying FIN."""
    _send(pin, pktbuild.tcp(src, DST, sport, DPORT, pktbuild.SYN))
    return _send(pin, pktbuild.tcp(src, DST, sport, DPORT, FIN_FLAGS))


def _blocked(pin: str) -> list[int]:
    """Return the blocked source keys."""
    return [e["formatted"]["key"] for e in bpf_ctl.dump("blocklist", pin)]


def _fin_flow(pin: str, src: str = SRC) -> list[int]:
    """Send SYN, PSH/ACK (100 B), ACK (50 B), FIN/ACK and return the four actions."""
    steps = [(pktbuild.SYN, 0), (pktbuild.PSH | pktbuild.ACK, MID_PAYLOAD), (pktbuild.ACK, 50),
             (FIN_FLAGS, 0)]
    return [_send(pin, pktbuild.tcp(src, DST, SPORT, DPORT, f, n)) for f, n in steps]


@pytest.fixture(name="pin")
def _pin() -> Iterator[str]:
    """Load the BPF object into a fresh pin dir and unpin it afterwards."""
    path = f"/sys/fs/bpf/lab4_test_{uuid.uuid4().hex[:8]}"
    bpf_ctl.load(BPF_OBJ, path)
    yield path
    bpf_ctl.unpin(path)


def test_flowmeter_tcp_fin(pin: str) -> None:
    """SYN, data, ACK build the counters; the FIN classifies, records the verdict and closes."""
    _configure(pin, NORMAL, MODE_DT)
    steps = [(pktbuild.SYN, 0), (pktbuild.PSH | pktbuild.ACK, MID_PAYLOAD), (pktbuild.ACK, 50)]
    assert [_send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, f, n)) for f, n in steps] == [PASS] * 3
    (flow,) = _flows(pin)
    # The bare SYN is a 54-byte frame padded to 60: 6 payload bytes (CICFlowMeter rule).
    assert (flow["pkts"], flow["bytes"], flow["len_max"], flow["len_min"]) == (
        3, PAD_BYTES + MID_PAYLOAD + 50, MID_PAYLOAD, PAD_BYTES)
    assert flow["act_data_pkts"] == FLOW_PKTS_AT_FIN
    assert 0 <= flow["iat_min_ns"] <= flow["iat_max_ns"] <= flow["last_ns"] - flow["first_ns"]
    assert flow["classified_ns"] == 0 and not _results(pin)
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, FIN_FLAGS)) == PASS
    assert not _flows(pin)
    (res,) = _results(pin)
    assert res["classified_ns"] > 0 and (res["pkts"], res["verdict"]) == (4, 0)


def test_classify_trigger(pin: str) -> None:
    """A UDP flow without FIN is classified at its 8th packet, not before."""
    _configure(pin, NORMAL, MODE_DT)
    frame = pktbuild.udp(SRC, DST, SPORT, DPORT, UDP_PAYLOAD)
    for _ in range(UDP_PKTS_BELOW):
        _send(pin, frame)
    assert not _results(pin)
    _send(pin, frame)
    (res,) = _results(pin)
    assert res["classified_ns"] > 0 and res["pkts"] == UDP_RECHECK_PKTS


def test_filter_blocks_after_malicious(pin: str) -> None:
    """With block_after 1 a Malicious verdict drops the classifying packet and blocks the source."""
    _configure(pin, kmodel.load(STUB), MODE_DT, block_after=1)
    assert _fin_flow(pin)[-1] == DROP
    assert _blocked(pin) == [_ip_key(SRC)]
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK)) == DROP
    assert _send(pin, pktbuild.tcp(SRC2, DST, SPORT, DPORT, pktbuild.ACK)) == PASS
    stats = _stats(pin)
    assert (stats["ST_DROP"], stats["ST_BLOCKS_ADDED"]) == (2, 1)


def test_block_expiry(pin: str) -> None:
    """After the block time the source passes again and its entry is removed."""
    _configure(pin, kmodel.load(STUB), MODE_DT, NS_PER_MS, block_after=1)
    assert _fin_flow(pin)[-1] == DROP
    time.sleep(EXPIRY_SLEEP_S)
    # Both the source block and the per-flow drop of the same 5-tuple have run out.
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK)) == PASS
    assert not _blocked(pin)


def test_one_malicious_flow_drops_flow_not_source(pin: str) -> None:
    """block_after 3: one Malicious flow stays dropped, its source is not blocked (RV-14)."""
    _configure(pin, kmodel.load(STUB), MODE_DT)
    assert _fin_flow(pin)[-1] == DROP  # the FIN classifies and closes the flows record
    assert not _flows(pin)
    # Same 5-tuple after the FIN: dropped by the per-flow check although flows[key] is gone.
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK)) == DROP
    # A new 5-tuple of the same source passes until it is classified itself.
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT + 1, DPORT, pktbuild.ACK)) == PASS
    assert not _blocked(pin)
    assert _scores(pin) == [1]
    stats = _stats(pin)
    assert (stats["ST_DROP"], stats["ST_BLOCKS_ADDED"], stats["ST_FLOWS_MALICIOUS"]) == (2, 0, 1)


def test_escalation_blocks_after_k(pin: str) -> None:
    """Three Malicious flows from one source block it; a fourth 5-tuple is then dropped."""
    _configure(pin, kmodel.load(STUB), MODE_DT, block_after=3)
    for i in range(2):
        assert _mal_flow(pin, SPORT + i) == DROP
        assert not _blocked(pin) and _scores(pin) == [i + 1]
    assert _mal_flow(pin, SPORT + 2) == DROP
    assert _blocked(pin) == [_ip_key(SRC)]
    assert not _scores(pin)  # the score is reset once the block is recorded
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT + 3, DPORT, pktbuild.ACK)) == DROP
    assert _stats(pin)["ST_BLOCKS_ADDED"] == 1


def test_escalation_window_resets(pin: str) -> None:
    """Flows spaced wider than the window never add up to a block (count restarts at 1)."""
    _configure(pin, kmodel.load(STUB), MODE_DT, block_after=3, escalate_ns=WINDOW_NS)
    assert [_mal_flow(pin, SPORT), _mal_flow(pin, SPORT + 1)] == [DROP, DROP]
    assert _scores(pin) == [2]  # both flows fell into one window
    time.sleep(WINDOW_SLEEP_S)
    assert _mal_flow(pin, SPORT + 2) == DROP
    assert not _blocked(pin)
    assert _scores(pin) == [1]
    assert _stats(pin)["ST_BLOCKS_ADDED"] == 0


def test_block_after_one_is_immediate(pin: str) -> None:
    """block_after 1 reproduces the old behaviour: the first Malicious flow blocks the source."""
    _configure(pin, kmodel.load(STUB), MODE_DT, block_after=1)
    assert _mal_flow(pin, SPORT) == DROP
    assert _blocked(pin) == [_ip_key(SRC)]
    assert not _scores(pin)
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT + 1, DPORT, pktbuild.ACK)) == DROP


RATE_BURST, RATE_PKTS = 5, 10
RATE_REFILL_SLEEP_S = 0.05


def _ack(src: str) -> bytes:
    """Return a bare ACK frame of the shared 5-tuple from src."""
    return pktbuild.tcp(src, DST, SPORT, DPORT, pktbuild.ACK)


def test_rate_limit_burst_then_drop(pin: str) -> None:
    """Rate 10 pps, burst 5, ten packets in one run: five pass, five are rate limited (RV-16).

    One prog_run with repeat 10 sends them within microseconds, so the refill is negligible.
    """
    _configure(pin, NORMAL, MODE_DT, rate_pps=RATE_PKTS, burst=RATE_BURST)
    assert _send(pin, _ack(SRC), RATE_PKTS) == DROP  # the last of the ten
    stats = _stats(pin)
    assert (stats["ST_RATE_LIMITED"], stats["ST_DROP"]) == (RATE_PKTS - RATE_BURST,) * 2
    (flow,) = _flows(pin)
    assert flow["pkts"] == RATE_BURST  # no state for the limited packets
    assert _send(pin, _ack(SRC2)) == PASS  # another source has its own bucket


def test_rate_limit_sequence(pin: str) -> None:
    """Back-to-back single packets: the first burst pass, the rest drop; no flow growth."""
    _configure(pin, NORMAL, MODE_DT, rate_pps=1, burst=RATE_BURST)  # 1 pps: refill is negligible
    got = [_send(pin, _ack(SRC)) for _ in range(RATE_PKTS)]
    assert got == [PASS] * RATE_BURST + [DROP] * (RATE_PKTS - RATE_BURST)
    assert _stats(pin)["ST_RATE_LIMITED"] == RATE_PKTS - RATE_BURST
    assert [f["pkts"] for f in _flows(pin)] == [RATE_BURST]
    assert _send(pin, _ack(SRC2)) == PASS
    assert _stats(pin)["ST_RATE_LIMITED"] == RATE_PKTS - RATE_BURST


def test_rate_limit_refills(pin: str) -> None:
    """A drained bucket refills with time: burst 1 at 1000 pps passes again after 50 ms."""
    _configure(pin, NORMAL, MODE_DT, rate_pps=1000, burst=1)
    assert _send(pin, _ack(SRC), 2) == DROP
    time.sleep(RATE_REFILL_SLEEP_S)
    assert _send(pin, _ack(SRC)) == PASS


def test_rate_limit_off(pin: str) -> None:
    """rate_pps 0 disables the limiter whatever the burst."""
    _configure(pin, NORMAL, MODE_DT, rate_pps=0, burst=1)
    assert _send(pin, _ack(SRC), RATE_PKTS) == PASS
    assert _stats(pin)["ST_RATE_LIMITED"] == 0


def test_rate_limit_skips_untracked(pin: str) -> None:
    """Not-tracked frames (here ICMP) are never rate limited (O13)."""
    _configure(pin, NORMAL, MODE_DT, rate_pps=1, burst=1)
    assert _send(pin, pktbuild.icmp(SRC, DST), RATE_PKTS) == PASS
    assert _stats(pin)["ST_RATE_LIMITED"] == 0


def test_mode_all_requires_both(pin: str) -> None:
    """ALL needs both models to agree; DT alone blocks on the same model."""
    _configure(pin, SPLIT, MODE_ALL)
    assert _fin_flow(pin)[-1] == PASS
    (res,) = _results(pin)
    assert (res["dt_verdict"], res["xgb_verdict"], res["verdict"]) == (1, 0, 0)
    assert not _blocked(pin)
    _configure(pin, SPLIT, MODE_DT, block_after=1)
    assert _fin_flow(pin, SRC2)[-1] == DROP
    assert _blocked(pin) == [_ip_key(SRC2)]


def test_mode_off(pin: str) -> None:
    """With the all-zero config nothing is classified and no FIN closes the record."""
    assert _fin_flow(pin)[-1] == PASS
    assert not _results(pin)
    (flow,) = _flows(pin)
    assert (flow["pkts"], flow["classified_ns"]) == (4, 0)


def _case_frames(src: str) -> dict[str, tuple[bytes, int]]:
    """Return the padding-rule cases: name to (first frame, expected payload bytes)."""
    ack = pktbuild.ACK
    return {
        "bare_54": (pktbuild.tcp(src, DST, SPORT, DPORT, ack), PAD_BYTES),
        "bare_66_timestamp": (pktbuild.tcp(src, DST, SPORT, DPORT, ack, doff=TS_DOFF), 0),
        "one_byte_55": (pktbuild.tcp(src, DST, SPORT, DPORT, ack, 1), PAD_BYTES),
        "payload_100": (pktbuild.tcp(src, DST, SPORT, DPORT, ack, MID_PAYLOAD), MID_PAYLOAD),
    }


def test_padding_rule(pin: str) -> None:
    """Payload is measured on the frame padded to 60 bytes, like CICFlowMeter (K1).

    One flow per case on its own source: the case frame, then a FIN built with doff 8 (it adds 0
    bytes and classifies). The open record is read before the FIN, the verdict after it.
    """
    _configure(pin, NORMAL, MODE_DT)
    for i, name in enumerate(_case_frames(SRC)):
        src = f"10.2.0.{i + 1}"
        frame, expected = _case_frames(src)[name]
        assert _send(pin, frame) == PASS
        (flow,) = _flows(pin, src)
        assert (flow["bytes"], flow["len_max"], flow["len_min"]) == (expected,) * 3, name
        fin = pktbuild.tcp(src, DST, SPORT, DPORT, FIN_FLAGS, doff=TS_DOFF)
        assert _send(pin, fin) == PASS
        assert not _flows(pin, src)
        assert _results(pin, src)[0]["pkts"] == 2, name


@pytest.mark.parametrize("flag", [pktbuild.FIN, pktbuild.RST], ids=["fin", "rst"])
def test_fin_rst_closes_record(pin: str, flag: int) -> None:
    """FIN or RST classifies, keeps the verdict in results and deletes the flow record."""
    _configure(pin, NORMAL, MODE_DT)
    for flags, size in ((pktbuild.SYN, 0), (pktbuild.PSH | pktbuild.ACK, MID_PAYLOAD),
                        (flag | pktbuild.ACK, 0)):
        assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, flags, size)) == PASS
    (res,) = _results(pin)
    assert res["pkts"] == FLOW_PKTS_AT_FIN and res["classified_ns"] > 0
    assert not _flows(pin)
    # The next packet of the same 5-tuple starts a fresh record; results stay as they were.
    assert _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK)) == PASS
    (flow,) = _flows(pin)
    assert (flow["pkts"], flow["classified_ns"]) == (1, 0)
    assert _results(pin) == [res]


def test_powers_of_two_keep_record(pin: str) -> None:
    """The 8th packet of a UDP flow classifies without closing the record."""
    _configure(pin, NORMAL, MODE_DT)
    for _ in range(UDP_RECHECK_PKTS):
        _send(pin, pktbuild.udp(SRC, DST, SPORT, DPORT, UDP_PAYLOAD))
    (res,) = _results(pin)
    (flow,) = _flows(pin)
    assert res["pkts"] == flow["pkts"] == UDP_RECHECK_PKTS
    assert flow["classified_ns"] == res["classified_ns"] > 0


def _patched(frame: bytes, offset: int, value: bytes) -> bytes:
    """Return a copy of frame with bytes overwritten at offset (to forge inconsistent headers)."""
    return frame[:offset] + value + frame[offset + len(value):]


ETH_HDR_LEN = 14
TOT_LEN_OFF = ETH_HDR_LEN + 2  # IPv4 tot_len field
DOFF_OFF = ETH_HDR_LEN + pktbuild.IP_HDR + 12  # TCP data-offset octet
OVERRUN_DOFF, SHORT_TOT_LEN, BIG_PAYLOAD = 6, pktbuild.IP_HDR, 200
LONG_TOT_LEN = pktbuild.IP_HDR + pktbuild.TCP_HDR + BIG_PAYLOAD + 100  # 100 B past the frame end

NOT_TRACKED = {
    # The TCP header claims 4 bytes past the end of the frame; padding must not hide that (O13).
    "doff_overrun": _patched(pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK), DOFF_OFF,
                             bytes([OVERRUN_DOFF << 4])),
    # tot_len leaves no room for the TCP header although the frame is long (O13).
    "tot_len_short": _patched(pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK, BIG_PAYLOAD),
                              TOT_LEN_OFF, struct.pack("!H", SHORT_TOT_LEN)),
    # tot_len claims more bytes than the frame holds: a truncated IP packet (O13).
    "tot_len_long": _patched(pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK, BIG_PAYLOAD),
                             TOT_LEN_OFF, struct.pack("!H", LONG_TOT_LEN)),
    "arp": pktbuild.arp(),
    "ipv6": pktbuild.ipv6(),
    "icmp": pktbuild.icmp(SRC, DST),
    "fragment": pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK, frag=pktbuild.MF),
    "short": pktbuild.truncated(pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK), SHORT_FRAME),
    "ihl4": pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK, ihl=4),
    "doff4": pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK, doff=4),
    "vlan": pktbuild.vlan(pktbuild.ipv4(SRC, DST, pktbuild.PROTO_TCP,
                                    pktbuild.tcp_segment(SPORT, DPORT, pktbuild.ACK))),
}


@pytest.mark.parametrize("frame", NOT_TRACKED.values(), ids=NOT_TRACKED.keys())
def test_not_tracked_pass(pin: str, frame: bytes) -> None:
    """Unsupported or malformed frames pass, create no flow and are counted."""
    _configure(pin, kmodel.load(STUB), MODE_ALL)
    assert _send(pin, frame) == PASS
    assert not _flows(pin)
    assert _stats(pin)["ST_NOT_TRACKED"] == 1


@pytest.mark.skipif(not VECTORS_PATH.exists(), reason="test vectors file not built")
def test_kernel_parity(pin: str) -> None:
    """Kernel verdicts and margins equal the Python integer model on the test vectors."""
    model = kmodel.load(KERNEL_MODEL_PATH)
    vecs = json.loads(VECTORS_PATH.read_text(encoding="utf-8"))
    count = len(vecs["x"])
    assert 1 <= count <= N_TEST_VECS
    lines = [f"map update pinned {pin}/maps/test_vecs key hex {struct.pack('<I', i).hex(' ')} "
             f"value hex {struct.pack(f'<{N_FEATURES}q', *x).hex(' ')}"
             for i, x in enumerate(vecs["x"])]
    bpf_ctl.batch(kmodel.batch_lines(model, pin) + [kmodel.config_line(MODE_ALL, model, 0, pin)]
                  + lines)
    bpf_ctl.prog_run("classify_test", pin, DUMMY_FRAME, count)
    got = [e["formatted"]["value"] for e in bpf_ctl.dump("test_results", pin)][:count]
    assert [g["dt_verdict"] for g in got] == vecs["dt"]
    assert [g["xgb_margin"] for g in got] == vecs["xgb_margin"]


def _replay_flows(pin: str, count: int) -> tuple[list[dict[str, Any]],
                                                dict[tuple[str, int], dict[str, Any]]]:
    """Replay count pool flows with the real model; return the ground truth and results.

    DDoS flows share a source in groups of DEFAULT_BLOCK_AFTER (replay.run), so the results are
    keyed by (source, source port).
    """
    _configure(pin, kmodel.load(KERNEL_MODEL_PATH), MODE_ALL)
    truth = replay.run(pin, replay.sample(replay.load_pool(), count, random.Random(7)),
                       random.Random(8), block_after=DEFAULT_BLOCK_AFTER)
    by_flow = {}
    for entry in bpf_ctl.dump(RESULTS_MAP, pin):
        key, value = entry["formatted"]["key"], entry["formatted"]["value"]
        by_flow[(socket.inet_ntoa(key["saddr"].to_bytes(4, "little")), key["sport"])] = value
    return truth, by_flow


def _expected_blocks(truth: list[dict[str, Any]],
                     by_flow: dict[tuple[str, int], dict[str, Any]]) -> set[str]:
    """Return the sources that had at least DEFAULT_BLOCK_AFTER Malicious replayed flows."""
    bad: dict[str, int] = {}
    for entry in truth:
        verdict = by_flow[(entry["src_ip"], entry["sport"])]["verdict"]
        bad[entry["src_ip"]] = bad.get(entry["src_ip"], 0) + (verdict == 1)
    return {ip for ip, n in bad.items() if n >= DEFAULT_BLOCK_AFTER}


def _assert_two_groups_blocked(expected: set[str]) -> None:
    """With the deployed model the 6 DDoS flows (2 groups of 3) block 2 sources; else no claim."""
    if _is_full_model():  # only the deployed model's verdicts fix the group count
        assert len(expected) == 2


@pytest.mark.skipif(not (REPLAY_POOL_PATH.exists() and KERNEL_MODEL_PATH.exists()),
                    reason="replay pool or kernel model not built")
def test_replay_through_xdp_ids(pin: str) -> None:
    """12 replayed flows (6 per class) are all classified; sources with >= block_after Malicious
    flows are blocked, and no BENIGN source is (RV-14)."""
    truth, by_flow = _replay_flows(pin, 12)
    assert sorted(by_flow) == sorted((t["src_ip"], t["sport"]) for t in truth)
    assert all(ip.startswith("10.99.") and v["classified_ns"] > 0 for (ip, _), v in by_flow.items())
    blocked = {socket.inet_ntoa(k.to_bytes(4, "little")) for k in _blocked(pin)}
    expected = _expected_blocks(truth, by_flow)
    assert blocked == expected
    _assert_two_groups_blocked(expected)
    benign = {t["src_ip"] for t in truth if t["label"] == NEGATIVE_LABEL}
    assert not blocked & benign
    assert _stats(pin)["ST_BLOCKS_ADDED"] == len(expected)


@pytest.mark.skipif(not (REPLAY_POOL_PATH.exists() and KERNEL_MODEL_PATH.exists()),
                    reason="replay pool or kernel model not built")
def test_replay_evidence(pin: str) -> None:
    """Replay up to 100 flows and record how many of each label the kernel called Malicious."""
    truth, by_flow = _replay_flows(pin, REPLAY_EVIDENCE_FLOWS)
    counts: dict[str, dict[str, int]] = {}
    for entry in truth:
        stat = counts.setdefault(entry["label"], {"flows": 0, "malicious": 0})
        stat["flows"] += 1
        stat["malicious"] += by_flow[(entry["src_ip"], entry["sport"])]["verdict"] == 1
    blocked = {socket.inet_ntoa(k.to_bytes(4, "little")) for k in _blocked(pin)}
    assert blocked == _expected_blocks(truth, by_flow)
    assert not blocked & {t["src_ip"] for t in truth if t["label"] == NEGATIVE_LABEL}
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    text = json.dumps({**counts, "sources_blocked": len(blocked)}, indent=1)
    (EVIDENCE_DIR / "replay_summary.json").write_text(text, encoding="utf-8")
    pool = replay.load_pool()  # each class gives min(half, class size) flows (replay.sample)
    assert len(truth) == sum(min(REPLAY_EVIDENCE_FLOWS // 2, sum(f["label"] == label for f in pool))
                             for label in (NEGATIVE_LABEL, POSITIVE_LABEL))
    assert sum(c["flows"] for c in counts.values()) == len(truth)


def _kernel_vector(payloads: list[int], gap_ns: int) -> list[int]:
    """Return the CLAUDE.md 5.1 feature vector of a flow with these measured payloads and gap.

    Every packet follows the previous one after gap_ns, so the IAT total is (n - 1) gaps and the
    IAT mean, max and min are all one gap (0 for a single packet). Units as in the kernel: bytes
    and counts as they are, the mean in milli-bytes, IATs in ns.
    """
    count, total = len(payloads), sum(payloads)
    gap = gap_ns if count > 1 else 0
    return [count, total, max(payloads), min(payloads), total * MILLI // count,
            gap * (count - 1), gap, gap, gap, sum(p > 0 for p in payloads)]


def _classify_vectors(pin: str, model: dict[str, Any],
                      vectors: list[list[int]]) -> list[tuple[int, int]]:
    """Run classify_test on vectors (in chunks of N_TEST_VECS); return (DT verdict, XGB margin)."""
    _configure(pin, model, MODE_ALL)
    out: list[tuple[int, int]] = []
    for start in range(0, len(vectors), N_TEST_VECS):
        chunk = vectors[start:start + N_TEST_VECS]
        lines = [f"map update pinned {pin}/maps/test_vecs key hex {struct.pack('<I', i).hex(' ')} "
                 f"value hex {struct.pack(f'<{N_FEATURES}q', *x).hex(' ')}"
                 for i, x in enumerate(chunk)]
        lines.append(f"map update pinned {pin}/maps/test_idx key hex {bytes(4).hex(' ')} "
                     f"value hex {bytes(4).hex(' ')}")  # restart the vector counter per chunk
        bpf_ctl.batch(lines)
        bpf_ctl.prog_run("classify_test", pin, DUMMY_FRAME, len(chunk))
        got = [e["formatted"]["value"] for e in bpf_ctl.dump("test_results", pin)][:len(chunk)]
        out += [(g["dt_verdict"], g["xgb_margin"]) for g in got]
    return out


def _parity_flags(pin: str, model: dict[str, Any],
                  vectors: list[list[int]]) -> list[dict[str, bool]]:
    """Assert the kernel equals kmodel on every vector; return the Malicious flags per model."""
    want = [(kmodel.dt_verdict(model, x), kmodel.xgb_margin(model, x)) for x in vectors]
    assert _classify_vectors(pin, model, vectors) == want
    flags = [{"DT": dt == 1, "XGB": kmodel.xgb_verdict(margin) == 1} for dt, margin in want]
    return [{**f, "ALL": f["DT"] and f["XGB"]} for f in flags]


def _record(section: str, data: Any, note: str = "") -> None:
    """Merge one section (and its note) into outputs/kernel/robustness.json (sorted keys)."""
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    current = (json.loads(ROBUSTNESS_PATH.read_text(encoding="utf-8"))
               if ROBUSTNESS_PATH.exists() else {})
    current[section] = data
    if note:
        current.setdefault("notes", {})[section] = note
    ROBUSTNESS_PATH.write_text(json.dumps(current, indent=1, sort_keys=True), encoding="utf-8")


def _http_payloads(profile: str, request: int) -> list[int]:
    """Measured payloads of SYN, ACK, request, ACK, FIN for a client profile (K1 padding rule)."""
    bare = BARE_PAYLOAD[profile]
    return [bare, bare, max(request, bare), bare, bare]


@needs_model
def test_request_size_sweep(pin: str) -> None:
    """Kernel equals kmodel on 5-packet HTTP-like flows over request sizes, profiles and gaps.

    The vectors go to classify_test and bypass the flowmeter (the spoof test is the end-to-end
    path). The Malicious sets per (profile, gap) and model are evidence (M1), not assertions: the
    ruling is that the tests stay valid when the model changes.
    """
    model = kmodel.load(KERNEL_MODEL_PATH)
    cases = [(profile, gap, size) for profile in BARE_PAYLOAD for gap in SWEEP_GAPS_NS
             for size in SWEEP_SIZES]
    vectors = [_kernel_vector(_http_payloads(p, size), SWEEP_GAPS_NS[g]) for p, g, size in cases]
    sets: dict[str, dict[str, list[int]]] = {
        f"{p}/{g}": {name: [] for name in ("DT", "XGB", "ALL")} for p, g, _ in cases}
    for (profile, gap, size), flags in zip(cases, _parity_flags(pin, model, vectors)):
        for name, malicious in flags.items():
            if malicious:
                sets[f"{profile}/{gap}"][name].append(size)
    _record("request_size_sweep", sets, VECTOR_NOTE)


@needs_model
def test_zero_payload_flows(pin: str) -> None:
    """Kernel equals kmodel on flows of bare segments only (1..9 packets, five gaps).

    Like the sweep, the vectors go to classify_test and bypass the flowmeter.
    """
    model = kmodel.load(KERNEL_MODEL_PATH)
    cases = [(profile, count, gap) for profile in BARE_PAYLOAD for count in ZERO_PACKETS
             for gap in ZERO_GAPS_NS]
    vectors = [_kernel_vector([BARE_PAYLOAD[p]] * count, ZERO_GAPS_NS[g]) for p, count, g in cases]
    malicious: dict[str, list[str]] = {"DT": [], "XGB": [], "ALL": []}
    for (profile, count, gap), flags in zip(cases, _parity_flags(pin, model, vectors)):
        for name, on in flags.items():
            if on:
                malicious[name].append(f"{profile}/{count}pkts/{gap}")
    _record("zero_payload_flows", malicious, VECTOR_NOTE)


def _verdict_of(pin: str, sport: int) -> int | None:
    """Return the stored verdict of the SRC flow with this source port, None if never classified."""
    for entry in bpf_ctl.dump(RESULTS_MAP, pin):
        key = entry["formatted"]["key"]
        if key["saddr"] == _ip_key(SRC) and key["sport"] == sport:
            return entry["formatted"]["value"]["verdict"]
    return None


def _spoof_sequence(pin: str, model: dict[str, Any], block_after: int) -> list[dict[str, Any]]:
    """Send block_after + 1 spoofed flows from SRC; assert blocked iff Malicious >= block_after.

    Each flow is a 20 B request (ACK|PSH) and a FIN|ACK in the "padded" client style, on its own
    source port. Returns the sequence (flow, sport, verdict, blocked).
    """
    _configure(pin, model, MODE_ALL, block_after=block_after)
    sequence: list[dict[str, Any]] = []
    malicious = 0
    for i in range(block_after + 1):
        sport = SPORT + i
        _send(pin, pktbuild.tcp(SRC, DST, sport, DPORT, pktbuild.ACK | pktbuild.PSH, SPOOF_BYTES))
        _send(pin, pktbuild.tcp(SRC, DST, sport, DPORT, FIN_FLAGS))
        verdict = _verdict_of(pin, sport)  # None: dropped by the block before it was classified
        malicious += verdict == 1
        blocked = _ip_key(SRC) in _blocked(pin)
        sequence.append({"flow": i + 1, "sport": sport, "verdict": verdict, "blocked": blocked})
        assert blocked == (malicious >= block_after), sequence
    return sequence


@needs_full_model
@pytest.mark.parametrize("block_after", [DEFAULT_BLOCK_AFTER, 1])
def test_spoofed_flows_and_escalation(pin: str, block_after: int) -> None:
    """Real model: spoofed flows from one source block it iff Malicious verdicts >= block_after.

    End-to-end path (xdp_ids, flowmeter included). The sequence is recorded; with block_after 1
    it documents the pre-RV-14 behaviour. The run must observe block_after Malicious verdicts,
    otherwise the escalation was not exercised and the evidence is vacuous.
    """
    sequence = _spoof_sequence(pin, kmodel.load(KERNEL_MODEL_PATH), block_after)
    assert sum(step["verdict"] == 1 for step in sequence) >= block_after, (
        "the model no longer flags the spoofed flows; re-examine the evidence", sequence)
    _record(f"spoofed_flows_block_after_{block_after}", sequence)


@pytest.mark.parametrize("block_after", [DEFAULT_BLOCK_AFTER, 1])
def test_spoofed_flows_escalation_stub(pin: str, block_after: int) -> None:
    """Always-Malicious stub: the escalation is exercised whatever the real model says.

    Flows 1..block_after are classified Malicious and the source is blocked exactly at flow
    block_after; the next flow never reaches the classifier.
    """
    sequence = _spoof_sequence(pin, kmodel.load(STUB), block_after)
    assert [step["verdict"] for step in sequence] == [1] * block_after + [None]
    assert [step["blocked"] for step in sequence] == [False] * (block_after - 1) + [True, True]


def _avg_ns(pin: str, frame: bytes) -> int:
    """Average ns per run of xdp_ids on one frame (TIMING_REPEAT runs)."""
    return bpf_ctl.prog_run("xdp_ids", pin, frame, TIMING_REPEAT)[1]


def _src(slot: int, run: int) -> str:
    """Return the source of timing entry slot, run: every measurement gets its own."""
    return f"10.{TIMING_NET + slot}.{run}.1"


def _mid_frame(src: str) -> bytes:
    """A mid-flow PSH/ACK data packet from src."""
    return pktbuild.tcp(src, DST, SPORT, DPORT, pktbuild.PSH | pktbuild.ACK, MID_PAYLOAD)


def _fin_frame(src: str) -> bytes:
    """A bare FIN/ACK from src (classifies a fresh one-packet flow)."""
    return pktbuild.tcp(src, DST, SPORT, DPORT, FIN_FLAGS)


def _runs(pin: str, slot: int, build: Callable[[str], bytes]) -> list[int]:
    """Measure one entry TIMING_RUNS times, each run on a fresh source."""
    return [_avg_ns(pin, build(_src(slot, run))) for run in range(TIMING_RUNS)]


def _assert_fin_normal(pin: str, slot: int) -> None:
    """Every run's FIN must have classified (Normal), else the number measures something else."""
    for run in range(TIMING_RUNS):
        src = _src(slot, run)
        (res,) = _results(pin, src)
        assert res["classified_ns"] > 0 and res["verdict"] == 0
        assert _ip_key(src) not in _blocked(pin)


def _timing(pin: str, model: dict[str, Any]) -> dict[str, list[int]]:
    """Time mid-flow, classifying-FIN and not-tracked packets TIMING_RUNS times each.

    A reused source would already be blocked by the earlier stub run and the packet would be
    dropped before the flowmeter (the 46 ns bug), so every measurement gets its own source.
    """
    timing: dict[str, list[int]] = {}
    slots = itertools.count()
    for mode_name, mode in (("DT", MODE_DT), ("XGB", MODE_XGB), ("ALL", MODE_ALL)):
        _configure(pin, model, mode)
        timing[f"mid_flow_{mode_name}"] = _runs(pin, next(slots), _mid_frame)
        if mode == MODE_DT:  # the limiter adds one map lookup and update to every tracked packet
            _configure(pin, model, mode, rate_pps=MAX_RATE_PPS, burst=MAX_RATE_PPS)
            timing["mid_flow_DT_rate_limiter"] = _runs(pin, next(slots), _mid_frame)
            _configure(pin, model, mode)
        fin_slot = next(slots)
        timing[f"classify_fin_{mode_name}"] = _runs(pin, fin_slot, _fin_frame)
        _assert_fin_normal(pin, fin_slot)
    timing["not_tracked"] = [_avg_ns(pin, pktbuild.arp()) for _ in range(TIMING_RUNS)]
    return timing


def _summary(runs: list[int]) -> dict[str, Any]:
    """Median, inclusive quartiles, extremes and the samples of one timing entry."""
    q1, _, q3 = statistics.quantiles(runs, n=QUARTILES, method="inclusive")
    return {"median": statistics.median(runs), "q1": q1, "q3": q3, "min": min(runs),
            "max": max(runs), "runs": len(runs), "samples": runs}


def test_record_evidence(pin: str) -> None:
    """Write timing statistics, program sizes and raw map dumps to outputs/kernel/."""
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    _configure(pin, NORMAL, MODE_DT)
    _fin_flow(pin)
    # One ACK after the FIN opens a fresh record, so flows_dump shows an open flow.
    _send(pin, pktbuild.tcp(SRC, DST, SPORT, DPORT, pktbuild.ACK))
    for name, file_name in (("flows", "flows_dump"), (RESULTS_MAP, "results_dump"),
                            ("stats", "stats_dump")):
        text = json.dumps(bpf_ctl.dump(name, pin), indent=1)
        (EVIDENCE_DIR / f"{file_name}.json").write_text(text, encoding="utf-8")
    # Malicious results fixture for flowview tests: SRC2 is classified by the always-Malicious stub.
    _configure(pin, kmodel.load(STUB), MODE_ALL, block_after=1)
    _fin_flow(pin, SRC2)
    text = json.dumps(bpf_ctl.dump(RESULTS_MAP, pin), indent=1)
    (EVIDENCE_DIR / "results_dump_malicious.json").write_text(text, encoding="utf-8")
    show = ["bpftool", "-j", "prog", "show", "pinned", f"{pin}/progs/xdp_ids"]
    size = json.loads(bpf_ctl.run(show))
    sizes = {k: size[k] for k in ("bytes_xlated", "bytes_jited")}
    (EVIDENCE_DIR / "prog_sizes.json").write_text(json.dumps(sizes, indent=1), encoding="utf-8")
    model = kmodel.load(KERNEL_MODEL_PATH) if KERNEL_MODEL_PATH.exists() else NORMAL
    stats = {k: _summary(v) for k, v in _timing(pin, model).items()}
    (EVIDENCE_DIR / "timing_stats.json").write_text(
        json.dumps(stats, indent=1, sort_keys=True), encoding="utf-8")
    timing = {k: math.floor(v["median"] + HALF) for k, v in stats.items()}  # medians, half-up
    (EVIDENCE_DIR / "timing.json").write_text(json.dumps(timing, indent=1), encoding="utf-8")
    assert all(v > 0 for v in timing.values())
