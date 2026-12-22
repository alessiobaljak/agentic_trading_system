"""Prova 134, numeri accanto: anni, correlazioni con le promosse (13, 20, 50, 56, 88, 96, 116), concentrazione del guadagno.
Non calcola varianti: legge risultati/. Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.accanto
"""
from pathlib import Path

import pandas as pd

P = Path(__file__).resolve().parent
R = P.parent
r = pd.read_csv(P / "risultati" / "rendimenti_giornalieri.csv", index_col=0, parse_dates=True)

print("anni (%):")
print(((1 + r).groupby(r.index.year).prod() - 1).mul(100).round(1).to_string())

ALTRE = {13: ("serie_1.csv", "netto"), 20: ("chiuso_serie_CAL_vigilia_di_festa_SPY_lungo_completa.csv", "netto"),50: ("serie_nette.csv.gz", "B3_VIX9D_sopra_VIX_fuori"),
         56: ("rendimenti_giornalieri.csv", "4"), 88: ("rendimenti_giornalieri.csv", "V3_sul_conto"),
         96: ("rendimenti_giornalieri.csv", "V4"), 116: ("rendimenti_giornalieri.csv", "V5")}
righe = []
for n, (f, col) in ALTRE.items():
    d = pd.read_csv(R / f"prova_{n:03d}" / "risultati" / f, index_col=0, parse_dates=True)
    if col not in d:
        simili = [c for c in d.columns if col in str(c)]
        if len(simili) != 1:
            righe.append({"prova": n, "nota": f"colonna {col} non trovata"})
            continue
        col = simili[0]
    s = pd.to_numeric(d[col], errors="coerce").dropna()
    j = pd.concat([r[["V1", "V5"]], s.rename("x")], axis=1, join="inner")
    righe.append({"prova": n, "colonna": col, "giorni": len(j), "corr_V1": round(j.V1.corr(j.x), 2), "corr_V5": round(j.V5.corr(j.x), 2)})
t = pd.DataFrame(righe)
t.to_csv(P / "risultati" / "correlazioni.csv", index=False)
print(t.to_string(index=False))

o = pd.read_csv(P / "risultati" / "operazioni_V1.csv")
o = o.sort_values("resa", ascending=False)
top = o.head(max(1, int(round(len(o) * 0.07))))
print("V1 operazioni chiuse", len(o), "in guadagno", round((o.resa > 0).mean(), 3), "media", round(o.resa.mean(), 3), "mediana", round(o.resa.median(), 3),
      "quota della somma delle rese nel 7% migliore", round(top.resa.sum() / o.resa.sum(), 2),
      "giorni di calendario medi", int((pd.to_datetime(o.uscita) - pd.to_datetime(o.ingresso)).dt.days.mean()))
