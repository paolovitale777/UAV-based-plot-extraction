"""G8: finer start and pitch, with a small rotation correction (shear) -> G8_fit.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, os
exec(open(os.path.join(CODE,"fitG8.py")).read())
start={1:(2136223.65,0.76,606557.3,1.81,0,0),2:(2136262.35,0.758,606557.0,1.81,1,0),3:(2136301.1,0.75,606556.85,1.81,0,0)}
res={}
for sh in (-0.004,-0.002,0.0,0.002,0.004):
    R=raster(sh)
    for sec,(us,cp,vs,rp,fr,fc) in start.items():
        s=G[G.Section==sec].reset_index(drop=True); y=s.NDVI_20240819.values; nc=s.Col.max()
        best=res.get(sec,(-1,))
        for dus in np.arange(-0.15,0.151,0.05):
          for dcp in np.arange(-0.004,0.0041,0.002):
            for dvs in np.arange(-0.3,0.31,0.05):
              for drp in np.arange(-0.004,0.0041,0.001):
                sc,_=score(s,R,(us+dus,cp+dcp,vs+dvs+0,rp+drp,fr,fc,nc),y)
                if sc>best[0]: best=(sc,sh,round(us+dus,3),round(cp+dcp,4),round(vs+dvs,3),round(rp+drp,4),fr,fc)
        res[sec]=best
for k,v in res.items(): print("B",k,v)
json.dump({str(k):[float(x) for x in v] for k,v in res.items()},open("G8_fit.json","w"))
