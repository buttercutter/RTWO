import os
import numpy as np
import klayout.db as db
import skrf as rf
from CSXCAD import ContinuousStructure
from openEMS import openEMS
from openEMS.physical_constants import C0

GDS_FILE = "block_xover.gds"
UNIT = 1e-6  # um
F_START, F_STOP, N_FREQ = 1.0e9, 50.0e9, 99
freqs = np.linspace(F_START, F_STOP, N_FREQ)

ORIG_DIR = os.getcwd()

# Exact IHP SG13G2 Z-heights (um) relative to SiO2 bottom (z = 0)
STACK = {
    10:  ("Metal2",    2.51,  2.51, 2.319e7),
    126: ("TopMetal1", 8.93, 10.93, 2.780e7),
    133: ("TopVia2",  10.93, 13.73, 3.143e6),
    134: ("TopMetal2",13.73, 16.73, 3.030e7),
}
PORT_LAYERS = [207, 208, 209, 210]  # P1=207, P2=208, P3=209, P4=210

# Read polygons and port boxes from block_xover.gds
ly = db.Layout()
ly.read(GDS_FILE)
top = ly.top_cell()
dbu = ly.dbu

metal_polys = {}
for lnum in STACK:
    li = ly.find_layer(lnum, 0)
    polys = []
    if li is not None:
        reg = db.Region(top.begin_shapes_rec(li)).merged()
        for p in reg.each():
            pts = np.array([[pt.x * dbu, pt.y * dbu] for pt in p.each_point_hull()])
            polys.append(pts)
    metal_polys[lnum] = polys

port_boxes = []
for lnum in PORT_LAYERS:
    li = ly.find_layer(lnum, 0)
    reg = db.Region(top.begin_shapes_rec(li))
    bb = reg.bbox()
    port_boxes.append((max(bb.left * dbu, -35.0), bb.bottom * dbu, min(bb.right * dbu, 35.0), bb.top * dbu))

# Simulation domain (um)
x_min, x_max = -85.0, 85.0
y_min, y_max =  70.0, 280.0
z_sub_bot, z_ox_top, z_air_top = -100.0, 15.73, 115.73

S_mat = np.zeros((N_FREQ, 4, 4), dtype=complex)

for excite_idx in range(4):
    #sim_dir = f"openems_xover_p{excite_idx + 1}"
    sim_dir = os.path.abspath(f"openems_xover_p{excite_idx + 1}")
    os.makedirs(sim_dir, exist_ok=True)

    FDTD = openEMS(NrTS=120000, EndCriteria=1e-4)
    FDTD.SetGaussExcite(25.5e9, 24.0e9)
    #FDTD.SetGaussExcite(0.5 * (F_START + F_STOP), 0.5 * (F_STOP - F_START))
    FDTD.SetBoundaryCond(["PML_8"] * 6)

    CSX = ContinuousStructure()
    FDTD.SetCSX(CSX)
    mesh = CSX.GetGrid()
    mesh.SetDeltaUnit(UNIT)

    # Dielectrics: Silicon substrate + SiO2
    sub = CSX.AddMaterial("Substrate", epsilon=11.9, kappa=2.0)
    sub.AddBox([x_min, y_min, z_sub_bot], [x_max, y_max, 0.0], priority=1)

    ox = CSX.AddMaterial("SiO2", epsilon=4.1)
    ox.AddBox([x_min, y_min, 0.0], [x_max, y_max, z_ox_top], priority=2)

    # Metals & Vias
    for lnum, (name, z0, z1, sigma) in STACK.items():
        mat = CSX.AddMetal(name) if sigma > 2e7 else CSX.AddMaterial(name, kappa=sigma)
        for pts in metal_polys[lnum]:
            if z1 == z0:
                mat.AddPolygon(pts.T, "z", z0, priority=10)
            else:
                mat.AddLinPoly(pts.T, "z", z0, z1 - z0, priority=10)

    # 4 Lumped 50-ohm Z-directed ports (Metal2 top -> TopMetal2 bottom)
    ports = []
    for i, (px0, py0, px1, py1) in enumerate(port_boxes):
        p = FDTD.AddLumpedPort(
            i + 1, 50.0,
            [px0, py0, 2.51], [px1, py1, 13.73],
            "z", excite=(1.0 if i == excite_idx else 0.0), priority=20
        )
        ports.append(p)

    # Clean graded Cartesian mesh (~2 um in crossover, 10 um outer)
    mesh.AddLine("x", np.unique(np.concatenate([
        np.linspace(x_min, -40, 6), np.linspace(-40, 40, 41),
        [-35.0, -34.5, -34.0, 34.0, 34.5, 35.0],
        np.linspace(40, x_max, 6)
    ])))
    mesh.AddLine("y", np.unique(np.concatenate([
        np.linspace(y_min, 140, 8), np.linspace(140, 210, 36),
        [149.0, 150.0, 151.0, 199.0, 200.0, 201.0],
        np.linspace(210, y_max, 8)
    ])))
    #mesh.AddLine("x", np.concatenate([np.linspace(x_min, -40, 6), np.linspace(-40, 40, 41), np.linspace(40, x_max, 6)]))
    #mesh.AddLine("y", np.concatenate([np.linspace(y_min, 140, 8), np.linspace(140, 210, 36), np.linspace(210, y_max, 8)]))
    mesh.AddLine("z", np.unique(np.concatenate([
        np.linspace(z_sub_bot, 0.0, 8),
        [0.0, 2.51, 5.5, 8.93, 9.93, 10.93, 12.33, 13.73, 15.23, 15.73, 16.73],
        np.linspace(16.73, z_air_top, 10)
    ])))
    mesh.SmoothMeshLines("all", 10.0, 1.4)

    FDTD.Run(sim_dir, cleanup=True)

    # Extract column `excite_idx` of the 4x4 S-matrix
    for p in ports:
        p.CalcPort(sim_dir, freqs)
    for i in range(4):
        S_mat[:, i, excite_idx] = ports[i].uf_ref / ports[excite_idx].uf_inc
    print(f"Finished excitation {excite_idx + 1}/4")

ntwk = rf.Network(f=freqs / 1e9, s=S_mat, z0=50.0, f_unit="GHz")
ntwk.write_touchstone(os.path.join(ORIG_DIR, "block_xover.s4p"))
print("Saved block_xover.s4p:", ntwk)

