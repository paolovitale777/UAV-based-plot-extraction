"""G8 block: field coordinates (u across, v along the beds) of every valid pixel -> G8_pts.npz."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np
z=np.load("G8_raw.npz"); n,rd,t=z["nir"],z["red"],z["t"]; a,b,c,d_,e,f=t
H,W=n.shape; yy,xx=np.mgrid[0:H,0:W]; X=c+(xx+0.5)*a; Y=f+(yy+0.5)*e
ok=(n>-1)&(rd>-1)
th=np.radians(60.7); u=X*np.cos(th)+Y*np.sin(th); v=-X*np.sin(th)+Y*np.cos(th)
np.savez("G8_pts.npz",u=u[ok].astype(np.float64),v=v[ok].astype(np.float64),nir=n[ok],red=rd[ok])
