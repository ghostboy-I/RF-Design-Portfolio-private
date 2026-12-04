# Failure Analysis - 65GHz Radar PDN (SIM_001)

**Revision 0.3 - pre-G3 exploratory.** Simulator: LTspice 26.1.1 for Windows (batch). Netlists, logs: `ltspice/pdn/`. Waveforms: `ltspice/waveforms/`.
These failures are returned to the **circuit-designer**. No circuit change was made by simulation; only behavioural-model fidelity fixes (see simulation_plan.md section 2).

## Summary

| ID | Severity | Requirement | Finding | Return to |
|---|---|---|---|---|
| F-1 | **CRITICAL** | REQ-014 (PDN-2) | VDD_1V0_RF leaves 0.95-1.05 V under chirp load steps at tolerance corners; 2.2 mV margin at nominal; no VSET fixes it | circuit-designer |
| F-2 | MAJOR | REQ-014 (PDN-3 fallback) | Removing C33/C52 gives +9.45 dB peaking and 0.926 V minimum | circuit-designer |
| F-3 | MAJOR | REQ-014 | VCO/CLK sub-filter resonance +16.9 dB at 251 kHz (Table 7-2 275 kHz bin) | circuit-designer |
| F-4 | MAJOR (conditional) | REQ-014 | With the CD_002 (slow) loop, 1.2 V and VDD_1V8_VCO also fail at the low corner | circuit-designer (and TI loop data) |
| F-5 | MAJOR | REQ-014 | VDD_1V8_RF ripple at fsw: 1.6-3.9 dB margin (target 6 dB), -0.5 dB at the worst corner | circuit-designer |

## F-1 (CRITICAL) - PDN-2: VDD_1V0_RF window violated under chirp load steps (REQ-014)

Requirement: VDD_1V0_RF (IWR6843 1-V bypass mode, VIN_13RF1/2) 0.95-1.05 V including ripple and droop (SWRS219F 7.4; handoff PDN-S5).

| Evidence (LTspice 26.1.1, averaged bucks, calibrated loop KS 10 unless stated) | VDD_1V0_RF min | max | Log |
|---|---|---|---|
| Nominal parts, VUSB 5.0 V, edges 1 us / 100 ns | 0.9523 / 0.9522 V (2.2 mV margin) | 1.0198 / 1.0199 V | `S5_load_avg_rev0.3.log` |
| Nominal parts, switching model (cross-check) | 0.9522 V | 1.0198 V | `S5_load_sw_rev0.3.log` + `S5_load_sw_rev0.3_filtered.json` |
| Nominal parts, CD_002 loop (KS 1) | **0.9251 V** | 1.0320 V | `S5_load_avg_rev0.3.log` |
| 64-corner factorial (setpoint +/-2 %, caps -20 %, bead L +/-30 %, DCR +30 %, ESR x2, Ppoly 40/80 mohm), VUSB 4.75 and 5.25 V | **0.9164 V** (32 of 64 corners < 0.95 V: every setpoint -2 % corner) | **1.0543 V** (6 of 64 corners > 1.05 V: setpoint +2 %, Ppoly 80 mohm, bead L +30 %) | `S7_load_wc_KS10{a,b}_rev0.3.log`, `S7_load_wc_v525_KS10{a,b}_rev0.3.log` |
| Polymer ESR 80 mohm (single change) | **0.9453 V** | 1.0267 V | `S8_load_damp_rev0.3.log` |
| Buck2 VSET 1.000 / 1.005 / 1.010 / 1.015 V at the low worst corner | 0.9169 / 0.9218 / 0.9267 / **0.9316 V** | 1.0105-1.0252 V | `S7_load_trim_rev0.3.log` |
| Monte Carlo, 100 runs, uniform: setpoint +/-2 %, caps x0.8-1.0, bead L +/-30 %, DCR x1.0-1.3, ESR x1-2, Ppoly 40-80 mohm; edges 1 us; VUSB 5.0 V | **0.9257 V**; mean 0.9453 V, sd 12.7 mV; **64 of 100 runs < 0.95 V** | 1.0421 V (0 of 100 > 1.05 V) | `S7_load_mc{a..d}_rev0.3.log` |

Note on the Monte Carlo: the passive distributions are one-sided toward degradation (caps only -20..0 %, DCR and ESR only upward, as the handoff corners specify), so the 64 % failure rate is pessimistic as a yield estimate. The factorial corners, not the Monte Carlo, are the worst-case evidence.

Mechanism (from `waveforms/S5_load_avg_zoom_rev0.3.png`): with the calibrated loop the buck node VB2_1V0 moves only about 10 mV. The pin droop is the FB1 (100 nH + 6 mohm) / C30-C41 network answering a 1.4 A step: 23.7 mV dynamic droop plus 12.6 mV extra DC drop (2.0 A vs 0.6 A over 9 mohm), then about 25 mV overshoot when the chirp ends. Per corner the excursion is 57-96 mV (median 75 mV) against a 60 mV budget (100 mV window minus the +/-2 % setpoint accuracy). A faster loop does not help (KS 20: +2 mV).

Root causes in order of size: (1) +/-2 % Buck2 setpoint accuracy (+/-20 mV) is 40 % of the window; (2) the FB1 bead's inductance in series with the load step; (3) 9 mohm DC path (bead DCR + PCB) at 2 A; (4) polymer ESR spread (40 -> 80 mohm adds 7 mV droop).

Caveats: the 1.4 A chirp step and its edge rate are [E]. TDM with one TX active may draw less than the 2 A Table 7-3 maximum. If TI's 1-V bypass current profile shows a smaller step, the margin changes roughly in proportion (about 30 mV per A at the pin, nominal). The bead is the generic low-frequency model; bead DC-bias saturation at 2 A (not modelled) would lower L, reducing droop but also 4 MHz attenuation.

Corrective actions for the circuit-designer (no architecture change implied; options to be evaluated and re-simulated):
1. Reduce the AC impedance seen by U1 at the chirp edge: lower-L / lower-DCR FB1 (for example two beads in parallel, or a 22-47 nH, < 3 mohm part), checking that H(4 MHz) stays <= -41.3 dB (S4 shows 13 dB of spare attenuation on 1.0 V) and that F-5 does not move to 1.0 V.
2. More low-ESR bulk at the pins (C33 ESR <= 20-25 mohm specified as a maximum, or a second polymer), subject to the PDN-3 capacitance question.
3. Consider sensing Buck2 after FB1 (FB_B2 to the U1 side) only if TI confirms loop stability with the bead inside the loop; this removes the DC drop term.
4. Get the real 1-V bypass chirp current profile (TI power calculator, ISK measurement) before re-simulating; the conclusion is sensitive to the step size.
5. VSET trim (option a) alone is not sufficient (see table); it can be combined with 1-3 to centre the band.

## F-5 (MAJOR) - VDD_1V8_RF switching ripple margin below target, fails at the worst corner (REQ-014)

| Evidence (switching model, FFT 0.35-0.60 ms) | VDD_1V8_RF line at fsw | Limit (handoff fsw-band rule) | Margin |
|---|---|---|---|
| S2 nominal 4.0 MHz | 9.47 uVrms | 13 | +2.7 dB |
| S3 3.6 / 4.4 MHz | 8.29 / 10.73 uVrms | 13 | +3.9 / +1.7 dB |
| S6 4.75 / 5.25 V | 9.13 / 9.77 uVrms | 13 | +3.1 / +2.5 dB |
| S7 worst corner (5.25 V, 4.4 MHz, caps -20 %, L -30 %, ESR x2, Ppoly 80 m) | **13.73 uVrms** | 13 (literal table at 4.4 MHz: 19) | **-0.5 dB** (+2.8 dB vs literal table) |
| S8 C52 removed | 10.84 uVrms | 13 | +1.6 dB |

Cause: Buck3 node ripple is 10-12.6 mVpp (3.4 mVrms fundamental) with one 22 uF local capacitor and the datasheet-calibrated ESL, about 2x the C-3 assumption (6.5 mVpp at 5.25 V); the FB2 filter gives -51 dB at 4 MHz (C-4 predicted -49 dB, consistent). The 6 dB simulation margin target exists because L3/L4 magnetic coupling is not modelled.
Corrective actions: a second 22 uF at the Buck3 output (as in the datasheet ripple condition; check PDN-3), or more attenuation in the 1.8 V filter (larger FB2 L at 4 MHz or an additional 1-10 uF stage), then re-run S2/S3/S7. Layout must keep L4 away from the filter capacitors.

## F-2 (MAJOR) - PDN-3 fallback without C33/C52 fails the peaking limit and the 1.0 V window (REQ-014)

| Evidence | Value | Limit |
|---|---|---|
| S4/S8 AC, C33/C52 removed: 1.0 V filter peaking | **+9.45 dB at 64.6 kHz** (+8.9 dB with caps -20 %, bead L -30 %) | <= 6 dB |
| 1.8 V filter peaking without C52 | +4.25 dB at 74 kHz | <= 6 dB (pass) |
| Z peak at the 1.0 V pins | 128 mohm at 66 kHz (vs 37 mohm with C33) | report |
| S8 load step, C33/C52 removed, KS 10, nominal parts | VDD_1V0_RF min **0.926 V**, max 1.047 V; dynamic droop 49 mV | 0.95-1.05 V |
| H(4 MHz) without C33 | -54.2 dB (1.0 V), -50.2 dB (1.8 V) | <= -41.3 / -43.1 dB (pass) |

Files: `S4_ac_rev0.3.log` (corner 7, 10), `S8_load_damp_rev0.3.log` (steps e33=0), `waveforms/S4_ac_rev0.3.png`, `waveforms/S8_load_damp_rev0.3.png`.
Interpretation: removing the polymer damping (to stay inside the SNVSAW2B 100 uF/phase limit) is not a viable PDN-3 fallback as drawn; the ceramic-only network is under-damped and the droop doubles. The C33 polymer (ESR 20-40 mohm) is doing real work.
Corrective action (designer): if C33/C52 must go, an alternative damping network is needed (series R-C damper sized to Z0 about 38 mohm with Cd >= 3 x C_ceramic, or a lossy bead), and it must be re-simulated.

## F-3 (MAJOR) - VCO and CLK sub-filters resonate at about 250 kHz with +17 dB gain, inside the Table 7-2 275 kHz bin (REQ-014)

| Evidence (S4 AC) | Value |
|---|---|
| V(VDD_1V8_VCO)/V(VDD_1V8_RF) peak | **+16.9 dB at 251 kHz** (corners +15.5 to +18.9 dB, 219-335 kHz) |
| Same at 275 kHz | +12.1 dB nominal, up to +17.5 dB (caps -20 %) |
| VDD_1V8_CLK | identical network (FB4 + C63/C64) |
| S5 chirp load, averaged, KS 10: line at 269 kHz | 100 uVrms at VDD_1V8_RF -> **477 uVrms at VDD_1V8_VCO** (Table 7-2: 21 uVrms at 275 kHz) |

FB3/FB4 (0.5 uH + 0.1 ohm low-frequency bead model) with C61+C62 (0.8 uF) form an LC with f0 = 1/(2 pi sqrt(0.5 uH x 0.8 uF)) = 252 kHz and Q of about 7. Buck-originated ripple is still attenuated overall (the main FB2 filter gives about -20 dB at 250 kHz, so the total buck-to-VCO transfer peaks near -1 dB), but noise injected at VDD_1V8_RF near 250 kHz (U1 load current on the 1.8 V group, coupling) is amplified about 7x into the VCO and clock supply pins, which have the tightest 1.8 V ripple limits.
Caveat: the bead model is the generic low-frequency R-L // R approximation [U]; a vendor model of BLM18PG221SN1D may show different L and Q at 250 kHz. Confirm with the Murata model.
Corrective action (designer): damp the sub-filters (series resistor of about sqrt(L/C) = 0.8 ohm in series with a larger C, or an R-C damper, or replace the bead by a resistor if the DC drop allows: 80 mA x 1 ohm = 80 mV, check the 1.71 V minimum), or move f0 well below 100 kHz.

## F-4 (MAJOR, conditional on the loop model) - 1.2 V and 1.8 V VCO rails fall below their minimum at the low worst corner with the CD_002 loop

## F-4 (MAJOR, conditional) - With the CD_002 loop speed, 1.2 V and VDD_1V8_VCO also fail at the corners (REQ-014)

The datasheet-calibrated loop (KS 10) is the result of record. TI's actual loop is not modelled, so the slow CD_002 loop (KS 1, about 3x slower than the datasheet load-step response) is kept as a sensitivity case.

| Evidence (KS 1, 64-corner factorial, VUSB 4.75 V, `S7_load_wc_KS1{a..d}_rev0.3.log`) | Worst | Corners failing |
|---|---|---|
| VDD_1V0_RF min / max | 0.8940 / 1.0607 V | 64/64 and 24/64 |
| VDD_1V2 min (1.14 V) | **1.1112 V** | 32/64 (all setpoint -2 % corners) |
| VDD_1V8_VCO min (1.71 V) | **1.7077 V** | 4/64 |
| Trim run (low worst corner, KS 1): VCO / 1.2 V | 1.7081 / 1.1121 V | `S7_load_trim_rev0.3.log` |

Condition: this applies only if the real LP87524J-Q1 transient response at these output capacitances is slower than the datasheet +/-40 mV figure (whose Cout is itself assumed [E]). Action: obtain TI's load-transient data or a TI loop model for 22 uF + filter loading (Q to TI / WEBENCH), and give the 1.2 V rail more local capacitance or a larger step budget if the loop is slow.

## Observation O-1 (informative, not a pass/fail item) - chirp-rate load ripple at the RF pins

With the [E] chirp current model (1.4 A / 0.45 A rectangular pulses, 59.1 us of 89.1 us, 1 us edges), the self-induced ripple lines at the pins are (S5 averaged, KS 10, rectangular FFT over 10 chirp periods):

| Pin | 134.7 kHz | 269.4 kHz | 538.7 kHz | 1.12 MHz |
|---|---|---|---|---|
| VDD_1V0_RF | 491 uVrms (limit 7) | 200 (5) | 28 (3) | 2 (2) |
| VDD_1V8_RF | 211 (83) | 100 (21) | 15 (11) | 1 (6) |
| VDD_1V8_VCO | 295 (83) | 477 (21) | 5 (11) | 0 (6) |

These are 20-40 dB above Table 7-2, but they are generated by U1's own load current and are synchronous with the chirp. Table 7-2 specifies tolerance to ripple **from the supply**, and the handoff scenario S2 assesses it in a no-chirp window, so this is not scored as a failure. It is reported because (a) the true chirp current shape is unknown, (b) TI's EVM has the same physics, and (c) F-3 amplifies the 1.8 V component at the VCO. A bench measurement of the spur level in the IF spectrum is the only real check.

## Observation O-2 - model deficiencies found and corrected in SIM_001

1. CD_002's behavioural buck drew no input current (VIN_5V never loaded). Corrected with an energy-conserving input current source. Before the fix S6 (VIN headroom) and S9 (power) could not be evaluated.
2. CD_002's loop (KP 2, KI 2e4) gives a bare-buck load-step error of -133/+116 mV for 0.1 -> 2 A, 1 us edges, versus +/-40 mV in SNVSAW2B. The loop was re-calibrated (KS = 10: -43/+42 mV). Results with the CD_002 loop are kept as a slow-loop sensitivity.
3. The ripple source was calibrated to 4.0 mVpp (ESL 0.9 nH per 22 uF capacitor in the datasheet bench).

## Observation O-3 (minor) - USB inrush

With the assumed 200 us VBUS ramp, the start-up input current peaks at 1.36-1.49 A (S1, post-processed from the raw file), dominated by charging about 63 uF on VIN_OR/VIN_5V. USB 2.0 limits the capacitance a device presents on VBUS (10 uF) and the inrush charge. This is outside REQ-013's wording but affects USB compliance. Designer to review (soft-start or load switch on VBUS, or accept a barrel-jack-only supply).
