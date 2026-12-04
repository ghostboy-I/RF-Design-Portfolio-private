# Antenna bandwidth options (ANT-1) - 65GHz Radar

Project: `projects/65GHz Radar/` | Revision: 0.3 | Task: RES_003 | Agent: research-engineer | Date: 2026-12-03
Inputs read: requirements.md, antenna_research_report.md (RES_002), component_calculations.md (C-11, C-12, C-13), openems/em_results.md (EM_001) and the EM_001 S11 CSVs for the tuned RX6 and TX4 columns, design_decisions.md.

Legend: **[V]** verified in a primary document or project file that I opened. **[S]** secondary: web-search summary or snippet, or a document I could not open in full. **[E]** estimate or calculation by this agent (inputs stated). **[U]** unverified or not found.

Method limits (read first):
- No shell. Nothing was simulated. Every number marked [E] is hand arithmetic from EM_001 data or from the closed form in C-11.
- WebFetch could not decode any PDF (papers, patent, TI E2E PDF, Rogers and TI datasheets returned compressed binary), and TI E2E returned 403. **All literature numbers below are from search-result summaries [S]. None of the papers was read in full, and substrate, thickness and "measured or simulated" status are unconfirmed unless the entry says otherwise.** Each needs checking before it is quoted in a report.
- The numbers from EM_001 inherit its limits: PEC metal, nominal mesh (not converged, +0.5 to +0.8 GHz absolute-frequency uncertainty), 4 mil RO4835IND, no tolerance corners run.

---

## 1. Summary and ranked recommendation

**The real constraint is not -10 dB S11. It is how much mismatch and gain roll-off Mode N can absorb.** In EM_001 the tuned RX6 and TX4 columns hold S11 below about -4 dB across 60.5 to 63.5 GHz, even though the -10 dB band is only 1.1 GHz. Mode N has about 16 dB more link margin than Mode F, because the range is 8 m instead of 20 m. Mode N can therefore run a sampled sweep that is wider than the -10 dB band, if the user accepts a reworded REQ-001a for Mode N and per-board centring.

Ranking (low risk and portfolio value, as the user asked):

| Rank | Option | One-line verdict |
|---|---|---|
| **1** | **Option 1 + 4a: keep the 4 mil antenna, per-board centre calibration, select the Near-mode sweep (1B keeps 8.4 cm; 1A trades resolution for S11), plus cheap stagger-tuned column experiment (4a)** | No fab change, no new EM architecture. Needs a REQ-001a/006 wording decision from the user. **Per-board calibration of the chirp start frequency is mandatory for any option** because tolerance (+/-0.8 GHz) exceeds the antenna band |
| **2** | **Option 2: thicker or lower-Dk RF laminate (RO3003 5 mil first, 10 mil if more bandwidth is needed)** | Only option that recovers a real Mode N -10 dB band by itself (estimate 1.5 GHz at RO3003 5 mil, 2.8 to 3.3 GHz at 10 mil [E]). Cost: hybrid PTFE stack, BGA fan-out outside TI's validated 4 mil geometry (RO3003 5 mil is the exception, TI ODS uses it [S]). Recommend a 1-day openEMS feasibility run before the user commits |
| 3 | Option 4b: travelling-wave / wide-band series column | Literature supports it [S], costs 1 to 2 dB of gain [E], medium EM effort |
| 4 | Option 3: stacked or aperture-coupled patches | Widest bandwidth in literature [S] but multi-layer, blind-via and cavity fab, 15 to 35 h of EM, feed-layer conflict with the chip side. High risk |
| 5 | Options 4c/4d: SIW slot arrays, grid arrays | Poor fit to lambda/2 RX pitch (SIW), no 60 GHz measured source retrieved (grid) |

TI benchmark: **TI does not publish an S11 or bandwidth figure for the IWR6843ISK in anything I could open** (section 7). Its documented figures are 7 dBi peak gain and a 4 GHz device capability, not an antenna bandwidth.

---

## 2. Requirements and baseline numbers

| Item | Value | Source |
|---|---|---|
| REQ-001a | Patch arrays, S11 <= -10 dB over the chirp band | requirements.md [V] |
| REQ-001b | RX gain >= 9.5 dBi; RX6 13.5 dBi at 62.4 GHz | EM_001 [V, PEC, open-box efficiency] |
| REQ-005 / 006 | Mode N about 8 m, 8.4 cm; Mode F 20 m, 26 cm | requirements.md [V] |
| REQ-018 | Peak EIRP <= 10 dBm; TX4 G_max 11.9 dBi exceeds the 10.5 dBi assumed in C-12 | EM_001, C-12 [V] |
| Antenna -10 dB band, RX6 | 61.625 to 62.725 GHz (1.10 GHz), centre 62.18 | EM_001 [V] |
| Antenna -10 dB band, TX4 | 61.425 to 62.525 GHz (1.10 GHz), centre 61.98 | EM_001 [V] |
| Mesh uncertainty | +0.5 to +0.8 GHz absolute (resonance probably higher) | EM_001 EM-2c [V] |
| Tolerance | about +/-0.8 GHz (h +/-17 %, er, etch) | C-11 [V]. EM-6 not run |
| Near mode | 54.71 MHz/us, ramp 59.1 us, ADC 25 to 57.5 us (96 samples at 2.95 Msps = 32.5 us). Full ramp 3.233 GHz, sampled 1.778 GHz | C-13 [V] |
| Far mode | 18 MHz/us. Full ramp 1.064 GHz, sampled 0.585 GHz | C-13 [V] |

### 2.1 S11 and loss widths from the EM_001 CSVs (tuned columns, nominal mesh, PEC) [V: read from the CSV files, band edges interpolated by me]
| Threshold | Mismatch loss per pass | RX6 band (GHz) | Width | TX4 band (GHz) | Width |
|---|---|---|---|---|---|
| S11 <= -10 dB | 0.46 dB | 61.625 to 62.725 | 1.10 | 61.425 to 62.525 | 1.10 |
| <= -8 dB | 0.64 dB | 61.43 to 62.92 | 1.49 | 61.23 to 62.71 | 1.48 |
| <= -6 dB | 1.25 dB | 61.09 to 63.24 | 2.15 | 60.96 to 62.96 | 2.00 |
| <= -4 dB | 2.2 dB | whole 58 to 66 GHz (worst -4.2 dB at 60.2) | > 3 | 60.46 to 63.46 | 3.00 |
Mismatch loss = -10 log10(1 - |S11|^2) [E].
The RX and TX centres differ by 0.2 GHz (62.18 vs 61.98). EM_001 gives the fix as about 0.005 mm of L (df/dL = -40 GHz/mm), so I assume the TX is re-centred on the RX in the table below. Without this, the common -10 dB band is only 0.90 GHz.

### 2.2 Round-trip loss across the Near-mode band, current tuned columns [E, from EM_001 gains and S11]
Realised gain referenced to the peak (RX 13.4 dBi realised at 62.0 to 62.4 GHz; TX 11.9 dBi at 62.0 to 62.4 GHz). TX realised = G minus mismatch loss.
| f (GHz) | RX realised vs peak | TX realised vs peak | Round trip vs peak |
|---|---|---|---|
| 60.0 | -3.7 dB | -4.1 dB | **-7.8 dB** |
| 61.62 | -0.5 | -0.2 | -0.7 |
| 62.0 to 62.4 | 0 | 0 | 0 |
| 63.4 | -2.7 | -2.8 | **-5.5 dB** |
Elevation beam squint over the same band: +1 deg at 61.6 GHz to +6 deg at 63.4 GHz (EM_001: marginal fail of +/-5 deg) [V].

### 2.3 Link margin available in Mode N [E]
C-12: Far-mode SNR 19.7 dB at 20 m, 0.5 m^2, initial back-off [V]. R^4 scaling to 8 m: +15.9 dB, so about 35 dB at 8 m. Detection need is 12 to 15 dB (RES_001 assumption). A 5.5 dB edge loss (about 2 to 3 dB averaged over the window [E]) therefore leaves more than 15 dB of margin in Mode N. It does **not** work in Mode F (4 to 8 dB margin, U-11 open). That is why Mode F must stay inside the -10 dB band and Mode N need not.

---

## 3. Option 1 - keep the antenna, choose the Near-mode sweep

### 3.1 Datasheet limits that apply (IWR6843)
| Limit | Value | Status |
|---|---|---|
| ADC rate | 25 Msps real, 12.5 Msps complex (1x) | [S] SWRS237B (AOP datasheet, same family) snippet. Confirm in SWRS219F |
| IF bandwidth | 10 MHz | [S] same |
| Ramp rate | up to 250 MHz/us | [S] same snippet, hard max or typ not stated |
| Max sweep | 4 GHz within 60 to 64 GHz | [S] SWRA753 and SWRU546E |
| Used here | 2.95 Msps, <= 54.71 MHz/us, 59.1 us ramp | [V] C-13 |
Narrowing the sweep sits far inside every limit, so ADC and IF are not the constraint. Range resolution is set only by the sampled sweep: dR = c/(2 B_s), with B_s = S x 32.5 us. Rmax = fs c/(2S) (C-13 formula [V]). Rmax/dR = 96 samples, so Rmax becomes large when the sweep is narrowed and Mode N's 8 m requirement is met with margin. fs could then be lowered to cut noise bandwidth [E, not evaluated].

### 3.2 Near-mode choices (S computed as B_s/32.5 us; assumes TX centre aligned to RX)
| Case | S (MHz/us) | B_s sampled | Full ramp (59.1 us) | dR | Rmax | Antenna criterion for the sampled band | Allowed centring error (+/-) | Worst edge, round trip [E] |
|---|---|---|---|---|---|---|---|---|
| N-A (C-13 baseline) | 54.71 | 1.778 GHz | 3.233 GHz | 8.43 cm | 8.09 m | -4 dB common band 3.0 GHz | **+/-0.6 GHz** | 4 to 5.5 dB |
| N-B | 36.9 | 1.20 GHz | 2.18 GHz | 12.5 cm | 12.0 m | -6 dB band 2.0 GHz | +/-0.4 GHz | about 2.5 dB |
| N-C | 30.0 | 0.975 GHz | 1.77 GHz | 15.4 cm | 14.7 m | -8 dB band 1.48 GHz | +/-0.25 GHz | about 1.3 dB |
| N-D | 24.6 | 0.80 GHz | 1.45 GHz | 18.7 cm | 18.0 m | -10 dB band 1.10 GHz | +/-0.15 GHz | about 0.5 dB |
| Mode F (C-13) | 18.0 | 0.585 GHz | 1.064 GHz | 25.6 cm | 24.6 m | -10 dB band 1.10 GHz | +/-0.26 GHz | 0.5 dB |
[E: c = 2.998e8 m/s, edge loss from section 2.1 and 2.2. The "full ramp" includes 25 us of pre-ADC settling that is not sampled. It radiates mismatched but does not enter the range FFT.]

**Key point:** the "Allowed centring error" column is smaller than the +/-0.8 GHz manufacturing tolerance for every case, and smaller than the 0.5 to 0.8 GHz mesh uncertainty for every case except N-A. **Without per-board calibration of the start frequency, no sweep of any width, including Mode F, is guaranteed to fit.** This is consistent with EM_001's own tolerance conclusion.

### 3.3 Recentring both modes
The sampled band centre is f_start + S x 41.25 us (ADC window 25 to 57.5 us). Set the sampled centre to the measured antenna centre fc:
- f_start = fc - S x 41.25 us. Mode N N-A: fc - 2.257 GHz; N-B: fc - 1.522; N-C: fc - 1.238; N-D: fc - 1.015. Mode F: fc - 0.743.
- Numerical values [E]. With fc = 62.18 GHz (RX centre, nominal mesh): N-A 59.92 (below 60 GHz, **violates REQ-003 at the start of the ramp**), N-B 60.66, N-C 60.94, N-D 61.17, F 61.44. With fc = 62.8 GHz (nominal + 0.6 mesh correction [E]): N-A 60.54, N-B 61.28, N-C 61.56, N-D 61.79, F 62.06. Check the lowest frequency of the ramp against 60 GHz once fc is known. N-A with fc below 62.26 needs a shorter pre-ADC time or a smaller slope.
- C-13's centred values (Mode N 60.25 GHz, Mode F 61.55 GHz) correspond to fc = 62.51 and 62.29 GHz. Both are within 0.35 GHz of the simulated centre and both inside the mesh uncertainty, which says nothing about the real board. Fix the real fc by measurement.

**Calibration route [E, not verified in any TI document]:** (a) VNA on the coupons (REQ-001a, U-13), best; (b) with the radar itself: a corner reflector at a fixed range, a short narrow chirp stepped over start frequency, plot the received amplitude. The TX plus RX round trip peaks at the antenna centre. It needs a firmware loop and a per-board stored fc. The IWR6843 chirp configuration is runtime-programmable, but I did not verify this against the mmWave DFP.

### 3.4 Evaluation
| Criterion | Result |
|---|---|
| Expected -10 dB bandwidth | Unchanged: 1.10 GHz (RX6/TX4, nominal mesh, PEC) [V] |
| Gain | Unchanged: RX6 13.5 dBi, TX4 11.9 dBi at 62.4 GHz [V] |
| Tolerance robustness | Poor without calibration, adequate with it. Residual after calibration: temperature and enclosure shifts, assumed about +/-0.1 to 0.15 GHz [E, U]. RO4835 TCEr is not listed in the data sheet I read [V in RES_002], RO3003 is -3 ppm/C [V in RES_002] |
| Fab cost / risk | None (no stack change) |
| openEMS effort | 0 runs required. The calibration procedure is firmware and bench work |
| REQ-005 | Mode N Rmax >= 8.1 m in every case. SNR margin in section 2.3 |
| REQ-006 | **Mode N dR 8.4 cm achievable only in N-A. N-B/C/D give 12.5, 15.4, 18.7 cm. Needs a user decision** (REQ-006 is "TI default") |
| REQ-001a | Literal "S11 <= -10 dB over the chirp band" is met by Mode F and N-D only. N-A to N-C need REQ-001a reworded for Mode N, for example "round-trip loss <= X dB over the sampled band" |
| REQ-001b | No change |
| REQ-018 | No change. The TX back-off of C-12 (14 dB) already assumes 11.9 dBi at the peak |
| Other | N-A keeps the squint problem (+6 deg at 63.4 GHz). Narrow sweeps reduce squint to about +/-2 deg. People tracker: range clusters get wider in bins (dR 12.5 to 18.7 cm), TI tracker parameters need re-tuning [E, not checked against TI config] |

**Practical reading:** if the user insists on 8.4 cm, take N-A (Option "1B": accept up to 5.5 dB round-trip edge loss in Mode N, centre by calibration, reword REQ-001a for Mode N). If the user accepts about 15 cm, take N-C (Option "1A"): it keeps every sample within -8 dB and has the best S11 margin.

---

## 4. Option 2 - thicker or lower-Dk RF substrate

### 4.1 Bandwidth scaling [E]
Closed form (C-11): BW(VSWR 2) = 3.77 (er-1)/er^2 x (h/lambda0) x (W/L). At 4 mil RO4835IND it gives 1.31 GHz and openEMS gave 1.38 to 1.43 GHz [V], a factor of 1.07 to 1.09. The column/single-patch ratio in EM_001 is 1.10/1.38 = 0.80 [V]. I apply both factors to the closed-form result (lambda0 = 4.804 mm; W and L from the Balanis/Hammerstad model in C-11, L adjusted for fringing ~0.41 h) [E]:

| Laminate / thickness | h (mm) | Closed form, single patch | Scaled to openEMS (x1.07) | Column estimate (x0.8) | Status |
|---|---|---|---|---|---|
| RO4835IND LoPro 4 mil (baseline) | 0.102 | 1.31 | 1.38 to 1.43 [V sim] | **1.10 [V sim]** | design now |
| RO3003 5 mil | 0.127 | about 1.8 | about 1.9 | **about 1.5** | [E] |
| RO4835 (not IND) 6.6 mil | 0.168 | about 2.2 | about 2.3 | **about 1.8** | [E], availability [U] |
| RO3003 10 mil | 0.254 | about 3.8 | about 4.1 | **about 3.3** | [E] |
| RO4835 10 mil | 0.254 | about 3.3 | about 3.5 | **about 2.8** | [E], availability [U] |
These are first-order estimates. They ignore surface waves and the extra feed inductance, both of which reduce bandwidth gains at 10 mil. They have not been simulated. **Treat the column figures as upper bounds.**
Measured evidence [S: search summary only]: a 5x5 PCB patch array at 60 GHz with **0.254 mm substrate** has a 3.6 GHz (6 %) -10 dB bandwidth, 18.5 dBi realised gain and 85 % measured efficiency (par.nsf.gov purl 10274958). The same snippet says the authors moved away from RO3003 and the laminate is not identified. Plain-array result, not series-fed. It supports about 6 % on 10 mil [S].

### 4.2 Other effects
| Effect | Expectation [E unless noted] |
|---|---|
| Gain | About the same: RX6 around 13 to 14 dBi (lower conductor loss, more surface-wave loss). Edge-fed, so no probe inductance |
| Surface waves | TM0 is always present. TE1 cutoff on RO3003 10 mil is about 209 GHz [E: c/(4 h sqrt(er-1))], so no extra mode at 60 GHz, but TM0 coupling grows with h/lambda0 (0.053 at 10 mil). Literature [S] says thicker substrates cut efficiency and raise mutual coupling. Worst for the RX pitch of 2.4 mm with 0.7 mm patch gaps. Needs EM-3 coupling runs |
| Feed | 100 ohm series line on 10 mil RO3003 is about 0.17 to 0.18 mm [E: Hammerstad, W/h about 0.65 to 0.7]. This **removes ANT-FAB-1** (59 to 75 um line). A 50 ohm line gets about 0.55 to 0.6 mm wide [E], so the 1.3 mm BGA ball pitch breakout becomes harder |
| BGA fan-out | TI validated 4 mil RO4835 LoPro and 5 mil RO3003 [S]. Thicker dielectric changes the GCPW geometry, via fence height and ball-pad parasitics, and has no TI reference. EM-5 (BGA transition) has not been run even for 4 mil [V] |
| Tolerance | Resonance shift from thickness is roughly proportional to the **absolute** thickness error (fringing extension scales with h) [E]. If Rogers' absolute tolerance on 10 mil is similar to the +/-0.7 mil of 4 mil RO4835IND [V], the thickness shift stays about +/-0.4 GHz while bandwidth triples. The er term (+/-0.42 GHz per +/-0.05) is unchanged. Net: a 3 GHz column band minus 1.6 GHz of corners leaves about 1.4 GHz guaranteed common band without calibration (enough for Mode F, not N-A). Thickness tolerances for 10 mil RO3003 or RO4835 not retrieved [U] |
| Fab | RO3003 standard thicknesses 5, 10, 20, 30, 60 mil [V, RES_002]. RO4835IND LoPro thicknesses other than 4 mil [U]. RO3003 is PTFE: special handling, higher cost than RO4835IND (both costs [U]); hybrid with FR-4 is already the plan (design_decisions row 11). Change of laminate reverses a user-approved decision (row 11 "RO4835IND LoPro 4 mil, proven on TI ISK") |
| openEMS effort | Wider lines relax the mesh (thin 59 um line gone). Runs about 3 to 5 M cells, 8 to 14 min per column at 196 MCells/s. About 20 runs: 3 single patch (2 to 5 min), 10 column tuning (10 to 14 min), 4 RX coupling (about 20 min), 8 tolerance corners. Total about 5 to 7 h compute, 2 to 3 days of engineer time. Mesh convergence still has to be shown (EM-2c failed at 0.9 %) |

### 4.3 Requirements impact
REQ-001a: Mode N full-ramp -10 dB coverage possible only at 10 mil (3.3 GHz column vs 3.23 GHz ramp, no margin). The sampled band 1.78 GHz is covered with margin from RO3003 5 mil upward when calibrated. REQ-006 8.4 cm is retained. REQ-001b: no loss expected. REQ-018: TX gain will change, so the back-off table (C-12) must be redone. REQ-005: no change.

---

## 5. Option 3 - stacked or aperture-coupled patches

### 5.1 Literature [S: search summaries, none opened]
| Result | Value | Status |
|---|---|---|
| Series-fed E-shaped patch array with co-polarised parasitic patches (US patent 10224644) | measured -10 dB impedance bandwidth **25.4 % (50 to 64.6 GHz)** with parasitics, 21.7 % (51.5 to 64.1 GHz) without. Gain variation about 0.8 dB over 57 to 66 GHz | [S] patent text could not be read. Substrate and thickness unknown. It is a **patent, not a peer-reviewed paper**. Note that the patent's own upper edge is 64.6 GHz |
| Stacked microstrip (single element) on multilayer PTFE | measured -10 dB return loss 54 to 66 GHz | [S] single element, not an array |
| Aperture-coupled stacked patch with integrated horn on FR-4 | about 10.6 % (58.9 to 65.25 GHz) | [S] simulated |
| LTCC aperture-stacked antenna (single element, shielded) | 51 to above 65 GHz | [S] |
| 2x8 aperture-coupled stacked array, RO3003, **77 GHz** | 67.9 to 82.5 GHz (about 19 %), 15.4 dBi realised | [S] not 60 GHz |
| 5x5 PCB patch array | 3.6 GHz (6 %), 18.5 dBi | [S], see 4.1. Not stacked |
| Low-profile wideband LTCC patch array at 60 GHz | covers the unlicensed band, numbers not shown | [S] opus.lib.uts.edu.au/handle/10453/146508 |
The summaries note that single-element stacked bandwidths (20 %) shrink in arrays. No measured stacked/aperture-coupled **array on a conventional PCB** at 60 GHz with numbers was found.

### 5.2 Evaluation
| Criterion | Result |
|---|---|
| Expected -10 dB bandwidth | Element about 15 to 20 % (9 to 12 GHz). A parallel-fed array about 8 to 12 % (5 to 7 GHz) [E from the literature above]. Far more than needed (3.25 GHz) |
| Gain | Equal to or higher than now (parallel feed: corporate-feed loss at 2.13 dB/in [V] grows for 6 elements, about 0.3 to 0.6 dB [E]). Slot back-radiation about -15 dB [E] |
| Tolerance | Good for bandwidth (broad), but layer-to-layer registration of patch, slot and parasitic becomes a new tolerance (+/- tens of um), and 3 dielectric thicknesses are each +/-17 % class [E] |
| Layers / fab | RF stack grows to 3 dielectric layers and 4 RF copper layers (parasitic patch, driven patch, slotted ground, feed line) before the power layers. The chip's RF balls must connect to the feed layer, which implies the chip on the opposite side or a cap layer with a cavity above the BGA. Blind vias or sequential lamination. Prototype lead time and cost [U]. **High risk** |
| openEMS effort | 6 to 8 free parameters (two patches, slot, stub, gaps), cells 6 to 9 M, 20 to 40 min per run, 40 to 60 runs [E] = 15 to 35 h compute plus convergence |
| REQ-001a/006 | Would meet Mode N full ramp |
| REQ-001b | OK. REQ-001c: azimuth pitch fixed by patch width and 2.4 mm, a wider stacked patch pair may reduce the 0.7 mm gap, coupling risk [E] |
| REQ-018 | Re-derive back-off |
| REQ-017 | The stack no longer resembles the TI EVM |

---

## 6. Option 4 - other credible options

### 4a. Stagger-tuned column (single layer) - recommended companion to Option 1 [E; not found in the literature I searched]
Use two or three slightly different patch lengths along the column so the element resonances are spread by about 0.3 to 0.4 GHz. Single-patch BW is 1.4 GHz [V], so the compound -10 dB band may widen to about 1.5 to 1.8 GHz [E, unverified]. Cost: some sidelobe and squint change, uniform-phase condition per patch changes. Already listed as mitigation (2) in C-11. EM effort: 6 to 10 runs, 10 to 16 min each (about 2 h) [E]. No fab change. The gain is not expected to cost more than 0.3 dB [E]. This could convert N-D or N-C into higher-resolution options (the criterion bands in 3.2 grow by the same 0.4 to 0.7 GHz).
Gap-coupled parasitic patches beside the radiating edges (single layer) are the other classic variant. They need gaps of about 0.05 to 0.1 mm, below or at the 75 um fab minimum. Low value on 4 mil [E].

### 4b. Travelling-wave / non-resonant series column
Literature [S]: an 8-element series-fed array designed for 57 to 71 GHz (21.9 % fractional) with beam scanning (Glasgow eprints 320919); a 1x8 series-fed array with -10 dB bandwidth 50.5 to 72.1 GHz (35 %) that was **simulated, not measured** (Glasgow eprints 294383); a thesis that wideband response needed eight radiating elements (UNESP). The same Glasgow paper states that earlier 60 GHz series-fed arrays had -10 dB bandwidth below 62 GHz only [S]. Substrate and thickness of these designs unknown. A 79 GHz series-fed design widened bandwidth with stacked micro-vias on the non-radiating edges [S].
Estimate for this design [E]: matched-load column loses 10 to 30 % of power in the termination (gain -0.5 to -1.5 dB), main beam squints with frequency (the sign and rate depend on the pitch, several degrees per GHz are typical but not computed here), and 6 patches on 4 mil would give a bandwidth set by the line, not the patch. EM effort: new column design plus a loaded-end model, 15 to 30 runs, 4 to 8 h compute [E]. Fab cost unchanged. Fits REQ-001b (gain still above 9.5 dBi) with margin. REQ-018: lower G_TX, so REQ-018 is easier.

### 4c. SIW-fed slot arrays
Literature [S]: 16x16 SIW array 16.2 % measured (57 to 67 GHz), gain above 30 dBi, efficiency above 45 %; 8x8 and 16x16 ridge-gap-waveguide arrays about 16 to 17 % with above 26 and 32.5 dBi (Chalmers); resonant-slotted SIW array 16.6 % with only 11.5 dBi. These are fixed-beam high-gain apertures. A SIW at 60 GHz in er about 3 is about 2.0 to 2.3 mm wide including walls [E: a = c/(2 fc sqrt(er)) with fc about 50 GHz], so it does not fit the 2.4 mm RX pitch without coupling trouble. It also needs a different BGA transition. Bandwidth is excellent but the architecture (4 RX at lambda/2, 3 TX) does not map onto it. **Not recommended.**

### 4d. Grid array antenna
No measured 60 GHz grid-array bandwidth was retrieved. [U] I do not give a number.

### 4e. Shorter RX columns
C-11 estimated a small bandwidth gain for 4 vs 6 patches at -1.8 dB gain. EM_001 gave: single patch 1.4 GHz, 6-patch column 1.1 GHz [V]. A 4-patch RX would therefore gain at most about +0.1 to 0.2 GHz [E]. Not worth the gain loss.

---

## 7. TI benchmark: IWR6843ISK antenna bandwidth and the 4 GHz chirp

What the sources I could reach say:
- ISK peak gain is **+7 dBi**, ISK-ODS +5 dBi, AOP +5.2 dBi (SWRA753 table 1-2) [S, page read through the fetch tool]. SWRA753 states that the maximum chirp bandwidth is 4 GHz and uses a 3.95 GHz example (79 MHz/us x 50 us). It also notes that FCC power limits restrict transmit power in high-bandwidth, low-power configurations. It gives **no antenna S11 or matching bandwidth** [S].
- SWRU546E (user guide) says the xWR6843 operates over a 4 GHz bandwidth from 60 to 64 GHz and lists ISK/ODS gain. The excerpts I saw give patterns, not S11 [S snippet].
- A TI E2E thread asks for ISK passive S-parameter measurements. A moderator pointed to another thread, "IWR6843ISK: Antenna performances". **I could not open either (HTTP 403).** TI also hosts an "IWR6843 Sim results" PDF with a return-loss plot for the four RX antennas over 59 to 66 GHz, but the plot values are not readable by my tools [S]. So **the ISK S11 bandwidth is unconfirmed [U]**.
- I found no TI text on the trade-off between chirp bandwidth and antenna bandwidth [U].

How TI can run a 4 GHz-capable device on a patch antenna (**none of this is documented; all are my inferences [E]**):
1. The 4 GHz is a device capability. TI's reference people-tracking configuration, as used in RES_001, samples only about 1.78 GHz (60.75 to 63.98 GHz ramp, ADC-valid 62.12 to 63.90 GHz, C-13 [V]) and its range resolution 8.4 cm corresponds to that, not 4 GHz.
2. FMCW radar does not need a matched antenna. Mismatch costs amplitude (2 dB per pass at -4 dB S11) and a ripple, not detection. Our own EM_001 shows -4 dB or better across 60.5 to 63.5 GHz (section 2.1).
3. The ISK's quoted 7 dBi is about the single-patch gain from our own EM_001 (G 6.7 dBi single patch, 11.9 to 13.5 dBi for 4 to 6-patch columns) [V], suggesting the ISK elements are short (few patches) and therefore wider band than our 6-patch column. The patch count is not documented in what I read [U]. Also, TI quotes the FOV at 6 dB beamwidths, so edge-of-band loss is a design accepted by TI's FOV definitions [S, RES_002].
4. The people-tracking reference works at 8 m, where the link margin hides a few dB of band-edge loss (section 2.3).
5. Mismatch ghosts: with about 8 mm of GCPW (eeff 2.65) the chip-to-antenna round trip is about 87 ps, i.e. a ghost at about 1.3 cm [E], below the first range bin (8.4 cm), so it merges with the DC/leakage bin.

Honest answer for the report: TI has no published number I could find, and a TI-style ISK clone with our measured numbers (about 1.1 to 1.4 GHz at -10 dB) would not give a 4 GHz -10 dB band either. What TI does is operate on the -4 to -6 dB shoulders. That is exactly Option 1B.

---

## 8. Comparison table

| Option | Expected -10 dB BW (GHz) | Gain impact | Tolerance robustness | Fab cost / risk | openEMS effort | Near-mode result | REQ-005 | REQ-006 | REQ-001a | REQ-001b | REQ-018 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1A narrow sweep (N-C/N-D) | 1.10 [V sim] | none | needs per-board fc; +/-0.15 to 0.25 allowed | none | 0 | 15.4 to 18.7 cm | OK (Rmax 14.7 to 18 m) | **changes**: 15 to 19 cm | met in band (N-D); N-C within -8 dB | OK | OK |
| 1B accept mismatch (N-A) | 1.10 [V sim] | none | needs per-board fc; +/-0.6 allowed | none | 0 | 8.4 cm | OK | **kept** | **needs rewording** (Mode N), 4 to 5.5 dB edge loss | OK | OK |
| 2 RO3003 5 mil | about 1.5 [E] | about 0 [E] | +/-0.8 shift vs 1.5 band: still needs fc | PTFE hybrid, TI-validated stack (ODS) [S] | 5 to 7 h compute | up to about 1.2 GHz within -10 dB [E] | OK | partial | partial | OK | re-derive |
| 2 RO3003 / RO4835 10 mil | about 2.8 to 3.3 [E] | -1 to +1 dB [E] | best of all; abs tolerance may keep shift at +/-0.4 [E, U] | PTFE, no TI fan-out reference, BGA risk | about 7 h + 2 to 3 days | N-A covered at -10 dB with calibration; full ramp marginal | OK | kept | met (est.) | OK (surface wave check) | re-derive |
| 3 stacked / aperture coupled | 5 to 7 (array) [E from S] | about 0 | good bandwidth, new registration tolerance | **high**: layers, blind vias, cavity | 15 to 35 h | full ramp | OK | kept | met | OK | re-derive |
| 4a stagger-tune | about 1.5 to 1.8 [E] | about 0 to -0.3 dB | slightly better | none | about 2 h | N-C/N-B with margin | OK | 12.5 to 15 cm | partial | OK | OK |
| 4b travelling-wave | wide, column-dependent [S/E] | -0.5 to -1.5 dB | good | none | 4 to 8 h | full ramp possible | OK | kept | met (est.) | OK (about 11 to 12.5 dBi) | easier |
| 4c SIW slot | 16 % (arrays above) [S] | n/a | good | new transition | large | n/a | n/a | n/a | n/a | not fitting | n/a |

---

## 9. Recommendation and next actions

1. **Adopt Option 1 as the baseline for rev 0.4 and add per-board centre calibration to the plan.** Firmware: store fc per board; chirp profile start = fc - S x 41.25 us (section 3.3). Verify with the coupons (CPN1-3) and a corner-reflector scan.
2. **User decision needed (REQ-006 / REQ-001a wording):** (a) keep 8.4 cm and accept mismatch in Mode N (N-A), or (b) accept 12.5 to 18.7 cm and stay inside the -6 to -10 dB bands. My suggestion is N-A for the demo first, with N-C as the fall-back if the field test shows ghosting or squint-related range errors.
3. **Cheap EM experiment (about 2 h):** 4a stagger tuning, plus align TX centre to RX (L +0.005 mm) and re-run both columns with the mesh correction. This also gives the numbers for 1A at no fab risk.
4. **Run a 1-day openEMS feasibility study of Option 2 (RO3003 5 mil and 10 mil)** (single patch, one RX column, one RX pair for coupling) before the user decides on any laminate change. Decide with the data: if the 10 mil column shows at least 2.5 GHz at -10 dB and the RX-RX coupling stays below -15 dB, it is the portfolio-grade path. The decision belongs to the user because it reverses design_decisions row 11.
5. Do not pursue Options 3 and 4c at this stage.
6. Before any bandwidth number goes into a report: obtain the full text of the cited papers (section 10) and the TI "IWR6843ISK: Antenna performances" thread.

---

## 10. Risks and open questions

| ID | Risk / question | Severity |
|---|---|---|
| BW-R1 | The absolute resonance is unknown (mesh +0.5 to +0.8 GHz, tolerance +/-0.8 GHz). Calibration may reveal fc outside the chirp-capable 60 to 64 GHz range for N-A | Major |
| BW-R2 | The first-order scaling in 4.1 may be optimistic (surface waves, feed). Not simulated | Major |
| BW-R3 | All literature numbers are from search summaries. Papers unread, substrate and "measured vs simulated" unconfirmed | Medium |
| BW-R4 | IWR6843 ADC/IF limits taken from the AOP datasheet (SWRS237B, same family) snippet. Confirm in SWRS219F tables | Low |
| BW-R5 | TI ISK S11 unknown. TI document or thread needed | Low |
| BW-R6 | Tracker parameter changes for a coarser Near-mode range resolution not checked against TI's config | Medium |
| BW-Q1 | Is the user willing to reword REQ-001a for Mode N and relax REQ-006? | Decision |
| BW-Q2 | Can a mmWave VNA or a power-peak scan be used for fc calibration (U-13)? | Open |
| BW-Q3 | RO4835 10 mil and RO4835IND LoPro non-4 mil availability, price and thickness tolerance; RO3003 10 mil tolerance | Open |

Confidence: **high** for the sweep/resolution/Rmax arithmetic and for the EM_001-derived S11 bands (computed from project data). **Medium-low** for Option 2 bandwidth scaling (closed form, calibrated once against openEMS). **Low** for Options 3 and 4 numbers (search summaries, designs for other substrates). **Low** for the TI explanation (no TI documentation found, inference only).

## 11. Sources
- EM_001 results and S11 CSVs: `projects/65GHz Radar/openems/em_results.md`, `openems/results/em2_N6_qwt_L1.214_..._S11.csv`, `em2_N4_qwt_L1.214_..._S11.csv` [V]
- Project files: requirements.md, research/antenna_research_report.md, circuit_design/component_calculations.md (C-11, C-12, C-13), design_decisions.md [V]
- TI SWRA753 (IWR6843 antenna/EVM brief; table 1-2 gains, 4 GHz chirp example): https://www.ti.com/document-viewer/lit/html/SWRA753 [S]
- TI SWRU546E (60 GHz EVM user guide): https://www.ti.com/document-viewer/lit/html/SWRU546E/GUID-4489DE38-877A-4EDA-9A35-83BD86B33010 [S]
- TI IWR6843 datasheet SWRS219: https://www.ti.com/lit/pdf/SWRS219 ; AOP datasheet with ADC/IF values (SWRS237B): https://ti.com/document-viewer/lit/html/SWRS237B/GUID-E54FF503-F97F-4440-A9AF-E01B8AD9B96A [S]
- TI E2E, ISK S-parameter question: https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1040506/iwr6843isk-is-there-passive-antenna-s-parameter-measurement-report-for-iwr6843isk (403, not opened); TI E2E "IWR6843 Sim results" PDF: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/1023/IWR6843_5F00_Sim_5F00_results.pdf (not readable) [S]
- 60 GHz PCB 5x5 patch array, 0.254 mm substrate, 3.6 GHz, 18.5 dBi: https://par.nsf.gov/servlets/purl/10274958 [S]
- Series-fed E-shaped array with parasitic patches (patent): https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/10224644 [S]
- Wideband series-fed 57 to 71 GHz arrays (Glasgow): https://eprints.gla.ac.uk/320919/2/320919.pdf ; https://eprints.gla.ac.uk/294383/2/294383.pdf [S]
- UNESP dissertation on wideband series-fed arrays: https://repositorio.unesp.br/server/api/core/bitstreams/a6de335d-19d2-4555-a45d-a3d1248da02e/content [S]
- Low-profile wideband LTCC patch array, 60 GHz: https://opus.lib.uts.edu.au/handle/10453/146508 [S]
- 77 GHz aperture-coupled stacked patch: https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/96C5FAC4573F5AE8E6B3947A4FE8CEC9/S1759078719000795a.pdf/aperture-coupled-stacked-patch-thin-film-antenna-for-automotive-radar-at-77-ghz.pdf [S]
- 60 GHz SIW / ridge-gap slot arrays (Chalmers): https://research.chalmers.se/publication/245064/file/245064_Fulltext.pdf ; https://research.chalmers.se/publication/252413/file/252413_Fulltext.pdf [S]
- Rogers RO4835IND LoPro data sheet (properties used in RES_002): https://www.rogerscorp.com/-/media/project/rogerscorp/documents/advanced-electronics-solutions/english/data-sheets/ro4835ind-lopro-laminate-data-sheet.pdf (not readable this session; values via RES_002) [V in RES_002]
