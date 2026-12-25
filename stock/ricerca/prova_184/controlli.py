"""Prova 184, controlli: V2 rifatta contro quella salvata; accordo fra data prevista e data vera. Uso: python3 -m stock.ricerca.prova_184.controlli v2 | date"""
import sys
import numpy as np, pandas as pd
from stock.ricerca.prova_184 import prova as P


def v2():
    R = []
    for a in P.ANNI:
        s = pd.read_parquet(P.DATI / f"p176_v2b_{a}.parquet", columns=["g", "sim", "V2"]); n = pd.read_parquet(P.D / f"pred_V2_{a}.parquet")
        x = s.merge(n[n.tav == 0], on=["g", "sim"], how="outer"); c = pd.read_parquet(P.D / "tav_completo.parquet", columns=["g", "sim", "V2"]); c = c[c.g.dt.year == a].merge(n[n.tav == 1], on=["g", "sim"], how="outer")
        R.append(dict(anno=a, righe_partenza=len(x), differenza_partenza=float((x.V2 - x.p).abs().max()), mancanti=int((x.V2.isna() | x.p.isna()).sum()), righe_completo=len(c), differenza_completo=float((c.V2 - c.p).abs().max())))
    R = pd.DataFrame(R); R.to_csv(P.RIS / "controllo_v2.csv", index=False); print(R.to_string(index=False))


def date():
    R = []
    for f in ("partenza", "completo"):
        Z = pd.read_parquet(P.D / f"tav_{f}.parquet", columns=["g", "distanza", "distanza_v", "stanotte", "stanotte_v"]); Z = Z[Z.g.dt.year >= 2018]; q = Z[(Z.distanza.abs() < 15) & (Z.distanza_v < 15) & (Z.distanza_v > 0)]; e = (q.distanza - q.distanza_v).abs()
        R.append(dict(tavola=f, righe_con_previsione=len(q), scarto_0=float((e == 0).mean()), entro_1=float((e <= 1).mean()), entro_5=float((e <= 5).mean()), stanotte_vero_preso=float(Z.stanotte[Z.stanotte_v == 1].mean()), previsto_giusto=float(Z.stanotte_v[Z.stanotte == 1].mean())))
    R = pd.DataFrame(R); R.to_csv(P.RIS / "controllo_date.csv", index=False); print(R.to_string(index=False))


if __name__ == "__main__": {"v2": v2, "date": date}[sys.argv[1]]()
