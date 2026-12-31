"""Passo 2: toglie fondi e società veicolo e tiene le società con una serie che, in almeno una data della ricerca, ha prezzo e scambi richiesti. Nessun rendimento."""
import numpy as np, pandas as pd
from stock.ricerca.prova_311.comune import DATI, RICERCA


def carica():
    p = pd.read_parquet(RICERCA / "dati" / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")]
    L = pd.read_parquet(RICERCA / "dati" / "legame_tutte.parquet")
    return p, L


def filtro(cik, giorno, L, serie):
    """La serie più scambiata della società al giorno prima di `giorno`: (col, chiusura grezza, mediana 20 sedute) oppure None."""
    migliore = None
    for r in L[(L.cik == cik)].itertuples():
        if not (r.da - pd.Timedelta(days=40) <= giorno <= r.a + pd.Timedelta(days=10)) or r.col not in serie:
            continue
        x = serie[r.col]
        x = x[x.data < giorno].tail(20)
        if len(x) == 0 or (giorno - x.data.iloc[-1]).days > 10:
            continue
        v = (r.col, float(x.c_r.iloc[-1]), float(x.dollari.median()), len(x))
        if migliore is None or v[2] > migliore[2]:
            migliore = v
    return migliore


if __name__ == "__main__":
    d = pd.read_parquet(DATI / "ricerca.parquet")
    tutte = d.cik.nunique()
    veicoli = set(d.cik[d.sic.str.split(",").map(lambda s: "6770" in s)])
    senza_sic = set(d.cik[d.sic == ""]) - set(d.cik[d.sic != ""])
    d = d[~d.cik.isin(veicoli | senza_sic)]
    p, L = carica()
    con = set(d.cik) & set(L.cik)
    cols = set(L.col[L.cik.isin(con)])
    serie = {c: x.sort_values("data") for c, x in p[p.col.isin(cols)].groupby("col")}
    u = d.drop_duplicates(["cik", "adsh"]).sort_values(["cik", "data"])
    esiti = [filtro(r.cik, pd.Timestamp(r.data), L, serie) for r in u.itertuples()]
    u["col"] = [e[0] if e else "" for e in esiti]
    u["passa"] = [bool(e and e[1] >= 1 and e[2] >= 1e5) for e in esiti]
    buone = set(u.cik[u.passa])
    u[u.cik.isin(buone)].to_parquet(DATI / "candidati.parquet")
    print("società", tutte, "veicoli", len(veicoli), "senza codice (fondi)", len(senza_sic), "restano", d.cik.nunique(), "con serie", len(con), "con prezzo e scambi", len(buone), "documenti da leggere al più", u.cik.isin(buone).sum())
