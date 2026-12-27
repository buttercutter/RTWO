import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import skrf as rf

# Load EM S-parameter reference
rtwo = rf.Network("RTWO_reconstructed.s8p")
Z = rtwo.z
zdiff_em = Z[:, 0, 0] + Z[:, 1, 1] - Z[:, 0, 1] - Z[:, 1, 0]

# Load ngspice AC and transient outputs
ac = np.loadtxt("rtwo_ac.txt", skiprows=1)
f_ac_ghz, re_z_ac = ac[:, 0] / 1e9, ac[:, 1]

tr = np.loadtxt("rtwo_tran.txt", skiprows=1)
t_ps, v_tr = tr[:, 0] * 1e12, tr[:, 1]

# Uniformly resample transient tail after the pulse (t > 70 ps) for FFT
mask = t_ps > 70.0
t_u = np.linspace(t_ps[mask][0], t_ps[mask][-1], 4096)
v_u = np.interp(t_u, t_ps[mask], v_tr[mask])
dt = (t_u[1] - t_u[0]) * 1e-12
f_fft_ghz = np.fft.rfftfreq(len(v_u), d=dt) / 1e9
mag_fft = np.abs(np.fft.rfft(v_u * np.hanning(len(v_u))))

f_em_pk = rtwo.f[np.argmax(np.real(zdiff_em))] / 1e9
f_ac_pk = f_ac_ghz[np.argmax(re_z_ac)]
f_tr_pk = f_fft_ghz[np.argmax(mag_fft)]
print(f"Peak frequency — EM .s8p: {f_em_pk:.2f} GHz | ngspice AC: {f_ac_pk:.2f} GHz | Tran FFT: {f_tr_pk:.2f} GHz")

fig, axes = plt.subplots(2, 1, figsize=(8, 6))
axes[0].plot(rtwo.f / 1e9, np.real(zdiff_em), label="EM .s8p Re(Z_diff)")
axes[0].plot(f_ac_ghz, re_z_ac, "--", label="ngspice AC Re(Z_diff)")
axes[0].set_xlabel("Frequency [GHz]"); axes[0].set_ylabel("Re(Z_diff) [Ohm]")
axes[0].grid(True); axes[0].legend()

axes[1].plot(t_ps, v_tr * 1e3)
axes[1].set_xlabel("Time [ps]"); axes[1].set_ylabel("V_diff [mV]")
axes[1].set_title(f"Transient Ring-Down (FFT peak = {f_tr_pk:.2f} GHz)")
axes[1].grid(True)

plt.tight_layout()
plt.savefig("rtwo_ngspice_verify.png", dpi=150)
print("Saved rtwo_ngspice_verify.png")

