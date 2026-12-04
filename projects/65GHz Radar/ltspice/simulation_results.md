# Simulation Results - 65GHz Radar PDN (SIM_001)

**Label: rev 0.3 pre-G3 exploratory.** G3 is not approved; these results were run to the G4 standard to settle PDN-2/PDN-3 before the G3 decision. They are not a G4 approval and do not approve anything for manufacture.

| Item | Value |
|---|---|
| Circuit revision | 0.3 (CD_002, `circuit_design/pdn.cir`, copied unchanged to `ltspice/pdn/pdn_rev0.3_orig.cir`) |
| Simulator of record | **LTspice 26.1.1 for Windows** (first line of every log), batch mode under Wine/muvm, via `tools/ltspice/run_simulation.py` |
| ngspice cross-check | not run (optional per standards) |
| Netlist source | `ltspice/pdn/pdn_template.cir` + `ltspice/pdn/gen.py` (all scenario netlists regenerated from it; rev 0.3 values) |
| Scope | simulation_handoff.md part (a), PDN-S1..S9. Part (b) openEMS is out of scope. |
| Date | 2026-12-03 |

**Overall verdict for REQ-014 (rails and noise): FAIL.** The 1.0 V RF rail (PDN-2) leaves its 0.95-1.05 V window under chirp load steps at the tolerance corners, and no single Buck2 setpoint fixes it. Details below and in `failure_analysis.md`.

## 1. Model validation

| Model | Class | Calibration / evidence | Missing (limits every conclusion below) |
|---|---|---|---|
| LP87524J-Q1 bucks | **behavioural** | ripple: 4.03 mVpp vs 4 mVpp datasheet [CAL_RIPPLE]; load step: -43/+42 mV vs +/-40 mV datasheet [CAL_LOOP] | TI current-mode loop and compensation, PFM, phase interleave, dead time, switching/quiescent losses, current limit, UVLO, PGOOD comparator dynamics |
| Ceramic capacitors | generic R-L-C at assumed DC-bias C [E] | none (vendor models not available here) | frequency-dependent ESR/C, SimSurfing models |
| C33/C52 polymer | generic 100 uF / 40 mohm / 1.5 nH | none | KEMET K-SIM model |
| FB1-FB4 beads | generic low-frequency R-L // R | none | DC-bias saturation (FB1 carries 2 A), resistive HF region, vendor model; candidate parts are [U] |
| IWR6843 loads | behavioural current sources [E] | none (datasheet gives only Table 7-3 maxima / Table 7-4 averages) | real chirp current shape, on-die/package decoupling |
| D1, F1 | idealised (0.35 V + 0.15 ohm; 0.12 ohm) | none | Schottky exponential I-V, PTC thermal behaviour |
| PCB | 3 mohm series only | none | plane inductance, magnetic coupling of L3/L4, ground return |

A passing number here shows the network behaves under these models. It is not proof of hardware performance.

### 1.1 Calibration (done before judging any result)

| Test | Configuration | Expected (datasheet [V]) | Measured (.meas) | Decision | Log |
|---|---|---|---|---|---|
| CAL_RIPPLE | 1 buck, Vin 3.7 V, 1.0 V, 2 x 22 uF (20 uF eff), ESR 1 mohm, 0.5 A, step ESL 0.3-1.0 nH | 4 mVpp typ | VPP_RAW 1.68 / 2.85 / 3.25 / 3.64 / **4.03** / 4.42 mVpp at ESL 0.3 / 0.6 / 0.7 / 0.8 / **0.9** / 1.0 nH (20 MHz BW: 3.92 mVpp at 0.9 nH) | **ESLB = 0.9 nH per buck capacitor** | `cal_ripple_rev0.3.log` |
| CAL_LOOP | averaged buck, Vin 3.7 V, 1.0 V, 2 x 22 uF, 0.1 -> 2 A 1 us | +/-40 mV (Cout assumed 2 x 22 uF [E]) | KS 1 (CD_002 loop): **-133 / +116 mV**; KS 5: -63/+60; **KS 10: -43 / +42 mV**; KS 20: -29/+28 (RI 0.005-0.05 changes < 1 mV) | **KS = 10 (KP 20, KI 2e5)** is the default; KS = 1 kept as slow-loop sensitivity | `cal_loop_rev0.3.log`, `cal_loop2_rev0.3.log` |

The CD_002 loop was about 3x too slow, so any CD_002-loop droop number is pessimistic. With the calibrated ESL, the single 22 uF local capacitor of the design gives a larger buck-node ripple than the datasheet bench (see S2).

## 2. Results per test

PASS/FAIL uses the handoff limits. "KS 10" = datasheet-calibrated loop (results of record); "KS 1" = CD_002 loop (sensitivity).

### S0 - DC operating point (REQ-014; settled averaged transient, `.op` does not converge with the behavioural integrators)

Config: VUSB 5.0 V, maximum loads (1.0 V 2.0 A, 1.8 V 0.75 A + VCO 0.05 + CLK 0.03 A, 1.2 V 1.0 A, 3.3 V 0.075 A). Log `S0_op_rev0.3.log`.

| Net | Expected (handoff a.3) | Measured (AVG 1.3-1.5 ms) | Result |
|---|---|---|---|
| VIN_5V | 4.4-4.6 V at 0.5 A | **4.325 V at 1.205 A** input (VIN_OR 4.469 V) | in range for the PMIC (2.8-5.5 V); see S9 for the current |
| VDD_3V3 | 3.30 V | 3.300 V | PASS |
| VDD_1V2 | 1.20 V | 1.200 V | PASS |
| VDD_1V0_RF | 1.000 - 0.018 V | **0.9800 V** (bead + PCB drop 20.0 mV) | inside window, 30 mV DC margin at nominal setpoint |
| VDD_1V8_RF / VCO / CLK | 1.80 - 0.021 V | 1.7759 / 1.7709 / 1.7729 V (drop 24.1 mV) | PASS |
| Input current | 0.49-0.52 A | **1.205 A** | see S9: the load set is the Table 7-3 maximum, not the Table 7-4 average |

### S1 - Start-up and sequencing (REQ-014, SWRS219F 7.12.1)

Config: averaged bucks, soft start 200 us to 0.35 V then 3.8 mV/us, delays B3 0 / B2 2 / B0 5 / B1 5 ms, VUSB 0 -> 4.75/5.0/5.25 V in 200 us, pre-reset load about 10 mA per rail [E], loads on at 20 ms. Logs `S1_startup_KS10_rev0.3.log`, `S1_startup_KS1_rev0.3.log`. Waveforms `waveforms/S1_startup_KS10_rev0.3.png`, `waveforms/S1_startup_zoom_rev0.3.png`.

| Measurement | Expected | KS 10 (4.75 / 5.0 / 5.25 V) | KS 1 | Result |
|---|---|---|---|---|
| T_1V8_OK (VB3 >= 1.76 V) | ~0.6 ms | 0.571 ms | 0.571 ms | |
| T_1V0_OK (VB2 >= 0.96 V) | ~2.6 ms | 2.361 ms | 2.362 ms | |
| T_1V2_OK | ~5.5 ms | 5.413 ms | 5.413 ms | |
| T_3V3_OK | ~5.9 ms | 5.966 ms | 5.966 ms | |
| T_NRST (NRESET crosses 1.57 V) | 16-19 ms | **17.611 ms** (all VUSB) | 17.611 ms | PASS |
| T_NRST - last PGOOD-OK | >= 10 ms | **11.645 ms** | 11.645 ms | PASS |
| NRESET max before 15 ms | low | 3.3 mV | 3.3 mV | PASS |
| Pin rails at T_NRST | inside windows | 3.300 / 1.200 / 0.9999 / 1.7997 (RF, VCO, CLK) V | same | PASS |
| Pin entry into REQ window (TWIN) | before T_NRST | 1.8 V 0.562 ms, 1.0 V 2.360 ms, 1.2 V 5.408 ms, 3.3 V 5.933 ms | same | PASS |
| Overshoot during start-up (max 0-20 ms) | < window max | 3.302 / 1.2028 / 1.0081 / 1.8021 V | 3.306 / 1.2077 / 1.0183 / 1.8159 V | PASS |
| Buck inductor peak after VIN_5V > 2.8 V (raw post-processing, informative) | < ILIM | B2 0.714 A, B3 0.597 A, B0 0.069 A, B1 0.139 A | B2 0.703 A, B3 0.598 A | PASS (190 uF soft-start inrush is small) |
| USB input current peak (raw, informative) | | 1.36 / 1.42 / 1.49 A | same | observation O-3 |

Interpretation: sequencing and the PGOOD -> NRESET chain meet SWRS219F 7.12.1 ("all rails stable before reset release") with 11.6 ms margin. The model's delays are referenced to VUSB start, not to EN1, and the PGOOD debounce is the typical 11 ms (10-13 ms [V]); the margin covers the 10 ms minimum. The 2.8 A Buck3 peak near t = 38 us happens at VIN_5V = 0.26 V, below the PMIC UVLO that the model does not implement, so it is a model artefact and is excluded. After 20 ms the chirp loads show the same 1.0 V droop as S5 (KS 10: min 0.9522 V; KS 1: min 0.9251 V).

### S2 / S3 / S6 / S7 / S8 - Steady-state ripple at the U1 pins vs Table 7-2 (REQ-014)

Method: switching bucks (Gear, 1 ns max step, double-precision raw), static loads (1.0 V 0.6 A, 1.8 V 0.30 + 0.05 + 0.03 A, 1.2 V 0.3 A, 3.3 V 0.075 A), no chirp. Blackman FFT over 0.35-0.60 ms (1000 switching periods, 4 kHz bins) after removing DC and linear drift (`rawfft.py`); values are rms per spectral line. Limit rule per handoff S2: Table 7-2 values at their frequencies, the lower-frequency neighbour between table points, and **11 / 13 uVrms over the whole fsw band 3.6-4.4 MHz**; above 6.6 MHz the 6.6 MHz value is extended (assumption: the table stops there). The red limit line in the PNGs draws the literal table; the margins use the fsw-band rule. `.meas PP` and `.four` results are in each log.

| Test | Config | Buck node pp VB2 / VB3 | VDD_1V0_RF at fsw (limit 11 uVrms) | VDD_1V8_RF at fsw (limit 13 uVrms) | VCO / CLK at fsw | Other Table 7-2 frequencies, min margin (all 4 pins) | Result vs limit | 6 dB target | Log / spectrum |
|---|---|---|---|---|---|---|---|---|---|
| S2 | fsw 4.0 MHz, VUSB 5.0 V, nominal | 10.2 / 10.8 mVpp | 4.36 uVrms (+8.0 dB) | 9.47 uVrms (+2.7 dB) | 0.035 / 0.035 uVrms | +55 dB | PASS | 1.0 V met, 1.8 V **missed** | `S2_ripple_nom_rev0.3.log`, `waveforms/S2_ripple_nom_rev0.3_fft.png` |
| S3 | fsw 3.6 MHz | 10.4 / 11.0 mVpp | 3.90 uVrms (+9.0 dB) | 8.29 uVrms (+3.9 dB) | 0.038 / 0.038 uVrms | +55 dB | PASS | 1.0 V met, 1.8 V **missed** | `S3_ripple_f3m6_rev0.3.log`, `waveforms/S3_ripple_f3m6_rev0.3_fft.png` |
| S3 | fsw 4.4 MHz | 10.1 / 10.6 mVpp | 4.86 uVrms (+7.1 dB) | 10.73 uVrms (+1.7 dB) | 0.032 / 0.032 uVrms | +55 dB | PASS | 1.0 V met, 1.8 V **missed** | `S3_ripple_f4m4_rev0.3.log`, `waveforms/S3_ripple_f4m4_rev0.3_fft.png` |
| S6 | VUSB 4.75 V | 9.7 / 10.2 mVpp | 4.32 uVrms (+8.1 dB) | 9.13 uVrms (+3.1 dB) | 0.033 / 0.033 uVrms | +58 dB | PASS | 1.0 V met, 1.8 V **missed** | `S6_ripple_v475_rev0.3.log`, `waveforms/S6_ripple_v475_rev0.3_fft.png` |
| S6 | VUSB 5.25 V | 10.7 / 11.3 mVpp | 4.40 uVrms (+8.0 dB) | 9.77 uVrms (+2.5 dB) | 0.036 / 0.036 uVrms | +52 dB | PASS | 1.0 V met, 1.8 V **missed** | `S6_ripple_v525_rev0.3.log`, `waveforms/S6_ripple_v525_rev0.3_fft.png` |
| S7 | worst corner: VUSB 5.25 V, fsw 4.4 MHz, caps -20 %, bead L -30 %, ESR x2, Ppoly 80 mohm | 11.6 / 12.6 mVpp | 6.30 uVrms (+4.8 dB) | 13.73 uVrms (-0.5 dB) | 0.077 / 0.077 uVrms | +51 dB | **FAIL** (1.8 V) | 1.0 V **missed**, 1.8 V **missed** | `S7_ripple_wc_rev0.3.log`, `waveforms/S7_ripple_wc_rev0.3_fft.png` |
| S8 | C33/C52 removed | 10.2 / 10.8 mVpp | 4.76 uVrms (+7.3 dB) | 10.84 uVrms (+1.6 dB) | 0.040 / 0.040 uVrms | +57 dB | PASS | 1.0 V met, 1.8 V **missed** | `S8_ripple_noC33_rev0.3.log`, `waveforms/S8_ripple_noC33_rev0.3_fft.png` |

Credibility check (`ripple_xcheck.py`, nominal S2): pin line = buck-node line x |H(f)| from S4 agrees within 0.0 dB at fsw, +0.1 dB at 2 fsw, +0.5 dB at 3 fsw for VDD_1V0_RF and VDD_1V8_RF, so the uV-level transient numbers are not numerical noise. The numerical floor is about 0.01 uVrms.

Interpretation:
- The buck-node ripple with the calibrated model is 9.7-12.6 mVpp (2.35 / 3.38 mVrms fundamental on Buck2 / Buck3), not the 4-4.5 mVpp of C-3. The datasheet's 4 mVpp is measured with 2 x 22 uF; the design has one 22 uF per buck, so the ESL step is not shared. This is the main reason the 1.8 V margin is smaller than the closed-form 7.5 dB.
- VDD_1V0_RF passes in every run; margin 7.1-9.0 dB, but only 4.8 dB at the worst corner (below the 6 dB target).
- **VDD_1V8_RF passes the limit only at nominal and below the 6 dB target in every run (1.6-3.9 dB), and fails by 0.5 dB at the worst corner** (F-5). Note that the worst corner sits at fsw = 4.4 MHz, where the literal Table 7-2 entry is 19 uVrms (2.8 dB margin); the fail is under the handoff's conservative fsw-band rule.
- VDD_1V8_VCO / CLK are 44-52 dB below the limit (FB3/FB4 attenuate the 4 MHz line by about 49 dB), so the switching ripple at the VCO and clock pins is not a concern. Their sub-filter resonance near 250 kHz (F-3) matters for load-generated noise, not for buck ripple.
- No spectral content at 137.5 kHz-2.2 MHz other than numerical floor in the no-chirp window (forced PWM, fixed frequency in the model). Chirp-induced lines are reported in failure_analysis.md O-1.
- Not modelled: magnetic coupling of L3/L4 into the filters, ground-return noise, real capacitor ESR(f). These normally add ripple, which is why the 6 dB target exists.

### S4 - Filter transfer and impedance (REQ-014; AC, buck = ideal source + 3 mohm)

Log `S4_ac_rev0.3.log` (33 steps: 3 modes x 11 corners), summary `ltspice/pdn/S4_ac_rev0.3_summary.json`, plot `waveforms/S4_ac_rev0.3.png`.

| Quantity | Limit | 1.0 V nominal | 1.0 V worst corner | 1.8 V nominal | 1.8 V worst corner | Result |
|---|---|---|---|---|---|---|
| H at 3.6 / 4.0 / 4.4 MHz | <= -41.3 dB (1.0 V), <= -43.1 dB (1.8 V) | -55.8 / -54.9 / -54.1 dB | -52.1 dB at 4.4 MHz (caps -20 %, L -30 %, ESR x2, Ppoly 80 m) | -52.5 / -51.4 / -50.4 dB | -47.2 dB at 4.4 MHz (no C52, caps -20 %, L -30 %) | PASS (>= 4.1 dB margin) |
| Filter peaking | <= 6 dB | +1.64 dB at 35.5 kHz | +2.69 dB (Ppoly 20 m); **+9.45 dB without C33** | 0 dB | +4.25 dB without C52 | PASS with C33/C52; **FAIL without C33** (S8, F-2) |
| Peak Z at U1 pins | record | 36.9 mohm at 52 kHz | 59.9 mohm (caps -20 %, L +30 %, Ppoly 80 m); 128 mohm without C33 | 32.0 mohm | 53.1 mohm; 94.8 mohm without C52 | recorded |
| VCO/CLK sub-filter V(VCO)/V(1V8_RF) | report | | | **+16.9 dB at 251 kHz** | +15.5 to +18.9 dB, 219-335 kHz | **F-3 (major)** |

The designer's closed form predicted +4.0 dB at 41 kHz (1.0 V) and -54.6 dB at 4 MHz; the simulation gives +1.6 dB at 35.5 kHz and -54.9 dB. The difference in peaking comes from the bead's 50 ohm parallel resistor and the C34-C41 ESR in the netlist.

### S5 - Load steps (REQ-014, PDN-2 critical check)

Loads [E]: 1.0 V 0.6 A static + 1.4 A chirp pulses (59.1 us of 89.1 us); 1.8 V 0.30 + 0.45 A, VCO 0.05 A, CLK 0.03 A; 1.2 V 0.3 -> 1.0 -> 0.1 A; 3.3 V 0.075 A. Windows 0.45-1.5 ms (averaged) / 0.45-1.0 ms (switching). Logs `S5_load_avg_rev0.3.log` (averaged, TE 1 us / 100 ns x KS 1/10/20), `S5_load_sw_rev0.3.log`, `S5_load_sw_te100n_rev0.3.log`. Waveforms `waveforms/S5_load_avg_rev0.3.png`, `waveforms/S5_load_avg_zoom_rev0.3.png`, `waveforms/S5_load_sw_rev0.3.png`.

Nominal parts, VUSB 5.0 V:

| Rail (limit) | KS 10, 1 us | KS 10, 100 ns | KS 1, 100 ns | KS 20, 100 ns | Switching KS 10, 1 us | Switching KS 10, 100 ns | Result (KS 10) |
|---|---|---|---|---|---|---|---|
| VDD_1V0_RF min (>= 0.95) | **0.9523** | **0.9522** | 0.9251 | 0.9542 | 0.9522* | 0.9522* | PASS, 2.2 mV margin (FAIL with CD_002 loop) |
| VDD_1V0_RF max (<= 1.05) | 1.0198 | 1.0199 | 1.0320 | 1.0189 | 1.0198* | 1.0200* | PASS |
| VB2_1V0 (buck node) min | 0.9897 | 0.9896 | 0.9466 | 0.9944 | | | |
| 1.0 V dynamic droop (chirp-end value - min) | 23.6 mV | 23.7 mV | 17.8 mV | 23.8 mV | | | |
| 1.0 V settling to within 5 mV of chirp-on value | 12.7 us | 12.2 us | 36.1 us | 10.8 us | | | |
| VDD_1V8_RF min / max (1.71-1.90) | 1.7730 / 1.7911 | 1.7730 / 1.7911 | 1.7599 / 1.7983 | 1.7738 / 1.7907 | 1.7730 / 1.7911* | | PASS |
| VDD_1V8_VCO min | 1.7645 | 1.7639 | 1.7543 | 1.7642 | | | PASS |
| VDD_1V8_CLK min | 1.7665 | 1.7660 | 1.7563 | 1.7662 | | | PASS |
| VDD_1V2 min / max (1.14-1.32) | 1.1816 / 1.2236 | 1.1804 / 1.2251 | 1.1415 / 1.2734 | 1.1870 / 1.2167 | 1.1798 / 1.2091* (to 1.0 ms) | | PASS |
| VDD_3V3 min (3.135-3.465) | 3.2999 | 3.2999 | 3.2991 | 3.3000 | | | PASS |

\* Switching-model cross-check (reltol 1e-3, 0.45-1.0 ms): values from the raw file interpolated on a 1 ns grid (`rawfilt.py`, `S5_load_sw*_rev0.3_filtered.json`), not from `.meas`. With reltol 1e-4 the switching run did not converge (0.979 ms, input-capacitor node; also with 10 nF package capacitance added). With reltol 1e-3 it converges but writes zero-duration duplicate-timestamp points at the load edges, so its `.meas` MIN/MAX (for example V10_MIN 0.28 V) are solver artefacts and are not used. The inductor current and the rail envelope are smooth, and the 1 ns-grid min/max agree with the averaged model to 0.1 mV. Pass/fail is taken from the averaged `.meas` results. The switching run also shows VIN_5V ripple of about 0.2 Vpp (20 ns median) with ns spikes down to 3.41 V, because the model switches all four bucks in phase with no interleave (the LP87524 phase relationship is not modelled [U]); VIN_5V stays above the 2.8 V PMIC minimum.

Interpretation: with the calibrated loop the buck node moves only about 10 mV; the pin droop is set by the passive FB1 + C30-C41 network (bead L and DCR against a 1.4 A step) plus the 20 mV DC drop at 2 A. A faster loop does not help (KS 20 improves the minimum by only 2 mV). The nominal margin of 2.2 mV is consumed by any tolerance (S7).

### S6 - Input variation (REQ-013)

Config: averaged, TE 100 ns, VUSB 4.75 / 5.0 / 5.25 V x KS 1/10. Log `S6_load_vin_rev0.3.log`. J2 (barrel) uses D2 with the same idealised diode model as D1, so the 5.0 V case also covers J2. Ripple vs VUSB: see the ripple section.

| Measurement | Limit | 4.75 V | 5.0 V | 5.25 V | Result |
|---|---|---|---|---|---|
| VIN_5V min under load | >= 2.8 V | **4.055 V** | 4.327 V | 4.596 V | PASS |
| Headroom VIN_5V - VDD_3V3 | >= 0.5 V | **0.755 V** | 1.027 V | 1.296 V | PASS |
| VDD_1V0_RF min (KS 10 / KS 1) | >= 0.95 V | 0.9522 / 0.9251 | 0.9522 / 0.9251 | 0.9522 / 0.9251 | rails independent of VUSB in the averaged model (feed-forward); same verdict as S5 |
| Input power (KS 10) | report | 4.465 W | 4.415 W | 4.373 W | see S9 |

### S7 - Tolerance and worst case (REQ-014)

Corners (full factorial, 64 per group): setpoint 0.98/1.02 (applied to all bucks), ceramic C x0.8/x1.0, bead L x0.7/x1.3, bead DCR x1.0/x1.3, ceramic ESR x1/x2, polymer ESR 40/80 mohm; edges 100 ns. Logs `S7_load_wc_KS{10,1}{a,b}_rev0.3.log` (VUSB 4.75 V), `S7_load_wc_v525_KS{10,1}{a,b}_rev0.3.log` (5.25 V); Monte Carlo `S7_load_mc{a..d}_rev0.3.log` (100 runs, uniform, KS 10, edges 1 us). Each value is the worst over the group (number of failing corners in brackets).

Averaged model, 64-corner full factorial (setpoint +/-2 % on all bucks, caps x0.8/1.0, bead L x0.7/1.3, DCR x1.0/1.3, ceramic ESR x1/2, polymer ESR 40/80 mohm), S5 load sequence, edges 1 us. Worst value over all corners; count of corners outside the window.

| Rail (window) | KS 10, VUSB 4.75 V | KS 10, VUSB 5.25 V | KS 1 (CD_002 loop), VUSB 4.75 V | Result (KS 10) |
|---|---|---|---|---|
| VDD_1V0_RF min (>= 0.95) | **0.9164 V, 32/64 fail** | **0.9164 V, 32/64 fail** | **0.8940 V, 64/64 fail** | **FAIL** |
| VDD_1V0_RF max (<= 1.05) | **1.0543 V, 6/64 fail** | **1.0543 V, 6/64 fail** | **1.0607 V, 24/64 fail** | **FAIL** |
| VDD_1V8_RF min (>= 1.71) | 1.7284 V, 0/64 | 1.7284 V, 0/64 | 1.7180 V, 0/64 | PASS |
| VDD_1V8_VCO min | 1.7146 V, 0/64 | 1.7146 V, 0/64 | **1.7077 V, 4/64 fail** | PASS (KS 1 fail, F-4) |
| VDD_1V8_CLK min | 1.7172 V, 0/64 | 1.7172 V, 0/64 | 1.7103 V, 0/64 | PASS |
| VDD_1V2 (1.14-1.32) | 1.1540-1.2522 V, 0/64 | 1.1540-1.2522 V, 0/64 | **1.1112 V, 32/64 fail**; max 1.3055 V | PASS (KS 1 fail, F-4) |
| VDD_3V3 (3.135-3.465) | 3.2339-3.3660 V, 0/64 | same | 3.2331-3.3660 V, 0/64 | PASS |

Monte Carlo (100 runs, KS 10, VUSB 5.0 V, uniform distributions over the same ranges; `S7_load_mc{a..d}_rev0.3.log`): VDD_1V0_RF min 0.9257 V (mean 0.9453 V, sd 12.7 mV), **64/100 runs below 0.95 V**; max 1.0421 V (0/100 above). All other rails 0/100 failures (1.8 V min 1.7344 V, VCO 1.7250 V, 1.2 V 1.1573-1.2479 V, 3.3 V min 3.2350 V). The distributions are one-sided toward degradation, so the failure rate is pessimistic as a yield estimate.

The averaged model's input feed-forward makes rail results independent of VUSB (identical at 4.75 and 5.25 V); the VUSB 5.25 V KS 1 chunks are therefore redundant. Logs: `S7_load_wc_KS10{a,b}`, `S7_load_wc_v525_KS10{a,b}`, `S7_load_wc_KS1{a..d}` (`_rev0.3.log`).

#### PDN-2 option (a): Buck2 VSET trim at the low worst corner

Config: setpoint scale 0.98 applied to VSET, caps x0.8, bead L x1.3, DCR x1.3, ESR x2, polymer 80 mohm, VUSB 4.75 V, edges 100 ns. Log `S7_load_trim_rev0.3.log`, waveform `waveforms/S7_load_trim_rev0.3.png`.

| VSET | VDD_1V0_RF min, KS 10 | KS 1 | VDD_1V0_RF max, KS 10 | Result |
|---|---|---|---|---|
| 1.000 V | 0.9169 | 0.8945 | 1.0105 | FAIL |
| 1.005 V | 0.9218 | 0.8994 | 1.0154 | FAIL |
| 1.010 V | 0.9267 | 0.9043 | 1.0203 | FAIL |
| 1.015 V | **0.9316** | 0.9092 | 1.0252 | **FAIL** |

The trim moves the whole band up by the trim step, but the low corner still misses 0.95 V by 18 mV at 1.015 V, while the high-corner maximum (S7 at VSM 1.02) rises by the same amount. Why trim cannot close it: at one fixed setpoint the 1.0 V excursion (max - min over the chirp sequence, including the 20 mV DC drop at 2 A and the overshoot at chirp end) is **57-96 mV** across the 64 corners (median 75 mV, nominal parts 68 mV). The window is 100 mV, and the +/-2 % setpoint accuracy uses 40 mV of it, leaving 60 mV. Only the most favourable corners fit; trimming VSET only moves the whole band. Option (a) alone does not close PDN-2.

### S8 - Damping sensitivity (PDN-3)

Logs `S8_load_damp_rev0.3.log` (KS 10, TE 100 ns), `S4_ac_rev0.3.log` corners 5-7/10, `S8_ripple_noC33_rev0.3.log`.

| C33/C52 config | 1.0 V peaking | H(4 MHz) 1.0 / 1.8 V | Z peak 1.0 V | VDD_1V0_RF min / max | dyn. droop | Result |
|---|---|---|---|---|---|---|
| fitted, ESR 20 mohm | +2.69 dB | -55.1 / -51.7 dB | 36.8 mohm | 0.9546 / 1.0174 | 21.4 mV | PASS |
| fitted, ESR 40 mohm (nominal) | +1.64 dB | -54.9 / -51.4 dB | 36.9 mohm | 0.9522 / 1.0199 | 23.7 mV | PASS (2.2 mV) |
| fitted, ESR 80 mohm | +2.19 dB | -54.6 / -50.9 dB | 50.8 mohm | **0.9453** / 1.0267 | 30.6 mV | **FAIL** |
| removed (PDN-3 fallback) | **+9.45 dB** | -54.2 / -50.2 dB | 128 mohm | **0.9262** / 1.0469 | 49.1 mV | **FAIL** (F-2) |

### PDN-3 - what can and cannot be concluded about 190 uF per phase

Can be concluded (passive network, model-independent within the generic part models):
1. **Where the extra capacitance appears to the buck.** With the buck output open (S4 mode 2), the network seen at VB2_1V0 has a parallel resonance of the local 20 uF against FB1 + 166 uF at **126 kHz, |Z| = 190 mohm** (corners 111-174 kHz, 141-284 mohm); VB3_1V8: 135 kHz, 111 mohm. Below about 50 kHz the buck sees the full capacitance (effective C 119 uF at 30 kHz on Buck2); above about 300 kHz it sees only its local capacitor (about 18 uF effective). So the 190 uF is not "visible" at a typical crossover of a 4 MHz buck, but a high-impedance resonance of the plant sits at 110-175 kHz, which is likely the region of TI's loop crossover.
2. **Soft-start inrush is not a problem.** Buck2/Buck3 inductor peaks during start-up are 0.71 A / 0.60 A (S1), far below the 4 A / 2.5 A ratings and any current limit.
3. **The polymer damping is needed.** Without C33/C52 the filter peaks at +9.45 dB and the 1.0 V droop doubles (F-2).

Cannot be concluded:
1. **Loop stability (phase/gain margin) of the real LP87524J.** The behavioural loop is a voltage-mode PI with a fitted gain, not TI's current-mode compensation; its margins would say nothing about the part. No PM/GM is reported for that reason.
2. Whether the plant resonance at 110-175 kHz falls inside TI's crossover region and degrades phase margin. This needs TI's crossover frequency (not in the extracted datasheet text), the TI SIMPLIS model, or a bench Bode measurement (injection at FB_B2) on the first board.
3. Start-up behaviour against the PMIC's own capacitance/soft-start checks (if any) and current-limit interaction.

Recommendation: keep PDN-3 open as a deviation. Close it by a TI-side check (WEBENCH/SIMPLIS or TI E2E query with the actual network) and by a bench loop-gain measurement with the 100 uF polymer fitted and removed.

### S9 - Power (REQ-015; indicative only)

Config: switching model, S5 loads, VUSB 5.0 V, KS 10, averaged over 5 chirp periods (0.5-0.9455 ms). Logs `S5_load_sw_rev0.3.log` (1 us edges), `S5_load_sw_te100n_rev0.3.log`; averaged-model values from `S5_load_avg_rev0.3.log` (10 periods) and `S6_load_vin_rev0.3.log`.

| Quantity | Switching, 1 us | Switching, 100 ns | Averaged (KS 10, 1 us) | Assumption (C-2) |
|---|---|---|---|---|
| P_USB (input at VBUS) | 4.013 W | 4.042 W | 4.387 W | 2.47-2.62 W |
| P_VIN5 (into the PMIC) | 3.553 W | 3.578 W | 3.861 W | |
| P_BUCKS (buck outputs) | 3.417 W | 3.440 W | 3.684 W | |
| P_LOAD (U1 + 3.3 V pins) | 3.369 W | 3.392 W | 3.638 W | 2.10 W |
| PMIC efficiency P_BUCKS / P_VIN5 | 0.962 | 0.962 | 0.954 | 0.80-0.85 |
| Overall P_LOAD / P_USB | 0.840 | 0.839 | 0.829 (0.819 at 4.75 V, 0.837 at 5.25 V) | |

Interpretation (REQ-015 **not verified**; indicative only):
1. The model's PMIC efficiency (0.95-0.96) contains only conduction losses (RON 25 mohm, DCR 21 mohm). Switching, gate-drive and quiescent losses are absent, so the 0.80-0.85 assumption can be neither confirmed nor rejected. Use the LP87524 efficiency curves (not yet extracted, Q-4) for REQ-015.
2. The load set is the handoff's worst-case current model: Table 7-3 maximum currents with continuous chirping and no idle time in the frame. It draws 3.4-3.6 W, about twice the Table 7-4 average of 1.75 W (48 % duty, 2 TX). It is a worst-case input-current figure, not a frame-average power.
3. Worst-case input current: 1.205 A at VUSB 5.0 V with all rails at their maximum simultaneously (S0); 0.80-0.88 A averaged over chirping (P_USB / 5 V). **A 500 mA USB port is insufficient, and a 1 A adapter has little or no margin at the Table 7-3 maxima.** The CD-Q4 decision (">= 1 A adapter") should be revisited (for example >= 1.5 A, or confirm the realistic peak with TI's power calculator).
4. D1 + F1 dissipate P_USB - P_VIN5 = 0.46 W in this model at about 0.8 A average (0.35 V + 0.27 ohm idealisation).

## 3. Requirement traceability

| REQ | Requirement (requirements.md) | Tests | Result | Evidence |
|---|---|---|---|---|
| REQ-013 | 5 V input (USB / barrel) | S6, S0, S1 | **PASS** (model level): VIN_5V >= 4.055 V at VUSB 4.75 V and maximum load (limit 2.8 V); 3.3 V headroom >= 0.755 V (limit 0.5 V); start-up and sequencing identical at 4.75/5.0/5.25 V. Observations: input current up to 1.2 A (S0/S9) and USB inrush (O-3) | `S6_load_vin_rev0.3.log`, `S0_op_rev0.3.log`, `S1_startup_KS10_rev0.3.log` |
| REQ-014 | Rails and noise per IWR6843AOP datasheet: windows | S0, S5, S6, S7, S8 | **FAIL** - VDD_1V0_RF leaves 0.95-1.05 V: nominal min 0.9522 V (2.2 mV margin); worst corner 0.9164 V (32/64 corners below 0.95 V) and 1.0543 V (6/64 corners above 1.05 V); Buck2 VSET trim to 1.015 V gives 0.9316 V (F-1). 1.8 V, 1.2 V and 3.3 V rails pass at all corners with the calibrated loop | `S5_load_avg_rev0.3.log`, `S7_load_wc_*_rev0.3.log`, `S7_load_trim_rev0.3.log` |
| REQ-014 | Rails and noise: Table 7-2 ripple | S2, S3, S6, S7, S8, S4 | **FAIL at the worst corner** - VDD_1V8_RF 13.73 uVrms vs 13 uVrms at fsw 4.4 MHz (-0.5 dB, handoff rule); passes elsewhere but below the 6 dB simulation target in every run (1.6-3.9 dB) (F-5). VDD_1V0_RF passes (4.8-9.0 dB). VCO/CLK pass with > 44 dB | `S*_ripple_*_rev0.3.log`, `waveforms/*_fft.png` |
| REQ-014 | Filter design targets (C-4) | S4, S8 | **PASS** with C33/C52 (H(4 MHz) -54.9 / -51.4 dB, peaking +1.6 dB); **FAIL** without C33/C52 (+9.45 dB peaking, F-2); VCO/CLK sub-filter +16.9 dB resonance at 251 kHz (F-3) | `S4_ac_rev0.3.log` |
| REQ-014 | Sequencing / reset (SWRS219F 7.12.1) | S1 | **PASS** - all rails in window before NRESET; NRESET at 17.61 ms, 11.64 ms after the last PGOOD-OK (>= 10 ms); no overshoot outside windows | `S1_startup_KS10_rev0.3.log`, `S1_startup_KS1_rev0.3.log` |
| REQ-015 | Power per EVM/datasheet | S9 | **NOT VERIFIED** - model has conduction losses only (PMIC eta 0.95-0.96 is optimistic); worst-case load set draws 3.4-3.6 W (about 2x the Table 7-4 average); indicative input 4.0-4.4 W, 1.2 A peak | `S5_load_sw_rev0.3.log`, `S5_load_avg_rev0.3.log` |
| REQ-016 | 0-50 C ambient | none | **NOT COVERED** - no thermal or temperature-dependent models in SPICE; see C-14 (TH-1) | - |
| PDN-3 (deviation) | 190 uF per phase | S1, S4, S8 | **OPEN** - passive findings and limits in the PDN-3 section; loop stability cannot be concluded | `S4_ac_rev0.3.log`, `S1_*` |

Requirements verified by this task (model level, pre-G3): REQ-013, and the sequencing part of REQ-014. Requirements failed: REQ-014. Not verified: REQ-015, REQ-016.

## 4. Files

| File | Content |
|---|---|
| `ltspice/simulation_plan.md` | plan, scenario list, model fixes |
| `ltspice/failure_analysis.md` | failures F-1..F-4, observations |
| `ltspice/pdn/pdn_rev0.3_orig.cir` | unchanged copy of `circuit_design/pdn.cir` |
| `ltspice/pdn/pdn_template.cir`, `gen.py` | parameterised netlist and generator |
| `ltspice/pdn/<test>_rev0.3.cir` / `.log` | every scenario netlist and its LTspice log |
| `ltspice/pdn/cal_*_rev0.3.cir/.log` | calibration benches |
| `ltspice/pdn/rawfft.py`, `ripple_xcheck.py`, `acana.py`, `steplog.py`, `summarize.py`, `tables.py`, `plotwave.py`, `runq.sh` | post-processing and run queue |
| `ltspice/waveforms/*.png`, `*_fft.json` | waveforms and spectra |

Raw files (`*.raw`, up to about 1 GB each) are kept locally in `ltspice/pdn/` and are git-ignored. Note: the repository `.gitignore` also ignores `*.log`, so the LTspice logs of record are not committed unless the orchestrator adds an exception (as exists for `verification/*.log`).
