import numpy as np

d = np.loadtxt("/foss/designs/RTWO/rtwo_4phase.txt", skiprows=1)
t, v = d[:, 0], d[:, 1:5]
names = ["Bot", "Right", "Top", "Left"]

# Slice steady-state window (4.0 - 5.0 ns) and export CSV
mask = t >= 4.0e-9
steady = np.column_stack([t[mask] * 1e9, v[mask]])
np.savetxt(
    "/foss/designs/RTWO/rtwo_steady_state.csv",
    steady,
    delimiter=",",
    header="time_ns,v_bot_V,v_right_V,v_top_V,v_left_V",
    comments="",
)
print("Exported /foss/designs/RTWO/rtwo_steady_state.csv", steady.shape)

# Uniformly resample steady-state window for accurate FFT & phase
t_u = np.linspace(t[mask][0], t[mask][-1], 4096)
dt = t_u[1] - t_u[0]
freqs_ghz = np.fft.rfftfreq(len(t_u), d=dt) / 1e9
win = np.hanning(len(t_u))

specs = []
for i in range(4):
    vu = np.interp(t_u, t[mask], v[mask, i])
    specs.append(np.fft.rfft(vu * win))

# Fundamental frequency from Bot tap
k0 = np.argmax(np.abs(specs[0]))
f0 = freqs_ghz[k0]
print(f"\nFundamental frequency: {f0:.3f} GHz")

# Check for secondary beat/mode peak near f0
mag0 = np.abs(specs[0]).copy()
mag0[max(0, k0 - 2):k0 + 3] = 0
k1 = np.argmax(mag0)
print(f"Strongest secondary peak: {freqs_ghz[k1]:.3f} GHz ({20*np.log10(mag0[k1]/np.abs(specs[0][k0])):.1f} dBc)")

# Amplitude and phase relative to Bot at f0
ref_phase = np.angle(specs[0][k0])
print("\nTap     | Peak-to-Peak [V] | Phase vs Bot [deg]")
print("--------+------------------+-------------------")
for i, name in enumerate(names):
    vpp = np.ptp(v[mask, i])
    ph = np.rad2deg(np.angle(specs[i][k0] * np.exp(-1j * ref_phase)))
    print(f"{name:7s} | {vpp:16.3f} | {ph:+17.2f}")

