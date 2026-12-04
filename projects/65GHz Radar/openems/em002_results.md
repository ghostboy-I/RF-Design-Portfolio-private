# EM_002 - Stagger-tuned series-fed columns (Option D, RES_003)

**Status: rev 0.3 pre-G3 exploratory.** These results are not G4 evidence. They inherit every EM_001 limitation: idealised PEC model, open-box efficiency (L-2), semi-infinite feed side (L-3), and **mesh not converged (EM-2c: about +0.5 to +0.8 GHz absolute uncertainty)**. Relative comparisons (baseline vs variant, same mesh) are the meaningful output.

| Item | Value |
|---|---|
| Simulator | openEMS v0.37.0-87-gccb4472 (0.37.0.post1.dev87), Python API, `~/opt/openEMS/venv/bin/python`, MPLBACKEND=Agg |
| Mesh | EM_001 nominal: 4 substrate cells (0.0255 mm), 0.02 mm at feed/series lines, 0.05 mm at patch edges, <= 0.083 mm on the board (lambda_g/29 at 67 GHz), <= 0.2 mm in air, neighbour ratio <= 1.5. RX6 4.66 M cells (168x514x54), TX4 3.62 M cells (166x404x54) |
| End criterion | -50 dB, reached in every run (650-690 timesteps recorded, 425-553 s per RX run) |
| Boundaries / port | PML_8 on all 6 sides; MSL port at the GCPW; NF2FF with the -y face open (as EM_001) |
| Fixed geometry | W 1.605, ls 1.357, ws 0.059 mm; RX QWT 0.254x0.72, TX QWT 0.182x0.73; RO4835IND h 0.102, er 3.48 |
| Scripts | `em002_stagger.py` (em12_antenna.py + per-patch `--Ls`, -6/-4 dB bands, broadside gain), `em002_summary.py`, queues `em002_queue*.txt` |
| Data | `results/em002_*.json/_S11.csv/.s1p/_pat_*.csv`, `plots/em002_*`, overlay `plots/em002_S11_overlay.png`, logs `logs/e2_*.log` |

Stagger law: df/dL = -40 GHz/mm, so 1 % of 62 GHz is about 15 um. Patch 1 is the feed end. A baseline was re-run with this script so all numbers come from one script and one mesh.

## RX6 results
| Variant | L per patch (um) | -10 dB band (BW) | -6 dB band | -4 dB band | Worst S11 B_F 61.55-62.61 | B_N 60.25-63.48 | B_N_ADC 61.62-63.40 |
|---|---|---|---|---|---|---|---|
| base | 1214 x6 | 61.650-62.725 (1.075) | 61.10-63.225 (2.13) | none contiguous (60.25 -4.2, 63.5 -5.3: always <= -4.1 from 58.x to 66) | -9.2 FAIL | **-4.2 PASS (0.2 dB margin)** | -5.5 |
| lin1 +/-1 % | 1229..1199 | 61.625-62.875 (1.25) | 61.10 to >66 * | - | -9.2 FAIL | -4.1 PASS | -6.7 |
| alt +/-1.5 % | 1232/1196 alternating | 61.625-62.800 (1.175) | 61.10-63.45 (2.35) | - | -9.2 FAIL | -4.1 PASS | -6.2 |
| lin2 +/-2 % | 1245..1183 | 61.625-62.925 (1.30) | 61.125 to >66 * | 60.475 to >66 | -9.4 FAIL | -3.8 FAIL | -7.4 |
| **lin2c +/-2 %, recentred** | **1247,1235,1222,1210,1197,1185** | **61.525-62.825 (1.30)** | 61.025 to >66 * | 60.35 to >66 | **-10.5 PASS** (margin 25 MHz low / 215 MHz high) | **-3.9 FAIL (0.1 dB, at 60.25)** | **-7.0** |
\* stays below -6 dB through the second resonance near 65 GHz (63.5-64 GHz minimum -6.3 to -7.0 dB).

S11 at 60.25 / 61.55 / 63.48 GHz: base -4.2 / -9.2 / -5.3; lin2c -3.9 / -10.4 / -6.8 dB.

### RX6 gain and pattern (G = D x eff, open box; broadside = theta 0, E-plane)
| Variant | Gbroadside 60.5 / 62.0 / 63.5 (dBi) | Gpeak 60.5 / 62.0 / 63.5 | El beam peak 60.0 / 60.5 / 62.4 / 63.5 / 64.0 (deg) | El SLL 60.0 / 62.4 / 63.5 / 64.0 (dB) | el HPBW |
|---|---|---|---|---|---|
| base | 12.5 / 13.5 / 10.1 | 12.6 / 13.5 / 11.9 | -3 / -1 / +2 / +7 / +10 | -13.2 / -12.7 / -11.2 / -4.9 | 17-20 |
| lin1 | 12.2 / 13.5 / 11.5 | 12.3 / 13.5 / 12.5 | -4 / -1 / +1 / +5 / +9 | -12.3 / -12.6 / -10.6 / -6.2 | 17-20 |
| alt | 12.4 / 13.5 / 10.8 | 12.5 / 13.5 / 12.2 | -3 / -1 / +1 / +6 / +9 | -12.7 / -12.7 / -11.7 / -5.3 | 17-20 |
| lin2 | 11.8 / 13.5 / 12.4 | 11.9 / 13.5 / 12.9 | -6 / -2 / +1 / +4 / +7 | -5.6 / -12.6 / -12.8 / -11.4 | 17-21 |
| **lin2c** | **11.9 / 13.5 / 12.2** | 12.0 / 13.5 / 12.8 | -5 / -2 / +1 / **+4** / +8 | -11.5 / -12.7 / -12.6 / -7.8 | 17-21 |
Squint over B_N_ADC (61.62-63.40): base +1 to +6 deg (FAIL +/-5 deg by 1 deg), lin2c 0 to +4 deg (PASS).

## TX4 equivalent (+/-1.5 %, mean L 1.211 to recentre)
| Variant | L (um) | -10 dB band | -6 / -4 dB band | Worst B_F | Worst B_N / B_N_ADC | Gbroadside 60.5 / 62.0 / 63.5 | G max 60-64 (open box) | El peak range 60-64 | SLL |
|---|---|---|---|---|---|---|---|---|---|
| base | 1214 x4 | 61.425-62.525 (1.10) | 60.975-62.95 / 60.475-63.45 | -9.2 FAIL | -3.5 FAIL / -4.1 | 11.2 / 11.8 / 11.0 | 11.9 | 0 to +5 | <= -12.7 |
| **lin_tx** | **1230,1217,1205,1192** | **61.55-62.70 (1.15)** | 61.10-63.175 / **60.65-63.775** | **-10.2 PASS** (margin about 0 at 61.55) | -3.1 FAIL / -5.0 | 11.0 / 11.8 / 11.5 | **11.9 (unchanged)** | 0 to +4 | <= -12.7 |
TX4 Mode N (-4 dB over 60.25-63.48) fails for both, at the low end (60.25: -3.5 base, -3.1 lin_tx). The 1.2 dB gap is set by the feed and the QWT, and stagger does not change it. The REQ-018 G_TX,max input stays 11.9 dBi.

## Findings
1. Stagger widens the -10 dB band by up to 20 % (1.075 to 1.30 GHz RX) and only on the **high side**. The low-frequency shoulder (60-61 GHz, about -4 dB) is set by the QWT/feed mismatch and does not move. A linear grade (long patch at the feed) is better than an alternating one.
2. The main gain is at the high end: at 63.5 GHz, RX broadside gain +2.1 dB, squint +7 to +4 deg, and S11 -5.3 to -6.8 dB. The cost is at the low end: at 60.5 GHz broadside gain -0.6 dB, and at 60.0 GHz the SLL degrades from -13.2 to -11.5 dB (to -5.6 dB for lin2 before recentring).
3. B_F <= -10 dB (Mode F must) is met by lin2c (RX, -10.5 dB) and lin_tx (TX, -10.2 dB) **only in the nominal mesh at nominal h/er**, with 0-25 MHz low-edge margin. Tolerances (EM-6, about +/-0.4 GHz per h/er corner) and the EM-2c mesh offset exceed this. Per-board fc calibration (Option A) does not help S11 because the radar does not tune the antenna.
4. Mode N -4 dB over the full B_N is **not achieved by any stagger variant** (RX -3.9 to -3.8, TX -3.1 dB at 60.25 GHz). The baseline RX meets it by 0.2 dB and the baseline TX fails at -3.5. Fixing this needs feed/QWT work (a broadband two-section transformer) or B_N trimming on the low side. That is a circuit-designer decision.

## Recommendation
- **Adopt the stagger conditionally**: RX6 L = 1.247/1.235/1.222/1.210/1.197/1.185 mm and TX4 L = 1.230/1.217/1.205/1.192 mm (feed end first), in nominal-mesh dimensions. Add the EM-2c absolute correction (about +15-20 um to all) after a converged-mesh run. It costs nothing in fabrication, improves B_N_ADC match and high-end gain and squint, and keeps 13.5 / 11.9 dBi at the centre. It does **not** close the Mode N low edge or give B_F tolerance margin.
- Open items: low-edge feed matching (circuit-designer), the reversed grade order (untested), EM-2c at 1.5x on lin2c, EM-6 corners, and rough-Cu runs.
