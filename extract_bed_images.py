"""Step 1. Multispectral bed images.

For every bed of every plot, a fixed-size image (default 18 x 32 pixels at 0.032 m, i.e. 0.576 m across and
1.024 m along the bed) is sampled from the Pix4D reflectance tiles of each band, centred on the bed and aligned
with the plot polygon. Output, per flight:
    bed_images_<flight>.npy   float16 [n_beds, n_bands, length_px, width_px], reflectance (NaN = no data)
    beds.csv                  trial, plot, bed, x, y (bed centre, map units); same row order as the arrays

usage: python extract_bed_images.py --config config.json [--flights batan1 batan2 ...]
"""
import argparse, os
import numpy as np, pandas as pd
from common import load_config, bed_grid, tiles, sample_tiles

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--config", required=True); ap.add_argument("--flights", nargs="*")
a = ap.parse_args(); cfg = load_config(a.config); out = cfg["output_dir"]
bi = cfg["bed_image"]; W, L = bi["width_px"], bi["length_px"]

for fl in a.flights or list(cfg["flights"]):
    rows, XY = bed_grid(cfg, fl); n = len(rows)
    beds = pd.DataFrame(rows, columns=["trial", "plot", "bed", "x", "y"])
    f = os.path.join(out, "beds.csv")
    if os.path.exists(f):   # all flights must give the same beds in the same order
        assert (pd.read_csv(f)[["trial", "plot", "bed"]].values == beds[["trial", "plot", "bed"]].values).all(), \
            f"{fl}: beds differ from {f}; the polygons of every flight must list the same plots in the same order"
    else:
        beds.to_csv(f, index=False)
    x = XY[..., 0].ravel(); y = XY[..., 1].ravel()
    img = np.full((n, len(cfg["bands"]), L, W), np.nan, dtype=np.float32)
    for k, band in enumerate(cfg["bands"]):
        img[:, k] = sample_tiles(tiles(cfg, "reflectance_tiles", fl, band), x, y,
                                 nodata_below=-1, use_alpha=True).reshape(n, L, W)
        print(fl, band, "missing pixels %.4f" % np.isnan(img[:, k]).mean(), flush=True)
    np.save(os.path.join(out, f"bed_images_{fl}.npy"), img.astype(np.float16))
    print(fl, n, "bed images ->", out, flush=True)
