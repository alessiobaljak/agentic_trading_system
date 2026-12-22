"""Prova 151, informazione per il controllo (non cambia il costo delle regole): mezzo scarto vero sui giorni di evento di V1 alle 9:35 e
alle 10:00 (10 secondi, quotazioni SIP), campione di 300 eventi (seme 151), contro «2 x prova 30 alle 10:00». Nessun rendimento.
Lancio: python3 -W ignore -m stock.ricerca.prova_151.misura_scarto
"""
import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import prova as pr, scarica as sc


def mezzo(simbolo, g, ora, asof):
    a = pd.Timestamp(f"{g.date()} {ora}", tz=sc.NY)
    par = {"symbols": simbolo, "start": a.isoformat(), "end": (a + pd.Timedelta(seconds=10)).isoformat(), "limit": 10000, "feed": "sip"}
    if asof:
        par["asof"] = asof
    r = sc.alpaca("https://data.alpaca.markets/v2/stocks/quotes", par)
    if r.status_code != 200:
        return np.nan
    q = (r.json().get("quotes") or {}).get(simbolo, [])
    v = [(x["ap"] - x["bp"]) / (x["ap"] + x["bp"]) for x in q if x["bp"] > 0 and x["ap"] >= x["bp"]]
    v = [y for y in v if y <= 0.025]
    return float(np.median(v)) if v else np.nan


def main():
    e = pd.read_csv(sc.DATI / "eventi.csv.gz", parse_dates=["data"], dtype={"simbolo": str}, keep_default_na=False)
    x = e[(e["salto"] <= -0.04) & e["cik_trovato"] & ~e["modulo"] & (e["data"] >= pr.INIZIO)]
    x = x.sort_values(["data", "rango"]).groupby("data").head(pr.POSTI).sample(300, random_state=pr.SEME)
    sc_ = pr.scarti()
    righe = []
    for t in x.itertuples():
        asof = str(t.data.date()) if t.ent >= 0 else None
        righe.append((t.data, t.simbolo, t.rango, pr.fascia(t.rango), mezzo(t.simbolo, t.data, "09:35", asof),
                      mezzo(t.simbolo, t.data, "10:00", asof), 2 * sc_[(pr.fascia(t.rango), t.data.year)]))
    d = pd.DataFrame(righe, columns=["data", "simbolo", "rango", "fascia", "m935", "m1000", "costo_regola"]).dropna()
    d.to_csv(sc.QUI / "risultati" / "scarto_misurato.csv", index=False)
    pb = 1e4
    print(f"campione con quotazioni {len(d)}; mezzo scarto medio alle 9:35 {d.m935.mean()*pb:.1f} pb (mediana {d.m935.median()*pb:.1f}); alle 10:00 "
          f"{d.m1000.mean()*pb:.1f} pb; costo di entrata della regola {d.costo_regola.mean()*pb:.1f} pb")
    print((d.groupby("fascia")[["m935", "m1000", "costo_regola"]].mean() * pb).round(1).to_string())


if __name__ == "__main__":
    main()
