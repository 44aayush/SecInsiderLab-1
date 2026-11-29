"""Replay CIC-IDS2017 test-split flows through the pinned xdp_ids program (CLAUDE.md D8).

Stdlib only. A flow is rebuilt from its six forward packet features as TCP packets from a random
10.99.x.y source; bpftool prog run feeds them to the real flowmeter, model and blocklist.
Sources (RV-14): BENIGN flows get one source each; DDoS flows come in groups of block_after
that share one source (distinct source ports), like one attacking host opening several flows,
so the kernel's escalation (block after block_after Malicious flows) is visible.
Every frame has the TCP timestamp option (doff 8, never below 60 bytes), so the kernel's padding
rule (CICFlowMeter counted the Ethernet padding as payload) adds nothing and the measured payload
equals the pool value exactly. Real Linux clients send that option too: their bare ACKs are 66-byte
frames and measure 0. Inter-arrival times are not reproduced. A flow with more than 8 packets is
also classified at its 8th packet by the kernel (CLAUDE.md O5); the FIN classification overwrites
that entry in the results map, so the final verdict is the one at the FIN.
"""
from __future__ import annotations

import json
import math
import random
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import bpf_ctl
import pktbuild
from common import (DEFAULT_BLOCK_AFTER, EPHEMERAL_PORTS, NEGATIVE_LABEL, POSITIVE_LABEL,
                    REPLAY_DST_IP, REPLAY_DST_PORT, REPLAY_MAX_PAYLOAD, REPLAY_MAX_PKTS,
                    REPLAY_PER_CLASS, REPLAY_POOL_PATH, REPLAY_SRC_PREFIX, SEED)

PKTS, TOTAL, MAX, MIN, MEAN, ACT = ("Total Fwd Packets", "Total Length of Fwd Packets",
                                    "Fwd Packet Length Max", "Fwd Packet Length Min",
                                    "Fwd Packet Length Mean", "act_data_pkt_fwd")
MEAN_SCALE = 1000  # kernel unit of the mean (milli-bytes)
HOST_BITS = 16
SPREAD = 0.8  # flows are due within the first 80 % of the capture, so late ones still show
Flow = dict[str, Any]


def _whole(value: Any) -> int:
    """Convert an integral float or int to int.

    Args:
        value: A CSV cell.

    Returns:
        The integer value.

    Raises:
        ValueError: If the value is NaN, infinite or has a fraction.
    """
    number = float(value)
    if not number.is_integer():
        raise ValueError(f"not a whole number: {value!r}")
    return int(number)


def _build(n: int, total: int, hi: int, lo: int, act: int) -> list[int] | None:
    """Construct payload sizes with the given count, sum, max, min and non-empty count.

    Args:
        n: Packet count.
        total: Payload sum.
        hi: Largest payload.
        lo: Smallest payload.
        act: Packets with payload > 0.

    Returns:
        The sizes, or None when no list fits (the caller re-checks the result).
    """
    if n == 1 or hi == lo:
        return [hi] * n
    free, floor, zeros = n - 2, lo, 0  # free = slots between lo and hi that absorb the rest
    if lo == 0:
        zeros = n - act - 1  # one zero is the min itself
        free = n - 2 - zeros
        floor = 1
    rest = total - hi - lo
    if zeros < 0 or free < 0 or not free * floor <= rest <= free * hi:
        return None
    sizes = [floor] * free
    extra = rest - free * floor
    for i in range(free):
        add = min(extra, hi - floor)
        sizes[i] += add
        extra -= add
    return [hi, lo] + [0] * zeros + sizes


def payloads_from_row(row: dict[str, Any], max_pkts: int = REPLAY_MAX_PKTS) -> list[int] | None:
    """Rebuild forward payload sizes that reproduce the six packet features exactly.

    Args:
        row: Mapping with the kernel feature columns (CIC names).
        max_pkts: Largest packet count to accept.

    Returns:
        One payload size per packet, or None when the row is not exactly rebuildable (too many
        packets, payload above the MTU, infeasible counts, or a mean that does not match).
    """
    try:
        n, total, hi, lo, act = (_whole(row[c]) for c in (PKTS, TOTAL, MAX, MIN, ACT))
        mean = math.floor(float(row[MEAN]) * MEAN_SCALE)
    except (KeyError, TypeError, ValueError, OverflowError):
        return None
    if not (1 <= n <= max_pkts and 0 <= lo <= hi <= REPLAY_MAX_PAYLOAD and 0 <= act <= n):
        return None
    if total * MEAN_SCALE // n != mean:
        return None
    sizes = _build(n, total, hi, lo, act)
    ok = sizes is not None and (len(sizes), sum(sizes), max(sizes), min(sizes),
                                sum(s > 0 for s in sizes)) == (n, total, hi, lo, act)
    return sizes if ok else None


def build_pool(df: Any, y: Any, per_class: int = REPLAY_PER_CLASS,
               max_pkts: int = REPLAY_MAX_PKTS) -> list[Flow]:
    """Pick rebuildable rows of each class (a seeded shuffle, so the file is reproducible).

    Args:
        df: Frame with the kernel feature columns (anything with to_dict("records")).
        y: Labels aligned with df (0 = BENIGN, 1 = DDoS).
        per_class: Maximum entries per class.
        max_pkts: Largest packet count to accept.

    Returns:
        Entries {"label": "BENIGN" | "DDoS", "payloads": [...]}.
    """
    names = {0: NEGATIVE_LABEL, 1: POSITIVE_LABEL}
    items = list(zip(df.to_dict("records"), (int(v) for v in y)))
    random.Random(SEED).shuffle(items)
    pool: list[Flow] = []
    taken = dict.fromkeys(names, 0)
    for row, label in items:
        if taken[label] >= per_class:
            continue
        sizes = payloads_from_row(row, max_pkts)
        if sizes is not None:
            taken[label] += 1
            pool.append({"label": names[label], "payloads": sizes})
    return pool


def load_pool(path: Path = REPLAY_POOL_PATH) -> list[Flow]:
    """Read the pool written by train.py.

    Args:
        path: Pool JSON file.

    Returns:
        The entries.
    """
    return json.loads(path.read_text(encoding="utf-8"))


def sample(pool: list[Flow], n: int, rng: random.Random) -> list[Flow]:
    """Draw n/2 flows of each class (an odd n adds one of a random class), shuffled.

    Args:
        pool: Entries of both classes.
        n: Number of flows.
        rng: Random source.

    Returns:
        Distinct pool entries; fewer when a class has too few.
    """
    want = {NEGATIVE_LABEL: n // 2, POSITIVE_LABEL: n // 2}
    if n % 2:
        want[rng.choice(sorted(want))] += 1
    picked = []
    for label, count in want.items():
        members = [f for f in pool if f["label"] == label]
        picked += rng.sample(members, min(count, len(members)))
    rng.shuffle(picked)
    return picked


def pick(n: int) -> list[Flow]:
    """Draw n flows from the stored pool with fresh randomness (no fixed seed).

    Args:
        n: Number of flows.

    Returns:
        The sampled flows.
    """
    return sample(load_pool(), n, random.Random())


def frames(flow: Flow, src_ip: str, sport: int) -> list[bytes]:
    """Build the frames of one flow; the last packet carries FIN|ACK.

    Args:
        flow: Pool entry.
        src_ip: Source address.
        sport: Source port.

    Returns:
        One Ethernet/IPv4/TCP frame per forward packet. Every segment carries the 12-byte
        timestamp option (doff 8), so no frame is below the 60-byte Ethernet minimum and the
        kernel-measured payload equals the pool value exactly. Real Linux clients also send the
        option, so their bare ACKs are 66-byte frames and measure 0.
    """
    doff = pktbuild.TCP_HDR // pktbuild.WORD + pktbuild.TCP_TS_WORDS
    sizes, out = flow["payloads"], []
    for i, size in enumerate(sizes):
        if i == len(sizes) - 1:
            flags = pktbuild.FIN | pktbuild.ACK
        else:
            flags = pktbuild.ACK | (pktbuild.PSH if size else 0)
        out.append(pktbuild.tcp(src_ip, REPLAY_DST_IP, sport, REPLAY_DST_PORT, flags, size,
                               doff=doff))
    return out


def tag_groups(flows: list[Flow], block_after: int) -> list[list[Flow]]:
    """Split flows into send units; DDoS flows share a source in groups of block_after.

    Each DDoS flow gets a "group" key (in place); flows with the same key use one source.

    Args:
        flows: Sampled flows.
        block_after: DDoS flows per source.

    Returns:
        Units that must be sent together and in order: a BENIGN flow alone, or up to
        block_after DDoS flows.
    """
    units: list[list[Flow]] = []
    bad: list[Flow] = []
    for flow in flows:
        if flow["label"] != POSITIVE_LABEL:
            units.append([flow])
            continue
        if len(bad) == max(block_after, 1):
            bad = []
        if not bad:
            units.append(bad)
        bad.append(flow)
    gid = id(units)  # unique per call, so groups of different schedules never collide
    for i, unit in enumerate(units):
        if unit[0]["label"] == POSITIVE_LABEL:
            for flow in unit:
                flow["group"] = (gid, i)
    return units


class Schedule:  # pylint: disable=too-few-public-methods  # one query method is the whole API
    """Random due times for send units, uniform in [0, SPREAD x timespan); rows interleave live."""

    def __init__(self, flows: list[Flow], timespan: float, rng: random.Random,
                 clock: Callable[[], float] = time.monotonic,
                 block_after: int = DEFAULT_BLOCK_AFTER) -> None:
        """Draw one due time per unit (one flow, or a DDoS group); the clock starts now.

        Args:
            flows: Flows to inject (random order comes from the random times).
            timespan: Capture length in seconds.
            rng: Random source.
            clock: Monotonic seconds (replaceable in tests).
            block_after: DDoS flows that share one source, injected together (they must fall
                into the kernel's escalation window).
        """
        self._clock, self._t0 = clock, clock()
        units = tag_groups(flows, block_after)
        self.times = sorted(rng.uniform(0, SPREAD * timespan) for _ in units)
        self._items = list(zip(self.times, rng.sample(units, len(units))))

    def due(self) -> list[Flow]:
        """Pop the flows whose time has come.

        Returns:
            Flows due now (a DDoS group stays together, in order), each returned exactly once.
        """
        elapsed = self._clock() - self._t0
        ready = [unit for t, unit in self._items if t <= elapsed]
        self._items = self._items[len(ready):]
        return [flow for unit in ready for flow in unit]


def _source_keys(flows: list[Flow], block_after: int) -> list[Any]:
    """Name the source of each flow; equal keys share one source address.

    Args:
        flows: Flows in send order. A "group" key (set by tag_groups) is honoured; untagged DDoS
            flows are grouped here in consecutive groups of block_after.
        block_after: DDoS flows per source for untagged flows.

    Returns:
        One hashable key per flow; BENIGN flows each get their own.
    """
    keys: list[Any] = []
    untagged_bad = 0
    for i, flow in enumerate(flows):
        if "group" in flow:
            keys.append(flow["group"])
        elif flow["label"] == POSITIVE_LABEL:
            keys.append(("run", untagged_bad // max(block_after, 1)))
            untagged_bad += 1
        else:
            keys.append(("single", i))
    return keys


def run(pin: str, flows: list[Flow], rng: random.Random, used: set[int] | None = None,
        block_after: int = DEFAULT_BLOCK_AFTER) -> list[dict[str, Any]]:
    """Send every flow through the pinned xdp_ids from a random 10.99.x.y source.

    BENIGN flows have a source each; DDoS flows share one source per group of block_after (see
    tag_groups), each with its own source port.

    Args:
        pin: Pin root of the loaded program.
        flows: Pool entries, in send order.
        rng: Random source for addresses and ports.
        used: Hosts already taken by earlier calls (updated), so sources stay unique.
        block_after: DDoS flows per source for flows that carry no group tag.

    Returns:
        Ground truth {src_ip, sport, label, retvals} per flow (XDP action per packet); src_ip
        repeats within a DDoS group.
    """
    used = set() if used is None else used
    keys = _source_keys(flows, block_after)
    free = sorted(set(range(1, (1 << HOST_BITS) - 1)) - used)
    hosts = dict(zip(dict.fromkeys(keys), rng.sample(free, len(set(keys)))))
    used.update(hosts.values())
    taken: set[tuple[Any, int]] = set()  # (source key, port): one source, distinct 5-tuples
    out = []
    for flow, key in zip(flows, keys):
        ip = f"{REPLAY_SRC_PREFIX}.{hosts[key] >> 8}.{hosts[key] & 0xFF}"
        sport = rng.randint(*EPHEMERAL_PORTS)
        while (key, sport) in taken:
            sport = rng.randint(*EPHEMERAL_PORTS)
        taken.add((key, sport))
        retvals = [bpf_ctl.prog_run("xdp_ids", pin, f)[0] for f in frames(flow, ip, sport)]
        out.append({"src_ip": ip, "sport": sport, "label": flow["label"], "retvals": retvals})
    return out
