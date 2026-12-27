from pathlib import Path
import csv
import json

import numpy as np
import skrf as rf

ROOT = Path(__file__).resolve().parent
CASES = [
    ("block_A_corner", (1, 2, 5, 6), 6),
    ("block_top_corner", (5, 6, 7, 8), 8),
]

for block, ids, nports in CASES:
    d = ROOT / "palace_model" / f"{block}_data" / "output" / block
    cfg = json.loads((d / "config_resolved.json").read_text())
    ports = cfg["Boundaries"]["LumpedPort"]
    if sorted(p["Index"] for p in ports) != list(ids):
        raise SystemExit(f"{block}: unexpected configured port IDs")
    if any(not p["Active"] or p["Excitation"] != p["Index"]
           or not np.isclose(p["R"], 50) for p in ports):
        raise SystemExit(f"{block}: unexpected excitation or impedance")

    path = d / "port-S.csv"
    with path.open(newline="") as f:
        header = [x.strip() for x in next(csv.reader(f))]
    columns = {name: i for i, name in enumerate(header)}
    data = np.loadtxt(path, delimiter=",", skiprows=1, ndmin=2)
    freq = data[:, columns["f (GHz)"]] * 1e9

    s = np.empty((len(freq), 4, 4), dtype=complex)
    for i, rx in enumerate(ids):
        for j, tx in enumerate(ids):
            label = f"S[{rx}][{tx}]"
            db = data[:, columns[f"|{label}| (dB)"]]
            deg = data[:, columns[f"arg({label}) (deg.)"]]
            s[:, i, j] = 10 ** (db / 20) * np.exp(1j * np.deg2rad(deg))

    if not np.all(np.isfinite(s)) or not np.all(np.diff(freq) > 0):
        raise SystemExit(f"{block}: nonfinite S data or invalid frequency grid")

    raw = rf.Network(str(d / f"{block}.s{nports}p"))
    if raw.f.shape != freq.shape or not np.allclose(
        raw.f, freq, rtol=0, atol=1e3
    ):
        raise SystemExit(f"{block}: CSV and Touchstone frequency grids differ")
    if not np.allclose(raw.z0, 50):
        raise SystemExit(f"{block}: unexpected Touchstone reference impedance")

    idx = np.array(ids) - 1
    old_slice = raw.s[:, idx, :][:, :, idx]
    error = np.max(np.abs(s - old_slice))
    sigma = np.linalg.svd(s, compute_uv=False)[:, 0]
    k = np.argmax(sigma)

    print(f"\n{block}: compact order = {ids}")
    print(f"  Max |S_csv - S_touchstone_slice|: {error:.3e}")
    print(f"  Peak singular value: {sigma[k]:.6f} at {freq[k]/1e9:.4f} GHz")
    print(f"  Max reciprocity error: {np.max(np.abs(s - s.swapaxes(1, 2))):.3e}")

