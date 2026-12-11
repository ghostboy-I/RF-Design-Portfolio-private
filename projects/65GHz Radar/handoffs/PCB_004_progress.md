# PCB_004 progress (pcb-engineer, rev 0.5-draft)

Start: 42 unconnected, 1 clearance + 1 hole_clearance (C12/PMIC_SDA), parity 0 (from PCB_003).

| # | Step | Status |
|---|---|---|
| 0 | Install Freerouting 2.6.0 jar (github.com/freerouting/freerouting release, sha256 a2929fe3...5729 matches GitHub digest) at ~/opt/freerouting; system OpenJDK 27 | done |
| 1 | pcb004_01_dsn.py: lock all 4515 existing tracks/vias, export kicad/pcb/freerouting/radar65.dsn | done |
| 2 | Freerouting headless, import SES (pcb004_02_ses.py, refills zones) | in progress. Run1 (w 0.15, -mp 60, killed) and run2 (-mp 12): 21-24 unrouted, the 0.15 track + 2x0.10 clearance cannot pass the 0.30 gap between 0.35 via-in-pad lands. Run3 (DSN-only Default width 0.10, PWR clr 0.10): 15 unconnected, 36 PWR clearance outside U1_ESCAPE. Run4: PWR clr 0.12 |
| 2a | ROOT CAUSE of escape-rule 'priority' issue: radar65.kicad_dru had no units; KiCad 10 rejects the file and kicad-cli DRC silently ran with no custom rules. pcb004_00_dru_units.py adds 'mm' (values unchanged) | done |
| 3 | Escape-rule priority + C12/PMIC_SDA fix | pending |
| 4 | DRC/ERC, outputs | pending |

Resume here: step 2 run4 (pcb004_01_dsn.py, then java -jar ~/opt/freerouting/freerouting-2.6.0.jar -de radar65.dsn -do radar65.ses -mp 20 in kicad/pcb/freerouting; then pcb004_02_ses.py into a scratch copy and DRC).
