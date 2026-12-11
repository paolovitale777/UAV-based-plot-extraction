"""EYT: registration of 8-row windows of each section on the grid of EYT_aff2.json (prints only). In section 4 the best
offsets grow steadily along the field; the restart point of 06h (more skew, shorter row pitch) was set from this printout."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
from scipy.optimize import minimize
exec(open(os.path.join(CODE,"eytaff.py")).read())
aff={int(k):np.array(v) for k,v in json.load(open("EYT_aff2.json")).items()}
for sec in (1,2,3,4):
    line=[]
    for rb in range(0,53,8):
        m=((j.sec==sec)&(j.r_map>=rb)&(j.r_map<rb+8)).values
        if m.sum()<30: continue
        pc=j.pcol.values[m]; k=j.r_map.values[m]; y=j.ndvi_20240819.values[m]
        ua,va,cp,rp=geom(aff[sec],pc,k); best=(-1,0,0)
        for du in np.arange(-1.0,1.01,0.05):
            for dv in np.arange(-1.5,1.51,0.1):
                c=cc(B.box(va+dv+0.3,va+dv+rp-0.3,ua+du+0.15,ua+du+cp-0.15),y)
                if c>best[0]: best=(c,du,dv)
        c0=cc(B.box(va+0.3,va+rp-0.3,ua+0.15,ua+cp-0.15),y)
        line.append("rows %2d+: %.2f->%.2f (du %+.2f dv %+.1f)"%(rb,c0,best[0],best[1],best[2]))
    print("sec",sec,"\n  "+"\n  ".join(line),flush=True)
