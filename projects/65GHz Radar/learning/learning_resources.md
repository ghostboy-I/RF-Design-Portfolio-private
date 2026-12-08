# 65 GHz Radar: learning from the ground up

Created 2026-12-07. A start-to-finish path for understanding everything in this project, from basic circuits up to the 60 GHz radar, its antennas, power system, PCB and software. Each stage says **why it matters for this board** and which project files it unlocks.

Link status: every web link below returned HTTP 200 on 2026-12-07 except where marked; TI document titles were checked against the PDF itself. Videos/courses are described from their listings, not watched in full. Books have no links (buy or borrow; most are in university libraries).

Earlier, shorter list: [`../docs/learning_path.md`](../docs/learning_path.md). Local PDFs: [`../docs/references/`](../docs/references/).

---

## Stage 0: Maths you will lean on
Complex numbers, phasors, logarithms/dB, basic calculus, sine/cosine, the idea of a Fourier transform.
- Khan Academy (algebra, trig, calculus, complex numbers): https://www.khanacademy.org/
- 3Blue1Brown, "But what is the Fourier Transform? A visual introduction": https://www.youtube.com/watch?v=spUNpyF58BY
- **Why here:** the radar measures distance as a *frequency* (beat frequency) and speed as a *phase change*; every spec uses dB.

## Stage 1: Circuits and electronics basics
Ohm's law, KCL/KVL, R/L/C, impedance, filters, diodes, transistors, op-amps.
- All About Circuits free textbook: https://www.allaboutcircuits.com/textbook/
- Khan Academy Electrical Engineering: https://www.khanacademy.org/science/electrical-engineering
- MIT OCW 6.002 Circuits and Electronics: https://ocw.mit.edu/courses/6-002-circuits-and-electronics-spring-2007/
- YouTube channels: EEVblog https://www.youtube.com/@EEVblog · Phil's Lab (PCB/hardware design) https://www.youtube.com/@PhilsLab
- Book: Horowitz & Hill, *The Art of Electronics* (3rd ed.), the standard practical reference.
- **Unlocks:** `circuit_design/schematic_design.md`, `component_calculations.md`, the input protection sheet.

## Stage 2: Semiconductors and how chips are made (CMOS vs SiGe)
- MIT OCW 6.012 Microelectronic Devices and Circuits: https://ocw.mit.edu/courses/6-012-microelectronic-devices-and-circuits-fall-2009/
- Book: Behzad Razavi, *RF Microelectronics* (2nd ed.), CMOS radio design, mixers, LNAs, PLLs.
- **Why here:** the IWR6843 is a 45 nm RFCMOS single-chip radar; many other radar chips use SiGe BiCMOS. Knowing the difference explains why one chip can hold the whole radio + DSP + Arm core.

## Stage 3: Signals, sampling and DSP
Sampling, aliasing, FFT, windowing, filtering.
- MIT OCW 6.003 Signals and Systems: https://ocw.mit.edu/courses/6-003-signals-and-systems-fall-2011/
- *The Scientist and Engineer's Guide to Digital Signal Processing* (free online): https://www.dspguide.com/
- **Why here:** the radar's processing chain is a range FFT → Doppler FFT → angle FFT → detection (CFAR) → tracking.

## Stage 4: Electromagnetics, transmission lines, RF
Waves, impedance matching, S-parameters, Smith chart, microstrip/coplanar lines, losses.
- MIT OCW 6.013 Electromagnetics and Applications: https://ocw.mit.edu/courses/6-013-electromagnetics-and-applications-spring-2009/
- MIT OCW 6.632 Electromagnetic Wave Theory (harder): https://ocw.mit.edu/courses/6-632-electromagnetic-wave-theory-spring-2003/
- MIT OCW 6.776 High Speed Communication Circuits (RF circuits): https://ocw.mit.edu/courses/6-776-high-speed-communication-circuits-spring-2005/
- Microwaves101 (practical encyclopedia): https://www.microwaves101.com/
- Book: David Pozar, *Microwave Engineering*, the core RF textbook.
- **Unlocks:** RF feed lines, GCPW test coupons, the mandatory VNA coupon measurement (CAL-1) in `docs/bringup_procedure.md`.

## Stage 5: Radar fundamentals
- MIT Lincoln Laboratory, *Introduction to Radar Systems* (free lecture series): https://ocw.mit.edu/courses/res-ll-001-introduction-to-radar-systems-spring-2007/
- Radartutorial.eu (illustrated basics): https://www.radartutorial.eu/index.en.html
- MathWorks, Understanding Radar Principles: https://ch.mathworks.com/videos/series/understanding-radar-principles.html
- Books: Mark Richards, *Fundamentals of Radar Signal Processing*; Merrill Skolnik, *Introduction to Radar Systems*.
- **Unlocks:** link budget and range → Obsidian "Link Budget and Range", `requirements/requirements.md`.

## Stage 6: FMCW mmWave radar and TI's IWR6843
- TI, *The fundamentals of millimeter wave radar sensors* (SPYY005): https://www.ti.com/lit/pdf/spyy005
- TI mmWave Training Series (videos: range, phase, velocity, angle): https://www.ti.com/video/series/mmwave-training-series.html
- TI, *Programming Chirp Parameters in TI Radar Devices* (SWRA553): https://www.ti.com/lit/pdf/swra553
- TI, *Using a complex-baseband architecture in FMCW radar systems* (SPYY007): https://www.ti.com/lit/pdf/spyy007
- TI mmWave radar overview: https://www.ti.com/sensors/mmwave-radar/overview.html · IWR6843 product page (datasheet, TRM): https://www.ti.com/product/IWR6843
- Local datasheet: `docs/datasheets/` (IWR6843)
- **Unlocks:** chirp modes, `docs/pc_setup_and_operation.md`, firmware item FW-1 (LDO bypass config).

## Stage 7: People tracking (the application)
- TIDEP-01000 people-tracking design guide (TIDUE71): https://ti.com/lit/pdf/TIDUE71
- TIDA-010022 people counting: https://ti.com/tool/TIDA-010022 · guide https://ti.com/lit/pdf/tidued6
- Intro to mmWave SDK (video): https://www.ti.com/video/5430549955001
- **Why here:** point cloud → group tracker → people count is what the board ultimately does.

## Stage 8: Antennas and patch arrays (60 GHz)
- Ansys Innovation Space, Microstrip Patch Antenna Array (free): https://innovationspace.ansys.com/courses/courses/microstrip-patch-antenna-array/lessons/intro-to-a-microstrip-patch-antenna-lesson-1
- TI SWRA758 antenna layout brief (3TX/4RX → 12 virtual channels): https://www.ti.com/document-viewer/lit/html/SWRA758
- openEMS Simple Patch Antenna tutorial (our EM tool): https://docs.openems.de/python/openEMS/Tutorials/Simple_Patch_Antenna.html · tutorial index https://openems.readthedocs.io/en/latest/python/openEMS/Tutorials/Antenna_Tutorials.html
- Book: Constantine Balanis, *Antenna Theory: Analysis and Design*.
- **Unlocks:** series-fed patch columns, QWT feeds, Obsidian "Antenna Array", EM simulation results.

## Stage 9: mmWave PCB materials and fabrication
- Local PDFs in `docs/references/`: Rogers *mmWave Design Guide*, *PCB Design and Fabrication Concerns for Millimeter-Wave Circuits*, *Autonomous Driving Design Technology*.
- Microwave Journal, microwave → mmWave design: https://microwavejournal.com/blogs/1-rog-blog/post/36277-how-to-transition-from-designing-for-microwave-frequencies-to-millimeter-wave-frequencies
- **Unlocks:** RO4835 hybrid stack-up, ±20 µm tolerances, `manufacturing/fabrication_notes.md`.

## Stage 10: Power electronics and power integrity
Buck converters, loop stability, phase margin, PDN impedance, decoupling.
- TI, *Basic Calculation of a Buck Converter's Power Stage* (SLVA477): https://www.ti.com/lit/pdf/slva477
- ADI, Power supply loop stability, Part 1: https://www.analog.com/en/resources/technical-articles/power-supply-loop-stability-loop-compensation.html · Part 3: https://www.analog.com/en/resources/technical-articles/power-supply-loop-stability-compensation-part-3.html
- TI SLUAA51, loop stability testing/simulation: https://ti.com/kr/lit/pdf/sluaa51
- Ridley, intro to switching power supply design: https://www.rs-online.com/designspark/introduction-to-switching-power-supply-design-by-dr-ray-ridley
- MIT OCW 6.622 Power Electronics: https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/
- How2Power videos (PDN measurement): https://www.how2power.com/videos/index.php
- **Unlocks:** the LP87524J PMIC sheet, `circuit_design/pdn.cir`, the PG-1 reset/supervisor issue, Obsidian "Power and Circuit".

## Stage 11: Tools used in this project
- LTspice (circuit simulation): https://www.analog.com/ltspice (not re-checked 2026-12-07; the site blocked the automated check)
  - Project files: `circuit_design/pdn.cir`, `ltspice/full_board/full_board.asc` (whole-board view)
- KiCad docs (schematic + PCB): https://docs.kicad.org/ (project in `kicad/`)
- openEMS (antenna EM simulation): tutorials in Stage 8
- **Practice:** open `ltspice/full_board/full_board.asc` and trace one rail (e.g. VDD_1V2) from the PMIC to the radar chip.

---

## Suggested order and time
| Order | Stages | Rough time (part-time) | Milestone |
|---|---|---|---|
| 1 | 0, 1 | 4–8 weeks | read the input/protection and PMIC sheets and explain every part |
| 2 | 3, 5, 6 | 4–6 weeks | explain how a chirp becomes a range and velocity |
| 3 | 7 | 1 week | run the radar from a PC (`docs/pc_setup_and_operation.md`) |
| 4 | 4, 8, 9 | 6–10 weeks | explain the antenna array and why RO4835 is needed |
| 5 | 10 | 3–4 weeks | explain the PG-1 issue and the S1/S2/S3 supervisor choice |
| 6 | 2, 11 | ongoing | modify and re-simulate a circuit yourself |

## Map: project file → stage to read first
| File / note | Stage |
|---|---|
| `requirements/requirements.md` | 5, 6 |
| `circuit_design/schematic_design.md` | 1, 10 |
| `circuit_design/pdn.cir`, `ltspice/` | 10, 11 |
| `docs/diagrams/system_connectivity.png` | 1 |
| antenna / EM results | 4, 8 |
| `kicad/`, `manufacturing/` | 9, 11 |
| `docs/bringup_procedure.md` | 1, 4, 10 |
| `docs/pc_setup_and_operation.md` | 6, 7 |
