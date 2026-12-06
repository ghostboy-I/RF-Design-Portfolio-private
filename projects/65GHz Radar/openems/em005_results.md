# EM_005 results: RX Mode F match options (rev 0.4, CD_005), openEMS x2.0

Task EM_005, simulation-engineer, 2026-12-06/07. Follows EM_004 (RX6 F_ADC -7.76 dB at the 61.55 GHz Mode F start: FAIL).

## 1. Setup (every result below)

| Item | Value |
|---|---|
| Solver | openEMS **0.37.0.post1.dev87+gccb44721f** (FDTD), `~/opt/openEMS/venv` |
| Mesh | **x2.0 only** (mesh of record per EM_004-f; 8 substrate cells, min cell 7.0 um). RX6 22.8-23.5 M cells, TX4 19.0-19.5 M cells |
| End criterion | **-50 dB energy decay, reached in every run** (-50.10 to -50.80 dB; last solver line in `logs/e5_*.log`). Max-timestep limit (300 000) never hit |
| Model | as EM_004: PEC zero-thickness copper, lossless er 3.48, PML_8, 50 ohm GCPW msl port, frequency-domain NF2FF at 31 frequencies |
| Scripts | `em005_feed.py` (em004_feed.py with the em005 name prefix), `em005_summary.py` (criteria + start windows), `em005_plots.py`, queue `em005_q.sh` / `em005_queue1-4.txt` |
| Sim dirs | `simscratch/EM_005/` with `--keep 0`. No sim directory is left. Pattern CSVs remain in `simscratch/EM_005/results/`; JSON (which contains all far-field numbers), S11 CSV and s1p files were copied to `openems/results/em005_*` |
| Chirp definitions | Mode F: ramp 1.06 GHz, ADC = start+0.45 to start+1.04 GHz (0.59 GHz sampled, 25.4 cm resolution, REQ-006 about 26 cm). Mode N: ADC = start+0.71 to +2.49, start 60.75-61.38 GHz. A start shift changes neither sweep width nor resolution (REQ-005/006 unaffected) |

## 2. Option 1: move the chirp start, no geometry change (existing x2.0 runs, h 0.102)

| Start (GHz) | Mode F ADC band | RX F_ADC | TX F_ADC |
|---|---|---|---|
| 61.55 (current) | 62.00-62.59 | -7.76 FAIL | -11.64 |
| 61.10 | 61.55-62.14 | -13.07 | -12.01 |
| **61.13 (centred, best max-min)** | 61.58-62.17 | **-12.61** | **-12.51** |
| 61.30 | 61.75-62.34 | -10.05 | -14.10 |

Passing Mode F starts: RX 60.68-61.30, TX 60.86-61.70, **common 60.86-61.30 GHz (0.44 GHz wide)**. At 61.13 GHz the margin is 2.5 dB and the ramp runs 61.13-62.19 GHz, inside 60-64 GHz (REQ-003). The window is narrow relative to the h-tolerance shift (section 5): about -0.04 GHz per um of h for TX, so a ±5 um h error already uses it up.

## 3. Option 2: RX QWT retune (current 61.55 GHz start)

**Method.** I de-embedded the x2.0 RX port impedance to the patch-1 edge, using the EM-0 line data (GCPW 50.2 ohm / eeff 2.65; MSL 50.65 / 2.80; QWT 47.9 / 2.824) and the Hammerstad-Jensen formula calibrated to EM-0 for widths beyond 0.254 mm. Re-terminating the de-embedded edge impedance with the original QWT reproduces the full-wave result (-7.76 vs -7.76 dB). I then swept 7 widths x 12 lengths analytically. Two-section transformers gave no gain over one section (best -16.4 vs -16.1 dB). That analytical sweep replaced the planned 9 full-wave runs. The 2 best points were then verified at x2.0, because the step discontinuities are not in the line model.

| QWT w x l (mm) | Analytic F_ADC | **x2.0 F_ADC** | x2.0 N_ADC | F_ramp | f(S11 min) | Mode F start window | Squint N_ADC / F_ADC | G(62.0) | Runtime |
|---|---|---|---|---|---|---|---|---|---|
| 0.254 x 0.720 (CD_005) | - | -7.76 FAIL | -5.24 | -7.59 | 61.725 | 60.68-61.30 | +0..+3 / +1 | 13.60 | EM_004 |
| 0.400 x 0.860 (about 35 ohm) | -15.5 | **-14.71 PASS** | -8.29 | -9.94 | 62.350 | 61.11-62.00 | +0..+3 / +1 | 13.51 | 10 485 s |
| **0.380 x 0.800 (about 36 ohm)** | -15.4 | **-14.79 PASS** | **-8.61** | -10.88 | 62.300 | **60.96-62.00** | +0..+3 / +1 | 13.54 | 7 665 s |

Analytic and full-wave results agree to within 0.8 dB, and the windows to within 0.02 GHz. The QWT changes only the feed, so squint (+0..+3 deg, limit ±5), max(G-Gbs) (0.28 dB) and gain (13.54 dBi, ≥ 13.0 required, -0.06 dB vs CD_005) do not change. Mode N gets better (-8.6 vs -5.2 dB). The 0.380 x 0.800 transformer also passes the F_ramp target (≤ -10 dB, -10.88) and gives the widest Mode F window (1.04 GHz).

## 4. Option 3: common RX patch shift (CD_005 QWT, h 0.102)

One x2.0 run with all 6 patches 12 um shorter (L 1.257/1.245/1.232/1.220/1.207/1.195), sized from df/f = -dL/L to move the match centre by about +0.57 GHz:
F_ADC **-16.34 dB PASS**, N_ADC -7.89, N_ramp -4.44 (target -4: 0.44 dB margin), F_ramp -8.59, f(S11 min) 62.275 GHz, Mode F start window **61.21-61.93 (0.72 GHz)**, squint +0..+2 / +0..+1 deg, G(62.0) 13.51 dBi, Gmax 13.65 dBi @ 62.59. Runtime 6 318 s.
It passes, but the window is about 30 % narrower than with the QWT retune, and Mode N ramp margin shrinks. A single run only, so no length sweep. The patches are already tuned for phasing and squint, which argues against moving all six.

## 5. Option 4: substrate-h corners at x2.0 (RX with QWT 0.380 x 0.800; TX CD_005 ls 1.357)

All 8 corner runs reached -50 dB. Plots: `plots/em005_e_h_corners_S11.png`, `plots/em005_e_start_windows.png`.

| h (mm) | RX F_ADC @61.55 | TX F_ADC @61.55 | RX Mode F window | TX Mode F window | **RX+TX common window** | Best start (worst S11) | RX N_ADC / TX N_ADC | RX G62 / TX Gmax | Squint RX N_ADC / TX F_ADC |
|---|---|---|---|---|---|---|---|---|---|
| 0.0847 | -7.79 FAIL | -11.08 | 61.78-62.33 | 61.46-62.00 | **61.78-62.00** | 61.88 (-11.6) | -5.36 / -6.27 | 13.40 / 12.28 | +0..+2 / +1 |
| 0.0893 | -9.39 FAIL | -12.94 | 61.61-62.25 | 61.33-61.93 | **61.61-61.93** | 61.78 (-12.0) | -6.41 / -7.41 | 13.46 / 12.31 | +0..+3 / +1 |
| 0.1020 | -14.79 | -11.64 | 60.96-62.00 | 60.86-61.70 | **60.96-61.70** | 61.38 (-13.3) | -8.61 / -6.60 | 13.54 / 12.37 | +0..+3 / +1 |
| 0.1147 | -10.23 | -9.24 FAIL | 60.00-61.58 | 60.23-61.43 | **60.23-61.43** | 60.83 (-13.9) | -7.31 / -6.13 | 13.55 / 12.42 | +0..+3 / +1 |
| 0.1193 | -9.17 FAIL | -8.65 FAIL | 60.00-61.38 | 60.00-61.30 | **60.00-61.30** | 60.63 (-14.1) | -6.97 / -6.03 | 13.54 / 12.43 | +0..+3 / +1..+2 |

- **No single Mode F start passes at every corner.** The common windows run from 61.78-62.00 (thin) to 60.00-61.30 (thick); even the inner corners 0.0893/0.1147 do not overlap (61.61 > 61.43). The TX sets this limit as much as the RX. This holds for every option: TX geometry is not touched, and its own window moves by about 1.2 GHz across the h range.
- **With per-board start calibration (already required by REQ-001a), every corner passes** with at least 1.6 dB margin at the best start. Every best start is within 60.63-61.88 GHz, so the ramp (start + 1.06) stays inside 60-64 GHz.
- Mode N passes over its full start range (60.75-61.38) at every corner for RX and TX. RX G(62) ≥ 13.40 dBi (≥ 13.0), squint ≤ +3 deg (±5 deg), and REQ-018 G_TX,max ≤ 12.43 dBi (≤ 12.8, margin 0.37 dB) hold at every corner.
- The CD_005 RX (old QWT) was not re-run at the corners. Its nominal window (60.68-61.30) is narrower than the TX window, so it would be the limiting array at more corners.

## 6. Comparison and recommendation

| Option | Geometry change | RX F_ADC @61.55, h 0.102 | Common RX+TX Mode F window at h 0.102 | Mode N worst (RX) | Gain / squint impact | Corners at x2.0 | Verdict |
|---|---|---|---|---|---|---|---|
| 1 Chirp start 61.13 GHz | none | (-12.61 at 61.13) | 60.86-61.30 (0.44 GHz), 2.5 dB margin | -5.24 | none | not run for old RX; TX corners alone already need per-board start | Works at nominal; least robust |
| **2 RX QWT 0.380 x 0.800** | RX feed only | **-14.79** | **60.96-61.70 (0.74 GHz)**, best start 61.38: 3.3 dB margin | **-8.61** | G -0.06 dB, squint unchanged | **run: every corner passes with per-board start (≥1.6 dB)** | **Recommended** |
| 3 RX patches -12 um | all 6 patches | -16.34 | 61.21-61.70 (0.49 GHz, TX limited) | -7.89 (N_ramp -4.44) | squint unchanged, G -0.09 dB | not run | Works; narrower; touches tuned phasing |

**Recommendation: option 2 (RX QWT retune), together with per-board Mode F start calibration.** Option 2 makes the RX pass at the current 61.55 GHz start at nominal h (-14.79 dB, 4.8 dB margin) and widens the common nominal window to 0.74 GHz. Nominal best start is 61.38 GHz (3.3 dB margin). The current 61.55 GHz start also passes at nominal h for both arrays (RX -14.79, TX -11.64). Across the h range only per-board calibration passes. That is a TX property as well, not something an RX change can fix.

**Exact new dimensions for circuit-designer (RX6 only):** RX quarter-wave transformer **width 0.380 mm, length 0.800 mm** (was 0.254 x 0.720), placed between the 0.15 mm 50 ohm (0.232 mm) microstrip after the GCPW and the patch-1 edge, centred on the column axis. Everything else is unchanged: RX L 1.269/1.257/1.244/1.232/1.219/1.207, W 1.605, ws 0.059, ls 1.357; TX unchanged. Estimated line impedance about 36 ohm (Hammerstad-Jensen calibrated to EM-0; not directly simulated as an isolated line). Fabrication sensitivity (analytic de-embed model, not full-wave): length ±20 um changes F_ADC by ≤ 0.2 dB; width ±20 um degrades it by up to 1.7 dB (worst about -13.1 dB, still passing at nominal h). Hold the QWT width to ±20 um or better.

## 7. Limits

These are single-column, PEC, lossless, er-fixed simulations. Copper roughness, tan d, solder mask, radome, BGA transition, column coupling and er tolerance are not modelled. The x2.0 mesh is converged to about 1-2 dB in in-band S11 (EM_004-f), comparable to some of the margins above (h 0.0847: 1.6 dB). A pass here does not prove hardware performance. VNA coupons are still required for REQ-001a.

## 8. Files

`openems/results/em005_*.json|_S11.csv|.s1p`, `results/em005_summary.txt|.json`; plots `plots/em005_options_S11.png`, `em005_e_h_corners_S11.png`, `em005_e_start_windows.png`, per-run `plots/em005_*_S11.png|_pat.png`; logs `logs/e5_*.log`, `logs/em005_queue.log`.
