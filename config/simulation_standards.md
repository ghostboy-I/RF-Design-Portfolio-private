# Simulation Standards
- Netlists target LTspice (default simulator). LTspice-specific syntax and models are allowed; results of record come from LTspice. ngspice (`--sim ngspice`) is an optional cross-check.
- State simulator + version in every result.
- Minimum test set for power circuits: .op, startup transient, load step (10%→100%→10%), input min/nom/max, ripple, tolerance/worst case. Add AC loop stability for regulators with feedback.
- Use `.meas` for every pass/fail number; no eyeballed results.
- Results file names include the revision: `<test>_rev<X>.log`.
- Model classification required: manufacturer / generic / behavioral / ideal.

## EM simulation (openEMS)
- Antennas, feed lines and BGA-to-line transitions are verified in openEMS (`~/opt/openEMS/venv/bin/python <script.py>`, `MPLBACKEND=Agg`).
- Mesh: ≤ λ/20 in the substrate at the highest frequency (≤ ~λ/30 near edges and the feed); end criteria ≤ −40 dB.
- Report S11 vs frequency over the full chirp band (60–64 GHz), gain/directivity, efficiency, E/H-plane patterns, and, for arrays, coupling between elements (Sij).
- State openEMS version, mesh cell count/resolution, boundary conditions and end criteria. A passing EM sim is not proof: plan VNA/pattern measurement.
