# Component Calculations - 65GHz Radar

Revision **0.5-draft** | Task **CD_018** (C-18.9; previous: CD_017, CD_016, CD_014, CD_013, CD_011, CD_009, CD_008, CD_007, CD_005, CD_004, CD_003; rev 0.3: CD_002) | circuit-designer | 2026-12-06. Hand and closed-form calculations (Python 3 / numpy) plus designer LTspice sanity sweeps. **Not simulation verified.**

## Change log

| Rev | Section | Change |
|---|---|---|
| 0.5-draft (CD_014) | C-15.1 (new), C-16 (new) | CP-2: U5 self-powered, regulator bypassed (DS Fig 9); divider rechecked at VDD = 0 and 3.3 V. LC-1/LC-2 remote-sense / 2 oz assessment and pdn.cir sense variants (not adopted in the schematic). |
| 0.5-draft (CD_013) | C-3, C-3.1, C-4 inrush note, C-15 (new) | RES_007: L3/L4 Isat corrected 6 A -> 5.7 A (M1A = M11); M11 approved alternate; L-1 margin restated. CP2105 VBUS divider R6 24 k / R101 47 k (C-15). |
| 0.4 (CD_011) | C-3.1 (new), C-5 note, C-8.1 (new) | RES_006 MPN adoption, no value change. L3/L4 kept IHLP1616ABERR47M1A (M11/MA1 not verified). Y1 = NDK CS14527-40M: CL, ESR, drive and temperature checked. C90/C91 DC-bias >= 3.0 uF at 1.8 V remains OPEN. |
| 0.4 (CD_009) | C-11.3 (new), C-13, C-4.13 note | EM_005 option 2 adopted (user 2026-12-06): RX QWT 0.254 x 0.720 -> 0.380 x 0.800 mm (~36 ohm); Mode F nominal start 61.38 GHz with mandatory per-board CAL-1; SIM_005 constraints LC-3 (R100 + layout <= 20 mohm, C79 ESR <= 25 mohm) and LC-4 (no more Buck2 capacitance) |
| 0.4 (CD_008) | C-4.13 (new), C-5, C-6 | SIM_004 F-1/F-2/F-3 option study: SNVSAW2B configuration limits (no slew/soft-start setting); **C79 100 uF polymer + R100 10 mohm** on VDD_1V2 (KS 1 1.2 V min 1.1352 -> 1.1730 V; Buck1 behavioural PM 12.5 -> >= 50.9 deg; Buck1 131.4 uF > 100 uF, PDN-3); **C44 + R99 33 mohm** fifth damped polymer on VDD_1V0_RF and **LC-1 0.5 mohm** (KS 1 J4 0.95469 -> 0.95612 V; Zout KS 10 10.7-13.0 mohm); start-up overshoot dispositioned against SWRS219F abs max 1.4 V with U1 in reset; new LC-2 (1.2 V path <= 1.0 mohm) |
| 0.4 (CD_007) | C-4.12 (new), C-6 | PDN-7 (SIM_003 F-3/F-4/F-5/F-6): C42/C43 added; R95-R98 33 mohm series dampers on all four VDD_1V0_RF polymers; LC-1 0.7 mohm limit; R94 15 -> 10 mohm; R93/R94 MPNs; inrush shown to be a model artifact and checked against ILIM_FWD [V SNVSAW2B]; Zout KS 10 22.0 -> 13.2 mohm, KS 1 min 0.95026 -> 0.95527 V (designer LTspice) |
| 0.4 (CD_005) | C-4.11 (new), C-4.10.1 | PDN-4: KS 10 calibration judged **not valid** at 336-436 uF; buck-node R-C dampers **C28+R93** (Buck2) and **C29+R94** (Buck3) added (behavioural PM 19-34 / 14-16 deg -> 61-77 / 57-65 deg). PDN-5: C28 lifts the KS 1 minimum by 2.1 mV (LTspice 0.9464 -> 0.9485 V); KS 1 still fails by 1.5 mV and passive capacitance cannot close it (about 1.5 mV per extra 100 uF). PDN-6: L5 = XGL4020-400MEC, L6 = SRP4021HMT-R15M; absolute Zout targets; chirp-synchronous line excluded from Table 7-2 (reason given); inrush re-estimated; E2E draft asks for max Cout and ILIM |
| 0.4 (CD_005) | C-11.2 (new), C-13 | EM-5: RX back to the single-section QWT (user approved); TX keeps the 2-section feed. EM-4: all patch L +22 um; feed retune ranges for the fine mesh. EM-6: disposition against the REQ-001a sampled bands plus CAL-1 re-centring; **Mode N fallback chirp adopted** (60.75 GHz, ADC start 13 us, ramp 47 us) |
| 0.4 (CD_005) | C-12 | REG-1: back-off re-done with G_TX,max 12.3 dBi: 16 dB kept (worst EIRP 8.5 dBm); the 16 dB setting holds up to G_TX,max 12.8 dBi |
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

Inductor peak: I_pk = I_out + dI/2. Buck2: 2.0 + 0.22 = 2.22 A vs IHLP1616AB-1A Isat 5.7 A [V RES_007, Vishay; CD_013 correction, the TI-table 6 A is Irms] -> 39 %. Buck3: 0.85 + 0.31 = 1.16 A -> 20 %. Buck0/1 (DFE252012PD Isat 5.2 A): 1.25 A -> 24 %. All <= 80 % in normal operation.
At current limit (fault), ILIM_FWD max Buck2 = 6.0 A [V] is **105 % of Isat 5.7 A (-5 % margin)**; Buck3 5.4 A = 95 % (+5 %). **CD_013 L-1 restated:** the inductor can enter soft saturation (Isat defined at a 20 % L drop for IHLP [E]) only in a current-limit fault, where the PMIC cycle-by-cycle limit still bounds the peak; TI Table 53 recommends this inductor family for the LP8752x. Accepted, L-1 remains minor; not acceptable as a normal-operation condition (normal 39 %). DCR 21 mohm max: P = 2.0^2 x 0.021 = 84 mW.

### C-3.1 L3/L4 ordering code (CD_011)

DigiKey sells IHLP1616ABERR47M1A only as a 4,000-pc reel (RES_006). Cut-tape variants M11 and MA1 exist.
Design needs (from C-3 above): L = 0.47 uH; normal-operation peak 2.22 A (Buck2), so Isat >= 2.22/0.8 = 2.8 A for the 80 % derating rule; DCR <= 21 mohm max (84 mW, the value used in C-3 and the PDN model); same IHLP-1616 land pattern; and Isat as close as possible to ILIM_FWD max 6.0 A (L-1).
- **CD_013 update (RES_007):** M1A and M11 are the same part electrically (suffix = series code, packaging codes are EK/ER): L 0.47 uH, DCR 19/21 mohm typ/max, Irms 6.0 A, **Isat 5.7 A**, SRF 117 MHz, 40 V, 4.06 x 4.45 x 1.2 mm max. So the 6 A assumed above was Irms; M1A itself is 5.7 A and the margins in C-3 are corrected. M11 meets every need in the list (DCR 21 <= 21 mohm, same size/land pattern, 0.47 uH): **M11 adopted as approved cut-tape alternate** (no electrical change; PDN model DCR unchanged). MA1 rejected (different High-Saturation series, DCR 22 mohm max > 21; Isat 13 A would remove L-1 but changes DCR and SRF, would need re-simulation).
- (CD_011 text, superseded) M11: Isat 5.7 A (RES_006 distributor figure, not datasheet). Normal operation: 2.22/5.7 = 39 %, passes. At current limit it is 5 % below 6.0 A, so L-1 gets slightly worse (IHLP powder cores saturate softly, so the effect at ILIM is a further gradual L drop, not a hard collapse [E]). DCR and pad drawing: **not checked**.
- MA1: no Isat/DCR figure available to this task.
- **Decision: keep M1A** as the design part. The Vishay IHLP-1616AB-1A datasheet (https://www.vishay.com/docs/34252/ihlp1616ab1a.pdf) could not be opened in CD_011 (no web access), so neither alternate can be confirmed against DCR <= 21 mohm and the footprint. M11 is a **conditional alternate** for the prototype build: acceptable if the datasheet shows DCR max <= 21 mohm, L 0.47 uH +/-20 % and the same land pattern. Issue L-2 to research-engineer. Buying a reel or a DigiKey Digi-Reel of M1A also avoids the question.

## C-15 CP2105 VBUS sense divider (CD_013, CP-1)

Data [V-mirror, CP2105 DS Rev 1.2 via RES_007]: VBUS abs max 5.8 V (VDD >= 3.0 V) or VDD + 3.6 V (VDD unpowered); VBUS detection threshold 2.5 V min; Fig 9 note 5 divider 24 k (top) / 47 k (bottom). USB VBUS at the device: 4.40-5.25 V [USB 2.0, E: low-power device minimum].
Formula: V8 = VBUS x R101 / (R6 + R101). Nominal 5.0 V -> 3.31 V.
- Max: 5.25 V, R101 +1 %, R6 -1 % -> **3.50 V**. Limit with VDD = 0 V: 3.6 V (margin 0.10 V, 3 %); with VDD >= 3.0 V: 5.8 V (margin 2.3 V). Direct connection (old R6 1 k into a high-impedance pin) would put 5.25 V on the pin, which exceeds VDD + 3.6 V whenever VDD < 1.65 V (start-up ramp, up to 1 ms).
- Min: 4.40 V, R101 -1 %, R6 +1 % -> **2.89 V** >= 2.5 V threshold (margin 0.39 V).
- Power: 5.25^2 / 71 k = 0.39 mW total; R6 0.13 mW, R101 0.26 mW vs 63 mW rating (0.4 %), well inside the 50 % derating rule.
- VBUS bias current 120 uA max is the regulator bias, not the VBUS pin; VBUS pin input leakage not stated in the data read [U]: a 1 uA leakage would shift V8 by 16 mV (negligible).
Decision: fit the divider. Classification: minor, USB-sense only.

### C-15.1 CD_014 recheck: self-powered U5 (CP-2)

Configuration [V-mirror, CP2105 DS Rev 1.2 Fig 9, Table 3 VIO 1.8 V to VDD]: VDD = REGIN = VIO = VDD_3V3 (3.3 V +/-2 % Buck0 [V SNVSAW2B]), regulator bypassed. VDD 3.234-3.366 V must lie inside the VDD range for the regulator-bypassed configuration [U: expected 3.0-3.6 V; this task did not re-open Table 3; confirm the row at G6].
VIO <= VDD: identical net, holds in all states (CD_013 violation, J2 on / USB off: VIO 3.3 V with VDD 0 V, is removed).
Divider V8 = VBUS x R101 / (R6 + R101), 1 % parts (Python):
| VBUS | V8 min | V8 max | Limit VDD = 0 (VDD + 3.6 V) | Limit VDD = 3.3 V (5.8 V abs, 2.5 V detect) |
|---|---|---|---|---|
| 4.40 V | 2.89 V | 2.93 V | 3.6 V, pass | > 2.5 V detect, margin 0.39 V |
| 5.00 V | 3.29 V | 3.33 V | 3.6 V, margin 0.27 V | pass |
| 5.25 V (USB 2.0 max) | 3.45 V | **3.50 V** | **3.6 V, margin 0.10 V (3 %)** | margin 2.3 V |
| 5.50 V (non-compliant host) | 3.62 V | 3.67 V | **exceeds** | pass |
Result: inside abs max for USB-compliant hosts in both states. The VDD = 0 case is now a normal operating state (USB attached, J2 off), not only a 1 ms start-up transient, so the 3 % margin does not satisfy a 10 % derating intent. Option (orchestrator decision CD14-Q1, not applied: the user asked to keep the divider): R101 47 k -> 39 k gives V8 3.27 V max at 5.25 V (margin 0.33 V) and 2.70 V min at 4.40 V (0.20 V above detect). Thevenin 15.9 k; if the VBUS pin has an internal clamp to VDD [U, not stated], the back-feed into VDD_3V3 with J2 off is <= (3.50 - 0.5)/15.9 k = 0.19 mA, harmless.
Power: unchanged 0.39 mW total. R44 10 k to VDD_3V3: 1.1 mW only while RST# is held low; 0 otherwise. U5 VDD current now adds to Buck0 (CP2105 active supply about 20 mA [U, check DS Table 4]); Buck0 load 75 mA [E] -> ~95 mA, ILIM_FWD min 2.3 A: negligible.

## C-16 LC-1/LC-2 remote sense vs 2 oz inner copper (CD_014)

Data [V SNVSAW2B, docs/datasheets/LP87524J-Q1_datasheet.pdf via pdftotext]: (1) Description: "supports remote voltage sensing to compensate IR drop between the regulator output and the point-of-load"; (2) pin table: FB_B0..FB_B3 are "Output voltage feedback (positive)" only; no FBN / ground-sense pin exists (Fig 5 shows an internal FBP/FBN differential stage; FBN is internal to AGND); (3) 10.1 item 4: connect FB_Bx to the processor sense pins, keep sense lines short, direct, close together, on a quiet layer, shielded by a plane, away from SW/VIN/PGND/I2C; series current-measurement resistors after the feedback connection; (4) abs max FB_Bx -0.3 V min. **Not stated anywhere in the datasheet:** FB input current/impedance, a limit on sense-trace resistance, a limit on what may sit between COUT and the sense point, or loop-stability conditions for remote sense. Only COUT 10-22 uF per phase, CPOL, total <= 100 uF and ESR 2-10 mohm are given (6.5).
Consequences:
- Ground sense: none. The U1-ground to U2-AGND offset (return current x ground-plane R) stays uncorrected in every option; remote sense corrects only the supply-side copper.
- Sense-trace resistance: with an unspecified FB input current, use RSNS <= 1 ohm [E]; an input current of 10 uA [E, assumed] would then give 10 uV error. pdn.cir uses RSNS = 50 mohm.
- DC benefit (removed IR term): Buck2 2.0 A [E peak chirp] x (0.78 mohm L5 + 0.578 mohm) = 2.7 mV; Buck1 1.0 A x 1.7 mohm = 1.7 mV. The KS 1 margins in SIM_005 are a few mV, so these terms matter, but they are small against +/-2 % VOUT accuracy (20 mV).
- Buck2 stability risk (C-4.6 recap, updated for CD_008 parts): L5 40 nH with 557.6 uF (3 x 18 + 4 x 0.8 + 4 x 0.1 + 5 x 100 uF) -> f0 = 33.7 kHz, Z0 = 8.5 mohm; the five 15 + 33 mohm polymer branches give 9.6 mohm in parallel (Rd/Z0 = 1.13, well damped, unlike rev 0.3). Above about R/(2 pi L) = 38 kHz the L5 path behaves as a first-order L-R lag that approaches -90 deg near a 4 MHz current-mode loop's crossover (assumed 100-400 kHz [E], not published). Remote sense on Buck2 therefore remains HIGH RISK without TI confirmation (TI E2E question, C-4.10 item 3).
- Buck1 remote sense: no filter inductor; only 1.7 mohm plus plane/via inductance (about 0.1-0.3 nH [E]) between C21 and the balls. Low risk, but needs a new local/remote 0R pair on FB_B1 (R102/R103 reserved).
- Option (b) 2 oz L3: halves the plane term (LC-1 0.289 mohm, LC-2 0.85 mohm) with no loop change; meets both limits on paper; cost is a stack-up / fab change (PCB engineer; 2 oz inner may need a wider minimum trace/space on L3 [U]).
Designer smoke runs (LTspice 26.1.1, KS 10 nominal, SCEN 3 only; **not of record, not a stability proof**): base V0: VDD_1V0_RF min 0.98452 V, VDD_1V2 min 1.18929 V; Va1 (Buck2 remote, 0.578/1.7 mohm): 0.98750 V / 1.18762 V; Va2 (both remote): 0.98750 V / 1.18865 V. No oscillation at KS 10 nominal; the KS 1 bound, corners and loop-gain runs are for SIM_006.
Recommendation: (1) simulate all variants (handoff SIM_006); (2) prefer (b) 2 oz L3 if the PCB engineer accepts it (no electrical risk); (3) Buck1 remote sense as a fallback for LC-2; (4) Buck2 remote sense only with TI confirmation plus a SIM_006 pass at KS 1 and all corners.
**G4 impact if (a) is adopted:** significant electrical change (feedback topology). Resets G4 for REQ-013/REQ-014/REQ-015 PDN results (SIM_005 void for the changed rail), needs schematic change (R102/R103, R47/R48 fitting swap) and G3 re-review; new revision. Option (b) alone is a layout/stack-up change: G4 re-run limited to the copper-resistance corners (RPCB10/RPCB12), G5 affected.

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

#### C-4.10.1 Draft TI E2E post (Power management forum; user decision 2) - to be posted by a human. **Updated CD_005** (adds the buck-node dampers, max Cout and current-limit questions; supersedes the CD_004 text)

> **Title:** LP87524J-Q1: maximum output capacitance, current limit and stability for Buck2/Buck3 with an LC post-filter (IWR6843 1.0 V RF rail, LDO bypass)
>
> We power an IWR6843 (1.0 V RF rail in LDO-bypass mode, window 0.95-1.05 V) from an LP87524J-Q1 at the OTP defaults (Buck2 1.000 V, Buck3 1.800 V, forced PWM, fsw 4 MHz, L = 0.47 uH IHLP1616AB-1A, VIN 4.3-4.8 V). FB_B2 senses at the local capacitors. No I2C writes: all settings are OTP defaults.
> **Buck2 output:** 3 x 22 uF X7R 1206 local (about 60 uF effective) plus an R-C damper (100 uF polymer, ESR <= 15 mohm, in series with 15 mohm), then a 40 nH power inductor (Coilcraft XGL4020-400MEC, DCR 0.78 mohm), then at the radar 3 x 22 uF X7R 0805, 2 x 100 uF polymer (ESR 10-25 mohm), 4 x 1 uF, 4 x 100 nF. **Total 436 uF nominal** (about 418 uF effective). Load: 0.6 A static plus a 1.4 A chirp step (estimate), 100 ns-1 us edges, 59 us on / 89 us period.
> **Buck3 output:** 2 x 22 uF local plus the same R-C damper (100 uF + 15 mohm), 150 nH (Bourns SRP4021HMT-R15M, 3.5 mohm), then 2 x 22 uF, 100 uF polymer (ESR 25-40 mohm), 4 x 1 uF, 2 x 100 nF, two 0.5 uH ferrite sub-filters each with 1 uF + 100 nF + (4.7 uF + 0.68 ohm). **Total about 304 uF nominal.** Load 0.30 A + 0.45 A step.
> SNVSAW2B section 6.5 lists 100 uF maximum total output capacitance per phase.
> 1. **What is the maximum output capacitance per phase** that keeps Buck2/Buck3 stable and lets soft start complete, as nominal or as effective capacitance? Does capacitance behind a 40-150 nH series inductor, or in series with a 15 mohm damping resistor, count fully?
> 2. **What is the current limit (ILIM) of each buck in the LP87524J OTP configuration**, and what happens if the soft-start charging current reaches it? Our estimate of the soft-start inrush at 3.8 mV/us (3.23-4.4 mV/us) is 1.8-2.1 A on Buck2 (436 uF) and 1.1-1.3 A on Buck3 (304 uF).
> 3. Is the control loop current-mode with fixed internal compensation? What are the crossover frequency and phase margin at 44 uF (the datasheet condition), and how do they scale with output capacitance? Can TI run our networks in the LP87524 SIMPLIS model, or share the model, so we can check it ourselves?
> 4. What 0.6 -> 2.0 A load-step response (droop, recovery time) should we expect with this output network?
> 5. How does the +/-2 % output accuracy split into unit-to-unit, temperature and load/line?
> 6. Do any LP87524x OTP variants have a Buck2 default above 1.000 V? (We found none in SNVU663A Table 3-1.)
> Thank you.

Inrush check for item 2 (CD_005): I = C dV/dt. Buck2: 436.4 uF x 3.8 mV/us = 1.66 A; scaled from the SIM_002 measurement (1.383 A at 336.4 uF): **1.79 A**; at the 4.4 mV/us slew maximum about **2.07 A**. Buck3: 303.8 uF -> 1.15 A; scaled from SIM_002 (0.755 A at 203.8 uF): **1.13 A**, 1.31 A at 4.4 mV/us. Ratings 4 A (Buck2) / 2.5 A (Buck3) [V via CD_002]; **OTP ILIM not verified [U]**. Pass rule: inrush <= 80 % of the OTP ILIM, i.e. Buck2 ILIM >= 2.6 A and Buck3 ILIM >= 1.7 A. If ILIM is lower, the bucks may current-limit during soft start (slower ramp, PGOOD later; NRESET margin is 11.65 ms, so a 2x slower Buck2 ramp is still covered) [E].

### C-4.11 Rev 0.4 CD_005: PDN-4, PDN-5, PDN-6 (SIM_002 findings)

**Method.** Linear replica of the pdn.cir averaged Buck2 and Buck3 paths in Python/numpy (MNA, backward Euler 20 ns; AC loop gain T = -V(out)/V(fb) with the fb input broken; scratch tool, not delivered). It is exact for the averaged SW=0 model, because the averaged buck cancels VIN and is linear without the clamps. Check against SIM_002 (LTspice 26.1.1):

| Quantity | SIM_002 | Replica | 
|---|---|---|
| VDD_1V0_RF min/max, nominal, KS 10 (33 nH) | 0.9791 / 1.0138 V | 0.9791 / 1.0137 V |
| VDD_1V0_RF min, nominal, KS 1 (33 nH / 40 nH) | 0.9466 / 0.9464 V | 0.9468 / 0.9470 V |
| VDD_1V0_RF min, 32-corner set incl. VSM 0.98, KS 10, 40 nH | 0.9559 V (256 corners) | 0.9560 V |
| Buck2 PM KS 10 | 21.9-51.2 deg | 27.3 deg nominal, 19.1-34.3 deg over 16 C/L/ESR corners |
| Buck3 PM KS 10 | 14.9-22.9 deg | 13.6-16.3 deg |
| VDD_1V8_RF / VCO min, KS 10 | 1.7821 / 1.7763 V | 1.7822 / 1.7764 V |
The final candidate was then run in the full pdn.cir in **LTspice 26.1.1** (designer runs, SCEN 3, nominal parts, TE 1 us; **not of record**; netlists in the scratchpad, not delivered).

#### C-4.11.1 PDN-4: is the KS 10 calibration valid at 204-436 uF? **No.**
KS 10 (KP 20, KI 2e5) was fitted to one datasheet load step (+/-40 mV for 0.1 -> 2 A with 2 x 22 uF). It is a fixed-gain voltage-mode PI, so its crossover stays at about 170-210 kHz whatever the output capacitance. A buck with fixed internal compensation, as the LP87524J has (control type [U]: current mode assumed, asked in C-4.10.1 item 3), has a crossover that scales roughly as 1/C_out: 44 uF -> about 420 uF effective lowers it about 9.5 times [E]. Consequences:
- The **S13 phase margin FAIL** is mostly an artefact: KS 10 puts the crossover where the 0.47 uH / local-C network has already turned the phase to about -165 deg. A real loop with a lower crossover would see more phase. Not proven: TI data needed.
- The **KS 10 droop PASS is optimistic** for the same reason: the real loop is probably slower than KS 10 at 436 uF. So **PDN-5 (the KS 1 bracket) is the more important case**, and the design must not rely on KS 10.
- What does not depend on TI: (i) a buck-node network that is well damped by itself, so the loop does not need to supply damping (PDN-4 mitigation below); (ii) as much low-side margin as is practical under a slow loop (PDN-5).

#### C-4.11.2 PDN-4 mitigation: buck-node R-C dampers (independent of the TI answer)
Options evaluated (replica, KS 10 PM over 16 corners: L5 x0.8/1.2, ceramic C x0.8/1, ceramic ESR x1/2; 1.0 V min under KS 10 / KS 1 with the SIM_002 stimulus, nominal; L5 40 nH):

| Option | Buck2 total | PM KS 10 | V10 min KS 10 / KS 1 | 1.0 V filter peaking (ideal source) | Verdict |
|---|---|---|---|---|---|
| B: CD_004 + L5 40 nH | 336 uF | 19.1-34.3 deg | 0.9782 / 0.9470 | 6.74 dB (replica; SIM_002 5.06 dB) | baseline |
| D: B without C26 (less C at the buck) | 314 | 21 deg nominal | 0.9786 / 0.9461 | | **rejected**: PM not better, KS 1 worse, 4 MHz ripple source x1.5 |
| C: B + third polymer at the pins | 436 | 18.5-32.6 | 0.9810 / 0.9500 | 6.70 | PM unchanged |
| F: B with polymer ESR 25 mohm | 336 | 26 deg nominal | 0.9789 / 0.9480 | | small effect |
| J30: C27 moved to VB2_1V0 with 15 mohm series R | 336 | 65.9-75.0 | 0.9753 / 0.9479 | 7.22 (+0.5 dB) | capacitance-neutral alternative; costs 2.9 mV KS 10 low-side margin |
| damper 22 uF ceramic + 15-47 mohm at VB2 | 358 | 29-51 | 0.9786 / 0.9477 | | too small |
| damper 47 uF ceramic + 22-33 mohm at VB2 | 383 | 48-70 | 0.9790 / 0.9485 | | works; no PDN-5 benefit |
| **L30: B + C28 100 uF polymer + R93 15 mohm at VB2 (total R 25-30 mohm) - CHOSEN** | **436** | **63.7-76.4** | **0.9793 / 0.9505** | 6.74 (unchanged) | best PM and best KS 1 result |

Damper design: the R-C branch must look resistive at the model crossover (170 kHz: X_C(100 uF) = 9.4 mohm < R) and R must be close to the characteristic impedance of the buck-node network. R_total sweep for 100 uF: 22 mohm 69-75 deg, 30 mohm 61-77, 47 mohm 52-70, 68 mohm 41-60, 100 mohm 35-55 deg. Chosen: polymer ESR <= 15 mohm (actual about 8-15 [E]) + **R93 = 15 mohm 1 %** -> R_total 23-30 mohm, PM >= 60 deg across the ESR spread. A discrete R fixes the damping independently of the polymer ESR.
**Buck3 (C29 + R94, same parts):** PM 13.6-16.3 deg -> **57.3-64.8 deg** (R_total 30 mohm; 59.7-68.0 at 25 mohm) over 8 corners (C x0.8/1, L6 x0.8/1.2, C52 ESR 25/40). VDD_1V8_RF min 1.7831 V, VCO min 1.7773 V (KS 10), 1.7765 / 1.7714 V (KS 1): unchanged or better. Moving C52 to VB3 instead (capacitance-neutral) gives the same PM but costs 15 mV of VCO low-side margin (1.7622 V): rejected. Removing C25 (PM 48-53 deg) raises the 1.8 V ripple source x2 (about -6 dB of the +9.0 dB worst margin): rejected.
Damper stress: R93 rms current 54 mA (chirp, replica) + about 19 mA at 4 MHz (share of 0.127 A rms inductor ripple [E]) -> P < 0.1 mW in a 0.1 W 0603 part (< 0.1 %). C28/C29 at 1.0/1.8 V on 6.3 V = 16 / 29 % (<= 80 %). Ripple current is in the mA range, far below the polymer rating [E].
4 MHz ripple: the R-C branch adds impedance about 48 mohm at 4 MHz in parallel with the local ceramics (about 8 mohm), so the ripple source does not change (replica H(4 MHz) -47.9 dB, unchanged).
**Cost: PDN-3 grows** (Buck2 336 -> 436 uF, Buck3 204 -> 304 uF nominal). Under a current-mode loop with fixed compensation, more damped capacitance lowers the crossover but does not reduce the phase margin [E]. TI must still confirm the maximum (C-4.10.1 item 1). If TI sets a hard ceiling, the capacitance-neutral fallback is J30 (C27 moved to VB2 as the damper; Buck2 stays at 336 uF; KS 10 worst-corner minimum about 0.953 V instead of 0.957 V).

**Full-netlist LTspice 26.1.1 check (pdn.cir CD_005, SCEN 3, nominal, TE 1 us; designer run, not of record):**
| Rail | KS 10 | KS 1 | SIM_002 L5 40 nH variant (KS 10 / KS 1) |
|---|---|---|---|
| VDD_1V0_RF min / max | **0.9783 / 1.0125 V** | **0.9485** / 1.0277 V | 0.9780-1.0149 / 0.9464 |
| VB2_1V0 min | 0.9902 | 0.9545 | |
| VDD_1V8_RF min / max | 1.7826 / 1.8076 | 1.7757 / 1.8082 | 1.7821 / 1.7721 (baseline) |
| VCO / CLK min | 1.7767 / 1.7788 | 1.7706 / 1.7726 | |
| VDD_1V2 min / max | 1.1816 / 1.2236 | 1.1419 / 1.2730 | unchanged (not touched) |
| I_in avg / peak | 0.841 / 1.201 A | 0.838 / 1.146 A | |

#### C-4.11.3 PDN-5: VDD_1V0_RF >= 0.95 V with the slow KS 1 loop
Result: **improved but not closed.** C28 raises the KS 1 nominal minimum from 0.9464 to **0.9485 V** (LTspice, full netlist; the replica gives 0.9505 V and is 2 mV optimistic here). KS 1 still misses 0.95 V by 1.5 mV.
Additional passive options, LTspice full netlist, KS 1, nominal:
| Change on top of CD_005 | VDD_1V0_RF min | Gain |
|---|---|---|
| + 100 uF polymer at the pins (536 uF) | 0.9503 V | +1.8 mV |
| + 200 uF polymer at the pins (636 uF) | 0.9517 V | +3.2 mV |
| PCB VB2 -> pins 1.0 -> 0.5 mohm | 0.9494 V | +0.9 mV |
About 1.5-1.8 mV per extra 100 uF; a 3 mV margin under KS 1 would need about 300 uF more (Buck2 > 700 uF). **Not adopted**: it multiplies PDN-3 for a model bracket that is not physical.
Why KS 1 is a cliff (replica, CD_005, SIM_002 stimulus, nominal): KS 1 0.9505 V, KS 1.5 0.9603, KS 2 0.9657, KS 3 0.9713, KS 10 0.9793 V. Any loop at least 1.5 x faster than KS 1 passes with >= 10 mV margin.
Stimulus note: in the SIM_002 stimulus the 0.6 A static RF load starts 0.2 ms before the first chirp. With the static load already settled (pre-loaded), the replica gives 0.9549 V under KS 1 (+4.4 mV). The true IWR6843 RF-enable-to-first-chirp timing is [U] (C-4.10 item 6). SIM_003 runs both cases.
Setpoint corners: with -2 % setpoint (0.980 V) no passive network meets 0.95 V under KS 1 (replica 32-corner minimum 0.929 V). Under KS 1 the window rests on the PMIC loop speed and accuracy, which only TI data can settle.
**Disposition proposed (needs orchestrator/user decision; PDN-5 stays open, MAJOR):**
1. Keep C28/R93 (adopted for PDN-4; +2.1 mV on PDN-5).
2. LC-1 layout target 0.7 mohm (limit stays 1.0 mohm): +0.4-0.6 mV, at no cost on a 2 oz plane.
3. Replace "KS 1 at nominal" with a datasheet-anchored acceptance once TI answers C-4.10.1 items 3-4 (crossover/load-step data at 436 uF). If TI shows a crossover >= 1.5 x the KS 1 crossover (KS 1 fc 9.4-10.4 kHz, so >= 15 kHz), PDN-5 closes with >= 10 mV.
4. First-board acceptance test (independent of TI): scope VDD_1V0_RF at the U1 balls at frame start in Mode N and Mode F, 20 MHz bandwidth: min >= 0.955 V (5 mV guard). If it fails: fit the 200 uF pin option (footprints C27B/C27C may be reserved by the PCB engineer, DNP) and re-test.
Hardware alternatives that remove the loop dependence (IWR6843 internal 1.0 V RF LDO fed at 1.3 V, or a dedicated 1.0 V POL) are architecture changes (G2). The LDO route adds about 0.3 V x 2 A = 0.6 W on the die (Tj +13 C, TH-1 worse). Listed, not recommended.

#### C-4.11.4 PDN-6
**(a) L5 = Coilcraft XGL4020-400MEC adopted** (40 nH +/-20 %, DCR 0.66 typ / 0.78 mohm max, Isat 16.7 A at 10 % drop, Irms 35 A [V via RES_004 search excerpt; human PDF check pending]). SIM_002 section 3: all windows and ripple pass (1.0 V 0.9559-1.0371 V over 256 corners; worst ripple margin +7.9 dB; peaking 5.06 dB <= 6). Isat margin: Buck2 peak 2.22 A = 13 % of Isat; at a 6 A current limit, 36 %. Loss 2.0^2 x 0.78 mohm = 3.1 mW. **L6 = Bourns SRP4021HMT-R15M** (150 nH, 3.5 mohm max, Isat 22 A [V Digi-Key via RES_004]): drop at 0.85 A 3.0 mV (was 4.3 mV at 5 mohm), loss 2.5 mW.
**(b) Absolute Zout targets (replace the S13-2 ratio criterion).** Target impedance = allowed dynamic excursion / load step:
- VDD_1V0_RF: low-side budget 50 mV - setpoint 20 mV (2 %) - IR 2.0 A x 1.78 mohm = 3.6 mV - 3 mV guard = 23.4 mV; step 1.4 A -> **Z_t = 16.7 mohm**, 1 kHz-1 MHz.
- VDD_1V8_RF (sets the VCO/CLK pins): 1.764 V (1.800 - 2 %) - 0.85 A x 6.5 mohm = 5.5 mV - FB3 drop 5 mV - 3 mV guard - 1.710 V = 40.5 mV; step 0.45 A -> **Z_t = 90 mohm**.
- VB2_1V0 / VB3_1V8: no window at these nodes; report only.
Pass rule: |Z(f)| <= Z_t at nominal parts for KS 10 and KS 1. Where |Z| exceeds Z_t, the target-impedance method is sufficient but not necessary (it assumes the worst spectral alignment), so S13-2 passes only if the time-domain S5/S7 window at the same loop setting passes with >= 3 mV margin. Expected: VDD_1V0_RF about 23-25 mohm peak at about 35-40 kHz with KS 10 (above Z_t, so the time-domain rule governs); VDD_1V8_RF about 60 mohm (pass).
**(c) Chirp-synchronous line (S2-O1: 134.7 kHz on VCO/CLK 68-203 uVrms vs Table 7-2 83 uVrms) - decision: Table 7-2 is not applied to chirp-synchronous load lines.** Reason: Table 7-2 gives the ripple that produces a -105 dBc spur (research_report 3.2), i.e. asynchronous ripple on the LO supply. The chirp-rate lines are the Fourier series of the chirp load current itself. On the 1.0 V rail the same line is about **1.6 mVrms at 134.7 kHz and 269.4 kHz** (replica, KS 10 and KS 1, 100 ns and 1 us edges), 47 dB above the 7 uVrms 1.0 V entry. No IWR6843 design with a 1.4 A chirp step can meet that, TI's EVM included, so the table cannot be meant for these lines [E]. A chirp-synchronous disturbance repeats identically in every chirp: it is a fixed in-chirp phase/frequency error, not a Doppler-spreading spur [E].
Limits that do apply to these lines: (1) the DC/transient windows (S5/S7); (2) VCO/RF and CLK/RF line ratio <= 0 dB at 269.4 kHz (S12, passes at -2.82 dB) and <= +3 dB at 134.7 kHz (passes at +1.33 dB), so the sub-filters do not amplify them; (3) Table 7-2 still applies to all asynchronous content (buck fsw band, harmonics, coupled noise) at the listed frequencies. **Residual risk (minor, open):** first-board check of the IF spectrum on a corner reflector and with no target for range-bin spurs at the chirp-rate harmonics. Changing the chirp period (Mode N fallback 77.0 us) moves the lines to 12.99 kHz multiples.
**(d) Stale C27 comment in pdn.cir fixed** (C27 fitted since 2026-12-03).
**(e) RES_004 parts in the CSV**: L5, L6, C33/C27/C28/C29 (T520V107M006ATE015, alternate T520B107M006ATE015 for lead time), C52 (T520B107M006ATE040), D1 (Nexperia PMEG3050EP,115), F1 (Bourns MF-MSMF300/6X-2), J2 (CUI PJ-202AH). Human PDF checks still open (PARTS-1): F1 hold current at 50 C (est. 2.2-2.4 A, need >= 2.0 A); F1 Vmax 6 V vs VIN 5.25 V = 87.5 % (a PTC is rated by interrupt voltage, so the 80 % semiconductor rule does not apply directly; accept if the datasheet allows 6 V continuous [U]); D1 Rth(j-a): needs <= 60 C/W, i.e. about 6 cm2 cathode copper [E] (Tj = 50 + 0.58 W x 60 = 85 C; with 120 C/W 120 C vs 125 C derated); J2 centre pin 2.0 vs 2.1 mm.

### C-4.12 Rev 0.4 CD_007: PDN-7 (SIM_003 F-3, F-4, F-5, F-6) - user-approved fix

Inputs: SIM_003 (`ltspice/simulation_results.md`, `handoffs/SIM_003.json`, netlists `ltspice/pdn05/`), SNVSAW2B (LP87524B/J/P-Q1, Apr 2017, rev. Dec 2018) [V, opened in this task: local text copy of https://www.ti.com/lit/ds/symlink/lp87524j-q1.pdf].
Evidence class: **designer LTspice sanity runs** (LTspice 26.1.1 for Windows, SIM_003 netlists edited with the CD_007 changes; scratch only, not of record). Not simulation verified; SIM_004 must repeat everything below.

#### C-4.12.1 What was wrong

| SIM_003 item | Root cause found in CD_007 |
|---|---|
| F-4 Zout VDD_1V0_RF 22.0 mohm @ 38.9 kHz (KS 10) | Parallel resonance of L5 (40 nH) with the post-L5 capacitance, poorly damped: the two polymers (C27, C33) have 15 mohm ESR each (7.5 mohm in parallel) while the tank impedance is about 12 mohm. R93 (buck-node damper) has no effect on it (R93 15 vs 33 mohm: 24.1 vs 24.6 mohm, polymer ESR 10 mohm corner). |
| F-4 KS 1: 35.6 mohm @ 4.5 kHz | Loop-limited (slow PI plus the model's RI current term); **insensitive to capacitance** (+0/+100/+200 uF: 35.5-35.6 mohm). Cannot be met passively; handled by the C-4.11.4 b rule (transient margin >= 3 mV at the same KS). |
| F-3 KS 1 min 0.95026 V | Slow integrator recovery after the 0.6 A static step (stimulus i, 0.2 ms before the chirp) plus the chirp droop. Sensitivity: about +1.7 mV per extra 100 uF; damping also helps (below). |
| F-5 Buck3 inrush 3.75-3.86 A | **Model artifact.** In the S1 bench VIN ramps 0 -> VIN in 200 us and Buck3 (start-up delay 0) started at t = 0: the peak occurs at 31 us with VIN_5V at about 0.6 V (designer replica: I(L3) crosses 3.0 A at 30.9 us; VIN_5V reaches 4.0 V only at 187 us), i.e. integrator wind-up while VIN was too low. The LP87524J cannot enable a regulator before VANA exceeds VANA_UVLO (2.51/2.63/2.75 V rising) and NRST POR/OTP read [V SNVSAW2B 7.3.3 Power-Up, electrical table]. After that phase, I(L3) = 1.068 A, matching C dV/dt. |
| F-6 Buck3 PM 38.4 deg at R94 47 mohm + ESR 25 mohm | S8 sweep shows Buck3 PM falls with R94 + C29 ESR: 25 mohm total 61.5 deg, 40 mohm 52.0 deg, 58 mohm 42.9 deg. A 15 mohm 1 % part plus 25 mohm ESR plus layout resistance approaches the 45 deg limit. |

#### C-4.12.2 Changes

1. **C42, C43** added: 2 x 100 uF polymer, KEMET T520V107M006ATE015 (same part as C27/C33/C28/C29), on VDD_1V0_RF.
2. **Series damping resistors on all four VDD_1V0_RF polymers**: R97 (C33), R98 (C27), R95 (C42), R96 (C43), 33 mohm 1 %, Vishay WSL1206R0330FEA. Branch R = 33 + ESR 10-25 = 43-58 mohm.
3. **LC-1 limit 1.0 -> 0.7 mohm** (VB2_1V0 -> U1 VIN_13RF pins); 0.7 mohm was already the CD_005 layout target.
4. **R94 15 -> 10 mohm** (Vishay WSL1206R0100FEA). **R93** stays 15 mohm, MPN Vishay WSL1206R0150FEA (was TBD).
5. Model only: BUCK soft-start timer starts when V(vin) > VUV = 2.75 V (VANA_UVLO rising max) instead of at t = 0 (`Btmr/Ctmr` in `pdn.cir`). No hardware change.

Rejected alternatives: one extra polymer only (KS 10 Zout 18.4 mohm nominal, FAIL); series R on C27/C33 without extra C (21.0 mohm at L5 +20 %, FAIL); smaller L5 (costs 4 MHz attenuation, the S3 1.0 V margin is +10.9 dB); FB_B2 divider or split sense (SNVSAW2B gives no FB_Bx input impedance or bias current; remote sense unstable, SIM_003 S11); higher Buck2 VSET (needs I2C, rejected by the user in CD_004).

Damping check (closed form): post-L5 capacitance about 458 uF (58 uF ceramic + 4 x 100 uF), f0 = 1/(2 pi sqrt(40 nH x 458 uF)) = 37.2 kHz, Z0 = sqrt(L/C) = 9.3 mohm. Four branches of 43-58 mohm in parallel = 11-15 mohm, i.e. about Z0 (critical-damping region), versus 2.5-6 mohm (under-damped) without the resistors.

#### C-4.12.3 Inrush against the LP87524J current limit (SIM_003 F-5, C-4.10.1 item 2)

ILIM_FWD, peak per switching cycle, LP87524B/J, VVIN_Bx >= 3 V [V SNVSAW2B 6.5 electrical characteristics]: **Buck2 4.7 min / 5.4 typ / 6.0 max A; Buck3 4.2 / 4.8 / 5.4 A** (2.8-3 V: Buck2 4.0 min, Buck3 3.6 min). Behaviour at the limit [V SNVSAW2B 7.3.7.2]: the regulator keeps regulating at the peak limit (cycle by cycle) and sets BUCKx_ILIM_INT after 20 us; it is disabled only if FB stays below 0.35 V for 1 ms (7.3.7.3.1). Soft start: 200 us typ from ENx to 0.35 V, then 3.8 mV/us (3.23-4.4 mV/us) slew; note (4) says output capacitance and current limits may limit the slew rate.

Formula: I_L,pk = C_total x dV/dt + I_load + dI_L/2. dI_L/2 from C-3 at VIN 5.25 V: Buck2 0.216 A, Buck3 0.315 A.

| Buck | C_total nominal | 0 -> 0.35 V phase (1.75 mV/us) | slew 3.8 / 4.4 mV/us | + dI_L/2 (no load) | + full static load | ILIM_FWD min | Ratio (no load / with load) | <= 80 %? |
|---|---|---|---|---|---|---|---|---|
| Buck2 | 636.4 uF | 1.11 A | 2.42 / 2.80 A | 3.02 A | 3.62 A (0.6 A) | 4.7 A | 64 % / 77 % | yes |
| Buck3 | 303.8 uF | 0.53 A | 1.15 / 1.34 A | 1.65 A | 2.03 A (0.38 A) | 4.2 A | 39 % / 48 % | yes |

U1 is held in reset (NRESET low until PGOOD + 11 ms debounce), so the full static load during the ramp is pessimistic [E]. Even at the limit, the time to reach 0.35 V is 0.35 V x 636.4 uF / 4.7 A = 47 us << 1 ms, so the short-circuit timer cannot trip [E].
Designer LTspice (S1 bench with the CD_007 model, KS 10, VIN 4.75/5.0/5.25 V, no load during start-up, 3.8 mV/us): **IL2 peak 2.438 A, IL3 peak 1.158 A** (averaged model, no ripple), I_in peak 1.35-1.49 A, NRESET margin 11.64 ms, VDD_1V0_RF max 1.0138 V. Was 3.75-3.86 A (artifact) in SIM_003.
Margin to ILIM_FWD min: Buck2 2.44 A + 0.22 = 2.66 A (57 %), Buck3 1.16 + 0.32 = 1.47 A (35 %). L5/L6/L3/L4 saturation: unchanged C-3/C-4 margins (Isat 5.7 A for L3/L4, CD_013; inrush peaks 2.66 A / 1.47 A = 47 % / 26 % of Isat).

#### C-4.12.4 Results (designer LTspice, nominal unless stated; not of record)

| Check | SIM_003 (CD_005) | CD_007 | Limit |
|---|---|---|---|
| Zout VDD_1V0_RF peak 1 kHz-1 MHz, KS 10 | 22.0 mohm | **13.2 mohm** | <= 16.7 mohm |
| same, polymer ESR 10/25 mohm x L5 x0.8/1.0/1.2 (6 corners) | - | **12.0-14.5 mohm** | <= 16.7 |
| Zout VDD_1V0_RF, KS 1 | 35.6 mohm | 34.5 mohm (loop-limited) | rule C-4.11.4 b: S5 margin >= 3 mV at KS 1 |
| Zout VDD_1V8_RF KS 10 / KS 1 | 52.8 / 42.9 | 52.7 / 43.0 mohm | <= 90 |
| S5 KS 1, TE 100 ns, stimulus (i) 1.0 V min | 0.95026 V | **0.95527 V** (+5.3 mV) | >= 0.950 (aim >= 0.955) |
| S5 KS 1, TE 100 ns, stimulus (ii) | 0.95475 V | **0.95948 V** | same |
| S5 KS 10, TE 100 ns, (i) / (ii) min, max | 0.97936 / - , 1.0289 (KS 1) | 0.98378 / 0.98418 V; max 1.0227 V (KS 1), 1.0104 V (KS 10) | 0.95-1.05 |
| S5 1.8 V RF / VCO / CLK min, KS 1 (i) | 1.7764 / 1.7713 / 1.7733 | 1.7763 / 1.7713 / 1.7733 V | >= 1.71 |
| S5 1.2 V min, KS 1 (i) | 1.1415 | 1.1415 V (unchanged; not part of this fix) | >= 1.14 |

KS 1 sensitivity used to choose the values (stimulus i, TE 100 ns): extra 100 uF polymers (no series R) 0/1/2/3: 0.95026/0.95204/0.95378/0.95531 V; with C42/C43 and series R 0/22/33 mohm: 0.95343/0.95435/0.95475 V; 33 vs 47 mohm with PCB 1.0/0.7 mohm: 0.95475/0.95527 (33 m) and 0.95522/0.95574 V (47 m). 47 mohm was not chosen: Zout at polymer ESR 25 mohm rises to 14.1-15.8 mohm (over-damped).

Loop gain (Middlebrook injection, S8 bench + CD_007 network, 64 corners: load 0.6/2.0 A (Buck3 0.22/0.67 A), R94 10 / 15.15 mohm, C28/C29 ESR 10/25 mohm, VDD_1V0_RF polymer ESR 10/25 mohm, L5 x0.8/1.2, KS 1/10):

| | KS 10 | KS 1 |
|---|---|---|
| Buck2 PM | 58.2-108.3 deg | 98.7-100.6 deg |
| Buck3 PM, R94 = 10 mohm | **>= 55.3 deg** (worst at C29 ESR 25 mohm) | >= 102.7 deg |
| Buck3 PM, R94 = 15.15 mohm | >= 51.9 deg | >= 103.4 deg |
| GM | no -180 deg crossing | no -180 deg crossing |

R94 choice: with 10 mohm the worst plausible branch (10.1 + 25 mohm ESR + <= 5 mohm layout = 40 mohm) sits where S8 gave 52.0 deg, against 45 mohm (about 49 deg by interpolation) for 15 mohm. Lower R94 is still well inside the damped region (R94 = 0 + ESR 10 mohm gave 53.1 deg in S8). The ceramic-capacitance and setpoint corners of S13 (1024 steps) were not in this 64-corner run: SIM_004 must cover them.

#### C-4.12.5 Ratings of the new and changed parts

| Part | Stress | Rating | Derating |
|---|---|---|---|
| C42, C43 (T520V107M006ATE015) | 1.0 V DC + < 30 mV | 6.3 V | 16 % (<= 80 %) |
| R95-R98 33 mohm (WSL1206) | chirp AC current 1.4 A x sqrt(0.664 x 0.336) = 0.661 A rms total; bound: all of it in one branch: 0.661^2 x 0.033 = 14.4 mW; shared by 4: 0.9 mW | 0.25 W [S Vishay WSL doc 30100, human PDF check] | <= 5.8 % (<= 50 %) |
| R93 15 mohm | bound: all chirp AC current through C28: 0.661^2 x 0.015 = 6.6 mW; 4 MHz ripple 0.124 A rms bound: 0.23 mW | 0.25 W [S] | <= 2.7 % |
| R94 10 mohm | Buck3 chirp AC 0.45 x 0.473 = 0.21 A rms bound: 0.45 mW; ripple 0.18 A rms bound: 0.33 mW | 0.25 W [S] | < 1 % |

WSL1206 rating and the availability of the 10/15/33 mohm values are from the Vishay WSL series data [S]; a human or research-engineer PDF check is required (PARTS-1 list). The 1206 size is chosen for Kelvin-free 2-terminal mounting with low pad resistance; layout resistance in each damper loop <= 5 mohm (LC-1 note).

#### C-4.12.6 Impact and open items

- PDN-3: Buck2 total 636.4 uF nominal (was 436.4), 6.4 x the SNVSAW2B 100 uF/phase figure. The TI E2E question (C-4.10.1) must quote 636 uF and the R-C damped structure. Behavioural loop PM stays >= 58 deg (KS 10), but TI's current-mode loop is not modelled.
- Board area: two extra 7343 cases and four 1206 resistors at U1 (about 2 x 7.3 x 4.3 + 4 x 3.2 x 1.6 mm2 plus vias).
- BOM: no new capacitor line item (same KEMET part); three resistor line items (10, 15, 33 mohm).
- KS 1 Zout (34.5 mohm) remains above 16.7 mohm: accepted only via the C-4.11.4 b transient rule; tolerance transient runs (SIM_003 F-1) are still missing and are the gating evidence (SIM_004).
- 1.2 V KS 1 minimum 1.1415 V (1.5 mV) is unchanged and outside this task; flagged for SIM_004 reporting.

### C-4.13 Rev 0.4 CD_008: SIM_004 F-1/F-2/F-3 (KS 1 slow-loop bound) - option study and fix

Inputs: SIM_004 (`ltspice/simulation_results.md`, `handoffs/SIM_004.json`, `ltspice/pdn06/`), SNVSAW2B (LP87524B/J/P-Q1, rev. Dec 2018) and SWRS219F (IWR6843, rev. Apr 2025), local text copies of the TI PDFs opened in this task [V].
Evidence class: **designer LTspice sanity runs** (LTspice 26.1.1 for Windows, batch via `tools/ltspice/run_simulation.py`; netlists built from the SIM_004 template generator with option elements added; scratch in `simscratch/CD_008/`, .raw deleted; not of record). The CD_007 baseline reproduces SIM_004 exactly (J4 corner: VDD_1V0_RF 0.95469 V, VDD_1V2 1.13525 V). **Not simulation verified; SIM_005 must repeat everything below.**

Reference corner "J4" (SIM_004 worst KS 1 corner): KS 1, stimulus (i), VIN 4.75 V, TE 100 ns, VSM 1.00, ceramic C x0.8, L5/L6 x1.2, polymer ESR 10 mohm, C28/C29 ESR 10 mohm, R95-R98 33 mohm x0.99.

#### C-4.13.1 What the LP87524J lets us configure (SNVSAW2B) - no register behaviour assumed beyond the text
| Feature | What SNVSAW2B says [V] | Usable here? |
|---|---|---|
| Soft start / slew rate | 6.5: start-up 200 us typ (EN to 0.35 V), then output slew **3.23-4.4 mV/us, 3.8 typ**; 7.3.4.1: "When the output voltage rises to 0.35-V level, the output voltage becomes slew-rate controlled"; 7.3.4.2: "The voltage change is always slew-rate controlled, 3.8 mV/us". No slew or soft-start register exists in the register map (7.6). | **No** - fixed in silicon. Cannot reduce F-3. |
| Output-voltage set point | 6.5 / 7.6.1.8 / 7.6.1.10: BUCKx_VSET 5 mV steps for 0.73-1.4 V; Buck1 OTP default 0x75 (1.20 V), Buck2 1.00 V. Programmable range at VIN 2.8-5.5 V is 1.0-3.36 V (6.5). Registers reset to OTP on POR/UVLO/NRST (7.3.6). | Only by an I2C write after every POR (rejected by the user in CD_004, FW-2). Buck2 cannot go below 1.0 V at 5 V input. |
| Start-up / shutdown delays | 7.3.5, Table 4: BUCKx_STARTUP_DELAY 0-15 steps, DOUBLE_DELAY/HALF_DELAY; applies to ENx control only. OTP J: Buck3 0, Buck2 2, Buck0/1 5 ms. | Only by I2C before EN1 (EN1 is tied high through R10, so the OTP sequence runs at POR). No benefit for F-3 (the overshoot is within Buck2's own ramp). |
| FPWM / AUTO | 7.3.1.2: PWM above about 600 mA, PFM at light load when FPWM = 0; 7.6.1.3/7.6.1.4: BUCK1_FPWM = 0 (AUTO) and BUCK2_FPWM = 1 (forced PWM) for LP87524J. 6.5: PFM accuracy +2 % + 20 mV, ripple 14 mVpp. | Buck2/3 already FPWM. Buck1 FPWM needs I2C (rejected). **Risk noted**: at 0.3 A static (below the 600 mA PFM-to-PWM threshold) the real Buck1 may sit in PFM before the 0.3 -> 1.0 A step; the behavioural model has no PFM. First-board item. |
| Phase configuration | 8.1: J variant = four 1-phase outputs (OTP). | No (no multiphase option on this OTP). |
| Remote sense | 1 (Description) and 10.1 item 4: FB_Bx may be connected to the point-of-load sense to compensate IR drop. | Buck1: possible (no post-filter); Buck2: evaluated C-4.6, rejected (L5 inside the loop, SIM_003 S11). |
| Output capacitance | 6.5: COUT-TOTAL 100 uF per 1-phase output (local + POL); 8.2.1.3: "output capacitance higher than 100 uF per phase is not necessarily of any benefit ... maximum total output capacitance ... must not be exceeded". | Constraint (PDN-3). |

#### C-4.13.2 Option comparison - A: VDD_1V2 min 1.1352 V < 1.14 V (KS 1, ceramic C x0.8)

| Option | VDD_1V2 min KS 1, J4 (VSM 1.00 / 0.98) | KS 10 PM (Buck1, behavioural) | Zout / other rails | Inrush Buck1 vs ILIM_FWD min 2.3 A (4.4 mV/us, + dI/2 0.39 A) | Cost / area | Risk | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline CD_007 (C21 + C68 + 2nd C68 = 31.4 uF) | 1.1352 / 1.1112 | **12.5-17.6 deg** (2 corners; never run in S13) | - | 0.53 A (23 %) | - | fails | - |
| +1 / +2 / +3 x 22 uF 1206 X7R at C21 | 1.1491 / 1.1563 / 1.1608 (VSM 0.98, +2/+3: 1.1323 / 1.1368) | 14.3 / 16.3 / 18.2 deg | none | +3: 0.82 A (36 %) | 3 x 1206, ~0.03 $ each [E] | VSM 0.98 still fails; behavioural PM < 45 | rejected |
| +3 x 22 uF with one in series with 30-150 mohm | not run | 21.9-28.2 deg | | | | PM < 45 | rejected |
| **C79 100 uF polymer + R100 10 mohm at Buck1 (as C28/R93)** | **1.1730-1.1738 / 1.1490-1.1491** (ESR 10/25 mohm) | **>= 55.7 deg** (2 corners); 50.9 deg worst of 8 corners x 2 loads in the final netlist (IDX 198) | 1.0 V / 1.8 V unchanged | 131.4 uF x 4.4 mV/us = 0.58 A + 0.39 = 0.97 A (42 %); + 0.3 A static 1.27 A (55 %); + 1.0 A full load 1.97 A (86 %, pessimistic: U1 in reset) | 7343 case + 1206 R; existing line items | **Buck1 total 131.4 uF > 100 uF (SNVSAW2B 6.5): PDN-3 extended to Buck1**, TI E2E | **CHOSEN** |
| 100 uF polymer + 20 / 33 mohm | 1.1739 (20 mohm) | 60.3 / 51.7 (IDX 0), 50.2 / 44.4 (IDX 254) | | | | PM falls with R | 10 mohm chosen |
| Buck1 VSET +5 / +10 mV (I2C) | 1.1403 / 1.1453 (VSM 0.98: 1.1162 / 1.1211) | unchanged | max 1.2071 / 1.2121 (< 1.32) | | firmware | user rejected FW-2; VSM 0.98 still fails | rejected |
| PCB budget C21 -> U1 VDDIN, local sense (FB_B1 at C21) | -0.96 mV per mohm | | | | | | **LC-2: <= 1.0 mohm** (layout constraint, new) |
| Remote sense FB_B1 at the U1 VDDIN balls (SNVSAW2B 10.1 item 4) | -0.29 mV per mohm (vs -0.96 local) | not run | | | sense trace | loop now includes plane R; the 1.0 mohm LC-2 budget makes the gain < 1 mV | not adopted (kept as a layout option, no part change) |
| Buck1 FPWM (I2C) | model has no PFM: no modelled effect | | | | firmware | rejected (FW-2) | risk item only |
| Sequencing | n/a (runtime load step) | | | | | | n/a |
| Disposition by TI data / first board | | | | | | KS 1 is a bound; but the 1.2 V fix is cheap and passive | not needed for A |

Damper sizing (closed form, as C-4.11.2): L/C characteristic impedance of Buck1 with 31.4 uF: sqrt(0.47 uH / 31.4 uF) = 122 mohm; the R-C branch must be resistive at the model crossover (130-170 kHz: X_C(100 uF) = 9.4-12 mohm < R_total). R_total = ESR 10-25 + R100 10.1 (+ <= 5 mohm layout) = 20-40 mohm. Sweep: R100 10/20/33 mohm -> PM 55.7-62.0 / 50.2-60.3 / 44.4-51.7 deg: 10 mohm (as R94) chosen.

#### C-4.13.3 Option comparison - B: VDD_1V0_RF 0.95469 V vs 0.955 V aim (KS 1, J4)

| Option | VDD_1V0_RF min J4 | Zout KS 10 (<= 16.7 mohm, 8 corners + nominal) | Buck2 PM KS 10 | Inrush Buck2 (hand, 4.4 mV/us + 0.22 A) vs 4.7 A | Cost / area | Risk | Verdict |
|---|---|---|---|---|---|---|---|
| Baseline CD_007 | 0.95469 | 11.99-14.59 (SIM_004) | >= 54.9 (SIM_004) | 636 uF: 3.02 A (64 %) | - | aim -0.31 mV | - |
| R95-R98 47 mohm | 0.95523 | 12.58-**16.05** | not run | same | value change | Zout margin 0.65 mohm | rejected |
| R95-R98 68 mohm | 0.95591 | 14.82-**19.05 FAIL** | | | | | rejected |
| LC-1 0.7 -> 0.5 / 0.3 mohm | 0.95503 / 0.95538 | lower R, negligible | | | copper (plane), no BOM | layout effort; 0.3 mohm not credible on the escape [E] | **0.5 mohm CHOSEN** |
| +1 / +2 damped 100 uF polymers (33 mohm) | 0.95578 / 0.95672 | lower (more damped C) | | 736 uF: 3.46 A (74 %) / 836 uF: 3.90 A (83 %) | 7343 + 1206 each | PDN-3 grows | **+1 CHOSEN** |
| R95-R98 39 mohm + LC-1 0.5 | 0.95527 | ~15 (interpolated) | | 636 uF | value change | thin | rejected |
| +1 polymer + LC-1 0.5 (final netlist) | **0.95612**; 0.95612-0.95701 over L5 0.8/1.2 x polymer ESR 10/25 x C28/C29/C79 ESR 10/25 (8 corners); 0.95573 with ceramic ESR x2 and DCR x1.3 | **10.74-13.03** (KS 1: 33.9-34.4, loop-limited) | **53.6 deg worst** (8 corners x 2 loads) | 736 uF: 3.46 A no load (74 %); + 0.6 A static 4.06 A (86 %, pessimistic: U1 in reset) | +1 polymer, +1 resistor | PDN-3: Buck2 736 uF | **CHOSEN** |
| Buck2 VSET 1.005 / 1.010 V (I2C) | 0.95971 / 0.96472 | | | | firmware | max rises to 1.0273 / 1.0323 V; user rejected FW-2 | rejected (listed for the user) |
| Remote sense R48 | | | | | | unstable (SIM_003 S11, C-4.6) | rejected |
| Smaller L5 | | | | | | costs 4 MHz attenuation (C-4.12.2) | rejected |
| Sequencing: RF static load on >= 2 ms before the first chirp (stimulus ii) | 0.95893 (CD_007, SIM_004); 0.96026 (CD_008 final) | | | | firmware flow (mmWave SDK calibration before frame start [U]) | RF-enable-to-first-chirp timing [U] (C-4.10 item 6) | supporting evidence, not relied on |
| Disposition (C-4.11.4 b: >= 3 mV to 0.95 V at the same KS) | margin 4.7 mV (CD_007) / **6.1 mV (CD_008)** | | | | | VSM 0.98 corners still 0.9357 V (PDN-5) | VSM 0.98 stays with PDN-5: TI loop data or first-board test |

#### C-4.13.4 Option comparison - C: KS 1 start-up overshoot VDD_1V0_RF 1.050-1.054 V before NRESET

Designer S1 (KS 1, VIN 5.0 V, 200 us ramp, SLEW 4.4k; CD_007 network): peak 1.0541 V at t = 2.48 ms (Buck2 enable at 2 ms + ramp), NRESET release at 17.63 ms, i.e. **about 15 ms before U1 leaves reset**; after NRESET the max is 1.0224 V. VB2_1V0 peak 1.0537 V.

| Option | Effect on the peak | Other effects | Verdict |
|---|---|---|---|
| R95-R98 47 / 68 mohm | 1.0531 / 1.0516 V (-1.0 / -2.5 mV) | Zout 16.05 / 19.05 mohm (see B) | rejected |
| +1 damped polymer + LC-1 0.5 (B fix) | **1.0615 V (+7.4 mV, worse)** in the final netlist (KS 1, VIN 5.25 V, SLEW 4.4k): more capacitance lengthens the slow-loop integrator wind-up | KS 10 1.0175 V | accepted under the criterion below (1.0615 V = 76 % of 1.4 V) |
| Slew-rate / soft-start setting | none exists (C-4.13.1) | | not possible |
| Start-up order / delay (Table 4, I2C) | none on Buck2's own overshoot | needs firmware/I2C before EN1 | rejected |
| NRESET delay | already held by PGOOD + 11 ms debounce (10-13 ms, SNVSAW2B 6.5); NRESET margin 11.6 ms | the overshoot is always inside the reset interval | already in place |
| **Disposition against the IWR6843 limits** | SWRS219F 7.1 abs max VIN_13RF1/2 (1-V LDO bypass mode) **1.4 V**; 7.4 recommended 0.95-1.05 V (operating); 7.12.1 "expects all external voltage rails to be stable before reset is deasserted". The 1.054 V peak occurs with U1 in reset, VDDIN/VIOIN not yet up (Buck0/1 start at 5 ms) and is 75 % of the abs max (346 mV margin; <= 80 % of abs max = 1.12 V) | KS 10 peak 1.016 V | **CHOSEN**: change PDN-S1 criterion to "<= 1.05 V after NRESET release, <= 1.12 V (80 % of the 1.4 V abs max) before it"; first-board check (C-4.13.7) |

#### C-4.13.5 Recommended combination (implemented in pdn.cir CD_008)
1. **A:** C79 100 uF polymer (KEMET T520V107M006ATE015) + R100 10 mohm 1 % (Vishay WSL1206R0100FEA) in series, VDD_1V2 -> N_D79 -> GND, next to C21. New layout constraint **LC-2**: C21 -> U1 VDDIN/VIN_SRAM/VNWA balls <= 1.0 mohm.
2. **B:** C44 100 uF polymer (same part) + R99 33 mohm (WSL1206R0330FEA) on VDD_1V0_RF (fifth damped bulk, net N_D44); **LC-1 0.7 -> 0.5 mohm**.
3. **C:** no hardware change; PDN-S1 criterion revised (C-4.13.4); first-board check.
4. VSM 0.98 corners (1.0 V 0.9357 V at KS 1) stay with **PDN-5** (TI loop data, C-4.10.1, or the first-board acceptance test C-4.11.3 item 4).

#### C-4.13.6 Results of the final netlist (designer LTspice 26.1.1, not of record)

| Check | CD_007 (SIM_004) | CD_008 | Limit |
|---|---|---|---|
| KS 1 (i) J4: VDD_1V0_RF min | 0.95469 V | **0.95612 V** | >= 0.955 aim, 0.95 limit |
| KS 1 (i) 8 corners (L5 x0.8/1.2, polymer ESR 10/25, C28/C29/C79 ESR 10/25), VSM 1.00, C x0.8 | 0.95469 (32-corner set) | 0.95612-0.95701 V | same |
| KS 1 (i) J4 + ceramic ESR x2 + DCR x1.3 (VSM 1.00 / 0.98) | not run | 0.95573 / 0.93566 V | 0.98: PDN-5 |
| KS 1 (ii) J4 | 0.95893 | 0.96026 V | |
| KS 1 (i) J4 VDD_1V2 min (VSM 1.00 / 0.98) | 1.13525 / 1.11124 | **1.1730 / 1.1490 V** (ESR x2/DCR x1.3: 1.1730 / 1.1490) | >= 1.14 |
| KS 10 (i) J4-like corner, VSM 0.98 / 1.00: 1.0 V min, 1.2 V min, VCO min | (SIM_004 512 corners: 0.96024, 1.154, 1.737) | 0.96475 / 0.98476; 1.1651 / 1.1891; 1.7397 / 1.7757 V | windows |
| Zout VDD_1V0_RF KS 10 (8 corners + nominal) | 11.99-14.59 mohm | **10.74-13.03 mohm** (nominal 11.72) | <= 16.7 |
| Zout VDD_1V0_RF KS 1 | 34.2-34.8 | 33.9-34.4 mohm | C-4.11.4 b: margin 6.1 mV >= 3 mV |
| Zout VDD_1V8_RF KS 10 / KS 1 | 52.7-53.3 / 43.0-43.6 | 52.7-53.3 / 43.0-43.6 | <= 90 |
| Loop PM KS 10, 8 IDX corners (0, 66, 130, 198, 254, 326, 450, 510 of the S7 factorial) x 2 loads | Buck2 >= 54.9, Buck3 >= 50.8 (256 corners); Buck1 not run (12.5 deg, 2 corners, CD_008) | **Buck1 >= 50.9, Buck2 >= 53.6, Buck3 >= 50.8 deg** (all worst at IDX 198); GM: no -180 deg crossing | >= 45 |
| Loop PM KS 1 | Buck2 >= 98.7, Buck3 >= 101.8 | Buck1 >= 91.9, Buck2 >= 96.5, Buck3 >= 102.0 | |
| S1 start-up VIN 5.25 V, 200 us ramp, SLEW 4.4k, KS 1 / KS 10: VDD_1V0_RF peak | 1.054 / 1.016 V (SIM_004) | **1.0615 / 1.0175 V** (before NRESET); after NRESET 1.0204 / 1.0092 V; VDD_1V2 peak 1.2322 / 1.2137 V | <= 1.12 V before / <= 1.05 V after NRESET (C-4.13.4) |
| S1 inrush IL2 / IL1 / IL3 peak (averaged model) KS 1 / KS 10 | IL2 2.895 / 2.833 A | **IL2 3.385 / 3.313 A** (+0.22 ripple = 3.61 A = **77 % of 4.7 A**); IL1 0.583 / 0.565 A (+0.39 = 0.97 A, 42 % of 2.3 A); IL3 1.294 / 1.352 A; I_in peak 1.49 A; NRESET margin 11.65 ms | <= 80 % ILIM_FWD min |

#### C-4.13.7 Ratings and first-board checks
| Part | Stress | Rating | Derating |
|---|---|---|---|
| C44, C79 (T520V107M006ATE015) | 1.03 V / 1.27 V (KS 1 start-up max) DC | 6.3 V | 16 % / 20 % (<= 80 %) |
| R99 33 mohm | as R95-R98 bound: 14.4 mW (all chirp AC current in one branch) | 0.25 W [S] | 5.8 % |
| R100 10 mohm | bound: the whole 0.7 A 1.2 V step as AC through C79: 0.7^2 x 0.0101 = 4.9 mW; 4 MHz ripple 0.78 App -> 0.23 A rms bound: 0.5 mW | 0.25 W [S] | < 2.2 % |
First-board checks (add to the bring-up plan): (1) VDD_1V0_RF and VB2_1V0 at power-up, 20 MHz BW: peak <= 1.12 V before NRESET, <= 1.05 V after; (2) VDD_1V2 at U1 during the frame (min >= 1.14 V, 5 mV guard), with Buck1 in AUTO mode (PFM risk); (3) the C-4.11.3 item 4 1.0 V test.
Impact: Buck2 736.4 uF, Buck1 131.4 uF nominal (PDN-3; C-4.10.1 E2E text must quote both). Board area +2 x 7343 + 2 x 1206 (about 2 x 31 + 2 x 5 mm2 + vias). BOM: no new line items (C44/C79 = existing KEMET line; R99 = R95-R98 line; R100 = R94 line).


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
| **Rev 0.4 CD_008:** C44 (1.0 V) / C79 (1.2 V) 100 uF 6.3 V polymer | 1.03 V / 1.27 V | 6.3 V | 16 % / 20 % | OK |
| **Rev 0.4:** C90/C91 4.7 uF X5R 0603 (CD_011: GRM185R61C475KE11D, 16 V) | 1.84 V | 16 V | 12 % | OK. Effective C ~3.5 uF at 1.8 V [E] used in C-4.8; requirement **>= 3.0 uF at 1.8 V is NOT verified** (DC-bias curve not obtained, RES_006) |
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
| **Rev 0.4 CD_007:** R95-R98 33 mohm / R93 15 mohm / R94 10 mohm (WSL1206) | C-4.12.5 bounds | <= 14.4 / 6.6 / 0.8 mW | 0.25 W [S] | <= 6 % |
| **Rev 0.4 CD_008:** R99 33 mohm / R100 10 mohm (WSL1206) | C-4.13.7 bounds | <= 14.4 / 4.9 mW | 0.25 W [S] | <= 6 % |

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

### C-8.1 Y1 = NDK CS14527-40M (CD_011)

Spec STD-CSR-1 (read by RES_006): 40.000 MHz, CL 8 pF, ESR (Rr) 50 ohm max, drive level 200 uW max, operating -10 to +75 C.
- Load: 12 pF in series with 12 pF = 6.0 pF; + Cp 2-3 pF [E] = 8.0-9.0 pF vs crystal CL 8 pF. Error 0 to +1 pF, pulling a few ppm [E], inside +/-200 ppm. C71/C72 stay 12 pF. If board measurement shows high, 10 pF is the fallback (5 + 3 = 8 pF).
- ESR 50 ohm max = SWRS219F limit 50 ohm: meets, no margin.
- Drive: crystal max 200 uW = U1 requirement: at limit (as already flagged in C-8).
- Temperature: REQ-016 is 0 to +50 C ambient. Crystal range -10..+75 C gives 10 C below and 25 C above ambient. Y1 sits next to U1, which dissipates up to about 1.75 W (C-2, Table 7-4); the local board temperature must stay <= 75 C, i.e. <= 25 C rise at the crystal at 50 C ambient. **Not calculated or measured** (no board thermal model yet), so issue **Y1-T (minor)**: PCB/thermal check of board temperature at Y1, or select an extended-range (-40..+85 C) 8 pF part if the rise exceeds about 20 C.

## C-9 QSPI flash image fit (Q-3)

The SBL/ROM bootloader copies the application meta-image into on-chip RAM. IWR6843 on-chip memory is **1.75 MB** in total (MSS program RAM, DSS L1/L2, L3 radar-cube RAM) [V SWRS219F p.1 and Table 5-1]. Any image that can run therefore fits in less than 1.75 MB of payload. MX25R1635F = 16 Mbit = 2.0 MB. Margin >= 0.25 MB (12.5 %) plus headers [E].
Caveat: the actual 3D People Tracking binary size was **not measured** (Radar Toolbox not available here) [U]. The argument above is a bound, not a measurement. Check the `.bin` size when the toolbox is installed. A 32 Mbit MX25R3235F is footprint-compatible [U] if a dual-image layout is ever wanted.

## C-10 Reset timing
**CD_019 (S1 adopted):** NRESET is now released by U6 (TPS38A), not by PGOOD: EN1 -> NRESET release = max(3V3 good + tSD <= 2 ms + tCTR1; PGOOD valid 16-19 ms + tCTR2) = about 41-77 ms (C-18.6; SIM_010 S9-2 Ktyp 50.50 ms). The R20 x C70 rise (0.65 ms) below is unchanged. Text below = CD_016 baseline, superseded for the release instant.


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
| RX quarter-wave transformer 47 ohm (CD_002; **superseded CD_009: 0.380 x 0.800 mm, ~36 ohm, C-11.3**) | W = 0.254 mm, length lambda_g/4 = 0.72 mm | 2.78 | 2.88 mm |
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

## C-11.2 Rev 0.4 CD_005: feeds, mesh correction and substrate tolerance (EM-4, EM-5, EM-6)

Inputs: EM_003 (openems/em003_results.md, results/em003_summary.txt; openEMS v0.37.0-87-gccb4472, nominal mesh 4 substrate cells and mesh x1.5, -50 dB end criterion reached).

### EM-5: feed choice
| Column | Feed | Mode N / Mode F / fallback-band worst S11 (nominal mesh) | Squint 61.62-63.40 | Decision |
|---|---|---|---|---|
| RX6 | 2-section (EM_003-a) | -4.66 / -12.80 / -6.40 dB | **+4..+12 deg FAIL** | rejected |
| RX6 | **QWT 0.254 x 0.72 mm (EM_003 ctl = EM_002 lin2c)** | -3.93 / -10.47 / **-4.89 dB** | **+0..+4 deg PASS** | **adopted (user-approved)** |
| TX4 | **2-section S1 0.292 x 1.154 + S2 0.085 x 1.376 mm** | -4.43 / -11.64 / **-5.89 dB** | +1..+6 deg (1 deg over) | **kept** |
| TX4 | QWT 0.182 x 0.73 mm (EM_002 lin_tx) | -3.1 / -10.1 / about -4.4 dB (circuit model; -4 dB band 60.65-63.775 GHz) | not simulated with the graded column | fallback |
Why TX keeps the 2-section feed: (1) **match margin is the scarce resource** under EM-6. Over the adopted Mode N ramp (60.75-63.32 GHz) the 2-section TX has 1.9 dB margin against -4 dB, the QWT about 0.4 dB (and 0.1 GHz at the low edge), and the h corners move the band by +/-0.4 GHz. (2) TX squint does not bias the angle estimate, because elevation and azimuth come from phase differences between virtual channels. It only lowers the broadside gain at the top of the Mode N band: TX Gbs at 63.40 GHz is 10.26 vs peak 11.25 dBi (-1.0 dB). That costs Mode N SNR (8 m, large margin) and is harmless for REQ-018 (EIRP uses the peak gain). Over the Mode F ADC band (62.00-62.59 GHz) TX squint is only +2..+3 deg. (3) Over the adopted Mode N ADC band (61.46-63.24 GHz, below) TX squint interpolates to about +5.6 deg.
**Design-target change (needs orchestrator acceptance; not a REQ change):** TX squint criterion = <= +/-5 deg over the Mode F ADC band **and** broadside gain within 1.5 dB of the peak over the Mode N ADC band. The RX keeps <= +/-5 deg over both bands. If EM_004 shows TX worse than this, first trim the TX series-line length (ls -40/-80 um moves the in-phase frequency up, EM_004-d), then fall back to the TX QWT.

### EM-4: fine-mesh correction (+22 um)
EM_003-f: mesh x1.5 shifts the RX S11 minimum +0.875 GHz (+1.4 %). With df/dL = -40 GHz/mm (EM_003), dL = 0.875 / 40 = **+21.9 um -> +22 um on every patch** (the grading steps are kept).
| Column | CD_004 (nominal-mesh tuned) | **CD_005 (fine-mesh corrected)** |
|---|---|---|
| RX6 patch L, feed end first | 1.247 / 1.235 / 1.222 / 1.210 / 1.197 / 1.185 mm | **1.269 / 1.257 / 1.244 / 1.232 / 1.219 / 1.207 mm** |
| TX4 patch L | 1.230 / 1.217 / 1.205 / 1.192 mm | **1.252 / 1.239 / 1.227 / 1.214 mm** |
| W, series line | W 1.605; ws 0.059 / ls 1.357 mm | unchanged (59 um line as simulated; FAB-2 must confirm 59 um, otherwise the 75 um variant is re-tuned in EM_004) |
| RX feed | 2-section | **QWT W 0.254 mm, l 0.720 mm** (start point); fine-mesh retune range W 0.234 / 0.254 / 0.274 mm x l 0.700 / 0.720 / 0.745 mm |
| TX feed | S1 0.292 x 1.154, S2 0.085 x 1.376 mm | **same start point**; retune range S1 l 1.054 / 1.154 / 1.254 mm x S2 W 0.075 / 0.085 / 0.095 mm (0.075 mm = fab minimum) |
| GCPW / MSL | 0.218 / 0.100 mm, 0.15 mm MSL | unchanged |
The feeds are re-tuned only in the x1.5 mesh (EM_004-b/-c), never in the nominal mesh, because the column impedance also moves with the mesh. Expected after correction [E]: the x1.5-mesh response returns to roughly the nominal-mesh EM_003 curves (RX QWT -3.9 / -10.5 dB, TX -4.4 / -11.6 dB). A x2.0 mesh check (EM_004-f) confirms that x1.5 is converged (< 0.5 %).
Layout: RX columns return to the QWT y-positions (the +0.98 mm feed extension of CD_004 is removed); TX keep +1.80 mm. Each element pitch (L + ls) rises by the 22 um patch change; column length +0.13 mm (RX, 6 x 22 um) / +0.09 mm (TX, 4 x 22 um). The array x-pitch (2.402 mm) is unchanged.

### EM-6: substrate thickness corner (h 0.102 +/-0.0178 mm)
TX4 data (nominal mesh, EM_003-e): S11 minimum 62.075 GHz (h 0.102), 62.425 (h 0.0847), 61.650 GHz (h 0.1193) -> **-22.4 GHz/mm**, +/-0.39 GHz for +/-0.7 mil; the -10 dB width scales with h (1.075 / 1.325 / 1.75 GHz).
**Assessment against REQ-001a as written** (Mode N <= -4 dB and Mode F <= -10 dB over the **sampled** bands): EM_003-e gives TX h-low B_N_ADC -6.52 dB, RX h-low -7.54 dB (pass). For the Mode F ADC band (0.59 GHz) every corner's -10 dB band is wider than 0.59 GHz (TX h-low 61.90-62.975, TX h-high 60.725-62.475 GHz); h-high needs the Mode F start moved down >= 0.12 GHz, h-low passes as is. The EM_003 failures at the h corners are against the **full-ramp design targets** (B_N 60.25-63.48, B_F 61.55-62.61 GHz), which are stricter than REQ-001a.
Options:
| Option | Effect | Decision |
|---|---|---|
| (a) Tighter core tolerance (+/-0.5 mil = +/-12.7 um) | spread +/-0.28 GHz instead of +/-0.39 GHz | **request** in the fab RFQ (FAB-2), but do not depend on it: availability [U] |
| (b) Different / thicker core (e.g. 5 mil RO4835IND LoPro, or RO3003) | wider bandwidth (h 0.1193 RX passes everything with 2-6 dB margin) | not adopted: material/stack-up change at G2 level, availability of the thickness [U]. Research item if EM_004-e fails |
| (c) **Tuning margin: per-board chirp re-centring (CAL-1) + Mode N fallback chirp** | Mode F: start moved to the measured antenna centre (any start 60.0-62.94 GHz keeps it in 60-64 GHz). Mode N: with the shorter fallback ramp (2.57 GHz) the start can move from 60.75 up to **61.38 GHz** (keeps ramp end <= 63.95 GHz). TX h-low (-4 dB band 61.03-66 GHz) then passes the full ramp with a start >= 61.03 GHz | **adopted** |
**Does the fallback chirp still add anything? Yes, three things:** (1) with the RX QWT it is what makes the full Mode N ramp meet -4 dB (ctl: -4.89 dB over 60.75-63.32 vs -3.93 dB over 60.25-63.48); (2) its 2.57 GHz ramp leaves 0.63 GHz of re-centring room under 64 GHz for CAL-1 (the 3.23 GHz centred ramp leaves 0.52 GHz from 60.25, but its low edge is already below the RX band); (3) its ADC band ends at 63.24 GHz instead of 63.40, which lowers the squint at the top edge. It also restores the TI default start frequency (60.75 GHz), so Mode N no longer needs the CHIRP-1 start shift. Cost (pre-approved by the user 2026-12-03): chirp period 89.1 -> 77.0 us, velocity resolution 1.16 x coarser, v_max 4.5 -> 5.2 m/s.
**Mode N fallback chirp adopted** (EM_003 failed the fine mesh, which is the user's pre-approval condition). The EM_003 statement that the "fallback band also fails in fine mesh (-3.88 dB)" was at the uncorrected lengths (response 0.85 GHz high). It must be re-checked at the +22 um lengths in EM_004.
Residual (EM-6 stays open until EM_004-e): the fine-mesh corner runs at the corrected lengths, and the RX QWT at the h corners (not yet simulated).

## C-11.3 Rev 0.4 CD_009: RX quarter-wave transformer retune (EM_005, REQ-001a Mode F)

**Change.** RX6 QWT W 0.254 -> **0.380 mm**, l 0.720 -> **0.800 mm**, user-approved 2026-12-06 (EM_005 option 2). Everything else unchanged.

**Impedance check (Hammerstad-Jensen, h 0.102 mm, er 3.48, calibrated to EM-0 per C-11.1):** W/h = 0.380/0.102 = 3.73 -> Z0 about 36 ohm, eeff about 2.85. Required single-section value for a real load R at patch 1: Z_T = sqrt(50 x R); 36 ohm corresponds to R about 26 ohm, i.e. the transformer now matches the column input near the low Re Z_col part of the band (C-11.1: Re Z_col 10-49 ohm) rather than the 44.5 ohm closed-form value. Electrical length 0.800 mm at 62.4 GHz: lambda_g = c/(f sqrt(eeff)) = 4.806/sqrt(2.85)/1 = 2.85 mm -> 0.800/2.85 x 360 = about 101 deg (slightly longer than 90 deg; the extra length rotates the residual column reactance; value from the full-wave optimum, not from this formula) [E].

**EM_005 evidence (openEMS 0.37, mesh x2.0, simulation only):**
| h (mm) | RX+TX common Mode F start window | best start |
|---|---|---|
| 0.0847 | 61.78-62.00 GHz | 61.88 GHz |
| 0.0893 | 61.61-61.93 GHz | 61.78 GHz |
| 0.1020 (nominal) | **60.96-61.70 GHz** | **61.38 GHz (3.3 dB margin)** |
| 0.1147 | 60.23-61.43 GHz | 60.83 GHz |
| 0.1193 | 60.00-61.30 GHz | 60.63 GHz |
Nominal h: RX F_ADC -14.79 dB at the 61.55 GHz start (was -7.76), N_ADC -8.61, F_ramp -10.88 dB, squint +0..+3 deg, G(62.0) 13.54 dBi (-0.06 dB, no effect on C-12 link/EIRP: G_TX unchanged, G_TX,max <= 12.43 dBi at all corners, <= 12.8 limit).

**Tolerance.** Width +/-20 um: F_ADC degrades by up to 1.7 dB (worst about -13.1 dB, still pass at nominal h); length +/-20 um: <= 0.2 dB (analytic de-embed, EM_005). Fab note FAB-QWT: width +/-20 um.

**Consequence (REQ-001a).** No single fixed Mode F start passes at all h corners (windows 61.78-62.00 at h 0.0847 to 60.00-61.30 at h 0.1193; TX limits as much as RX). Per-board Mode F chirp-start calibration (CAL-1) is therefore **mandatory**: nominal firmware default 61.38 GHz, then each board's start is set inside its measured window (search range 60.00-62.00 GHz; ramp 1.06 GHz keeps the end <= 63.06 GHz, inside REQ-003 60-64 GHz). With calibration every corner passes with >= 1.6 dB margin in EM_005; this margin is comparable to the x2.0 in-band uncertainty (1-2 dB), so first-board S11/measurement remains required. Range resolution and sweep width are unchanged by a start shift (REQ-005/006).

**SIM_005 constraints recorded (CD_009, no hardware change):** LC-3: R100 + damper-loop layout <= 20 mohm and C79 ESR <= 25 mohm (SIM_005 S8: Buck1 PM 47.9 deg at R100 20.15 mohm + ESR 25 mohm; 50.9-63.0 deg at nominal). LC-4: no further Buck2 capacitance (inrush 3.61 A vs 3.76 A = 96 % of the 80 % ILIM_FWD rule at VIN 5.25 V, max C).

**Not modelled:** roughness, tan d, solder mask, radome, BGA transition, column coupling, er tolerance.

## C-12 (rev 0.4, CD_005) EIRP and TX back-off with G_TX,max = 12.3 dBi (REG-1, REQ-018) - supersedes the CD_003 section below

EM_003: TX4 2-section G_max 12.29 dBi (nominal h, sampled at 11 frequencies); h 0.0847: 12.21; h 0.1193: 12.34; 75 um line: 12.33 dBi. Fine mesh: +0.1 dB (EM_003-f). PEC metal (rough copper lowers it 0.3-0.5 dB [E], which is ignored here, so the estimate is conservative).
BO >= P_TX,max + G_TX,max - L_feed,min - (EIRP_limit - margin) = 13 + 12.3 - 0.8 - (10 - 1) = **15.5 dB -> 16 dB per TX (unchanged)**, code 0x101010 = **1052688** (1 dB/LSB [E/U] unchanged).
| Case | P_TX | G_TX | L_feed | Peak EIRP | vs 9 dBm (internal) / 10 dBm (REQ-018) |
|---|---|---|---|---|---|
| **Worst case, design value** | 13 dBm | **12.3 dBi** | 0.8 dB | 13 - 16 - 0.8 + 12.3 = **8.5 dBm** | 0.5 / 1.5 dB margin: PASS |
| Worst sampled corner (h 0.1193) + fine-mesh +0.1 dB | 13 | 12.44 | 0.8 | 8.64 dBm | PASS |
| Nominal | 12 | 12.29 | 1.3 | 7.0 dBm | |
| Limit of the 16 dB setting | 13 | **12.8 dBi** | 0.8 | 9.0 dBm | G_TX,max above 12.8 dBi in EM_004 forces 17 dB |
Peak EIRP uses the beam-peak gain (G_max), not broadside, so the TX squint does not reduce the compliance margin.
Link (Far mode, 20 m, C-12 method): EIRP 7.0 dBm nominal, G_RX 13.5 dBi (RX QWT ctl 13.58 max): EINF = 12 + 1.3 - 13.5 = -0.2 dB; SNR = 7.0 - 3 - 131.4 + 109.3 + 0.2 + 41.4 = **23.5 dB** (need 12-15 dB). Recompute after EM_004 (fine-mesh G_RX, G_TX).
The measurement rule is unchanged: reduce BO in 1 dB steps only after a measured peak EIRP shows margin.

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
- Mode N: `profileCfg 0 60.25 30.00 25.00 59.10 1052688 0 54.71 1 96 2950.00 2 1 36` (rev 0.4: back-off field only) - **superseded by CD_005: Mode N uses the fallback profile `profileCfg 0 60.75 30.00 13.00 47.00 1052688 0 54.71 1 96 2950.00 2 1 36` (C-11.2 EM-6; start may be raised to <= 61.38 GHz by CAL-1). ADC start 13 us must still be confirmed against TI synthesizer settling guidance [U]**
- Mode F: `profileCfg 0 61.55 30.00 25.00 59.10 1052688 0 18.00 1 96 2950.00 2 1 36` (rev 0.4: back-off field only) - **superseded by CD_009: nominal default `profileCfg 0 61.38 30.00 25.00 59.10 1052688 0 18.00 1 96 2950.00 2 1 36` (ramp 61.38-62.44 GHz, ADC band 61.83-62.42 GHz); the start is set per board by CAL-1 (mandatory, window 60.00-62.00 GHz search; C-11.3)**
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

## C-17 (rev 0.5-draft, CD_016) PG-1: Buck2 PGOOD UV excursion at burst onset (SIM_007 F-1/F-2)
Not simulation verified. Inputs: SIM_007 (LTspice 26.1.1, Vb): KS 1 FB_B2_S below 0.960 V for 0-24.5 us and below 0.971 V for 48.9-50.0 us at every burst onset; KS 10 min 0.991 V (20 mV margin). SNVSAW2B: UV -40 mV typ (-53/-29), invalid-output filter 4-10 us (typ 7 us, 7.3.7.1); PGOOD_SET_DELAY = 1 means that after any invalid event PGOOD stays inactive for 10-13 ms (valid debounce).
- (a) OTP source selection. SNVSAW2B Table 45 (PGOOD_CTRL1 0x28): PG0..PG3_SEL default 0x1* ("Power-Good-threshold voltage"); '*' = loaded from OTP (7.6 note). The J variant therefore monitors Buck2 by default. Masking (0x0) exists only as a register write over I2C; no pin or OTP-variant option. U1 has no I2C link to U2 (J5 bench only) and the user rejected firmware/I2C rail dependencies (CD_003 decision). **Not available without a hardware/firmware change.** PGOOD_WINDOW = 0 does not help (UV dip).
- (b) Decouple NRESET from PGOOD. SWRS219F: NRESET is an active-low power-on reset input (R3); 7.12.1 requires all rails stable before release; no minimum glitch width given (treat any low below VIL 0.65 V (3.3 V mode) as a reset; VIH 1.57 V). A plain series R between PGOOD and NRESET cannot work: PGOOD stays low 10-13 ms after the dip, so NRESET would need tau >= 13 ms / ln(3.3/1.57) = 17.5 ms to stay above VIH, which also delays a real brown-out reset by > 13 ms (rejected). Series 1 k gives tau 91 us, VIH reached in 78 us, VIL in 195 us: rides out only a 50 us PGOOD pulse, not the 11 ms debounce. Viable form: NRESET driven by a voltage supervisor on VDD_3V3 (last rail up, Buck0 at 5 ms) with a delay >= the current 16-19 ms release, PGOOD moved to a U1 GPIO (status, firmware logs/handles Buck rail faults) and optionally wired-OR to NERROR_IN. Needs a new part (research-engineer: AEC-Q100 supervisor with capacitor-set delay; no MPN invented here), net changes (NRESET, new PMIC_PGOOD net), and loses hardware reset on 1.0/1.2/1.8 V faults (IWR6843 internal monitors then cover them [U]). **User decision + RES task + G5 net update.**
- (c) More VB2 bulk: forbidden by LC-4 (inrush already 96 % of the 80 % ILIM_FWD rule, 736.4 uF, PDN-3 deviation). The dip is at the local FB node with a slow loop; extra C slows the loop further. **Conflict, not recommended.**
- (d) Load profile: soften the burst-onset step (e.g. keep RF/LO biased between frames, or a ramp of dummy/idle chirps). mmWave SDK has no us-scale current-slew control; effect unquantified and creates a firmware dependency for reset integrity (same class as FW-2, rejected). **Needs SIM evidence and user acceptance; secondary option.**
- (e) Accept pending TI loop data (PDN-3/PDN-5 path): KS 10 (calibrated) is clean with 20 mV margin; KS 1 is a bound, not a measurement. Close by TI E2E loop/Bode data or a first-board scope check (FB_B2/VB2_1V0 at burst onset + TP9 NRESET with a frame loop for >= 10^4 bursts). **User decision.**
- **Ranking:** 1 (e) accept with defined first-board test + (b) prepared as fallback; 2 (b) adopt now (most robust, costs a part and rail-fault reset coverage); 3 (d); 4 (a) only with an I2C master (rejected architecture); 5 (c) blocked by LC-4.
- Model (SIM_007 F-2): pdn.cir PGOOD block now has the falling deglitch (TDG = 7 us, corners 4/10 us). Harness check (ngspice-47, block only, OK driven): 5 us invalid pulse -> NRESET held 3.23 V; 50 us pulse -> NRESET 3.3 mV, released again 11 ms after OK returns. Not a G4 result.

## C-18 (rev 0.5-draft, CD_017) PG-1 option (b): NRESET supervisor variants S1 / S2 / S3 (for SIM_009)
**CD_019 (2026-12-09): S1 ADOPTED (user decision, SIM_010).** All S1 numbers below (3V3 divider R112/R113, PGOOD-on-SENSE2, CTS1 10 nF, CTS2 330 nF, CTR1/CTR2 33 nF) are **retained and current**. Every S2-only item (R114/R115 1V8 divider, CTS2 10 nF) and every S3 item (TPS3808G33/G18/G30, CT 6.8 nF / 1 nF) is **SUPERSEDED, kept for traceability**. See C-18.10 for the adopted-part ratings.
**Not simulation verified. No variant is adopted;** the choice follows SIM_009. system_topology.net, gen_topology.py, component_selection.csv and kicad/ are unchanged. Model: pdn.cir `SUPV` 0/1/2/3 (C-18.7).
Sources: TPS38-Q1 SNVSBI8E (Aug 2023) and TPS3808Gxx-Q1 SBVS085J (Jun 2017), both downloaded from ti.com this session and read as text (**[V]** below = read there); LP87524J-Q1 SNVSAW2B (local); IWR6843 SWRS219F (local); RES_009; SIM_008 (LTspice 26.1.1). **[E]** = my estimate, **[U]** = unverified.

### C-18.1 Datasheet inputs
| Item | Value | Source |
|---|---|---|
| TPS38 VITN (0.8 V variant) | 0.792 / 0.800 / 0.808 V over -40..125 C | [V] SNVSBI8E 7.5 |
| TPS38 hysteresis | 2 % of VITN (positive on UV), accuracy +/-1.5 % of the hysteresis: VHYS = 2 % x (0.985..1.015) x VITN | [V] 7.5 note 4, 8.3.x example |
| TPS38 ISENSE | 100 nA max (0.8 V variant) | [V] 7.5 |
| TPS38 RCTR / RCTS | 877/1000/1147 k / 88/100/122 k | [V] 7.5 |
| TPS38 delay eq. | t = -ln(K) x R x C + t(no cap); K = 0.31 (min) / 0.28 (typ) / 0.25 (max) | [V] eq. 1-6 |
| TPS38 t(no cap), 0.8 V | tCTR 40 us max; tCTS 8 typ / 17 us max | [V] 7.6 |
| TPS38 discharge rules | CTR: fault must last > 5 % of tCTR for full discharge; CTS: time between fault events > 10 % of tCTS | [V] 8.3.4.1, 8.3.5.1 |
| TPS38 VDD | 2.7-65 V, UVLO 2.7 V (falling, asserts both outputs, **no deglitch**), VPOR 1.4 V, tSD 2 ms max | [V] 7.5/7.6 |
| TPS38 RESET | open-drain, VOL 300 mV at 5 mA, leakage 300 nA; SENSE and RESET 65 V rated | [V] 7.5, p.1 |
| TPS38 CTRx/MR | VMR_IL 1.3 V max, VMR_IH 2.2 V min (VDD 2.7 V); never drive high | [V] 7.5, 8.3.6 |
| TPS3808 VIT | G33 3.07 V, G30 2.79 V, G18 1.67 V; accuracy +/-1.5 % (full TJ), +/-1.25 % (-40..85 C) | [V] SBVS085J 5, 7.5 |
| TPS3808 hysteresis | 1 % typ, 2 % max (-40..85 C), 2.5 % max (full TJ) [V; the max row without a temperature note is read as full range]; **no minimum given** | [V] 7.5 |
| TPS3808 td | td(s) = CT(nF)/175 + 0.5 ms; table: 100 pF 0.75/1.25/1.75 ms, 180 nF 0.7/1.2/1.7 s | [V] 7.6, 8.3 |
| TPS3808 SENSE transient | tpHL and max transient duration 20 us (VIL 0.95 VIT); Fig 9 about 2 us at 50 % overdrive | [V] 7.6, Fig 9 |
| TPS3808 MR | 90 k pull-up (70 k min), VIL 0.3 VDD, tw 1 ns, tpHL 150 ns | [V] 7.5/7.6 |
| TPS3808 RESET | open-drain, VOL 0.4 V at 1 mA, leakage 300 nA | [V] 7.5 |
| LP87524J PGOOD | open-drain (OTP), VOL 0.4 V max at 2 mA, RPU 10 k typ to <= VANA; UV -53/-40/-29 mV; deglitch 4-10 us; valid debounce 10/11/13 ms | [V] SNVSAW2B 6.5 |
| LP87524J Buck accuracy | VOUT >= 1 V: +/-2 % DC (Buck0 3.234-3.366 V, Buck3 1.764-1.836 V) | [V] 6.5 |
| IWR6843 GPIO (3.3 V mode) | VIH 2.25 V min, VIL 0.62 V max; GPIO_0 ball H13, mode 0 = GPIO_13, reset state output disabled + internal pull-down (value not given) | [V] SWRS219F 7.4, Table 6-1 |
| IWR6843 NRESET | VIL 0.65 V, VIH 1.57 V (3.3 V mode); NRESET not fail-safe | [V] 7.4, 6.2 |
| Rail limits (U1) | VIOIN 3.135 V min; VIN_18xx 1.71 V min | [V] 7.4 |
| SIM_008 rail minima during bursts | VDD_3V3 3.2991 V, VDD_1V8_RF 1.7746 V (worst of all S8 logs, KS 1/10) | LTspice 26.1.1 logs |
| Frame | 55 ms period, one 96-loop x 3-TX burst (25.7 ms) per frame (C-13) | [E] firmware config |

Capacitor corners used for X7R delay caps [E]: Cmin = C x 0.90 (tol) x 0.85 (temp) x 0.95 (DC bias at <= 3.3 V on a 25/50 V part) = 0.727 C; Cmax = 1.10 C. C0G: +/-5 %, no bias/temp loss. CTR/CTS pin voltage is not stated in SNVSBI8E (assumed <= VDD) [U].

### C-18.2 Dividers and threshold windows (release margin fixed)
Rail trip = VITN x (1 + R1/R2) +/- ISENSE x R1 (sign taken in the adverse direction), with R1/R2 at +/-1 % opposite extremes. Release = trip x (1 + VHYS). Python (`python3`, this task) over all corners:

| Divider | Rail trip min / typ / max | Release min / typ / max | Spec edge | Margin trip max | **Margin release max** | Divider current |
|---|---|---|---|---|---|---|
| RES_009 proposal 274 k / 100 k (3V3) | 2.90 / 2.99 / 3.08 | - / 3.05 / 3.15 | 3.135 V | 55 mV | **-15 mV (FAIL)** | 8.8 uA |
| **R112 267 k / R113 100 k, 1 %** (3V3, S1/S2) | **2.838 / 2.936 / 3.036 V** | 2.894 / 2.995 / **3.097 V** | 3.135 V | 99 mV | **+38 mV** | 9.0 uA |
| 267 k / 100 k at 0.1 % (option) | 2.876 / 2.936 / 2.996 | 2.933 / 2.995 / 3.057 | 3.135 V | 139 mV | +78 mV | 9.0 uA |
| **R114 100 k / R115 100 k, 1 %** (1V8, S2) | **1.558 / 1.600 / 1.642 V** | 1.589 / 1.632 / **1.676 V** | 1.71 V | 68 mV | **+34 mV** | 9.0 uA |
| PGOOD direct on SENSE2 (S1) | 0.792 / 0.800 / 0.808 V | 0.80 / 0.816 / 0.824 V | PGOOD VOL 0.4 V / VOH 3.3 V | - | - | - |

- 3V3 fix: R1 274 k -> **267 k** moves the worst release from 3.15 V (above the -5 % limit) to **3.097 V (38 mV inside)**; the price is a lower trip floor (2.838 V). Against the realistic rail (Buck0 DC min 3.234 V [V], burst min 3.299 V SIM_008) the release margin is 137 mV and the trip margin 198 mV. 0.1 % resistors would add 40 mV; not needed.
- Unmonitored band: U1 can run between 3.135 V and the trip (2.84-3.04 V) without reset (S1/S2: up to 297 mV); S3 G33: 19-111 mV. That is the cost of a guaranteed release (C-18.4).
- S1 SENSE2 = PGOOD: low level = PGOOD VOL 0.4 V max at 2 mA; with R110 10 k the sink current is 0.33 mA, so VOL <= 0.4 V and margin to VITN min 0.792 V is **>= 392 mV**. High level 3.3 V (SENSE rated 65 V [V]): 2.47 V above the 0.824 V release max. GPIO pull-down (U1 reset state) loads the high level; any pull-down > 3.3 k keeps it > 0.83 V [E; pull-down value U].
- ISENSE error: 100 nA x 267 k = 27 mV on the rail (included above). Divider dissipation 30 uW (R112), 8 uW (R113): << 50 % of 62.5 mW.

### C-18.3 Delays (all corners)
| Element | Formula | min | typ | max |
|---|---|---|---|---|
| CTR1/CTR2 33 nF X7R (TPS38 reset delay) | 1.171 x 877 k x 24.0 nF / 1.273 x 1 M x 33 nF / 1.386 x 1147 k x 36.3 nF + 40 us | **24.6 ms** | 42.0 ms | 57.8 ms |
| CTS1 10 nF X7R (3V3 deglitch, S1/S2); CTS2 10 nF (1V8, S2) | eq. 4-6 | **0.75 ms** | 1.28 ms | 1.88 ms |
| CTS2 330 nF X7R (PGOOD deglitch, S1) | eq. 4-6 | **24.7 ms** | 42.0 ms | 61.4 ms |
| (CTS2 220 nF, rejected) | | 16.5 ms | 28.0 ms | 41.0 ms |
| TPS3808 CT 6.8 nF C0G (S3) | min: (6.46/175 + 0.5 ms) x 0.7/1.2; typ: 6.8/175 + 0.5 ms; max: (7.14/175 + 0.5 ms) x 1.7/1.029 | **21.8 ms** | 39.4 ms | 68.2 ms |
| TPS3808G18 CT 1 nF C0G (S3 option) | same method | 3.5 ms | 6.2 ms | 10.7 ms |
| NRESET rise R20 x C70 to VIH 1.57 V | 1 ms x ln(3.3/1.73) | 0.65 ms | | |
| NRESET fall to VIL 0.65 V | TPS38 60 ohm x 100 nF x ln(3.3/0.65) / TPS3808 400 ohm x ... | 10 us (TPS38) | | 65 us (TPS3808) |
The TPS3808 table-to-equation discrepancy (equation 1.03 s vs table 1.2 s at 180 nF) is handled by scaling the table min/max ratios onto the equation (min) and the table (max), as RES_009.

### C-18.4 Release margin at -5 % (rail sitting at 3.135 V / 1.71 V after a fault)
| Variant | Worst release | vs 3.135 / 1.71 V | vs PMIC DC min (3.234 / 1.764 V) | Verdict |
|---|---|---|---|---|
| S1/S2 3V3 (267 k/100 k) | 3.097 V | **+38 mV** | +137 mV | PASS |
| S2 1V8 (100 k/100 k) | 1.676 V | **+34 mV** | +88 mV | PASS |
| **S3 TPS3808G33** | 3.116 x 1.025 = **3.194 V** | **-59 mV (FAIL)**; typ 3.101 V passes | +40 mV | **marginal: fails the -5 % criterion; no divider can fix a fixed-threshold part** |
| S3 option TPS3808G18 | 1.695 x 1.025 = 1.737 V | -27 mV (FAIL) | +27 mV | marginal |
| S3 fix candidate **TPS3808G30QDBVRQ1** (same SOT-23-6, same footprint; orderable per SBVS085J Table 5 [V]) | 2.832 x 1.025 = 2.903 V | +232 mV | +331 mV | PASS; trip 2.748-2.832 V (unmonitored band up to 387 mV). **Needs user/orchestrator approval: it is a part change from the RES_009 proposal, not made silently.** pdn.cir: `VT3N=2.79` |
S3 also has no minimum hysteresis in SBVS085J: a rail sitting at the threshold can chatter (only the 20 us transient filter and td protect). TPS38 hysteresis is specified 2 % +/-1.5 % (no chatter).

### C-18.5 Glitch immunity
| Variant / input | Ignores | Margin vs known disturbance |
|---|---|---|
| S1/S2 SENSE1 3V3 | excursions below trip shorter than 0.75 ms (CTS1 min) | 3V3 burst min 3.299 V vs trip max 3.036 V: 263 mV; never reaches trip |
| S1 SENSE2 PGOOD | PGOOD low up to **24.7 ms** (CTS2 min) | worst PGOOD low after a burst dip = 13 ms (debounce max) + 50 us (dip) + 10 us (deglitch) = **13.06 ms -> margin 11.6 ms, x1.89** at the min corner; x3.2 typ |
| S1 CTS2 recovery (10 % rule) | needs gap > 0.1 x 61.4 ms = 6.1 ms between PGOOD-low events | gap = 55 ms frame - 13.06 ms = **41.9 ms (x6.8)**. Constraint for firmware: frame period >= 13.06 + 6.1 = **19.2 ms** and at most one idle-to-burst transition per 19.2 ms (sub-frames/advanced frames would violate it) [E] |
| S2 SENSE2 1V8 | excursions below 1.558-1.642 V shorter than 0.75 ms | 1V8_RF burst min 1.7746 V vs trip max 1.642 V: 133 mV |
| S3 G33 SENSE | only 2-20 us (Fig 9 / tw) | 3V3 burst min 3.299 V vs trip max 3.116 V: 183 mV; **no deglitch beyond tw**; any > 20 us sag below 3.116 V resets |
| S3 G18 SENSE | 2-20 us | 1V8_RF min 1.7746 vs 1.695 V: 80 mV |
| TPS38 VDD (all TPS38 variants) | **nothing**: VDD < 2.7 V (UVLO) asserts both outputs at once (no CTS) | VDD = VDD_3V3; the SENSE1 trip (>= 2.84 V) is above UVLO, so only a deep fast sag (< 2.7 V, < 0.75 ms) bypasses the deglitch. Acceptable (a real 3V3 collapse). Optional RC on VDD (100 ohm + 1 uF) not included [E] |
| PGOOD on MR / CTR (any) | **not used**: MR has no filter (RES_009 section 5) | - |

### C-18.6 Response to real faults and start-up (expected; SIM_009 to confirm)
| Event | S0 (today) | S1 | S2 | S3 (G33, + G18 option) |
|---|---|---|---|---|
| 1.0 V (Buck2) sustained UV | PGOOD 4-10 us | PGOOD -> CTS2: **24.7-61.4 ms** | **no hardware reset** (GPIO status only) | no hardware reset |
| 1.2 V (Buck1) sustained UV | 4-10 us | 24.7-61.4 ms | none | none |
| 1.8 V (Buck3 / 1V8_RF) | 4-10 us (window -40 mV on Buck3) | 24.7-61.4 ms (via PGOOD) | SENSE2: below 1.558-1.642 V + **0.75-1.88 ms** | G18 option: below 1.645-1.695 V + 2-20 us; else none |
| 3.3 V brown-out | 4-10 us (window at 3.26 V in the model) | SENSE1: below 2.84-3.04 V + 0.75-1.88 ms; PGOOD path 24.7-61.4 ms | as S1 SENSE1 | below 3.024-3.116 V + 2-20 us |
| Release after fault clears | 10-13 ms | release threshold + tCTR 24.6-57.8 ms (+ PGOOD 10-13 ms on the PGOOD path) | + 24.6-57.8 ms | + 21.8-68.2 ms (+ G18 3.5-10.7 ms) |
| Start-up NRESET release from EN1 | 16-19 ms | max(3V3 at about 5.8 ms + tSD <= 2 ms + tCTR1; PGOOD 16-19 ms + tCTR2) = **about 41-77 ms** | 5.8 + tSD + tCTR = about 30-66 ms | 3V3 at about 5.9 ms + td = 28-74 ms |
| All rails stable before release (SWRS219F 7.12.1)? | yes | yes (PGOOD gate) | 3V3+1V8 checked; 1V0/1V2 by timing only (last rail Buck1 in regulation at about 5.5 ms vs release >= 30 ms) | 3V3 only; others by timing |
| Burst-onset reset (PG-1) | **yes at KS 1** (SIM_008) | no (x1.89 margin) | no | no |
Boot: QSPI read starts 8 ms after NRESET release [V Fig 7-3]; boot-ready about 38-85 ms from EN1. No start-up-time REQ exists (RES_009 grep); no conflict found.

### C-18.7 Behavioural model (pdn.cir, CD_017)
- `SUPV` 0 = baseline Bpg on NRESET; 1/2/3 = variants. With `SUPV>0`, U2 PGOOD pulls **PMIC_PGOOD** (200 ohm = VOL 0.4 V at 2 mA worst) and R110 10 k pulls it up; NRESET keeps R20/C70.
- `SDLY` 0/1/2 selects min/typ/max delays of C-18.3; `STH` 0/1/2 selects low/typ/high thresholds of C-18.2 (TPS38: SENSE-referred VITN x (1 -/+ 3.4 %) for the 3V3 divider, 2.63 % for the 1V8 divider, 1 % for PGOOD; hysteresis 2 % x (1 -/+ 1.5 %). TPS3808: VIT +/-1.5 %, H 1 / 1 / 2.5 %; TW 2 / 10 / 20 us). Worst case for burst immunity: `SDLY=0 STH=2`; for fault response: `SDLY=2 STH=0`.
- TPS38 channel: hysteretic comparator; CTS as a normalised RC tripping at 0.72 (K = 0.28 with tau scaled so the corner delay is exact); CTR likewise; tSD 2 ms after VDD >= 2.7 V; UVLO asserts at once. Discharge rates (tau/40 CTS, tau/80 CTR) are **[E]** sized to meet the 10 % / 5 % datasheet rules; the real discharge rate is not published.
- TPS3808: hysteretic comparator + TW integrator, linear CT timer, MR (90 k pull-up, 0.3 VDD, unfiltered), VDD < 1.8 V held asserted [E].
- Fault hooks in BUCK: reference x `FK` from `FT` (ramp `FRMP`) and x `FKR` from `FTR`; per rail FK0/FKR0 (Buck0 3V3), FK1 (Buck1 1V2), FK2 (Buck2 1V0), FK3 (Buck3 1V8). Defaults 1: SUPV=0 with defaults equals CD_016 electrically.
- `SINIT=1` presets supervisor timers to 'released' for the uic bench (SCEN 3); use `SINIT=0` for start-up.
- **Designer harness check (ngspice-47, supervisor block only, ideal rails, NOT a G4 result):** S1 SDLY 0/STH 2, PGOOD low 13.06 ms: NRESET stays 3.30 V; repeated every 20 ms and 16 ms: no assertion. S1 PGOOD low 135 ms: NRESET falls 24.8 ms (SDLY 0) / 61.6 ms (SDLY 2) after PGOOD falls, rises 25.4 / 58.8 ms after it returns. S2 3V3 dip to 2.8 V: 0.59 ms ignored, 0.89 ms asserts at 0.84 ms. S2 dip to 2.7 V asserts at once (UVLO, expected). S2 1V8 to 1.5 V: asserts 1.4 ms after crossing, releases 42 ms after recovery. S3 3V3 dip 0.5 ms asserts (expected: no deglitch). Brown-out recovering to 3.135 V at STH 2: S2 releases, **S3 (G33) never releases** (C-18.4).
- **Designer full-netlist smoke check (LTspice 26.1.1, NOT a G4 result):** pdn.cir CD_017 (sha256 `4a10aaa9f306dd37792ef1992118aca2544d92ff92527648ae92581129eebc40`), KS 1, default component corner, SCEN 3 bench with `.ic V(DB)=20m V(NRESET)=3.3`, 0.7 ms window, Kimm (SDLY 0, STH 2). FB_B2_S min 0.95974 V in every run (unchanged by SUPV). SUPV=0: NRESET min 3.3 mV (baseline PG-1 failure reproduced). SUPV=1 and SUPV=3: PMIC_PGOOD min 0.065 V (PGOOD asserts) while **NRESET min 3.2997 V**. No LTspice errors after adding 1 G leak resistors to the state nodes. ngspice-47 cannot run the full netlist (timestep too small in the buck B-sources, same with the unmodified CD_016 file), so there is no ngspice cross-check.

### C-18.8 Ranking (designer, before SIM_009)
1. **S1** - only variant that keeps a hardware reset on all four rails and removes PG-1 with x1.89 margin at the worst corner; costs: real-fault reaction on 1.0/1.2/1.8 V delayed to 25-61 ms, a frame-period constraint (>= 19.2 ms, one burst onset per 19.2 ms), 330 nF on CTS2, WSON-10.
2. **S2** - fastest response on 3V3 and 1V8 with deglitch and good release margin; **loses hardware reset for 1.0/1.2 V** (C-17/RES_009: no internal monitor) - firmware must act on the PGOOD GPIO.
3. **S3** - cheapest/hand-solderable, but G33 fails the -5 % release check (needs the G30 change, user approval), no deglitch, no 1.0/1.2 V coverage, 1.8 V only with a second IC that also fails the release check.


### C-18.9 (CD_018) SIM_009 F-1 / F-2 resolution. Model only, no schematic or BOM change. Not simulation verified.
pdn.cir CD_018 sha256 `f2179c572a4134542b99cbe63cab7e19b736671ba5d35ea0b3a1f18aeea15e49` (CD_017 was 4a10aaa9...). Timing and thresholds of C-18.2/C-18.3 are unchanged.

**F-1 (TPS3808 model).**
- `BN` now uses `I = V(F)*min(1,max(0,(1.5-V(N))*20))/TW - (1-V(F))*V(N)*1e6`. Below N = 1.45 V the slope is exactly 1/TW, so the trip at N = 1 still happens TW after SENSE < VIT (2/10/20 us). The clamp is continuous, not a step; this is the SIM_009 D2/D4 form.
- `BF` is multiplied by the output selector `u(SV-ELO+0.5)*u(EHI+0.5-SV)*GX`. XU6C is active only for SUPV=3, XU7 only for SUPV=3 with S3G18=1. Otherwise F, N and Q stay at 0, so a disabled TPS3808 cannot stall the solver. The SIM_009 `VT3N=0.1` bench workaround is no longer needed.
- `IC=0` removed from TPS38 `CS`/`CQ` and TPS3808 `CN`/`CQ`. uic benches are unaffected (these nodes start at 0 under uic anyway).
- SINIT=0 start-up: the non-uic DC OP of the full netlist **still fails** direct Newton, Gmin and source stepping and is found only by pseudo-transient (also fails at block level without Gmin: a 2-supervisor harness needs Gmin stepping). Not fixed in the model. **Fix of record: S9-2 runs with `uic`** (all nodes 0 = true cold start, VBAR from 0 V). This is the physically correct initial state, not an approximation.

**F-2 (S1 does not release with 3V3 in 3.135-3.26 V).** From SNVSAW2B (local PDF, read as text, [V]):
- 6.5 EC: Buck0 VVOUT_DC accuracy for VOUT >= 1 V is +/-2 % in PWM (-2 % / +2 % + 20 mV in PFM), so a working Buck0 sits at **3.234-3.366 V**. The PGOOD UV threshold is **-53/-40/-29 mV "compared to DC output voltage level, VVOUT_DC"**, i.e. referenced to the part's own regulated level, not to 3.300 V. The absolute UV threshold therefore lies at 3.181-3.337 V, and a regulating Buck0 is always >= 29 mV inside its own window (>= 22 mV after the 14 mVpp PFM ripple). [E: the UV comparator tracks the same reference as the regulator, which is how "compared to VVOUT_DC" is read.]
- So 3V3 at 3.135-3.18 V (and at any level below its own DC - 29 mV) is possible **only with Buck0 out of regulation**: sustained current limit/overload, input dropout (VIN < VOUT + 0.5 V = 3.8 V; the input is 4.75 V min), thermal or other fault. In S1 holding NRESET in that state is **correct, conservative behaviour**: U1 is not released on a rail the PMIC itself reports as faulted. The cost is that a board stuck in that state stays in reset (visible, not a silent failure). The SIM_009 S9-4 (a)/(b) cases forced the Buck0 *reference* low (FKR0 0.95/0.98) while the model window stayed at 3.26 V absolute, which models a faulted Buck0 and was not the "Buck0 at its DC minimum" case. The model was the error for (b).
- 7.6.1.36/37: PG0_SEL[1:0] = 0x1 (voltage) and PGOOD_WINDOW = 1 (OV + UV) are marked `*` = loaded from OTP at every READ OTP state; the bits are R/W only via I2C and revert at every POR/NRST. Masking Buck0 (or Buck1-3 only on SENSE2) therefore needs an I2C write after every power-up. U1 is not connected to the PMIC I2C (CD_004, user decision), and in S1 U1 is held in reset until PGOOD is valid, so it could not do the write anyway. PGOOD_WINDOW = 0 (UV only) would not change the UV case. **No S1 change is possible or needed.**
- **Disposition: F-2 is correct behaviour, closed by evidence, no circuit change.** Model change: `DC0` (Buck0 DC factor, 0.98/1/1.02) and `PGUV0` (0.053/0.040/0.029 V) added; Bok 3V3 window = 3.3*DC0 - PGUV0 .. 3.3*DC0 + 0.05 V. Defaults give the CD_017 window (3.26-3.35 V) exactly, so SUPV=0 regression is unaffected.
- The SIM_009 handoff expectation "S1 releases at 3.135 V" was wrong (my CD_017 text). Corrected in simulation_handoff.md (S9-4 a/b redefined).

**Designer smoke tests (LTspice 26.1.1 for Windows, batch, single point, variant Vb, SIM_009 gen11 method; scratch `simscratch/cd018/`, .raw deleted). NOT results of record and NOT G4 evidence.** Run on pdn.cir CD_018 before two comment-only edits (no element line differs from the final file).

| Run | Config | Result |
|---|---|---|
| S9-2 S1 Ktyp KS 1, SINIT=0, **uic**, 110 ms | start-up | completed in 233 s (no failure). NRESET max before all rails in window 9.3 mV; last rail in window (3V3 3.135 V) 5.95 ms; **NRESET release 50.50 ms** (C-18.6 expects 41-77 ms), margin 44.5 ms; PGOOD valid 16.98 ms; VDD_1V0_RF max before release 1.062 V (<= 1.12 V); burst at 95 ms: NRESET min 3.2997 V (PGOOD asserts, min 0.065 V, absorbed by CTS2); all rails at nominal at release |
| same, **no uic** (2 ms) | SINIT=0 OP | Newton, Gmin and source stepping fail; pseudo-transient finds the OP (same as CD_017). Use uic |
| S9-3 3V3 FK0 0.85, **S3 (G33) Kslow**, 170 ms | previously blocked (F-1) | completed in 356 s. NRESET falls at 1.096 ms (96 us after FT; 3V3 2.805 V at the fall), released 149.81 ms = 68.8 ms after FTR (td max 68.2 ms + R20/C70) |
| S9-3 1V8a FK3 0.85, **S1** Kslow, 170 ms | previously blocked (XU7 always active) | completed in 361 s. XU7 inert (SUPV=1). Detected through PGOOD at 62.6 ms (61.6 ms after FT, = tCTS2 max), released 69.6 ms after FTR, as for the other S1 rail faults |
| S9-4 (b) redefined, **S1 Krel**, DC0 0.98, PGUV0 0.029, sag FK0 0.85, recover FKR0 1 (3.234 V) | F-2 | completed in 319 s. Asserts 7.16 ms (3V3 2.935 V), PGOOD valid again 51.4 ms, **NRESET released 96.6 ms**. With the window referenced to the Buck0 DC level, S1 releases |

### C-18.10 (CD_019) S1 adopted: ratings and dissipation of the implemented parts. Not simulation verified by this task.
Values identical to C-18.2/C-18.3 (S1 rows). Derating per config/engineering_standards.md (resistors <= 50 % power, capacitors <= 50-80 % voltage). Python (`python3 -c`, this task).

| Ref | Part | Stress (worst case) | Rating | Use | Verdict |
|---|---|---|---|---|---|
| U6 | TPS38A010122DSKRQ1 | VDD = VDD_3V3 3.366 V max (Buck0 +2 %); SENSE2 = PMIC_PGOOD <= 3.366 V; RESET sink: R20 3.3 V / 10 k = 0.33 mA + C70 discharge | VDD 2.7-65 V, SENSE/RESET 65 V [V SNVSBI8E] | 5 % | PASS. Pd < 0.1 mW (IDD uA-class x 3.3 V + 0.33 mA x VOL <= 0.3 V = 0.1 mW) |
| R112 | 267 k 1 % 0402 | V^2: (3.366 x 267/367)^2 / 267 k = 22 uW (3.3 V: 21 uW) | 63 mW | 0.04 % | PASS |
| R113 | 100 k 1 % 0402 | (3.366 x 100/367)^2 / 100 k = 8.4 uW | 63 mW | 0.01 % | PASS |
| R110 | 10 k 1 % 0402 | 3.366^2 / 10 k = 1.13 mW (PGOOD low) | 63 mW | 1.8 % | PASS. PGOOD sink 0.34 mA < 2 mA VOL spec point -> VOL <= 0.4 V [V], margin >= 392 mV to SENSE2 VITN min |
| R111 | 0 ohm 0402 | GPIO input current only (uA) | 1 A jumper class [E] | ~0 | PASS |
| C100 | 10 nF 50 V X7R | <= VDD 3.37 V [U: CTS pin voltage not stated, assumed <= VDD] | 50 V | 7 % | PASS |
| C101 | 330 nF 25 V X7R 0603 | <= 3.37 V | 25 V | 13 % | PASS. DC-bias loss at 3.3 V on 25 V 0603 X7R taken as 5 % inside the 0.727 C min corner (C-18.1) [E; SimSurfing check open] |
| C102, C103 | 33 nF 50 V X7R | <= 3.37 V | 50 V | 7 % | PASS |
| C104 | 100 nF 16 V X7R | 3.37 V | 16 V | 21 % | PASS |

Correction of record: C-18.2 quoted R112 at 30 uW; the divider-share figure is 21.6 uW at 3.3 V (22 uW at 3.366 V); 30 uW was a rounded over-estimate. Both are < 0.05 % of rating; no consequence.

Behavioural checks retained from SIM_010 (LTspice 26.1.1, pdn.cir CD_018 sha256 f2179c57..., SUPV=1): burst immunity S9-1b/c PGOOD low 11.02-11.05 ms vs tCTS2 min 24.7 ms (13.7 ms margin), start-up release 50.50 ms (Ktyp), every rail fault detected (24.8 ms via PGOOD, 3V3 0.85 ms), MR 1.02 ms / 101.6 ms. These are SIM_010 results, quoted, not re-derived here.

