# Simulation Plan - 65GHz Radar PDN (SIM_001)

**Revision 0.3 - pre-G3 exploratory.** G3 is not approved. These runs follow the G4 standard so that open issues PDN-2/PDN-3 can be settled before G3 is decided. They are NOT a G4 result of record for an approved design.

Scope: `circuit_design/simulation_handoff.md` part (a), scenarios PDN-S1 to S9. Part (b) (openEMS) is out of scope.
Simulator of record: LTspice 26.1.1 for Windows (batch, Wine/muvm on aarch64) via `tools/ltspice/run_simulation.py`. Version taken from the first line of every log.

## 1. Inputs and revision check

| Input | Revision | Notes |
|---|---|---|
| circuit_design/pdn.cir | 0.3 (CD_002) | copied unchanged to `ltspice/pdn/pdn_rev0.3_orig.cir` |
| schematic_design.md, component_calculations.md, simulation_handoff.md | 0.3 (CD_002) | limits and expected values |
| research/research_report.md section 3 | RES_001 | rail windows, Table 7-2 ripple limits |
| config/simulation_standards.md | | .meas for every number, `<test>_rev0.3.log`, model class |

## 2. Netlist derivation (no topology change)

`ltspice/pdn/pdn_template.cir` = pdn.cir with:
- tolerance parameters (CS cap scale, ESRM ceramic ESR scale, PESR polymer ESR, LBM bead L scale, DCRM bead DCR scale, VSM setpoint scale, EN33/EN52 to remove C33/C52 for S8);
- zero-volt ammeters VAM0-VAM3 between each buck output and its node (electrically neutral) for inductor current and power;
- chirp edge time TE, chirp enable CH, 1.2 V step enable ST12;
- input source as PWL (ramp for S1);
- loop gain scale KS (KP = 2 KS, KI = 2e4 KS) and buck-node capacitor ESL ESLB;
- ramp source delayed by 1 s when SW=0 (averaged mode) so it adds no 4 MHz breakpoints; no effect in switching mode.
`ltspice/pdn/gen.py` writes every scenario netlist from the template. All component nominal values are those of pdn.cir.

Behavioural-model corrections found during SIM_001 (model fidelity only, no circuit change):
- **Input current added (Bin).** In CD_002's model Bsw is a ground-referenced source, so the bucks drew no current from VIN_5V (VIN_5V never loaded, no D1/F1 drop, no input power). Bin draws V(swn) x I_L / V(vin) from vin (energy conserving). Below VIN 2 V (under the 2.8 V PMIC minimum) a soft floor is used for start-up convergence.
- **Enable gating.** Integrator and duty are forced to zero while a buck is disabled (ref < 1 mV). No effect once enabled (all SS=0 runs).
- **Numerics.** `.options cshunt=1e-12 method=gear` on averaged runs and S1 (trapezoidal integration produced non-physical same-timestamp spikes at the current-source edges, because every capacitor has series ESL and the pin nodes have no direct capacitance); switching runs use no cshunt (1 pF against the nH capacitor ESLs creates GHz poles and ~10 ps steps): all switching runs use Gear (trapezoidal without cshunt failed to converge at 175 ns on the input-capacitor node; Gear numerical damping at 4 MHz with ~1 ns steps is negligible, omega*h = 0.025).
- **S1 pre-reset load [E].** 100/180/120/330 ohm on the 1.0/1.8/1.2/3.3 V pins (about 10 mA each) for U1 in reset. Without it LTspice stalled at an exact zero-current state.
- `.op` does not converge with the behavioural integrators, so S0 is a settled averaged transient (AVG over 1.3-1.5 ms).

## 3. Model calibration (before judging results)

| ID | Bench | Target | Method |
|---|---|---|---|
| CAL_RIPPLE | single behavioural buck, Vin 3.7 V, 1.0 V, 2 x 22 uF (20 uF eff), ESR 1 mohm, 0.5 A | 4 mVpp typ [V SNVSAW2B] | .step capacitor ESL; .meas PP raw and through a 20 MHz single-pole probe |
| CAL_LOOP | averaged buck, Vin 3.7 V, 1.0 V, 2 x 22 uF, 0.1 -> 2 A, 1 us edges | +/-40 mV [V SNVSAW2B, Cout assumed 2 x 22 uF] | .step KS and RI; .meas MIN/MAX |

The calibrated values (ESLB, KS) become the defaults. The CD_002 loop (KS = 1) is kept as a slow-loop sensitivity case.

## 4. Scenarios

| Test | REQ | Mode | Conditions | Pass limit |
|---|---|---|---|---|
| S0 .op | REQ-014 | averaged | static loads, VUSB 5.0 V | report vs handoff a.3 |
| S1 start-up | REQ-014, SWRS219F 7.12.1 | averaged, soft start, delays 5/5/2/0 ms | VUSB 0 -> 4.75/5.0/5.25 V in 200 us; loop KS 10 and 1 | all pin rails inside windows before T_NRST; T_NRST - last PGOOD-OK >= 10 ms; no overshoot above window max |
| S2 ripple | REQ-014 | switching | fsw 4.0 MHz, VUSB 5.0 V, static loads, no chirp; FFT 0.35-0.60 ms (1000 periods, Blackman, 4 kHz bins) | Table 7-2 per line (lower-neighbour rule), target margin >= 6 dB |
| S3 fsw corners | REQ-014 | switching | fsw 3.6 / 4.4 MHz | as S2 |
| S4 AC | REQ-014 | ideal source + 3 mohm | H(f), Z(f) at pins, Z(f) at buck node | H(4 MHz) <= -41.3 dB (1.0 V), <= -43.1 dB (1.8 V); peaking <= 6 dB |
| S5 load steps | REQ-014 (PDN-2) | averaged (edges 1 us / 100 ns; KS 1/10/20) and switching (KS 10, 1 us and 100 ns) | 1.0 V: 0.6 A + 1.4 A chirp pulses; 1.8 V: 0.30 + 0.45 A; 1.2 V 0.3 -> 1.0 -> 0.1 A | 1.0 V 0.95-1.05 V; 1.8 V 1.71-1.90; 1.2 V 1.14-1.32; 3.3 V 3.135-3.465 V |
| S6 input | REQ-013 | averaged load steps; switching ripple | VUSB 4.75 / 5.0 / 5.25 V (J2 path uses the same diode model, so 5.0 V covers it) | S2/S5 limits; VIN_5V >= 2.8 V; VIN_5V - V(3V3) >= 0.5 V |
| S7 worst case | REQ-014 | averaged factorial 64 corners: KS 10 at VUSB 4.75 and 5.25 V, KS 1 at 4.75 V (KS 1 at 5.25 V cancelled as redundant: averaged rails are VUSB-independent); Monte Carlo 100 runs (executed; 200 planned, reduced for run time); switching ripple worst corner; AC corners | setpoint +/-2 %, caps -20 %, bead L +/-30 %, DCR +30 %, ESR x2, polymer ESR 40/80 mohm | S2 and S5 limits at all corners |
| S7 trim | PDN-2 option (a) | averaged | Buck2 VSET 1.000-1.015 V at the low worst corner | 1.0 V window |
| S8 damping | PDN-3 | AC + averaged load step + switching ripple | polymer ESR 20/40/80 mohm; C33/C52 removed | report peaking, H(4 MHz), droop |
| S9 power | REQ-015 | switching S5 run | 5 chirp periods (0.5-0.9455 ms; switching run limited to 1.0 ms by convergence) | report efficiency vs 0.80-0.85 (indicative) |

## 5. Model classification

| Item | Class | Missing |
|---|---|---|
| LP87524J-Q1 bucks | behavioural (calibrated to two datasheet points) | real current-mode loop, PFM, phase interleave, dead time, switching losses, current limit, PGOOD comparator dynamics |
| Ceramic / polymer caps | generic R-L-C at an assumed DC-bias capacitance | frequency-dependent ESR, vendor SimSurfing/K-SIM models |
| Ferrite beads | generic R-L // R (low-frequency) | bead saturation with DC bias (important at 2 A), HF resistive region from vendor model |
| IWR6843 load | behavioural current sources [E] | true chirp current shape and package/die decoupling |
| Input path | idealised diode (0.35 V + 0.15 ohm), PTC 0.12 ohm | Schottky exponential I-V, cable inductance |
| PCB | 3 mohm series only | plane inductance, magnetic coupling of L3/L4 into the filters, ground return |

## 6. Outputs

Netlists and logs: `ltspice/pdn/<test>_rev0.3.cir|.log`; spectra and waveforms: `ltspice/waveforms/`; results: `ltspice/simulation_results.md`; failures: `ltspice/failure_analysis.md`.
