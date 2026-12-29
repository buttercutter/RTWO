import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = np.loadtxt("/foss/designs/RTWO/rtwo_4phase.txt", skiprows=1)
t_ns = d[:, 0] * 1e9
mask = t_ns >= 4.5

fig, axes = plt.subplots(2, 1, figsize=(8, 6))
for i, lbl in enumerate(["Bot", "Right", "Top", "Left"], start=1):
    axes[0].plot(t_ns, d[:, i], label=lbl, lw=0.7)
    axes[1].plot(t_ns[mask], d[mask, i], label=lbl)
axes[0].set_title("RTWO Startup (0 - 5 ns)"); axes[0].set_ylabel("V_diff [V]"); axes[0].grid(True); axes[0].legend(ncol=4)
axes[1].set_title("Steady-State 4-Phase Waveforms (4.5 - 5.0 ns)"); axes[1].set_xlabel("Time [ns]"); axes[1].set_ylabel("V_diff [V]"); axes[1].grid(True); axes[1].legend(ncol=4)
plt.tight_layout(); plt.savefig("/foss/designs/RTWO/rtwo_4phase.png", dpi=150)
print("Saved /foss/designs/RTWO/rtwo_4phase.png")
