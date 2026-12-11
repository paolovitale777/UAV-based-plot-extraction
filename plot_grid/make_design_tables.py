"""Field design of the El Batan 2024 trials -> el_batan_2024/design_PC.csv and el_batan_2024/design_EYT.csv.

PC (lotes G8 and F8): plot, line code, Lote, Section, Row and Col, the design columns of the field book
(input_blues_PC.txt; no trait or index column is read).
EYT (lote E8): plot number, section, column within the section (pcol, 0-9) and map row (r_map, 1-52) from the
sowing maps 'SECCION <k> LOTE E8 GUILLERMO.xlsx', with the trial row and col of the field book (input_blue_EYT.txt).

Usage: HTP_ROOT=/path/to/HTP_el_batan python3 make_design_tables.py
"""
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "_paths.py")).read())
import pandas as pd, os
OUT = os.path.join(CODE, "el_batan_2024"); os.makedirs(OUT, exist_ok=True)

# PC: design columns of the field book, in file order
d = pd.read_csv(os.path.join(ROOT, "input_blues_PC.txt"), sep="\t", usecols=["plot", "code", "Lote", "Section", "Row", "Col"])
d.to_csv(os.path.join(OUT, "design_PC.csv"), index=False)

# EYT: plot positions read from the sowing maps (same parsing as 05_EYT_map.py)
recs = []
for sec in (1, 2, 3, 4):
    m = pd.read_excel(os.path.join(ROOT, f"SECCION {sec} LOTE E8 GUILLERMO.xlsx"), sheet_name=0, header=None)
    hr = [i for i in range(len(m)) if (m.iloc[i] == ":").any()][0]; hc = list(m.iloc[hr]); lc = hc.index(":")
    cols = {j: int(hc[j]) for j in range(lc + 1, len(hc)) if isinstance(hc[j], (int, float)) and pd.notna(hc[j])}
    prow = 0
    for i in range(hr + 1, len(m)):
        lab = m.iat[i, lc]
        if not isinstance(lab, (int, float)) or pd.isna(lab): continue
        for j, c in cols.items():
            recs.append((sec, prow, c - 1, int(lab), m.iat[i, j]))
        prow += 1
m = pd.DataFrame(recs, columns=["sec", "prow", "pcol", "rowlab", "cell"])
num = m[pd.to_numeric(m.cell, errors="coerce").notna()].copy(); num["PLOT"] = num.cell.astype(int)
e = pd.read_csv(os.path.join(ROOT, "input_blue_EYT.txt"), sep="\t"); e.columns = e.columns.str.strip()
j = num.merge(e[["PLOT", "row", "col"]], on="PLOT", how="inner")
j["r_map"] = 52 - j.prow          # map row counted from the south end of the section
j[["PLOT", "sec", "pcol", "r_map", "row", "col"]].to_csv(os.path.join(OUT, "design_EYT.csv"), index=False)
print("design_PC.csv:", len(d), "plots; design_EYT.csv:", len(j), "plots")
