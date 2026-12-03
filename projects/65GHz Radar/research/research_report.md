# Research Report - 65GHz Radar (IWR6843AOP people-tracking radar)

Project: `projects/65GHz Radar/` | Revision: 0.1 | Task: RES_001 | Agent: research-engineer | Date: 2026-12-03

Legend: **[V]** = verified against a cited primary source (the datasheet page or table is given). **[S]** = secondary (TI-hosted forum/slide or distributor snapshot; not authoritative for specs). **[E]** = estimate or calculation by this agent. **[U]** = unverified, still to be confirmed.

IMPORTANT source limitation: the TI Radar Toolbox 3D People Tracking documentation and the actual `AOP_6m_default.cfg` file are rendered by JavaScript on dev.ti.com and could not be fetched. The chirp and tracker values below therefore come from three places: the TI "3D People Counting Demo Configuration Parameters" slide deck (TI-authored, hosted on E2E), TI design guide TIDUE71, and a profileCfg line quoted on E2E. The orchestrator or user must diff them against the installed Radar Toolbox cfg before G3 (see Q-1).

---

## 1. Requirements summary (from requirements.md rev 0.1)

IWR6843AOP (3TX/4RX, antennas on package), FMCW, 60-64 GHz, people tracking to 20 m (REQ-005), TI 3D People Tracking defaults for resolution, velocity, angle, tracks and frame rate (REQ-006..010), on-chip processing with UART host (REQ-011/012), 5 V input (REQ-013), rails per datasheet (REQ-014), power per EVM/datasheet (REQ-015), indoor 0-50 C (REQ-016), EVM-style form factor (REQ-017), FCC 15.255 (REQ-018), prototype quantity (REQ-019).

Headline findings that touch requirements:
1. **REQ-005 (20 m) is not met by the TI reference chirp** (U-9, major). The reference profile has an ADC-limited Rmax of about 8.1 m. A re-tuned chirp can reach 20 m on paper, with thin link margin. See section 4.
2. **REQ-018 (FCC) versus datasheet TX power.** The datasheet typical EIRP of 16 dBm exceeds the FCC 15.255(c)(2) general limit of 10 dBm peak EIRP for radars. Compliance needs TX back-off, a duty-cycle limit, or the 61.0-61.5 GHz narrowband option. See section 5. This is new and was not in the open-issue list.
3. **REQ-016 (50 C ambient) versus thermal.** TI states the AOP EVM must stay at or below 50 % duty or the junction can exceed 105 C. The people-tracking frame is about 47 % active. See section 6.4.
4. **A-1 (FR-4)** is conditionally confirmed. See section 6.

---

## 2. Candidate architectures

### 2.1 Power tree (the main architectural choice)

**Architecture A - TI reference: quad-buck PMIC + LC filters (EVM Rev G).**
EVM Rev G mission board: 5 V in, PMIC LP87524J-Q1 (the block diagram label reads "LP87524J") feeding the radar through LC filters on the 1.2 V, 1.8 V and 1.0 V rails, 3.3 V to VIOIN. The same block diagram shows USB-UART CP2105, QSPI flash MX25R1635, SOP switch and 40 MHz XTAL. [V: SWRU546E Fig 4-3, p.47]
LP87524J default outputs [V: SNVSAW2B device-comparison table, via TI document viewer]: Buck0 3.3 V / 1.5 A (IO), Buck1 1.2 V / 1.5 A (digital), Buck2 1.0 V / 4 A (RF, ferrite filter), Buck3 1.8 V / 2.5 A (RF, ferrite filter). VIN 2.8-5.5 V. I2C-capable, 26-pin VQFN 4.5 x 4.0 mm (RNF).
This maps one-to-one onto the four IWR6843AOP supply groups, and every buck has more current rating than the rail maximum (section 3).
The EVM runs the RF rail at **1.0 V in "1-V internal-LDO bypass" mode**, which needs the firmware to be told (see risk R-4).

**Architecture B - Discrete: bucks plus low-noise LDOs.**
Separate buck(s) for 1.2 V (about 1 A) and 3.3 V (small), plus either (i) a 1.0 V buck (at least 2.5 A) with LC filter in bypass mode, or (ii) a 1.3-1.5 V buck followed by an LDO to 1.3 V (at least 2 A) for the internal-LDO mode, and a 1.8 V buck plus LDO (at least 0.85 A). Candidate MPNs are **not yet spec-checked** [U] and are listed only as families in section 7.

**Architecture C - TI safety PMIC (LP87745), as in TIDA-010281.**
Used on TI's functional-safety reference design for IWR6843AOP (watchdog, ESM, reset). [S: WE-online listing and TI search result for TIDA-010281; not read at datasheet level.] Not needed here (no SIL requirement). Listed for completeness only.

### 2.2 Other blocks (same in A and B unless noted)

| Block | Reference choice (EVM Rev G) | Alternatives | Notes |
|---|---|---|---|
| Clock | 40 MHz crystal on CLKP/CLKM | External 40 MHz oscillator into CLKP (CLKM grounded) | Crystal spec in section 3.5. |
| Flash | MX25R1635 (16 Mbit QSPI), functional-mode boot | Other 3.3 V QSPI NOR of at least 16 Mbit | Application image size must fit (Q-3). |
| USB-UART | CP2105 dual UART, EVM Rev G | FTDI FT2232-class dual UART | Need two UART channels, because TI demos use one UART for CLI and another for data. [E: the exact baud rates are not verified here.] |
| Connectors | EVM has micro-USB, 60-pin Samtec HD (breakaway board), SOP switch | USB-C with 5.1 k CC resistors, SOP jumpers, 2.54 mm UART/JTAG headers | Drop the 60-pin HD and LVDS for rev 0.x unless raw ADC capture (DCA1000) is wanted. |

---

## 3. IWR6843AOP electrical targets (datasheet SWRS237C, June 2025) - LTspice targets

All values **[V]** from SWRS237C: Section 7.1 abs. max (p.27), 7.4 recommended operating (p.28), 7.5 VPP (p.29), 7.6 supplies and ripple (p.30), 7.7 current/power (p.31), 7.12.3 wake-up (p.38), 7.12.4 clocks (p.39-40).

### 3.1 Rails

| Rail group (pins) | Nominal | Min / Max (recommended) | Abs max | Max current (Table 7-3) |
|---|---|---|---|---|
| Core digital + SRAM: VDDIN, VIN_SRAM, VNWA | 1.2 V | 1.14 / 1.32 V | 1.4 V | **1000 mA** total |
| RF/analog: VIN_13RF1, VIN_13RF2 (may be shorted) | **1.3 V** (LDO mode) | 1.23 / 1.36 V | 1.45 V | **2000 mA** (up to 2 TX on) |
| RF/analog, internal-LDO bypass mode | **1.0 V** | 0.95 / 1.05 V | 1.4 V | 2000 mA; **2500 mA** if 3 TX simultaneous (1 V must also be fed on VOUT_PA) |
| 1.8 V group: VIN_18CLK, VIN_18BB, VIN_18VCO, VIOIN_18, VIOIN_18DIFF | 1.8 V | 1.71 / 1.90 V | 2.0 V | **850 mA** total |
| I/O: VIOIN | 3.3 V (or 1.8 V) | 3.13 / 3.45 V (1.71 / 1.89 V in 1.8 V mode) | 3.8 V | **50 mA** (depends on peripherals) |
| VPP (eFuse) | No connect in normal use | 1.65 / 1.7 / 1.75 V only while programming OTP, at most 50 mA | n/a | Leave unpowered; ramp last if ever used |

Notes:
- Three-TX *simultaneous* operation needs 1-V bypass mode with the PA LDO disabled. TI people tracking uses TDM, so one TX is active per chirp. [E]
- The current maxima are at typical rail voltage and are limits, not typical loads.
- Chip-level average power (Table 7-4, 1-V bypass mode, 6.4 Msps, 13.13 ms frame, 64 chirps, DSP + HWA active): 24 % duty: **1.19 W** (1TX/4RX), **1.25 W** (2TX/4RX). 48 % duty: **1.62 W** (1TX), **1.75 W** (2TX). [V]
- Input power estimate for a 5 V design with about 85 % PMIC efficiency (not checked in the LP87524 datasheet) plus bridge and flash: about 2.1-2.4 W, i.e. **0.45-0.5 A at 5 V**. [E] A standard USB 2.0 port (500 mA) is marginal, so specify a 5 V supply of at least 1 A.

### 3.2 Ripple limits (Table 7-2, rms of a sinusoid at the given frequency)

Target spur level is -105 dBc (RF input -15 dBm); spur and ripple are 1 dB per 1 dB.

| f (kHz) | 1.0 V rail (bypass) uVrms | 1.3 V rail uVrms | 1.8 V (VCO/IF) rail uVrms |
|---|---|---|---|
| 137.5 | 7 | 648 | 83 |
| 275 | 5 | 76 | 21 |
| 550 | 3 | 22 | 11 |
| 1100 | 2 | 4 | 6 |
| 2200 | 11 | 82 | 13 |
| 4400 | 13 | 93 | 19 |
| 6600 | 22 | 117 | 29 |

Design implication [E]: in 1-V bypass mode the RF rail must be extremely quiet (2-22 uVrms) across 137 kHz-6.6 MHz, which is why the EVM puts LC filters after the bucks. The 1.2 V and 3.3 V rails have no ripple spec in the datasheet. LTspice should compare simulated noise at the **IWR6843AOP supply pins** (after the PCB and decoupling network) against this table, including the buck switching frequency and its harmonics. The LP87524 switching frequency and output-ripple figures were **not extracted** (Q-4).

### 3.3 Sequencing and reset (Fig 7-5, p.38)

- "The device expects all external voltage rails to be stable before reset is de-asserted." The figure shows VDDIN/VIN_SRAM/VNWA, the 1.8 V rails, VIN_13RF and VIOIN all valid at "DC power OK", then nRESET released. The datasheet text states no rail-to-rail order. [V]
- SOP[2:0] must be set up before nRESET release, and held for a hold time after release. The setup and hold values were not read from the timing table (Q-4). After the hold time the SOP pins can be reused as functional IO. [V for behaviour, U for numbers]
- From nRESET release to MSS boot start: **8 ms** with a crystal, **850 us** with an external reference clock. [V]
- VPP stays unpowered. If ever used, it must ramp after all other rails. [V]
- nRESET input thresholds: 3.3 V mode VIL 0.65 V max, VIH 1.57 V min. [V]

### 3.4 Boot modes (Table 8-1, p.66-67) [V]

| SOP2 | SOP1 | SOP0 | Mode |
|---|---|---|---|
| 0 | 0 | 1 | Functional: load the application from QSPI flash |
| 1 | 0 | 1 | Flashing: bootloader waits for UART image |
| 0 | 1 | 1 | Debug: bootloader bypassed, R4F halted |

### 3.5 Clock (Tables 7-5 and 7-6) [V]

- 40 MHz crystal: CL 5 / 8 / 12 pF (min / typ / max), ESR at most 50 ohm, frequency tolerance +/-200 ppm (including aging and pulling), drive level typ 50 uW, max 200 uW. CL = Cf1*Cf2/(Cf1+Cf2) + Cp. Place the crystal and load caps close to CLKP/CLKM.
- External clock: 700-1200 mVpp AC-coupled sine, or DC-coupled square with Vil at most 0.2 V and Vih 1.6-1.95 V. Duty 35-65 %. Phase noise at most -132 / -143 / -152 / -153 dBc/Hz at 1 k / 10 k / 100 k / 1 MHz offset. Tolerance +/-100 ppm.
- Crystal tolerance affects radar accuracy (datasheet footnote).

### 3.6 Decoupling [U]

The datasheet gives no decoupling table. Section 10.2 only points to the EVM documentation for the reference schematic and power supply. The decoupling values must be taken from the EVM schematic package (SWRR166) and the EVM layout files (SPRR418), neither of which could be opened here (Q-2). Do not assume values from this report. The PDN simulation can start from a generic per-rail bulk + 100 nF + small-value HF network [E], to be replaced with the EVM values.

### 3.7 Other datasheet items useful for design [V]

Package: 180-ball FCBGA, 15 x 15 mm, 0.8 mm pitch. Tj -40 to +105 C. RthetaJA 20.3 C/W (JEDEC 2S2P), RthetaJB 7.5, RthetaJC 2.6. ESD HBM +/-2000 V, CDM +/-500 V. Power-on hours 100 kh at 105 C Tj and 50 % RF duty. Antenna positions: RX 2 x 2 at lambda/2 (lambda = 5 mm per the datasheet drawing), TX1/TX3 separated by lambda, TX2 offset. Orderable parts: IWR6843ARQGALP (tray) / IWR6843ARQGALPR (tape and reel); the "S" variants (ARQSALP) are the secure-boot parts.

---

## 4. TI 3D People Tracking defaults and the U-9 range check

### 4.1 Chirp and frame configuration (reference profile)

Sources: [S] TI "3D People Counting Demo Configuration Parameters" slides (`mmw_classifierDemo_68xx.cfg` for IWR6843ISK), [V] TI design guide TIDUE71D Table 2, [S] E2E-quoted line from `AOP_6m_default.cfg`.

AOP_6m_default.cfg profile line as quoted on E2E [S]:
`profileCfg 0 60.75 30.00 25.00 59.10 394758 0 54.71 1 96 2950.00 2 1 36`

The ISK cfg on the TI slide has the same timing: `profileCfg 0 60.75 30.00 25.00 59.10 1184274 0 54.7125 1 96 2950.00 0 0 36`, `chirpCfg` for TX1, TX2 and TX3 in turn (TDM-MIMO), `frameCfg 0 2 96 0 55.00 1 0`. TIDUE71D Table 2 [V] lists the matching parameters: start 60.75 GHz, idle 30 us, ADC start 25 us, ramp end 62 us (59.1 us here), valid sweep bandwidth 1780 MHz, slope 57 MHz/us, 2.95 Msps, 96 samples, Rmax 8.1 m, resolution 8.4 cm, vmax 16.2 km/h, vres 0.324 km/h, frame period 55 ms.

Derived values (this agent's calculation from the profile; TIDUE71 gives comparable results):

| Quantity | Value | Basis |
|---|---|---|
| Start frequency / full ramp | 60.75 GHz; 54.71 MHz/us x 59.1 us = 3.23 GHz, ends at about 63.98 GHz | [E] |
| Sampled bandwidth | 96 / 2.95 Msps = 32.5 us x 54.71 MHz/us = **1.78 GHz** | [E], matches TIDUE71 |
| **Range resolution (REQ-006)** | c/2B = **8.4 cm** | [E] / [V TIDUE71] |
| **Max range, ADC-limited** | fs c / 2S = 2.95 Msps x c / (2 x 54.71 MHz/us) = **8.1 m** | [E] / [V TIDUE71] |
| TX scheme | 3 chirps (TX1, TX2, TX3) x 96 loops = 288 chirps/frame; per-TX chirp period 3 x (30 + 59.1) = 267.3 us | [S], [E] |
| **Max velocity (REQ-007)** | lambda/4Tc with lambda about 4.8 mm = **about 4.5 m/s (16.2 km/h)** | [E] / [V TIDUE71] |
| **Velocity resolution (REQ-007)** | lambda/(2 N Tc) with N = 96 = **about 0.094 m/s (0.34 km/h)** | [E]; TIDUE71 shows 0.324 km/h |
| Active frame time | 288 x 89.1 us = 25.7 ms | [E] |
| **Frame period / rate (REQ-010)** | **55 ms = 18.2 frames/s** | [S] slide cfg, [V TIDUE71] |
| Chirp duty cycle | 25.7 / 55 = **47 %** | [E] |
| TX power setting | The profile field after rampEnd is 394758 = 0x060606 (AOP cfg) and 1184274 = 0x121212 (ISK cfg). It appears to be a per-TX back-off code (8 bits per TX); 0x06 would be **6 dB back-off** in the AOP cfg, which gives EIRP of about 10 dBm. | [E] inferred from the encoding; confirm in the mmWave DFP API doc (rlProfileCfg_t txOutPowerBackoffCode). The datasheet lists a back-off range of 26 dB. |
| Rx gain | 36 dB | [S] |

Angle and coverage:
- Datasheet shows the antenna layout: virtual array of 12 elements from 3 TX x 4 RX. [V] Antenna pattern plots (Figure 7-2) show the RX gain falling by several dB toward +/-45-60 degrees. [V]
- ISK-derived cfg: `fovCfg -1 70.0 20.0` (azimuth 70, elevation 20 degrees), `antGeometry0/1` for 12 virtual antennas, `azimuthSearchStep 0.75`, `elevSearchStep 3`. [S] The AOP default may use different fovCfg and antGeometry values (Q-1).
- Angular resolution (REQ-008) was **not found as a TI number** for the AOP in the retrieved sources. From the antenna geometry, the virtual azimuth aperture is about 4 elements at lambda/2, which gives roughly 25-30 degrees Rayleigh resolution. [E] Verify against the TI AOP documentation and the SWRU546E measured patterns (Fig 4-9/4-10).
- Tracker and CFAR (slides, ISK cfg): `dynamicRACfarCfg -1 4 4 2 4 8 16 4 4 4.00 4.50 0.50 1 1`, `staticRACfarCfg ... 8.00 13.00 0.30 0 0`, `gatingParam 3 1.5 1.5 2 0`, `stateParam 3 3 10 40 5 600`, `allocationParam 400 800 0.1 20 0.5 20`, `trackingCfg 1 2 1000 20 67 105 100 90`, and a CFAR guard window sized for a 0.5 m2 target. [S]
- **Max tracks (REQ-009):** no explicit TI statement was retrievable. The number 20 sits in the maxNumTracks position of trackingCfg [E: field order recalled from memory, not verified]. A TI expert reply on E2E states about 5 reliably tracked targets for the AOP 3D People Tracking demo (AOP_9m_sensitive.cfg), with an expected practical range of about 9 m [S, not directly read]. Treat REQ-009 as "TBD, field test".
- A single-sensor demo works up to about 6 m from boresight per a TI E2E reply (secondary, search snippet). [S]

### 4.2 U-9: can the reference config reach 20 m?

**Part 1 - the ADC/beat-frequency limit (decisive).** Rmax of the reference profile is 8.1 m. A target at 20 m produces a beat frequency of 2 R S / c = 2 x 20 x 54.71e12 / 3e8 = 7.3 MHz. The complex sampling rate is 2.95 Msps, so this is well outside the digital band and is rejected (the datasheet states better than 60 dB anti-alias attenuation). The reference config therefore cannot see 20 m, however strong the echo. [E]

**Part 2 - link budget** (does a *re-tuned* chirp have enough signal?). Radar equation using the datasheet's EIRP and effective isotropic noise figure (EINF, which already folds in the RX antenna gain):

SNR_sample = EIRP x sigma x lambda^2 / ((4 pi)^3 R^4 k T B_n EINF)

Inputs: EIRP 16 dBm typical per TX [V, Table 7.9]; EINF 9 dB [V]; kT = -174 dBm/Hz; B_n = fs = 2.95 MHz; lambda = 4.8 mm at 62.5 GHz; RCS sigma = 0.5 m2 (-3 dBsm), the value TI's own CFAR guard-window text uses for a person [S]. A hand-gesture paper cites -7.7 to -3.0 dBsm for a clothed human, but its measurement frequency is unconfirmed [S]; I also run a pessimistic 0.1 m2 (-10 dBsm) case. R = 20 m.

| Step | Value |
|---|---|
| lambda^2 / ((4 pi)^3 R^4) | -131.4 dB |
| Received echo (EIRP 16 dBm, -3 dBsm) | 16 - 3 - 131.4 = **-118.4 dBm** |
| Noise: -174 + 9 + 10 log(2.95e6) | **-100.3 dBm** |
| Per-sample SNR | **-18.1 dB** |
| Range FFT, 96 samples | +19.8 dB |
| Doppler FFT, 96 chirps | +19.8 dB |
| 12-element virtual array, coherent | +10.8 dB |
| Window and CFAR losses | about -3 dB [E] |
| Implementation, radome and off-axis loss | about -6 dB (boresight) [E] |
| **SNR at 20 m, boresight, 16 dBm EIRP** | **about 23 dB** |

The 12-element array, Doppler and range processing gains assume a coherent, stationary target. Figures are estimates.

| Case at 20 m | SNR (about) | Comment |
|---|---|---|
| EIRP 16 dBm, 0.5 m2, boresight | 23 dB | comfortable if the chirp can reach 20 m |
| EIRP 10 dBm (TI AOP cfg back-off, FCC general limit), 0.5 m2, boresight | 17 dB | adequate, 3-5 dB above a typical detection need |
| EIRP 10 dBm, 0.5 m2, +/-30 degrees off-axis (about -6 dB more) | 11 dB | marginal |
| EIRP 10 dBm, 0.1 m2, boresight | 10 dB | fails |

(I assume about 12-15 dB post-processing SNR is needed for reliable multi-frame points; CFAR thresholds in the cfg are about 6 dB per stage [E].) At 10 m the SNR is 12 dB higher than at 20 m (R^4 law).

Other limiting effects not in the budget: multipath, static clutter, people at 20 m that cannot be separated by angle (about 25-30 degree resolution = about 9-10 m cross-range at 20 m), Doppler of slow or stationary people, and the demo's memory limits (TI notes FoV and heap limits).

**Verdict on U-9: NOT MET by the TI reference configuration** (8.1 m ADC-limited Rmax; TI's own practical figure is about 6-9 m). 20 m is **not excluded physically** but needs a re-tuned chirp and is marginal at FCC-compliant power, for a person at boresight with an average RCS. It must be demonstrated in a field test (REQ-005 says calculation plus field test).

### 4.3 Proposed chirp changes (candidate only, not verified in firmware) [E]

Option A (recommended for evaluation): **keep fs = 2.95 Msps, N = 96, frame and idle timing unchanged, cut the slope** to about 18 MHz/us.
- Rmax = 2.95e6 x 3e8 / (2 x 18e12) = 24.6 m (about 4 m of guard beyond 20 m, which the CFAR discard bins also use).
- Sampled BW = 18 MHz/us x 32.5 us = 0.59 GHz, so range resolution about 25.6 cm (was 8.4 cm). The range-bin count (96) is unchanged, so memory and MIPS are about the same.
- Velocity range/resolution and frame period (REQ-007, REQ-010) and chirp duty (thermal) are unchanged.
- The full ramp becomes about 1.06 GHz (18 MHz/us x 59.1 us), well within 60-64 GHz.
- All CFAR, guard-window and tracker parameters are in bins or meters tuned for 8.4 cm and must be re-tuned; TI warns that cfg and demo are built together and large changes may break assumptions.
- Impact: REQ-006 changes from 8.4 cm to about 26 cm. This is acceptable for people tracking but is a requirement change for the user to approve.

Option B (not recommended): keep 8.4 cm by raising fs (up to 12.5 Msps complex per datasheet, IF bandwidth 10 MHz) and the sample count to about 400+; the range FFT, radar cube and DSP load grow about 4-5 times and are unlikely to fit the demo's memory.

Option C (FCC route, see 5.2): a sweep of at most 500 MHz inside 61.0-61.5 GHz, for example slope about 8.4 MHz/us over 59 us, gives 30 cm resolution and no EIRP limit beyond the device's own. Unverified in firmware.

---

## 5. FCC 15.255 limits that apply

Source: 47 CFR 15.255 via eCFR (accessed 2026-12-03, retrieved through a text-summarising fetch, so **the verbatim text must be re-read by the compliance reviewer** before relying on any number below). [V-secondary]

| Paragraph | Limit |
|---|---|
| (c)(2) field disturbance sensors / radars, general | peak conducted output at most **-10 dBm** and peak EIRP at most **10 dBm** |
| (c)(2)(i) 57.0-59.4 GHz | 20 dBm peak EIRP indoors, 30 dBm outdoors (not usable: IWR6843AOP covers 60-64 GHz only) |
| (c)(2)(ii) 57.0-61.56 GHz | 3 dBm peak EIRP, or 20 dBm with at least 16.5 ms off per 33 ms (each off period at least 2 ms) |
| (c)(2)(iii)(A) 57.0-64.0 GHz | **14 dBm peak EIRP with at least 25.5 ms off per 33 ms**, each off period at least 2 ms |
| (c)(2)(iii)(B) 57.0-64.0 GHz | 20 dBm peak EIRP with at least 16.5 ms off per 33 ms, outdoor fixed/temporary or vehicular only (not indoor) |
| (c)(2)(iv) | one mode at a time, at least 33 ms before switching |
| (c)(2)(v) 61.0-61.5 GHz | sensors of 500 MHz bandwidth or less entirely inside it: 40 dBm average / 43 dBm peak; emissions outside 61.0-61.5 GHz but within 57-71 GHz limited to 10 dBm average / 13 dBm peak |
| (c)(4) | 15.35(b),(c) 100 ms averaging and 20 dB peak-over-average rules do not apply to (c)(2)/(3) devices |
| (d) | spurious outside 57-71 GHz: 40-200 GHz at most 90 pW/cm2 at 3 m; below 40 GHz, 15.209 |
| (f) | fundamental stays in band over -20 to +50 C and 85-115 % supply (covers the 0-50 C requirement) |
| (g) | RF exposure rules apply (EN 62311 test with a 20 cm separation is quoted on the EVM) |

**Compliance implications (new, major):**
1. The datasheet typical EIRP is 16 dBm [V] and the EVM guide quotes 10 dBm output with about 5 dBi gain [V SWRU546E Sec 4.1], so full power is above the 10 dBm general limit.
2. The 14 dBm / 25.5 ms-off option (iii)(A) allows a 22.7 % on-time in any 33 ms window. The TI reference frame has 25.7 ms of chirps in 55 ms, so it fails (worst-case 33 ms window contains all 25.7 ms of activity). Gaps between chirps (30 us idle) are shorter than the 2 ms minimum and do not count. [E]
3. An E2E thread asks the same question about the AOP default configs and shows no answer in the retrieved result. [S]
4. Practical options: (a) TX back-off to 10 dBm EIRP (TI's AOP cfg appears to already use 6 dB back-off [E]), costing 6 dB of link budget; (b) the 61.0-61.5 GHz narrowband option with full power (Option C); (c) a 7 ms burst per 33 ms (loses most of the velocity resolution).
5. The (c)(2) general text mentions a **conducted** limit, which cannot be measured on an AOP (no RF port). How a test lab applies it to an antenna-on-package part is an open question (Q-5).
6. Selling or marketing needs FCC equipment authorisation. The EVM carries "For evaluation only; not FCC approved for resale". [V SWRU546E Fig 4-2] Prototype lab use is outside the scope of this report; the user must confirm their status.

---

## 6. PCB material, stack-up and layout guidance

### 6.1 What was retrieved

The datasheet states layout details are in the EVM design files and the TI "Schematic review, layout review, bring-up" checklist (SWRR197). Sources used (community-level, TI staff replies on E2E, **not authoritative, [S]**): 1.6 mm overall PCB thickness is acceptable; a four-layer board is acceptable for cost; keep components on the side opposite the device, or at least one wavelength (about 5 mm) clear on the East and West sides; keep the North and South board edges close to the device edge; no component taller than the antenna; single ground (no split grounds); thermal pad area with mask removed for heat dissipation; fan-out is easier because all RF is inside the package. The EVM design files (SPRR418A Altium, SWRR166B schematic/BOM) are the controlling reference and were **not opened** (Q-2).

### 6.2 Assumption A-1 verdict

**Conditionally confirmed.** Standard FR-4 is plausible because no mmWave transmission lines are routed on the PCB (the antennas and RF routing are inside the package). Conditions:
- The EVM stack-up and dielectric must be read from SPRR418A before choosing the fab stack-up; I could not confirm which laminate the EVM uses.
- The board outline and ground around the package affect the antenna pattern (edge distances above), so the board outline and keep-out rules are part of the RF design, not only the PCB design.
- The 0.8 mm-pitch 15 x 15 mm BGA needs a fab that can do the EVM's via and trace rules; compare with the EVM stack-up before ordering a low-cost process.
- Thermal limits matter more than the dielectric (6.4).

### 6.3 Rail layout points to carry into design [E]
Keep the LC filters (ferrite plus capacitor) close to the radar on the 1.0 V and 1.8 V rails; tight decoupling at the BGA balls; copy the EVM's rail partitioning and pin-to-decoupling assignments.

### 6.4 Thermal (affects REQ-016)
- Datasheet: Tj max 105 C; RthetaJA 20.3 C/W (JEDEC; board-level is worse). [V]
- TI's EVM guide: "the xWR6843AOPEVM operates at a maximum duty cycle of 50 %: running at a higher duty cycle increases the risk of damaging the EVM by exceeding the maximum operating junction temperature (Tj) of 105 C"; measured Tj at 50 % duty is about 102 C without a heatsink and about 99 C with one (ambient not stated); EVM tested -20 to +60 C ambient. [V SWRU546E Sec 4 and Fig 4-4]
- The reference people-tracking frame is about 47 % chirp duty (4.1), close to the limit. At 50 C ambient, which is 25 C or more above a typical lab ambient, the junction could exceed 105 C on an EVM-like board. [E] This is a **major risk**: plan a heatsink or thermal via array and a duty limit. See TI app note SWRA672 (Thermal Design Guide for AOP mmWave Sensors); its numbers were not extracted.

---

## 7. Comparison of power architectures

| Criterion | A: LP87524J PMIC + LC filters (TI EVM) | B: Discrete buck + LDO | C: LP87745 safety PMIC |
|---|---|---|---|
| Efficiency | Good (bucks) [E] | A bit lower if LDO rails are used (1.3 V LDO mode costs more heat) [E] | Similar to A [U] |
| Complexity | Lowest: one IC, one-to-one rail map | 4-6 regulators, more tuning | Higher (watchdog/ESM wiring) |
| Cost (prototype) | PMIC about $5 each at qty 1 [S] | Probably similar or lower [U] | Higher [U] |
| Availability | LP87524JRNFRQ1 Active, DigiKey 12-week lead, regional stock in the low thousands (snapshot) [S] | Many multi-source parts | Not checked |
| Thermal | Bucks + 1 V bypass lowest dissipation at the radar | LDO mode raises dissipation | n/a |
| RF-rail noise (ripple Table 7-2) | Needs LC filters as on the EVM; proven by TI's EVM | Needs the same filtering plus LDO PSRR checking | proven by TI (TIDA-010281) |
| PCB complexity | EVM layout is the template | More area | More area |
| Simulation support | Needs a TI/behavioural model, not confirmed [U] | Many vendors offer models | n/a |
| Risk | Single-source TI part; Q1 automotive part | Mismatch between chosen rail mode and the firmware | Overkill |

**Recommendation: Architecture A**, replicating EVM Rev G (LP87524J-Q1 with the EVM's LC filters and 1.0 V RF rail in LDO-bypass mode), because the rail set, currents and noise approach are verified by TI's own EVM. Keep B as a fallback if the PMIC is unavailable.

---

## 8. Component shortlist

Availability dates: stock/price snapshots from search results on 2026-12-03; they are cached and regional, not live quotes. Mouser stock was not confirmed for any part (rule: at least 2 major distributors, so this is a gap). SPICE: no manufacturer SPICE model was located for any listed part [U].

| Role | Manufacturer / MPN | Key specs | Package | Status / availability | Datasheet / docs |
|---|---|---|---|---|---|
| Radar SoC | TI **IWR6843ARQGALP** (tray; **ARQGALPR** = tape and reel) | See section 3; Tj -40..105 C; EIRP 16 dBm; EINF 9 dB | 180-ball FCBGA 15 x 15 mm, 0.8 mm pitch | Active; DigiKey 18-week lead; stock about 550-730 on regional snapshots; about $29-43 each [S] | SWRS237C: https://www.ti.com/lit/ds/symlink/iwr6843aop.pdf |
| PMIC (arch. A) | TI **LP87524JRNFRQ1** | 4 bucks 3.3 V/1.5 A, 1.2 V/1.5 A, 1.0 V/4 A, 1.8 V/2.5 A; VIN 2.8-5.5 V [V] | 26-pin VQFN (RNF) 4.5 x 4.0 mm | Active; DigiKey 12-week lead; about $5.28 at qty 1 [S] | SNVSAW2B: https://www.ti.com/document-viewer/LP87524J-Q1/datasheet |
| QSPI flash | Macronix **MX25R1635FZUIL0** (the EVM block diagram says MX25R1635; the exact suffix used on the EVM is not verified) | 16 Mbit, quad I/O | 8-USON 2 x 3 mm (alt. MX25R1635FM1IL0, 8-SOP) | DigiKey about 9,600 in stock on one snapshot [S]; one reel listing shows 0 stock | https://www.digikey.com/en/products/detail/macronix/MX25R1635FZUIL0/8416960 |
| USB-UART | Silicon Labs **CP2105** (as on EVM Rev G; exact suffix not verified) | Dual UART USB bridge | QFN (check suffix) | Not verified [U] | EVM guide SWRU546E |
| Crystal | 40 MHz, CL 8 pF typ, ESR at most 50 ohm, +/-200 ppm (or tighter), drive at least 200 uW | per Table 7-5 [V] | MPN not chosen | Select in circuit design | SWRS237C Sec 7.12.4 |
| Discrete alternatives (arch. B) | to be chosen and spec-checked in circuit design | Rail needs in section 3.1 | | [U] | |

Documents (all TI):
- IWR6843AOP datasheet SWRS237C (June 2025): https://www.ti.com/lit/ds/symlink/iwr6843aop.pdf
- 60 GHz mmWave sensor EVMs user's guide SWRU546E (AOPEVM Rev G, Section 4): https://www.ti.com/lit/ug/swru546e/swru546e.pdf
- EVM schematic/BOM SWRR166 (https://www.ti.com/lit/zip/swrr166), Altium design files SPRR418 (https://www.ti.com/lit/zip/sprr418), schematic/layout checklist SWRR197 [U: not opened]
- Thermal design guide for AOP sensors, SWRA672: https://www.ti.com/lit/swra672
- People counting design guide TIDUE71D: https://ti.com/document-viewer/lit/html/TIDUE71D/use-case-geometry-and-sensor-considerations-id-77756c08-381f-4f2b-b175-f6615b7047e0.html
- TI "3D People Counting Demo Configuration Parameters" slides: https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/1023/6683.3DPeoplecountingDemo_5F00_ConfigurationDetails.pdf
- TIDA-010281 (LP87745-based safety radar): [S] via https://www.we-online.com/en/components/icref/texas-instruments/LP87745-TIDA-010281-Buck
- IWR6843AOPEVM tool page (SDK 03.06.02.00-LTS listed): https://www.ti.com/tool/IWR6843AOPEVM
- FCC 15.255: https://www.ecfr.gov/current/title-47/part-15/section-15.255

SPICE references: none located for IWR6843AOP (not expected), LP87524J-Q1 or the other parts [U]. Plan for the simulation: behavioural radar load (current sources per rail), PMIC as a switching or averaged buck model, vendor ferrite and capacitor models (for example SimSurfing or the Murata/TDK libraries), and AC/noise analysis against Table 7-2.

---

## 9. Risks

| ID | Risk | Severity | Mitigation |
|---|---|---|---|
| R-1 | REQ-005 20 m cannot be met by TI reference chirp (Rmax 8.1 m) | Major | Re-tune per 4.3 Option A; field-test; consider relaxing REQ-005 or accepting REQ-006 change |
| R-2 | FCC: 16 dBm typical EIRP exceeds the 10 dBm general radar limit; the 14 dBm option needs 22.7 % on-time; conducted limit applicable to AOP unclear | Major | Back-off to about 10 dBm, or 61.0-61.5 GHz narrowband; compliance review; Q-5 |
| R-3 | Thermal: Tj limit 105 C vs 47 % duty at up to 50 C ambient | Major | Heatsink, thermal vias, duty limit, SWRA672, thermal simulation |
| R-4 | Rail mode mismatch: firmware must be configured for 1.0 V bypass vs 1.3 V LDO mode to match the hardware | Major | Check the demo/SDK LDO-bypass setting; follow EVM Rev G; datasheet refers to the firmware Interface Control document |
| R-5 | RF-rail ripple limits are tight (2-22 uVrms at 1.0 V) | Major | LC filters, simulation against Table 7-2, measurement |
| R-6 | Link margin at 20 m is only about 3-5 dB at FCC-compatible power; people at 20 m are not angularly resolvable | Medium | Field test; accept lower range or higher power via the 61.0-61.5 GHz route |
| R-7 | The reference config and tracker values come from secondary sources | Medium | Diff against the real Radar Toolbox cfg (Q-1) |
| R-8 | Supply chain: IWR6843AOP lead time 18 weeks and thin stock; Mouser unconfirmed | Medium | Order early; verify live stock |
| R-9 | Max tracks and angular resolution not documented in retrieved material | Medium | Q-1; field test |
| R-10 | No SPICE models found for the PMIC | Medium | Behavioural models or ask TI |

---

## 10. Unresolved questions

- Q-1: Extract the real `AOP_6m_default.cfg` (and the 3D People Tracking user guide) from the installed TI Radar Toolbox; confirm profile, frame period, fovCfg, trackingCfg fields (max tracks) and the TX back-off code.
- Q-2: Open SWRR166 and SPRR418: schematic (decoupling values, LC filters, crystal, USB bridge, UART mux), stack-up, via/trace rules, board size (REQ-017).
- Q-3: Size of the people-tracking firmware image versus 16 Mbit flash.
- Q-4: Extract LP87524J switching frequency, ripple and enable sequence; extract the IWR6843AOP SOP setup/hold and rail ramp timing table.
- Q-5: FCC interpretation for an on-package-antenna radar (conducted -10 dBm clause, 14 dBm duty option) and path to certification versus prototype-only use. Needs a test lab or the user's compliance contact.
- Q-6: Does the user accept REQ-006 resolution changing from 8.4 cm to about 26 cm, or REQ-005 being reduced, if 20 m is wanted?
- Q-7: Confirm the baud rates and UART channels used by the TI demo for the CLI and data ports.

## 11. Confidence assessment

- Rail voltages, currents, ripple table, sequencing statement, clock specs, boot modes, EIRP/EINF, power consumption: **high** (read directly from the datasheet).
- EVM architecture (PMIC, bridge, flash, crystal): **high** for the part families (EVM guide block diagram); **low** for exact suffixes and passive values.
- Chirp, resolution and range numbers: **medium-high** (they agree across the TI slide, TIDUE71 and the quoted profile line); frame rate and tracker fields **medium**; max tracks and angular resolution **low**.
- U-9 verdict: **high** that the reference chirp cannot reach 20 m; **low-medium** on the feasibility of 20 m with a re-tuned chirp (estimate only, +/-5 dB).
- FCC: **medium** (read through a summariser; needs a verbatim check).
- PCB (A-1): **medium-low** (no EVM design files read).
