# Manual routing guide: the 9 unconnected nets (PCB_004)

Board `kicad/pcb/radar65.kicad_pcb`, revision 0.5-draft. Coordinates are in mm, KiCad page origin, as listed in `verification/drc_report.json`.

## 0. Setup (do this once)

1. Close KiCad, then `git pull`. Open `kicad/pcb/radar65.kicad_pro` and then the PCB editor.
2. **Board Setup → Design Rules → Custom Rules.** Confirm the file loads with no error. Since PCB_004 it uses `mm` units, and the "U1 BGA escape" rule (0.10 mm) must be listed.
3. **Interactive router** (Preferences → PCB Editor → Interactive Routing, or the router toolbar):
   - mode **Shove**
   - "Optimize pad connections" on
   - "Fix all segments on click" on
4. **Track widths:** add **0.15 mm** (the default) and **0.10 mm**. Use 0.10 mm only inside the U1 escape area (the `U1_ESCAPE` rule area around the BGA). Use 0.15 mm everywhere else.
5. **Vias:** use the standard **0.40 / 0.20 mm** through via. The 0.35 mm via-in-pad is for U1 pads only.
6. **Layers:**

| Layer | Use |
|---|---|
| F.Cu | signals, RF |
| In1 (L2_GND_RF) | **no routing**, solid GND under RF |
| In2 (L3_SIG_PWR) | inner routing layer |
| In3 (L4_PWR) | power plane; short stubs only if unavoidable |
| In4 (L5_GND) | **no routing** |
| B.Cu | signals |

7. **Never route near the RF area.** Keep every route away from the antenna/GCPW region and the mask-free RF areas (the 199 solder_mask_bridge items).
8. **Inspect each net before you route it.** Click the loose end and press **`** (highlight net), then press **Ctrl+Shift+N** (find) on the target pad.
9. **After each net, run DRC** (Inspect → DRC, "Test for parity" ticked). Fix any new clearance error before moving on, then **save**.

When a route is blocked, the usual fix is **shove first**. Drag the blocking track with **D** (drag 45°). Low-speed nets you can move freely: SOP0/1, UART_CLI_TX, UART_DATA_TX, NERROR_*, PMIC I2C. Do **not** move USB_DP, VDD_* plane necks, or anything with an RF netclass.

---

## 1–3. U1 column P: JTAG_TCK, QSPI_CS_N, QSPI_D3

All three have a U1 via-in-pad (F.Cu→B.Cu) stacked in column x = 118.10:

| Net | Via | Target |
|---|---|---|
| JTAG_TCK | (118.10, 134.30) | J4 pin 7 (PTH) at (155.00, 113.22) |
| QSPI_CS_N | (118.10, 134.95) | R30 pad 1, B.Cu, at (120.00, 143.71) |
| QSPI_D3 | (118.10, 135.60) | R35 pad 1, B.Cu, at (124.15, 145.91) |

**Problem:** the existing escape tracks in the neighbouring columns run as parallel staircases with only 0.0953 mm between them, so nothing fits.

**Do this:**
1. Switch to **B.Cu**. The vias already reach B.Cu, so escape on the bottom, not on F.Cu.
2. Highlight the B.Cu tracks between x = 118.1 and 119.5 and y = 134–137. Select the staircase segments of the neighbouring escape nets in that band and **delete them** (only those nets' segments inside the U1 area).
3. Re-route those neighbours straight (orthogonal, no staircase) at 0.10 mm on a 0.65 mm pitch channel, one track per channel. A clean channel between two via rows holds one 0.10 mm track with 0.10 mm clearance each side. Exit the field **downwards (+y)**.
4. **QSPI_CS_N:** from (118.10, 134.95) on B.Cu, go down the freed channel to y ≈ 138. Then change to 0.15 mm, go right to x = 120.0, and down to R30.1 at (120.00, 143.71).
5. **QSPI_D3:** same channel family, one channel further right. Go down to y ≈ 139, change to 0.15 mm, go to R35.1 at (124.15, 145.91).
6. **JTAG_TCK:** a long run to J4. Escape on B.Cu one channel left of QSPI_CS_N, exit the field, then drop a **0.40/0.20 via** to **In2 (L3)**. Run In2 up and right to J4 pin 7. J4 is through-hole, so In2 connects directly to the pin. Keep at least 0.5 mm from VDD_* neck copper on In2.
7. If a channel will not clear, an alternative is to move one neighbouring net's via-in-pad exit to In2 instead of B.Cu. Its via already goes through every layer, so that is a track-only change.

## 4. QSPI_D1 (repair the gap)

QSPI_D1 is in two pieces: an F.Cu stub at (123.63, 136.43) and an F.Cu stub at (130.40, 139.03). PCB_004 cut the middle F.Cu section so that **VDD_1V8_RF could cross between FB3 and FB4**. Do **not** reroute through that crossing on F.Cu.

**Do this:**
1. At the (123.63, 136.43) end, place a 0.40/0.20 via just off the end of the stub, clear of FB3/FB4 copper.
2. Route on **In2 (L3)** or **B.Cu**, whichever is free under the FB3-FB4 crossing, at 0.15 mm to a point beside the (130.40, 139.03) stub.
3. Via back to F.Cu and join the stub.
4. Run DRC. The two `track_dangling` items should disappear.

## 5. QSPI_D1_F

Connect R33 pad 2 (B.Cu, (120.00, 144.89)) to U3 pad 2 (B.Cu, (124.25, 143.75)). Both pads are on B.Cu, about 4.4 mm apart.

**Do this:**
1. Try a direct B.Cu route at 0.15 mm first. The blockers are probably the R30/R35 traces you just placed in steps 1–3 (QSPI_CS_N, QSPI_D3).
2. If it is blocked, shove QSPI_D3's horizontal segment up by about 0.4 mm. Otherwise take a via near R33.2 down to In2, run 4 mm, and via up beside U3.2.
3. **Do steps 1–3 and this one together.** They share the space around R30/R33/R35/U3, so plan the order before routing: D3 outermost, CS_N next, D1_F innermost.

## 6. PGOOD_GPIO

Connect R111 pad 2 (F.Cu, (114.36, 148.60)) to the PGOOD_GPIO via (F.Cu–B.Cu) at (122.00, 136.25). That via is U1 ball H13's escape. The run is about 15 mm.

**Do this:**
1. From R111.2, place a 0.40/0.20 via right next to the pad (put it in the space away from the U6 supervisor cluster).
2. Route on **In2 (L3)** at 0.15 mm from x ≈ 114 to x ≈ 122, then upwards to y ≈ 137.
3. The H13 escape via is a through via, so it already connects on In2: end the track on the via. If In2 is crowded under U1 near that via, finish on B.Cu instead.
4. This is a slow GPIO, so length and stubs don't matter.

## 7. SUP_SENSE1

Connect the SUP_SENSE1 track end (F.Cu, (113.34, 145.60)) to U6 pad 2 (F.Cu, (115.45, 147.10)).

**Problem:** the R113 end is ringed by a **VDD_3V3 loop around R112/R113**.

**Do this:**
1. Do not cross the loop on F.Cu. Place a 0.40/0.20 via at the end of the track, just inside the loop.
2. Drop to **B.Cu**, pass under the VDD_3V3 copper, then via up next to U6 pad 2. Keep the F.Cu stub at U6 under 1 mm.
3. Another option: reroute the VDD_3V3 loop so it feeds R112 from the other side, which opens a gap on F.Cu.
4. **Keep SUP_SENSE1 short and away from switch nodes (SW_*).** It is the supervisor's sense input, and noise there can cause a false reset.

## 8. UART_CLI_RX_U5

Connect R41 pad 1 (B.Cu, (104.89, 113.61)) to U5 pin 13 (F.Cu, (113.00, 108.05)).

**Problem:** R41 pad 1 is boxed in on B.Cu.

**Do this:**
1. Place a 0.40/0.20 via right next to R41.1 on whichever side has the most space. If none has space, **nudge R41 by 0.2–0.3 mm** (B.Cu part) to make room. That is a placement change only.
2. Take the via to F.Cu, or to In2 if F.Cu is crowded near J1/U5, and route about 10 mm at 0.15 mm to U5.13.
3. Keep away from the USB_DP/DM pair (J1 is at about x = 106).

## 9. USB_DM

Connect the 0.02 mm stub at (106.80, 106.75) to J1 pad A7 (F.Cu, (106.78, 107.75)), a gap of about 1 mm.

**Problem:** A7 sits between the A6/B6 USB_DP pads. USB_DP runs on In2 directly under it, and UART_CLI_TX runs on B.Cu under it. A via-in-pad there shorts to them.

**Do this (no via):**
1. Delete the 0.02 mm stub.
2. On **F.Cu**, route straight from J1.A7 to where USB_DM's existing track starts, at **0.15 mm** to match USB_DP. The 1 mm gap is open on F.Cu once the stub is gone. If it is not, shove the F.Cu copper that is blocking it.
3. If F.Cu is truly blocked, move **UART_CLI_TX** off B.Cu under J1 by rerouting it about 1 mm to the side. That frees B.Cu for a via just outside the pad. Do not move USB_DP.
4. **Afterwards:** USB_DP and USB_DM should be about the same length (within about 2 mm; USB FS is tolerant). Check with Inspect → Net Inspector.

---

## After all 9 nets

1. Run **DRC** with parity: aim for **0 unconnected** and 0 clearance / hole_clearance / shorting errors. Save.
2. Close KiCad, then tell Claude "routing done". Claude will then:
   - run `kicad/pcb/scripts/pcb004_12_widen.py`;
   - regenerate ERC/DRC, the BOM, Gerbers and drill files;
   - update the state and send the board to design-reviewer (G6).
3. Commit your board changes before handing over, or let Claude commit them.

**Not covered here:** the 68 segments at 0.10 mm outside U1 (`kicad/reports/pcb004_widen.json`) wait for the reviewer's decision, and the D1 thermal check is still open.
