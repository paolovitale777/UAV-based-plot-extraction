"""F8 block: NIR and red of flight 1 at 0.05 m and field coordinates of every valid pixel -> F8_pts.npz."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import rasterio, glob, numpy as np, os, json, pandas as pd
from rasterio.merge import merge
th=np.radians(60.7)
def prep(name,ur,vr):
    U=np.array([ur[0],ur[1],ur[1],ur[0]]); V=np.array([vr[0],vr[0],vr[1],vr[1]])
    X=U*np.cos(th)-V*np.sin(th); Y=U*np.sin(th)+V*np.cos(th); bb=(X.min(),Y.min(),X.max(),Y.max())
    out={}
    for b in ("nir","red","green","blue","red edge"):
        a,t=merge([rasterio.open(f) for f in sorted(glob.glob(TILES("batan1",f"batan1_transparent_reflectance_{b}_*.tif")))],bounds=bb,res=0.05,indexes=[1],nodata=-10000); out[b]=a[0]
    a_,b_,c,d_,e,f=np.array(t)[:6]; H,W=out["nir"].shape; yy,xx=np.mgrid[0:H,0:W]; X=c+(xx+0.5)*a_; Y=f+(yy+0.5)*e
    ok=(out["nir"]>-1)&(out["red"]>-1); u=X*np.cos(th)+Y*np.sin(th); v=-X*np.sin(th)+Y*np.cos(th)
    np.savez(f"{name}_pts.npz",u=u[ok],v=v[ok],nir=out["nir"][ok],red=out["red"][ok])
    print(name,ok.sum())
prep("F8",(2136212,2136334),(606660,606792))
