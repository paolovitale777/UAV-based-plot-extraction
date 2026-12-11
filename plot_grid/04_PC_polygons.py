"""Polygons of the 12,916 small plots (G8 and F8) on flight 1 from G8_fit3.json, G8_adj.json, F8_fit.json and
F8_adj.json -> PC_plot_polygons_batan.geojson."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, pandas as pd, json, os
th=np.radians(60.7)
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","code","Lote","Section","Row","Col"])
g3={int(k):v for k,v in json.load(open("G8_fit3.json")).items()}; ga=json.load(open("G8_adj.json"))
f1={int(k):v for k,v in json.load(open("F8_fit.json")).items()}; fa=json.load(open("F8_adj.json"))
params={}
for s,(c,sh,q,rp,vs,us,cp,fr,fc) in g3.items(): params[("G8",s)]=dict(sh=sh,q=q,rp=rp,vs=vs,us=us,cp=cp,fr=fr,fc=fc,nc=50 if s<3 else 27,dvr=ga[str(s)]["dvr"],duc=ga[str(s)]["duc"])
for s,(c,sh,us,cp,vs,rp,fr) in f1.items(): params[("F8",s)]=dict(sh=sh,q=0.0,rp=rp,vs=vs,us=us,cp=cp,fr=fr,fc=0,nc=50,dvr=fa[str(s)]["dvr"],duc=fa[str(s)]["duc"])
feats=[]; bu,bv=0.1,0.4
for pl,code,lote,sec,row,col in d.itertuples(index=False):
    P=params.get((lote,sec))
    if P is None: continue
    ci=(P["nc"]-col) if P["fc"] else col-1; ri=(58-row) if P["fr"] else row-1
    v0=P["vs"]+ri*P["rp"]+P["q"]*ri**2+P["dvr"][int(ri)]; u0=P["us"]+ci*P["cp"]+P["duc"][int(ci)]
    ring=[]
    for uu,vv in [(u0+bu,v0+bv),(u0+P["cp"]-bu,v0+bv),(u0+P["cp"]-bu,v0+P["rp"]-bv),(u0+bu,v0+P["rp"]-bv),(u0+bu,v0+bv)]:
        v=vv-P["sh"]*(uu-2136270); ring.append([round(uu*np.cos(th)-v*np.sin(th),3),round(uu*np.sin(th)+v*np.cos(th),3)])
    feats.append({"type":"Feature","properties":{"plot":int(pl),"GID":code,"Lote":lote,"Section":int(sec),"Row":int(row),"Col":int(col)},"geometry":{"type":"Polygon","coordinates":[ring]}})
gj={"type":"FeatureCollection","crs":{"type":"name","properties":{"name":"urn:ogc:def:crs:EPSG::32614"}},"features":feats}
os.makedirs(POLY_OUT,exist_ok=True); out=os.path.join(POLY_OUT,"PC_plot_polygons_batan.geojson"); json.dump(gj,open(out,"w")); print(len(feats),out)
