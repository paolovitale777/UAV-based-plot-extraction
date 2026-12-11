# UAV bed images and canopy height for wheat breeding plots

Python code used to turn Pix4Dmapper outputs of multispectral UAV flights into plot-level data for genomic and
phenomic prediction in CIMMYT bread wheat trials (El Batán, Mexico, 2024). From the reflectance and digital
surface model (DSM) tiles of each flight and the field layout, it produces:

0. **Plot polygons** (folder `plot_grid/`): a polygon per plot for every flight, from the field design (row and column of
   each plot) and the fitted grid of each section.
1. **Bed images**: a fixed-size multispectral image of every bed of every plot, used as input to deep learning models.
2. **Plot features**: mean reflectance of each band and eleven vegetation indices per plot, used by linear models.
3. **Canopy height**: canopy height images on the same grid as the bed images, from the DSM and a ground surface
   interpolated from bare-soil pixels, plus summary features (median, 95th percentile, standard deviation).

```
field design (row, column) + grid parameters ─ plot_grid/build_polygons.py ─> plot polygons of flights 1, 2 and 4
Pix4D reflectance tiles ─┐
                         ├─ extract_bed_images.py ─> bed_images_<flight>.npy, beds.csv ─ plot_features.py ─> plot_features.csv
plot polygons (GeoJSON) ─┤
                         └─ canopy_height.py ──────> canopy_height_<flight>.npy, canopy_height_features.csv,
Pix4D DSM + red/NIR tiles ┘                                               canopy_height_plot_features.csv
```

## Installation

Python 3.9 or later.

```bash
pip install -r requirements.txt
```

## Inputs

* **Pix4Dmapper tiles for each flight**, in the default Pix4D folder layout (the file patterns can be changed in the
  configuration):
  * reflectance maps with transparency (`4_index/reflectance/tiles/*_transparent_reflectance_<band>_*.tif`), for the bed images;
  * red and NIR reflectance maps without transparency (`*_noalpha_reflectance_<band>_*.tif`), to detect bare soil;
  * the DSM (`3_dsm_ortho/1_dsm/tiles/*_dsm_*.tif`).
* **Plot polygons** as GeoJSON, in the same projected coordinate system as the tiles (metres), one rectangle per
  plot with the plot identifier as a property. The vertex order defines the orientation: the edge from vertex 0 to
  vertex 1 runs across the beds and the edge from vertex 0 to vertex 3 runs along them. A separate file can be given
  for each flight (for example, polygons shifted to follow each orthomosaic), but every file must list the same plots
  in the same order.
* **A configuration file**: copy `config_example.json` (the settings used for the 2024 El Batán flights) and edit the
  paths, flights, trials and parameters.

## Usage

```bash
python plot_grid/build_polygons.py                    # step 0: plot polygons from the field design (see plot_grid/README.md)
python extract_bed_images.py --config config.json     # step 1: bed images
python plot_features.py      --config config.json     # step 2: plot-level band means and vegetation indices
python canopy_height.py      --config config.json     # step 3: canopy height (independent of steps 1 and 2)
```

`extract_bed_images.py` and `canopy_height.py` accept `--flights` to process only some flights.

## Outputs

All in `output_dir`. Every array has one row per bed, in the row order of `beds.csv`.

| File | Content |
|---|---|
| `beds.csv` | trial, plot, bed and bed centre (x, y, map units) |
| `bed_images_<flight>.npy` | float16 `[n_beds, n_bands, length_px, width_px]`, reflectance; NaN where there is no data |
| `plot_features.csv` | per plot: mean reflectance of each band and 11 vegetation indices, per flight (`<feature>_<date>`) |
| `canopy_height_<flight>.npy` | float16 `[n_beds, 1, length_px, width_px]`, canopy height in cm |
| `canopy_height_features.csv` | per bed: `H50`, `H95`, `Hsd` (cm) and `dist_soil_m` per flight |
| `canopy_height_plot_features.csv` | per plot: `H50`, `H95`, `Hsd` averaged over the plot's beds |

## Methods

**Plot polygons** (`plot_grid/`). The field is rotated by 60.7 degrees, the angle that makes the across-bed NDVI
profile of flight 1 sharpest, so that one axis runs across the beds and the other along them. Each section of the
small-plot fields is a grid of single-bed plots, and each of the four EYT sections of the E8 sowing maps a grid of 10
two-bed plots across by 53 rows along (the last a border row). The grid start, the bed and row pitch and small
corrections (a shear of the rows and, for the EYT, a skew of the beds and quadratic drifts along the field) are chosen
by grid searches and Powell optimisation to maximise the correlation between the mean NDVI of flight 1 inside each plot
and the plot NDVI of an earlier extraction of the same flight. For the small plots each row and each column of the grid
can then shift by up to 0.3 m along and 0.15 m across the beds. The polygons of flights 2 and 4 are the flight-1
polygons moved by an affine transformation, fitted to the NDVI cross-correlation offsets of 30 m windows across the
field, plus a translation for each section.

**Bed images.** For each bed, an image of `width_px` × `length_px` pixels spaced `pixel_m` apart is sampled,
centred on the bed and aligned with the plot polygon (default 18 × 32 pixels at 0.032 m, that is 0.576 m across
and 1.024 m along the bed). A polygon holding several beds (`beds_per_plot`) is split across its width, with
`bed_gap_m` between beds. Values are taken from the nearest pixel of each reflectance tile; pixels that are
transparent or below -1 are set to NaN.

**Plot features.** The mean of each band over all pixels of the plot's bed images, and eleven indices computed from
these means: CIRE, CVI, GNDVI, MCARI1, MCARI2, NDRE, NDVI, NDWI, PSRI, TDVI and TVI. The formulas are listed at the
top of `plot_features.py`. MCARI2 is computed with the factor 1.2 of MCARI1 rather than the 1.5 of Haboudane et al.
(2004), as in the pipeline used for the paper; a constant factor does not affect models fitted on standardised
features.

**Canopy height.**
1. The DSM is sampled on the same bed grid as the bed images.
2. Pixels with NDVI below `soil_ndvi_max` (0.30) are taken as bare soil. The field is divided into `cell_m` (0.5 m)
   cells, and a cell is used as a ground point when more than `min_soil_fraction` (50%) of its pixels, and at least
   `min_soil_pixels` (100), are bare soil; its elevation is the mean DSM of those pixels.
3. Ground elevation is interpolated linearly between ground cells (nearest ground cell outside their convex hull)
   and smoothed with a `smooth_cells` × `smooth_cells` (3 × 3 cells, 1.5 m) moving average.
4. Canopy height (cm) is the DSM minus the ground elevation of the cell containing the bed centre, for every pixel of
   the bed image. `dist_soil_m` is the distance from the bed centre to the nearest ground cell; large values mean the
   ground under that bed was interpolated over a long distance.

## Reproducibility

* **Steps 1 to 3:** run with `config_example.json` on the 2024 El Batán flights and the plot polygons used in the
  paper, they reproduce exactly the bed images, plot features and canopy height data used in the paper.
* **Step 0:** `plot_grid/` is the code that made the plot polygons of the paper, step by step in the order it was
  run. Starting from the orthomosaics, the field maps and the earlier plot NDVI, it rebuilds every intermediate file
  and the final polygons of the three flights byte for byte (see `plot_grid/README.md`).

The UAV imagery is not included in this repository.

## Citation

If you use this code, please cite: *[paper reference to be added]*.

## License

MIT, see `LICENSE`.
