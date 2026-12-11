import numpy as np, pandas as pd, itertools, sys
z=np.load("G8_pts.npz"); u,v,nir,red=z["u"],z["v"],z["nir"],z["red"]
nd=(nir-red)/(nir+red+1e-9)
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","Lote","Section","Row","Col","NDVI_20240819"])
G=d[d.Lote=="G8"].reset_index(drop=True)
r=0.05; u0,v0=u.min(),v.min()
def raster(shear):
    vv=v+shear*(u-2136270)          # small rotation correction
    i=((vv-v0+3)/r).astype(int); j=((u-u0)/r).astype(int)
    Hh,Ww=i.max()+1,j.max()+1
    S=np.zeros((Hh,Ww)); C=np.zeros((Hh,Ww)); np.add.at(S,(i,j),nd); np.add.at(C,(i,j),1)
    I=np.pad(S.cumsum(0).cumsum(1),((1,0),(1,0))); N=np.pad(C.cumsum(0).cumsum(1),((1,0),(1,0)))
    return I,N,v0-3
def box(I,N,vo,va,vb,ua,ub):
    sh=np.array(I.shape)-1
    i0=np.clip(((va-vo)/r).astype(int),0,sh[0]); i1=np.clip(((vb-vo)/r).astype(int),0,sh[0])
    j0=np.clip(((ua-u0)/r).astype(int),0,sh[1]); j1=np.clip(((ub-u0)/r).astype(int),0,sh[1])
    S=I[i1,j1]-I[i0,j1]-I[i1,j0]+I[i0,j0]; Cc=N[i1,j1]-N[i0,j1]-N[i1,j0]+N[i0,j0]
    return np.where(Cc>20,S/np.maximum(Cc,1),np.nan)
def score(s,R,par,y,bu=0.1,bv=0.25):
    I,N,vo=R; us,cp,vs,rp,fr,fc,nc=par
    ci=np.where(fc,nc-s.Col.values,s.Col.values-1); ri=np.where(fr,58-s.Row.values,s.Row.values-1)
    x=box(I,N,vo,vs+ri*rp+bv,vs+(ri+1)*rp-bv,us+ci*cp+bu,us+(ci+1)*cp-bu); ok=np.isfinite(x)
    return np.corrcoef(x[ok],y[ok])[0,1] if ok.sum()>100 else -1, x
