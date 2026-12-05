# EM_004 results - rev 0.4 candidate (CD_005 antenna), openEMS

Task EM_004, simulation-engineer. Test list: `circuit_design/simulation_handoff.md` (CD_005, EM_004). Date 2026-12-04/05.

## 1. Setup (applies to every run)

| Item | Value |
|---|---|
| Solver | openEMS **0.37.0.post1.dev87+gccb44721f** (FDTD, Python API, `~/opt/openEMS/venv`) |
| Scripts | `openems/em004_feed.py` (copy of em003_feed.py), `em004_summary.py`, `em004_corners.py` (start-frequency windows) |
| Model | PEC copper (zero thickness), RO4350B-like substrate h 0.102 mm, er 3.48, **lossless dielectric as in EM_003** (efficiency figures are radiation/accepted only, no tan d) |
| Port / feed | 50 ohm GCPW from the -y PML edge (msl port), 0.15 mm 50 ohm microstrip, then the feed sections |
| Boundaries | PML_8 on all six sides; NF2FF box 11 cells inside, -y face skipped (feed crosses it) |
| End criterion | **-50 dB energy decay; reached in every run** (-50.03 to -51.57 dB; per-run steps in `results/em004_summary.txt`, solver lines in `logs/e4_*.log`) |
| Far field | NF2FF recorded in the **frequency domain** at 31 frequencies (60.0-64.0 GHz every 0.2 GHz plus 60.75, 61.46, 62.4, 62.59, 63.24, 63.32, 63.5). EM_003 used time-domain dumps; changed because /home filled up (below). Same transform otherwise |
| Gain definitions | G = Dmax x (Prad/Pacc); Gbs = E-plane (yz) directivity at theta 0 x efficiency; "squint" = E-plane beam peak angle (1 deg grid) |
| Bands | N_ramp 60.75-63.32, **N_ADC 61.46-63.24**, F_ramp 61.55-62.61, **F_ADC 62.00-62.59**, old N 60.25-63.48 GHz |

Meshes (scale k divides the fine/edge/board/air resolution by k, substrate cells x k):

| Mesh | Substrate cells | RX6 cells | TX4 cells | min / max cell (mm) |
|---|---|---|---|---|
| x1.5 (EM_004 baseline) | 6 | 11.61 M | 9.83 M (ls 1.357), 9.79 M (ls 1.277) | x 0.0097/0.130, y 0.0106/0.065, z 0.0170/0.131 |
| x1.75 | 7 | 16.87 M | 14.16 M | x 0.0080/0.114, y 0.0090/0.057, z 0.0146/0.114 |
| x2.0 | 8 | 23.13 M | 19.37-19.51 M | x 0.0070/0.099, y 0.0079/0.050, z 0.0127/0.099 |

Geometry is the CD_005 C-11.2 set: RX6 L 1.269/1.257/1.244/1.232/1.219/1.207, QWT 0.254 x 0.720; TX4 L 1.252/1.239/1.227/1.214, S1 0.292 x 1.154 + S2 0.085 x 1.376; W 1.605, ws 0.059, ls 1.357, h 0.102 (mm).

## 2. Main finding: the x1.5 mesh is not converged

The handoff required every run except -f to use the x1.5 mesh. EM_004-f shows that this mesh gives wrong results for exactly the quantities being judged. Because the x1.5 squint looked bad, I also ran RX and TX at x1.75 and at **x2.0** (memory allowed it: 23 M cells, about 3 GB). Plot: `plots/em004_f_mesh_convergence.png`.

| Structure | Quantity | x1.5 | x1.75 | x2.0 |
|---|---|---|---|---|
| RX6 CD_005 | f(S11 min) / S11 min | 61.725 GHz / -32.3 dB | 61.575 / -27.2 | 61.725 / -33.2 |
| | worst S11 F_ADC / N_ADC | **-17.47** / -15.31 dB | -6.60 / -4.61 | **-7.76** / -5.24 |
| | E-plane peak over N_ADC / F_ADC | **+3..+11** / +5..+9 deg | +0..+2 / +0..+1 | **+0..+3** / +1..+1 |
| | G(62.0) / Gmax 60-64 | 13.42 / 13.50 dBi | 13.59 / 13.59 | 13.60 / 13.62 |
| | max(G - Gbs) over N_ADC | 10.24 dB | 0.23 | 0.27 |
| TX4 CD_005 (ls 1.357) | worst S11 F_ADC / N_ADC | -10.57 / -7.29 | - | -11.64 / -6.60 |
| | E-plane peak N_ADC / F_ADC | **+3..+11** / +4..+7 | - | **+0..+2** / +1..+1 |
| | Gmax 60-64 | 12.30 | - | 12.37 |
| TX4 trim (ls 1.277) | E-plane peak N_ADC / F_ADC | +1..+4 / +1..+3 | -3..+0 / -2..-1 | -3..+0 / -2..-1 |
| | worst S11 F_ADC | -10.90 | -9.67 | -11.39 |

- **By the letter of the -f limits** (RX f_min shift < 0.5 %, S11 min within 2 dB), x1.5 against x2.0 passes: f_min shift 0.0 %, S11 min 0.9 dB apart. Those limits look at the wrong quantities. Between x1.5 and x2.0 the worst in-band S11 over F_ADC changes by 9.7 dB and the beam peak by up to 8 deg. **EM_004-f: FAIL for the x1.5 mesh.** x1.75 and x2.0 agree to within 1 deg in squint, 0.05 dB in gain, 1.2 dB (RX) / 1.7 dB (TX) in worst in-band S11 and 0.24 % in f_min. Both are treated as approximately converged, and **x2.0 is the result of record**.
- So the x1.5 results (EM_004-a/b/d/e and EM_003-f) **overstate the squint by about +3 deg (TX) to +8 deg (RX)** and make the RX upper-band match look much better than it is. The broadside-gain collapse at x1.5 (RX Gbs 2.9 dBi at 63.24 GHz) is a mesh artefact. Likely cause (not proven): at x1.5 the patch and series-line edges snap differently onto the graded lines, which shifts the inter-element phase. The EM_003 decision to treat x1.5 as the better mesh should be withdrawn.
- One mesh-convergence check at x2.0 does not prove agreement with hardware. Copper roughness, dielectric loss, solder mask, the BGA transition and column coupling are not modelled.

## 3. Results per test (rev 0.4 CD_005)

### EM_004-a RX6, x1.5 (as specified) - superseded by x2.0

S11 PASS on every band (N_ADC -15.3, F_ADC -17.5, N_ramp -8.2, F_ramp -17.5 dB). Squint +3..+11 deg over N_ADC: **FAIL** at x1.5. G(62.0) 13.42 dBi PASS. SLL in the E-plane -12.4 dB at 62 GHz, down to -5.6 dB at 63.24 GHz (artefact, see section 2). Files: `results/em004_N6_*ls1.357*m1.50*h0.1020*`, `plots/..._S11.png`, `_pat.png`.

### EM_004-b TX4, x1.5 (as specified) - superseded by x2.0

S11 PASS (N_ADC -7.3, F_ADC -10.57 dB). Squint +4..+7 deg over F_ADC: **FAIL**. Gbs within 1.5 dB over N_ADC: **FAIL** (3.86 dB at 63.24 GHz). G_TX,max 12.30 dBi PASS.
The first attempt (`logs/e4_b_tx.log`) was killed when /home reached 100 % (another job was writing LTspice files). It was rerun as e4_b_tx_r2. From then on, sim_* ran on tmpfs with `--keep 0` and frequency-domain NF2FF, so no sim_em004_* directories remain.

### EM_004-c feed retune - not run

-c is conditional on an S11 miss in -a/-b. Neither missed at x1.5. At x2.0 the RX misses F_ADC (below), but the user instruction was to retune only in the x1.5 mesh, and that mesh is shown to be wrong for S11 in this band. A retune in x1.5 would tune to an artefact. **Recommendation:** do the -c RX QWT sweep in x2.0 (about 90 min per run, 9 runs) or x1.75 (about 55 min), if the chirp-start option below is not accepted.

### EM_004-d TX series-line trim (x1.5, run because -b failed the TX target)

| ls | S11 N_ADC / F_ADC | Squint F_ADC | max(G-Gbs) N_ADC | G_TX,max | Verdict at x1.5 |
|---|---|---|---|---|---|
| 1.357 (CD_005) | -7.29 / -10.57 | +4..+7 | 3.86 dB | 12.30 | FAIL |
| 1.317 (-40 um) | -6.51 / -10.84 | +3..+4 | 1.53 dB | 12.26 | FAIL (0.03 dB) |
| 1.277 (-80 um) | -6.12 / -10.90 | +1..+3 | 0.46 dB | 12.22 | PASS |

At x2.0 **the trim is not needed**. The untrimmed CD_005 TX (ls 1.357) passes every TX criterion (section 4). The -80 um trim also passes at x2.0 (squint -2..-1 deg over F_ADC, beam peak -3..0 deg over N_ADC, but -5 to -6 deg near 60.75-61.0 GHz). **Recommendation: keep ls 1.357.**
Diagnostic only (outside the test list): an RX6 with ls 1.277 at x1.5 gave squint +1..+6 deg and F_ADC -8.24 dB. It is not needed now that the x2.0 RX squint passes.

### EM_004-e substrate tolerance (x1.5, as specified; RX ls 1.357, TX ls 1.277)

Plot `plots/em004_e_h_corners_S11.png`. Chirp-start windows from `em004_corners.py` (0.01 GHz steps; Mode N start allowed 60.75-61.38, Mode F 60.00-62.94 GHz):

| Array, h (mm) | f(S11min) | N_ADC worst | F_ADC worst | Mode N starts passing (ADC / full ramp) | Mode F starts passing (ADC / full ramp) | Gmax |
|---|---|---|---|---|---|---|
| RX 0.0847 | 62.175 | -9.08 | -16.85 | all / all | 61.11-62.94 / 61.56-62.94 | 13.44 |
| RX 0.0893 | 62.075 | -10.94 | -16.78 | all / all | 60.96-62.94 / 61.41-62.94 | 13.46 |
| RX 0.1020 | 61.725 | -15.31 | -17.47 | all / all | 60.48-62.80 / 60.93-62.78 | 13.50 |
| RX 0.1147 | 61.275 | -13.88 | -15.50 | all / all | 60.06-62.58 / 60.51-62.56 | 13.52 |
| RX 0.1193 | 61.125 | -13.35 | -14.47 | all / all | 60.00-62.50 / 60.36-62.48 | 13.52 |
| TX 0.0847 | 62.300 | -7.28 | -14.60 | all / all | 61.28-61.88 / 61.73-61.86 | 12.15 |
| TX 0.0893 | 62.225 | -6.87 | -13.88 | all / all | 61.16-61.80 / 61.61-61.78 | 12.17 |
| TX 0.1020 | 61.975 | -6.12 | -10.90 | all / all | 60.78-61.63 / 61.23-61.61 | 12.22 |
| TX 0.1147 | 61.675 | -5.78 | -9.19 | all / all | 60.28-61.43 / 60.73-61.41 | 12.26 |
| TX 0.1193 | 61.550 | -5.73 | -8.79 | all / all | 60.06-61.38 / 60.51-61.36 | 12.27 |

("all" means the whole allowed Mode N start range 60.75-61.38 GHz.) At the fixed chirp, the TX fails F_ADC at h 0.1147 / 0.1193 (-9.2 / -8.8 dB). With the per-board start calibration that REQ-001a allows, every corner has a passing Mode F window. Mode N passes over its whole start range at every corner. G_TX,max is at most 12.27 dBi at every corner.
**Caveat:** these are x1.5 results. Section 2 shows that x1.5 gets the RX upper-band S11 and all squint values wrong. The tendencies (f_min moves about -0.03 GHz per um of h, Gmax is insensitive) are probably usable. The absolute windows are **not results of record**. Recommendation: repeat -e at x2.0 (TX about 50 min, RX about 90 min per corner).

### EM_004-f convergence - see section 2. FAIL for x1.5; x1.75 and x2.0 agree.

### EM_004-g TX QWT control - not run (optional; the TX passes without it).

## 4. Verdict against the requested criteria (result of record: x2.0, CD_005 dimensions, h 0.102)

| Criterion | RX6 (CD_005) | TX4 (CD_005, ls 1.357) | TX4 trim ls 1.277 (alt.) |
|---|---|---|---|
| REQ-001a Mode N: S11 <= -4 dB over N_ADC | -5.24 dB **PASS** | -6.60 dB **PASS** | -6.70 PASS |
| REQ-001a Mode F: S11 <= -10 dB over F_ADC, chirp start 61.55 GHz | -7.76 dB **FAIL** | -11.64 dB **PASS** | -11.39 PASS |
| REQ-001a Mode F with per-board start calibration | passes for starts 60.68-61.30 GHz | passes 60.86-61.70 GHz | 60.48-61.70 |
| Targets: N_ramp <= -4 / F_ramp <= -10 | -5.13 PASS / -7.59 FAIL | -6.24 PASS / -11.37 PASS | PASS / PASS |
| RX squint within +/-5 deg (N_ADC and F_ADC) | +0..+3 deg **PASS** | - | - |
| RX G(62.0) >= 13.0 dBi | 13.60 **PASS** | - | - |
| TX squint within +/-5 deg over F_ADC | - | +1..+1 deg **PASS** | -2..-1 PASS |
| TX Gbs >= G_peak - 1.5 dB over N_ADC | - | max 0.15 dB **PASS** | 0.19 PASS |
| REQ-018: G_TX,max <= 12.8 dBi (60-64 GHz, 0.2 GHz grid + 7 points) | - | 12.37 dBi @ 62.0-62.2 GHz **PASS** (margin 0.43 dB; x1.5 corners up to 12.27) | 12.28 PASS |

**REQ-001a overall: FAIL at the current Mode F chirp (RX F_ADC -7.76 dB). It becomes a conditional PASS if the Mode F chirp start is moved to 60.86-61.30 GHz**, the window that passes both RX and TX at nominal h at x2.0. The x1.5 tolerance data suggest the window moves by up to about +/-0.5 GHz with h, so per-board calibration is required, as REQ-001a already states. That chirp change is a design/user decision, not a simulation result.

Comparison with the old 60.25-63.48 GHz band (x2.0): worst S11 is -4.84 dB for RX and -5.35 dB for TX. Both meet -4 dB, so the old Mode N band would also pass at x2.0. At x1.5 it failed (RX -5.38 but TX trim -5.18; corner h 0.0847 -3.1/-3.3 dB).

Expected values from the handoff [E] versus x2.0: RX squint expected +0..+4, got +0..+3. TX squint expected +1..+6, got +0..+2. G_TX,max expected about 12.4, got 12.37. RX F_ramp expected about -10.5, got -7.6 dB: this is the only significant miss.

## 5. Model limits (not covered)

PEC conductors, no roughness, lossless dielectric, no solder mask, no radome, no BGA/package transition, single column (no column coupling, EM-3/EM-4 of b.2 still open), substrate er fixed at 3.48 (no er tolerance run). Each is an idealization. **A passing simulation here does not prove hardware performance.** VNA measurements on coupons remain the REQ-001a verification method.

## 6. Files

- Results: `openems/results/em004_*.json | _S11.csv | .s1p | _pat_*.csv`, `results/em004_summary.txt` (all runs), `results/em004_summary.json`
- Plots: `openems/plots/em004_f_mesh_convergence.png`, `em004_e_h_corners_S11.png`, `em004_S11_overlay*.png`, per-run `*_S11.png` / `*_pat.png`
- Logs (progress lines stripped): `openems/logs/e4_*.log`, `logs/em004_queue_tmpfs.log`; queues `em004_queue*.txt`, runner `em004_q.sh`
- No sim_em004_* directories were kept (all runs used `--keep 0` on tmpfs).
