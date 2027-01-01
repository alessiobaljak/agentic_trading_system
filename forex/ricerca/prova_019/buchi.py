"""Giorni saltati per prezzo mancante all'entrata, per anno, e chiusure di fine giornata arrivate tardi. Nessun guadagno."""
from multiprocessing import Pool
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_019 import motore
from forex.ricerca.prova_019.conti import QUI, G32


def una(c):
    m = dati.minuti(c); p = motore.senza_tendenza(c); out = []
    for v, n in motore.DURATE.items():
        s = motore.segnali(motore.candele(m, n), n, p)[0]
        i = m.index.searchsorted(s.fine); manca = (i >= len(m)) | (m.index[i.clip(max=len(m) - 1)] - pd.DatetimeIndex(s.fine) > pd.Timedelta(minutes=5))
        for a, g in s.groupby(s.giorno.dt.year):
            out.append((c, v, a, len(g), int(pd.Series(manca, s.index)[g.index].sum())))
    return out


if __name__ == "__main__":
    with Pool(2) as p: r = [x for y in p.map(una, TUTTE, chunksize=1) for x in y]
    d = pd.DataFrame(r, columns=["coppia", "versione", "anno", "giorni_con_segnale", "senza_prezzo"])
    d.to_csv(QUI / "giorni_saltati.csv", index=False)
    for nome, sel in (("32", d.coppia.isin(G32)), ("48", d.coppia.notna())):
        print(nome, d[sel].groupby(["versione", "anno"])[["giorni_con_segnale", "senza_prezzo"]].sum().unstack(0).to_string())
    for v in "ABC":
        o = pd.read_csv(QUI / f"operazioni_{v}.csv.gz", parse_dates=["uscita"])
        f = o[o.come == "fine"]; ny = f.uscita.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
        tardi = (ny.dt.hour != 16) | (ny.dt.minute > 5)
        print(v, "fine giornata", len(f), "arrivate tardi", int(tardi.sum()), "di cui 2023:", int((tardi & (ny.dt.year == 2023)).sum()), "| in32:", int((tardi & (f.in_32 == 1)).sum()))
