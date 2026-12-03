# PCB Standards (default 2-layer, 1 oz Cu, JLCPCB/PCBWay-class capability — confirm with fab)
- Min track/space: 0.15/0.15 mm (signal); power traces sized per IPC-2152 for ≤ 10 °C rise.
- Min via: 0.3 mm drill / 0.6 mm pad. Board-edge clearance ≥ 0.5 mm.
- Solid ground pour on bottom; stitch vias near power devices and connectors.
- Decoupling within 2 mm of the IC pin it serves.
- Thermal pads: via array per datasheet recommendation.
- Silkscreen: refdes, polarity, pin 1, connector pin labels, test-point labels, revision.
- Outputs: Gerber RS-274X, Excellon drill, BOM CSV, position file.
