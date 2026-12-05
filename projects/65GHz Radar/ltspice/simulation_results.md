# Simulation Results - 65GHz Radar PDN (SIM_003)

**Circuit revision 0.4 candidate, CD_005** (`circuit_design/pdn.cir` sha256 6185f983...55a6: buck-node R-C dampers C28+R93 / C29+R94, L5 XGL4020-400MEC 40 nH, L6 SRP4021HMT-R15M, C52 removed, F-3 dampers C90+R90 / C91+R91).
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode via `tools/ltspice/run_simulation.py`. No ngspice cross-check. Date 2026-12-04.
Netlists, logs: `ltspice/pdn05/<test>_SIM003.cir|.log`; generators `mktemplate05.py`, `gen05.py`, `genrip.py`, `fill05.py`; post-processing `summ.py`, `lganal.py`, `zanal.py`, `s13step.py`, `rawfft.py`, `s4anal.py`, `facsum.py`. Waveforms `ltspice/waveforms/*_SIM003*`.
SIM_002 results (CD_004 netlist) are void for this revision and are not reused. Exit code 0 was not taken as a pass; every number is a `.meas` or raw-file extraction.

**Model status:** LP87524J = behavioural voltage-mode PI (KS 10 = calibrated loop, KS 1 = slow-loop bound), not TI's current-mode loop. Passives generic with [E] parasitics; IWR6843 loads behavioural. Consistency checks under modelled conditions only, not proof of hardware performance.

## 0. Coverage problem (read first)

The transient tolerance runs **did not complete**: S7 factorial (512 corners x stimulus i/ii), S7 Monte Carlo (100 runs x i/ii), S10 factorial (C27 fallback, 256) and S7KS1 subset (64). Their logs contain step headers but no `.meas` results: the runs hit the 900 s runner timeout and then the /home disk filled (100 %), and the re-queue never started (wait-loop bug). Fill netlists (`queue_fill.txt`, 140 files, 8-16 steps each) exist but need several hours of LTspice time. **There is no transient worst-case or Monte Carlo evidence for REQ-014 at rev 0.4 CD_005.** AC (S4, 512 corners) and loop-gain (S13, 1024 steps) tolerance sweeps did complete.

## 1. Pass/fail per requirement

| REQ | Result | Basis |
|---|---|---|
| REQ-013 (5 V input 4.75-5.25 V) | **PASS (modelled, nominal tolerances)** | S6 load identical across VIN; VIN_5V min at start-up 4.407 V; ripple unchanged 4.75/5.25 V |
| REQ-014 rail windows | **NOT VERIFIED / conditional** | Nominal KS 10 passes; KS 1 1.0 V min 0.95026 V (0.3 mV margin); switching run shows 0.9489 / 1.0767 V spikes (S5-sw, see F-2); tolerance transient runs missing (section 0) |
| REQ-014 ripple (Table 7-2, >= 6 dB) | **PASS (nominal + fsw/VIN extremes)** | worst 1V0 +10.9 dB (4.4 MHz); S7 worst-corner see table |
| REQ-014 / PDN-3 loop stability | **PASS (behavioural, local sense)**; **FAIL with remote sense (S11)** | S13 KS 10 PM Buck2 55.0-90.4, Buck3 50.8-69.4 deg over 1024 steps; S11 Buck2 PM down to 1.4 deg, GM 0.1 dB |
| PDN-6 Zout absolute target | **FAIL** | VDD_1V0_RF peak 22.0 mohm (KS 10) / 35.6 mohm (KS 1) vs 16.7 mohm |
| Inrush vs ILIM | **OPEN** | Buck3 inrush peak 3.75-3.86 A (KS 10), Buck2 1.78 A; ILIM not specified |
| REQ-015 power | **Not verified** | conduction-only model |

## 2. Results table

| Test | Config | Expected / limit | Measured | P/F | Evidence |
|---|---|---|---|---|---|
| S0 op | nominal, static / chirp-max | report | VDD_1V0_RF 0.9989 / 0.9964 V; 1V8_RF 1.7975 / 1.7946; VCO 1.7925 / 1.7896; CLK 1.7945 / 1.7916; VIN_5V 4.660 / 4.581 V | report | `S0_op_SIM003.log` |
| S1 start-up KS 10 | VIN 4.75/5.0/5.25 | rails in window before NRESET, margin >= 10 ms | PGOOD all 5.97 ms, NRESET 17.61 ms, margin 11.65 ms; 1V0 at NRESET 0.99998; max 1.014 / 1.8145 / 1.2236 / 3.3019 V | PASS | `S1_startup_KS10_SIM003.log`, `waveforms/S1_startup_KS10_SIM003.png` |
| S1 start-up KS 1 | same | same | margin 11.65 ms | PASS | `S1_startup_KS1_SIM003.log` |
| S13-4 inrush | S1 KS 10 / KS 1 | below ILIM (not given) | IL2 1.78 / 1.67 A; **IL3 3.75-3.86 A** / 1.11 A; I_in peak 1.39-1.52 A | OPEN | same, `waveforms/S1_startup_inrush_SIM003.png` |
| S2 ripple | fsw 4.0 MHz, VIN 5.0 | 11 uVrms (1V0) / Table 7-2, >= 6 dB | 1V0 2.84 uVrms +11.8 dB; 1V8_RF 2.67 +13.8 dB; VCO/CLK 0.010 +62.6 dB | PASS | `S2_ripple_nom_SIM003.log`, `waveforms/S2_ripple_nom_SIM003_fft.*` |
| S3 ripple | fsw 3.6 / 4.4 MHz | same | 1V0 +12.6 / +10.9 dB; 1V8 +14.8 / +12.7 dB; VCO/CLK >= +61.7 dB | PASS | `S3_ripple_f3m6/f4m4_SIM003.*` |
| S6 ripple | VIN 4.75 / 5.25 | same | 1V0 +11.8 / +11.7; 1V8 +14.0 / +13.5 dB | PASS | `S6_ripple_v475/v525_SIM003.*` |
| S7 ripple | source-worst corner, VIN 5.25, 4.4 MHz | >= 6 dB | not completed (run > 10 min at 1 ns step, stopped to deliver this report) | NOT RUN | `S7_ripple_wc_SIM003.log`, `waveforms/S7_ripple_wc_SIM003_fft.*` |
| S7 ripple | AC-worst corners IDX 466 / 474 | >= 6 dB | **not run** (time) | NOT RUN | `S7_ripple_ac466/474_SIM003.cir` |
| S4 AC | 512 corners | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | 1V0 H(4M) -52.1..-47.4 dB, H(4.4M) max -46.4, peak 1.02..4.80 dB; 1V8 H(4M) -58.7..-53.8, peak 1.70..4.61 dB; VCO/RF, CLK/RF peak 1.16..2.12 dB | PASS | `S4_ac_fac_SIM003.log`, `S4_ac_fac_SIM003_summary.json`, `waveforms/S4_ac_SIM003.png` |
| S5 load avg (i) | nominal, TE 1u/100n, KS 1/1.5/10 | 1.0: 0.95-1.05; 1.8: 1.71-1.90; 1.2: 1.14-1.32 | 1V0 0.95026-1.0289 (worst KS 1, TE 100n, **0.3 mV margin**); 1V8 min 1.7764; VCO min 1.7713; CLK 1.7733; 1V2 min 1.1415 (1.5 mV) | PASS (marginal at KS 1) | `S5_load_avg_i_SIM003.log`, `waveforms/S5_load_avg_i_SIM003.png` |
| S5 load avg (ii) | stimulus ii | same | 1V0 min 0.95475; 1V8 min 1.7794; 1V2 min 1.2000 | PASS | `S5_load_avg_ii_SIM003.log` |
| S5 load sw | switching, TE 1 us, KS 10 | same windows | envelope 0.98-1.013 V, but two single-instant spikes at 0.905 and 1.31 ms on all rails: 1V0 **0.9489 / 1.0767 V**, 1V8 1.7345-1.8294 | **FAIL as measured (suspected numerical artifact, unproven)** | `S5_load_sw_SIM003.log`, `waveforms/S5_load_sw_SIM003.png` |
| S5 load sw TE 100n | same | same | 1V0 min **0.94959** (-0.4 mV), max 1.0141 | **FAIL as measured** | `S5_load_sw_te100n_SIM003.log` |
| S12 Mode N | switching, Mode N chirp | windows | 1V0 0.9555-1.0138; 1V8 1.769-1.8528; VCO min 1.7767 | PASS | `S12_modeN_sw_SIM003.log`, `waveforms/S12_modeN_sw_SIM003.png` |
| S6 load vs VIN | 4.75/5.0/5.25, KS 1/10 | S5 windows | identical to S5 (i): 1V0 min 0.95026 at 4.75 V KS 1 | PASS (marginal) | `S6_load_vin_SIM003.log` |
| S7 factorial / MC | 512 corners, 100 MC, stim i/ii | windows | **no data** (section 0) | NOT VERIFIED | `S7_fac_*`, `S7_mc_*` logs (incomplete) |
| S10 C27 fallback | nominal, KS 1/10 | report | (i) 1V0 min **0.94771** at KS 1 (FAIL by 2.3 mV), 0.9752 KS 10; (ii) 0.95237 | report: fallback fails at KS 1 | `S10_nom_i/ii_SIM003.log` |
| S10 loop gain | C27 fallback | PM >= 45 | Buck2 61.8-79.0, Buck3 59.9-69.4 (KS 10); KS 1 >= 97.7 | PASS | `S10_lg_SIM003_margins.json` |
| S10 factorial | 256 | windows | no data | NOT VERIFIED | `S10_fac_i_*` |
| S11 remote sense | FB2 at VDD_1V0_RF | report | transient 1V0 0.95365-1.030; loop Buck2 PM **1.4**-44.4 deg, GM min 0.1 dB | informative: remote sense not usable | `S11_rsense_SIM003.log`, `S11_lg_rsense_SIM003_margins.json` |
| S13-1 loop gain | 1024 steps (512 corners x 2 loads), KS 10 | PM >= 45, GM >= 10 dB | Buck2 PM 55.0-90.4 deg, Buck3 50.8-69.4 deg; no -180 deg crossing (GM inf) | PASS (behavioural) | `S13_lg_KS10_SIM003_margins.json`, `waveforms/S13_loopgain_SIM003.png` |
| S13-1 loop gain | KS 1 | same | Buck2 97.9-101.7, Buck3 102.5-107.8 deg | PASS | `S13_lg_KS1_SIM003_margins.json` |
| S8 damper sweep (AC) | R93 1u/10/15/33/47 mohm x C28 ESR 10/25 x load | report | Buck2 PM 46.3-78.2, Buck3 38.4-62.6 deg; worst R93 47 mohm + ESR 25 mohm (Buck3 below 45) | report: Buck3 PM < 45 at high R93+ESR | `S8_lg_SIM003.log` + `lganal.py` |
| S8 damper sweep (load) | same | report | log has no measurements (run incomplete) | NOT RUN | `S8_damp_SIM003.log` |
| S13-2 Zout | KS 10 / KS 1 | VDD_1V0_RF <= 16.7 mohm; VDD_1V8_RF <= 90 mohm (CD_005 absolute) | 1V0 peak **22.0 mohm @ 38.9 kHz** (exceeds 26.9-53.7 kHz) / **35.6 mohm @ 4.5 kHz**; 1V8 52.8 / 42.9 mohm | **FAIL 1V0**, PASS 1V8 | `S13_zout_KS*_SIM003.raw` + `zanal.py`, `waveforms/S13_zout_SIM003.png` |
| S13-3 step | 0.1 -> 2.0 A, 100 ns, IDX 0/130/255/256/511, KS 1/10 | settle, overshoot < 50 % of droop | KS 10 droop 24.7-27.5 mV, KS 1 59.9-61.8 mV, 0 % overshoot, no ringing; absolute min 0.9205 V (KS 1 IDX 256) | PASS (dynamics); abs. level below 0.95 at KS 1 | `S13_step_SIM003.log`, `s13step.py` |

## 3. Failures and open items (detail in `failure_analysis.md` of SIM_002 kept; new items below)

- F-1 (major): Transient tolerance coverage missing (section 0). REQ-014 cannot be closed at rev 0.4 CD_005.
- F-2 (major): Switching-model spikes (S5-sw) violate 1.0 V window at single time points on all rails simultaneously. Likely a timestep artifact of the switching behavioural model, but not proven; rerun with smaller max step / different method needed.
- F-3 (major): KS 1 nominal 1.0 V margin 0.3 mV (S5/S6); C27 fallback fails by 2.3 mV.
- F-4 (major): Zout VDD_1V0_RF exceeds the CD_005 absolute target 16.7 mohm (22.0 mohm KS 10).
- F-5 (minor/open): Buck3 start-up inrush 3.75-3.86 A in the KS 10 model (SIM_002 CD_004: 0.755 A); needs ILIM from TI.
- F-6 (minor): Buck3 PM < 45 deg if R93/R94 and C28/C29 ESR are both at the high end (47 mohm, 25 mohm).
- F-7 (info): Remote sense (S11) unstable in the model; keep local feedback.
