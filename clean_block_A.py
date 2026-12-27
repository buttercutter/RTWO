import skrf as rf, numpy as np

ntwk6 = rf.Network("/foss/designs/RTWO/palace_model/block_A_corner_data/output/block_A_corner/block_A_corner.s6p")
print(np.abs(ntwk6["40GHz"].s[0]).round(3))

print("Max |S| per port (ports 3 & 4 should be 0):", np.max(np.abs(ntwk6.s), axis=(0, 2)).round(3))

block_A = ntwk6.subnetwork([0, 1, 4, 5])  # Keeps ports 1, 2, 5, 6 -> renumbered 1, 2, 3, 4
block_A.write_touchstone("block_A.s4p")

