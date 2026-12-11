"""EYT: plot table with field row (r_map) and column -> eyt_diag.csv."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import numpy as np, os, json, pandas as pd
exec(open(os.path.join(CODE,"gfit.py")).read())
B=Blk("EYT"); j=pd.read_csv("e8map.csv")
e=pd.read_csv(os.path.join(ROOT,"input_blue_EYT.txt"),sep="\t"); e.columns=e.columns.str.strip()
j=j.merge(e[["PLOT","REP","lattice","BLOCK"]],on="PLOT")
j["c_map"]=(j.sec-1)*10+j.pcol; j["r_map"]=52-j.prow
f2={int(k):v for k,v in json.load(open("EYT_fit2.json")).items()}
x=np.full(len(j),np.nan)
for sec in (1,2,3,4):
    c0,sh,pr,fr,us,cp,rp,vs,bv=f2[sec]; B.set_shear(sh); m=(j.sec==sec).values; pc=j.pcol.values[m]; k=52-j.prow.values[m]
    x[m]=B.box(vs+k*rp+bv,vs+(k+1)*rp-bv,us+pc*cp+0.15,us+(pc+1)*cp-0.15)
j["x"]=x
j["rb"]=j.r_map//10
j.to_csv("eyt_diag.csv",index=False)
