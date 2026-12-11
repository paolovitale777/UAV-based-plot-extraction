"""EYT: restart for section 4 and Powell -> EYT_aff3.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
from scipy.optimize import minimize

exec(open(os.path.join(CODE,"eytaff.py")).read())
aff={int(k):np.array(v) for k,v in json.load(open("EYT_aff2.json")).items()}
sec=4; m=(j.sec==sec).values; pc=j.pcol.values[m]; k=j.r_map.values[m]; y=j.ndvi_20240819.values[m]
# restart for section 4 from the drift seen in its row windows (shift across +0.0125 m per row, row pitch -0.0146 m)
p=aff[4].copy(); p[2]+=0.0125; p[0]+=-0.05; p[5]-=0.0146; p[4]+=0.4
f=lambda p: -cc(ext(p,pc,k),y)
print("start r %.3f"%-f(p))
r=minimize(f,p,method="Powell",options={"xtol":1e-4,"ftol":1e-5,"maxfev":4000})
print("sec 4 r = %.3f"%-r.fun,"a1 %.4f rp %.4f cp %.4f"%(r.x[2],r.x[5],r.x[1]))
aff[4]=r.x; json.dump({str(k):v.tolist() for k,v in aff.items()},open("EYT_aff3.json","w"))
