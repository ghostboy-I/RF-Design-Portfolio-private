# EM_001 - openEMS results, EM-0 to EM-2 (+ EM-2c partial)

**Status label: rev 0.3 pre-G3 exploratory.** G3 is not approved. These results must not be reused as G4 evidence for a later revision. They inform the circuit designer (C-11 / C-12 / C-13) only.

| Item | Value |
|---|---|
| Project / revision | 65GHz Radar, rev 0.3 (circuit_design/simulation_handoff.md part (b)) |
| Task | EM_001, simulation-engineer |
| Simulator | openEMS **0.37.0.post1.dev87+gccb44721f** (Python API, FDTD), `~/opt/openEMS/venv/bin/python`, aarch64 Asahi Linux |
| Post-processing | numpy (scikit-rf is not installed in the venv. Nothing was installed.) |
| Excitation | Gaussian, f0 62 GHz, fc 5 GHz (57-67 GHz at the 20 dB points). Results reported from 58 to 66 GHz in 25 MHz steps (60-64 GHz band, step <= 50 MHz) |
| Substrate | RO4835IND LoPro, h 0.102 mm, er 3.48, tan d 0.0037 (as kappa at 62.4 GHz), L2 ground at z = 0 |
| Metal | PEC unless stated. EM-0 loss runs: 18 um conducting sheet, sigma_eff = sigma/K^2 with Hammerstad K = 1.87 (Rq 0.5 um **[U]**: the fab has not supplied a roughness value) -> 1.66e7 S/m |
| Boundaries | Antennas: PML_8 on all 6 sides; 3 mm of air to the PML at the sides and top, 2 mm below the ground. The feed side (-y) runs into the PML, so the board is semi-infinite on the feed side (see L-3). Lines: PML_8 except PEC at zmin (z = 0 = ground) |
| End criterion | -50 dB (antennas; edge-impedance runs -60 dB), -40 dB (lines). **Reached in every run** (no run hit the 300k-timestep cap) |
| Mesh (nominal) | Substrate 4 cells (0.0255 mm). Thirds rule at all metal edges: 0.02 mm at feed lines/gaps (`fine`), 0.05 mm at patch edges (`edge`), <= 0.083 mm on the board, <= 0.2 mm in air, neighbour ratio <= 1.5 (measured max 1.34-1.50). Narrow strips (< 0.6 mm) get uniform cells <= 0.02 mm across (100 ohm line: 4 cells) |
| Scripts | `emlib.py` (builder, mesh, bands), `em0_lines.py`, `em12_antenna.py`, `deembed_col.py`, `summarize.py`, `emq.sh` (serial queue) |
| Data | `results/*.json` (all settings, mesh stats, run time, band checks, far field), `*_S11.csv`, `*.s1p` (Touchstone, 50 ohm, reference at the GCPW port measurement plane), `*_pat_<f>GHz.csv`; plots in `plots/`; run logs in `logs/` |

## Model classification and limits (state with every number)
- Class: **idealised full-wave model**. PEC metal for the antennas (no conductor loss, so efficiency and gain are optimistic by roughly 0.3-0.6 dB [E]). No solder mask, no radome or enclosure, finite board only around each structure, no BGA launch (ANT-PORT: 50 ohm assumed **[U]**), via fence as 0.1 mm square PEC posts at 0.3 mm pitch [E].
- L-1 **Mesh convergence is not demonstrated (EM-2c FAIL, see below).** The patch resonance moves +0.55 GHz with a 1.5x finer mesh, so every absolute frequency in this report carries roughly +0.5 to +0.8 GHz of mesh uncertainty (the true resonance is probably higher). The tuned dimensions are tuned *in the nominal mesh*.
- L-2 Far field from the MSL-port runs uses a NF2FF box with the -y face omitted because the feed line crosses it. Directivity comes from the pattern. Efficiency is P_rad/P_acc from that open box and is therefore approximate. A closed-box lumped-port run of the single patch gave eff = 0.83 at 62.4 GHz. The MSL-port column runs give 0.66-0.77. Gain is quoted as G = D x eff (open box). The closed-box value is up to 0.4 dB higher.
- L-3 Board truncation: the feed side of the board continues into the PML (semi-infinite), so the -y board edge diffraction is missing.
- A passing EM simulation is not a measurement. REQ-001a still needs VNA data (coupons CPN1-3), and REQ-018 needs a measured peak EIRP.

## Process problems found and fixed during the task (for traceability)
1. SetBoundaryCond was first called after CreateNF2FFBox, so NF2FF recorded nothing (all directions disabled). Fixed. The first em1/em2 far-field numbers were discarded.
2. `CalcNF2FF(center=...)` with a non-zero centre gave garbage (Dmax -120 dBi, negative P_rad) in this openEMS build. center = [0,0,0] is used. Magnitude patterns are unaffected.
3. With all 6 NF2FF faces and the feed crossing the -y face, P_rad/P_acc came out 1.3-1.5 (unphysical). The -y face is now skipped (L-2) and a closed-box lumped-port variant is used for the efficiency cross-check.
4. Lumped port off-grid (zero excitation). Fixed by snapping it to a mesh line.
5. The first EM-0 GCPW run (`em0_gcpw_..._pec`, 4.37 M cells) had cell ratio 3.0 and 6.7 um cells. It is **superseded** by `_pec_m2` / `_pec_f01`.

---

## EM-0 Lines (REQ-001a)
Two-port 15 mm line, MSL-type ports (strip to L2), measurement planes 10 mm apart; Z0 from the port field ratio, eeff from port beta, loss from |S21| referenced to Z0. GCPW: W 0.218, gap 0.100 mm, 0.8 mm+ coplanar ground, via fence.

| Line | Mesh | Cells | Z0 60-64 GHz (ohm) | eeff @62.4 | lambda_g @62.4 (mm) | Loss @60 GHz | Result |
|---|---|---|---|---|---|---|---|
| GCPW 0.218/0.100, PEC | nominal (0.02) | 0.47 M | 50.1-50.2 | 2.647 | 2.953 | 0.75 dB/in (dielectric only) | |
| GCPW 0.218/0.100, PEC | fine 0.01 | 0.60 M | 49.3-49.4 | 2.645 | 2.954 | 0.75 dB/in | mesh delta Z0 -1.6 % |
| **GCPW 0.218/0.100, rough Cu** | nominal | 0.47 M | **50.2-50.3** | 2.657 | 2.947 | **2.16 dB/in = 0.085 dB/mm** (0.090 dB/mm @62.4) | **PASS**: Z0 50 +/-2; loss +1.5 % vs 2.13 dB/in (limit +/-15 %). tan d 0.0037 needs no change, *given the assumed Rq* |
| MSL 0.232 (50 ohm ref) | nominal | 0.38 M | 50.6-50.7 | 2.801 | 2.871 | | Z0 OK |
| MSL 0.254 (RX QWT) | nominal | 0.39 M | 47.8-48.0 | 2.824 | 2.859 | | design 47 ohm: OK |
| MSL 0.182 (TX QWT) | nominal | 0.37 M | 58.2-58.4 | 2.742 | 2.902 | | design 58 ohm: OK |
| MSL 0.059 (100 ohm series) | nominal / fine | 0.36 / 0.40 M | 97.6-97.8 / 95.3-95.5 | 2.541 / 2.548 | 3.014 / 3.010 | rough Cu: 2.86 dB/in (0.118 dB/mm) | ~96-98 ohm |
| **MSL 0.075 (ANT-FAB-1)** | nominal | 0.36 M | **89.0-89.2** | 2.574 | 2.995 | | 75 um fab minimum gives 89 ohm |
| **MSL 0.085** | nominal | 0.36 M | **84.6-84.8** | 2.593 | 2.984 | | 85 ohm fallback confirmed (C-11 estimate 0.085 mm) |

Closed form vs openEMS: GCPW eeff 2.63 (C-11) vs 2.65; lambda_g at 62.4 GHz 2.97 vs 2.95 mm. Line models agree with C-11 to about 1 %. The 10 mm GCPW 50 ohm-referenced S11 stays below -36 dB.
Line-loss caveat: the pass depends on the assumed roughness (Rq 0.5 um). With smooth copper the conductor loss is lower. Request the LoPro Rq from the fab, or measure CPN2/3.

## EM-1 Single patch (REQ-001a calibration step)

### Resonance from the edge impedance (50 ohm microstrip into the patch edge, Zin de-embedded to the edge; 10 x 10 mm board)
| L (mm) | W | f_res (max Re Zedge) | R_edge | Mesh | Cells / run time |
|---|---|---|---|---|---|
| 1.252 (C-11) | 1.605 | **59.53 GHz** (-2.9 GHz vs the 62.4 GHz design) | 265 ohm | nominal | 2.65 M / 129 s |
| 1.190 | 1.605 | 62.03 GHz | 255 ohm | nominal | 2.65 M / 126 s |
| 1.190 | 1.605 | **62.58 GHz** | 252 ohm | **1.5x finer** (0.0133/0.033/0.055/0.133, 6 substrate cells, 7.06 M cells, 21080 steps, 907 s) | EM-2c |
Sensitivity df/dL = -40 GHz/mm (-0.40 GHz per 10 um), in line with C-11 (0.46 GHz per 10 um). R_edge 255-265 ohm, in line with the Garg estimate of 267 ohm.

### Tuned single patch with feed (GCPW 3 mm -> 0.15 mm MSL -> 100 ohm QWT 0.059 x 0.754 mm -> patch L 1.181, W 1.605; 10 x 10 mm board)
| Run | Port | S11 min | **-10 dB band** | BW | B_F 61.55-62.61 | B_N 60.25-63.48 / ADC 61.62-63.40 | B_REQ 60-64 |
|---|---|---|---|---|---|---|---|
| em1 ..._gcpw_pec (3.20 M cells, 238-318 s) | MSL (GCPW) | -18.6 dB @ 62.08 GHz | **61.40-62.78 GHz** | **1.38 GHz (2.2 %)** | **PASS** (worst -11.9 dB) | **FAIL** (-4.0 / -5.9 dB) | FAIL (-3.4 dB) |
| em1 ..._gcpw_lp_pec (3.53 M, 869 s, closed NF2FF box) | 50 ohm lumped at the board edge | -21.8 dB @ 61.88 GHz | 61.23-62.65 GHz | 1.43 GHz | PASS (-10.5 dB) | FAIL | FAIL |
The closed-form bandwidth prediction (1.31 GHz, Jackson) is confirmed: **1.38-1.43 GHz**. The -10 dB band centre is 62.0-62.1 GHz, 0.3 GHz below 62.4 GHz, because the QWT adds reactance. A further -0.008 mm on L would centre it at 62.4 GHz.

Far field (closed-box lumped-port run; the pattern on a 10 x 10 mm board is rippled in the E-plane by edge diffraction): 62.4 GHz: **D 7.5 dBi, eff 0.83 (PEC + tan d), G 6.7 dBi**, realised 6.5 dBi; H-plane HPBW 74 deg. The E-plane is broad and rippled (+/-40 deg lobes from board edges), so its HPBW is not meaningful. 60 GHz: D 6.6 dBi / G 5.5 dBi; 64 GHz: D 7.2 / G 6.2 dBi. Plot: `plots/em1_N1_qwt_L1.181_..._gcpw_lp_pec_..._pat.png`.

## EM-2 Series-fed columns (REQ-001a, REQ-001b, REQ-018)
Geometry: GCPW 3 mm -> 0.15 mm MSL 50 ohm -> QWT (RX 0.254 x 0.72; TX 0.182 x 0.73) -> N patches W 1.605, series 100 ohm lines W 0.059 between radiating edges; board = column + 2.5 mm margin. MSL port; NF2FF per L-2. Cells 3.6-4.7 M, 600-950 s per run (with another agent's jobs sharing the CPU).

### Tuning history (RX6)
| Run | L | ls | -10 dB band (GHz) | Beam peak, elevation @62.4 GHz | Finding |
|---|---|---|---|---|---|
| C-11 phasing | 1.181 | 1.507 (lambda_g/2 from EM-0) | 64.33-66+ (match at 65.0 GHz); in band -1.5 to -7 dB | +5 deg (squint to +11 deg at 64 GHz) | Closed-form lambda_g/2 interconnect is **too long electrically** (excess about 18 deg per section from the patch-edge junction). Input +j60 ohm in band |
| | 1.181 | 1.357 | 59.10-59.68 | +1 deg | phasing fixed; patch-1 edge 20+j39 ohm at 62.4 -> patches resonate high in the column (about +1.2 GHz vs single patch) |
| | 1.230 | 1.357 | 60.85-62.05 | +2 deg | band 1.20 GHz wide; centre 61.45 |
| **tuned** | **1.214** | **1.357** | **61.625-62.725** | +2 deg | centre 62.18 GHz |

### EM-2a RX column, tuned (L 1.214, W 1.605, ls 1.357, ws 0.059, QWT 0.254 x 0.72): `em2_N6_qwt_L1.214_...` (4.66 M cells, 168x514x54, 905 s, -50 dB reached)
S11 (50 ohm): 60.00 -4.3 | 60.25 -4.2 | 61.55 **-9.2** | 61.62 -9.9 | 62.00 -17.3 | 62.40 -17.5 | 62.61 -12.2 | 63.40 -5.5 | 64.00 -5.7 dB. Min -23.8 dB at 62.20 GHz. **-10 dB band 61.625-62.725 GHz (1.10 GHz).**

| f (GHz) | D (dBi) | eff (open box) | G (dBi) | G realised | az HPBW | el HPBW | el beam peak | el SLL |
|---|---|---|---|---|---|---|---|---|
| 60.00 | 13.5 | 0.66 | 11.7 | 9.7 | 76 | 20 | -3 | -13.2 |
| 61.62 | 14.6 | 0.75 | 13.4 | 12.9 | 72 | 17 | +1 | -12.5 |
| 62.00 | 14.7 | 0.76 | 13.5 | 13.4 | 72 | 17 | +1 | -12.5 |
| **62.40** | **14.7** | 0.76 | **13.5** | 13.4 | **72** | **17** | +2 | **-12.7** |
| 63.40 | 13.9 | 0.66 | 12.1 | 10.7 | 80 | 18 | +6 | -11.6 |
| 64.00 | 13.8 | 0.63 | 11.8 | 10.5 | 98 | 15 | +10 | -4.9 |
Angles in degrees; elevation = yz (E-plane, column axis); + = away from the feed. Plots: `plots/em2_N6_qwt_L1.214_..._S11.png`, `_pat.png`.

### EM-2b TX column (4 patches)
| Run | L / ls | -10 dB band | G @62.4 | G max 60-64 GHz (G / realised) | el HPBW | el peak 60-64 |
|---|---|---|---|---|---|---|
| `em2_N4_qwt_L1.181_..._ls1.357` (3.62 M, 664 s) | 1.181 / 1.357 | 62.93-64.03 GHz (centre 63.48) | 11.5 dBi (D 12.8) | **11.9 / 11.9 dBi** (at 63.4-63.5) | 25-26 deg | 0 to +3 deg |
| **`em2_N4_qwt_L1.214_..._ls1.357` (3.62 M, 166x404x54, 575 s)** | **1.214 / 1.357** | **61.425-62.525 GHz** (centre 61.98; min -49.7 dB @ 61.98) | **11.9 dBi** (D 13.0, eff 0.77) | **11.9 / 11.9 dBi** (at 62.0-62.4) | 25 deg | 0 to +5 deg; SLL -12.7 to -13.5 dB; az HPBW 72-78 deg |

TX4 tuned S11: 60.00 -3.0 | 61.55 -12.3 | 62.00 -38.5 | 62.40 -12.3 | **62.61 -9.1** | 63.40 -4.1 | 64.00 -3.2 dB. G(f): 60.0 10.8 | 61.62 11.8 | 62.0 11.9 | 62.4 11.9 | 63.4 11.2 | 64.0 10.1 dBi. G_TX,max is sampled at 8 frequencies from 60 to 64 GHz. With the closed-box efficiency (L-2) it could be up to about 12.2 dBi. With rough-Cu loss it would be about 0.3-0.5 dB lower [E].

## EM-2c Mesh convergence: **FAIL** (standards: f_res shift < 0.5 %)
Single-patch edge resonance (L 1.190): nominal 62.03 GHz -> 1.5x finer 62.58 GHz = **+0.89 %** (> 0.5 %). R_edge changes by 1 %. A coarser exploratory run (about 1.5x coarser, QWT-fed, `logs/dbg.log`; result files deleted as superseded) put the S11 minimum 1.7 GHz lower than the nominal mesh, so the error grows quickly with cell size. Rough Richardson estimate [E]: the converged resonance is about +0.6 to +0.8 GHz above the nominal-mesh value. The column was not re-run at 1.5x (estimated about 15 M cells and 1.5-2.5 h per run on this machine, beyond the 1 h guideline). **Consequence: the tuned L values below are probably about 0.015-0.02 mm too short in absolute terms.** The relative findings (bandwidth, gain, phasing, B_N coverage) do not depend on this.

## ANT-FAB-1 (series line >= 75 um)
- EM-0: 75 um gives 89 ohm (eeff 2.574, lambda_g 2.995 mm); 85 um gives 84.7 ohm. Both are buildable lines with well-defined impedance.
- In a half-wave series-fed column the interconnect impedance mainly sets the bandwidth and the per-element phase, not the match at the centre. A 75 um line shortens lambda_g by 0.6 %, so ls changes by about -0.01 mm.
- **Column check (RX6, L 1.214, ws 0.075, ls 1.347; `em2_N6_qwt_L1.214_W1.605_ws0.075_ls1.347_...`, 4.69 M cells, 784 s):** -10 dB band **61.70-62.80 GHz (1.10 GHz, same width as with 59 um)**, min -24.6 dB at 62.28 GHz (+75 MHz vs 59 um). S11: 61.55 -8.5 | 62.00 -15.4 | 62.40 -20.5 | 62.61 -13.7 | 63.40 -5.6 dB. G 13.5 dBi at 62.4 GHz (D 14.7), el HPBW 17 deg, SLL -12.6 dB, squint 0 to +5 deg over the B_N ADC band (+6 deg at 63.48).
- **ANT-FAB-1 verdict: a 75 um (89 ohm) series line works.** Bandwidth, gain and sidelobes are unchanged within simulation resolution. Recentre with L (about +0.005 mm for B_F) after the line change. The 59 um requirement can be dropped.

## Pass/fail summary (rev 0.3 pre-G3 exploratory)
| Test | Requirement / limit | Result | Verdict |
|---|---|---|---|
| EM-0 GCPW Z0 | 50 +/- 2 ohm | 50.2-50.3 (rough Cu), 49.3-50.2 (PEC, 2 meshes) | **PASS** |
| EM-0 GCPW loss | 2.13 dB/in +/-15 % | 2.16 dB/in @60 GHz (Rq 0.5 um [U]) | **PASS (conditional on Rq)** |
| EM-1 f_res calibration | 62.4 +/- 0.3 GHz after tuning L | L 1.252 -> 59.5 GHz (C-11 FAIL); tuned: edge f_res 62.03 GHz at L 1.190; with QWT, band centre 62.1 GHz at L 1.181 | **PASS after tuning (nominal mesh)**; see EM-2c |
| EM-1 BW | report (closed form 1.3 GHz) | 1.38-1.43 GHz (2.2 %) | reported |
| EM-2a S11 over B_F (must) | <= -10 dB, 61.55-62.61 | -10 dB band 61.625-62.725; worst -9.2 dB at 61.55 | **FAIL (marginal: 75 MHz short at the low edge)**. Centring needs about +0.003 mm on L, but then the margin is only about +/-20 MHz, which EM-6 tolerances will exceed |
| EM-2a S11 over the B_F ADC-valid band 62.00-62.59 | <= -10 dB | worst -12.2 dB | PASS |
| EM-2a S11 over B_N ADC 61.62-63.40 (target) | <= -10 dB | worst -5.5 dB; achieved band 1.10 GHz vs 1.78 GHz needed | **FAIL** (as C-11 predicted) |
| EM-2a S11 over B_N full / B_REQ | | -4.2 dB | **FAIL** |
| EM-2a G_RX @62.4 (REQ-001b) | >= 9.5 dBi | 13.5 dBi (D 14.7; realised 13.4) | **PASS** (PEC, open-box eff) |
| EM-2a gain variation over B_N ADC | <= 3 dB | G 13.5 -> 12.1 dBi (1.4 dB); realised 13.4 -> 10.7 (2.7 dB) | **PASS** |
| EM-2a squint over B_N ADC | +/- 5 deg | +1 to +6 deg (+7 deg at 63.48, +10 deg at 64) | **FAIL (marginal, +6 deg at 63.4 GHz)** |
| EM-2b TX S11 over B_F | <= -10 dB | band 61.425-62.525; worst -9.1 dB at 62.61 | **FAIL (marginal, 85 MHz short at the high edge)**. TX needs about -0.003 mm on L relative to RX |
| EM-2b TX S11 over B_N ADC | target | worst -4.1 dB | **FAIL** |
| EM-2b squint | +/-5 deg | 0 to +3 deg over B_N ADC | PASS |
| EM-2b G_TX,max 60-64 GHz (REQ-018 input) | report; <= 10.5 dBi for the C-12 14 dB back-off | **11.9 dBi** (open box; up to about 12.2 closed box) | **EXCEEDS 10.5 dBi by 1.4 (up to 1.7) dB**: raise the back-off by >= 1.4-1.7 dB (C-12) |
| EM-2c mesh | f_res shift < 0.5 % | +0.89 % | **FAIL** |
| ANT-FAB-1 (RX6, 75 um) | works? | band 61.70-62.80, G 13.5 dBi | **PASS (feasible)**; B_F still marginal (-8.5 dB at 61.55) |
| EM-3/4/5/6 | | not run (out of scope / time) | open |

## Answers to the key questions
- **ANT-1:** the single patch gives 1.4 GHz and the tuned RX6 column 1.1 GHz of -10 dB bandwidth on 4 mil RO4835IND. The Near-mode sweep needs 3.23 GHz (ADC-valid 1.78 GHz), so **B_N cannot be covered** by this element/substrate in simulation. B_F (1.06 GHz) is just covered by the single patch and is marginal or failing for the columns. Resonance: C-11 L = 1.252 lands at 59.5 GHz (2.9 GHz low); C-11 interconnect phasing gives +5 deg squint and a mismatched column.
- **Tuned dimensions (nominal mesh; add EM-2c correction):** single patch L 1.181 (with 100 ohm QWT 0.059 x 0.754); columns W 1.605, ls 1.357 mm (100 ohm, W 0.059), RX L 1.214 (band centre 62.18; about 1.217 to centre on B_F) with QWT 0.254 x 0.72, TX L 1.214 (band centre 61.98; about 1.211 to centre on B_F) with QWT 0.182 x 0.73. Mesh-corrected estimate: L about 1.23 mm [E].
- **Gain:** RX6 13.5 dBi at 62.4 GHz (>= 9.5 dBi target met by about 4 dB); TX4 G_TX,max 11.9 dBi (up to about 12.2), 1.4-1.7 dB above the 10.5 dBi assumed for the 14 dB back-off.
- **ANT-FAB-1:** yes. A 75 um / 89 ohm interconnect (ls 1.347) gives the same 1.10 GHz band and 13.5 dBi gain. Retune L by about +0.005 mm.
- **Tolerance (h +/-17 %, er):** not run (time). With df/dL = -40 GHz/mm and C-11 sensitivities (about +/-0.4 GHz each for h and er), the 1.1 GHz column band cannot hold B_F at the corners. EM-6 is expected to FAIL, as the handoff predicted.

## Recommended corrective actions (to circuit-designer; architecture decisions are theirs)
1. C-11 revision: adopt the openEMS-tuned L and ls (and the EM-2c correction), since the closed-form L and lambda_g/2 interconnect are both off.
2. ANT-1 / CHIRP-1: B_N coverage is impossible with 4 mil substrate single-layer patches (about 1.1-1.4 GHz). Options for research-engineer/circuit-designer: thicker RF dielectric (BW scales roughly with h), stacked/parasitic patches or slot-coupled elements, reduce the Near-mode sweep to <= about 1.0 GHz, or accept the S11 degradation over the ramp edges with a link-budget penalty.
3. REQ-018: G_TX,max exceeds 10.5 dBi, so increase the back-off (see table) or reduce the TX column to fewer elements.
4. Before any G4 claim: EM-2c at 1.5x on the final columns (long run, about 2 h each), EM-6 corners, EM-3 coupling, and conductor-loss (rough Cu) column runs.
