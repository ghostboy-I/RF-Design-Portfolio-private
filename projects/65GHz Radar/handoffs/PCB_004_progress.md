# PCB_004 progress (pcb-engineer, rev 0.5-draft)

Start: 42 unconnected, 1 clearance + 1 hole_clearance (C12/PMIC_SDA), parity 0 (from PCB_003).

| # | Step | Status |
|---|---|---|
| 0 | Install Freerouting 2.6.0 jar (github.com/freerouting/freerouting release, sha256 a2929fe3...5729 matches GitHub digest) at ~/opt/freerouting; system OpenJDK 27 | done |
| 1 | pcb004_01_dsn.py: lock all 4515 existing tracks/vias, export kicad/pcb/freerouting/radar65.dsn | done |
| 2 | Freerouting headless, import SES (pcb004_02_ses.py, refills zones) | in progress. Run1 (w 0.15, -mp 60, killed) and run2 (-mp 12): 21-24 unrouted, the 0.15 track + 2x0.10 clearance cannot pass the 0.30 gap between 0.35 via-in-pad lands. Run3 (DSN-only Default width 0.10, PWR clr 0.10): 15 unconnected, 36 PWR clearance outside U1_ESCAPE. Run4: PWR clr 0.12 |
| 2a | ROOT CAUSE of escape-rule 'priority' issue: radar65.kicad_dru had no units; KiCad 10 rejects the file and kicad-cli DRC silently ran with no custom rules. pcb004_00_dru_units.py adds 'mm' (values unchanged) | done |
| 2b | Run4 (PWR 0.12): clean clearance, 18 unconnected; applied to board. SES import note: '23 items skipped' warning is benign (all layers/vias import). | done |
| 2c | pcb004_03_rip.py: ripped 237 PCB_003 stub segments on 11 low-speed nets (SOP0/1, SUP_SENSE1, UART_CLI_TX/RX_U5, PGOOD_GPIO, UART_DATA_TX, JTAG_TCK, QSPI_CS_N, QSPI_D3, QSPI_D1_F); via-in-pad kept. Run5/6 timed out (fallback strategy) at 15 unrouted; run7 -mp 8 | in progress |
| 2d | A* finish (pcb004_04_route.py wrapper of pcb003_03_route, unique group per run; pcb004_05_prune.py DRC gate; pcb004_07_seq.py one net per run). Found: router diagonal steps give 0.0953 < 0.10 inside U1 box (C_IN 0.11 default, 0.10 optional); prune log lines were masked by SWIG leak spam (fixed). U5_VBUS F.Cu loop rerouted (pcb004_06_rip_local.py) to free U5.12/13. Routed: VIN_5V, U5_VBUS, UART_CLI_TX_U5, VDD_3V3 x2, SOP0, SOP1 | done |
| 2e | GND split = C32.2 (B-side VDD_1V0_RF decap) GND stub ended on an F-L2 microvia (never reached L6/L2 via B). pcb004_08_gnd.py: through via 0.40/0.20 at (121.41, 122.99) + 0.6 mm B.Cu 0.25 track. GND unconnected cleared | done |
| 3a | C12 moved -0.15 mm in x (pcb004_09_c12.py, track ends follow): C12/PMIC_SDA clearance + hole_clearance resolved | done |
| 3b | USB_DM J1.A7: via-in-pad attempts shorted USB_DP (L3) / UART_CLI_TX (B.Cu) under the pad; reverted. Needs manual rework of DP/UART_CLI_TX at J1 | open |
| 3c | SOP1 detour removed and SOP0/SOP1 rerouted at C_IN 0.125 (router 0.10 gives 0.0953 between parallel staircases); VDD_3V3, VDD_1V8_RF (FB3-FB4) relinked; QSPI_D1 ripped locally; freerouting run8 (-mp 6): UART_DATA_TX, VDD_1V8_RF done | done |
| 3 | Remaining 9: JTAG_TCK, PGOOD_GPIO, QSPI_CS_N, QSPI_D1, QSPI_D1_F, QSPI_D3, SUP_SENSE1, UART_CLI_RX_U5, USB_DM | stopped: A* and freerouting cannot reach them without rerouting neighbours (GUI) |
| 4 | pcb004_12_widen.py: 390 segments 0.10 -> 0.15, 68 kept at 0.10 (~163 mm, kicad/reports/pcb004_widen.json); dru units also in kicad/project; ERC 0 err/5 warn; DRC 9 unconnected, 0 clearance/hole/short, parity 0; BOM, positions, Gerbers, drill regenerated; fabrication_notes.md updated | done |

Resume here: PCB_004 handed off (requires_review). Next: interactive routing of the 9 items (see handoffs/PCB_004.json), then rerun pcb004_12_widen.py, ERC/DRC, export_bom.py.
