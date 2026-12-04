# EM_003 - Graded RX6/TX4 columns with 2-section feeds (rev 0.4 candidate, CD_004 / ANT-1)

| Item | Value |
|---|---|
| Simulator | openEMS v0.37.0-87-gccb4472 (Python API, `~/opt/openEMS/venv/bin/python`, MPLBACKEND=Agg) |
| Mesh (nominal) | same as EM_002: 4 substrate cells (0.0255 mm), 0.02 mm feeds/lines, 0.05 mm patch edges, <= 0.083 mm board, <= 0.2 mm air, ratio <= 1.5. RX6 5.57 M cells (191x540x54), min cell 0.0076 mm; TX4 4.49 M |
| Mesh x1.5 (EM_003-f) | 6 substrate cells, 0.0133/0.033/0.055/0.133 mm; 12.15 M cells (229x769x69) |
| End criterion | -50 dB, **reached in all 10 runs** (-50.1 to -52.1 dB; 499-739 recorded port samples) |
| Boundaries / port | PML_8 on 6 sides, MSL port at 50 ohm GCPW, NF2FF box with -y face open (as EM_002); PEC metal |
| Scripts / data | `em003_feed.py` (em002_stagger + section 2, `--scale`), `em003_summary.py`, `em003_queue.txt`; `results/em003_*`, `results/em003_summary.txt`, `plots/em003_*`, `plots/em003_S11_overlay.png`, `logs/e3_*.log` |

Feeds: RX S1 0.086x1.379 + S2 0.304x0.319 mm; TX S1 0.292x1.154 + S2 0.085x1.376 mm. Limits: Mode N S11 <= -4 dB over 60.25-63.48 GHz; Mode F <= -10 dB over 61.55-62.61; fallback band 60.75-63.32 (<= -4).

## S11 (worst in band, dB)
| ID | Case | 60.25/61.55/62.0/62.61/63.48 | Mode N | Mode F | Fallback | -10 dB band |
|---|---|---|---|---|---|---|
| a | RX6 nominal | -4.7/-12.8/-21.0/-15.7/-11.3 | **-4.66 PASS** | **-12.80 PASS** | -6.40 PASS | 61.33-65.5 |
| b | TX4 nominal | -4.4/-11.9/-21.7/-11.5/-5.6 | **-4.43 PASS** | **-11.64 PASS** | -5.89 PASS | 61.40-62.73 |
| c | RX6, 75 um/1.347 line | | -3.94 FAIL | -10.00 FAIL (0.00 margin) | -4.88 PASS | 61.58-62.90 |
| c | TX4, 75 um/1.347 line | | -4.41 PASS | -9.79 FAIL | -5.75 PASS | 61.60-63.00 |
| e | RX6 h 0.0847 | | -3.55 FAIL | -7.09 FAIL | -4.41 PASS | 61.93-65.28 |
| e | RX6 h 0.1193 | | -6.29 PASS | -16.49 PASS | -9.44 PASS | 60.83-63.80 |
| e | TX4 h 0.0847 | | -2.54 FAIL | -6.58 FAIL | -3.34 FAIL | 61.90-62.98 |
| e | TX4 h 0.1193 | | -5.52 PASS | -9.16 FAIL | -5.95 PASS | 60.73-62.48 |
| **f** | **RX6 mesh x1.5** | -3.1/-6.2/-8.7/-16.3/-16.2 | **-3.08 FAIL** | **-6.22 FAIL** | -3.88 FAIL | 62.18 to >66 |
| ctl | RX6 + old QWT, same script | -3.9/-10.5/-22.3/-12.9/-6.8 | -3.93 FAIL | -10.47 PASS | -4.89 | 61.53-62.83 (reproduces EM_002 lin2c exactly) |

The nominal-mesh EM result improves on the circuit model at the low edge (RX -4.7 vs predicted -6.1; TX -4.4 vs -5.1) but passes Mode N only by 0.4-0.7 dB.

## Gain / pattern (nominal, G = D x eff, open box)
| Case | G 60.5/62.0/63.5 dBi | G_max 60-64 (sampled) | El peak 60.0/60.5/62.4/63.5/64.0 deg | Squint 61.62-63.40 | El SLL 60.0/62.4/63.5/64.0 dB |
|---|---|---|---|---|---|
| a RX6 | 12.76/13.53/13.06 | 13.53 | +1/+2/+8/+12/+14 | **+4..+12 FAIL** | -10.2/-9.2/-5.4/-6.1 |
| b TX4 | 11.60/12.29/11.13 | **12.29 FAIL (>12.2 by 0.09)** | -1/0/+3/+7/+10 | **+1..+6 FAIL (1 deg)** | -14.1/-14.3/-14.9/-6.1 |
| c RX6 75 um | | 13.65 | | +0..+4 PASS | |
| c TX4 75 um | | 12.33 (FAIL) | | +0..+3 PASS | |
| ctl RX6 QWT | 13.58 max | | | +0..+4 | |
RX gain at 62.0 GHz 13.53 vs EM_002 13.5: **PASS** (within 0.5 dB). Broadside gain RX at 63.5 GHz drops to 0.5 dBi (beam at +12 deg; EM_002 lin2c 12.2 dBi).

## EM_003-f mesh convergence (RX6): FAIL
The S11 minimum moves 62.10 to 62.975 GHz (**+0.875 GHz, +1.4 %**; limit 0.5 %), and the -10 dB low edge moves 61.33 to 62.18 GHz. Converged-mesh estimate: at the nominal dimensions the response sits ~0.85 GHz high, and both Mode N and Mode F fail. **Absolute correction: lengthen all patch L by about +22 um** (df/dL -40 GHz/mm), more than the +15-20 um EM_002 estimate. The feed sections probably need retuning too, because the patch impedance also moves. Gain changes by +0.1 dB.

## Findings
1. **Nominal mesh: both feeds PASS Mode N and Mode F** (RX -4.66/-12.80, TX -4.43/-11.64 dB). The margins are small (0.4-0.7 dB Mode N).
2. **Mesh x1.5: RX FAILS both bands** (-3.08/-6.22 dB), including the fallback band (-3.88). The nominal pass is not converged evidence.
3. **The 2-section RX feed creates a beam-squint failure** (+4..+12 deg vs +0..+4 with the QWT in the same script and mesh; control run `ctl`). With the 75 um line the squint is +0..+4 deg. Likely cause [E]: radiation or phase loading from the long 86-ohm S1 line and the 0.30 mm S2 step next to patch 1. TX squint +1..+6 deg is a marginal fail.
4. **TX G_max 12.29 dBi > 12.2 dBi limit** (by 0.09 dB): redo C-12 back-off (16 dB budget assumed 12.2).
5. ANT-FAB-1 (75 um line, -c): restores the squint but loses Mode N on RX (-3.94) and Mode F on both (-10.00 / -9.79).
6. Tolerance (h -17 %): both columns fail Mode N and Mode F. h +17 %: RX passes all; TX fails Mode F (-9.16).
7. EM_003-d (S1/S2 tuning sweep) was **not run**: the nominal mesh passed, and tuning in an unconverged mesh is not meaningful given finding 2. Retune in the 1.5x mesh (about 55 min per RX run).

## Limits
PEC metal (no rough Cu); open-box efficiency; idealised GCPW port (no BGA transition, ANT-PORT 50 ohm [U]); no radome or solder mask; mesh not converged (finding 2); G_max is sampled at 11 frequencies. A passing EM simulation is not a measurement (CPN1 VNA coupon required).
