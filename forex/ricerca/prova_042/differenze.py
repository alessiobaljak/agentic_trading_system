"""Prova 042: differenze fra acquisto e vendita del 2000-2015 (un mese per anno) e loro tabella.

  python3 -m forex.ricerca.prova_042.differenze
"""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import scarica

DP = Path(__file__).resolve().parents[1] / "dati" / "p042"
ANNI = range(2000, 2016)


def file_di(anno):
    primo = 6 if anno == 2000 else 3
    for mese in (primo, primo + 1):
        yield mese, DP / "differenze" / f"USDJPY_{anno}{mese:02d}.csv"


def scarica_anno(anno):
    scarica.DATI = DP                                    # lo strumento scrive nella cartella della prova, non in quella comune
    for mese, f in file_di(anno):
        scarica.differenze("USDJPY", anno, mese)
        if f.exists(): return anno, mese
    raise RuntimeError(f"nessun archivio degli scambi per il {anno}")


def usato(anno):
    return next((m, f) for m, f in file_di(anno) if f.exists())


def tabella():
    """tab[anno-2000][giorno della settimana][ora di New York]: la media dell'anno, mai sotto la mediana dei 16 anni."""
    intera = pd.MultiIndex.from_product([range(7), range(24)])
    p = pd.DataFrame({a: pd.read_csv(usato(a)[1]).set_index(["giorno", "ora"])["media"].reindex(intera) for a in ANNI})
    if (p < 0).any().any(): raise RuntimeError("differenze negative negli archivi: prova ferma, vedi /home/user/agentic_trading_system/forex/ricerca/prova_042/RISULTATI.md")
    tipica = p.median(axis=1)
    piene = {}
    for a in ANNI:
        x = p[a].to_numpy().reshape(7, 24).copy()
        stessa_ora = pd.DataFrame(x[:4]).mean(axis=0).to_numpy()          # media dell'anno a quell'ora, lunedì-giovedì di New York presenti
        x[:4] = np.where(np.isnan(x[:4]), stessa_ora, x[:4])             # un giorno che l'archivio non ha
        piene[a] = x.ravel()
    return np.stack([pd.Series(np.fmax(piene[a], tipica.to_numpy())).fillna(float(np.nanmax(tipica))).to_numpy().reshape(7, 24) for a in ANNI])


if __name__ == "__main__":
    DP.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(2) as ex: mesi = dict(ex.map(scarica_anno, ANNI))
    righe = []
    for a in ANNI:
        m, f = usato(a); d = pd.read_csv(f).set_index(["giorno", "ora"])
        cella = lambda ore: d.loc[d.index.get_level_values(1).isin(ore) & (d.index.get_level_values(0) != 4)]
        x = cella((18, 19, 20, 21))
        righe.append(dict(anno=a, mese=m, minuti=int(d.minuti.sum()), rovesciati=round(float(d.prezzi_rovesciati.iloc[0]), 5),
                          giorni_presenti="".join(str(k) for k in sorted(set(d.index.get_level_values(0)))),
                          media_18_22_pb=round(float((x.media * x.minuti).sum() / x.minuti.sum() * 1e4), 3),
                          mediana_pb=round(float(cella((18, 19, 20, 21)).mediana.median() * 1e4), 3)))
    t = pd.DataFrame(righe); t.to_csv(DP / "differenze_riassunto.csv", index=False); print(t.to_string(index=False))
