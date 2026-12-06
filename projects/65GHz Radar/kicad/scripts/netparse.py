"""Parse circuit_design/system_topology.net (rev 0.4, CD_009) into component records.
Also holds the symbol-pin -> footprint-pad mapping decisions (PCB_001), each with its source."""
import re, csv
from pathlib import Path
PRJ = Path(__file__).resolve().parents[2]
NET = PRJ / "circuit_design" / "system_topology.net"
CSV = PRJ / "circuit_design" / "component_selection.csv"

# ---- pin-name -> pad-number maps (only where the netlist pin label != footprint pad number) ----
PADMAP = {
    # diodes: KiCad Diode_SMD / LED_SMD convention pad1 = cathode (checked against the library pad order;
    # SOD-128 / SOD-123F / 0603 LED cathode-band = pad 1)
    "D1": {"K": "1", "A": "2"}, "D3": {"K": "1", "A": "2"},
    "D5": {"K": "1", "A": "2"}, "D6": {"K": "1", "A": "2"},
    # TPD2E2U06 DRL (SOT-5X3): IO1=3, IO2=5, GND=4, NC=1,2  [V] TI SLVSCN3 Pin Functions table
    "D4": {"IO1": "3", "IO2": "5", "GND": "4"},
    # PTS810: footprint has 2 pads "1" + 2 pads "2" (internally paired); netlist 1/2 and 3/4 [U]
    "SW1": {"1": "1", "2": "1", "3": "2", "4": "2"},
}
for r in ("C28", "C29", "C33", "C27", "C42", "C43", "C44", "C79", "C52"):
    PADMAP[r] = {"+": "1", "-": "2"}   # KiCad CP_EIA: pad 1 = anode (+)
PADMAP["U3"] = {"EP": "9"}       # KiCad Winbond USON-8 3x2: exposed pad = 9
EXTRA_NC = {"D4": ["1", "2"]}           # datasheet NC pins not listed in the netlist

def parse():
    mfr = {}
    for row in csv.reader(open(CSV)):
        if row and row[0] and not row[0].startswith("#"):
            for r in re.split(r"[ ,/]+", row[0]):
                mfr[r] = row[2]
    comps, sheet, sheets = [], None, []
    for line in open(NET):
        line = line.rstrip("\n")
        m = re.match(r"## SHEET (\d+) (.*)", line)
        if m:
            sheet = int(m.group(1)); sheets.append((sheet, m.group(2).strip())); continue
        if line.startswith("## NET INDEX"):
            break
        if not line.strip() or line.startswith("#") or sheet is None:
            continue
        parts = re.split(r"\s#\s", line, maxsplit=1)
        body, note = parts[0], (parts[1] if len(parts) > 1 else "")
        f = [x.strip() for x in body.split("|")]
        ref, val, mpn, fp, pins = f[:5]
        dnp = len(f) > 5 and f[5] == "DNP"
        mpn_unv = mpn.endswith(":UNVERIFIED")
        pl = []
        for tok in pins.split():
            p, _, n = tok.partition("=")
            unv = n.endswith(":UNVERIFIED")
            n = n.replace(":UNVERIFIED", "")
            pl.append((p, n, unv))
        comps.append(dict(ref=ref, value=val, mpn=mpn.replace(":UNVERIFIED", ""), mpn_unverified=mpn_unv,
                          fp_candidate=fp, pins=pl, dnp=dnp, note=note.strip(), sheet=sheet,
                          manufacturer=mfr.get(ref, mpn.split("_")[0])))
    return comps, sheets

def net_index():
    idx = {}
    started = False
    for line in open(NET):
        if line.startswith("## NET INDEX"): started = True; continue
        if started and line.startswith("NET "):
            n, _, rest = line[4:].partition(":")
            idx[n.strip()] = sorted(rest.split())
    return idx

def sym_pins(c):
    """[(pad_number, pin_name, net or None)] after applying PADMAP; duplicate pads merged."""
    mp = PADMAP.get(c["ref"], {})
    out, seen = [], {}
    for p, n, unv in c["pins"]:
        pad = mp.get(p, p)
        net = None if n == "NC" else n
        if pad in seen:
            assert seen[pad] == net, (c["ref"], pad)
            continue
        seen[pad] = net
        out.append((pad, p if pad == p else f"{p}", net))
    for pad in EXTRA_NC.get(c["ref"], []):
        out.append((pad, "NC", None))
    return out
