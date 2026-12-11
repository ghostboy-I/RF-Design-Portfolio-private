"""PCB_004 step 11: USB_DM J1.A7 is boxed in on F.Cu (between USB_DP pads A6/B6, bridged on the left, and the VBUS
track on the right). Add a 0.35/0.20 via-in-pad on A7 (VIPPO, filled + capped, same process as the U1/U5 VIPPO) at
x = pad centre + 0.42 mm (right end: clears the UART_CLI_TX B.Cu diagonal and the VBUS F.Cu track) (pad 0.3 x 1.15; 0.175 mm to neighbouring pads) then the A* router (pcb004_04_route.py USB_DM, then USB_DP whose
L3 segment under A7 is ripped with pcb004_06_rip_local.py) connects it. USB is full-speed (CP2105, 12 Mb/s): the < 2 mm stub is electrically negligible.
Usage: pcb004_11_usbdm.py [out]"""
import sys
from pcb003_common import *  # noqa
out = sys.argv[1] if len(sys.argv) > 1 else None
b = load(); net = b.FindNet("USB_DM")
a7 = [p for p in b.FindFootprintByReference("J1").Pads() if p.GetNumber() == "A7"][0]
c = a7.GetPosition(); vp = P.VECTOR2I(c.x + mm(0.42), c.y)
v = P.PCB_VIA(b); v.SetPosition(vp); v.SetWidth(mm(0.35)); v.SetDrill(mm(0.20)); v.SetLayerPair(P.F_Cu, P.B_Cu); v.SetNet(net)
b.Add(v)
items = [v]
group(b, "pcb004:usb_dm", items)
P.ZONE_FILLER(b).Fill(b.Zones())
b.Save(out) if out else save(b)
print("USB_DM via", P.ToMM(vp))
