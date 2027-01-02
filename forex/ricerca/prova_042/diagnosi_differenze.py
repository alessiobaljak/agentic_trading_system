"""Prova 042: diagnosi dei prezzi d'acquisto e di vendita negli archivi degli scambi (solo differenze, nessun rendimento).

  python3 -m forex.ricerca.prova_042.diagnosi_differenze
Fatta prima della correzione dello strumento comune; le tabelle in diagnosi_assoluta/ servono solo al confronto, il calcolo usa differenze/.
Gli archivi grezzi restano in memoria.
"""
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from forex.ricerca import scarica
from forex.ricerca.prova_042.differenze import ANNI, DP, usato


def anno(a):
    mese = usato(a)[0]
    b = scarica._prendi(f"{scarica.BASE}/tick-data-quotes/usdjpy/{a}/{mese}",
                        {"date": a, "datemonth": f"{a}{mese:02d}", "platform": "ASCII", "timeframe": "T", "fxpair": "USDJPY"})
    d = scarica._csv(b, ["t", "bid", "ask", "v"], ",")
    t = scarica.ora_vera(pd.to_datetime(d["t"].str[:15], format="%Y%m%d %H%M%S"))
    x = ((d["ask"] - d["bid"]) / (d["ask"] + d["bid"]) * 2).to_numpy()
    d = pd.DataFrame({"s": np.abs(x), "segno": np.sign(x)}, index=t)
    d = d[d.index.notna()].sort_index()
    m = d["s"].groupby(d.index.floor("min")).median()
    ny = m.index.tz_localize("UTC").tz_convert("America/New_York")
    g = m.groupby([ny.dayofweek, ny.hour])
    out = pd.DataFrame({"minuti": g.size(), "media": g.mean(), "mediana": g.median(), "p90": g.quantile(0.9)}).rename_axis(["giorno", "ora"])
    (DP / "diagnosi_assoluta").mkdir(exist_ok=True)
    out.to_csv(DP / "diagnosi_assoluta" / f"USDJPY_{a}{mese:02d}.csv", float_format="%.8f")
    neg = d["segno"] < 0
    quota = neg.groupby(d.index.date).mean()
    misti = int(((quota > 0.01) & (quota < 0.99)).sum())
    negativi = [str(k) for k, v in quota.items() if v > 0.5]
    cella = out.loc[out.index.get_level_values(1).isin((18, 19, 20, 21)) & (out.index.get_level_values(0) != 4)]
    return dict(anno=a, scambi=len(d), segno_negativo=round(float(neg.mean()), 4), segno_zero=round(float((d.segno == 0).mean()), 4),
                giorni=len(quota), giorni_col_segno_misto=misti, giorni_negativi=len(negativi),
                ultimo_giorno_negativo=negativi[-1] if negativi else "",
                larghezza_18_22_pb=round(float((cella.media * cella.minuti).sum() / cella.minuti.sum() * 1e4), 3))


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex: righe = list(ex.map(anno, ANNI))
    t = pd.DataFrame(righe); t.to_csv(DP / "diagnosi_differenze.csv", index=False)
    print(t.drop(columns="scambi").to_string(index=False))
