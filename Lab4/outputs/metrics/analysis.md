# Analysis tables

Deployed depths: DT 6, XGB 4.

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
| all10 | DT | 0.999062 | 4 | 32 | 0.00028 |
| all10 | XGB | 0.998906 | 11 | 31 | 0.000771 |
| size_count [0-4,9] | DT | 0.998775 | 10 | 37 | 0.000701 |
| size_count [0-4,9] | XGB | 0.998697 | 12 | 38 | 0.000841 |
| no_size [0,5-8] | DT | 0.950181 | 1839 | 158 | 0.128953 |
| no_size [0,5-8] | XGB | 0.956524 | 1403 | 314 | 0.09838 |
| iat_only [5-8] | DT | 0.915318 | 1606 | 1643 | 0.112615 |
| iat_only [5-8] | XGB | 0.937898 | 2236 | 271 | 0.156791 |

## Split-seed variance (test)

| seed | DT F1 | DT FPR | XGB F1 | XGB FPR |
|---|---|---|---|---|
| 1 | 0.998645 | 0.000701 | 0.998723 | 0.000631 |
| 7 | 0.999166 | 0.00021 | 0.999114 | 0.000281 |
| 42 | 0.998906 | 0.000421 | 0.998723 | 0.000771 |
| 123 | 0.999245 | 0.000351 | 0.999088 | 0.000842 |
| 2026 | 0.999192 | 0.000421 | 0.999166 | 0.000421 |
| mean | 0.999031 | 0.000421 | 0.998963 | 0.000589 |
| std | 0.000252 | 0.000179 | 0.000221 | 0.000236 |

## Test rows with an exact duplicate in train

| features | overall | BENIGN | DDoS |
|---|---|---|---|
| all10 | 0.345127 | 0.585092 | 0.16691 |
| size_count | 0.960165 | 0.906598 | 0.999948 |

## Kernel-model detection by subgroup (DDoS rows: share detected; BENIGN rows: share falsely flagged)

| group | n | DT | XGB | ALL |
|---|---|---|---|---|
| DDoS max=20 | 12114 | 1.0 | 1.0 | 1.0 |
| DDoS max=6 | 7088 | 0.995485 | 0.995626 | 0.995344 |
| BENIGN max=6 | 3397 | 0.001178 | 0.002944 | 0.001178 |
| BENIGN | 14261 | 0.00028 | 0.000771 | 0.00028 |

DDoS test rows by Fwd Packet Length Max

| Fwd Packet Length Max | rows |
|---|---|
| 6 | 7088 |
| 20 | 12114 |

## Operating point

| model | FPR | false blocks / hour |
|---|---|---|
| DT | 0.00028 | 1.985835 |
| XGB | 0.000771 | 5.461048 |
| ALL | 0.00028 | 1.985835 |

False blocks per hour = FPR x 118 flows/min x 60; this assumes the live benign traffic follows the dataset's benign distribution.

## Deployed-depth DT

```
|--- Fwd Packet Length Max <= 21.00
|   |--- Total Length of Fwd Packets <= 19.00
|   |   |--- Total Length of Fwd Packets <= 16.00
|   |   |   |--- Fwd IAT Min <= 3167621.00
|   |   |   |   |--- Total Length of Fwd Packets <= 9.50
|   |   |   |   |   |--- Fwd Packet Length Mean <= 4.75
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd Packet Length Mean >  4.75
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |--- Total Length of Fwd Packets >  9.50
|   |   |   |   |   |--- Fwd IAT Max <= 8183662.00
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd IAT Max >  8183662.00
|   |   |   |   |   |   |--- class: 1
|   |   |   |--- Fwd IAT Min >  3167621.00
|   |   |   |   |--- Fwd IAT Mean <= 4215956.25
|   |   |   |   |   |--- Fwd Packet Length Mean <= 3.00
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd Packet Length Mean >  3.00
|   |   |   |   |   |   |--- class: 1
|   |   |   |   |--- Fwd IAT Mean >  4215956.25
|   |   |   |   |   |--- Fwd Packet Length Mean <= 1.50
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd Packet Length Mean >  1.50
|   |   |   |   |   |   |--- class: 0
|   |   |--- Total Length of Fwd Packets >  16.00
|   |   |   |--- Fwd IAT Total <= 1104214.00
|   |   |   |   |--- Fwd IAT Total <= 7.00
|   |   |   |   |   |--- Fwd IAT Mean <= 2.75
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd IAT Mean >  2.75
|   |   |   |   |   |   |--- class: 1
|   |   |   |   |--- Fwd IAT Total >  7.00
|   |   |   |   |   |--- Fwd IAT Min <= 289.50
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd IAT Min >  289.50
|   |   |   |   |   |   |--- class: 0
|   |   |   |--- Fwd IAT Total >  1104214.00
|   |   |   |   |--- Fwd IAT Min <= 121697.50
|   |   |   |   |   |--- Fwd IAT Min <= 117.50
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd IAT Min >  117.50
|   |   |   |   |   |   |--- class: 1
|   |   |   |   |--- Fwd IAT Min >  121697.50
|   |   |   |   |   |--- class: 0
|   |--- Total Length of Fwd Packets >  19.00
|   |   |--- Total Fwd Packets <= 9.50
|   |   |   |--- Fwd IAT Min <= 232249.00
|   |   |   |   |--- Fwd IAT Total <= 188.50
|   |   |   |   |   |--- Fwd IAT Mean <= 1.83
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |   |--- Fwd IAT Mean >  1.83
|   |   |   |   |   |   |--- class: 0
|   |   |   |   |--- Fwd IAT Total >  188.50
|   |   |   |   |   |--- Total Length of Fwd Packets <= 25.00
|   |   |   |   |   |   |--- class: 1
|   |   |   |   |   |--- Total Length of Fwd Packets >  25.00
|   |   |   |   |   |   |--- class: 1
|   |   |   |--- Fwd IAT Min >  232249.00
|   |   |   |   |--- Fwd Packet Length Mean <= 8.00
|   |   |   |   |   |--- class: 0
|   |   |   |   |--- Fwd Packet Length Mean >  8.00
|   |   |   |   |   |--- class: 1
|   |   |--- Total Fwd Packets >  9.50
|   |   |   |--- Fwd Packet Length Max <= 19.00
|   |   |   |   |--- class: 0
|   |   |   |--- Fwd Packet Length Max >  19.00
|   |   |   |   |--- class: 1
|--- Fwd Packet Length Max >  21.00
|   |--- class: 0
```
