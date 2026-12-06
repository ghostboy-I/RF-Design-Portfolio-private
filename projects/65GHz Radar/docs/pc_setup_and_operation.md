# 65GHz Radar: PC setup and operation

Revision 0.4. This guide covers two things: setting up the project toolchain on a PC, and operating a built board from a PC. Before powering up a new board for the first time, follow `bringup_procedure.md`.

## A. Project toolchain on a PC

### Linux (recommended, Ubuntu 24.04 or Fedora)
```bash
sudo apt install git python3 python3-venv gh kicad wine64
gh auth login
gh repo clone ghostboy-I/RF-Design-Portfolio-private ~/RF-Design-Portfolio
curl -fsSL https://claude.ai/install.sh | bash      # Claude Code
cd ~/RF-Design-Portfolio && claude
```
- **LTspice:** download the installer from analog.com, then run `wine LTspice64.msi`.
  - `tools/ltspice/run_simulation.py` wraps every run in muvm/FEX, which only works on the Asahi Mac.
  - On an x86 PC the script must call plain `wine` instead. Use the `LTSPICE_WINE` and `LTSPICE_EXE` environment variables, or patch the script.
- **openEMS:**
  - Install with `sudo apt install openems python3-openems`, or build it from source with `./update_openEMS.sh ~/opt/openEMS --python`.
  - Run scripts with `MPLBACKEND=Agg`.
- **KiCad 9:** includes `kicad-cli`, which the ERC/DRC/Gerber scripts in `tools/kicad/` use.
- **BOM:** open `procurement/bom_costed.xlsx` in GridCraft (build it with `cargo build --release`) or in LibreOffice Calc.
- **Obsidian:** sync the vault `~/Documents/Notes`. Project notes are under `RF Engineering/Projects/65GHz Radar/`.

### Windows
- Install LTspice, KiCad, Git, Python and Claude Code natively. openEMS has Windows builds on its GitHub releases page.
- The easiest route is **WSL2 (Ubuntu)**: follow the Linux steps inside it. Native Windows needs path fixes in the Python tools.

## B. Operating the radar from a PC

### One-time PC setup
1. **CP2105 USB-UART driver:**
   - **Linux:** the driver is built in, and the board appears as `/dev/ttyUSB0` and `/dev/ttyUSB1`. Run `sudo usermod -aG dialout $USER`, then log out and back in.
   - **Windows:** install the Silicon Labs CP210x VCP driver. The board appears as two COM ports.
2. **TI UniFlash** (Windows or Linux) for flashing.
3. **TI Radar Toolbox** for the 3D People Tracking firmware `.bin`, the example `.cfg` files and the Applications Visualizer (Python 3).

### Flash the firmware
1. Power the board only from **J2, a 5 V ≥ 2 A barrel adapter** (5.5/2.1 mm, centre positive). USB-C (J1) carries data only and does not power the board.
2. Set the J3 jumpers to **flashing mode: SOP2 = 1, SOP1 = 0, SOP0 = 1**.
3. Connect USB-C, power on, and press SW1 (reset).
4. In UniFlash, select the IWR6843 with a serial connection and choose the CLI port. Load the People Tracking `.bin`.
5. Power off and set J3 to **functional mode: SOP2 = 0, SOP1 = 0, SOP0 = 1**.

### Run
1. Power on from J2 and connect USB-C.
2. Start the visualizer:
   ```bash
   cd radar_toolbox/tools/visualizers/Applications_Visualizer
   pip install -r requirements.txt
   python gui_main.py
   ```
3. In the visualizer:
   - Select IWR6843 and 3D People Tracking.
   - Set the **CLI port to 115200** baud and the **Data port to 921600** baud. The CLI port is the one that answers `version`.
4. Load **this board's `.cfg`** (not TI's EVM file), then click Start.
5. Set the mounting height and tilt in the `.cfg` `sensorPosition` line.

### How this board differs from the TI EVM
- **Antenna geometry:** must match our patch arrays.
- **Chirp start frequency:** set from the per-board **CAL-1** calibration (nominal 61.38 GHz).
- **`compRangeBiasAndRxChanPhase`:** measure it on each board with a corner reflector.
- **Regulation:** 60–64 GHz transmission is regulated. Stay within the project's EIRP limits and use the board indoors.
