"""Block positions and alley runs in field coordinates (prints only; the measurements behind the starting values of 02a, 03b and 06b)."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np
nd=np.load("nd01.npy"); t=np.load("t01.npy"); a,b,c,d,e,f=t
H,W=nd.shape; yy,xx=np.mgrid[0:H,0:W]; X=c+(xx+0.5)*a; Y=f+(yy+0.5)*e
ok=np.isfinite(nd); X,Y,V=X[ok],Y[ok],nd[ok]
th=np.radians(60.7); u=X*np.cos(th)+Y*np.sin(th); v=-X*np.sin(th)+Y*np.cos(th)
np.savez("uv.npz",u=u.astype(np.float32),v=v.astype(np.float32),V=V)
bins=np.arange(v.min(),v.max(),1.0); cnt,_=np.histogram(v,bins); veg,_=np.histogram(v[V>0.5],bins)
fr=veg/np.maximum(cnt,1)
run=fr>0.6
print("v range",round(v.min()),round(v.max()))
s=None
for i,x in enumerate(run):
    if x and s is None: s=i
    if (not x or i==len(run)-1) and s is not None:
        if i-s>15: print("block v %.0f..%.0f len %d m"%(bins[s],bins[i],i-s))
        s=None
z=np.load("uv.npz"); u,v,V=z["u"],z["v"],z["V"]
r=0.25; ub=np.arange(u.min(),u.max()+r,r); vb=np.arange(v.min(),v.max()+r,r)
s,_,_=np.histogram2d(v,u,[vb,ub],weights=V); c,_,_=np.histogram2d(v,u,[vb,ub]); img=s/np.where(c>0,c,np.nan)
np.savez("rot.npz",img=img.astype(np.float32),u0=ub[0],v0=vb[0],r=r)
z=np.load("rot.npz"); img,u0,v0,r=z["img"],float(z["u0"]),float(z["v0"]),float(z["r"])
U=lambda j:u0+j*r
def rows(a,b): return slice(int((a-v0)/r),int((b-v0)/r))
for name,(va,vb) in {"top(G8?)":(606565,606655),"middle(F8?)":(606680,606770)}.items():
    p=np.nanmean(img[rows(va,vb),:],axis=0); uu=U(np.arange(len(p)))
    m=(uu>2136205)&(uu<2136340); pp=p[m]; uu=uu[m]
    low=np.flatnonzero(pp<0.45)
    g=[];s=low[0];prev=low[0]
    for k in low[1:]:
        if k!=prev+1: g.append((s,prev)); s=k
        prev=k
    g.append((s,prev))
    print(name,"u low runs (alleys/edges):",[(round(uu[a],1),round(uu[b]-uu[a]+r,2)) for a,b in g if b-a>=2])
