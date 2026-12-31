"""Prova 233: controlli sul dato scaricato. Nessun rendimento. 1) 5 giorni-titolo rifatti da capo con richieste a un simbolo solo e conti scritti a parte;
2) volume in seduta contro il volume della barra giornaliera; 3) quota di scambi riconosciuti; 4) richieste e durata stimate. Le richieste sono poche e lente (una al secondo).
Uso: python3 -m stock.ricerca.prova_233.controllo"""
import math
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_233 import scarica as S
from stock.ricerca.prova_233.universo import BARRE, DATI


def scambi(sim, inizio, fine):
    p, fuori = {"start": inizio, "end": fine, "limit": 10000, "feed": "sip", "asof": S.ASOF}, []
    while True:
        time.sleep(1.5)
        r = requests.get(f"https://data.alpaca.markets/v2/stocks/{sim}/trades", params=p, timeout=120)
        if r.status_code == 429:
            time.sleep(20)
            continue
        r.raise_for_status()
        j = r.json()
        fuori += j.get("trades") or []
        if not j.get("next_page_token"):
            return pd.DataFrame(fuori)
        p["page_token"] = j["next_page_token"]


def rifai(d, fine):
    d = d[d.t.str[:19] < fine[:19]]
    if "u" in d:
        d = d[~d.u.isin(["canceled", "incorrect"])]
    D = d[d.x == "D"]
    buone = D[~D.c.map(lambda c: bool(set(c or []) & S.ESCLUSE))]
    z = np.round(np.mod(buone.p * 100, 1), 4)
    b, s = buone[(z > .6) & (z < 1)], buone[(z > 0) & (z < .4)]
    return [len(d), d.s.sum(), len(D), D.s.sum(), len(b), b.s.sum(), len(s), s.s.sum(), len(D) - len(buone)]


def main():
    f = sorted(S.SOMME.glob("*.parquet")) + sorted(S.GIORNI.glob("*.parquet"))
    d = pd.concat([pd.read_parquet(x) for x in f], ignore_index=True)
    ore = {g: (i, e) for g, i, e, _ in S.piano()}
    rng = np.random.default_rng(233)
    anni = d.g.dt.year
    scelti = pd.concat([d[(anni == 2016) & (d.n > 0)].sample(3, random_state=233), d[(anni == 2024) & (d.n > 0)].sample(min(2, int((anni == 2024).sum())), random_state=233)])
    for r in scelti.itertuples():
        g = str(r.g.date())
        a = rifai(scambi(r.sim, *ore[g]), ore[g][1])
        b = [getattr(r, c) for c in S.CAMPI]
        print(r.sim, g, "uguali" if a == b else f"DIVERSI rifatto={a} salvato={b}", "scambi", b[0], "fuori borsa", b[2], "comprati/venduti", b[4], b[6])
    # volume in seduta contro barra giornaliera
    barre = [pd.read_parquet(BARRE)]
    for s in d.sim.unique():
        x = DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_raw.csv.gz"
        if x.exists():
            y = pd.read_csv(x, usecols=["ora", "Volume"])
            barre.append(pd.DataFrame({"sim": s, "g": pd.to_datetime(y.ora.str[:10]), "v": y.Volume}))
    B = pd.concat(barre)[["sim", "g", "v"]].drop_duplicates(["sim", "g"]).rename(columns={"v": "barra"})
    j = d.merge(B, on=["sim", "g"], how="left")
    j = j[j.barra > 0]
    q = j.v / j.barra
    print("volume in seduta / barra: mediana", round(q.median(), 3), "1%", round(q.quantile(.01), 3), "99%", round(q.quantile(.99), 3),
          "| sotto 0,5:", int((q < .5).sum()), "sopra 1,1:", int((q > 1.1).sum()), "su", len(q), "| zero scambi con barra:", int((j.n == 0).sum()))
    if (q < .5).any():
        print("casi sotto 0,5:", j[q < .5].sim.value_counts().head(8).to_dict())
    for a, x in d.groupby(anni):
        sett = x.groupby(["sim", x.g.dt.to_period("W")])[["nb", "ns"]].sum().sum(axis=1)
        print(a, "giorni", x.g.nunique(), "| D/totale", round(x.nD.sum() / x.n.sum(), 3), "| riconosciuti/D: numero", round((x.nb.sum() + x.ns.sum()) / x.nD.sum(), 3),
              "volume", round((x.vb.sum() + x.vs.sum()) / x.vD.sum(), 3), "| esclusi per condizione/D", round(x.ne.sum() / x.nD.sum(), 4), "| quota acquisti", round(x.vb.sum() / (x.vb.sum() + x.vs.sum()), 3),
              "| settimane-titolo sotto 100:", round(float((sett < 100).mean()), 3))
        multi = x.groupby("g").n.sum().map(lambda n: math.ceil(n / 10000)).mean()
        uno = x.n.map(lambda n: max(1, math.ceil(n / 10000))).groupby(x.g).sum().mean()
        print(a, "richieste al giorno: tutti insieme", round(multi), "| un simbolo per volta", round(uno))


if __name__ == "__main__":
    main()
