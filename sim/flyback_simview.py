"""Short PSIM run that saves only the last 5 switching periods, for SIMVIEW.
Writes flyback_plot.smv (for SIMVIEW) and flyback_plot.txt (for a numeric check)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import psim_flyback as pf

here = os.path.dirname(os.path.abspath(__file__))
pf.TPRINT = pf.TSTOP - 50e-6          # last 5 periods: fills the SIMVIEW axis (4.95-5 ms)
sch = os.path.join(here, "flyback_plot.psimsch")
pf.build(sch)
for ext in ("smv", "txt"):
    out = pf.p.PsimSimulate(sch, os.path.join(here, "flyback_plot." + ext), Simview=0)
    print(ext, "result", out.Result, out.ErrorMessage or "")
