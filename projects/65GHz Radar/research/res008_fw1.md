# RES_008 FW-1: RF LDO bypass in TI's 3D people tracking firmware (IWR6843, non-AOP)

Rev 0.5-draft. Follows res007_parts_and_firmware.md section 3.
Tags: [V] read in the primary document by me; [S] only seen as a search-result summary of a page I could not open (E2E returned HTTP 403, the Nuernberg Gitea mirror needs a login); [U] unconfirmed.

## 1. Short answer

1. **I could not open TI's shipped `3D_people_tracking` (Radar Toolbox) or `68xx_3D_people_counting` (Industrial Toolbox) `mss_main.c`.** Nothing on GitHub or in the TI Resource Explorer was fetchable. The shipped default is therefore **not directly verified [U]**.
2. Secondary evidence [S] says the People Counting project's global is:
   `ldoBypassEnable = 0, supplyMonIrDrop = 0, ioSupplyIndicator = 0`, with a comment "PLease consult your board/EVM user guide before changing the values here". Source (search summary of the thread): https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/916647/iwr6843-ldo-bypass-config and https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/956831/iwr6843aopevm-ldobypassenable-settings-for-evm-and-lab-code
3. A separate E2E thread [S] says the labs on the ISK do not call it at all (poster found `ldoBypassEnable` only in a header): https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/863505/iwr6843isk-iwr6843-ldo-bypass . The same search summary reports an IWR1843 thread in which Out_Of_Box_Demo uses `3, 0, 0`: https://e2echina.ti.com/support/sensors/f/sensors-forum/796052/iwr1843-ldobypassenable (that is a different device and project). The sources conflict, so only the actual source tree will settle it.
4. **Recommendation: assume TI's prebuilt .bin does NOT set bypass (value 0 or no call) and must be rebuilt from source for a 1.0 V-fed board.** Reasoning in section 4.

## 2. Where it is and the exact edit (location by analogy, not read in the 6843 tree)

- File: `mss/mss_main.c` of the project. Search the tree for `rlRfLdoBypassCfg_t` / `gRFLdoBypassCfg`.
- Call site pattern, read in the 18xx demo copy [V-mirror] https://raw.githubusercontent.com/RadarML/firmware/main/xwr18xx/mss/mss_main.c (from res007; not re-fetched this task): function `MmwDemo_openSensor(bool isFirstTimeOpen)`, call `rlRfSetLdoBypassConfig(RL_DEVICE_MAP_INTERNAL_BSS, &gRFLdoBypassCfg)` only when `isFirstTimeOpen`, before `MMWave_open()`. A forum thread on a 3D-people-tracking mod shows the same call inside `MmwDemo_openSensor` [S]: https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1501053/iwr6843aop-problems-after-3d-people-tracking-modification-for-low-power-mode . The 3D tracking source path is `source\ti\examples\Industrial_and_Personal_Electronics\People_Tracking\3D_People_Tracking` (mss and dss project folders) [S, from search summary of E2E threads].
- Edit. If the global exists, change the initialiser; if the call is absent, add the global and the call:

```c
rlRfLdoBypassCfg_t gRFLdoBypassCfg =
{
    .ldoBypassEnable   = 3, /* b0 RF LDO bypass (1.0 V RF1/RF2); b1 PA LDO input disabled (VOUT_PA fed 1.0 V) */
    .supplyMonIrDrop   = 1, /* 3 % IR drop, see section 3 */
    .ioSupplyIndicator = 0, /* 3.3 V IO */
};
/* in MmwDemo_openSensor(), isFirstTimeOpen branch, before MMWave_open(): */
retVal = rlRfSetLdoBypassConfig(RL_DEVICE_MAP_INTERNAL_BSS, &gRFLdoBypassCfg);
if (retVal != 0) { /* abort with error */ }
```

## 3. Field meanings [V]

Source: TI mmWaveLink doxygen for `rlRfLdoBypassCfg_t` (rl_sensor.h), read at https://astroa.net/fmcw-RADAR/mmwave_sdk/packages/ti/control/mmwavelink/docs/doxygen/html/structrl_rf_ldo_bypass_cfg__t.html (a third-party host of the TI SDK docs; same text as the DFP header, not compared line by line against TI's copy).

- `ldoBypassEnable` (uint16): b0 = 1 "RF LDO bypassed, should be used only when 1.0 V RF supply is provided"; b0 = 0 "RF LDO not bypassed (default), only when 1.3 V RF supply is provided". b1 = 1 "PA LDO input is disabled (3 TX use case)", "to be used only when VIN_RF2 is shorted to VOUT_PA on board and VIN_RF2 is 1.0 V". b15:2 reserved. Use-case table: 1.3 V/1.3 V -> 0,0; 1.0 V/1.0 V -> 1,0; 1.0 V/1.0 V with RF supply 1 shorted to VOUT_PA -> 1,1.
- `supplyMonIrDrop` (uint8): "IR drop is the voltage drop from the PMIC output to the device pin. The user should program the voltage drop in percentage units which will be used for measuring the external supplies." 0 = 0 %, 1 = 3 %, 2 = 6 %, 3 = 9 %. So it shifts the supply-monitor thresholds by the stated drop; the exact threshold arithmetic is not documented there [U]. Setting it too low relative to the real drop risks a supply-monitor fault; the project's PDN-5 4.5 % droop target sits between 1 (3 %) and 2 (6 %). **Suggest 2 if the measured/simulated drop PMIC-to-ball exceeds 3 %, else 1; decide from pdn extraction.** The direction in which the monitor window moves is [U].
- `ioSupplyIndicator` (uint8): 0 = 3.3 V IO, 1 = 1.8 V IO, used "for setting the correct voltage monitor thresholds".

Whether b1 should be set on this board depends on whether VOUT_PA is actually tied to the 1.0 V rail; the doc says set it only if VIN_RF2 is shorted to VOUT_PA (consistent with res007 3.1).

## 4. Does the ISK/EVM need it, and can the prebuilt .bin be used?

- Premise check: the ISK is not confirmed to use the LP87524. A forum post [S] says the IWR6843ISK uses an LP87702-Q1 PMIC with a 1.24 V output into a TPS7A5301 LDO for the 1.0 V rail, and that another reply says without bypass the device wants 1.24 V and with bypass 1 V can be fed directly: https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/1043673/iwr6843isk-ods-about-the-power-solution-of-iwr6843 and https://e2e.ti.com/support/sensors-group/sensors/f/sensors-forum/863505/iwr6843isk-iwr6843-ldo-bypass . Treat as [U]; check the ISK schematic (TI user guide) for the real RF rail voltage.
- If the ISK feeds the RF pins with a voltage meant for the internal LDO (1.24-1.3 V) then bypass 0 is correct there, which would explain why the prebuilt works on the ISK without the call [inference]. **That says nothing about a 1.0 V-fed board.**
- General TI statement [V]: the SWRA577A text says XWR1xx expects 1.0 V on pins H5, G5, J5, D2, C2 when fed from the LP87524 and that the PMIC is I2C-reconfigured before nRESET release (https://www.ti.com/document-viewer/lit/html/SWRA577A/GUID-0010D3F7-3CD5-4F1C-8904-65488A2D2933). That page has no software LDO bypass statement (that document covers xWR1xxx generally; I did not find the 6843 variant).
- Conclusion: for a board feeding 1.0 V into the RF rails, bypass 0 would put the internal RF LDO in series with a 1.0 V input (output cannot reach 1.3 V; the supply-monitor thresholds also assume 1.3 V) [inference from the doc text "should be used only when 1.3 V RF supply is provided"]. **The prebuilt .bin must be assumed unusable until its source or boot log proves bypass 3 is sent; rebuild with the edit in section 2.** A cheap check on any binary: the 18xx demo prints "Sending rlRfSetLdoBypassConfig with 3 1 0" [V-mirror, res007]; absence in the 6843 build is unknown.

## 5. Not confirmed

- Shipped value in Radar Toolbox 3D_people_tracking (non-AOP): not read. Next step: the human installs Radar Toolbox (Resource Explorer, dev.ti.com/tirex) and runs `grep -rn "LdoBypass" People_Tracking/3D_People_Tracking/` (and does the same on 68xx_3D_people_counting in the Industrial Toolbox).
- ISK PMIC and RF rail voltage (see 4).
- TI's supply-monitor threshold maths for supplyMonIrDrop.
- Whether the E2E summaries are accurate; I could not open any E2E page (HTTP 403).
- The Nuernberg Gitea mirror of 68xx people count (https://git.efi.th-nuernberg.de/gitea/daunerha63582/3D_people_count_68xx_mss/src/branch/master/mss/mss_main.c) exists per search, but raw fetch returned a login page.
