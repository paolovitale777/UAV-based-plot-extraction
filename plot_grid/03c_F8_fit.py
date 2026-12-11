"""F8: start, pitch and shear -> F8_fit.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("F8")
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","Lote","Section","Row","Col","NDVI_20240819"])
F=d[d.Lote=="F8"]; init={1:(2136223.75,606671.2,0),2:(2136262.5,606671.2,1)}; out={}
for sh in (0.0,0.003,0.006):
    B.set_shear(sh)
    for sec,(us0,vs0,fr) in init.items():
        s=F[F.Section==sec]; y=s.NDVI_20240819.values
        ci=s.Col.values-1; ri=np.where(fr,58-s.Row.values,s.Row.values-1); best=out.get(sec,(-1,))
        for us in np.arange(us0-0.3,us0+0.31,0.05):
          for cp in np.arange(0.748,0.7661,0.003):
            for vs in np.arange(vs0-0.5,vs0+0.51,0.05):
              for rp in np.arange(1.800,1.8201,0.002):
                c=corr(B.ext(ci,ri,us,cp,vs,rp),y)
                if c>best[0]: best=(round(c,4),sh,round(us,3),round(cp,4),round(vs,3),round(rp,4),fr)
        out[sec]=best; print(sh,sec,best,flush=True)
json.dump({str(k):[float(x) for x in v] for k,v in out.items()},open("F8_fit.json","w"))
