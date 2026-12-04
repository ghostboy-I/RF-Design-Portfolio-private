# RES_004 - Parts research RQ-1 / RQ-2 (rev 0.4 candidate)

Date 2026-12-03. Agent: research-engineer. Tags: **V** = verified from a cited page seen this task; **E** = estimate; **U** = unverified.
Tool limit: PDF datasheets (Coilcraft, Bourns, Diodes, KEMET) returned compressed streams and could not be text-extracted; Coilcraft and Nexperia HTML pages gave HTTP 403. Values below come from distributor product pages or search-engine excerpts of the manufacturer tables, and are tagged. **Every row needs a human check against the manufacturer PDF before G5.**

## RQ-2 - LP87524x-Q1 OTP defaults (V, TI SNVU663A Table 3-1)
Source: TI LP87524-Q1/B/J/P EVM user guide/TRM, https://ti.com/document-viewer/lit/html/SNVU663A/GUID-17B9BDD9-6EED-4929-9E82-83005DA65DAF (fetched). Datasheet SNVSAW2B covers B/J/P: https://www.ti.com/lit/ds/symlink/lp87524j-q1.pdf. OTP_ID per SNVSAW2B OTP_REV register: 0x71 B, 0x72 J, 0x3B P (V, https://www.ti.com/document-viewer/LP87524J-Q1/datasheet/otp-rev-snvsa489489.html).

| Default | LP87524B-Q1 | LP87524J-Q1 | LP87524P-Q1 |
|---|---|---|---|
| BUCK0_VSET | 3.300 V | 3.300 V | 1.000 V |
| BUCK1_VSET | 1.200 V | 1.200 V | 1.200 V |
| BUCK2_VSET | 1.800 V | 1.000 V | 1.000 V |
| BUCK3_VSET | 2.300 V | 1.800 V | 1.800 V |

Conclusion: **no LP87524 variant offers a 1.010 V / 1.820 V default.** J and P have identical Buck2/3 (1.000/1.800 V); B is unusable (1.8/2.3 V on Buck2/3). P differs only on Buck0 (1.0 V, not the 3.3 V this design needs). Option (a) in C-4.0 is closed; J stays. Other TRMs seen (SNVU885 LP87523, SNVU798 LP875241J, SNVU766 LP87522) are different devices; the base LP87524-Q1 TRM shows Buck2/3 = 1.1 V (SNVU913, secondary, not relevant). Other TI custom OTP orderables: **U**, not found in this task; a custom OTP would need a TI request.
Orderable P/N of the J variant in the project (LP87524JRNFRQ1) not re-verified here.

## RQ-1 results

### L5 (1.0 V rail, requirement 33 nH, DCR <= 1.0 mohm, Isat >= 6 A, Irms >= 3 A) - NO exact 33 nH part found
| Candidate | L | DCR typ/max | Isat 10/20/30 % | Irms | Status | Tag |
|---|---|---|---|---|---|---|
| **Coilcraft XGL4020-400MEC** | 40 nH +/-20 % | 0.66 / **0.78 mohm** | 16.7 / 28.0 / 41.0 A | 35 / 45 A (20/40 C rise) | Coilcraft page: in stock; 4.0x4.0 mm class shielded molded; SRF 770 MHz | V (Coilcraft XGL4020 table as quoted by search excerpt; PDF https://www.coilcraft.com/pdfs/xgl4020.pdf not extractable) |
| XGL4020-111MEC | 110 nH | 1.4 / 1.7 mohm | 14 / 21 / 29 A | - | Fails DCR <= 1.0 | V (same) |
- XGL4020 range is 0.040 uH upward; **no 33 nH, no 0.15 uH**. XEL4020/XEL4030 (the project's earlier families) are "Not Available" at Digi-Key; Coilcraft/Digi-Key point to XGL (https://forum.digikey.com/t/coilcraft-xel4020-series-supplier-recommended-alternatives/21387, https://forum.digikey.com/t/coilcraft-xel4030-series-supplier-recommended-alternatives/21390). Do not use XEL.
- Vishay IHLP-2020BZ-01: only the 0.10 uH row found (3.6/3.9 mohm), fails (V, https://www.vishay.com/en/product/34253/). Bourns SRP4021HMT: 0.1 uH floor stated by the listing, so no 33 nH (E).
- **Deviation**: 40 nH vs 33 nH. CD_004 C-4.0.1 trend (27 -> 33 nH) says higher L raises 4 MHz ripple margin but also raises peaking (limit 6 dB, 33 nH = +2.7 dB at ESR 25 mohm). 40 nH is **unsimulated**; extrapolated peaking probably still < 6 dB and DC droop unchanged (DCR 0.78 < 1.0 mohm gives ~0.2 mohm extra margin) [E]. Needs a simulation-engineer re-run before adoption. Custom 33 nH would need a Coilcraft custom request (U).
- Saturation: Buck2 peak 2.22 A (C-3) vs Isat10 % 16.7 A = 13 %; at ILIM 6 A still 36 %. Pass (V on the Isat figure).

### L6 (1.8 V rail, 0.15 uH, DCR <= 5 mohm, Isat >= 2.5 A) - found
**Bourns SRP4021HMT-R15M**: 150 nH +/-20 %, DCR **3.5 mohm max**, Isat 22 A, Irms 18 A, 4.20 x 4.10 x 2.10 mm max, -40..125 C, Active, 1,989 in stock (Digi-Key Belgium listing, snapshot), datasheet https://www.bourns.com/docs/Product-Datasheets/SRP4021HMT.pdf (V Digi-Key https://www.digikey.be/en/products/detail/bourns-inc/SRP4021HMT-R15M/26485416; PDF not text-extractable; Isat definition (drop %) U). Loss 0.85^2 x 3.5 mohm = 2.5 mW. Buck3 peak ~1.16 A vs 22 A: 5 %. Pass. SPICE model: U (Bourns models not checked).
Alternates: SRP4021HMCT-R15M 3.8 mohm / 16.5 A (V, Digi-Key listing); TDK CLT32-R15 3.3 mohm / 15.4 A, 4-SMD (V listing, size U). XGL4020-111 (110 nH, 1.7 mohm) if L change acceptable.

### C33 / C27 (100 uF 6.3 V polymer, ESR <= 25 mohm; 15 mohm grade)
- **KEMET T520V107M006ATE015**: 100 uF, 6.3 V, ESR 15 mohm, 2917 (7343-20) - listing exists at Digi-Key (399-5210, lead time 21 weeks quoted, stale CAD page https://punchouttest.digikey.ca/en/products/detail/kemet/T520V107M006ATE015/1830022); third-party stock 799 (novapart). ESR 15 mohm: V (distributor listing, 100 kHz); datasheet not extracted. Availability: **marginal** (long lead).
- **KEMET T520B107M006ATE015**: same electrical, 3528-21 (B) case, ESR 15 mohm (V, RS/Elcodis/Digi-Key https://azcus.digikey.com/en/products/detail/kemet/T520B107M006ATE015/1842096). Smaller; ripple current rating not checked (U) - ripple at 4 MHz is uV level, so thermal is not a concern.
- Alternate faster to source: T520B107M006ATE025 (25 mohm max, Digi-Key https://www.digikey.ca/en/products/detail/kemet/T520B107M006ATE025/3760408) meets "<= 25 mohm" exactly (no margin vs C-4.0.1 sweep which used ESR 10/25 mohm).
- Derating 1.0 V on 6.3 V = 16 %. T520 is a KEMET family; KEMET provides SPICE/impedance data via KSIM (U, not opened).

### C52 (100 uF 6.3 V polymer, ESR 25-40 mohm)
**KEMET T520B107M006ATE040** (40 mohm @100 kHz, 3528-21): in stock 36,869 (Digi-Key CA snapshot, https://www.digikey.ca/en/products/detail/kemet/T520B107M006ATE040/818869) - the rev 0.3 part. Or ATE025 (25 mohm). ESR is a **maximum**; actual is lower, so the 25-40 mohm window may be violated on the low side. The calcs sweep used 25 and 40 mohm; ATE040 with real ESR ~30-40 [E] is the better fit. Rail 1.8 V on 6.3 V = 29 %.

### D1 (Schottky, >= 5 A, >= 20 V, VF <= 0.40 V @ 2 A, thermal data)
- **Nexperia PMEG3050EP,115** (SOD128): 30 V, 5 A, **VF max 360 mV at 5 A** (V: Nexperia SPICE header https://assets.nexperia.com/documents/spice-model/PMEG3050EP.txt and Farnell listing https://uk.farnell.com/nexperia/pmeg3050ep-115/diode-schottky-rec-5a-3a-sod-128/dp/1829197), IFSM 70 A, IR max 8 mA (V listing; at which temperature U). VF at 2 A will be < 0.36 V, so VF <= 0.40 V is met (V by inference). Rth(j-a): **not retrieved** (U). Sibling Nexperia SOD128 parts show 200/120/60 K/W for standard/ 1 cm2 / 6 cm2 mounting (PMEG6030EP, V search excerpt; PMEG2020EPA 250/130/70) so for D1 the 60 C/W target **requires about 6 cm2 cathode copper [E]**; at 120 K/W, Tj = 50 + 0.58 x 120 = 120 C [E] (< 125 C derated limit, marginal). SPICE model: **V available** (link above). Tj max 150 C (U). Pb-free, Active (U lifecycle).
- Alternate: Diodes Inc **SBR8U20SP5-13** (20 V, 8 A, PowerDI5, Tmax 150 C; VF 510 mV @ 8 A per LCSC listing; Rth(j-a) 102 or 60 C/W by test condition per datasheet excerpt) (V partial, https://diodes.com/datasheet/download/SBR8U20SP5.pdf). VF at 2 A unknown (U); likely < 0.4 V but unchecked. Oversized for 1.48 A.
- Rejected in project: PMEG3030EP (3 A). Not found/checked: a 20 V 5 A Nexperia PMEG2050x (no datasheet located).
- Reverse leakage at 5.25 V and 85 C for 30 V Schottky is modest; not an issue for a series path.

### F1 (PTC, hold >= 2.0 A at 50 C, >= 6 V, 1812)
**Bourns MF-MSMF300/6X-2** (3.0 A hold at 23 C, trip 5 A, Imax 100 A, Vmax 6 V, Ri min 10 mohm, R1 max 40 mohm; Active; 2,955 in stock DK Canada; V https://www.digikey.ca/en/products/detail/bourns-inc/MF-MSMF300-6X-2/28262674; datasheet https://www.bourns.com/pdfs/MF-MSMF.pdf; hold-current test 30 min still air; op range -40..85 C per LCSC listing V). **Hold at 50 C: not verified** (derating table unreadable). A sibling Bourns series (MF-GSMF300) derates 3.00 A -> 2.35 A at 50 C (V excerpt); MF-MSMF is probably similar, i.e. ~2.2-2.4 A [E] -> meets >= 2.0 A with ~10-20 % margin but **must be confirmed from the MF-MSMF derating table**. Resistance 10-40 mohm bounds the 0.05 ohm estimate in C-2.2 (V, R1max 40 mohm after trip; typical Ri max not retrieved). Also note P(F1) at R1 max: 1.48^2 x 0.04 = 0.09 W. MF-MSMF250 (2.5 A hold) would give only ~1.8 A at 50 C [E] - do not use. Note Ih 3 A means adapter overload to 5 A trip: adapter-rating coordination is a user decision.

### J2 (barrel jack >= 2.5 A, >= 6 V, 2.1 mm centre pin preferred)
- **CUI / Same Sky PJ-202AH** (through-hole, right angle): Digi-Key lists 5 A, 24 VDC, "2.10 mm ID, 5.50 mm OD" (V https://www.digikey.ca/en/products/detail/cui-devices/PJ-202AH/408450); another source calls the centre pin 2.0 mm (conflict, U). **Confirm pin diameter vs the adapter plug (2.1 mm) in the datasheet.**
- PJ-102AH: 5 A, 24 VDC, 2.00 mm pin, THT (V https://www.digikey.fi/en/products/detail/cui-devices/PJ-102AH/408448); a 2015 PJ-102A datasheet said 2.5 A (conflict). PJ-102BH 5 A, 2.5 mm pin (V Future Electronics). Do NOT fit a 2.0 mm / 2.5 mm pin if the adapter is 2.1 mm.
- SMT PJ-002AH-SMT is 2 A: fails (project note). Tolerance: 1.48 A worst on a 5 A jack = 30 %.
- Polarity: centre-positive assumed from J2 definition; D1 handles reversal.

### IWR6843 FCCSP (ABL0161) I2C ball names - **UNRESOLVED**
No official page retrievable (SWRS219F sections 6.2.1 / 6.3 are not in the HTML excerpts I could fetch). One search excerpt of a TI training mirror lists I2C_SCL on balls **G14, N4** and I2C_SDA on **F13, N5** (U, mirror, not confirmed in SWRS219F; a different document showed other balls, G3/V16, G1/U16, for what may be another device). N13 is not confirmed. **Action: open https://www.ti.com/lit/swrs219 section 6.2.1 (signal descriptions) and 6.3 (pin attributes) for the ABL0161 rows; do not use the balls above in the schematic.**

## Cross-check summary vs rail currents
| Part | Rail current (calcs) | Rating | Margin |
|---|---|---|---|
| L5 XGL4020-400MEC | 2.0 A DC, 2.22 A pk, 6 A ILIM | Isat 16.7 A (10 %) | 13 % at pk, 36 % at ILIM |
| L6 SRP4021HMT-R15M | 0.85 A, 1.16 A pk | Isat 22 A | 5 % |
| D1 PMEG3050EP | 1.48 A, 5.25 V | 5 A, 30 V | 30 % I, 18 % V |
| F1 MF-MSMF300/6X-2 | 1.48 A | 3.0 A @23 C (est 2.2-2.4 A @50 C) | ~60-65 % of hold |
| J2 PJ-202AH | 1.48 A | 5 A | 30 % |

## Open items
1. L5: 40 nH (XGL4020-400MEC) needs a simulation-engineer re-run, or accept a Coilcraft custom 33 nH request.
2. Human to read PDFs for: XGL4020/SRP4021HMT Isat definitions and SPICE models; MF-MSMF300 hold current at 50 C; PMEG3050EP Rth(j-a) and VF at 2 A; PJ-202AH centre pin.
3. IWR6843 I2C balls from SWRS219F.
4. C33 T520V is 21-week lead (U); use T520B107M006ATE015 if lead time matters.

Confidence: RQ-2 high (TI table fetched). L6, C52, F1 listing, D1 VF: medium-high. L5, F1 derating, D1 Rth, J2 pin, I2C balls: low until PDFs are read.
