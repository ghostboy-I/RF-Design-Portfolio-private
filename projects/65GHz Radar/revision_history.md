# Revision History

| Rev | Date | Change | Invalidated gates | Author |
|---|---|---|---|---|
| 0.1 | | Initial concept | — | orchestrator |

## 0.1 — 2026-12-03
- Requirements created; G1 approved by user. Band 60–64 GHz (IWR6843AOP), US/FCC 15.255, TI defaults.
- 0.2 — 2026-12-03: RES_001 complete. REQ-005/006 changed to two range modes; REQ-018 10 dBm EIRP. Architecture A selected. G2 approved.
- 0.3 — 2026-12-03: Architecture change to IWR6843 + PCB patch arrays. G2 reset to pending; CD_001 stopped before completion (no circuit artifacts approved). RES_001 PDN/rail findings likely still valid (same die), to be confirmed.
- 0.3 — 2026-12-03: RES_002 complete; antenna Architecture A, RO4835 4 mil, test coupons. G2 approved.
- 2026-12-03: Deleted partial CD_001 (AOP-based, unreviewed) circuit_design files at user request.
- 2026-12-03: User requested simulations before G3 approval to settle ANT-1/PDN-2. SIM_001 (LTspice PDN) and EM_001 (openEMS line/patch/column) run as pre-G3 exploratory evidence; G3 still pending.

- 2026-12-03 (rev 0.3): REQ-001a reworded for Mode N (user decision, RES_003); U-14 added.
- 2026-12-03: CD_003 rev 0.4 candidate received (not verified). User rejected FW-2 VSET write; CD_004 opened.
- 2026-12-03: CD_004 rev 0.4 candidate (no-firmware rails, barrel 5 V, 2-section feeds). C27 fitted by orchestrator per user decision.
- 2026-12-04 (rev 0.4 candidate, CD_005): PDN: L5 40 nH XGL4020-400MEC, L6 SRP4021HMT-R15M, new buck-node dampers C28+R93 / C29+R94 (Buck2 436.4 uF, Buck3 303.8 uF), pdn.cir updated (C27 comment fixed), absolute Zout targets, chirp-line rule, TI E2E draft adds max Cout + ILIM. Antenna: RX QWT restored, TX 2-section kept, all patch L +22 um, Mode N fallback chirp adopted, back-off 16 dB confirmed at G_TX,max 12.3 dBi. **Invalidates:** SIM_002 PDN results for the changed network (SIM_003 required) and EM_003 column results at the old lengths and the RX 2-section feed (EM_004 required). G3/G4 stay pending. Not simulation verified.
| 0.4 | 2026-12-06 | G3 + G4 approved by user (CD_009 design, SIM_005 PDN, EM_005 antennas). Accepted exceptions: PDN-5, PDN-3, TH-1 duty limit, CAL-1 per-board calibration. | User |
- 0.5-draft — 2026-12-06: CD_014 (circuit-designer). CP-2 fixed (user-approved): U5 CP2105 self-powered, regulator bypassed (DS Fig 9): VDD/REGIN/VIO = VDD_3V3, VREG_CP deleted, C80/C81/C82 and R44 moved to VDD_3V3; USB no longer enumerates with J2 off (accepted). Minor (USB-UART only): G3 delta re-review, G4 unaffected, G5 KiCad nets to update (kicad/ not touched). LC-1/LC-2 remote-sense / 2 oz assessment (C-16) and pdn.cir CD_014 sense variants (default = CD_008 electrically) for SIM_006; no schematic change for sense. Adopting remote sense would be significant (G3 and G4 reset for PDN).
- 0.5-draft — 2026-12-09: CD_019 (circuit-designer). **NRESET supervisor S1 adopted** (user decision 2026-12-09, SIM_010). Schematic change: U2 PGOOD pin 16 moved from NRESET to new net PMIC_PGOOD; NEW U6 TPS38A010122DSKRQ1, R110 10 k, R111 0R, R112 267 k, R113 100 k, C100 10 nF, C101 330 nF, C102/C103 33 nF, C104 100 nF, TP16; new nets PMIC_PGOOD, PGOOD_GPIO (U1 H13), SUP_SENSE1, SUP_CTS1, SUP_CTS2, SUP_CTR1, SUP_CTR2. S2/S3 superseded (R114, R115, U7, C105, C106 retired, not fitted). pdn.cir: SUPV default 0 -> 1 only (sha256 bccc9751...; S1 electrically identical to SIM_010 SUPV=1, SIM_010 S1 results stand). system_topology.net regenerated (gen_topology.py, net-check PASS). Invalidated: **G5** (kicad/pcb/radar65.kicad_pcb lacks the 11 new parts and has U2.16 on NRESET; PCB update required). G3 delta review needed for the adopted parts; G4 not invalidated (no electrical difference from SIM_010 S1). kicad/ not touched.
