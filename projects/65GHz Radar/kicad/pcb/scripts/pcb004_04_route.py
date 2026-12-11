"""PCB_004 step 4: finish the nets Freerouting left unrouted with the PCB_003 grid A* router (same rules: 0.10/0.10
inside the U1 escape box, 0.15/0.18 outside, never RF). Uses its own group 'pcb004:route' so no earlier routing is
cleared. Usage: pcb004_04_route.py [net ...]"""
import pcb003_03_route as R
R.GROUP = "pcb004:route"
R.main()
