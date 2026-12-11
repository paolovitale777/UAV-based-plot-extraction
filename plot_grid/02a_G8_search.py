"""G8: search of orientation, start and pitch for each section (prints; the rounded result is the 'start' table of 02b)."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, json, os
exec(open(os.path.join(CODE,"fitG8.py")).read())
init={1:(2136222.85,0.775,0),2:(2136262.35,0.753,1),3:(2136301.0,0.770,0)}
R0=raster(0.0)
for sec,(us0,cp0,fr0) in init.items():
    s=G[G.Section==sec].reset_index(drop=True); y=s.NDVI_20240819.values; nc=s.Col.max()
    best=(-1,)
    for fr in (0,1):
      for fc in (0,1):
        for us in np.arange(us0-1.0,us0+1.01,0.1):
          for cp in np.arange(cp0-0.02,cp0+0.021,0.005):
            for vs in np.arange(606554,606560.01,0.15):
              for rp in np.arange(1.79,1.84,0.005):
                sc,_=score(s,R0,(us,cp,vs,rp,fr,fc,nc),y)
                if sc>best[0]: best=(sc,fr,fc,round(us,2),round(cp,3),round(vs,2),round(rp,3))
    print("A section",sec,best,flush=True)
