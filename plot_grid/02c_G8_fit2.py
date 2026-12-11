"""G8: shear and polygon inset -> G8_fit2.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, os
exec(open(os.path.join(CODE,"fitG8.py")).read())
fit={int(k):v for k,v in json.load(open("G8_fit.json")).items()}
out={}
for sh in (0.004,0.006,0.008,0.010):
    R=raster(sh)
    for sec,(sc0,_,us,cp,vs,rp,fr,fc) in fit.items():
        s=G[G.Section==sec].reset_index(drop=True); y=s.NDVI_20240819.values; nc=s.Col.max()
        best=out.get(sec,(-1,))
        for dvs in np.arange(-0.3,0.31,0.05):
          for dus in np.arange(-0.1,0.11,0.05):
            for bu in (0.0,0.1,0.2):
              for bv in (0.1,0.25,0.4,0.55):
                sc,_=score(s,R,(us+dus,cp,vs+dvs,rp,fr,fc,nc),y,bu=bu,bv=bv)
                if sc>best[0]: best=(round(sc,4),sh,round(us+dus,3),cp,round(vs+dvs,3),rp,fr,fc,bu,bv)
        out[sec]=best
for k,v in out.items(): print("C",k,v)
json.dump({str(k):[float(x) for x in v] for k,v in out.items()},open("G8_fit2.json","w"))
