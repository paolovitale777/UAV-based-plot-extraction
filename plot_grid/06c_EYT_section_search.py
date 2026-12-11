"""EYT: search per section -> EYT_fit_sec.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("EYT"); j=pd.read_csv("e8map.csv"); out={}
bp0=0.752; U0=2136223.6
for sec in (1,2,3,4):
    s=j[j.sec==sec]; y=s.ndvi_20240819.values; res=[]
    base=U0+bp0*(2*(sec-1)*10+(1 if sec>=3 else 0))
    for pr in (0,1):
      for fr in (0,1):
        pc=np.where(pr,9-s.pcol.values,s.pcol.values); k=np.where(fr,52-s.prow.values,s.prow.values)
        for us in np.arange(base-1.6,base+1.61,0.1):
          for cp in np.arange(1.46,1.5401,0.01):
            for rp in np.arange(1.97,2.031,0.005):
              for vs in np.arange(606784.5,606787.51,0.1):
                x=B.box(vs+k*rp+0.3,vs+(k+1)*rp-0.3,us+pc*cp+0.15,us+(pc+1)*cp-0.15)
                res.append((round(corr(x,y),4),pr,fr,round(us,2),round(cp,3),round(rp,3),round(vs,2)))
    res.sort(reverse=True); out[sec]=res[0]; print("sec",sec,res[:3],flush=True)
json.dump({str(k):[float(x) for x in v] for k,v in out.items()},open("EYT_fit_sec.json","w"))
