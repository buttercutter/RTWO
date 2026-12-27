
# scikit-rf exports each state-space pole using a 1 F capacitor and a resistor R = -1/\text{Re}(p).
# For any fast pole with |\text{Re}(p)| > 10^{12}\text{ rad/s}, R < 10^{-12}\ \Omega, which ngspice
# silently clamps to 1e-12 . Moving those 8 poles breaks the passivity and stability of the subcircuit
# inside ngspice even though the Python fit was passive.

# Scaling every internal state node x... by k = 10^9 (C/k, R_p \cdot k, and dividing the gain of every
# G/E source controlled by an x... node by k) is an exact mathematical identity where it leaves every pole
# and port S-parameter unchanged while moving the resistors well above ngspice’s 1e-12 floor.

from pathlib import Path

path = Path("rtwo_s8p.sp")
k = 1e9
out_lines = []

for line in path.read_text().splitlines():
    toks = line.split()
    if len(toks) == 4 and toks[0].lower().startswith("c") and any(t.startswith("x") for t in toks[1:3]):
        toks[3] = f"{float(toks[3]) / k:.12e}"
        line = " ".join(toks)
    elif len(toks) == 4 and toks[0].lower().startswith("rp") and any(t.startswith("x") for t in toks[1:3]):
        toks[3] = f"{float(toks[3]) * k:.12e}"
        line = " ".join(toks)
    elif len(toks) == 6 and toks[0][0].lower() in ("g", "e") and any(t.startswith("x") for t in toks[3:5]):
        toks[5] = f"{float(toks[5]) / k:.12e}"
        line = " ".join(toks)
    out_lines.append(line)

path.write_text("\n".join(out_lines) + "\n")
print("Rescaled state nodes in", path)
