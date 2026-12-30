"""Prova 244: dall'elenco dei primi avvisi ai casi dell'universo (conteggio, prima di ogni rendimento)."""
import json, re
import numpy as np, pandas as pd
from stock.ricerca.prova_244.casi import D, DATI, QUI, candidati, indici

FUORI_SIC = {6770, 6221, 6722, 6726}
NOMI = r"\bETF\b|\bETN\b|\bFUND\b"


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-12-31") & (s.index <= "2024-12-31")]


def tieni_serie(d, cal):
    """Barre di una serie sul calendario: fuori i volumi zero; dopo un buco di oltre 10 sedute DOPO l'entrata la serie si tronca (si fa nel chiamante)."""
    d = d[d.v > 0].drop_duplicates("g").set_index("g"); return d.reindex(cal)


def costruisci():
    p, x = candidati(); S = calendario(); cal = S.index[1:]                      # sedute 2016-2024
    H = pd.read_csv(D / "intestazioni.csv", dtype={"accettato": str}).drop_duplicates("caso").set_index("caso")
    B = pd.read_parquet(D / "casi_barre.parquet"); B = B[B.serie.notna()]
    perche = pd.Series("senza società con serie di prezzi (legame)", index=p.index)
    perche[x.caso.unique()] = "nessuna barra di Alpaca"
    perche[B[B.v > 0].caso.unique()] = "filtro largo prezzo/scambi (niente intestazione)"
    R = []; G = dict(tuple(B.groupby("caso")))
    for c, h in H.iterrows():
        t = pd.to_datetime(h.accettato, format="%Y%m%d%H%M%S"); g = t.normalize()
        e = cal.searchsorted(g, "left") if (g in cal and t - g <= pd.Timedelta(hours=9)) else cal.searchsorted(g, "right")
        if t > pd.Timestamp("2024-12-31 23:59:59") or e >= len(cal): perche[c] = "entrata dopo il 31/12/2024"; continue
        if g < pd.Timestamp("2016-01-01"): perche[c] = "accettato prima del 2016"; continue
        if h.settore == h.settore and int(h.settore) in FUORI_SIC: perche[c] = f"settore escluso {int(h.settore)}"; continue
        if re.search(NOMI, p.nome[c].upper()): perche[c] = "fondo (nome)"; continue
        if e < 20: perche[c] = "meno di 20 sedute di storia Alpaca (inizio 2016)"; continue
        buone, motivo = [], "senza chiusura alla seduta prima"
        for s, d in G.get(c, B.iloc[:0]).groupby("serie"):
            y = tieni_serie(d, cal); prima = y.iloc[e - 1]
            if not prima.c_r > 0: continue
            med = float((y.c_r * y.v).iloc[e - 20:e].fillna(0).median())
            if prima.c_r < 5: motivo = "prezzo sotto 5 $"; continue
            if med < 1e6: motivo = "controvalore mediano sotto 1 milione"; continue
            buone.append((med, s, float(prima.c_r)))
        if not buone: perche[c] = motivo; continue
        med, s, prezzo = max(buone); perche[c] = "nell'universo"
        R.append((c, p.cik[c], p.nome[c], p.modulo[c], s, t, e, cal[e], prezzo, med))
    U = pd.DataFrame(R, columns=["caso", "cik", "nome", "modulo", "serie", "accettato", "e", "entrata", "prezzo", "scambi"])
    U = U.sort_values(["entrata", "accettato", "cik"]).reset_index(drop=True)
    return p, U, perche


if __name__ == "__main__":
    p, U, perche = costruisci()
    U.to_csv(D / "universo.csv", index=False)
    T = pd.crosstab(p.depositato.dt.year, perche); T.T.to_csv(QUI / "conteggio_casi.csv")
    print("primi avvisi 2016-2024:", len(p)); print(perche.value_counts().to_string())
    print("nell'universo per anno di entrata:", U.entrata.dt.year.value_counts().sort_index().to_dict(), "totale", len(U), U.modulo.value_counts().to_dict())
