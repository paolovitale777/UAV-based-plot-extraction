"""Rotation angle of the field (prints 'angle 60.7...'; the scripts below use 60.7 degrees)."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import rasterio, glob, numpy as np
from rasterio.merge import merge
def mos(b,res):
    a,t=merge([rasterio.open(f) for f in sorted(glob.glob(TILES("batan1",f"batan1_transparent_reflectance_{b}_*.tif")))],res=res,indexes=[1],nodata=-10000); return a[0],t
n,t=mos("nir",0.1); r,_=mos("red",0.1)
nd=np.where(n>-1,(n-r)/(n+r+1e-9),np.nan)
np.save("nd01.npy",nd.astype(np.float32)); np.save("t01.npy",np.array(t)[:6])
H,W=nd.shape; yy,xx=np.mgrid[0:H,0:W]; X=t.c+(xx+0.5)*t.a; Y=t.f+(yy+0.5)*t.e
ok=np.isfinite(nd); X,Y,V=X[ok],Y[ok],nd[ok]
# refine angle: maximise sharpness of profile of NDVI along u
best=None
for a in np.arange(55,65.01,0.1):
    th=np.radians(a); u=X*np.cos(th)+Y*np.sin(th)
    sel=(V>0); h,_=np.histogram(u[sel],bins=np.arange(u.min(),u.max(),0.1),weights=V[sel]); c,_=np.histogram(u[sel],bins=np.arange(u.min(),u.max(),0.1))
    p=h/np.maximum(c,1); s=np.var(np.diff(p))
    if best is None or s>best[0]: best=(s,a)
print("angle",best[1])
