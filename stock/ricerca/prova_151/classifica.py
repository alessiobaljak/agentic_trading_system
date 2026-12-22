"""Prova 151: per ogni evento, la societa' e' trovata? c'e' un 8-K/6-K fra le 16:00 del giorno di borsa prima e le 9:30? (nessun rendimento).
Scrive dati/eventi.csv.gz."""
import gzip
import json

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import scarica as sc

DATI = sc.DATI
UNGIORNO = pd.Timedelta(days=1)


def leggi_moduli() -> dict:
    """cik -> (ore di accettazione in New York, ordinate; giorni con un deposito qualsiasi)"""
    out = {}
    for f in sorted((DATI / "moduli").glob("*.json.gz")):
        j = json.loads(gzip.open(f, "rt").read())
        acc = [m[1] for m in j["moduli"] if m[0] in ("8-K", "6-K")]
        ore = np.sort(pd.to_datetime(acc, utc=True).tz_convert(sc.NY).tz_localize(None).values) if acc else np.array([], "datetime64[ns]")
        out[j["cik"]] = (ore, np.array(j["giorni"], "datetime64[ns]"))
    return out


def classifica(eventi: pd.DataFrame, legami: pd.DataFrame, moduli: dict) -> pd.DataFrame:
    cik = {k: sorted(set(v)) for k, v in legami.groupby(["data", "col"])["cik"]}
    trovato, notizia = [], []
    for t in eventi.itertuples():
        vivi = []
        for c in cik.get((t.data, t.col), []):
            ore, giorni = moduli[c]
            if ((giorni >= np.datetime64(t.data - 180 * UNGIORNO)) & (giorni <= np.datetime64(t.data + 180 * UNGIORNO))).any():
                vivi.append(c)
        a = np.datetime64(t.data_prima + pd.Timedelta(hours=16))
        b = np.datetime64(t.data + pd.Timedelta(hours=9, minutes=30))
        c_e = any(((moduli[c][0] >= a) & (moduli[c][0] <= b)).any() for c in vivi)
        trovato.append(bool(vivi))
        notizia.append(c_e)
    return eventi.assign(cik_trovato=trovato, modulo=notizia)


def main():
    x = pd.read_csv(DATI / "eventi_candidati.csv.gz", parse_dates=["data", "data_prima"], dtype={"simbolo": str}, keep_default_na=False)
    x = x[~x["errore_dato"]]
    legami = pd.read_csv(DATI / "evento_cik.csv.gz", parse_dates=["data"], keep_default_na=False)
    e = classifica(x, legami, leggi_moduli())
    e.to_csv(DATI / "eventi.csv.gz", index=False)
    print("eventi", len(e), "societa' trovata", round(e["cik_trovato"].mean() * 100, 2), "%")
    g = e[e["cik_trovato"]]
    for nome, s in (("giu' 4%", g["salto"] < 0), ("su 4%", g["salto"] > 0)):
        print(nome, len(g[s]), "con modulo", round(g[s]["modulo"].mean() * 100, 1), "%")


if __name__ == "__main__":
    main()
