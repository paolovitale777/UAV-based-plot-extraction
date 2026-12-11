"""NDVI mosaics of flights 1, 2 and 4 at 0.1 m -> nd01_<flight>.npy."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import rasterio, glob, numpy as np, os, json
from rasterio.merge import merge
pref={"batan1":"batan1","batan2":"batan_2","batan4":"batan_4"}
bb=(516140,2159755,516560,2160015); res=0.1
for fl in ("batan1","batan2","batan4"):
    out=[]
    for b in ("nir","red"):
        a,t=merge([rasterio.open(f) for f in sorted(glob.glob(TILES(fl,f"{pref[fl]}_transparent_reflectance_{b}_*.tif")))],bounds=bb,res=res,indexes=[1],nodata=-10000); a=a[0].astype(np.float32); a[a<-1]=np.nan; out.append(a)
    nd=(out[0]-out[1])/(out[0]+out[1]); np.save(f"nd01_{fl}.npy",nd.astype(np.float32)); print(fl,nd.shape,flush=True)
