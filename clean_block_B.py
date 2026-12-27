import klayout.db as db

ly = db.Layout()
ly.read("block_B_top_simplified.gds")
top = ly.top_cell()
dbu = ly.dbu

tol = int(round(0.5 / dbu))  # 0.5 um smoothing tolerance

for layer_num in [126, 134]:
    li = ly.find_layer(layer_num, 0)
    if li is None:
        continue
    reg = db.Region(top.begin_shapes_rec(li)).merged()
    reg = reg.smoothed(tol)
    top.shapes(li).clear()
    top.shapes(li).insert(reg)
    min_edge = min(e.length() * dbu for p in reg.each() for e in p.each_edge())
    print(f"Layer {layer_num}/0 smoothed -> {reg.count()} polygons | new min edge = {min_edge:.4f} um")

ly.write("block_B_top_clean.gds")
print("Saved block_B_top_clean.gds")


#import klayout.db as db

ly = db.Layout()
ly.read("block_B_top_clean.gds")
top = ly.top_cell()
dbu = ly.dbu

# Inset TopVia2 (133/0) by 0.2 µm so its vertical walls sit cleanly inside TopMetal1 and TopMetal2 with zero overhanging slivers
li_v2 = ly.find_layer(133, 0)
if li_v2 is not None:
    reg = db.Region(top.begin_shapes_rec(li_v2)).sized(-int(round(0.2 / dbu)))
    top.shapes(li_v2).clear()
    top.shapes(li_v2).insert(reg)

ly.write("block_B_top_clean2.gds")
print("Saved block_B_top_clean2.gds")


#import klayout.db as db

ly = db.Layout()
ly.read("block_B_top_clean2.gds")
top = ly.top_cell()
dbu = ly.dbu

li_tm1 = ly.find_layer(126, 0)
reg = db.Region(top.begin_shapes_rec(li_tm1))
pad = int(round(0.5 / dbu))  # 0.5 um bridges the 0.1 um gap cleanly
healed = reg.sized(pad).merged().sized(-pad)
top.shapes(li_tm1).clear()
top.shapes(li_tm1).insert(healed)
print(f"Layer 126/0 healed -> {healed.count()} polygon(s)")

ly.write("block_B_top_fixed.gds")
print("Saved block_B_top_fixed.gds")


#import klayout.db as db

ly = db.Layout()
ly.read("block_B_top_fixed.gds")
top = ly.top_cell()
dbu = ly.dbu
half = int(round(1.0 / dbu))  # 2.0 x 2.0 um square port

for l in [203, 204, 205, 206, 207, 208]:
    li = ly.find_layer(l, 0)
    if li is None:
        continue
    reg = db.Region(top.begin_shapes_rec(li))
    if reg.is_empty():
        continue
    bb = reg.bbox()
    cx, cy = (bb.left + bb.right) // 2, (bb.bottom + bb.top) // 2
    top.shapes(li).clear()
    top.shapes(li).insert(db.Box(cx - half, cy - half, cx + half, cy + half))

ly.write("block_B_top_wideports.gds")
print("Saved block_B_top_wideports.gds")


#import klayout.db as db

def clip_and_save(in_gds, out_gds, box_um, add_left_ports=False):
    ly = db.Layout()
    ly.read(in_gds)
    top = ly.top_cell()
    dbu = ly.dbu
    x0, y0, x1, y1 = [int(round(v / dbu)) for v in box_um]
    clipped_idx = ly.clip(top.cell_index(), db.Box(x0, y0, x1, y1))
    cell = ly.cell(clipped_idx)

    # Add 2.0 x 2.0 um ports at x = -35 (y = 150, 200) on layers 209, 210 for the left crossover cut
    if add_left_ports:
        half = int(round(1.0 / dbu))
        for lnum, y_um in [(209, 150.0), (210, 200.0)]:
            li = ly.layer(lnum, 0)
            cx, cy = int(round(-35.0 / dbu)), int(round(y_um / dbu))
            cell.shapes(li).insert(db.Box(cx - half, cy - half, cx + half, cy + half))

    cell.write(out_gds)
    print(f"Wrote {out_gds} with box {box_um}")

clip_and_save("block_B_top_wideports.gds", "block_xover.gds",      (-35, 120,  35, 230), add_left_ports=True)
clip_and_save("block_B_top_wideports.gds", "block_top_corner.gds", ( 35,   0, 250, 250), add_left_ports=False)

