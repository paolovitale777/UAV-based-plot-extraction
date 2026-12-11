import numpy as np, pandas as pd, json
z=np.load("G8_pts.npz"); u,v,nir,red=z["u"],z["v"],z["nir"],z["red"]
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","Lote","Section","Row","Col","NDVI_20240819","nir_20240819","red_20240819"])
G=d[d.Lote=="G8"].reset_index(drop=True)
fit={int(k):v for k,v in json.load(open("G8_fit2.json")).items()}
r=0.05; u0,v0=u.min(),v.min()-3
def integ(val,sh,mask=None):
    vv=v+sh*(u-2136270); i=((vv-v0)/r).astype(int); j=((u-u0)/r).astype(int)
    m=np.ones_like(val,bool) if mask is None else mask
    S=np.zeros((i.max()+1,j.max()+1)); C=np.zeros_like(S); np.add.at(S,(i[m],j[m]),val[m]); np.add.at(C,(i[m],j[m]),1)
    return np.pad(S.cumsum(0).cumsum(1),((1,0),(1,0))),np.pad(C.cumsum(0).cumsum(1),((1,0),(1,0)))
def box(I,N,va,vb,ua,ub):
    sh=np.array(I.shape)-1
    i0=np.clip(((va-v0)/r).astype(int),0,sh[0]); i1=np.clip(((vb-v0)/r).astype(int),0,sh[0]); j0=np.clip(((ua-u0)/r).astype(int),0,sh[1]); j1=np.clip(((ub-u0)/r).astype(int),0,sh[1])
    S=I[i1,j1]-I[i0,j1]-I[i1,j0]+I[i0,j0]; C=N[i1,j1]-N[i0,j1]-N[i1,j0]+N[i0,j0]; return np.where(C>5,S/np.maximum(C,1),np.nan)
def cells(s,p,bu,bv):
    sc,sh,us,cp,vs,rp,fr,fc=p[:8]; nc=s.Col.max()
    ci=np.where(fc,nc-s.Col.values,s.Col.values-1); ri=np.where(fr,58-s.Row.values,s.Row.values-1)
    return vs+ri*rp+bv,vs+(ri+1)*rp-bv,us+ci*cp+bu,us+(ci+1)*cp-bu
