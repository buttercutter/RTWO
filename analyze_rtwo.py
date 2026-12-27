import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import skrf as rf
from skrf.vectorFitting import VectorFitting

rtwo = rf.Network("RTWO_reconstructed.s8p")

# 1. Passivity check in scikit-rf
print("Is passive (all freqs)?", rtwo.is_passive())
max_sv = np.max(np.linalg.svd(rtwo.s, compute_uv=False), axis=1)
print(f"Peak singular value: {max_sv.max():.4f} at {rtwo.f[np.argmax(max_sv)]/1e9:.2f} GHz")

# 2. Differential impedance Z_diff at all 4 taps
f_ghz = rtwo.f / 1e9
Z = rtwo.z
taps = [("Bot (P1-P2)", 0, 1), ("Right (P3-P4)", 2, 3), ("Top (P5-P6)", 4, 5), ("Left (P7-P8)", 6, 7)]

fig, axes = plt.subplots(2, 1, figsize=(8, 7), sharex=True)
for label, i, j in taps:
    z_diff = Z[:, i, i] + Z[:, j, j] - Z[:, i, j] - Z[:, j, i]
    axes[0].plot(f_ghz, np.real(z_diff), label=label)
axes[0].set_ylabel("Re(Z_diff) [Ohm]")
axes[0].set_title("RTWO Differential Impedance vs Frequency")
axes[0].grid(True); axes[0].legend()

# 3. S-parameters (return loss & ring transmission from P1)
for p, lbl in [(0, "S11 (Bot_In RL)"), (1, "S21 (Bot_In->Out)"), (2, "S31 (Bot->Right)"), (4, "S51 (Bot->Top)"), (6, "S71 (Bot->Left)")]:
    axes[1].plot(f_ghz, 20 * np.log10(np.abs(rtwo.s[:, p, 0]) + 1e-12), label=lbl)
axes[1].set_xlabel("Frequency [GHz]")
axes[1].set_ylabel("|S| [dB]")
axes[1].set_title("RTWO S-Parameters (Excited at P1)")
axes[1].grid(True); axes[1].legend()

plt.tight_layout()
plt.savefig("rtwo_zdiff_sparam.png", dpi=150)
print("Saved rtwo_zdiff_sparam.png")

# 4. Fit, check, and export only if the rational model passes
from pathlib import Path

vf = VectorFitting(rtwo)  # Original 1–50 GHz network
vf.vector_fit(
    n_poles_real=1,
    n_poles_cmplx=10,
    fit_constant=False,
    fit_proportional=False,
)

print("Violation bands before enforcement [MHz]:",
      vf.passivity_test() / 1e6)

if not vf.is_passive():
    vf.max_iterations = 500  # Set after vector_fit(): limit enforcement
    vf.passivity_enforce(
        n_samples=1000,
        f_max=50e9,
        preserve_dc=False,
    )

if not vf.is_passive():
    print("Remaining violation bands [GHz]:", vf.passivity_test() / 1e9)
    raise SystemExit("Fit is still non-passive; no SPICE file written.")


print(f"Post-enforcement RMS S error: {vf.get_rms_error():.5g}")


n = rtwo.nports
s_fit = np.empty_like(rtwo.s)
for i in range(n):
    for j in range(n):
        s_fit[:, i, j] = vf.get_model_response(i, j, rtwo.f)

rtwo_fit = rf.Network(frequency=rtwo.frequency, s=s_fit, z0=rtwo.z0)
Z_fit = rtwo_fit.z

fig_cmp, ax = plt.subplots(figsize=(8, 4))
for label, i, j in taps:
    z_orig = Z[:, i, i] + Z[:, j, j] - Z[:, i, j] - Z[:, j, i]
    z_f = Z_fit[:, i, i] + Z_fit[:, j, j] - Z_fit[:, i, j] - Z_fit[:, j, i]
    line, = ax.plot(f_ghz, np.real(z_orig), label=f"{label} EM")
    ax.plot(f_ghz, np.real(z_f), "--", color=line.get_color(), label=f"{label} Fit")
ax.set_xlabel("Frequency [GHz]")
ax.set_ylabel("Re(Z_diff) [Ohm]")
ax.set_title("EM vs Vector-Fit Differential Impedance")
ax.grid(True); ax.legend(ncol=2, fontsize=8)
plt.tight_layout()
plt.savefig("rtwo_fit_compare.png", dpi=150)
plt.close(fig_cmp)
print("Saved rtwo_fit_compare.png")


if not np.all(np.isfinite(vf.poles) & (vf.poles.real < 0)):
    raise SystemExit("Fit has nonfinite or unstable poles; no SPICE file written.")

if not vf.is_passive():
    print("Remaining violation bands [MHz]:", vf.passivity_test() / 1e6)
    raise SystemExit("Fit is still non-passive; no SPICE file written.")

out = Path("rtwo_s8p.sp").resolve()
vf.write_spice_subcircuit_s(str(out), "rtwo_s8p")
print(f"Saved passive candidate: {out}")
print(next(line.strip() for line in out.read_text().splitlines()
           if line.lstrip().lower().startswith(".subckt ")))

