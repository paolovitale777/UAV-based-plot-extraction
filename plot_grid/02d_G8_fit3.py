"""G8: shear, pitch drift along the field (q) and start -> G8_fit3.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, os
exec(open(os.path.join(CODE,"meth.py")).read())
nd=(nir-red)/(nir+red+1e-9)
out={}
cache={}
for sec in (1,2,3):
    s=G[G.Section==sec].reset_index(drop=True); y=s.NDVI_20240819.values
    sc0,sh0,us,cp,vs,rp,fr,fc=fit[sec][:8]; nc=s.Col.max()
    ci=np.where(fc,nc-s.Col.values,s.Col.values-1); ri=np.where(fr,58-s.Row.values,s.Row.values-1)
    best=(-1,)
    for sh in np.arange(0.0,0.0121,0.002):
        if sh not in cache: cache[sh]=integ(nd,round(sh,4))
        J=cache[sh]
        for q in np.arange(-0.0002,0.00021,0.00005):
          for drp in np.arange(-0.006,0.0061,0.002):
            for dvs in np.arange(-0.3,0.31,0.05):
              pos=vs+dvs+ri*(rp+drp)+q*ri**2
              x=box(*J,pos+0.4,pos+rp-0.4,us+ci*cp+0.1,us+(ci+1)*cp-0.1); ok=np.isfinite(x)
              c=np.corrcoef(x[ok],y[ok])[0,1]
              if c>best[0]: best=(round(c,4),round(sh,4),q,round(rp+drp,4),round(vs+dvs,3))
    out[sec]=best+(us,cp,fr,fc); print("D",sec,out[sec],flush=True)
json.dump({str(k):[float(x) for x in v] for k,v in out.items()},open("G8_fit3.json","w"))
