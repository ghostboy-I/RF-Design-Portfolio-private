# First-Board Bring-Up Procedure - 65GHz Radar (IWR6843 + patch arrays)

Project: `projects/65GHz Radar/` | Design revision: **0.5-draft** | Task: **CD_012, HOLD 5 updated CD_013, section 6 updated CD_014 (U5 self-powered)** | Author: circuit-designer | Date: 2026-12-06
Status: **procedure draft, not executed.** No number in this document has been measured on hardware. The design is **not hardware verified**; the simulation evidence (G4) is not proof of physical performance.

## 0. How to read this document

Source abbreviations (every number carries one):
- **SD x** = `circuit_design/schematic_design.md`, section x (e.g. SD 3.9).
- **CC x** = `circuit_design/component_calculations.md`, section x (e.g. CC C-2.2).
- **CSV** = `circuit_design/component_selection.csv`.
- **DD** = `design_decisions.md` (date/row).
- **PS** = `project_state.json` open issue ID (e.g. PS TH-1).
- **[U]** = unverified: not in the project sources, or in them but itself marked unverified. A [U] value must be confirmed (datasheet, TI document, as-built layout or first measurement) before it is used as a pass criterion. Where a [U] threshold is still given, it is a **provisional** criterion and its result is recorded, not judged final.
- **[E]** = engineering estimate made in this document from sourced numbers (arithmetic shown).

Rules for the technician:
1. Do every step in order. Do not skip a hold point (**HOLD**). Record every reading in the record sheet (section 11).
2. Any **ABORT** condition: remove power immediately, do not re-power, record what was seen, and return the board to engineering.
3. ESD precautions throughout (U1 is a 60 GHz RF SoC with exposed RF balls).
4. Do not change any component, value or jumper other than the J3 SOP jumpers and R40-R42 where this procedure says so. Any rework is an engineering change and must be logged.
5. Do not touch the antenna area (no probes, no fingers, no tape, no labels): keep-out is the antenna area plus 1 lambda (4.8 mm) around it (SD 3.5).

---

## 1. Required equipment

| # | Item | Requirement | Source / reason |
|---|---|---|---|
| E1 | Bench power supply, current-limited | 0-6 V, >= 2 A, adjustable current limit, set **5.0 V / 1.5 A** (section 4) | Board input 5 V +/-5 %, >= 2 A (SD 3.1 J2; CC C-2.2) |
| E2 | Lead from E1 to a **5.5/2.1 mm barrel plug, centre positive** | J2 is 5.5/2.1 mm, centre + (SD 3.1, CSV J2). J2 centre-pin diameter 2.0 vs 2.1 mm conflicting in the listing **[U]** (PARTS-1): check the plug fits firmly before use | SD 3.1 |
| E3 | DMM | DC V (4.5 digits preferred: 1.0 V window is +/-50 mV, PDN-5 guard is 5 mV), resistance, diode test | CC C-1, C-4.11.3 |
| E4 | Oscilloscope | >= 4 channels, **20 MHz bandwidth limit** setting, single-shot trigger, 10:1 probes with short ground spring for rail ripple | 20 MHz BW is the specified measurement condition (CC C-4.13.7, C-4.11.3 item 4) |
| E5 | Corner reflector (trihedral) on a non-metallic stand, plus tape measure / laser distance meter (+/-1 cm) | For CAL-1 cross-check and range-bias/RX-phase calibration (section 8). Size/RCS not specified in the project **[U]** | PS CAL-1 (corner-reflector fallback) |
| E6 | USB-C cable (USB 2.0 data) | J1 is USB 2.0 data/UART only; it does **not** power the radar (SD 3.1, SD 3.8) | SD 1, PS PWR-1 |
| E7 | 5 V, >= 2 A barrel adapter, 5.5/2.1 mm, centre + (USB-C 5 V/3 A class adapter equivalent recommended) | Used after bench bring-up passes. Worst-case input 1.48 A at 4.75 V (CC C-2.2); 1.59 A x 1.25 = 2.0 A sizing (CC C-2.1) | CC C-2.1, C-2.2, DD 2026-12-03 (CD_003 review) |
| E8 | PC with TI UniFlash, TI Radar Toolbox (3D people tracking), Silicon Labs CP210x VCP driver | Flashing and CLI (sections 6-9) | Task brief; CP2105 is U5 (CSV) |
| E9 | Thermocouple (type K, fine wire) + Kapton tape, or a thermal camera | Section 10 (Y1-T, D1, U2). Not in the task list; needed for section 10 | CC C-8.1, C-2.2 |
| E10 | (Optional) Temperature chamber or enclosure able to hold 50 C ambient | TH-1 check at the REQ-016 upper ambient (CC C-14 mitigation 5) | CC C-14 |
| E11 | (Optional, preferred for CAL-1) 60 GHz-capable VNA with GSG probes (250 um pitch [E]) or 1.85 mm end-launch | Coupon CPN1/CPN2/CPN3 measurement (SD 3.6) | SD 3.6, PS CAL-1 |
| E12 | Two 2.54 mm jumpers | J3 SOP jumpers (SD 3.9) | SD 3.9 |

---

## 2. Visual and assembly inspection (unpowered)

Inspect under a stereo microscope (>= 10x). Record each item as P/F in section 11.

| Step | Check | Pass criterion | Source |
|---|---|---|---|
| V1 | Board serial number marked and recorded; PCB revision matches 0.4 | Record | Revision control |
| V2 | **U1 IWR6843ABGABL** (FCBGA 161 balls, 10.4 x 10.4 mm, 0.65 mm pitch): orientation (ball A1 marker vs silkscreen), seated flat, no tilt, no visible solder bridging or solder balls at the package edge. **X-ray inspection of U1 is required** (BGA, via-in-pad microvias at RF VSSA balls): no bridges, no opens, voiding per assembler's IPC class [U: void limit not specified in the project] | No defect | SD 3.4, SD 5 |
| V3 | **U2 LP87524JRNFRQ1** (VQFN-HR 26, 4.5 x 4.0 mm): pin-1 orientation, no bridges between SW_Bx / VIN_Bx / PGND pins, exposed pad soldered (side fillets on all pins). U2 is the hot part of the PMIC chain (Tj up to 93 C at worst case, CC C-2.2) | No defect | SD 3.2, CSV U2 |
| V4 | **D1 Nexperia PMEG3050EP,115** (SOD128): cathode band toward **VIN_OR / F1** side, anode to VIN_BARREL (J2 centre). Reversed D1 = no power (blocks) | Cathode to F1 side | SD 3.1 |
| V5 | **D3 Littelfuse SMF5.0A** (SOD-123FL): cathode band to **VIN_5V**, anode to GND. Reversed D3 = forward-biased short across VIN_5V (PTC trips) | Cathode to VIN_5V | SD 3.1, CSV D3 |
| V6 | **Polymer tantalum capacitors** (KEMET T520): C27, C28, C29, C33, C42, C43, C44, C79 (T520V107M006ATE015) and C52 (T520B107M006ATE040). The marked band is the **positive (anode)** terminal on KEMET T520 **[U: confirm from the KEMET T520 datasheet; not opened in the project]**. Positive terminal must go to the rail: C33/C27/C42/C43/C44 + to VDD_1V0_RF; C28 + to VB2_1V0; C29 + to VB3_1V8; C52 + to VDD_1V8_RF; C79 + to VDD_1V2. The negative terminal of the damped ones goes to its series resistor (N_D33, N_D27, N_D42, N_D43, N_D44, N_D28, N_D29, N_D79), not to GND | All 9 correct | SD 2, SD 3.3 |
| V7 | Damper resistors present and correct value (current-sense parts, 1206): R95-R99 = 33 mohm (WSL1206R0330FEA), R93 = 15 mohm (WSL1206R0150FEA), R94 and R100 = 10 mohm (WSL1206R0100FEA). R100 value is a layout constraint (LC-3: R100 + loop <= 20 mohm) | Markings match | SD 3.3, SD 6 (LC-3) |
| V8 | L5 Coilcraft XGL4020-400MEC (40 nH), L6 Bourns SRP4021HMT-R15M (150 nH), L1/L2 Murata DFE252012PD-R47M, L3/L4 Vishay IHLP1616ABERR47M1A: present, not swapped (L5 vs L6 look different; L3/L4 vs L1/L2 differ in size) | Correct parts | SD 3.2, SD 3.3 |
| V9 | **DNP parts are not fitted**: R48 (FB_B2 remote sense), C57, C58. Fitted: R47 0 ohm. C27 **is fitted** (user 2026-12-03). Any C27B/C27C pin-option footprints must be empty (LC-4) | As listed | SD 3.2, SD 3.3, SD 6 (LC-4) |
| V10 | **J3 SOP header** (2 x 3, 2.54 mm): odd pins 1/3/5 = VDD_3V3; jumper 1-2 = SOP0, 3-4 = SOP1, 5-6 = SOP2 (each jumper across a row pair). R37-R39 (1 k) and R25-R27 (10 k pull-downs) present. **For first power fit only the SOP0 jumper (1-2) = functional mode 001** or no jumpers at all; never fit a jumper across a column (that would short VDD_3V3 pins to each other only, harmless, but it is not a valid SOP setting) | Pins identified, jumpers as instructed | SD 3.9 (DD-J3) |
| V11 | Y1 NDK CS14527-40M orientation (pin 1 = CLKP, pin 3 = CLKM, pins 2/4 GND); C71/C72 12 pF | Correct | SD 3.9 |
| V12 | LED polarity D5 (green, power), D6 (red, NERROR_OUT): cathode marks per Kingbright APT1608 drawing [U: datasheet not opened] | Correct | SD 3.9, CSV |
| V13 | Antenna area (L1 RO4835IND): no solder mask, silkscreen, flux residue, scratches or components over the antenna area or within 4.8 mm of it; RX QWT feed visible on all four RX columns | Clean | SD 3.5 |
| V14 | Flux residue removed around U1 RF balls and GCPW launches (residue changes 60 GHz loading) [E] | Clean | SD 3.4 [E] |
| V15 | Connectors J1, J2, J3, J4, J5 soldered, J2 mechanically secure; test points TP0-TP15 present and identifiable | Present | SD 3.9, CSV |
| V16 | U3 MX25R1635FZUIL0 and U5 CP2105-F01-GMR pin-1 orientation, no bridges | Correct | SD 3.7, SD 3.8 |

**HOLD 1:** all of V1-V16 pass (X-ray of U1 included) before section 3.

---

## 3. Unpowered resistance-to-GND check

Purpose: find assembly shorts before power is applied. The resistance thresholds below are **not in the design sources [U]**; they are provisional screening limits [E] chosen to separate a hard short (solder bridge, reversed D3, reversed polymer) from normal loading. The first two boards establish the reference values; afterwards each board should be within +/-30 % [E] of that reference.

Method:
1. Board unpowered, USB disconnected, no jumpers on J3 (or SOP0 only; it does not change these readings).
2. Discharge: the rails carry up to 736 uF (Buck2), 304 uF (Buck3) and 131 uF (Buck1) nominal (SD 3.3, PDN-3); short each test point to GND through a 10 ohm resistor for 2 s before measuring [E].
3. DMM black lead on GND (TP0, TP14 or TP15), red lead on the test point. Polymer and ceramic bulk make the reading climb slowly: **wait 10 s** and record the settled value. Then repeat with leads reversed and record (a forward-biased IC protection diode gives a lower value in one direction; that is normal).
4. Then DMM **diode test** on the same points (red on rail, black on GND): record the value; < 0.1 V is a short.

| # | Net | Test point | Expected loading (sources) | Provisional pass (settled, red on rail) [E][U] | Fail / ABORT [E] |
|---|---|---|---|---|---|
| R1 | VIN_BARREL | TP13 | J2 centre; D1 anode only (SD 2) | > 100 k (D1 blocks toward VIN_OR in this polarity) | < 1 k |
| R2 | VIN_5V | TP2 | U2 VIN/VANA, C1-C3 + C10-C13 bulk, D3 (cathode), R10/R11 to U2 pins (SD 2, SD 3.2) | > 1 k | < 100 ohm (check D3 orientation, V5) |
| R3 | VBUS_USB | TP1 | U5 VBUS via R6 24 k + R101 39 k to GND (63 k, CD_015), D4 ESD; CD_014: U5 REGIN no longer on this net (SD 3.8) | > 10 k (about 63 k divider) | < 100 ohm |
| R4 | VDD_3V3 | TP3 | U1 VIOIN, U3, U5 VIO/VDD/REGIN (CD_014), pull-ups, D5 LED + R28 1 k (SD 2) | > 500 ohm | < 50 ohm |
| R5 | VDD_1V2 | TP4 | U1 VDDIN/VIN_SRAM/VNWA (digital core), C21, C68/C69, C77/C78, C79 (SD 2) | > 10 ohm | < 1 ohm |
| R6 | VB2_1V0 | TP5 | C22/C24/C26, C28, L5 -> VDD_1V0_RF (L5 DCR <= 0.78 mohm, so R6 = R7) (SD 2, SD 3.3) | same as R7 (difference < 1 ohm) | < 1 ohm |
| R7 | VDD_1V0_RF | TP6 | U1 VIN_13RF1/2, VOUT_PA, C30-C44 (SD 2) | > 10 ohm | < 1 ohm |
| R8 | VB3_1V8 | TP7 | C23/C25, C29, L6 -> VDD_1V8_RF (SD 2) | same as R9 (difference < 1 ohm) | < 1 ohm |
| R9 | VDD_1V8_RF | TP8 | U1 VIN_18BB, VIOIN_18, VIOIN_18DIFF, FB3/FB4 (SD 2) | > 10 ohm | < 1 ohm |
| R10 | VDD_1V8_VCO | C61 or C90 pad (no TP) | U1 VIN_18VCO, via FB3 from VDD_1V8_RF (SD 3.3) | within 1 ohm of R9 (FB3 DC path) [U: FB3 DCR not verified] | < 1 ohm |
| R11 | VDD_1V8_CLK | C63 or C91 pad (no TP) | U1 VIN_18CLK, via FB4 (SD 3.3) | within 1 ohm of R9 | < 1 ohm |
| R12 | NRESET | TP9 | R20 10 k to VDD_3V3, C70, U2 PGOOD, SW1 (SD 2) | > 1 k | < 100 ohm (SW1 stuck?) |
| R13 | PMIC_NINT | TP10 | R14 10 k to VDD_3V3 (SD 2) | > 1 k | < 100 ohm |
| R14 | WARM_RESET | TP11 | R21 10 k to VDD_3V3 (SD 2) | > 1 k | < 100 ohm |
| R15 | Rail-to-rail | TP3-TP4, TP4-TP6, TP6-TP8, TP2-TP3 | no intended DC path between rails | > 10 ohm each | < 1 ohm (bridge between rails) |
| R16 | Damper nodes | N_D33, N_D27, N_D42, N_D43, N_D44 (R95-R99 pads), N_D28 (R93), N_D29 (R94), N_D79 (R100) | 10-33 mohm to GND | < 1 ohm to GND (proves the resistor is fitted); the polymer must **not** read as a short across the rail: use R7/R5/R6/R8 results | open (> 1 ohm) = missing resistor/solder joint |

**HOLD 2:** no ABORT/fail result. Any R5/R7/R9 value below 10 ohm but above 1 ohm: compare with a second board before powering; the low-voltage core/RF rails of a large SoC can legitimately read low [U].

---

## 4. First power (bench supply on J2)

### 4.1 Current-limit setting (justification)

- Worst-case input current: **1.48 A** at a 4.75 V adapter, eta 0.80, all rails at their SWRS219F Table 7-3 maxima (P_out 4.98 W + 0.1 W) (CC C-2.2). At 5.25 V it is 1.32 A; at 5.00 V it lies between (CC C-2.2 table, [E] interpolation).
- Start-up inrush (designer LTspice, averaged model, not of record): **I_in peak 1.49 A** (CC C-4.13.6, S1 row) and 1.35-1.49 A (CC C-4.12.3).
- Setting: **5.0 V, current limit 1.5 A** = just above the worst-case steady 1.48 A and the modelled inrush peak 1.49 A, and below the 2.0 A adapter rating, the F1 hold rating requirement (>= 2.0 A at 50 C) and the J2 rating (CC C-2.2). It limits fault energy in a short to about 7.5 W instead of the adapter's 10 W [E].
- Note: the modelled inrush (1.49 A) is within 0.7 % of the limit. If the supply enters constant-current mode for a few ms during start-up, VIN_5V sags but the PMIC runs down to 2.8 V input (CC C-1). A supply in **CC mode for more than 100 ms [E]** is an ABORT condition (not inrush).
- First power is done **without RF operation** (U1 not yet flashed or not running `sensorStart`), so the steady current is far below 1.48 A.

### 4.2 Expected idle current

- **No idle-current figure exists in the project sources [U].** The only sourced operating figures include RF operation: typical 0.55 A (Table 7-4 1.75 W + 0.35 W aux, eta 0.80, 4.75 V; CC C-2.1) and 0.84 A average / 1.20 A peak while chirping (designer LTspice, CC C-4.11.2 table "I_in avg / peak"; conduction-loss model, optimistic, PS PWR-2).
- Therefore with U1 in reset, booting, or idle without chirping, the input current must be **below 0.55 A** [E: the idle load is a subset of the typical operating load]. Record the actual value; it becomes the reference for later boards (+/-20 % [E]).

### 4.3 Procedure

| Step | Action | Expected / pass | ABORT if |
|---|---|---|---|
| P1 | J3: SOP0 jumper only (functional, 001) or none. USB disconnected. Scope CH1 on TP2 (VIN_5V), CH2 on TP6 (VDD_1V0_RF), CH3 on TP9 (NRESET), CH4 on TP8 (VDD_1V8_RF); 20 MHz BW, single-shot, trigger CH1 rising at 2.5 V, 5 ms/div | Ready | |
| P2 | Bench supply: output OFF, set 5.00 V, 1.50 A. Verify open-circuit voltage at the plug with the DMM (centre +) | 5.00 V, centre positive | Wrong polarity |
| P3 | Plug into J2, turn output ON. Watch the current display for the first 2 s | Short inrush, then a steady value < 0.55 A [E]. Green LED D5 on (VDD_3V3, SD 3.9). Red LED D6 state: record (NERROR_OUT) | Current-limit (CC) indication > 100 ms [E]; steady current > 0.55 A [E]; any smoke, smell, crackle; any part visibly hot within 10 s |
| P4 | Capture the start-up (section 5.2) | Section 5 | Section 5 abort rows |
| P5 | Measure static rails with the DMM (section 5.1 table) | All in window | Any rail outside its abs-max reference in section 5.1 |
| P6 | Touch-free temperature scan (thermocouple or thermal camera) of U2, D1, F1, L3/L4, U1 after 60 s | No part noticeably warm at idle [E]; record values | Any part > 60 C at idle [E] |
| P7 | Turn off, wait 10 s, power on again 3 times | Same current and rails every time | Different behaviour between cycles |

**HOLD 3:** P1-P7 pass.

---

## 5. Rail table and sequencing

### 5.1 Static rail check (DMM at the test point, board idle, VIN = 5.00 V)

| Net | TP | Nominal | Pass window | Source of window | Notes |
|---|---|---|---|---|---|
| VIN_BARREL | TP13 | 5.00 V (bench) | 4.75-5.25 V | SD 2 (net list) | Bench setting |
| VIN_5V | TP2 | ~4.67 V at 0.3 A [E: 5.0 - 0.30 V - 0.06 ohm x I - 0.05 ohm x I, CC C-2.2 model] | 4.29-4.95 V | SD 2 (C-2.2) | Upper end at light load approaches 5.0 V minus a smaller D1 drop; > 4.95 V at idle is acceptable up to 5.0 V [E] |
| VBUS_USB | TP1 | 5.0 V (host, only with USB connected) | host-dependent | SD 2 | Not connected to VIN_5V (SD 3.1) |
| VDD_3V3 | TP3 | 3.300 V | 3.135-3.465 V | CC C-1 (SWRS219F 7.4) | |
| VDD_1V2 | TP4 | 1.200 V | 1.14-1.32 V | CC C-1 | First-board guard during frames: >= 1.145 V (CC C-4.13.7 item 2) |
| VB2_1V0 | TP5 | 1.000 V (OTP, no firmware write) | 0.960-1.050 V [E: PGOOD window -40/+50 mV typ around 1.000 V, SD 4 item 3; no SWRS219F window at this node, CC C-4.11.4 b] | SD 2, SD 4 | |
| VDD_1V0_RF | TP6 | 1.000 V | **0.95-1.05 V** (SWRS219F 7.4, 1-V LDO bypass); acceptance at the U1 balls during frames: **min >= 0.955 V** (PDN-5) | CC C-1, CC C-4.11.3 item 4, PS PDN-5 | Static reading should be 1.000 V minus <= ~2 mV IR at idle [E] |
| VB3_1V8 | TP7 | 1.800 V (OTP) | 1.760-1.850 V [E: PGOOD window, SD 4 item 3] | SD 2, SD 4 | |
| VDD_1V8_RF | TP8 | 1.800 V | 1.71-1.90 V | CC C-1, SD 2 | |
| VDD_1V8_VCO | C61 / C90 pad | 1.800 V | 1.71-1.90 V | SD 2, CC C-4.0.2 | No TP; probe the capacitor pad, not U1 |
| VDD_1V8_CLK | C63 / C91 pad | 1.800 V | 1.71-1.90 V | SD 2, CC C-4.0.2 | No TP |
| NRESET | TP9 | 3.3 V after release | > 1.57 V (VIH) high; expected ~3.3 V | SD 3.9 / CC C-10 | Low = PGOOD not valid or SW1 pressed |
| PMIC_NINT | TP10 | 3.3 V (no interrupt) | High | SD 2 | Low = PMIC interrupt pending (fault); read via J5 [U: register map not in the sources] |
| WARM_RESET | TP11 | 3.3 V | High after boot | SD 2 | |

ABORT references (remove power immediately): VDD_1V0_RF > 1.12 V at any time (80 % of the 1.4 V abs max, CC C-4.13.4); any 1.8 V rail > 1.90 V, VDD_1V2 > 1.32 V, VDD_3V3 > 3.465 V (window upper limits, CC C-1) **as an abort**, because the abs-max values for these rails are not quoted in the sources [U].

### 5.2 Sequencing (scope, single-shot, 20 MHz BW)

LP87524J-Q1 OTP (J variant) defaults [V SNVSAW2B via SD 3.2, SD 4]: EN1 is tied to VIN_5V through R10, so t = 0 is when VIN_5V rises past the PMIC UVLO and the OTP is read (I2C ready after 1.2 ms, SD 4 item 1). Delays after EN1: **Buck3 1.8 V 0 ms, Buck2 1.0 V 2 ms, Buck0 3.3 V 5 ms, Buck1 1.2 V 5 ms**. Soft start 200 us to 0.35 V, then 3.8 mV/us (3.23-4.4 mV/us). PGOOD: 11 ms debounce (10-13 ms) after the last rail is in its window; NRESET threshold (1.57 V) reached 0.65 ms after PGOOD release (CC C-10).

| Order | Rail (TP) | Start after EN1 | In regulation at [E: delay + 0.2 ms + (V - 0.35 V)/slew, slew 4.4 / 3.8 / 3.23 mV/us] | Pass window for the timing [E] |
|---|---|---|---|---|
| 1 | VB3_1V8 / VDD_1V8_RF (TP7/TP8) | 0 ms | 0.53 / 0.58 / 0.65 ms | regulated by 1.0 ms |
| 2 | VB2_1V0 / VDD_1V0_RF (TP5/TP6) | 2 ms | 2.35 / 2.37 / 2.40 ms | starts 1.5-2.5 ms after 1.8 V start; regulated by 3.0 ms |
| 3 | VDD_3V3 (TP3) | 5 ms | 5.87 / 5.98 / 6.11 ms (SD 4: "near 6 ms") | starts 4.5-5.5 ms; regulated by 6.5 ms |
| 3 | VDD_1V2 (TP4) | 5 ms | 5.39 / 5.42 / 5.46 ms | starts 4.5-5.5 ms; regulated by 6.0 ms |
| 4 | NRESET (TP9) release | ~16-19 ms after EN1 (SD 4 item 3, CC C-10) | | 15-20 ms [E]; NRESET margin in model 11.6 ms after the last rail (CC C-4.13.6) |
| 5 | QSPI boot | 8 ms after NRESET (with crystal) (SD 4 item 5) | | Informational |

Captures required (save scope images to the board folder):
- **S-A:** TP8, TP6, TP3, TP4 together (order and timing above). Use two captures if only 4 channels: (TP8, TP6, TP3, TP9) and (TP4, TP6, TP3, TP9).
- **S-B, approved start-up criterion (DD 2026-12-06, CD_008 decision 2; CC C-4.13.4, C-4.13.7 item 1):** TP6 VDD_1V0_RF **and** TP5 VB2_1V0 with TP9 NRESET, 0.5 ms/div then 5 ms/div, 20 MHz BW, at VIN 4.75, 5.00 and 5.25 V:
  - peak **<= 1.12 V before NRESET release** (modelled worst 1.0615 V, CC C-4.13.6),
  - **<= 1.05 V after NRESET release** (modelled 1.0204 V),
  - FAIL either -> ABORT, return to circuit-designer.
- **S-C:** VDD_1V2 peak at start-up (modelled 1.2322 V, CC C-4.13.6): <= 1.32 V.
- **S-D:** Rail ripple at idle, 20 MHz BW, AC-coupled, short ground spring at TP6 and TP8: record mVpp. No pass limit at a test point in the sources (the SWRS219F Table 7-2 limits are spectral, uVrms at specific frequencies, CC C-4.11.4 c); record only [U].

**HOLD 4:** all static rails in window, S-A order correct, S-B pass.

---

## 6. USB / CP2105 enumeration and port identification

**CD_014: U5 CP2105 is self-powered from VDD_3V3 (VDD = REGIN = VIO, regulator bypassed, CP2105 DS Fig 9).** USB VBUS only reaches the U5 VBUS sense pin through the R6 24 k / R101 39 k divider (about 3.3 V on pin 8; TP1 reads the full 5 V). **The board does not enumerate on USB while J2 is unpowered: that is expected, not a fault** (accepted design consequence, user 2026-12-06). Power J2 first; the ports appear about 5 ms (Buck0) plus the U5 power-on reset after J2 power-up, and disappear (host disconnect) when J2 is switched off. CLI = interface 0 (`-if00-port0`, ECI), data = interface 1 (`-if01-port0`, SCI).

| Step | Action | Expected | Source |
|---|---|---|---|
| U-1 | Install the Silicon Labs CP210x VCP driver on the PC | | |
| U-2 | Board unpowered on J2. Connect J1 to the PC | **No** new serial port (U5 unpowered, CD_014). USB current about 0 mA (divider only, 5 V / 71 k = 70 uA) | SD 3.8 (CD_014) |
| U-2a | Power J2 (5.0 V / 1.5 A) with J1 still connected (after section 5 power-up checks have passed) | Within about 1 s two new serial ports appear (CP2105 = dual UART). On Windows typically named "Enhanced COM Port" and "Standard COM Port" [U: driver naming not in sources]. TP3 (VDD_3V3) 3.135-3.465 V | SD 3.8 (CD_014) |
| U-3 | If no enumeration with J2 powered: check VDD_3V3 at TP3 and at U5 pins 5/6/7 (all 3.3 V), U5_VBUS (pin 8) about 3.3 V, U5 RST# high (R44 to VDD_3V3), D4, J1 CC resistors R1/R2 5.1 k (SD 3.1), cable is a data cable | | |
| U-4 | (J2 is already powered from U-2a.) Board must already be flashed for U-5 (section 7) | | |
| U-5 | Port mapping by design: **CLI = CP2105 enhanced port (ECI) <-> U1 MSS_UARTA (RS232_TX/RX, balls N5/N4)**; **data = CP2105 standard port (SCI) <- U1 MSS_UARTB_TX (ball F14)**. Both mapping and the F14 ball are **[U]** (UART-1, CP-1) | | SD 2, SD 3.8, SD 6 |
| U-6 | Identify the CLI port **by test, not by name**: open each port at **115200 baud, 8N1**, press Enter, type `version` + Enter | The CLI port answers with the SDK/firmware version banner; the other port is silent | Task brief |
| U-7 | Data port: **921600 baud**. It only streams after `sensorStart` (section 9). Confirm binary data arrives on the port that did not answer `version` | Binary TLV stream | Task brief |
| U-8 | If neither port answers: probe J4 pin 3 (UART_CLI_TX, U1 side of R40) with the scope at power-up/reset for UART activity. With R40-R42 removed, an external 3.3 V USB-UART on J4 pins 3/4 (CLI) and 6 (data) bypasses U5 (DD-J4) | Activity at 115200 | SD 3.8 (DD-J4), SD 3.9 |

Record the COM port numbers in section 11.

---

## 7. Flashing

SOP settings [V SWRS219F Table 8-1 via SD 3.9]: SOP[2:0] = **101 = flashing** (jumpers 5-6 and 1-2), **001 = functional** (jumper 1-2 only), 011 = debug (jumpers 3-4 and 1-2). Fitted jumper -> ~3.0 V (high), missing -> 0 V via 10 k (SD 3.9). The SOP pins are sampled at reset: **always change jumpers with power off**, then power on (or press SW1).

| Step | Action | Expected |
|---|---|---|
| F-1 | Power off. J3: fit **5-6 (SOP2) and 1-2 (SOP0)** -> 101 | |
| F-2 | Measure at power-on (optional): SOP2 and SOP0 nets ~3.0 V, SOP1 ~0 V (SD 3.9; VIH 1.57 V min, VIL 0.65 V max) | Correct levels |
| F-3 | Power J2 (5.0 V / 1.5 A), USB connected. Current must stay < 0.55 A [E] (section 4.2) | |
| F-4 | UniFlash: device **IWR6843** [U: exact UniFlash device entry for IWR6843 (non-AOP) not in sources]; serial port = the **CLI (enhanced) port** [U: TI EVM convention, the ROM bootloader uses MSS_UARTA; confirm]. Load the Radar Toolbox 3D people-tracking image (`.bin`, the IWR6843 non-AOP/ISK variant, not the AOP variant: this board has discrete ISK-style antennas, DD 2026-12-03 rev 0.3) [U: exact file name] | Image loads |
| F-5 | Before flashing: check the `.bin` size **< 2.0 MB** (MX25R1635F 16 Mbit). Size not measured in the project (CC C-9 [U]) | < 2.0 MB |
| F-6 | Flash, wait for completion and verify message | "Success" [U: UniFlash wording] |
| F-7 | Power off. J3: remove 5-6, keep **1-2 only** -> 001 functional | |
| F-8 | Power on. Repeat the start-up capture S-B quickly (same board, now booting firmware) | S-B pass |
| F-9 | CLI port at 115200: `version` | Version banner; record it |

**HOLD 5 (FW-1, before any `sensorStart`):** the firmware must configure the **1-V internal LDO bypass and PA-LDO disable**, because VIN_13RF1/2 and **VOUT_PA are all fed from the external 1.0 V rail** (SD 3.4, SD 6 FW-1; SWRS219F Table 7-3 note 2 points to the DFP Interface Control document). **Required setting (CD_013, from RES_007):** in the image source, `rlRfLdoBypassCfg_t` with **`ldoBypassEnable = 3`** (bit0 = RF LDO bypass, bit1 = PA LDO input disable), `supplyMonIrDrop = 1`, `ioSupplyIndicator = 0`, applied by `rlRfSetLdoBypassConfig()` in `MmwDemo_openSensor()` **before** `MMWave_open()`. This is compiled into the firmware; there is no CLI command for it, so a .cfg file cannot fix it.
Check, before the first `sensorStart`: open the exact image's `mss_main.c` (same source tag/commit as the flashed binary), find the `rlRfSetLdoBypassConfig()` call and confirm the value is 3 and the call precedes `MMWave_open()`. If the call is missing or the value is 0, 1 or 2: **STOP**, rebuild with the setting, reflash, re-check. Whether TI's shipped people-tracking image sets 3 is **unconfirmed** (an older people-counting lab reportedly uses 0), so assume it does not until checked. Bit meanings rest on TI E2E quotes [U]; confirm against the DFP Interface Control document if available. Record in section 11: image name/version, file and line of the call, value seen, reviewer, date.

---

## 8. Calibration

### 8.1 CAL-1: per-board Mode F chirp-start calibration (MANDATORY)

Why: no single Mode F start frequency passes S11 at every substrate-thickness corner; each board's start must be placed inside its own measured antenna window (CC C-11.3; SD 3.5 CD_009 table; DD 2026-12-06 EM_005 RX QWT; PS CAL-1, EM-7). Firmware default (nominal h) start: **61.38 GHz** (CC C-13).

Simulated RX+TX common Mode F start windows (EM_005, openEMS 0.37, mesh x2.0, simulation only, CC C-11.3):

| Substrate h (mm) | Start window (GHz) | Best start (GHz) |
|---|---|---|
| 0.0847 | 61.78-62.00 | 61.88 |
| 0.0893 | 61.61-61.93 | 61.78 |
| 0.1020 (nominal) | 60.96-61.70 | 61.38 (3.3 dB margin) |
| 0.1147 | 60.23-61.43 | 60.83 |
| 0.1193 | 60.00-61.30 | 60.63 |

Constraints (CC C-11.3, C-13): search range **60.00-62.00 GHz**; Mode F ramp 1.06 GHz (slope 18.00 MHz/us), so the ramp end <= 63.06 GHz stays inside REQ-003 60-64 GHz; ADC-valid band at the nominal start: 61.83-62.42 GHz. With calibration EM_005 shows >= 1.6 dB margin at every corner, which is comparable to the 1-2 dB EM uncertainty (CC C-11.3): the measurement is required, not optional.
Mode N: start 60.75 GHz (fallback profile), may be raised up to **61.38 GHz** by CAL-1 (CC C-11.2 EM-6 option c, C-13); Mode N passes at all corners over 60.75-61.38 GHz in EM_005 (openems/em005_results.md section on corners, quoted in PS ANT-1 closure).

**Method A (preferred): coupon VNA measurement** (SD 3.6; DD 2026-12-03 ANT-1 "plan both coupon and corner-reflector calibration").
1. Measure CPN2 and CPN3 (thru lines, L_T and L_T + 10 mm) S-parameters 55-67 GHz [E: span covers 60-64 GHz plus margin]; use them to de-embed the launch (multiline / 2x-thru) (SD 3.6).
2. Measure CPN1 (one RX column with the same QWT and feed length as RF_RX1) S11; de-embed to the GCPW reference plane.
3. Find the frequency band where de-embedded S11 <= -10 dB (REQ-001a Mode F limit, DD 2026-12-03 ANT-1).
4. Choose the Mode F start so that the **ADC-valid band (start + 0.45 GHz to start + 1.04 GHz [E: 61.83-61.38 = 0.45; 62.42-61.38 = 1.04 GHz, CC C-13])** lies inside the -10 dB band, centred as well as possible; clamp to 60.00-62.00 GHz.
5. Estimate h from where the result falls in the EM_005 table (consistency check only).
6. Limitation: CPN1 is an RX column only; the TX columns (2-section feed) limit the window as much as RX (CC C-11.3) and are not on a coupon. Cross-check with Method B. **[U]**: correlation between coupon and on-board antenna not established.

**Method A (VNA coupon measurement) is MANDATORY for every board (user decision 2026-12-06). A board without a Method A result fails CAL-1.**

**Method B (cross-check only, never a substitute for Method A): corner reflector** [E: method designed here; not in the sources, results provisional [U]].
Principle: an antenna mismatch reduces the received echo by -10 log(1 - |S11|^2) per antenna, i.e. **0.46 dB at S11 = -10 dB, 1.26 dB at -6 dB, 2.2 dB at -4 dB** [E], twice for the TX + RX round trip. So the echo amplitude versus start frequency shows the window edges, weakly. Gain variation with frequency (G(62.0) 13.54 dBi RX, CC C-11.3) and the IF chain also shape the curve, so Method B can only locate the window centre, not prove S11.
1. Board in an open area (no metal within 1 m of the beam path [E]), boresight horizontal, corner reflector at **1.5 m +/-0.01 m** on boresight [E: far field of a ~15 mm column is ~0.1 m (2D^2/lambda, D 15.1 mm column length SD 3.5); 1.5 m keeps the target in Mode F range and clear of near-field].
2. Use the Mode F profile from CC C-13 with only the start frequency changed: `profileCfg 0 <start> 30.00 25.00 59.10 1052688 0 18.00 1 96 2950.00 2 1 36`. **Do not change the back-off field 1052688 (16 dB per TX, REQ-018, CC C-12).** Respect the TH-1 duty limit (section 10).
3. Step the start from 60.00 to 62.00 GHz in **0.05 GHz** steps [E] (41 points). At each step record the corner-reflector range-bin peak magnitude for each of the 12 virtual channels (3 TX x 4 RX), averaged over >= 32 frames [E].
4. Also record an empty-scene (reflector removed) reference at 60.00, 61.00, 62.00 GHz to subtract clutter [E].
5. For each TX and each RX, plot peak magnitude vs start. Choose the start that maximises the **minimum over all 12 channels** of the echo, within 60.00-62.00 GHz. Flag if the chosen start is outside the EM_005 envelope 60.00-62.00 GHz or if the curve has no clear maximum (> 1 dB variation [E]).
6. If Method A was done: Methods A and B must agree within **0.15 GHz** [E: about half the narrowest EM_005 window, 0.22 GHz at h 0.0847]; otherwise HOLD and return to engineering.
7. Mode N: repeat steps 2-5 with the Mode N fallback profile (`profileCfg 0 <start> 30.00 13.00 47.00 1052688 0 54.71 1 96 2950.00 2 1 36`, CC C-13) over 60.75-61.38 GHz in 0.05 GHz steps; keep 60.75 GHz unless the data shows a clear (> 1 dB [E]) improvement at a higher start. ADC start 13 us is itself [U] (CC C-13: TI settling guidance not confirmed).

Record: chosen Mode F start, Mode N start, method(s), plots, h estimate, in section 11 and in the board's cfg file (section 9). The calibrated start is **per board serial**; never copy it to another board.

### 8.2 Range-bias and RX-channel phase calibration (corner reflector)

Purpose: the board's RX feeds are designed equal-length (+/-0.05 mm, about +/-6 deg at 62.4 GHz) and TX1/TX3 equal, TX2 matched or recorded (SD 3.4), but the residual RX/TX phase and gain offsets and the range bias must be measured per board and entered into `compRangeBiasAndRxChanPhase`.

The measurement command and its syntax are TI SDK features (`measureRangeBiasAndRxChanPhase` in the mmWave SDK out-of-box demo) and are **not described in the project sources [U]**; whether the people-tracking image supports the measurement command is **[U]**. If it does not, flash the TI out-of-box demo for this step (same SOP procedure, section 7), measure, then re-flash the people-tracking image.

Procedure (do after CAL-1, with the CAL-1 start frequency in the profile; repeat for Mode N and Mode F if both are used, because the values depend on frequency [E]):
1. Same setup as 8.1 Method B: corner reflector on boresight (azimuth and elevation 0 deg, aligned with a laser or plumb to +/-1 deg [E]) at a measured distance **d = 1.50 m +/-0.01 m** [E], from the antenna plane (PCB L1 surface) to the reflector phase centre (apex) [E].
2. No other object inside +/-0.5 m of d in the beam [E] (search window).
3. Run the measurement command with target distance d and a search window of about +/-0.2 m [E] [U: syntax], with the radar running the calibrated profile and the 16 dB back-off.
4. The firmware prints a `compRangeBiasAndRxChanPhase` line: range bias (m) followed by 12 (re, im) pairs, one per virtual channel [U: format]. Record it in section 11 and paste it into the board's cfg.
5. Validate: re-run the radar with the new line; the reflector must read d +/- one range bin (Mode N 8.4 cm, Mode F 25.6 cm, CC C-13) and its azimuth/elevation 0 +/- 2 deg [E]. Move the reflector to +/-20 deg azimuth [E] at the same range and check the reported angle within +/-3 deg [E].
6. Plausibility: range bias magnitude less than 1 range bin [E]; the 12 phase values should show no channel with gain > 3 dB below the median [E] (a weak channel indicates a launch/feed or BGA joint defect; return to engineering).

---

## 9. Draft people-tracking .cfg guidance

Start from TI's Radar Toolbox 3D people-tracking cfg for the IWR6843 ISK (not the AOP cfg). The items below **must** differ; everything else stays at TI's value until engineering changes it. Command names are TI's; their syntax is **[U]** (not in the project sources) and must be checked against the Toolbox documentation of the flashed version.

| Item | Our value | Source | Status |
|---|---|---|---|
| `profileCfg` start frequency | Mode F: **per-board CAL-1 value** (nominal 61.38 GHz); Mode N: 60.75 GHz (up to 61.38 GHz by CAL-1) | CC C-13, C-11.3; section 8.1 | Mandatory |
| `profileCfg` full line, Mode F | `profileCfg 0 <CAL-1 start> 30.00 25.00 59.10 1052688 0 18.00 1 96 2950.00 2 1 36` | CC C-13 | Defined |
| `profileCfg` full line, Mode N | `profileCfg 0 <60.75..61.38> 30.00 13.00 47.00 1052688 0 54.71 1 96 2950.00 2 1 36` (ADC start 13 us [U]) | CC C-13, C-11.2 | Defined; 13 us [U] |
| TX back-off field (profileCfg field 6) | **1052688 = 0x101010 = 16 dB per TX**; never reduce without a measured EIRP (1 dB steps) | CC C-12 (REQ-018); 1 dB/LSB assumption [E/U] | Mandatory |
| Antenna geometry (TI `antGeometry0` / `antGeometry1` or equivalent) | Intended physical arrangement: RX1-RX4 at x = 0, 2.402, 4.804, 7.206 mm (lambda/2 at 62.4 GHz); TX1 and TX3 2 lambda apart (9.609 mm) in azimuth at the same elevation; TX2 midway (lambda from TX1), elevation +2.402 mm (lambda/2); ISK ordering, "matches TI antGeometry" [S] (SD 3.5, CD_002 position table). **The numeric antGeometry entries (virtual-element indices per TX/RX) are not given in the openems/ results or any circuit_design file: [U].** They must be derived from the as-built PCB layout (pcb-engineer, kicad/ not read in this task) and confirmed by the 8.2 angle validation. If the layout reproduces the ISK ordering exactly, TI's ISK values may apply [U] | SD 3.5 | **[U]** |
| Antenna phase rotation (TI `antPhaseRot` or equivalent) | Depends on the feed direction of each column on the as-built layout; not in the sources | - | **[U]** |
| `compRangeBiasAndRxChanPhase` | **Per-board** measured line from section 8.2; TI's EVM values must not be used | Section 8.2 | Mandatory, per board |
| `sensorPosition` | Installation height, azimuth tilt and elevation tilt of the actual mounting; not specified in the sources | - | **[U]** (set at installation) |
| Frame period / duty (`frameCfg`) | TI reference 55 ms frame (47 % duty) fails the 80 C derated Tj at 50 C ambient; above about 35 C ambient use a **110 ms frame (~24 % duty)** | CC C-14 (TH-1) | Mandatory above ~35 C ambient until TH-1 closes |
| Mode F detection/tracker parameters (CFAR, tracker gating) | Must be re-tuned for Mode F (18 MHz/us slope, 25.6 cm resolution, 24.6 m Rmax) | CC C-13 | Open [U] |
| 1-V LDO bypass / PA-LDO disable | Required by the hardware (all 1.0 V balls fed externally) | SD 3.4, FW-1 | `ldoBypassEnable = 3` in `mss_main.c` before `MMWave_open()` (source change, not cfg); check per HOLD 5 (CD_013) |

File naming [E]: `cfg/<board serial>_modeF.cfg`, `cfg/<board serial>_modeN.cfg`, each with a header comment giving the CAL-1 start, the 8.2 measurement date and the firmware version.

---

## 10. Thermal checks

Thermocouples (E9) fixed with Kapton tape; never on the antenna area. Room ambient first, then (if E10 available) 50 C ambient. Run the people-tracking cfg (section 9), Mode N, for **30 min** [E] or until temperatures change by < 1 C in 5 min [E].

| Check | Location | Prediction / limit | Pass | Source |
|---|---|---|---|---|
| TH-1 (U1 Tj) | U1 on-chip temperature sensor, read via the firmware/CLI [U: readout method not in sources] | At 50 C ambient: 47-48 % duty -> **Tj 89 C (predicted, JEDEC 2S2P, may be worse on this board)**; 24 % duty -> 77.9 C. Derated limit **80 C**; operating reference 105 C. Max power for 80 C = 1.35 W | Tj(50 C) <= 80 C at the duty used; if > 80 C, switch to the 110 ms frame and re-test. **ABORT if Tj >= 95 C** (throttle level, CC C-14 mitigation 4) | CC C-14, PS TH-1 |
| TH-1 at room ambient | Same | Tj - Ta at room should be about P x 22.3 C/W = 39 C at 1.75 W [E] | Record Tj - Ta; use it to extrapolate to 50 C [E] | CC C-14 |
| **Y1-T** | Thermocouple on the Y1 crystal case (or PCB copper within 1 mm of Y1) and one in free air 5 cm from the board for ambient | Y1 rated -10..+75 C: local rise near U1 must be **<= 25 C** (so <= 75 C at 50 C ambient). **If the rise exceeds about 20 C**, engineering must consider an extended-range (-40..+85 C) 8 pF part | Rise <= 25 C (FAIL); 20-25 C = PASS with flag | CC C-8.1 (Y1-T) |
| D1 | Thermocouple on the D1 SOD128 body | Tj 85 C predicted at the 1.48 A worst case, 50 C ambient, Rth(j-a) 60 C/W with ~6 cm2 cathode copper (Rth [U], PARTS-1). At typical current much lower | Case <= 85 C at 50 C ambient [E] | CC C-2.2, SD 3.1 |
| U2 (PMIC) | Thermocouple on U2 | 68 C typical, 93 C worst case at 50 C ambient (RthetaJA 34.6 C/W) | <= 93 C at 50 C ambient | CC C-2, C-2.2 |
| F1 | PTC body | Hold >= 2.0 A at 50 C required (estimate 2.2-2.4 A, [U] PARTS-1) | No trip during the run | CC C-2.2, C-4.11.4 e |
| Input power (PWR-2) | Bench supply V and I during the run | Designer model 0.84 A avg at 5 V (optimistic); typical estimate 0.55 A at 4.75 V. REQ-015 not verified | Record V x I; return to engineering (PS PWR-2) | CC C-2.1, PS PWR-2 |

---

## 11. Pass/fail record sheet

Board serial: ________ PCB rev: ____ Assembly lot: ________ Technician: ________ Date: ________
Instruments (model / cal due): supply ________ DMM ________ scope ________ VNA ________ Ambient: ____ C
Firmware image (name, version banner): ________________ UniFlash version: ________

| ID | Test | Criterion (source) | Measured | P/F |
|---|---|---|---|---|
| V1-V16 | Visual / assembly incl. U1 X-ray, D1/D3/polymer polarity, J3 | Section 2 | | |
| R1 | VIN_BARREL (TP13) to GND | > 100 k [E][U] | | |
| R2 | VIN_5V (TP2) | > 1 k [E][U] | | |
| R3 | VBUS_USB (TP1) | > 1 k [E][U] | | |
| R4 | VDD_3V3 (TP3) | > 500 ohm [E][U] | | |
| R5 | VDD_1V2 (TP4) | > 10 ohm [E][U] | | |
| R6/R7 | VB2_1V0 (TP5) / VDD_1V0_RF (TP6) | > 10 ohm, R6 = R7 within 1 ohm [E][U] | | |
| R8/R9 | VB3_1V8 (TP7) / VDD_1V8_RF (TP8) | > 10 ohm, R8 = R9 within 1 ohm [E][U] | | |
| R10/R11 | VDD_1V8_VCO / VDD_1V8_CLK (pads) | within 1 ohm of R9 [E][U] | | |
| R12-R14 | NRESET / PMIC_NINT / WARM_RESET | > 1 k [E][U] | | |
| R15 | Rail-to-rail | > 10 ohm [E][U] | | |
| R16 | Damper nodes to GND | < 1 ohm [E] | | |
| P3 | Idle input current at 5.00 V | < 0.55 A [E]; no CC > 100 ms | ____ A | |
| P6 | Idle temperatures U2/D1/F1/L3/L4/U1 | < 60 C [E] | | |
| P7 | 3 power cycles repeatable | Same behaviour | | |
| S1 | VIN_5V (TP2) | 4.29-4.95 V (SD 2) | | |
| S2 | VDD_3V3 (TP3) | 3.135-3.465 V (CC C-1) | | |
| S3 | VDD_1V2 (TP4) | 1.14-1.32 V (CC C-1) | | |
| S4 | VB2_1V0 (TP5) | 0.960-1.050 V [E] | | |
| S5 | VDD_1V0_RF (TP6) | 0.95-1.05 V (CC C-1) | | |
| S6 | VB3_1V8 (TP7) | 1.760-1.850 V [E] | | |
| S7 | VDD_1V8_RF (TP8) | 1.71-1.90 V (CC C-1) | | |
| S8 | VDD_1V8_VCO / CLK | 1.71-1.90 V (CC C-4.0.2) | | |
| S9 | NRESET high, PMIC_NINT high | > 1.57 V (CC C-10) | | |
| S-A | Sequence 1.8 -> 1.0 -> 3.3/1.2 V, delays 0/2/5/5 ms, NRESET 15-20 ms | SD 4, section 5.2 | | |
| S-B | VDD_1V0_RF and VB2_1V0 peak before NRESET (4.75/5.00/5.25 V) | <= 1.12 V (DD 2026-12-06, CC C-4.13.4) | | |
| S-B2 | Same, after NRESET | <= 1.05 V (DD 2026-12-06) | | |
| S-C | VDD_1V2 start-up peak | <= 1.32 V (CC C-1) | | |
| S-D | Idle ripple TP6 / TP8 (20 MHz BW) | record [U] | | |
| U-2 | No enumeration with J2 off (CD_014) | none | | |
| U-2a | CP2105 enumerates after J2 on, 2 COM ports | COM numbers: CLI ____ data ____ | | |
| U-6 | CLI answers `version` at 115200 | Banner | | |
| U-7 | Data port streams at 921600 after sensorStart | TLV data | | |
| F-5 | Image size | < 2.0 MB (CC C-9) | ____ MB | |
| F-6 | Flash with SOP 101 | Success | | |
| F-9 | Boot with SOP 001, `version` | Banner | | |
| H5 | FW-1 LDO bypass confirmed for the image | Engineering reference: ________ | | |
| PDN-5 | VDD_1V0_RF min at U1 balls (C34-C41 pad) at frame start, Mode N and Mode F, 20 MHz BW | >= 0.955 V (CC C-4.11.3 item 4; PS PDN-5) | N ____ F ____ | |
| PDN-1V2 | VDD_1V2 min at U1 (C68/C77 pad) during frames | >= 1.145 V (CC C-4.13.7 item 2) | | |
| SPUR | IF spectrum, corner reflector and empty scene: range-bin spurs at chirp-rate harmonics | record; none above noise [E] (CC C-4.11.4 c) | | |
| CAL-1A | Coupon VNA: -10 dB band; chosen Mode F start | inside 60.00-62.00 GHz (CC C-11.3) | ____ GHz | |
| CAL-1B | Corner-reflector sweep: chosen Mode F start; Mode N start | 60.00-62.00 / 60.75-61.38 GHz; A vs B within 0.15 GHz [E] | F ____ N ____ GHz | |
| CAL-2 | compRangeBiasAndRxChanPhase (paste line) | Section 8.2 | | |
| CAL-2V | Reflector range / angle after cal | d +/- 1 bin; 0 +/- 2 deg; +/-20 deg check +/- 3 deg [E] | | |
| TH-1 | U1 Tj at 50 C ambient (or extrapolated), frame period used | <= 80 C; abort >= 95 C (CC C-14) | ____ C @ ____ ms | |
| Y1-T | Y1 local rise above ambient | <= 25 C; flag > 20 C (CC C-8.1) | ____ C | |
| D1-T | D1 case at 50 C ambient | <= 85 C [E] (CC C-2.2) | | |
| U2-T | U2 at 50 C ambient | <= 93 C (CC C-2.2) | | |
| PWR-2 | Input V x I in operation | record (PS PWR-2) | ____ W | |

Overall result: PASS / FAIL / PASS WITH FLAGS. Signature: ________
Every FAIL and every [U]-criterion result goes back to the orchestrator with the record sheet and scope captures.

---

## 12. Open items this procedure depends on (from project_state.json and the sources)

- PDN-5 (first-board VDD_1V0_RF >= 0.955 V), CAL-1 and EM-7 (per-board start; worst-corner margin 1.6 dB), TH-1 (duty limit), PWR-2 (input power), PARTS-1 (F1 hold at 50 C, D1 Rth, J2 centre pin), U-11 (Far-mode 20 m field test, not part of this bring-up), PDN-9 (Buck2 inrush 96 % of the 80 % ILIM rule: watch S-A/S-B for a failed Buck2 start), Y1-T (CC C-8.1; not listed in project_state.json open_issues).
- [U] items needing documents before they become hard criteria: CP2105 port mapping and F14 ball (UART-1, CP-1), FW-1 LDO bypass in the image, antGeometry/antPhaseRot from the as-built layout, TI CLI syntax for measureRangeBiasAndRxChanPhase/compRangeBiasAndRxChanPhase/sensorPosition, KEMET T520 polarity marking, resistance-to-GND reference values, idle current.
