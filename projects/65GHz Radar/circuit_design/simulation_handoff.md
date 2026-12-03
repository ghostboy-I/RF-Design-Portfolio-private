# Simulation Handoff - 65GHz Radar

Revision **0.3** | Task CD_002 | circuit-designer -> simulation-engineer | 2026-12-03
Inputs: `circuit_design/schematic_design.md`, `component_calculations.md` (C-x refs), `component_selection.csv`, `pdn.cir`.
**Nothing here is simulation verified.** The only thing run by the designer was an ngspice syntax/sanity run of `pdn.cir`. Scenario 2 with a 60 us window showed rail averages of 0.995/1.196/1.794/3.295 V, i.e. the model regulates. That run is not a result of record.

Part (a): LTspice PDN checks. Part (b): openEMS antenna/feed checks (RES_002 section 8). The standards in `config/simulation_standards.md` apply: `.meas` for every number, results named `<test>_rev0.3.log`, simulator and version stated, model class stated.

---

## Part (a) - LTspice PDN (REQ-013, REQ-014, REQ-015, REQ-016 inputs)

### a.1 Models needed

| Item | Model in pdn.cir | Class | Upgrade for record |
|---|---|---|---|
| LP87524J-Q1 bucks (XB0-XB3) | PWM behavioural buck: fsw 4 MHz, 0.47 uH + 21 mohm, soft start 200 us then 3.8 mV/us, start delays 5/5/2/0 ms (B0/B1/B2/B3) [V SNVSAW2B] | behavioural | Calibrate: switch-edge/ESL so that buck-node ripple at Vin 3.7 V, 1 V out, 44 uF matches the datasheet **4 mVpp typ**. The sanity run showed 7.6 mVpp at VB2_1V0 while still settling, so calibration is needed. Loop gains KP/KI/RI are [E]; the TI loop is unknown. Optional cross-check: TI SIMPLIS model (not runnable here). |
| Ceramic caps | R-L-C with effective C at DC bias [E] | generic | Murata SimSurfing models for GCM31CR71A226KE02, GCM21BR71A106KE22, GRM21BR70J226ME, 0402 parts |
| C33/C52 polymer | 100 uF, 40 mohm, 1.5 nH | generic | KEMET K-SIM T520B107M006ATE040 |
| FB1/FB2 | 100 nH + DCR (6 / 25 mohm) // 50 ohm | generic | Murata model of the chosen bead (candidate BLM31SN500SZ1L [U]) |
| FB3/FB4 | 0.5 uH + 0.1 ohm // 220 ohm | generic | Murata BLM18PG221SN1D model |
| IWR6843 loads | current sources: 1.0 V 0.6 A static + 1.4 A per chirp ramp (59.1 us of every 89.1 us); 1.8 V 0.30 + 0.45 A, VCO 0.05 A, CLK 0.03 A; 1.2 V 0.3 -> 1.0 -> 0.1 A; 3.3 V 75 mA | behavioural [E] | Keep; vary edge rates (1 us and 100 ns) as a sensitivity |
| Input | 5 V source, D1 as 0.35 V + 0.15 ohm, F1 0.12 ohm | ideal/generic | Optional Nexperia PMEG3030EP model |

### a.2 Net names to probe

VBUS_USB, VIN_OR, VIN_5V, VDD_3V3, VDD_1V2, VB2_1V0, VDD_1V0_RF, VB3_1V8, VDD_1V8_RF, VDD_1V8_VCO, VDD_1V8_CLK, NRESET, OK, DB (PGOOD debounce integrator, in seconds).

### a.3 Expected operating points (from calculations; for comparison, not targets)

| Net | Expected DC | Source |
|---|---|---|
| VIN_5V | 4.4-4.6 V at 0.5 A (5.0 V in) | C-1 |
| VDD_3V3 | 3.30 V | |
| VDD_1V2 | 1.20 V (- 3 mV at 1 A) | C-4 |
| VDD_1V0_RF | 1.000 V - 18 mV at 2 A (DCR model 9 mohm) | C-4 |
| VDD_1V8_RF | 1.80 V - 21 mV at 0.75 A | C-4 |
| Input current | 0.49-0.52 A at 5 V | C-2 |
| Buck ripple | 4-4.5 mVpp at buck nodes (after calibration) | C-3 |
| 4 MHz tone at VDD_1V0_RF | about 2 uVrms (closed form, conservative source) | C-4 |
| 4 MHz tone at VDD_1V8_RF | about 5.5 uVrms | C-4 |
| Filter peaking | 1.0 V: +4 dB at ~41 kHz; 1.8 V: ~0 dB | C-4 |
| NRESET release | 16-19 ms after VIN (11 ms PGOOD debounce + 5 ms delay + ramp) | schematic 4 |

### a.4 Expected waveforms

- SCEN 1: VDD_1V8 rises first (0 ms), VB2_1V0/VDD_1V0_RF at 2 ms, VDD_3V3 and VDD_1V2 at 5 ms. Each starts with a 200 us soft start to 0.35 V, then slews at 3.8 mV/us. 3.3 V reaches regulation at about 5.9 ms. No overshoot beyond the PGOOD window. NRESET stays low until DB reaches 11 ms, then rises with a 1 ms RC (crosses 1.57 V after about 0.65 ms).
- SCEN 2: 4 MHz triangle-with-spikes at the buck nodes; at VDD_1V0_RF the ripple is attenuated by about 54 dB. Chirp-rate (11.2 kHz) load ripple appears on the RF rails (below the Table 7-2 frequency range, but report it).
- SCEN 3: droop and recovery on each chirp edge; damped ringing at the ~41 kHz filter resonance on 1.0 V.

### a.5 Scenarios and pass limits

The netlist has scenario switches in its header: SW, SS, D0..D3, TL, .ic and .tran. Edit them per the comments.

| ID | Scenario | Method | Pass limit | REQ |
|---|---|---|---|---|
| PDN-S1 | Start-up and sequencing (SCEN 1, averaged bucks) | `.tran 2u 30m`; `.meas` T_*_OK, T_NRST | All rails inside windows (1.14-1.32 / 0.95-1.05 / 1.71-1.90 / 3.135-3.465 V) **before** T_NRST; T_NRST - max(T_*_OK) >= 10 ms; no rail overshoots its max | REQ-014, SWRS219F 7.12.1 |
| PDN-S2 | Steady-state ripple at the U1 pins (SCEN 2, switching) | `.tran 1n 1.2m uic`; FFT (Blackman, >= 50 periods) on V(VDD_1V0_RF), V(VDD_1V8_RF), V(VDD_1V8_VCO), V(VDD_1V8_CLK) in a no-chirp window; `.four 4meg` | Every spectral line at 137.5 k / 275 k / 550 k / 1.1 M / 2.2 M / 4.4 M / 6.6 MHz <= Table 7-2. **1.0 V: 7/5/3/2/11/13/22 uVrms; 1.8 V: 83/21/11/6/13/19/29 uVrms.** At fsw (3.6-4.4 MHz) use the lower neighbour (11 uVrms for 1.0 V, 13 uVrms for 1.8 V). Report margin in dB. Target margin >= 6 dB in simulation, because layout coupling is not modelled. | REQ-014 |
| PDN-S3 | fsw corners | Repeat S2 with FSW = 3.6 meg and 4.4 meg | as S2 | REQ-014 |
| PDN-S4 | Filter transfer and output impedance | AC: 1 V AC source in series at VB2_1V0 (buck replaced by AC source + 3 mohm) -> H(f) at VDD_1V0_RF; 1 A AC current into VDD_1V0_RF -> Z(f). Same for 1.8 V | H(4 MHz) <= -41.3 dB (1.0 V) and <= -43.1 dB (1.8 V) (C-4); peaking <= 6 dB; record the Z(f) peak | REQ-014 |
| PDN-S5 | Load steps (SCEN 3) | chirp pulses on 1.0/1.8 V, 1.2 V 0.3 -> 1.0 -> 0.1 A; edges 1 us and 100 ns | VDD_1V0_RF stays within **0.95-1.05 V** including ripple and droop; 1.8 V rails within 1.71-1.90 V; 1.2 V within 1.14-1.32 V; 3.3 V within 3.135-3.465 V. Report min/max and settling time. **This is the critical 1.0 V check (PDN-2).** | REQ-014 |
| PDN-S6 | Input variation | VIN = 4.75 V (USB min) and 5.25 V, with D1/F1 drops; also 5.0 V via J2 | S2 and S5 limits hold; VIN_5V >= 2.8 V (PMIC min), headroom >= 0.5 V on 3.3 V | REQ-013 |
| PDN-S7 | Tolerance / worst case | Monte Carlo or corners: caps -20 % (and DC bias), bead L +/-30 %, DCR +30 %, ESR x2, setpoint +/-2 % | S2 and S5 limits at all corners | REQ-014 |
| PDN-S8 | Damping sensitivity | C33/C52 ESR 20-80 mohm; C33 removed (PDN-3 fallback inside 100 uF/phase) | Report peaking, H(4 MHz), droop | PDN-3 |
| PDN-S9 | Power | `.meas` AVG of V(VIN_5V)*I(input) and per-rail output power over a frame-like interval | Report efficiency vs the 0.80-0.85 assumption (behavioural model: indicative only) | REQ-015 |

Not coverable in SPICE (state as limits): the real LP87524 loop (PDN-3 stability with about 190 uF per phase behind the bead), PCB magnetic coupling, the true IWR6843 chirp current shape, thermal.

---

## Part (b) - openEMS antenna and feed (REQ-001a, REQ-001b, REQ-001c, REQ-018)

Tool: openEMS 0.37 via `~/opt/openEMS/venv/bin/python <script.py>`, `MPLBACKEND=Agg`; scikit-rf for line math and post-processing. Report openEMS version, cell count, min/max cell, boundaries, end criterion and whether it was reached, frequency grid (58-66 GHz excitation; report 60-64 GHz with step <= 50 MHz).
Mesh rules: <= lambda/20 in the substrate at 64 GHz (<= 0.125 mm); <= lambda/30 (0.083 mm) near patch edges and feeds; 3-4 cells across the 0.102 mm substrate; cell-ratio <= 1.5; PML_8, >= 2-3 mm air to the PML and 3 mm above; end criterion -40 dB; NF2FF box for radiating runs. First pass PEC, final pass conducting sheet 18 um with sigma 5.8e7 S/m plus roughness correction [U value]. Substrate: er 3.48, tan d 0.0037 (the 10 GHz value; cross-check line loss against 2.13 dB/in at 60 GHz and adjust tan d if needed).

### b.1 Starting dimensions (component_calculations.md C-11; closed form, to be tuned)

| Item | Value |
|---|---|
| Substrate | RO4835IND LoPro, h = 0.102 mm, er = 3.48, L2 ground; finite board as the real PCB |
| 50 ohm GCPW | W = 0.218 mm, gap = 0.100 mm, via fence pitch <= 0.3 mm, via-to-gap edge ~0.1 mm [E] |
| 50 ohm microstrip (reference) | W = 0.232 mm |
| Patch | W = 1.605 mm, L = 1.252 mm (f0 = 62.4 GHz) |
| Series interconnect | 100 ohm, W = 0.059 mm, length 1.515 mm (lambda_g/2); fallback 85 ohm if the fab minimum is 75 um (ANT-FAB-1) |
| Element pitch (elevation) | 2.767 mm |
| RX column | 6 patches, ~15.1 mm, 47 ohm QWT (W 0.254 mm, 0.72 mm) |
| TX column | 4 patches, ~9.6 mm, 58 ohm QWT (W 0.182 mm, 0.73 mm) |
| Array | RX x-pitch 2.402 mm; TX1-TX2-TX3 x-step 4.804 mm; TX2 +2.402 mm in y |
| Port | 50 ohm at the GCPW (MSL port, or lumped port at the BGA ball pad for the transition). **Assumption ANT-PORT: the IWR6843 RF port is 50 ohm single-ended [U].** All S11 pass limits below refer to 50 ohm. |

### b.2 Scenarios and pass limits

Bands: **B_N** = Mode N proposed full ramp 60.25-63.48 GHz (ADC-valid band 61.62-63.40); **B_F** = Mode F proposed ramp 61.55-62.61 GHz (ADC-valid 62.00-62.59); **B_REQ** = 60-64 GHz (REQ-003). See C-13. If the orchestrator keeps the TI start frequencies, replace B_N with 60.75-63.98 and B_F with 60.75-61.81 GHz.

| ID (RES_002 step) | Structure | Outputs | Pass limit | REQ |
|---|---|---|---|---|
| EM-0 Line | 50 ohm GCPW 10 mm, and the 100 ohm line; MSL ports | Z0, eeff, loss (dB/mm) 60-64 GHz | Z0 = 50 +/- 2 ohm; loss within +/-15 % of 2.13 dB/in (0.084 dB/mm); if out, adjust W/gap and tan d | REQ-001a |
| EM-1 Single patch | patch + QWT/inset feed, finite 10 x 10 mm board | S11, f_res, BW(-10 dB), D, G, efficiency, E/H cuts | Calibration step: f_res within 62.4 +/- 0.3 GHz after tuning L; report BW (closed form predicts about 1.3 GHz) | REQ-001a |
| EM-2a RX column (6) | 6-patch column + QWT + 3 mm GCPW feed | S11 60-64 GHz, gain, az/el HPBW, SLL, efficiency, beam squint vs f | **S11 <= -10 dB over B_F (must)**; S11 <= -10 dB over the B_N ADC-valid band (**target; closed form predicts a FAIL over the full B_N ramp: report the achieved band**); G_RX >= 9.5 dBi at 62.4 GHz (REQ-001b target, RES_002); gain variation <= 3 dB over B_N ADC band; main-beam squint <= +/-5 deg in elevation over B_N | REQ-001a, REQ-001b |
| EM-2b TX column (4) | 4-patch column | as EM-2a | S11 as EM-2a; record G_TX(f) **max over 60-64 GHz** (feeds the EIRP back-off: compliance needs G_TX,max <= 10.5 dBi for the 14 dB back-off in C-12, or the back-off is increased by the excess) | REQ-018 |
| EM-2c Mesh convergence | EM-2a with mesh x1.5 finer | | f_res shift < 0.5 %, S11 min within 2 dB | standards |
| EM-3 Coupling | 4 RX columns at 2.402 mm + TX columns on the real-size board; excite each port in turn | full Sij at 60, 62.4, 64 GHz (and swept); embedded element patterns | Adjacent RX-RX **S(i,j) <= -15 dB** (target [E], RES_002); TX-RX <= -25 dB [E] (near-range leakage); embedded-pattern gain spread across the 4 RX <= 2 dB at broadside | REQ-001c |
| EM-4 Full board | all 7 antennas + fan-out from the BGA ball positions (1.3 mm pitch) | embedded patterns; synthesised virtual array (12) | azimuth resolution <= 15 deg at broadside (3-dB beamwidth of the 8-element virtual row; TI formula predicts 14.3 deg); no grating lobe above -10 dB within +/-60 deg az; RX1-RX4 phase spread at the ports reported (calibration input) | REQ-001c, REQ-008 |
| EM-5 BGA-to-GCPW transition | ball, pad, microvia to L2, VSSA G-S-G, GCPW; lumped 50 ohm at the ball pad, MSL at GCPW end | S11, S21 | S11 <= -15 dB and |S21| >= -0.5 dB over 60-64 GHz [E: TI ISK target not known, ANT-PORT/Q-A4]; needs ball/pad/via data from the ISK files (missing) | REQ-001a |
| EM-6 Tolerance sweeps | EM-2a/2b and EM-5 | f_res, S11 band, gain | Corners: h 0.0847/0.102/0.1193 mm; er 3.43/3.53; etch +/-10 um (patch L, W; line W, gap); solder mask on/off over the feed. **Pass: S11 <= -10 dB still covers B_F at all corners**; report the B_N coverage per corner. Closed form predicts a +/-0.8 GHz resonance spread, more than the 0.5 GHz half-width of B_F, so expect a failure at the corners, which must then be dispositioned | REQ-001a |
| EM-7 TX2 + TX1 elevation pair | superposition of EM-4 embedded patterns, relative phase 0-360 deg | steered patterns, peak EIRP per state | Peak EIRP in any steering state <= 10 dBm with the chosen back-off (if used at all) | REQ-018 |
| EM-8 Coupons | CPN1 (RX column + launch), CPN2/CPN3 thru lines with the chosen launch (GSG pads or 1.85 mm end launch) | S11 (CPN1), S21/S11 (CPN2/3) | Thru: S11 <= -15 dB, loss per length consistent with EM-0; CPN1 de-embedded S11 equals EM-2a within 1 dB / 0.2 GHz | REQ-001a (U-13) |

### b.3 Results that come back to the circuit designer

G_TX,max(f) (sets the back-off code, C-12), G_RX (link budget, C-12), the achieved S11 band versus B_N/B_F (ANT-1 and chirp start frequencies, C-13), the tuned dimensions (new revision of C-11), and the RX port phase spread (calibration).

### b.4 Limits to state in every EM report

Idealised BGA launch (until the ISK geometry is available); no radome or enclosure; roughness approximated; port impedance assumed 50 ohm; a passing EM simulation is not a measurement. REQ-001a also requires VNA verification (coupons CPN1-3) and REQ-018 requires a measured peak EIRP.
