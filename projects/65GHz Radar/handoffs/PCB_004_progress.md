# PCB_004 progress (pcb-engineer, rev 0.5-draft)

Start: 42 unconnected, 1 clearance + 1 hole_clearance (C12/PMIC_SDA), parity 0 (from PCB_003).

| # | Step | Status |
|---|---|---|
| 0 | Install Freerouting 2.6.0 jar (github.com/freerouting/freerouting release, sha256 a2929fe3...5729 matches GitHub digest) at ~/opt/freerouting; system OpenJDK 27 | done |
| 1 | pcb004_01_dsn.py: lock all 4515 existing tracks/vias, export kicad/pcb/freerouting/radar65.dsn | done |
| 2 | Freerouting headless (-mp 60), import SES | in progress |
| 3 | Escape-rule priority + C12/PMIC_SDA fix | pending |
| 4 | DRC/ERC, outputs | pending |

Resume here: step 2 (run java -jar ~/opt/freerouting/freerouting-2.6.0.jar -de radar65.dsn -do radar65.ses -mp 60 in kicad/pcb/freerouting).
