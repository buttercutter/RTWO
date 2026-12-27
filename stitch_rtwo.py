import numpy as np
import skrf as rf
from skrf.circuit import Circuit

# 1. Load and extract active 4-port subnetworks
xover = rf.Network("block_xover.s4p")  # 1.0 - 50.0 GHz, P0=207, P1=208, P2=209, P3=210

A_raw = rf.Network("palace_model/block_A_corner_data/output/block_A_corner/block_A_corner.s6p")
A_4p = A_raw.subnetwork([0, 1, 4, 5]).interpolate(xover.frequency)  # P0/P2=inner, P1/P3=outer

T_raw = rf.Network("palace_model/block_top_corner_data/output/block_top_corner/block_top_corner.s8p")
T_4p = T_raw.subnetwork([4, 5, 6, 7]).interpolate(xover.frequency)  # P0/P2=inner, P1/P3=outer

# 2. Create the 5 circuit instances
A_br = A_4p.copy(); A_br.name = "A_br"
A_bl = A_4p.copy(); A_bl.name = "A_bl"
T_tr = T_4p.copy(); T_tr.name = "T_tr"
T_tl = T_4p.copy(); T_tl.name = "T_tl"
Xov  = xover.copy(); Xov.name = "Xover"

# 3. Define 8 external -Gm tap ports (4 differential pairs)
freq = xover.frequency
P_bot_in    = Circuit.Port(freq, name="P1_Bot_In",    z0=50)
P_bot_out   = Circuit.Port(freq, name="P2_Bot_Out",   z0=50)
P_right_in  = Circuit.Port(freq, name="P3_Right_In",  z0=50)
P_right_out = Circuit.Port(freq, name="P4_Right_Out", z0=50)
P_top_in    = Circuit.Port(freq, name="P5_Top_In",    z0=50)
P_top_out   = Circuit.Port(freq, name="P6_Top_Out",   z0=50)
P_left_in   = Circuit.Port(freq, name="P7_Left_In",   z0=50)
P_left_out  = Circuit.Port(freq, name="P8_Left_Out",  z0=50)

# 4. Wire the continuous Mobius ring + 4 differential taps
connections = [
    # Bottom junction (external tap pair 1)
    [(A_bl, 0), (A_br, 0), (P_bot_in, 0)],
    [(A_bl, 1), (A_br, 1), (P_bot_out, 0)],
    # Right junction (external tap pair 2)
    [(A_br, 2), (T_tr, 0), (P_right_in, 0)],
    [(A_br, 3), (T_tr, 1), (P_right_out, 0)],
    # Top-right crossover junction (external tap pair 3)
    [(T_tr, 2), (Xov, 0), (P_top_in, 0)],
    [(T_tr, 3), (Xov, 1), (P_top_out, 0)],
    # Top-left crossover junction (internal)
    [(T_tl, 2), (Xov, 2)],
    [(T_tl, 3), (Xov, 3)],
    # Left junction (external tap pair 4)
    [(A_bl, 2), (T_tl, 0), (P_left_in, 0)],
    [(A_bl, 3), (T_tl, 1), (P_left_out, 0)],
]

ckt = Circuit(connections)
rtwo = ckt.network
rtwo.write_touchstone("RTWO_reconstructed.s8p")
print("Saved RTWO_reconstructed.s8p:", rtwo)

# 5. Quick passivity, reciprocity, and differential-mode resonance check
max_sv = max(np.max(np.linalg.svd(s, compute_uv=False)) for s in rtwo.s)
max_rec = max(np.max(np.abs(s - s.T)) for s in rtwo.s)
print(f"Max singular value across 1-50 GHz (must be <= 1.0): {max_sv:.4f}")
print(f"Max reciprocity error |S - S.T|: {max_rec:.4e}")

# Differential impedance at Bottom tap (P1 - P2)
Z = rtwo.z
Z_diff = Z[:, 0, 0] + Z[:, 1, 1] - Z[:, 0, 1] - Z[:, 1, 0]
peak_idx = np.argmax(np.real(Z_diff))
print(f"Differential parallel resonance peak: f = {rtwo.f[peak_idx]/1e9:.2f} GHz, Re(Z_diff) = {np.real(Z_diff[peak_idx]):.1f} ohm")

