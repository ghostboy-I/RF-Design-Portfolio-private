# Schematic Design (netlist level) - 65GHz Radar

Project: `projects/65GHz Radar/` | Revision: **0.5-draft** | Task: **CD_019** (NRESET supervisor S1 adopted, section 3.10) (previous: CD_018, CD_017, CD_016, CD_015, CD_014, CD_013, CD_011, CD_009, CD_008, CD_007, CD_006, CD_005, CD_004, CD_003; rev 0.3: CD_002) | Agent: circuit-designer | Date: 2026-12-09

## Change log

| Rev | Task | Change | Reason (finding) |
|---|---|---|---|
| 0.5-draft | CD_019 | **Schematic change: NRESET supervisor variant S1 ADOPTED** (user decision 2026-12-09, design_decisions.md). U2 PGOOD (pin 16) moved off NRESET onto new net **PMIC_PGOOD**; NEW U6 TPS38A010122DSKRQ1 (SENSE1 = SUP_SENSE1 via R112 267 k / R113 100 k on VDD_3V3; SENSE2 = PMIC_PGOOD; RESET1/RESET2 on NRESET), C100 10 nF CTS1, C101 330 nF CTS2, C102/C103 33 nF CTR1/CTR2, C104 100 nF VDD, R110 10 k PGOOD pull-up, R111 0R to new net PGOOD_GPIO (U1 GPIO_0 ball H13), TP16. New nets PMIC_PGOOD, PGOOD_GPIO, SUP_SENSE1, SUP_CTS1, SUP_CTS2, SUP_CTR1, SUP_CTR2. S2 and S3 **superseded** (not fitted; R114, R115, U7, C105, C106 not used). Values identical to the CD_017/CD_018 S1 proposal that SIM_010 simulated (SUPV=1). Sections 2, 3.1, 4, 3.10 updated. Not simulation verified by this task; SIM_010 S1 results apply (simulation_handoff.md CD_019) | User decision S1, SIM_010 |
| 0.5-draft | CD_017 | **No adopted schematic change (proposal only).** PG-1 option (b), user decision: NRESET supervisor. Three variants designed for SIM_009 (section 3.10): S1 TPS38A010122DSKRQ1 (3V3 divider + PMIC PGOOD on SENSE2, CTS2 330 nF), S2 TPS38A010122DSKRQ1 (3V3 + 1V8 dividers), S3 TPS3808G33QDBVRQ1 (CT 6.8 nF C0G, optional G18 -> MR). Common net change on adoption: U2 PGOOD off NRESET onto new net PMIC_PGOOD (R110 10 k, R111 0R to U1 GPIO_0 ball H13, TP16). system_topology.net / gen_topology.py / component_selection.csv / kicad unchanged until a variant is chosen. pdn.cir: SUPV variant model + rail-fault hooks. RES_009 3V3 divider 274 k changed to 267 k (release margin). S3 G33 fails the -5 % release check (C-18.4) | SIM_008 F-1, RES_009, user decision PG-1 (b) |
| 0.5-draft | CD_016 | **No schematic change.** PG-1 (SIM_007 F-1) options evaluated (C-17): OTP cannot mask Buck2 from PGOOD (PG2_SEL 0x1 OTP, mask only by I2C); recommended: accept pending TI loop data / first-board test, with NRESET supervisor decoupling (C-17 b) prepared as fallback, **user decision required**. pdn.cir: PGOOD falling deglitch TDG 7 us added (SIM_007 F-2), model only | SIM_007 F-1/F-2 |
| 0.5-draft | CD_015 | **R101 47 k -> 39 k** (user-approved): U5 VBUS pin 8 max 3.27 V at VBUS 5.25 V with VDD = 0 (limit VDD+3.6 V = 3.6 V; was 3.50 V), 3.39 V at a 5.5 V non-compliant host; min 2.70 V at 4.40 V > 2.5 V detect. Orchestrator edit | CD14-Q1 |
| 0.5-draft | CD_014 | **CP-2 fix (user-approved): U5 CP2105 self-powered, internal regulator bypassed (DS Rev 1.2 Fig 9).** U5 VDD (pin 6) and REGIN (pin 7) moved to **VDD_3V3** (with VIO pin 5); **net VREG_CP deleted**; C80/C81 now VDD_3V3 decoupling at pin 6, C82 now VDD_3V3 at REGIN pin 7 (was on VBUS_USB); **R44 RST# pull-up VREG_CP -> VDD_3V3**. VBUS_USB now feeds only the R6 24 k / R101 47 k divider (U5_VBUS), TP1 and the ESD path. Consequence (accepted by the user): **USB does not enumerate while J2 is unpowered**. No refdes added/removed, no value change. **LC-1/LC-2 remote sense assessed (C-16): not adopted in the schematic**; pdn.cir sense variants added for SIM. Classification: CP-2 = minor (USB-UART only, no PDN/RF change; G3 delta re-review, G4 unaffected; G5 needs a schematic/PCB net update, kicad/ not touched). Remote sense = **significant if adopted** (see C-16 / handoff) | CP-2 (Table 3 VIO <= VDD), LC-1/LC-2 |
| 0.5-draft | CD_013 | **U5 CP2105 pin numbers added** (DS Rev 1.2 Table 7 via RES_007). **R6 1 k -> 24 k, NEW R101 47 k (U5_VBUS -> GND)**: VBUS sense divider per DS Fig 9 note 5 (C-15). VIO/RST unpowered-barrel behaviour defined (3.8). L3/L4: Isat corrected to 5.7 A (M1A = M11, RES_007); **IHLP1616ABERR47M11 approved cut-tape alternate**; L-1 margin corrected (C-3, C-3.1). FW-1: required `ldoBypassEnable = 3` recorded (3.4, 6). Classification: minor (USB sense node only, no PDN/RF change; G3 re-review of the delta only, G4 unaffected) | RES_007 CP-1, L-2, FW-1 |
| 0.4 | CD_011 | **BOM MPN adoption from RES_006, no electrical value/net/refdes change:** C68/C77/C90/C91 -> **Murata GRM185R61C475KE11D** (GRM188R61C475KAAJD NRND); C73/C76/C80/C82 -> **Murata GRM155Z71A105KE01D**; C4 -> **KEMET C0603C472KARACAUTO**; C30-C32/C50/C51 -> **Murata GRM21BZ70J226ME44L** (the CD_010 TDK codes do not exist); **Y1 = NDK CS14527-40M** (CL 8 pF, ESR 50 ohm max, 200 uW max, -10..+75 C). L3/L4 **kept** IHLP1616ABERR47M1A (C-3.1). DC-bias of C90/C91 (>= 3.0 uF at 1.8 V) still **open, not verified**. | RES_006 |
| 0.4 | CD_010 | **BOM MPN fixes only, no electrical value/net change:** C68/C77/C90/C91 GRM188R60J475KE19D / GRM188R61A475KE15D (obsolete) -> **Murata GRM188R61C475KAAJD** (4.7 uF X5R 0603, 16 V); C73/C76/C80/C82 -> **TDK C1005X7R1A105K050BB**; C4 -> **TDK C1608X7R2E472K080AA**; C30-C32/C50/C51 -> **TDK C2012X7R0J226M125AC**; GCM31CR71A226KE02 / GCM21BR71A106KE22 -> **...L** suffix; Y1 MPN still unresolved [U]; L3/L4/L5 kept with purchase route; alternates (not replacements) recorded in component_selection.csv. New codes not datasheet-verified (no web access): verify before order | RES_005 (user-authorised BOM fix) |
| 0.4 | CD_009 | **RX6 quarter-wave transformer 0.254 x 0.720 mm -> 0.380 mm wide x 0.800 mm long (~36 ohm)**, between the 0.232 mm wide 50 ohm microstrip and the patch-1 edge, centred on the column axis; width tolerance +/-20 um (fab note FAB-QWT). Nothing else in the antennas changes. Mode F chirp start: nominal 61.38 GHz, set per board by CAL-1 (mandatory). New PCB constraints LC-3 (R100 + layout <= 20 mohm, C79 ESR <= 25 mohm) and LC-4 (no further Buck2 capacitance) | EM_005 option 2 (user-approved 2026-12-06); SIM_005 Buck1 PM 47.9 deg corner and inrush 96 % finding |
| 0.4 | CD_008 | **NEW C79** (100 uF polymer, KEMET T520V107M006ATE015) + **R100** 10 mohm 1 % (Vishay WSL1206R0100FEA) in series, VDD_1V2 -> N_D79 -> GND next to C21. Buck1 total 131.4 uF nominal (> 100 uF, PDN-3 extended to Buck1). New layout constraint **LC-2** (C21 -> U1 1.2 V balls <= 1.0 mohm) | SIM_004 F-1 (KS 1 VDD_1V2 1.1352 V < 1.14 V); Buck1 behavioural PM 12.5 deg found in CD_008 (C-4.13.2) |
| 0.4 | CD_008 | **NEW C44** (100 uF polymer, same part) + **R99** 33 mohm (WSL1206R0330FEA), VDD_1V0_RF -> N_D44 -> GND (fifth damped bulk). **LC-1 limit 0.7 -> 0.5 mohm**. Buck2 total 736.4 uF nominal | SIM_004 F-2 (0.955 V aim, J4 0.95469 V) |
| 0.4 | CD_008 | No hardware change for the KS 1 start-up overshoot (no LP87524J slew/soft-start setting exists); PDN-S1 criterion revised against SWRS219F 7.1 abs max 1.4 V while U1 is in reset (C-4.13.4) | SIM_004 F-3 |
| 0.4 | CD_008 | Refdes: second C68/C69 set -> **C77/C78**; TP0a/b/c -> **TP0, TP14, TP15**. 3.1 updated to the CD_005 parts (J2 PJ-202AH 5.5/2.1 mm, D1 PMEG3050EP, F1 MF-MSMF300/6X-2) and C33 MPN; RQ-1 updated. R36, J4 and J3 placements are now design decisions DD-R36/DD-J4/DD-J3 | CD_006 findings |
| 0.4 | CD_007 | **NEW C42, C43** (100 uF polymer, KEMET T520V107M006ATE015) on VDD_1V0_RF; **NEW R95-R98** 33 mohm 1 % (Vishay WSL1206R0330FEA) in series with C42, C43, C33, C27 respectively (new nets N_D42, N_D43, N_D33, N_D27). C27/C33 no longer go directly to GND. Buck2 total 636.4 uF nominal | PDN-7 / SIM_003 F-4 (Zout 22.0 mohm > 16.7) and F-3 (KS 1 margin 0.3 mV) |
| 0.4 | CD_007 | **R93** MPN fixed: Vishay WSL1206R0150FEA (15 mohm, 1206; was TBD 0603). **R94 15 -> 10 mohm**, Vishay WSL1206R0100FEA | SIM_003 F-6 (Buck3 PM vs R94 + ESR) |
| 0.4 | CD_007 | **LC-1 limit 1.0 -> 0.7 mohm** (VB2_1V0 -> U1 VIN_13RF pins; was the layout target) | F-3 (KS 1 margin, +0.5 mV) |
| 0.4 | CD_007 | pdn.cir BUCK model: soft start timed from VIN > 2.75 V (VANA UVLO) instead of t = 0. No hardware change | SIM_003 F-5 (inrush 3.86 A was a model artifact, C-4.12.3) |
| 0.4 | CD_005 | **C28 + R93** (100 uF polymer + 15 mohm) R-C damper on VB2_1V0 and **C29 + R94** on VB3_1V8 added; Buck2 436.4 uF, Buck3 303.8 uF nominal | PDN-4 (behavioural PM), PDN-5 (+2.1 mV under KS 1) |
| 0.4 | CD_005 | **L5 = Coilcraft XGL4020-400MEC** (40 nH, 0.78 mohm max); **L6 = Bourns SRP4021HMT-R15M** (150 nH, 3.5 mohm max); C33/C27/C52, D1, F1, J2 MPNs from RES_004 | PDN-6, PARTS-1 |
| 0.4 | CD_005 | C27 shown as **fitted** (user 2026-12-03); LC-1 layout target 0.7 mohm (limit 1.0 mohm) | consistency; PDN-5 |
| 0.4 | CD_005 | Antennas: **RX feed back to the single-section QWT** (user-approved); TX keeps the 2-section feed; **all patch L +22 um**; Mode N fallback chirp adopted | EM-5, EM-4, EM-6 |
| 0.4 | CD_004 | **FW-2 removed** (user rejected the boot-time I2C VSET write): Buck2/Buck3 at OTP 1.000 / 1.800 V; **R45, R46 deleted** (U1 I2C not connected to the PMIC; J5 kept for bench access) | User decision 1 |
| 0.4 | CD_004 | **L5 DCR <= 1.0 mohm** (was 3.0); LC-1 PCB budget VB2_1V0 -> U1 **<= 1.0 mohm** (was 2.0); **C27** 100 uF polymer footprint added, **DNP** (option, +5.4 mV) | 1.0 V window without firmware (C-4.0.1) |
| 0.4 | CD_004 | **R92 deleted**; **L6 DCR <= 5 mohm** (was 10); **C52 100 uF polymer ESR 25-40 mohm restored** at VDD_1V8_RF; N18_L6 net merged into VDD_1V8_RF | 1.8 V / VCO / CLK window without firmware (C-4.0.2); Buck3 now 203.8 uF (PDN-3) |
| 0.4 | CD_004 | **Power input: 5 V >= 2 A barrel J2 only.** USB-C J1 = data/UART; VBUS feeds only U5 (bus-powered). **D2 deleted**; **D1** = single Schottky J2 -> VIN_OR, >= 5 A class; F1 hold >= 2 A; J2 >= 2.5 A | User decision 3 (PWR-1, PWR-2) |
| 0.4 | CD_004 | Antennas: **graded patch lengths** (EM_002) adopted; QWT replaced by **2-section feed transformers** (RX6, TX4); pending EM_003 | User decision 4 (ANT-1) |
| 0.4 | CD_003 | FB1 bead -> **L5** 33 nH (+/-20 %) power inductor, DCR <= 3.0 mohm max; PCB VB2_1V0 -> pins resistance budget <= 2 mohm (layout constraint LC-1) | F-1 (1.0 V window) |
| 0.4 | CD_003 | **C33** -> low-ESR polymer 100 uF, ESR <= 25 mohm max (was 40 mohm typ); C30-C32 kept; **C24, C26** second and third 22 uF local at Buck2 added | F-1, F-2 damping; 1.0 V ripple margin |
| 0.4 | CD_003 | Buck2 VSET **1.010 V** written by U1 over I2C at boot (FW-2); PMIC_SDA/SCL linked to U1 I2C through **R45/R46**; FB_B2 sense selectable: **R47** fitted (local, C22), **R48 DNP** (remote at VDD_1V0_RF) | F-1 (setpoint centring); remote sense evaluated, not adopted |
| 0.4 | CD_003 | FB2 bead -> **L6** 0.15 uH (DCR <= 10 mohm) + **R92** 15 mohm series damping resistor; **C25** second 22 uF local at Buck3; **C52 removed**; C57/C58 -> DNP; Buck3 VSET **1.820 V** (same I2C write) | F-5 (1.8 V ripple margin), PDN-3 (Buck3), 1.8 V droop after C52 removal |
| 0.4 | CD_003 | VCO/CLK sub-filter dampers **C90+R90**, **C91+R91** (4.7 uF + 0.68 ohm) | F-3 (+16.9 dB at 251 kHz) |
| 0.4 | CD_003 | **F1** -> PTC hold >= 2.0 A at 50 C (part TBD); adapter requirement **5 V >= 2 A**; J2 rating >= 2.5 A | PWR-1 (input up to 1.59 A worst case) |
| 0.4 | CD_003 | TX back-off **16 dB** per TX (was 14 dB), code 0x101010 = 1052688 | EM_001 G_TX,max up to 12.2 dBi (REQ-018) |
| 0.4 | CD_003 | Antenna series lines **75 um** (89 ohm), EM_001-tuned dimensions recorded, **all antenna geometry pending ANT-1** | EM_001 ANT-FAB-1 resolved; ANT-1 open |
| 0.3 | CD_002 | Initial IWR6843 + LP87524J design | - |

**CD_005 impact:** SIM_002 results are void wherever C28/C29, L5 40 nH or L6 3.5 mohm change them (all PDN scenarios: re-run as SIM_003). EM_003 results for RX6 (2-section feed) and every column at the old lengths are superseded (EM_004). Impact on downstream verification: every PDN result in `ltspice/` (SIM_001, rev 0.3) is invalid for rev 0.4. G3/G4 stay pending. Antenna results of EM_001 remain valid only for the geometry they simulated.
Architecture: PDN Architecture A (LP87524J-Q1 + filtered RF rails, 1.0 V LDO-bypass) + Antenna Architecture A (ISK-style 4 RX at lambda/2, 3 TX at lambda, TX2 offset lambda/2 in elevation; series-fed patch columns, 6-patch RX, 4-patch TX) on RO4835IND LoPro 4 mil.
Status: preliminary design. **Not simulation verified.** Rev 0.4 changes only the power delivery network, the TX back-off and the series-line width; everything else is the CD_002 content. The designer ran unrecorded LTspice sanity sweeps of the 1.0 V and 1.8 V sub-networks (component_calculations.md C-4.9); these are not verification.

Tags: **[V]** checked in a primary document opened in this task (source named). **[S]** secondary. **[E]** engineering estimate or calculation by this agent (see component_calculations.md). **[U]** unverified, must be confirmed before G5.

Primary sources opened in this task:
- SWRS219F, IWR6843/IWR6443 datasheet, Oct 2018, rev. Apr 2025 (ti.com/lit/ds/symlink/iwr6843.pdf): pin tables 6.2.1/6.2.2, ball map, Tables 7-1..7-5, 8-1, 7.4, 7.5, 7.11.
- SNVSAW2B, LP87524B/J/P-Q1 datasheet, Dec 2018 (ti.com/lit/ds/symlink/lp87524j-q1.pdf): pin functions, 6.4, 6.5, default-settings table, register defaults, Tables 53-55.
- Not available: CP2105 datasheet (download returned HTML), MX25R1635F datasheet, IWR6843ISK / xWR6843 EVM design files (Q-A4). Everything that depends on them is marked [U].

## 0. Source limitations and what was verified

1. **RF ball assignment: CONFIRMED [V]** against SWRS219F Section 6.2.2 "Signal Descriptions - Analog": TX1 = B4, TX2 = B6, TX3 = B8, RX1 = M2, RX2 = K2, RX3 = H2, RX4 = F2. This matches RES_002 (which read them from the pin diagram). The VSSA list in the same table gives the RF ground neighbours: TX row B has VSSA at B3, B5, B7, B9 and row A (A3, A5, A7, A9) and row C (C3..C9); RX column 2 has VSSA at E2, G2, J2, L2, N2 and columns 1/3 (E1, G1, J1, L1, N1 / E3, F3, G3, H3, J3, K3, L3, M3, N3). Each RF ball therefore sits in a G-S-G arrangement on a 0.65 mm grid, with 1.3 mm between adjacent RF balls.
2. The RF port impedance is **not stated** in SWRS219F. 50 ohm single-ended is assumed for the GCPW feed (TI ISK practice per RES_002 [S]). **Flag ANT-PORT [U]:** the antenna feed design, the S11 limit and the EIRP calculation all depend on this reference-plane assumption. It must be confirmed from the ISK design files or TI before G5.
3. Decoupling values at the IWR6843 balls are **engineering values [E]**, not copied from a TI design. SWRS219F gives no decoupling table. Compare with the ISK schematic before G5 (open item CD-Q1).
4. LP87524J-Q1 pins, switching frequency, enable mapping, start-up delays and PGOOD defaults are now **[V]** (SNVSAW2B). This replaces the [U] values used in CD_001.

## 1. Block diagram

```
J1 USB-C (data/UART only; VBUS -> R6/R101 divider -> U5 VBUS sense only, not to VIN_5V; U5 is self-powered from VDD_3V3, CD_014)
J2 5 V >= 2 A barrel --D1 Schottky--> VIN_OR --F1 PTC--> VIN_5V --(D3 TVS)
                                                          |
                                                          +--> U2 LP87524J-Q1 (VIN_B0..3, VANA)
                                                          |      Buck3 1.8 V (t=0 ms)   -> VB3_1V8 -> L6 -> VDD_1V8_RF (+C52 polymer) -> FB3 -> VDD_1V8_VCO (+C90/R90 damper)
                                                          |                                                     \-> FB4 -> VDD_1V8_CLK (+C91/R91 damper)
                                                          |      Buck2 1.0 V (t=2 ms; OTP 1.000 V, no firmware write) -> VB2_1V0 -> L5 -> VDD_1V0_RF (VIN_13RF1/2, VOUT_PA)
                                                          |      Buck0 3.3 V (t=5 ms)   -> VDD_3V3 (VIOIN, flash, CP2105 VDD/REGIN/VIO, pull-ups)
                                                          |      Buck1 1.2 V (t=5 ms)   -> VDD_1V2 (VDDIN, VIN_SRAM, VNWA)
                                                          |      PGOOD (open-drain, 11 ms debounce) -> PMIC_PGOOD -> U6 TPS38A SENSE2 (+ VDD_3V3 on SENSE1) -> NRESET (CD_019, S1)
J1 D+/D- -> D4 ESD -> U5 CP2105 -> UART_CLI (MSS_UARTA) / UART_DATA (MSS_UARTB TX) -> U1
U1 IWR6843ABGABL <-> U3 MX25R1635F (QSPI), Y1 40 MHz, J3 SOP jumpers, SW1 reset, J4 debug/JTAG, J5 PMIC I2C (bench only; U1 not connected to the PMIC, CD_004)
U1 TX1..3 / RX1..4 -> 50 ohm GCPW (L1, RO4835IND 4 mil) -> ANT_TX1..3 (4-patch), ANT_RX1..4 (6-patch)
Separate 60 GHz test coupons CPN1..CPN3 (not connected to U1)
```

## 2. Net list (named nets)

| Net | Nominal | Source | Loads / members |
|---|---|---|---|
| VBUS_USB | 5.0 V (host) | J1 VBUS (A4/A9/B4/B9) | R6 (to U5_VBUS; CD_014: no longer U5 REGIN), TP1, D4 ESD. **Not connected to VIN_5V (CD_004)** |
| VIN_BARREL | 4.75-5.25 V | J2 pin 1 (centre +) | D1 anode, TP13 |
| VIN_OR | 4.35-4.95 V | D1 cathode | F1.1, C1 |
| VIN_5V | 4.29-4.95 V (C-2.2) | F1.2 | D3, C2, C3, U2 VIN_B0..B3 (pins 9, 13, 22, 26), U2 VANA (pin 18), R10 (EN1), R11 (NRST), TP2 |
| GND | 0 V | J1 GND/shell (via R3/C4 for shell), J2 pin 2 | everything; one solid ground, no split (RF ground = L2 plane) |
| SW_B0, SW_B1, SW_B2, SW_B3 | switch nodes | U2 pins 10, 12, 25, 23 | L1, L2, L3, L4 |
| VDD_3V3 | 3.3 V | Buck0 (L1, FB_B0 pin 8 sensed at C20) | U1 VIOIN (R10, F15), U3 VCC, U5 VIO/VDD/REGIN (pins 5/6/7, C83/C80/C81/C82, CD_014), R44, pull-ups, D5 LED, J3/J4/J5 pin 1, TP3 |
| VDD_1V2 | 1.2 V | Buck1 (L2, FB_B1 pin 14 sensed at C21) | U1 VDDIN (H15, N11, P15, R6), VIN_SRAM (G15), VNWA (P14), C21, C68, C69, C77, C78, C79 (+ via N_D79/R100 to GND, CD_008), TP4 |
| VB2_1V0 | 1.000 V (OTP default; no firmware write, CD_004) | Buck2 (L3, FB_B2 pin 1 via R47 sensed at C22) | C22, C24, C26, C28 (+ via N_D28/R93 to GND, CD_005), L5 input, TP5 |
| VDD_1V0_RF | 1.0 V (0.95-1.05 V) | L5 | U1 VIN_13RF1 (G5, H5, J5), VIN_13RF2 (C2, D2), VOUT_PA (A2, B2); C30-C32, C34-C41; C33/C27/C42/C43/C44 (+ pins, each to GND via its 33 mohm damper, CD_007/CD_008); R48 (DNP); TP6 |
| VB3_1V8 | 1.800 V (OTP default; no firmware write, CD_004) | Buck3 (L4, FB_B3 pin 21 sensed at C23) | C23, C25, C29 (+ via N_D29/R94 to GND, CD_005), L6 input, TP7 |
| VDD_1V8_RF | 1.8 V (1.71-1.90 V) | L6 (R92 and net N18_L6 deleted, CD_004) | U1 VIN_18BB (K5, F5), VIOIN_18 (R9), VIOIN_18DIFF (D15), FB3, FB4; C50-C56, C59, C60 (C57/C58 DNP); **C52 100 uF polymer**; TP8 |
| VDD_1V8_VCO | 1.8 V | FB3 | U1 VIN_18VCO (B12), C61, C62, C90 (via R90) |
| VDD_1V8_CLK | 1.8 V | FB4 | U1 VIN_18CLK (B11), C63, C64, C91 (via R91) |
| VOUT_14APLL | ~1.4 V internal LDO | U1 A10 | C65 only [U value] |
| VOUT_14SYNTH | ~1.4 V internal LDO | U1 B13 | C66 only [U value] |
| VBGAP | bandgap out | U1 B10 | C67 only [U value]; no load |
| PMIC_EN | 5 V | R10 | U2 EN1 (pin 7) |
| PMIC_NRST | 5 V | R11 | U2 NRST (pin 20) |
| NRESET | 3.3 V logic, active low | R20 pull-up | U1 NRESET (R3), **U6 RESET1/RESET2 (pins 4/5, open-drain)**, SW1, C70, J4.5, TP9. CD_019: U2 PGOOD removed |
| PMIC_PGOOD (CD_019) | open-drain, 3.3 V | U2 PGOOD (pin 16) | R110 10 k pull-up to VDD_3V3, U6 SENSE2 (pin 3), R111 0R -> PGOOD_GPIO, TP16 |
| PGOOD_GPIO (CD_019) | 3.3 V logic | R111 | U1 GPIO_0 ball H13 (input, firmware disables internal pull-down) |
| SUP_SENSE1 / SUP_CTS1 / SUP_CTS2 / SUP_CTR1 / SUP_CTR2 (CD_019) | analog, <= 3.3 V | U6 pins 2 / 7 / 8 / 6 / 9 | R112-R113 divider; C100; C101; C102; C103 (each to GND) |
| PMIC_NINT | open-drain | U2 nINT (pin 19) | R14 pull-up, TP10 |
| PMIC_SDA, PMIC_SCL | 3.3 V I2C | U2 pins 6/5 | R12/R13 pull-ups, J5 only (bench). Not connected to U1 (R45/R46 deleted, CD_004) |
| FB_B2_S | sense | R47 / R48 common node | U2 FB_B2 (pin 1); R47 (fitted) to C22 Kelvin; R48 (DNP) to VDD_1V0_RF at the U1 VIN_13RF1 group |
| N_DVCO, N_DCLK | damper mid-nodes | | C90-R90, C91-R91 |
| N_D28, N_D29 (CD_005) | buck-node damper mid-nodes | | C28-R93, C29-R94 |
| N_D33, N_D27, N_D42, N_D43 (CD_007), N_D44 (CD_008) | VDD_1V0_RF bulk-damper mid-nodes | | C33-R97, C27-R98, C42-R95, C43-R96, C44-R99 |
| N_D79 (CD_008) | VDD_1V2 damper mid-node | | C79-R100 |
| WARM_RESET | open-drain IO | U1 N9 | R21 pull-up, TP11 |
| NERROR_OUT | open-drain | U1 N6 | R22 pull-up, D6 LED via R23 |
| NERROR_IN | input | U1 N7 | R24 pull-up (no external fault source) |
| SOP0 / SOP1 / SOP2 | 3.3 V | J3 | U1 N13 (SOP[0], shared with TDO), G13 (SOP[1]), P9 (SOP[2]); R25-R27 pull-downs |
| CLKP, CLKM | 40 MHz | Y1 | U1 B15, C15; C71, C72 |
| QSPI_CS_N, QSPI_CLK, QSPI_D0..D3 | 3.3 V | U1 P11, R12, R13, N12, R14, P12 | U3 via R30-R35 33 ohm; R36 CS pull-up |
| UART_CLI_TX | 3.3 V | U1 RS232_TX = MSS_UARTA_TX (N5) [V ball] | R40 0R -> U5 RXD_ECI pin 12 [V-mirror] |
| UART_CLI_RX | 3.3 V | U5 TXD_ECI pin 13 [V-mirror] | R41 0R -> U1 RS232_RX = MSS_UARTA_RX (N4) [V ball] |
| UART_DATA_TX | 3.3 V | U1 MSS_UARTB_TX, ball **F14** [U: ball chosen to match the TI mmWave SDK xWR68xx demo pinmux, recalled, not verified; allowed balls per SWRS219F are F14, H14, K13, N13, N5, P10, P7 [V]] | R42 0R -> U5 RXD_SCI pin 20 [V-mirror] |
| USB_DP, USB_DM | USB FS | J1 A6/B6, A7/B7 | D4, U5 D+ pin 3 / D- pin 4 |
| USB_CC1, USB_CC2 | | J1 A5/B5 | R1, R2 5.1k to GND (sink) |
| U5_VBUS | 3.31 V (VBUS 5.0 V); 2.70-3.27 V worst case (R101 39 k, CD_015); 0 V with USB detached | R6/R101 divider (CD_013; rechecked CD_014, C-15.1) | U5 VBUS pin 8 |
| U5_RST_N | = VDD_3V3 (open-drain POR) | U5 pin 9 | R44 10 k to VDD_3V3 (CD_014) |
| RF_TX1, RF_TX2, RF_TX3 | 60-64 GHz | U1 B4, B6, B8 | 50 ohm GCPW -> ANT_TX1/2/3 |
| RF_RX1, RF_RX2, RF_RX3, RF_RX4 | 60-64 GHz | ANT_RX1..4 | 50 ohm GCPW -> U1 M2, K2, H2, F2 |
| OSC_CLKOUT | 1.4 V swing | U1 A14 | TP12 (no load, debug only) |
| GPADC1..6 / ANATEST | analog | U1 P1, P2, P3, R2, C13, D14 | NC (no external connection) |

## 3. Component-by-component connections

### 3.1 Input, protection (sheet 1)

| Ref | Part | Connections | Notes |
|---|---|---|---|
| J1 | USB-C receptacle, USB 2.0, GCT USB4105-GF-A [U] | VBUS -> VBUS_USB; D+ (A6, B6) -> USB_DP; D- (A7, B7) -> USB_DM; CC1 (A5) -> USB_CC1; CC2 (B5) -> USB_CC2; GND -> GND; shell -> GND via R3 1 M // C4 4.7 nF | REQ-012/013. Sink-only. |
| J2 | DC barrel jack 5.5/2.1 mm, centre positive, THT right angle, **CUI Devices (Same Sky) PJ-202AH**, 5 A / 24 VDC (CD_005, RES_004; CD_008 text update) | pin 1 (centre) -> VIN_BARREL, pin 2 (sleeve) -> GND, pin 3 (sleeve switch) -> GND [U pin 3 function] | **Sole power input (CD_004).** Supply: 5 V +/-5 %, >= 2 A adapter, 5.5/2.1 mm plug. Worst-case input 1.48 A (C-2.2) = 30 % of 5 A. Centre-pin diameter 2.0 vs 2.1 mm conflicting in the listing [U] (PARTS-1 PDF check) |
| R1, R2 | 5.1 k 1 % 0402 | USB_CC1 -> GND, USB_CC2 -> GND | USB-C sink Rd (needed so a USB-C host enables VBUS for U5). The board draws only U5's current (about 20 mA [U]) from USB (CD_004). |
| D1 | **Nexperia PMEG3050EP,115**, Schottky 30 V / 5 A, SOD128, VF <= 0.36 V at 5 A (CD_005, RES_004) | VIN_BARREL (A) -> VIN_OR (K) | Reverse-polarity protection of J2. 1.48 A = 30 % of 5 A, 5.25 V = 18 % of 30 V; 0.58 W, Tj 85 C at Rth(j-a) <= 60 C/W, i.e. about 6 cm2 cathode copper (C-2.2, C-4.11.4 e). Rth(j-a)/Tj,max [U] (PARTS-1). **D2 deleted (CD_004)**: no OR-ing, USB does not power the board |
| F1 | **Bourns MF-MSMF300/6X-2**, PTC, hold 3.0 A at 23 C, 6 V, R1max 40 mohm, 1812 (CD_005, RES_004) | VIN_OR -> VIN_5V | Overcurrent. Hold at 50 C estimated 2.2-2.4 A vs 1.48 A worst (need >= 2.0 A) [U PDF check]; Vmax 6 V vs 5.25 V (PTC interrupt rating, PARTS-1) |
| D3 | TVS 5.0 V stand-off, Littelfuse SMF5.0A | VIN_5V (K) -> GND (A) | Surge/ESD on the input rail. |
| D4 | 2-ch ESD, TI TPD2E2U06DRLR | USB_DP, USB_DM, GND | Connector-facing data ESD. |
| C1 | 22 uF 10 V X7R 1206, Murata GCM31CR71A226KE02 | VIN_OR-GND | Bulk before the PTC. |
| C2, C3 | 22 uF 10 V X7R 1206, GCM31CR71A226KE02 | VIN_5V-GND, near U2 | The "at least 22 uF common capacitance on the system power rail" required by SNVSAW2B 8.2.1.2 [V]. |
| R3, C4 | 1 M 0402 / 4.7 nF 250 V 0603 (KEMET C0603C472KARACAUTO) | J1 shell -> GND | Shield bleed. |
| TP1, TP2, TP13 | Test points | VBUS_USB, VIN_5V, VIN_BARREL | TP13 added (CD_004) |

### 3.2 PMIC U2 LP87524JRNFRQ1 (sheet 2), pin numbers [V SNVSAW2B Pin Functions]

| Pin | Name | Net / component |
|---|---|---|
| 1 | FB_B2 | FB_B2_S: R47 0 ohm (fitted) Kelvin to C22 (before L5); R48 0 ohm **DNP** to VDD_1V0_RF (remote sense, only if TI confirms loop stability with L5 + C30-C41 inside the loop, see C-4.6) |
| 2 | EN3 | GND (internal pull-down, unused) |
| 3 | CLKIN | GND ("connect to ground if external clock is not used" [V]) |
| 4, 17, EP | AGND | GND |
| 5 | SCL | PMIC_SCL, R13 2.2 k to VDD_3V3, J5.3 |
| 6 | SDA | PMIC_SDA, R12 2.2 k to VDD_3V3, J5.4 |
| 7 | EN1 | PMIC_EN, R10 10 k to VIN_5V. All four bucks default to EN1 pin control (BUCKx_EN_PIN_SELECT = 0x0 [V]) |
| 8 | FB_B0 | VDD_3V3, Kelvin at C20 |
| 9 | VIN_B0 | VIN_5V; C10 10 uF + C14 100 nF at pin |
| 10 | SW_B0 | L1 |
| 11 | PGND_B01 | GND |
| 12 | SW_B1 | L2 |
| 13 | VIN_B1 | VIN_5V; C11 10 uF + C15 100 nF |
| 14 | FB_B1 | VDD_1V2, Kelvin at C21 |
| 15 | EN2 | GND |
| 16 | PGOOD | **PMIC_PGOOD** (CD_019; was NRESET) (open-drain, active-high when valid: PGOOD_OD = 1, PGOOD_POL = 0 [V defaults]) |
| 18 | VANA | VIN_5V (same node as VIN_Bx, as required [V]); C16 1 uF |
| 19 | nINT | PMIC_NINT, R14 10 k to VDD_3V3 |
| 20 | NRST | PMIC_NRST, R11 10 k to VIN_5V ("set high or shorted to VANA" [V]) |
| 21 | FB_B3 | VB3_1V8, Kelvin at C23 |
| 22 | VIN_B3 | VIN_5V; C12 10 uF + C17 100 nF |
| 23 | SW_B3 | L4 |
| 24 | PGND_B23 | GND |
| 25 | SW_B2 | L3 |
| 26 | VIN_B2 | VIN_5V; C13 10 uF + C18 100 nF (pin 26 inferred: last pin of the VQFN-26 list, description cut in the text extraction [U]) |

J-variant defaults [V SNVSAW2B]: Buck0 3.3 V/1.5 A, Buck1 1.2 V/1.5 A, Buck2 1.0 V/4 A ("RF, with ferrite filter"), Buck3 1.8 V/2.5 A; Buck2/Buck3 forced PWM (FPWM = 1), Buck0/Buck1 AUTO PFM/PWM; spread spectrum off; start-up delays after EN1: Buck3 0 ms, Buck2 2 ms, Buck0 5 ms, Buck1 5 ms; PGOOD monitors all four bucks (PGx_SEL = 0x1, voltage, window OV/UV) with 11 ms debounce (PGOOD_SET_DELAY = 1). fsw 4 MHz (3.6-4.4 MHz) for VOUT > 0.8 V.

| Ref | Value / MPN | Connection | Notes |
|---|---|---|---|
| L1, L2 | 0.47 uH, Murata DFE252012PD-R47M (TI Table 53) [V value in TI table; Isat 5.2 A, DCR 27 mohm max] | SW_B0 -> VDD_3V3; SW_B1 -> VDD_1V2 | Isat 5.2 A > ILIM_FWD max 3.0 A |
| L3, L4 | 0.47 uH, Vishay IHLP1616AB-1A series (TI Table 53; TI lists "6 A" = Irms, Isat 5.7 A per RES_007); ordering code IHLP1616ABERR47M1A; **approved alternate IHLP1616ABERR47M11** (cut tape, identical per RES_007; CD_013). DCR 19/21 mohm typ/max, Irms 6.0 A, **Isat 5.7 A** | SW_B2 -> VB2_1V0; SW_B3 -> VB3_1V8 | Normal op 2.22 A = 39 % of Isat. At ILIM_FWD max: Buck2 6.0 A = 105 % of Isat (fault only, soft saturation, L-1 minor), Buck3 5.4 A = 95 %. See C-3, C-3.1 |
| C10-C13 | 10 uF 10 V X7R 0805, Murata GCM21BR71A106KE22 (TI Table 54) | VIN_Bx-PGND | Required 10 uF per phase [V] |
| C14, C15, C17, C18 | 100 nF 16 V X7R 0402 | VIN_Bx-PGND | HF [E] |
| C16 | 1 uF 10 V X7R 0402 | VANA-AGND | [E] |
| C20, C21, C22, C23 | 22 uF 10 V X7R 1206, Murata GCM31CR71A226KE02 (TI Table 55) | VDD_3V3, VDD_1V2, VB2_1V0, VB3_1V8 to GND | One local COUT per phase [V requirement 22 uF] |
| C24, C26, C25 | 22 uF 10 V X7R 1206, GCM31CR71A226KE02 (rev 0.4) | C24, C26: VB2_1V0-PGND (next to C22); C25: VB3_1V8-PGND (next to C23) | Extra local COUT on the RF bucks: cuts the buck-node ripple (SIM_001 CAL_RIPPLE reproduced the SNVSAW2B 4 mVpp figure with 2 x 22 uF) |
| R47 / R48 | 0 ohm 0402 / 0 ohm 0402 DNP | FB_B2 sense select (see pin 1) | rev 0.4 |
| R45, R46 | **deleted (CD_004)** | | FW-2 rejected |
| R10, R11 | 10 k 0402 | EN1 / NRST -> VIN_5V | |
| R12, R13 | 2.2 k 0402 | SDA/SCL -> VDD_3V3 | |
| R14 | 10 k 0402 | nINT -> VDD_3V3 | |

### 3.3 Rail post-filters and decoupling at U1 (sheet 2, placed at U1)

| Ref | Value / MPN | Connection | Purpose |
|---|---|---|---|
| L5 (was FB1) | **CD_005: Coilcraft XGL4020-400MEC, 40 nH +/-20 %, DCR 0.78 mohm max, Isat 16.7 A (10 %), Irms 35 A** [V via RES_004 excerpt; PDF check pending] (CD_004 spec was 33 nH, DCR <= 1.0 mohm; no 33 nH part exists, SIM_002 section 3 passes with 40 nH) | VB2_1V0 -> VDD_1V0_RF | 1.0 V filter. A power inductor holds its inductance at 2 A DC (a ferrite bead does not), so the 4 MHz attenuation is predictable. |
| C30, C31, C32 | 22 uF 6.3 V X7R 0805, Murata GRM21BZ70J226ME44L (CD_011; DC-bias open) | VDD_1V0_RF-GND, at the VIN_13RF1/2 and VOUT_PA groups | Filter C (unchanged; removing C32 costs about 5 dB of 4 MHz attenuation, C-4.2) |
| C33 | 100 uF 6.3 V polymer tantalum, **KEMET T520V107M006ATE015** (ESR 15 mohm max [V listing via RES_004], 7343-20; alternate T520B107M006ATE015) (CD_005) | VDD_1V0_RF -> N_D33 (R97 to GND, CD_007), within 5 mm of the VIN_13RF1 group | Damping (C-4.4, C-4.12) |
| C27 | 100 uF 6.3 V polymer as C33, **FITTED** (user decision 2026-12-03) | VDD_1V0_RF -> N_D27 (CD_007; was to GND) next to C33 | +5.4 mV low-side margin (SIM_002 S10) |
| C42, C43 (CD_007) | 100 uF 6.3 V polymer, KEMET T520V107M006ATE015 (alt. T520B107M006ATE015) | VDD_1V0_RF -> N_D42 / N_D43, next to C27/C33 | Zout and KS 1 margin (C-4.12) |
| R97, R98, R95, R96 (CD_007) | 33 mohm 1 % 1206, Vishay WSL1206R0330FEA | N_D33, N_D27, N_D42, N_D43 -> GND (U1 RF ground plane, one via pair each) | Series damper of C33, C27, C42, C43; P < 5 mW each |
| C44 (CD_008) | 100 uF 6.3 V polymer, KEMET T520V107M006ATE015 (alt. T520B107M006ATE015) | VDD_1V0_RF -> N_D44, next to C42/C43 | KS 1 margin (C-4.13.3) |
| R99 (CD_008) | 33 mohm 1 % 1206, Vishay WSL1206R0330FEA | N_D44 -> GND (one via pair) | Series damper of C44; P < 15 mW bound |
| C79 (CD_008) | 100 uF 6.3 V polymer, KEMET T520V107M006ATE015 (alt. T520B107M006ATE015) | VDD_1V2 -> N_D79, within 5 mm of C21, return to the Buck1 PGND (PGND_B01) | Buck1 R-C damper and 1.2 V load-step margin (C-4.13.2) |
| R100 (CD_008) | 10 mohm 1 % 1206, Vishay WSL1206R0100FEA | N_D79 -> GND | Damper R (as R94); P < 5 mW bound |
| C28 (CD_005) | 100 uF 6.3 V polymer, ESR <= 15 mohm, KEMET T520V107M006ATE015 (alt. T520B107M006ATE015) | VB2_1V0 -> N_D28, within 5 mm of C22, return to the Buck2 PGND | Buck-node R-C damper (C-4.11.2) |
| R93 (CD_005) | 15 mohm 1 % 1206, **Vishay WSL1206R0150FEA** (CD_007; was TBD 0603) | N_D28 -> GND | Damper R; P < 1 mW |
| C29 (CD_005) | as C28 | VB3_1V8 -> N_D29, within 5 mm of C23 | Buck3 R-C damper |
| R94 (CD_005) | **10 mohm** 1 % 1206, **Vishay WSL1206R0100FEA** (CD_007; was 15 mohm) | N_D29 -> GND | Buck3 PM margin (C-4.12.4) |
| C34-C37 | 1 uF 6.3 V X7R 0402 | one each at G5/H5/J5 group, C2/D2 group, A2/B2 (VOUT_PA), spare | HF decoupling [E] |
| C38-C41 | 100 nF 10 V X7R 0201/0402 | as C34-C37 | HF decoupling [E] |
| L6 (was FB2) | **CD_005: Bourns SRP4021HMT-R15M, 150 nH +/-20 %, DCR 3.5 mohm max, Isat 22 A** [V Digi-Key via RES_004] | VB3_1V8 -> VDD_1V8_RF | 1.8 V filter |
| R92 | **deleted (CD_004)**; damping by C52 | | |
| C50, C51 | 22 uF 6.3 V X7R 0805, Murata GRM21BZ70J226ME44L | VDD_1V8_RF-GND | Filter C |
| C52 | **100 uF 6.3 V polymer, ESR 25-40 mohm (restored, CD_004)**; CD_005: KEMET T520B107M006ATE040 (40 mohm max) [V listing via RES_004] | VDD_1V8_RF-GND, within 5 mm of the K5/F5 group | 1.8 V filter damper (Z0 33 mohm); peaking +2.7 to +3.9 dB, VCO min +24.5 mV at 1.800 V (C-4.0.2) |
| C53-C56 | 1 uF 0402 X7R, one per 1.8 V ball group: K5, F5, R9, D15 | | [E] |
| C57, C58 | 1 uF 0402 **DNP** (footprints only; fitting them changes the antiresonance near fsw and must be re-simulated) | | |
| C59, C60 | 100 nF 0402 at K5 and F5 | | [E]. Rev 0.4: further 100 nF per ball are not fitted unless re-simulated |
| FB3, FB4 | Ferrite bead 0603, Murata BLM18PG221SN1D (220 ohm at 100 MHz) [U ratings] | VDD_1V8_RF -> VDD_1V8_VCO; VDD_1V8_RF -> VDD_1V8_CLK | VCO / CLK isolation |
| C61, C62 | 1 uF + 100 nF 0402 | VDD_1V8_VCO (B12) | |
| C90, R90 | 4.7 uF X5R 0603 Murata GRM185R61C475KE11D (16 V; must hold >= 3.0 uF at 1.8 V, DC-bias OPEN) + 0.68 ohm 1 % 0402 in series (C90 to VDD_1V8_VCO, R90 to GND, mid-node N_DVCO) | VDD_1V8_VCO | F-3 R-C damper (C-4.8) |
| C63, C64 | 1 uF + 100 nF 0402 | VDD_1V8_CLK (B11) | |
| C91, R91 | 4.7 uF + 0.68 ohm as C90/R90 (mid-node N_DCLK) | VDD_1V8_CLK | F-3 R-C damper |
| C65, C66 | 1 uF 0402 X7R [U value: from ISK design] | VOUT_14APLL (A10), VOUT_14SYNTH (B13) to GND | Internal LDO outputs; no external load |
| C67 | 1 uF 0402 X7R [U: confirm a capacitor is used on VBGAP in the TI reference] | VBGAP (B10)-GND | |
| C68, C69 | 4.7 uF 0603 (GRM185R61C475KE11D) + 100 nF 0402, set 1 near H15/G15 | VDD_1V2-GND | [E] |
| C77, C78 (CD_008 renumber; were the second C68/C69 set) | 4.7 uF 0603 (GRM185R61C475KE11D) + 100 nF 0402, set 2 near N11/P14/P15/R6 | VDD_1V2-GND | [E] |
| C73, C74 | 1 uF (GRM155Z71A105KE01D) + 100 nF 0402 at R10 and F15 | VDD_3V3-GND (VIOIN) | [E] |

**Rev 0.4 CD_008 PDN-3 status:** Buck2 = 636.4 + C44 100 = **736.4 uF nominal**; **Buck1 = 22 + 2 x 4.7 + C79 100 = 131.4 uF nominal (new deviation from the 100 uF COUT-TOTAL, SNVSAW2B 6.5)**; Buck3 303.8 uF. TI E2E (C-4.10.1) must quote all three.

**Rev 0.4 CD_007 PDN-3 status:** Buck2 = CD_005 436.4 uF + C42 + C43 (2 x 100) = **636.4 uF nominal**; Buck3 unchanged 303.8 uF. Still a deviation from the SNVSAW2B 100 uF/phase figure; TI E2E (C-4.10.1) must now quote 636 uF.

**Rev 0.4 CD_005 PDN-3 status:** Buck2 3 x 22 + C28 100 + 3 x 22 + 2 x 100 + 4.4 = **436.4 uF nominal**; Buck3 2 x 22 + C29 100 + 2 x 22 + 100 + 4.2 + 2 x 5.8 = **303.8 uF nominal**. Both are deviations from the 100 uF/phase figure; TI E2E (C-4.10.1, now asking for the maximum and ILIM) still required. Capacitance-neutral fallback: C-4.11.2 J30. **Rev 0.4 CD_004 PDN-3 status:** Buck2 236.4 uF nominal (accepted by the user pending TI E2E, C-4.10.1); C27 option would make it 336.4 uF. **Buck3 2 x 22 + 2 x 22 + 100 + 4.2 + 2 x 5.8 = 203.8 uF nominal (new deviation, needs approval)**. Text below is CD_003. **Rev 0.4 PDN-3 status (C-4.7):** Buck2 phase 3 x 22 + 3 x 22 + 100 + 4.4 = **236.4 uF nominal (about 218 uF effective) - deviation remains and grows by 44 uF**; the sub-100 uF alternatives fail F-1 by 20 mV or more in the designer's sweeps, so F-1 and the 100 uF limit cannot both be met with the [E] 1.4 A chirp step. Buck3 phase 2 x 22 + 2 x 22 + 4.2 + 2 x 5.8 = **103.8 uF nominal, about 80 uF effective**: inside the limit if SNVSAW2B means effective capacitance [U], 4 % over if nominal. Closing PDN-3 needs TI data (C-4.10). Rev 0.3 text kept for reference: Total capacitance on the Buck2 phase (local + behind FB1): 22 + 66 + 100 + 4.4 = 192 uF nominal. **Deviation PDN-3:** SNVSAW2B 6.5 gives 100 uF maximum total output capacitance per phase (local and POL). The extra capacitance sits behind the ferrite (not on the regulated node), but at low frequency it is still visible to the buck loop and at start-up. Within the 100 uF limit the closed-form 4 MHz attenuation is about -40 dB, which is short of the conservative 41 dB need (see C-4). Simulation and an LP87524 SIMPLIS/TI check must confirm stability and soft-start before G5. The same applies to Buck3 (22 + 44 + 100 + 6.6 = 173 uF).

### 3.4 Radar U1 IWR6843ABGABL (FCBGA ABL0161, 10.4 x 10.4 mm, 0.65 mm) (sheet 3), balls [V SWRS219F 6.2]

| Signal | Balls | Net |
|---|---|---|
| VDDIN | H15, N11, P15, R6 | VDD_1V2 |
| VIN_SRAM | G15 | VDD_1V2 |
| VNWA | P14 | VDD_1V2 |
| VIN_13RF1 | G5, H5, J5 | VDD_1V0_RF (1-V internal LDO bypass mode, 0.95-1.05 V [V]) |
| VIN_13RF2 | C2, D2 | VDD_1V0_RF (may be shorted to RF1 [V]) |
| VOUT_PA | A2, B2 | VDD_1V0_RF ("when PA LDO is bypassed and disabled, the 1-V supply should be fed on this pin" [V]). Firmware must select LDO-bypass + PA-LDO-disable: `ldoBypassEnable = 3` (FW-1, CD_013). |
| VIN_18BB | K5, F5 | VDD_1V8_RF |
| VIOIN_18 | R9 | VDD_1V8_RF |
| VIOIN_18DIFF | D15 | VDD_1V8_RF (LVDS unused, rail still supplied) |
| VIN_18VCO | B12 | VDD_1V8_VCO |
| VIN_18CLK | B11 | VDD_1V8_CLK |
| VIOIN | R10, F15 | VDD_3V3 (3.3 V IO mode) |
| VPP | L13 | **No connect** ("NC during normal operation" [V 7.5.1]) |
| VOUT_14APLL / VOUT_14SYNTH / VBGAP | A10 / B13 / B10 | decoupling only |
| VSS | L5, L6, L8, L10, K7-K11, J6-J8, J10, H7, H9, H11, G6-G8, G10, F9, F11, E5, E6, E8, E10, E11, R15 | GND |
| VSSA | A1, A3, A5, A7, A9, A13, A15, B1, B3, B5, B7, B9, B14, C1, C3-C9, C14, E1-E3, F3, G1-G3, H3, J1-J3, K3, L1-L3, M3, N1-N3, R1 | GND (via-in-pad / microvias to L2 at every RF-adjacent VSSA ball) |
| TX1 / TX2 / TX3 | B4 / B6 / B8 | RF_TX1 / RF_TX2 / RF_TX3 |
| RX1 / RX2 / RX3 / RX4 | M2 / K2 / H2 / F2 | RF_RX1 / RF_RX2 / RF_RX3 / RF_RX4 |
| CLKP / CLKM | B15 / C15 | Y1 |
| OSC_CLKOUT | A14 | TP12 |
| NRESET | R3 | NRESET |
| WARM_RESET | N9 | WARM_RESET, R21 10 k pull-up |
| NERROR_OUT / NERROR_IN | N6 / N7 | R22 10 k pull-up + D6 via R23 / R24 10 k pull-up |
| SOP[0] (= TDO) / SOP[1] / SOP[2] | N13 / G13 / P9 | SOP0 / SOP1 / SOP2 |
| QSPI_CS_N, QSPI_CLK, QSPI[0..3] | P11, R12, R13, N12, R14, P12 | via R30-R35 to U3 |
| RS232_TX / RS232_RX (MSS_UARTA) | N5 / N4 | UART_CLI_TX / UART_CLI_RX |
| MSS_UARTB_TX | F14 [U, see net list] | UART_DATA_TX |
| TCK / TMS / TDI / TDO | P10 / N10 / R11 / N13 | J4 (TDO shares SOP0) |
| I2C_SCL / I2C_SDA (MSS I2C master) | not used (CD_004) | NC |
| LVDS, SPI, CAN, other GPIO | per SWRS219F | NC (default pull states per Table 6-1) |

**RF launch:** each RF ball is fanned out on L1 as 50 ohm GCPW (W = 0.218 mm, gap 0.100 mm, h = 0.102 mm RO4835IND, L2 ground, via fence pitch <= 0.3 mm [E]) to its antenna. Copy the ISK BGA-to-GCPW transition geometry when available (RES_002 s.7, TI guidance [S]). Required routing: RX1-RX4 equal electrical length within +/-0.05 mm (about +/-6 deg at 62.4 GHz) [E]; TX1 and TX3 equal length; TX2 length matched to TX1 or the difference recorded for calibration.

### 3.5 Antennas (sheet 4, PCB-defined "components", L1 copper on RO4835IND)

**CD_009 (EM_005, user-approved 2026-12-06) - CURRENT antenna dimensions; supersedes the RX feed row of the CD_005 table below.** C-11.3.
| Item | RX6 column (ANT_RX1..RX4, all four identical, and CPN1) | TX4 column (ANT_TX1..TX3) |
|---|---|---|
| Patch L, feed end first | 1.269 / 1.257 / 1.244 / 1.232 / 1.219 / 1.207 mm (unchanged) | 1.252 / 1.239 / 1.227 / 1.214 mm (unchanged) |
| Patch W | 1.605 mm | 1.605 mm |
| Series line | ws 0.059 / ls 1.357 mm | ws 0.059 / ls 1.357 mm |
| Feed: 50 ohm GCPW (0.218/0.100) -> 50 ohm microstrip (W 0.232 mm, l 0.15 mm) -> transformer -> patch-1 edge | **single-section QWT W 0.380 mm x l 0.800 mm (~36 ohm, HJ estimate calibrated to EM-0), centred on the column axis; was 0.254 x 0.720** | 2-section unchanged: S1 0.292 x 1.154 mm, S2 0.085 x 1.376 mm |
| Fab tolerance (FAB-QWT) | QWT width +/-20 um (costs up to 1.7 dB F_ADC at the limit); length +/-20 um (<= 0.2 dB) | as fab standard |
| Column y-position | patch 1 moves +0.080 mm away from the feed vs CD_005 (QWT 0.080 mm longer); feed reference plane unchanged | unchanged (+1.80 mm) |
| Chirp | Mode N: 60.75 GHz start (CAL-1 up to 61.38); **Mode F: nominal start 61.38 GHz, calibrated per board (CAL-1, mandatory, REQ-001a)** | common RX+TX window at nominal h 60.96-61.70 GHz |
EM_005 (openEMS 0.37, x2.0 mesh, h 0.102): RX F_ADC -14.79 dB at 61.55 GHz start, N_ADC -8.61 dB, F_ramp -10.88 dB, squint +0..+3 deg, G(62.0) 13.54 dBi. Simulation result only; not hardware verified.

**CD_005 (EM-4/EM-5/EM-6) - RX feed row superseded by CD_009 above; other rows still valid.** C-11.2.
| Item | RX6 column | TX4 column |
|---|---|---|
| Patch L, feed end first (+22 um fine-mesh correction) | **1.269 / 1.257 / 1.244 / 1.232 / 1.219 / 1.207 mm** | **1.252 / 1.239 / 1.227 / 1.214 mm** |
| Patch W | 1.605 mm | 1.605 mm |
| Series line | ws 0.059 / ls 1.357 mm (as simulated; FAB-2) | same (ls trim -40/-80 um is an EM_004 option for squint) |
| Feed: 50 ohm GCPW (0.218/0.100) -> 0.15 mm 50 ohm MSL -> ... -> patch 1 | **single-section QWT W 0.254 x l 0.720 mm** (user-approved revert; retune range W 0.234-0.274, l 0.700-0.745) | **2-section kept: S1 0.292 x 1.154 mm, S2 0.085 x 1.376 mm** (retune range S1 l 1.054-1.254, S2 W 0.075-0.095) |
| Column y-position | QWT position (CD_004 +0.98 mm feed extension removed) | +1.80 mm (as CD_004) |
| Chirp | Mode N fallback: 60.75 GHz start, ADC start 13 us, ramp 47 us (start may move up to 61.38 GHz by CAL-1); Mode F centred, re-centred per board (CAL-1) | |
| TX back-off | 16 dB (code 1052688), valid up to G_TX,max 12.8 dBi (C-12 CD_005) | |
Do not lay out the antennas from this table until EM_004 has run.

**CD_004 (ANT-1, user decision 4) - superseded by CD_005 above; kept for traceability.** Dimensions are nominal-mesh values (C-11.1).
| Item | RX6 column | TX4 column |
|---|---|---|
| Patch L, feed end first | 1.247 / 1.235 / 1.222 / 1.210 / 1.197 / 1.185 mm | 1.230 / 1.217 / 1.205 / 1.192 mm |
| Patch W | 1.605 mm | 1.605 mm |
| Series line | as EM_002 (ws 0.059, ls 1.357 mm); 75 um / ls 1.347 mm variant to be confirmed in EM_003-c | same |
| Feed (replaces QWT): 50 ohm GCPW (0.218/0.100) -> 0.15 mm 50 ohm MSL -> section 1 -> section 2 -> patch 1 | S1 **0.086 x 1.379 mm** (85 ohm); S2 **0.304 x 0.319 mm** (42 ohm) | S1 **0.292 x 1.154 mm** (43 ohm); S2 **0.085 x 1.376 mm** (86 ohm) |
| Expected S11 (circuit model) B_N worst / B_F worst | -6.1 / -12.1 dB | -5.1 / -11.1 dB |
Column y-positions move by +0.98 mm (RX) and +1.80 mm (TX) for the longer feeds. Fallback if EM_003 fails: QWT kept, Mode N chirp trimmed (C-11.1).

**CD_003 status (kept for traceability):**

**Rev 0.4 status:** the antenna element, column length and chirp bandwidth are under review by another task (ANT-1). Rev 0.4 only records the EM_001-tuned dimensions and the 75 um series line. Do not lay out the antennas from this table until ANT-1 is closed.

| Item | CD_002 closed form | **Rev 0.4 (EM_001 tuned, nominal mesh) - pending ANT-1** | Source |
|---|---|---|---|
| Patch W | 1.605 mm | 1.605 mm | EM_001 |
| Patch L, RX column | 1.252 mm | 1.214 mm (about 1.217 to centre on B_F; mesh-corrected estimate about 1.23 mm [E]) +0.005 mm for the 75 um line | EM_001 em_results.md lines 82, 112, 138 |
| Patch L, TX column | 1.252 mm | 1.214 mm (about 1.211 to centre on B_F) +0.005 mm for the 75 um line | EM_001 |
| Series interconnect | 100 ohm, W 0.059 mm, 1.515 mm | **W 0.075 mm (89 ohm), length 1.347 mm** (RX6 simulated; TX4 assumed the same, not simulated) | EM_001 ANT-FAB-1 |
| Element pitch | 2.767 mm | about 2.56-2.57 mm (L + ls = 1.219 + 1.347; follows the tuned values) | derived |
| RX / TX QWT | 0.254 x 0.72 / 0.182 x 0.73 mm | unchanged | EM_001 |
| Feed GCPW | 0.218 / 0.100 mm | unchanged (EM-0 50.2-50.3 ohm) | EM_001 |

Coordinates: x = azimuth, y = elevation, origin at the RX1 column centre. The table below is the CD_002 description (closed-form values), kept for array geometry; element dimensions are superseded by the table above.

| Ref | Description | Feed net | Position |
|---|---|---|---|
| ANT_RX1..RX4 | 6-patch series-fed column, uniform, patch W 1.605 x L 1.252 mm, 100 ohm interconnect (W 0.059 mm, 1.515 mm), element pitch 2.767 mm, column length ~15.1 mm, open end; input fed through a quarter-wave section from the 50 ohm GCPW (CD_002 value 47 ohm 0.254 x 0.72 mm; **current: 0.380 x 0.800 mm, CD_009 table above**) | RF_RX1..4 | x = 0, 2.402, 4.804, 7.206 mm (lambda/2 at 62.4 GHz) |
| ANT_TX1, ANT_TX3 | 4-patch series-fed column, same patch, 58 ohm quarter-wave section (W 0.182 mm), length ~9.6 mm | RF_TX1, RF_TX3 | TX1 and TX3 placed in azimuth 2 lambda apart (9.609 mm), same elevation, beside the RX group (ISK ordering, matches TI antGeometry) [S] |
| ANT_TX2 | as TX1 | RF_TX2 | azimuth midway (lambda from TX1), elevation offset +2.402 mm (lambda/2) |

Order and spacing follow the TI ISK virtual layout (RES_002 2.1): 8 contiguous lambda/2 azimuth virtual elements from TX1/TX3 x RX1-4, plus 4 shifted by lambda/2 in elevation from TX2. Keep-out: no components, solder mask or silkscreen over the antenna area and 1 lambda (4.8 mm) around it [S, TI guidance]. Polarisation: vertical (E-field along the column, y).

### 3.6 60 GHz test coupons (sheet 4, separate breakaway area, no connection to U1)

| Ref | Structure | Launch |
|---|---|---|
| CPN1 | One RX column (identical copy of ANT_RX1 including the quarter-wave section and a GCPW feed of the same length as RF_RX1) | Port 1: GSG probe pad, 250 um pitch [E], or end-launch footprint for a 1.85 mm (V) connector [U part] |
| CPN2 | 50 ohm GCPW thru line, length L_T = 2 x launch + 10 mm | Port 1 and 2: same launch as CPN1 |
| CPN3 | 50 ohm GCPW thru line, length L_T + 10 mm (second length for line loss/phase extraction and launch de-embedding, multiline/2x-thru) | Ports as CPN2 |

Use: VNA S11 of CPN1 de-embedded with CPN2/CPN3 (REQ-001a measurement, U-13). The coupons sit in the same panel and stack-up as the antenna, inside the same RF copper/finish area.

### 3.7 Flash U3 Macronix MX25R1635FZUIL0 (8-USON 2 x 3 mm) [U pin numbers and suffix]

CS# <- QSPI_CS_N (R36 10 k pull-up to VDD_3V3), SCLK <- QSPI_CLK, SIO0..SIO3 <-> QSPI_D0..D3 (WP#/SIO2, HOLD#/RESET#/SIO3), VCC = VDD_3V3 with C75 100 nF + C76 1 uF, GND and pad to GND. Series resistors R30-R35 33 ohm at U1 [E]. Image fit: see C-9.
**Design decision DD-R36 (CD_008, was a netlist assumption in CD_006):** R36 connects to **QSPI_CS_N_F, the flash side of R30** (between R30 and U3 CS#). Reason: CS# must be held high while U1 is in reset or its QSPI pins are high-impedance/undefined during the supply ramp (SWRS219F 6.2 Signal Descriptions note: "The GPIO state during the power supply ramp is not ensured" [V]); on the flash side the pull-up acts directly on U3 and is not divided by R30 (33 ohm vs 10 k: < 0.4 % either way, so electrically equivalent; the flash side is chosen so the pull-up stays effective if R30 is removed for flash isolation/external programming).

### 3.8 USB-UART U5 Silicon Labs CP2105-F01-GMR (QFN-24 4 x 4) [pins V-mirror: DS Rev 1.2 Table 7 / Figure 2, via RES_007] (CD_013)

| Pin | Name | Net | Note |
|---|---|---|---|
| 1 | SUSPEND_SCI# | NC | may be left open |
| 2 | GND | GND | |
| 3 | D+ | USB_DP | via D4 ESD |
| 4 | D- | USB_DM | via D4 ESD |
| 5 | VIO | VDD_3V3 | C83 100 nF |
| 6 | VDD | VDD_3V3 | CD_014: regulator bypassed (DS Fig 9), VDD = 3.3 V supply input; C80 1 uF + C81 100 nF |
| 7 | REGIN | VDD_3V3 | CD_014: tied to VDD per DS Fig 9 (self-powered); C82 1 uF at the pin |
| 8 | VBUS | U5_VBUS | R6 24 k from VBUS_USB, R101 39 k to GND (CD_013; 39 k CD_015) |
| 9 | RST# | U5_RST_N | R44 10 k to VDD_3V3 (= VDD = VIO, CD_014; DS note 2: pull-up not required; kept) |
| 10, 11 | CTS_ECI, RTS_ECI | NC | |
| 12 | RXD_ECI | UART_CLI_TX_U5 | <- R40 <- U1 N5 |
| 13 | TXD_ECI | UART_CLI_RX_U5 | -> R41 -> U1 N4 |
| 14, 15 | GPIO.1_ECI, GPIO.0_ECI | NC | |
| 16 | NC / VPP | NC | leave open (VPP only for ROM programming, 4.7 uF) |
| 17 | SUSPEND_ECI# | NC | |
| 18, 19 | CTS_SCI, RTS_SCI | NC | |
| 20 | RXD_SCI | UART_DATA_TX_U5 | <- R42 <- U1 F14 |
| 21 | TXD_SCI | NC | data port is U1 -> host only |
| 22, 23, 24 | GPIO.2/1/0_SCI | NC | |
| EP | GND (optional) | GND | 2 x 2 paste array 1.10 mm on 1.30 mm pitch (DS Table 9) |

CLI = ECI (Linux cp210x interface 0, udev `...-if00-port0`), data = SCI (interface 1, `-if01-port0`; SCI fixed baud list includes 921600). Linux port order [E]: identify by interface, not ttyUSB number.

**CD_014 power configuration (CP-2 closed): self-powered, regulator bypassed, DS Rev 1.2 Figure 9.** VIO = VDD = REGIN = VDD_3V3 (Buck0), so VIO <= VDD (DS Table 3) holds in every state: both are 0 V with J2 off and both are 3.3 V with J2 on. USB VBUS only drives the R6/R101 divider into the VBUS sense pin. Divider recheck (C-15.1): VDD = 3.3 V: U5_VBUS 2.89-3.50 V vs detection 2.5 V min and abs max 5.8 V (VDD >= 3.0 V); VDD = 0 V (J2 off, USB attached): 3.27-3.50 V at VBUS 5.0-5.25 V vs VDD + 3.6 V = 3.6 V, **margin 0.10 V (3 %)**, inside the abs max but thin (CD14-Q1); at a non-compliant 5.5 V host it reaches 3.67 V (exceeds). USB host D+/D- with U5 unpowered: the host only drives after a D+ pull-up is seen, so no drive into the unpowered pins [E]. State table:
| J2 | USB | U5 | Result |
|---|---|---|---|
| off | attached | VDD = VIO = 0, VBUS pin 3.3 V | **no enumeration (accepted, user 2026-12-06)**; no back-power path through VIO (U1 also unpowered) |
| on | off | VDD = VIO = 3.3 V, VBUS pin 0 V | U5 idle (VBUS low = detached); UART pins powered, no host |
| on | attached | VDD = VIO = 3.3 V, VBUS 3.3 V | enumerates (two COM ports) after Buck0 is up (5 ms) and the U5 POR |
| on -> off | attached | ports disappear when VDD_3V3 collapses | host sees a disconnect; re-enumerates on the next J2 power-up |

(Superseded by CD_014, kept for traceability:) **VBUS divider decision (CD_013, C-15): fitted, R6 24 k / R101 47 k.** On this board REGIN = VBUS_USB, so VDD (VREG_CP) is powered whenever USB is present, independent of the barrel jack; the VBUS abs max is then 5.8 V (VDD >= 3.0 V) and a direct 5.25 V VBUS would have 0.55 V margin. During the regulator start-up (VDD < 3.0 V, up to 1 ms ramp) and in any back-feed case the limit is VDD + 3.6 V, which a direct 5 V violates when VDD ~ 0. With the divider U5_VBUS <= 3.50 V worst case (5.25 V, 1 % tolerances), below VDD + 3.6 V even at VDD = 0 V, and >= 2.89 V at VBUS 4.40 V, above the 2.5 V detection threshold. Cost one 0402 resistor; dissipation 0.39 mW total.

(Superseded by CD_014:) **Barrel jack unpowered, USB attached (CD_013 decision):** U5 is fully powered from USB (REGIN, VDD, RST released by its own POR) and enumerates as two COM ports; VDD_3V3 = 0 so VIO = 0 V and the UART pins are inactive (U1 is also unpowered). Abs-max check: U5 UART pins are limited to VIO + 3.6 V = 3.6 V at VIO = 0, and U1's unpowered TX outputs sit at 0 V, so no violation. VIO stays on VDD_3V3 (not VREG_CP) on purpose: feeding VIO from VREG_CP would drive U5 TXD high into an unpowered U1 (back-powering U1 IO). RST# stays pulled to VREG_CP (follows U5 VDD, not the barrel). Consequence for the user: the COM ports exist but are silent until the barrel supply is on; after power-up the host reopens nothing (ports stay enumerated). **Opposite case (barrel on, USB off):** VDD = 0, VIO = 3.3 V. VIO above VDD is outside the operating range (VIO 1.8 V to VDD) and the datasheet table read in RES_007 does not state whether this back-powers VDD through VIO; flag CP-2 [U]: confirm against DS Table 1 / Silicon Labs AN (human check); fallback = DNP R40-R42 when using an external adapter without USB, or accept (TI EVMs use the same arrangement [S]).
Note: VIO from VDD_3V3 leaves the CP2105 UART pins unpowered until Buck0 is up (5 ms), which avoids back-powering U1 through its IO. R40-R42 (0 ohm) allow disconnection for an external UART adapter at J4.
**Design decision DD-J4 (CD_008, was a netlist assumption in CD_006):** J4 pins 3/4/6 (UART_CLI_TX, UART_CLI_RX, UART_DATA_TX) connect on the **U1 side of R40-R42** (nets UART_CLI_TX, UART_CLI_RX, UART_DATA_TX; the U5 side nets are UART_CLI_TX_U5, UART_CLI_RX_U5, UART_DATA_TX_U5). Reason: with R40-R42 removed, an external 3.3 V UART adapter on J4 talks to U1 with U5 fully disconnected (no contention with U5 TXD); with R40-R42 fitted, J4 is a probe point on the live U1 UART.

### 3.9 Clock, reset, boot, indicators, headers

| Ref | Part | Connection |
|---|---|---|
| Y1 | 40.000 MHz crystal, 3.2 x 2.5 mm, CL 8 pF, ESR <= 50 ohm, total tolerance well inside +/-200 ppm, drive >= 200 uW; **NDK CS14527-40M** (CD_011/RES_006, spec STD-CSR-1: CL 8 pF, ESR 50 ohm max, drive 200 uW max, -10..+75 C; = NX3225SA-40.000M-STD-CSR-1) | pin 1 CLKP, pin 3 CLKM, pins 2/4 GND |
| C71, C72 | 12 pF C0G 50 V 0402 (Murata GRM1555C1H120JA01D) | CLKP-GND, CLKM-GND (C-8) |
| R20 | 10 k 0402 | VDD_3V3 -> NRESET |
| C70 | 100 nF X7R 0402 | NRESET-GND |
| SW1 | Tactile switch C&K PTS810SJM250SMTRLFS | NRESET-GND |
| J3 | 2 x 3 header 2.54 mm + jumpers | **Design decision DD-J3 (CD_008):** odd pins 1/3/5 = VDD_3V3; pin 2 -> N_SOP0_J -> R37 -> SOP0, pin 4 -> N_SOP1_J -> R38 -> SOP1, pin 6 -> N_SOP2_J -> R39 -> SOP2. Jumper 1-2 = SOP0, 3-4 = SOP1, 5-6 = SOP2 (each jumper across a row pair, one supply column), so a fitted jumper pulls its SOP high through 1 k and a missing jumper leaves the 10 k pull-down |
| R25-R27 | 10 k 0402 | SOP0/1/2 -> GND |
| J4 | 2 x 5 header 2.54 mm | 1 VDD_3V3, 2 GND, 3 UART_CLI_TX, 4 UART_CLI_RX, 5 NRESET, 6 UART_DATA_TX, 7 TCK, 8 TMS, 9 TDI, 10 TDO/SOP0 |
| J5 | 1 x 4 header 2.54 mm | 1 VDD_3V3, 2 GND, 3 PMIC_SCL, 4 PMIC_SDA (PMIC bring-up/VSET trim, see PDN-2) |
| D5, R28 | Green LED 0603 + 1 k | VDD_3V3 power-on |
| D6, R23 | Red LED 0603 + 1 k | VDD_3V3 -> NERROR_OUT (open-drain sinks when a fault is reported) |
| TP1-TP12 | Test points (Keystone 5015) | VBUS_USB, VIN_5V, VDD_3V3, VDD_1V2, VB2_1V0, VDD_1V0_RF, VB3_1V8, VDD_1V8_RF, NRESET, PMIC_NINT, WARM_RESET, OSC_CLKOUT; GND test points **TP0, TP14, TP15** (CD_008 renumber of TP0a/b/c); TP13 VIN_BARREL |

Boot modes [V SWRS219F Table 8-1]: Functional (SOP2,1,0 = 0,0,1): jumper SOP0 only. Flashing (1,0,1): SOP2 + SOP0. Debug (0,1,1): SOP1 + SOP0. SOP thresholds (3.3 V mode): VIL 0.65 V max, VIH 1.57 V min [V]. With a jumper fitted: 3.3 x 10k/11k = 3.0 V (high); without: 0 V via 10 k. SOP0 is also TDO and SOP2 is also PMIC_CLKOUT, both outputs after boot: the 1 k series resistor limits the current if U1 drives low against a fitted jumper (3.3 mA).

## 4. Power sequencing and reset

1. VIN_5V rises; VANA > UVLO; NRST high via R11 -> POR, OTP read (I2C ready after 1.2 ms [V]).
2. EN1 high via R10 -> Buck3 1.8 V starts at 0 ms, Buck2 1.0 V at 2 ms, Buck0 3.3 V and Buck1 1.2 V at 5 ms [V default delays]. Soft start 200 us to 0.35 V, then 3.8 mV/us slew (3.23-4.4 mV/us) [V]: 3.3 V reaches regulation about 0.2 + 0.77 = 1.0 ms after its start, i.e. near 6 ms.
3. PGOOD (open-drain, all four bucks monitored, window -40 mV/+50 mV typ) goes valid only after the 11 ms debounce (10-13 ms) [V], so no earlier than about 11 ms after the last regulator entered its window: PGOOD valid about 16-19 ms after EN1 [E]. **CD_019 (S1):** NRESET is released by U6 when both SENSE1 (3V3 > release 2.89-3.10 V) and SENSE2 (PMIC_PGOOD high) are good, after tCTR 24.6-57.8 ms: about 41-77 ms after EN1 (C-18.6; SIM_010 S9-2 Ktyp 50.50 ms). This meets "all external rails stable before reset is de-asserted" [V SWRS219F 7.12.1]. SWRS219F gives no required rail order.
4. NRESET rises with R20 x C70: threshold 1.57 V reached 0.65 ms after U6 releases RESET1/RESET2 (C-10).
5. Boot: QSPI read starts 8 ms after NRESET release with the crystal [V Fig 7-3].
6. SOP: static jumpers, so setup and hold are met by construction.
6a. **CD_008:** under the KS 1 slow-loop bound VDD_1V0_RF peaks at 1.050-1.054 V at the end of Buck2's ramp (about 2.5 ms after EN1), about 15 ms before NRESET release; U1 is in reset and VDDIN/VIOIN are not yet up. SWRS219F 7.1 abs max (1-V LDO bypass) 1.4 V; 7.4 recommended 0.95-1.05 V applies in operation; 7.12.1 requires stable rails before reset de-assertion. Criterion: <= 1.12 V (80 % of abs max) before NRESET, 0.95-1.05 V after (C-4.13.4). The LP87524J slew (3.8 mV/us) and soft start are fixed (SNVSAW2B 6.5, 7.3.4.2); no setting exists to change them.
7. Power-down / faults (CD_019, S1): PGOOD (deglitch 4-10 us [V]) pulls PMIC_PGOOD low; U6 asserts NRESET only if PMIC_PGOOD stays low longer than tCTS2 24.7-61.4 ms (burst-onset PGOOD dips of <= 13.06 ms are ignored, PG-1 closed). VDD_3V3 below 2.84-3.04 V for > 0.75-1.88 ms (tCTS1) asserts directly; VDD_3V3 < 2.7 V (U6 UVLO) asserts at once. Firmware constraint: frame period >= 19.2 ms with at most one burst onset per 19.2 ms (C-18.5). Former text (CD_016): PGOOD pulled NRESET low directly.
7a. **Deleted in CD_004 (FW-2 rejected by the user). Both rails stay at their OTP defaults 1.000 / 1.800 V; no firmware action sets any rail.** Former text, for traceability: **Rev 0.4 (FW-2):** after boot and before the RF front end is powered (before the first mmWave power-on API call), U1 firmware writes Buck2 VSET = 1.010 V and Buck3 VSET = 1.820 V over I2C (2 codes above the 1.000 V / 1.800 V OTP defaults; 5 mV steps for Buck2 [V SNVSAW2B, via CD_002]; Buck3 step size at 1.8 V [U]: confirm 1.820 V is a valid code, otherwise use the nearest code >= 1.815 V). The output slews at 3.8 mV/us, so the step takes about 3 us. PGOOD's Buck2 window follows the VSET register [U: confirm in SNVSAW2B]. Until the write, the rail runs at 1.000 V with U1's RF section off, which is within its window. If the write fails, the 1.0 V low corners miss 0.95 V by up to 2 mV and the VCO/CLK low corners miss 1.71 V by up to 9 mV in the designer sweep (C-4.5, C-4.9): degraded mode, firmware must treat a failed write as a fault. Register values are volatile (reload from OTP at every power-up) [U: confirm].
8. VPP: left unconnected (never powered).

## 5. Stack-up (input for the PCB engineer, candidate) [E]

6 layers recommended (>= 4 required): L1 RF + components (RO4835IND LoPro 0.102 mm core, 1/2 oz LoPro foil, immersion silver), L2 solid GND (RF reference), then FR-4: L3 signals (BGA escape), L4 power (VDD planes), L5 GND, L6 signals/bottom. Reason for 6 rather than 4: escape of a 161-ball 0.65 mm BGA with RF on L1 and an unbroken L2 [E]; the PCB engineer decides. Microvias L1-L2 at the BGA (via-in-pad, filled and capped) [U fab]. Thickness tolerance +/-0.7 mil on the RF core [V RES_002] feeds the tolerance sweeps.

## 6. Open items from this sheet

- CD-Q1: Decoupling values at U1 are [E]; compare with the IWR6843ISK schematic.
- ANT-PORT: RF port impedance and reference plane [U] (50 ohm assumed).
- PDN-2 / F-1 (rev 0.4 CD_004): L5 (DCR <= 1 mohm) + PCB <= 1 mohm + low-ESR C33 at OTP 1.000 V (C-4.0.1); low-side margin +1.2 mV in the designer sweep (CD4-1, MAJOR); C27 option. Designer sanity sweep only; formal re-simulation required (simulation_handoff.md).
- PDN-3: Buck2 192 uF nominal remains a deviation; Buck3 103.8 uF nominal / ~80 uF effective (see 3.3, C-4.7). Needs TI data (C-4.10).
- FW-2: closed by removal (CD_004).
- RQ-2: LP87524B/P OTP default table (C-4.0).
- RQ-1 (updated CD_008): **parts selected in CD_005 (RES_004)**: L5 Coilcraft XGL4020-400MEC (40 nH, 0.78 mohm max), L6 Bourns SRP4021HMT-R15M, C33/C27/C28/C29/C42/C43 KEMET T520V107M006ATE015, C52 KEMET T520B107M006ATE040, D1 Nexperia PMEG3050EP,115, F1 Bourns MF-MSMF300/6X-2, J2 CUI PJ-202AH (5.5/2.1 mm). Remaining: human datasheet PDF checks (PARTS-1: F1 hold at 50 C and 6 V continuous, D1 Rth(j-a), J2 centre pin 2.0 vs 2.1 mm, L5 Isat definition, WSL1206 rating) (the CD_008 additions C44/C79/R99/R100 reuse existing line items).
- LC-1 (layout): VB2_1V0 -> U1 VIN_13RF path resistance <= 1.0 mohm (CD_004) (plane, not trace); keep L3/L4 and their switch nodes >= 5 mm from L5/L6 and the filter capacitors; C24/C25 placed with the shortest PGND loop.
- PWR-1: 5 V >= 2 A barrel only; USB data only (CD_004). PWR-2 closed by design (D1 Tj 85 C), pending the D1 datasheet.
- ANT-1: graded columns + 2-section feeds (3.5); EM_003 verification pending; chirp fallback in C-11.1; TX back-off 16 dB (C-12) assumes G_TX,max 12.2 dBi.
- **CD_005 open items:** PDN-5 (KS 1 still 1.5 mV short, disposition in C-4.11.3, needs a decision); PDN-3 (Buck2 436 / Buck3 304 uF, TI E2E); ILIM vs inrush 1.8-2.1 A (C-4.10.1); EM-4/EM-6 pending EM_004; TX squint design-target change (C-11.2) needs orchestrator acceptance; chirp-synchronous line check on the first board (C-4.11.4 c); PARTS-1 human PDF checks; R93/R94 MPN [U].
- LC-1 (CD_005): VB2_1V0 -> U1 VIN_13RF path target **0.7 mohm** (limit 1.0 mohm); C28/R93 and C29/R94 next to C22/C23 with a short PGND return.
- **LC-1 (CD_008): limit tightened to 0.5 mohm** (VB2_1V0 -> U1 VIN_13RF plane). **LC-2 (CD_008, new): C21 -> U1 VDDIN/VIN_SRAM/VNWA balls <= 1.0 mohm** (FB_B1 senses at C21; -1 mV per mohm under KS 1). C44-R99 and C79-R100 loops <= 5 mohm each. **PDN-8 (CD_008):** Buck2 736.4 uF, Buck1 131.4 uF (PDN-3), inrush hand worst no-load 74 % / 42 % of ILIM_FWD min (C-4.13); start-up overshoot criterion revised (C-4.13.4), first-board checks C-4.13.7. Buck1 FPWM is 0 (AUTO) in the J OTP: PFM-to-PWM transition at the 1.2 V load step is not modelled (risk, first board).
- **LC-1 (CD_007): limit tightened to 0.7 mohm** (VB2_1V0 -> U1 VIN_13RF, plane). Damper loops (C28-R93, C29-R94, C27/C33/C42/C43-R95..R98) add <= 5 mohm of copper/via resistance each (C-4.12.4). **PDN-7 (CD_007):** Buck2 636.4 uF nominal (PDN-3 grows; TI E2E still open); inrush 2.44 A model / 3.0 A hand worst vs ILIM_FWD min 4.7 A (C-4.12.3).
- FW-1: Firmware must configure 1-V LDO bypass and PA-LDO disable (SWRS219F Table 7-3 note 2 points to the DFP Interface Control document [V]). **CD_013 (RES_007): required setting `rlRfLdoBypassCfg_t.ldoBypassEnable = 3` (bit0 RF LDO bypass, bit1 PA LDO input disable), `supplyMonIrDrop = 1`, `ioSupplyIndicator = 0`, sent with `rlRfSetLdoBypassConfig()` in `MmwDemo_openSensor()` before `MMWave_open()`.** It is a source/image setting, not a CLI command; it must be checked in the image's `mss_main.c` before any `sensorStart` (bring-up HOLD 5). The shipped people-tracking default is unconfirmed (older lab reportedly 0 = not bypassed: running that image would feed 1.0 V into an LDO configured for ~1.3 V input, an RF performance and possibly reliability risk). Bit semantics rest on TI E2E quotes [U].
- UART-1: MSS_UARTB_TX ball F14 and CP2105 port mapping [U].
- CP-1: **closed CD_013** (pins from DS Rev 1.2 via mirror, REGIN 3.0-5.25 V, VBUS divider fitted). CP-2: **closed CD_014** (DS Table 3 VIO <= VDD confirmed violated by the CD_013 configuration; fixed by the Fig 9 self-powered configuration, net-check PASS). CD14-Q1: VBUS-pin margin at VDD = 0 is 0.10 V (C-15.1).
- **LC-1/LC-2 sense options (CD_014, C-16; schematic unchanged, decision pending SIM):** as-laid PCB_001 copper LC-1 0.578 mohm (> 0.5 limit), LC-2 1.7 mohm (> 1.0 limit). Options for SIM_006: (a) remote sense, Buck2 FB_B2 via R48 to a Kelvin tap at U1 VIN_13RF1 and/or Buck1 FB_B1 to a Kelvin tap at the U1 VDDIN balls (would need a new local/remote 0R pair R102/R103 on FB_B1, refdes reserved, not added); (b) local sense with inner layer L3 at 2 oz (plane R halved: 0.289 / 0.85 mohm). If (a) is adopted: sense trace = dedicated, routed as a pair with a parallel GND reference on a quiet layer, away from SW_Bx/VIN_Bx/PGND and I2C (SNVSAW2B 10.1 item 4); there is no ground-sense pin, so U1-to-U2 ground offset is not corrected.
- **Layout constraints added in CD_009 (for the PCB engineer):**
  - **FAB-QWT:** RX6 QWT 0.380 x 0.800 mm, centred on the column, between the 0.232 mm 50 ohm microstrip and the patch-1 edge, in all four RX columns and in CPN1. Fab note: width tolerance +/-20 um or better (after etch compensation); request etch compensation from the fab for L1.
  - **LC-3 (SIM_005, Buck1 PM corner 47.9 deg):** R100 (10 mohm) plus the copper/via resistance of the C79-R100 damper loop (VDD_1V2 -> C79 -> N_D79 -> R100 -> GND) **<= 20 mohm total**, i.e. <= 10 mohm of layout; **C79 ESR <= 25 mohm** (T520V107M006ATE015 is 15 mohm max; no substitution with a higher-ESR part).
  - **LC-4 (SIM_005, inrush 96 % of the 80 % ILIM_FWD rule):** **no further capacitance on Buck2** (VB2_1V0 / VDD_1V0_RF) beyond the 736.4 uF nominal; no extra DNP-fitted bulk or 'pin option' parts (C27B/C27C footprints, if reserved, stay DNP and require a new inrush check before fitting).

## 7. Whole-system topology files (CD_006, rev 0.4, representation only)

No design value changed in CD_006. Generated by `circuit_design/gen_topology.py` from sections 1-5 of this file, `component_selection.csv` and `pdn.cir`:
- `circuit_design/system_topology.net`: single whole-board netlist grouped by sheet (input/protection, PMIC, rail filters, U1, antennas/coupons, flash, USB-UART, clock/reset/boot/headers), one line per component, plus a net index. Pins marked `:UNVERIFIED` are [U] here or have no pin number in the source. Footprints are candidates only.
- `circuit_design/system_topology.svg` / `.png` (= `system_topology_p1`): whole-board topology. `system_topology_p2.svg` / `.png`: power tree and decoupling by rail.
- Net-check (run `python3 gen_topology.py`): every net has >= 2 connections apart from the coupon launch ports, no refdes is duplicated, and the refdes sets in the CSV and the netlist match (CD_008: no aliases; result in the CD_008 handoff).
- CD_008: the former netlist-only assumptions for R36, J4 and J3 are now design decisions DD-R36 (3.7), DD-J4 (3.8) and DD-J3 (3.9). Remaining netlist assumptions: U3 uses the standard 8-pin SPI-NOR pinout [U]; U5 pins are named by function [U].
- CD_008: duplicate refdes removed: second C68/C69 set -> **C77/C78**; TP0a/b/c -> **TP0, TP14, TP15** (CSV, this file, gen_topology.py, pdn.cir XC68/XC77). No aliases remain in the net-check.

## 3.10 NRESET supervisor (PG-1 option b): **S1 ADOPTED (CD_019, 2026-12-09)**; S2/S3 SUPERSEDED
**CD_019 status:** variant **S1** (3.10.1 + 3.10.2) is the implemented schematic and is in component_selection.csv and system_topology.net. User decision 2026-12-09 (design_decisions.md), evidence SIM_010 (ltspice/simulation_results_sim010.md). Values unchanged from the CD_017 proposal. S2 (3.10.3) and S3 (3.10.4) are **superseded, not fitted, kept for traceability only**. Firmware: PGOOD_GPIO (H13) is input, internal pull-down disabled; frame period >= 19.2 ms, one burst onset per 19.2 ms max (C-18.5).

CD_017 status text (historical): proposal for simulation and comparison. The adopted schematic (sections 1-9, CSV, system_topology.net) still has U2 PGOOD on NRESET. Calculations: component_calculations.md **C-18**. Model: pdn.cir `SUPV`. Not simulation verified.

### 3.10.1 Common net change (APPLIED in CD_019)
| Net | Before (CD_016) | After |
|---|---|---|
| NRESET | R20 10 k pull-up, U1 NRESET (R3), **U2 PGOOD pin 16**, SW1, C70, J4.5, TP9 | R20, U1 R3, SW1, C70, J4.5, TP9 **+ supervisor RESET output(s)**; U2 PGOOD removed |
| **PMIC_PGOOD** (new) | - | U2 PGOOD pin 16 (open-drain, OTP), **R110** 10 k 1 % to VDD_3V3, **R111** 0 ohm to net PGOOD_GPIO, **TP16**; S1 only: U6 SENSE2 (pin 3) |
| **PGOOD_GPIO** (new) | - | R111, U1 **GPIO_0 ball H13** (pin-mux mode 0 = GPIO_13, input, firmware disables the internal pull-down; reset state: output disabled + pull-down [V SWRS219F Table 6-1]). Ball is free (section 3.4: "other GPIO NC"); VIH 2.25 V / VIL 0.62 V; pulled up from VDD_3V3 = VIOIN rail, so the non-fail-safe ball never sees voltage above VIOIN. R111 lets the GPIO be isolated if its pull-down disturbs SENSE2 |
SW1 stays on NRESET (no programmed delay after a button press; release follows R20 x C70 = 0.65 ms). J4.5 (debugger reset) unchanged. Supervisor outputs and SW1 are open-drain/wired-AND. NERROR_IN is not used for PGOOD (optional firmware path only, RES_009 section 2).

### 3.10.2 Variant S1 - TPS38A010122DSKRQ1, SENSE1 = 3V3, SENSE2 = PMIC_PGOOD - **ADOPTED (CD_019)**
| Ref | Value / MPN | Pins / nets |
|---|---|---|
| U6 | TI **TPS38A010122DSKRQ1** (WSON-10 2.5 x 2.5, AEC-Q100 G1) | 1 VDD = VDD_3V3; 2 SENSE1 = SUP_SENSE1; 3 SENSE2 = **PMIC_PGOOD**; 4 RESET1 = NRESET; 5 RESET2 = NRESET; 6 CTR1/MR = SUP_CTR1; 7 CTS1 = SUP_CTS1; 8 CTS2 = SUP_CTS2; 9 CTR2/MR = SUP_CTR2; 10 GND; pad NC (may be grounded) [V pin-out RES_009 / SNVSBI8E Table 6-1]. **CD_019: exposed pad tied to GND** (allowed; thermal/mechanical) |
| R112 | 267 k 1 % 0402 (Yageo RC0402FR-07267KL [U verify]) | VDD_3V3 - SUP_SENSE1 |
| R113 | 100 k 1 % 0402 (RC0402FR-07100KL [U verify]) | SUP_SENSE1 - GND |
| C100 | CTS1 10 nF X7R 50 V 0402 (Murata GCM155R71H103KA55D [U verify]) | SUP_CTS1 - GND |
| C101 | CTS2 **330 nF X7R 25 V 0603** AEC-Q200 (Murata GCM188R71E334KA57D [U verify]) | SUP_CTS2 - GND |
| C102, C103 | CTR1, CTR2 33 nF X7R 50 V 0402 (Murata GCM155R71H333KA55D [U verify]) | SUP_CTR1 - GND, SUP_CTR2 - GND |
| C104 | 100 nF X7R 0402 (as C70 part) | VDD_3V3 - GND at U6 pin 1 |
| R110, R111, TP16 | common (3.10.1) | |

### 3.10.3 Variant S2 - SUPERSEDED (CD_019, not fitted) - TPS38A010122DSKRQ1, SENSE1 = 3V3, SENSE2 = VDD_1V8_RF
As S1 except: SENSE2 (pin 3) = **SUP_SENSE2**; **R114** 100 k 1 % 0402 VDD_1V8_RF - SUP_SENSE2 (Kelvin at U1 VIN_18BB side of L6, C50); **R115** 100 k 1 % 0402 SUP_SENSE2 - GND; **C101 = 10 nF** X7R (same part as C100). PMIC_PGOOD goes to R110/R111/TP16 and U1 GPIO only (status; no hardware reset for 1.0/1.2 V faults).

### 3.10.4 Variant S3 - SUPERSEDED (CD_019, not fitted) - TPS3808G33QDBVRQ1 (+ optional TPS3808G18QDBVRQ1)
| Ref | Value / MPN | Pins / nets |
|---|---|---|
| U6 | TI **TPS3808G33QDBVRQ1** (SOT-23-6) | 1 RESET = NRESET; 2 GND; 3 MR = SUP_MR (internal 90 k pull-up; NC if U7 not fitted); 4 CT = SUP_CT; 5 SENSE = VDD_3V3; 6 VDD = VDD_3V3 [V SBVS085J section 6] |
| C102 | CT **6.8 nF C0G 50 V 5 % 0402** (Murata GCM1555C1H682JA16D [U verify]) | SUP_CT - GND |
| C100 | 1 nF C0G 0402 (GCM1555C1H102JA16D [U verify]), SENSE bypass per SBVS085J 8.3.2 | VDD_3V3 at U6 pin 5 - GND |
| C104 | 100 nF X7R 0402 | VDD_3V3 - GND at pin 6 |
| U7 (option, DNP default) | TI **TPS3808G18QDBVRQ1** | 1 RESET = SUP_MR; 2 GND; 3 MR NC; 4 CT = SUP_CT18; 5 SENSE = VDD_1V8_RF; 6 VDD = VDD_3V3 |
| C105 (option) | 1 nF C0G (as C100) | SUP_CT18 - GND |
| C106 (option) | 100 nF X7R 0402 | VDD_3V3 at U7 pin 6 |
| R110, R111, TP16 | common | PMIC_PGOOD to GPIO only |
**S3 open point:** G33 worst-case release 3.194 V exceeds the 3.135 V rail floor (C-18.4); the same-footprint **TPS3808G30QDBVRQ1** passes. Not substituted: needs user/orchestrator approval.

### 3.10.5 Refdes reserved by CD_017
**CD_019:** used: U6, R110-R113, C100-C104, TP16. Not used (S2/S3 only; refdes stay retired, do not reuse): R114, R115, U7, C105, C106. pdn.cir keeps R114/R115/XU6B2/XU6C/XU7 as inert model residuals only (SUPV=1).

U6, U7, R110-R115, C100-C106, TP16 (all unused in the CSV and system_topology.net as of CD_016). Only the parts of the chosen variant are added at adoption; R114/R115, U7, C105, C106 exist only in S2/S3.
