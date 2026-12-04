# Component Calculations - 65GHz Radar

Revision **0.4 candidate** | Task **CD_004** (previous: CD_003; rev 0.3: CD_002) | circuit-designer | 2026-12-03. Hand and closed-form calculations (Python 3 / numpy) plus designer LTspice sanity sweeps. **Not simulation verified.**

## Change log

| Rev | Section | Change |
|---|---|---|
| 0.4 (CD_004) | C-4.0 (new) | User rejected FW-2 (boot-time I2C VSET write). Buck2/Buck3 run at the OTP defaults 1.000 / 1.800 V. 1.0 V: L5 DCR <= 1.0 mohm, PCB <= 1.0 mohm (series R 5 -> 2 mohm). 1.8 V: R92 deleted, L6 DCR <= 5 mohm, C52 100 uF polymer (ESR 25-40 mohm) restored as damper. R45/R46 deleted. C27 (2nd 1.0 V polymer) = DNP option. Supersedes the VSET parts of C-4.2, C-4.5, C-4.9 |
| 0.4 (CD_004) | C-4.7, C-4.10 | PDN-3: Buck2 236.4 uF accepted by the user pending TI; Buck3 rises to 203.8 uF (new deviation, needs approval). TI E2E question text drafted (C-4.10.1); loop-stability check added to the simulation handoff (PDN-S13) |
| 0.4 (CD_004) | C-2.2, C-7 | PWR-1: supply is a 5 V >= 2 A barrel jack only; USB = data/UART (CP2105 bus-powered). D2 deleted; D1 = single >= 5 A Schottky (Tj 85 C worst); F1 hold >= 2 A; J2 >= 2.5 A |
| 0.4 (CD_004) | C-11.1 (new), C-13 | ANT-1: graded patch lengths adopted (EM_002 lin2c / lin_tx); 2-section stepped-impedance feed transformers designed for RX6 and TX4 from the EM_002 column impedance; chirp fallback for the Mode N low edge |
| 0.4 (CD_003) | C-2 | PWR-1: worst-case input current 1.59 A (Table 7-3 maxima, eta 0.80, 4.75 V); adapter >= 2 A; F1 hold >= 2.0 A at 50 C |
| 0.4 | C-4 | Rewritten for F-1, F-2, F-3, F-5, PDN-3, F-4 (sections C-4.1 to C-4.10). Rev 0.3 C-4 text kept below it as "C-4 (rev 0.3)" |
| 0.4 | C-5, C-6, C-7 | New parts C24, C25, C33 (new grade), C90/C91, R90/R91, L5/L6; D1/F1 at the new input current |
| 0.4 | C-11 | Note only: antenna dimensions pending ANT-1; EM_001 tuned values and 75 um line recorded in schematic_design.md 3.5 |
| 0.4 | C-12 | TX back-off 14 -> 16 dB (G_TX,max 12.2 dBi from EM_001); EIRP and link SNR recomputed |
| 0.3 (CD_002) | all | initial |

Tags: [V] verified in a primary source opened in this task; [S] secondary; [E] estimate/calculation; [U] unverified.
Derating per `config/engineering_standards.md`: resistors <= 50 % power; capacitors <= 80 % V (ceramics <= 50 % where capacitance matters); semiconductors <= 80 % V and I; Tj,calc <= Tj,abs - 25 C.

Sources: **SWRS219F** IWR6843 datasheet (Apr 2025) [opened]; **SNVSAW2B** LP87524B/J/P-Q1 (Dec 2018) [opened]; Rogers RO4835IND LoPro data (Dk 3.48 at 60 GHz, 2.13 dB/in at 60 GHz, 4 mil +/-0.7 mil) [V via RES_002]; RES_001/RES_002 for chirp and link-budget inputs.

---

## C-1 Rail requirements vs PMIC capability

| Rail | Window [V SWRS219F 7.4] | Max current [V Table 7-3] | Buck rating [V SNVSAW2B] | I ratio | <= 80 % derating? |
|---|---|---|---|---|---|
| VDD_1V2 (VDDIN, VIN_SRAM, VNWA) | 1.14-1.32 V | 1000 mA | Buck1 1.5 A | 67 % | yes |
| VDD_1V0_RF (bypass mode) | 0.95-1.05 V | 2000 mA (2 TX simultaneous); 2500 mA only for 3 TX simultaneous (not used: TDM) | Buck2 4 A | 50 % | yes |
| VDD_1V8 group | 1.71-1.90 V | 850 mA | Buck3 2.5 A | 34 % | yes |
| VDD_3V3 (VIOIN + flash + CP2105 VIO + LEDs) | 3.135-3.465 V | 50 mA + 25 mA [E] | Buck0 1.5 A | 5 % | yes |

PMIC input range 2.8-5.5 V [V]; VIN_5V worst case 4.75 V (USB min) - 0.45 V (D1) - 0.1 V (F1) = **4.2 V min**, 5.25 V max - 0.3 V = 4.95 V max at load (5.25 V at no load). Inside 2.8-5.5 V. Headroom VIN - VOUT >= 0.5 V [V] for 3.3 V: 4.2 - 3.3 = 0.9 V, OK.

## C-2 Input power (REQ-015)

P_load = 1.75 W (U1, Table 7-4, 48 % duty, 2 TX, LDO bypass; the worst listed figure, TDM 1 TX is 1.62 W) [V] + 3.3 V aux 0.075 A x 3.3 V = 0.25 W + CP2105 ~0.1 W [E] = **2.10 W**.
Efficiency eta = 0.80-0.85 [E: efficiency curves at 5 V not extracted].
P_in = 2.10 / 0.85 = 2.47 W -> **I_in = 0.49 A at 5 V**; at eta 0.80: 2.62 W, 0.52 A.
PMIC loss = P_in - P_out = 0.37-0.52 W. Tj(U2) = 50 + 0.52 x 34.6 (RthetaJA, RNF [V]) = **68 C**; limit 150 - 25 = 125 C [U: abs max Tj not extracted, operating range to 140 C per EC conditions [V]]. Margin > 55 C.
USB 2.0 default 500 mA is exceeded -> require a >= 1 A adapter (CD-Q4). **Superseded in rev 0.4 by C-2.1.**

### C-2.1 Rev 0.4 worst-case input current (PWR-1)

SIM_001 S0 measured 1.205 A at VUSB 5.0 V with every rail at its Table 7-3 maximum, but its buck model has conduction losses only (eta 0.95-0.96). Hand calculation with the C-2 efficiency range:
P_out,max = 2.0 A x 1.0 V + 0.85 A x 1.8 V + 1.0 A x 1.2 V + 0.075 A x 3.3 V = **4.98 W** [Table 7-3 maxima, V]; plus CP2105 0.1 W [E].
Input path: VUSB = 0.35 V + 0.27 ohm x I + P_in/I (D1 0.35 V + 0.15 ohm, F1 0.12 ohm [E]); solve 0.27 I^2 - (VUSB - 0.35) I + P_in = 0.

| eta | VUSB | P_in | I_in | VIN_5V |
|---|---|---|---|---|
| 0.80 | 4.75 V | 6.32 W | **1.59 A** | 3.97 V (> 2.8 V PMIC min; 3.3 V headroom 0.67 V >= 0.5 V) |
| 0.80 | 5.00 V | 6.32 W | 1.49 A | 4.25 V |
| 0.85 | 4.75 V | 5.96 W | 1.49 A | 4.00 V |
| typical (Table 7-4 1.75 W + 0.35 W aux, eta 0.80) | 4.75 V | 2.6 W | 0.55 A | |

Decision: **supply requirement 5 V, >= 2 A** (1.59 A x 1.25 margin = 2.0 A); USB-C 5 V/3 A adapter recommended. A 1 A adapter (CD-Q4) and a 500 mA USB port are not sufficient for the worst case. F1 must hold >= 2.0 A at 50 C (MF-MSMF110-2, 1.1 A hold at 23 C, is replaced; part TBD, RQ-1). J2 must be rated >= 2.5 A (PJ-002AH-SMT rating [U] 2 A: confirm or replace). USB-C receptacle J1 5 A [U] is sufficient. O-3 (USB inrush, ~63 uF on VBUS) is unchanged and remains an observation: with a >= 2 A USB-C adapter as the supported source, USB 2.0 port inrush limits are not applied (recorded assumption).
### C-2.2 Rev 0.4 (CD_004) supply: 5 V barrel only (user decision 3)

Source: 5 V +/-5 % adapter, rated >= 2 A, on J2. USB-C J1 carries data only; VBUS powers only U5 CP2105 (bus-powered, about 20 mA [U]) and is not connected to VIN_5V, so there is no back-feed path and no OR-ing diode D2.
Input path model: D1 Schottky 0.30 V + 0.06 ohm [E, class requirement below], F1 0.05 ohm [E]. P_out = 4.98 W (Table 7-3 maxima) + 0.1 W margin = 5.08 W. Solve 0.11 I^2 - (V - 0.30) I + P_out/eta = 0.

| eta | V_adapter | I_in | VIN_5V | P(D1) = 0.30 I + 0.06 I^2 | Tj(D1) = 50 C + P x 60 C/W | P(F1) |
|---|---|---|---|---|---|---|
| 0.80 | 4.75 V | **1.48 A** | 4.29 V | 0.58 W | **85 C** | 0.11 W |
| 0.85 | 4.75 V | 1.39 A | 4.30 V | 0.53 W | 82 C | 0.10 W |
| 0.80 | 5.25 V | 1.32 A | 4.81 V | 0.50 W | 80 C | 0.09 W |

D1 requirement: IF(AV) >= 5 A (1.48 A = 30 %), VR >= 20 V (5.25 V = 26 %), VF <= 0.40 V at 2 A / 25 C, RthJA <= 60 C/W on the board copper, Tj max >= 150 C -> Tj 85 C vs 125 C derated limit: **pass, 40 C margin** (rev 0.4 CD_003 PMEG3030EP estimate 144-191 C: FAIL; closed). Part TBD (RQ-1). Alternative with lower loss: P-MOSFET reverse-polarity switch (P < 0.1 W), not adopted because no datasheet was opened.
Adapter rating 2 A / 1.48 A = 1.35 x margin. F1 hold >= 2.0 A at 50 C (1.48 A = 74 % of hold). J2 rated >= 2.5 A (1.48 A = 59 %).
PMIC loss at the worst case: P_in - P_out = 6.22 - 4.98 = 1.24 W (eta 0.80) -> Tj(U2) = 50 + 1.24 x 34.6 = **93 C** vs 125 C derated: pass (32 C margin). Typical (0.37-0.52 W): 68 C as before.

## C-3 Buck ripple and inductor stress (input to the behavioural model)

Formulas: D = Vo/Vin; dI_L = Vo(1 - D)/(L fsw); dV_C = dI_L/(8 fsw C_eff).
Inputs: fsw = 4 MHz (3.6-4.4 MHz) [V]; L = 0.47 uH [V Table 53]; Vin = 5.25 V (worst ripple).

| Rail | D | dI_L pp | dV_C pp (C_eff) |
|---|---|---|---|
| 1.0 V | 0.19 | 0.431 A | 0.67 mV (20 uF) |
| 1.2 V | 0.23 | 0.492 A | 0.81 mV (19 uF) |
| 1.8 V | 0.34 | 0.629 A | 1.09 mV (18 uF) |
| 3.3 V | 0.63 | 0.652 A | 1.70 mV (12 uF) |

Datasheet ripple: 4 mVpp typ (PWM, ESR < 2 mohm, L = 0.47 uH, Vin 3.7 V, Vout 1 V) [V]. This is much larger than the capacitive term, i.e. it is dominated by ESL/switching spikes. **Conservative source used for the RF rails**: 4 mVpp scaled by dI_L(5.25 V)/dI_L(3.7 V): 1.0 V: 4.44 mVpp; 1.8 V: 6.48 mVpp. Treating it as a triangle, the fundamental is V1,rms = (8/pi^2)(Vpp/2)/sqrt(2): **1272 uVrms (1.0 V), 1858 uVrms (1.8 V)** at fsw. This over-states the 4 MHz tone (spikes put energy in high harmonics), so it is a worst-case bound.

Inductor peak: I_pk = I_out + dI/2. Buck2: 2.0 + 0.22 = 2.22 A vs IHLP1616AB-1A Isat 6 A typ [V TI table] -> 37 %. Buck3: 0.85 + 0.31 = 1.16 A -> 19 %. Buck0/1 (DFE252012PD Isat 5.2 A): 1.25 A -> 24 %. All <= 80 % in normal operation.
At current limit (fault), ILIM_FWD max Buck2 = 6.0 A [V] equals the IHLP typical Isat: **no margin at current limit** (TI's own table lists it, so accepted, flagged as minor L-1). DCR 21 mohm max: P = 2.0^2 x 0.021 = 84 mW.

## C-4 RF rail filters and the 1.0 V window - **rev 0.4 (CD_003)**

Rev 0.4 replaces the rev 0.3 C-4 analysis. The rev 0.3 text is kept below as C-4 (rev 0.3) for traceability.
Inputs: SIM_001 findings F-1 to F-5 (`ltspice/failure_analysis.md`), SIM_001 calibrated buck (CAL_RIPPLE: buck-capacitor ESL 0.9 nH; CAL_LOOP: KS = 10, i.e. KP 20, KI 2e5, gives -43/+42 mV against the datasheet +/-40 mV for 0.1 -> 2 A), SWRS219F 7.4 window 0.95-1.05 V and Table 7-2 [V via RES_001], SNVSAW2B accuracy +/-2 % for VOUT >= 1 V, VSET 5 mV steps [V via CD_002].
Tools: Python/numpy closed-form AC and ripple model (checked against SIM_001: 1.0 V tone 4.75 uVrms vs 4.36 uVrms LTspice, i.e. 0.7 dB pessimistic; 1.8 V tone 12.5 vs 9.5 uVrms, 2.4 dB pessimistic); LTspice 26.1.1 sanity sweeps of the 1.0 V and 1.8 V sub-networks with the SIM_001 buck (C-4.9). The sub-network bench reproduced SIM_001 at nominal (VDD_1V0_RF min 0.9526 V vs 0.9523 V; max 1.0194 vs 1.0198 V).

### C-4.0 Rev 0.4 CD_004: rail windows with NO firmware action (user decision 1)

Requirement: every rail inside its SWRS219F window from power-up with Buck2/Buck3 at the LP87524J OTP defaults **1.000 V / 1.800 V** [V SNVSAW2B default table, research_report.md line 29]. FW-2, R45, R46 are deleted.

Options evaluated:
| Option | Result | Decision |
|---|---|---|
| (a) Other LP8752x OTP variant with higher Buck2/Buck3 defaults | SNVSAW2B covers LP87524B/J/P-Q1. The B and P default tables were **not opened** in CD_002-CD_004, and no orderable with a 1.010 V / 1.820 V default is documented in the project. Not adopted (would be an invented spec). Research item RQ-2 below | not adopted; RQ-2 |
| (b) Lower-loss / lower-droop path at nominal 1.000 / 1.800 V | 1.0 V: positive margin in the designer sweep; 1.8 V: large margin with the polymer damper | **adopted** |
| (c) FB offset (resistor in the FB path) | FB pin input current/impedance not documented [U]; result would be uncontrolled | rejected |
| (d) Remote sense through L5 | unstable in the behavioural loop (C-4.6) | rejected (R48 DNP kept) |

#### C-4.0.1 1.0 V (VDD_1V0_RF 0.95-1.05 V)
Changes: L5 33 nH +/-20 %, **DCR <= 1.0 mohm max** (was 3.0), Isat >= 6 A; PCB VB2_1V0 -> U1 balls **<= 1.0 mohm** (was 2.0; LC-1). R_s = 2.0 mohm (was 5.0).
DC terms: drop at 2.0 A = 4.0 mV (was 10.0); excursion share (2.0 - 0.6) x 2 mohm = 2.8 mV (was 7.0). L5 loss 2.0^2 x 1 mohm = 4 mW.
PCB check: 1 oz Cu 0.5 mohm/sq; a 10 mm wide x 15 mm long plane = 1.5 sq = 0.75 mohm, plus >= 8 parallel vias at L5 and at the ball groups [E] -> <= 1.0 mohm is achievable on a plane; layout must report it (LC-1).
Designer LTspice 26.1.1 sweep (1.0 V sub-network, Buck2 averaged KS 10, 32 corners: setpoint +/-2 %, ceramic C x0.8/1, L5 x0.8/1.2, ceramic ESR x1/2, C33 ESR 10/25 mohm, 1.4 A step, 100 ns edges; **not of record**):

| Run | Network | V_set | Worst min | Worst max | Excursion max |
|---|---|---|---|---|---|
| I0 (= CD_003 H8) | R_s 5 mohm | 1.000 | 0.9479 (-2.1 mV) | 1.0346 | 46.7 mV |
| **I1 (rev 0.4 CD_004)** | **L5 33 nH, R_s 2 mohm** | **1.000** | **0.9512 (+1.2 mV)** | **1.0391 (+10.9 mV)** | 47.8 mV |
| I3 | R_s 1.5 mohm | 1.000 | 0.9518 (+1.8) | 1.0398 | 48.0 |
| I4 | L5 27 nH, R_s 2 mohm | 1.000 | 0.9528 (+2.8) | 1.0375 | 44.7 |
| I5 | L5 22 nH, R_s 2 mohm | 1.000 | 0.9541 (+4.1) | 1.0362 | 42.1 |
| **I7 (C27 option)** | I1 + second 100 uF polymer (C27) | 1.000 | **0.9566 (+6.6 mV)** | 1.0337 (+16.3) | 37.1 |

4 MHz ripple and peaking (closed form, SIM_001-calibrated source, worst of fsw 3.6/4.0/4.4 MHz, C x0.8, L x0.7, ESR x2):
| Network | Worst margin vs 11 uVrms | Peaking (C33 ESR 10 / 25 mohm) |
|---|---|---|
| R_s 5 mohm, 33 nH (CD_003) | +4.5 to +4.7 dB | +2.6 / +1.2 dB |
| **R_s 2 mohm, 33 nH (chosen)** | **+4.5 to +4.7 dB (unchanged; DCR does not set the 4 MHz loss)** | **+4.7 / +2.7 dB (<= 6 dB)** |
| R_s 2 mohm, 27 nH | +2.7 to +3.0 dB | +4.0 / +2.3 dB |
| R_s 2 mohm, 22 nH | +1.0 to +1.2 dB | +3.3 / +1.9 dB |
(These corners include L x0.7; CD_003's +5.6 to +5.8 dB used L x0.8. LTspice was 0.7 dB less pessimistic in SIM_001.)

Decision: **L5 33 nH, R_s 2 mohm, V_set 1.000 V (OTP)**: worst 0.9512-1.0391 V in the designer sweep. Lower L buys DC margin only by spending 4 MHz ripple margin (about 1.6 mV per 1.8 dB), so L is kept. **The +1.2 mV low-side margin is smaller than the behavioural-model uncertainty (F-4, KS 10 vs KS 1)**: finding CD4-1 (MAJOR). Ways to widen it, in order of preference: (1) TI chirp-current data (C-4.10 item 6): the 1.4 A / 100 ns step is [E]; (2) fit **C27** (second 100 uF polymer, footprint provided, DNP): +6.6 mV, but Buck2 becomes 336.4 uF nominal, beyond the 236 uF the user accepted, so it needs user approval and the TI answer; (3) RQ-2 OTP variant if TI documents one.

#### C-4.0.2 1.8 V (VDD_1V8_RF / VCO / CLK 1.71-1.90 V)
Changes: **R92 deleted**; L6 0.15 uH +/-20 %, **DCR <= 5 mohm max**, Isat >= 2.5 A; **C52 100 uF polymer, ESR 25-40 mohm** restored at VDD_1V8_RF as the damper (rev 0.3 used a 100 uF/40 mohm polymer in the same place). PCB 3 mohm unchanged. R_s = 8 mohm (was 28).
Why: with only ~37 uF at the pins, Z0 = sqrt(150 nH / 37 uF) = 64 mohm, so ceramic R-C dampers and series R are weak or cost DC (series R costs 0.64 mV of VCO min per mohm, CD_003 E3/E4). A polymer with ESR near Z0 of the new network (Z0 = sqrt(150 nH / 137 uF) = 33 mohm) damps it with no DC drop.
DC: drop at 0.85 A = 0.85 x 8 mohm = 6.8 mV (was 23.8). L6 loss 0.85^2 x 5 mohm = 3.6 mW. R92 loss (11 mW) removed.
Closed form (same model and corners as CD_003 C-4.9 rows; this model gives the CD_003 network +7.8 dB worst ripple margin and +7.2 dB ideal-source peaking):
| Network | 4 MHz worst margin vs 13 uVrms | Peaking (ideal source) |
|---|---|---|
| CD_003: L6 150 nH, 25 + 3 mohm, no polymer | +7.8 dB | +7.2 dB |
| L6 150 nH, 8 mohm, no damper | +7.8 dB | +14.5 dB (rejected) |
| L6 150 nH, 8 mohm, C51 as R-C damper (30-80 mohm) | +3.1 to +4.6 dB | +8.2 to +11.1 dB (rejected) |
| **L6 150 nH, 8 mohm, C52 100 uF ESR 25 / 40 mohm (chosen)** | **+8.8 / +8.5 dB** | **+3.9 / +2.7 dB** |
| L6 150 nH, 8 mohm, 47 uF ESR 40 mohm | +8.5 dB | +5.9 dB |

Designer LTspice 26.1.1 sweep (1.8 V sub-network, as CD_003 E3: 32 corners, setpoint +/-2 %, C x0.8/1, L x0.7/1.3 on L6/FB3/FB4, DCR x1/1.3, ESR x1/2, 1 us edges, **V_set 1.800 V**; not of record):
| Run | Network | VDD_1V8_RF min / max | VCO min | CLK min | Result |
|---|---|---|---|---|---|
| J0 (= CD_003 E3) | 25 + 3 mohm, no polymer | 1.7122 / 1.8482 | 1.7012 (-8.8 mV) | 1.7039 | fail |
| **J5** | **5 + 3 mohm, C52 100 uF / 25 mohm** | **1.7433 / 1.8447** | **1.7359 (+25.9 mV)** | **1.7385 (+28.5)** | pass |
| **J6** | **5 + 3 mohm, C52 100 uF / 40 mohm** | **1.7429 / 1.8449 (+55 mV to 1.90)** | **1.7345 (+24.5 mV)** | **1.7371 (+27.1)** | pass |
| J7 | 5 + 3 mohm, 47 uF / 40 mohm | 1.7383 / 1.8492 | 1.7299 (+19.9) | 1.7325 | pass, peaking 5.9 dB |
Decision: J5/J6 network. Cost: Buck3 total capacitance 103.8 -> **203.8 uF nominal** (PDN-3 deviation, finding CD4-2; same TI question as Buck2). J7 (47 uF, 150.8 uF) is the fallback if TI sets a lower ceiling.

Full-netlist nominal sanity run (pdn.cir rev 0.4 CD_004, SCEN 3 averaged, 1 us edges, VO2 1.000 / VO3 1.800, LTspice 26.1.1; not of record): VDD_1V0_RF 0.9737-1.0166 V, VB2_1V0 min 0.9851 V, VDD_1V8_RF 1.7817-1.8067 V, VCO min 1.7759 V, CLK min 1.7779 V, VDD_1V2 1.1816-1.2236 V, VDD_3V3 min 3.2999 V, VIN_5V min 4.572 V, barrel input 0.840 A avg / 1.162 A peak (conduction-loss model).

RQ-2 (research-engineer): open SNVSAW2B's device-comparison/default table for LP87524B-Q1 and LP87524P-Q1 (and any LP8752x orderable) and report Buck2/Buck3 default VOUT, current, FPWM and start-up delays. If a variant defaults to Buck2 1.005-1.015 V with otherwise identical rails, it would add 5-15 mV low-side margin with no firmware; adopting it is a component change that needs approval.

### C-4.1 Window budget (why rev 0.3 failed)

V_pin,min = V_set (1 - 0.02) - I_max R_s - dV_droop;   V_pin,max = V_set (1 + 0.02) - I_min R_s + dV_over
Both limits hold only if the excursion E = dV_droop + dV_over + (I_max - I_min) R_s <= 100 mV - 2 x 0.02 x V_set = **59.6 mV at V_set = 1.010 V** (60 mV at 1.000 V), and V_set is centred.
I_max = 2.0 A, I_min = 0.6 A [E load model, Table 7-3 max]. Rev 0.3: R_s = 6 + 3 = 9 mohm -> 12.6 mV of the budget; SIM_001 excursion 57-96 mV (median 75 mV). Rev 0.4 must cut the excursion by at least 20-35 mV at the corners, and centre V_set.

### C-4.2 Rev 0.4 1.0 V network

| Element | Rev 0.3 | Rev 0.4 | Reason |
|---|---|---|---|
| Local at Buck2 | C22 22 uF | C22 + **C24 + C26** 3 x 22 uF (1206 X7R, 20 uF effective each [E]) | cuts the 4 MHz node ripple to one third (node impedance at fsw is ESL-dominated: 2 pi x 4 MHz x 0.9 nH = 22.6 mohm per capacitor) and buys back the attenuation lost by lowering L |
| Series element | FB1 bead 100 nH / 6 mohm [U] | **L5 power inductor, 33 nH +/-20 %, DCR <= 3.0 mohm max, Isat >= 6 A** | droop (Z0) and DC drop; an inductor keeps its L at 2 A, a bead does not |
| PCB | 3 mohm | **<= 2 mohm** (plane; layout constraint LC-1) | DC drop |
| Pin ceramics | C30-C32 3 x 22 uF 0805, 4 x 1 uF, 4 x 100 nF | **unchanged** (C30-C32, C34-C41) | removing C32 costs about 5 dB of 4 MHz attenuation (with 2 x 22 uF the 22 uF / 1 uF ESL antiresonance moves towards fsw; closed form, C-4.9) |
| Damping | C33 100 uF polymer, ESR 40 mohm typ (20-80 in SIM_001 corners) | **C33 100 uF polymer, ESR <= 25 mohm max** (analysis range 10-25 mohm) | the ESR spread was the largest passive F-1 term |
| Set-point | 1.000 V | **1.010 V** via U1 I2C write (FW-2) | centring, C-4.5 |

Filter: C_pin,eff = 3 x 18 + 100 + 3.6 = 157.6 uF; Z0 = sqrt(33 nH / 157.6 uF) = **14.5 mohm**; f0 = 1/(2 pi sqrt(L C)) = **70 kHz** (rev 0.3: 38 mohm, about 41 kHz). C33 ESR 10-25 mohm is 0.7-1.7 x Z0 with Cd/C_ceramic = 100/57.6 = 1.7, i.e. near-optimal R-C damping.
Series resistance R_s = 3.0 (L5 DCR max) + 2.0 (PCB) = **5.0 mohm**. L5 is modelled at its maximum DCR, so no further +30 % corner is applied to it (the SIM_001 bead corners L x0.7/1.3, DCR x1.3 are replaced by the inductor tolerance L x0.8/1.2).

4 MHz ripple (closed form, SIM_001-calibrated source: triangular inductor ripple fundamental into the local node impedance, then the filter):
| Quantity | Rev 0.3 (closed form; SIM_001 LTspice) | **Rev 0.4** |
|---|---|---|
| Buck2 node fundamental at 4 MHz | 2.55 mVrms (SIM_001 2.45) | 0.85 mVrms |
| H = V_pin / V_source at 3.6 / 4.0 / 4.4 MHz | -55.9 / -54.8 / -53.6 dB | **-47.8 / -46.5 / -45.2 dB** (requirement C-4 rev 0.3: <= -41.3 dB) |
| Pin tone at 4 MHz, nominal | 4.75 uVrms (SIM_001 4.36) | **4.6 uVrms, +7.5 dB vs 11 uVrms** |
| Worst (fsw 3.6/4.0/4.4, C x0.8, L x0.8, ESR x2) | 6.70 uVrms, +4.3 dB (SIM_001 6.30, +4.8 dB) | **5.6-5.8 uVrms, +5.6 to +5.8 dB** (with the bead-style L x0.7 corner: +4.5 to +4.7 dB). The closed form was 0.7 dB pessimistic for 1.0 V in SIM_001, so about +6.3 dB is expected in LTspice. Target 6 dB: **marginal; the simulation engineer decides** |
| Filter peaking (ideal source) | +2.0 dB at 36 kHz | **+1.9 dB at 57 kHz (C33 ESR 15 mohm); +2.6 dB at 10 mohm; +1.2 dB at 25 mohm** (F-2 target <= 6 dB) |
| H at 137.5 / 275 / 550 kHz / 1.1 MHz | -13.0 dB at 137.5 kHz, -52.0 dB at 1.1 MHz | -6.9 / -17.6 / -31.0 / -53.9 dB. Buck2 is forced PWM with spread spectrum off [V], so there is no buck tone in these bins; the lower LF attenuation only matters for coupled noise |
| Peak |Z_out| at the pins (ideal source) | 37.7 mohm | **19.5-20.7 mohm** at 70-100 kHz |

### C-4.3 DC drop

| Quantity | Formula | Value |
|---|---|---|
| Drop at 0.6 A | 0.6 x 5.0 mohm | 3.0 mV |
| Drop at 2.0 A | 2.0 x 5.0 mohm | 10.0 mV |
| Excursion share (I_max - I_min) R_s | 1.4 A x 5.0 mohm | **7.0 mV** (rev 0.3: 12.6 mV) |
| L5 dissipation | 2.0^2 x 3.0 mohm | 12 mW |

### C-4.4 Sensitivity sweep (designer, LTspice 26.1.1, 1.0 V sub-network, 32-64 corners, not of record)

Corners: setpoint x0.98/1.02, ceramic C x0.8/1.0, L x0.7/1.3, DCR x1.0/1.3, ceramic ESR x1/2, polymer ESR as listed. "Excursion" = max - min of VDD_1V0_RF over the chirp sequence per corner.

| Run | Network (Buck2 local / series / pins / C33 ESR) | V_set | Edges | Corners | Worst min (setpoint -2 %) | Worst max (setpoint +2 %) | Excursion max / median | Verdict |
|---|---|---|---|---|---|---|---|---|
| base | rev 0.3: 1 x 22 / 100 nH 6 mohm + 3 mohm / 3 x 22 / 40 mohm fixed | 1.000 | 1 us | 32 | 0.9260 | 1.0446 | 77.2 / - mV | reproduces SIM_001 F-1 |
| C1 | 1 x 22 / 50 nH 3 mohm + 2 mohm / 3 x 22 / 40-80 | 1.000 | 1 us | 64 | 0.9312 | 1.0504 | 78.4 / 62.7 mV | fail |
| D1 | as C1, C33 ESR 10-25 mohm | 1.000 | 1 us | 64 | 0.9418 | 1.0399 | 57.3 / 54.1 mV | fail low side |
| F1 / F2 | D1 | 1.010 | 1 us / 100 ns | 64 | 0.9516 / 0.9515 | 1.0501 / 1.0502 | 57.3 / 57.6 mV | at the limit |
| G1 | 2 x 22 / 100 nH 3 mohm / 2 x 22 / 10-25 | 1.010 | 100 ns | 64 | 0.9398 | 1.0609 | 79.8 / 75.2 mV | fail |
| H1 | 2 x 22 / 68 nH / 3 x 22 / 10-25 | 1.010 | 100 ns | 64 | 0.9477 | 1.0538 | 64.8 / 60.9 mV | fail |
| H3 | 2 x 22 / 50 nH (L x0.8/1.2, DCR at max) / 3 x 22 / 10-25 | 1.010 | 100 ns | 32 | 0.9534 | 1.0491 | 55.2 / 52.7 mV | pass, +3.4 / +0.9 mV |
| H4 | 2 x 22 / 33 nH / 3 x 22 / 10-25 | 1.010 | 100 ns | 32 | 0.9571 | 1.0454 | 47.9 / 45.2 mV | pass; 1.0 V ripple worst about +2.3 dB (rejected) |
| **H6 (rev 0.4)** | **3 x 22 / 33 nH (L x0.8/1.2, DCR 3 mohm max) + 2 mohm / 3 x 22 / 10-25** | **1.010** | **100 ns** | **32** | **0.9577 (+7.7 mV)** | **1.0448 (+5.2 mV)** | **46.7 / 43.7 mV** | **pass in the designer sweep** |
| H8 (FW-2 write missing) | H6 | 1.000 | 100 ns | 32 | 0.9479 (-2.1 mV) | 1.0346 | 46.7 / 43.7 mV | degraded mode: low corners miss by up to 2.1 mV |
| A-series (inside 100 uF/phase) | 1 x 22 / 22-47 nH 2.5 mohm + 2 mohm / 2 x 22 + 22 uF/(10-30 mohm) R-C damper, no polymer | 1.000 | 1 us | 32 | 0.924-0.931 | 1.052-1.059 | 80-94 mV | fail (C-4.7) |
| C3 / C4 (remote sense) | A (22 nH) / rev 0.3 with FB at VDD_1V0_RF | 1.000 | 1 us | 32 / 64 | 0.8355 / 0.5004 | 1.0539 / 1.6001 | 218 / 1073 mV | behavioural loop unstable (C-4.6) |

Conclusions:
1. The polymer ESR is the largest passive lever: 40/80 -> 10/25 mohm removes about 20 mV of excursion (C1 -> D1).
2. With low ESR, L sets the rest: 100 nH 80 mV, 68 nH 65 mV, 50 nH 55 mV, 33 nH 47 mV (G1, H1, H3, H4/H6). 4 MHz attenuation falls with L, so the third local capacitor (C26) is added to keep the 1.0 V ripple near the 6 dB target.
3. All networks inside the 100 uF/phase limit give 80-94 mV of excursion (A-series), i.e. F-1 cannot be closed inside the limit with the [E] 1.4 A step (C-4.7).
4. Remote sense through the filter destabilised the behavioural loop at some corners (excursion up to 218 mV, C3/C4). Not adopted (C-4.6).

### C-4.5 Set-point choice (V_set = 1.010 V) - **superseded by C-4.0 (CD_004): V_set = 1.000 V OTP, no write**

The excursion is not symmetric about V_set: the DC drop pulls both min and max down. With the rev 0.4 network (H6/H8 in C-4.4) the worst low corner at V_set = 1.000 V sits at 0.9479 V and the worst high corner at 1.0346 V: the band is centred about 9 mV low (the DC drop at 2 A and the asymmetric droop). Raising V_set by two 5 mV codes to 1.010 V moves both by about +10 mV:
- worst min (setpoint -2 %) = **0.9577 V** (margin **+7.7 mV** to 0.95 V)
- worst max (setpoint +2 %) = **1.0448 V** (margin **+5.2 mV** to 1.05 V)
1.005 V gives about +2.8 / +10 mV and 1.015 V about +12.6 / +0.3 mV [E, linear shift], so 1.010 V balances the two margins best. VSET is written by U1 at boot (FW-2); without the write (OTP 1.000 V) the board runs in a documented degraded mode (PDN-S10).
Why not per-unit trim: the +/-2 % accuracy is not broken down in the extracted SNVSAW2B data into unit-to-unit and temperature parts [U]. If TI shows that most of it is a static unit offset, a production-measured VSET code stored in flash would remove most of the 40 mV setpoint share; this is an option, not part of rev 0.4.

### C-4.6 Remote sense (FB_B2 at the pins) - evaluated, not adopted

The LP87524J has single-ended FB_Bx pins and no separate sense return in the CD_002 pin table [V SNVSAW2B pin functions], so "remote sense" means moving FB_B2 to VDD_1V0_RF. This would remove the 7 mV DC term, but it puts L5 and about 158 uF inside the loop with a resonance at about 70 kHz, close to where a 4 MHz current-mode buck crosses over. The behavioural loop (which is not TI's) became unstable at some corners (C3, C4). Decision: R47 (local sense) fitted; R48 footprint DNP so the option can be tried on the bench only after TI confirms stability (C-4.10 item 3). FB pin input impedance is not known [U], so an R-C split-sense network was not designed.

### C-4.7 PDN-3 accounting (SNVSAW2B 6.5: 100 uF maximum total output capacitance per phase, local plus POL [V via CD_002])

| Phase | Parts | Nominal | Effective at bias [E] | vs 100 uF |
|---|---|---|---|---|
| Buck2 (1.0 V) rev 0.3 | 22 + 3 x 22 + 100 + 4 x 1 + 4 x 0.1 | 192.4 uF | 178 uF | deviation |
| **Buck2 rev 0.4** | 3 x 22 (C22, C24, C26) + 3 x 22 + 100 + 4 x 1 + 4 x 0.1 | **236.4 uF** | **218 uF** | **deviation (larger by 44 uF)** |
| Buck3 (1.8 V) rev 0.3 | 22 + 2 x 22 + 100 + 6 x 1 + 6 x 0.1 + VCO/CLK 2 x 1.1 | 173 uF | ~150 uF | deviation |
| **Buck3 rev 0.4** | 2 x 22 + 2 x 22 + 4 x 1 + 2 x 0.1 + VCO/CLK 2 x (1 + 0.1 + 4.7) | **103.8 uF** | **~80 uF** | within if the limit means effective C [U]; 4 % over nominal |
| Buck0 / Buck1 | 22 + 1 / 22 + 2 x 4.7 + 2 x 0.1 | 23 / 31.6 uF | | within |

Buck2 cannot meet both F-1 and the 100 uF limit with the [E] load: every sub-100 uF network swept gave >= 80 mV excursion against a 59.6 mV budget (A-series in C-4.4), because the excursion is then dominated by the PMIC's own load-step response (+/-40 mV for 1.9 A with 44 uF in the datasheet). The pin capacitance sits behind L5: below f0 (70 kHz) it is seen by the loop, above a few hundred kHz the buck sees only C22 + C24 + C26 (66 uF nominal, which alone is inside the limit) (SIM_001 S4 mode 2 showed the same for rev 0.3). Whether TI accepts this is a TI question (C-4.10). **Requirement-change impact:** if PDN-3 is enforced as a hard limit, REQ-014 (1.0 V window) cannot be met with the [E] 1.4 A / 100 ns chirp step; one of them must be relaxed by the orchestrator (or the step must be shown smaller with TI data).

### C-4.8 VCO / CLK sub-filter damping (F-3)

Rev 0.3: FB3 (0.5 uH, 0.1 ohm [U model]) with C61 + C62 (0.8 uF eff.): f0 = 1/(2 pi sqrt(0.5 uH x 0.8 uF)) = 252 kHz, R0 = sqrt(L/C) = 0.79 ohm, Q about 7 -> +17.1 dB (closed form; SIM_001 +16.9 dB).
Rev 0.4: parallel R-C damper C90 (4.7 uF 0603, 3.5 uF effective at 1.8 V [E]) + R90 at VDD_1V8_VCO; same (C91/R91) at VDD_1V8_CLK. n = Cd/C = 3.5/0.8 = 4.4. The textbook optimum for minimum peak output impedance is Rd = R0 sqrt((2+n)(4+3n)/(2 n^2 (4+n))) = 0.46 ohm (Erickson and Maksimovic, Fundamentals of Power Electronics, 2nd ed., section 10.4.1). R90 was chosen by sweeping the transfer V(VCO)/V(RF), weighting the 275 kHz Table 7-2 bin (21 uVrms) over the 137.5 kHz bin (83 uVrms):

| R90 | Peak (nominal) | Peak (worst of C x0.8/1, L x0.7/1/1.3) | H at 275 kHz |
|---|---|---|---|
| none (rev 0.3) | +17.1 dB at 250 kHz | +19.1 dB | +12.1 dB |
| 0.47 ohm | +2.0 dB at 96 kHz | +3.1 dB | -5.8 dB |
| **0.68 ohm (chosen)** | **+1.4 dB at 113 kHz** | **+2.1 dB** | **-3.1 dB** |
| 0.82 ohm | +1.5 dB at 147 kHz | +1.8 dB | -1.8 dB |
| 1.0 ohm | +2.0 dB at 183 kHz | +2.5 dB | -0.3 dB |
H(4 MHz) unchanged at -48.9 dB. R90 power: the damper carries only the ripple/noise current (< 1 mA rms [E]), P < 1 uW; 1 % tolerance changes the peak by < 0.1 dB. DC: no DC current in the damper, so VCO/CLK DC levels are unchanged (VCO 0.05 A x 0.1 ohm = 5 mV across FB3).
C90 voltage stress 1.8 V on 6.3 V = 29 %.

### C-4.9 1.8 V filter (F-5) and designer sanity runs - **R92, VSET 1.820 V and C52 removal superseded by C-4.0.2 (CD_004)**

Rev 0.4: C25 second local 22 uF; L6 0.15 uH with DCR <= 10 mohm in series with **R92 15 mohm** (total series R 25 mohm nominal, the same damping resistance as the rev 0.3 bead DCR); C50, C51 2 x 22 uF; C53-C56 4 x 1 uF; C59, C60 2 x 100 nF; C52 removed; VCO/CLK dampers (C-4.8); **Buck3 VSET 1.820 V** via the FW-2 I2C write.
Why R92: with C52 removed the 1.8 V filter is damped by its series resistance. Closed-form peaking (worst corner) vs total series R: 15 mohm +7.6 dB, 20 mohm +6.4 dB, 25 mohm +5.4 dB, 32.5 mohm +4.1 dB. A discrete 1 % resistor fixes the damping independently of the inductor's DCR. R92 power = 0.85^2 x 0.015 = 11 mW; R92 value is to be re-trimmed so that DCR(L6) + R92 = 25 mohm +/-5 mohm once L6 is selected.
Ripple at fsw (closed form, calibrated source; this model was 2.4 dB pessimistic against SIM_001 for 1.8 V):

| Network | Nominal 4 MHz tone | Worst (fsw 3.6/4.0/4.4 MHz, C x0.8, L x0.7/1.3, ESR x2) | Margin vs 13 uVrms (target >= 6 dB) | Peaking |
|---|---|---|---|---|
| rev 0.3 (closed form) | 10.4 uVrms (+1.9 dB) | -2.5 dB | SIM_001: +2.7 dB nominal, -0.5 dB worst | 0 dB |
| L6 100 nH, 2 local | 6.0 uVrms (+6.7 dB) | +2.0 dB | | +2.5 dB |
| L6 120 nH, 2 local | 5.0 uVrms (+8.3 dB) | +3.6 dB | | +2.9 dB |
| **L6 150 nH, 2 local (chosen)** | **4.0 uVrms (+10.2 dB)** | **+5.5 dB (expected about +7.5 dB in LTspice, given the 2.4 dB model pessimism)** | | **+4.0 dB (worst +5.4 dB)** |
| L6 180 nH, 2 local | 3.3 uVrms (+11.8 dB) | +7.1 dB | | +4.7 dB (worst +6.1 dB) |
| L6 150 nH, 1 pin 22 uF | 11.3 uVrms | -2.3 dB | | antiresonance near fsw: rejected |
180 nH would give more ripple margin but higher droop and peaking above 6 dB at the worst corner; 150 nH is chosen.
1.8 V DC: R_s = 25 + 3 mohm; drop at 0.85 A = 23.8 mV; V_pin,min static = 1.82 x 0.98 - 0.0238 = 1.760 V (50 mV margin to 1.71 V before droop; 30 mV at the 1.800 V OTP default). L6 dissipation <= 0.85^2 x 10 mohm = 7 mW.
Transient (designer sweep E3, 32 corners, 1.8 V sub-network): LTspice 26.1.1, 1.8 V sub-network (Buck3 averaged KS 10 + L6/R92 + pins + FB3/FB4 + dampers; loads 0.30 + 0.45 A chirp, VCO 0.05 A, CLK 0.03 A), 32 corners (setpoint +/-2 %, C x0.8/1, L x0.7/1.3 on L6 and FB3/FB4, DCR x1/1.3, ESR x1/2), 1 us edges, run at V_set = 1.800 V:

| Run | L6 series R | VDD_1V8_RF min / max | VCO min | CLK min | Result at 1.800 V |
|---|---|---|---|---|---|
| E3 (chosen network) | 25 mohm total | 1.7122 / 1.8482 V | **1.7012 V** | 1.7039 V | VCO/CLK **fail** by up to 8.8 mV |
| E4 | 10 mohm (no R92) | 1.7218 / 1.8592 V | 1.7108 V | 1.7135 V | pass by 0.8 mV, but filter peaking +7.8 dB (rejected) |
| E5 | 120 nH, 10 mohm | 1.7249 / 1.8560 V | 1.7143 V | 1.7169 V | pass; peaking and ripple margin worse |

Removing the 100 uF polymer (PDN-3) increases the 1.8 V droop. Instead of restoring it, Buck3 is raised to **1.820 V** with the same I2C write as Buck2 (FW-2). The averaged model is linear in the set-point (the whole band moves with V_set), so E3 shifted by +19.6 mV (0.98 x 20 mV) gives: **VDD_1V8_RF 1.732-1.868 V, VCO min 1.721 V (+11 mV), CLK min 1.723 V (+14 mV), max 1.868 V vs 1.90 V (+32 mV)** [derived, not re-simulated]. Without the write (1.800 V) the VCO/CLK low corners fail by up to 8.8 mV (degraded mode, PDN-S10). Full-netlist nominal check (pdn.cir rev 0.4, SCEN 3, VO3 1.820 V): VDD_1V8_RF 1.778-1.826 V, VCO min 1.771 V.

Full-netlist nominal sanity run (pdn.cir rev 0.4 as delivered, SCEN 3 averaged, LTspice 26.1.1, nominal parts, 1 us edges; not of record): VDD_1V0_RF 0.9801-1.0223 V, VB2_1V0 min 0.9961 V, VDD_1V8_RF 1.7783-1.8258 V, VCO min 1.7707 V, VDD_1V2 1.1816-1.2236 V, VDD_3V3 min 3.2999 V, VIN_5V min 4.325 V, USB input current 0.885 A average over the chirp sequence and 1.205 A peak (conduction-loss-only model).

### C-4.10 F-4 and PDN-3: TI data needed (question list for TI / WEBENCH / E2E)

1. LP87524J-Q1 Buck2/Buck3 small-signal loop: crossover frequency, phase margin, and the compensation's dependence on output capacitance (local 2 x 22 uF), or the TI SIMPLIS model to compute them.
2. Whether the 100 uF "total output capacitance per phase" in SNVSAW2B 6.5 is nominal or effective capacitance, and whether capacitance behind a 0.1 uH series inductor (L5) or bead counts toward it; TI's own EVM/ISK 1.0 V filter values as precedent.
3. Stability with FB_B2 sensed after an LC post-filter (remote sense, R48 option), and the FB pin input impedance.
4. Load-transient curves (0.6 -> 2.0 A, 1 us and 100 ns edges) at Cout = 44 uF local + the rev 0.4 filter, to replace the KS 10 / KS 1 bracketing (F-4).
5. Breakdown of the +/-2 % output accuracy (unit-to-unit vs temperature vs load/line), and confirmation that BUCK2 VSET and PGOOD window registers reload from OTP at every power-up.
6. From the IWR6843 side (TI mmWave): the 1-V bypass rail current profile per chirp (step size and di/dt in TDM with one TX), to replace the [E] 1.4 A step.
7. Efficiency curves at VIN 5 V for 1.0/1.8/1.2/3.3 V (REQ-015; C-2 uses 0.80-0.85 [E]).
8. (CD_004) Default VOUT of the LP87524B-Q1 / LP87524P-Q1 OTP variants and any orderable with Buck2 default above 1.000 V (RQ-2).

#### C-4.10.1 Draft TI E2E post (Power management forum; user decision 2) - to be posted by a human

> **Title:** LP87524J-Q1: output capacitance above 100 uF per phase on Buck2/Buck3 behind an LC post-filter (IWR6843 1.0 V RF rail, LDO bypass)
>
> We power an IWR6843 (1.0 V RF rail in LDO-bypass mode, 0.95-1.05 V window) from an LP87524J-Q1 at the OTP defaults (Buck2 1.000 V FPWM, Buck3 1.800 V FPWM, fsw 4 MHz, L = 0.47 uH IHLP1616AB-1A, VIN 4.3-4.8 V). Local sense at the Buck output (FB_B2 at the local capacitors).
> Buck2 output: 3 x 22 uF X7R 1206 local (about 60 uF effective), then a 33 nH power inductor (DCR 1 mohm), then at the radar: 3 x 22 uF X7R 0805, 100 uF polymer (ESR 10-25 mohm), 4 x 1 uF, 4 x 100 nF. Total 236 uF nominal (about 218 uF effective). Load: 0.6 A static plus a 1.4 A chirp step (estimate), 100 ns-1 us edges, 59 us on / 89 us period.
> Buck3 output: 2 x 22 uF local, 150 nH (5 mohm), then 2 x 22 uF, 100 uF polymer (ESR 25-40 mohm), 4 x 1 uF, 2 x 100 nF, two 0.5 uH ferrite sub-filters with 1 uF + 100 nF + (4.7 uF + 0.68 ohm). Total about 204 uF nominal. Load 0.30 A + 0.45 A step.
> SNVSAW2B section 6.5 lists 100 uF maximum total output capacitance per phase.
> 1. Is the 100 uF limit nominal or effective capacitance, and does capacitance behind a 33-150 nH series inductor count fully?
> 2. Is Buck2/Buck3 stable (phase margin, crossover) with the networks above? Can TI run them in the LP87524 SIMPLIS model or share loop data so we can check it ourselves?
> 3. Is soft-start or current-limit behaviour at start-up affected (inrush into about 220 uF at 3.8 mV/us is about 0.84 A)?
> 4. What 0.6 -> 2.0 A load-step response should we expect with this output network?
> 5. How does the +/-2 % output accuracy split into unit-to-unit, temperature and load/line?
> 6. Do any LP87524x OTP variants have a Buck2 default above 1.000 V?
> Thank you.

Inrush check for item 3: I = C dV/dt = 220 uF x 3.8 mV/us = 0.84 A (Buck2) and 0.77 A (Buck3, 203 uF), below the 4 A / 2.5 A rated currents [E].


## C-4 (rev 0.3, superseded, kept for traceability) RF rail filters (PDN-1) and the 1.0 V DC budget

Limits [V SWRS219F Table 7-2]: 1.0 V bypass: 7/5/3/2/11/13/22 uVrms at 137.5 k/275 k/550 k/1.1 M/2.2 M/4.4 M/6.6 MHz. 1.8 V: 83/21/11/6/13/19/29.
At fsw 3.6-4.4 MHz the limit is taken as the **lower neighbour**: 11 uVrms (1.0 V) and 13 uVrms (1.8 V).
Required attenuation: 1.0 V: 20 log(1272/11) = **41.3 dB**; 1.8 V: 20 log(1858/13) = **43.1 dB**.
Buck2/Buck3 are forced PWM (FPWM = 1 default [V]) and spread spectrum is off [V], so no PFM tones below fsw. The 137.5 kHz-2.2 MHz entries then only see load-induced (chirp) and coupled noise.

Network (component models in the attenuation calculation; ESR/ESL are [E]):
- 1.0 V: FB1 modelled as 100 nH + 6 mohm (low-frequency bead model [U]); 3 x 22 uF 0805 (18 uF effective at 1 V, 3 mohm, 0.5 nH); 4 x 1 uF (0.8 uF, 0.25 nH); 4 x 100 nF; C33 100 uF polymer, ESR 40 mohm, ESL 1.5 nH.
- 1.8 V: FB2 100 nH + 25 mohm; 2 x 22 uF (16 uF eff.); 6 x 1 uF; 6 x 100 nF; C52 100 uF/40 mohm.
- Z0 (1.0 V) = sqrt(100 nH / ~70 uF) = 38 mohm, so ESR 40 mohm of C33 is near-optimal damping (R ~ Z0, Cd/C ~ 1.4).

Results (H = V_pin/V_buck, numpy sweep):

| Quantity | 1.0 V | 1.8 V |
|---|---|---|
| Resonance peaking | +4.0 dB at 41 kHz | 0 dB (well damped) |
| H at 137.5 kHz | -13.0 dB | -10.9 dB |
| H at 1.1 MHz | -52.0 dB | -47.7 dB |
| H at 3.6 / 4.0 / 4.4 MHz | -55.6 / -54.6 / -53.6 dB | -50.6 / -49.0 / -47.8 dB |
| Worst pin ripple at fsw (conservative source) | **2.1 uVrms vs 11 -> 14.3 dB margin** | **5.5 uVrms vs 13 -> 7.5 dB margin** |
| Peak |Z_out| seen by U1 (buck modelled as 3 mohm) | 41 mohm | 32 mohm |

Alternative inside the 100 uF/phase limit (no 100 uF polymer, R-C ceramic damping): best case about -40 dB at 4 MHz with +5 dB peaking, i.e. ~-1 dB short of the 41.3 dB need on the conservative source. Chosen: polymer-damped design, recorded as **deviation PDN-3** (capacitance behind the bead exceeds the SNVSAW2B 100 uF total; needs loop/soft-start check).
The 1.8 V margin (7.5 dB) relies on the conservative ripple bound; real margin is set by layout (magnetic coupling of L3/L4 into the filter, ground return), which the closed form cannot predict. Simulation target is in simulation_handoff.md.

**Load-step droop (estimate):** chirp current waveform is not in the datasheet [U]. With an assumed 1.4 A step on the 1.0 V rail and |Z|max 41 mohm, worst droop ~57 mV, more than the 12 mV DC margin below. Real droop depends on the step edge rate; the 1 us-edge datasheet figure for the bare buck is +/-40 mV for 0.1 -> 2 A [V]. **This is the dominant 1.0 V risk (PDN-2) and the key simulation output.**

**DC drop / window (worst case):** V_pin,min = V_set (1 - acc) - I_max (R_bead + R_pcb).
| Rail | Accuracy [V] | I_max | R_series | V_pin,min | Limit | Margin |
|---|---|---|---|---|---|---|
| 1.0 V | +/-2 % (VOUT >= 1 V) | 2.0 A | 6 + 3 mohm | 0.962 V | 0.95 V | **12 mV** |
| 1.8 V | +/-2 % | 0.85 A | 25 + 3 mohm | 1.740 V | 1.71 V | 30 mV |
| 1.2 V | +/-2 % | 1.0 A | 3 mohm | 1.173 V | 1.14 V | 33 mV |
| 3.3 V | +/-2 % | 0.075 A | 3 mohm | 3.234 V | 3.135 V | 99 mV |
Maxima: 1.02 V < 1.05; 1.836 < 1.90; 1.224 < 1.32; 3.366 < 3.465 V: all OK.
PDN-2 options: (a) Buck2 VSET 1.010-1.015 V via I2C (5 mV steps [V]); Vmax then 1.035 V < 1.05 V; (b) bead DCR <= 3 mohm (two in parallel); (c) both.

## C-5 Capacitor voltage stress

| Part | Max applied | Rated | Ratio | Rule |
|---|---|---|---|---|
| 22 uF 10 V X7R 1206 (C1-C3, input) | 5.25 V | 10 V | 53 % | <= 80 % OK; >50 % so effective C is reduced (input bulk, capacitance not critical; SNVSAW2B requires 1.9 uF effective per input [V], met by 10 uF parts at 5 V) |
| 10 uF 10 V X7R 0805 (C10-C13) | 5.25 V | 10 V | 53 % | as above |
| 22 uF 10 V X7R 1206 (C20, 3.3 V) | 3.37 V | 10 V | 34 % | OK |
| 22 uF 10 V 1206 (C21-C23) / 22 uF 6.3 V 0805 (C30-C32, C50-C51) | 1.84 V | 6.3 V | 29 % | OK |
| T520B 100 uF 6.3 V polymer (C33, C52) | 1.84 V | 6.3 V | 29 % | OK (KEMET polymer derating 80-90 % <= 10 V [S]) |
| **Rev 0.4:** C24/C25 22 uF 10 V X7R 1206 | 1.84 V | 10 V | 18 % | OK |
| **Rev 0.4:** C33 100 uF 6.3 V polymer, ESR <= 25 mohm (1.0 V only) | 1.03 V | 6.3 V | 16 % | OK |
| **Rev 0.4 CD_004:** C52 100 uF 6.3 V polymer, ESR 25-40 mohm (1.8 V); C27 option as C33 | 1.84 V / 1.04 V | 6.3 V | 29 % / 17 % | OK |
| **Rev 0.4:** C90/C91 4.7 uF 6.3 V X5R 0603 | 1.84 V | 6.3 V | 29 % | OK (effective C ~3.5 uF at 1.8 V [E], used in C-4.8) |
| 1 uF / 100 nF 0402 | 3.37 V | 6.3-16 V | <= 53 % | 3.3 V-rail 1 uF must be >= 10 V (C73, C76, C80-C83) |
| C71/C72 12 pF C0G 50 V | 1.8 V | 50 V | < 4 % | OK |
| C4 4.7 nF 250 V | shield, ESD | 250 V | n/a | OK |

## C-6 Resistor power

| Ref | Calculation | P | Rating | Ratio |
|---|---|---|---|---|
| R1, R2 5.1 k (CC) | CC pulled up by source (<= 5.5 V via 56 k/22 k typical [S]) -> < 0.1 mA | < 0.1 mW | 63 mW | < 1 % |
| R10, R11 10 k (EN1, NRST) | 5.25^2/10k (worst, pin at 0 V before POR) | 2.8 mW | 63 mW | 4 % |
| R12, R13 2.2 k | 3.3^2/2.2k (line held low) | 5.0 mW | 63 mW | 8 % |
| R20 10 k (NRESET) | 3.3^2/10k | 1.1 mW | 63 mW | 2 % |
| R37-R39 1 k (SOP jumpers) | jumper fitted, U1 driving low (worst): 3.3^2/1k | 10.9 mW | 63 mW | 17 % |
| R23, R28 1 k (LED) | (3.3 - 2.0)^2/1k | 1.7 mW | 63 mW | 3 % |
| R30-R35 33 ohm | I_rms << 10 mA | < 0.01 mW | 63 mW | ~0 |
| R6 1 k (CP2105 VBUS) | input current ~ uA [U] | ~0 | 63 mW | ~0 |
| R3 1 M | ESD transient only | ~0 | 63 mW | ~0 |
| **Rev 0.4:** R90/R91 0.68 ohm | damper current < 1 mA rms [E] | < 1 uW | 63 mW [U] | ~0 |
| **Rev 0.4:** R47-R48 0 ohm (R45/R46 deleted in CD_004) | FB sense, < 1 mA | ~0 | | |
| **Rev 0.4 CD_004:** R92 | deleted | | | |
| **Rev 0.4 CD_004:** L5 (DCR 1 mohm) / L6 (DCR 5 mohm) | 2.0^2 x 0.001 / 0.85^2 x 0.005 | 4 / 3.6 mW | part TBD | |

## C-7 Semiconductor stress (other than U1/U2)

| Ref | Stress | Rating | Ratio |
|---|---|---|---|
| D1/D2 Schottky (PMEG3030EP [U ratings]) | I = 0.52 A, VR = 5.25 V; P = 0.52 x ~0.45 V = 0.23 W | 3 A / 30 V [U] | 17 % I, 18 % V |
| **Rev 0.4 CD_004** D1 (single, barrel path; D2 deleted) | 1.48 A, VR 5.25 V; P 0.58 W | >= 5 A / >= 20 V [requirement] | 30 % I, 26 % V; Tj 85 C at RthJA 60 C/W (C-2.2): pass |
| **Rev 0.4 CD_003 (superseded)** D1/D2 at the worst-case 1.59 A (C-2.1) | P = 0.35 x 1.59 + 0.15 x 1.59^2 = 0.94 W (idealised model) | 3 A [U] | 53 % I; **Tj = 50 + 0.94 x (100-150 C/W [U]) = 144-191 C: FAIL against 125 C if sustained.** At the chirp-average current (0.8-1.05 A [E]) P = 0.38-0.53 W, Tj 88-130 C. Open item PWR-2: confirm PMEG3030EP RthJA/Vf from the Nexperia datasheet, or use a larger Schottky / ideal-diode OR-ing |
| **Rev 0.4** F1 | 1.59 A worst case | hold >= 2.0 A at 50 C (requirement) | <= 80 % |
| D3 SMF5.0A | VWM 5.0 V vs VIN_5V max 5.25 V (no load, D1 drop near 0) | VBR min 6.4 V [S] | Stand-off is exceeded by 0.25 V at USB max with no load: leakage rises but no clamp. Minor (TVS-1); a 5.5-6.0 V stand-off TVS (SMF6.0A) is the alternative |
| F1 MF-MSMF110-2 | 0.52 A vs hold 1.1 A at 23 C; hold derates at 50 C [U ~0.85 A] | | ~60 % at 50 C [E] |
| D4 TPD2E2U06 | 3.6 V USB data | 5.5 V | 65 % |

## C-8 Crystal load capacitors

CL = Cf1 Cf2/(Cf1 + Cf2) + Cp [V SWRS219F Eq. 1]. CL = 8 pF (typ, range 5-12 [V]); Cp = 2-3 pF (stray + U1 pin) [E]. Cf1 = Cf2 = 2(CL - Cp) = 10-12 pF -> **12 pF C0G**. Check: 6 + 2.5 = 8.5 pF (inside 5-12 pF). Frequency pulling from a 0.5 pF CL error is a few ppm [E], well inside +/-200 ppm total [V]. ESR <= 50 ohm and drive 200 uW must be confirmed for the chosen ordering code [U].

## C-9 QSPI flash image fit (Q-3)

The SBL/ROM bootloader copies the application meta-image into on-chip RAM. IWR6843 on-chip memory is **1.75 MB** in total (MSS program RAM, DSS L1/L2, L3 radar-cube RAM) [V SWRS219F p.1 and Table 5-1]. Any image that can run therefore fits in less than 1.75 MB of payload. MX25R1635F = 16 Mbit = 2.0 MB. Margin >= 0.25 MB (12.5 %) plus headers [E].
Caveat: the actual 3D People Tracking binary size was **not measured** (Radar Toolbox not available here) [U]. The argument above is a bound, not a measurement. Check the `.bin` size when the toolbox is installed. A 32 Mbit MX25R3235F is footprint-compatible [U] if a dual-image layout is ever wanted.

## C-10 Reset timing

PGOOD release follows the 11 ms (10-13 ms) debounce after the last rail enters its window [V]. NRESET: t = -R C ln(1 - VIH/VDD) = -10k x 100n x ln(1 - 1.57/3.3) = **0.65 ms** [VIH 1.57 V V]. Total EN1 -> NRESET release ~16-19 ms; MSS boot +8 ms with crystal [V]. Manual reset SW1 discharges C70 through the switch (I_pk limited by contact resistance; 100 nF x 3.3 V = 0.33 uC, harmless).

## C-11 Antenna and feed dimensions (closed form; starting values for openEMS)

Inputs: Dk = 3.48 (Rogers design Dk at 60 GHz [V]); h = 0.102 mm (4 mil, +/-0.0178 mm [V]); copper 18 um (ignored in closed form); design centre f0 = **62.4 GHz** (centre of 60.75-63.98 GHz and of the proposed chirp bands, C-13); lambda0 = 4.804 mm.
Methods: microstrip Hammerstad-Jensen (Z0, eeff); GCPW with lower ground: conformal mapping (Wadell / Ghione-Naldi), Z0 = 60 pi/sqrt(eeff) / (K(k)/K(k') + K(k1)/K(k1')); patch: Balanis transmission-line model (W, eeff, dL Hammerstad); bandwidth: Jackson-Alexopoulos BW(VSWR 2) = 3.77 (er - 1)/er^2 (h/lambda0)(W/L). Dispersion, conductor thickness and roughness are ignored, so openEMS must tune all of them.

### Feed lines
| Line | Dimension | eeff | lambda_g at 62.4 GHz |
|---|---|---|---|
| 50 ohm microstrip | W = 0.232 mm | 2.74 | 2.90 mm |
| **50 ohm GCPW (chosen feed)**, gap 0.100 mm | **W = 0.218 mm**, gap 0.100 mm, L2 ground at 0.102 mm, via fence both sides | 2.63 | 2.97 mm |
| 50 ohm GCPW, gap 0.075 / 0.125 / 0.150 mm | W = 0.208 / 0.225 / 0.230 mm | 2.58-2.70 | |
| 100 ohm series line (patch interconnect) | W = 0.059 mm | 2.51 | 3.03 mm |
| 120 ohm (alternative, below 75 um fab limit -> not used) | W = 0.035 mm | | |
| RX quarter-wave transformer 47 ohm | W = 0.254 mm, length lambda_g/4 = 0.72 mm | 2.78 | 2.88 mm |
| TX quarter-wave transformer 58 ohm | W = 0.182 mm, length 0.73 mm | 2.70 | 2.92 mm |

Note: the 100 ohm line width (59 um) is below the 75 um minimum feature in the RES_002 fab note. Either the fab must support 50-60 um lines on the RF layer, or use ~85 ohm (about 0.085 mm [E]) and re-tune the inter-patch length. **Flag ANT-FAB-1.**

GCPW tolerance (W/gap 0.218/0.100 mm; h +/-17 %, etch +/-10 um on W with the gap changing oppositely): Z0 = **43.6-56.0 ohm**. Over the worst corners |Gamma| <= 0.06 (return loss >= 24 dB): acceptable.

### Patch (single element)
| Quantity | Value |
|---|---|
| W = c/(2 f0) sqrt(2/(er + 1)) | **1.605 mm** |
| eeff (patch) | 3.174 |
| dL (fringing) | 0.048 mm |
| L = c/(2 f0 sqrt(eeff)) - 2 dL | **1.252 mm** |
| Edge resistance (Garg approx. 90 er^2/(er - 1)(L/W)^2) | 267 ohm (Balanis G1 only: 180 ohm; mutual G12 ignored) |
| Single-patch BW (VSWR 2), Jackson | **2.1 % = 1.31 GHz** |
| Resonance sensitivity | h +/-17 %: about -0.4/+0.4 GHz; Dk +/-0.05: about +/-0.42 GHz; L +/-10 um: about -/+0.46 GHz. Corners span **61.6-63.2 GHz** |

### Series-fed columns
In-phase broadside condition: interconnect = lambda_g(line)/2 = **1.515 mm** (100 ohm), so the element pitch = L + lambda_g/2 = **2.767 mm = 0.576 lambda0** (no grating lobe in elevation for |theta| < 47 deg off broadside in elevation; fine for a broadside column).
| Column | Patches | Length (first to last radiating edge) | Input R (uniform, R_edge/N, no mutual coupling) | Match |
|---|---|---|---|---|
| RX | 6 | 6 L + 5 x 1.515 = **15.1 mm** | 267/6 = 44.5 ohm | 47 ohm QWT (or direct 50 ohm: Gamma 0.06) |
| TX | 4 | 4 L + 3 x 1.515 = **9.6 mm** | 267/4 = 66.8 ohm | 58 ohm QWT |
Uniform amplitude -> elevation sidelobes about -13 dB [E]. A taper (Dolph/Taylor via patch width) is a later optimisation.

### Array geometry
lambda0/2 = **2.402 mm** (RX pitch, azimuth); lambda0 = 4.804 mm (TX1 - TX2 - TX3 azimuth step), TX2 elevation offset 2.402 mm. RX patch edge-to-edge gap = 2.402 - 1.605 = **0.80 mm** -> coupling is the main openEMS item. Virtual array: 8 x lambda/2 contiguous + 4 shifted; azimuth resolution 14.3 deg at broadside [RES_002].

**Rev 0.4 note:** the C-11 closed-form dimensions are superseded by EM_001 (patch L 1.214 mm nominal-mesh tuned, ls 1.357 mm at 59 um or 1.347 mm at 75 um / 89 ohm). The 75 um series line is adopted (ANT-FAB-1 closed in simulation). All antenna geometry is **pending ANT-1** (another task); rev 0.4 does not redesign it. See schematic_design.md 3.5.

### Gain estimates [E, for EIRP/back-off; openEMS must confirm]
Single patch on a 0.1 mm substrate: directivity ~6.5 dBi; radiation efficiency 50-75 % (thin substrate, tan d, conductor loss) [E].
RX 6-patch: D ~ 6.5 + 10 log 6 - 0.5 = 13.8 dBi; gain **9.5-12 dBi**. TX 4-patch: D ~ 12.0 dBi; gain **8-10.5 dBi**.
Elevation HPBW ~ 50.8 deg / (N d/lambda0): RX ~15 deg, TX ~22 deg [E].

### Bandwidth verdict (ANT-1, REQ-001a) - **MAJOR**
Closed form gives about 1.3 GHz (2.1 %) single-patch bandwidth; series-fed resonant columns are normally narrower, not wider. Required: Mode N full ramp 3.23 GHz (5.2 %), Mode N **sampled** band 1.78 GHz (2.9 %), Mode F full ramp 1.06 GHz (1.7 %), Mode F sampled 0.59 GHz. Also the manufacturing corners move resonance by about +/-0.8 GHz.
- Mode F: feasible if the chirp is centred on the antenna (C-13).
- Mode N: **not achievable over the full ramp by the closed-form estimate**; marginal even over the sampled band.
Mitigations (decision for the orchestrator/user): (1) interpret REQ-001a over the sampled (ADC-valid) band and centre both chirps on f0 (C-13); (2) inset/QWT matching plus a stagger-tuned column (patches at slightly different lengths) to broaden S11; (3) travelling-wave (matched-load) series column instead of resonant; (4) RO3003 5 mil (lower Dk -> about 2.7 % by the same formula [E]) - a G2 material change; (5) shorten RX columns to 4 patches (bandwidth gain is small, gain loss 1.8 dB).
openEMS step 1-2 results decide this; no amount of firmware changes the antenna bandwidth.

## C-11.1 Rev 0.4 CD_004: graded columns and 2-section feed transformers (ANT-1, user decision 4)

**Adopted patch lengths (EM_002, nominal mesh, feed end first; add the EM-2c absolute correction of about +15-20 um to all after a converged-mesh run):**
RX6: 1.247 / 1.235 / 1.222 / 1.210 / 1.197 / 1.185 mm. TX4: 1.230 / 1.217 / 1.205 / 1.192 mm. W 1.605 mm. Series line as simulated in EM_002 (ls 1.357 mm at ws 0.059 mm); the 75 um / 89 ohm line (ls 1.347 mm, EM_001) must be re-checked with the graded columns (EM_003-c).

**Method.** Column input impedance Z_col(f) at the patch-1 edge was de-embedded from the EM_002 port-plane Zin (`results/em002_N6_qwt_L1247-..._S11.csv`, `em002_N4_qwt_L1230-..._S11.csv`) by removing 3.0 mm GCPW (50.2 ohm, eeff 2.65), 0.15 mm MSL (50.65 ohm, eeff 2.80) and the QWT (EM-0 line data), as in `openems/deembed_col.py`. Check: re-applying the QWT reproduces EM_002 (RX worst B_N -3.92 dB vs -3.9; TX -3.09 vs -3.1). Line model: Hammerstad-Jensen microstrip (h 0.102 mm, er 3.48; 0.254 mm -> 47.2 ohm vs EM-0 47.9; 0.182 mm -> 57.9 vs 58.3), eeff scaled x1.023 to the EM-0 value at 62.4 GHz. Two cascaded microstrip sections (widths 0.085-0.45 mm, lengths 0.2-1.6 mm) were optimised (Nelder-Mead, 36 starts) for min(max S11 over B_N 60.25-63.48 GHz, max S11 over B_F 61.55-62.61 GHz + 6 dB).

Z_col (patch-1 edge, RX6 lin2c): 60.25 GHz 10.3+j9.6; 61.0 19.9+j25.5; 62.0 49.4+j5.5; 62.4 36.1-j6.5; 63.48 17.4+j9.2 ohm. TX4 lin_tx: 60.25 13.7+j25.7; 62.0 71.1+j9.1; 63.48 18.1-j6.1 ohm. The low edge is limited by the column's own reactance (Re Z_col falls to 10-14 ohm), which a single real-to-real QWT cannot follow; a near half-wave high-impedance section plus a short low-impedance section gives a double-tuned (two-pole) match.

| Column | Section 1 (at the 50 ohm GCPW/MSL end) | Section 2 (at patch 1) | Total length (QWT was) | S11 60.25 / 61.55 / 62.0 / 62.61 / 63.48 GHz | Worst B_N / B_F (nominal) | Worst with W +/-10 um, l +/-10 um, Z_col shifted +/-0.4 GHz (EM-6 proxy) |
|---|---|---|---|---|---|---|
| **RX6** | **W 0.086 mm (85.2 ohm, eeff 2.62), l 1.379 mm (167 deg)** | **W 0.304 mm (41.9 ohm), l 0.319 mm (40 deg)** | 1.698 mm (0.72) | -6.1 / -12.1 / -13.6 / -12.1 / -9.5 dB | **-6.1 / -12.1 dB** (QWT: -3.9 / -10.4) | -5.1 / -9.4 dB (QWT: -3.9 / -6.7) |
| **TX4** | **W 0.292 mm (43.0 ohm), l 1.154 mm (146 deg)** | **W 0.085 mm (85.6 ohm), l 1.376 mm (167 deg)** | 2.530 mm (0.73) | -5.1 / -11.1 / -13.1 / -11.1 / -6.8 dB | **-5.1 / -11.1 dB** (QWT: -3.1 / -10.1) | -3.9 / -7.6 dB (QWT: -2.5 / -6.3) |

Mode N target S11 <= -4 dB over B_N: RX +2.1 dB, TX +1.1 dB nominal margin (circuit model, [E]); TX is marginal (-3.9 dB) at the +/-0.4 GHz corner. Mode F (<= -10 dB over B_F) gains 1.0-1.7 dB nominal, but still fails at the EM-6 corners (-9.4 RX, -7.6 TX): no change to finding EM-6.
Limits of this design: ideal transmission lines; step discontinuities, the MSL-to-patch junction and radiation of the 0.29-0.30 mm sections are not modelled; Z_col comes from the unconverged EM_002 mesh. **openEMS must verify it (EM_003, simulation_handoff.md part b).** Narrowest line 85-86 um >= 75 um fab minimum (ANT-FAB-1). Layout impact: RX feeds +0.98 mm, TX feeds +1.80 mm longer between the GCPW end and patch 1; all RX (and all TX) use the same network, so RX-RX and TX-TX matching is unaffected; column positions in y move by these amounts.

**Fallback if EM_003 misses -4 dB at 60.25 GHz: trim the Mode N low edge (chirp only, no hardware change).**
Keep slope 54.71 MHz/us, 96 samples at 2.95 Msps (32.54 us, B_ADC 1.780 GHz, 8.4 cm), Rmax 8.1 m. Start 60.75 GHz (the TI default), ADC start 25 -> **13 us**, ramp 59.1 -> **47.0 us**: ramp 60.75-63.32 GHz, ADC-valid 61.46-63.24 GHz (ADC ends at 45.5 us < 47 us).
S11 over 60.75-63.32 GHz (circuit model): with the existing QWT RX -4.85 / TX -4.37 dB (EM_002 lin_tx -4 dB band 60.65-63.775 GHz: +0.10 GHz low, +0.45 GHz high margin); with the 2-section networks RX -8.0 / TX -6.8 dB.
Profile line: `profileCfg 0 60.75 30.00 13.00 47.00 1052688 0 54.71 1 96 2950.00 2 1 36`. ADC start 13 us must be confirmed against TI's synthesizer settling guidance (mmWave Sensing Estimator / SDK) [U]; chirp period 89.1 -> 77.0 us shortens the active frame (96 loops x 3 TX: 25.7 -> 22.2 ms), so velocity resolution coarsens by 89.1/77.0 = 1.16 x and v_max rises by the same factor (lambda/(4 x 3 x Tc), TDM 3 TX: 4.5 -> 5.2 m/s at 62.3 GHz) [E]; REQ velocity limits must be re-checked by the orchestrator.

## C-12 (rev 0.4) EIRP and TX back-off with the EM_001 gain (REQ-018)

EM_001: G_TX,max (TX4, 60-64 GHz) = 11.9 dBi open-box, **up to 12.2 dBi** with the closed-box efficiency (PEC; rough Cu would lower it by 0.3-0.5 dB [E]). The rev 0.3 back-off assumed 10.5 dBi.
BO >= P_TX,max + G_TX,max - L_feed,min - (EIRP_limit - margin) = 13 + 12.2 - 0.8 - (10 - 1) = **15.4 dB -> 16 dB per TX** (+2 dB vs rev 0.3; the request was >= +1.7 dB).
Code: 16 dB per TX -> 0x101010 = **1052688** (1 dB/LSB assumption [E/U] unchanged from rev 0.3: confirm rlProfileCfg_t txOutPowerBackoffCode in the mmWave DFP).
| Case | EIRP |
|---|---|
| Worst case for compliance: 13 dBm, 12.2 dBi, 0.8 dB feed | 13 - 16 - 0.8 + 12.2 = **8.4 dBm** (<= 9 dBm with the 1 dB measurement margin; limit 10 dBm) |
| Nominal: 12 dBm, 11.9 dBi, 1.3 dB | 12 - 16 - 1.3 + 11.9 = **6.6 dBm** |
Link (Far mode, 20 m, method as below) with G_RX = 13.5 dBi (EM_001 RX6): EINF = 12 + 1.3 - 13.5 = -0.2 dB; SNR = 6.6 - 3 - 131.4 + 109.3 + 0.2 + 41.4 = **23.1 dB** (rev 0.3 table: 19.7 dB at 6.0 dBm and 10.75 dBi). Detection need 12-15 dB: margin 8-11 dB. These gains belong to the EM_001 geometry, which is pending ANT-1; recompute when ANT-1 closes. Profile lines in C-13 now carry field 6 = **1052688**; nothing else in C-13 is changed in rev 0.4 (chirp band pending ANT-1).
Measurement rule unchanged: reduce BO in 1 dB steps only after a measured peak EIRP shows margin.

## C-12 (rev 0.3, superseded by the section above) EIRP, TX back-off and link budget (REQ-018, REQ-001b)

EIRP = P_TX - BO - L_feed + G_TX. Inputs: P_TX 12 dBm typ [V SWRS219F 7.9, no min/max]; L_feed (GCPW ~6-8 mm at 2.13 dB/in = 0.5-0.65 dB + 0.3 dB launch [E]) = **0.8 dB min, 1.3 dB nominal**; G_TX 8-10.5 dBi [E].
Worst case for compliance: P_TX + 1 dB (unit/temperature spread allowance [E, U]) = 13 dBm, G_TX 10.5 dBi, L_feed 0.8 dB, 1 dB measurement margin:
BO >= 13 + 10.5 - 0.8 - (10 - 1) = **13.7 dB -> initial back-off 14 dB per TX**.
Nominal EIRP at 14 dB: 12 - 14 - 1.3 + 9.25 = **6.0 dBm** (typical), 9.0 dBm at the worst case. TDM: one TX on at a time, so peak EIRP is the single-TX value.
Back-off code (`profileCfg` field 6, 8 bits per TX, 1 dB/LSB per RES_001 inference [E/U: confirm rlProfileCfg_t txOutPowerBackoffCode in the mmWave DFP]): 14 dB -> **0x0E0E0E = 921102**. Then reduce BO in 1 dB steps only after a measured peak EIRP (power meter/calibrated horn) shows margin; target measured EIRP <= 9 dBm.
Link (Far mode, 20 m, 0.5 m^2, boresight, RES_002 method: final SNR = EIRP - 3 - 131.4 + 109.3 - EINF + 41.4, EINF = NF 12 + L_feed 1.3 - G_RX):
| Case | EIRP | G_RX | SNR |
|---|---|---|---|
| Initial BO 14 dB, nominal | 6.0 dBm | 10.75 dBi (mid) | **19.7 dB** |
| After EIRP measurement allows 10 dBm | 10 dBm | 10.75 dBi | 23.7 dB |
| Pessimistic: low gain | 6.0 dBm | 9.5 dBi | 18.5 dB |
Detection need 12-15 dB (RES_001 assumption): margin 4-8 dB initially. +/-5 dB uncertainty remains (U-11).

## C-13 Chirp configurations (REQ-005/006/018; firmware only)

Shared timing from the TI reference (RES_001 s.4.1 [S]): idle 30 us, ADC start 25 us, ramp 59.1 us, 96 samples at 2.95 Msps (32.5 us), 3 TX TDM, 96 loops, frame 55 ms.
| Item | Mode N (TI reference) | Mode N, centred (proposed) | Mode F, RES_001 | Mode F, centred (proposed) |
|---|---|---|---|---|
| Start f | 60.75 GHz | **60.25 GHz** | 60.75 GHz | **61.55 GHz** |
| Slope | 54.71 MHz/us | 54.71 | 18.0 | 18.0 |
| Ramp span | 60.75-63.98 GHz | 60.25-63.48 | 60.75-61.81 | 61.55-62.61 |
| ADC-valid band (25-57.5 us) | 62.12-63.90 | **61.62-63.40 (centre 62.51)** | 61.20-61.79 | **62.00-62.59 (centre 62.29)** |
| Range resolution c/2B_sampled | 8.4 cm | 8.4 cm | 25.6 cm | 25.6 cm |
| Rmax = fs c/(2 S) | 8.1 m | 8.1 m | 24.6 m | 24.6 m |
| TX back-off field (rev 0.4) | 1052688 (16 dB; was 921102 = 14 dB) | 1052688 | 1052688 | 1052688 |
Proposed profile lines (fields per RES_001 [S]):
- Mode N: `profileCfg 0 60.25 30.00 25.00 59.10 1052688 0 54.71 1 96 2950.00 2 1 36` (rev 0.4: back-off field only)
- Mode F: `profileCfg 0 61.55 30.00 25.00 59.10 1052688 0 18.00 1 96 2950.00 2 1 36` (rev 0.4: back-off field only; start frequencies and slopes pending ANT-1)
The start-frequency shifts are needed because the antenna is narrowband (C-11); the original Mode F (60.75 GHz start) sits 1.2 GHz below the antenna centre and would fail S11. Both stay inside 60-64 GHz (REQ-003) and the FCC 57-64 GHz band. **Change to the TI default start frequency: needs orchestrator/user acceptance** (open item CHIRP-1). CFAR/tracker parameters for Mode F must be re-tuned (RES_001).

## C-14 Thermal, U1 (TH-1, REQ-016)

Tj = Ta + P RthetaJA; RthetaJA = 22.3 C/W (JEDEC 2S2P) [V SWRS219F 7.11]; Ta = 50 C; derated limit 105 - 25 = **80 C**.
| Operating point (Table 7-4 [V]) | P | Tj | vs 80 C | vs 105 C |
|---|---|---|---|---|
| 48 % duty, 2 TX (worst listed) | 1.75 W | **89.0 C** | FAIL by 9 C | pass, 16 C margin |
| 48 % duty, 1 TX (TDM-like) | 1.62 W | 86.1 C | FAIL by 6 C | pass |
| 24 % duty, 2 TX | 1.25 W | 77.9 C | pass | pass |
| 24 % duty, 1 TX | 1.19 W | 76.5 C | pass | pass |
Maximum power for 80 C: 30/22.3 = **1.35 W**. The people-tracking frame is 47 % duty (RES_001), so it sits at the failing row. JEDEC 2S2P is an idealised board; a small 6-layer board with an RF top layer may be worse, so this is not conservative.
Mitigations (TH-1 stays MAJOR/open): (1) firmware duty limit (frame period 110 ms -> ~24 %, costs update rate REQ-010) above about 35 C ambient; (2) thermal via array under U1 into L2/L5 planes and a bottom-side heatsink area; (3) 14 dB TX back-off lowers PA dissipation (amount [U]); (4) on-chip temperature monitor with a 95 C throttle; (5) measure Tj (on-chip sensor) at 50 C on the first board.
Other parts: U2 68 C (C-2). D1/D2 0.23 W in SOD-128 (RthetaJA ~ 100-150 C/W [U]): Tj ~ 73-85 C vs 150 C [U] - pass.
