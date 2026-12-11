"""Shared helpers: configuration, plot polygons, bed-image geometry and nearest-pixel sampling of Pix4D tiles."""
import glob, json, os
import numpy as np
import rasterio


def load_config(path):
    with open(path) as f:
        cfg = json.load(f)
    base = os.path.dirname(os.path.abspath(path))
    rel = lambda p: p if os.path.isabs(p) else os.path.join(base, p)   # paths in the config are relative to it
    cfg["pix4d_root"] = rel(cfg["pix4d_root"])
    cfg["output_dir"] = rel(cfg["output_dir"])
    for t in cfg["trials"]:
        t["polygons"] = {fl: rel(p) for fl, p in t["polygons"].items()}
    os.makedirs(cfg["output_dir"], exist_ok=True)
    return cfg


def tiles(cfg, kind, flight, band=None):
    """Sorted list of Pix4D tiles of one kind ('reflectance_tiles', 'soil_tiles' or 'dsm_tiles') for a flight."""
    pat = cfg[kind].format(root=cfg["pix4d_root"], flight=flight, prefix=cfg["flights"][flight]["tile_prefix"], band=band)
    out = sorted(glob.glob(pat))
    if not out:
        raise FileNotFoundError(f"no tiles match {pat}")
    return out


def read_polygons(path, plot_field):
    """Plot polygons (GeoJSON, projected CRS in metres). Each polygon is a rectangle whose first edge
    (vertex 0 -> 1) runs ACROSS the beds and whose last edge (vertex 0 -> 3) runs ALONG the beds."""
    out = []
    with open(path) as f:
        for ft in json.load(f)["features"]:
            c = np.array(ft["geometry"]["coordinates"][0])[:4]
            a = c[1] - c[0]; b = c[3] - c[0]; wa, lb = np.linalg.norm(a), np.linalg.norm(b)
            out.append(dict(plot=int(ft["properties"][plot_field]), ctr=c.mean(0), a=a / wa, b=b / lb, wa=wa, lb=lb))
    return out


def bed_centres(p, n_beds, gap):
    """Centre of each bed in a plot polygon of width p['wa'] holding n_beds beds separated by gap (m)."""
    if n_beds == 1:
        return [p["ctr"]]
    if n_beds == 2:
        return [p["ctr"] - (p["wa"] + gap) / 4 * p["a"], p["ctr"] + (p["wa"] + gap) / 4 * p["a"]]
    wb = (p["wa"] - (n_beds - 1) * gap) / n_beds
    return [p["ctr"] + (-p["wa"] / 2 + wb / 2 + k * (wb + gap)) * p["a"] for k in range(n_beds)]


def bed_grid(cfg, flight):
    """Sampling grid of every bed image: (table of trial/plot/bed/x/y, point array [n, L, W, 2]).
    W pixels across the bed, L pixels along it, pixel_m apart, centred on the bed centre."""
    bi = cfg["bed_image"]; W, L, G = bi["width_px"], bi["length_px"], bi["pixel_m"]
    i = (np.arange(W) - (W - 1) / 2) * G; j = (np.arange(L) - (L - 1) / 2) * G
    rows, pts = [], []
    for t in cfg["trials"]:
        for p in read_polygons(t["polygons"][flight], t["plot_field"]):
            for bed, cb in enumerate(bed_centres(p, t["beds_per_plot"], bi["bed_gap_m"]), 1):
                pts.append(cb[None, None, :] + j[:, None, None] * p["b"] + i[None, :, None] * p["a"])
                rows.append((t["name"], p["plot"], bed, cb[0], cb[1]))
    return rows, np.stack(pts)


def sample_tiles(tile_list, x, y, nodata_below, use_alpha=False):
    """Nearest-pixel values of band 1 at map coordinates x, y (same CRS as the tiles); NaN outside the tiles,
    below nodata_below, or (use_alpha) where band 2 (alpha) is 0. The first tile that covers a point wins."""
    flat = np.full(x.size, np.nan, dtype=np.float32)
    for t in tile_list:
        with rasterio.open(t) as r:
            col = np.floor((x - r.bounds.left) / r.res[0]).astype(np.int64)
            row = np.floor((r.bounds.top - y) / r.res[1]).astype(np.int64)
            m = (col >= 0) & (col < r.width) & (row >= 0) & (row < r.height)
            if not m.any():
                continue
            v = r.read(1)
            s = v[row[m], col[m]].astype(np.float32)
            bad = s < nodata_below
            if use_alpha and r.count > 1:
                bad |= r.read(2)[row[m], col[m]] == 0
            s[bad] = np.nan
            flat[m] = np.where(np.isnan(flat[m]), s, flat[m])
            del v
    return flat
