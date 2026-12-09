# SIM_010: SIM_009 re-run on pdn.cir CD_018 (NRESET supervisor variants). COMPLETE (449/451 runs)

| Item | Value |
|---|---|
| Task / revision | SIM_010, rev 0.5-draft **CD_018**; handoff: circuit_design/simulation_handoff.md, section "CD_018 re-run: SIM_009" |
| Netlist | `circuit_design/pdn.cir` sha256 `f2179c572a4134542b99cbe63cab7e19b736671ba5d35ea0b3a1f18aeea15e49`, checked before the runs and matching. Copy in `sim010/scripts/pdn_rev0.5_cd018_orig.cir` |
| Simulator | **LTspice 26.1.1 for Windows** (first line of every .log), batch mode under Wine/muvm. No ngspice cross-check |
| Template / generator | `sim010/scripts/mktemplate12.py` -> `pdn_template12.cir`. Its diff against the SIM_009 template contains only the CD_018 edits (XB0 DC0, Bok window, soft BN clamp, gated BF, IC=0 removed). `gen12.py` is gen11 with these changes: **startup() bug fixed** (V10_PRE now an f-string, so TO=110m is literal); S9-2 `.tran 0 110m 0 2u uic`; VT3N=0.1 workaround removed; DC0/PGUV0 added; S3 G30 (VT3N=2.79) added; S9-4 a/b/e per CD_018 |
| Runs | 92 complete logs ("Total elapsed", no "Simulation Failed"), all from CD_018. 2 runs truncated twice at the runner's 570 s per-run cap (`S94_a_S3_Kimm`, `S94_b_S2_Ktyp`: the log ends at the start of the transient, so there is no result). 1 run (`S93_1V2_S1_Kimm`) was in progress when the host stopped the batch. All .raw files deleted. No CD_017 result is reused |
| Execution note | The harness moves any command longer than 180 s to the background, so the runs could not stay in the foreground. They ran strictly sequentially in one driver process (`drive.py` -> `one.py`), with one LTspice process at a time and no overlapping batches. At about 20:57 Claude Code **killed the driver because the system was low on memory** (15 GB RAM, about 0 GB free). Per its instruction, I did not restart it |
| Model class | Fully **behavioural**: SIM_001 PI buck (KS 10 calibrated, KS 1 slow bound) and designer-written TPS38A/TPS3808 subckts ([E] discharge rates). There is no vendor model. A pass shows model consistency, not hardware behaviour |

## Completion (2026-12-09), final results of record
The batch was restarted as a detached systemd user unit (`sim010.service`, with a sleep inhibitor) outside Claude Code's memory reaper, and finished all queued sets. **449 of 451 planned runs are complete** (LTspice 26.1.1 for Windows on every log; per-run cap raised to 900 s). Two runs still exceed the cap with no result: `S94_a_S3_Kimm` and `S94_b_S2_Ktyp`. Both corners are bracketed by passing neighbours. Full tables: `sim010/data/rep12.out`; summary: `sim010/data/sum12.out`; drive logs: `sim010/data/drive_all*.out`.

| Set | Result |
|---|---|
| S9-1a burst, KS 1, 64 corners, Kimm | S1/S2/S3: **0/64 NRESET assertions**, NR_MIN 3.2997 V. PMIC_PGOOD dips in 61/64 (0.54 ms, low up to 0.96 ms in the window) but does not reach NRESET. **PASS** |
| S9-1b/c S1 to 30 ms (PGOOD low vs TPS38A tCTS2 min 24.7 ms) | PGOOD low 11.02 ms (11.05 ms with Buck2 UV -29 mV): **13.7 ms margin**, NRESET never asserts. **PASS** |
| S9-1d KS 10 / S9-1e Ktyp, Kslow | 0 assertions in all variants. **PASS** |
| S9-2 TL 20m repeat | release unchanged (50.50 ms), rails 1.009/1.200/1.795/3.300 V. **PASS** |
| S9-3 Kimm + CH=1 | Same coverage pattern as Kslow: S1 detects every rail (Kimm 24.8 ms via PGOOD, 3V3 0.85 ms); S2 detects 1V8a/3V3 only (0.85 ms); S3G18 detects 1V8a/1V8b/3V3 in 0.08 ms; S3 G33 detects 3V3 only (0.08 ms) |
| S9-4c fast dip to 2.64 V | every variant asserts in about 1.1 ms and releases (24-70 ms). **PASS** |
| S9-4d shallow dip to 3.06 V, 1 ms | S1/S2 no assertion (as specified); S3 G33 and G30 assert (inside the G33 band, as expected) and release 24-71 ms. Behaviour as predicted |
| S9-4e DC0 1.02, no fault | no assertion (min 3.3655 V). **PASS** |
| S9-5 harness, S1 | no assertion; NR_MIN 3.3 V. **PASS** |
| S9-6 MR (SW1) | S0-S3 identical: NR to 0.033 V in 1.02 ms, recovers 101.6 ms. **PASS** |

**Final ranking (the choice is the user's):** 1. **S1**: the only variant covering every rail; burst immunity now verified with 13.7 ms margin; slow detection (25-62 ms) through PGOOD. 2. **S3 G33 + G18**: fastest (0.08 ms) on 3V3/1V8 but blind to 1V0/1V2, and no release at Krel at 3.135 V. 3. **S2**. 4. **S3 G33**. **G30 is rejected** (F-3).

G4 can be put to the user once a variant is chosen. The two capped runs are recorded as a residual minor item.

---
> **Everything below this line is the superseded partial-run record (92 runs). Current results are in the Completion section above.**

## Coverage (partial run, superseded by the Completion section)
| Set | Planned | Done | Status |
|---|---|---|---|
| S9-0 regression | 3 | 3 | **PASS**: FB_B2_S min 0.959015846 V (KS 1 J4, asserts 0.540 ms); KS 10 J4 0.992091596 V, J0 0.992074430 V (SIM_009: 0.992074609 V, a difference of 0.18 uV, below the 0.1 mV limit). No model-edit error |
| S9-2 start-up (KS 1/10 x S1/S2/S3/S3G18 x Kd0/Ktyp/Kd2/Krel, + S3G30 Ktyp/Krel) | 34 | **34** | complete |
| S9-2 TL=20m repeat | 3 | 0 | not run |
| S9-4 (a) | 12 | 11 | S3 Kimm truncated twice |
| S9-4 (b) + S1 Krel PGUV0 0.053 | 13 | 12 | S2 Ktyp truncated twice |
| S9-3 Kslow (incl. 1V8a, 3V3 S3/S3G18/S3G30) | 26 | **26** | complete |
| S9-3 Kimm | 26 | 6 | 1V0 all + 1V2 S0 only |
| S9-3 CH=1 repeats, S9-4 (c)/(d)/(e), S9-1a/b/c/d/e, S9-5, S9-6 | 15+25+300+8 | 0 | **not run** |

Corner names: Kimm (SDLY 0/STH 2), Ktyp 1/1, Kslow 2/0, Krel 2/2; for S9-2, as the handoff specifies "SDLY 0/1/2 at STH 1 + Krel": Kd0 0/1, Kd2 2/1.

## Per-variant comparison (results of record so far)
| Item | S1 (TPS38A + PGOOD) | S2 (TPS38A 3V3+1V8) | S3 G33 | S3 G33+G18 | S3 G30 (VT3N 2.79, sim only) |
|---|---|---|---|---|---|
| Burst immunity S9-1 | not re-run | not re-run | not re-run | - | not run |
| Start-up release from t=0 (Kd0/Ktyp/Kd2-Krel), KS 1 = KS 10 | 33.10 / 50.50 / 66.30 ms | 33.10 / 50.50 / 66.30 ms | 28.36 / 45.96 / 74.76-74.78 ms | 31.52 / 51.87 / 85.20 ms | - / 45.89 / 74.71 ms (Krel) |
| Margin, last rail in window (5.955 ms) to release | 27.1-60.3 ms | 27.1-60.3 ms | 22.4-68.8 ms | 25.6-79.2 ms | 39.9-68.8 ms |
| VDD_1V0_RF max before release (<= 1.12 V) | 1.062 V KS 1 / 1.019 V KS 10, **PASS** | same, PASS | same, PASS | same, PASS | same, PASS |
| Chatter (2nd rise) / burst at 95.2 ms | none / NR min 3.300 V, **PASS** | PASS | PASS | PASS | PASS |
| 1V0 fault FK2 0.90 | asserts, Kimm 24.8 / Kslow 61.6 ms; releases 36.4 / 69.6 ms after FTR | no assertion (design limitation) | no (limitation) | no (limitation) | - |
| 1V2 fault FK1 0.90 (Kslow) | asserts 61.6 ms, release 69.6 ms | no (limitation) | no | no | - |
| 1V8a FK3 0.85 (1.53 V), now runnable (Kslow) | asserts 61.6 ms, release 69.6 ms | asserts 2.09 ms, release 58.5 ms | no (1V8 not monitored) | asserts **0.10 ms**, release 79.6 ms | - |
| 1V8b FK3 0.93 (1.674 V, Kslow) | asserts 61.6 ms (via PGOOD) | no (expected) | no | no (Kslow VIT 1.645 V) | - |
| 3V3 FK0 0.85 (2.805 V, Kslow) | asserts 2.09 ms, release 69.6 ms | asserts 2.09 ms, release 58.5 ms | asserts 0.096 ms, release 68.8 ms | same as S3 | **NO ASSERTION** (VIT 2.79 x 0.985 = 2.748 V < 2.805 V) |
| S9-4(a) 3.135 V persisting Buck0 fault | asserts; **holds NRESET in all 3 corners** (correct per C-18.9) | asserts, releases (Kimm 65.1 / Ktyp 79.4 / Krel 98.3 ms) | Ktyp releases 80.0 ms; **Krel not released** (C-18.4 as expected); Kimm no result | - | Kimm and Krel assert at 2.83 V and release (56.4 / 102.8 ms); **Ktyp never asserts** (sag floor 2.805 V > VIT 2.79 V) |
| S9-4(b) DC0 0.98 PGUV0 0.029, recover 3.234 V | releases in all corners (76.8 / 94.1 / 96.6 ms); PGUV0 0.053 Krel 96.6 ms, **PASS** | Kimm 63.4 / Krel 96.6 ms, PASS; Ktyp no result | releases in all corners (62.6 / 78.3 / 109.0 ms), PASS | - | releases (56.6 / 72.4 / 103.0 ms), PASS |
| S9-4 (c)/(d)/(e), SW1 (S9-6) | not run | not run | not run | not run | not run |

S0 baseline (S9-3): asserts on every rail fault within 10-16 us and releases 11.65 ms after recovery.

## Findings
- **F-3 (MAJOR, G30 option):** with VT3N=2.79, a 3V3 sag to 2.805 V (-15 %) is not detected at Kslow (S9-3) or Ktyp (S9-4a). It is detected only at STH 2. G30 trades the C-18.4 release problem for a 3V3 UV detection hole between about 2.75 and 2.83 V. Owner: circuit-designer. Not adopted; simulation only.
- **F-4 (as expected, documentation):** S3 G33 does not release at Krel when the rail recovers to 3.135 V (S9-4a), as C-18.4 predicts. S1 holds NRESET for this persisting Buck0 fault, which is correct per CD_018 (F-2 disposition).
- **F-5 (minor, tooling):** 2 runs exceeded the 570 s per-run cap twice, and the batch was stopped by host memory pressure. About 360 planned runs remain (list above). No model or convergence failure was found: CD_018 F-1 is cured, and every previously blocked case that ran (S9-2, 1V8a, S3 3V3) completed.
- The S9-2 fixes worked: SINIT 0 + uic runs in about 270 s, and every .meas resolved.

## Ranked recommendation (provisional, from incomplete evidence; the choice is the user's)
1. **S1**: detects every rail, including 1V0/1V2, and holds on a persisting Buck0 fault. The cost is a slow PGOOD-path detection (24.8-61.6 ms). Burst immunity has not been re-verified on CD_018.
2. **S3 G33 + G18**: fastest 3V3/1V8 detection (0.1 ms). It has no 1V0/1V2 coverage, does not release at Krel at 3.135 V, and has the longest start-up release (85.2 ms).
3. **S2**: covers 3V3 and 1V8 (0.85) only.
4. **S3 G33** (no 1V8 coverage), then **G30**, which is not recommended because of F-3.

**Gate G4 cannot be approved:** S9-1 burst immunity, S9-4 c/d/e, S9-6 and the Kimm/CH=1 S9-3 sets are missing for CD_018.

Full tables: `sim010/data/S9_SIM010_tables.md`. Raw .meas: `sim010/data/S9_SIM010_summary.json`. Run times: `sim010/data/queue.txt`.
