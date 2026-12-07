# RES_009 NRESET voltage supervisor selection (rev 0.5-draft)

Context: user chose to drive U1 (IWR6843ABGABL) NRESET from a dedicated supervisor instead of U2 (LP87524J) PGOOD (C-17 option b, CD_016, SIM_008). Not simulation verified. Tags: **[V]** verified from the cited manufacturer datasheet (pages read as images this session), **[E]** estimate/calculation by me, **[U]** unverified.
Sources read: SWRS219F (local, docs/datasheets/IWR6843_datasheet.pdf), TPS3808Gxx-Q1 SBVS085J (ti.com/lit/ds/symlink/tps3808-q1.pdf), TPS38-Q1 SNVSBI8E (ti.com/lit/gpn/tps38-q1). DigiKey pages returned HTTP 403 to the fetch tool, so price and stock come from search-result snapshots of DigiKey pages (date unknown): treat as **[E]** and re-check on the live page before ordering.

## 1. Requirements the part must meet
| # | Need | Basis |
|---|---|---|
| S1 | Monitor VDD_3V3 (3.3 V +/-5 %: 3.135-3.465 V) | SWRS219F 7.4 VIOIN [V] |
| S2 | Trip threshold below 3.135 V worst case (no false reset in regulation), well above brown-out | |
| S3 | Optional 1.8 V monitor (VIN_18xx 1.71-1.9 V, VIOIN 1.8 V mode 1.71-1.89 V) | 7.4 [V] |
| S4 | Release delay >= existing 16-19 ms from EN1 (3.3 V is up at ~5 ms, last rail ~8 ms), so supervisor td worst-case minimum >= ~20 ms | C-17, schematic note 3 |
| S5 | Output compatible with NRESET: VIL(3.3 V mode) 0.65 V max, VIH 1.57 V min | 7.4 [V] |
| S6 | AEC-Q100 preferred, SOT-23/SON, DigiKey qty 1-5 | brief |
| S7 | NRESET is a non-failsafe IO (6.2 note): must not be driven high before VIOIN is present. Supervisor powered from VDD_3V3 satisfies this (output cannot exceed its own supply) | SWRS219F p.13 [V] |

## 2. IWR6843 internal supply monitoring and NERROR (SWRS219F)
- **No internal supply-monitor / brown-out detector for the 1.0/1.2/1.3/1.8 V rails is documented anywhere in the datasheet** [V, by reading 6.2, 7.4, 7.6, 7.12.1, Table 9-1 and 9.1.1]. Section 7.12.1 only says the device "expects all external voltage rails to be stable before reset is deasserted" and Figure 7-3 shows nRESET asserted at power-down (tPGDEL) before the rails fall, i.e. the external supply controls reset. The only hint is the SDK field `ioSupplyIndicator` "for setting the correct voltage monitor thresholds" (res008_fw1.md), which concerns the IO-voltage monitor, not the core rails. Conclusion: the C-17 [U] ("IWR6843 internal monitors cover 1.0/1.2/1.8 V") is **not supported**; do not rely on it.
- Table 9-1 (monitoring/diagnostics, p.67-70) is headed "for Functional Safety-Compliant devices"; it lists memory BIST/ECC, clocks, watchdogs, temperature and TX power monitors, synthesizer monitor, ball-break, loopbacks, ESM/NERROR. **No supply-voltage monitor entry.** U1 is ABG (part number table lists AQ/AB families; I did not confirm which are the functional-safety variants), so Table 9-1 may not even apply.
- NERROR_OUT (N6): "Open drain fail safe output ... indicates some severe criticality fault has happened. Recovery would be through reset." Fed by the ESM (9.1.1, Fig 9-1), which aggregates internal diagnostics only, none of which is a supply fault. It will not report a lost 1.0/1.2/1.8 V rail [V by absence; U if firmware adds checks].
- NERROR_IN (N7): "Failsafe input ... Nerror output from any other device can be concentrated in the error signaling monitor module inside the error signaling monitor module; appropriate action can be taken by Firmware." NERROR_IN, NERROR_OUT and WARM_RESET are the only fail-safe IOs (p.13). So NERROR_IN can take an external PMIC fault flag, but the action is firmware-defined, not a hardware reset. Note PGOOD would pulse low 10-13 ms at every burst onset (SIM_007 F-1), so wiring raw PGOOD to NERROR_IN would log a fault each frame unless firmware ignores it (same class as the rejected FW-2 dependency).
- Net effect: with a 3.3 V-only supervisor, a sustained loss of 1.0/1.2/1.8 V has **no hardware reset path** (only an optional PGOOD GPIO/NERROR_IN status for firmware). Candidate A below restores a hardware path.

## 3. Candidates

### Candidate A (recommended): TI TPS38A010122DSKRQ1 (TPS38-Q1, dual channel)
| Item | Value |
|---|---|
| Manufacturer / MPN | Texas Instruments TPS38A010122DSKRQ1 (decoded per Fig 5-1: topology A = CH1 UV open-drain active-low, CH2 UV open-drain active-low; thresholds 0.8 V / 0.8 V (adjustable by divider; TI recommends the 0.8 V version for adjustable use); hysteresis 2 % / 2 %; WSON; Q1) [V] |
| Datasheet | https://www.ti.com/lit/gpn/tps38-q1 (SNVSBI8E, Aug 2023) [V] |
| DigiKey | https://www.digikey.com/en/products/detail/texas-instruments/TPS38A010122DSKRQ1/16582366 ; snapshot: $3.78 @1, $2.848 @10, 867 in stock (other snapshots 1.3k-2.7k; one 18-26 week lead time note) **[E]** |
| Qualification / temp | AEC-Q100 grade 1, -40 to +125 C ambient [V p.1]; TJ -40 to 125 C [V 7.3] |
| Package | DSK 10-pin WSON 2.5 x 2.5 mm, wettable flanks, non-conductive centre pad (NC) [V]. (DYY 14-pin SOT-23 exists, 4.1 x 1.9 mm, but the 0.8 V variant stocked at DigiKey is DSK.) |
| Supply | VDD 2.7-65 V [V]; IDD 1 uA typ, 2.6 uA max [V]; UVLO 2.7 V (reset asserted below); VPOR 1.4 V max (output defined/low above 1.4 V) [V] |
| Outputs | Both open-drain active-low, VOL <= 300 mV at 5 mA [V]; leakage 300 nA max [V]. External pull-up required (existing R20 10 k to 3.3 V). Wire-AND the two RESET pins onto NRESET (TPS38 7.5/8.3.3.1: "can be connected as wired-AND") [V] |
| NRESET compatibility | VOL 0.3 V max << 0.65 V VIL; pull-up 3.3 V >> 1.57 V VIH [V] |
| Thresholds | VITN 0.800 V, 792-808 mV (+/-1 %) over -40..125 C [V]; hysteresis 2 % (accuracy +/-1.5 % of that) [V]; SENSE input current 100 nA max at 0.8 V [V] |

Pin-out DSK 10-pin WSON (Fig 6-1, Table 6-1) [V]: 1 VDD, 2 SENSE1, 3 SENSE2, 4 RESET1, 5 RESET2, 6 CTR1/MR, 7 CTS1, 8 CTS2, 9 CTR2/MR, 10 GND, PAD NC (leave floating; can be grounded).

Delay and filter elements [V equations, E values]:
- Reset delay: tCTR(typ) = -ln(0.28) x RCTR(typ) x C + t(no cap) with RCTR 877/1000/1147 kohm (7.5), min uses -ln(0.31) x 877 k, max uses -ln(0.25) x 1147 k (8.3.4.1). Datasheet example: 10 nF -> 12.8 ms. Recommended maximum C 10 uF.
- Proposed: **CTR1 = CTR2 = 33 nF** (X7R, >= 10 V, 0402/0603). Typ 1.273 x 1000 x 0.033 = **42 ms**. Worst-case min with C -10 % tolerance and -15 % DC-bias derating (25.2 nF): 1.171 x 877 x 0.0252 = **25.9 ms**; max 1.386 x 1147 x 0.0363 = 57.7 ms **[E]**. Meets S4 with margin (>= 20 ms). Release is from the later of the two channels' re-entry, so total from EN1 about 5-8 ms + 26-58 ms; plus Fig 7-3 QSPI read starts 8 ms after NRESET release (boot ready at about 40-75 ms from EN1; I found no startup-time REQ in requirements/ [no grep match], so no conflict found).
- Sense (glitch) delay: tCTS(typ) = -ln(0.28) x RCTS(100 k, 88-122 k) x C. No cap: 34 us typ / 90 us max detect time (2.7-36 V thresholds, 20 % overdrive) [V 7.6]. For the 3.3 V channel add **CTS1 = 10 nF** (typ 1.27 ms; min 1.171 x 88 k x 9 nF = 0.93 ms **[E]**) so burst droops shorter than ~1 ms are ignored. CTS2 left open unless the PGOOD variant below is used.

Divider values (SENSE = 0.800 V at trip; R2 = 100 k to GND) **[E]**:
| Rail | R1 (top) | Trip (nominal) | Worst-case trip (+/-1.5 % ref, +/-1 % R) | Release (+2 % of 0.8 V on SENSE) | Check vs spec |
|---|---|---|---|---|---|
| VDD_3V3 -> SENSE1 | 274 k 1 % | 2.99 V | about 2.90-3.08 V | about 3.05 V nominal, about 3.15 V worst case (see note) | trip max 3.08 V < 3.135 V OK; release marginal |
| VDD_1V8 -> SENSE2 | 102 k 1 % | 1.616 V | about 1.57-1.66 V | about 1.69 V max | trip max 1.66 V < 1.71 V OK |
Note on release: hysteresis is 2 % of the SENSE threshold (16 mV on SENSE = 60 mV on 3.3 V rail, 32 mV on 1.8 V rail); worst-case release on 3.3 V is about 3.08 + 0.06 +/- tolerance = about 3.15 V, slightly above 3.135 V, so a rail sitting exactly at the -5 % limit might not release. Fix by a smaller R1 (e.g. 270 k, trip about 2.96 V) if the rail's accuracy is marginal; tolerance recalculation required in circuit design. Divider current 3.3/374 k = 8.8 uA.

Manual reset (SW1): CTRx/MR pin: logic low (VIL max 1.3 V) asserts RESETx; leave floating or capacitor only; **never drive high** (8.3.6) [V]. SW1 can stay on NRESET (open-drain wire-AND, C70 100 nF debounces; release is then immediate) or go to CTR1/MR with an open-collector style pull-down only (SW1 to GND works since it only pulls low): then the full programmed delay applies after release. Recommended: keep SW1 on NRESET as today (no net change), because grounding CTR1/MR discharges the 33 nF through the switch. SPICE: TI model for TPS38-Q1 **not verified** [U]; behavioural model is easy from the equations above.

Why A: both thresholds cover VDD_3V3 and VDD_1V8; separate programmable reset delay and sense deglitch per channel; MR; AEC-Q100 grade 1; one small part. Costs: ~$3.8, four divider resistors + 3 caps, 2.5 mm WSON (hand rework harder), single-source (TI), lead-time warning in one snapshot.

### Candidate B: TI TPS3808G33QDBVRQ1 (+ optional TPS3808G18QDBVRQ1)
| Item | Value |
|---|---|
| Manufacturer / MPN | Texas Instruments TPS3808G33QDBVRQ1 (3.3 V monitor); TPS3808G18QDBVRQ1 (1.8 V monitor, optional second device) |
| Datasheet | https://www.ti.com/lit/ds/symlink/tps3808-q1.pdf (SBVS085J, Jun 2017) [V] |
| DigiKey | G33: https://www.digikey.com/en/products/detail/texas-instruments/TPS3808G33QDBVRQ1/1698975 snapshot $2.08 @1, 5,545 in stock **[E]**. G18: https://www.digikey.com/en/products/detail/TPS3808G18QDBVRQ1/296-24272-1-ND/2038591 snapshot $2.33 @1, $1.73 @10, 3,421 in stock **[E]**. |
| Qual / temp | Q1, TJ -40 to +125 C [V p.1]; ESD HBM 2 kV, CDM 500 V [V 7.2] |
| Package | DBV SOT-23-6 (2.9 x 1.6 mm); WSON only for the G01 [V] |
| Supply | VDD 1.8-6.5 V; IDD 2.4 uA typ, 5 uA max [V] |
| Output | open-drain RESET, VOL 0.4 V max at 1 mA (0.3 V at 0.4 mA), leakage 300 nA; pull-up 10 k-1 M required (R20 = 10 k is in range) [V] |
| Threshold | G33 VIT 3.07 V typ, accuracy +/-0.5 % typ, +/-1.25 % (-40..85 C) / +/-1.5 % (full range) -> 3.024-3.116 V worst case; hysteresis 1 % typ (2 % max) [V]. Worst-case max trip 3.116 V is only 19 mV below 3.135 V (tight) [E]. G18: 1.67 V -> 1.645-1.695 V, 15 mV below 1.71 V (tight) [E]. |
| Sense glitch immunity | "Maximum transient duration" 20 us at 5 % overdrive (Fig 9: about 10 us at 5 %, 6 us at 10 %, 2 us at 50 %) [V]; 1-10 nF on SENSE recommended |

Pin-out DBV SOT-23-6 (Section 6) [V]: 1 RESET, 2 GND, 3 MR, 4 CT, 5 SENSE, 6 VDD.
- Delay: delay(s) = CT(nF)/175 + 0.5 ms; CT >= 100 pF; open = 20 ms (12-28 ms), CT to VDD via 40-200 k = 300 ms (180-420 ms) [V]. Table 7.6 tolerance about +/-40 % on CT-set values (0.75/1.25/1.75 ms at 100 pF; 0.7/1.2/1.7 s at 180 nF). The equation and the table disagree by about 16 % (equation gives 1.03 s at 180 nF vs table nominal 1.2 s), so size on the low side.
- Proposed: **CT = 6.8 nF C0G (5 %)** (low-leakage per datasheet advice, no DC-bias loss): equation typ 39.4 ms; worst case min 0.58 x (6.46/175 + 0.5 ms) = **21.7 ms**, max about 59 ms **[E]**. Plain "CT open" (20 ms nominal, 12 ms min) does **not** meet S4 worst case.
- 1.8 V option (two devices, TI Fig 11 "using MR to monitor multiple system voltages"): G18 RESET -> G33 MR; G18 CT = 100 pF-1 nF (about 1.3-6 ms) so total release = later rail + short delay + G33 delay. G33's td starts only after MR and SENSE are both high [V Fig 1]. Adds one SOT-23, 1 cap, ~+$2.3, no 1.8 V deglitch beyond the 20 us SENSE immunity.
- **MR** (G33 pin 3): 90 k internal pull-up to VDD; VIL <= 0.3 VDD (0.99 V), VIH >= 0.7 VDD; asserts RESET in tpHL 150 ns [V]; **minimum MR pulse 1 ns ("Maximum transient duration MR 0.001 us")**: effectively unfiltered. SW1 can go to MR (reset then held for the whole td after release, built-in debounce) or stay on NRESET.
- SPICE: not verified [U] (TI publishes PSpice-for-TI models for many supervisors; I did not confirm one for TPS3808-Q1).

Why B: cheapest, SOT-23 (hand-solderable), AEC-Q100, well documented, 3.3 V monitor is all the user strictly asked for. Costs: no 1.8 V monitor unless a second device is added; no sense-delay filter; thresholds 15-19 mV from the rail limits (worst case); delay tolerance wide.

## 4. Comparison
| Criterion | A: TPS38A010122DSKRQ1 | B: TPS3808G33QDBVRQ1 (+G18) |
|---|---|---|
| Rails monitored | 3.3 V + 1.8 V in one IC | 3.3 V; 1.8 V needs 2nd IC |
| Threshold margin to spec edge (worst case) | 3.3 V: 55 mV below; 1.8 V: 50 mV below (adjustable, R tolerance included) | 19 mV / 15 mV (fixed) |
| Delay at CT chosen (worst-case min) | 33 nF: 25.9 ms | 6.8 nF C0G: 21.7 ms |
| Sense deglitch | CTS cap, programmable (about 1.3 ms with 10 nF) | 20 us max transient only |
| MR | CTR/MR pin, cap shared with delay; do not drive high | dedicated MR, 90 k pull-up |
| Package / BOM adds | WSON 2.5 x 2.5; 4 R + 3 C | SOT-23-6; 1 C (+ 2nd IC for 1.8 V) |
| Cost snapshot (qty 1) | $3.78 | $2.08 (+$2.33 for 1.8 V) |
| AEC-Q100 | grade 1 | Q1 (grade 1 range) |

## 5. Wire-OR of PMIC PGOOD into the supervisor MR input: answer
**Not safe in either candidate; do not do it.**
- TPS3808 MR: no filtering. Minimum MR pulse 1 ns, tpHL 150 ns [V 7.6]. A 50 us (or even a 5 us) PGOOD pulse would assert RESET. Worse, after the real dip PGOOD itself stays low 10-13 ms (SIM_007), so NRESET would be held low 10-13 ms **plus** the full td (about 20-60 ms), i.e. the burst-onset reset problem returns, only longer.
- TPS38A CTRx/MR: logic-low threshold 1.3 V max with no specified MR filter or minimum pulse width [V 7.5; U for any internal filtering]. Pulling it low (PGOOD open-drain) discharges the reset-delay capacitor immediately, asserting RESETx; no deglitch applies to MR (CTS acts only on the SENSE comparator). Same outcome.
- What works instead (TPS38 only): feed PGOOD into the unused **SENSE** input with a sense delay longer than PGOOD's post-dip low time. I.e. use CH2 for PGOOD instead of the 1.8 V rail: PGOOD directly on SENSE2 (high 3.3 V, PGOOD low must be below 0.792 V; LP87524J PGOOD VOL not checked [U], SNVSAW2B), CTS2 = **180 nF** (X7R): typ 1.273 x 100 k x 0.18 uF = 22.9 ms; min 1.171 x 88 k x 0.1458 uF (-10 %, -10 % bias) = **15 ms** vs the 13 ms (+0.05 ms dip) worst-case PGOOD low time [E]. Only a 2 ms margin, so use CTS2 = 220 nF (min about 18 ms) or raise PGOOD_SET_DELAY... Real sustained faults (PGOOD low > 20-30 ms) then reset U1; dips are ignored. Cost: real-fault reaction delayed to about 18-40 ms, 1.8 V direct monitoring lost (the 1.8 V rail is still covered by PGOOD via Buck3), and the sense capacitor must discharge fully between bursts (datasheet: fault events more than 10 % of delay apart, 8.3.5.1), so the frame/burst period must exceed 13 ms + about 2-3 ms [U: frame period vs this limit not checked]. If bursts recur faster than about 15 ms PGOOD would never recover (that already breaks PG-1) and this path would trip, which is then arguably correct. Not simulated; add to SIM backlog before adoption. The PGOOD pull-up (to 3.3 V, 10 k) must move to its own net since R20 stays on NRESET.
- With Candidate B the equivalent is to take PGOOD to a U1 GPIO (or NERROR_IN) and let firmware debounce it: status only, no hardware reset.

## 6. Other devices screened (not selected)
- TPS3840-Q1 / TLV840-Q1 (single channel, MR, CT; low-power): single rail, similar to B, not checked in detail.
- TPS3836-Q1: fixed 10 ms/200 ms delay options, not capacitor-set; 10 ms fails S4.
- TPS3779-Q1, TPS3806I33-Q1: 0 ms or no MR/delay; fail S4/S5 as described by search listings [U, not opened].
- ADM6305/6306 (ADI) dual 5-pin SOT-23: datasheet fetch failed; no AEC-Q100 evidence; not evaluated.
- TPS386000-Q1 (quad): larger/more expensive, not needed.

## 7. Recommendation
Candidate A (TPS38A010122DSKRQ1, 33 nF CTR1/CTR2, 10 nF CTS1, dividers 274 k/100 k and 102 k/100 k) if the 1.8 V rail monitor and the sense deglitch are wanted; Candidate B (TPS3808G33QDBVRQ1, 6.8 nF C0G) if a minimal, hand-solderable, cheaper 3.3 V-only solution is preferred. Both need a G5 net change: remove U2 PGOOD (pin 16) from NRESET, create a PMIC_PGOOD net (own 10 k pull-up, optional GPIO), keep R20/C70/SW1/J4.5/TP9 on NRESET. Circuit-designer must recalculate thresholds/delay (C-17 update) and SIM must model the supervisor (behavioural) before G4.

## 8. Risks and open questions
1. Price and stock are search snapshots, not live (DigiKey fetch blocked); US stock for A in one snapshot is 867.
2. TPS38-Q1 DSK is a 2.5 mm WSON: assembly/inspection; variant availability is 0.8 V only at DigiKey (other thresholds "contact TI").
3. Delay caps: tolerances are wide (about +/-40 % for B, narrower for A); worst-case min values above are estimates.
4. Candidate B thresholds sit only 15-19 mV below the lower spec limits (worst case); a rail sitting at -5 % could chatter near the trip (hysteresis 1 %).
5. Loss of hardware reset on 1.0/1.2 V rail faults under the 3.3 V-only supervisor: no internal monitor documented (section 2).
6. LP87524J PGOOD VOL, PGOOD_SET_DELAY options and frame period not re-checked here.
7. SPICE models for both parts not located.
8. Whether U1's variant (ABG) is a functional-safety variant was not determined.

Confidence: high on pin-outs, equations and electrical limits (read from the datasheets); medium on delay worst-case numbers (my arithmetic, cap tolerance assumptions); low on price/stock (snapshots).
