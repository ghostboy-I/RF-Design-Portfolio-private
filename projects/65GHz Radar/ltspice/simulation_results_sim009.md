# SIM_009 - NRESET supervisor variants S1 / S2 / S3 (simulation only, no part adopted)

> **SUPERSEDED** by `simulation_results_sim010.md` (CD_018/CD_019 netlist). Kept for traceability; see `INDEX.md`.

| Item | Value |
|---|---|
| Project / task | 65GHz Radar, SIM_009 (handoff: circuit_design/simulation_handoff.md, "CD_017 test list: SIM_009") |
| Circuit revision | 0.5-draft, **CD_017**, `circuit_design/pdn.cir` sha256 `4a10aaa9f306dd37792ef1992118aca2544d92ff92527648ae92581129eebc40` (checked before the runs; copy in `sim009/scripts/pdn_rev0.5_cd017_orig.cir`) |
| Copper | Variant **Vb** (RS1=0 RS2=0 RPCB10V=0.289m RPCB12V=0.85m) |
| Simulator | **LTspice 26.1.1 for Windows** (first line of every .log), batch mode under Wine/muvm via `tools/ltspice/run_simulation.py`. No ngspice cross-check. |
| Runs | 331 single-point netlists (no `.step`), strictly sequential, one LTspice process at a time. Every log contains "Total elapsed" and none contains "Simulation Failed". 0 crashes/re-runs. All .raw files deleted. Plus 4 labelled diagnostic runs (`sim009/diag/`, not results). |
| Template | `sim009/scripts/pdn_template11.cir` from `mktemplate11.py` (the SIM_008 `mktemplate10.py` method applied to CD_017; parameterisation only). Supervisor subckts, Bok/Bng/Bdb and the fault hooks are copied verbatim. Generator: `gen11.py` (SIM_008 gen08/gen10 corner sets and stimuli); runner: `one.py` (SIM_008) + `chunk.py` / `runall.sh` |
| Evidence | `sim009/netlists/`, `sim009/logs/`, `sim009/data/S9_SIM009_summary.json` (all .meas), `sim009/data/S9_SIM009_tables.md`, `sim009/data/queue.txt` (run times) |

**Model classification.** Every element this task depends on is **behavioural**. The LP87524J buck model is the SIM_001 voltage-mode PI (KS 10 is calibrated; KS 1 is the slow bound). The TPS38A-Q1 (TPS38CH) and TPS3808-Q1 subckts were written by the designer from SNVSBI8E / SBVS085J equations, the discharge rates are [E], and no TI SPICE model exists (RES_009). The IWR6843 loads are behavioural current sources. A pass here shows the model is consistent with itself. It is not proof of how the hardware behaves.

## 0. Blocking model defect (read first)

**F-1 (MAJOR, blocks S9-2, part of S9-3, all of S3 in S9-4, and G33 vs G30).** The TPS3808 subckt transient filter `BN 0 N I=V(F)*u(1.5-V(N))/{TW}-(1-V(F))*V(N)*1e6` uses a hard `u()` clamp with a slope of up to 5e5 V/s (TW = 2 us). Once a TPS3808 SENSE input stays below VIT for longer than TW, N sits on the 1.5 V clamp and LTspice's timestep collapses.
- The Normal solver gives `Time step too small; time = 0.00127368, timestep = 1.25e-18: trouble with instance "xu6c:BN"`, then "Simulation Failed" (`sim009/diag/D1_*.log`). Note that this log still contains "Total elapsed", so a completeness check on "Total elapsed" alone would accept it. one.py/sum11.py now also reject "Simulation Failed".
- In other cases the run stalls without output, e.g. at 1.2529 ms with dt = 1.6e-16 s, and a 340 MB .raw after 9 min (`diag/D3_*`, killed).
- `solver=alt`, `method=trap`, `reltol=1e-3`, `trtol=7`, `abstol/chgtol`, no `cshunt`, and max step 200 n / 1 u / 5 u were all tried. None of them cures it.
- **XU6C and XU7 are instantiated in every variant.** Only their outputs are gated by `SUPV` / `S3G18`, so the defect hits every SUPV value:
  - XU7: SENSE = VDD_1V8_RF, VIT 1.645 / 1.67 / 1.695 V.
  - XU6C: SENSE = VDD_3V3, VIT = VT3N.
- **Localised (diagnostic only, not adopted).** I replaced the clamp in a scratch copy with `V(F)*min(1,max(0,(1.5-V(N))*20))/{TW}`. With that change, S3 3V3-fault Kslow asserts at 1.096 ms and runs to 8 ms in 20 s (`diag/D2`), the 1V8a fault runs (`diag/D4`), and start-up gets through 12 ms in 28 s.
- The handoff requires asking before touching state-node time constants, and the subckts must not be edited, so **no SIM_009 result uses a modified model.**
- **Workaround used (test-bench parameter, labelled in every affected netlist):** for SUPV 0/1/2 I set `VT3N=0.1`. The XU6C output is already disabled by SV for these variants, so this keeps the disabled part quiet and has no electrical effect on NRESET. XU7 cannot be neutralised by any parameter (its VIT is fixed in the instance line).

**Not runnable on CD_017 because of F-1:**
- S9-2, all of it: start-up holds 3V3 and 1V8 below the TPS3808 thresholds during the ramp. In addition, the DC operating point fails at t = 0 in `xu6a:BS` with SINIT=0, the same kind of problem SIM_008 reported for the NG node. With `uic` it then stalls in BN.
- S9-3 1V8a (FK3=0.85, 1.53 V) in all variants.
- S9-3 1V8b at Kimm (XU7 VIT 1.695 V > 1.674 V).
- S9-3 3V3 for S3 / S3G18.
- S9-4 for S3, so there is **no G33 vs G30 result**.

## 1. Results per scenario

### S9-0 regression (SUPV=0) - PASS
| Run | SIM_008 | SIM_009 |
|---|---|---|
| KS 1, J4, TDG 4u | asserts at 539.4 us (1.57 V), FB_B2_S min 0.959015846 V | asserts at 540.2 us (0.65 V level), FB_B2_S min **0.959015846 V** (identical) |
| KS 10, J4 / J0 | no assertion, 0.992091596 / 0.992074549 V | no assertion, 0.992091596 / 0.992074609 V (difference 0.06 uV) |

There is no model-edit error: CD_017 with SUPV=0 and default hooks reproduces CD_016.

### S9-1 burst dips (SCEN 3 bench, TDG 4u, `.ic V(DB)=20m V(NRESET)=3.3`, SINIT=1, 1.5 ms)
| Set | Variant | Corner | n | NRESET asserts | NR_MIN worst | PMIC_PGOOD asserts (status) | PGOOD falls at |
|---|---|---|---|---|---|---|---|
| S9-1a KS 1, 64 corners | S1 / S2 / S3 | Kimm | 64 each | **0 / 0 / 0** | 3.2997 V (all) | 61/64 each (as predicted) | 0.539-0.548 ms |
| S9-1e KS 1, 8 worst | S1 / S2 / S3 | Ktyp, Kslow | 8 each | 0 | 3.2997 V | 8/8 | 0.539-0.540 ms |
| S9-1d KS 10, 8 worst | S1 / S2 / S3 | Kimm | 8 each | 0 | 3.3000 V | 0/8 (as predicted) | - |

**PASS for S1, S2 and S3 at every corner run.** By contrast, the SIM_008 baseline (SUPV 0) asserts at 61/64. The PMIC PGOOD dip still happens, but only S1 consumes it.

### S9-1b / S9-1c S1 extended to 30 ms (chirps continue)
| Set | Runs | NR_MIN | PMIC_PGOOD low | Re-release | Margin to tCTS2 min 24.7 ms |
|---|---|---|---|---|---|
| S9-1b KS 1, 8 worst corners, Kimm + Ktyp | 16 | 3.2997 V | **11.018-11.020 ms** (one low per run) | 11.557-11.559 ms | **13.68 ms** |
| S9-1c same, Buck2 UV -29 mV override, Kimm | 8 | 3.2997 V | 11.045 ms (asserts earlier, 0.517 ms) | 11.562-11.563 ms | 13.66 ms |

**PASS.** The low time is below the designer's 13.06 ms bound, and NRESET is not disturbed up to 30 ms.

### S9-5 CTS2 recovery harness (block level, not netlist evidence)
For S1 I ran XU6A + XU6B1 (subckt text copied verbatim) with an ideal 3.3 V supply. PMIC_PGOOD was driven low for 13.06 ms, 10 times, at a 55 ms period and at a 19.2 ms period.

| Corner | Period | CTS2 state max (trip 0.72) | NRESET |
|---|---|---|---|
| Kimm | 55 / 19.2 ms | 0.4898 / 0.4898 | 3.300 V, never asserts |
| Ktyp | 55 / 19.2 ms | 0.3269 / 0.3270 | 3.300 V |

**PASS (harness).** There is no build-up even with only 6.1 ms of PGOOD high between lows. This relies on the model's CTS discharge rate (tau/40), which is [E].

### S9-3 sustained rail faults, Kslow (worst for detection). FT 1 ms, ramp 10 us, recovery FTR 81 ms, CH 0, 170 ms
| Fault (rail level) | S0 baseline | S1 | S2 | S3 (G33) | S3 + G18 |
|---|---|---|---|---|---|
| 1V0 FK2 0.90 (0.904 V) | asserts, det 0.016 ms, rel 11.65 ms | **asserts, det 61.61 ms, rel 69.65 ms** | no (expected limitation) | no (expected) | no (expected) |
| 1V2 FK1 0.90 (1.073-1.080 V) | det 0.013, rel 11.65 | **det 61.61, rel 69.65** | no (expected) | no (expected) | no (expected) |
| 1V8 FK3 0.93 (1.674 V, unmonitored band) | det 0.014, rel 11.65 | **det 61.61, rel 69.65** (via PMIC PGOOD) | no (expected: above 1.642 V) | no | no (1.674 > 1.645 Kslow VIT) |
| 1V8 FK3 0.85 (1.53 V) | BLOCKED (F-1) | BLOCKED | BLOCKED | BLOCKED | BLOCKED |
| 3V3 FK0 0.85 (2.805 V) | det 0.010, rel 11.65 | **det 2.087, rel 69.65** | **det 2.087, rel 58.45** | BLOCKED (F-1) | BLOCKED |

Notes:
- det = TNR_FALL (0.65 V) - FT. rel = TNR_RISE (1.57 V, last) - FTR.
- **S1 1V0 / 1V2 / 1V8 detection of 61.6 ms is at the top of the C-18 range (24.7-61.4 ms), as expected at Kslow (tCTS2 max).**
- S1 / S2 3V3 detection of 2.087 ms is 0.2 ms above the 1.88 ms tCTS1 max. The rail decays exponentially through the loop, so it crosses the Kslow trip (2.838 V) only about 0.2 ms after FT.
- S1 3V3 release of 69.65 ms is CTR + the PMIC 11 ms debounce. S1 cannot release until U2 PGOOD is valid again.
- S2 release of 58.45 ms is tCTR max 57.8 ms + the R20/C70 rise.

Not run (time budget, lower priority than Kslow): the S9-3 Kimm set (13 runnable cases), the CH=1 repeats, and the S3G18 1V8a case (blocked anyway).

### S9-4 3.3 V brown-out (S1 / S2. S3 BLOCKED by F-1)
| Case | Variant | Corner | Asserts at | V33 at assert | Released at | Expectation (handoff) | Verdict |
|---|---|---|---|---|---|---|---|
| (a) sag to 2.805, recover to 3.135 V | S1 | Kimm / Ktyp / Krel | 7.18 / 9.78 / 8.41 ms | 2.994 / 2.865 / 2.933 V | **NOT RELEASED by 150 ms** | release in every corner | **FAIL vs expectation** |
| (a) | S2 | Kimm / Ktyp / Krel | same | same | 65.10 / 79.45 / 98.30 ms | release | PASS |
| (b) recover to 3.234 V (Buck0 DC min) | S1 | Kimm / Krel | 7.18 / 8.41 ms | | **NOT RELEASED** | release | **FAIL vs expectation** |
| (b) | S2 | Kimm / Krel | | | 63.03 / 96.24 ms | release | PASS |
| (c) fast dip to 2.64 V (below TPS38 UVLO 2.7 V), 0.5 ms | S1 / S2 | Ktyp | 1.149 ms (0.149 ms after FT; UVLO) | 2.640 V | 46.07 ms (low 44.9 ms = tSD 2 ms + tCTR 42 ms + recovery) | asserts at once | PASS |
| (d) shallow dip to 3.06 V, 1 ms | S1 / S2 | Kimm | no assertion | min 3.060 V | - | no assertion (> 3.036 V max trip) | PASS |

**F-2 (MAJOR, S1).** In S1, NRESET stays asserted for as long as U2 PGOOD is invalid. The model's PGOOD window for Buck0 is `V(VDD_3V3) > 3.26 V` (Bok). So after a brown-out, **S1 never releases while 3V3 recovers only to 3.135 V (the -5 % limit) or to 3.234 V (the Buck0 DC minimum named in the handoff)**. This is how the S1 architecture works (SENSE2 = PMIC_PGOOD), not a solver artefact, and it contradicts the handoff expectation. It is not a reset-integrity hazard, because it errs toward holding reset. But a board whose 3V3 settles between 3.135 and 3.26 V would never leave reset. The model's Bok window is the TI typical (-40 mV) with no tolerance, so the real lockout band is uncertain [U].

### S9-6 SW1 / MR - PASS
Each variant was run (SUPV 0/1/2/3, Ktyp) with NRESET shorted to GND through 100 ohm from 1 ms to 101 ms. NRESET held at 0.033 V and **recovered to 1.57 V 0.636 ms after release** (limit 1 ms). No supervisor delay was added in any variant (the supervisors stay released because no rail moved).

### S9-2 start-up - NOT RUN (BLOCKED by F-1)
None of the following can be reported on CD_017:
- NRESET margin vs the last rail in its window.
- Release times vs the expected 41-77 / 30-66 / 28-74 ms.
- VDD_1V0_RF <= 1.12 V before release.
- Re-assertion at the 95.2 ms burst.
- Chatter during the 3V3 ramp.

## 2. Comparison per variant

| Question | S1 (TPS38A, 3V3 + PMIC PGOOD) | S2 (TPS38A, 3V3 + 1V8) | S3 G33 (TPS3808, 3V3 only; G18 option on 1V8) |
|---|---|---|---|
| NRESET high through KS 1 burst dips, all corners | **Yes**: 64/64 Kimm + 8 Ktyp + 8 Kslow, NR_MIN 3.2997 V. PGOOD low 11.02 ms vs tCTS2 min 24.7 ms (13.7 ms margin); harness shows no build-up | **Yes**: same coverage, NR_MIN 3.2997 V | **Yes**: same coverage, NR_MIN 3.2997 V |
| NRESET high in start-up | not verified (S9-2 blocked) | not verified | not verified |
| 1V0 sustained fault: detect / release | 61.6 ms / 69.6 ms (Kslow) | not detected (expected limitation) | not detected (expected; G18 also not) |
| 1V2 sustained fault | 61.6 / 69.6 ms | not detected (expected) | not detected (expected) |
| 1V8 fault 1.53 V | blocked (F-1) | blocked (F-1; expected 0.75-1.88 ms by design) | blocked |
| 1V8 fault 1.674 V (unmonitored band) | detected via PGOOD, 61.6 / 69.6 ms | not detected (as expected) | not detected (Kslow) |
| 3V3 fault 2.805 V | 2.09 / 69.6 ms | 2.09 / 58.5 ms | blocked (F-1) |
| Brown-out (a)/(b): release after recovery to 3.135 / 3.234 V | **No release** (held until 3V3 > 3.26 V, PMIC PGOOD window), F-2 | Releases: 63-98 ms after the sag (all corners) | blocked (F-1) |
| Brown-out (c) below UVLO / (d) shallow dip | asserts 0.15 ms, low 44.9 ms / no false trip | same | blocked |
| G33 vs G30 | n/a | n/a | **Not run (F-1)**. The C-18.4 concern that G33 does not release at Krel in (a) is still open |
| MR (SW1) recovery | 0.64 ms | 0.64 ms | 0.64 ms |

## 3. Requirement mapping

| REQ | Tests | Status on CD_017 |
|---|---|---|
| REQ-014 (reset integrity under burst load) | S9-1a/b/c/d/e, S9-5 | **PASS for S1, S2, S3** (model consistency; behavioural models) |
| REQ-014 (reset on real rail faults, release after recovery) | S9-3, S9-4, S9-6 | Partial. S1 covers 1V0/1V2/1V8/3V3 but is slow (up to 61.6 ms) and fails to release in 3.135-3.26 V (F-2). S2 covers 3V3 and is quick to release, but leaves 1V0/1V2 unmonitored (design limitation). S3 is not assessable (F-1) |
| REQ-014 (start-up) | S9-2 | **Not verified** (F-1) |

There is no G4 claim. This task informs the choice of variant only.

## 4. Ranked recommendation (provisional; the variant choice is the user's)

1. **S1**, provided F-2 is accepted or resolved. It is the only variant that pulls NRESET on a fault in any rail (1V0, 1V2, 1V8 including the 1.674 V band that is otherwise unmonitored, and 3V3). It is fully immune to the KS 1 burst dips, with 13.7 ms margin on CTS2 and no build-up under repeated frames. Against it:
   - detection is slow (up to 61.6 ms);
   - in the model it will not release while 3V3 is between 3.135 and 3.26 V (F-2). The designer should decide whether holding reset there is acceptable, or whether the PGOOD channel needs a different threshold or role.
2. **S2.** Burst immunity is the same. 3V3 detection (2.1 ms) and release (58-98 ms) are clean and match C-18, and it releases at the -5 % limit. Its gap: a fault on 1V0 or 1V2, or a 1V8 sag in 1.642-1.71 V, never asserts reset (stated design limitation).
3. **S3 (G33 / G30).** It is burst-immune, but its core function (3V3 detection and release, brown-out, G33 vs G30) and S3G18 1V8 detection could not be simulated because of F-1. It monitors fewer rails than S1, and the C-18.4 release concern is still open. Re-rank it after F-1 is fixed.

The ranking is provisional until S9-2 (start-up) runs for all variants.

## 5. Corrective actions requested (circuit-designer)
- **F-1 (MAJOR, model):** fix the TPS3808 subckt so that a saturated BN integrator does not collapse the timestep. Tested in scratch only: `BN 0 N I=V(F)*min(1,max(0,(1.5-V(N))*20))/{TW}-(1-V(F))*V(N)*1e6`, which keeps the 1.5 V clamp and leaves the TW timing unchanged (the soft region starts at N = 1.45, above the N = 1 trip). Also consider instantiating XU6C/XU7 only when they are selected, and fixing the t = 0 operating point of the TPS38 F/S states for SINIT=0 (`xu6a:BS`). This needs a new CD revision (new sha). Then re-run S9-2, S9-3 (1V8a, 1V8b Kimm, S3 3V3, plus the Kimm set and CH=1 repeats) and S9-4 for S3 G33/G30. Every SIM_009 result has to be repeated on the new netlist (no reuse across revisions).
- **F-2 (MAJOR, S1 behaviour):** decide whether S1 should hold reset whenever U2 PGOOD is invalid, which in the model means 3V3 < 3.26 V and therefore no release at the 3.135 V spec limit or the 3.234 V Buck0 DC minimum. Confirm the LP87524J Buck0 PGOOD threshold tolerance [V SNVSAW2B] against the 3V3 regulation tolerance.
- Minor: the start-up DC operating point with SINIT=0 fails in `xu6a:BS` (bistable F/Q states). Use `uic` or pseudo-transient for SCEN 1 once F-1 is fixed.

## 6. Process notes
- One LTspice process at a time throughout. After a "Simulation Failed" log was seen to pass the "Total elapsed" check, the check was tightened. Foreground commands were moved to the background by the harness after 180 s. This was a single sequential driver (no overlap), and every batch was awaited before the next one started.
- The diagnostic runs (`sim009/diag/D1-D4`) carry a "DIAGNOSTIC ONLY" header. D2/D4 contain the scratch BN change and are **not** results of record.
