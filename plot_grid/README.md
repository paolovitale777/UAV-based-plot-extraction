# Plot polygons

## Rebuild the polygons from the field design

`build_polygons.py` writes the polygons used in the paper from two kinds of input, both in `el_batan_2024/`:

* **the field design**: the row and column of every plot. `design_PC.csv` holds plot, line code, Lote, Section, Row
  and Col of the small plots (field book); `design_EYT.csv` holds the plot number, section, column in the section
  (`pcol`) and map row (`r_map`) of every EYT plot (E8 sowing maps), with its trial row and column. Both are written by
  `make_design_tables.py` from the field book and the sowing maps.
* **the fitted grid parameters** (`grid_params/`): for each section the grid origin, bed and row pitch, shear and
  curvature, the order of rows and columns, and the offset of every row and column; for flights 2 and 4 the affine
  registration onto flight 1 and the residual shift of each section.

Each plot's row and column place it in its section's grid, and the polygon is that grid cell inset by 0.1 m across and
0.4 m along the bed at each side and end (small plots), or 0.15 m across and 0.4 m along (two-bed EYT plots). No image and no plot
data are read.

```bash
HTP_ROOT=/path/to/HTP_el_batan python3 plot_grid/make_design_tables.py   # only to rewrite the design tables
POLY_OUT=/path/to/output python3 plot_grid/build_polygons.py
```

Checked on 11 December 2026: the six polygon files (flight 1 and flights 2 and 4, PC and EYT) are identical, byte for
byte, to those used for the analysis, and `design_EYT.csv` matches, row for row, the plot table of the original fit
(`eyt_diag.csv`).

## How the grid parameters were estimated: the original code

These scripts are the code that estimated the grid parameters and produced the plot polygons used in the paper, split into the steps in which it was
run and kept as it was, except for the file paths (now set in `_paths.py`). Run in order from an empty working folder,
they rebuild every intermediate file and the final polygons byte for byte.

## Inputs (in the project folder, `HTP_ROOT`)

| File | Used for |
|---|---|
| `input_blues_PC.txt` | small plots: plot, Lote (G8, F8), Section, Row, Col and `NDVI_20240819` from the earlier extraction (alignment target) |
| `input_blue_EYT.txt` | EYT: PLOT, REP, lattice, BLOCK and `ndvi_20240819` from the earlier extraction (alignment target) |
| `SECCION 1..4 LOTE E8 GUILLERMO.xlsx` | EYT sowing maps: plot numbers in their field positions |
| `processed_picture/<flight>/4_index/reflectance/tiles/*_transparent_reflectance_{nir,red}_*.tif` | Pix4D reflectance tiles of flights 1 (`batan1`), 2 (`batan_2`) and 4 (`batan_4`) |

## Usage

```bash
mkdir work && cd work
HTP_ROOT=/path/to/HTP_el_batan POLY_OUT=/path/to/output bash /path/to/plot_grid/run_all.sh
```
`POLY_OUT` defaults to `processed_picture/`, where the original polygons are: set it elsewhere to keep them.
Each step can also be run alone (`python3 /path/to/plot_grid/<step>.py`, from the working folder); a step reads the
files written by the steps before it.

## Steps

| Step | What it does | Writes |
|---|---|---|
| `00a_rotation` | rotation of the field: the angle (55 to 65 degrees) that makes the across-bed NDVI profile sharpest | `nd01.npy` (prints 60.7) |
| `00b_layout` | block positions and alley runs in field coordinates | prints only |
| `01a_G8_raw`, `01b_G8_points` | G8 block: NIR and red at 0.05 m, field coordinates of every pixel | `G8_pts.npz` |
| `02a_G8_search` | G8: orientation, start and pitch of each section | prints the start values of 02b |
| `02b`, `02c`, `02d` | G8: finer start and pitch with a shear; shear and polygon inset; pitch drift along the field | `G8_fit.json`, `G8_fit2.json`, `G8_fit3.json` |
| `02e_G8_rows_cols` | G8: shift of every row (up to 0.3 m) and column (up to 0.15 m) | `G8_adj.json` |
| `03a`, `03b` | F8 block pixels; orientation and start of each section | `F8_pts.npz`; prints the start values of 03c |
| `03c`, `03d` | F8: start, pitch and shear; row and column shifts | `F8_fit.json`, `F8_adj.json` |
| `04_PC_polygons` | polygons of the 12,916 small plots, flight 1 | `PC_plot_polygons_batan.geojson` |
| `05_EYT_map` | EYT plot positions from the E8 sowing maps | `e8map.csv` |
| `06a`, `06b` | EYT block pixels; whole-block search (section order, orientation, bed pitch, start) | `EYT_pts.npz`, `EYT_fit.json` |
| `06c`, `06d`, `06e` | EYT: search per section; shear and polygon length; plot table with field rows | `EYT_fit_sec.json`, `EYT_fit2.json`, `eyt_diag.csv` |
| `06f`, `06g` | EYT: grid following the true bed direction (Powell from three starting skews; skew scan) | `EYT_aff.json`, `EYT_aff2.json` |
| `06g2_EYT_windows` | EYT: registration of 8-row windows; in section 4 the offset grows along the field | prints the restart point of 06h |
| `06h_EYT_aff3` | EYT: restart of section 4 from that drift | `EYT_aff3.json` |
| `07_EYT_polygons` | polygons of the 2,040 EYT plots, flight 1 | `EYT_plot_polygons_batan.geojson` |
| `08a`, `08b` | NDVI mosaics of flights 1, 2 and 4; offsets to flight 1 in 30 m windows and robust affine fit | `nd01_<flight>.npy`, `affine_flights.json` |
| `08c`, `08d` | flight-1 polygons moved by the affine fit, then by a translation per section | `polygons_by_flight/<trial>_plot_polygons_batan{2,4}.geojson`, `section_shifts.json` |

The search ranges, block limits and starting values are written in the scripts, as they were run. Where a step starts
from the result of a printed search (02b from 02a, 03c from 03b, 06c from 06b, the section-4 restart in 06h from 06g2),
the printed values were typed in; rerunning the printing step shows the same values.

## Reproducibility

Rerun on 11 December 2026 in the original environment (Python 3.10.12, NumPy 2.2.6, SciPy 1.15.3, pandas 2.3.3,
rasterio 1.4.4 with GDAL 3.10.3): every JSON and CSV written by the steps and the six polygon files are identical,
byte for byte, to those of the original run (19 to 23 November 2026). Other library versions can change the last
decimals of the fits.
