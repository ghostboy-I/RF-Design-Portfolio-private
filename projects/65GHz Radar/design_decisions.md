# Design Decisions

| Date | Rev | Decision | Rationale | Evidence | Approved by |
|---|---|---|---|---|---|
| 2026-12-03 | 0.2 | Range: two firmware-selectable modes — Near (TI reference, ≈8 m, 8.4 cm) and Far (≈18 MHz/µs slope, 20 m, ≈26 cm) | TI reference Rmax ≈8.1 m fails 20 m; user wants both | research/research_report.md (U-9) | User |
| 2026-12-03 | 0.2 | FCC: peak EIRP ≤ 10 dBm via TX back-off in all modes | FCC 15.255(c)(2) general limit; simplest path | research/research_report.md | User |
| 2026-12-03 | 0.2 | Architecture A: clone of TI IWR6843AOPEVM — 5 V → LP87524J PMIC, LC filters, RF rail 1.0 V LDO-bypass, CP2105 USB-UART, 16 Mbit QSPI flash, 40 MHz crystal | TI-proven PDN meeting tight RF ripple limits; lowest risk | research/research_report.md | Orchestrator (G2) |
| 2026-12-03 | 0.2 | Simulation approach: LP87524J has only SIMPLIS models → simulate it as a behavioural switching source (datasheet frequency/ripple) driving the real LC filters and decoupling; compare to datasheet Table 7-2 ripple limits | No LTspice/PSpice model for the PMIC | Haiku model survey 2026-12-03 | Orchestrator |
| 2026-12-03 | 0.3 | Replace IWR6843AOP with IWR6843 + PCB patch antenna arrays (single chip, 3TX/4RX). Goals: range margin, angular resolution, portfolio. Supersedes Architecture A antenna/stack-up; PDN approach likely reusable | User request | — | User |
| 2026-12-03 | 0.3 | Antenna Architecture A (TI ISK-style MIMO): 4 RX λ/2, 3 TX λ pitch with TX2 elevation offset; custom series-fed columns (6-patch RX, 4-patch TX); 12 virtual channels; TDM-MIMO, no TX beam steering | Meets REQ-001c at broadside, keeps elevation; best range gain (+3 to +6.5 dB est.) | research/antenna_research_report.md | User + Orchestrator (G2) |
| 2026-12-03 | 0.3 | Substrate: Rogers RO4835IND LoPro 4 mil on L1, hybrid with FR-4, ≥4 layers, immersion silver | Proven on TI ISK | antenna_research_report.md | User |
| 2026-12-03 | 0.3 | PDN: LP87524J architecture from RES_001 carried over (same rails/ripple limits); AOPEVM layout not reused (different ball map) | RES_002 PDN check | antenna_research_report.md | Orchestrator |
| 2026-12-03 | 0.3 | Add 60 GHz S11 test coupons/launches for possible lab measurement | User may have lab access | — | User |

| 2026-12-03 | ANT-1 antenna bandwidth: user chose Option A + D (RES_003). Keep Mode N 8.4 cm; REQ-001a relaxed to S11 ≤ −4 dB for Mode N only (Mode F stays ≤ −10 dB); per-board chirp start-frequency calibration; run stagger-tune experiment (EM_002). VNA unknown: plan both coupon and corner-reflector calibration. | User |
| 2026-12-03 | CD_003 review (user): PDN-3 accept 236 uF on Buck2 pending TI E2E confirmation + stability check in sim; I2C VSET boot write REJECTED (no firmware dependency for rail limits) -> CD_004 redesign; supply 5 V >=2 A barrel jack, USB data/UART only. | User |
| 2026-12-03 | CD_004 review (user): C27 fitted (Buck2 336 uF); Buck3 203.8 uF approved; both pending TI E2E + PDN-S13 stability. Fallback chirp (ADC start 13 us, ramp 47 us, 8.4 cm kept, 1.16x coarser velocity res) pre-approved if EM_003 fails. | User |
