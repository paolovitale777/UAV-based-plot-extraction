"""EYT: shear and polygon length -> EYT_fit2.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("EYT"); j=pd.read_csv("e8map.csv"); f={int(k):v for k,v in json.load(open("EYT_fit_sec.json")).items()}; out={}
for sh in (-0.006,-0.003,0.0,0.003,0.006):
    B.set_shear(sh)
    for sec in (1,2,3,4):
        c0,pr,fr,us,cp,rp,vs=f[sec]; s=j[j.sec==sec]; y=s.ndvi_20240819.values
        pc=np.where(pr,9-s.pcol.values,s.pcol.values); k=np.where(fr,52-s.prow.values,s.prow.values); best=out.get(sec,(-1,))
        for dus in np.arange(-0.3,0.31,0.05):
          for cpp in np.arange(cp-0.03,cp+0.031,0.01):
            for rpp in np.arange(rp-0.01,rp+0.011,0.0025):
              for dvs in np.arange(-0.4,0.41,0.1):
                for bv in (0.3,0.45):
                  x=B.box(vs+dvs+k*rpp+bv,vs+dvs+(k+1)*rpp-bv,us+dus+pc*cpp+0.15,us+dus+(pc+1)*cpp-0.15)
                  c=corr(x,y)
                  if c>best[0]: best=(round(c,4),sh,pr,fr,round(us+dus,3),round(cpp,3),round(rpp,4),round(vs+dvs,3),bv)
        out[sec]=best
for k,v in out.items(): print(k,v)
json.dump({str(k):[float(x) for x in v] for k,v in out.items()},open("EYT_fit2.json","w"))
