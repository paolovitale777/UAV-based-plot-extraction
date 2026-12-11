"""F8: search of orientation and start for each section (prints; the rounded result is the 'init' table of 03c)."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("F8")
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","Lote","Section","Row","Col","NDVI_20240819"])
F=d[d.Lote=="F8"]
for sec in (1,2):
    s=F[F.Section==sec]; y=s.NDVI_20240819.values; nc=50; best=[]
    for fr in (0,1):
      for fc in (0,1):
        ci=np.where(fc,nc-s.Col.values,s.Col.values-1); ri=np.where(fr,58-s.Row.values,s.Row.values-1)
        for us in np.arange(2136214,2136300,0.25):
          for vs in np.arange(606664,606682,0.3):
            best.append((corr(B.ext(ci,ri,us,0.757,vs,1.81),y),fr,fc,round(us,2),round(vs,2)))
    best.sort(reverse=True); print("F8 sec",sec,[tuple(np.round(b,3)) for b in best[:4]],flush=True)
