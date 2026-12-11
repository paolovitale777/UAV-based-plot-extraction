"""Plot polygons of the El Batan 2024 trials, rebuilt from the field design (row and column of each plot) and the
fitted grid parameters. Gives exactly the polygons used for the analysis; needs no image and no plot data.

Inputs (in el_batan_2024/):
  design_PC.csv, design_EYT.csv            field design, written by make_design_tables.py
  grid_params/G8_fit3.json, G8_adj.json     grid of lote G8 (per section: origin, pitches, shear, curvature,
  grid_params/F8_fit.json, F8_adj.json      row/column order) and the per-row and per-column offsets; lote F8
  grid_params/EYT_aff3.json                 grid of lote E8 (EYT), per section
  grid_params/affine_flights.json           image registration of flights 2 and 4 onto flight 1 (affine)
  grid_params/section_shifts.json           residual shift per section for flights 2 and 4
Outputs (in POLY_OUT, default <HTP_ROOT>/processed_picture):
  PC_plot_polygons_batan.geojson, EYT_plot_polygons_batan.geojson                 flight 1 (19 Aug 2024)
  polygons_by_flight/{PC,EYT}_plot_polygons_batan{2,4}.geojson                    flights 2 and 4

The parameters were estimated by the scripts 00a-08d of this folder (run_all.sh).
Usage: POLY_OUT=/path/to/out python3 build_polygons.py
"""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, pandas as pd, json, os, copy
D = os.path.join(CODE, "el_batan_2024"); G = os.path.join(D, "grid_params")
th = np.radians(60.7)   # rotation from UTM 14N to field axes: u across the beds, v along the beds
CRS = {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::32614"}}
os.makedirs(POLY_OUT, exist_ok=True); P = POLY_OUT + "/"

# ---- PC (G8, F8): plot (Row, Col) of the field book -> grid cell -> polygon inset by bu across and bv along the bed
d = pd.read_csv(os.path.join(D, "design_PC.csv"))
g3 = {int(k): v for k, v in json.load(open(os.path.join(G, "G8_fit3.json"))).items()}; ga = json.load(open(os.path.join(G, "G8_adj.json")))
f1 = {int(k): v for k, v in json.load(open(os.path.join(G, "F8_fit.json"))).items()}; fa = json.load(open(os.path.join(G, "F8_adj.json")))
params = {}
for s, (c, sh, q, rp, vs, us, cp, fr, fc) in g3.items(): params[("G8", s)] = dict(sh=sh, q=q, rp=rp, vs=vs, us=us, cp=cp, fr=fr, fc=fc, nc=50 if s < 3 else 27, dvr=ga[str(s)]["dvr"], duc=ga[str(s)]["duc"])
for s, (c, sh, us, cp, vs, rp, fr) in f1.items(): params[("F8", s)] = dict(sh=sh, q=0.0, rp=rp, vs=vs, us=us, cp=cp, fr=fr, fc=0, nc=50, dvr=fa[str(s)]["dvr"], duc=fa[str(s)]["duc"])
feats = []; bu, bv = 0.1, 0.4
for pl, code, lote, sec, row, col in d.itertuples(index=False):
    Q = params.get((lote, sec))
    if Q is None: continue
    ci = (Q["nc"] - col) if Q["fc"] else col - 1; ri = (58 - row) if Q["fr"] else row - 1   # flipped sections run the other way
    v0 = Q["vs"] + ri * Q["rp"] + Q["q"] * ri ** 2 + Q["dvr"][int(ri)]; u0 = Q["us"] + ci * Q["cp"] + Q["duc"][int(ci)]
    ring = []
    for uu, vv in [(u0 + bu, v0 + bv), (u0 + Q["cp"] - bu, v0 + bv), (u0 + Q["cp"] - bu, v0 + Q["rp"] - bv), (u0 + bu, v0 + Q["rp"] - bv), (u0 + bu, v0 + bv)]:
        v = vv - Q["sh"] * (uu - 2136270); ring.append([round(uu * np.cos(th) - v * np.sin(th), 3), round(uu * np.sin(th) + v * np.cos(th), 3)])
    feats.append({"type": "Feature", "properties": {"plot": int(pl), "GID": code, "Lote": lote, "Section": int(sec), "Row": int(row), "Col": int(col)}, "geometry": {"type": "Polygon", "coordinates": [ring]}})
pc = {"type": "FeatureCollection", "crs": CRS, "features": feats}
json.dump(pc, open(P + "PC_plot_polygons_batan.geojson", "w")); print("PC:", len(feats), "plots")

# ---- EYT (E8): plot (section, pcol, r_map) of the sowing maps -> two-bed plot cell -> polygon
aff = {int(k): np.array(v) for k, v in json.load(open(os.path.join(G, "EYT_aff3.json"))).items()}
j = pd.read_csv(os.path.join(D, "design_EYT.csv")); feats = []
for r in j.itertuples():
    us, cp, a1, a2, vs, rp, q, s = aff[r.sec]; k = r.r_map; pcl = r.pcol
    ua = us + pcl * cp + a1 * k + a2 * k ** 2 + 0.15; ub = ua + cp - 0.3; va = vs + k * rp + q * k ** 2 + s * pcl + 0.4; vb = va + rp - 0.8
    ring = [[round(uu * np.cos(th) - vv * np.sin(th), 3), round(uu * np.sin(th) + vv * np.cos(th), 3)] for uu, vv in [(ua, va), (ub, va), (ub, vb), (ua, vb), (ua, va)]]
    feats.append({"type": "Feature", "properties": {"PLOT": int(r.PLOT), "Section_E8": int(r.sec), "row": int(r.row), "col": int(r.col)}, "geometry": {"type": "Polygon", "coordinates": [ring]}})
eyt = {"type": "FeatureCollection", "crs": CRS, "features": feats}
json.dump(eyt, open(P + "EYT_plot_polygons_batan.geojson", "w")); print("EYT:", len(feats), "plots")

# ---- flights 2 and 4: affine registration onto flight 1, then the residual shift of each section
af = json.load(open(os.path.join(G, "affine_flights.json"))); sh = json.load(open(os.path.join(G, "section_shifts.json")))
os.makedirs(P + "polygons_by_flight", exist_ok=True)
for fl, c in af.items():
    cE, cN = np.array(c["cE"]), np.array(c["cN"])
    for t, base, key in (("PC", pc, ("Lote", "Section")), ("EYT", eyt, ("Section_E8",))):
        gj = json.loads(json.dumps(base))
        for f in gj["features"]:
            ring = np.array(f["geometry"]["coordinates"][0]); X = np.c_[np.ones(len(ring)), ring[:, 0] - 516350, ring[:, 1] - 2159885]
            ring = np.c_[ring[:, 0] + X @ cE, ring[:, 1] + X @ cN].round(3)
            if fl in sh:
                dE, dN = sh[fl][t + "_" + "_".join(str(f["properties"][q]) for q in key)]
                ring = np.c_[ring[:, 0] + dE, ring[:, 1] + dN].round(3)
            f["geometry"]["coordinates"] = [ring.tolist()]
        json.dump(gj, open(P + f"polygons_by_flight/{t}_plot_polygons_{fl}.geojson", "w"))
    print(fl, "done")
