# Simulation Results - 65GHz Radar PDN (SIM_005)

> **Revision 0.5-draft (current):** G4 record = SIM_005 PDN baseline below + `simulation_results_sim010.md` (S1 supervisor; CD_019 pdn.cir differs from SIM_010 only by the SUPV default).
> **Scope:** PDN baseline of record (SIM_005, CD_008). Supervisor/NRESET results: `simulation_results_sim010.md`. See `INDEX.md`.

**Circuit revision 0.4 candidate, CD_008** (`circuit_design/pdn.cir` sha256 c2382d20...30aa9, checked 2026-12-06: CD_007 + C79 100 uF polymer / R100 10 mohm on VDD_1V2, C44 100 uF polymer / R99 33 mohm on VDD_1V0_RF, RPCB10 0.5 mohm).
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode via `tools/ltspice/run_simulation.py` under Wine/muvm. No ngspice cross-check. Date 2026-12-06.
Netlists rebuilt from the CD_008 netlist by `pdn07/mktemplate07.py` (parameterisation only, asserts on every CD_008 part) and `pdn07/gen07.py` (scenarios, SIM_004 methods). S0 with RPCB10 0.7 mohm reproduces SIM_004 S0 (0.99911 V) exactly, so the template is consistent with SIM_004. SIM_004 results are void for CD_008 and appear only as a comparison column.
Files: `ltspice/pdn07/` (scripts, summaries `*_final.json`, `*_summary.json`, loop-gain `*_margins.json`, ripple `*.fft.json`, run log `queue.txt`), `ltspice/pdn07/logs/` (all LTspice logs incl. single re-runs `RR_*` and hung-run logs `*.hung.log`). Waveforms: `ltspice/waveforms/*_SIM005.png`. Runs were produced in `simscratch/SIM_005/`; every .raw was deleted after extraction.

**Model status (unchanged):** LP87524J = behavioural voltage-mode PI (KS 10 = calibrated loop, KS 1 = slow-loop bound), not TI's current-mode loop; no PFM (Buck1 is AUTO in the J OTP and may be in PFM at 0.3 A: not modelled); conduction losses only (RON 25 mohm, L 21 mohm), no switching/gate/quiescent loss. Passives generic R-L-C with [E] parasitics; IWR6843 load behavioural [E]. Results are consistency checks under modelled conditions, not proof of hardware performance. Exit code 0 was never taken as a pass: every number is a `.meas` value or a raw-file extraction.

## 0. Coverage

| Set | Planned | Completed with data | Notes |
|---|---|---|---|
| S0, S5 avg (i)/(ii), S6 | 4 files | 4 | S5 (ii) KS 10 now run (SIM_004 gap closed) |
| S1 start-up | 24 + 2 max-C | 26 | split to 2 steps/file (30 ms runs) |
| S13-1 loop gain, Buck1/2/3, KS 10 / KS 1 | 2 x 512 | 1024 | 64 AC files |
| S13-2 Zout, 10 cases x KS 10/1, 1V0_RF/1V8_RF/1V2 | 20 | 20 | |
| S8 R100 / R95-R99 / R94 loop, Zout, KS 1 transient | 7 files | 7 | |
| S7-KS1 VSM 1.00 (i)/(ii), 64 corners each incl. ESR/DCR bit | 128 | 128 | 17 steps from single re-runs |
| S7-KS1 VSM 0.98/1.02 (i), 128 corners | 128 | 128 | 1 single re-run |
| S7-KS1 VSM 0.98/1.02 (ii) | 128 | **0 - NOT RUN** | time (report-only set) |
| S7 factorial (i), 512 corners, KS 10 | 512 | 512 | 195 steps from single re-runs (hung files / impossible values), section 3.4 |
| S7 factorial (ii) | 512 | **0 - NOT RUN** | time |
| S7 MC (i)/(ii), 100 each | 200 | 200 | 20 single re-runs |
| S4 AC, 256 unique corners | 256 | 256 | VSM bit inert in AC (even IDX) |
| S2/S3/S6 ripple, S7-rip (3 corners) | 8 | 8 | switching, 1 ns |
| S12 normal + Mode N (also S5-sw, S9) | 2 | 2 | |
| S13-3 steps | 10 cases | 10 | |
| S10 / S11 | - | not run (handoff: not required) | |

Wine/muvm instability: about 1 in 3 stepped files stopped responding under the concurrent openEMS load. None was counted until it was re-run as single unstepped runs (section 3.4). Run log: `pdn07/queue.txt`.

## 1. Pass/fail per requirement

| REQ | Result | Basis |
|---|---|---|
| REQ-013 (5 V input 4.75-5.25 V) | **PASS (modelled)** | S6: rail extremes identical at VIN 4.75/5.0/5.25 V (KS 1 and 10), VIN_5V min 4.31 V under chirp load; S1 at all three VIN with 200 us and 10 ms ramps; S6 ripple at 4.75/5.25 V |
| REQ-014 rail windows, KS 10 (calibrated loop) | **PASS** | S7 factorial 512 corners, stimulus (i): 1.0 V 0.96292-1.03151 V; MC 100 x 2: 1.0 V 0.96439-1.02677 V; every rail in window |
| REQ-014 rail windows, KS 1 (slow bound), VSM 1.00 | **PASS** (F-1/F-2 closed in the model) | S7-KS1 VSM 1.00, 64 corners incl. the new ceramic ESR x2 + DCR x1.3 bit: 1.0 V min **0.95573 V** (stim i) / 0.95986 V (stim ii), **aim >= 0.955 V met by 0.73 mV**; VDD_1V2 min **1.17301 V** (>= 1.14 V, +33 mV) |
| REQ-014 KS 1 with set-point -2 % (VSM 0.98) | **FAIL (report, PDN-5)** | 1.0 V min 0.93566 V (64/64 VSM 0.98 corners < 0.95 V); 1.2 V min 1.14901 V (in window). Needs TI loop data / first-board test |
| REQ-014 start-up (revised criterion C-4.13.4) | **PASS** | S1 26 cases: VDD_1V0_RF <= 1.0620 V before NRESET (limit 1.12 V), 0.9565-1.0205 V after (0.95-1.05); VDD_1V2 <= 1.2328 V; NRESET margin >= 11.645 ms; inrush within 80 % ILIM_FWD min on Buck1/2/3 |
| REQ-014 Zout (PDN-6) | **PASS KS 10**; KS 1 accepted under C-4.11.4 b | VDD_1V0_RF 10.73-13.02 mohm (KS 10, <= 16.7); KS 1 33.9-34.4 mohm, S7-KS1 margin 5.73 mV >= 3 mV; VDD_1V8_RF <= 53.4 mohm (<= 90); VDD_1V2 19.6-29.6 / 39.8-43.0 mohm (report) |
| REQ-014 loop stability (behavioural) | **PASS** | S13-1 512 cases each KS: Buck1 PM >= 50.9 deg, Buck2 >= 53.6, Buck3 >= 50.8 (KS 10); >= 91.7 (KS 1); no -180 deg crossing. S8: Buck1 PM 47.9 deg at R100 20.15 mohm + C79 ESR 25 mohm (limit 45) |
| REQ-014 ripple (Table 7-2, >= 6 dB) | **PASS** | S2/S3/S6 >= 12.3 dB (1.0 V), >= 12.9 dB (1.8 V); S7-rip worst corner 9.6 dB (1.0 V, IDX 490), 10.3 dB (1.8 V) |
| REQ-014 filter AC (S4) | **PASS** | 256 corners: H(3.6-4.4 MHz) <= -47.4 dB (1.0 V, limit -41.3), <= -52.7 dB (1.8 V, limit -43.1); peaking <= 1.03 / 4.61 dB; VCO/RF, CLK/RF <= 2.12 dB |
| REQ-014 chirp-synchronous lines (S12) | **PASS** | VCO/RF +1.33 dB at 134.7 kHz (limit +3), -3.32 dB at 280.6 kHz (limit 0); Mode N +1.25 / -2.97 dB |
| REQ-014 transient steps (S13-3) | **PASS** | no ringing (0-1 extrema > 1 mV), overshoot 0 % of droop, KS 1/10, nominal + 4 corners, 1.0 V and 1.2 V |
| REQ-015 power | **REPORTED, NOT VERIFIED** | P_in 3.887 W (switching, KS 10, chirp profile [E]); 3.908 W averaged; load 3.40 W. Model PMIC efficiency 95.5 % is conduction-loss only and optimistic; no efficiency/thermal model of record |

## 2. Results table (test ID, configuration, limit, measured, verdict, evidence)

| Test | Config (all rev 0.4 CD_008, LTspice 26.1.1) | Expected / limit | Measured | P/F | Evidence (`pdn07/`) |
|---|---|---|---|---|---|
| S0 | nominal, static / chirp-max; RPCB10 0.5 (0.7) mohm | report | VDD_1V0_RF 0.99923 / 0.99744 V (0.99911 / 0.99704 V at 0.7 mohm = SIM_004 S0); 1V8_RF 1.79753 / 1.79461; VCO 1.79253 / 1.78961; 1V2 1.2001; VIN_5V 4.660 / 4.581 V | report | `logs/S0_op_SIM005.log` |
| S5 avg (i) | KS 1, TE 100n / 1u, to 1.5 ms (incl. 1.2 V release at 1.3 ms) | 1.0 V >= 0.955 (aim); 1.2 V >= 1.14 | **0.95665 / 0.95666 V**; 1V2 min **1.1737 V**, 1V2 max (release) 1.2322 V; 1V0 max 1.0206 V | PASS | `S5_avg_i_SIM005.log` |
| S5 avg (i) | KS 1.5 / 10, TE 100n | windows | 0.96629 / 0.98543 V; 1V2 1.1783 / 1.1888-1.2143 V | PASS | same |
| S5 avg (ii) | KS 1 / 1.5 / 10, TE 100n / 1u | windows | 0.96076 / 0.96891 / 0.98583 V (SIM_004 KS 10 (ii) hung, now run) | PASS | `S5_avg_ii_SIM005.log` |
| S6 | VIN 4.75/5.0/5.25, KS 1/10, TE 100n | windows | identical rail extremes at every VIN (1.0 V 0.95665 / 0.98543 V); VIN_5V min 4.319 / 4.577 / 4.833 V | PASS | `S6_vin_SIM005.log` |
| **S1** | KS 10/1 x VIN 4.75/5.0/5.25 x ramp 200 us/10 ms x SLEW 3.8k/4.4k (24) + max-C case (C x1.0, all polymer ESR 10 mohm, VIN 5.25, 4.4k) x KS 1/10 (2) | 1V0 <= 1.12 V before NRESET, 0.95-1.05 after; 1V2 <= 1.32; margin >= 10 ms; I_L,pk + adder <= 80 % ILIM_FWD min | 1V0 before NRESET **1.0572 / 1.0615 V** (KS 1, 3.8k / 4.4k), **1.0620 V** max-C KS 1; 1.0156-1.0182 V (KS 10); after NRESET 0.95646-1.0205 V; 1V2 max 1.2328 V; NRESET margin 11.645-11.813 ms; **IL1 0.5912 + 0.39 = 0.98 A <= 1.84**; **IL2 3.3879 + 0.22 = 3.61 A <= 3.76**; IL3 1.3728 + 0.32 = 1.69 A <= 3.36; regulators start at VIN_5V 2.750-2.806 V | PASS (Buck2 inrush at 96 % of the 80 % limit) | `logs/S1_*_SIM005.log` |
| S13-2 Zout KS 10 | nominal; 8 corners (all polymer ESR 10/25 x L5 x0.8/1.2 x ceramic C x0.8/1.0); RPCB10 0.7 | 1V0_RF <= 16.7; 1V8_RF <= 90 mohm; 1V2 report | 1V0_RF **11.72** nominal, **10.73-13.02** corners, 11.65 at 0.7 mohm; 1V8_RF 52.6-53.4; **1V2 22.5 nominal, 19.6-29.6** (peak at 150-220 kHz, highest at polymer ESR 25) | PASS | `S13_zout_SIM005.json`, `waveforms/S13_zout_SIM005.png` |
| S13-2 Zout KS 1 | same | <= 16.7 or C-4.11.4 b (>= 3 mV) | 1V0_RF 33.9-34.4 mohm @ 2.8 kHz; 1V8_RF 42.7-43.8; 1V2 39.8-43.0 mohm @ 30-36 kHz. C-4.11.4 b: S7-KS1 VSM 1.00 margins 5.73 mV (1.0 V), 33 mV (1.2 V) | PASS under C-4.11.4 b (VSM 1.00 only) | same |
| **S13-1** | 256 corners (VSM inert) x 2 loads (Buck1 0.3/1.0 A, Buck2 0.6/2.0 A, Buck3 0.30/0.75 A), KS 10 | PM >= 45 deg, GM >= 10 dB if -180 crossing | **Buck1 50.9-63.0 deg** (worst IDX 194: C x1.0, R100 high 15.1 mohm, C79 ESR 25), fc 121-182 kHz; Buck2 53.6-115.4; Buck3 50.8-70.1 (IDX 198); no -180 deg crossing (GM inf) | PASS | `S13_lg_KS10_*_margins.json` |
| S13-1 | same, KS 1 | same | Buck1 91.7-105.3, Buck2 96.4-99.7, Buck3 101.8-107.8 deg | PASS | `S13_lg_KS1_*` |
| **S7-KS1 VSM 1.00 (i)** | 64 corners: C x0.8/1, L5/L6 x0.8/1.2, polymer ESR 10/25, C28/C29/C79 ESR 10/25, R95-R100 low/high, **ceramic ESR x2 + DCR x1.3 bit**; KS 1, VIN 4.75, TE 100n | 1.0 V >= 0.955 aim; 1.2 V >= 1.14 | 1.0 V min **0.95573 V** (J68 = C x0.8, L x1.2, ESR/DCR bit) / 0.95612 V without the bit (J4); median 0.95655; max 1.02014; **1V2 min 1.17301 V**; VCO min 1.76957 V | **PASS** (aim +0.73 mV) | `S7KS1v1_i_c_final.json` |
| S7-KS1 VSM 1.00 (ii) | same, stimulus (ii) | same | 1.0 V min 0.95986 V; 1V2 1.2000 V (1.2 V step before the window, as SIM_004) | PASS | `S7KS1v1_ii_c_final.json` |
| S7-KS1 VSM 0.98/1.02 (i) | 128 corners (same bits + VSM) | report (PDN-5) | VSM 0.98: 1.0 V min **0.93566 V** (64/64 < 0.95); 1V2 min 1.14901 V (in window); VSM 1.02: 1.0 V >= 0.97600, max 1.04919 V (+0.8 mV to 1.05) | FAIL at VSM 0.98 (expected, PDN-5) | `S7KS1_i_c_final.json` |
| S7-KS1 VSM 0.98/1.02 (ii) | 128 corners | report | **NOT RUN** (time; stimulus (ii) is less severe than (i) in every SIM_004/SIM_005 set) | - | - |
| **S8** loop | R100 5/10/15/20.15 mohm x C79(/C28/C29) ESR 10/25 x 2 loads, ceramic C x0.8 and x1.0, KS 10; KS 1 | Buck1 PM >= 45 deg up to R100 20.15 + ESR 25 | Buck1 **47.9 deg** at 20.15 mohm + ESR 25 (C x1.0), 50.4 deg (C x0.8); 59.2 deg at 10 mohm nominal; KS 1 >= 87.8 deg | PASS (2.9 deg margin at the worst corner) | `S8_lg_R100_*` |
| S8 loop | R95-R99 22/33/47 x polymer ESR 10/25; R94 5/10/15/20.15 x C29 ESR 10/25 | PM >= 45 | Buck2 >= 67.5 deg; Buck3 48.9 deg at R94 20.15 + ESR 25 (55.3 deg at 10 mohm) | PASS | `S8_lg_RDX_*`, `S8_lg_R94_*` |
| S8 Zout / transient | R95-R99 22/33/47 x R100 5/20.15, KS 1/10; transient KS 1 (i) C x0.8 | report | Zout 1V0_RF 11.72-12.15 mohm (KS 10), 34.0-34.4 (KS 1); 1V2 19.6 (5 mohm) / 28.5 (20.15 mohm) KS 10; transient 1.0 V min 0.95610 (22 mohm) - 0.95694 V (47 mohm); 1V2 min 1.1730-1.1739 V (R100 insensitive) | report | `S8_zout_SIM005.log`, `S8_tr_KS1_SIM005.log` |
| **S7 factorial (i)** | 512 corners, KS 10, VIN 4.75, TE 100n | windows | 1.0 V **0.96292 V** (IDX 492: VSM 0.98, ceramic C x0.8, L x1.2, DCR x1.3, ceramic ESR x1, polymer ESR 25, R93/R94/R100 and R95-R99 high, C28/C29/C79 ESR 25) - **1.03151 V** (IDX 485); 1V8_RF >= 1.74470; VCO >= 1.73708; CLK >= 1.73908; 1V2 1.16201-1.22400; 3V3 3.23392-3.36600 (SIM_004: 0.96024-1.03369 V) | PASS | `S7_fac_i_c_final.json` |
| S7 factorial (ii) | 512 corners | windows | **NOT RUN** (time; see section 0) | - | - |
| S7 MC (i) | 100 runs, hash uniform, KS 10, VIN 5.0, TE 100n | windows | 1.0 V **0.96439**-1.02677 V (median 0.98391); 1V8_RF >= 1.74700; VCO >= 1.74060; 1V2 1.16415-1.22085; 3V3 3.23437-3.35736 | PASS | `S7_mc_i_r_final.json` |
| S7 MC (ii) | 100 runs | windows | 1.0 V **0.96481**-1.02678 V (median 0.98431); VCO >= 1.74086; 1V2 1.17617-1.22086 | PASS | `S7_mc_ii_r_final.json` |
| S4 | 256 unique corners (512 with VSM inert), ideal buck sources + 3 mohm | H(fsw band) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | 1.0 V H(3.6/4.0/4.4 MHz) <= -48.92 / -48.08 / **-47.37 dB** (IDX 490); 1.8 V <= -55.01 / -53.80 / -52.67 dB (IDX 234/42); peaking 1.03 dB (1.0 V), 4.61 dB (1.8 V); VCO/RF, CLK/RF 1.16-2.12 dB | PASS | `S4_ac_SIM005_summary.json` |
| S2 | switching, fsw 4.0 MHz, VIN 5.0 | >= 6 dB to Table 7-2 | 1V0_RF 2.52 uVrms @ 4 MHz (+12.8 dB); 1V8_RF +13.9 dB; VCO/CLK +62.8 dB; **1V2 2.72 mVpp, 381 uVrms @ 4 MHz (no Table 7-2 entry)** | PASS | `S2_ripple_nom_SIM005.fft.json/.png` |
| S3 | fsw 3.6 / 4.4 MHz | same | 1V0 +13.4 / +12.3 dB; 1V8 +15.0 / +12.9 dB; 1V2 2.99 / 2.55 mVpp | PASS | `S3_ripple_*` |
| S6 ripple | VIN 4.75 / 5.25 | same | 1V0 +12.9 / +12.7 dB; 1V8 +14.2 / +13.7 dB; 1V2 2.63 / 2.81 mVpp | PASS | `S6_ripple_*` |
| S7-rip | source-worst (VIN 5.25, 4.4 MHz, C x0.8, ESR x2, L x0.8, FB x0.7, polymer low); AC-worst IDX 490 (1.0 V) and IDX 42 (1.8 V), VIN 5.25, 4.4 MHz | >= 6 dB | wc: 1V0 +11.5, 1V8 +12.5 dB, 1V2 3.47 mVpp; **IDX 490: 1V0 +9.6 dB**, 1V8 +10.3; IDX 42: +10.2 / +10.8 dB; VCO/CLK >= 57.9 dB | PASS | `S7rip_*` |
| S12 | switching chirp, KS 10, TE 1u, 1 ns gear: normal (89.1 us) and Mode N (77.0 us) | VCO/RF, CLK/RF <= +3 dB nearest 137.5 kHz, <= 0 dB nearest 275 kHz | normal: **+1.33 dB** @ 134.7 kHz, -2.82 dB @ 269.4 kHz, **-3.32 dB** @ 280.6 kHz; 1V0 line 210 / 143 uVrms; Mode N: **+1.25 dB** @ 142.9 kHz, **-2.97 dB** @ 272.7 kHz | PASS | `S12_*_SIM005.s12.txt` |
| S5-sw | the S12 normal run (KS 10, TE 1u, 1 ns, gear) | envelope in window outside artifact samples | raw min 0.96961 V is a single sample at 594.50 us with fs time steps (+20 mV recovered on the next sample, VB2/VIN_5V jump at the same instant: numerical, as SIM_004 3.5); running-median envelope **0.98539-1.00918 V**; VCO 1.77717-1.80419; 1V2 1.1877-1.2149 V | PASS (envelope) | `S12_norm_SIM005.swanal.txt`, `waveforms/S5sw_S12norm_SIM005.png` |
| S13-3 | 1.0 V 0.1 -> 2.0 -> 0.1 A and 1.2 V 0.3 -> 1.0 -> 0.3 A, 100 ns; nominal + IDX 0/130/381/511; KS 1/10 | settle <= 3 cycles, overshoot < 50 % of droop | 1.0 V droop 17.0-21.2 mV (KS 10), 52.0-55.3 mV (KS 1); 1.2 V 10.8-12.6 / 25.9-27.0 mV; overshoot 0 % in all 40 edges; at most 1 extremum > 1 mV | PASS | `S13_step_SIM005.json`, `waveforms/S13_step_SIM005.png` |
| S9 | averaged S5 (i) KS 10 and the S12 switching run | report vs REQ-015 (~3.9 W [E]) | P_in **3.887 W** (switching, TE 1u) / 3.908 W (averaged TE 100n); P_VIN5 3.582 W; loads 3.405 W (1.0 V 1.505, 1.8 V 1.208, 1.2 V 0.445, 3.3 V 0.248 W); I_in avg 0.777 A, peak 4.27 A (single-sample, numerical); input path loss (D1+F1) 0.31 W; modelled PMIC efficiency 95.5 % (conduction only) | REPORTED | `S12_norm_sw_SIM005.log`, `S5_avg_i_SIM005.log` |

## 3. Notes

### 3.1 S7-KS1: the 0.955 V aim and the 1.2 V rail at KS 1 (F-1/F-2 closure)
CD_008 adds C44 + R99 (1.0 V) and C79 + R100 (1.2 V). At the nominal set-point (VSM 1.00) the KS 1 stimulus (i) minimum over 64 corners, now including the ceramic ESR x2 + L5/L6 DCR x1.3 bit that SIM_004 did not cover, is **0.95573 V** (J68: ceramic C x0.8, L5/L6 x1.2, ESR/DCR bit, polymer and damper resistances low). Without the new bit the worst is 0.95612 V (J4). Both match the designer's scratch values (0.95573 / 0.95612 V) to < 10 uV. The 0.955 V aim holds with 0.73 mV to spare. Margin to the 0.95 V window: 5.73 mV, which meets the C-4.11.4 b rule (>= 3 mV) that covers the KS 1 Zout excess.
VDD_1V2 at KS 1 is now 1.17301 V minimum (SIM_004: 1.1352 V), +33 mV to 1.14 V. The R100 sweep shows the 1.2 V minimum barely depends on R100 (1.1730-1.1739 V for 5-20 mohm). The capacitance does the work, not the damping value.
With set-point -2 % (VSM 0.98), every corner is below 0.95 V on the 1.0 V rail (0.93566-0.94 V). The 1.2 V rail stays in window (1.14901 V). This is the open PDN-5 item: the behavioural KS 1 bound together with the -2 % accuracy limit cannot hold 0.95 V. It needs TI loop data or the first-board acceptance test.

### 3.2 Start-up (S1) against the revised criterion
All 26 start-up cases release NRESET 11.645-11.813 ms after the last PGOOD. The VDD_1V0_RF peak before NRESET is 1.0572 V (SLEW 3.8 mV/us) and 1.0615 V (4.4 mV/us) at KS 1, and 1.0620 V with maximum capacitance (ceramic C x1.0, all polymer ESR 10 mohm). These are higher than SIM_004 (1.050/1.054 V), as CD_008 predicted, but 58 mV below the revised 1.12 V criterion (80 % of the SWRS219F 7.1 abs max 1.4 V). After NRESET the rail stays at 0.95646-1.0205 V, including the first chirp burst at 20.2 ms (the 0.9565 V low point is the KS 1 chirp droop, the same as S5). VDD_1V2 peaks at 1.2328 V (limit 1.32 V). Inrush with the C44 and C79 additions: Buck2 3.388 A + 0.22 A = 3.61 A, which is 96 % of the 3.76 A (80 % of ILIM_FWD min) limit, so the margin is only 0.15 A. Buck1 0.591 + 0.39 = 0.98 A (53 % of the 1.84 A limit); Buck3 1.373 + 0.32 = 1.69 A. The model has no load on the rails during soft start except 100-330 ohm bleeders; the designer's hand worst case with full static load (86 % of ILIM) is not covered by S1. The VIN ramp (200 us vs 10 ms) changes only the regulator start voltage (2.75-2.81 V).

### 3.3 Buck1 loop and R100 (S13-1, S8)
Buck1 is in S13-1 for the first time. With C79 + R100 its behavioural PM is 50.9-63.0 deg over 256 corners x 2 loads (KS 10). The worst corner is ceramic C x1.0 (more capacitance lowers the crossover phase), R100 high (15.1 mohm incl. 5 mohm layout) and C79 ESR 25 mohm. The S8 sweep takes R100 to 20.15 mohm (15.15 + 5 layout) with ESR 25 mohm: 47.9 deg, still >= 45 deg but only 2.9 deg of margin. R100 must therefore not grow beyond about 20 mohm total (part + layout), and the C79 ESR must stay <= 25 mohm. At KS 1 the PM is >= 87.8 deg. VDD_1V2 Zout at KS 10 rises from 19.6 to 29.6 mohm with polymer ESR 25 mohm or R100 20 mohm (peak 150-220 kHz). There is no target for it; the transient margin (+33 mV at KS 1) covers it.

### 3.4 Stepped-run outliers, hung runs and raw extraction
LTspice 26.1.1 under Wine/muvm was much less stable than in SIM_004, with two openEMS jobs sharing the machine (load 8-9, 1.3 GB free RAM). About one stepped file in three stopped responding (`.log` frozen, usually at or after the last step) and was killed at the runner timeout. One file stopped with 'Iteration limit reached' and then ran normally on re-run. Handling, none of which was counted as a pass without data:
- Hung runs: the complete steps in the partial `.raw` were extracted with the same window definitions (`rawmeas.py`, `*.hung.rawmeas.json`). That extraction proved unreliable. MC (ii) run 58 from a hung raw was 40 mV high (1.0 V max 1.0395 V vs 0.9971 V in stimulus (i)), and several fac (i) hung-raw steps held impossible values. **Every step taken from a hung raw was therefore re-run as a single unstepped simulation**, and only the single-run value is used (`RR_*` logs; `agg.py` replaces the value).
- Stepped-run outliers with impossible values (for example the 3.3 V rail at 0 V or 3.8 V while unloaded, the 1.0 V rail at -0.09 V; KS1 v1 (ii) J46, KS1 (i) J45, fac (i) IDX 498/510/511) were re-run singly. All single runs are normal (for example J46: -0.0919 -> 0.96109 V; J45: 1.0 V max 1.0399 V, 1V2 max 3.41 -> 1.2238 V). This is the SIM_004 3.3 class of solver artifact.
- Check of the single-run method: S7KS1v1 (i) J48-J62 was run both as a stepped file and as 8 single runs, and the values agree to 1 uV.

### 3.5 Ripple and VDD_1V2
Table 7-2 margins are >= 9.6 dB at every corner (the worst is 1.0 V at the S4 AC-worst corner IDX 490, VIN 5.25 V, fsw 4.4 MHz). The VCO/CLK sub-filters attenuate the fsw band a further 45-50 dB. VDD_1V2 has no Table 7-2 entry. Its switching ripple is 2.5-3.5 mVpp, with a fundamental line of 325-592 uVrms at fsw (0.3 % of 1.2 V). The C79 R-C branch gives no attenuation at 4 MHz (its impedance there is ~R100 + ESR + ESL, 25-50 mohm, in parallel with the ceramics). The figure is reported for the designer to judge against any digital-rail limit.

### 3.6 Power (S9, REQ-015)
In the switching chirp run (KS 10, TE 1 us, 5 chirp periods, VIN 5.0 V) the barrel input power is 3.887 W. The averaged runs give 3.880-3.909 W, consistent with the about 3.9 W [E] estimate. Breakdown: input path D1 + F1 0.31 W; bucks deliver 3.42 W; loads 3.40 W. The modelled PMIC conversion efficiency of 95.5 % is not credible as a prediction. The behavioural buck has only RON 25 mohm and 21 mohm inductor DCR, with no switching, gate-drive, quiescent or core loss, so real PMIC loss will be higher (TI datasheet efficiency curves are typically 80-90 % at these loads [E, to be checked]). REQ-015 ('per TI EVM / datasheet power estimate') is therefore reported but not verified. It needs a datasheet-efficiency calculation or a bench measurement.

## 4. Findings and recommendations

No circuit change was made by simulation. Items for the **circuit-designer**:
1. **(major, open since SIM_002) PDN-5, VSM 0.98 at KS 1:** with the LP87524J -2 % set-point limit and the slow-loop bound, VDD_1V0_RF falls to 0.93566 V (all 64 VSM 0.98 corners < 0.95 V). This is not a CD_008 regression. It stays open until TI loop data or the first-board acceptance test is available (REQ-014 at the KS 1 bound).
2. **(minor) Buck2 inrush margin:** 3.61 A against the 3.76 A limit (96 %) at VIN 5.25 V, SLEW 4.4 mV/us, maximum C. Any further Buck2 capacitance or a faster slew would break the 80 % ILIM_FWD rule. The designer's full-static-load hand case (86 % of ILIM) is not simulated. Recommend that no capacitance is added to Buck2, and a first-board inrush check (C-4.13.7 list).
3. **(minor) Buck1 PM margin at the R100 / C79 ESR tolerance edge:** 47.9 deg at R100 20.15 mohm + ESR 25 mohm (limit 45 deg). Recommend stating R100 + layout <= 20 mohm and C79 ESR <= 25 mohm as a constraint (LC list), and keeping Buck1's AUTO/PFM behaviour (not modelled) on the first-board list.
4. **(minor) Start-up overshoot:** 1.0620 V before NRESET (KS 1, max C), within the revised 1.12 V criterion, but the criterion still needs user acceptance (CD_008 open question PDN-S1).
5. **(info) REQ-015:** power is reported, not verified (section 3.6).
6. **(info) VDD_1V2 ripple:** 2.5-3.5 mVpp / <= 592 uVrms at fsw, reported only (no Table 7-2 entry).
7. **(info) Numerical artifacts:** stepped-run outliers and hung-run raws were re-run singly (section 3.4). The S5-sw single-sample dip is numerical (section 2, S5-sw).
8. **NOT RUN (time):** S7 factorial stimulus (ii) (512), S7-KS1 VSM 0.98/1.02 stimulus (ii) (128); S10/S11 per the handoff. SIM_004 and SIM_005 show stimulus (ii) is never the worst case, but this is not evidence for CD_008.

## 5. Model limits
Behavioural LP87524J loop (TI loop data and the PDN-3 Cout ceiling still need the TI E2E answer; Buck1 now 131.4 uF and Buck2 736.4 uF nominal, both above the 100 uF COUT-TOTAL of SNVSAW2B 6.5); no PFM model for Buck1 (AUTO mode); generic passives (no vendor S-parameter or DC-bias models); IWR6843 load estimated; no PCB parasitics beyond the RPCB terms; no thermal model; efficiency from a conduction-loss-only buck. A pass here is not proof of hardware performance.

## 6. History (void for CD_008, comparison only)
- **SIM_004 (CD_007):** KS 10 full tolerance PASS (1.0 V worst 0.96024 V); KS 1 FAIL: VDD_1V2 1.1352 V (< 1.14) at ceramic C x0.8, 0.955 aim missed (0.95469 V), start-up overshoot 1.050-1.054 V. Zout KS 10 11.99-14.59 mohm; Buck2/3 PM >= 54.9/50.8 deg (Buck1 not analysed). Not run: S4, ripple, S8, S12, S13-3, S9.
- **SIM_003 (CD_005):** nominal/AC/loop-gain sets only; tolerance runs produced no data (runner timeout, full disk); Zout 22.0 mohm (KS 10) vs 16.7 target; switching spikes later shown numerical.
