import numpy as np, json, pandas as pd
from scipy.optimize import minimize
exec(open(os.path.join(CODE,"gfit.py")).read())
def cc(a,b):
    m=np.isfinite(a)&np.isfinite(b); return np.corrcoef(a[m],b[m])[0,1] if m.sum()>20 else -1
B=Blk("EYT"); B.set_shear(0.0); j=pd.read_csv("eyt_diag.csv"); f2={int(k):v for k,v in json.load(open("EYT_fit2.json")).items()}
def geom(p,pc,k):
    us,cp,a1,a2,vs,rp,q,s=p
    ua=us+pc*cp+a1*k+a2*k**2; va=vs+k*rp+q*k**2+s*pc
    return ua,va,cp,rp
def ext(p,pc,k,bu=0.15,bv=0.3):
    ua,va,cp,rp=geom(p,pc,k); return B.box(va+bv,va+rp-bv,ua+bu,ua+cp-bu)
