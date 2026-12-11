"""Step 2. Plot-level spectral features from the bed images of step 1.

For each flight: mean reflectance of each band over all pixels of the plot's bed images, then eleven vegetation
indices computed from these means. Output: plot_features.csv (trial, plot, <band or index>_<date>).

Indices (N, R, G, RE = NIR, red, green and red-edge mean reflectance):
    CIRE  = N / RE - 1                         CVI  = N * R / G^2
    GNDVI = (N - G) / (N + G)                  NDRE = (N - RE) / (N + RE)
    NDVI  = (N - R) / (N + R)                  NDWI = (G - N) / (G + N)
    MCARI1 = 1.2 * (2.5 (N - R) - 1.3 (N - G))
    MCARI2 = 1.2 * (2.5 (N - R) - 1.3 (N - G)) / sqrt((2N + 1)^2 - (6N - 5 sqrt(R)) - 0.5)
    PSRI  = (R - G) / RE                       TDVI = 1.5 (N - R) / sqrt(N^2 + R + 0.5)
    TVI   = sqrt(NDVI + 0.5)
Note: MCARI2 is written as in the original pipeline, with the factor 1.2 of MCARI1 (Haboudane et al. 2004
use 1.5). A constant factor does not change models fitted on standardised features.

usage: python plot_features.py --config config.json
"""
import argparse, os
import numpy as np, pandas as pd
from common import load_config

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("--config", required=True)
a = ap.parse_args(); cfg = load_config(a.config); out = cfg["output_dir"]
name = {"blue": "blue", "green": "green", "red": "red", "red edge": "rededge", "nir": "nir"}
beds = pd.read_csv(os.path.join(out, "beds.csv")); F = beds[["trial", "plot"]].copy()
for fl, info in cfg["flights"].items():
    d = info["date"]; m = np.load(os.path.join(out, f"bed_images_{fl}.npy")).astype(np.float32).mean(axis=(2, 3))
    for k, b in enumerate(cfg["bands"]):
        F[f"{name[b]}_{d}"] = m[:, k]
F = F.groupby(["trial", "plot"], sort=False).mean().reset_index()       # plots with several beds: mean of beds
for info in cfg["flights"].values():
    d = info["date"]; N, R, G, RE = F[f"nir_{d}"], F[f"red_{d}"], F[f"green_{d}"], F[f"rededge_{d}"]
    F[f"CIRE_{d}"] = N / RE - 1; F[f"CVI_{d}"] = N * R / G**2; F[f"GNDVI_{d}"] = (N - G) / (N + G)
    F[f"MCARI1_{d}"] = 1.2 * (2.5 * (N - R) - 1.3 * (N - G))
    F[f"MCARI2_{d}"] = 1.2 * (2.5 * (N - R) - 1.3 * (N - G)) / np.sqrt((2 * N + 1)**2 - (6 * N - 5 * np.sqrt(R)) - 0.5)
    F[f"NDRE_{d}"] = (N - RE) / (N + RE); F[f"NDVI_{d}"] = (N - R) / (N + R); F[f"NDWI_{d}"] = (G - N) / (G + N)
    F[f"PSRI_{d}"] = (R - G) / RE; F[f"TDVI_{d}"] = 1.5 * (N - R) / np.sqrt(N**2 + R + 0.5); F[f"TVI_{d}"] = np.sqrt(F[f"NDVI_{d}"] + 0.5)
F.to_csv(os.path.join(out, "plot_features.csv"), index=False)
print("plot_features.csv:", F.shape[0], "plots x", F.shape[1] - 2, "features")
