"""EYT: search of the whole block (section order, orientation, bed pitch, start) -> EYT_fit.json; its bed pitch and start are bp0 and U0 in 06c."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("EYT"); j=pd.read_csv("e8map.csv"); y=j.ndvi_20240819.values
res=[]
for order in ("1234","4321"):
  for pr in (0,1):
    for fr in (0,1):
      secpos={int(s):i for i,s in enumerate(order)}
      sp=j.sec.map(secpos).values; pc=np.where(pr,9-j.pcol.values,j.pcol.values)
      bed=2*(sp*10+pc)+np.where(sp>=2,1,0)            # bed index of the plot's first bed (free bed after 2nd section)
      k=np.where(fr,52-j.prow.values,j.prow.values)
      for bp in np.arange(0.740,0.7601,0.004):
        for U0 in np.arange(2136222.6,2136225.01,0.1):
          ua=U0+bed*bp
          for rp in np.arange(1.98,2.101,0.01):
            for vs in np.arange(606783.5,606789.01,0.25):
              x=B.box(vs+k*rp+0.3,vs+(k+1)*rp-0.3,ua+0.15,ua+2*bp-0.15)
              res.append((round(corr(x,y),4),order,pr,fr,round(bp,3),round(U0,2),round(rp,3),round(vs,2)))
res.sort(reverse=True); print(res[:6]); json.dump([str(x) for x in res[0]],open("EYT_fit.json","w"))
