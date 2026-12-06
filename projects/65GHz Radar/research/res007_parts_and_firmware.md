# RES_007 Parts and firmware research (CP-1, PARTS-1 lands, FW-1, L-2)

Project: 65GHz Radar. Revision 0.5-draft. Task RES_007. Agent: research-engineer. Date: 2026-12-06.

Legend: **[V]** = verified by me from the cited document (opened and read). **[V-mirror]** = read in a third-party mirror of the manufacturer document. **[U]** = not confirmed. **[E]** = my estimate or inference, not from a document.
Access note: silabs.com, e2e.ti.com, sameskydevices.com/cuidevices.com, mouser.com and digikey.com returned 403 or timed out from this machine. Where that blocked a primary source it is stated.

---------------------------------------------------------------------

## 1. CP-1 CP2105-F01-GM (QFN-24, 4 x 4 mm)

Source of the pin data: Silicon Labs CP2105 datasheet **Rev. 1.2 (9/21)**, Table 7 and Figure 2, read from the mirror https://cdn.components.ru/media/PDF/3865818.pdf **[V-mirror]**. The official URL https://www.silabs.com/documents/public/data-sheets/cp2105.pdf returned HTTP 403 (not opened). Cross-checked pin numbers against Figure 2 (pinout, datasheet p.9) and Table 11 (p.13) inside the same document; they agree. Mouser and alldatasheet were not needed (mouser timed out).

### 1.1 Full pin table (datasheet Table 7, pp.7-8; Figure 2 p.9) [V-mirror]

| Pin | Name (default GPIO-mode name / modem-mode name) | Type | Notes from datasheet |
|---|---|---|---|
| 1 | SUSPEND_SCI (active low) / RI_SCI | D Out / D In | May be left unconnected |
| 2 | GND | - | Must be tied to ground |
| 3 | D+ | D I/O | USB D+ |
| 4 | D- | D I/O | USB D- |
| 5 | VIO | Power In | I/O supply, 1.8 V to VDD |
| 6 | VDD | Power In / Power Out | Supply in, or regulator output (3.45 V typ) |
| 7 | REGIN | Power In | 5 V input of the on-chip regulator |
| 8 | VBUS | D In | USB VBUS sense input |
| 9 | RST (active low) | D I/O | Open-drain output of POR/VDD monitor; external low resets |
| 10 | CTS_ECI | D In | May be left unconnected |
| 11 | RTS_ECI | D Out | May be left unconnected |
| 12 | RXD_ECI | D In | ECI UART receive (into CP2105) |
| 13 | TXD_ECI | D Out | ECI UART transmit (out of CP2105) |
| 14 | GPIO.1_ECI / DSR_ECI | D I/O / D In | May be left unconnected |
| 15 | GPIO.0_ECI / DTR_ECI | D I/O / D Out | May be left unconnected |
| 16 | NC / DCD_ECI / VPP | - / D In / Special | Leave open unless ROM is programmed; VPP needs 4.7 uF to GND for ROM programming |
| 17 | SUSPEND_ECI (active low) / RI_ECI | D Out / D In | May be left unconnected. The datasheet text for RI_ECI says "Standard Comm Interface", which is a typo in Table 7; Table 11 (p.13) assigns pin 17 to the ECI |
| 18 | CTS_SCI | D In | May be left unconnected |
| 19 | RTS_SCI | D Out | May be left unconnected |
| 20 | RXD_SCI | D In | SCI UART receive (into CP2105) |
| 21 | TXD_SCI | D Out | SCI UART transmit (out of CP2105) |
| 22 | GPIO.2_SCI / DSR_SCI | D I/O / D In | May be left unconnected |
| 23 | GPIO.1_SCI / DTR_SCI | D I/O / D Out | May be left unconnected |
| 24 | GPIO.0_SCI / DCD_SCI | D I/O / D In | May be left unconnected |
| EP (bottom pad) | GND "(optional)" | - | Figure 2 labels the centre pad "GND (optional)"; the datasheet gives no electrical requirement beyond that |

Pin 1 is at the top-left (dot) in Figure 2; pins 1-6 left side top to bottom, 7-12 bottom left to right, 13-18 right side bottom to top, 19-24 top right to left.

Section 6 (p.12) [V-mirror]: "known as the Enhanced Communications Interface (ECI) and Standard Communications Interface (SCI)". TXD/RXD directions are from the CP2105 side (TXD = output of CP2105). So CP2105 TXD_x goes to the target's RX, CP2105 RXD_x to the target's TX.

### 1.2 ECI vs SCI

| | ECI (Enhanced) | SCI (Standard) | Source |
|---|---|---|---|
| TXD / RXD pins | 13 / 12 | 21 / 20 | Table 7 [V-mirror] |
| Data bits | 5, 6, 7, 8 | 8 only | Table 10 p.12 [V-mirror] |
| Stop bits | 1, 1.5, 2 | 1 | Table 10 [V-mirror] |
| Parity | none, even, odd, mark, space | none, even, odd | Table 10 [V-mirror] |
| Baud rate | 300 bps to 2.0 Mbps (any value) | fixed list 2400 ... 921600 | Table 10 [V-mirror] |
| FIFO | 320 B RX/TX | 288 B RX/TX | datasheet p.1 [V-mirror] |
| GPIO pins | 2 (GPIO.0/1_ECI) + SUSPEND | 3 (GPIO.0/1/2_SCI) + SUSPEND | Table 11 p.13 [V-mirror] |

Implication for UART-1 [E]: the SCI ceiling of 921600 bps equals the usual TI data-port rate (921600); the ECI supports faster rates if the image is changed. The 115200 CLI port works on either.

### 1.3 Enumeration

- Linux: the in-tree driver cp210x.c treats **USB interface 0 as ECI and interface 1 as SCI** (code comments `/* ECI */` for interface 0 with `use_actual_rate` and max 2 000 000; `/* SCI */` for interface 1 with min 2400; ECI has 2 GPIOs, SCI has 3). Source: https://raw.githubusercontent.com/torvalds/linux/master/drivers/usb/serial/cp210x.c **[V]** (read through a summarising fetch tool, so quoted lines are the tool's extraction; recommend a human grep of `cp210x_interface_num` to confirm).
- Linux device names: no document states that ECI is always `/dev/ttyUSB0`. The usb-serial core numbers ttyUSBn in probe order, which normally follows interface order, so ECI is usually the lower number **[E]**. Do not rely on it. Use the udev symlinks, which encode the interface number: `/dev/serial/by-id/usb-Silicon_Labs_CP2105_Dual_USB_to_UART_Bridge_Controller_<serial>-if00-port0` = interface 0 = ECI, `...-if01-port0` = interface 1 = SCI **[E: standard udev naming, not read from a document; verify with `ls -l /dev/serial/by-id/` on first plug-in]**. Cross-check with `udevadm info -a -n /dev/ttyUSBx | grep bInterfaceNumber`.
- Linux needs no extra driver: https://learn.adafruit.com/adafruit-cp2105-friend-usb-to-dual-uart-serial-converters/overview [V, vendor page, says no driver needed on Linux, driver from Windows Update on Windows].
- Windows: datasheet Section 11.1 (p.20) [V-mirror]: with the VCP driver the CP2105 "appear[s] ... as two COM ports". Device Manager names are reported as "Enhanced COM Port" and "Standard COM Port" by a third-party driver database (https://treexy.com/products/driver-fusion/database/ports-com-lpt-serial/silicon-labs/) **[U]**, and Adafruit labels the two ports "Enhanced" and "Standard". COM numbers are assigned by Windows and are not fixed; identify them by the Device Manager name. Silicon Labs states the Universal Windows Driver covers Windows 10 1803 and later (https://www.silabs.com/documents/public/release-notes/CP210x_Universal_Windows_Driver_ReleaseNotes.txt, via search summary, **[U]** not opened).
- AN571 (https://www.silabs.com/documents/public/application-notes/AN571.pdf) would give the descriptor-level mapping; it returned 403 so interface-number evidence is the Linux driver only.

### 1.4 Other CP-1 items resolved by the same datasheet [V-mirror]

- Absolute max (Table 1, p.4): VDD/VIO max 4.2 V; RST/GPIO/UART pins -0.3 V to 5.8 V (VIO >= 2.2 V) or VIO + 3.6 V; **VBUS max 5.8 V (VDD >= 3.0 V) or VDD + 3.6 V when VDD not powered**.
- Voltage regulator (Table 5, p.5): input range 3.0 to 5.25 V; output 3.3 / 3.45 / 3.6 V at 1-100 mA; VBUS detection threshold 2.5 V min; bias current 120 uA max. Max regulator current 100 mA including the CP2105 itself.
- Operating: VDD 3.0-3.6 V, VIO 1.8 V to VDD, -40 to +85 C, supply current 17 mA typ / 18.5 mA max (Table 2).
- REGIN/VBUS (Figures 8 and 9, pp.18-19): bus-powered: REGIN and VBUS both to USB VBUS, VDD gets the 3.45 V regulator output, 1 uF on REGIN, 1-5 uF + 0.1 uF on VDD. Self-powered with regulator bypassed: REGIN tied to VDD (3.0-3.6 V). **If VBUS (pin 8) is 5 V while VDD is unpowered, a divider is required: the datasheet shows 24 k (to VBUS) / 47 k (to GND) in Figure 9 Note 5 ("optional").** For this board (VBUS to REGIN/VBUS, VIO from 3.3 V Buck0 that comes up 5 ms later) this matters: while VDD is unpowered, VBUS may only reach VDD + 3.6 V, which is a defined absolute-maximum condition, but the datasheet says a divider is required in the self-powered case. Datasheet text p.18: "if REGIN may be unpowered while VBUS is 5 V, a resistor divider shown in Note 5 of Figure 9 is required".
- ESD: datasheet recommends avalanche TVS compatible with full-speed USB, e.g. Littelfuse SP0503BAHT (Note 1).
- RST: external pull-up "not required" (Note 2), VPP (pin 16) needs 4.7 uF only for ROM programming (Note 4).
- VDD ramp time on power-on max 1 ms (Table 4).

### 1.5 QFN-24 land pattern and package (datasheet Tables 8, 9, pp.10-11) [V-mirror]

- Body 4.00 x 4.00 BSC, height 0.70-0.80, pitch 0.50, lead width b 0.18-0.30 (0.25 typ), lead length L 0.30-0.50, exposed pad D2/E2 2.55-2.80 (2.70 typ).
- Land pattern (IPC-7351 based): C1 = C2 = 3.90 to 4.00 mm (pad centre-to-centre pair spacing), E = 0.50 BSC, X1 (pad width) 0.20-0.30, Y1 (pad length) 0.65-0.75, X2 = Y2 (centre pad) 2.70-2.80.
- Notes: NSMD pads with at least 60 um mask clearance; stencil 0.125 mm laser-cut; 1:1 apertures on perimeter pads; centre pad paste: **2 x 2 array of 1.10 x 1.10 mm openings on 1.30 mm pitch**.

Critical finding for the exposed pad: the pad is labelled "GND (optional)" in Figure 2. PCB team: connect to GND (as the project already does) and use the 2x2 paste pattern.

---------------------------------------------------------------------

## 2. PARTS-1 land patterns

| Part | Result | Source | Status |
|---|---|---|---|
| MX25R1635F USON-8 (Z-UI...) | package outline only, **no land pattern in datasheet** | Macronix Rev 1.6 (12-Dec-2018) p.81 | [V] outline; land [U] |
| PJ-202AH | **not obtained** | - | [U] |
| Coilcraft XGL4020 | land pattern obtained | Coilcraft Doc 1529-3 rev 02/19/26 | [V] with one geometric inference |
| Murata DFE252012F | **not obtained** | - | [U] |
| Bourns SRP4021HMT | land pattern obtained | Bourns datasheet | [V] with one geometric inference |

### 2.1 Macronix MX25R1635F, 8-land USON (2x3 mm) [V]

Source: https://www.macronix.com/Lists/Datasheet/Attachments/8702/MX25R1635F,%20Wide%20Range,%2016Mb,%20v1.6.pdf, section 19-3, p.81 (Rev. 1.6, P/N PM2161). The "ZUI" in MX25R1635FZUIx0 is the 8-land USON (2x3 mm) order code (DigiKey and LCSC list MX25R1635FZUIL0 / ZUIH0 as 8-USON (2x3), 8-UFDFN exposed pad: https://www.digikey.com/en/products/detail/macronix/MX25R1635FZUIL0/8416960, via search summary). Doc title on the drawing: "Package Outline for USON 8L (2x3x0.6MM, LEAD PITCH 0.5MM)".

| Symbol | Min | Nom | Max (mm) |
|---|---|---|---|
| A (height) | 0.50 | 0.55 | 0.60 |
| A1 | 0 | 0.035 | 0.05 |
| b (lead width) | 0.20 | 0.25 | 0.30 |
| D (body) | 1.90 | 2.00 | 2.10 |
| E (body) | 2.90 | 3.00 | 3.10 |
| e (pitch) | - | 0.50 | - |
| L (lead length) | 0.40 | 0.45 | 0.50 |
| L1 | 0 | - | 0.15 |
| L3 | 0.30 | 0.40 | 0.50 |
| D1 (exposed pad width) | 1.50 | 1.60 | 1.70 |
| E1 (exposed pad length) | 0.10 | 0.20 | 0.30 |

The datasheet shows the leads as 4 per long side (pins on the 2.0 mm-wide ends), with a narrow exposed pad strip (E1 = 0.10-0.30 mm tall by D1 = 1.50-1.70 mm wide) between the two lead rows. Note on the drawing (verbatim sense): the exposed metal pad should be left floating or connected to the same ground as the GND pin of the package; do not connect it to any other voltage or signal; avoid placing vias or traces under it.

**No recommended land pattern is given in Rev 1.6.** An LCSC page claims to show "an 8-USON package drawing with dimensions and a land pattern" (https://www.lcsc.com/datasheet/C152595.pdf) but I could not read dimensions from it [U]. Estimate [E]: pads about 0.25 wide x 0.65-0.70 long on 0.50 pitch, extending about 0.2 mm beyond the lead tip; use the IPC-7351 DFN/SON generator for the L = 0.40-0.50 / b = 0.20-0.30 values above, and the footprint from the manufacturer's CAD download (Macronix) if available. Do not use the estimate as a verified footprint.

Rev-1.6 caveat: a later revision may exist; ordering code "ZUI" height listed by Arrow as 0.52 mm (not verified).

### 2.2 CUI / Same Sky PJ-202AH [U]

Not obtained. Same Sky PDF (https://www.sameskydevices.com/product/resource/pj-202ah.pdf) and footprint pages returned 403; the Master Electronics datasheet link only redirects to the same host. Footprint links found: https://www.sameskydevices.com/product/resource/masterpcbfootprint/pj-202ah and https://www.cuidevices.com/product/resource/e-sonic3dmodel/pj-202ah (both not opened). Only mechanically useful statements found in listings: 2.0 mm centre pin, kinked pins, horizontal, through-hole, 24 V DC, 5 A (https://masterelectronics.com/en/same-sky-(formerly-cui-devices)/pj202ah-52142039.html, via fetch summary). **Conflict:** a DigiKey snippet lists "2.10 mm ID (0.083"), 5.50 mm OD (0.217")" while the Master listing gives "2.0 x 6.5 mm"; the connector's pin size is not settled **[U]**. Action for the human: download the PJ-202AH datasheet from sameskydevices.com (a browser works where this machine did not) and read the PCB layout drawing; the part's footprint must not be accepted without it.

### 2.3 Coilcraft XGL4020 [V]

Source: https://www.coilcraft.com/pdfs/xgl4020.pdf, Document 1529-3, Revised 02/19/26 (page read as an image). Drawing labelled "Recommended Land Pattern", dimensions in inches / mm:

- Pad width (along the long axis between pads): 0.038 in / **0.98 mm**
- Pad length: 0.134 in / **3.40 mm**
- Pad pitch (centre to centre) label: 0.093 in / **2.37 mm** (dimension arrow at the top of the drawing)
- Component body: 0.157 +/- 0.012 in = 4.0 +/- 0.3 mm square, height 0.083 in / 2.10 mm max; terminal width across 0.128 in / 3.25 mm typ; terminal foot 0.032 +/- 0.002 in / 0.82 +/- 0.05 mm with 0.062 +/- 0.010 in / 1.57 +/- 0.25 mm between feet.

**Inference [E]:** I read the 2.37 mm label as the pad centre-to-centre pitch (which gives a 1.39 mm gap between pads and an outer span of 3.35 mm), because the feet (0.82 mm wide, 1.57 mm apart, outer span about 3.2 mm) then land inside the 0.98 mm pads. Reading 2.37 as the gap would make pads larger than the part. The drawing shows the dimension arrows at the pad centres; confirm in Coilcraft's footprint (https://www.coilcraft.com/en-us/products/power/shielded-inductors/molded-inductor/xgl/xgl4020/) before layout.
Electrical (same document, p.1, 20 % tolerance): the project part is not stated here; for reference XGL4020-471ME_ 0.47 uH: DCR 4.2 / 5.1 mohm typ / max, Isat (20 % drop) 9.7 A, Irms (40 C rise) 19.7 A, SRF 95 MHz [V].

### 2.4 Murata DFE252012F [U]

Not obtained. The Murata datasheet I could open (DFE252012F-R33M=P2, last updated 2017/11/02, from https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/DFE252012F_2D00_R33M-datasheet.pdf) is a 2-page typical-spec sheet that contains no land pattern: body 2.5 +/- 0.2 x 2.0 +/- 0.2 x 1.2 mm max, terminal length 0.6 +/- 0.2 mm, size code 1008 (2520), metal alloy shield, -40 to +125 C, 20 V DC absolute max [V]. (Its numbers are for -R33M: Isat 7.6 A, Itemp 5.1 A, DCR 19 mohm max; they are not the R47M values.) The Murata reference specification with "Recommended Land Pattern" for DFE252012F was not found; the sibling DFE252012PD reference spec (https://www.mouser.com/datasheet/2/281/reference_specification_DFE252012PD-1101036.pdf) timed out and is a different series. Footprint candidates exist on SnapMagic (https://www.snapeda.com/parts/DFE252012F-4R7M=P2/Murata%20Electronics%20North%20America/view-part/) but dimensions were not shown. Action: obtain the DFE252012F-R47M=P2 reference specification from murata.com (Product Search, tab "Reference Specification") and read the land pattern.

### 2.5 Bourns SRP4021HMT [V]

Source: https://www.bourns.com/docs/Product-Datasheets/SRP4021HMT.pdf (page 1, "Recommended Layout"). Dimensions in mm (inches):

- Pad width: **3.5 (0.138)**
- Overall outer span across both pads: **5.2 (0.205)**
- Gap between pads: **2.2 (0.087)** (labelled on the left, between pad inner edges)
- Implied pad length = (5.2 - 2.2) / 2 = **1.5 mm** [E, arithmetic from the three labels]
- Body: 4.1 +/- 0.2 x 4.0 +/- 0.3 (4.2 +/- 0.3 overall) x 1.9 +/- 0.2 mm max height; terminals 3.0 +/- 0.2 wide, 0.8 +/- 0.2 long on the side, 1.0 +/- 0.3 under the body.
- Electrical (-R47M, @25 C): 0.47 uH +/- 20 %, SRF 86 MHz ref, DCR 6 / 7 mohm typ / max, Irms 13 A, Isat 11 A (30 % drop), -40 to +125 C [V].
Note: the SRP4020TA datasheet in docs/datasheets/ is a different series (same 5.2 mm outer span, 2.4 mm gap); do not use it as the SRP4021HMT footprint.

---------------------------------------------------------------------

## 3. FW-1 RF LDO bypass and PA LDO in the 3D people tracking build

### 3.1 Answer

The setting is **not a CLI command**. It is a firmware source setting: the mmWave Link API `rlRfSetLdoBypassConfig()` called with an `rlRfLdoBypassCfg_t`. In TI's demo code it lives in `mss_main.c` as a global `gRFLdoBypassCfg` and is sent in `MmwDemo_openSensor()` on first open, before `MMWave_open()`. I found no CLI keyword for it (no `ldoBypass`/`rfLdo` command in any source I could open) **[U: absence not proven; I could not open the TI SDK or the Radar Toolbox source]**.

For this board (1.0 V fed externally on VIN_13RF1/VIN_13RF2 and on VOUT_PA) the setting required is:

```c
rlRfLdoBypassCfg_t gRFLdoBypassCfg =
{
    .ldoBypassEnable   = 3, /* bit0 = RF LDO bypass (1.0 V RF supply); bit1 = PA LDO input disable (1.0 V fed on VOUT_PA) */
    .supplyMonIrDrop   = 1, /* 3 % IR drop, per TI demo comment (see 3.3) */
    .ioSupplyIndicator = 0, /* 3.3 V IO supply */
};
...
retVal = rlRfSetLdoBypassConfig(RL_DEVICE_MAP_INTERNAL_BSS, (rlRfLdoBypassCfg_t*)&gRFLdoBypassCfg);
```

`ldoBypassEnable = 3` (both bits set) is the value for "1.0 V on both RF supplies, PA LDO disabled, VOUT_PA fed from the outside". Value 0 (internal LDOs active, 1.3 V RF rail) is the wrong setting for this board. Value 2 (as floated in a TI forum reply) leaves the RF LDO active and is not applicable [U, secondary source].

### 3.2 Evidence and its quality

1. **Hardware requirement from the device datasheet [V].** IWR6843 SWRS219F Section 7.6, Table 7-1 (1.3 V rail row, footnote 1): the rail can be "1 V in internal LDO bypass mode" on VIN_13RF1/VIN_13RF2 (LDO output pin VOUT_PA); "Three simultaneous transmitter operation is supported only in 1-V LDO bypass and PA LDO disable mode. In this mode 1V supply needs to be fed on the VOUT PA pin." URL: https://www.ti.com/document-viewer/lit/html/SWRS219F/GUID-CFDCD205-15C9-4C2A-B4BA-396C39CC2491 (read through a summarising fetch; the same file is at docs/datasheets/IWR6843_datasheet.pdf for the human to confirm).
2. **API and code location [V-mirror].** RadarML firmware (a copy of the TI mmWave demo for xWR18xx): https://raw.githubusercontent.com/RadarML/firmware/main/xwr18xx/mss/mss_main.c contains the global `gRFLdoBypassCfg` above with `.ldoBypassEnable = 3, /* 1.0V RF supply 1 and 1.0V RF supply 2 */`, `.supplyMonIrDrop = 1, /* IR drop of 3% */`, `.ioSupplyIndicator = 0, /* 3.3 V IO supply */`, headed by a comment "set LDO bypass since the board has 1.0V RF supply 1 and 1.0V RF supply 2. Please update this API if this assumption is not valid else it may DAMAGE your board!" It is called in `MmwDemo_openSensor(bool isFirstTimeOpen)` only when `isFirstTimeOpen == true`, before `MMWave_open()`, and a non-zero return aborts with an error. This is the xWR1843BOOST demo, not the 6843 people tracking project: **the 3D people tracking non-AOP source was not opened, so I cannot state its shipped default.**
3. **Bit meaning [U, secondary].** From the `rl_sensor.h` header comment as quoted in TI E2E threads (not opened here, e2e returned 403; accessed only via search-result summaries): bit 0 = RF LDO bypass, set to 1 only when a 1.0 V RF supply is provided (0 = default, 1.3 V); bit 1 = PA LDO input disable, for the 3-TX use case when VIN_RF2 is shorted to VOUT_PA. Threads: https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/956831/iwr6843aopevm-ldobypassenable-settings-for-evm-and-lab-code and https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1171420/iwr6843aop-rlrfsetldobypassconfig-in-the-people-counting-lab. These report TI confirming `ldoBypassEnable = 3` with `supplyMonIrDrop = 1` for the xWR6843AOP EVM (which feeds 1.0 V externally and ties VOUT_PA). Independent consistency: the TI AWR2243 programming guide (SWRU553A, https://ti.com/document-viewer/lit/html/SWRU553A/ldo-bypass-requirement-id-d6ce62af-2836-4a08-9d5f-8922d62ce6a4 [V]) says that on a board with 1.0 V RF rails and VOUT_PA tied to the RF2 rail one must select "RF LDO Bypass Enable" and "PA LDO I/P Disable" via `RfLdoBypassConfig(0x3)`, "For best performance and to prevent damage to the device". That is a different device (AWR2243) and the mmWave Studio call, but it uses the same value for the same wiring.
4. **A hazard in the people-counting labs [U, secondary].** A TI E2E thread summary (956831) states the older `68xx_3D_people_counting` lab sets `.ldoBypassEnable = 0` with a comment "1.0V RF supply 1 and 1.0V RF supply 2" (a comment/value mismatch the poster calls wrong), and that `overhead_3d_people_counting` does not call the function at all. A different mirror of the 68xx 3D people count code (https://git.efi.th-nuernberg.de/gitea/daunerha63582/3D_people_count_68xx_mss) was reported to use 0 but the page needed a login so I could not open it. **Treat the shipped default in the Radar Toolbox 3D people tracking image as unknown and probably 0 or absent; it must be checked in the actual source tree and changed to 3.**
5. **No readback.** TI statement (via E2E summary): there is no API to read the LDO configuration back; only the return value of `rlRfSetLdoBypassConfig` (0 = success) can be checked **[U, secondary]**.

### 3.3 Fields and open points

- `supplyMonIrDrop`: demo comment says 1 = "IR drop of 3 %" [V-mirror, comment only]. The project's PDN-5 criterion (min 0.955 V at the balls, i.e. 4.5 % droop) is looser than 3 %; the RF supply monitor threshold derived from this field is not documented in anything I read. **Open: ask TI / read the mmWave Link API doc whether `supplyMonIrDrop` 1 vs 0 changes the monitor limits and whether 3 % is right for the real PDN.** A project using 0 appears in https://raw.githubusercontent.com/azinke/mmwave/main/mimo.c (also `ldoBypassEnable = 3`, comment "RF LDO disabled, PA LDO disabled") [V-mirror].
- `ioSupplyIndicator`: 0 = 3.3 V IO (demo comment), board IO is 3.3 V, so 0.
- Ordering: the call is made before the radar RF is powered up/`MMWave_open` and only on the first open; if the image reopens after a low-power cycle the bypass is not resent (code path `isFirstTimeOpen`). The project uses no low-power mode today.
- Requirement for the bring-up plan (docs/bringup_procedure.md H5, "FW-1 LDO bypass confirmed for the image"): the engineering reference should be the `mss_main.c` of the exact image, showing `ldoBypassEnable = 3`, plus the boot log line `Debug: Sending rlRfSetLdoBypassConfig with 3 1 0` if the image keeps that print (it exists in the RadarML copy; unknown for TI's 6843 tree).
- Reference design cross-check: TI's SWRA577A (power management for xWR1xxx with LP87524J-Q1, https://www.ti.com/document-viewer/lit/html/SWRA577A/GUID-0010D3F7-3CD5-4F1C-8904-65488A2D2933) was not opened in full; the design guide TIDUED6B that I did open (https://www.ti.com/lit/ug/tidued6b/tidued6b.pdf) is a CC1352 people counting design and contains no LDO bypass statement in the pages I read (pp.8-13). I did not find the specific TI "xWR6843 with LP87524J" reference-design document the board follows; **[U] whether TI's reference states the software setting.**

---------------------------------------------------------------------

## 4. L-2 Vishay IHLP-1616AB-1A, R47 suffixes M1A, M11, MA1

Documents read (Vishay datasheets, images read by me) **[V]**:
- IHLP-1616AB-1A, "IHLP Automotive Inductors, Low DCR Series", Document 34236: https://www.vishay.com/docs/34236/ihlp-1616ab-1a.pdf
- IHLP-1616AB-11, "IHLP Commercial Inductors, Low DCR Series", Document 34194: https://www.vishay.com/docs/34194/ihlp-1616ab-11.pdf
- IHLP-1616AB-A1, "IHLP Automotive Inductors, High Saturation Series", Document 34235: https://www.vishay.com/docs/34235/ihlp-1616ab-a1.pdf
(each shows "Revision: 30-Sep-2026" in the page footer when opened today).

### 4.1 Results for 0.47 uH (R47), +/- 20 %, 100 kHz, 0.25 V, 0 A

| Series suffix (ordering code ...ER47M??) | Datasheet | DCR typ (mohm) | DCR max (mohm) | Heat rating Irms DC typ (A, dT = 40 C) | Isat DC typ (A, L drops ~20 %) | SRF typ (MHz) | Rated voltage |
|---|---|---|---|---|---|---|---|
| **M1A** (IHLP-1616AB-1A) | 34236 | 19 | 21 | 6.0 | **5.7** | 117 | 40 V |
| **M11** (IHLP-1616AB-11) | 34194 | 19 | 21 | 6.0 | **5.7** | 117 | 40 V |
| **MA1** (IHLP-1616AB-A1) | 34235 | 20.0 | 22.0 | 5.0 | **13.0** | 101 | 50 V |

Common to all three: size 1616, dimensions identical on all three datasheets: 4.06 +/- 0.254 mm (0.160 in) wide x 4.45 +/- 0.254 mm (0.175 in) long x **1.20 mm max** (0.047 in) high, terminal 2.0 +/- 0.05 mm wide x 0.76 +/- 0.30 mm; "Typical Pad Layout" labels 0.222 in [5.639 mm], 0.090 in [2.286 mm] and 0.076 in [1.930 mm]. **[E: my reading of a small drawing]** 5.639 mm = outer span across both pads, 1.930 mm = pad length along that axis, 2.286 mm = pad height across it (just over the 2.0 mm terminal width), which leaves a gap of 1.779 mm between pads. Confirm against Vishay's drawing before layout; operating range -55 to +125 C; AEC-Q200 qualified for the -1A and -A1 series (the -11 series is "Commercial" and is not stated as AEC-Q200 in what I read).

### 4.2 Do the suffixes differ only in packaging?

**No.** The suffix is the **series code**, not the packaging code. The Vishay global part number is `IHLP 1616AB EK R47 M A1` = family, size, **package code** (EK = tape and reel, 4800 pcs on 13-inch reel; ER = tape and reel, 4000 pcs on 13-inch reel), inductance, tolerance (M = +/-20 %), **series** (1A, 11 or A1). In all three datasheets the "Package Code Options" table lists only EK and ER. So:
- M1A vs M11: **identical electrical table for every value and identical dimensions**; they differ in series grade: 1A is the AEC-Q200 automotive version (document title "Automotive Inductors") and 11 is the commercial version. Same Isat, DCR, SRF.
- MA1 is a **different, electrically different series** (High Saturation): Isat 13.0 A vs 5.7 A, heat rating 5.0 A vs 6.0 A, DCR 20/22 vs 19/21 mohm, SRF 101 vs 117 MHz, rated voltage 50 V vs 40 V. It is not a drop-in packaging variant; it is a better choice where saturation margin matters (higher Isat, similar DCR) but lowers Irms.

Part-number consequence for the BOM [V]: `IHLP1616ABER47M1A`, `IHLP1616ABER47M11` and `IHLP1616ABER47MA1` differ in series (and reel size follows from EK/ER, which the BOM chooses). Distributor listings also show the Vishay part numbers with "ERR47" (e.g. IHLP1616ABERR47M1A at Octopart https://octopart.com/part/vishay/IHLP1616ABERR47M1A, via search); this is the ER package code + R47 inductance. **[E]** if the project BOM writes "ER47" or "R47" alone, check which form is the orderable code; the global part number in the datasheet is `IHLP1616AB` + `ER` + `R47` + `M` + `1A`.

---------------------------------------------------------------------

## 5. Open items and recommended next action

| ID | Item | Owner | Action |
|---|---|---|---|
| CP-1 | Confirm pin table against the official Silicon Labs PDF | human / pcb-engineer | Download https://www.silabs.com/documents/public/data-sheets/cp2105.pdf in a browser; compare Table 7 (Rev 1.2 mirror used here). Add the VBUS divider (24 k / 47 k) decision for the board |
| CP-1 | Windows COM names, descriptor mapping (AN571) | human | First plug-in: Device Manager names and `ls -l /dev/serial/by-id/` |
| PARTS-1 | PJ-202AH land pattern (hole sizes, pin size 2.0 vs 2.1 mm) | human | Download Same Sky PJ-202AH datasheet; **blocking for the footprint** |
| PARTS-1 | DFE252012F-R47M=P2 land pattern | human | Murata Reference Specification; **blocking** |
| PARTS-1 | MX25R1635F USON-8 pads | pcb-engineer | Use Macronix CAD footprint or IPC generator from the outline in 2.1; exposed pad GND or float, no vias |
| PARTS-1 | XGL4020 pitch interpretation | pcb-engineer | Confirm 2.37 mm is pitch (gap 1.39 mm) against the Coilcraft footprint |
| FW-1 | 3D people tracking non-AOP source default and CLI | circuit-designer / firmware owner | Open `mss_main.c` of the exact Radar Toolbox 3D people tracking project; set `ldoBypassEnable = 3` in `gRFLdoBypassCfg`; rebuild; record the source line as H5 evidence |
| FW-1 | `supplyMonIrDrop` meaning | research / TI | TI E2E query or mmWave Link API doc |
| L-2 | Pick series | circuit-designer | M1A and M11 are electrically identical; M1A is AEC-Q200. MA1 has 13 A Isat but 5.0 A Irms; choose by the actual L3/L4 current. Update BOM to show the series code explicitly |

Confidence: CP-1 pin table high (read from the datasheet itself, mirror, consistency-checked internally); enumeration order high for Linux interface numbering (kernel source) and medium for ttyUSB numbering; Windows names low. Land patterns: Coilcraft and Bourns medium-high (drawings read, geometric reading noted), Macronix outline high but land pattern missing, PJ-202AH and Murata not obtained. FW-1: the hardware requirement and the API are well supported; the exact shipped value in TI's 6843 3D people tracking tree is unconfirmed; the bit semantics rest on TI forum quotes (e2e unreachable). L-2 high (three datasheets read).
