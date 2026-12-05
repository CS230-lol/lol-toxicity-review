| Model | n | Context | UCA | Toxic F1 |
|---|---|---|---|---|
| kev-0.8b | 8974 | utterance only | 0.797 | 0.641 |
| kev-0.8b | 8974 | whole conversation | 0.583 | 0.480 |
| kev-0.8b | 8974 | 6 lines + speakers | 0.491 | 0.427 |
| kev-0.8b-jigsaw-toxicity | 8974 | utterance only | 0.797 | 0.696 |
| kev-0.8b-jigsaw-toxicity | 8974 | whole conversation | 0.617 | 0.541 |
| kev-0.8b-jigsaw-toxicity | 8974 | 6 lines + speakers | 0.588 | 0.511 |
| kev-4b | 7000 | utterance only | 0.811 | 0.704 |
| kev-4b | 7000 | whole conversation | 0.739 | 0.626 |
| kev-4b | 7000 | 6 lines + speakers | 0.721 | 0.611 |
| kev-4b-jigsaw-toxicity | 6000 | utterance only | 0.851 | 0.763 |
| kev-4b-jigsaw-toxicity | 6000 | whole conversation | 0.833 | 0.738 |
| kev-4b-jigsaw-toxicity | 6000 | 6 lines + speakers | 0.828 | 0.728 |

| Model | Comparison | n | ΔUCA [95% CI] | ΔToxic F1 [95% CI] |
|---|---|---|---|---|
| kev-0.8b | spk vs utterance only | 8974 | -0.306 [-0.318, -0.295] | -0.213 [-0.234, -0.192] |
| kev-0.8b | spk vs whole conversation | 8974 | -0.092 [-0.102, -0.082] | -0.052 [-0.066, -0.038] |
| kev-0.8b-jigsaw-toxicity | spk vs utterance only | 8974 | -0.209 [-0.220, -0.199] | -0.186 [-0.202, -0.168] |
| kev-0.8b-jigsaw-toxicity | spk vs whole conversation | 8974 | -0.029 [-0.040, -0.019] | -0.030 [-0.042, -0.018] |
| kev-4b | spk vs utterance only | 7000 | -0.091 [-0.100, -0.081] | -0.093 [-0.110, -0.076] |
| kev-4b | spk vs whole conversation | 7000 | -0.018 [-0.028, -0.009] | -0.015 [-0.030, +0.000] |
| kev-4b-jigsaw-toxicity | spk vs utterance only | 6000 | -0.023 [-0.030, -0.016] | -0.035 [-0.050, -0.020] |
| kev-4b-jigsaw-toxicity | spk vs whole conversation | 6000 | -0.005 [-0.012, +0.002] | -0.009 [-0.023, +0.005] |
