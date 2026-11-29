# Analysis tables

Deployed depths: DT 3, XGB 4.

## DT by depth

| depth | val F1 | test F1 | FP | FN | FPR | nodes |
|---|---|---|---|---|---|---|
| 1 | 0.901312 | 0.902562 | 4146 | 0 | 0.290723 | 3 |
| 2 | 0.998489 | 0.998411 | 23 | 38 | 0.001613 | 5 |
| 3 | 0.998671 | 0.998619 | 15 | 38 | 0.001052 | 9 |
| 4 | 0.999036 | 0.998932 | 10 | 31 | 0.000701 | 17 |
| 6 | 0.999036 | 0.999062 | 4 | 32 | 0.00028 | 47 |
| 8 | 0.99914 | 0.999088 | 5 | 30 | 0.000351 | 81 |
| 10 | 0.999062 | 0.999114 | 5 | 29 | 0.000351 | 129 |

## Feature ablation (test)

| features | model | F1 | FP | FN | FPR |
|---|---|---|---|---|---|
| all10 | DT | 0.998619 | 15 | 38 | 0.001052 |
| all10 | XGB | 0.998906 | 11 | 31 | 0.000771 |
| size_count [0-4,9] | DT | 0.998671 | 12 | 39 | 0.000841 |
| size_count [0-4,9] | XGB | 0.998697 | 12 | 38 | 0.000841 |
| no_size [0,5-8] | DT | 0.9162 | 3444 | 58 | 0.241498 |
| no_size [0,5-8] | XGB | 0.956524 | 1403 | 314 | 0.09838 |
| iat_only [5-8] | DT | 0.903355 | 3861 | 204 | 0.270738 |
| iat_only [5-8] | XGB | 0.937898 | 2236 | 271 | 0.156791 |

## Split-seed variance (test)

| seed | DT F1 | DT FPR | XGB F1 | XGB FPR |
|---|---|---|---|---|
| 1 | 0.998332 | 0.001052 | 0.998723 | 0.000631 |
| 7 | 0.998749 | 0.000842 | 0.999114 | 0.000281 |
| 42 | 0.998332 | 0.001122 | 0.998723 | 0.000771 |
| 123 | 0.99888 | 0.000982 | 0.999088 | 0.000842 |
| 2026 | 0.998749 | 0.000842 | 0.999166 | 0.000421 |
| mean | 0.998609 | 0.000968 | 0.998963 | 0.000589 |
| std | 0.000258 | 0.000125 | 0.000221 | 0.000236 |

## Test rows with an exact duplicate in train

| features | overall | BENIGN | DDoS |
|---|---|---|---|
| all10 | 0.345127 | 0.585092 | 0.16691 |
| size_count | 0.960165 | 0.906598 | 0.999948 |

## Kernel-model detection by subgroup (DDoS rows: share detected; BENIGN rows: share falsely flagged)

| group | n | DT | XGB | ALL |
|---|---|---|---|---|
| DDoS max=20 | 12114 | 1.0 | 1.0 | 1.0 |
| DDoS max=6 | 7088 | 0.994639 | 0.995626 | 0.994639 |
| BENIGN max=6 | 3397 | 0.003533 | 0.002944 | 0.002649 |
| BENIGN | 14261 | 0.001052 | 0.000771 | 0.000701 |

DDoS test rows by Fwd Packet Length Max

| Fwd Packet Length Max | rows |
|---|---|
| 6 | 7088 |
| 20 | 12114 |

## Test rows without a train duplicate (deployed integer model)

n = 21914 rows (15997 DDoS).

| model | F1 | FP | FN | FPR |
|---|---|---|---|---|
| DT | 0.998968 | 13 | 20 | 0.002197 |
| XGB | 0.999312 | 9 | 13 | 0.001521 |
| ALL | 0.999125 | 8 | 20 | 0.001352 |

## PR-AUC (float models, test)

| model | PR-AUC |
|---|---|
| DT | 0.998996 |
| XGB | 0.999718 |

## Packets passed before a replayed source was blocked

| source | packets passed |
|---|---|
| 10.99.132.240 | 6 |
| 10.99.159.149 | 16 |
| 10.99.156.218 | 11 |

Median 11, max 16 (ground truth of the committed live replay; outputs/realtime/20261129-050425_ext0_ALL_replay.json).

## Operating point

| model | FPR | false flow drops / hour |
|---|---|---|
| DT | 0.001052 | 7.446883 |
| XGB | 0.000771 | 5.461048 |
| ALL | 0.000701 | 4.964589 |

False flow drops per hour = FPR x 118 flows/min x 60; this assumes the live benign traffic follows the dataset's benign distribution. A Malicious verdict drops only its own 5-tuple; a source block needs block_after false positives from one source within the escalation window.

## Pure-Python evaluator

Median of 5 passes over the first 2000 test rows: 4.62398 us per classification (kmodel.dt_verdict and kmodel.xgb_margin), to compare with the kernel timings in outputs/kernel/timing_stats.json (ns).

## Deployed-depth DT

```
|--- Fwd Packet Length Max <= 21.00
|   |--- Total Length of Fwd Packets <= 19.00
|   |   |--- Total Length of Fwd Packets <= 16.00
|   |   |   |--- class: 0
|   |   |--- Total Length of Fwd Packets >  16.00
|   |   |   |--- class: 0
|   |--- Total Length of Fwd Packets >  19.00
|   |   |--- Fwd IAT Min <= 232249.00
|   |   |   |--- class: 1
|   |   |--- Fwd IAT Min >  232249.00
|   |   |   |--- class: 0
|--- Fwd Packet Length Max >  21.00
|   |--- class: 0
```
