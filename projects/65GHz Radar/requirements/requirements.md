# Requirements Specification — 65GHz Radar
Revision: 0.3 (G1 re-approved by user 2026-12-03: PCB patch arrays; REQ-001c clarified)

Purpose: short-range FMCW radar for detecting and tracking people.

| ID | Requirement | Value / Limit | Verification method | Source |
|---|---|---|---|---|
| REQ-001 | Radar sensor IC | TI IWR6843 (FCCSP, external antennas), single chip, 3TX/4RX | Review | User (rev 0.3) |
| REQ-001a | Antennas | PCB microstrip patch arrays (series-fed/phased sub-arrays) on low-loss RF substrate, 60–64 GHz, S11 ≤ −10 dB over the Mode F sampled band; Mode N: S11 ≤ −4 dB over its sampled band (round-trip edge loss absorbed by Mode N link margin, RES_003). Chirp start frequency calibrated per board (VNA on coupons, or corner-reflector scan if no VNA) | EM simulation + VNA measurement | User (rev 0.3) |
| REQ-001b | Antenna goal: range margin | Higher RX element gain than AOP to improve Far-mode (20 m) link margin; TX EIRP still ≤ 10 dBm | Link budget + EM sim + field test | User (rev 0.3) |
| REQ-001c | Antenna goal: angular resolution | Azimuth resolution finer than AOP ≤ 15° azimuth at broadside (14.3° expected; ~16.5° at ±30° accepted); elevation retained | Calculation + measurement | User (rev 0.3) |
| REQ-002 | Waveform | FMCW chirps | Review | User |
| REQ-003 | RF frequency band | 60–64 GHz | Datasheet / Review | User (accepted IC limit) |
| REQ-004 | Target type | People (moving and stationary) | Field test | User |
| REQ-005 | Maximum detection/tracking range | Two firmware-selectable modes: Mode N (near) ≈8 m per TI reference; Mode F (far) 20 m (people) | Calculation (radar range equation) + field test | User |
| REQ-006 | Range resolution | Mode N: ≈8.4 cm (TI reference). Mode F: ≈26 cm (≈18 MHz/µs slope) | Calculation | TI default |
| REQ-007 | Velocity range / resolution | Per TI 3D People Tracking reference config | Calculation | TI default |
| REQ-008 | Angular coverage / resolution | Per TI 3D People Tracking reference (az + el) | Datasheet / test | TI default |
| REQ-009 | Number of simultaneous tracked people | Per TI people tracking reference | Field test | TI default |
| REQ-010 | Update (frame) rate | Per TI people tracking reference | Review / test | TI default |
| REQ-011 | Processing & tracking location | On-chip (IWR6843 DSP + R4F), TI people tracking firmware; host only displays | Review | TI default |
| REQ-012 | Host interface | UART (config + data), via USB-UART bridge as on TI EVM | Review | TI default |
| REQ-013 | Input supply voltage | 5 V (USB / barrel, as TI EVM) | LTspice simulation | TI default |
| REQ-014 | Power-supply rails & noise | Per TI IWR6843AOP datasheet/PDN guidance (1.8 V, 3.3 V, 1.2 V RF/digital rails) | LTspice simulation | Datasheet |
| REQ-015 | Power consumption | Per TI EVM / datasheet power estimate |  Calculation / simulation | — |
| REQ-016 | Operating temperature | Indoor, 0 to +50 °C ambient (assumption A-4) | Calculation | — |
| REQ-017 | Board size / layers / enclosure / radome | TI IWR6843AOPEVM-style form factor and stack-up; no enclosure in rev 0.x | DRC / Review | TI default |
| REQ-018 | Regulatory | US: FCC Part 15.255; peak EIRP ≤ 10 dBm in all modes (TX back-off in chirp config) | Review | User |
| REQ-019 | Cost / quantity | Prototype qty (assumption A-5); no cost target | BOM review | Default |

## Assumptions
- A-1: SUPERSEDED (rev 0.3). PCB carries 60 GHz antennas and feed lines → hybrid stack-up with low-loss RF top layer (e.g. Rogers RO3003) required; fab must support it.
- A-2: LTspice simulation covers the power-supply/PDN, clock and interface circuits. RF performance (20 m range) is verified by radar-equation calculation using datasheet values and by field test, not by SPICE.
- A-3: People tracking uses TI's people-tracking (group tracker) reference software as the starting point.
- A-4: Indoor use, 0 to +50 °C ambient.
- A-5: Prototype quantity (1–5 boards); no cost target.
- A-6: "TI defaults" = TI 3D People Tracking reference design for IWR6843AOP (chirp config, tracker parameters, interface). Research must extract and cite the actual values.

## Open uncertainties
- U-1: RESOLVED — 60–64 GHz accepted (folder name kept as "65GHz Radar").
- U-2: RESOLVED — US (FCC 15.255).
- U-3..U-8: RESOLVED — TI defaults / assumptions A-4..A-6.
- U-9: RESOLVED 2026-12-03 — user chose two selectable modes (see REQ-005/006). Was: TI's reference people-tracking configs for the AOP may not reach 20 m (REQ-005). Research must confirm; if not, REQ-005 or the chirp config needs revisiting.
- U-10: FCC 15.255 rule text must be verified verbatim; certification path open (prototype first).
- U-11: Link margin for Mode F at 20 m with 10 dBm EIRP is thin (estimate ±5 dB); confirm by field test.
- U-12: RESOLVED 2026-12-03 — openEMS installed (~/opt/openEMS, venv python); verified on tutorial patch. Was: openEMS not installed on this machine; LTspice cannot verify antennas. Tool choice needed before G4.
- U-14: Per-board fc calibration required (RES_003); 60 GHz VNA availability unknown, so both coupon (VNA) and corner-reflector methods are planned.
- U-13: 60 GHz test equipment maybe available (university/lab): include S11 test coupons and launches on PCB.
