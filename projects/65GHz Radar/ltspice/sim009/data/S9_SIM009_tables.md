### S9-0 regression (SUPV 0)
| Run | NR_MIN V | TNR_FALL (0.65 V) ms | FB_B2_S min V | OK low us |
|---|---|---|---|---|
| S90_S0_Ktyp_KS10_TDG4_J000_SIM009 | 3.3000 | - | 0.992074609 | 0.00 |
| S90_S0_Ktyp_KS10_TDG4_J004_SIM009 | 3.3000 | - | 0.992091596 | 0.00 |
| S90_S0_Ktyp_KS1_TDG4_J004_SIM009 | 0.0033 | 0.540 | 0.959015846 | 24.55 |

### S9-1a KS 1, 64 corners, Kimm, TDG 4u, 1.5 ms
| Variant | Corner | n | failed | NRESET asserted (count) | NR_MIN worst V | PMIC_PGOOD asserted (count) | TPG_FALL min-max ms | PG low in window max ms |
|---|---|---|---|---|---|---|---|---|
| S1 | Kimm | 64 | 0 | 0 | 3.2997 | 61 | 0.539-0.548 | 0.961 |
| S2 | Kimm | 64 | 0 | 0 | 3.2997 | 61 | 0.539-0.548 | 0.961 |
| S3 | Kimm | 64 | 0 | 0 | 3.2997 | 61 | 0.539-0.548 | 0.961 |

### S9-1d KS 10, 8 worst corners, Kimm
| Variant | Corner | n | failed | NRESET asserted (count) | NR_MIN worst V | PMIC_PGOOD asserted (count) | TPG_FALL min-max ms | PG low in window max ms |
|---|---|---|---|---|---|---|---|---|
| S1 | Kimm | 8 | 0 | 0 | 3.3000 | 0 | 0.000-0.000 | 0.000 |
| S2 | Kimm | 8 | 0 | 0 | 3.3000 | 0 | 0.000-0.000 | 0.000 |
| S3 | Kimm | 8 | 0 | 0 | 3.3000 | 0 | 0.000-0.000 | 0.000 |

### S9-1e KS 1, 8 worst corners, Ktyp / Kslow
| Variant | Corner | n | failed | NRESET asserted (count) | NR_MIN worst V | PMIC_PGOOD asserted (count) | TPG_FALL min-max ms | PG low in window max ms |
|---|---|---|---|---|---|---|---|---|
| S1 | Kslow | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |
| S1 | Ktyp | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |
| S2 | Kslow | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |
| S2 | Ktyp | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |
| S3 | Kslow | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |
| S3 | Ktyp | 8 | 0 | 0 | 3.2997 | 8 | 0.539-0.540 | 0.961 |

### S9-1b S1 to 30 ms (PMIC_PGOOD low time vs tCTS2 min 24.7 ms)
| Run | NR_MIN V | PG asserted at ms | PG re-release ms | PG low duration ms | margin to 24.7 ms | n PG falls |
|---|---|---|---|---|---|---|
| S91b_S1_Kimm_KS1_TDG4_J000_SIM009 | 3.2997 | 0.539 | 11.558 | 11.018 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J004_SIM009 | 3.2997 | 0.539 | 11.559 | 11.020 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J006_SIM009 | 3.2997 | 0.540 | 11.559 | 11.018 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J020_SIM009 | 3.2997 | 0.539 | 11.558 | 11.019 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J036_SIM009 | 3.2997 | 0.540 | 11.557 | 11.018 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J064_SIM009 | 3.2997 | 0.540 | 11.557 | 11.018 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J068_SIM009 | 3.2997 | 0.539 | 11.558 | 11.019 | 13.68 | - |
| S91b_S1_Kimm_KS1_TDG4_J084_SIM009 | 3.2997 | 0.540 | 11.558 | 11.018 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J000_SIM009 | 3.2997 | 0.539 | 11.558 | 11.018 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J004_SIM009 | 3.2997 | 0.539 | 11.559 | 11.020 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J006_SIM009 | 3.2997 | 0.540 | 11.559 | 11.018 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J020_SIM009 | 3.2997 | 0.539 | 11.558 | 11.019 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J036_SIM009 | 3.2997 | 0.540 | 11.557 | 11.018 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J064_SIM009 | 3.2997 | 0.540 | 11.557 | 11.018 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J068_SIM009 | 3.2997 | 0.539 | 11.558 | 11.019 | 13.68 | - |
| S91b_S1_Ktyp_KS1_TDG4_J084_SIM009 | 3.2997 | 0.540 | 11.558 | 11.018 | 13.68 | - |

### S9-1c S1 to 30 ms, Buck2 UV -29 mV override (Kimm)
| Run | NR_MIN V | PG asserted at ms | PG re-release ms | PG low duration ms | margin to 24.7 ms | n PG falls |
|---|---|---|---|---|---|---|
| S91c_S1_Kimm_KS1_TDG4_J000_UV29_SIM009 | 3.2997 | 0.517 | 11.562 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J004_UV29_SIM009 | 3.2997 | 0.518 | 11.563 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J006_UV29_SIM009 | 3.2997 | 0.518 | 11.563 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J020_UV29_SIM009 | 3.2997 | 0.517 | 11.562 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J036_UV29_SIM009 | 3.2997 | 0.517 | 11.562 | 11.045 | 13.65 | - |
| S91c_S1_Kimm_KS1_TDG4_J064_UV29_SIM009 | 3.2997 | 0.517 | 11.562 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J068_UV29_SIM009 | 3.2997 | 0.518 | 11.563 | 11.045 | 13.66 | - |
| S91c_S1_Kimm_KS1_TDG4_J084_UV29_SIM009 | 3.2997 | 0.517 | 11.562 | 11.045 | 13.66 | - |

### S9-2 start-up (max C, SINIT 0, TL 95m)
| Run | failed | last rail in window ms | NRESET release ms | margin ms | V10 before release max V | V10/V12/V18/V33 at release V | NRESET 2nd rise (chatter) ms | NR min 95-110 ms V | PG release ms |
|---|---|---|---|---|---|---|---|---|---|

### S9-3 sustained rail faults (FT 1 ms, FTR 81 ms)
| Fault | Variant | Corner | asserts | detection (TNR_FALL - FT) ms | release (TNR_RISE - FTR) ms | rail at assert V | NR low total ms | note |
|---|---|---|---|---|---|---|---|---|
| 1V0 | S0 | Kslow | yes | 0.016 | 11.654 | 0.9041 | 91.64 | NR_MIN 0.003 |
| 1V0 | S1 | Kslow | yes | 61.613 | 69.647 | 0.8994 | 88.04 | NR_MIN 0.020 |
| 1V0 | S2 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V0 | S3G18 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V0 | S3 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V2 | S0 | Kslow | yes | 0.013 | 11.652 | 1.0734 | 91.64 | NR_MIN 0.003 |
| 1V2 | S1 | Kslow | yes | 61.611 | 69.645 | 1.0799 | 88.04 | NR_MIN 0.020 |
| 1V2 | S2 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V2 | S3G18 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V2 | S3 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V8b | S0 | Kslow | yes | 0.014 | 11.653 | 1.6760 | 91.64 | NR_MIN 0.003 |
| 1V8b | S1 | Kslow | yes | 61.611 | 69.646 | 1.6715 | 88.04 | NR_MIN 0.020 |
| 1V8b | S2 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V8b | S3G18 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 1V8b | S3 | Kslow | no | - | - | - | 0.00 | NR_MIN 3.300 |
| 3V3 | S0 | Kslow | yes | 0.010 | 11.654 | 2.7888 | 91.64 | NR_MIN 0.003 |
| 3V3 | S1 | Kslow | yes | 2.087 | 69.647 | 2.8050 | 147.57 | NR_MIN 0.008 |
| 3V3 | S2 | Kslow | yes | 2.087 | 58.454 | 2.8050 | 136.37 | NR_MIN 0.017 |

### S9-4 3.3 V brown-out
| Case | Variant | Corner | asserts | assert at ms | V33 at assert V | released at ms | NR low total ms | V33 min V |
|---|---|---|---|---|---|---|---|---|
| a | S1 | Kimm | yes | 7.177 | 2.9942 | NOT RELEASED | 142.83 | 2.8050 |
| a | S1 | Krel | yes | 8.414 | 2.9330 | NOT RELEASED | 141.59 | 2.8050 |
| a | S1 | Ktyp | yes | 9.780 | 2.8654 | NOT RELEASED | 140.23 | 2.8050 |
| a | S2 | Kimm | yes | 7.177 | 2.9942 | 65.095 | 57.92 | 2.8050 |
| a | S2 | Krel | yes | 8.414 | 2.9330 | 98.302 | 89.89 | 2.8050 |
| a | S2 | Ktyp | yes | 9.780 | 2.8654 | 79.447 | 69.67 | 2.8050 |
| b | S1 | Kimm | yes | 7.177 | 2.9942 | NOT RELEASED | 142.83 | 2.8050 |
| b | S1 | Krel | yes | 8.414 | 2.9330 | NOT RELEASED | 141.59 | 2.8050 |
| b | S2 | Kimm | yes | 7.177 | 2.9942 | 63.034 | 55.86 | 2.8050 |
| b | S2 | Krel | yes | 8.414 | 2.9330 | 96.241 | 87.83 | 2.8050 |
| c | S1 | Ktyp | yes | 1.149 | 2.6399 | 46.065 | 44.92 | 2.6141 |
| c | S2 | Ktyp | yes | 1.149 | 2.6399 | 46.065 | 44.92 | 2.6141 |
| d | S1 | Kimm | no | - | 0.0000 | - | 0.00 | 3.0599 |
| d | S2 | Kimm | no | - | 0.0000 | - | 0.00 | 3.0599 |

### S9-5 harness / S9-6 MR
- S95_harness_S1_Kimm_P19p2m_SIM009: nr_min=3.3, s2_max=0.489822 (none: no assertion)
- S95_harness_S1_Kimm_P55m_SIM009: nr_min=3.3, s2_max=0.489821 (none: no assertion)
- S95_harness_S1_Ktyp_P19p2m_SIM009: nr_min=3.3, s2_max=0.326979 (none: no assertion)
- S95_harness_S1_Ktyp_P55m_SIM009: nr_min=3.3, s2_max=0.32685 (none: no assertion)
- S96_MR_S0_Ktyp_SIM009: nr_min=0.0326733, tnr_fall=0.001017, trec=0.101636, nr_at_100=0.0326733
- S96_MR_S1_Ktyp_SIM009: nr_min=0.0326733, tnr_fall=0.001017, trec=0.101636, nr_at_100=0.0326733
- S96_MR_S2_Ktyp_SIM009: nr_min=0.0326733, tnr_fall=0.001017, trec=0.101636, nr_at_100=0.0326733
- S96_MR_S3_Ktyp_SIM009: nr_min=0.0326733, tnr_fall=0.001017, trec=0.101636, nr_at_100=0.0326733
