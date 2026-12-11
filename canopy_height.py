"""Step 3. Canopy height bed images from the Pix4D digital surface model (DSM).

1. DSM bed images: the DSM is sampled on the same bed grid as the multispectral images (step 1).
2. Ground surface: pixels with NDVI < soil_ndvi_max (red and NIR reflectance of the same flight) are bare soil.
   The field is divided into cell_m cells; a cell is a ground point when more than min_soil_fraction of its pixels,
   and at least min_soil_pixels, are bare soil, with the mean DSM elevation of those pixels as its elevation.
   Ground elevation everywhere else is interpolated linearly between ground cells (nearest ground cell outside
   their convex hull) and smoothed with a smooth_cells x smooth_cells moving average.
3. Canopy height (cm) = 100 * (DSM - ground elevation of the cell containing the bed centre), for every pixel
   of the bed image.

Output, per flight:
    canopy_height_<flight>.npy         float16 [n_beds, 1, length_px, width_px], cm above ground
and for all flights together:
    canopy_height_features.csv         per bed: H50, H95 (median, 95th percentile) and Hsd (SD) of canopy height,
                                       and dist_soil_m (distance from the bed centre to the nearest ground cell, m;
                                       large values mean the ground there is interpolated over a long distance)
    canopy_height_plot_features.csv    per plot: H50, H95, Hsd averaged over the plot's beds

usage: python canopy_height.py --config config.json [--flights batan1 batan2 ...]
"""
import argparse, os
import numpy as np, pandas as pd, rasterio
from scipy import ndimage
from scipy.interpolate import griddata
from common import load_config, bed_grid, tiles, sample_tiles


def ground_surface(cfg, fl):
    g = cfg["ground"]; C = g["cell_m"]
    dsm = tiles(cfg, "dsm_tiles", fl)
    bn = [rasterio.open(t).bounds for t in dsm]
    x0, x1, y0, y1 = min(b.left for b in bn), max(b.right for b in bn), min(b.bottom for b in bn), max(b.top for b in bn)
    nx, ny = int(np.ceil((x1 - x0) / C)), int(np.ceil((y1 - y0) / C))
    S = np.zeros(ny * nx); N = np.zeros(ny * nx); NP = np.zeros(ny * nx)
    reds, nirs = tiles(cfg, "soil_tiles", fl, "red"), tiles(cfg, "soil_tiles", fl, "nir")
    assert [t.rsplit("_red_", 1)[-1] for t in reds] == [t.rsplit("_nir_", 1)[-1] for t in nirs], "red and NIR tiles do not pair up"
    for tr, tn in zip(reds, nirs):
        with rasterio.open(tr) as r, rasterio.open(tn) as q:
            red = r.read(1).astype(np.float32); nir = q.read(1).astype(np.float32); res = r.res; L, T = r.bounds.left, r.bounds.top
        ok = (red > 0) & (nir > 0) & (red < 2) & (nir < 2)
        ndvi = np.where(ok, (nir - red) / (nir + red + 1e-6), np.nan)
        rows, cols = np.nonzero(ok)
        xs = L + (cols + 0.5) * res[0]; ys = T - (rows + 0.5) * res[1]
        cid = ((y1 - ys) // C).astype(np.int64) * nx + ((xs - x0) // C).astype(np.int64)
        inb = (xs >= x0) & (xs < x1) & (ys > y0) & (ys <= y1)
        NP += np.bincount(cid[inb], minlength=ny * nx)
        soil = inb & (ndvi[rows, cols] < g["soil_ndvi_max"])
        z = sample_tiles(dsm, xs[soil], ys[soil], nodata_below=-100); k = ~np.isnan(z)
        S += np.bincount(cid[soil][k], weights=z[k], minlength=ny * nx); N += np.bincount(cid[soil][k], minlength=ny * nx)
        del red, nir, ndvi, rows, cols, xs, ys, cid
    frac = np.where(NP > 0, N / np.maximum(NP, 1), 0); zc = np.where(N > 0, S / np.maximum(N, 1), np.nan)
    good = (frac > g["min_soil_fraction"]) & (N >= g["min_soil_pixels"])
    gi = np.nonzero(good)[0]; gr, gc = gi // nx, gi % nx
    print(fl, "ground cells", good.sum(), "of", (NP > 0).sum(), flush=True)
    RR, CC = np.mgrid[0:ny, 0:nx]
    ground = griddata((gr, gc), zc[gi], (RR, CC), method="linear")
    near = griddata((gr, gc), zc[gi], (RR, CC), method="nearest"); ground = np.where(np.isnan(ground), near, ground)
    ground = ndimage.uniform_filter(ground, g["smooth_cells"])
    dist = ndimage.distance_transform_edt(~good.reshape(ny, nx)) * C
    cell = lambda x, y: (np.clip(((y1 - y) // C).astype(int), 0, ny - 1), np.clip(((x - x0) // C).astype(int), 0, nx - 1))
    return ground, dist, cell


ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--config", required=True); ap.add_argument("--flights", nargs="*")
a = ap.parse_args(); cfg = load_config(a.config); out = cfg["output_dir"]
bi = cfg["bed_image"]; W, L = bi["width_px"], bi["length_px"]
fe = os.path.join(out, "canopy_height_features.csv")

for fl in a.flights or list(cfg["flights"]):
    rows, XY = bed_grid(cfg, fl); n = len(rows)
    beds = pd.DataFrame(rows, columns=["trial", "plot", "bed", "x", "y"])
    dem = sample_tiles(tiles(cfg, "dsm_tiles", fl), XY[..., 0].ravel(), XY[..., 1].ravel(), nodata_below=-100).reshape(n, L, W)
    print(fl, "DSM bed images, missing pixels %.4f" % np.isnan(dem).mean(), flush=True)
    ground, dist, cell = ground_surface(cfg, fl)
    ri, ci = cell(beds.x.values, beds.y.values)
    rel = (dem - ground[ri, ci][:, None, None]) * 100
    flat = rel.reshape(n, -1); h16 = rel.astype(np.float16)
    np.save(os.path.join(out, f"canopy_height_{fl}.npy"), h16[:, None])
    F = pd.read_csv(fe) if os.path.exists(fe) else beds[["trial", "plot", "bed"]].copy()
    assert (F[["trial", "plot", "bed"]].values == beds[["trial", "plot", "bed"]].values).all(), f"{fl}: beds differ from {fe}"
    F[f"H50_{fl}"] = np.round(np.nanpercentile(flat, 50, axis=1), 2)
    F[f"H95_{fl}"] = np.round(np.nanpercentile(flat, 95, axis=1), 2)
    F[f"Hsd_{fl}"] = np.round(np.nanstd(h16.reshape(n, -1).astype(np.float32), axis=1), 2)   # SD of the saved images
    F[f"dist_soil_m_{fl}"] = np.round(dist[ri, ci], 1)
    F.to_csv(fe, index=False)
    print(fl, "canopy height H95: mean %.1f, sd %.1f cm" % (F[f"H95_{fl}"].mean(), F[f"H95_{fl}"].std()), flush=True)

F = pd.read_csv(fe); h = [c for c in F.columns if c[:3] in ("H50", "H95", "Hsd")]
F.groupby(["trial", "plot"], sort=False)[h].mean().reset_index().to_csv(os.path.join(out, "canopy_height_plot_features.csv"), index=False)
