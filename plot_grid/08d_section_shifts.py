"""Translation per section on top of the affine shift -> section_shifts.json, applied to the polygons of flights 2 and 4."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json
P=POLY_OUT+"/"
x0,ytop,res=516140,2160015,0.1
A=np.load("nd01_batan1.npy"); aff=json.load(open("affine_flights.json"))
secs={}
for t,key in (("PC",("Lote","Section")),("EYT",("Section_E8",))):
    for f in json.load(open(P+f"{t}_plot_polygons_batan.geojson"))["features"]:
        k=t+"_"+"_".join(str(f["properties"][q]) for q in key); c=np.array(f["geometry"]["coordinates"][0])
        b=secs.setdefault(k,[1e18,1e18,-1e18,-1e18]); b[0]=min(b[0],c[:,0].min()); b[1]=min(b[1],c[:,1].min()); b[2]=max(b[2],c[:,0].max()); b[3]=max(b[3],c[:,1].max())
out={}
for fl in ("batan2","batan4"):
    B=np.load(f"nd01_{fl}.npy"); cE,cN=np.array(aff[fl]["cE"]),np.array(aff[fl]["cN"]); out[fl]={}
    for k,(xa,ya,xb,yb) in sorted(secs.items()):
        cx,cy=(xa+xb)/2,(ya+yb)/2; X=np.array([1,cx-516350,cy-2159885]); pE,pN=X@cE,X@cN
        i0,i1=int((ytop-yb)/res),int((ytop-ya)/res); j0,j1=int((xa-x0)/res),int((xb-x0)/res)
        a=A[i0:i1,j0:j1]; s=15  # search +-1.5 m around affine prediction
        di=int(round(-pN/res)); dj=int(round(pE/res)); best=(-1,0,0)
        a0=a-np.nanmean(a); m=np.isfinite(a0)
        for u in range(-s,s+1):
            for v in range(-s,s+1):
                b=B[i0+di+u:i1+di+u,j0+dj+v:j1+dj+v]
                if b.shape!=a.shape: continue
                mm=m&np.isfinite(b)
                if mm.mean()<0.5: continue
                bb=b[mm]-b[mm].mean(); r=(a0[mm]*bb).sum()/np.sqrt((a0[mm]**2).sum()*(bb**2).sum())
                if r>best[0]: best=(r,u,v)
        r,u,v=best; out[fl][k]=[(dj+v)*res-pE,-(di+u)*res-pN]   # extra shift (E,N) on top of affine
        print(f"{fl} {k:10s}: extra shift E {out[fl][k][0]:+.2f} N {out[fl][k][1]:+.2f} m, r {r:.2f}",flush=True)
json.dump(out,open("section_shifts.json","w"))
sh=json.load(open("section_shifts.json"))
for fl in ("batan2","batan4"):
    for t,key in (("PC",("Lote","Section")),("EYT",("Section_E8",))):
        p=P+f"polygons_by_flight/{t}_plot_polygons_{fl}.geojson"; gj=json.load(open(p))
        for f in gj["features"]:
            k=t+"_"+"_".join(str(f["properties"][q]) for q in key); dE,dN=sh[fl][k]
            c=np.array(f["geometry"]["coordinates"][0]); f["geometry"]["coordinates"]=[np.c_[c[:,0]+dE,c[:,1]+dN].round(3).tolist()]
        json.dump(gj,open(p,"w"))
print("section shifts applied")
