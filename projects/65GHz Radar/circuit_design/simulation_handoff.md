# Simulation Handoff - 65GHz Radar

Revision **0.5-draft** | Task **CD_019** (updates CD_018, CD_017, CD_014, CD_009, CD_008/CD_007/CD_005/CD_004/CD_003; supersedes the CD_002 rev 0.3 handoff) | circuit-designer -> simulation-engineer | 2026-12-06
Inputs: `circuit_design/schematic_design.md`, `component_calculations.md` (C-x refs), `component_selection.csv`, `pdn.cir` (all rev 0.4).
**Nothing here is simulation verified.** The designer ran LTspice 26.1.1 sanity sweeps of the 1.0 V and 1.8 V sub-networks with the SIM_001-calibrated buck (component_calculations.md C-4.9). Those runs are design-space exploration, not results of record. All SIM_001 (rev 0.3) PDN results are void for rev 0.4 and must be re-run.

## Change log

| Rev | Change in this handoff |
|---|---|
| 0.5-draft (CD_019) | **S1 adopted; no new G4 run required for the supervisor** (section 'CD_019: S1 adopted' below). pdn.cir: SUPV default 0 -> 1 only (comment lines otherwise); sha256 `bccc9751210edd23963514c3ebfb359592c98d69787bb958c92413d911a59115` |
| 0.5-draft (CD_018) | **SIM_009 re-run request** (section 'CD_018 re-run: SIM_009' below): F-1 TPS3808 model fixed (soft clamp in BN, XU6C/XU7 inert unless selected), SINIT=0 operating point fixed (no IC=0 on state caps), F-2 dispositioned: Buck0 PGOOD window now referenced to the Buck0 DC level (`DC0`, `PGUV0`); S9-4 (a)/(b) redefined. Every SIM_009 result must be repeated on the CD_018 netlist |
| 0.5-draft (CD_017) | New **SIM_009** request: NRESET supervisor variants (pdn.cir `SUPV` 0-3, corners `SDLY`/`STH`, rail-fault hooks `FK<n>`/`FKR<n>`/`FT`/`FTR`/`FRMP`, new nets PMIC_PGOOD, SUP_SENSE1/2, SUP_MR). SIM_007/SIM_008 test lists are not in this file; SIM_008 results are the baseline for S9-0 |
| 0.5-draft (CD_014) | New **SIM_006** request: LC-1/LC-2 sense and copper variants in pdn.cir (RS1/RS2/RPCB10V/RPCB12V switches, new nodes VB1_1V2, FB_B1_S, FB_B2_S, RPCB12). CP-2 (U5 self-powered) has no PDN-model impact beyond ~20 mA [U] on VDD_3V3 |
| 0.4 (CD_009) | Antenna: RX QWT now **0.380 x 0.800 mm** (EM_005 option 2, user-approved); every earlier RX QWT 0.254 x 0.720 value below is historical. Mode F nominal start 61.38 GHz, per-board CAL-1 mandatory. No PDN netlist change (pdn.cir = CD_008); SIM_005 constraints LC-3/LC-4 recorded in schematic_design.md section 6. Any future EM run uses the CD_009 RX geometry |
| 0.4 (CD_008) | New **SIM_005** PDN test list: pdn.cir CD_008 (C79 + R100 on VDD_1V2, C44 + R99 on VDD_1V0_RF, RPCB10 0.5 mohm); Buck1 added to S13-1; revised S1 overshoot criterion (<= 1.12 V before NRESET); ceramic ESR/DCR bit added to S7-KS1; carries every set SIM_004 did not run (S2/S3/S6, S4, S7-rip, S8, S12, S13-3, S9) |
| 0.4 (CD_007) | New **SIM_004** PDN test list (PDN-7): pdn.cir CD_007 (C42/C43, R95-R98 33 mohm, RPCB10 0.7 mohm, R94 10 mohm, UVLO-timed soft start). Adds the full transient tolerance set SIM_003 did not run, Zout corners, inrush vs ILIM_FWD [V SNVSAW2B], S5 switching at 1 ns / 0.5 ns max step. EM_004 list unchanged |
| 0.4 (CD_005) | New **SIM_003** (PDN) and **EM_004** (antenna) test lists below; they supersede the scenario tables of parts (a)/(b) where they differ. pdn.cir: L5 40 nH / 0.78 mohm, L6 3.5 mohm, **C28+R93 / C29+R94 buck-node dampers**, C27 comment fixed. S13-2 uses absolute Zout targets. Chirp-synchronous lines are judged by S12 ratios, not Table 7-2. Antenna: RX QWT, TX 2-section, all L +22 um, Mode N fallback chirp |
| 0.4 (CD_004) | **No firmware VSET write**: VO2 = 1.000 V, VO3 = 1.800 V in every scenario (old S10 deleted). L5 DCR 1 mohm + PCB 1 mohm; L6 DCR 5 mohm, R92 deleted, C52 100 uF polymer (ESR 25-40 mohm) restored; C27 DNP option (new S10). Input: barrel source VBAR/VIN_BARREL, D1 0.30 V + 0.06 ohm, F1 0.05 ohm; USB not in the power path. New **PDN-S13 loop-stability check** (Buck2 236 uF, Buck3 204 uF). Part (b): new **EM_003** request (graded columns + 2-section feeds) |
| 0.4 (CD_003) | Part (a) rewritten for the rev 0.4 PDN: L5/L6 replace FB1/FB2; C24/C26 (Buck2) and C25 (Buck3) added; C52 removed (C32 kept); C33 low-ESR (corner 10/25 mohm); C90/R90, C91/R91 VCO/CLK dampers; Buck2 VO2 = 1.010 V and Buck3 VO3 = 1.820 V (plus the 1.000 / 1.800 V no-write case); R92 15 mohm in series with L6; SIM_001 calibrations (KS 10, ESLB 0.9 nH, Bin) are now in pdn.cir; new scenarios PDN-S10 (VSET-write failure), PDN-S11 (remote-sense DNP option, informative), PDN-S12 (F-3 check); corners updated. Part (b): back-off now 16 dB; antenna geometry pending ANT-1 (no new EM work requested from this task) |
| 0.3 (CD_002) | initial |

---

## CD_019: S1 adopted (current). G4 status for the NRESET supervisor

**Decision:** NRESET supervisor S1 (U6 TPS38A010122DSKRQ1: SENSE1 = VDD_3V3 via R112 267 k / R113 100 k; SENSE2 = PMIC_PGOOD; CTS1 10 nF, CTS2 330 nF, CTR1/CTR2 33 nF; R110 10 k; R20/C70 on NRESET). User decision 2026-12-09; S2/S3 superseded.

**pdn.cir CD_019** sha256 `bccc9751210edd23963514c3ebfb359592c98d69787bb958c92413d911a59115` (CD_018 / SIM_010: `f2179c572a4134542b99cbe63cab7e19b736671ba5d35ea0b3a1f18aeea15e49`).
- Diff vs CD_018 with comment lines stripped (`diff <(grep -v '^\*' old) <(grep -v '^\*' new)`): exactly one line, `.param SUPV=0 ...` -> `.param SUPV=1 ...` (SDLY, STH, S3G18, VT3N, SINIT unchanged). Every element, subcircuit, value and the S1 instances XU6A/XU6B1, Bpgo, R110, CPG, R20, C70, R112/R113 are byte-identical.
- XU6B2 (S2) and XU6C/XU7 (S3) are kept, marked SUPERSEDED, and are inert at SUPV=1 exactly as they were in every SIM_010 S1 run (output selector 0; B-source sense inputs draw no current). They were not deleted so that the file stays element-identical to SIM_010 and `sim010/scripts/mktemplate12.py` anchors still match.
- R114/R115 (S2 1V8 divider, 9 uA on VDD_1V8_RF) remain in pdn.cir as a model residual; they are **not on the S1 board**. Effect: 9 uA of a >= 300 mA static 1V8 load (0.003 %), conservative direction. Not considered an electrical difference for G4.

**Verdict: the S1 circuit in pdn.cir CD_019 is electrically identical to what SIM_010 simulated with SUPV=1** (SIM_010 set SUPV=1 explicitly through gen12.py/gen_s95.py; the default value is not used by those benches). The hardware S1 schematic (schematic_design 3.10.1/3.10.2, system_topology.net) uses the same values, nets and refdes as the S1 model.
- **SIM_010 S1 results stand for G4** (burst immunity S9-1a..e, start-up S9-2, rail faults S9-3, brown-out S9-4, harness S9-5, MR S9-6; LTspice 26.1.1). **No re-run is required** for the supervisor.
- Residual items carried, not new: the two capped runs (`S94_a_S3_Kimm`, `S94_b_S2_Ktyp`) are S3/S2 only and are now moot (variants superseded). `S93_1V2_S1_Kimm` (in progress at the partial stop) is covered by the completion batch (449/451; only the two S2/S3 runs above lack a result), so every S1 run has a result.
- Optional (not required): one confirmation run of the CD_019 file at its new default (SUPV=1, SCEN 3 bench, KS 1, Kimm) to record the new sha256 against a log; expected NR_MIN 3.2997 V, as SIM_010 S9-1a.

## CD_018 re-run: SIM_009 on pdn.cir CD_018 (superseded as a request by CD_019 S1 adoption; results in SIM_010; supersedes the CD_017 SIM_009 list below where they differ)

Base netlist: `circuit_design/pdn.cir` **CD_018**, sha256 `f2179c572a4134542b99cbe63cab7e19b736671ba5d35ea0b3a1f18aeea15e49` (CD_017 was 4a10aaa9...). Everything else (copper Vb, corners, nets, measurements, pass limits) is as in the CD_017 list below unless changed here. **No SIM_009 (CD_017) result may be reused** (new revision); run S9-0 again as the regression.

### What changed in pdn.cir (CD_017 -> CD_018), model only, no schematic change
1. **F-1, TPS3808 subckt:** `BN` clamp `u(1.5-V(N))` replaced by the soft clamp `min(1,max(0,(1.5-V(N))*20))` (the SIM_009 D2/D4 form). Slope 1/TW is unchanged below N = 1.45 V, so the trip at N = 1 still occurs exactly TW after SENSE < VIT; timing and thresholds are unchanged (C-18.3/C-18.2).
2. **F-1, inert when not selected:** `BF` is multiplied by the same selector as `BO` (`u(SV-ELO+0.5)*u(EHI+0.5-SV)*GX`). XU6C is active only for SUPV=3; XU7 only for SUPV=3 and S3G18=1. Otherwise F = N = Q = 0 permanently. **Drop the `VT3N=0.1` test-bench workaround** (gen11 `fault()` / `startup()`): VT3N now has no effect unless SUPV=3.
3. **SINIT=0 start-up:** `IC=0` removed from the TPS38 `CS`/`CQ` and TPS3808 `CN`/`CQ` state capacitors. With IC=0 the non-uic OP forced S = 0 while F = 1 (SENSE = 0 at t = 0) demanded S = 1, a 1e6 A conflict in `xu6a:BS`. uic benches are unchanged (uic starts these nodes at 0 anyway). CT/CR keep IC={1.2*INIT}/{INIT}. This alone does **not** make the non-uic OP converge in the full netlist (still pseudo-transient); the fix of record is S9-2 with `uic`, which with the F-1 fix runs in about 4 min.
4. **F-2:** new params `DC0` (Buck0 DC level factor, VVOUT_DC +/-2 %: 0.98 / 1 / 1.02) and `PGUV0` (Buck0 PGOOD UV offset below VVOUT_DC: 0.053 / 0.040 / 0.029 V). `XB0 VO={3.3*DC0}`; Bok 3V3 window = `3.3*DC0 - PGUV0 .. 3.3*DC0 + 0.05`. Defaults (1, 0.04) give the CD_017 window 3.26-3.35 V exactly.

### Changed / added scenarios
| ID | Change |
|---|---|
| S9-0 | Unchanged; expect the SIM_009 numbers (FB_B2_S min 0.959015846 V at KS 1 J4). XU6C/XU7 are now inert at SUPV=0, so any difference > 0.1 mV is a model edit error |
| S9-2 | Run as specified with SINIT=0 and **`.tran 0 110m 0 2u uic`** (cold start: every node at 0 is the real power-off state; VBAR starts at VSTART=0). Without uic the DC OP still fails Newton/Gmin/source stepping and is only found by pseudo-transient (CD_018 smoke test), so do not use the non-uic OP. Note the SIM_009 gen11 `startup()` bug: `TO={tend}` in `V10_PRE`/`*_MINPOST` is not substituted (LTspice 'No such parameter', later .meas lines lost); use the literal end time |
| S9-3 | Run the full matrix including the previously blocked 1V8a (all variants), 1V8b Kimm, S3/S3G18 3V3, plus the Kimm set and the CH=1 repeats |
| S9-4 (a) | **Redefined:** sag `FK0=0.85` and recovery to `FKR0=0.95` keeps Buck0 *out of its own regulation band* (3.135 V is below Buck0 VVOUT_DC min 3.234 V): this is a persisting Buck0 fault. Expected: **S1 holds NRESET (correct, C-18.9)**; S2 releases; S3 G33 per C-18.4, then G30 (`VT3N=2.79`) |
| S9-4 (b) | **Redefined:** Buck0 at its DC minimum: `DC0=0.98 PGUV0=0.029` (narrowest window), sag `FK0=0.85`, recovery `FKR0=1` (rail returns to 3.234 V). Expected: **S1, S2 and S3 release** in every corner (Kimm, Ktyp, Krel). Repeat S1 Krel with `PGUV0=0.053` |
| S9-4 (e) | **New:** Buck0 at DC maximum `DC0=1.02`, no fault, 30 ms SCEN 3 bench at Ktyp, SUPV 1: PMIC_PGOOD never asserts (OV side of the window) |
| S9-4 (c)/(d) | Unchanged; now also for S3 |

Priority: S9-0, S9-2 (all), S9-4 (a)/(b) S1/S3, S9-3 blocked cases, then the rest. The designer smoke tests (C-18.9) are single points and not results of record.

---

## CD_017 test list: SIM_009 - NRESET supervisor variants S1/S2/S3 (PG-1 option b; current; informs the variant choice)

Base netlist: `circuit_design/pdn.cir` **CD_017**, sha256 `4a10aaa9f306dd37792ef1992118aca2544d92ff92527648ae92581129eebc40` (CD_016 was 47248b9a...). Variant Vb copper (as SIM_008: RS1=0 RS2=0 RPCB10V=0.289m RPCB12V=0.85m). Simulator: **LTspice 26.x** (state the .log version). Calculations and expected numbers: component_calculations **C-18**; nets/parts: schematic_design **3.10**.
**Everything here is a behavioural model:** the supervisors are built from SNVSBI8E / SBVS085J equations (no TI SPICE model found), the buck is the SIM_001 voltage-mode PI (KS 10 calibrated, KS 1 slow bound). A pass is model consistency, not hardware proof.

### What changed in pdn.cir (CD_016 -> CD_017)
- New params: `SUPV` (0 baseline U2 PGOOD on NRESET; 1 = S1; 2 = S2; 3 = S3), `SDLY` 0/1/2 (min/typ/max delays), `STH` 0/1/2 (low/typ/high thresholds), `S3G18` (0/1, TPS3808G18 into MR), `VT3N` (3.07 = G33 as specified; 2.79 = G30 fix candidate), `SINIT` (1 = supervisors preset 'released' for uic benches; 0 for start-up).
- `SUPV>0`: U2 PGOOD drives **PMIC_PGOOD** (200 ohm, R110 10 k pull-up) instead of NRESET. R20/C70 stay on NRESET.
- Rail-fault hooks in subckt BUCK: reference x `FK<n>` from `FT` (ramp `FRMP`), then x `FKR<n>` from `FTR`; n = 0 Buck0/VDD_3V3, 1 Buck1/1V2, 2 Buck2/1V0, 3 Buck3/1V8. Defaults (1) leave the circuit identical to CD_016.
- Template: rebuild the SIM_008 template (`mktemplate10.py` method) and add the new params. Do not edit the subckts.

### Models needed
As SIM_008, plus the in-file `TPS38CH` and `TPS3808` subckts (behavioural, [E] discharge rates; see C-18.7). No vendor models.

### Nets to probe
NRESET, PMIC_PGOOD, SUP_SENSE1, SUP_SENSE2, SUP_MR, VDD_3V3, VDD_1V8_RF, FB_B2_S, FB_B1_S, VB3_1V8, DB, NG; internal (for debugging only): `XU6A:S`, `XU6B1:S`, `XU6*:R`, `XU6C:N`.
Suggested `.meas`: `TNR_FALL WHEN V(NRESET)=0.65 FALL=1`; `TNR_RISE WHEN V(NRESET)=1.57 RISE=LAST`; `NR_MIN MIN V(NRESET)` over the window after 1 us; `TPG_FALL WHEN V(PMIC_PGOOD)=0.8 FALL=1`; `TPG_RISE WHEN V(PMIC_PGOOD)=0.8 RISE=LAST`; rail value at `TNR_FALL` (FIND ... AT).

### Supervisor corners (use these names in the report)
| Corner | SDLY | STH | Purpose |
|---|---|---|---|
| Kimm (immunity worst) | 0 | 2 | shortest deglitch/delay, highest threshold: worst for burst-induced resets |
| Ktyp | 1 | 1 | nominal |
| Kslow (response worst) | 2 | 0 | longest deglitch, lowest threshold: worst for real-fault detection time |
| Krel (release worst) | 2 | 2 | highest release threshold, longest delay: worst for release/boot time |

### Expected values (designer, C-18; for comparison only)
| Quantity | S1 | S2 | S3 (G33) |
|---|---|---|---|
| 3V3 trip / release (rail) | 2.838-3.036 / 2.894-3.097 V | same | 3.024-3.116 / 3.054-3.194 V |
| 1V8 trip (rail) | via PGOOD (-40 mV window) | 1.558-1.642 V | G18 option 1.645-1.695 V |
| Sense deglitch | 3V3 0.75-1.88 ms; PGOOD 24.7-61.4 ms | 3V3 / 1V8 0.75-1.88 ms | 2-20 us |
| Reset delay after recovery | 24.6-57.8 ms | 24.6-57.8 ms | 21.8-68.2 ms (+3.5-10.7 ms G18) |
| NRESET release from EN1 (start-up) | about 41-77 ms | about 30-66 ms | about 28-74 ms |

### Scenarios and pass limits
| ID | Scenario | Config | Pass limit (REQ-014 reset integrity unless noted) |
|---|---|---|---|
| S9-0 | Regression: `SUPV=0`, fault hooks default | KS 1 J4 corner TDG 4u, and KS 10 nominal, SCEN 3 bench as SIM_008 | Reproduce SIM_008 (KS 1 J4: NRESET asserts at about 0.54 ms; KS 10: none; FB_B2_S min within 0.1 mV). Any difference = model edit error: stop and return to circuit-designer |
| S9-1a | **Burst dips at KS 1, all 64 corners**, SUPV 1/2/3, supervisor corner **Kimm** | SCEN 3 bench, TDG 4u (worst), `.ic V(DB)=20m V(NRESET)=3.3`, `SINIT=1`, 1.5 ms | NRESET never below 1.57 V (report NR_MIN; expect about 3.3 V). PMIC_PGOOD is expected to assert at about 61/64 corners in S1-S3 (status only) - report count and low start |
| S9-1b | S1 extended: PGOOD full low time vs CTS2 | KS 1, the 8 worst corners of SIM_008 (J4 68 20 0 6 84 36 64), Kimm and Ktyp, TDG 4u, `.tran` to **30 ms** (chirps continue; PGOOD should re-release about 11.7 ms after the dip) | NRESET stays > 1.57 V to 30 ms; report PMIC_PGOOD low duration (expect <= 13.06 ms) and the margin to tCTS2 min 24.7 ms |
| S9-1c | KS 1, UV worst case (-29 mV, SIM_008 `genuv` labelled override) | S1 only, 8 worst corners, Kimm, to 30 ms | as S9-1b |
| S9-1d | KS 10 control | 8 corners, SUPV 1/2/3, Kimm | NRESET never below 1.57 V; PMIC_PGOOD never asserts |
| S9-1e | Ktyp and Kslow on S9-1a | SUPV 1/2/3, 8 worst corners | as S9-1a |
| S9-2 | **Start-up**, max-C corner (SIM_008 S8-3), `SINIT=0`, SCEN 1, **TL = 95m** (first burst after release), `.tran` to 110 ms | KS 1 and KS 10; SUPV 1/2/3 (and S3 with `S3G18=1`); SDLY 0/1/2 at STH 1, plus Krel | (i) NRESET low until every rail is in its window (1V0 0.95-1.05, 1V2 1.14-1.26, 1V8 1.71-1.9, 3V3 3.135-3.465 V) - report the margin from last rail in window to NRESET release; (ii) release time vs the expected table; (iii) VDD_1V0_RF <= 1.12 V before release (C-4.13 criterion); (iv) no re-assertion at the first burst at 95.2 ms (KS 1); (v) no NRESET chatter during the 3V3 ramp (S3: report, no minimum hysteresis). Note: TL also delays the static loads (I10s/I18s/I12/I33 start at TL); repeat KS 1 / Ktyp once with the SIM_008 TL = 20m to keep the SIM_008 loading (the 20.2 ms burst then falls inside reset, which is pessimistic for the rails) |
| S9-3 | **Sustained rail faults**, SCEN 3 bench, `SINIT=1`, `CH=0` (one CH=1 repeat per rail at Ktyp), `FT=1m FRMP=10u FTR=81m`, `.tran` to **170 ms** | SUPV 0/1/2/3 (S3 with S3G18 = 0 and 1) x corners Kimm, Kslow; faults one at a time: **1V0** `FK2=0.90`; **1V2** `FK1=0.90`; **1V8** `FK3=0.85` and `FK3=0.93` (1.674 V: below the 1.71 V spec but above every trip = the unmonitored-band case); **3V3** `FK0=0.85` (2.805 V) | Report per run: asserts yes/no, detection time TNR_FALL - FT, release time after FTR (TNR_RISE - FTR). Expected: S1 asserts for every rail (24.7-61.4 ms via PGOOD; 3V3 0.75-1.88 ms via SENSE1); S2 asserts for 1V8 (0.85) and 3V3 only; S3 for 3V3 only (1V8 with G18). **'No assertion' on 1V0/1V2 in S2/S3 is the expected design limitation, report it as such (not a model failure)**. FK3=0.93: report (expected no assertion in S2/S3; S1 asserts via PGOOD) |
| S9-4 | **3.3 V brown-out**, SCEN 3 bench, `CH=0`, Buck0 only | (a) slow sag `FRMP=10m FT=1m FK0=0.85`, `FTR=31m`, recover to `FKR0=0.95` (3.135 V, the -5 % limit), to 150 ms; (b) same recovering to `FKR0=0.98` (3.234 V, Buck0 DC min); (c) fast dip below TPS38 UVLO: `FK0=0.80 FRMP=10u FT=1m FTR=1.5m`; (d) shallow dip `FK0=0.93` (3.069 V) for 1 ms (`FTR=2m`). SUPV 1/2/3, corners Kimm, Ktyp, Krel | (a)/(b): NRESET asserts during the sag; **releases after recovery in every corner for S1/S2 at 3.135 V**; S3 G33 is expected **not** to release at Krel in (a) (C-18.4) - report it, then repeat (a) with `VT3N=2.79` (G30) and report. (c): TPS38 asserts at once (UVLO, no deglitch), report duration. (d): S1/S2 no assertion (above 3.036 V max trip); S3 report (inside the G33 band) |
| S9-5 | S1 frame repetition (block-level harness, allowed: drive PMIC_PGOOD with PWL lows of 13.06 ms every 55 ms and every 19.2 ms, 10 cycles; ideal 3V3) | S1 Kimm | NRESET never below 1.57 V (checks the CTS2 10 % recovery rule; model discharge rate is [E]). Label as harness, not netlist evidence |
| S9-6 | SW1 / MR (optional) | short NRESET to GND 100 ms via 100 ohm switch while released | NRESET recovers within 1 ms of release (no supervisor delay; SW1 stays on NRESET) |

Run-time note: S9-2 and S9-3 are long (S8-3 42 ms took about 290 s). Batch them one at a time as in SIM_008; prioritise S9-0, S9-1a, S9-1b, S9-3 (Kslow), S9-4a, then the rest.

### Report back to circuit-designer
Per variant: pass/fail table per scenario and REQ-014, worst NR_MIN in S9-1, PMIC_PGOOD max low time vs 24.7 ms, detection/release times vs C-18.6, S3 G33 vs G30 release result, and any model convergence issue (B-source state nodes are stiff: if needed, reduce `CF/CQ` time constants only after asking). Recommendation of a variant is welcome but the choice is the user's.

---

## CD_014 test list: SIM_006 - LC-1/LC-2 sense and copper variants (current; informs a design decision, not yet a G4 rerun)

Base netlist: `circuit_design/pdn.cir` **CD_014** (sha256 6e847ea8be32...). Defaults (RS1=0, RS2=0, RPCB10V=0.5m, RPCB12V=1u) are electrically the CD_008 base (SIM_005); changes vs CD_008: Buck1 output node renamed **VB1_1V2** (C21, C79/R100 at the buck), **RPCB12** (LC-2 copper) to **VDD_1V2** (U1 balls: C68, C77, I12); FB select networks **R47/R48** (Buck2 -> FB_B2_S) and model-only **RS1L/RS1R** (Buck1 -> FB_B1_S); **PGOOD window (Bok) now reads FB_B1_S/FB_B2_S** (SNVSAW2B: PGOOD monitors the FB pins). Rebuild the SIM_005 template from this file (add params RS1, RS2, RPCB10V, RPCB12V, RSNS to the template; regex for RPCB10 is now `{RPCB10V}`). Background and data limits: component_calculations **C-16**.
Simulator: LTspice 26.x (state the .log version). Same behavioural LP87524J (KS 10 calibrated / KS 1 slow bound) - it is **not TI's current-mode loop**, so a pass is not proof of stability with remote sense; state this in the report.

### Models needed
As SIM_005. Additional corner: copper/plane inductance in series with RPCB10 and RPCB12, 0 / 0.3 nH [E] (add an L in series; not in the base file).

### Variants (VARIANT .param line)
| ID | RS1 | RS2 | RPCB10V | RPCB12V | Meaning |
|---|---|---|---|---|---|
| V0 | 0 | 0 | 0.5m | 1u | CD_008 base (comparison, must reproduce SIM_005) |
| Vl | 0 | 0 | 0.578m | 1.7m | as-laid PCB_001 copper, local sense (the LC-1/LC-2 failure reference) |
| Va1 | 0 | 1 | 0.578m | 1.7m | (a) remote sense Buck2 only |
| Va2 | 1 | 1 | 0.578m | 1.7m | (a) remote sense Buck2 and Buck1 |
| Va3 | 1 | 0 | 0.578m | 1.7m | (a) remote sense Buck1 only (designer-preferred remote option) |
| Vb | 0 | 0 | 0.289m | 0.85m | (b) local sense, L3 inner layer 2 oz (plane R halved) |
RSNS = 50 mohm default; corner 1 ohm on Va1/Va2 (sense-trace resistance tolerance check).

### Net names to probe
VB2_1V0, FB_B2_S, VDD_1V0_RF, VB1_1V2, FB_B1_S, VDD_1V2, VDD_3V3, VDD_1V8_RF, NRESET, I(L5 path), I(RPCB12).

### Expected operating points (designer, for comparison only)
DC: local sense VDD_1V0_RF = VO2 - I x (0.78 + RPCB10) mohm (2.7 mV at 2.0 A, Vl); remote sense FB_B2_S = VDD_1V0_RF = VO2 and VB2_1V0 higher by the same amount. VDD_1V2 local = 1.2 V - 1.0 A x 1.7 mohm (Vl); remote = 1.2 V. Designer smoke (LTspice 26.1.1, KS 10 nominal, SCEN 3, not of record): V0 VDD_1V0_RF min 0.98452 V, VDD_1V2 min 1.18929 V; Va1 0.98750 / 1.18762 V; Va2 0.98750 / 1.18865 V. No oscillation seen at KS 10 nominal.

### Expected waveforms
Remote-sense variants: no sustained ringing after the 1.4 A chirp edge on VB2_1V0 / VDD_1V0_RF; any ring near f0 = 34 kHz (L5 x 558 uF) or near the loop crossover is a FAIL indicator. Buck1: no visible change in shape, DC shift only.

### Scenarios and pass limits (per variant V0, Vl, Va1, Va2, Va3, Vb)
| ID | Scenario | Pass limit |
|---|---|---|
| S6-1 | SCEN 3 chirp, KS 10 and KS 1, SIM_005 tolerance corners (J4 etc.) | VDD_1V0_RF 0.95-1.05 V (0.955 V aim), VDD_1V2 1.14-1.26 V, VDD_1V8_RF window as SIM_005 |
| S6-2 | Loop gain Buck2 and Buck1 (SIM_005 S13 method), KS 10 and KS 1, polymer ESR 10/25 mohm, L5 +/-20 %, copper L 0 / 0.3 nH | PM >= 45 deg, GM >= 10 dB where a -180 deg crossing exists (SIM_005 S13-1 criterion); report crossover. Inject in series between FB_Bx_S and the BUCK fb pin (the loop now closes through R47/R48 or RS1L/RS1R, not at the buck node) |
| S6-3 | SCEN 1 start-up (30 ms), remote variants | PGOOD/NRESET timing as SIM_005; VDD_1V0_RF <= 1.12 V before NRESET; no PGOOD chatter (PGOOD now on FB nodes) |
| S6-4 | SCEN 2 ripple at 4 MHz, Va1/Va2 vs V0 | ripple not worse than V0 by > 20 % |
| S6-5 | Zout VDD_1V0_RF and VDD_1V2 (SIM_005 S13-2) | as SIM_005 absolute targets |
| S6-6 | RSNS 1 ohm corner (Va1, Va2) | same as S6-1 |
Report per variant: pass/fail per REQ-013/014/015, and a recommendation (b) vs (a). **Stop condition:** any remote variant with PM < 45 deg at any corner is reported as not adoptable without TI data.

### G4 impact
SIM_006 is a decision study. Whatever is adopted: (a) remote sense changes the feedback topology (significant): new revision, schematic change (R47/R48 fitting swap; new R102/R103 on FB_B1), G3 re-review, G4 PDN results (SIM_005) void for the affected rails and SIM_006 becomes the basis for a full rerun. (b) 2 oz L3 changes only RPCB10/RPCB12: G4 rerun limited to the copper corners, G5 stack-up change. CP-2 (CD_014) does not affect G4.

---

## CD_008 test list: SIM_005 (current; supersedes the SIM_004 list below where they differ)

### SIM_005 - LTspice PDN, rev 0.4 CD_008 (REQ-013, REQ-014, REQ-015; SIM_004 F-1/F-2/F-3, PDN-3/5/8)

Base netlist: `circuit_design/pdn.cir` **CD_008** (sha256 c2382d20...30aa9): CD_007 plus **C79 100 uF polymer + R100 10 mohm on VDD_1V2** (node nd79), **C44 + R99 33 mohm on VDD_1V0_RF** (node n44), **RPCB10 0.5 mohm** (LC-1), XC68a/XC68b renamed XC68/XC77. Rebuild the SIM_004 template (`ltspice/pdn06/mktemplate06.py`) from it with these additions: XC44 in the polymer-ESR group (P33), R99 in the RDX group, XC79 ESR in the C28/C29 group (PD), R100 in the R94X group (10 mohm x0.99/1.01 + 5 mohm layout), RPCB10 regex 0.5m, RDX count 5. Do not patch SIM_004 netlists by hand. SIM_004 results are void for CD_008 except as a comparison column.
Simulator: LTspice 26.x (state the version from the .log). Model status unchanged: behavioural LP87524J (KS 10 calibrated, KS 1 slow bound), not TI's loop; no PFM model (Buck1 is AUTO in the J OTP).
**Run logistics (SIM_003/SIM_004 lessons):** files of <= 16 steps (<= 8 for 30 ms start-up runs); check free disk before each file (stop below 10 GB; 8.6 GB free on 2026-12-06: clean up first); `.save` only measured nodes, delete each .raw after extraction; a file with a step header but no `.meas` is FAIL-TO-RUN, re-queue. Do not use `mc()` across files (it repeats per file): keep the SIM_004 RUN-indexed hash uniform. Note: S5/S7 stimulus (i) measures 0.45-1.0 ms only, so the 1.2 V load **release** (1.0 -> 0.1 A at TL + 1.0 ms = 1.3 ms) is outside the window: extend one S5 run to 1.5 ms to report the 1.2 V overshoot.

**Designer evidence for comparison (CD_008 scratch LTspice 26.1.1, not of record; component_calculations C-4.13):**

| Check | CD_008 designer value |
|---|---|
| KS 1 (i) J4 corner (VSM 1.00, ceramic C x0.8, L5 x1.2, polymer/PD ESR 10 mohm, TE 100 n, VIN 4.75) | VDD_1V0_RF 0.95612 V, VDD_1V2 1.1730 V |
| KS 1 (i) 8 corners (L5 0.8/1.2 x polymer ESR 10/25 x PD 10/25), VSM 1.00, C x0.8 | 1.0 V 0.95612-0.95701 V; 1.2 V 1.1730-1.1738 V |
| KS 1 (i) J4 + ceramic ESR x2 + DCR x1.3, VSM 1.00 / 0.98 | 1.0 V 0.95573 / 0.93566 V; 1.2 V 1.1730 / 1.1490 V |
| KS 1 (ii) J4 | 0.96026 V |
| KS 10 (i) J4-like, VSM 0.98 / 1.00 | 1.0 V 0.96475 / 0.98476; 1.2 V 1.1651 / 1.1891; VCO 1.7397 / 1.7757 V |
| Zout VDD_1V0_RF KS 10 / KS 1 (8 corners + nominal) | 10.74-13.03 / 33.9-34.4 mohm; 1V8_RF 52.7-53.3 / 43.0-43.6 |
| Loop PM KS 10, 8 IDX x 2 loads | Buck1 >= 50.9, Buck2 >= 53.6, Buck3 >= 50.8 deg (worst IDX 198); KS 1 >= 91.9 deg |
| S1 VIN 5.25, SLEW 4.4k, KS 1 / 10 | VDD_1V0_RF peak 1.0615 / 1.0175 V before NRESET, 1.0204 / 1.0092 V after; IL2 3.385 / 3.313 A; IL1 0.583 A; IL3 1.29-1.35 A; NRESET margin 11.65 ms |

| ID | What | Configuration | Pass limit | REQ / issue |
|---|---|---|---|---|
| S0 | .op static / chirp-max | nominal | report | - |
| **S1** | Start-up, CD_008 | KS 10 and KS 1; VIN 4.75/5.0/5.25 V; 200 us and 10 ms VIN ramp; SLEW 3.8k / 4.4k; also ceramic C x1.0 with polymer ESR 10 mohm (max C) | NRESET margin >= 10 ms; **inrush I_L,pk + 0.22 A (Buck2) / + 0.39 A (Buck1, new) / + 0.32 A (Buck3) <= 80 % of ILIM_FWD min** (3.76 / 1.84 / 3.36 A); **VDD_1V0_RF <= 1.12 V before NRESET release (80 % of SWRS219F 7.1 abs max 1.4 V), 0.95-1.05 V after** (revised criterion C-4.13.4); VDD_1V2 <= 1.32 V at all times (SWRS219F 7.4 max; abs max 1.4 V, 7.1) | REQ-014, F-3, PDN-8 |
| **S5** | Chirp load, averaged, nominal | TE 1 us / 100 ns; KS 1 / 1.5 / 10; stimuli (i), (ii); one run to 1.5 ms (1.2 V load release) | windows; **KS 1 (i) 1.0 V >= 0.955 V (aim) and 1.2 V >= 1.14 V** | REQ-014, F-1, F-2 |
| **S7** | Factorial 512 x (i),(ii), KS 10 + MC 100 x 2, KS 10 | SIM_004 bits, with C44/R99 in the polymer/RDX bits and C79/R100 in the PD/R94X bits | windows at every corner | REQ-014 |
| **S7-KS1** | 64-corner subset (VSM 0.98/1.02) **and** the 32-corner VSM 1.00 add-on, KS 1, (i) and (ii); **add ceramic ESR x2 and DCR x1.3 as one extra bit** (not covered in SIM_004) | averaged, TE 100 n, VIN 4.75 | VSM 1.00: 1.0 V >= 0.955 V aim, 1.2 V >= 1.14 V at every corner; VSM 0.98: report (PDN-5) | F-1, F-2, PDN-5 |
| **S13-1** | Loop gain, 512 corners x 2 loads, KS 10 and KS 1 | **add Buck1** (inject at VINJ1, T = -V(VDD_1V2)/V(FB1); Buck1 load 0.3 / 1.0 A); Buck2/3 as SIM_004 | PM >= 45 deg, GM >= 10 dB where a -180 deg crossing exists, **all three of Buck1/2/3** | PDN-4, PDN-8 |
| **S13-2** | Zout | nominal + 8 corners, KS 10 / KS 1; add VDD_1V2 (no target defined before: report, and check the C-4.11.4 b-style margin: 1.2 V S5/S7 margin >= 3 mV) | VDD_1V0_RF <= 16.7 mohm (KS 10); KS 1 via C-4.11.4 b (now 6.1 mV expected); VDD_1V8_RF <= 90 mohm | REQ-014 |
| S8 | Damper sensitivity | R95-R99 22/33/47 mohm; **R100 5/10/15/20 mohm** with C79 ESR 10/25; R94 as SIM_004 | Buck1 PM >= 45 deg up to R100 15.15 + ESR 25 + 5 mohm layout | PDN-8 |
| **Not run in SIM_004, required now:** | | | | |
| S2/S3/S6 | Ripple, switching | fsw 3.6/4.0/4.4 MHz; VIN 4.75/5.25; **add VDD_1V2 ripple** (C79 R-C branch adds no 4 MHz attenuation by itself; check) | >= 6 dB to SWRS219F Table 7-2 at every pin | REQ-014 |
| S7-rip | Ripple at the worst corners | source-worst + two AC-worst corners from S4 | >= 6 dB | REQ-014 |
| S4 | AC transfer, 512 corners | as SIM_004 plan (CD_008 netlist) | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | REQ-014 |
| S12 | Chirp-synchronous lines, switching, normal and Mode N chirp | as SIM_003 | VCO/RF and CLK/RF line ratios (C-4.11.4 c) | REQ-014 |
| S13-3 | Step 0.1 -> 2.0 A (1.0 V) and **0.3 -> 1.0 A (1.2 V)**, 100 ns | nominal + 4 corners, KS 1/10 | settle <= 3 cycles, overshoot < 50 % of droop | PDN-4 |
| S9 | Power / efficiency, REQ-015 | as SIM_003 (input power, per-rail power, PMIC loss) | report vs REQ-015; about 3.9 W in [E] | **REQ-015** |
| S5-sw | Switching chirp run, small step | one KS 10 run at 1 ns gear on CD_008 (artifact already shown in SIM_004; only confirm the envelope) | envelope in window outside the known artifact windows | REQ-014 |
| S10 / S11 | C27 fallback / remote sense | not run | - | - |

Order: S0, S1, S13-1 (with Buck1), S13-2, S5, S7-KS1, S4, S2/S3/S6, S7-rip, S7, S8, S12, S13-3, S9, S5-sw.
Return to circuit-designer: any window violation, KS 1 VSM 1.00 1.0 V < 0.955 V or 1.2 V < 1.14 V, Zout > 16.7 mohm at KS 10, PM < 45 deg (any of Buck1/2/3), inrush > 80 % of ILIM_FWD min, start-up peak > 1.12 V before or > 1.05 V after NRESET.

## CD_007 test list: SIM_004 (superseded by SIM_005 above; kept for traceability)

### SIM_004 - LTspice PDN, rev 0.4 CD_007 (REQ-013, REQ-014, REQ-015; PDN-3/4/5/6/7)

Base netlist: `circuit_design/pdn.cir` **CD_007** (C42/C43 + R95-R98 33 mohm on VDD_1V0_RF, C27/C33 now via R98/R97, RPCB10 0.7 mohm, R94 10 mohm, R93 15 mohm, BUCK soft-start timer from VIN > 2.75 V). Rebuild the SIM_003 template from it; do not patch SIM_003 netlists by hand. SIM_003 results are void for CD_007 except as a comparison column.
Simulator: LTspice 26.x (state version from the .log). Model status unchanged: behavioural LP87524J (KS 10 calibrated, KS 1 slow bound); not TI's loop.

**Run logistics (SIM_003 F-1 lesson):** split factorial/MC sets into files of <= 16 steps; check free disk before each file (stop below 10 GB); `.save` only the measured nodes and delete each .raw after `.meas` extraction; a run with a step header but no `.meas` lines is a FAIL-TO-RUN, re-queue it, never count it as a pass. Report coverage (files planned / completed) at the top of the results.

**New tolerance parameters for every corner set (in addition to the SIM_003 set):** R95-R98 33 mohm +/-1 % (and +5 mohm layout, i.e. 33-38.3 mohm); VDD_1V0_RF polymer ESR (C27, C33, C42, C43) 10/25 mohm, one shared corner bit; C28/C29 ESR 10/25 mohm; R93 15 +/-1 %, R94 10 +/-1 % (+0/+5 mohm layout); RPCB10 0.7 mohm (LC-1 limit; also report 1.0 mohm once at nominal for comparison).

| ID | What | Configuration | Designer expectation (CD_007 scratch LTspice, not of record) | Pass limit | REQ / issue |
|---|---|---|---|---|---|
| S0 | .op, static and chirp-max | nominal | 1.0 V about 0.999 / 0.996 V | report | - |
| S1 | Start-up | KS 10 and KS 1; VIN 4.75/5.0/5.25 V with the 200 us ramp; **plus SLEW = 4.4k (max slew) and a 10 ms VIN ramp** (checks the UVLO-timed soft start) | IL2 2.44 A, IL3 1.16 A (no load, 3.8 mV/us); about 2.8 / 1.34 A at 4.4 mV/us; NRESET margin 11.64 ms | rails in window before NRESET, margin >= 10 ms; **inrush: I_L,pk + 0.22 A (Buck2) / + 0.32 A (Buck3) <= 80 % of ILIM_FWD min = 3.76 A (Buck2) / 3.36 A (Buck3)** [V SNVSAW2B; C-4.12.3]; also report VIN_5V at regulator start (must be >= 2.75 V by construction) | REQ-014, PDN-7 (F-5) |
| S2/S3/S6 | Ripple, switching | fsw 3.6/4.0/4.4 MHz; VIN 4.75/5.25 | close to SIM_003 (1.0 V >= +10.9 dB); the series dampers do not act at 4 MHz | >= 6 dB to Table 7-2 at every pin | REQ-014 |
| S7-rip | Ripple at worst corners | source-worst (VIN 5.25, 4.4 MHz) and the two AC-worst corners re-picked from the new S4 | >= +7.9 dB | >= 6 dB | REQ-014 |
| S4 | AC transfer, 512 corners (+ new bits) | as SIM_003 | 1.0 V peaking lower than SIM_003 (more damping) | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | REQ-014 |
| S5 | Chirp load, averaged, nominal | TE 1 us and 100 ns; KS 1 / 1.5 / 10; stimuli (i) and (ii) | KS 1 TE 100 n: (i) **0.95527 V**, (ii) **0.95948 V**; KS 10: 0.9838 / 0.9842 V; max 1.0227 V (KS 1) | 1.0 V 0.95-1.05; 1.8 V 1.71-1.90; 1.2 V 1.14-1.32; 3.3 V 3.135-3.465. **Target KS 1 (i) >= 0.955 V** (PDN-7) | REQ-014, F-3 |
| S5-sw | Chirp load, **switching**, small time step (SIM_003 F-2) | TE 1 us and 100 ns, KS 10; **max step 1 ns and 0.5 ns**; method gear and trap (cross-check); also `.options plotwinsize=0`; zoom at the SIM_003 spike times 0.905 and 1.31 ms | no single-instant spikes; envelope about 0.98-1.013 V | windows as S5. A spike that changes with step size/method is a numerical artifact: show both runs. A spike that persists is a FAIL | REQ-014, F-2 |
| S6-load | S5 at VIN 4.75/5.25 | KS 1 and 10 | as S5 | as S5 | REQ-013 |
| **S7** | **Full transient tolerance set (not run in SIM_003)**: factorial 512 corners (SIM_003 set + new bits above, or a 512 subset that keeps every new bit) x stimuli (i) and (ii), KS 10; **Monte Carlo 100 x 2 stimuli**, KS 10 | averaged, TE 100 ns | 1.0 V worst about 0.96 V (KS 10) | windows as S5 at every corner; report min/max and distribution | REQ-014, F-1 |
| **S7-KS1** | 64-corner subset (VSM, ceramic C, L5, polymer ESR, C28 ESR, R95-R98) with KS 1, stimuli (i) and (ii) | averaged | VSM 0.98 corners fail (setpoint -20 mV) - report | report (PDN-5 disposition) | PDN-5 |
| S8 | Damper sensitivity | R95-R98 22/33/47 mohm; R94 5/10/15/47 mohm; C28/C29 ESR 10/25; polymer ESR 10/25: S13-1 PM, S13-2 Zout, S5 KS 1 min | Buck3 PM >= 55 deg at R94 10 mohm; Zout 12.0-15.8 mohm | report; **Buck3 PM >= 45 deg for R94 <= 15 mohm + ESR 25 + 5 mohm layout** | F-6 |
| S9 | Power | as SIM_003 | about 3.9 W in | report | REQ-015 |
| S10 | C27 fallback (J30) | **deferred**: only if TI sets a hard Cout ceiling (PDN-3); not part of SIM_004 | - | - | PDN-3 |
| S11 | Remote sense | not repeated (SIM_003: unstable; local sense kept) | - | - | - |
| S12 | Chirp-synchronous lines, switching, normal and Mode N chirp | as SIM_003 | as SIM_003 | as SIM_003 | REQ-014 |
| S13-1 | Loop gain, 1024 steps (512 corners x 2 loads), KS 10 and KS 1 | as SIM_003 + new bits | Buck2 PM 58-108, Buck3 >= 55 deg (64-corner designer run) | PM >= 45 deg, GM >= 10 dB where a -180 deg crossing exists | PDN-4, F-6 |
| **S13-2** | Closed-loop Zout | nominal **and** 8 corners: polymer ESR 10/25 x L5 x0.8/1.2 x ceramic C x0.8/1.0, KS 10 and KS 1 | VDD_1V0_RF **13.2 mohm** nominal KS 10 (12.0-14.5 over ESR x L5); KS 1 34.5 mohm (loop-limited); VDD_1V8_RF 52.7 / 43.0 mohm | VDD_1V0_RF <= 16.7 mohm, VDD_1V8_RF <= 90 mohm (1 kHz-1 MHz); where KS 1 exceeds, PASS only if S5/S7 at KS 1 keeps >= 3 mV margin (C-4.11.4 b) | PDN-6, F-4 |
| S13-3 | Step 0.1 -> 2.0 A, 100 ns | IDX nominal + 4 corners, KS 1/10 | droop slightly lower than SIM_003 | settle <= 3 cycles, overshoot < 50 % of droop | PDN-4 |

Order: S0, S1, S13-2, S13-1, S5, S5-sw, S4, S2/S3/S6, S7 (longest; queue in <= 16-step files), S7-KS1, S8, S12, S13-3, S9.
Return to circuit-designer: any window violation, Zout > 16.7 mohm at KS 10, PM < 45 deg, inrush > 80 % of ILIM_FWD min, S5-sw spikes that do not depend on the time step.

## CD_005 test lists (SIM_003/EM_004; superseded for the PDN by SIM_004 above; EM_004 still current; supersede the tables below where they differ)

Nothing here is simulation verified. The designer used a Python linear replica of the averaged buck paths (it reproduces SIM_002 to 0.1-0.4 mV) and two LTspice 26.1.1 nominal runs of the CD_005 pdn.cir (component_calculations.md C-4.11). Those are design checks, not results of record.

### SIM_003 - LTspice PDN, rev 0.4 CD_005 (REQ-013, REQ-014; PDN-3/4/5/6)

Netlist: `circuit_design/pdn.cir` (CD_005). Model classes unchanged (a.1). New parts: C28/C29 polymer CAPR 100 uF, ESR 15 mohm (corner 10/25 mohm), 1.5 nH, each in series with R93/R94 15 mohm ideal (corner +/-1 %); L5 BEAD 40 nH / 0.78 mohm; L6 BEAD 150 nH / 3.5 mohm. New probe nets: nd28, nd29 (= N_D28, N_D29).

| ID | Scenario | Method | Expected (designer) | Pass limit | REQ / issue |
|---|---|---|---|---|---|
| S0 | Operating point | as SIM_002 | VDD_1V0_RF 0.9989 / 0.9964 V (0.6 / 2.0 A; R_s 1.78 mohm) | report | REQ-014 |
| S1 | Start-up, KS 10 and KS 1, VIN 4.75/5.0/5.25 | as SIM_002; **record peak inductor current of Buck2/Buck3 during soft start** | margin about 11.6 ms; inrush Buck2 about 1.8 A, Buck3 about 1.1 A | rails in window before NRESET, margin >= 10 ms; inrush reported against ILIM (open until TI answers, C-4.10.1) | REQ-014, PDN-6 |
| S2/S3/S6/S7 ripple | as SIM_002 (fsw 3.6/4.0/4.4 MHz, VIN corners, AC-worst and source-worst corners) | switching | 1.0 V >= +7.9 dB, 1.8 V >= +9 dB (dampers do not change the 4 MHz source) | >= 6 dB margin to Table 7-2 at every pin | REQ-014 |
| S4 | AC transfer, 256 corners | as SIM_002 | 1.0 V peaking <= 5.1 dB; H(4 MHz) <= -47 dB | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB | REQ-014 |
| S5 | Chirp load, nominal, KS 10 / **KS 1.5** / KS 1 | averaged, TE 1 us and 100 ns. **Two stimuli:** (i) SIM_002 stimulus (0.6 A static load 0.2 ms before the first chirp); (ii) **pre-loaded** (static load on >= 2 ms before the first chirp) | KS 10: 0.9783-1.0125 V; KS 1 (i): 0.9485 V (designer LTspice); KS 1 (ii): about 0.953 V; KS 1.5 (i): about 0.958 V | 1.0 V 0.95-1.05; 1.8 V 1.71-1.90; 1.2 V 1.14-1.32; 3.3 V 3.135-3.465 | REQ-014, **PDN-5** |
| S7 | Factorial 256 corners (SIM_002 set; add b8: C28/C29 ESR 10/25 mohm, i.e. 512 or a 256 subset) + MC 100, KS 10 | as SIM_002 | 1.0 V worst about 0.957 V | as S5 | REQ-014 |
| S7-KS1 | **New:** 64-corner subset (VSM, C, L5, ESR, polymer ESR, C28 ESR) with KS 1, stimulus (ii) | averaged | about 0.93 V at VSM 0.98 (expected FAIL, report) | report only (PDN-5 disposition) | PDN-5 |
| S8 | Damper sensitivity | R93/R94 = 0 / 10 / 15 / 33 / 47 mohm and C28/C29 ESR 10/25 mohm: S13-1 PM and S5 1.0 V min | PM maximum near R_total 20-30 mohm | report | PDN-4 |
| S10 | **Capacitance-neutral fallback J30** | C28 removed; C27 moved from VDD_1V0_RF to VB2_1V0 in series with R93 (15 mohm); S5/S7/S13-1 | KS 10 worst about 0.953 V; PM 66-75 deg | report (fallback if TI sets a hard Cout ceiling) | PDN-3/4 |
| S11 | Remote sense (R48), informative | as SIM_002 with the dampers | | report | - |
| S12 | Chirp-synchronous lines | switching, DFT at the chirp-rate harmonics 11.2 / 134.7 / 269.4 kHz on VDD_1V0_RF, VDD_1V8_RF, VCO, CLK; **repeat with the Mode N fallback chirp (period 77.0 us, ramp 47 us: harmonics of 12.99 kHz)** | VCO/RF ratio about +1.3 dB at 134.7 kHz, -2.8 dB at 269.4 kHz; 1.0 V line about 1.6 mVrms | **VCO/RF and CLK/RF <= 0 dB at the harmonic nearest 275 kHz and <= +3 dB at the harmonic nearest 137.5 kHz**; absolute line levels report only (Table 7-2 does not apply to chirp-synchronous lines, C-4.11.4 c) | REQ-014 |
| S13-1 | Loop gain (BUCKLIN, Middlebrook), 256 corners x 2 loads, KS 10 and KS 1 | as SIM_002 | Buck2 PM 61-77 deg, Buck3 57-65 deg (replica, 16/8 corners) | PM >= 45 deg; GM >= 10 dB where a -180 deg crossing exists (behavioural model only; PDN-3 still needs TI) | PDN-4 |
| S13-2 | Closed-loop Zout, nominal, KS 10 and KS 1 | 1 A AC probe, 1 kHz-10 MHz | VDD_1V0_RF about 23-25 mohm peak (KS 10); VDD_1V8_RF about 60 mohm | **absolute: VDD_1V0_RF <= 16.7 mohm and VDD_1V8_RF <= 90 mohm over 1 kHz-1 MHz; where exceeded, PASS only if S5/S7 at the same KS passes with >= 3 mV margin** (C-4.11.4 b). VB2/VB3 report only | PDN-6 |
| S13-3 | Step 0.1 -> 2.0 A, 100 ns | as SIM_002 | droop about 25 mV KS 10, no ringing | settle <= 3 cycles, overshoot < 50 % of droop | PDN-4 |
| S9 | Power | as SIM_002 | about 3.9 W in | report | REQ-015 |
Notes: KS 1.5 is new: it shows how steep the KS 1 cliff is (C-4.11.3). Report every S5/S7 result for both stimuli. Use the CD_005 pdn.cir unchanged except for the scenario parameters, KS and the S8/S10 edits.

### EM_004 - openEMS, rev 0.4 CD_005 (REQ-001a, REQ-001b, REQ-001c, REQ-018; EM-4/5/6, REG-1)

Base: `openems/em003_feed.py` with `--scale 1.5` (EM_003-f mesh: 6 substrate cells, 12.15 M cells for RX6). **Every EM_004 run uses the x1.5 mesh** except -f. Same port, PML_8, NF2FF, end criterion -50 dB. Report openEMS version, cells, min/max cell, end criterion reached.
Dimensions (C-11.2): RX6 L 1.269/1.257/1.244/1.232/1.219/1.207, QWT 0.254 x 0.720 mm; TX4 L 1.252/1.239/1.227/1.214, S1 0.292 x 1.154 + S2 0.085 x 1.376 mm; W 1.605, ws 0.059, ls 1.357 mm, h 0.102 mm, er 3.48.
Bands: **N_ramp = 60.75-63.32 GHz** (adopted fallback chirp), **N_ADC = 61.46-63.24**, F_ramp = 61.55-62.61, **F_ADC = 62.00-62.59** GHz. Also report the old 60.25-63.48 band for comparison.

| ID | Structure | Outputs | Pass limit | Order / runtime |
|---|---|---|---|---|
| EM_004-a | RX6, corrected L, QWT, h 0.102 | S11 58-66 GHz; G, Gbs, el peak, SLL at 60.0/60.75/61.46/62.0/62.4/63.0/63.24/63.5/64.0 GHz | S11 <= -4 dB over N_ramp (REQ-001a needs N_ADC); <= -10 dB over F_ADC (target also F_ramp); squint <= +/-5 deg over N_ADC; G(62.0) >= 13.0 dBi | 1st, about 55 min |
| EM_004-b | TX4, corrected L, 2-section, h 0.102 | as -a plus **G_TX,max over 60-64 GHz at <= 0.2 GHz steps (21 points)** | as -a for S11; **TX squint <= +/-5 deg over F_ADC and Gbs >= G_peak - 1.5 dB over N_ADC** (design-target change, C-11.2); **G_TX,max <= 12.8 dBi** (else C-12 is redone: 17 dB) | 1st (parallel with -a if resources allow) |
| EM_004-c | Feed retune, **only if -a or -b miss** | RX: QWT W 0.234/0.254/0.274 x l 0.700/0.720/0.745 mm. TX: S1 l 1.054/1.154/1.254 x S2 W 0.075/0.085/0.095 mm. 3 x 3 each | S11 | best point by max(worst N_ramp, worst F_ramp + 6 dB) | 2nd |
| EM_004-d | TX4 squint trim, **only if -b fails the squint target** | ls 1.317 / 1.277 mm (-40/-80 um) at the -b or -c feed | squint, S11 | as -b | 2nd |
| EM_004-e | Tolerance at the final dimensions | h 0.0847 / 0.1193 mm, and h 0.0893 / 0.1147 mm (+/-0.5 mil option); RX and TX | S11 min frequency, -4/-10 dB bands, G_max | REQ-001a over N_ADC / F_ADC **after allowing a chirp start shift** (Mode N start 60.75-61.38 GHz; Mode F start 60.0-62.94 GHz): report the start-frequency window that passes at each corner; report full-ramp results too | 3rd |
| EM_004-f | Convergence | final RX6 at mesh x2.0 (if memory allows; otherwise x1.75) | S11 min shift vs x1.5 | < 0.5 % shift, S11 min within 2 dB | 3rd |
| EM_004-g | TX4 QWT control (0.182 x 0.73 mm) at the corrected L | S11, squint, G_max | - | report (TX fallback decision) | optional, with -b |
Expected [E]: after the +22 um correction the x1.5-mesh results should be close to the EM_003 nominal-mesh results: RX QWT N_ramp about -4.9 dB, F_ramp about -10.5 dB, squint +0..+4 deg; TX N_ramp about -5.9 dB, F_ramp about -11.6 dB, squint +1..+6 deg (+5..+6 at the top of N_ADC), G_TX,max about 12.4 dBi.
Not covered (state as limits): BGA transition, rough copper, solder mask, radome, coupling between columns (EM-3/EM-4 of b.2 are still to be run once the columns pass).

---

## Part (a) - LTspice PDN, rev 0.4 (REQ-013, REQ-014, REQ-015 inputs)

### a.1 Models needed

| Item | Model in pdn.cir | Class | Upgrade for record |
|---|---|---|---|
| LP87524J-Q1 bucks (XB0-XB3) | SIM_001 behavioural buck, now the pdn.cir default: KS 10 (KP 20, KI 2e5), RI 0.05, buck-node capacitor ESL 0.9 nH (ESLB), energy-conserving input current (Bin), enable gating | behavioural, calibrated to 2 datasheet points (SIM_001 CAL_RIPPLE / CAL_LOOP) | Re-run CAL_RIPPLE if needed; rev 0.4 local capacitance is 3 x 22 uF (Buck2) and 2 x 22 uF (Buck3; the datasheet bench condition). Keep KS 1 as slow-loop sensitivity (F-4). TI SIMPLIS / TI data (C-4.10) for anything about stability |
| Ceramic caps | R-L-C at assumed DC-bias C [E] | generic | Murata SimSurfing models (GCM31CR71A226KE02, GRM21BR70J226ME, GRM155R70J105KA12D, GRM188R60J475KE19D; CD_011 BOM parts: GRM185R61C475KE11D for C68/C77/C90/C91, GRM21BZ70J226ME44L for C30-C32/C50/C51 - DC-bias curves NOT verified, C90/C91 must be >= 3.0 uF at 1.8 V). **Important:** the 4 MHz result depends on the ESL ratio of the 22 uF and 1 uF parts (antiresonance near fsw, C-4.9); vendor models are needed for the result of record |
| C33 polymer / **C52 polymer (CD_004)** / C27 (DNP option) | C33 100 uF, ESR 15 mohm (corners 10/25); **C52 100 uF, ESR 30 mohm (corners 25/40)**, 1.5 nH; C27 commented out in pdn.cir | generic | KEMET K-SIM model of the chosen part (candidate T520V107M006ATE015 [U]); corners ESR 10 / 25 mohm |
| L5, L6 | L + DCR // 50 ohm (BEAD subckt): L5 33 nH / 1 mohm (+ RPCB10 1 mohm); L6 150 nH / 5 mohm (+ RPCB18 3 mohm). R92 deleted (CD_004) | generic | vendor model once RQ-1 selects the parts; include L vs DC bias (L5 carries 2 A) |
| FB3/FB4 | 0.5 uH + 0.1 ohm // 220 ohm | generic | Murata BLM18PG221SN1D model (F-3 depends on its real Q at 100-300 kHz) |
| R90/R91 | 0.68 ohm ideal | ideal | none |
| IWR6843 loads | unchanged from rev 0.3: 1.0 V 0.6 A + 1.4 A chirp, 1.8 V 0.30 + 0.45 A, VCO 0.05 A, CLK 0.03 A, 1.2 V 0.3 -> 1.0 -> 0.1 A, 3.3 V 75 mA; TE 1 us and 100 ns | behavioural [E] | replace with the TI chirp current profile when available (C-4.10 item 6) |
| Input | **VBAR (barrel, 4.75/5.0/5.25 V)**, D1 0.30 V + 0.06 ohm, F1 0.05 ohm [E] | ideal/generic | update when D1/F1 are selected (RQ-1) |

### a.2 Net names to probe

VIN_BARREL, VIN_OR, VIN_5V, VDD_3V3, VDD_1V2, VB2_1V0, VDD_1V0_RF, VB3_1V8, VDD_1V8_RF, VDD_1V8_VCO, VDD_1V8_CLK, nvd (VCO damper mid-node), nkd (CLK damper mid-node), NRESET, OK, DB. Currents: I(VBAR), inductor currents via the Vsen of each BUCK instance.

### a.3 Expected operating points (designer calculations, for comparison only)

| Net / quantity | Expected | Source |
|---|---|---|
| **CD_004 values (supersede the rows below where they differ)** | | |
| VB2_1V0 / VB3_1V8 | 1.000 V / 1.800 V (OTP, no write) | C-4.0 |
| VDD_1V0_RF static | 1.000 - 0.6 A x 2 mohm = 0.9988 V; at 2.0 A: 0.996 V | C-4.0.1 |
| VDD_1V0_RF under chirp | nominal 0.9737-1.0166 V (full netlist, 1 us edges); worst corner 0.9512-1.0391 V (designer sweep I1, 100 ns); with C27: 0.9566-1.0337 V | C-4.0.1 |
| VDD_1V8_RF / VCO / CLK under chirp | nominal 1.7817-1.8067 / VCO min 1.7759 / CLK min 1.7779 V; worst corner RF 1.7429-1.8449, VCO min 1.7345, CLK min 1.7371 V (sweep J6, C52 ESR 40 mohm) | C-4.0.2 |
| 1.8 V filter peaking / 4 MHz worst margin | +2.7 to +3.9 dB / +8.5 to +8.8 dB (closed form, ideal source; this model gave the CD_003 network +7.2 dB / +7.8 dB) | C-4.0.2 |
| 1.0 V filter peaking | +4.7 dB (C33 ESR 10 mohm) / +2.7 dB (25 mohm); 4 MHz worst margin +4.5 to +4.7 dB (unchanged) | C-4.0.1 |
| Input current (barrel) | 0.840 A avg / 1.162 A peak (model); 1.48 A worst by hand (eta 0.80, 4.75 V) | C-2.2 |
| **CD_003 values (superseded where above differs)** | | |
| VB2_1V0 / VB3_1V8 | 1.010 V (VO2) / 1.820 V (VO3); 1.000 / 1.800 V in the no-write case | C-4.5, C-4.9 |
| VDD_1V0_RF static | 1.010 - 0.6 A x 5 mohm = 1.007 V; at 2.0 A: 1.000 V | C-4.3 |
| VDD_1V0_RF under chirp, nominal parts, KS 10 | 0.980-1.022 V (designer full-netlist sanity run); worst corner 0.9577-1.0448 V (designer sweep H6) | C-4.4, C-4.9 |
| VDD_1V8_RF static at 0.85 A | 1.820 - 0.85 x 28 mohm = 1.796 V; under chirp (nominal) 1.778-1.826 V | C-4.9 |
| VCO min under chirp (nominal) | 1.771 V; worst corner about 1.721 V (derived from sweep E3 + 20 mV) | C-4.9 |
| Input current, S0 load set (all Table 7-3 maxima) | 1.2 A in the behavioural model (conduction losses only); up to 1.59 A with eta 0.80 at 4.75 V (hand calc) | C-2 |
| 4 MHz tone at VDD_1V0_RF | 4.6 uVrms nominal (+7.5 dB), 5.6-5.8 uVrms worst with L x0.8 (+5.6 to +5.8 dB; +4.5 dB with L x0.7) (closed form, 0.7 dB pessimistic vs SIM_001) | C-4.2 |
| 4 MHz tone at VDD_1V8_RF | 4.0 uVrms nominal, 6.9 uVrms worst (closed form was about 2 dB pessimistic vs SIM_001 for 1.8 V) | C-4.9 |
| 1.0 V filter: H(3.6/4.0/4.4 MHz), peaking | -47.8 / -46.5 / -45.2 dB; +1.9 dB at 57 kHz (ESR 15 mohm), +2.6 dB at 10 mohm, +1.2 dB at 25 mohm | C-4.2 |
| 1.8 V filter peaking | +4.0 dB nominal, +5.4 dB worst corner (about 60 kHz) | C-4.9 |
| VCO/RF and CLK/RF transfer peak | +1.4 dB nominal, +2.1 dB worst corner (was +16.9 dB); at 275 kHz -3.1 dB | C-4.8 |
| NRESET release | 16-19 ms after VIN, unchanged | schematic 4 |

### a.4 Expected waveforms

- SCEN 1: as rev 0.3. Buck2/Buck3 come up at 1.000 / 1.800 V (OTP) and stay there (CD_004: no write).
- SCEN 2: buck-node ripple about one third (Buck2, 3 x 22 uF local) and one half (Buck3, 2 x 22 uF) of rev 0.3. Pin tones per a.3.
- SCEN 3: 1.0 V droop at each chirp start, well-damped (C33 ESR close to the filter Z0 of 27 mohm), overshoot at chirp end. 1.8 V: damped response; the VCO/CLK nodes follow VDD_1V8_RF without the rev 0.3 ring at 250 kHz.

### a.5 Scenarios and pass limits (re-run everything; SIM_001 numbering kept)

| ID | Scenario | Method | Pass limit | REQ |
|---|---|---|---|---|
| PDN-S0 | Operating point | settled averaged transient (as SIM_001) | report vs a.3 | REQ-014 |
| PDN-S1 | Start-up and sequencing | as rev 0.3 (VO2 = 1.000 V during start-up) | all rails in window before T_NRST; T_NRST - last PGOOD-OK >= 10 ms; no overshoot | REQ-014, SWRS219F 7.12.1 |
| PDN-S2/S3 | Ripple at the pins, fsw 3.6/4.0/4.4 MHz | switching, FFT as SIM_001 | Table 7-2 with the fsw-band rule (11 uVrms 1.0 V, 13 uVrms 1.8 V); **target >= 6 dB on all four pins at every corner (F-5)** | REQ-014 |
| PDN-S4 | AC transfer and impedance | as SIM_001 | H(4 MHz) <= -41.3 / -43.1 dB; **peaking <= 6 dB** (expect a 1.0 V exceedance of about 0.5 dB at C33 ESR 10 mohm: report it); VCO/RF and CLK/RF peak <= 6 dB (F-3) | REQ-014 |
| PDN-S5 | Chirp load steps (VO2 1.000, VO3 1.800) | averaged and switching, TE 1 us and 100 ns, KS 10 (record) and KS 1 (sensitivity) | 1.0 V 0.95-1.05 V; 1.8 V 1.71-1.90 V (RF, VCO, CLK); 1.2 V 1.14-1.32 V; 3.3 V 3.135-3.465 V | REQ-014 |
| PDN-S6 | Input 4.75 / 5.25 V | as SIM_001 | as S2/S5; VIN_5V >= 2.8 V | REQ-013 |
| PDN-S7 | Worst case | 64-corner factorial (or more): setpoint +/-2 % on all bucks, ceramic C x0.8/1.0, L5/L6 L x0.8/1.2 (inductor +/-20 %; also run x0.7/1.3 as in SIM_001 for comparability), FB3/FB4 L x0.7/1.3, DCR x1.0/1.3 (L5/L6 modelled at their max DCR, so x1.3 is extra pessimism), ceramic ESR x1/2, **C33 ESR 10/25 mohm, C52 ESR 25/40 mohm**, L5 DCR 0.7/1.0 mohm, PCB 1.0 mohm, TE 100 ns; plus Monte Carlo; **VO2 = 1.000 V, VO3 = 1.800 V (CD_004)** | as S2 and S5 at every corner; report the 1.0 V min/max and the excursion distribution | REQ-014 |
| PDN-S8 | Damping sensitivity | C33 ESR 5/10/15/25/40 mohm; **C52 ESR 15/25/40/60 mohm**; R90/R91 0.47/0.68/1.0 ohm | report peaking, droop, H(4 MHz) | F-2, F-3 |
| PDN-S9 | Power | as SIM_001 | report; REQ-015 still needs TI efficiency curves | REQ-015 |
| **PDN-S10** (CD_004) | C27 option fitted | S7 with XC27 un-commented | report the 1.0 V min/max and the Buck2 S13 result with 336 uF; informs the C27 decision (CD4-1) | REQ-014 |
| **PDN-S11** | Remote-sense option (R48 fitted, R47 removed), informative | FB of XB2 tied to VDD_1V0_RF | report only. The behavioural loop is not TI's; a stable or unstable result here does not qualify R48 (C-4.6) | - |
| **PDN-S13** (CD_004, user decision 2) | **Loop-stability check, Buck2 (236 uF) and Buck3 (204 uF)** | (1) Loop gain of XB2 and XB3 by voltage injection (Middlebrook; 1 mohm-isolated AC source in the FB path between VB2_1V0/VB3_1V8 and the BUCK fb pin, SW=0 averaged model) with the full output network, KS 10 and KS 1, all S7 capacitor/ESR/L corners, I_load 0.6 and 2.0 A (Buck2), 0.3 and 0.75 A (Buck3). (2) Closed-loop output impedance at VB2_1V0 and VDD_1V0_RF (1 A AC probe), 1 kHz-10 MHz. (3) Time domain: 0.1 -> 2.0 A step, 100 ns, at VDD_1V0_RF; count the ring cycles. (4) Start-up (S1) with the full capacitance: inrush per buck and time to PGOOD | Phase margin >= 45 deg and gain margin >= 10 dB at every corner; no closed-loop |Z| peak above 2 x its 1 kHz value; step settles within 3 cycles with overshoot < 50 % of the droop; start-up inrush below the current limit (designer estimate 0.84 A Buck2, 0.77 A Buck3). **State that the behavioural loop is not TI's current-mode compensation: a pass here is a consistency check only, the TI E2E answer (component_calculations.md C-4.10.1) is still required to close PDN-3** | PDN-3 |
| **PDN-S12** | F-3 check in the time domain | S5 load set; FFT of V(VDD_1V8_VCO) and V(VDD_1V8_CLK) at 134.7/269.4 kHz (O-1 method) | VCO/RF line ratio at 269 kHz <= 0 dB (was +13.6 dB) | REQ-014 |

Not coverable in SPICE (state as limits): TI loop stability with 236 uF on Buck2 and 204 uF on Buck3 (PDN-3; S13 is only a behavioural consistency check), PCB magnetic coupling of L3/L4 into L5/L6, the true IWR6843 chirp current, thermal.

### a.6 Designer sanity-sweep evidence (not results of record)

Scratch runs, LTspice 26.1.1, 1.0 V sub-network only (Buck2 averaged KS 10 + network + I10s/I10c), 64-corner factorial (setpoint +/-2 %, C x0.8/1, L x0.7/1.3, DCR x1/1.3, ceramic ESR x1/2, C33 ESR 10/25 mohm), are summarised in C-4.9. The simulation engineer must not reuse them; they guided the design only.


---

## Part (b) - openEMS antenna and feed (REQ-001a, REQ-001b, REQ-001c, REQ-018)

### b.0 CD_004 request: **EM_003** graded columns with 2-section feed transformers (ANT-1)

Inputs: component_calculations.md C-11.1, schematic_design.md 3.5. Use `openems/em002_stagger.py` extended with a second feed section (section 1 at the GCPW/MSL side, section 2 at patch 1), same mesh rules, port, PML, NF2FF and -50 dB end criterion as EM_002 (report openEMS version, cell count, min/max cell, end criterion reached).

| ID | Structure | Dimensions | Outputs | Pass limit |
|---|---|---|---|---|
| EM_003-a | RX6 lin2c + 2-section feed | L 1.247/1.235/1.222/1.210/1.197/1.185, W 1.605, ws 0.059, ls 1.357; S1 0.086 x 1.379 mm, S2 0.304 x 0.319 mm (replaces QWT 0.254 x 0.72) | S11 58-66 GHz; -4/-6/-10 dB bands; broadside and peak gain at 60.5/62.0/63.5 GHz; elevation peak angle and SLL at 60.0/60.5/62.4/63.5/64.0 GHz | **S11 <= -4 dB over 60.25-63.48 GHz (Mode N)**; S11 <= -10 dB over 61.55-62.61 GHz (Mode F); squint <= +/-5 deg over 61.62-63.40; gain at 62.0 GHz within 0.5 dB of EM_002 (13.5 dBi) |
| EM_003-b | TX4 lin_tx + 2-section feed | L 1.230/1.217/1.205/1.192; S1 0.292 x 1.154 mm, S2 0.085 x 1.376 mm | as -a; G_TX,max over 60-64 GHz | as -a; **G_TX,max <= 12.2 dBi** (else C-12 back-off is redone) |
| EM_003-c | -a and -b with the 75 um / ls 1.347 mm series line | | as -a | same; decides ANT-FAB-1 for the graded columns |
| EM_003-d | Tuning, only if -a/-b miss | sweep S1 length +/-0.10 mm and S2 width +/-0.05 mm (3 x 3) | S11 | report the best point; the designer circuit model predicts RX -6.1 / -12.1 dB and TX -5.1 / -11.1 dB (B_N / B_F worst) nominal |
| EM_003-e | Sensitivity (EM-6 subset) | -a and -b at h 0.0847 / 0.1193 mm | S11 bands | report; circuit model predicts worst B_N -5.1 (RX) / -3.9 dB (TX) |
| EM_003-f | Mesh x1.5 (EM-2c) on -a | | f shift, S11 | report the absolute correction to apply to all L |
Expected (circuit model on de-embedded EM_002 Z_col, ideal lines, no step discontinuities): S11 RX at 60.25/61.55/62.0/62.61/63.48 GHz = -6.1/-12.1/-13.6/-12.1/-9.5 dB; TX = -5.1/-11.1/-13.1/-11.1/-6.8 dB. Discontinuities at the 0.085 <-> 0.30 mm steps and at the patch edge will shift these; a shift of the whole response by < 0.3 GHz is expected.
If EM_003 fails the Mode N low edge after -d: report it; the designer fallback is the trimmed Mode N chirp (C-11.1: 60.75 GHz start, ADC start 13 us, ramp 47 us, ADC band 61.46-63.24 GHz), which needs S11 <= -4 dB only over 60.75-63.32 GHz.

**Rev 0.4 CD_003 note (kept):** no new EM work was requested by CD_003. Antenna geometry is **pending ANT-1** (other task). EM_001 results apply to the geometry they simulated. Updates from EM_001 adopted in rev 0.4: series line 75 um (89 ohm, ls 1.347 mm for RX6), tuned L/ls recorded in schematic_design.md 3.5, TX back-off 16 dB (C-12) based on G_TX,max 12.2 dBi. The CD_002 text below is kept unchanged for reference; where it says 100 ohm / 59 um, 14 dB or C-11 closed-form dimensions, rev 0.4 supersedes it.

Tool: openEMS 0.37 via `~/opt/openEMS/venv/bin/python <script.py>`, `MPLBACKEND=Agg`; scikit-rf for line math and post-processing. Report openEMS version, cell count, min/max cell, boundaries, end criterion and whether it was reached, frequency grid (58-66 GHz excitation; report 60-64 GHz with step <= 50 MHz).
Mesh rules: <= lambda/20 in the substrate at 64 GHz (<= 0.125 mm); <= lambda/30 (0.083 mm) near patch edges and feeds; 3-4 cells across the 0.102 mm substrate; cell-ratio <= 1.5; PML_8, >= 2-3 mm air to the PML and 3 mm above; end criterion -40 dB; NF2FF box for radiating runs. First pass PEC, final pass conducting sheet 18 um with sigma 5.8e7 S/m plus roughness correction [U value]. Substrate: er 3.48, tan d 0.0037 (the 10 GHz value; cross-check line loss against 2.13 dB/in at 60 GHz and adjust tan d if needed).

### b.1 Starting dimensions (component_calculations.md C-11; closed form, to be tuned)

| Item | Value |
|---|---|
| Substrate | RO4835IND LoPro, h = 0.102 mm, er = 3.48, L2 ground; finite board as the real PCB |
| 50 ohm GCPW | W = 0.218 mm, gap = 0.100 mm, via fence pitch <= 0.3 mm, via-to-gap edge ~0.1 mm [E] |
| 50 ohm microstrip (reference) | W = 0.232 mm |
| Patch | W = 1.605 mm, L = 1.252 mm (f0 = 62.4 GHz) |
| Series interconnect | 100 ohm, W = 0.059 mm, length 1.515 mm (lambda_g/2); fallback 85 ohm if the fab minimum is 75 um (ANT-FAB-1) |
| Element pitch (elevation) | 2.767 mm |
| RX column | 6 patches, ~15.1 mm, 47 ohm QWT (W 0.254 mm, 0.72 mm) |
| TX column | 4 patches, ~9.6 mm, 58 ohm QWT (W 0.182 mm, 0.73 mm) |
| Array | RX x-pitch 2.402 mm; TX1-TX2-TX3 x-step 4.804 mm; TX2 +2.402 mm in y |
| Port | 50 ohm at the GCPW (MSL port, or lumped port at the BGA ball pad for the transition). **Assumption ANT-PORT: the IWR6843 RF port is 50 ohm single-ended [U].** All S11 pass limits below refer to 50 ohm. |

### b.2 Scenarios and pass limits

Bands: **B_N** = Mode N proposed full ramp 60.25-63.48 GHz (ADC-valid band 61.62-63.40); **B_F** = Mode F proposed ramp 61.55-62.61 GHz (ADC-valid 62.00-62.59); **B_REQ** = 60-64 GHz (REQ-003). See C-13. If the orchestrator keeps the TI start frequencies, replace B_N with 60.75-63.98 and B_F with 60.75-61.81 GHz.

| ID (RES_002 step) | Structure | Outputs | Pass limit | REQ |
|---|---|---|---|---|
| EM-0 Line | 50 ohm GCPW 10 mm, and the 100 ohm line; MSL ports | Z0, eeff, loss (dB/mm) 60-64 GHz | Z0 = 50 +/- 2 ohm; loss within +/-15 % of 2.13 dB/in (0.084 dB/mm); if out, adjust W/gap and tan d | REQ-001a |
| EM-1 Single patch | patch + QWT/inset feed, finite 10 x 10 mm board | S11, f_res, BW(-10 dB), D, G, efficiency, E/H cuts | Calibration step: f_res within 62.4 +/- 0.3 GHz after tuning L; report BW (closed form predicts about 1.3 GHz) | REQ-001a |
| EM-2a RX column (6) | 6-patch column + QWT + 3 mm GCPW feed | S11 60-64 GHz, gain, az/el HPBW, SLL, efficiency, beam squint vs f | **S11 <= -10 dB over B_F (must)**; S11 <= -10 dB over the B_N ADC-valid band (**target; closed form predicts a FAIL over the full B_N ramp: report the achieved band**); G_RX >= 9.5 dBi at 62.4 GHz (REQ-001b target, RES_002); gain variation <= 3 dB over B_N ADC band; main-beam squint <= +/-5 deg in elevation over B_N | REQ-001a, REQ-001b |
| EM-2b TX column (4) | 4-patch column | as EM-2a | S11 as EM-2a; record G_TX(f) **max over 60-64 GHz** (feeds the EIRP back-off: compliance needs G_TX,max <= 10.5 dBi for the 14 dB back-off in C-12, or the back-off is increased by the excess) | REQ-018 |
| EM-2c Mesh convergence | EM-2a with mesh x1.5 finer | | f_res shift < 0.5 %, S11 min within 2 dB | standards |
| EM-3 Coupling | 4 RX columns at 2.402 mm + TX columns on the real-size board; excite each port in turn | full Sij at 60, 62.4, 64 GHz (and swept); embedded element patterns | Adjacent RX-RX **S(i,j) <= -15 dB** (target [E], RES_002); TX-RX <= -25 dB [E] (near-range leakage); embedded-pattern gain spread across the 4 RX <= 2 dB at broadside | REQ-001c |
| EM-4 Full board | all 7 antennas + fan-out from the BGA ball positions (1.3 mm pitch) | embedded patterns; synthesised virtual array (12) | azimuth resolution <= 15 deg at broadside (3-dB beamwidth of the 8-element virtual row; TI formula predicts 14.3 deg); no grating lobe above -10 dB within +/-60 deg az; RX1-RX4 phase spread at the ports reported (calibration input) | REQ-001c, REQ-008 |
| EM-5 BGA-to-GCPW transition | ball, pad, microvia to L2, VSSA G-S-G, GCPW; lumped 50 ohm at the ball pad, MSL at GCPW end | S11, S21 | S11 <= -15 dB and |S21| >= -0.5 dB over 60-64 GHz [E: TI ISK target not known, ANT-PORT/Q-A4]; needs ball/pad/via data from the ISK files (missing) | REQ-001a |
| EM-6 Tolerance sweeps | EM-2a/2b and EM-5 | f_res, S11 band, gain | Corners: h 0.0847/0.102/0.1193 mm; er 3.43/3.53; etch +/-10 um (patch L, W; line W, gap); solder mask on/off over the feed. **Pass: S11 <= -10 dB still covers B_F at all corners**; report the B_N coverage per corner. Closed form predicts a +/-0.8 GHz resonance spread, more than the 0.5 GHz half-width of B_F, so expect a failure at the corners, which must then be dispositioned | REQ-001a |
| EM-7 TX2 + TX1 elevation pair | superposition of EM-4 embedded patterns, relative phase 0-360 deg | steered patterns, peak EIRP per state | Peak EIRP in any steering state <= 10 dBm with the chosen back-off (if used at all) | REQ-018 |
| EM-8 Coupons | CPN1 (RX column + launch), CPN2/CPN3 thru lines with the chosen launch (GSG pads or 1.85 mm end launch) | S11 (CPN1), S21/S11 (CPN2/3) | Thru: S11 <= -15 dB, loss per length consistent with EM-0; CPN1 de-embedded S11 equals EM-2a within 1 dB / 0.2 GHz | REQ-001a (U-13) |

### b.3 Results that come back to the circuit designer

G_TX,max(f) (sets the back-off code, C-12), G_RX (link budget, C-12), the achieved S11 band versus B_N/B_F (ANT-1 and chirp start frequencies, C-13), the tuned dimensions (new revision of C-11), and the RX port phase spread (calibration).

### b.4 Limits to state in every EM report

Idealised BGA launch (until the ISK geometry is available); no radome or enclosure; roughness approximated; port impedance assumed 50 ohm; a passing EM simulation is not a measurement. REQ-001a also requires VNA verification (coupons CPN1-3) and REQ-018 requires a measured peak EIRP.
