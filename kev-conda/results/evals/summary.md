### Toxic accuracy / toxic F1 (gold: the target's own toxic label)

| Model, field | CONDA | Jigsaw | GameTox | LoL |
|---|---|---|---|---|
| Kev-4B released, conda-q, toxic asked | 0.879 / 0.692 | 0.725 / 0.751 | 0.876 / 0.639 | 0.752 / 0.504 |
| Kev-4B released, conda-q, via E/I | 0.880 / 0.700 | 0.712 / 0.728 | 0.869 / 0.639 | 0.764 / 0.538 |
| Kev-4B (CONDA), conda-q, toxic asked | 0.947 / 0.855 | 0.738 / 0.664 | 0.892 / 0.639 | 0.717 / 0.315 |
| Kev-4B (CONDA), conda-q, via E/I | 0.947 / 0.855 | 0.743 / 0.680 | 0.893 / 0.644 | 0.718 / 0.315 |
| Kev-0.8B released, conda-q, toxic asked | 0.859 / 0.480 | 0.579 / 0.313 | 0.860 / 0.447 | 0.684 / 0.148 |
| Kev-0.8B released, conda-q, via E/I | 0.882 / 0.641 | 0.609 / 0.401 | 0.859 / 0.481 | 0.697 / 0.280 |
| Kev-0.8B (CONDA), conda-q, toxic asked | 0.940 / 0.835 | 0.739 / 0.683 | 0.884 / 0.594 | 0.711 / 0.284 |
| Kev-0.8B (CONDA), conda-q, via E/I | 0.940 / 0.836 | 0.755 / 0.709 | 0.881 / 0.584 | 0.709 / 0.278 |
| Kev-4B released, native-q, toxic asked |  | 0.740 / 0.730 | 0.859 / 0.660 | 0.728 / 0.434 |
| Kev-4B (CONDA), native-q, toxic asked |  | 0.766 / 0.725 | 0.898 / 0.689 | 0.709 / 0.286 |
| Kev-0.8B released, native-q, toxic asked |  | 0.631 / 0.634 | 0.834 / 0.506 | 0.684 / 0.317 |
| Kev-0.8B (CONDA), native-q, toxic asked |  | 0.689 / 0.678 | 0.878 / 0.569 | 0.701 / 0.324 |

### Precision / recall of the toxic answer (same gold)

| Model, field | CONDA | Jigsaw | GameTox | LoL |
|---|---|---|---|---|
| Kev-4B released, conda-q, toxic asked | P 0.695 / R 0.689 | P 0.686 / R 0.830 | P 0.719 / R 0.575 | P 0.764 / R 0.376 |
| Kev-4B released, conda-q, via E/I | P 0.686 / R 0.715 | P 0.690 / R 0.770 | P 0.671 / R 0.609 | P 0.777 / R 0.412 |
| Kev-4B (CONDA), conda-q, toxic asked | P 0.916 / R 0.802 | P 0.925 / R 0.518 | P 0.873 / R 0.504 | P 0.835 / R 0.194 |
| Kev-4B (CONDA), conda-q, via E/I | P 0.916 / R 0.802 | P 0.901 / R 0.546 | P 0.879 / R 0.509 | P 0.839 / R 0.194 |
| Kev-0.8B released, conda-q, toxic asked | P 0.879 / R 0.330 | P 0.850 / R 0.192 | P 0.894 / R 0.298 | P 0.758 / R 0.082 |
| Kev-0.8B released, conda-q, via E/I | P 0.801 / R 0.534 | P 0.856 / R 0.262 | P 0.807 / R 0.343 | P 0.682 / R 0.176 |
| Kev-0.8B (CONDA), conda-q, toxic asked | P 0.914 / R 0.769 | P 0.870 / R 0.562 | P 0.886 / R 0.446 | P 0.822 / R 0.172 |
| Kev-0.8B (CONDA), conda-q, via E/I | P 0.913 / R 0.770 | P 0.872 / R 0.598 | P 0.880 / R 0.437 | P 0.818 / R 0.168 |
| Kev-4B released, native-q, toxic asked |  | P 0.759 / R 0.704 | P 0.609 / R 0.720 | P 0.717 / R 0.311 |
| Kev-4B (CONDA), native-q, toxic asked |  | P 0.878 / R 0.618 | P 0.820 / R 0.595 | P 0.803 / R 0.174 |
| Kev-0.8B released, native-q, toxic asked |  | P 0.629 / R 0.640 | P 0.585 / R 0.445 | P 0.575 / R 0.219 |
| Kev-0.8B (CONDA), native-q, toxic asked |  | P 0.703 / R 0.654 | P 0.873 / R 0.422 | P 0.668 / R 0.214 |

### LoL against its second gold

| Model, field (LoL, gold = conda_class E or I) | acc / toxic F1 |
|---|---|
| Kev-4B released, conda-q, toxic question | 0.781 / 0.520 |
| Kev-4B released, conda-q, toxic from intent | 0.793 / 0.557 |
| Kev-4B released, native-q, toxic question | 0.757 / 0.444 |
| Kev-4B (CONDA), conda-q, toxic question | 0.757 / 0.342 |
| Kev-4B (CONDA), conda-q, toxic from intent | 0.757 / 0.340 |
| Kev-4B (CONDA), native-q, toxic question | 0.749 / 0.308 |
| Kev-0.8B released, conda-q, toxic question | 0.727 / 0.166 |
| Kev-0.8B released, conda-q, toxic from intent | 0.738 / 0.307 |
| Kev-0.8B released, native-q, toxic question | 0.713 / 0.315 |
| Kev-0.8B (CONDA), conda-q, toxic question | 0.750 / 0.309 |
| Kev-0.8B (CONDA), conda-q, toxic from intent | 0.751 / 0.308 |
| Kev-0.8B (CONDA), native-q, toxic question | 0.736 / 0.337 |

### CONDA test, Table 2 metrics (conda-full)

| Model | UCA | U-F1(E) | U-F1(I) | U-F1(A) | U-F1(O) | T-F1 | JSA |
|---|---|---|---|---|---|---|---|
| Kev-4B (CONDA) | 0.922 | 0.879 | 0.754 | 0.757 | 0.954 | 0.974 | 0.877 |
| Kev-0.8B (CONDA) | 0.915 | 0.856 | 0.737 | 0.752 | 0.950 | 0.952 | 0.838 |

### CONDA intent accuracy (the eval-path check: released Kev-4B should give about 0.811)

| Model | set | intent accuracy (= UCA) | intent macro F1 | missing |
|---|---|---|---|---|
| Kev-4B released | conda-conda-q | 0.810 | 0.640 | 0 |
| Kev-4B (CONDA) | conda-full | 0.922 | 0.836 | 0 |
| Kev-0.8B released | conda-conda-q | 0.797 | 0.589 | 0 |
| Kev-0.8B (CONDA) | conda-full | 0.915 | 0.824 | 0 |

### Fine-tune minus released, paired bootstrap (n=1000; * = 95% CI excludes 0)

| Set | fine-tune vs released | field | gold | accuracy diff [95% CI] | toxic F1 diff [95% CI] | units |
|---|---|---|---|---|---|---|
| conda (conda-full vs conda-conda-q) | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | +0.067 [+0.061, +0.073] * | +0.163 [+0.146, +0.179] * | 8974 items |
| conda (conda-full vs conda-conda-q) | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic_from_intent | toxic | +0.067 [+0.061, +0.073] * | +0.155 [+0.139, +0.170] * | 8974 items |
| jigsaw-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | +0.013 [-0.025, +0.051] | -0.087 [-0.129, -0.044] * | 1000 items |
| jigsaw-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic_from_intent | toxic | +0.031 [-0.003, +0.069] | -0.048 [-0.091, -0.006] * | 1000 items |
| jigsaw-native-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | +0.026 [-0.002, +0.056] | -0.005 [-0.038, +0.031] | 1000 items |
| gametox-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | +0.015 [+0.007, +0.024] * | -0.000 [-0.028, +0.028] | 5375 items |
| gametox-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic_from_intent | toxic | +0.024 [+0.016, +0.033] * | +0.006 [-0.020, +0.033] | 5375 items |
| gametox-native-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | +0.039 [+0.031, +0.048] * | +0.030 [+0.008, +0.052] * | 5375 items |
| lol-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | -0.035 [-0.053, -0.018] * | -0.189 [-0.236, -0.143] * | 300 clusters |
| lol-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic_intent | -0.024 [-0.040, -0.009] * | -0.178 [-0.226, -0.133] * | 300 clusters |
| lol-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic_from_intent | toxic | -0.046 [-0.062, -0.029] * | -0.223 [-0.264, -0.182] * | 300 clusters |
| lol-conda-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic_from_intent | toxic_intent | -0.036 [-0.052, -0.020] * | -0.217 [-0.258, -0.174] * | 300 clusters |
| lol-native-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic | -0.019 [-0.033, -0.004] * | -0.148 [-0.190, -0.106] * | 300 clusters |
| lol-native-q | kev4b-conda-v1 vs jaredpalmer/kev-4b | toxic | toxic_intent | -0.009 [-0.023, +0.005] | -0.135 [-0.179, -0.092] * | 300 clusters |
| conda (conda-full vs conda-conda-q) | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.081 [+0.075, +0.088] * | +0.355 [+0.332, +0.380] * | 8974 items |
| conda (conda-full vs conda-conda-q) | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic_from_intent | toxic | +0.058 [+0.052, +0.064] * | +0.195 [+0.177, +0.214] * | 8974 items |
| jigsaw-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.160 [+0.133, +0.188] * | +0.370 [+0.320, +0.421] * | 1000 items |
| jigsaw-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic_from_intent | toxic | +0.146 [+0.118, +0.174] * | +0.308 [+0.258, +0.354] * | 1000 items |
| jigsaw-native-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.058 [+0.030, +0.084] * | +0.043 [+0.013, +0.072] * | 1000 items |
| gametox-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.024 [+0.019, +0.030] * | +0.147 [+0.122, +0.173] * | 5375 items |
| gametox-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic_from_intent | toxic | +0.022 [+0.016, +0.028] * | +0.102 [+0.078, +0.126] * | 5375 items |
| gametox-native-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.044 [+0.036, +0.052] * | +0.063 [+0.035, +0.094] * | 5375 items |
| lol-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.026 [+0.017, +0.036] * | +0.136 [+0.101, +0.176] * | 300 clusters |
| lol-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic_intent | +0.023 [+0.014, +0.034] * | +0.143 [+0.105, +0.189] * | 300 clusters |
| lol-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic_from_intent | toxic | +0.012 [+0.003, +0.023] * | -0.002 [-0.032, +0.031] | 300 clusters |
| lol-conda-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic_from_intent | toxic_intent | +0.013 [+0.003, +0.023] * | +0.001 [-0.032, +0.039] | 300 clusters |
| lol-native-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic | +0.017 [+0.006, +0.027] * | +0.006 [-0.024, +0.038] | 300 clusters |
| lol-native-q | kev08b-conda-v1 vs jaredpalmer/kev-0.8b | toxic | toxic_intent | +0.023 [+0.011, +0.035] * | +0.022 [-0.014, +0.057] | 300 clusters |
