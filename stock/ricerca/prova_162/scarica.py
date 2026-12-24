"""Prova 162: prezzo medio 15:40-15:44 (raw, sip) e chiusure giornaliere raw. Solo letture, niente dopo il 2024. Riprende da dove era.
python3 -m stock.ricerca.prova_162.scarica"""
import json
import random
import time
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import requests

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import taglia

OUT = dc.DATI / "ore1545"
CORTE = ["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24",
         "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"]
URL = "https://data.alpaca.markets/v2/stocks/bars"


def chiedi(simboli, intervallo, inizio, fine):
    righe, pagina = [], None
    tentativi = 0
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": inizio, "end": fine, "limit": 10000, "adjustment": "raw", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        try:
            r = requests.get(URL, params=par, timeout=90)
        except requests.RequestException:
            tentativi += 1
            if tentativi > 8:
                raise
            time.sleep(5); continue
        if r.status_code == 429:
            time.sleep(1.0 + random.random()); continue
        if r.status_code >= 500 and tentativi < 8:
            tentativi += 1; time.sleep(5); continue
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return chiedi(simboli[:m], intervallo, inizio, fine) + chiedi(simboli[m:], intervallo, inizio, fine)
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            for b in bb:
                righe.append((s, b["t"], b["c"], b["v"], b.get("vw")))
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def un_giorno(g, simboli):
    ora = 12 if g in CORTE else 15
    a = pd.Timestamp(f"{g} {ora}:40", tz=dc.NEW_YORK)
    r = chiedi(simboli, "1Min", a.isoformat(), (a + pd.Timedelta(minutes=4)).isoformat())
    d = pd.DataFrame(r, columns=["simbolo", "ora", "c", "v", "vw"])
    d = d[d["v"] > 0]
    d["pv"] = d["vw"].fillna(d["c"]) * d["v"]
    x = d.groupby("simbolo").agg(pv=("pv", "sum"), v=("v", "sum"), n=("v", "size"))
    return pd.DataFrame({"giorno": g, "simbolo": x.index, "p1545": (x["pv"] / x["v"]).to_numpy(), "volume": x["v"].to_numpy(), "barre": x["n"].to_numpy()})


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    u = dc.universo_mensile(500)
    spy = taglia(dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"))
    giorni = [str(t.date()) for t in spy.index]
    mesi = {m: sorted(g["simbolo"]) for m, g in u.groupby(u["mese"].dt.strftime("%Y-%m"))}
    # chiusure raw
    tutti = sorted(u["simbolo"].unique())
    with ThreadPoolExecutor(5) as ex:
        def lotto(i):
            f = OUT / f"raw1g_{i:03d}.csv.gz"
            if f.exists():
                return
            r = chiedi(tutti[i * 50:(i + 1) * 50], "1Day", "2016-01-01", "2024-12-31")
            d = pd.DataFrame(r, columns=["simbolo", "ora", "Close", "Volume", "vw"]).drop(columns="vw")
            d["giorno"] = d.pop("ora").str[:10]
            d = d[d["giorno"] <= "2024-12-31"]
            d.to_csv(f, index=False, compression="gzip")
        list(ex.map(lotto, range((len(tutti) + 49) // 50)))
    print("chiusure raw fatte", flush=True)
    per_mese = {}
    for g in giorni:
        per_mese.setdefault(g[:7], []).append(g)
    with ThreadPoolExecutor(6) as ex:
        for m, gg in sorted(per_mese.items()):
            f = OUT / f"p1545_{m}.csv.gz"
            if f.exists() or m not in mesi:
                continue
            res = list(ex.map(lambda g: un_giorno(g, mesi[m]), gg))
            tmp = OUT / f"tmp_{m}.csv.gz"
            pd.concat(res).to_csv(tmp, index=False, compression="gzip")
            tmp.rename(f)
            print(m, sum(len(x) for x in res), flush=True)
    # controllo delle sedute corte: volume di SPY alle 14:00-15:30
    r = []
    for a in range(2016, 2025):
        r += chiedi(["SPY"], "30Min", f"{a}-01-01", f"{a}-12-31T23:59:00Z")
    d = pd.DataFrame(r, columns=["s", "ora", "c", "v", "vw"])
    d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK)
    x = d[d["ora"].dt.strftime("%H:%M") == "15:30"].set_index(d[d["ora"].dt.strftime("%H:%M") == "15:30"]["ora"].dt.strftime("%Y-%m-%d"))["v"]
    x = x.reindex(giorni).fillna(0)
    sospette = sorted(x[x < 0.15 * x.rolling(41, center=True, min_periods=5).median()].index)
    json.dump({"elenco": CORTE, "sospette_dai_volumi": sospette}, open(OUT / "sedute_corte.json", "w"))
    print("sedute corte: elenco non visto", sorted(set(CORTE) - set(sospette)), "| viste non in elenco", sorted(set(sospette) - set(CORTE)))


if __name__ == "__main__":
    main()
