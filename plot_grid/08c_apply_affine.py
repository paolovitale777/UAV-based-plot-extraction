"""Flight-1 polygons moved by the affine shift -> polygons_by_flight/<trial>_plot_polygons_<flight>.geojson."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json
P=POLY_OUT+"/"; os.makedirs(P+"polygons_by_flight",exist_ok=True)
aff=json.load(open("affine_flights.json"))
for fl,c in aff.items():
    cE,cN=np.array(c["cE"]),np.array(c["cN"])
    for t in ("PC","EYT"):
        gj=json.load(open(P+f"{t}_plot_polygons_batan.geojson"))
        for f in gj["features"]:
            ring=np.array(f["geometry"]["coordinates"][0]); X=np.c_[np.ones(len(ring)),ring[:,0]-516350,ring[:,1]-2159885]
            f["geometry"]["coordinates"]=[np.c_[ring[:,0]+X@cE,ring[:,1]+X@cN].round(3).tolist()]
        json.dump(gj,open(P+f"polygons_by_flight/{t}_plot_polygons_{fl}.geojson","w"))
    print(fl,"done")
