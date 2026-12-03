# Antenna Research Report - 65GHz Radar (IWR6843 + PCB patch arrays)

Project: `projects/65GHz Radar/` | Revision: 0.3 | Task: RES_002 | Agent: research-engineer | Date: 2026-12-03
Complements `research/research_report.md` (RES_001, not modified). RES_001 section numbers are cited as "RES_001 s.x".

Legend: **[V]** verified in a primary document that was actually opened (source named). **[S]** secondary (TI-hosted forum/draft, search snippet, third-party). **[E]** estimate or calculation by this agent (inputs stated). **[U]** unverified / not found.

Method limits (read first):
- No shell was available in this session. Nothing was built, run or simulated. All numbers are datasheet reads or hand calculations.
- Not opened: TI IWR6843ISK / ISK-ODS Altium design files, the xWR6843 EVM user-guide antenna sections (SWRU546E html pages returned only partial sections), the Rogers RO3003 60 GHz loss data, any peer-reviewed patch-array paper in full. Where a section depends on those, it says so.
- The TI "RF Design, Fabrication and Validation Guide" that I read is a **"Preliminary / TI Proprietary - NDA restrictions" draft hosted on E2E**. Treat it as **[S]**: useful guidance, not a controlled TI document. Its glossary and several sections are "TBD".

---

## 1. Requirements summary and what changed

From `requirements/requirements.md` rev 0.3:
- REQ-001: IWR6843 (single chip, 3TX/4RX), external antennas. REQ-001a: PCB microstrip patch arrays (series-fed/phased sub-arrays), low-loss RF substrate, S11 <= -10 dB over the chirp band. REQ-001b: more Far-mode (20 m) margin through RX gain, TX EIRP <= 10 dBm. REQ-001c: azimuth resolution finer than AOP, aim <= 15 deg. REQ-018: FCC 15.255, peak EIRP <= 10 dBm in all modes. U-12: EM tool for antenna/feed.
- Mode F chirp (RES_001 s.4.3): about 18 MHz/us slope over a 59.1 us ramp = about 1.06 GHz swept; Mode N: 54.7 MHz/us, about 3.23 GHz swept (60.75 to about 63.98 GHz). Required S11 bandwidth therefore: Mode N about 3.25 GHz (5.2 % fractional at 62.4 GHz), Mode F about 1.1 GHz (1.7 %). [E from RES_001 numbers]

Headline findings:
1. **Datasheet differences matter for the link budget.** IWR6843 (SWRS219F, April 2025) lists TX output power **12 dBm** and RX noise figure **12 dB** at the chip ports (Table 7.9, p.32) [V]. The AOP numbers used in RES_001 (EIRP 16 dBm, EINF 9 dB) include the on-package antennas. The new budget therefore has to include antenna gain and feed loss explicitly.
2. **Under a 10 dBm EIRP cap only RX gain buys link margin.** TX antenna gain trades one-for-one against PA back-off. Realistic improvement at 20 m is **about +3 to +6.5 dB** over the AOP (section 4), which turns a "marginal" budget into a "thin but positive" one. It is not a large gain. This is the honest answer to REQ-001b.
3. **<= 15 deg azimuth is achievable but only just** with the TI ISK-style layout (14.3 deg at broadside, 16.5 deg at 30 deg off axis) [E, matches TI's quoted 15 deg]. A 12-element azimuth-only layout reaches 9.5 deg but drops elevation (section 2).
4. **The PDN work in RES_001 carries over unchanged** (same rail values, currents, ripple table and power table). Package, ball map, thermal resistance and RF numbers differ (section 5).
5. The user brief says "FCCSP". The datasheet calls the package **FCBGA (ABL0161)**, 161 balls, 10.4 x 10.4 mm, 0.65 mm pitch [V]. Naming only; no design impact, but the BOM/footprint must use ABL0161.

---

## 2. Candidate antenna array architectures

Common physical numbers (all [E] unless stated): lambda0 = 4.8 mm at 62.5 GHz (c/f = 4.80 mm). lambda/2 = 2.4 mm. TI uses 62 GHz (lambda = 4.84 mm) for its layout [S: SWRU585 snippet].
IWR6843 balls feeding the antennas (Fig 6-1, p.8 [V], read from the pin diagram image; confirm against the Table 6-x signal list): TX1 = B4, TX2 = B6, TX3 = B8 (1.3 mm pitch along the top edge); RX1 = M2, RX2 = K2, RX3 = H2, RX4 = F2 (1.3 mm pitch down the left edge). The feed lines must fan from 1.3 mm to the antenna pitch.

### 2.1 Architecture A - TI ISK-style series-fed columns, 8 + 4 virtual layout

- Geometry (TI SWRU585, IWR6843ISK context [S]): RX1-4 spaced D = lambda/2 in azimuth. TX1, TX2, TX3 spaced 2D = lambda in azimuth; TX2 is offset by D = lambda/2 in elevation. Result: 12 virtual elements = a contiguous row of **8 at lambda/2** (TX1 and TX3 with the 4 RX) plus a row of 4 shifted by lambda/2 in elevation (TX2).
- Element: each antenna is a vertical series-fed patch column (TI E2E: more patches in a series-fed column raise elevation gain and narrow the elevation FOV [S]; TI's own 3-patch IWR1443 BoosterPack example shows 10.97 dBi peak, 92 deg H-plane and 40 deg E-plane HPBW at 77 GHz [V: RF guide draft figs 3-4, 77 GHz so only indicative]).
- TI quoted ISK values (SWRU546E key-features table [S via document viewer]; third-party FCC filing agrees): gain **7 dBi**, azimuth FOV +/-60 deg, elevation FOV +/-15 deg, azimuth resolution 15 deg, elevation resolution 58 deg. TI notes the FOVs are **6 dB beamwidths of the combined TX+RX pattern**; a single antenna is therefore about -3 dB at those angles, i.e. HPBW about 120 deg (az) x 30 deg (el) [E].
- Laminate on the ISK: Rogers RO4835 LoPro, 4 mil, per E2E reply [S] (the E2E and FCC filing agree). Design files not opened.

Estimates for a **custom, higher-gain variant of A** (RX columns of 6 to 8 patches, TX columns of 4 to 6 patches) [E]:
| Quantity | A-ISK (as TI) | A-custom RX 6-patch | A-custom RX 8-patch |
|---|---|---|---|
| Element gain, dBi | 7 [S] | about 9.5 [E] (+3 dB directivity per doubling, minus about 0.5 dB extra series loss) | about 11 [E] |
| Azimuth HPBW | about 120 deg [E] | about 120 deg (set by patch width, pitch fixed at lambda/2) | about 120 deg |
| Elevation HPBW | about 30 deg [E] | about 18 to 20 deg | about 13 to 15 deg |
| Bandwidth risk | moderate | higher (longer series chain) | high; see s.7 |

Common to A:
- Virtual array: 12 (8 az x 1 row + 4 az in a second row at +lambda/2 el).
- Azimuth resolution (TI eq. 7, lambda/(d N cos theta), N = 8, d = lambda/2): **14.3 deg at 0 deg, 16.5 deg at 30 deg, 28.6 deg at 60 deg** [E; TI quotes 15 deg].
- Elevation resolution: two rows at lambda/2: about 57 deg [E; TI quotes 58 deg]. Poor, as on the ISK.
- Grating lobes (RX/virtual): none visible. The virtual row is contiguous at lambda/2 (0.512 lambda at 64 GHz); first grating lobe sin(theta) = lambda/d - 1 stays > 1 for |theta| <= 60 deg [E].
- TX physical pitch is lambda (4.8 mm) and RX pitch is lambda/2 (2.4 mm). With a patch width of about 1.7 mm on RO3003 [E: c/(2f) x sqrt(2/(er+1)) with er = 3.0] the RX columns fit at lambda/2 with about 0.7 mm edge gap, so mutual coupling between RX columns is the main EM question.
- Pros: TI-proven geometry (antGeometry in the TI people-tracking cfg already corresponds to the ISK layout [S, RES_001 s.4.1]); firmware needs no change; 12-element coherent gain; azimuth resolution about 15 deg; TX at lambda pitch tolerates modest TX beamforming (s.3). Cons: only just meets 15 deg; elevation poor; narrow elevation beam if columns are lengthened (mounting tilt becomes critical); series-fed arrays are narrowband (s.7).

### 2.2 Architecture B - Sparse TX, 12-element azimuth ULA (larger virtual aperture)

- Geometry: RX1-4 at lambda/2 (aperture 1.5 lambda). TX1, TX2, TX3 in **one row at 2 lambda pitch** (9.6 mm). Virtual array = 3 x 4 = **12 contiguous elements at lambda/2** (aperture 5.5 lambda).
- Azimuth resolution (TI eq. 7, N = 12): **9.5 deg at 0 deg, 11 deg at 30 deg, 19 deg at 60 deg** [E].
- Elevation resolution: **none** (single row). Elevation could only come from tilting/phase-steering TX or from a mechanical scan.
- Array gain: 12-channel coherent, same as A (+10.8 dB, RES_001). Element gain freedom identical to A (same series-fed columns, elevation extent free).
- Grating lobes: virtual array has none (contiguous). **TX physical pitch 2 lambda would give TX-array grating lobes at sin(theta) = +/-0.5 (+/-30 deg) if the TX were used as a phased array** [E]. So B is incompatible with TX beamforming (s.3).
- Pros: best azimuth resolution (9.5 deg), meets REQ-001c with margin; simple layout; largest board width (about 12 to 15 mm for TX span + margins, comparable to A). Cons: loses the elevation dimension that TI's 3D People Tracking (REQ-008, "az + el") expects, so the TI demo's antGeometry/elevation processing must be modified and the elevation output removed or replaced (firmware risk, which is high-effort and violates "TI defaults"); no TX beamforming; unproven with TI's tracker [E].

### 2.3 Architecture C - ODS-style 2D wide-FOV layout (reference only)

- TI IWR6843ISK-ODS: single-patch elements, 4 x 3 virtual array "equal angular resolution in azimuth and elevation", 120 deg x 120 deg FOV, about 5 dBi [S: TI search snippet for gain/FOV; the SWRU546E ODS page gives the 12-pair measured patterns but no numbers]. Laminate: Rogers RO3003, 5 mil per E2E reply [S].
- Azimuth virtual aperture is only 4 elements: about 28.6 deg resolution [E, from TI eq. 7 with N = 4; numeric TI value **[U]**]. Fails REQ-001c. Gain about 5 dBi is below A. Included only as the wide-FOV/low-gain end of the trade space; **not recommended**.

### 2.4 Comparison

| Criterion | A: ISK-style 8+4 (recommended) | B: 12-az sparse-TX | C: ODS 4x3 |
|---|---|---|---|
| Azimuth resolution (broadside / 30 deg) | 14.3 / 16.5 deg [E] | 9.5 / 11 deg [E] | about 28.6 / 33 deg [E] |
| Elevation resolution | about 57 deg [E] | none | about 38 deg [E] |
| REQ-001c (<= 15 deg az) | Meets at broadside (thin margin) | Meets with margin | Fails |
| REQ-008 (az + el) | Retained (coarse el) | Fails (no el) | Retained |
| RX element gain | 7 dBi (TI) to about 11 dBi custom | same as A | about 5 dBi |
| Grating lobes (virtual) | none to +/-60 deg | none | none |
| TX beamforming feasibility | limited (pitch lambda; s.3) | not usable (pitch 2 lambda) | limited |
| TI firmware/tracker reuse | High (ISK geometry) | Low | High (ODS cfg exists) |
| Design risk | Medium | High (firmware) | Low |
| Simulation burden (openEMS) | 4 RX + 3 TX columns | same | 7 single patches |
| Portfolio value | High: custom series-fed arrays, measured pattern | High but diverges from TI | Low |

**Recommendation: Architecture A**, implemented as a custom ISK-geometry layout with RX columns of 6 patches (about 9.5 dBi target [E]) and TX columns of 4 patches. Rationale: only A meets 15 deg while keeping the elevation channel and reusing TI's `antGeometry`. Keep 12-element Architecture B as the documented fallback if the user decides elevation output is not needed (this must come from the user, since REQ-008 asks for az + el).
Design margin note: 14.3 deg has about 0.7 deg of headroom at broadside only. If the user wants <= 15 deg over +/-30 deg, A does not satisfy it (16.5 deg); B does (11 deg). Ask the user to confirm that REQ-001c is evaluated at broadside (Q-A1).

---

## 3. Phased-array (TX beam steering) with the IWR6843

Verified from the datasheet and TI documents:
- IWR6843 features "6-bit phase shifter for TX beam forming"; each of the three TX chains has independent phase and amplitude control [V: SWRS219F p.1, p.3 Fig 4-1; "independent phase and amplitude" via TI search snippet of the datasheet].
- TI application article SLYT836 (March 2023): 6-bit phase shifters, **5.625 deg step, 64 settings, 0 to 360 deg**, phase shifters ahead of the PA, programmable per TX; can be reprogrammed frame to frame (typically 100 to 200 ms) or per sub-frame; example sweep -60 to +60 deg in 20 deg steps per sub-frame [S: search result snippet of ti.com document viewer; not opened in full]. Phase-shifter accuracy / RMS phase error: **[U]**.
- Power back-off range 26 dB (datasheet) [V]; resolution of the back-off code is not verified here (RES_001 inferred the code layout) [U].

Steering step (calculation, array spacing d, phase step 5.625 deg): sin(theta) = (dphi/360) x (lambda/d).
- d = lambda/2: step at broadside about **1.8 deg** [E]. d = lambda: about 0.9 deg [E].
- With Architecture A TX at lambda pitch (TX1, TX2, TX3 at az 0, lambda, 2 lambda): steering to theta0 puts a grating lobe at asin(sin(theta0) - 1) [E]. For theta0 = +10 deg this is -56 deg, only about 3 dB below the element pattern's peak, so **azimuth steering of more than a few degrees is not clean**. Elevation: TX2 is offset lambda/2 from the TX1/TX3 row, so a TX2 + TX1 (or TX3) pair gives a lambda/2-pitch two-element array in elevation (no grating lobe) that can steer the beam in elevation; TI has an E2E thread on vertical beamforming for the ISK [S, answer not confirmed]. A two-element array gives a very broad steered beam (beamwidth about 60 deg [E]), so benefit is mostly tilt, not sharpening.

**Is it useful under the 10 dBm EIRP cap?** Mostly no, for range, as follows [E]:
- The cap is on peak EIRP. Phasing N equal TXs coherently multiplies EIRP by N^2 (6 dB for 2 TX, 9.5 dB for 3 TX) so every TX must be backed off by that much to stay at 10 dBm total. Radiated power in the beam is then identical to a single TX at 10 dBm EIRP. No range gain.
- What it does give: (i) elevation tilt to match a mounting angle or sweep a vertical sector without moving the board; (ii) recovering EIRP off boresight. With TDM and a fixed pattern, EIRP at +/-30 deg is below the cap by the element roll-off (about 1 to 2 dB [E]); steering lets the peak sit at the cap in the direction of interest; (iii) lower per-TX PA stress and heat; (iv) sub-frame beam scanning, at the price of frame time (TDM and chirp budget; RES_001 chirp duty is already 47 %).
- Costs: firmware complexity (extra sub-frames, calibration of phase offsets per board [U]), tracker changes, and the TX pair must be EIRP-verified per beam direction (FCC peak EIRP in the worst steering state).
- **Recommendation:** do not make phased TX a requirement. Keep the three TX in TDM-MIMO (as TI does). Layout the TX2/TX1 pair at lambda/2 elevation offset as the ISK does so that vertical steering stays available as an experiment (portfolio extra), not as a range-margin lever.

---

## 4. Updated Far-mode link budget at 20 m

Method: same as RES_001 s.4.2 so the two reports are directly comparable. SNR_sample = EIRP x sigma x Grx x lambda^2 / ((4 pi)^3 R^4 k T B NF L). Fixed terms from RES_001: lambda^2/((4 pi)^3 R^4) = -131.4 dB at 20 m [E, re-derived: -46.4 - 33.0 - 52.0]; sigma = 0.5 m^2 (-3 dBsm); B = 2.95 MHz; kTB = -174 + 64.7 = -109.3 dBm; processing gain +19.8 (range FFT, 96) +19.8 (Doppler, 96) +10.8 (12 virtual) -3 (window/CFAR) -6 (implementation/radome/off-axis) = +41.4 dB. These are RES_001 estimates, not re-verified here.

Replace the AOP's EINF with an explicit EINF = NF + Lfeed - Grx:
- NF = 12 dB at about 36 dB RX gain [V: SWRS219F Table 7.9 and Fig 7-2: NF about 12 dB near 36 dB gain].
- Lfeed (RX line, BGA transition, connectors-free): **1.3 dB assumed** [E]. Basis: Rogers RO4835IND LoPro loss of **2.13 dB/in at 60 GHz** (microstrip) [V: Rogers RO4835IND data sheet, p.2] x about 12 mm line (0.47 in) = 1.0 dB, plus 0.3 dB for the BGA launch [E, no source]. Same assumption for the TX path.
- Grx values: 7 dBi (TI ISK quoted gain [S]); 9.5 and 11 dBi are **design targets [E]**, to be proven in EM simulation. Gain referenced to the antenna feed point, so feed loss is counted separately [assumption; TI does not state the reference plane for the 7 dBi, **U**].

SNR at 20 m, boresight, 0.5 m^2, EIRP held at 10 dBm:
| Case | Grx dBi | EINF dB | Raw SNR_sample | Final SNR | Delta vs AOP |
|---|---|---|---|---|---|
| AOP (RES_001, EIRP 10 dBm) | about 3 [E: 12 - 9] | 9 [V] | -24.1 dB | **17 dB** | 0 |
| A-ISK (7 dBi) | 7 | 6.3 | -21.4 dB | **20.0 dB** | +2.7 dB |
| A-custom 6-patch RX | 9.5 | 3.8 | -18.9 dB | **22.5 dB** | +5.2 dB |
| A-custom 8-patch RX | 11 | 2.3 | -17.4 dB | **24.0 dB** | +6.7 dB |

(Raw SNR_sample = -124.4 dBm echo term [10 - 3 - 131.4] + 109.3 - EINF. Final = Raw + 41.4.)

Sensitivity cases (A-custom 6-patch unless stated):
| Case | AOP (RES_001) | A-ISK | A 6-patch |
|---|---|---|---|
| Boresight, 0.5 m^2 | 17 dB | 20 dB | 22.5 dB |
| +/-30 deg az, 0.5 m^2 (AOP: RES_001 used -6 dB; new: about -2 dB from TX and RX cos-type roll-off plus 1/cos aperture shrink [E]) | 11 dB | 18 dB | 20.5 dB |
| Boresight, 0.1 m^2 (-7 dB) | 10 dB | 13 dB | 15.5 dB |
| Elevation off by 15 deg (ISK combined -6 dB point) | n/a | 14 dB [E] | 12 dB at the 6-patch column's about +/-10 deg 6 dB point [E] |

Detection need assumed in RES_001: 12 to 15 dB. Result: A-ISK has 5 to 8 dB margin at boresight, 3 to 6 dB at +/-30 deg; the 6-patch variant adds 2.5 dB. Margin at 0.1 m^2 is about 0 to 3 dB (A-ISK) and 0.5 to 3.5 dB (6-patch). **U-11 remains open**: +/-5 dB estimate uncertainty, multipath, and elevation misalignment are not in the budget. The tallest columns pay for gain with an elevation FOV that can be missed by mounting tilt: mounting and elevation FOV must be fixed in a requirement (Q-A3).

**TX back-off to hold 10 dBm EIRP** [E]: EIRP = Ptx(12 dBm typ [V]) - back-off - Lfeed(1.3) + Gtx. Gtx = 7 dBi (A-ISK TX): 17.7 dBm - back-off = 10 dBm gives **about 7.7 dB back-off**; for Gtx = 9 dBi (4-patch column) about 9.7 dB. Use 1 to 2 dB extra margin for PA, temperature and gain tolerances, since the datasheet gives only a **typical** 12 dBm (no min/max) [V for typ, **U** for the tolerance]. Compare AOP in RES_001: about 6 dB back-off [E]. The extra back-off also reduces PA dissipation, a small thermal benefit (not quantified, **U**) in the 47 % duty case.
EIRP compliance must be re-established by measuring the fabricated board (peak EIRP across the TX beam) because simulated gain is not a measurement; RES_001 Q-5 (conducted limit on an AOP) is **easier** here since the TX ports are on the BGA and a lab can interpret conducted power only with a probe/launch; still counts as open [E].

---

## 5. Does the RES_001 PDN carry over to the IWR6843?

Evidence: datasheet SWRS219F (IWR6843/IWR6443) pp.26-32 [V] compared with the SWRS237C values recorded in RES_001 s.3.

| Item | IWR6843 (SWRS219F) [V] | RES_001 AOP value | Same? |
|---|---|---|---|
| VDDIN/VIN_SRAM/VNWA | 1.2 V, 1.14-1.32 V, 1000 mA | same | yes |
| VIN_13RF1/2 | 1.3 V (1.23-1.36); 2000 mA, 2500 mA 3TX (p.30 note 2) | same | yes |
| 1-V LDO-bypass mode | 1.0 V (0.95-1.05) on VIN_13RF1/2; for 3-TX simultaneous also 1 V on VOUT_PA | same | yes |
| 1.8 V group | VIN_18CLK, 18BB, 18VCO, VIOIN_18, VIOIN_18DIFF, 1.71-1.9 V, 850 mA | same | yes |
| VIOIN | 3.3 V (3.135-3.465) or 1.8 V; 50 mA | same | yes |
| Ripple (Table 7-2) | 1.0 V: 7/5/3/2/11/13/22 uVrms at 137.5 k to 6.6 MHz; 1.3 V and 1.8 V identical to RES_001 | same | yes |
| Avg. power (Table 7-4, bypass mode) | 1.19 / 1.25 / 1.62 / 1.75 W | same | yes |
| VPP | NC in normal use, ramp last | same | yes |

Conclusion: **same electrical power interface; the LP87524J-based architecture A and the LTspice PDN targets (pdn.cir) remain valid.** Same die family is plausible (identical tables) but not stated in the documents I read, so call it "same rail spec" and not "same die" **[U]**.

Differences to carry into circuit design:
1. **Package/ball map:** ABL0161 FCBGA, 161 balls, 10.4 x 10.4 mm, **0.65 mm pitch** [V: pp.2, 1] versus the AOP's 180-ball 15 x 15 mm, 0.8 mm. The AOPEVM layout files cannot be reused for fan-out/decoupling; use the **xWR6843 EVM / IWR6843ISK Altium design files** referenced in SWRS219F s.10.2 (links in the datasheet; not opened) [U].
2. **RF pins now exist:** TX1-3 (B4, B6, B8) and RX1-4 (M2, K2, H2, F2) with VSSA neighbours [V: Fig 6-1]. VOUT_PA (A2, B2) must be handled per 3-TX mode (bypass mode feeds it 1 V, p.30 note).
3. **Thermal:** RthetaJA 22.3, RthetaJC 4.92, RthetaJB 6.57 C/W (JEDEC 2S2P) [V: Table 7.11] versus 20.3, 2.6, 7.5 for AOP. Tj 105 C max and 100 kh at 105 C/50 % RF duty [V]. The thermal risk R-3 in RES_001 is the same or slightly worse. RF PA draws less when backed off ([U] how much).
4. **Antenna-side items on the PCB:** the stack-up (s.6) is no longer a free choice: the RF layers set L1/L2.
5. Clocking, boot modes, UART/SPI/CAN-FD, QSPI, LVDS debug are listed as shared features in the device comparison table (Table 5-1) [V]. Memory identical (1.75 MB) [V].
6. Orderable parts differ: IWR6843**ABL**GABL (QG = functional-safety SIL-2, tray) / **ABL**GABLR (tape and reel) as listed in the datasheet Device Information table; the "BG" variants (IWR6843ABGABL etc.) are the non-functional-safety versions [V: p.2 table; reading of the nomenclature is **[E]**, check TI nomenclature figure 11-1]. RES_001's IWR6843ARQGALP orderable no longer applies.
   Availability/price of IWR6843 orderables: **[U]** (not searched this task; to be done in circuit-design BOM stage).

---

## 6. Substrate and stack-up

### 6.1 Candidate laminates (verified Rogers data)

| Parameter | RO3003 [V: Rogers RO3000 series data sheet, pub #92-130] | RO4835IND LoPro [V: Rogers data sheet, pub #92-206] |
|---|---|---|
| Dk process (10 GHz) | 3.00 +/- 0.04 | 3.48 +/- 0.05 |
| Dk design | 3.00 (8 to 40 GHz, diff. phase length) | **3.48 at 60 GHz**, 3.49 at 77 GHz |
| tan delta | 0.0010 (10 GHz, 23 C) | 0.0037 (10 GHz), 0.0031 (2.5 GHz) |
| Line loss at 60 GHz | **[U]** not in the data sheet I read; check Rogers tool | **2.13 dB/in** (microstrip, 60 GHz); 2.75 dB/in at 77 GHz |
| TCEr | -3 ppm/C | not listed |
| Thickness (standard) | 5, 10, 20, 30, 60 mil (0.13 to 1.52 mm) | **4 mil (0.102 mm) +/- 0.7 mil** (+/- 17 %) |
| Copper | 1/4 to 2 oz ED, 1/2 and 1 oz reverse-treated ED, 1/2 to 2 oz **rolled** also available | LoPro reverse-treated ED, 1/2 oz (18 um) TH/TH |
| CTE x/y/z | 17 / 16 / 25 ppm/C | dimensional stability < 0.5 mm/m |
| Thermal conductivity | 0.50 W/m/K | n/a |
| Tg/Td | n/a (PTFE) / 500 C | >280 C / 390 C |
| Moisture absorption | 0.04 % | 0.05 % |
| Process | PTFE, needs PTFE-specific handling (Rogers fabrication guide) | thermoset, standard epoxy/glass (FR-4) processes; compatible with SpeedWave 300P prepreg, 2929 bondply, RO4450T/F prepreg and FR-4 prepreg |
| TI usage | ISK-ODS (5 mil) [S] | ISK (4 mil) [S] |

Copper roughness: neither data sheet gives RMS roughness numbers. Values and loss impact are **[U]**; request them from the fabricator/Rogers (Hammerstad-Jensen correction factor to be added in EM). TI's draft guide recommends 0.5 oz LoPro copper (as on the BoosterPacks), allows rolled copper, and warns that standard electro-deposited copper has too much thickness/roughness variation for RF use [S: draft guide s.6.2]. Rogers' RO4835IND LoPro foil is the smooth reverse-treated ED type, which fits "LoPro".

### 6.2 Recommended stack-up (candidate for circuit-designer) [E]

- 4 layers minimum: **L1 RF copper (antennas, GCPW) on 4 mil RO4835IND LoPro (about 0.10 mm), L2 solid ground; then FR-4 prepreg/core carrying L3 power and L4 signal/ground**, total thickness about 1.0 to 1.6 mm. TI states RO3003 and RO4835 LoPro are the **only two supported RF stack-ups** in its guidance [S: draft guide s.6.1], and sequential lamination of RF and FR-4 is the hybrid process the fab must support.
- Material choice: RO4835IND LoPro (ISK choice) is cheaper, fabricates in an FR-4-like process and has verified 60 GHz line-loss data; RO3003 has lower loss and Dk 3.00, and is better for a "best-in-class" antenna and thicker substrates (patch bandwidth rises with thickness/lower Dk), but costs more and needs PTFE handling. For **portfolio quality** the best option is **RO3003, 5 mil, rolled or smooth ED 1/2 oz, hybrid with FR-4**, if budget allows; **RO4835IND LoPro 4 mil is the low-risk choice** because TI's ISK files give a reference. Decision belongs to the user (Q-A2, cost U).
- 5-mil RO3003 vs 4-mil RO4835IND thickness: the substrate is only 0.1 to 0.13 mm. 50 ohm microstrip width on such a thin line is about 0.2 mm (RO4835IND, h = 0.102 mm, er about 3.5: W/h about 2) [E, to be confirmed with a calculator, scikit-rf or KiCad PCB calculator]. Patch size about 1.7 mm x 1.3 mm [E].

### 6.3 Fabrication requirements to put in the fab note [E unless cited]
- Laminate: copper-clad directly from the Rogers (TI recommends buying copper-clad laminate rather than on-site plating: lower variability [S: draft guide s.6.1]).
- RF layers: LDI (laser direct imaging) etch mask and LDI solder mask (or no mask over RF) for etch and registration tolerances [S: draft guide s.6.2].
- Min trace/space: 75 um (3 mil) or better; antenna slot/inset features about 0.1 mm; etch tolerance +/-10 um is the practical target [E; the TI draft says tolerances must be derived by sweeps and that error must be "zero-mean", **no numeric limit given**].
- Layer thickness tolerance on RF dielectric: ask fab to guarantee and report; RO4835IND 4 mil nominal tolerance is +/-0.7 mil (+/-17 %) [V]. A 17 % thickness change shifts GCPW impedance and patch resonance; plan EM sweeps over h.
- Vias: ground-stitching microvias around BGA RF balls and GCPW; via placement tolerance is RF-critical [S]. Via size/type (laser blind vs through) for 0.65 mm pitch BGA: **[U]** (read from the ISK/EVM files).
- Surface finish: TI draft says immersion silver is used over RF sections where solder mask cannot be applied [S]. ENIG nickel is lossy and magnetic and is a known penalty at mmWave [E, no source cited here]; request immersion silver or ENEPIG over RF. Sample run of a few boards for process inspection is recommended by TI [S: draft guide s.6.3].
- Panel/fab houses with Rogers + FR-4 hybrid and LDI: **not surveyed**; cost, lead time and MOQ for prototype (1 to 5 boards, A-5) **[U]**. This is the main schedule risk (R-A3).

---

## 7. Feed design (BGA to antenna)

- Chip RF port impedance: the datasheet I read does not state it. TI's reference practice is 50 ohm GCPW on the ISK (E2E reply about the ODS: "50 Ohm reference plane GCPW transmission lines connected to antenna" [S]). Treat 50 ohm single-ended as the design value, **[U]** until the ISK files/layout guide are checked.
- TI guidance (draft RF guide, s.5.4 [S]): reuse the EVM's BGA-to-PCB footprint and GCPW fan-out with the **same L1/L2 RF substrate** stack, and then design the antenna and its feed path to meet impedance/phase match. Do not redesign the BGA transition unless required. This points the design flow at **copying the ISK transition geometry** and re-simulating only the new antenna feed (including mm-scale length matching).
- Layout rules from TI (draft guide s.6.2 [S]): uniform ground via stitching around the BGA and GCPW (offset in one axis unbalances E/H fields and shifts impedance); controlled solder-mask registration/thickness (LDI) near the RF BGA; consistent copper (LoPro/rolled) and finish.
- Series-fed array feed: 50 ohm trunk feeds the first patch edge (inset or quarter-wave transformer matching; TI radar academy lists inset, quarter-wave transformer and stub matching [S]). Equal electrical lengths/phase matching across the four RX lines (virtual array phase calibration depends on it; TI also calibrates) and across TX1/TX3 for the 8-element contiguous row [E].
- Fan-out from the 1.3 mm ball pitch to the 2.4 mm RX pitch, TX at 4.8 mm pitch, is a layout task for the PCB engineer; length mismatch must be compensated or accepted for calibration.
- Antenna bandwidth: series-fed patch arrays are known to be narrow. A Glasgow paper states earlier 60 GHz series-fed designs had -10 dB reflection bandwidth only below 62 GHz with large in-band gain fluctuations [S: search summary of eprints.gla.ac.uk/320919]; a 2025 dissertation reports wideband response only with eight radiating elements [S]. A 5x5 non-series 60 GHz patch array reported 3.6 GHz (6 %) S11 bandwidth [S]. **Mode N needs about 3.25 GHz (5.2 %) of S11 <= -10 dB (REQ-001a)**, so the 6-patch and especially 8-patch RX columns are at risk; a shorter column (4-patch) or thicker/lower-Dk substrate (RO3003) trades gain for bandwidth. This is the single biggest antenna-design risk [E]. Option: restrict Mode N ramp to the narrower, centred band if S11 falls short (chirp change, ask user).
- Needed TI documents (not yet opened): IWR6843ISK Altium/design files; TI mmWave "RF design, fabrication and validation guide"/"mmWave Hardware Design Guide" (final versions; TIRX: "Antenna design" in Radar Academy https://dev.ti.com/tirex/content/radar_academy_2_10_00_2/_build_radar_academy_2_10_00_2/source/integration/antenna_design.html); TI "antenna database". See s.9.

---

## 8. EM verification: openEMS verification plan (updated per coordinator message, rev 0.3)

**Status update (supersedes the install-route text below):** the coordinator reports openEMS 0.37 is built from source in `~/opt/openEMS`, run with `~/opt/openEMS/venv/bin/python <script.py>` (use `MPLBACKEND=Agg`), verified on the Simple_Patch_Antenna tutorial (S11 -26.5 dB, D 6.8 dBi) at about **196 MCells/s**. I did not run it myself [coordinator-reported]. U-12 is resolved as "openEMS + scikit-rf". The tool comparison table and the install steps in 8.2 are kept only for the record; ignore the install steps.
Rules applied: `config/simulation_standards.md` EM section: mesh <= lambda/20 in the substrate at the highest frequency (<= about lambda/30 near edges and the feed); end criterion <= -40 dB; report S11 over the full chirp band (60 to 64 GHz), gain/directivity, efficiency, E/H-plane patterns, and for arrays the coupling Sij; state openEMS version, cell count/resolution, boundaries and end criteria; a passing sim is not proof, plan VNA/pattern measurement.

### 8.1 What to simulate, for Architecture A (ISK geometry, RX 6-patch / TX 4-patch columns)

Mesh numbers [E]: lambda at 64 GHz (worst case) = 4.69 mm free space; in RO3003 (er 3.0) 2.7 mm; in RO4835IND (er 3.48) 2.5 mm. lambda/20 in the substrate = 0.125 to 0.135 mm; lambda/30 = 0.083 to 0.09 mm. Because the substrate is only 0.10 to 0.13 mm thick, use **3 to 4 vertical cells inside the substrate (about 0.03 to 0.043 mm)**, lateral cells 0.09 mm near patch edges, inset/slot and feed (about 0.05 mm at the 0.1 mm slots), up to 0.12 to 0.13 mm elsewhere on the board, and grade into air to <= 0.2 mm (lambda/20 in air; ratio between neighbouring cells <= 1.5). Timestep is set by the thin vertical cells, so expect on the order of 20k to 80k timesteps; use a Gaussian excitation centred at 62 GHz spanning 58 to 66 GHz so that the full 60 to 64 GHz band is covered in one run; end criterion -40 dB.
Boundaries for radiating runs: **PML_8** on all sides, at least lambda/4 (about 1.2 mm at 62 GHz, use 2 to 3 mm) of air between the metal and PML on the sides and 3 mm above, and a NF2FF box inside it. Model the **finite board** (ground plane and substrate size as on the real PCB) because board edges change the pattern (TI keep-outs, RES_001 s.6.1). Metal: first pass PEC sheets for speed; final pass with conducting-sheet copper (1/2 oz about 18 um, sigma 5.8e7 S/m) and a Hammerstad roughness correction (roughness value [U], request from fab). Substrate: lossy dielectric with the Rogers values (RO3003 er 3.00, tan d 0.0010; RO4835IND er 3.48 at 60 GHz, tan d 0.0037 at 10 GHz, loss at 60 GHz is higher than the 10 GHz figure suggests [E], so cross-check against the verified 2.13 dB/in line loss).
Cell counts and run times: cells = product of non-uniform grid counts; runtime = cells x timesteps / 196 MCells/s [E, order-of-magnitude only].

| Step | Structure | Excitation / port | Domain (incl. PML) | Approx. cells [E] | Timesteps [E] | Approx. runtime per run [E] | Outputs / pass criteria |
|---|---|---|---|---|---|---|---|
| 0 | Microstrip and GCPW 50 ohm lines (scikit-rf for closed-form first, then openEMS MSL port) | MSL port 50 ohm | 10 x 3 x 2 mm | 0.2 to 0.5 M | 20k | < 1 min | Z0 = 50 ohm within 2 ohm; loss dB/in at 60 GHz vs Rogers 2.13 dB/in (RO4835IND, +/-15 %) |
| 1 | Single patch, inset or QWT feed, finite 10 x 10 mm board | MSL or lumped 50 ohm | 12 x 12 x 5 mm | 0.5 to 1 M | 30k | 1 to 2 min | S11 <= -10 dB over 60 to 64 GHz (REQ-001a), directivity/gain, efficiency, E/H cuts. Tune patch length/width |
| 2 | **Series-fed column**: 6-patch RX and 4-patch TX, with feed line | 50 ohm MSL port at the trunk | 22 x 12 x 5 mm | 1 to 2 M | 40k to 50k | 3 to 7 min | S11 over band, gain target 9.5 dBi (RX) and TX gain for the back-off table, HPBW az/el, sidelobes, efficiency. Check -6 dB combined FOV against section 2 |
| 3 | **Coupling**: 4 RX columns at lambda/2 (2.4 mm) and TX columns, finite board | Excite each of 4 RX ports in turn (4 runs); then TX1-TX2-TX3 | 25 x 30 x 5 mm | 3 to 5 M | 50k to 60k | 15 to 25 min per excitation, about 1.5 h for 4 | Full Sij at 60, 62, 64 GHz; target S(RXi,RXj) <= -15 dB adjacent (target [E], to be justified in design); embedded element patterns (sets virtual-array phase/amplitude calibration) |
| 4 | **Complete antenna board** (all 7 antennas, feeds, fan-out 1.3 to 2.4 mm, finite ground) | Each port in turn (7 runs; exploit mirror symmetry where valid) | 32 x 40 x 6 mm | 6 to 9 M | 60k to 80k | 35 to 60 min per run, about 5 to 7 h total | Embedded patterns, virtual array response/array factor check (resolution about 14 deg, no grating lobes to +/-60 deg), cross-polarization, TX-RX isolation (adjacent TX-RX leakage affects range-near clutter) |
| 5 | **BGA-to-GCPW transition** (ball, via, L2 ground, GCPW fan-out, via stitching) | Lumped 50 ohm at the ball pad as chip reference plane; second MSL port at GCPW end | 6 x 6 x 3 mm | 3 to 6 M (fine 0.03 to 0.05 mm around via/ball) | 30k | 10 to 15 min | Return loss and insertion loss <= TI ISK figure (the target must be set from the ISK design/EM results, [U]); needs ball diameter, pad/via drill and layer data from the ISK files (Q-A4) |
| 6 | **Tolerance sweeps** on the column (step 2) and the transition (step 5) | as step 2/5 | as step 2/5 | as step 2/5 | | about 1 h total for 8 to 12 corners | RF dielectric h +/-17 % (RO4835IND) or the Rogers tolerance for RO3003 [U], etch +/-10 um (patch L, W and slot widths), er +/-0.04/0.05 as per data sheets, solder mask on/off; resonance shift and bandwidth must still cover the chirp |
| 7 | **TX phased pair** (TX2 with TX1/TX3, optional experiment) | 2 ports with phase 0 to 180 deg | from step 4 | from step 4 | | uses step 4 data (superposition of embedded patterns) | vertical steering and grating lobes (s.3); no extra solver run needed |

Total: single-element and column work is minutes per run on this machine; the full-board and coupling runs are hours but feasible overnight. Run-time estimates assume roughly the quoted 196 MCells/s [coordinator-reported] and the timestep counts above; confirm from the first real run (openEMS prints the timestep count and cell rate) and update.

Reporting and process (per standards): every result file names the openEMS version (0.37), cell count and min/max cell size, boundary conditions (PML_8, distances), end criterion (-40 dB reached or not), the frequency grid (60 to 64 GHz, step <= 50 MHz), and the model classification (EM model, openEMS). Include S11 vs frequency (60 to 64 GHz), directivity/gain, radiation efficiency, E/H-plane cuts, and Sij for step 3 and 4. Save scripts in the project's EM/sim folder (not under research/); add `<test>_rev0.3` naming.
Mesh convergence: repeat step 2 once with the mesh refined by 1.5x; resonance should shift < 0.5 % and S11 minimum within 2 dB, or the mesh is not converged.
Limits to state in the results: PEC/idealised BGA launch, no solder mask unless modelled, no enclosure/radome, roughness approximated, no manufacturing variations beyond sweeps; none replaces the planned VNA/radiated measurement (R-A4).

### 8.2 Earlier tool survey and install route (kept for the record; install steps superseded)

Facts found:
- openEMS docs state **all CPU architectures are supported on Unix-like systems, including ARM**; the main engine uses GCC vector extensions that compile to **NEON on ARM** [V: docs.openems.de install/requirements]. A CPU-specific build failure is treated as a bug.
- Requirements (docs): C++17 compiler (GCC 8+), CMake, Boost, HDF5, TinyXML, zlib; VTK/Qt only for the GUI (AppCSXCAD); Python 3 with pip/venv; Cython; Octave optional [V]. The docs list no Arch-specific packages; package names below are **[E]**.
- `update_openEMS.sh <prefix>` builds openEMS, CSXCAD, and with `--python` the Python extensions; `--disable-GUI` skips AppCSXCAD; `--njobs=N`; it does not create a venv by itself, and runs an advisory dependency check [V: openEMS-Project update_openEMS.sh read from GitHub raw]. The openEMS docs say pip venv is used for the Python packages [V].
- AUR: `openems-git`, `python-openems-git` (last update 2025-11-21 per search) exist; the one `python-pyems-git` listing shows arch i686/x86_64 only [S]. The AUR `arch=` field for openems itself could not be read (Anubis block) **[U]**. On Arch Linux ARM the AUR works with `makepkg -A` (ignore arch) after editing, but this is untested here.
- Prior ARM evidence: Ubuntu jammy arm64 build of openEMS 0.0.35 succeeded [S: Launchpad]; FreeBSD arm64 0.0.35 failed in configure (old version) [S].
- openEMS provides a Python **Simple Patch Antenna** tutorial (2.4 GHz), antenna tutorials and a **Patch Antenna Phased Array** tutorial [V/S: docs.openems.de pages found].

Tool comparison (for 60 GHz microstrip patch arrays, aarch64):
| Tool | Type | Fit | aarch64 | Notes |
|---|---|---|---|---|
| **openEMS** | FDTD, Python/Octave, CSXCAD | S-parameters with lumped/MSL ports, near-to-far-field pattern, arrays | Supported upstream (NEON); not built on this machine [V docs] | Mesh must resolve 0.1 mm substrate and 0.1 mm slots (about 0.02 to 0.05 mm cells locally); conducting-sheet model needs manual roughness correction. Domain about 25 x 25 x 3 mm gives roughly 10 to 50 M cells [E]. 60 GHz is at the upper edge of typical openEMS use but fine. |
| scikit-rf | Python network/line calculator | Microstrip/CPW line math, S-parameter de-embedding, VNA data post-processing, TRL, plots | Pure Python, pip | Not a field solver. Use for GCPW/microstrip impedance, patch feed lines, and later VNA/de-embedding [E: package is widely used; not re-verified here]. |
| Elmer FEM | FEM, frequency-domain | Possible but heavy for open radiating structures; needs Gmsh mesh; ports and far-field set-up are manual | Arch/AUR package likely; **[U]** | Not recommended as first tool. |
| gprMax | FDTD for GPR (Python/Cython) | Designed for lossy media/GPR; no S-parameter ports, no planar-RF workflow | Python build probably works [E] | Not suited. |
| Sonnet Lite | Planar MoM | Ideal for planar microstrip, but limited free edition; vendor binaries are x86 Windows/Linux | **Not aarch64** [E: no ARM build known; not verified] | Not usable on this machine. |
| Meep, Palace (AWS), others | FDTD / FEM | Possible alternatives | **[U]** | Fallbacks if openEMS fails. |

**Recommendation:** use **openEMS (Python interface) for all antenna/feed EM work** plus **scikit-rf for transmission-line and S-parameter post-processing**. Resolve U-12 as "openEMS, built from source". If the build or runtime on the Asahi machine fails, fallbacks are (1) a containerised/emulated x86_64 build (slow), (2) Palace/Meep, (3) tool run on another machine. Report which simulator produced each result.

Install route (untested here; no shell this session) [E]:
1. `sudo pacman -S --needed base-devel cmake boost hdf5 tinyxml zlib python python-pip python-numpy python-matplotlib python-h5py cython git` and optionally `octave` for TI/openEMS Octave examples.
2. `git clone --recursive https://github.com/thliebig/openEMS-Project.git` then `./update_openEMS.sh ~/opt/openEMS --python --disable-GUI --njobs=8` (flags verified from the script; `--disable-GUI` avoids VTK/Qt).
3. Create a venv, `pip install` the built `CSXCAD` and `openEMS` Python wheels from the build output (script's `build_python.sh` handles the extensions), then run the patch-antenna tutorial scaled to 62.5 GHz as the smoke test. Acceptance: S11 dip near the design frequency and a far-field pattern for a single 50 ohm-fed patch.
4. `pip install scikit-rf` in the same venv for line calculations.
Smoke test targets: a single patch on 5-mil RO3003 (Dk 3.00, tan d 0.001) and on 4-mil RO4835IND (Dk 3.48, tan d 0.0037); expected patch about 1.7 x 1.3 mm [E].
Estimated EM verification stages: (1) GCPW/microstrip impedance (scikit-rf), (2) single patch, (3) series-fed 6-patch column, (4) 4 RX columns at lambda/2 for coupling and pattern, (5) TX columns, (6) feed lines plus the TI BGA launch if the ISK geometry is available. (7) stack-up/etch/thickness tolerance sweeps (+/-17 % h, +/-10 um etch). All of this is simulation; REQ-001a also requires VNA verification.

---

## 9. Risks

| ID | Risk | Severity | Mitigation |
|---|---|---|---|
| R-A1 | Series-fed column bandwidth narrower than the Mode N chirp (5.2 % needed); in-band gain droop | Major | Shorter columns; RO3003; tolerance sweeps; restrict the chirp if needed |
| R-A2 | Fabrication tolerance at 60 GHz: 4-5 mil dielectric (+/-17 % on RO4835IND), etch +/-10 um, via placement, solder mask. Shifts patch resonance and GCPW impedance | Major | LDI; request thickness report; sample run; EM tolerance sweeps; design resonance with margin |
| R-A3 | Hybrid RF/FR-4 stack-up cost, lead time and fab availability (prototype 1 to 5 boards) | Major | Survey fabs early (cost and MOQ **[U]**); RO4835IND LoPro as lower-cost default |
| R-A4 | No 60 GHz VNA: S11 (REQ-001a) and pattern cannot be measured directly. Options: rent/borrow a mmWave VNA with extender heads (60 GHz: cost high, access **[U]**); use TI's mmWave sensor itself for radiated test (corner reflector, relative pattern, TI measurement setup in SWRU546E used a corner reflector at about 4 m [S]); measure TX power on a 60 GHz power meter | Major | Plan for indirect verification (IWR6843 as signal source/receiver, corner reflector, repeated azimuth scans); state clearly in REQ-001a verification that S11 is simulated only if no VNA |
| R-A5 | EIRP cap: real peak EIRP depends on datasheet typical 12 dBm (no min/max), feed loss and fabricated gain; over-limit risk if back-off is set from simulated gain | Major | Back-off 8 to 10 dB initial; measure with a power meter or via calibrated RX; keep margin |
| R-A6 | 15 deg azimuth only at broadside (16.5 deg at 30 deg) | Medium | Clarify REQ-001c; or use Architecture B and drop elevation |
| R-A7 | Elevation FOV narrows with taller columns (about +/-8 to 10 deg at the 6-dB combined points) | Medium | Define mounting tilt; shorter TX columns; vertical TX steering experiment |
| R-A8 | openEMS build on aarch64 untested; mesh/runtime at 60 GHz | Medium | Smoke test first; fallbacks in s.8 |
| R-A9 | Link-budget gain over AOP is only +3 to +6.5 dB; thin margins at 0.1 m^2 and off axis; multipath not included | Medium | Field test (U-11); keep Mode F as best effort |
| R-A10 | Firmware: ISK antenna geometry and TX/RX order must match TI's `antGeometry` or the demo's angle processing is wrong | Medium | Mirror the ISK TX1/TX2/TX3 and RX1-4 numbering and spacing |
| R-A11 | Radome/enclosure: not in scope (REQ-017), but any cover over the antennas shifts resonance and adds loss | Medium | Evaluate in a later revision; keep the area free of mask/components |
| R-A12 | Draft TI RF guide is NDA-labelled and incomplete; ISK design files not read | Medium | Obtain the ISK design files before layout; confirm transition and stack-up |

---

## 10. Component / material shortlist

| Item | Part | Key facts | Status |
|---|---|---|---|
| Radar SoC | TI **IWR6843ABGABL** or **IWR6843AQGABL** (tray; "R" suffix = tape and reel) | FCBGA ABL0161, 10.4 x 10.4 mm, 0.65 mm pitch; Tj -40 to 105 C; TX 12 dBm typ; NF 12 dB; 6-bit TX phase shifters; 1.75 MB memory; C674x DSP [V: SWRS219F]. Which suffix variant: **[E]** QG = functional safety; BG = non-safety | Availability/price **[U]** |
| RF laminate (default, low risk) | Rogers **RO4835IND LoPro**, 0.004 in (0.102 mm), LoPro 1/2 oz | Dk 3.48, tan d 0.0037 (10 GHz), 2.13 dB/in at 60 GHz, thickness +/-0.0007 in [V] | Rogers data sheet pub #92-206 |
| RF laminate (premium) | Rogers **RO3003**, 0.005 in (0.13 mm) | Dk 3.00 +/-0.04, tan d 0.0010, standard thicknesses 5 to 60 mil [V] | Rogers data sheet pub #92-130 |
| Prepreg/bond for hybrid | FR-4 prepreg; Rogers lists SpeedWave 300P, 2929 bondply, RO4450T/F as compatible with RO4835IND [V] | | fab-specific |
| Surface finish | Immersion silver (TI draft) / ENEPIG as alternative | ENIG: see R-A2 note | to be agreed with fab |
| Tools | openEMS (build from source), scikit-rf, KiCad (pcb calculator) | | free; openEMS build untested |
| TI reference hardware (optional) | IWR6843ISK or ISK-ODS (marked **deprecated** in SWRU546E hardware section per search snippet [S]) | Used for firmware bring-up and reference | availability **[U]** |

SPICE models: not applicable to antennas. EM model files (openEMS Python) will be produced in simulation stage; no manufacturer EM/SPICE model located for IWR6843's RF ports **[U]** (a TI-provided RF port model for the BGA transition was not found).

---

## 11. Sources

TI:
- IWR6843/IWR6443 datasheet SWRS219F (Apr 2025), opened pp.1-8, 25-34, 72-73: https://www.ti.com/lit/ds/symlink/iwr6843.pdf
- SWRU546E (60 GHz mmWave sensor EVMs) key-features/antenna sections (partial): https://www.ti.com/document-viewer/lit/html/SWRU546E/GUID-868BBA8D-49E8-4A86-B97C-66CF39ECC363 and https://www.ti.com/document-viewer/lit/html/SWRU546E/GUID-87059CAC-A0BB-479D-B113-285744F719D9
- SWRU585 (IWR6843 antenna layout/TX-RX spacing): https://www.ti.com/document-viewer/lit/html/SWRU585/GUID-0FDD2E3F-1A02-4B86-91A4-B1F855C8C562
- TI IWR/AWR RF Design, Fabrication and Validation Guide (preliminary, NDA-labelled draft, E2E-hosted): https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/1023/IWR_5F00_AWR_5F00_rf_5F00_design_5F00_fab_5F00_and_5F00_validation_5F00_guide_5F00_rev_5F00_4.pdf
- TI Radar Academy, Antenna Design: https://dev.ti.com/tirex/content/radar_academy_2_10_00_2/_build_radar_academy_2_10_00_2/source/integration/antenna_design.html
- SLYT836 (TX beamforming with IWR6843): https://ti.com/document-viewer/lit/html/SLYT836/GUID-41496399-697F-4F71-B68E-D76A50FA934B
- SWRA758 (IWR6843 placement/angle brief, not opened): https://ti.com/lit/swra758
- E2E threads (secondary): ISK redesign of patch antennas https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/928600/iwr6843isk-redesign-of-patch-antennas-of-6843-isk; patch count https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/939137/iwr6843-what-performance-is-affected-by-the-number-of-patches-on-antenna; vertical beamforming https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1517779/iwr6843isk-vertical-beamforming-guidelines
Rogers:
- RO4835IND LoPro data sheet: https://www.rogerscorp.com/-/media/project/rogerscorp/documents/advanced-electronics-solutions/english/data-sheets/ro4835ind-lopro-laminate-data-sheet.pdf
- RO3000 series data sheet (RO3003): https://rezonit.ru/upload/spetsifikatsii/Rogers_RO3000.pdf (third-party mirror of Rogers pub #92-130; the Rogers-hosted URL returned 404)
- Rogers fabrication guides (linked in the TI draft, not opened): https://www.rogerscorp.com/documents/634/acs/Fabrication-Guidelines-for-RO3000-and-RO3200-Series-High-Frequency-Circuit-Materials.pdf ; https://www.rogerscorp.com/documents/2270/acs/Fabrication-Guidelines-RO4000-Series-RO4003C-RO4350B-RO4835-Laminates.pdf
openEMS and tools:
- openEMS requirements/architecture support: https://docs.openems.de/en/latest/install/requirements.html
- update script: https://raw.githubusercontent.com/thliebig/openEMS-Project/master/update_openEMS.sh
- Patch antenna tutorials: https://docs.openems.de/python/openEMS/Tutorials/Simple_Patch_Antenna.html ; https://openems.readthedocs.io/en/latest/octave/Tutorials/Patch_Antenna_Phased_Array.html
- AUR: https://aur.archlinux.org/packages/openems-git ; https://aur.archlinux.org/packages/python-openems-git
Literature (secondary, abstracts via search; not read in full):
- Series-fed 60 GHz beam-scanning patch array, Glasgow: https://eprints.gla.ac.uk/320919/2/320919.pdf
- Standard texts to consult for formulas (not retrieved here): Balanis "Antenna Theory" (patch design), Garg et al. "Microstrip Antenna Design Handbook", Pozar "Microwave Engineering".

---

## 12. Unresolved questions

- Q-A1: Is REQ-001c (<= 15 deg) evaluated at broadside only? (A: 14.3 deg at 0 deg, 16.5 deg at 30 deg; B: 9.5/11 deg but no elevation.)
- Q-A2: Laminate and budget: RO4835IND LoPro 4 mil (ISK-style, lower cost) or RO3003 5 mil (premium)? Fab shortlist and prototype cost are unknown.
- Q-A3: Mounting geometry (height, tilt) and the required elevation FOV; this fixes the allowable column height and thus RX gain.
- Q-A4: Open the IWR6843ISK Altium files (BGA transition, stack-up, via dimensions, GCPW widths) and SWRU546E/ISK antenna dimensions; confirm RF port impedance and the reference plane of the 7 dBi gain.
- Q-A5: Is a 60 GHz VNA or power meter accessible (rental/university/partner)? Otherwise REQ-001a verification must be defined as simulation plus indirect measurement.
- Q-A6: IWR6843 orderables, price and stock (the RES_001 AOP data does not apply).
- Q-A7: openEMS build on this machine; run the smoke test before G3 sign-off of any antenna dimension.
- Q-A8: Re-confirm FCC 15.255 text (RES_001 Q-5 still open); antenna gain is part of the EIRP measurement.

## 13. Confidence assessment

- IWR6843 datasheet facts (rails, power, NF, TX power, package, ball map, thermal, phase shifter bit count): **high** (opened).
- PDN carry-over: **high** for electrical limits; **medium** for "same die" (not stated).
- Rogers laminate properties (Dk, tan d, thickness, 2.13 dB/in at 60 GHz for RO4835IND; RO3003 Dk/tan d): **high**; RO3003 60 GHz loss and copper roughness: **not found**.
- ISK gain/FOV/resolution numbers: **medium** (TI-hosted table via viewer, consistent with an independent FCC filing and with calculation).
- Array resolution/grating-lobe calculations: **high** (TI formula, standard array theory).
- Link budget improvement (+3 to +6.5 dB): **medium-low**: antenna gains for the custom columns are targets, feed loss is assumed, and RES_001's processing-gain and loss terms are reused unverified.
- Phased TX benefit analysis: **medium** (physics is solid; phase-shifter accuracy and firmware support not verified).
- EM tooling plan: **medium** (upstream ARM support documented; build not tested here).
- Fabrication guidance: **medium-low** (TI draft, no numeric tolerances; fab capabilities and costs unknown).
