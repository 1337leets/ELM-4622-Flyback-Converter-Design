"""Waveforms of the PSIM flyback simulation (last 4 switching periods)."""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, "flyback_Vdcmin.txt")
with open(path) as f:
    names = f.readline().split()
d = dict(zip(names, np.loadtxt(path, skiprows=1).T))
t = d["Time"]
w = t >= t[-1] - 40e-6
tt = (t[w] - t[w][0]) * 1e6
rows = [("V(T)", r"$v_{DS}$ (V)", "#1f5fa8"), ("I(T)", r"$i_p$ (A)", "#d9541a"),
        ("I(D1)", r"$i_D$ (A)", "#2a9d4b"), ("Vo", r"$v_o$ (V)", "#c81e3c")]
fig, ax = plt.subplots(4, 1, figsize=(8, 7), sharex=True)
for a, (k, lab, c) in zip(ax, rows):
    a.plot(tt, d[k][w], lw=1.3, color=c)
    a.set_ylabel(lab)
    a.grid(alpha=0.35)
ax[0].set_title(r"PSIM: $V_{dc}$ = 200 V, $\lambda$ = 0.31, full load")
ax[-1].set_xlabel(r"t ($\mu$s)")
fig.tight_layout()
fig.savefig(os.path.join(here, "flyback_waveforms.png"), dpi=200)
print("saved")
