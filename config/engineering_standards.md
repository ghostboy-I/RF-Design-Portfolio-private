# Engineering Standards
- Derating (continuous, worst case): resistors ≤ 50% rated power; capacitors ≤ 80% rated voltage (ceramic: account for DC-bias loss, ≤ 50% for X5R/X7R where capacitance matters); semiconductors ≤ 80% V and I ratings; electrolytics: check ripple-current and lifetime at max temp.
- Junction temperature: Tj,max(calc) ≤ Tj,abs-max − 25 °C at max ambient.
- Use worst-case tolerances (resistors 1% unless stated, capacitors per datasheet, reference ICs per datasheet min/max).
- Every calculation: formula, inputs (with source), result, margin.
- Units: SI, engineering notation. Net names UPPER_SNAKE (VIN, VOUT, GND, ...).
- Every power input: reverse-polarity and overcurrent consideration. Every connector-facing net: ESD consideration.
