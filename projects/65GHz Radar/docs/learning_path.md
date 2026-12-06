---
tags: [rf-engineering, radar, learning, 65ghz-radar]
created: 2026-12-06
---
# 65GHz Radar — Learning Path

Resources to understand the whole radar, in suggested order. Links found by web search 2026-12-06; content described from listings, not watched in full. Back to [[65GHz Radar]].

## 1. FMCW radar fundamentals (start here)
- [TI mmWave Training Series](https://www.ti.com/video/series/mmwave-training-series.html) — "Intro to mmWave Sensing: FMCW Radars", 5 modules: range, IF phase, velocity, system design, angle.
  - [Module 1: Range](https://ti.com/video/5415203482001) · [Module 2: IF phase](https://www.ti.com/video/5415528961001)
- [TI "Fundamentals of millimeter wave sensors" slides](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/1023/fundamentalsmmwave.pdf)
- [MathWorks: Understanding Radar Principles](https://ch.mathworks.com/videos/series/understanding-radar-principles.html) · [Radar Basics Part 1: FMCW (18 min)](https://uk.mathworks.com/videos/radar-basics-part-1-fmcw-for-autonomous-vehicles-1655122268519.html)

Relates to: Mode N / Mode F chirps, range resolution → [[65GHz Radar - Link Budget and Range]]

## 2. IWR6843 and people tracking
- [TIDEP-01000 people tracking design guide (TIDUE71)](https://ti.com/lit/pdf/TIDUE71) — signal chain + group tracker.
- [TIDA-010022](https://ti.com/tool/TIDA-010022) · [design guide PDF](https://ti.com/lit/pdf/tidued6) — 6 m / 14 m people counting.
- [SWRA758 antenna layout brief](https://www.ti.com/document-viewer/lit/html/SWRA758) — 3TX/4RX → 12 virtual antennas, ISK vs ODS.
- [Intro to mmWave SDK](https://www.ti.com/video/5430549955001)

Relates to: [[65GHz Radar - Architecture and Decisions]]

## 3. Patch antennas and arrays
- [Ansys Innovation Space: Microstrip Patch Antenna Array (free, 2–4 h)](https://innovationspace.ansys.com/courses/courses/microstrip-patch-antenna-array/lessons/intro-to-a-microstrip-patch-antenna-lesson-1)
- [Udemy: Antenna Arrays (paid, uses openEMS, series-fed arrays)](https://www.udemy.com/course/antenna-arrays/)
- [Univ. of Houston ECE 6345 patch array project](https://courses.egr.uh.edu/ECE/ECE6345/Project/ECE%206345%20Project%202024.pdf)

Relates to: [[65GHz Radar - Antenna Array]]

## 4. openEMS (our EM simulator)
- [Simple Patch Antenna tutorial (Python)](https://docs.openems.de/python/openEMS/Tutorials/Simple_Patch_Antenna.html) — S11, NF2FF, gain.
- [openEMS Antenna Tutorials index](https://openems.readthedocs.io/en/latest/python/openEMS/Tutorials/Antenna_Tutorials.html)

Relates to: [[65GHz Radar - Toolchain]], [[65GHz Radar - Simulation Results]]

## 5. 60 GHz PCB materials and fabrication
- [Rogers mmWave design guide eBook](https://www.rogerscorp.com/-/media/project/rogerscorp/documents/advanced-electronics-solutions/english/general/ebook---mmwave-design-guide.pdf)
- [Rogers: circuit materials for mmWave radar](https://rogerscorp.com/-/media/project/rogerscorp/documents/advanced-electronics-solutions/english/general/autonomous-driving-design-technology-ebook.pdf)
- [Rogers: PCB design & fab concerns at mmWave](https://rogerscorp.com/-/media/project/rogerscorp/documents/articles/english/advanced-connectivity-solutions/pcb-design-and-fabrication-concerns-for-millimeter-wave-circuits.pdf) — why ±20 µm QWT width and hybrid stack-up matter.
- [Microwave Journal: microwave → mmWave design](https://microwavejournal.com/blogs/1-rog-blog/post/36277-how-to-transition-from-designing-for-microwave-frequencies-to-millimeter-wave-frequencies)

## 6. Power: buck stability and PDN impedance
- [ADI: Power supply loop stability, Part 1](https://www.analog.com/en/resources/technical-articles/power-supply-loop-stability-loop-compensation.html) · [Part 3](https://www.analog.com/en/resources/technical-articles/power-supply-loop-stability-compensation-part-3.html) — phase margin ↔ Zout.
- [How2Power: Troubleshooting Distributed Power Systems (videos)](https://www.how2power.com/videos/index.php) — PDN impedance measurement (needed for PDN-5 first-board test).
- [TI SLUAA51: loop stability testing/simulation](https://ti.com/kr/lit/pdf/sluaa51)
- [Dr Ray Ridley: intro to switching power supply design](https://www.rs-online.com/designspark/introduction-to-switching-power-supply-design-by-dr-ray-ridley)
- [MIT OCW 6.622 Power Electronics](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/)

Relates to: [[65GHz Radar - Power and Circuit]]

## Suggested order
1 → 2 (≈ a week; what the board does) → 3 + 4 (antennas) → 6 (power) → 5 (before PCB review).
