"""Prova 151: i tre controlli dei dati delle regole, PRIMA di ogni rendimento. Scrive risultati/controllo_*.csv.
Lancio: python3 -W ignore -m stock.ricerca.prova_151.controlli
"""
import logging

import numpy as np
import pandas as pd

from stock.ricerca.prova_151 import scarica as sc

DATI, RIS = sc.DATI, sc.QUI / "risultati"


def yahoo(e: pd.DataFrame):
    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    rng = np.random.default_rng(151)
    righe, saltati, cache = [], 0, {}
    for i in rng.permutation(len(e)):
        t = e.iloc[i]
        ini, fin = t["data"] - pd.Timedelta(days=12), min(t["data"] + pd.Timedelta(days=1), pd.Timestamp("2025-01-01"))
        try:
            d = yf.Ticker(t["simbolo"].replace(".", "-")).history(start=ini, end=fin, auto_adjust=False, actions=True)
        except Exception:
            d = pd.DataFrame()
        if len(d):
            d.index = d.index.tz_localize(None).normalize()
        if len(d) < 2 or t["data"] not in d.index or t["data_prima"] not in d.index:
            saltati += 1
            continue
        g, p = d.loc[t["data"]], d.loc[t["data_prima"]]
        sy = (g["Open"] + g.get("Dividends", 0.0)) / p["Close"] - 1
        righe.append((str(t["data"].date()), t["simbolo"], t["col"], t["salto"], sy, abs(t["salto"] - sy) <= 0.005))
        if len(righe) == 50:
            break
    r = pd.DataFrame(righe, columns=["data", "simbolo", "col", "salto_nostro", "salto_yahoo", "entro_0.5"])
    r.to_csv(RIS / "controllo_yahoo.csv", index=False)
    print(f"Yahoo: {int(r['entro_0.5'].sum())} su {len(r)} entro 0,5 punti (serve 48); saltati perche' Yahoo non li ha: {saltati}")
    print(r[~r["entro_0.5"]].to_string(index=False))


def risultati_trimestrali(e: pd.DataFrame):
    p = pd.read_csv(sc.RIC / "prova_100" / "risultati" / "eventi_scelti.csv.gz", parse_dates=["data"], usecols=["data", "simbolo"],
                    keep_default_na=False).drop_duplicates()
    m = e.merge(p, on=["data", "simbolo"])
    c = m.sample(50, random_state=151)
    c[["data", "simbolo", "salto", "cik_trovato", "modulo"]].to_csv(RIS / "controllo_trimestrali.csv", index=False)
    print(f"risultati trimestrali noti: {len(m)} eventi in comune; campione di 50: con il modulo {int(c['modulo'].sum())} (serve 40);"
          f" sull'insieme {m['modulo'].mean()*100:.1f}%")


def noti(e: pd.DataFrame):
    """Casi pubblici noti (risultati dopo la chiusura o prima dell'apertura), fuori dalla fonte della prova 100."""
    casi = [("META", "2022-02-03"), ("META", "2022-10-27"), ("NFLX", "2022-01-21"), ("NFLX", "2022-04-20"), ("NVDA", "2023-05-25"),
            ("SNAP", "2022-05-24"), ("INTC", "2024-08-02"), ("TGT", "2022-05-18"), ("PYPL", "2022-02-02"), ("AAPL", "2019-01-03")]
    for s, g in casi:
        r = e[(e["simbolo"] == s) & (e["data"] == pd.Timestamp(g))]
        print(s, g, "non fra gli eventi" if r.empty else f"salto {r['salto'].iloc[0]*100:.1f}% modulo {bool(r['modulo'].iloc[0])}", end="; ")
    print()


def main():
    RIS.mkdir(exist_ok=True)
    e = pd.read_csv(DATI / "eventi.csv.gz", parse_dates=["data", "data_prima"], dtype={"simbolo": str}, keep_default_na=False)
    print(f"societa' trovata: {e['cik_trovato'].mean()*100:.2f}% degli eventi (serve 90); per anno: "
          f"{e.groupby(e['data'].dt.year)['cik_trovato'].mean().mul(100).round(1).to_dict()}")
    yahoo(e)
    risultati_trimestrali(e)
    noti(e)


if __name__ == "__main__":
    main()
