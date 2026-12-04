# Failure Analysis - 65GHz Radar PDN (SIM_002)

**Revision 0.4 candidate (CD_004 pdn.cir, C27 fitted).** Simulator: LTspice 26.1.1 for Windows (batch). Netlists/logs: `ltspice/pdn04/`; waveforms: `ltspice/waveforms/*_rev0.4*`. Supersedes the SIM_001 (rev 0.3) failure analysis; its F-1..F-5 are re-judged below on rev 0.4 data only.
No circuit change was made by simulation. Failures go to the **circuit-designer** (and to TI via the C-4.10.1 E2E question for PDN-3).

## Summary

| ID | Severity | Requirement | Finding | Return to |
|---|---|---|---|---|
| S2-F1 | **MAJOR** | PDN-3 (REQ-014 stability) | Behavioural loop (KS 10, the calibrated loop of record): phase margin **Buck3 14.9-22.9 deg at all 512 corner/load cases**, Buck2 **21.9-51.2 deg** (456 of 512 < 45 deg); L5 40 nH variant Buck2 20.1-41.3 deg. Limit 45 deg. GM not defined (phase never reaches -180 deg) | circuit-designer + TI E2E |
| S2-F2 | MINOR | PDN-3 | Closed-loop Zout criterion "peak <= 2 x |Z(1 kHz)|" fails at every node for KS 10 (ratio 6.4-29); KS 1 passes at VDD_1V0_RF only. The criterion is ill-posed for an integrating loop (|Z(1 kHz)| = 2.6 mohm); absolute peaks reported | circuit-designer (redefine criterion) |
| S2-F3 | MAJOR (conditional, was F-4) | REQ-014 | Slow-loop sensitivity KS 1: VDD_1V0_RF min **0.9466 V** at nominal parts (limit 0.95 V); 0.9406 V with C27 removed | circuit-designer + TI loop data |
| S2-F4 | MINOR (open) | PDN-3 / S13-4 | Soft-start inrush Buck2 **1.383 A** (designer estimate 0.84 A); Buck3 0.755 A (estimate 0.77 A). LP87524J current limit not in the handoff, so pass/fail cannot be judged | circuit-designer (state ILIM [V]) |
| S2-O1 | observation | REQ-014 | Chirp-rate line at 134.7 kHz on VDD_1V8_VCO/CLK 67.7-203 uVrms in the switching runs (Table 7-2 at 137.5 kHz: 83 uVrms). Load-induced, not buck ripple; the handoff sets no limit for it (S12 judges only the VCO/RF ratio, which passes) | circuit-designer (decide if Table 7-2 applies) |
| S2-O2 | informative | - | Remote sense (S11): loop gain PM down to **-60.6 deg** at corners (unstable) with KS 10; nominal transient stable | none (R48 stays DNP) |

Resolved on rev 0.4 data: F-1 (1.0 V window at corners, KS 10) - PASS, worst 0.9559 V (see results S7); F-2 (damping) - peaking <= 5.06 dB; F-3 (VCO/CLK resonance) - VCO/RF peak <= 2.12 dB, 269 kHz ratio -2.82 dB; F-5 (1.8 V ripple margin) - >= 10.5 dB at the worst corner.

## S2-F1 (MAJOR) - loop phase margin, behavioural model (PDN-3)

Method: Middlebrook voltage injection (VINJ2/VINJ3, 0 V DC, AC 1 V) between VB2_1V0/VB3_1V8 and the FB pin; T = -V(out)/V(fb). Bucks replaced by `BUCKLIN`, the exact small-signal equivalent of the averaged behavioural buck (needed because .op does not converge with the min/max/u() sources). 256-corner factorial x I_load (Buck2 0.6/2.0 A, Buck3 0.30/0.75 A) per run; AC 100 Hz-30 MHz, 100 pts/dec.

| Run (log) | Buck2 PM min / max, fc | Buck3 PM min / max, fc | GM |
|---|---|---|---|
| `S13_lg_KS10_L33_rev0.4` | **21.9** / 51.2 deg, fc 170-207 kHz (up to 3 crossings) | **14.9** / 22.9 deg, 185-214 kHz | phase min -164.8 deg, no -180 crossing |
| `S13_lg_KS10_L40_rev0.4` (L5 40 nH) | **20.1** / 41.3 deg | **14.9** / 22.9 deg | as above |
| `S13_lg_KS1_L33_rev0.4` | 96.8 / 101.7 deg, fc 9.4-10.4 kHz | 54.6 / 110.9 deg, 14.8-99.4 kHz | no -180 crossing |
| `S13_lg_KS1_L40_rev0.4` | 96.9 / 101.5 deg | 54.6 / 110.9 deg | no -180 crossing |

Worst case IDX 4 (L5/L6 x1.2, all else low), light load. Bode: `waveforms/S13_loopgain_rev0.4.png`. The KS 10 loop has P gain 20 above the output LC resonance, so the 0 dB crossing sits at about 200 kHz where the PI adds no phase lead; the bump at 50-150 kHz is the L5/L6 filter antiresonance seen at the buck node.
Time-domain cross-check (`S13_step_rev0.4`, 0.1 -> 2.0 A, 100 ns, KS 10): droop 25.0-27.4 mV, no overshoot beyond the 100 us value, <= 2 extrema > 1 mV after the first extreme (PASS of the S13-3 criterion). The averaged chirp run (`waveforms/S5_load_avg_zoom_rev0.4.png`) shows a 0.5 mV, ~200 kHz ring on VB3_1V8/VB2_1V0, consistent with the low PM but small.
**Caveat:** this is the behavioural voltage-mode PI fitted to one datasheet load step, not TI's current-mode compensation. The result shows that the model loop is poorly damped with 336 uF / 204 uF; it cannot prove or disprove the real LP87524J stability. PDN-3 stays open until the TI E2E answer (C-4.10.1).
Recommended action: (1) send C-4.10.1 to TI with these capacitances; (2) circuit-designer to state whether the KS 10 calibration (2 x 22 uF bench) is valid for 204-336 uF and, if TI publishes a max-Cout or SIMPLIS model, rerun S13 with it; (3) consider the J7 fallback (Buck3 150.8 uF) only if TI sets a lower ceiling.

## S2-F2 (MINOR) - closed-loop output impedance

| Node (worst corner) | KS 10 |Z(1k)| / peak / f | ratio | KS 1 ratio |
|---|---|---|---|
| VB2_1V0 | 2.56 / **75.1 mohm** @ 190 kHz | 29.4 | 4.28 (98 mohm @ 138 kHz) |
| VDD_1V0_RF | 3.90 / 27.5 mohm @ 40 kHz | 7.05 | 1.54 |
| VDD_1V8_RF | 9.93 / 63.5 mohm @ 31 kHz | 6.39 | 2.05 |
| L5 40 nH: VB2_1V0 / VDD_1V0_RF | 79.3 mohm @ 186 kHz / 30.7 mohm @ 37 kHz | 31.0 / 7.69 | 4.91 / 1.55 |

Logs `S13_zout_KS{10,1}_L{33,40}_rev0.4`. Recommended: replace the ratio criterion with an absolute target |Z| (for example dV/dI of the window budget) - designer decision.

## S2-F3 (MAJOR, conditional) - slow-loop sensitivity

`S5_load_avg_rev0.4.log` KS 1: V10 min 0.9466 V (1 us) / 0.9466 V (100 ns), max 1.0318 V; VB2 min 0.951 V. L5 variant 0.9464 V. 1.2 V min 1.1415 V (1.5 mV margin). Same as rev 0.3 F-4: if the real loop is as slow as KS 1, the 1.0 V rail fails at nominal parts. Needs TI load-step data for 336 uF.

## S2-F4 (MINOR) - start-up inrush

`S1_startup_KS10_rev0.4.log`: soft start 3.8 mV/us [V] into 336 uF gives 1.28 A + load; peak 1.383 A. Buck3 0.755 A. The 2.9-3.1 A Buck3 spike at t < 130 us (VIN_5V < 2.8 V) is a model artifact (buck enabled below its VIN minimum; real PMIC is held in UVLO) and is excluded. Action: designer to compare 1.383 A with the LP87524J-Q1 Buck2 current limit from SNVSAW2B.
