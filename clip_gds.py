import klayout.db as pya

def clip_gds(in_gds, out_gds, box_um):
    ly = pya.Layout()
    ly.read(in_gds)
    top = ly.top_cell()

    # Delete Metal1 (8/0) to avoid thin-dielectric OOM between M1 and M2
    m1_idx = ly.find_layer(8, 0)
    if m1_idx is not None:
        ly.delete_layer(m1_idx)

    dbu = ly.dbu
    x0, y0, x1, y1 = [int(round(v / dbu)) for v in box_um]
    clipped = ly.clip(top.cell_index(), pya.Box(x0, y0, x1, y1))
    ly.cell(clipped).write(out_gds)
    print(f"Wrote {out_gds} with box {box_um} um")

clip_gds("RTWO_ihp_simplified.gds", "block_A_corner.gds", (0, -250, 250, 0))
clip_gds("RTWO_ihp_simplified.gds", "block_B_top.gds",    (-250, 0, 250, 250))

