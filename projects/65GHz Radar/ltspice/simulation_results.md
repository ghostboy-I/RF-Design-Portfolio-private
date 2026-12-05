# Simulation Results - 65GHz Radar PDN (SIM_004)

**Circuit revision 0.4 candidate, CD_007** (`circuit_design/pdn.cir` sha256 448f199f...c8ed3: C42/C43 + R95-R98 33 mohm on VDD_1V0_RF, RPCB10 0.7 mohm, R94 10 mohm, R93 15 mohm, UVLO-timed soft start).
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode via `tools/ltspice/run_simulation.py`. No ngspice cross-check. Date 2026-12-04/05.
Netlists were rebuilt from the CD_007 netlist (`pdn06/mktemplate06.py` -> `pdn_template06.cir`, parameterisation only; `gen06.py` scenarios). SIM_003 results are void for CD_007 and appear only in section 6.
Files: `ltspice/pdn06/` (scripts, summaries `*_summary.json`, `S7_final_SIM004.json`, loop-gain `*_margins.json`, S5-sw `*.swanal.txt`, run logs `run_all.out`/`fill.out`/`rr.out`), `ltspice/pdn06/logs/*.log` (all completed LTspice logs), `ltspice/pdn06/void_logs/` (runs that hung/timed out, not counted). Waveforms: `ltspice/waveforms/S13_zout_SIM004.png`, `S5sw_*_SIM004_zoom.png`. Run output was produced in `simscratch/SIM_004/`; all .raw files deleted after extraction.

**Model status:** LP87524J = behavioural voltage-mode PI (KS 10 = calibrated loop, KS 1 = slow-loop bound), not TI's current-mode loop. Passives generic R-L-C with [E] parasitics; IWR6843 load behavioural. Template note: inductor BEAD models use `Rser=0` (DCR explicit), as SIM_003. Results are consistency checks under modelled conditions, not proof of hardware performance. Exit code 0 was never taken as a pass; every number is a `.meas` or raw extraction.

## 0. Coverage

| Set | Planned | Completed with .meas | Notes |
|---|---|---|---|
| S7-KS1 subset 64 x (i),(ii), VSM 0.98/1.02 | 128 steps | 128 | + add-on VSM 1.00 (32 corners x 2 stimuli): 64/64 |
| S13-2 Zout nominal + 8 corners + RPCB10 1.0, KS 10/1 | 20 | 20 | |
| S5-sw switching, TE 1u/100n x 1n/0.5n x gear/trap | 8 | 8 (raw analysis) | rail `.meas` failed (VIN_5V not saved), extremes taken from raw |
| S1 start-up, KS 10/1 x VIN 3 x SLEW 3.8k/4.4k x ramp 200 us/10 ms | 24 | 24 | |
| S7 factorial 512 x (i),(ii), KS 10 | 1024 | 1024 | 13 files hung/timed out and were re-run in 4-step files; 6 stepped-run outliers re-run singly (section 3.3) |
| S7 Monte Carlo 100 x (i),(ii), KS 10 | 200 | 200 | see MC note (section 3.4) |
| S13-1 loop gain, 256 corners (VSM inert) x 2 loads, KS 10/1 | 1024 | 1024 (+ some odd-IDX duplicates) | |
| S0, S5 averaged, S6 | - | all except **S5 stim (ii) KS 10 at RPCB10 0.7** (hung twice, NOT RUN; covered by S7 MC/factorial) | |
| **NOT RUN** | S4 AC factorial, S2/S3/S6 ripple, S7-rip worst corners, S8 damper sweep, S12, S13-3 step, S9; S10 deferred by the handoff | | |

LTspice under Wine hung on about 1 in 10 runs of 16 steps (no log completion, 900 s runner timeout); every such file was re-queued in smaller pieces, never counted.

## 1. Pass/fail per requirement

| REQ | Result | Basis |
|---|---|---|
| REQ-013 (5 V input 4.75-5.25 V) | **PASS (modelled)** | S6: rail extremes identical at VIN 4.75/5.0/5.25 (KS 1 and 10); S1 VIN_5V min during start-up 4.37 V; factorial run at 4.75 V |
| REQ-014 rail windows, KS 10 (calibrated loop) | **PASS** | S7 factorial 512 x 2 and MC 100 x 2, all rails in window at every corner; 1.0 V worst 0.96024 V (+10.2 mV), max 1.0337 V |
| REQ-014 rail windows, KS 1 (slow bound) | **FAIL (bound case)** | VDD_1V2 min 1.1352 V at ceramic C x0.8 with VSM 1.00 (stim i); 1.0 V 0.9346 V at VSM 0.98 (expected, PDN-5); start-up overshoot VDD_1V0_RF 1.050-1.054 V |
| REQ-014 PDN-7 aim 1.0 V KS 1 (i) >= 0.955 V | **FAIL by 0.31 mV over tolerance** (nominal 0.95527 V meets it) | S7-KS1 VSM 1.00: worst 0.95469 V (J4: ceramic C x0.8, L5 x1.2) |
| REQ-014 Zout (PDN-6) | **PASS KS 10**; KS 1 34.2-34.8 mohm > 16.7, accepted under C-4.11.4 b only for VSM 1.00 (margin 4.7 mV >= 3 mV) | S13-2 |
| REQ-014 loop stability (behavioural) | **PASS** | S13-1 KS 10 Buck2 PM 54.9-115.6 deg, Buck3 50.8-70.1 deg; KS 1 >= 98.7 deg; no -180 deg crossing |
| REQ-014 switching spikes (SIM_003 F-2) | **Numerical artifact (shown)**; envelope PASS | S5-sw, section 3.5 |
| Inrush vs 80 % ILIM_FWD min | **PASS** | Buck2 2.895 + 0.22 = 3.12 A <= 3.76 A; Buck3 1.352 + 0.32 = 1.67 A <= 3.36 A |
| REQ-015 power | **NOT VERIFIED** | no efficiency/thermal run in SIM_004 |

## 2. Results table

| Test | Config | Expected / limit | Measured | P/F | Evidence |
|---|---|---|---|---|---|
| S0 | nominal, static / chirp-max | ~0.999 / 0.996 V | VDD_1V0_RF 0.99911 / 0.99644 V; 1V8_RF 1.79753 / 1.79461; VCO 1.79253 / 1.78961; VIN_5V 4.660 / 4.581 V | report | `logs/S0_op_SIM004.log` |
| S5 avg (i) | KS 1, TE 100n / 1u | >= 0.955 V (aim) | 0.95527 / 0.95529 V; max 1.0227 V; 1V2 min 1.14155 V | PASS (0.27 mV) | `S5_avg_i_SIM004.log` |
| S5 avg (i) | KS 1.5 / 10, TE 100n | window | 0.96511 / 0.98378 V | PASS | same |
| S5 avg (ii) | KS 1 / 1.5, TE 100n | report | 0.95948 / 0.96781 V | PASS | `S5_avg_ii_ks1_1.5_SIM004.log` |
| S5 RPCB10 1.0 mohm | KS 1 (i) / (ii); KS 10 (i) / (ii) | comparison | 0.95475 / 0.95895; 0.98356 / 0.98397 V | (i) KS 1 misses aim by 0.25 mV | `S5_avg_rpcb1m0_*` |
| S6 | VIN 4.75/5.0/5.25, KS 1/10, TE 100n | window | identical to S5 at every VIN | PASS | `S6_vin_SIM004.log` |
| S13-2 Zout KS 10 | nominal; 8 corners; RPCB10 1.0 | <= 16.7 mohm (1V0_RF), <= 90 (1V8_RF) | 13.16 mohm @ 35.5 kHz; 11.99-14.59 mohm; 13.05; 1V8_RF 52.7-53.3 | PASS | `S13_zout_SIM004.json/.png` |
| S13-2 Zout KS 1 | same | <= 16.7 or C-4.11.4 b | 34.2-34.8 mohm @ 3 kHz; 1V8_RF 43.0-43.6 | exceeds; C-4.11.4 b met only at VSM 1.00 (4.7 mV) | same |
| S13-1 | 256 corners x 0.6/2.0 A, KS 10 | PM >= 45, GM >= 10 | Buck2 54.9-115.6, Buck3 50.8-70.1 deg (worst IDX 198: C x1.0, L x1.2, R93/R94 high, C28/C29 ESR 25); GM inf | PASS | `S13_lg_KS10_*_margins.json` |
| S13-1 | same, KS 1 | same | Buck2 98.7-102.4, Buck3 101.8-107.8 deg | PASS | `S13_lg_KS1_*` |
| S1 KS 10 | VIN 4.75-5.25, 200 us / 10 ms ramp, SLEW 3.8k / 4.4k | margin >= 10 ms; inrush limits | NRESET margin 11.64 ms; IL2 2.438 / 2.833 A; IL3 1.158 / 1.352 A; VIN_5V at Buck3 start 2.75-2.78 V; VDD_1V0_RF max 1.016 V | PASS | `S1_KS10_*` |
| S1 KS 1 | same | same; no overshoot | margin 11.64-12.0 ms; IL2 2.491 / 2.895 A; IL3 1.114 / 1.294 A; **VDD_1V0_RF max 1.050 (3.8k) / 1.054 V (4.4k)** | inrush PASS; **overshoot FAIL** (4 mV above 1.05, during soft-start end, before NRESET) | `S1_KS1_*` |
| S7-KS1 VSM 0.98/1.02 (i) | 64 corners, KS 1, VIN 4.75, TE 100n | report (PDN-5) | 1.0 V min 0.93463 V, 32/64 fail (all VSM 0.98); 1V2 min 1.11124 V, 32/64 fail | FAIL (expected for VSM 0.98) | `S7KS1_i_summary.json` |
| S7-KS1 VSM 0.98/1.02 (ii) | same | report | 1.0 V min 0.93893 V, 32/64 fail (VSM 0.98); max 1.04246 V | FAIL (VSM 0.98) | `S7KS1_ii_summary.json` |
| **S7-KS1 VSM 1.00 (i)** | 32 corners (add-on) | aim >= 0.955 V | **0.95469 V** (J4), median 0.95539; max 1.02228 V; **1V2 min 1.1352 V** (16/32 below 1.14 = all ceramic C x0.8 corners); one outlier 1.0966 V (J52, not re-run, likely stepped-run artifact as in 3.3) | 1.0 V window PASS (+4.7 mV), aim FAIL (-0.31 mV), **1.2 V FAIL** | `S7KS1v1_i_summary.json` |
| S7-KS1 VSM 1.00 (ii) | 32 corners | aim | 0.95893 V | PASS | `S7KS1v1_ii_summary.json` |
| S7 factorial (i) | 512, KS 10, VIN 4.75, TE 100n | windows | 1.0 V 0.96024-1.03369 V (IDX 492 / 485); 1V8_RF min 1.74470; VCO 1.73708; 1V2 1.15404-1.23464; 3V3 3.23392 | PASS | `S7_final_SIM004.json` |
| S7 factorial (ii) | same | windows | 1.0 V 0.96065-1.03369 V; VCO 1.73734; 1V2 >= 1.176 | PASS | same |
| S7 MC (i) / (ii) | 100 each, KS 10, VIN 5.0, TE 100n | windows | 1.0 V min 0.96206 / 0.96247 V (median 0.982), max 1.02865 V; VCO min 1.74060 V; 1V2 min 1.15670 V | PASS | same |
| S5-sw | see 3.5 | no non-numerical spikes | spikes are step/method dependent; envelope 0.9748-1.0149 V | PASS (artifact) | `S5sw_*.swanal.txt`, `*_zoom.png` |

## 3. Notes

### 3.1 S7-KS1 and the 0.955 V aim (PDN-5/PDN-7)
At the nominal set-point (VSM 1.00) the KS 1 1.0 V minimum over ceramic C, L5/L6, polymer ESR, C28 ESR and R95-R98 tolerances is 0.95469 V (stim i) / 0.95893 V (stim ii): in window, but 0.31 mV under the 0.955 aim; the driving bits are ceramic C x0.8 and L5 x1.2. With set-point -2 % (VSM 0.98) half of the corners drop to 0.9346 V. Not modelled in the subset: ceramic ESR x2 and DCR x1.3 (both lower the minimum further). Verdict: the 0.955 aim is **not** held over tolerance at KS 1; the margin to 0.95 V (4.7 mV) does satisfy the C-4.11.4 b 3 mV rule at VSM 1.00 only.

### 3.2 1.2 V rail at KS 1 (new)
VDD_1V2 min 1.1352 V (below 1.14 V) whenever ceramic C x0.8 with KS 1, at nominal set-point; nominal C gives 1.14155 V (CD_007 note "1.5 mV margin"). Stimulus (ii) does not test this (the 0.3 -> 1.0 A 1.2 V step at 0.9 ms falls before its window), so it shows 1.176-1.200 V. At KS 10 the 1.2 V worst is 1.154 V (PASS).

### 3.3 Stepped-run outliers in the factorial/MC
Six corners (fac i IDX 62/489/490, fac ii 7/164/294) and MC (ii) runs 97/98 gave physically impossible values in multi-step runs (e.g. -0.09 V on all rails incl. the unloaded 3.3 V, 1.0 V min 0.9485 V at VSM 1.02). Each was re-run as a single, unstepped simulation at the same 200 ns and at 100 ns max step: all are normal (e.g. IDX 62: 0.96168 V; IDX 294: 0.96137 V; identical at both steps to < 1 uV), so the stepped values are solver artifacts and the single-run values are used. Evidence: `logs/RR_*`.

### 3.4 Monte Carlo note
LTspice `mc()` repeats the same random sequence in every netlist file (checked: two files gave identical VSM samples), so splitting 100 runs into files would have produced duplicates (this also affected the SIM_003 MC file split). SIM_004 replaced `mc(a,t)` with a RUN-indexed hash uniform `a*(1+t*(2u-1))`, distinct per parameter; uniform distributions as SIM_003 plus R93 14.85-20.15, R94 9.9-15.1, R95-R98 32.7-38.3 mohm.

### 3.5 S5-sw spikes (SIM_003 F-2) - numerical artifact
| Run (KS 10) | VDD_1V0_RF min / max | event time |
|---|---|---|
| TE 1u, 1 ns, gear | 0.93393 / 1.01784 | 0.90381 ms |
| TE 1u, 0.5 ns, gear | 0.70940 / 1.13849 | 0.90381 ms |
| TE 1u, 1 ns, trap | -0.059 / 1.0035 | 0.5055 ms |
| TE 1u, 0.5 ns, trap | 0.251 / 2.143 | 0.684 / 0.773 ms |
| TE 100n, 1 ns, gear | 0.90266 / 1.07284 | 0.9043-0.9086 ms |
| TE 100n, 0.5 ns, gear | 0.77199 / 1.08313 | 0.90208 ms |
| TE 100n, 1 ns, trap | -2.33 / 26.5 | 0.505 / 0.864 ms |
| TE 100n, 0.5 ns, trap | 0.38 / 47.6 | 0.774 ms |

The excursions grow (not converge) when the step is halved, change time and size with the integration method, reach impossible values (47 V, negative rails) and appear on every rail simultaneously, including the unloaded 3.3 V. With gear they coincide with the 1.2 V 0.3 -> 1.0 A load edge at 0.900 ms. Excluding 0.895-0.915 ms, the gear 1 ns envelopes are VDD_1V0_RF 0.98375-1.01031 V (TE 1u) and 0.97481-1.01494 V (TE 100n), VDD_1V2 >= 1.1878 V, 1V8 rails >= 1.770 V: all in window and consistent with the averaged runs (0.98378 V). Verdict: artifact of the behavioural switch (tanh comparator) under fine steps; a real event inside that 20 us window cannot be excluded by this model, but the averaged model shows none.

## 4. Failures and recommendations (to circuit-designer)
1. **F-1 (major) 1.2 V at KS 1:** VDD_1V2 1.1352 V < 1.14 V with ceramic C x0.8 (REQ-014). Add 1.2 V output/local capacitance or reduce load-step sensitivity; designer to decide.
2. **F-2 (major) 0.955 V aim not held over tolerance at KS 1:** 0.95469 V (-0.31 mV); with VSM 0.98, 0.9346 V. PDN-5 disposition needed (accept window margin 4.7 mV under C-4.11.4 b, or more margin).
3. **F-3 (minor/major) start-up overshoot KS 1:** VDD_1V0_RF 1.050-1.054 V at soft-start end (before NRESET). Check against IWR6843 abs-max/operating limits and the PDN-S1 "no overshoot" criterion.
4. **F-4 (info) S5-sw spikes are numerical** (3.5); stepped-run outliers are numerical (3.3).
5. **F-5 (info) Zout KS 1 34.2-34.8 mohm** remains loop-limited (C-4.11.4 b applies).
6. Not run (section 0) - ripple, S4, S8, S12, S13-3 remain open for rev 0.4 CD_007.

## 5. Model limits
Behavioural LP87524J loop (TI loop and PDN-3 Cout limit still need the TI E2E answer); generic passives; IWR6843 load estimated; no PCB magnetic coupling; no thermal. A pass here is not proof of hardware performance.

## 6. SIM_003 summary (CD_005, void for CD_007)
SIM_003 ran nominal, AC and loop-gain sets; its transient tolerance runs produced no data (runner timeout, full disk). Findings: switching spikes 0.9489/1.0767 V (now shown numerical), KS 1 1.0 V min 0.95026 V, Zout 22.0 mohm (KS 10) vs 16.7 target, Buck3 inrush 3.75-3.86 A (model artifact, fixed in CD_007), remote-sense PM 1.4 deg.
