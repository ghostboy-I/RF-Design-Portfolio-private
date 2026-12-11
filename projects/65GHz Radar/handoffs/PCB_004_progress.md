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
| 3 | C12/PMIC_SDA (via-in-pad U2.6 vs C12 pad 2 GND, B.Cu); GND L2/L6 cluster split | pending |
| 4 | DRC/ERC, outputs | pending |

Resume here: board currently has the 11 nets RIPPED (unrouted). Run freerouting on kicad/pcb/freerouting/radar65.dsn (-mp 8), then python3 pcb004_02_ses.py (imports + refills zones), DRC.
