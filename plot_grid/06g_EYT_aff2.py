"""EYT: scan of the skew and Powell -> EYT_aff2.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
from scipy.optimize import minimize

exec(open(os.path.join(CODE,"eytaff.py")).read())
aff={int(k):np.array(v) for k,v in json.load(open("EYT_aff.json")).items()}
out={}
for sec in (1,2,3,4):
    m=(j.sec==sec).values; pc=j.pcol.values[m]; k=j.r_map.values[m]; y=j.ndvi_20240819.values[m]
    f=lambda p: -cc(ext(p,pc,k),y)
    best=(f(aff[sec]),aff[sec])
    for a1 in np.arange(0.010,0.0261,0.002):
        for dus in np.arange(-0.6,0.61,0.1):
            p=aff[sec].copy(); p[2]=a1; p[0]=aff[sec][0]+dus-(a1-aff[sec][2])*26
            v=f(p)
            if v<best[0]: best=(v,p)
    r=minimize(f,best[1],method="Powell",options={"xtol":1e-4,"ftol":1e-5,"maxfev":4000})
    pbest=r.x if r.fun<best[0] else best[1]
    out[sec]=pbest.tolist(); print("sec",sec,"r = %.3f"%(-min(r.fun,best[0])),"a1 %.4f cp %.4f rp %.4f s %.4f"%(pbest[2],pbest[1],pbest[5],pbest[7]),flush=True)
json.dump(out,open("EYT_aff2.json","w"))
