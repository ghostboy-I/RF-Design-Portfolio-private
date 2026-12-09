#!/usr/bin/env python3
"""CD_006 (rev 0.4) - whole-system topology generator for the 65GHz Radar.

Representation only: every value, MPN and connection is transcribed from
schematic_design.md (sections 1-5, CD_005 state), component_selection.csv and
pdn.cir. No design value is changed here.

Outputs (written next to this script):
  system_topology.net        single netlist, one line per component, grouped by sheet
  system_topology_p1.svg/png whole-board topology (blocks, power tree, signal nets)
  system_topology_p2.svg/png PDN / decoupling detail (every refdes per rail)
  system_topology.svg/png    = page 1 (copy)
  stdout                     net-check report (exit code 1 if a hard check fails)

Pin tag ':UNVERIFIED' = the source marks the pin/ball/pin-number [U] (or gives no
pin number at all; then the pin is named by function).
Assumed sides of 0 ohm / series resistors (not stated in the source) are tagged
':ASSUMED' in the comment of the line and listed in the report.
"""
import csv, os, re, shutil, sys
from collections import defaultdict, Counter

HERE = os.path.dirname(os.path.abspath(__file__))
U = ":UNVERIFIED"

comps = []   # dicts: ref, value, mpn, fp, pins{pin:net}, sheet, note, dnp


def add(sheet, ref, value, mpn, fp, pins, note="", dnp=False):
    comps.append(dict(sheet=sheet, ref=ref, value=value, mpn=mpn, fp=fp,
                      pins=pins, note=note, dnp=dnp))


def two(sheet, ref, value, mpn, fp, a, b, note="", dnp=False, pn=("1", "2")):
    add(sheet, ref, value, mpn, fp, {pn[0]: a, pn[1]: b}, note, dnp)


def expand(spec):
    """'K7-K11' -> K7..K11 ; 'C3-C9' -> C3..C9."""
    out = []
    for tok in [t.strip() for t in spec.split(",")]:
        m = re.fullmatch(r"([A-Z]+)(\d+)-([A-Z]+)?(\d+)", tok)
        if m:
            out += [f"{m.group(1)}{i}" for i in range(int(m.group(2)), int(m.group(4)) + 1)]
        elif tok:
            out.append(tok)
    return out

# ---------------------------------------------------------------- sheet 1
S1 = "1 Input / protection"
R0402 = "Resistor_SMD:R_0402_1005Metric"
C0402 = "Capacitor_SMD:C_0402_1005Metric"
C0603 = "Capacitor_SMD:C_0603_1608Metric"
C0805 = "Capacitor_SMD:C_0805_2012Metric"
C1206 = "Capacitor_SMD:C_1206_3216Metric"
CT7343 = "Capacitor_Tantalum_SMD:CP_EIA-7343-20_Kemet-V"
CT3528 = "Capacitor_Tantalum_SMD:CP_EIA-3528-21_Kemet-B"

j1 = {p: "VBUS_USB" for p in ("A4", "A9", "B4", "B9")}
j1.update({p: "GND" for p in ("A1", "A12", "B1", "B12")})
j1.update({"A5": "USB_CC1", "B5": "USB_CC2", "A6": "USB_DP", "B6": "USB_DP",
           "A7": "USB_DM", "B7": "USB_DM", "A8": "NC", "B8": "NC", "SH": "J1_SHIELD"})
for p in ("A1", "A12", "B1", "B12", "A8", "B8"):
    j1[p] += U          # GND/SBU pin numbers not stated in the source
add(S1, "J1", "USB-C_USB2.0_receptacle", "GCT_USB4105-GF-A",
    "Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal", j1,
    "data/UART only; VBUS feeds U5 only (CD_004); MPN [U] in schematic_design")
add(S1, "J2", "DC_barrel_5V_>=2A_centre+", "CUI_PJ-202AH",
    "Connector_BarrelJack:BarrelJack_CUI_PJ-102AH_Horizontal",
    {"1": "VIN_BARREL", "2": "GND", "3": "GND" + U}, "sole power input; footprint candidate to be checked against PJ-202AH")
two(S1, "R1", "5.1k_1%", "Yageo_RC0402FR-075K1L", R0402, "USB_CC1", "GND")
two(S1, "R2", "5.1k_1%", "Yageo_RC0402FR-075K1L", R0402, "USB_CC2", "GND")
two(S1, "R3", "1M_1%", "Yageo_RC0402FR-071ML", R0402, "J1_SHIELD", "GND")
two(S1, "C4", "4.7nF_250V_X7R", "KEMET_C0603C472KARACAUTO", C0603, "J1_SHIELD", "GND")
add(S1, "D1", "Schottky_30V_5A", "Nexperia_PMEG3050EP,115", "Diode_SMD:D_SOD-128",
    {"A": "VIN_BARREL", "K": "VIN_OR"}, "reverse polarity, >=50 mm2 Cu per pad")
two(S1, "F1", "PTC_hold3.0A@23C_6V", "Bourns_MF-MSMF300/6X-2", "Fuse:Fuse_1812_4532Metric", "VIN_OR", "VIN_5V")
add(S1, "D3", "TVS_5.0V_standoff", "Littelfuse_SMF5.0A", "Diode_SMD:D_SOD-123F",
    {"K": "VIN_5V", "A": "GND"})
add(S1, "D4", "ESD_2ch_5.5V", "TI_TPD2E2U06DRLR", "Package_TO_SOT_SMD:SOT-553",
    {"IO1" + "": "USB_DP" + U, "IO2": "USB_DM" + U, "GND": "GND" + U},
    "pin numbers not stated in the source (pin names used)")
two(S1, "C1", "22uF_10V_X7R", "Murata_GCM31CR71A226KE02L", C1206, "VIN_OR", "GND")
two(S1, "C2", "22uF_10V_X7R", "Murata_GCM31CR71A226KE02L", C1206, "VIN_5V", "GND")
two(S1, "C3", "22uF_10V_X7R", "Murata_GCM31CR71A226KE02L", C1206, "VIN_5V", "GND")

# ---------------------------------------------------------------- sheet 2
S2 = "2 PMIC U2"
u2 = {"1": "FB_B2_S", "2": "GND", "3": "GND", "4": "GND", "17": "GND", "EP": "GND",
      "5": "PMIC_SCL", "6": "PMIC_SDA", "7": "PMIC_EN", "8": "VDD_3V3", "9": "VIN_5V",
      "10": "SW_B0", "11": "GND", "12": "SW_B1", "13": "VIN_5V", "14": "VDD_1V2",
      "15": "GND", "16": "PMIC_PGOOD", "18": "VIN_5V", "19": "PMIC_NINT", "20": "PMIC_NRST",
      "21": "VB3_1V8", "22": "VIN_5V", "23": "SW_B3", "24": "GND", "25": "SW_B2",
      "26": "VIN_5V" + U}
add(S2, "U2", "LP87524J-Q1_quad_buck", "TI_LP87524JRNFRQ1",
    "Package_DFN_QFN:Texas_RNF0026A_VQFN-HR-26", u2,
    "J OTP: B0 3.3V/1.5A, B1 1.2V/1.5A, B2 1.000V/4A, B3 1.800V/2.5A; fsw 4 MHz; pin 26 [U]")
two(S2, "L1", "0.47uH", "Murata_DFE252012PD-R47M=P2", "Inductor_SMD:L_Murata_DFE252012F", "SW_B0", "VDD_3V3")
two(S2, "L2", "0.47uH", "Murata_DFE252012PD-R47M=P2", "Inductor_SMD:L_Murata_DFE252012F", "SW_B1", "VDD_1V2")
two(S2, "L3", "0.47uH", "Vishay_IHLP1616ABERR47M1A", "Inductor_SMD:L_Vishay_IHLP-1616", "SW_B2", "VB2_1V0", "alt IHLP1616ABERR47M11 (CD_013, identical)")
two(S2, "L4", "0.47uH", "Vishay_IHLP1616ABERR47M1A", "Inductor_SMD:L_Vishay_IHLP-1616", "SW_B3", "VB3_1V8", "alt IHLP1616ABERR47M11 (CD_013, identical)")
for r in ("C10", "C11", "C12", "C13"):
    two(S2, r, "10uF_10V_X7R", "Murata_GCM21BR71A106KE22L", C0805, "VIN_5V", "GND")
for r in ("C14", "C15", "C17", "C18"):
    two(S2, r, "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VIN_5V", "GND")
two(S2, "C16", "1uF_6.3V_X7R", "Murata_GRM155R70J105KA12D", C0402, "VIN_5V", "GND", "VANA (pin 18)")
for r, n in (("C20", "VDD_3V3"), ("C21", "VDD_1V2"), ("C22", "VB2_1V0"), ("C24", "VB2_1V0"),
             ("C26", "VB2_1V0"), ("C23", "VB3_1V8"), ("C25", "VB3_1V8")):
    two(S2, r, "22uF_10V_X7R", "Murata_GCM31CR71A226KE02L", C1206, n, "GND")
two(S2, "C28", "100uF_6.3V_polymer_ESR15m", "KEMET_T520V107M006ATE015", CT7343, "VB2_1V0", "N_D28",
    "CD_005 Buck2 R-C damper", pn=("+", "-"))
two(S2, "R93", "15mohm_1%_1206_0.25W", "Vishay_WSL1206R0150FEA", "Resistor_SMD:R_1206_3216Metric", "N_D28", "GND",
    "CD_005 damper R; MPN CD_007")
two(S2, "C29", "100uF_6.3V_polymer_ESR15m", "KEMET_T520V107M006ATE015", CT7343, "VB3_1V8", "N_D29",
    "CD_005 Buck3 R-C damper", pn=("+", "-"))
two(S2, "R94", "10mohm_1%_1206_0.25W", "Vishay_WSL1206R0100FEA", "Resistor_SMD:R_1206_3216Metric", "N_D29", "GND",
    "CD_005 damper R; CD_007: 15 -> 10 mohm (Buck3 PM margin)")
two(S2, "R47", "0R", "Yageo_RC0402JR-070RL", R0402, "FB_B2_S", "VB2_1V0", "FB_B2 local Kelvin sense at C22 (fitted)")
two(S2, "R48", "0R_DNP", "Yageo_RC0402JR-070RL", R0402, "FB_B2_S", "VDD_1V0_RF", "remote sense option, DNP", dnp=True)
two(S2, "R10", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "PMIC_EN", "VIN_5V")
two(S2, "R11", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "PMIC_NRST", "VIN_5V")
two(S2, "R12", "2.2k_1%", "Yageo_RC0402FR-072K2L", R0402, "PMIC_SDA", "VDD_3V3")
two(S2, "R13", "2.2k_1%", "Yageo_RC0402FR-072K2L", R0402, "PMIC_SCL", "VDD_3V3")
two(S2, "R14", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "PMIC_NINT", "VDD_3V3")

# ---------------------------------------------------------------- sheet 3 rail filters
S3 = "3 Rail post-filters / decoupling at U1"
two(S3, "L5", "40nH_DCR0.78m", "Coilcraft_XGL4020-400MEC", "Inductor_SMD:L_Coilcraft_XGL4020", "VB2_1V0", "VDD_1V0_RF")
two(S3, "L6", "150nH_DCR3.5m", "Bourns_SRP4021HMT-R15M", "Inductor_SMD:L_Bourns_SRP4020TA", "VB3_1V8", "VDD_1V8_RF")
for r in ("C30", "C31", "C32"):
    two(S3, r, "22uF_6.3V_X7R", "Murata_GRM21BZ70J226ME44L", C0805, "VDD_1V0_RF", "GND")
# CD_007 (PDN-7): four VDD_1V0_RF polymers, each with a 33 mohm series damping resistor to GND
for c, r, nd in (("C33", "R97", "N_D33"), ("C27", "R98", "N_D27"), ("C42", "R95", "N_D42"), ("C43", "R96", "N_D43"),
                 ("C44", "R99", "N_D44")):
    tag = "CD_008" if c == "C44" else "CD_007"
    two(S3, c, "100uF_6.3V_polymer_ESR15m", "KEMET_T520V107M006ATE015", CT7343, "VDD_1V0_RF", nd,
        tag + " R-C damped bulk" if c in ("C42", "C43", "C44") else "CD_007: now in series with " + r, pn=("+", "-"))
    two(S3, r, "33mohm_1%_1206_0.25W", "Vishay_WSL1206R0330FEA", "Resistor_SMD:R_1206_3216Metric", nd, "GND",
        tag + " series damper for " + c)
# CD_008 (SIM_004 F-1): VDD_1V2 R-C damper at Buck1 (next to C21)
two(S3, "C79", "100uF_6.3V_polymer_ESR15m", "KEMET_T520V107M006ATE015", CT7343, "VDD_1V2", "N_D79",
    "CD_008 Buck1 R-C damper, within 5 mm of C21", pn=("+", "-"))
two(S3, "R100", "10mohm_1%_1206_0.25W", "Vishay_WSL1206R0100FEA", "Resistor_SMD:R_1206_3216Metric", "N_D79", "GND",
    "CD_008 series damper for C79")
for r in ("C34", "C35", "C36", "C37"):
    two(S3, r, "1uF_6.3V_X7R", "Murata_GRM155R70J105KA12D" + U, C0402, "VDD_1V0_RF", "GND")
for r in ("C38", "C39", "C40", "C41"):
    two(S3, r, "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_1V0_RF", "GND")
for r in ("C50", "C51"):
    two(S3, r, "22uF_6.3V_X7R", "Murata_GRM21BZ70J226ME44L", C0805, "VDD_1V8_RF", "GND")
two(S3, "C52", "100uF_6.3V_polymer_ESR40m", "KEMET_T520B107M006ATE040", CT3528, "VDD_1V8_RF", "GND", pn=("+", "-"))
for r in ("C53", "C54", "C55", "C56"):
    two(S3, r, "1uF_6.3V_X7R", "Murata_GRM155R70J105KA12D" + U, C0402, "VDD_1V8_RF", "GND")
for r in ("C57", "C58"):
    two(S3, r, "1uF_6.3V_X7R_DNP", "Murata_GRM155R70J105KA12D", C0402, "VDD_1V8_RF", "GND", "DNP", dnp=True)
for r in ("C59", "C60"):
    two(S3, r, "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_1V8_RF", "GND")
two(S3, "FB3", "220R@100MHz", "Murata_BLM18PG221SN1D", "Inductor_SMD:L_0603_1608Metric", "VDD_1V8_RF", "VDD_1V8_VCO")
two(S3, "FB4", "220R@100MHz", "Murata_BLM18PG221SN1D", "Inductor_SMD:L_0603_1608Metric", "VDD_1V8_RF", "VDD_1V8_CLK")
two(S3, "C61", "1uF_6.3V_X7R", "Murata_GRM155R70J105KA12D", C0402, "VDD_1V8_VCO", "GND")
two(S3, "C62", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_1V8_VCO", "GND")
two(S3, "C90", "4.7uF_6.3V_X5R", "Murata_GRM185R61C475KE11D", C0603, "VDD_1V8_VCO", "N_DVCO")
two(S3, "R90", "0.68R_1%", "Yageo_RL0402FR-070R68L", R0402, "N_DVCO", "GND")
two(S3, "C63", "1uF_6.3V_X7R", "Murata_GRM155R70J105KA12D", C0402, "VDD_1V8_CLK", "GND")
two(S3, "C64", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_1V8_CLK", "GND")
two(S3, "C91", "4.7uF_6.3V_X5R", "Murata_GRM185R61C475KE11D", C0603, "VDD_1V8_CLK", "N_DCLK")
two(S3, "R91", "0.68R_1%", "Yageo_RL0402FR-070R68L", R0402, "N_DCLK", "GND")
two(S3, "C65", "1uF_X7R_[U_value]", "Murata_GRM155R70J105KA12D", C0402, "VOUT_14APLL", "GND")
two(S3, "C66", "1uF_X7R_[U_value]", "Murata_GRM155R70J105KA12D", C0402, "VOUT_14SYNTH", "GND")
two(S3, "C67", "1uF_X7R_[U_value]", "Murata_GRM155R70J105KA12D", C0402, "VBGAP", "GND")
for r, w in (("C68", "set 1 near H15/G15"), ("C77", "set 2 near N11/P14/P15/R6 (CD_008 renumber of 2nd C68)")):
    two(S3, r, "4.7uF_10V_X5R", "Murata_GRM185R61C475KE11D", C0603, "VDD_1V2", "GND", w)
for r, w in (("C69", "set 1 near H15/G15"), ("C78", "set 2 near N11/P14/P15/R6 (CD_008 renumber of 2nd C69)")):
    two(S3, r, "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_1V2", "GND", w)
two(S3, "C73", "1uF_10V_X7R", "Murata_GRM155Z71A105KE01D", C0402, "VDD_3V3", "GND", "VIOIN")
two(S3, "C74", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_3V3", "GND", "VIOIN")

# ---------------------------------------------------------------- sheet 4 U1
S4 = "4 Radar SoC U1"
u1 = {}
def ball(spec, net):
    for b in expand(spec):
        if b in u1:
            raise SystemExit(f"U1 ball {b} assigned twice ({u1[b]} / {net})")
        u1[b] = net
ball("H15,N11,P15,R6,G15,P14", "VDD_1V2")
ball("G5,H5,J5,C2,D2,A2,B2", "VDD_1V0_RF")
ball("K5,F5,R9,D15", "VDD_1V8_RF")
ball("B12", "VDD_1V8_VCO"); ball("B11", "VDD_1V8_CLK"); ball("R10,F15", "VDD_3V3")
ball("L13", "NC"); ball("A10", "VOUT_14APLL"); ball("B13", "VOUT_14SYNTH"); ball("B10", "VBGAP")
ball("L5,L6,L8,L10,K7-K11,J6-J8,J10,H7,H9,H11,G6-G8,G10,F9,F11,E5,E6,E8,E10,E11,R15", "GND")
ball("A1,A3,A5,A7,A9,A13,A15,B1,B3,B5,B7,B9,B14,C1,C3-C9,C14,E1-E3,F3,G1-G3,H3,J1-J3,K3,"
     "L1-L3,M3,N1-N3,R1", "GND")
for b, n in (("B4", "RF_TX1"), ("B6", "RF_TX2"), ("B8", "RF_TX3"), ("M2", "RF_RX1"),
             ("K2", "RF_RX2"), ("H2", "RF_RX3"), ("F2", "RF_RX4"), ("B15", "CLKP"),
             ("C15", "CLKM"), ("A14", "OSC_CLKOUT"), ("R3", "NRESET"), ("H13", "PGOOD_GPIO"), ("N9", "WARM_RESET"),
             ("N6", "NERROR_OUT"), ("N7", "NERROR_IN"), ("N13", "SOP0"), ("G13", "SOP1"),
             ("P9", "SOP2"), ("P11", "QSPI_CS_N"), ("R12", "QSPI_CLK"), ("R13", "QSPI_D0"),
             ("N12", "QSPI_D1"), ("R14", "QSPI_D2"), ("P12", "QSPI_D3"), ("N5", "UART_CLI_TX"),
             ("N4", "UART_CLI_RX"), ("F14", "UART_DATA_TX" + U), ("P10", "JTAG_TCK"),
             ("N10", "JTAG_TMS"), ("R11", "JTAG_TDI")):
    ball(b, n)
ball("P1,P2,P3,R2,C13,D14", "NC")
add(S4, "U1", "IWR6843_60-64GHz_3TX4RX", "TI_IWR6843ABGABL",
    "Package_BGA:TI_FCBGA-161_10.4x10.4mm_Layout15x15_P0.65mm", u1,
    "balls [V] SWRS219F; balls not listed (LVDS/SPI/CAN/GPIO/I2C) = NC with default pulls, not enumerated")

# ---------------------------------------------------------------- sheet 5 antennas / coupons
S5 = "5 Antennas / feeds / test coupons (PCB-defined, L1 RO4835IND)"
for i in (1, 2, 3, 4):
    add(S5, f"ANT_RX{i}", "6-patch_series_column_RX_QWT", "PCB-defined", "PCB:ANT_RX6_CD005",
        {"FEED": f"RF_RX{i}", "GND": "GND"},
        "patch L 1.269..1.207 mm, W 1.605; QWT 0.380x0.800 (CD_009); 50R GCPW 0.218/0.100 from U1; pending EM_004")
for i in (1, 2, 3):
    add(S5, f"ANT_TX{i}", "4-patch_series_column_TX_2sec", "PCB-defined", "PCB:ANT_TX4_CD005",
        {"FEED": f"RF_TX{i}", "GND": "GND"},
        "patch L 1.252..1.214 mm, W 1.605; 2-section feed 0.292x1.154 + 0.085x1.376; pending EM_004")
add(S5, "CPN1", "coupon_RX_column_copy", "PCB-defined", "PCB:CPN_RX6_GSG",
    {"P1": "CPN1_P1", "GND": "GND"}, "breakaway; no connection to U1; GSG / 1.85 mm launch [U]")
add(S5, "CPN2", "coupon_GCPW_thru_LT", "PCB-defined", "PCB:CPN_THRU_GSG",
    {"P1": "CPN2_P1", "P2": "CPN2_P2", "GND": "GND"}, "breakaway")
add(S5, "CPN3", "coupon_GCPW_thru_LT+10mm", "PCB-defined", "PCB:CPN_THRU_GSG",
    {"P1": "CPN3_P1", "P2": "CPN3_P2", "GND": "GND"}, "breakaway")

# ---------------------------------------------------------------- sheet 6 flash
S6 = "6 QSPI flash U3"
add(S6, "U3", "16Mbit_QSPI_NOR", "Macronix_MX25R1635FZUIL0", "Package_SON:USON-8_2x3mm_P0.5mm",
    {"1": "QSPI_CS_N_F" + U, "2": "QSPI_D1_F" + U, "3": "QSPI_D2_F" + U, "4": "GND" + U,
     "5": "QSPI_D0_F" + U, "6": "QSPI_CLK_F" + U, "7": "QSPI_D3_F" + U, "8": "VDD_3V3" + U,
     "EP": "GND" + U}, "pin numbers [U] (standard 8-pin SPI NOR order assumed)")
for r, n in (("R30", "QSPI_CS_N"), ("R31", "QSPI_CLK"), ("R32", "QSPI_D0"), ("R33", "QSPI_D1"),
             ("R34", "QSPI_D2"), ("R35", "QSPI_D3")):
    two(S6, r, "33R_1%", "Yageo_RC0402FR-0733RL", R0402, n, n + "_F", "series R at U1")
two(S6, "R36", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "QSPI_CS_N_F", "VDD_3V3", "CS pull-up on the flash side of R30 (DESIGN DECISION CD_008, schematic_design 3.7)")
two(S6, "C75", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_3V3", "GND")
two(S6, "C76", "1uF_10V_X7R", "Murata_GRM155Z71A105KE01D", C0402, "VDD_3V3", "GND")

# ---------------------------------------------------------------- sheet 7 USB-UART
S7 = "7 USB-UART U5"
add(S7, "U5", "CP2105_dual_USB-UART", "SiliconLabs_CP2105-F01-GMR", "Package_DFN_QFN:QFN-24-1EP_4x4mm_P0.5mm",
    {"1": "NC", "2": "GND", "3": "USB_DP", "4": "USB_DM", "5": "VDD_3V3", "6": "VDD_3V3",
     "7": "VDD_3V3", "8": "U5_VBUS", "9": "U5_RST_N", "10": "NC", "11": "NC",
     "12": "UART_CLI_TX_U5", "13": "UART_CLI_RX_U5", "14": "NC", "15": "NC", "16": "NC",
     "17": "NC", "18": "NC", "19": "NC", "20": "UART_DATA_TX_U5", "21": "NC",
     "22": "NC", "23": "NC", "24": "NC", "EP": "GND"},
    "CD_013: pins per CP2105 DS Rev 1.2 Table 7 (RES_007, mirror): 1 SUSPEND_SCI, 2 GND, 3 D+, 4 D-, 5 VIO, "
    "6 VDD, 7 REGIN, 8 VBUS, 9 RST#, 12 RXD_ECI, 13 TXD_ECI, 16 NC/VPP (open), 20 RXD_SCI, 21 TXD_SCI (NC), EP GND. "
    "CD_014: self-powered, regulator bypassed (DS Fig 9): VDD = REGIN = VIO = VDD_3V3; VREG_CP deleted")
two(S7, "R6", "24k_1%", "Yageo_RC0402FR-0724KL", R0402, "VBUS_USB", "U5_VBUS", "CD_013 VBUS divider top (DS Fig 9 note 5)")
two(S7, "R101", "39k_1%", "Yageo_RC0402FR-0739KL", R0402, "U5_VBUS", "GND", "CD_013 VBUS divider bottom (DS Fig 9 note 5)")
two(S7, "R44", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "U5_RST_N", "VDD_3V3", "CD_014 RST# pull-up to VDD/VIO")
two(S7, "C80", "1uF_10V_X7R", "Murata_GRM155Z71A105KE01D", C0402, "VDD_3V3", "GND", "VDD pin 6 (CD_014)")
two(S7, "C81", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_3V3", "GND", "VDD pin 6 (CD_014)")
two(S7, "C82", "1uF_10V_X7R", "Murata_GRM155Z71A105KE01D", C0402, "VDD_3V3", "GND", "REGIN pin 7 tied to VDD (CD_014)")
two(S7, "C83", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_3V3", "GND", "VIO")
two(S7, "R40", "0R", "Yageo_RC0402JR-070RL", R0402, "UART_CLI_TX", "UART_CLI_TX_U5", "U1 N5 -> U5 ECI RXD")
two(S7, "R41", "0R", "Yageo_RC0402JR-070RL", R0402, "UART_CLI_RX_U5", "UART_CLI_RX", "U5 ECI TXD -> U1 N4")
two(S7, "R42", "0R", "Yageo_RC0402JR-070RL", R0402, "UART_DATA_TX", "UART_DATA_TX_U5", "U1 F14 -> U5 SCI RXD")

# ---------------------------------------------------------------- sheet 8 clock/reset/boot/headers
S8 = "8 Clock / reset / boot / indicators / headers / test points"
add(S8, "Y1", "40.000MHz_CL8pF_ESR<=50R", "NDK_CS14527-40M",
    "Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm", {"1": "CLKP", "2": "GND", "3": "CLKM", "4": "GND"})
two(S8, "C71", "12pF_C0G_50V", "Murata_GRM1555C1H120JA01D", C0402, "CLKP", "GND")
two(S8, "C72", "12pF_C0G_50V", "Murata_GRM1555C1H120JA01D", C0402, "CLKM", "GND")
two(S8, "R20", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "VDD_3V3", "NRESET")
two(S8, "C70", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "NRESET", "GND")
add(S8, "SW1", "tactile_reset", "C&K_PTS810SJM250SMTRLFS", "Button_Switch_SMD:SW_SPST_PTS810",
    {"1": "NRESET" + U, "2": "NRESET" + U, "3": "GND" + U, "4": "GND" + U})
# CD_019: NRESET supervisor S1 ADOPTED (user decision 2026-12-09, SIM_010; schematic_design 3.10, calc C-18).
# U2 PGOOD moved off NRESET onto PMIC_PGOOD. S2/S3 parts (R114, R115, U7, C105, C106, TPS3808) are NOT fitted.
add(S8, "U6", "TPS38A_dual_UV_supervisor_0.8V", "TI_TPS38A010122DSKRQ1",
    "Package_SON:WSON-10-1EP_2.5x2.5mm_P0.5mm_EP1.2x2mm",
    {"1": "VDD_3V3", "2": "SUP_SENSE1", "3": "PMIC_PGOOD", "4": "NRESET", "5": "NRESET",
     "6": "SUP_CTR1", "7": "SUP_CTS1", "8": "SUP_CTS2", "9": "SUP_CTR2", "10": "GND", "EP": "GND"},
    "S1 (CD_019). Pin-out [V] SNVSBI8E Table 6-1 / RES_009; EP NC per DS, tied to GND here (allowed). Footprint candidate: check DSK land pattern")
two(S8, "R112", "267k_1%", "Yageo_RC0402FR-07267KL", R0402, "VDD_3V3", "SUP_SENSE1", "3V3 divider top (C-18.2)")
two(S8, "R113", "100k_1%", "Yageo_RC0402FR-07100KL", R0402, "SUP_SENSE1", "GND", "3V3 divider bottom")
two(S8, "C100", "10nF_50V_X7R", "Murata_GCM155R71H103KA55D", C0402, "SUP_CTS1", "GND", "CTS1 0.75/1.28/1.88 ms")
two(S8, "C101", "330nF_25V_X7R", "Murata_GCM188R71E334KA57D", C0603, "SUP_CTS2", "GND", "CTS2 PGOOD deglitch 24.7/42.0/61.4 ms")
two(S8, "C102", "33nF_50V_X7R", "Murata_GCM155R71H333KA55D", C0402, "SUP_CTR1", "GND", "CTR1 24.6/42.0/57.8 ms")
two(S8, "C103", "33nF_50V_X7R", "Murata_GCM155R71H333KA55D", C0402, "SUP_CTR2", "GND", "CTR2 24.6/42.0/57.8 ms")
two(S8, "C104", "100nF_16V_X7R", "Murata_GRM155R71C104KA88D", C0402, "VDD_3V3", "GND", "U6 pin 1 decoupling")
two(S8, "R110", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "VDD_3V3", "PMIC_PGOOD", "U2 PGOOD pull-up")
two(S8, "R111", "0R", "Yageo_RC0402JR-070RL", R0402, "PMIC_PGOOD", "PGOOD_GPIO", "PGOOD status to U1 GPIO_0 H13 (isolation link)")
two(S8, "R21", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "WARM_RESET", "VDD_3V3")
two(S8, "R22", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "NERROR_OUT", "VDD_3V3")
two(S8, "R24", "10k_1%", "Yageo_RC0402FR-0710KL", R0402, "NERROR_IN", "VDD_3V3")
two(S8, "R23", "1k_1%", "Yageo_RC0402FR-071KL", R0402, "VDD_3V3", "N_LED6")
add(S8, "D6", "LED_red", "Kingbright_APT1608EC", "LED_SMD:LED_0603_1608Metric", {"A": "N_LED6", "K": "NERROR_OUT"})
two(S8, "R28", "1k_1%", "Yageo_RC0402FR-071KL", R0402, "VDD_3V3", "N_LED5")
add(S8, "D5", "LED_green", "Kingbright_APT1608SGC", "LED_SMD:LED_0603_1608Metric", {"A": "N_LED5", "K": "GND"})
add(S8, "J3", "2x3_header_SOP_jumpers", "Samtec_TSW-103-07-G-D",
    "Connector_PinHeader_2.54mm:PinHeader_2x03_P2.54mm_Vertical",
    {"1": "VDD_3V3", "3": "VDD_3V3", "5": "VDD_3V3", "2": "N_SOP0_J",
     "4": "N_SOP1_J", "6": "N_SOP2_J"}, "pairing 1-2 SOP0, 3-4 SOP1, 5-6 SOP2 (DESIGN DECISION CD_008, schematic_design 3.9); jumpers SNT-100-BK-G x3")
for i, r in enumerate(("R37", "R38", "R39")):
    two(S8, r, "1k_1%", "Yageo_RC0402FR-071KL", R0402, f"N_SOP{i}_J", f"SOP{i}")
for i, r in enumerate(("R25", "R26", "R27")):
    two(S8, r, "10k_1%", "Yageo_RC0402FR-0710KL", R0402, f"SOP{i}", "GND")
add(S8, "J4", "2x5_header_UART_JTAG", "Samtec_TSW-105-07-G-D",
    "Connector_PinHeader_2.54mm:PinHeader_2x05_P2.54mm_Vertical",
    {"1": "VDD_3V3", "2": "GND", "3": "UART_CLI_TX", "4": "UART_CLI_RX", "5": "NRESET",
     "6": "UART_DATA_TX", "7": "JTAG_TCK", "8": "JTAG_TMS", "9": "JTAG_TDI", "10": "SOP0"},
    "UART pins on the U1 side of R40-R42 (DESIGN DECISION CD_008, schematic_design 3.9)")
add(S8, "J5", "1x4_header_PMIC_I2C", "Samtec_TSW-104-07-G-S",
    "Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
    {"1": "VDD_3V3", "2": "GND", "3": "PMIC_SCL", "4": "PMIC_SDA"}, "bench only")
TP = "TestPoint:TestPoint_Keystone_5015_Micro-Minature"
for r, n in (("TP0", "GND"), ("TP14", "GND"), ("TP15", "GND"), ("TP1", "VBUS_USB"), ("TP2", "VIN_5V"),
             ("TP3", "VDD_3V3"), ("TP4", "VDD_1V2"), ("TP5", "VB2_1V0"), ("TP6", "VDD_1V0_RF"),
             ("TP7", "VB3_1V8"), ("TP8", "VDD_1V8_RF"), ("TP9", "NRESET"), ("TP10", "PMIC_NINT"),
             ("TP11", "WARM_RESET"), ("TP12", "OSC_CLKOUT"), ("TP13", "VIN_BARREL"), ("TP16", "PMIC_PGOOD")):
    add(S8, r, "test_point", "Keystone_5015", TP, {"1": n})

# Nets intentionally with one connection (coupon ports are probe/connector launches)
INTENTIONAL_SINGLE = {"CPN1_P1", "CPN2_P1", "CPN2_P2", "CPN3_P1", "CPN3_P2"}


def bare(net):
    return net.split(":")[0]

# ================================================================ netlist
def write_netlist(path):
    sheets = []
    for c in comps:
        if c["sheet"] not in sheets:
            sheets.append(c["sheet"])
    L = ["# system_topology.net - 65GHz Radar whole-board netlist",
         "# Project: projects/65GHz Radar/  Revision: 0.4 candidate (CD_008 design state)  Task: CD_006, updated CD_007, CD_008",
         "# Generated by circuit_design/gen_topology.py from schematic_design.md s.1-5, component_selection.csv, pdn.cir",
         "# NOT simulation verified. Representation only; no design value changed.",
         "# Format: Ref | Value | MPN | Footprint-candidate | pin=net ... [| DNP] [# note]",
         "#   pin=NET:UNVERIFIED  -> source marks this pin/ball [U] or gives no pin number",
         "#   NC                  -> intentional no-connect",
         "#   Footprints are CANDIDATES only (KiCad library names); verify at G5.",
         ""]
    for s in sheets:
        L.append(f"## SHEET {s}")
        for c in [c for c in comps if c["sheet"] == s]:
            pins = " ".join(f"{p}={n}" for p, n in c["pins"].items())
            line = f"{c['ref']} | {c['value']} | {c['mpn']} | {c['fp']} | {pins}"
            if c["dnp"]:
                line += " | DNP"
            if c["note"]:
                line += f"  # {c['note']}"
            L.append(line)
        L.append("")
    nets = net_map()
    L.append("## NET INDEX (net: ref.pin ...)")
    for n in sorted(nets):
        L.append(f"NET {n}: " + " ".join(nets[n]))
    open(path, "w").write("\n".join(L) + "\n")


def net_map(include_dnp=True):
    nets = defaultdict(list)
    for c in comps:
        if c["dnp"] and not include_dnp:
            continue
        for p, n in c["pins"].items():
            nets[bare(n)].append(f"{c['ref']}.{p}")
    return nets


def expand_csv_ref(field):
    out = []
    for tok in field.split():
        m = re.fullmatch(r"([A-Z_]+?)(\d+)-([A-Z_]+?)?(\d+)", tok)
        if m:
            pre = m.group(1)
            out += [f"{pre}{i}" for i in range(int(m.group(2)), int(m.group(4)) + 1)]
        else:
            out.append(tok)
    return out


def net_check():
    ok = True
    rep = []
    refs = Counter(c["ref"] for c in comps)
    dup = [r for r, k in refs.items() if k > 1]
    rep.append(f"Components in netlist: {len(comps)}; duplicated refdes: {dup or 'none'}")
    ok &= not dup
    nets = net_map()
    nets_fitted = net_map(include_dnp=False)
    rep.append(f"Nets: {len(nets) - (1 if 'NC' in nets else 0)} named (+ NC pins: {len(nets.get('NC', []))})")
    singles = [n for n, m in nets.items() if n != "NC" and len(m) < 2 and n not in INTENTIONAL_SINGLE]
    tp_only = [n for n, m in nets_fitted.items() if n != "NC" and len(m) >= 1 and all(x.startswith("TP") for x in m)]
    dnp_only = [n for n in nets if n != "NC" and len(nets_fitted.get(n, [])) < 2 and n not in INTENTIONAL_SINGLE]
    rep.append(f"Nets with <2 connections (not intentional): {singles or 'none'}")
    rep.append(f"Nets with <2 FITTED connections: {dnp_only or 'none'}")
    rep.append(f"Nets reaching only test points: {tp_only or 'none'}")
    rep.append(f"Intentional single-connection nets (coupon launches): {sorted(INTENTIONAL_SINGLE)}")
    ok &= not singles
    # BOM cross-check
    csv_refs = set()
    with open(os.path.join(HERE, "component_selection.csv")) as f:
        for row in csv.DictReader(f):
            if row["Ref"].startswith("#"):
                continue
            csv_refs.update(expand_csv_ref(row["Ref"]))
    net_refs = set(refs)
    alias = {}  # CD_008: duplicate refdes renumbered (C77, C78, TP14, TP15); no aliases remain
    non_netlist = {"PCB"}  # laminate line, not a placed part
    missing_in_net = sorted(r for r in csv_refs - net_refs - non_netlist
                            if not (r in alias and alias[r] <= net_refs))
    aliased = set().union(set(), *[alias[k] for k in alias if k in csv_refs])
    missing_in_csv = sorted(net_refs - csv_refs - aliased)
    rep.append(f"CSV refs (expanded): {len(csv_refs)}; in CSV not in netlist: {missing_in_net or 'none'}"
               f" (PCB laminate row excluded)")
    rep.append(f"In netlist not in CSV: {missing_in_csv or 'none'}")
    rep.append("Refdes aliases used: none (CD_008 renumbered C68/C69 second sets to C77/C78 and TP0a-c to TP0/TP14/TP15)")
    ok &= not missing_in_net and not missing_in_csv
    unv = sum(1 for c in comps for n in c["pins"].values() if n.endswith(U))
    rep.append(f"Pins marked UNVERIFIED: {unv}")
    # pdn.cir cross-check of values present in both
    pdn = open(os.path.join(HERE, "pdn.cir")).read()
    pdn_refs = set(m.group(1).upper() for m in re.finditer(r"^X?((?:C|L|R|FB)\d+[ab]?)\s", pdn, re.M))
    pdn_refs = {r.replace("C68A", "C68A") for r in pdn_refs}
    pdn_refs -= {"C1", "R1", "L1"} & set()  # keep
    missing_pdn = sorted(r for r in pdn_refs if r not in net_refs and r not in ("R1", "L1", "C1"))
    rep.append(f"pdn.cir component refs not in netlist: {missing_pdn or 'none'}")
    for r, pat in (("L5", r"XL5 VB2_1V0 \S+ BEAD params: L=40n RDC=0.78m"),
                   ("L6", r"XL6 VB3_1V8 \S+ BEAD params: L=150n RDC=3.5m"),
                   ("C28/R93", r"XC28 VB2_1V0 nd28 .*C=100u ESR=15m[\s\S]*R93 nd28 0 15m"),
                   ("C29/R94", r"XC29 VB3_1V8 nd29 .*C=100u ESR=15m[\s\S]*R94 nd29 0 10m"),
                   ("C33/R97", r"XC33 VDD_1V0_RF n33 .*C=100u[\s\S]*R97 n33 0 33m"),
                   ("C27/R98", r"XC27 VDD_1V0_RF n27 .*C=100u[\s\S]*R98 n27 0 33m"),
                   ("C42/R95", r"XC42 VDD_1V0_RF n42 .*C=100u[\s\S]*R95 n42 0 33m"),
                   ("C43/R96", r"XC43 VDD_1V0_RF n43 .*C=100u[\s\S]*R96 n43 0 33m"),
                   ("C44/R99", r"XC44 VDD_1V0_RF n44 .*C=100u[\s\S]*R99 n44 0 33m"),
                   # CD_014: model node VB1_1V2 = schematic VDD_1V2 at C21 (RPCB12 = LC-2 copper to the U1 balls)
                   ("C79/R100", r"XC79 VB1_1V2 nd79 .*C=100u[\s\S]*R100 nd79 0 10m"),
                   ("RPCB10", r"RPCB10 n10a VDD_1V0_RF \{RPCB10V\}[\s\S]*|.param RS1=0 RS2=0 RPCB10V=0.5m"),
                   ("RPCB12/C21", r"XC21 VB1_1V2 0 [\s\S]*RPCB12 VB1_1V2 VDD_1V2 \{RPCB12V\}"),
                   ("FB_B2 select R47/R48", r"R47 VB2_1V0 FB_B2_S [\s\S]*R48 VDD_1V0_RF FB_B2_S [\s\S]*XB2 VIN_5V VB2_1V0 FB_B2_S 0")):
        rep.append(f"pdn.cir topology {r}: {'match' if re.search(pat, pdn) else 'MISMATCH'}")
    # CD_014 CP-2: U5 self-powered, regulator bypassed (CP2105 DS Fig 9)
    u5 = next(c for c in comps if c["ref"] == "U5")
    vreg = [c["ref"] for c in comps if "VREG_CP" in c["pins"].values()]
    selfp = all(u5["pins"][k] == "VDD_3V3" for k in ("5", "6", "7"))
    cp2_ok = selfp and not vreg and u5["pins"]["8"] == "U5_VBUS"
    rep.append(f"CP-2 (CD_014): U5 VIO/VDD/REGIN on VDD_3V3 {selfp}; VREG_CP users {vreg or 'none'}; VBUS via U5_VBUS divider -> "
               + ("PASS" if cp2_ok else "FAIL"))
    ok = ok and cp2_ok
    return ok, rep

# ================================================================ drawing
def draw():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    def box(ax, x, y, w, h, title, body="", fc="#eef3fb", ec="#234", fs=9, tfs=10.5):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.15",
                                    fc=fc, ec=ec, lw=1.3))
        ax.text(x + w / 2, y + h - 0.18, title, ha="center", va="top", fontsize=tfs, weight="bold")
        if body:
            ax.text(x + 0.12, y + h - 0.62, body, ha="left", va="top", fontsize=fs, family="monospace")

    def wire(ax, pts, label="", color="#333", lw=1.6, lpos=0, ldx=0.05, ldy=0.08, fs=8.5, arrow=True, ha="left"):
        xs, ys = zip(*pts)
        ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round")
        if arrow:
            ax.annotate("", xy=pts[-1], xytext=pts[-2],
                        arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=12))
        if label:
            x, y = pts[lpos]
            ax.text(x + ldx, y + ldy, label, fontsize=fs, color=color, ha=ha, va="bottom")

    # ------------------------------------------------ page 1
    fig, ax = plt.subplots(figsize=(30, 19))
    ax.set_xlim(0, 30); ax.set_ylim(0, 19); ax.axis("off")
    ax.text(0.2, 18.75, "65GHz Radar - whole-board topology  |  rev 0.4 candidate (CD_008 design state)  |  CD_006/CD_007/CD_008  |  "
            "NOT simulation verified", fontsize=15, weight="bold", va="top")
    ax.text(0.2, 18.3, "Source: schematic_design.md s.1-5, component_selection.csv, pdn.cir. Full pin-level netlist: "
            "system_topology.net. PDN/decoupling detail: system_topology_p2.svg. [U] = unverified pin/part.",
            fontsize=10, va="top")
    P, S, RF = "#b22", "#1a5ea8", "#7a2aa0"
    # input
    box(ax, 0.3, 13.0, 2.6, 2.3, "J2 barrel 5 V >=2 A", "PJ-202AH\n1 VIN_BARREL\n2,3 GND\nTP13", fc="#fdecea")
    box(ax, 3.6, 13.6, 1.9, 1.3, "D1", "PMEG3050EP\nSchottky", fc="#fdecea")
    box(ax, 6.2, 13.6, 1.9, 1.3, "F1 PTC", "MF-MSMF300/6X\nhold 3 A", fc="#fdecea")
    box(ax, 8.6, 12.4, 2.4, 1.0, "D3 TVS SMF5.0A", "", fc="#fdecea", tfs=9)
    wire(ax, [(2.9, 14.25), (3.6, 14.25)], "VIN_BARREL", P, ldy=0.1, fs=8)
    wire(ax, [(5.5, 14.25), (6.2, 14.25)], "VIN_OR", P, ldy=0.1, fs=8)
    ax.text(5.4, 13.3, "C1 22u", fontsize=8)
    wire(ax, [(8.1, 14.25), (11.0, 14.25)], "VIN_5V 4.29-4.95 V", P, ldy=0.1)
    ax.text(8.25, 13.6, "C2,C3 22u  TP2", fontsize=8)
    wire(ax, [(9.8, 14.25), (9.8, 13.4)], "", P, arrow=False)
    # PMIC
    box(ax, 11.0, 9.2, 3.6, 7.0, "U2 LP87524J-Q1",
        "LP87524JRNFRQ1\nVIN_B0..3 9,13,22,26[U]\nVANA 18  C10-C18\nEN1 7 <- R10 VIN_5V\n"
        "NRST 20 <- R11\nPGOOD 16 -> PMIC_PGOOD\nnINT 19 R14 TP10\nSDA 6 / SCL 5\n -> R12/R13, J5\nEN2,EN3,CLKIN=GND\n"
        "fsw 4 MHz\nseq: B3 0ms, B2 2ms\n     B0/B1 5ms", fc="#fff6e0", fs=8.5)
    bucks = [("Buck3 SW_B3 L4 0.47u", "VB3_1V8 1.800 V", 15.4),
             ("Buck2 SW_B2 L3 0.47u", "VB2_1V0 1.000 V", 13.4),
             ("Buck0 SW_B0 L1 0.47u", "VDD_3V3 3.3 V", 11.4),
             ("Buck1 SW_B1 L2 0.47u", "VDD_1V2 1.2 V", 10.0)]
    for t, n, y in bucks:
        wire(ax, [(14.6, y), (19.6 if "1V8" in n or "1V0" in n else 22.0, y)], f"{t} -> {n}", P, ldy=0.08, fs=8.5)
    # filters
    box(ax, 15.0, 15.95, 4.4, 0.75, "", "C23,C25 22u | C29+R94 damper", fc="#fff", fs=8)
    box(ax, 15.0, 12.35, 4.4, 0.75, "", "C22,C24,C26 22u | C28+R93 | R47->FB_B2", fc="#fff", fs=8)
    box(ax, 19.6, 14.9, 2.4, 1.0, "L6 150 nH", "SRP4021HMT-R15M", fc="#fde9d9", fs=8)
    box(ax, 19.6, 12.9, 2.4, 1.0, "L5 40 nH", "XGL4020-400MEC", fc="#fde9d9", fs=8)
    wire(ax, [(22.0, 15.4), (23.4, 15.4)], "VDD_1V8_RF", P, fs=8)
    wire(ax, [(22.0, 13.4), (23.4, 13.4)], "VDD_1V0_RF", P, fs=8)
    box(ax, 19.6, 16.4, 3.6, 1.6, "FB3 / FB4 (BLM18PG221)", "VDD_1V8_VCO C61,62,C90+R90\n"
        "VDD_1V8_CLK C63,64,C91+R91\nC52 100u polymer on 1V8_RF", fc="#fde9d9", fs=8)
    wire(ax, [(22.6, 15.4), (22.6, 16.4)], "", P, arrow=True)
    wire(ax, [(23.2, 17.2), (24.4, 17.2), (24.4, 16.6)], "VCO B12 / CLK B11", P, lpos=0, fs=8)
    ax.text(15.0, 17.3, "U2 FB_B3 pin 21 senses VB3_1V8 at C23;\nFB_B2 pin 1 via R47 (R48 DNP remote).",
            fontsize=8, color=P)
    # U1
    box(ax, 23.4, 5.2, 3.6, 10.9, "U1 IWR6843ABGABL",
        "FCBGA-161 0.65 mm\n\nVIN_13RF1 G5,H5,J5\nVIN_13RF2 C2,D2\nVOUT_PA A2,B2\n  = VDD_1V0_RF\n"
        "VIN_18BB K5,F5\nVIOIN_18 R9\nVIOIN_18DIFF D15\n  = VDD_1V8_RF\nVDDIN/SRAM/VNWA\n  = VDD_1V2\n"
        "VIOIN R10,F15=3V3\nVPP L13 NC\n\nTX1 B4 TX2 B6 TX3 B8\nRX1 M2 RX2 K2\nRX3 H2 RX4 F2\n\n"
        "QSPI P11,R12,R13,\n     N12,R14,P12\nUARTA TX N5 RX N4\nUARTB TX F14 [U]\nCLKP B15 CLKM C15\n"
        "NRESET R3  WARM N9\nNERR_OUT N6 IN N7\nSOP0/1/2 N13,G13,P9\nJTAG P10,N10,R11\n"
        "A10/B13/B10: C65-67", fc="#e8f6ec", fs=8)
    wire(ax, [(22.0, 11.4), (22.0, 11.0), (23.4, 11.0)], "", P)
    wire(ax, [(22.0, 10.0), (22.6, 10.0), (22.6, 10.3), (23.4, 10.3)], "", P)
    ax.text(20.0, 10.7, "VDD_3V3 also -> U3, U5 VIO,\nJ3/J4/J5, pull-ups, D5", fontsize=8, color=P)
    # antennas
    box(ax, 27.6, 11.0, 2.2, 5.0, "RX arrays", "ANT_RX1..4\n6-patch col.\nQWT feed\nlambda/2 pitch\n"
        "50R GCPW\nRO4835IND\nL1 copper", fc="#f3e8fb", fs=8)
    box(ax, 27.6, 5.4, 2.2, 5.0, "TX arrays", "ANT_TX1..3\n4-patch col.\n2-sect feed\nTX2 +lambda/2\n"
        "elevation\n16 dB\nback-off", fc="#f3e8fb", fs=8)
    for i, y in enumerate((15.3, 14.3, 13.3, 12.3)):
        wire(ax, [(29.0, y), (27.0, y)][::-1][::-1] if False else [(27.6, y), (27.0, y)], f"RF_RX{i+1}", RF,
             ldx=-0.75, ldy=0.03, fs=8, ha="left")
    for i, y in enumerate((9.5, 8.3, 7.1)):
        wire(ax, [(27.0, y), (27.6, y)], f"RF_TX{i+1}", RF, ldx=-0.6, ldy=0.03, fs=8)
    box(ax, 27.6, 2.4, 2.2, 2.4, "Test coupons", "CPN1 RX col.\nCPN2 thru\nCPN3 thru+10mm\nbreakaway,\nno U1 link",
        fc="#f3e8fb", fs=8)
    # bottom row: flash, USB-UART, clock, headers
    box(ax, 18.4, 5.6, 3.4, 2.4, "U3 MX25R1635F", "16 Mbit QSPI [U pins]\nR30-R35 33R series\nR36 CS pull-up\n"
        "C75,C76  VDD_3V3", fc="#e8eefc", fs=8)
    wire(ax, [(23.4, 6.8), (21.8, 6.8)], "QSPI_CS_N/CLK/D0-D3", S, ldx=0.1, fs=8)
    box(ax, 0.3, 4.2, 2.6, 3.6, "J1 USB-C", "USB4105-GF-A\nVBUS->VBUS_USB\nCC1/CC2 R1,R2 5k1\nD+/D- -> D4 ESD\n"
        "shell R3//C4\nTP1", fc="#e8eefc", fs=8)
    box(ax, 4.2, 4.2, 3.2, 3.6, "D4 TPD2E2U06", "USB_DP, USB_DM\nESD to GND", fc="#e8eefc", fs=8)
    wire(ax, [(2.9, 6.0), (4.2, 6.0)], "USB_DP/DM", S, fs=8)
    wire(ax, [(2.9, 7.2), (3.5, 7.2), (3.5, 8.6), (9.4, 8.6), (9.4, 7.8)], "VBUS_USB (U5 only, not VIN_5V)",
         P, lpos=2, ldx=0.1, fs=8)
    box(ax, 8.6, 3.6, 3.6, 4.2, "U5 CP2105", "CP2105-F01-GMR self-powered (Fig 9)\nREGIN(7)=VDD(6)=VIO(5)=VDD_3V3\n"
        "VBUS(8)<-R6 24k/R101 39k\nC80,C81,C82,C83 on VDD_3V3\nRST# R44->3V3\nVIO=VDD_3V3 C83\nECI = CLI, SCI = DATA", fc="#e8eefc", fs=8)
    wire(ax, [(7.4, 6.0), (8.6, 6.0)], "", S)
    box(ax, 13.6, 3.6, 3.4, 2.6, "R40 / R41 / R42 0R", "UART_CLI_TX  U1->U5\nUART_CLI_RX  U5->U1\n"
        "UART_DATA_TX U1->U5", fc="#fff", fs=8)
    wire(ax, [(12.2, 4.9), (13.6, 4.9)], "", S, arrow=False)
    wire(ax, [(17.0, 4.9), (23.0, 4.9), (23.0, 8.0), (23.4, 8.0)], "UART (N5, N4, F14[U])", S, ldx=0.2, fs=8)
    box(ax, 18.4, 0.4, 3.0, 2.4, "Y1 40 MHz", "CS14527-40M\nC71, C72 12 pF\npins 1 CLKP 3 CLKM", fc="#eef", fs=8)
    wire(ax, [(21.4, 1.6), (24.0, 1.6), (24.0, 5.2)], "CLKP / CLKM", S, ldx=0.2, fs=8)
    box(ax, 13.6, 0.4, 4.2, 2.6, "Reset", "U6 TPS38A (S1): 3V3 + PMIC_PGOOD\nR20 10k + C70 100n, SW1, TP9\nR110 10k, TP16, R111->H13\n-> NRESET -> U1 R3",
        fc="#eef", fs=8)
    wire(ax, [(17.8, 1.0), (25.0, 1.0), (25.0, 5.2)], "NRESET", S, ldx=0.3, fs=8)
    wire(ax, [(12.8, 9.2), (12.8, 2.2), (13.6, 2.2)], "PGOOD", S, lpos=1, ldx=0.1, fs=8)
    box(ax, 0.3, 0.4, 6.0, 3.2, "Headers", "J3 2x3 SOP jumpers -> R37-39 1k\n   SOP0/1/2, R25-27 10k pd\n"
        "J4 2x5: 3V3 GND CLI_TX CLI_RX\n   NRESET DATA_TX TCK TMS TDI TDO\n"
        "J5 1x4: 3V3 GND PMIC_SCL SDA\n   (bench only, not to U1)", fc="#eef", fs=8)
    box(ax, 6.8, 0.4, 6.0, 2.6, "Indicators / status", "D5 green + R28: VDD_3V3\nD6 red + R23: NERROR_OUT\n"
        "R21 WARM_RESET TP11; R22, R24\nTP12 OSC_CLKOUT (A14)", fc="#eef", fs=8)
    wire(ax, [(6.3, 2.0), (6.6, 2.0), (6.6, 3.3), (22.8, 3.3), (22.8, 7.6), (23.4, 7.6)],
         "SOP / JTAG / debug UART", S, lpos=2, ldx=-5.0, fs=8)
    ax.text(0.3, 10.6, "Legend:  red = power, blue = digital/clock,\npurple = 60-64 GHz RF (50 ohm GCPW on L1).\n"
            "GND: single solid plane (L2 RF reference).", fontsize=9)
    fig.savefig(os.path.join(HERE, "system_topology_p1.svg"))
    fig.savefig(os.path.join(HERE, "system_topology_p1.png"), dpi=110)
    plt.close(fig)

    # ------------------------------------------------ page 2: PDN detail from the netlist itself
    fig, ax = plt.subplots(figsize=(28, 17))
    ax.set_xlim(0, 28); ax.set_ylim(0, 17); ax.axis("off")
    ax.text(0.2, 16.8, "65GHz Radar - power tree and decoupling detail (rev 0.4 candidate, CD_006). Lists generated "
            "from system_topology.net. NOT simulation verified.", fontsize=14, weight="bold", va="top")
    nets = net_map()
    cinfo = {c["ref"]: c for c in comps}

    def members(net, skip=()):
        out = []
        for m in nets[net]:
            r = m.split(".")[0]
            if r in skip:
                continue
            v = cinfo[r]["value"].split("_")[0]
            out.append(f"{r} {v}{' DNP' if cinfo[r]['dnp'] else ''}")
        return sorted(set(out), key=lambda s: (re.sub(r"\d.*", "", s), int(re.search(r"\d+", s).group())))

    def chunk(lst, n=3):
        return "\n".join("  ".join(f"{x:<16}" for x in lst[i:i + n]) for i in range(0, len(lst), n))

    rails = [  # x, y, w, h, net, voltage
        (0.3, 9.5, 5.0, 3.8, "VIN_BARREL", "4.75-5.25 V"),
        (0.3, 4.5, 5.0, 4.4, "VIN_5V", "4.29-4.95 V"),
        (6.0, 12.2, 6.8, 2.7, "VB3_1V8", "1.800 V Buck3 (t=0)"),
        (6.0, 8.4, 6.8, 3.3, "VB2_1V0", "1.000 V Buck2 (t=2 ms)"),
        (6.0, 4.6, 6.8, 3.3, "VDD_3V3", "3.3 V Buck0 (t=5 ms)"),
        (6.0, 0.6, 6.8, 3.5, "VDD_1V2", "1.2 V Buck1 (t=5 ms)"),
        (14.0, 11.6, 7.0, 4.0, "VDD_1V8_RF", "1.8 V (1.71-1.90) via L6"),
        (14.0, 6.6, 7.0, 4.4, "VDD_1V0_RF", "1.0 V (0.95-1.05) via L5"),
        (22.0, 13.2, 5.7, 2.4, "VDD_1V8_VCO", "1.8 V via FB3"),
        (22.0, 10.2, 5.7, 2.4, "VDD_1V8_CLK", "1.8 V via FB4"),
        (14.0, 0.6, 7.0, 5.4, "VBUS_USB", "5 V host (U5 only)"),
        (22.0, 4.0, 5.7, 5.4, "N_D28", "damper mid-nodes"),
    ]
    for x, y, w, h, net, v in rails:
        if net == "N_D28":
            body = "N_D28: " + ", ".join(nets["N_D28"]) + "\nN_D29: " + ", ".join(nets["N_D29"]) + \
                   "\nN_D27/33/42/43/44: " + ", ".join(nets["N_D27"] + nets["N_D33"] + nets["N_D42"] + nets["N_D43"] + nets["N_D44"]) + "\nN_D79: " + ", ".join(nets["N_D79"]) + "\nN_DVCO: " + ", ".join(nets["N_DVCO"]) + "\nN_DCLK: " + ", ".join(nets["N_DCLK"]) + \
                   "\n\nInternal LDO / bandgap pins:\nVOUT_14APLL: " + ", ".join(nets["VOUT_14APLL"]) + \
                   "\nVOUT_14SYNTH: " + ", ".join(nets["VOUT_14SYNTH"]) + "\nVBGAP: " + ", ".join(nets["VBGAP"])
            box(ax, x, y, w, h, "Damper / LDO nodes", body, fc="#fff", fs=8)
            continue
        ls = members(net, skip=("U1",))
        u1b = [m.split(".")[1] for m in nets[net] if m.startswith("U1.")]
        body = chunk(ls) + (f"\nU1 balls: {','.join(u1b)}" if u1b else "")
        box(ax, x, y, w, h, f"{net}  {v}", body, fc="#fff6e0" if "V" in net else "#fff", fs=7.5)
    P2 = "#b22"
    for a, b in [((5.3, 11.4), (5.3, 8.9)), ((5.3, 6.7), (6.0, 13.5)), ((5.3, 6.7), (6.0, 10.0)),
                 ((5.3, 6.7), (6.0, 6.2)), ((5.3, 6.7), (6.0, 2.3)), ((12.8, 13.5), (14.0, 13.5)),
                 ((12.8, 10.0), (14.0, 8.8)), ((21.0, 14.4), (22.0, 14.4)), ((21.0, 12.6), (22.0, 11.4))]:
        ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=P2, lw=1.4))
    ax.text(5.35, 10.1, "D1 -> VIN_OR -> F1", fontsize=8, color=P2)
    ax.text(5.4, 7.2, "U2 VIN_B0..3/VANA", fontsize=8, color=P2)
    ax.text(12.85, 13.7, "L6", fontsize=9, color=P2); ax.text(12.85, 9.6, "L5", fontsize=9, color=P2)
    ax.text(21.05, 14.6, "FB3", fontsize=9, color=P2); ax.text(21.05, 12.0, "FB4", fontsize=9, color=P2)
    fig.savefig(os.path.join(HERE, "system_topology_p2.svg"))
    fig.savefig(os.path.join(HERE, "system_topology_p2.png"), dpi=110)
    plt.close(fig)
    shutil.copy(os.path.join(HERE, "system_topology_p1.svg"), os.path.join(HERE, "system_topology.svg"))
    shutil.copy(os.path.join(HERE, "system_topology_p1.png"), os.path.join(HERE, "system_topology.png"))


if __name__ == "__main__":
    write_netlist(os.path.join(HERE, "system_topology.net"))
    ok, rep = net_check()
    print("NET-CHECK (CD_006/CD_007/CD_008/CD_014, rev 0.5-draft)")
    for r in rep:
        print(" -", r)
    print("RESULT:", "PASS" if ok else "FAIL")
    if "--no-draw" not in sys.argv:
        draw()
    sys.exit(0 if ok else 1)
