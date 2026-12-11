"""Offsets of flights 2 and 4 to flight 1 in 30 m windows and robust affine fit -> affine_flights.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json
exec(open(os.path.join(CODE,"reg.py")).read())
out={}
for fl in ("batan2","batan4"):
    p=shift(fl); good=p[(p[:,4]>0.5)&(p[:,5]<0.9)]
    print(fl,"windows",len(p),"good",len(good))
    # robust affine fit dE,dN = a + b*x + c*y
    X=np.c_[np.ones(len(good)),good[:,0]-516350,good[:,1]-2159885]; keep=np.ones(len(good),bool)
    for it in range(5):
        cE=np.linalg.lstsq(X[keep],good[keep,2],rcond=None)[0]; cN=np.linalg.lstsq(X[keep],good[keep,3],rcond=None)[0]
        res_=np.hypot(X@cE-good[:,2],X@cN-good[:,3]); keep=res_<max(0.3,2.5*np.median(res_[keep]))
    print("  affine dE = %.3f %+.5f*x %+.5f*y ; dN = %.3f %+.5f*x %+.5f*y  (x,y in m from field centre)"%(*cE,*cN))
    print("  inliers",keep.sum(),"median residual %.2f m"%np.median(res_[keep]))
    out[fl]={"cE":cE.tolist(),"cN":cN.tolist()}
    np.save(f"shifts_{fl}.npy",p)
json.dump(out,open("affine_flights.json","w"))
