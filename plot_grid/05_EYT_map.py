"""EYT (E8, 4 sections): plot numbers and their position (section, map row, map column) from the sowing maps
'SECCION <k> LOTE E8 GUILLERMO.xlsx', joined to the earlier NDVI of 19 August -> e8map.csv."""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import pandas as pd, numpy as np
recs=[]
for sec in (1,2,3,4):
    d=pd.read_excel(os.path.join(ROOT,f"SECCION {sec} LOTE E8 GUILLERMO.xlsx"),sheet_name=0,header=None)
    # find header row containing ':' and the column label positions 1..10
    hr=[i for i in range(len(d)) if (d.iloc[i]==":").any()][0]; hc=list(d.iloc[hr]); lc=hc.index(":")
    cols={j:int(hc[j]) for j in range(lc+1,len(hc)) if isinstance(hc[j],(int,float)) and pd.notna(hc[j])}
    prow=0
    for i in range(hr+1,len(d)):
        lab=d.iat[i,lc]
        if not isinstance(lab,(int,float)) or pd.isna(lab): continue
        for j,c in cols.items():
            v=d.iat[i,j]
            recs.append((sec,prow,c-1,int(lab),v))
        prow+=1
m=pd.DataFrame(recs,columns=["sec","prow","pcol","rowlab","cell"])
num=m[pd.to_numeric(m.cell,errors="coerce").notna()].copy(); num["PLOT"]=num.cell.astype(int)
e=pd.read_csv(os.path.join(ROOT,"input_blue_EYT.txt"),sep="\t"); e.columns=e.columns.str.strip()
j=num.merge(e[["PLOT","row","col","ndvi_20240819"]],on="PLOT",how="inner"); print("matched to EYT data:",len(j))
j.to_csv("e8map.csv",index=False)
