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
