/* Lab 4 shared definitions (CLAUDE.md 5.3). script/common.py mirrors these values;
 * tests/test_consistency.py parses this file and compares them. */
#ifndef LAB4_COMMON_H
#define LAB4_COMMON_H

#include <linux/types.h>

#define N_FEATURES        10
#define MAX_NODES         8192
#define MAX_TREES         64   /* roots[0] = DT, roots[1..n] = XGB trees */
#define MAX_TREE_DEPTH    10   /* walk bound = MAX_TREE_DEPTH + 1 steps */
#define LEAF_SHIFT        16
#define CLASSIFY_MIN_PKTS 8
#define MAX_FLOWS         65536
#define MAX_BLOCKED       65536
#define N_TEST_VECS       1024
#define ETH_MIN_FRAME     60 /* Ethernet minimum frame without FCS (ETH_ZLEN) */
#define NANO_TOKENS       1000000000ULL /* one packet = 1e9 nano-tokens (RV-16) */

enum ids_mode { MODE_OFF = 0, MODE_DT = 1, MODE_XGB = 2, MODE_ALL = 3 };
enum ids_verdict { V_NORMAL = 0, V_MALICIOUS = 1, V_NONE = 255 };
enum ids_stat {
	ST_PKTS = 0,
	ST_PASS,
	ST_DROP,
	ST_FLOWS_CLASSIFIED,
	ST_FLOWS_MALICIOUS,
	ST_BLOCKS_ADDED,
	ST_NOT_TRACKED,
	ST_RATE_LIMITED,
	N_STATS
};

/* 24 B; feature < 0 marks a leaf. */
struct tree_node {
	__s64 threshold;
	__s32 feature;
	__u32 left;
	__u32 right;
	__s32 leaf;
};

/* 48 B. block_ns: how long a Malicious 5-tuple (and a blocked source) stays dropped.
 * escalate_ns / block_after: a source is blocked once block_after Malicious flows were seen
 * within one escalate_ns window (RV-14; block_after 0 is treated as 1).
 * rate_pps / burst: stage-0 per-source token bucket (RV-16): refill rate in packets per second
 * and bucket size in packets; rate_pps 0 disables the limiter, burst 0 is treated as 1. */
struct ids_config {
	__u32 mode;
	__u32 n_xgb_trees;
	__s64 xgb_base_margin;
	__u64 block_ns;
	__u64 escalate_ns;
	__u32 block_after;
	__u32 rate_pps;
	__u32 burst;
	__u32 pad;
};

/* 16 B; saddr/daddr in network order, ports in host order. */
struct flow_key {
	__u32 saddr;
	__u32 daddr;
	__u16 sport;
	__u16 dport;
	__u8 proto;
	__u8 pad[3];
};

/* classified_ns 0 = not yet classified. */
struct flow_state {
	__u64 first_ns, last_ns, pkts, bytes, len_max, len_min, iat_max_ns, iat_min_ns,
		act_data_pkts, classified_ns;
	__s64 xgb_margin;
	__u32 dt_verdict, xgb_verdict, verdict, tcp_flags;
};

/* 40 B; last verdicts of a flow, kept after flows[key] is deleted at FIN/RST (RV-11).
 * classified_ns 0 never appears: entries exist only once a classification ran. */
struct flow_result {
	__u64 classified_ns, pkts;
	__s64 xgb_margin;
	__u32 dt_verdict, xgb_verdict, verdict, pad;
};

/* 16 B; Malicious flows seen from one source in the current escalation window (RV-14). */
struct src_score {
	__u64 window_start_ns;
	__u32 count;
	__u32 pad;
};

/* 16 B; token bucket of one source (RV-16). tokens are in nano-tokens: one packet costs
 * NANO_TOKENS, so the refill (elapsed ns * rate_pps) needs no division. */
struct rate_state {
	__u64 last_ns;
	__u64 tokens;
};

struct test_vec {
	__s64 x[N_FEATURES];
};

struct test_result {
	__s64 xgb_margin;
	__u32 dt_verdict;
	__u32 xgb_verdict;
};

#endif /* LAB4_COMMON_H */
