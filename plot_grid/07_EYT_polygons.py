"""Polygons of the 2,040 EYT plots on flight 1 from EYT_aff3.json -> EYT_plot_polygons_batan.geojson."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, pandas as pd
th=np.radians(60.7)
aff={int(k):np.array(v) for k,v in json.load(open("EYT_aff3.json")).items()}
j=pd.read_csv("eyt_diag.csv"); feats=[]
for r in j.itertuples():
    us,cp,a1,a2,vs,rp,q,s=aff[r.sec]; k=r.r_map; pc=r.pcol
    ua=us+pc*cp+a1*k+a2*k**2+0.15; ub=ua+cp-0.3; va=vs+k*rp+q*k**2+s*pc+0.4; vb=va+rp-0.8
    ring=[[round(uu*np.cos(th)-vv*np.sin(th),3),round(uu*np.sin(th)+vv*np.cos(th),3)] for uu,vv in [(ua,va),(ub,va),(ub,vb),(ua,vb),(ua,va)]]
    feats.append({"type":"Feature","properties":{"PLOT":int(r.PLOT),"Section_E8":int(r.sec),"row":int(r.row),"col":int(r.col)},"geometry":{"type":"Polygon","coordinates":[ring]}})
os.makedirs(POLY_OUT,exist_ok=True)
json.dump({"type":"FeatureCollection","crs":{"type":"name","properties":{"name":"urn:ogc:def:crs:EPSG::32614"}},"features":feats},open(os.path.join(POLY_OUT,"EYT_plot_polygons_batan.geojson"),"w")); print(len(feats))
