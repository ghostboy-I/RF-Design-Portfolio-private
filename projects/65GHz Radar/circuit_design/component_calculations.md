# Component Calculations - 65GHz Radar

Revision **0.3** | Task CD_002 | circuit-designer | 2026-12-03. Hand and closed-form calculations (Python 3 / numpy / scipy on this machine). **Not simulation verified.** Written fresh; CD_001 values were re-derived, not copied.
Tags: [V] verified in a primary source opened in this task; [S] secondary; [E] estimate/calculation; [U] unverified.
Derating per `config/engineering_standards.md`: resistors <= 50 % power; capacitors <= 80 % V (ceramics <= 50 % where capacitance matters); semiconductors <= 80 % V and I; Tj,calc <= Tj,abs - 25 C.

Sources: **SWRS219F** IWR6843 datasheet (Apr 2025) [opened]; **SNVSAW2B** LP87524B/J/P-Q1 (Dec 2018) [opened]; Rogers RO4835IND LoPro data (Dk 3.48 at 60 GHz, 2.13 dB/in at 60 GHz, 4 mil +/-0.7 mil) [V via RES_002]; RES_001/RES_002 for chirp and link-budget inputs.

---

## C-1 Rail requirements vs PMIC capability

| Rail | Window [V SWRS219F 7.4] | Max current [V Table 7-3] | Buck rating [V SNVSAW2B] | I ratio | <= 80 % derating? |
|---|---|---|---|---|---|
| VDD_1V2 (VDDIN, VIN_SRAM, VNWA) | 1.14-1.32 V | 1000 mA | Buck1 1.5 A | 67 % | yes |
| VDD_1V0_RF (bypass mode) | 0.95-1.05 V | 2000 mA (2 TX simultaneous); 2500 mA only for 3 TX simultaneous (not used: TDM) | Buck2 4 A | 50 % | yes |
| VDD_1V8 group | 1.71-1.90 V | 850 mA | Buck3 2.5 A | 34 % | yes |
| VDD_3V3 (VIOIN + flash + CP2105 VIO + LEDs) | 3.135-3.465 V | 50 mA + 25 mA [E] | Buck0 1.5 A | 5 % | yes |

PMIC input range 2.8-5.5 V [V]; VIN_5V worst case 4.75 V (USB min) - 0.45 V (D1) - 0.1 V (F1) = **4.2 V min**, 5.25 V max - 0.3 V = 4.95 V max at load (5.25 V at no load). Inside 2.8-5.5 V. Headroom VIN - VOUT >= 0.5 V [V] for 3.3 V: 4.2 - 3.3 = 0.9 V, OK.

## C-2 Input power (REQ-015)

P_load = 1.75 W (U1, Table 7-4, 48 % duty, 2 TX, LDO bypass; the worst listed figure, TDM 1 TX is 1.62 W) [V] + 3.3 V aux 0.075 A x 3.3 V = 0.25 W + CP2105 ~0.1 W [E] = **2.10 W**.
Efficiency eta = 0.80-0.85 [E: efficiency curves at 5 V not extracted].
P_in = 2.10 / 0.85 = 2.47 W -> **I_in = 0.49 A at 5 V**; at eta 0.80: 2.62 W, 0.52 A.
PMIC loss = P_in - P_out = 0.37-0.52 W. Tj(U2) = 50 + 0.52 x 34.6 (RthetaJA, RNF [V]) = **68 C**; limit 150 - 25 = 125 C [U: abs max Tj not extracted, operating range to 140 C per EC conditions [V]]. Margin > 55 C.
USB 2.0 default 500 mA is exceeded -> require a >= 1 A adapter (CD-Q4).

## C-3 Buck ripple and inductor stress (input to the behavioural model)

Formulas: D = Vo/Vin; dI_L = Vo(1 - D)/(L fsw); dV_C = dI_L/(8 fsw C_eff).
Inputs: fsw = 4 MHz (3.6-4.4 MHz) [V]; L = 0.47 uH [V Table 53]; Vin = 5.25 V (worst ripple).

| Rail | D | dI_L pp | dV_C pp (C_eff) |
|---|---|---|---|
| 1.0 V | 0.19 | 0.431 A | 0.67 mV (20 uF) |
| 1.2 V | 0.23 | 0.492 A | 0.81 mV (19 uF) |
| 1.8 V | 0.34 | 0.629 A | 1.09 mV (18 uF) |
| 3.3 V | 0.63 | 0.652 A | 1.70 mV (12 uF) |

Datasheet ripple: 4 mVpp typ (PWM, ESR < 2 mohm, L = 0.47 uH, Vin 3.7 V, Vout 1 V) [V]. This is much larger than the capacitive term, i.e. it is dominated by ESL/switching spikes. **Conservative source used for the RF rails**: 4 mVpp scaled by dI_L(5.25 V)/dI_L(3.7 V): 1.0 V: 4.44 mVpp; 1.8 V: 6.48 mVpp. Treating it as a triangle, the fundamental is V1,rms = (8/pi^2)(Vpp/2)/sqrt(2): **1272 uVrms (1.0 V), 1858 uVrms (1.8 V)** at fsw. This over-states the 4 MHz tone (spikes put energy in high harmonics), so it is a worst-case bound.

Inductor peak: I_pk = I_out + dI/2. Buck2: 2.0 + 0.22 = 2.22 A vs IHLP1616AB-1A Isat 6 A typ [V TI table] -> 37 %. Buck3: 0.85 + 0.31 = 1.16 A -> 19 %. Buck0/1 (DFE252012PD Isat 5.2 A): 1.25 A -> 24 %. All <= 80 % in normal operation.
At current limit (fault), ILIM_FWD max Buck2 = 6.0 A [V] equals the IHLP typical Isat: **no margin at current limit** (TI's own table lists it, so accepted, flagged as minor L-1). DCR 21 mohm max: P = 2.0^2 x 0.021 = 84 mW.

## C-4 RF rail filters (PDN-1) and the 1.0 V DC budget

Limits [V SWRS219F Table 7-2]: 1.0 V bypass: 7/5/3/2/11/13/22 uVrms at 137.5 k/275 k/550 k/1.1 M/2.2 M/4.4 M/6.6 MHz. 1.8 V: 83/21/11/6/13/19/29.
At fsw 3.6-4.4 MHz the limit is taken as the **lower neighbour**: 11 uVrms (1.0 V) and 13 uVrms (1.8 V).
Required attenuation: 1.0 V: 20 log(1272/11) = **41.3 dB**; 1.8 V: 20 log(1858/13) = **43.1 dB**.
Buck2/Buck3 are forced PWM (FPWM = 1 default [V]) and spread spectrum is off [V], so no PFM tones below fsw. The 137.5 kHz-2.2 MHz entries then only see load-induced (chirp) and coupled noise.

Network (component models in the attenuation calculation; ESR/ESL are [E]):
- 1.0 V: FB1 modelled as 100 nH + 6 mohm (low-frequency bead model [U]); 3 x 22 uF 0805 (18 uF effective at 1 V, 3 mohm, 0.5 nH); 4 x 1 uF (0.8 uF, 0.25 nH); 4 x 100 nF; C33 100 uF polymer, ESR 40 mohm, ESL 1.5 nH.
- 1.8 V: FB2 100 nH + 25 mohm; 2 x 22 uF (16 uF eff.); 6 x 1 uF; 6 x 100 nF; C52 100 uF/40 mohm.
- Z0 (1.0 V) = sqrt(100 nH / ~70 uF) = 38 mohm, so ESR 40 mohm of C33 is near-optimal damping (R ~ Z0, Cd/C ~ 1.4).

Results (H = V_pin/V_buck, numpy sweep):

| Quantity | 1.0 V | 1.8 V |
|---|---|---|
| Resonance peaking | +4.0 dB at 41 kHz | 0 dB (well damped) |
| H at 137.5 kHz | -13.0 dB | -10.9 dB |
| H at 1.1 MHz | -52.0 dB | -47.7 dB |
| H at 3.6 / 4.0 / 4.4 MHz | -55.6 / -54.6 / -53.6 dB | -50.6 / -49.0 / -47.8 dB |
| Worst pin ripple at fsw (conservative source) | **2.1 uVrms vs 11 -> 14.3 dB margin** | **5.5 uVrms vs 13 -> 7.5 dB margin** |
| Peak |Z_out| seen by U1 (buck modelled as 3 mohm) | 41 mohm | 32 mohm |

Alternative inside the 100 uF/phase limit (no 100 uF polymer, R-C ceramic damping): best case about -40 dB at 4 MHz with +5 dB peaking, i.e. ~-1 dB short of the 41.3 dB need on the conservative source. Chosen: polymer-damped design, recorded as **deviation PDN-3** (capacitance behind the bead exceeds the SNVSAW2B 100 uF total; needs loop/soft-start check).
The 1.8 V margin (7.5 dB) relies on the conservative ripple bound; real margin is set by layout (magnetic coupling of L3/L4 into the filter, ground return), which the closed form cannot predict. Simulation target is in simulation_handoff.md.

**Load-step droop (estimate):** chirp current waveform is not in the datasheet [U]. With an assumed 1.4 A step on the 1.0 V rail and |Z|max 41 mohm, worst droop ~57 mV, more than the 12 mV DC margin below. Real droop depends on the step edge rate; the 1 us-edge datasheet figure for the bare buck is +/-40 mV for 0.1 -> 2 A [V]. **This is the dominant 1.0 V risk (PDN-2) and the key simulation output.**

**DC drop / window (worst case):** V_pin,min = V_set (1 - acc) - I_max (R_bead + R_pcb).
| Rail | Accuracy [V] | I_max | R_series | V_pin,min | Limit | Margin |
|---|---|---|---|---|---|---|
| 1.0 V | +/-2 % (VOUT >= 1 V) | 2.0 A | 6 + 3 mohm | 0.962 V | 0.95 V | **12 mV** |
| 1.8 V | +/-2 % | 0.85 A | 25 + 3 mohm | 1.740 V | 1.71 V | 30 mV |
| 1.2 V | +/-2 % | 1.0 A | 3 mohm | 1.173 V | 1.14 V | 33 mV |
| 3.3 V | +/-2 % | 0.075 A | 3 mohm | 3.234 V | 3.135 V | 99 mV |
Maxima: 1.02 V < 1.05; 1.836 < 1.90; 1.224 < 1.32; 3.366 < 3.465 V: all OK.
PDN-2 options: (a) Buck2 VSET 1.010-1.015 V via I2C (5 mV steps [V]); Vmax then 1.035 V < 1.05 V; (b) bead DCR <= 3 mohm (two in parallel); (c) both.

## C-5 Capacitor voltage stress

| Part | Max applied | Rated | Ratio | Rule |
|---|---|---|---|---|
| 22 uF 10 V X7R 1206 (C1-C3, input) | 5.25 V | 10 V | 53 % | <= 80 % OK; >50 % so effective C is reduced (input bulk, capacitance not critical; SNVSAW2B requires 1.9 uF effective per input [V], met by 10 uF parts at 5 V) |
| 10 uF 10 V X7R 0805 (C10-C13) | 5.25 V | 10 V | 53 % | as above |
| 22 uF 10 V X7R 1206 (C20, 3.3 V) | 3.37 V | 10 V | 34 % | OK |
| 22 uF 10 V 1206 (C21-C23) / 22 uF 6.3 V 0805 (C30-C32, C50-C51) | 1.84 V | 6.3 V | 29 % | OK |
| T520B 100 uF 6.3 V polymer (C33, C52) | 1.84 V | 6.3 V | 29 % | OK (KEMET polymer derating 80-90 % <= 10 V [S]) |
| 1 uF / 100 nF 0402 | 3.37 V | 6.3-16 V | <= 53 % | 3.3 V-rail 1 uF must be >= 10 V (C73, C76, C80-C83) |
| C71/C72 12 pF C0G 50 V | 1.8 V | 50 V | < 4 % | OK |
| C4 4.7 nF 250 V | shield, ESD | 250 V | n/a | OK |

## C-6 Resistor power

| Ref | Calculation | P | Rating | Ratio |
|---|---|---|---|---|
| R1, R2 5.1 k (CC) | CC pulled up by source (<= 5.5 V via 56 k/22 k typical [S]) -> < 0.1 mA | < 0.1 mW | 63 mW | < 1 % |
| R10, R11 10 k (EN1, NRST) | 5.25^2/10k (worst, pin at 0 V before POR) | 2.8 mW | 63 mW | 4 % |
| R12, R13 2.2 k | 3.3^2/2.2k (line held low) | 5.0 mW | 63 mW | 8 % |
| R20 10 k (NRESET) | 3.3^2/10k | 1.1 mW | 63 mW | 2 % |
| R37-R39 1 k (SOP jumpers) | jumper fitted, U1 driving low (worst): 3.3^2/1k | 10.9 mW | 63 mW | 17 % |
| R23, R28 1 k (LED) | (3.3 - 2.0)^2/1k | 1.7 mW | 63 mW | 3 % |
| R30-R35 33 ohm | I_rms << 10 mA | < 0.01 mW | 63 mW | ~0 |
| R6 1 k (CP2105 VBUS) | input current ~ uA [U] | ~0 | 63 mW | ~0 |
| R3 1 M | ESD transient only | ~0 | 63 mW | ~0 |

## C-7 Semiconductor stress (other than U1/U2)

| Ref | Stress | Rating | Ratio |
|---|---|---|---|
| D1/D2 Schottky (PMEG3030EP [U ratings]) | I = 0.52 A, VR = 5.25 V; P = 0.52 x ~0.45 V = 0.23 W | 3 A / 30 V [U] | 17 % I, 18 % V |
| D3 SMF5.0A | VWM 5.0 V vs VIN_5V max 5.25 V (no load, D1 drop near 0) | VBR min 6.4 V [S] | Stand-off is exceeded by 0.25 V at USB max with no load: leakage rises but no clamp. Minor (TVS-1); a 5.5-6.0 V stand-off TVS (SMF6.0A) is the alternative |
| F1 MF-MSMF110-2 | 0.52 A vs hold 1.1 A at 23 C; hold derates at 50 C [U ~0.85 A] | | ~60 % at 50 C [E] |
| D4 TPD2E2U06 | 3.6 V USB data | 5.5 V | 65 % |

## C-8 Crystal load capacitors

CL = Cf1 Cf2/(Cf1 + Cf2) + Cp [V SWRS219F Eq. 1]. CL = 8 pF (typ, range 5-12 [V]); Cp = 2-3 pF (stray + U1 pin) [E]. Cf1 = Cf2 = 2(CL - Cp) = 10-12 pF -> **12 pF C0G**. Check: 6 + 2.5 = 8.5 pF (inside 5-12 pF). Frequency pulling from a 0.5 pF CL error is a few ppm [E], well inside +/-200 ppm total [V]. ESR <= 50 ohm and drive 200 uW must be confirmed for the chosen ordering code [U].

## C-9 QSPI flash image fit (Q-3)

The SBL/ROM bootloader copies the application meta-image into on-chip RAM. IWR6843 on-chip memory is **1.75 MB** in total (MSS program RAM, DSS L1/L2, L3 radar-cube RAM) [V SWRS219F p.1 and Table 5-1]. Any image that can run therefore fits in less than 1.75 MB of payload. MX25R1635F = 16 Mbit = 2.0 MB. Margin >= 0.25 MB (12.5 %) plus headers [E].
Caveat: the actual 3D People Tracking binary size was **not measured** (Radar Toolbox not available here) [U]. The argument above is a bound, not a measurement. Check the `.bin` size when the toolbox is installed. A 32 Mbit MX25R3235F is footprint-compatible [U] if a dual-image layout is ever wanted.

## C-10 Reset timing

PGOOD release follows the 11 ms (10-13 ms) debounce after the last rail enters its window [V]. NRESET: t = -R C ln(1 - VIH/VDD) = -10k x 100n x ln(1 - 1.57/3.3) = **0.65 ms** [VIH 1.57 V V]. Total EN1 -> NRESET release ~16-19 ms; MSS boot +8 ms with crystal [V]. Manual reset SW1 discharges C70 through the switch (I_pk limited by contact resistance; 100 nF x 3.3 V = 0.33 uC, harmless).

## C-11 Antenna and feed dimensions (closed form; starting values for openEMS)

Inputs: Dk = 3.48 (Rogers design Dk at 60 GHz [V]); h = 0.102 mm (4 mil, +/-0.0178 mm [V]); copper 18 um (ignored in closed form); design centre f0 = **62.4 GHz** (centre of 60.75-63.98 GHz and of the proposed chirp bands, C-13); lambda0 = 4.804 mm.
Methods: microstrip Hammerstad-Jensen (Z0, eeff); GCPW with lower ground: conformal mapping (Wadell / Ghione-Naldi), Z0 = 60 pi/sqrt(eeff) / (K(k)/K(k') + K(k1)/K(k1')); patch: Balanis transmission-line model (W, eeff, dL Hammerstad); bandwidth: Jackson-Alexopoulos BW(VSWR 2) = 3.77 (er - 1)/er^2 (h/lambda0)(W/L). Dispersion, conductor thickness and roughness are ignored, so openEMS must tune all of them.

### Feed lines
| Line | Dimension | eeff | lambda_g at 62.4 GHz |
|---|---|---|---|
| 50 ohm microstrip | W = 0.232 mm | 2.74 | 2.90 mm |
| **50 ohm GCPW (chosen feed)**, gap 0.100 mm | **W = 0.218 mm**, gap 0.100 mm, L2 ground at 0.102 mm, via fence both sides | 2.63 | 2.97 mm |
| 50 ohm GCPW, gap 0.075 / 0.125 / 0.150 mm | W = 0.208 / 0.225 / 0.230 mm | 2.58-2.70 | |
| 100 ohm series line (patch interconnect) | W = 0.059 mm | 2.51 | 3.03 mm |
| 120 ohm (alternative, below 75 um fab limit -> not used) | W = 0.035 mm | | |
| RX quarter-wave transformer 47 ohm | W = 0.254 mm, length lambda_g/4 = 0.72 mm | 2.78 | 2.88 mm |
| TX quarter-wave transformer 58 ohm | W = 0.182 mm, length 0.73 mm | 2.70 | 2.92 mm |

Note: the 100 ohm line width (59 um) is below the 75 um minimum feature in the RES_002 fab note. Either the fab must support 50-60 um lines on the RF layer, or use ~85 ohm (about 0.085 mm [E]) and re-tune the inter-patch length. **Flag ANT-FAB-1.**

GCPW tolerance (W/gap 0.218/0.100 mm; h +/-17 %, etch +/-10 um on W with the gap changing oppositely): Z0 = **43.6-56.0 ohm**. Over the worst corners |Gamma| <= 0.06 (return loss >= 24 dB): acceptable.

### Patch (single element)
| Quantity | Value |
|---|---|
| W = c/(2 f0) sqrt(2/(er + 1)) | **1.605 mm** |
| eeff (patch) | 3.174 |
| dL (fringing) | 0.048 mm |
| L = c/(2 f0 sqrt(eeff)) - 2 dL | **1.252 mm** |
| Edge resistance (Garg approx. 90 er^2/(er - 1)(L/W)^2) | 267 ohm (Balanis G1 only: 180 ohm; mutual G12 ignored) |
| Single-patch BW (VSWR 2), Jackson | **2.1 % = 1.31 GHz** |
| Resonance sensitivity | h +/-17 %: about -0.4/+0.4 GHz; Dk +/-0.05: about +/-0.42 GHz; L +/-10 um: about -/+0.46 GHz. Corners span **61.6-63.2 GHz** |

### Series-fed columns
In-phase broadside condition: interconnect = lambda_g(line)/2 = **1.515 mm** (100 ohm), so the element pitch = L + lambda_g/2 = **2.767 mm = 0.576 lambda0** (no grating lobe in elevation for |theta| < 47 deg off broadside in elevation; fine for a broadside column).
| Column | Patches | Length (first to last radiating edge) | Input R (uniform, R_edge/N, no mutual coupling) | Match |
|---|---|---|---|---|
| RX | 6 | 6 L + 5 x 1.515 = **15.1 mm** | 267/6 = 44.5 ohm | 47 ohm QWT (or direct 50 ohm: Gamma 0.06) |
| TX | 4 | 4 L + 3 x 1.515 = **9.6 mm** | 267/4 = 66.8 ohm | 58 ohm QWT |
Uniform amplitude -> elevation sidelobes about -13 dB [E]. A taper (Dolph/Taylor via patch width) is a later optimisation.

### Array geometry
lambda0/2 = **2.402 mm** (RX pitch, azimuth); lambda0 = 4.804 mm (TX1 - TX2 - TX3 azimuth step), TX2 elevation offset 2.402 mm. RX patch edge-to-edge gap = 2.402 - 1.605 = **0.80 mm** -> coupling is the main openEMS item. Virtual array: 8 x lambda/2 contiguous + 4 shifted; azimuth resolution 14.3 deg at broadside [RES_002].

### Gain estimates [E, for EIRP/back-off; openEMS must confirm]
Single patch on a 0.1 mm substrate: directivity ~6.5 dBi; radiation efficiency 50-75 % (thin substrate, tan d, conductor loss) [E].
RX 6-patch: D ~ 6.5 + 10 log 6 - 0.5 = 13.8 dBi; gain **9.5-12 dBi**. TX 4-patch: D ~ 12.0 dBi; gain **8-10.5 dBi**.
Elevation HPBW ~ 50.8 deg / (N d/lambda0): RX ~15 deg, TX ~22 deg [E].

### Bandwidth verdict (ANT-1, REQ-001a) - **MAJOR**
Closed form gives about 1.3 GHz (2.1 %) single-patch bandwidth; series-fed resonant columns are normally narrower, not wider. Required: Mode N full ramp 3.23 GHz (5.2 %), Mode N **sampled** band 1.78 GHz (2.9 %), Mode F full ramp 1.06 GHz (1.7 %), Mode F sampled 0.59 GHz. Also the manufacturing corners move resonance by about +/-0.8 GHz.
- Mode F: feasible if the chirp is centred on the antenna (C-13).
- Mode N: **not achievable over the full ramp by the closed-form estimate**; marginal even over the sampled band.
Mitigations (decision for the orchestrator/user): (1) interpret REQ-001a over the sampled (ADC-valid) band and centre both chirps on f0 (C-13); (2) inset/QWT matching plus a stagger-tuned column (patches at slightly different lengths) to broaden S11; (3) travelling-wave (matched-load) series column instead of resonant; (4) RO3003 5 mil (lower Dk -> about 2.7 % by the same formula [E]) - a G2 material change; (5) shorten RX columns to 4 patches (bandwidth gain is small, gain loss 1.8 dB).
openEMS step 1-2 results decide this; no amount of firmware changes the antenna bandwidth.

## C-12 EIRP, TX back-off and link budget (REQ-018, REQ-001b)

EIRP = P_TX - BO - L_feed + G_TX. Inputs: P_TX 12 dBm typ [V SWRS219F 7.9, no min/max]; L_feed (GCPW ~6-8 mm at 2.13 dB/in = 0.5-0.65 dB + 0.3 dB launch [E]) = **0.8 dB min, 1.3 dB nominal**; G_TX 8-10.5 dBi [E].
Worst case for compliance: P_TX + 1 dB (unit/temperature spread allowance [E, U]) = 13 dBm, G_TX 10.5 dBi, L_feed 0.8 dB, 1 dB measurement margin:
BO >= 13 + 10.5 - 0.8 - (10 - 1) = **13.7 dB -> initial back-off 14 dB per TX**.
Nominal EIRP at 14 dB: 12 - 14 - 1.3 + 9.25 = **6.0 dBm** (typical), 9.0 dBm at the worst case. TDM: one TX on at a time, so peak EIRP is the single-TX value.
Back-off code (`profileCfg` field 6, 8 bits per TX, 1 dB/LSB per RES_001 inference [E/U: confirm rlProfileCfg_t txOutPowerBackoffCode in the mmWave DFP]): 14 dB -> **0x0E0E0E = 921102**. Then reduce BO in 1 dB steps only after a measured peak EIRP (power meter/calibrated horn) shows margin; target measured EIRP <= 9 dBm.
Link (Far mode, 20 m, 0.5 m^2, boresight, RES_002 method: final SNR = EIRP - 3 - 131.4 + 109.3 - EINF + 41.4, EINF = NF 12 + L_feed 1.3 - G_RX):
| Case | EIRP | G_RX | SNR |
|---|---|---|---|
| Initial BO 14 dB, nominal | 6.0 dBm | 10.75 dBi (mid) | **19.7 dB** |
| After EIRP measurement allows 10 dBm | 10 dBm | 10.75 dBi | 23.7 dB |
| Pessimistic: low gain | 6.0 dBm | 9.5 dBi | 18.5 dB |
Detection need 12-15 dB (RES_001 assumption): margin 4-8 dB initially. +/-5 dB uncertainty remains (U-11).

## C-13 Chirp configurations (REQ-005/006/018; firmware only)

Shared timing from the TI reference (RES_001 s.4.1 [S]): idle 30 us, ADC start 25 us, ramp 59.1 us, 96 samples at 2.95 Msps (32.5 us), 3 TX TDM, 96 loops, frame 55 ms.
| Item | Mode N (TI reference) | Mode N, centred (proposed) | Mode F, RES_001 | Mode F, centred (proposed) |
|---|---|---|---|---|
| Start f | 60.75 GHz | **60.25 GHz** | 60.75 GHz | **61.55 GHz** |
| Slope | 54.71 MHz/us | 54.71 | 18.0 | 18.0 |
| Ramp span | 60.75-63.98 GHz | 60.25-63.48 | 60.75-61.81 | 61.55-62.61 |
| ADC-valid band (25-57.5 us) | 62.12-63.90 | **61.62-63.40 (centre 62.51)** | 61.20-61.79 | **62.00-62.59 (centre 62.29)** |
| Range resolution c/2B_sampled | 8.4 cm | 8.4 cm | 25.6 cm | 25.6 cm |
| Rmax = fs c/(2 S) | 8.1 m | 8.1 m | 24.6 m | 24.6 m |
| TX back-off field | 921102 (14 dB) | 921102 | 921102 | 921102 |
Proposed profile lines (fields per RES_001 [S]):
- Mode N: `profileCfg 0 60.25 30.00 25.00 59.10 921102 0 54.71 1 96 2950.00 2 1 36`
- Mode F: `profileCfg 0 61.55 30.00 25.00 59.10 921102 0 18.00 1 96 2950.00 2 1 36`
The start-frequency shifts are needed because the antenna is narrowband (C-11); the original Mode F (60.75 GHz start) sits 1.2 GHz below the antenna centre and would fail S11. Both stay inside 60-64 GHz (REQ-003) and the FCC 57-64 GHz band. **Change to the TI default start frequency: needs orchestrator/user acceptance** (open item CHIRP-1). CFAR/tracker parameters for Mode F must be re-tuned (RES_001).

## C-14 Thermal, U1 (TH-1, REQ-016)

Tj = Ta + P RthetaJA; RthetaJA = 22.3 C/W (JEDEC 2S2P) [V SWRS219F 7.11]; Ta = 50 C; derated limit 105 - 25 = **80 C**.
| Operating point (Table 7-4 [V]) | P | Tj | vs 80 C | vs 105 C |
|---|---|---|---|---|
| 48 % duty, 2 TX (worst listed) | 1.75 W | **89.0 C** | FAIL by 9 C | pass, 16 C margin |
| 48 % duty, 1 TX (TDM-like) | 1.62 W | 86.1 C | FAIL by 6 C | pass |
| 24 % duty, 2 TX | 1.25 W | 77.9 C | pass | pass |
| 24 % duty, 1 TX | 1.19 W | 76.5 C | pass | pass |
Maximum power for 80 C: 30/22.3 = **1.35 W**. The people-tracking frame is 47 % duty (RES_001), so it sits at the failing row. JEDEC 2S2P is an idealised board; a small 6-layer board with an RF top layer may be worse, so this is not conservative.
Mitigations (TH-1 stays MAJOR/open): (1) firmware duty limit (frame period 110 ms -> ~24 %, costs update rate REQ-010) above about 35 C ambient; (2) thermal via array under U1 into L2/L5 planes and a bottom-side heatsink area; (3) 14 dB TX back-off lowers PA dissipation (amount [U]); (4) on-chip temperature monitor with a 95 C throttle; (5) measure Tj (on-chip sensor) at 50 C on the first board.
Other parts: U2 68 C (C-2). D1/D2 0.23 W in SOD-128 (RthetaJA ~ 100-150 C/W [U]): Tj ~ 73-85 C vs 150 C [U] - pass.
