"""Prova 269: barre giornaliere mancanti e aste d'apertura da Alpaca (solo lettura, al massimo 40 richieste al minuto, solo fino al 31/12/2024).
Nessuna chiave in questo file (la aggiunge il proxy).
Uso: python3 -m stock.ricerca.prova_269.scarica barre|aste"""
import os
import re
import sys
import time

import pandas as pd
import requests

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_269.universo import P

PASSO = 1.5      # secondi fra due richieste: 40 al minuto


def chiedi(via, par):
    while True:
        t = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + via, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10)
            continue
        time.sleep(max(0, PASSO - (time.time() - t)))
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(20)
            continue
        return r


def barre_molti(simboli, aggiustamento):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        r = chiedi("v2/stocks/bars", par)
        if r.status_code == 400 and not pagina and len(simboli) > 1:
            m = len(simboli) // 2
            return barre_molti(simboli[:m], aggiustamento) + barre_molti(simboli[m:], aggiustamento)
        if r.status_code == 400:
            return []
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def in_casa(k):
    return {m.group(1) for f in os.listdir(DATI) if (m := re.match(r"alpaca_(.+?)_1Day_(2015|2016)-01-01_(2024-12-31|2026-12-12)_%s\.csv\.gz" % k, f))}


def barre():
    s = set(pd.read_parquet(P / "universo.parquet").sim)
    fare = sorted((s - in_casa("all")) | (s - in_casa("raw")))
    for k in ("all", "raw"):
        f = P / f"barre_{k}.parquet"
        if f.exists():
            continue
        righe = []
        for i in range(0, len(fare), 40):
            righe += barre_molti(fare[i:i + 40], k)
        d = pd.DataFrame(righe, columns=["sim", "g", "o", "c", "v"])
        d[d.g <= "2024-12-31"].to_parquet(f)
        print(k, "chiesti", len(fare), "arrivati", d.sim.nunique(), flush=True)


def aste():
    """Asta d'apertura del primo giorno di borsa di ogni mese da aprile 2016, per i titoli tenibili (universo del mese prima) e lo SPY."""
    u = pd.read_parquet(P / "universo.parquet")
    giorni = pd.read_csv(P / "primi_giorni.csv", dtype=str)
    f = P / "aste.parquet"
    fatte = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["sim", "g", "ap"])
    righe = list(fatte.itertuples(index=False, name=None))
    for n, r in enumerate(giorni.itertuples()):
        if r.g in set(fatte.g):
            continue
        # chi si può avere in mano quel giorno: l'universo del mese appena chiuso e di quello prima
        sims = sorted(set(u[u.mese.isin([r.mese, r.prima])].sim) | {"SPY"})
        for i in range(0, len(sims), 100):
            pagina = None
            while True:
                par = {"symbols": ",".join(sims[i:i + 100]), "start": r.g, "end": r.g + "T23:59:00Z", "limit": 10000, "feed": "sip"}
                if pagina:
                    par["page_token"] = pagina
                x = chiedi("v2/stocks/auctions", par)
                x.raise_for_status()
                j = x.json()
                for s, L in (j.get("auctions") or {}).items():
                    for a in L:
                        o = [z for z in (a.get("o") or []) if z.get("p", 0) > 0]
                        if o and a["d"] == r.g:
                            righe.append((s, a["d"], max(o, key=lambda z: z.get("s", 0))["p"]))
                pagina = j.get("next_page_token")
                if not pagina:
                    break
        pd.DataFrame(righe, columns=["sim", "g", "ap"]).to_parquet(f)
    d = pd.DataFrame(righe, columns=["sim", "g", "ap"])
    print("aste", len(d), "giorni", d.g.nunique())


if __name__ == "__main__":
    {"barre": barre, "aste": aste}[sys.argv[1]]()
