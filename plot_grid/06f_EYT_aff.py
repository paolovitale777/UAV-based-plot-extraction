"""EYT: grid following the true bed direction, Powell from three starting skews -> EYT_aff.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
from scipy.optimize import minimize
exec(open(os.path.join(CODE,"eytaff.py")).read())
out={}
for sec in (1,2,3,4):
    c0,sh,pr,fr,us,cp,rp,vs,bv=f2[sec]; m=(j.sec==sec).values; pc=j.pcol.values[m]; k=j.r_map.values[m]; y=j.ndvi_20240819.values[m]
    # account for the raster shear used before: v shift per metre of u ~ sh -> per plot column ~ sh*cp
    best=None
    for a1 in (0.0,0.015,0.03):
        p0=np.array([us-0.4,cp,a1,0.0,vs,rp,0.0,-sh*cp])
        f=lambda p: -cc(ext(p,pc,k),y)
        r=minimize(f,p0,method="Powell",options={"xtol":1e-3,"ftol":1e-4,"maxfev":3000})
        if best is None or r.fun<best.fun: best=r
    out[sec]=best.x.tolist(); print("sec",sec,"r = %.3f"%(-best.fun),"params",np.round(best.x,4).tolist(),flush=True)
json.dump(out,open("EYT_aff.json","w"))
