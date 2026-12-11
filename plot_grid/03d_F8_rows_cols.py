"""F8: shift of each row and column -> F8_adj.json."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("F8"); fit={int(k):v for k,v in json.load(open("F8_fit.json")).items()}
d=pd.read_csv(f"{ROOT}/input_blues_PC.txt",sep="\t",usecols=["plot","Lote","Section","Row","Col","NDVI_20240819"])
F=d[d.Lote=="F8"]; adj={}; X=[];Y=[]
for sec in (1,2):
    c0,sh,us,cp,vs,rp,fr=fit[sec]; s=F[F.Section==sec]; y=s.NDVI_20240819.values
    ci=(s.Col.values-1).astype(int); ri=np.where(fr,58-s.Row.values,s.Row.values-1).astype(int)
    x,dvr,duc=refine(B,ci,ri,y,us,cp,vs,rp,58,50)
    print("F8 sec",sec,"before %.3f after %.3f"%(c0,corr(x,y)),flush=True); adj[sec]={"dvr":dvr.tolist(),"duc":duc.tolist()}; X+=list(x);Y+=list(y)
print("F8 all r = %.3f"%corr(np.array(X),np.array(Y))); json.dump(adj,open("F8_adj.json","w"))
