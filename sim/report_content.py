# Flyback report content (English), equations in Word LaTeX syntax (raw strings).
import json, os, sys

def u(v, unit):
    return str(v) + r"\," + r"\text{" + unit + "}"
def s(name):
    return r"_{\text{" + name + "}}"
def F(a, b):
    return r"\frac{" + str(a) + "}{" + str(b) + "}"

P = lambda t: {"t": "p", "s": t}
E = lambda t: {"t": "eq", "s": t}
H = lambda t: {"t": "h", "s": t}
C = lambda t: {"t": "cap", "s": t}

lmax, lmin = r"\lambda" + s("max"), r"\lambda" + s("min")
Vdcmin, Vdcmax = "V" + s("dc,min"), "V" + s("dc,max")
Pin = "P" + s("in")
CDOT = r"\cdot "
HERE = os.path.dirname(os.path.abspath(__file__))

S = {}
S["s1"] = [
    P("For these calculations I used our course textbook, H. Bodur's Güç Elektroniği (Section 5.4.2, flyback "
      "converter). The assignment also gives quantities like Vr, KRF and Vsn that are not in the textbook, so I looked "
      "for where they come from and found the off-line flyback design guide AN-4137 of Fairchild/onsemi, which is a "
      "widely used reference for this kind of design. I decided to use it for the steps the textbook does not cover "
      "(Ci, Lm, the RMS currents and the snubber)."),
    P("Some data needed for the calculations are not given, so I made the following assumptions. I took the switch "
      "and the diodes as ideal (no voltage drop), because the efficiency of 90 % already covers the losses. For Ci I "
      "took the line frequency as 50 Hz, as in our mains, and the charging time of the input capacitor as 20 % of the "
      "half cycle (Dch = 0.2), which is the typical value used in AN-4137. For the transformer I chose an E25/13/7 "
      "ferrite core (3C90), a common size for about 30 W; its cross-section Ae = 52 mm² is taken from the Ferroxcube "
      "datasheet. For the flux density I used Bmax = 0.3 T, the value the textbook gives for ferrite cores (p.186). "
      "For the snubber capacitor I allowed a 10 % voltage ripple, which is in the range suggested in AN-4137."),
    P("Duty cycle limit: unlike the forward converter, the flyback converter does not need a reset winding, because "
      "the energy stored in the core is transferred to the output through the secondary in every off interval, and "
      "this also resets the core. So the duty cycle is not limited to 0.5 by a reset condition; it is set by the "
      "reflected voltage Vr, and here λmax = 0.31. The practical limit is the switch voltage: in the off interval the "
      "switch sees Vdc + Vr plus the leakage inductance spike, which the snubber clamps at Vdc,max + Vsn = 400 V."),
    P("KRF is the ratio of half of the current ripple to the average current in the on time, KRF = ΔI/(2·IEDC). If "
      "KRF < 1 the primary current does not fall to zero (CCM), if KRF > 1 it falls to zero in every period (DCM). With "
      "KRF = 1 the current just reaches zero at the end of each period, so at the lowest input voltage and full load "
      "the design is exactly at the border between CCM and DCM. This is the point with the highest currents, and at a "
      "higher input voltage or a lighter load the converter goes into DCM."),
    P("Ripple definitions: I took the output voltage ripple peak to peak with respect to the nominal output voltage, "
      "ΔVo = 1 % · Vo = 0.15 V. This ripple comes from the output capacitor, which is charged while the diode conducts "
      "and supplies the load while the switch is on. In a forward or buck converter the 10 % output current ripple "
      "would be used for the output inductor, but a flyback converter has no output inductor, so this ripple does not "
      "appear as a design quantity and I did not use ΔIo in Table 2. The load current only follows the small output "
      "voltage ripple (about 18 mA in the simulation, below 1 % of Io = 2 A)."),
    E(Pin + "=" + F("P_o", r"\eta") + "=" + F(u(30, "W"), "0.9") + "=" + u(33.33, "W") + r",\qquad I_o=" +
      F("P_o", "V_o") + "=" + u(2, "A") + r",\qquad R_o=" + F("V_o", "I_o") + "=" + u(7.5, "Ω")),
    P("Some results depend on my own choices and are not unique: Ci (depends on fL and Dch), Np and Ns (depend on the "
      "core and Bmax) and Csn (depends on the allowed snubber ripple)."),
]
S["s2"] = [
    P("Minimum line voltage: Vline,min = 0.8 · 220 V = 176 Vrms. DC-link capacitor (AN-4137):"),
    E("C_i=" + F(Pin + r"(1-D" + s("ch") + ")", r"\left(2V" + s("line,min") + "^2-" + Vdcmin + r"^2\right)f_L") + "=" +
      F("33.33" + CDOT + "0.8", r"\left(2" + CDOT + r"176^2-200^2\right)" + CDOT + "50") + "=" + u(24.3, "µF")),
    P("I chose the next standard value, 27 µF."),
]
S["s3"] = [
    P("Flyback output voltage in CCM (textbook): Vo = λ/(1−λ) · Vg/a. With the reflected voltage Vr = a·Vo:"),
    E("V_o=" + F(r"\lambda", r"1-\lambda") + F("V" + s("dc"), "a") + r"\quad\Rightarrow\quad\lambda=" + F("V_r", "V_r+V" + s("dc"))),
    E(lmax + "=" + F("V_r", "V_r+" + Vdcmin) + "=" + F(90, "90+200") + "=0.31"),
    E(lmin + "=" + F("V_r", "V_r+" + Vdcmax) + "=" + F(90, "90+250") + "=0.26"),
    P("λmax is at Vdc,min, where the design is at the CCM/DCM border. At Vdc,max the converter is already in DCM, so "
      "the real duty cycle there is a little smaller (about 0.25); in Table 2 I kept the value from the formula."),
]
S["s4"] = [
    E("a=" + F("N_p", "N_s") + "=" + F("V_r", "V_o") + "=" + F(u(90, "V"), u(15, "V")) + "=6"),
]
S["s5"] = [
    P("Magnetizing inductance for KRF = 1 (AN-4137):"),
    E("L_m=" + F(r"\left(" + Vdcmin + lmax + r"\right)^2", "2" + Pin + "f_s K" + s("RF")) + "=" +
      F(r"\left(200" + CDOT + r"0.3103\right)^2", "2" + CDOT + "33.33" + CDOT + "10^5" + CDOT + "1") + "=" +
      u(577.9, "µH") + r"\ \rightarrow\ " + u(570, "µH")),
]
S["s6"] = [
    E("I" + s("EDC") + "=" + F(Pin, Vdcmin + lmax) + "=" + F("33.33", "200" + CDOT + "0.3103") + "=" + u(0.537, "A")),
    E(r"\Delta I=" + F(Vdcmin + lmax, "L_m f_s") + "=" + F("62.07", "570" + CDOT + "10^{-6}" + CDOT + "10^5") + "=" +
      u(1.089, "A") + r",\qquad I" + s("pk") + "=I" + s("EDC") + "+" + F(r"\Delta I", 2) + "=" + u(1.082, "A")),
    E("I_p=" + r"\sqrt{\left(3I" + s("EDC") + r"^2+\left(" + F(r"\Delta I", 2) + r"\right)^2\right)" + F(lmax, 3) + "}" +
      "=" + u(0.35, "A")),
    E("I_s=I_p" + r"\sqrt{" + F("1-" + lmax, lmax) + "}" + CDOT + "a=0.347" + CDOT + "1.491" + CDOT + "6=" + u("3.10", "A")),
]
S["s7"] = [
    P("Textbook Eq. (5.82) for buck-boost type converters (the capacitor supplies the load during the on interval):"),
    E(r"\Delta V_C=" + F(r"\lambda I_o", "f_s C") + r"\quad\Rightarrow\quad C_o\ge" + F(lmax + "I_o", r"f_s\Delta V_o") + "=" +
      F("0.3103" + CDOT + "2", "10^5" + CDOT + "0.15") + "=" + u(41.4, "µF")),
    P("When I checked this in the simulation with a 47 µF capacitor, the ripple came out above 1 %. The reason is that "
      "with KRF = 1 the diode current falls to zero at the end of the period, so the capacitor also feeds the load at "
      "the end of the off interval, not only during the on time. Taking this part into account gives about 55.5 µF, so "
      "I chose a standard 68 µF capacitor; with it the simulated ripple is 0.139 V."),
]
S["s8"] = [
    E("L" + s("ke") + "=0.01" + CDOT + "L_m=0.01" + CDOT + u(570, "µH") + "=" + u(5.7, "µH")),
]
S["s9"] = [
    P("RCD clamp snubber (AN-4137): the leakage energy is dissipated in Rsn at the clamp voltage Vsn:"),
    E("P" + s("sn") + "=" + F(1, 2) + "L" + s("ke") + "I" + s("pk") + "^2" + F("V" + s("sn"), "V" + s("sn") + "-V_r") +
      "f_s=0.5" + CDOT + "5.7" + CDOT + "10^{-6}" + CDOT + "1.082^2" + CDOT + F(150, 60) + CDOT + "10^5=" + u(0.83, "W")),
    E("R" + s("sn") + "=" + F("V" + s("sn") + "^2", "P" + s("sn")) + "=" + F("150^2", "0.83") + "=" + u(27, "kΩ")),
    E("C" + s("sn") + "=" + F("V" + s("sn"), r"\Delta V" + s("sn") + "R" + s("sn") + "f_s") + "=" +
      F(150, "15" + CDOT + "27" + CDOT + "10^3" + CDOT + "10^5") + "=" + u(3.7, "nF")),
]
S["s10"] = [
    P("From the textbook relation L = φN/I with φ = B·Ae, the primary turns that keep the peak flux density below "
      "Bmax are (core E25/13/7, Ae = 52 mm², Bmax = 0.3 T):"),
    E("N_p\\ge" + F("L_m I" + s("pk"), "B" + s("max") + "A_e") + "=" +
      F("570" + CDOT + "10^{-6}" + CDOT + "1.082", "0.3" + CDOT + "52" + CDOT + "10^{-6}") + "=39.5"),
    P("Since Ns has to be a whole number and a has to stay 6, I chose Ns = 7 and Np = 42, which is above the minimum "
      "of 39.5 (peak flux density 0.28 T). With 42 turns the needed AL = Lm/Np² = 323 nH is much smaller than the "
      "1900 nH of the core without a gap, so the core needs an air gap. This actually makes sense for a flyback due to "
      "the energy being stored in the air gap during the on time (textbook p.244)."),
]
S["s11"] = [
    P("Operating mode: at the lowest input voltage and full load the converter works at the CCM/DCM border (KRF = 1). "
      "One detail that I kept in mind was that at a higher input voltage or a lighter load it moves into DCM, so there the "
      "duty cycle is no longer given exactly by the CCM formula."),
    P("Regulation: the output voltage is kept at 15 V by changing the duty cycle, from 0.31 at 200 V down to 0.26 at "
      "250 V. This is necessary because the DC bus follows the mains voltage (−20 % / +10 %); without it the output "
      "voltage would change with the input. In a real circuit a PWM controller does this with feedback from the output; "
      "in this work I set the duty cycle directly (open loop)."),
    P("Component stress may appear as a real problem in this circuit considering that the switch has to block up to "
      "Vdc,max + Vsn = 400 V. Therefore a 600 V MOSFET is needed, and without the snubber the leakage inductance spike would be much higher and could "
      "destroy it. The output diode blocks Vo + Vdc,max/a = 56.7 V and carries current peaks of about 6.4 A, so a 100 V "
      "Schottky diode is suitable."),
    P("I did not want to rely only on the calculations, so I also modeled the circuit and checked it in a simulation "
      "(next section). The results agree with the calculations: Vo = 15.03 V, ΔVo = 0.139 V (0.93 %) and a primary "
      "peak current of 1.077 A."),
]

TABLE = ["24.3 µF (27 µF selected)", "0.26", "0.31", "6", "570 µH", "0.35 A", "3.10 A",
         "41.4 µF min. (68 µF selected)", "5.7 µH", "27 kΩ", "3.7 nF", "42", "7"]

APPEND = [
    H("Simulation Verification (PSIM)"),
    P("To check the design I built the circuit of Figure 1 in Altair PSIM, which we also use in the lab, and simulated "
      "it at Vdc,min = 200 V, λmax = 0.31 and full load (Ro = 7.5 Ω) with the calculated values (Lm = 570 µH, "
      "Lke = 5.7 µH, Np:Ns = 42:7, Co = 68 µF, Rsn = 27 kΩ, Csn = 3.7 nF). The elements in PSIM are ideal, so to include "
      "the 10 % losses of the design I added a 90 Ω resistor at the output. It only represents the losses (2.5 W) and "
      "is not a real part of the circuit."),
    P("I also measured the power of the snubber resistor, because this is a real loss in the circuit: Rsn dissipates "
      "0.82 W in the simulation, so it heats up and lowers the efficiency, and it has to be chosen with enough power "
      "rating (at least 1 W)."),
    {"t": "img", "path": os.path.join(HERE, "..", "figures", "flyback_schematic.png"), "width": 300},
    C("Figure 2. Flyback converter in PSIM."),
    {"t": "img", "path": os.path.join(HERE, "..", "figures", "flyback_simview.png"), "width": 205},
    C("Figure 3. PSIM (SIMVIEW) waveforms at Vdc,min = 200 V: switch voltage V(T), primary current I(T), diode current I(D1) and output voltage Vo."),
    C("Table 3. Calculation compared with the simulation"),
    {"t": "table", "rows": [
        ["Quantity", "Calculated", "PSIM"],
        ["Output voltage Vo", "15 V", "15.03 V"],
        ["Output voltage ripple ΔVo", "≤ 0.15 V", "0.139 V"],
        ["Primary peak current Ipk", "1.082 A", "1.077 A"],
        ["Average input current", "Pin/Vdc,min = 0.167 A", "0.168 A"],
        ["Switch voltage in the off interval", "Vdc,min + Vr = 290 V", "290 V"],
        ["Switch voltage peak (clamp)", "≈ Vdc,min + Vsn = 350 V", "356 V"],
        ["Snubber voltage", "Vsn = 150 V", "149 V"],
        ["Snubber resistor power", "0.83 W", "0.82 W"],
        ["Efficiency Po/Pin", "90 %", "89.9 %"],
    ]},
]

json.dump({"sections": S, "table": TABLE, "append": APPEND}, open(sys.argv[1], "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print({k: len(v) for k, v in S.items()})
