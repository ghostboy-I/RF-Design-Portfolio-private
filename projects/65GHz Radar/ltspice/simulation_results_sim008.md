# Simulation Results - SIM_008: PGOOD falling-deglitch re-run, variant Vb (S7-1f, S7-3c)

> **SUPERSEDED** by `simulation_results_sim010.md` (CD_018/CD_019 netlist). Kept for traceability; see `INDEX.md`.

**Circuit revision 0.5-draft, CD_016, variant Vb.** Source `circuit_design/pdn.cir` sha256 `47248b9ae550138c3f7aa830de1ceefe97291753b9fcbd3cc4f6934fb3b8923a` (checked 2026-12-07; copy in `sim008/scripts/pdn_rev0.5_cd016_orig.cir`). The only netlist difference from CD_014 is the PGOOD block (`Bng/Cng/Rng`, gated `Bdb`). Template `pdn_template10.cir` was made with `mktemplate10.py` (the SIM_006 method, parameterisation only). `TDG` is a gen param. A diff against `pdn_template08.cir` shows only the PGOOD lines.
**Simulator: LTspice 26.1.1 for Windows** (first line of every log). Batch mode via `tools/ltspice/run_simulation.py` under Wine/muvm. No ngspice cross-check.
**Method:** single-point netlists only, with `.step` absent (asserted in `gen10.py`). Every log was checked for `Total elapsed` by `one.py`. All `.raw` files were deleted. Every value below comes from `.meas`, never from exit codes.
Files: `ltspice/sim008/` contains netlists/, logs/ (incl. `queue.txt`, `crashes.txt`), scripts/ (`gen10.py`, `genuv.py`, `mktemplate10.py`, `gen08.py`, `one.py`, `sum10.py`) and data/`S81_SIM008_summary.json`.

## 0. Run integrity
| Set | Runs | Result |
|---|---|---|
| S8-1 KS 1, 64 corners x TDG 4/7/10 | 192 | 192 complete |
| S8-1 KS 10, 8 corners x TDG 4/7/10 | 24 | 24 complete |
| S8-3 max-C start-up, KS 1/10 x TDG 4/7/10 | 6 | 6 complete |
| KS threshold (TDG 4): KS 2, 1.5, 1.2, 1.1 on 8 worst corners; KS 1.05 on all 64; KS 1.05 max-C start-up | 97 | all complete |
| Sensitivity, UV -29 mV (TDG 4): KS 1.5/1.75/1.7/1.65 on 8 worst corners | 32 | all complete |

**Process deviation (disclosed):** the tool harness moved my first 40-run batch to the background after 180 s. I then started four more batches, so they overlapped with it. Each overlapping launch failed in 0 s, produced no log and was logged as CRASH in `crashes.txt`. No two solver runs produced output at the same time. Every affected name was re-run later on its own, and every log used here is complete. After that, I ran batches of 11 or fewer, one at a time. The 42 ms start-up runs take about 290 s each, so they were run singly and allowed to finish in the background. Nothing else ran while they did.
**Convergence note:** in the S8-3 start-up runs (VIN starts at 0, no uic), Newton/Gmin/source stepping failed and **pseudo-transient found the operating point**. The new NG integrator caused this. SIM_007 needed only Newton. The KS 10 results reproduce SIM_007 S7-3: 1V0 pre-NRESET 1.01857 V, NRESET at 17.628 ms, margin 11.645 ms. KS 1 also matches: pre 1.06210 V and FB_B2_S min 0.95929 V.
**Bench ICs (S8-1):** `.ic V(DB)=20m V(NRESET)=3.3` means the PGOOD valid-debounce has already elapsed and NRESET is released before the burst. This is a test-bench condition, not a circuit change. Without it, NRESET would be low for the whole 1 ms window. A 1 ps NRESET step at t=0 is an initial-point artefact (TLO_NR = 1e-12 s), so "asserted" means NRESET < 1.57 V for more than 1 us.

## 1. Results

| Test ID | REQ | Config | Expected | Measured | P/F | Evidence |
|---|---|---|---|---|---|---|
| S8-1a | REQ-014 (reset integrity) | KS 1, 64 corners, TDG 4 us | NRESET never asserts | **asserts at 61/64 corners**, t = 539.4-548.6 us (burst onset 0.5 ms). OK low up to 24.55 us. Not asserted: J58, J122 (OK never low), J106 (OK low 2.5 us). NRESET stays low to the end of the window (451-461 us inside 1 ms, no re-release) | **FAIL** | `logs/SP81_Vb_KS1_TDG4_*`, `data/S81_SIM008_summary.json` |
| S8-1b | same | KS 1, 64, TDG 7 us | same | **asserts at 58/64**, t = 542.4-551.0 us. Not asserted: J42 (6.71 us), J58, J106, J120 (5.93), J122, J126 (6.17) | **FAIL** | `logs/SP81_Vb_KS1_TDG7_*` |
| S8-1c | same | KS 1, 64, TDG 10 us | same | **asserts at 52/64**, t = 545.3-552.5 us. Not asserted: J26 J42 J56 J58 J62 J90 J104 J106 J110 J120 J122 J126 | **FAIL** | `logs/SP81_Vb_KS1_TDG10_*` |
| S8-1d | same | KS 10, 8 corners, TDG 4/7/10 | same | **0/8 asserted at each TDG**. OK never low after 0.45 ms. NG max 0.003 V (trip level 1 V). FB_B2_S min 0.99100 V | PASS | `logs/SP81_Vb_KS10_*` |
| S8-3a | same | max-C start-up, KS 1, TDG 4/7/10 | NRESET does not drop after release | NRESET released 17.628 ms. At the burst it **re-asserts at 20.242 / 20.245 / 20.248 ms** (TDG 4/7/10) and re-releases at 31.903 ms. **Low for 11.66 ms** (TLO_NR 11.661/11.658/11.655 ms). OK low 21.3 us, FB_B2_S min 0.95929 V | **FAIL** | `logs/SP83_maxC_Vb_KS1_TDG*` |
| S8-3b | same | max-C start-up, KS 10, TDG 4/7/10 | same | **no assertion**, NRESET min after 19 ms 2.861 V, OK never low, FB_B2_S min 0.99213 V. Levels as SIM_007 | PASS | `logs/SP83_maxC_Vb_KS10_TDG*` |

**NRESET low duration:** with the model, an assertion lasts the 11 ms valid debounce plus the dip, which is 11.66 ms (start-up run, all TDG). The S8-1 windows end 0.45 ms after assertion, so they can only show "still low". At each idle-to-burst transition, the IWR6843 would be held in reset for about 11.7 ms.

## 2. Loop-speed threshold (TDG = 4 us, worst case for the deglitch)
| KS | Corners | Asserted | FB_B2_S min (V) | max time < 0.971 V (us) |
|---|---|---|---|---|
| 1.0 | 64 | 61 | 0.95902 | 49.5 |
| **1.05** | **64** | **0** | **0.96031** (0.3 mV above 0.960) | 49.2 |
| 1.05 max-C start-up | 1 | 0 | 0.96057 | 47.2 |
| 1.1 | 8 worst | 0 | 0.96151 | 47.7 |
| 1.2 | 8 worst | 0 | 0.96367 | 45.8 |
| 1.5 | 8 worst | 0 | 0.96876 | 34.5 |
| 2.0 | 8 worst | 0 | 0.97440 | 0 |

(The 8 worst corners are the longest OK-low at KS 1/TDG 4: J4 68 20 0 6 84 36 64.)
**Answer, with the model's typ UV threshold (-40 mV = 0.960 V): the minimum KS at which NRESET never asserts is 1.05** (grid 0.05; between 1.00 and 1.05, all 64 corners plus max-C start-up). The margin there is 0.3 mV, so in practice any loop faster than the slow-loop bound by more than about 5 % clears it.

**Sensitivity, worst-case UV threshold (-29 mV = 0.971 V, SNVSAW2B EC limit):** this is a labelled bench override of the Buck2 term in `Bok` (`SP82UV_*`, `genuv.py`) and not a circuit change. On the 8 worst corners: KS 1.5 asserts at 8/8 (OK low 33-34.5 us). KS 1.65 asserts at 7/8 (OK low up to 10.9 us). **KS 1.7 asserts at 0/8** (FB_B2_S min 0.97134 V, 0.3 mV margin). KS 1.75 asserts at 0/8. **Threshold with the worst-case UV: KS ~1.7 (between 1.65 and 1.7).** The all-64 confirmation at KS 1.7 / UV -29 mV was **not run**: the tool-permission check returned no verdict on repeated attempts, so it is open.
**The criterion a first-board test or TI data must meet:** the Buck2 droop for the burst-onset step (stimulus (i), 1.4 A + 0.45 A chirp onset, TE 100 ns) must stay above the UV threshold for longer than 4 us. With the datasheet worst-case UV, the FB_B2 minimum during the burst onset must be >= 0.971 V, with margin. In this model that requires a loop at least 1.7x faster than the KS 1 bound. The calibrated KS 10 gives 0.991 V. The equivalent bench measurement is FB_B2/VB2_1V0 droop at the first chirp onset <= 29 mV (worst case) or <= 40 mV (typ), plus a check that NRESET stays high.

## 3. Findings
- **F-1 (major, REQ-014, unchanged from SIM_007 but now shown directly):** at the KS 1 bound the deglitch does not save NRESET. It asserts at 52-61 of 64 corners depending on TDG, and in the max-C start-up for 11.66 ms at every TDG. At KS 10 it never asserts. REQ-014 reset integrity is **not verified**. It depends on the real loop speed (PDN-3). Corrective options are as in SIM_007 F-1: TI loop data or bench droop, PG2 masking, a supervisor, or more VB2 bulk. These are for circuit-designer. I have changed no architecture.
- **F-2 (info, closed):** CD_016 deglitch model works as intended. Excursions shorter than TDG do not trip (for example J106 at 2.5 us). Longer excursions trip after TDG and restart the 11 ms debounce.
- **F-3 (minor, model):** the threshold is very steep. KS 1.00 to 1.05 changes the outcome from 61/64 to 0/64 because the dip minimum sits within 1 mV of the typ UV. The PGOOD UV tolerance (-53/-29 mV) matters more than TDG. With the worst UV the threshold moves to KS ~1.7.
- **F-4 (minor, convergence):** start-up DC OP now needs pseudo-transient. Results are unaffected (they reproduce SIM_007).

## 4. Model limits
The buck is a behavioural voltage-mode PI (KS 10 calibrated, KS 1 slow bound), not TI's current-mode loop. The FB input is ideal. The PGOOD window is ideal (typ thresholds unless labelled). The IWR6843 load is estimated. These are model consistency results. They do not prove hardware behaviour and do not approve manufacturing.
