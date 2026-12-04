# Simulation Plan - 65GHz Radar PDN (SIM_002)

**Revision 0.4 candidate (CD_004 netlist, C27 fitted).** Supersedes the SIM_001 (rev 0.3) plan. No SIM_001 number is reused.
Simulator of record: **LTspice 26.1.1 for Windows** (batch `-b`, Wine/muvm on aarch64) via `tools/ltspice/run_simulation.py`; the version is the first line of every log. No ngspice cross-check was run.

## 1. Inputs and revision check

| Input | Revision | Note |
|---|---|---|
| circuit_design/pdn.cir | 0.4 (CD_004) | copied unchanged to `ltspice/pdn04/pdn_rev0.4_orig.cir` (sha256 e4c6a0c7...29e7). C27 is fitted in this file (Buck2 336 uF nominal) |
| circuit_design/simulation_handoff.md | 0.4 (CD_004) | scenarios PDN-S0..S13, limits a.5 |
| User decisions | 2026-12-03 | C27 fitted; Buck3 203.8 uF approved; no firmware VSET (VO2 1.000 V, VO3 1.800 V); 5 V barrel input |
| Orchestrator addition | SIM_002 | L5 variant **Coilcraft XGL4020-400MEC: 40 nH +/-20 %, DCR 0.78 mohm max** (param `V40=1`), simulation copies only |

## 2. Netlist derivation (no topology change)

`ltspice/pdn04/mktemplate.py` turns pdn.cir into `pdn_template04.cir`; `gen04.py` (transient) and `gen04b.py` (AC) write the scenario netlists. Additions are parameters and zero-volt elements only:
- tolerance parameters: VSM (all buck set-points), CS (ceramic C), ESRM (ceramic ESR), L5M/L6M (L5/L6 L), FBM (FB3/FB4 L), DCRM (L5/L6 DCR), R5DCR (L5 DCR), P33 (C33 and C27 ESR), P52 (C52 ESR), R9X (R90/R91), L5N/V40 (L5 variant);
- VAM0-3 ammeters at each buck output; VINJ0-3 0 V sources in the FB path (AC injection only in S13);
- input as PWL (S1 ramp 0 -> VIN in 200 us).
- **Model fix:** `Rser=0` on the L of the BEAD subckt. LTspice otherwise adds a default 1 mohm series resistance to every inductor, which made L5 3 mohm instead of 2 mohm (seen in a first S0 run: 1.8 mV drop at 0.6 A). The buck's internal 0.47 uH keeps the default (SIM_001 calibration).
- **S13/S4 AC:** the behavioural BUCK (min/max/u() sources) does not reach a DC operating point. S13 uses `BUCKLIN`, the exact small-signal equivalent of the averaged buck (V(swn) = ref + int + KP(ref - fb) - RI I_L; vin cancels), with the same KP, KI, RI, RON and 0.47 uH. S4 uses an ideal source + 3 mohm (SIM_001 method).
- Factorial averaged runs use max step 200 ns (checked against 20 ns: results within 1 uV).

## 3. Scenarios

| Test | REQ | Method | Pass limit |
|---|---|---|---|
| S0 | REQ-014 | settled averaged transient, static loads; XLD=1 adds chirp-ON maxima | report vs handoff a.3 |
| S1 | REQ-014 | averaged, soft start, delays 5/5/2/0 ms, VIN 4.75/5.0/5.25 V, KS 10 and 1 | rails in window before NRESET; T_NRST - last PGOOD >= 10 ms; no overshoot above window |
| S2/S3/S6 ripple | REQ-014 | switching, FFT 0.35-0.60 ms; fsw 3.6/4.0/4.4 MHz; VIN 4.75/5.25 | Table 7-2, fsw-band 11 uVrms (1.0 V) / 13 uVrms (1.8 V); target >= 6 dB |
| S4 AC | REQ-014 | 256-corner factorial, H(f) and Z(f) | H(4 MHz) <= -41.3 / -43.1 dB; peaking <= 6 dB; VCO/RF, CLK/RF <= 6 dB |
| S5 | REQ-014 | averaged TE 1 us/100 ns, KS 1/10; switching TE 1 us and 100 ns | 1.0 V 0.95-1.05; 1.8 V 1.71-1.90; 1.2 V 1.14-1.32; 3.3 V 3.135-3.465 V |
| S6 | REQ-013 | load steps at VIN 4.75/5.0/5.25 | S5 limits; VIN_5V >= 2.8 V |
| S7 | REQ-014 | 256-corner factorial (8 factors: VSM 0.98/1.02, CS 0.8/1, L5=L6 x0.8/1.2 (also x0.7/1.3 set), FB L x0.7/1.3, DCR x1/1.3, ESR x1/2, polymer ESR low/high (C33/C27 10/25, C52 25/40 mohm), L5 DCR 0.7/1.0 mohm), TE 100 ns, VIN 4.75 V, KS 10; Monte Carlo 100; switching ripple at the worst AC corner | S2 and S5 limits at every corner |
| S8 | F-2/F-3 | load step + AC: C33/C27 ESR 5-40 mohm, C52 15-60 mohm, R90/R91 0.47/0.68/1.0 ohm | report |
| S9 | REQ-015 | switching S5 run, 5 chirp periods | report |
| S10 | REQ-014 | C27 removed (comparison), nominal + factorial | report |
| S11 | - | FB2 at VDD_1V0_RF (informative) | report |
| S12 | REQ-014 | switching S5 run, DFT at 134.7/269.4 kHz | VCO/RF at 269 kHz <= 0 dB |
| S13 | PDN-3 | loop gain (Middlebrook) 256 corners x 2 loads x KS 10/1; closed-loop Zout; 0.1 -> 2 A step; S1 inrush | PM >= 45 deg, GM >= 10 dB; |Z| peak <= 2 x |Z(1 kHz)|; settle <= 3 cycles, overshoot < 50 %; inrush below current limit |
| L5 variant | REQ-014 | S4, S2/S3, S5, S7 (L x0.8/1.2) and S13 repeated with V40=1 | same limits, separate column |

KS 1 factorials (S7) were dropped for run time: KS 1 already fails the 1.0 V window at nominal parts (S5), so its corners can only be worse.

## 4. Model classification

| Item | Class | Missing |
|---|---|---|
| LP87524J-Q1 bucks | behavioural, voltage-mode PI calibrated to 2 datasheet points (SIM_001) | TI current-mode loop and compensation, PFM, interleave, current limit, UVLO, switching losses |
| Ceramic / polymer caps | generic R-L-C at assumed DC-bias C | vendor frequency-dependent ESR/ESL |
| L5, L6 | generic L + DCR // 50 ohm | L vs DC bias, vendor model (XGL4020-400MEC variant uses datasheet L and max DCR only) |
| FB3/FB4 | generic bead | vendor model |
| IWR6843 loads | behavioural current sources [E] | TI chirp current profile |
| Input D1/F1 | ideal 0.30 V + 0.06 ohm, 0.05 ohm | Schottky I-V, cable L |
| PCB | series R only | plane L, L3/L4 coupling |
