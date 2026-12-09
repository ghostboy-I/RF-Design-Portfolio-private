# Simulation Results - SIM_007: G4 record set for variant Vb (2 oz inner L3, local sense)

> **SUPERSEDED** by `simulation_results_sim010.md` (CD_018/CD_019 netlist). Kept for traceability; see `INDEX.md`.

**Circuit revision 0.5-draft, CD_014, variant Vb** (user-approved LC-1/LC-2 fix). Source netlist `circuit_design/pdn.cir` sha256 `6e847ea8be32ae34f1e1aa8f78fdc3e7bc7bdc097950abfbc30e8bde8ca4784c`, re-checked 2026-12-06. It is identical to the SIM_006 copy, so `pdn_template08.cir` (SIM_006 `mktemplate08.py`, parameterisation only) is reused unchanged.
Vb switches: `RS1=0 RS2=0 RPCB10V=0.289m RPCB12V=0.85m RSNS=50m`. R47 (local) fitted, R48 DNP, RS1L fitted.
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode (`-b`) via `tools/ltspice/run_simulation.py` under Wine/muvm. No ngspice cross-check. Runs 2026-12-06/07.
**Method:** single-point netlists only (no `.step` in any of the 103 netlists; `gen09.py` asserts this). One LTspice call at a time in the foreground (`one.py`). Every log was checked for `Total elapsed` (one re-run allowed). Every `.raw` was deleted after extraction (0 left). An exit code of 0 was never taken as a pass: every value comes from `.meas` or raw extraction.
Files: `ltspice/sim007/` contains netlists/ (103), logs/ (incl. `queue.txt`, `crashes.txt`), scripts/ (`gen09.py` plus the SIM_006 helpers), data/ (JSON plus decimated waveforms `.npz`), and plots `S71_corners_Vb_SIM007.png`, `S73_startup_Vb_SIM007.png`, `S74_rip_Vb_SIM007.png`, `S75_zout_Vb_SIM007.png`.

**Model status (unchanged from SIM_005/006):** the LP87524J model is a behavioural voltage-mode PI loop (KS 10 = calibrated, KS 1 = slow-loop bound). It is not TI's current-mode loop. The FB input is ideal. Passives are generic (CAPR R-L-C). Copper is lumped R + L. The IWR6843 load is estimated (stimulus (i)). The PGOOD block `Bok`/`Bdb` models the window and the 11 ms rising debounce, **but not the 4-10 us falling-edge deglitch**: `Bdb` only discharges with a 1 ms time constant, so a 20 us excursion never releases NRESET in the model (see section 3).

## 0. Run integrity
| Set | Runs | Result |
|---|---|---|
| S7-1 KS 1, all 64 SIM_005 S7-KS1 corners (J 0-126 even) | 64 | 64/64 complete |
| S7-1 KS 10, SIM_006 corners J 0 4 6 22 68 70 90 126 | 8 | 8/8 complete |
| S7-2 loop gain (single points) | 14 | 14/14 |
| S7-3 start-up, max C and nominal C x KS 1/10 | 4 | 4/4 |
| S7-4 ripple (switching 4 MHz) | 1 | 1/1 |
| S7-5 Zout (single points) | 12 | 12/12 |

There were 0 LTspice crashes and 0 truncated logs. `crashes.txt` holds 2 entries for J004 caused by a netlist syntax error in my own first `.meas` append, which landed before `.ends`. I fixed it in `gen09.py`, deleted every SP71 log and re-ran the whole S7-1 set with the final netlists. One timeout-killed run (KS 10 J070) left an orphan LTspice process that overlapped the start of its re-run for a few seconds. Its re-run log is complete and its values match the SIM_006 J70 trend; this is noted for completeness.
**Reproduction:** every overlapping Vb point reproduces SIM_006 to the printed digits: J68 KS 1 1V0 0.95609 V, VDD_1V2 min 1.17216 V, Buck1/2/3 worst PM 47.98/58.22/55.27 deg, Zout 10.79/13.12 mohm, max-C start-up 1.06210 V, ripple 2.520 uVrms.

## 1. Pass/fail per requirement (rev 0.5-draft PDN, variant Vb)

| Test ID | REQ | Config | Limit | Measured | P/F | Evidence |
|---|---|---|---|---|---|---|
| S7-1a | REQ-014 | 64 corners, KS 1, VIN 4.75 V, TE 100 ns, stim (i) | VDD_1V0_RF >= 0.95 V (aim 0.955), <= 1.05 V | min **0.95609 V (J68)**, 0/64 below 0.955; max 1.02041 V (J4) | PASS | `logs/SP71_Vb_KS1_J*`, `data/S71_SIM007_summary.json`, `S71_corners_Vb_SIM007.png` |
| S7-1b | REQ-014 | same | VDD_1V8_RF / VCO / CLK 1.71-1.90 V | 1V8 1.77463-1.80917; VCO >= 1.76957; CLK >= 1.77157 V (J84) | PASS | same |
| S7-1c | REQ-014 | same | VDD_1V2 1.14-1.26 V (SIM_005 KS 1 aim >= 1.145) | 1.17216 (J0) - 1.19958 V | PASS | same |
| S7-1d | REQ-014 | same | VDD_3V3 3.135-3.465 V | 3.29910-3.29998 V | PASS | same |
| S7-1e | REQ-014 | 8 corners, KS 10 | as above | 1V0 0.98345-1.01109; 1V8 >= 1.78106; VCO >= 1.77488; 1V2 >= 1.18661 V | PASS | `logs/SP71_Vb_KS10_*` |
| S7-1f | REQ-014 (rail monitoring / reset integrity) | 64 corners KS 1; FB_B2_S vs LP87524J UV threshold (VSET -40 mV typ = 0.960 V; -29 mV worst = 0.971 V) and the 4-10 us deglitch | no excursion longer than the deglitch | FB_B2_S min 0.95902 V (J4); **62/64 corners below 0.960 V for up to 24.5 us; 64/64 below 0.971 V for 48.9-50.0 us**, one excursion per burst onset (no second dip) | **FAIL (KS 1 bound)** | `TLO_FB2_*`, `DIP1_FB2_0971` in `logs/SP71_*` |
| S7-1g | same | 8 corners KS 10 | same | FB_B2_S min 0.99100 V (20 mV above the worst 0.971 V threshold); 0 us below either threshold; FB_B1_S min 1.18746 V | PASS | `logs/SP71_Vb_KS10_*` |
| S7-2 | REQ-014 | loop gain single points: nominal LD 0/1; SIM_006 worst cases per buck (wB1, wB1 LD 1, wB2, wB3, plus KS 1 worst) | PM >= 45 deg, GM >= 10 dB if there is a -180 crossing | KS 10: B1 **47.98 deg** (fc 174 kHz, R100 20.15 mohm, ESR 25 mohm, L5 0.8, 0.3 nH), nominal 59.25; B2 **58.22 deg** (wB2), nominal 70.94; B3 55.27 deg; one 0 dB crossing each, no -180 crossing (GM inf). KS 1: B1 >= 91.75, B2 >= 96.27, B3 >= 102.69 deg | PASS (re-confirms SIM_006 Vb exactly) | `data/SP72_*_margins.json` |
| S7-3a | REQ-014 | start-up, max C (ceramic x1.0, polymer ESR 10 mohm), VIN 0->5.25 V in 200 us, SLEW 4.4 mV/us | 1V0 <= 1.12 V before NRESET; 0.95-1.05 V after; VDD_1V2 <= 1.32 V; NRESET margin >= 10 ms; inrush IL2 + 0.22 <= 3.76 A | KS 1: pre 1.06210 V, post 0.95683-1.02072 V, 1V2 max 1.23273 V, margin 11.645 ms, IL2 3.389 A. KS 10: pre 1.01857, post 0.98580-1.00940, 1V2 1.21262, margin 11.645 ms, IL2 3.357 A | PASS (levels, timing, inrush) | `logs/SP73_maxC_*`, `data/SP73_maxC_*_s63.json`, `S73_startup_Vb_SIM007.png` |
| S7-3b | REQ-014 | start-up, nominal C, VIN 0->4.75 V in 10 ms, SLEW 3.8 mV/us | same | KS 1: pre 1.05729, post 0.98418-1.02064, 1V2 1.23206, margin 11.808 ms, IL2 2.912 A. KS 10: pre 1.01590, post 0.98930-1.00956, margin 11.645 ms, IL2 2.855 A | PASS (levels, timing, inrush) | `logs/SP73_nom_*` |
| S7-3c | REQ-014 (reset integrity) | max C, KS 1, first chirp burst at 20.2 ms with NRESET already high (17.63 ms) | PGOOD must not drop | FB_B2_S < 0.960 V for **21.3 us** (one run), < 0.971 V for **48.3 us**; FB_B2_S min 0.95929 V; model V(OK) low for 21.3 us (3 transitions), NRESET held only because the model has no falling deglitch | **FAIL (KS 1 bound)** | `data/SP73_maxC_Vb_KS1_SIM007_s63.json` |
| S7-3d | same | max C and nominal C, KS 10 | same | FB_B2_S min 0.99213 / 0.99202 V after 19 ms, 0 us below thresholds, 1 PGOOD transition | PASS | `data/SP73_*_KS10_*_s63.json` |
| S7-3e | info | nominal C, KS 1 | - | The burst (fixed at 20.2 ms by the bench) arrives **before** NRESET (24.20 ms); 18.6 us below 0.960 V. On the real part this restarts the 11 ms PGOOD_SET_DELAY (NRESET later by about 11 ms) and does not cause a reset. This is a bench artefact (U1 cannot chirp while in reset) | info | `data/SP73_nom_Vb_KS1_SIM007_s63.json` |
| S7-4 | REQ-014 | switching 4 MHz, VIN 5.0 V, 0.35-0.6 ms | Table 7-2 fsw-band margin >= 6 dB; not worse than V0 by > 20 % | 1V0_RF 2.520 uVrms (+12.8 dB), 1V8_RF 2.624 uVrms (+13.9 dB), VCO/CLK 0.009 uVrms (+62.8 dB); pp: 1V0_RF 0.326 mV, 1V8_RF 0.340, VDD_1V2 2.673, VB1 3.007, VB2 3.300, 3V3 14.08 mVpp | PASS | `data/S74_rip_*`, `S74_rip_Vb_SIM007.png` |
| S7-5 | REQ-014 | Zout single points, SIM_006 K indices 1 2 4 5 8 9 | VDD_1V0_RF <= 16.7 mohm (KS 10); 1V8 <= 90 mohm; 1V2 report | KS 10: 1V0 10.79 (K4) - **13.12 mohm (K2)**, nominal 11.80, +0.3 nH 11.84; 1V8 52.59-53.44; 1V2 20.46-30.40 mohm. KS 1: 1V0 33.73-34.25 (C-4.11.4 b, as SIM_005/006), 1V2 40.65-43.83 | PASS (KS 10) | `data/SP75_*_z.json`, `S75_zout_Vb_SIM007.png` |

REQ-013 (input) and REQ-015 (power) were not re-run because Vb changes only plane resistance (copper loss < 5 mW, see SIM_006). VIN_5V min over S7-1 is 4.307 V.

**Summary for REQ-014 (Vb):** with the calibrated loop (KS 10), every rail-window, loop, Zout, start-up and ripple test passes and the PGOOD window keeps 20 mV margin. **With the KS 1 slow-loop bound the rail windows still pass, but the Buck2 FB node crosses the LP87524J undervoltage threshold for 18-50 us at every burst onset, which is longer than the 4-10 us PGOOD deglitch. On hardware this would pull NRESET low.** REQ-014 is therefore **not fully verified**. The result depends on which loop bound represents the real LP87524J, and that is still open (TI loop data, PDN-3).

## 2. PGOOD deglitch check (LP87524J-Q1, SNVSAW2B, `docs/datasheets/LP87524J-Q1_datasheet.pdf`, pdftotext)
- Electrical characteristics, "Output voltage monitoring for PGOOD pin": UV threshold **-40 mV typ (-53 min, -29 max)** relative to VVOUT_DC; OV +50 mV (39-64). "Deglitch time during operation and after voltage change": **4 us min, 10 us max**. Debounce at enable 4-10 us (PGOOD_SET_DELAY = 0) or 10/11/13 ms (= 1).
- Section 7.3.7.1: "The filtering time for invalid output voltage is always typically 7 us and for valid output voltage the filtering time is selected with PGOOD_SET_DELAY".
- Table 7 (Digital Signal Filtering): PGOOD pin (voltage monitoring), FB_B0/FB_B1/FB_B2/FB_F3, falling-edge debounce **4 to 8 us**.
- Table 6: "Output voltage spikes (overvoltage or undervoltage) ... outside voltage window longer than debounce time -> Inactive".
- J-variant defaults (schematic_design.md, from SNVSAW2B): PGx_SEL = 0x1 (voltage) on all four bucks, PGOOD_WINDOW = 1, PGOOD_SET_DELAY = 1 (11 ms). schematic_design.md step 7: "PGOOD pulls NRESET low (deglitch 4-10 us)".

**Comparison with the dip:**

| Case | Below 0.960 V (typ UV) | Below 0.971 V (worst UV) | vs 4-10 us deglitch |
|---|---|---|---|
| S7-1 KS 1, 64 corners | 0-24.5 us (62/64 > 0) | 48.9-50.0 us (64/64) | exceeds it at every corner at the worst threshold |
| S7-3 max C KS 1 (after NRESET) | 21.3 us | 48.3 us | exceeds it |
| S7-1 / S7-3 KS 10 | 0 | 0 (min 0.991 V) | OK, 20 mV margin |

There is a second trough about 80 us later at 0.9724 V (max C, KS 1), only 1.4 mV above the worst threshold.
**Conclusion:** SIM_006 F-3 said "the debounce holds NRESET". That statement holds only for the model. The 11 ms debounce applies to the valid (rising) edge only. An invalid excursion is filtered for only 4-10 us (typ 7 us), and the KS 1 dips are 2-12 times longer. If the real loop is as slow as KS 1, PGOOD goes inactive, NRESET goes low and stays low for at least the 11 ms PGOOD_SET_DELAY, and the IWR6843 resets at the first chirp burst and at every idle-to-burst transition. With the calibrated KS 10 loop there is no excursion. **I record this as an unresolved major risk, not a confirmed hardware failure.** A model correction is also needed: `Bdb` should implement the 4-10 us falling deglitch so that later runs show the NRESET consequence directly.

## 3. Findings
- **F-1 (major, REQ-014):** at the KS 1 bound, FB_B2_S drops below the LP87524J PGOOD UV threshold for 18-50 us at every burst onset (more than the 4-10 us deglitch), so PGOOD would assert NRESET. The cause is the burst load step on Buck2 with the slow loop: the dip is at the buck node (local sense), and the 2 oz copper does not affect it. The same dip was present in V0/SIM_006. Corrective options for the circuit-designer (no architecture change by me): (a) obtain TI loop data or bench evidence (E2E, PDN-3) to retire the KS 1 bound; (b) mask Buck2 from PGOOD (PG2_SEL = 0x0 by I2C at boot) or decouple NRESET from LP87524J PGOOD (for example a supervisor with a longer glitch filter); (c) reduce the Buck2 burst droop (more VB2 bulk or a softer load-step profile from the chirp configuration); (d) use the OTP/I2C PGOOD_WINDOW = 0 (UV only does not help a UV dip, so it is listed only to exclude it).
- **F-2 (minor, model):** the PGOOD model has no falling-edge deglitch. Add one (for example a 7 us filter on V(OK) driving NRESET pull-down with an 11 ms re-arm) before the next G4 run.
- **F-3 (info):** in the nominal-C bench the burst starts before NRESET, so it lengthens the reset delay by about 11 ms on hardware. The NRESET-to-chirp timing should come from firmware, not the bench.
- **F-4 (info):** all Vb results reproduce SIM_006. Buck1 PM margin is 2.98 deg at the R100 20.15 mohm / ESR 25 mohm corner (unchanged).

## 4. Model limits
These are the same limits as SIM_006 section 6, plus the missing PGOOD falling deglitch. Results are consistency checks under the modelled conditions. They do not prove hardware performance, and they do not approve manufacturing.
