# 65GHz Radar: index (read this first)

The one current file for each question. Gates, open issues and status are in `project_state.json`, which is authoritative.
Do **not** list or grep `ltspice/*/logs`, `ltspice/*/netlists`, `ltspice/*/data` or `openems/` output unless the task needs a specific run.

| Question | Current file | Superseded / archive (skip by default) |
|---|---|---|
| Status, gates, open issues | `project_state.json` | Obsidian `65GHz Radar - Open Issues Log` |
| Requirements (REQ-xxx) | `requirements/requirements.md` | |
| Architecture choice | `research/research_report.md`, supervisor: `research/res009_supervisor.md` | other `research/*.md` |
| Decisions (dated, user-approved) | `design_decisions.md` | |
| Schematic intent, nets | `circuit_design/schematic_design.md`, `circuit_design/system_topology.net` | |
| Calculations | `circuit_design/component_calculations.md` | |
| BOM | `circuit_design/component_selection.csv` | |
| SPICE netlist (PDN) | `circuit_design/pdn.cir` (CD_019, sha256 bccc9751…) | `ltspice/pdn0x/` |
| Latest simulation results | `ltspice/simulation_results_sim010.md` (S1 supervisor, top "Completion" section) | `ltspice/simulation_results.md` (SIM_005 PDN baseline, still the PDN record), `simulation_results_sim006-009.md` |
| Antenna / EM | `research/antenna_research_report.md`, `openems/` reports | |
| PCB | `kicad/pcb/radar65.kicad_pcb`; in progress: `handoffs/PCB_004_progress.md`; manual routing of last 9 nets: `docs/manual_routing_9.md` | |
| ERC/DRC | `verification/*_report.rpt` | |
| Latest handoff per discipline | `handoffs/` (highest number: CD_019, SIM_010, PCB_004) | older handoffs |
| Bring-up, PC setup | `docs/bringup_procedure.md`, `docs/pc_setup_and_operation.md` | |
| Learning | `learning/learning_resources.md` | |
| Full-board views | `docs/diagrams/system_connectivity.png`, `ltspice/full_board/full_board.asc`, `docs/3d/` | |

Maintenance: when a newer report supersedes a file, update this table in the same commit. After every `project_state.json` change, run `python3 tools/engineering/sync_open_issues.py "projects/65GHz Radar"`.
