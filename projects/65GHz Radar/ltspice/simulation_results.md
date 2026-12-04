# Simulation Results - 65GHz Radar PDN (SIM_002)

**Circuit revision 0.4 candidate** (circuit_design/pdn.cir CD_004, sha256 e4c6a0c7...29e7, **C27 fitted**: Buck2 336 uF, Buck3 203.8 uF; VO2 1.000 V / VO3 1.800 V OTP, no VSET write; 5 V barrel input).
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode via `tools/ltspice/run_simulation.py`. No ngspice cross-check. Date 2026-12-03/04.
Netlists, logs, raw: `ltspice/pdn04/` (`<test>_rev0.4.cir|.log`); generators `mktemplate.py`, `gen04.py`, `gen04b.py`; post-processing `rawfft.py`, `s4anal.py`, `lganal.py`, `zanal.py`, `s13step.py`, `s12.py`, `facraw.py`, `summ.py`. Waveforms: `ltspice/waveforms/*_rev0.4*`. Plan and model notes: `ltspice/simulation_plan.md`. Failures: `ltspice/failure_analysis.md`.
SIM_001 (rev 0.3) numbers are void and not reused. **Exit code 0 was not taken as a pass: every number below is a .meas or raw-file extraction.**

**Model status (all results):** LP87524J = behavioural voltage-mode PI (calibrated to two datasheet points; not TI's current-mode loop); caps/L5/L6/beads = generic; loads = behavioural [E]. These are consistency checks of the design under modelled conditions, not proof of hardware performance.

## 1. Pass/fail per requirement

| REQ | Result | Basis |
|---|---|---|
| REQ-013 (5 V input, 4.75-5.25 V) | **PASS (modelled)** | S6: all rails identical across VIN; VIN_5V min 4.311 V (>= 2.8 V); S1 sequencing identical at 4.75/5.0/5.25 V |
| REQ-014 (rail windows, ripple) | **PASS with calibrated loop KS 10; FAIL with slow-loop KS 1 (conditional)** | S5/S7/S10/MC windows and S2/S3/S7 ripple pass at all 256 corners with KS 10; KS 1 nominal 1.0 V min 0.9466 V (S2-F3) |
| REQ-014 / PDN-3 (loop stability, S13) | **FAIL (behavioural model)** | PM Buck3 14.9-22.9 deg, Buck2 21.9-51.2 deg (limit 45) with KS 10 (S2-F1). Consistency check only; TI E2E (C-4.10.1) still required |
| REQ-015 (power) | **Not verified** | model efficiency is conduction-only (S9); needs TI efficiency curves |

## 2. Results table

Corner notation: 8-factor factorial IDX bits b0 VSM 0.98/1.02, b1 ceramic C x0.8/1, b2 L5=L6 x0.8/1.2 (set "L30": x0.7/1.3), b3 FB3/FB4 L x0.7/1.3, b4 L5/L6 DCR x1/1.3, b5 ceramic ESR x1/2, b6 polymer ESR low/high (C33/C27 10/25 mohm, C52 25/40 mohm), b7 L5 DCR 0.7/1.0 mohm (variant: 0.78 mohm fixed). TE 100 ns, VIN 4.75 V, KS 10.

| Test | Config | Expected / limit | Measured | P/F | Evidence |
|---|---|---|---|---|---|
| S0 op | nominal, static 0.6 A / chirp-max 2.0 A | a.3: 0.9988 / 0.996 V | VDD_1V0_RF **0.9988 / 0.9960 V**; VDD_1V8_RF 1.7970 / 1.7934; VCO 1.7920 / 1.7884; CLK 1.7940 / 1.7904; VIN_5V 4.660 / 4.581 V; I_in 0.360 / 1.081 A | report (matches a.3) | `S0_op_rev0.4.log` |
| S1 start-up | VIN 0 -> 4.75/5.0/5.25 V, KS 10 | windows before NRESET, margin >= 10 ms, no overshoot | last PGOOD 5.97 ms, NRESET 17.61 ms, **margin 11.65 ms**; all pins at target at NRESET (1.0 V 0.99998); max 1.0137 / 1.8122 / 1.8127 (VCO) / 3.3019 / 1.2236 V | PASS | `S1_startup_KS10_rev0.4.log`, `waveforms/S1_startup_KS10_rev0.4.png` |
| S1 start-up | KS 1 | same | margin 11.65 ms; max 1.0314 / 1.8249 / 3.3055 V | PASS | `S1_startup_KS1_rev0.4.log` |
| S2 ripple | fsw 4.0 MHz, VIN 5.0 | 11 / 13 uVrms, target >= 6 dB | 1V0 3.87 uVrms (**+9.1 dB**); 1V8_RF 3.18 (+12.2); VCO/CLK 0.011 (+61.1) | PASS | `S2_ripple_nom_rev0.4.log`, `waveforms/S2_ripple_nom_rev0.4_fft.png` |
| S3 ripple | fsw 3.6 / 4.4 MHz | same | 1V0 +10.0 / **+8.2 dB**; 1V8 +13.4 / +11.1 dB; VCO/CLK >= +60.3 dB | PASS | `S3_ripple_f3m6/f4m4_rev0.4.log` |
| S6 ripple | VIN 4.75 / 5.25 | same | 1V0 +9.2 / +9.0; 1V8 +12.5 / +12.0 dB | PASS | `S6_ripple_v475/v525_rev0.4.log` |
| S7 ripple | worst AC corner for H(4.4 MHz) (IDX 210), VIN 5.25, fsw 4.4 MHz | >= 6 dB | 1V0 5.36 uVrms **+6.2 dB**; 1V8 4.64 uVrms +9.0 dB; VCO/CLK > +55 dB | PASS (0.2 dB above target) | `S7_ripple_ac210_rev0.4.log` |
| S7 ripple | source-worst corner (C x0.8, ESR x2, L x0.8, FB x0.7, polymer low), VIN 5.25, 4.4 MHz | >= 6 dB | 1V0 +7.0 dB; 1V8 +10.5 dB | PASS | `S7_ripple_wc_rev0.4.log` |
| S4 AC | 256 corners | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | 1V0 H(4M) -50.0..**-45.4 dB**, peak 0.80..**4.42 dB**; 1V8 H(4M) -58.4..-53.4 dB, peak 1.55..**4.29 dB**; VCO/RF and CLK/RF peak 1.16..**2.12 dB** | PASS | `S4_ac_fac_rev0.4.log`, `S4_ac_fac_rev0.4_summary.json`, `waveforms/S4_ac_rev0.4.png` |
| S5 load avg | nominal, KS 10, TE 1 us / 100 ns | 1.0 V 0.95-1.05; 1.8 V 1.71-1.90; 1.2 V 1.14-1.32; 3.3 V 3.135-3.465 | 1V0 **0.9791-1.0138**; 1V8_RF 1.7821-1.8075; VCO min 1.7763; CLK min 1.7783; 1V2 1.1804-1.2251; 3V3 min 3.2999 | PASS | `S5_load_avg_rev0.4.log`, `waveforms/S5_load_avg_rev0.4.png` |
| S5 load avg | nominal, **KS 1** | same | 1V0 **0.9466**-1.0318 (FAIL by 3.4 mV); 1V2 min 1.1415; 1V8 min 1.7721 | **FAIL** | same |
| S5 load sw | switching, TE 1 us / 100 ns, KS 10 | cross-check | IL2 peak 2.66 A; VIN_5V min 4.216 V; I_in avg 0.777 / 0.782 A | report | `S5_load_sw(_te100n)_rev0.4.log` |
| S6 load | VIN 4.75/5.0/5.25, TE 100 ns | S5 limits, VIN_5V >= 2.8 | KS 10 identical to S5 at all VIN; VIN_5V min **4.311 V**; I_in peak 1.27 A (4.75 V) | PASS (KS 10) | `S6_load_vin_rev0.4.log` |
| S7 factorial | 256 corners, L x0.8/1.2 | S5 limits | 1V0 **0.9570** (IDX 156) - 1.0360 (IDX 5); 1V8_RF 1.7434-1.8455; VCO 1.7361-1.8429; CLK min 1.7381; 1V2 min 1.1540; 0 of 256 failing | PASS | `S7_wc_L20_KS10*_rev0.4.*`, `S7_wc_L20_KS10_summary.json` |
| S7 factorial | 256 corners, L x0.7/1.3 | same | 1V0 **0.9564**-1.0365; 1V8 1.7429-1.8460; VCO min 1.7357; 0 failing | PASS | `S7_wc_L30_KS10*` |
| S7 Monte Carlo | 100 runs uniform, TE 1 us, VIN 5.0 | same | 1V0 min 0.9590 (mean of minima 0.9773, sd 11.9 mV), max 1.0339; 1V8 min 1.7457; VCO min 1.7396; 1V2 min 1.1575; 0 of 100 failing | PASS | `S7_mc_rev0.4.log` |
| S8 damping (load) | C33/C27 ESR 5/10/15/25/40 mohm | report | 1V0 min 0.9780/0.9787/0.9791/0.9792/0.9786 V | report | `S8_damp_P33_rev0.4.log` |
| S8 damping (load) | C52 ESR 15/25/40/60 x R90/91 0.47/0.68/1.0 | report | 1V8 min 1.7798-1.7822; VCO min 1.7726 (60 mohm, 0.47 ohm) to 1.7768 | report | `S8_damp_P52_rev0.4.log` |
| S8 damping (AC) | same ESR sets, nominal | report | 1V0 peak 4.74/3.48/2.61/1.57/0.89 dB, H(4M) -47.5..-47.0 dB; 1V8 peak 4.96/3.69/2.59/1.94 dB (C52 15/25/40/60) | report (all <= 6 dB) | `S8_ac_damp_rev0.4.log` |
| S9 power | switching, 5 chirp periods, VIN 5.0 | report | P_in 3.883 W, P_load 3.402 W, eta_total 0.876, eta_PMIC 0.955 (conduction loss only, optimistic) | not a REQ-015 verdict | `S5_load_sw_rev0.4.log` |
| S10 C27 removed | nominal KS 10 / KS 1; 256 corners | report | nominal 1V0 0.9748-1.0181 (KS 10), 0.9406 (KS 1); factorial **0.9516**-1.0413 V (margin 1.6 mV) | report: C27 adds +5.4 mV low-side margin | `S10_noC27_*_rev0.4.*` |
| S11 remote sense | FB2 at VDD_1V0_RF | report | transient KS 10 0.9862-1.0104 V; loop PM -60.6..48.4 deg (unstable corners) | informative | `S11_rsense_rev0.4.log`, `S11_lg_rsense_rev0.4.log` |
| S12 F-3 | switching, DFT 134.7/269.4 kHz | VCO/RF at 269 kHz <= 0 dB | VCO/RF and CLK/RF **-2.82 dB** at 269.4 kHz (+1.33 dB at 134.7 kHz) | PASS | `S5_load_sw_rev0.4.raw` + `s12.py` |
| S13-1 loop gain | 256 corners x 2 loads, KS 10 | PM >= 45, GM >= 10 dB | Buck2 PM **21.9**-51.2 deg; Buck3 **14.9**-22.9 deg; no -180 deg crossing (GM undefined) | **FAIL** | `S13_lg_KS10_L33_rev0.4.log`, `waveforms/S13_loopgain_rev0.4.png` |
| S13-1 loop gain | KS 1 | same | Buck2 96.8-101.7 deg; Buck3 54.6-110.9 deg | PASS | `S13_lg_KS1_L33_rev0.4.log` |
| S13-2 Zout | KS 10 / KS 1 | peak <= 2 x |Z(1 kHz)| | ratio 29.4 / 4.28 (VB2), 7.05 / 1.54 (1V0_RF), 6.39 / 2.05 (1V8_RF) | **FAIL** (see S2-F2: criterion ill-posed) | `S13_zout_KS*_rev0.4.log` |
| S13-3 step | 0.1 -> 2.0 A, 100 ns, IDX 0/2/130/255 | settle <= 3 cycles, overshoot < 50 % of droop | KS 10 droop 25.0-27.4 mV, no overshoot beyond settled value, <= 2 extrema > 1 mV; KS 1 droop 64-66 mV, monotonic | PASS | `S13_step_rev0.4.log`, `waveforms/S13_step_rev0.4.png` |
| S13-4 inrush | S1, KS 10 | below current limit (designer est. 0.84 / 0.77 A) | Buck2 **1.383 A**, Buck3 0.755 A; PGOOD-OK at 2.36 ms (Buck2, 2 ms delay) and 0.57 ms (Buck3) | **open** (ILIM not given) | `S1_startup_KS10_rev0.4.log` |

## 3. L5 variant: Coilcraft XGL4020-400MEC (40 nH +/-20 %, DCR 0.78 mohm max), separate column

Simulation copy only (`V40=1`); circuit_design/pdn.cir not edited. DCR fixed at 0.78 mohm (x1.3 in DCR corners).

| Item | Baseline L5 33 nH / 1.0 mohm | Variant L5 40 nH / 0.78 mohm | Limit | Variant P/F |
|---|---|---|---|---|
| S5 nominal 1.0 V, KS 10 | 0.9791-1.0138 V | 0.9780-1.0149 V | 0.95-1.05 | PASS |
| S5 nominal 1.0 V, KS 1 | 0.9466 V | 0.9464 V | >= 0.95 | FAIL (as baseline) |
| S7 256 corners 1.0 V (L x0.8/1.2) | 0.9570-1.0360 V | **0.9559-1.0371 V** (min at IDX 20) | 0.95-1.05 | PASS (5.9 mV margin) |
| S7 1.8 V / VCO / 1.2 V | unchanged | unchanged (1.7434 / 1.7361 / 1.1540) | | PASS |
| Ripple 1V0 fsw 3.6 / 4.0 / 4.4 MHz | +10.0 / +9.1 / +8.2 dB | **+11.6 / +10.7 / +9.8 dB** | >= 6 dB | PASS |
| Ripple 1V0 worst corner (AC-worst IDX 82 / source-worst) | +6.2 / +7.0 dB | **+7.9 / +8.7 dB** | >= 6 dB | PASS |
| 1.0 V filter H(4 MHz) worst | -45.4 dB | -47.1 dB | <= -41.3 | PASS |
| 1.0 V filter peaking worst | 4.42 dB | **5.06 dB** | <= 6 | PASS (0.94 dB margin) |
| Buck2 PM, KS 10 / KS 1 | 21.9-51.2 / 96.8-101.7 deg | 20.1-41.3 / 96.9-101.5 deg | >= 45 | FAIL (KS 10), as baseline |
| Zout VB2 / VDD_1V0_RF peak, KS 10 | 75.1 / 27.5 mohm | 79.3 / 30.7 mohm | report | - |

Conclusion for the variant: it keeps every window and ripple result within limits, trades 1.1 mV of low-side 1.0 V margin and 0.6 dB of peaking for +1.6 dB of 4 MHz ripple margin, and does not change the S13 conclusion.

## 4. Limits of these results
- The S13 PASS/FAIL refers to the behavioural loop only; PDN-3 (TI stability with 336 / 204 uF) is not coverable in SPICE without a TI model.
- KS 10 vs KS 1 spans the loop uncertainty; REQ-014 passes only if the real loop is at least as fast as KS 10.
- Factorial corners were run in 32/40-step pieces; steps from runs that hit the 900 s runner timeout were taken from the completed records of their .raw files (`facraw.py`; incomplete last steps discarded and re-run). All 256 corners of each set are present.
- The ripple worst corner was taken at the AC-worst corner and at the source-worst corner separately, not a full switching factorial.
- Switching runs use reltol 1e-3; their I_in peak (4.4 A) is a single-point numerical spike and is not used.
- Not modelled: PCB coupling of L3/L4 into L5/L6, real IWR6843 chirp current, thermal, L vs DC bias.
