"""PCB_004 step 4: finish the nets Freerouting left unrouted with the PCB_003 grid A* router (same rules: 0.10/0.10
inside the U1 escape box, 0.15/0.18 outside, never RF). Each run uses its own group 'pcb004:route:<time>' so no earlier routing is
cleared. Usage: pcb004_04_route.py [net ...]"""
import pcb003_03_route as R
import time
R.GROUP = "pcb004:route:" + time.strftime("%H%M%S")   # unique per run: the router clears its own group first
import os
if os.environ.get("PCB004_FINE"):   # fallback for boxed-in endpoints: 0.10 track, 0.13 (0.10 + 0.03 grid margin) clearance
    R.W_OUT, R.C_OUT = 0.10, 0.13
# inside the U1 box the router's 0.10 clearance is only exact for orthogonal moves; its diagonal 0.025 mm steps give
# 0.0953 mm (DRC violations). 0.11 restores >= 0.10 after diagonal snapping.
R.C_IN = float(os.environ.get("PCB004_CIN", "0.11"))
R.main()
