# Simulation Results - SIM_006: LC-1/LC-2 sense and copper variants (decision study)

> **SUPERSEDED** by `simulation_results_sim010.md` (CD_018/CD_019 netlist). Kept for traceability; see `INDEX.md`.

**Circuit revision 0.5-draft, CD_014** (`circuit_design/pdn.cir` sha256 6e847ea8be32ae34..., checked 2026-12-06). Variants V0, Vl, Va1, Va2, Va3, Vb per `simulation_handoff.md` (CD_014 table).
**Simulator: LTspice 26.1.1 for Windows** (first line of every log), batch mode via `tools/ltspice/run_simulation.py` under Wine/muvm. No ngspice cross-check. Date 2026-12-06.
Template: `sim006/scripts/mktemplate08.py` (parameterisation only, asserts on every CD_014 part) -> `pdn_template08.cir`; scenarios `gen08.py` / `gensp.py` (SIM_005 methods). New in the template: copper inductance LCU10/LCU12 (1 fH or 0.3 nH) in series with RPCB10/RPCB12, and loop injection VINJ1/VINJ2 **between FB_Bx_S and the buck fb pin**, as the handoff requires.
Files: `ltspice/sim006/` (netlists/, logs/, scripts/, data/ with `*_margins.json`, `S65_zout_SIM006.json`, `S61_SIM006_summary.json`, ripple `*.fft.json`, plots `S65_zout_SIM006.png`, `S64_rip_*.png`). Every .raw file was deleted after extraction.

**Model status:** the LP87524J model is behavioural voltage-mode PI (KS 10 = calibrated, KS 1 = slow-loop bound). **It is not TI's current-mode loop. A remote-sense pass here does not prove stability on hardware, and a remote-sense fail is a strong warning but not a hardware fact.** The FB input is ideal (infinite impedance), so the RSNS corner can only show divider effects, not FB-bias-current error. Passives are generic. Exit code 0 was never taken as a pass: every number comes from `.meas` or raw extraction.

**Reproduction check:** V0 reproduces SIM_005 exactly: S7-KS1 J4 0.95612 V / J68 0.95573 V / VDD_1V2 1.17301 V; Zout 1V0_RF 11.72 mohm (10.73-13.02 over corners); Buck1 PM 47.9 deg at R100 20.15 mohm + ESR 25 mohm; start-up max-C KS 1 pre-NRESET 1.06198 V (SIM_005 1.0620 V).

## 0. Run integrity and coverage (LTspice crashes)
Long stepped files crashed under Wine (LTspice 'serious problem' dialogs). Three stepped files crashed or hung: `S61_V0_KS1_c064` (exit 5 at step j=84), `S61_V0_KS1_c096` (killed) and `S61k_Va3_KS10` (hung, 520 s timeout). None of their data is used. On the coordinator's instruction, all further work used **single-point netlists, one LTspice call at a time in the foreground, with every log checked for completion** (`one.py`). **0 of 29 single-point runs crashed or truncated** (`logs/queue.txt`). Runs were prioritised for the ranking of V0, Vb, Va3 and Va1, and non-essential corners were dropped:

| Set | Done | Dropped |
|---|---|---|
| S6-1 KS 1 | V0: 32 of the 64 SIM_005 corners (stepped, complete) plus J0/J4/J68 singles; Vb, Va3, Va1: J0, J4, J68 (SIM_005 nominal and worst corners); Vl: J4 | remaining 32 V0 corners; the full 64-set for the other variants; Va2 |
| S6-1 KS 10 | V0, Vl, Va1, Va2, Vb: 8 corners (J 0 4 6 22 68 70 90 126); Va3: J0/J4/J68 singles | - |
| S6-2 loop | all 6 variants, KS 10 and 1, 64 cases each (LD x polymer ESR 10/25 x L5 +/-20 % x copper L 0/0.3 nH x ceramic C 0.8/1.0 x R100 10/20.15 mohm), plus RSNS 1 ohm for Va1/Va2 | - |
| S6-3 start-up | max-C case (C x1.0, polymer ESR 10 mohm, VIN 0->5.25 V in 200 us, SLEW 4.4 mV/us) at KS 1 and KS 10 for V0, Vb, Va3, Va1 | nominal-C case; Vl, Va2. Start-up plot not produced because the extraction script failed on file naming before the raws were deleted, so the values come from `.meas` in the logs |
| S6-4 ripple | V0, Vb, Va3, Va1 (switching, 4 MHz, VIN 5.0) | Vl, Va2 |
| S6-5 Zout | all 6 variants, KS 1/10, 8 corners + nominal + 0.3 nH copper | - |
| S6-6 RSNS 1 ohm | Va1 J4 at KS 1 and 10 (transient); Va1 and Va2 loop gain | Va2 transient |

## 1. Pass/fail per variant

| Variant | S6-1 1V0 >= 0.95 V (aim 0.955) at U1, KS 1 / KS 10 | S6-1 VDD_1V2 >= 1.145 V (KS 1 min) | S6-2 PM >= 45 deg / GM >= 10 dB (KS 10 worst; KS 1 >= 91 deg all) | S6-5 Zout 1V0_RF <= 16.7 mohm (KS 10) | S6-3 start-up | S6-4 ripple vs V0 | Verdict |
|---|---|---|---|---|---|---|---|
| V0 (base) | **0.95573** (J68) / 0.98331 V: PASS | 1.17301: PASS | B1 47.9, B2 58.4, B3 55.3 deg, no -180 crossing: PASS | 10.73-13.02: PASS | PASS | reference | PASS (reference only: not as laid) |
| Vl (as laid, local) | 0.95599 (J4 only) / 0.98325: PASS | 1.17131 (J4): PASS | B1 48.1, B2 58.5: PASS | 10.71-12.99: PASS | not run | not run | PASS in the model at the tested corners (it is the LC-1/LC-2 limit violation, not a failing rail) |
| **Vb** (2 oz L3, local) | **0.95609** (J68) / 0.98345: PASS, aim met | 1.17216: PASS | B1 48.0, B2 58.2: PASS | 10.79-13.12: PASS | PASS | equal (1V0 2.520 uVrms; 1V2 2.67 mVpp) | **PASS** |
| Va3 (Buck1 remote) | **0.95559** (J68) / 0.98449: PASS, aim met by 0.59 mV | 1.17248: PASS | B1 **47.3**, B2 58.5: PASS (B1 0.8 deg below Vl) | 10.71-12.99: PASS | PASS | equal (1V2 2.61 mVpp; VB1 3.27 mVpp vs 2.72) | **PASS** |
| Va1 (Buck2 remote) | 0.95847 / 0.98519: PASS | 1.17131: PASS | **B2 PM 40.6 deg, GM 3.3 dB (-180 deg crossing at 95 kHz); 64/64 cases GM < 10 dB: FAIL** | **10.69-26.43: FAIL** (peak at 93 kHz) | PASS | equal (+0.2 % on 1V0) | **FAIL: not adoptable without TI data (stop condition)** |
| Va2 (both remote) | KS 10: 0.98519: PASS; KS 1 not run | not run (KS 10 1.18684) | B2 as Va1: **FAIL**; B1 47.3 | 10.69-26.43: **FAIL** | not run | not run | **FAIL: not adoptable (stop condition)** |

All variants: VDD_1V8_RF >= 1.7747 V, VCO >= 1.7697 V at KS 1 (window 1.71-1.90): PASS. 1V0 max <= 1.0213 V: PASS.
Mapping: REQ-014 (rail windows, loop, Zout, ripple, start-up) as tabulated. REQ-013: not re-tested (the variants do not touch the input; SIM_005 S6 stands for V0 only). REQ-015: not affected (copper loss change < 5 mW), not re-tested.

## 2. Results detail

| Test | Config | Limit | Measured | P/F | Evidence |
|---|---|---|---|---|---|
| S6-1 DC | J0 at 0.42-0.49 ms (static load, KS 1) | report | 1V0_RF: V0 0.99053, Vl/Va3 0.99048, Vb 0.99068, **Va1 0.99129** (VB2 0.99215); VDD_1V2: V0 1.19642, Vl/Va1 1.19591, Vb 1.19617, **Va3 1.19636** (VB1 1.19687) | report | `data/S61_SIM006_summary.json` |
| S6-1 KS 1 | VIN 4.75 V, TE 100 ns, stimulus (i) | 0.95 (0.955 aim) / 1.145 V | worst 1V0: V0 0.95573, Vb 0.95609, Va3 0.95559, Va1 0.95847, Vl 0.95599 (J4); 1V2: 1.17131-1.17301 | PASS | `logs/SP61_*`, `logs/S61_V0_KS1_c0*` |
| S6-1 KS 10 | 8 corners | same | 1V0 0.98325 (Vl) - 0.98519 (Va1/Va2); 1V2 >= 1.18578 | PASS | `logs/S61k_*`, `SP61_Va3_KS10_*` |
| S6-2 KS 10 | 64 cases per variant | PM >= 45, GM >= 10 if -180 crossing | Buck1 47.3 (Va2/Va3) - 48.1 deg (Vl/Va1), fc 122-190 kHz; Buck2 local 58.2-58.5 deg, fc 121-158 kHz; **Buck2 remote (Va1/Va2) PM 40.6-63.5 deg, GM 3.3-5.2 dB, fc 49-67 kHz, f180 95 kHz**; worst at L5 x1.2, ceramic C x1.0, polymer ESR 25 mohm; copper L 0.3 nH adds only -0.4 deg; Buck3 55.3 deg all | Va1/Va2 FAIL, others PASS | `data/S62_lg_*` |
| S6-2 KS 1 | same | same | Buck1 >= 91.7, Buck2 >= 95.0 deg (remote GM 23.3 dB), Buck3 >= 102.7 | PASS | same |
| S6-5 Zout | KS 10 / KS 1 | 1V0_RF <= 16.7 mohm (KS 10); 1V8 <= 90; 1V2 report | 1V0_RF KS 10: V0 11.72 nominal (10.73-13.02), Vl/Va3 11.69 (10.71-12.99), Vb 11.80 (10.79-13.12), **Va1/Va2 15.63 nominal, 10.69-26.43**; +0.3 nH copper adds <= 0.13 mohm. KS 1: 32.95-34.51 (C-4.11.4 b as SIM_005). 1V2 KS 10: 19.6-31.4 (Va2/Va3 highest 31.36), KS 1 39.8-44.7. 1V8 52.6-53.4 | Va1/Va2 FAIL; others PASS | `data/S65_zout_SIM006.json`, `S65_zout_SIM006.png` |
| S6-3 start-up | max C, VIN 5.25, 4.4 mV/us, KS 1 / 10 | 1V0 <= 1.12 V before NRESET, 0.95-1.05 V after; NRESET margin >= 10 ms; no PGOOD chatter | pre-NRESET 1V0: V0 1.06198 / 1.01822, Vb 1.06210 / 1.01857, Va3 1.06193 / 1.01810, Va1 1.06232 / 1.01453 V; after NRESET 0.95633-1.02169 V; VDD_1V2 max 1.2335 V; NRESET margin 11.645 ms in every case; no NRESET fall; IL2 peak <= 3.389 A (+0.22 = 3.61 <= 3.76 A) | PASS | `logs/SP63_*` |
| S6-3 PGOOD window | same | no chatter | The PGOOD window (Bok, on FB nodes) rises once at 5.98 ms. **At KS 1 it drops for about 20 us at the first chirp edge (20.237 ms) in every variant, V0 included** (FB_B2_S below 0.96 V during the KS 1 droop). The debounce holds NRESET high, so there is no NRESET transition. At KS 10 it never drops. Not a variant regression; see finding F-3 | PASS (info) | same |
| S6-4 ripple | switching, 4 MHz, VIN 5.0 | not worse than V0 by > 20 %; Table 7-2 >= 6 dB | 1V0_RF 2.520-2.525 uVrms (+12.8 dB) in every variant (+0.2 % Va1); 1V8 +13.9 dB; VDD_1V2 2.61-2.72 mVpp; VB1 node 2.72 (V0) / 3.01 (Vb) / 3.27 mVpp (Va1/Va3), i.e. +20 % on the internal buck node only | PASS | `data/S64_rip_*` |
| S6-6 RSNS 1 ohm | Va1 J4 KS 1/10; Va1/Va2 loop | as S6-1 / S6-2 | identical to RSNS 50 mohm to < 1 uV, and loop margins identical (ideal FB has no input current) | PASS in the model (not meaningful, see model limits) | `logs/SP61_Va1_*rsns1*`, `data/S62_lg_*rsns1*` |

## 3. Interpretation
- **Remote sense on Buck2 (Va1, Va2) is not adoptable.** With the calibrated loop, sensing after L5 (40 nH) and the 736 uF bank puts the L5/C resonance (about 34 kHz loaded down by the damped polymers) inside the loop. Crossover falls to 49-67 kHz, GM is 3.3 dB and Zout peaks at 26 mohm at 93 kHz. The failure holds in all 64 corners and is set by L5/C, not by copper L. The DC gain is only +0.8 mV at U1 (0.99129 vs 0.99048 V), which is small next to the stability cost.
- **Remote sense on Buck1 (Va3)** recovers the DC drop of RPCB12 (VDD_1V2 +0.45 mV vs Vl) and costs 0.8 deg of Buck1 PM at the R100/C79 ESR edge (47.3 deg against a 45 deg limit). It does nothing for the 1.0 V rail: at J68 it gives 0.95559 V, which is the lowest margin to the 0.955 aim of all passing variants. It also changes the feedback topology (new R102/R103, G3 re-review, full G4 rerun).
- **2 oz L3 (Vb)** keeps the loops untouched (Buck2 58.2 deg, Buck1 48.0 deg) and gives the best 1.0 V margin of the as-laid variants (0.95609 V at J68, +0.36 mV over V0 because the plane R is below the old 0.5 mohm budget). It needs only a stack-up change and a copper-corner G4 rerun.
- Vl (as laid, 1 oz, local) still meets the rail windows in the model at the tested corners (0.95599 V at J4; not run at J68). Its LC-1/LC-2 status is a layout-rule violation rather than a simulated rail failure, but its margin to 0.955 V is the smallest.
- The 0.3 nH copper inductance is negligible in every metric (PM -0.4 deg, Zout +0.13 mohm).

## 4. Recommendation (ranking)
1. **Vb, local sense with 2 oz L3: recommended.** It passes every SIM_006 test that was run, has no feedback-topology change, keeps the loop margins of V0 and has the best 1.0 V margin (aim +1.09 mV).
2. **Va3, Buck1 remote only: acceptable, not preferred.** It passes, but gives only +0.45 mV on VDD_1V2 (which already has a 27 mV margin), erodes Buck1 PM to 47.3 deg (2.3 deg margin), leaves the tightest 1.0 V margin (0.59 mV to the aim) and forces a topology change and full G4 rerun. It could be combined with Vb, but SIM_006 shows no need.
3. **Vl, as laid: not recommended.** It passes in the model but violates the LC-1/LC-2 copper limits and has the least 1.0 V margin among the local variants.
4. **Va1 and Va2 (Buck2 remote): rejected.** They meet the stop condition (PM 40.6 deg < 45, GM 3.3 dB < 10, Zout 26 mohm > 16.7) and are not adoptable without TI loop data.

## 5. Findings for the circuit-designer
- F-1 (major): Buck2 remote sense (R48 fitted) is unstable-marginal in the model at every corner. Keep R47 (local) fitted and R48 DNP.
- F-2 (minor): the Va3 Buck1 PM margin is 2.3 deg at the R100 + layout 20.15 mohm / C79 ESR 25 mohm corner; if Va3 is adopted the SIM_005 R100 constraint becomes tighter.
- F-3 (info, all variants including V0): the PGOOD window dips for about 20 us at the KS 1 chirp edge; NRESET is held by the debounce model. Real LP87524J PGOOD deglitch behaviour should be confirmed (SNVSAW2B) because PGOOD now reads FB nodes.
- F-4 (info): coverage gaps listed in section 0. The full 64-corner KS 1 set should be rerun for the adopted variant (single-point method) as part of its G4 rerun.

## 6. Model limits
Behavioural LP87524J loop (not TI's current-mode compensation; TI E2E / loop data still open, PDN-3 Cout ceiling exceeded); ideal FB input (RSNS corner uninformative); no PFM; generic passives; copper modelled as lumped R + L only (no distributed plane, no ground-return resistance, since there is no FB ground sense pin); IWR6843 load estimated. Results are consistency checks under modelled conditions, not proof of hardware performance. SIM_006 is a decision study and does not replace the G4 rerun that the adopted variant needs.
