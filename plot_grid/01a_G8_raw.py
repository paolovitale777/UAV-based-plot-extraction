"""G8 block: NIR and red of flight 1 at 0.05 m -> G8_raw.npz."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import rasterio, glob, numpy as np
from rasterio.merge import merge
th=np.radians(60.7)
# G8 block corners in (u,v): u 2136218..2136326, v 606550..606668 -> back to X,Y
U=np.array([2136218,2136326,2136326,2136218]); V=np.array([606550,606550,606668,606668])
X=U*np.cos(th)-V*np.sin(th); Y=U*np.sin(th)+V*np.cos(th)
bb=(X.min(),Y.min(),X.max(),Y.max())
def get(b):
    a,t=merge([rasterio.open(f) for f in sorted(glob.glob(TILES("batan1",f"batan1_transparent_reflectance_{b}_*.tif")))],bounds=bb,res=0.05,indexes=[1],nodata=-10000); return a[0],t
n,t=get("nir"); r,_=get("red")
np.savez_compressed("G8_raw.npz",nir=n,red=r,t=np.array(t)[:6])
print(n.shape)
