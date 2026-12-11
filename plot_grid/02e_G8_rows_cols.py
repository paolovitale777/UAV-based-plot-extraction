"""G8: shift of each row (+-0.3 m) and column (+-0.15 m) -> G8_adj.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, os
exec(open(os.path.join(CODE,"meth.py")).read())
nd=(nir-red)/(nir+red+1e-9)
f3={int(k):v for k,v in json.load(open("G8_fit3.json")).items()}
cache={}; allx=[];ally=[]; adj={}
for sec in (1,2,3):
    c0,sh,q,rp,vs,us,cp,fr,fc=f3[sec]
    if sh not in cache: cache[sh]=integ(nd,sh)
    J=cache[sh]; s=G[G.Section==sec].reset_index(drop=True); y=s.NDVI_20240819.values; nc=s.Col.max()
    ci=np.where(fc,nc-s.Col.values,s.Col.values-1).astype(int); ri=np.where(fr,58-s.Row.values,s.Row.values-1).astype(int)
    dvr=np.zeros(58); duc=np.zeros(nc)
    def ext():
        pos=vs+ri*rp+q*ri**2+dvr[ri]; ua=us+ci*cp+duc[ci]
        return box(*J,pos+0.4,pos+rp-0.4,ua+0.1,ua+cp-0.1)
    for it in range(3):
        for k in range(58):
            m=ri==k; best=(1e9,0)
            for dd in np.arange(-0.3,0.31,0.05):
                pos=vs+k*rp+q*k**2+dd; ua=us+ci[m]*cp+duc[ci[m]]
                x=box(*J,np.full(m.sum(),pos+0.4),np.full(m.sum(),pos+rp-0.4),ua+0.1,ua+cp-0.1)
                e=np.nanmean((x-x.mean()-(y[m]-y[m].mean()))**2); 
                if e<best[0]: best=(e,dd)
            dvr[k]=best[1]
        for k in range(nc):
            m=ci==k; best=(1e9,0)
            for dd in np.arange(-0.15,0.151,0.025):
                pos=vs+ri[m]*rp+q*ri[m]**2+dvr[ri[m]]; ua=us+k*cp+dd
                x=box(*J,pos+0.4,pos+rp-0.4,np.full(m.sum(),ua+0.1),np.full(m.sum(),ua+cp-0.1))
                e=np.nanmean((x-x.mean()-(y[m]-y[m].mean()))**2)
                if e<best[0]: best=(e,dd)
            duc[k]=best[1]
    x=ext(); ok=np.isfinite(x); print("E sec",sec,"before %.3f after %.3f"%(c0,np.corrcoef(x[ok],y[ok])[0,1]), "row shifts range",dvr.min(),dvr.max(),"col shifts range",duc.min(),duc.max(),flush=True)
    allx+=list(x); ally+=list(y); adj[sec]={"dvr":dvr.tolist(),"duc":duc.tolist()}
allx=np.array(allx); ally=np.array(ally); ok=np.isfinite(allx); print("G8 all plots r = %.3f"%np.corrcoef(allx[ok],ally[ok])[0,1])
json.dump(adj,open("G8_adj.json","w"))
