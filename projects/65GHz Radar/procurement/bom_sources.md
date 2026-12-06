# BOM sources (RES_005 + RES_006, rev 0.4, checked 2026-12-06)

## Method and limits
- Input: `circuit_design/component_selection.csv` (rev 0.4), grouped by identical MPN (52 lines in `bom_costed.csv`).
- DigiKey product pages were read through the WebFetch tool via the **digikey.com.mx** (USD) host, because digikey.com returned HTTP 403 and digikey.ca returned CAD. Prices are the USD values shown there. The URLs in the CSV use the digikey.com host with the same product ID, so pricing/stock on the US site may differ slightly. Re-check on the live US page before ordering.
- Where DigiKey showed no product ID, the CSV URL is a DigiKey keyword search URL (not a direct page).
- **Mouser, TI store, Coilcraft and Arrow/Newark pages could not be read** (timeouts or 403). No Mouser price is recorded as confirmed anywhere. Aggregator numbers (findchips/octopart/search snippets) are quoted in Notes only and marked unverified.
- "Price at qty 5-board build" uses the DigiKey cut-tape price break at or below qty_per_board x 5. Digi-Reel items add a 7.00 USD reeling fee (only R90/R91 is priced from Digi-Reel); fees and shipping are excluded.
- Stock figures are DigiKey page values at the time of the fetch.

## Distributor pages used (DigiKey, fetched as .mx USD)
| Lines | Part | Page |
|---|---|---|
| 1 | IWR6843ABGABL | https://www.digikey.com/en/products/detail/texas-instruments/IWR6843ABGABL/13427838 |
| 2 | LP87524JRNFRQ1 | https://www.digikey.com/en/products/detail/texas-instruments/LP87524JRNFRQ1/8322735 |
| 3 | MX25R1635FZUIL0 | https://www.digikey.com/en/products/detail/macronix/MX25R1635FZUIL0/8416960 (price read from keyword result page, same part) |
| 4 | CP2105-F01-GMR | https://www.digikey.com/en/products/result?keywords=CP2105-F01-GMR |
| 6 | USB4105-GF-A | https://www.digikey.com/en/products/detail/gct/USB4105-GF-A/11198441 |
| 7 | PJ-202AH | https://www.digikey.com/en/products/detail/cui-devices/PJ-202AH/408450 |
| 8-11 | Samtec TSW / SNT | .../samtec-inc/TSW-103-07-G-D/1101274, TSW-105-07-G-D/1101272, TSW-104-07-G-S/1101323, SNT-100-BK-G/1756763 |
| 12 | PMEG3050EP,115 | https://www.digikey.com/en/products/detail/nexperia-usa-inc/PMEG3050EP-115/2228695 |
| 13 | SMF5.0A | https://www.digikey.com/en/products/detail/littelfuse-inc/SMF5-0A/3429605 |
| 23 | GCM31CR71A226KE02L | https://www.digikey.com/en/products/detail/murata-electronics/GCM31CR71A226KE02L/6606068 |
| 24 | GCM21BR71A106KE22L | https://www.digikey.com/en/products/detail/murata-electronics/GCM21BR71A106KE22L/4903980 |
| 26 | T520V107M006ATE015 | https://www.digikey.com/en/products/detail/kemet/T520V107M006ATE015/1829932 |
| 27 | T520B107M006ATE040 | https://www.digikey.com/en/products/detail/kemet/T520B107M006ATE040/818869 |
| 28-30 | WSL1206 15/10/33 mohm | .../vishay-dale/WSL1206R0150FEA/712487, R0100FEA/712486, R0330FEA/712492 |
| 44 | RC0402FR-0733RL | https://www.digikey.com/en/products/detail/yageo/RC0402FR-0733RL/726593 |
| 46 | PTS810SJM250SMTR LFS | https://www.digikey.com/en/products/detail/c-k/PTS810SJM250SMTR-LFS/4176610 |
| 47 | Keystone 5015 | https://www.digikey.com/en/products/detail/keystone-electronics/5015/278885 |
| 50 | ED-CAB-USBC | https://www.digikey.com/en/products/detail/edatec/ED-CAB-USBC/26866028 |
| others | keyword result pages (stock/PN/price breaks read from them) | `https://www.digikey.com/en/products/result?keywords=<MPN>` as in the CSV |

## Non-component estimates
- PCB fab (line 48): https://dev.to/abc_8b09c7009ee0029b85665/rogers-4350b-pcb-pricing-in-2026-cost-breakdown-hybrid-savings-and-order-economics-26d2 (blog, hybrid 4-layer 100x100 mm 5 pcs 120-250 USD; US/EU 2-3x). Capability pages: https://jlcpcb.com/pcb-fabrication/high-frequency-pcb (RO4350B only listed, from 47 USD for HF boards, hybrid and RO4835 not confirmed), https://www.nextpcb.com/pcb-type/rogers-pcbs (single Rogers core + FR-4 supported; RO4835 not listed), https://pcbway.com/why.html (instant quote tool only, no public RO4835 price). No quote requested (needs Gerbers/account).
- Stencil (line 49): https://jlcpcb.com/pcb-stencil and https://jlcpcb.com/resources/small-stencil (framed from 10.15 USD, frameless from 3 USD for <=100x100 mm).
- USB cable (line 50): DigiKey ED-CAB-USBC, page above.

## Not purchased (PCB-defined)
ANT_RX1-RX4, ANT_TX1-TX3 and CPN1-CPN3 are copper on the RO4835IND LoPro layer. The laminate itself is covered by PCB line 48 (stack-up per `schematic_design.md` section 5: 6 layers, L1 RO4835IND LoPro 0.102 mm core, L2 GND, FR-4 L3-L6, immersion silver, filled/capped microvias).

## RES_006 update (2026-12-06, same session date)
Sources added (DigiKey .mx host, USD): GRM188R61A475KAAJD https://www.digikey.com/en/products/detail/murata-electronics/GRM188R61A475KAAJD/6606002 ; C2012X7S0J226M125AC .../tdk/C2012X7S0J226M125AC/3661668 ; GCM21BR71A106KE22L .../murata-electronics/GCM21BR71A106KE22L/4903980 ; NDK CS14527-40M https://www.digikey.com/en/products/detail/ndk-nihon-dempa-kogyo-co-ltd/CS14527-40M/1128839 ; IHLP1616ABERR47M11 .../vishay-dale/IHLP1616ABERR47M11/1680095 ; IHLP1616ABERR47MA1 .../vishay-dale/IHLP1616ABERR47MA1/15913340 ; others by keyword result page (GRM185R61C475KE11D, GRM21BZ70J226ME44L, GRM155Z71A105KE01D, C0603C472KARACAUTO, C1005X7S1A105K050BC, CC0603KRX5R7BB475). NDK spec: https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/5736/STD-CSR-1.pdf (read directly: 40.000 MHz, Rr 50 ohm max, CL 8 pF, drive 200 uW max, -10..+75 C).
- MPN checks of CD_010 codes: GRM188R61C475KAAJD exists but NRND/discontinued; C1005X7R1A105K050BB, C1608X7R2E472K080AA, C2012X7R0J226M125AC do not exist (DK no result; only X5R/X7S/100 V siblings); GCM31CR71A226KE02L and GCM21BR71A106KE22L exist and are Active.
- DC-bias: **not obtained.** Murata SimSurfing / pim.murata.com render curves with scripts (page returned empty), datasheets.com returned 403, TDK tools not reachable, and no distributor text carries the curve. The >= 3.0 uF at 1.8 V (C90/C91), the 1.2 V comparison and the 22 uF 0805 at 1.0/1.8 V checks remain open and need a human SimSurfing look-up (inputs: GRM185R61C475KE11D; GRM21BZ70J226ME44).
- Small-qty routes: Mouser (IWR6843, IHLP, LP87524J), TI store, Arrow and Newark timed out or returned 403 again; no price is recorded for them. Web search only repeats the earlier aggregator figures (Mouser IWR6843ABGABL about 39.62 USD qty 1, 358 stock, or 48.19 with 62 stock - snapshots disagree, unverified).
- LP87524JRNFRQ1: DigiKey cut tape stays the only confirmed route (5.84 at qty 1 per RES_005 fetch; search snippets of other DK regional sites show about 5.28 - different date/region).

## Issues found during pricing
1. **Obsolete / NRND:** GRM188R60J475KE19D, GRM188R61A475KE15D (obsolete); GRM188R61C475KAAJD (NRND); GRM155R61A105KE15D (obsolete).
2. **MPN not found at DigiKey:** C1005X7R1A105K050BB, C1608X7R2E472K080AA, C2012X7R0J226M125AC, C0603C472KARACTU. Y1 resolved: NX3225SA-40.000M-STD-CSR-1 is correctly CS14527-40M.
3. **Not orderable in small quantity / not at DigiKey:** IWR6843ABGABL (tray min 176 at DK), IHLP1616ABERR47M1A (TR 4000 only; M11/MA1 variants have cut tape), XGL4020-400MEC (Coilcraft direct).
4. **Long lead / zero stock at DigiKey on 2026-12-06 (RES_005 list, plus RES_006 additions):** GRM155Z71A105KE01D (0 stock), C2012X7S0J226M125AC (36 wk), C1005X7S1A105K050BC (32 wk), CC0603KRX5R7BB475 (64 wk); LP87524JRNFRQ1 (26 wk, 3000 due 12-21), DFE252012PD-R47M=P2 (21 wk), GCM31CR71A226KE02L (21 wk, due 2027-05), T520B107M006ATE040 (34 wk, due 2027-04), T520V107M006ATE015 (39 wk, only 1646 in stock), SMF5.0A (20 wk), SNT-100-BK-G, GRM155R70J105KA12D and GRM155R71C104KA88D (due 12-09), RC0402JR-070RL (due 12-22), CP2105 (52 wk).
