"""PCB_004 step 3: rip up the partial routing of low-speed signal nets Freerouting could not finish (PCB_003 stubs,
now locked, block it). Keeps vias that sit on a pad of the same net (via-in-pad). Power/RF/USB nets untouched."""
from pcb003_common import *  # noqa
NETS = {"SOP0", "SOP1", "SUP_SENSE1", "UART_CLI_TX_U5", "UART_CLI_RX_U5", "PGOOD_GPIO", "UART_DATA_TX",
        "JTAG_TCK", "QSPI_CS_N", "QSPI_D3", "QSPI_D1_F"}
b = load()
padpos = {}
for f in b.GetFootprints():
    for p in f.Pads():
        padpos.setdefault(p.GetNetname(), []).append(p)
rm = []
for t in b.GetTracks():
    if t.GetNetname() not in NETS:
        continue
    if t.Type() == P.PCB_VIA_T and any(p.HitTest(t.GetPosition()) for p in padpos.get(t.GetNetname(), [])):
        continue
    rm.append(t)
for t in rm:
    b.Remove(t)
P.ZONE_FILLER(b).Fill(b.Zones())
save(b)
print("removed", len(rm))
