"""Flyback converter (Design Assignment 2) in Altair PSIM 2026.

Vdc,min = 200 V, lambda_max = 0.3103, full load. The 90 % efficiency of the
design is represented by an equivalent loss resistor at the output
(Rloss = 90 ohm takes 2.5 W at 15 V; the snubber takes the other 0.83 W), so the converter delivers
Pin = 33.3 W as assumed in the calculation (KRF = 1 at Vdc,min).
RCD clamp snubber across the primary, leakage inductance 1 % of Lm.
"""
import sys, os
import numpy as np
sys.path.insert(0, r"E:\Altair\Altair_PSIM_2026\Python\Source\psimapipy-sources")
from Psim_Class import PSIM

OUT = os.path.dirname(os.path.abspath(__file__))
VG, LAM = 200, 90 / (90 + 200)
TSTOP, TPRINT = 5e-3, 4.8e-3          # last 0.2 ms (20 periods) saved
OFF = 100

p = PSIM(r"E:\Altair\Altair_PSIM_2026")
assert p.IsValid()


def _shift(spec):
    return "{" + ", ".join(str(int(v) + OFF) for v in spec.strip("{} ").split(",")) + "}"


def build(path):
    s = p.PsimFileNew()

    def E(*a, **k):
        for key in ("PORTS", "POINT"):
            if key in k:
                k[key] = _shift(k[key])
        return p.PsimCreateNewElement(s, *a, **k)

    def W(x1, y1, x2, y2):
        p.PsimCreateNewElement(s, "WIRE", "", X1=str(x1 + OFF), Y1=str(y1 + OFF), X2=str(x2 + OFF), Y2=str(y2 + OFF))

    # Layout of Fig. 1 of the assignment: source, high-side switch T, primary (dot on top),
    # secondary (dot at the bottom) -> D on top -> Co and load on the right.
    E("SIMCONTROL", "", POINT="{560, 230}", TIMESTEP="10n", TOTALTIME=f"{TSTOP}", PRINTTIME=f"{TPRINT}")
    # source and bottom (ground) rail
    E("VDC", "Vdc", PORTS="{60, 100, 60, 150}", DIRECTION=0, Amplitude=str(VG))
    W(60, 150, 60, 260); E("Ground", "G1", PORTS="{60, 260}", DIRECTION=0)
    W(60, 260, 180, 260); W(180, 260, 240, 260); W(240, 260, 300, 260)
    # high-side switch on the top rail: drain left, source right, gate below
    W(60, 100, 60, 50); W(60, 50, 110, 50)
    E("MULTI_MOSFET", "T", SubType="Ideal", PORTS="{110, 50, 160, 50, 140, 70}", DIRECTION=270,
      Current_Flag="1", Voltage_Flag="1", On_Resistance="1m")
    E("GATING", "G0", PORTS="{140, 100}", DIRECTION=0, Frequency="100k", No__of_Points="2",
      Switching_Points=f"0 {LAM * 360:.4f}")
    W(140, 100, 140, 70)
    W(160, 50, 300, 50); W(300, 50, 300, 70); W(300, 70, 300, 100)        # node X = primary dot
    # transformer: primary dot on top, secondary dot at the bottom (as in Fig. 1), Np:Ns = 42:7
    E("TF_1F_1", "TR", PORTS="{300, 100, 300, 150, 350, 150, 350, 100}", DIRECTION=0,
      Lm__magnetizing_="570u", Lp__pri__leakage_="5.7u", Ls__sec__leakage_="1n",
      Np__primary_="42", Ns__secondary_="7", Rp__primary_="1m", Rs__secondary_="1m")
    W(300, 150, 300, 260)
    # RCD clamp across the primary: node X swings negative in the off interval,
    # so Dsn has its cathode at X and Rsn // Csn go from node SN to ground.
    W(300, 70, 240, 70); W(240, 70, 240, 90)
    E("MULTI_DIODE", "Dsn", SubType="Ideal", PORTS="{240, 140, 240, 90}", DIRECTION=270,
      Current_Flag="0", Diode_Voltage_Drop="0", Rd="0")
    W(240, 140, 240, 155); W(240, 155, 240, 170); W(240, 155, 180, 155); W(180, 155, 180, 170)
    E("MULTI_RESISTOR", "Rsn", SubType="Level 1", PORTS="{180, 170, 180, 220}", DIRECTION=90, Resistance="27k", Current_Flag="1")
    E("MULTI_CAPACITOR", "Csn", SubType="Level 1", PORTS="{240, 170, 240, 220}", DIRECTION=90,
      Capacitance="3.7n", Init__Cap__Voltage="-150")
    W(180, 220, 180, 260); W(240, 220, 240, 260)
    # secondary: top (undotted) end -> D -> output, bottom (dotted) end = output return
    W(350, 100, 370, 100)
    E("MULTI_DIODE", "D", SubType="Ideal", PORTS="{370, 100, 420, 100}", DIRECTION=0,
      Current_Flag="1", Diode_Voltage_Drop="0", Rd="0")
    W(420, 100, 470, 100); W(470, 100, 520, 100); W(520, 100, 570, 100)
    W(350, 150, 470, 150); W(470, 150, 520, 150); W(520, 150, 570, 150)
    E("Ground", "G3", PORTS="{350, 150}", DIRECTION=0)
    E("MULTI_CAPACITOR", "Co", SubType="Level 1", PORTS="{470, 100, 470, 150}", DIRECTION=90,
      Capacitance="68u", Init__Cap__Voltage="15")
    E("MULTI_RESISTOR", "Ro", SubType="Level 1", PORTS="{520, 100, 520, 150}", DIRECTION=90, Resistance="7.5")
    E("MULTI_RESISTOR", "Rloss", SubType="Level 1", PORTS="{570, 100, 570, 150}", DIRECTION=90, Resistance="90")
    E("VP", "Vo", PORTS="{520, 100}", DIRECTION=0)
    p.PsimFileSave(s, path)


if __name__ == "__main__":
    sch = os.path.join(OUT, "flyback_Vdcmin.psimsch")
    txt = os.path.join(OUT, "flyback_Vdcmin.txt")
    build(sch)
    out = p.PsimSimulate(sch, txt, Simview=0)
    if out.Result == 0:
        raise RuntimeError(out.ErrorMessage)
    with open(txt) as f:
        names = f.readline().split()
    d = dict(zip(names, np.loadtxt(txt, skiprows=1).T))
    print("curves:", names)
    for k, v in d.items():
        if k != "Time":
            print(f"{k:8s} min={v.min():9.4f} max={v.max():9.4f} mean={v.mean():9.4f} p-p={v.max()-v.min():.4f}")
