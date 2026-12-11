import numpy as np, pandas as pd
class Blk:
    def __init__(s,name,sh=0.0,r=0.05):
        z=np.load(f"{name}_pts.npz"); s.u,s.v=z["u"],z["v"]; s.nd=(z["nir"]-z["red"])/(z["nir"]+z["red"]+1e-9); s.r=r; s.u0=s.u.min(); s.v0=s.v.min()-3; s.set_shear(sh)
    def set_shear(s,sh):
        vv=s.v+sh*(s.u-2136270); i=((vv-s.v0)/s.r).astype(int); j=((s.u-s.u0)/s.r).astype(int)
        S=np.zeros((i.max()+1,j.max()+1)); C=np.zeros_like(S); np.add.at(S,(i,j),s.nd); np.add.at(C,(i,j),1)
        s.I=np.pad(S.cumsum(0).cumsum(1),((1,0),(1,0))); s.N=np.pad(C.cumsum(0).cumsum(1),((1,0),(1,0))); s.sh=sh
    def box(s,va,vb,ua,ub):
        sh=np.array(s.I.shape)-1; r=s.r
        i0=np.clip(((va-s.v0)/r).astype(int),0,sh[0]); i1=np.clip(((vb-s.v0)/r).astype(int),0,sh[0]); j0=np.clip(((ua-s.u0)/r).astype(int),0,sh[1]); j1=np.clip(((ub-s.u0)/r).astype(int),0,sh[1])
        S=s.I[i1,j1]-s.I[i0,j1]-s.I[i1,j0]+s.I[i0,j0]; C=s.N[i1,j1]-s.N[i0,j1]-s.N[i1,j0]+s.N[i0,j0]; return np.where(C>20,S/np.maximum(C,1),np.nan)
    def ext(s,ci,ri,us,cp,vs,rp,bu=0.1,bv=0.4):
        return s.box(vs+ri*rp+bv,vs+(ri+1)*rp-bv,us+ci*cp+bu,us+(ci+1)*cp-bu)
def corr(x,y):
    ok=np.isfinite(x); return np.corrcoef(x[ok],y[ok])[0,1] if ok.sum()>100 else -1
def refine(B,ci,ri,y,us,cp,vs,rp,nrow,ncol,q=0.0,iters=3,rv=0.3,rc=0.15,bu=0.1,bv=0.4):
    dvr=np.zeros(nrow); duc=np.zeros(ncol)
    def pos(i): return vs+i*rp+q*i**2
    for it in range(iters):
        for k in np.unique(ri):
            m=ri==k; best=(1e9,0)
            for dd in np.arange(-rv,rv+0.01,0.05):
                p=pos(k)+dd; ua=us+ci[m]*cp+duc[ci[m]]
                x=B.box(np.full(m.sum(),p+bv),np.full(m.sum(),p+rp-bv),ua+bu,ua+cp-bu)
                if np.isfinite(x).sum()<3: continue
                e=np.nanmean((x-np.nanmean(x)-(y[m]-y[m].mean()))**2)
                if e<best[0]: best=(e,dd)
            dvr[k]=best[1]
        for k in np.unique(ci):
            m=ci==k; best=(1e9,0)
            for dd in np.arange(-rc,rc+0.01,0.025):
                p=pos(ri[m])+dvr[ri[m]]; ua=us+k*cp+dd
                x=B.box(p+bv,p+rp-bv,np.full(m.sum(),ua+bu),np.full(m.sum(),ua+cp-bu))
                if np.isfinite(x).sum()<3: continue
                e=np.nanmean((x-np.nanmean(x)-(y[m]-y[m].mean()))**2)
                if e<best[0]: best=(e,dd)
            duc[k]=best[1]
    p=pos(ri)+dvr[ri]; ua=us+ci*cp+duc[ci]
    return B.box(p+bv,p+rp-bv,ua+bu,ua+cp-bu),dvr,duc
