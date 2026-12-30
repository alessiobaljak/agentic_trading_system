"""Prova 246: barre giornaliere (corrette e grezze) delle serie dei fornitori e dei clienti e aste d'apertura dei fornitori, 2016-2024. Sola lettura, circa 55 richieste al minuto.
Uso: python3 -m stock.ricerca.prova_246.prezzi   ->  dati/p246/{barre_all,barre_raw,aste}.parquet"""
import time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.legame import legame
from stock.ricerca.scarica_aste import scegli

D = Path(__file__).parents[1] / "dati" / "p246"; BASE = "https://data.alpaca.markets/v2/stocks/"
ultimo = [0.0]


def chiedi(via, par):
    for k in range(8):
        time.sleep(max(0, 1.1 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try: r = requests.get(BASE + via, params=par, timeout=90)
        except requests.RequestException: time.sleep(5 * (k + 1)); continue
        if r.status_code in (429, 500, 502, 503, 504): time.sleep(5 * (k + 1)); continue
        return r
    raise RuntimeError("Alpaca non risponde")


def scarica(via, chiave, simboli, par, riga, gruppo):
    R, saltati = [], []
    coda = [simboli[i:i + gruppo] for i in range(0, len(simboli), gruppo)]
    while coda:
        g = coda.pop(); token = None; parte = []
        while True:
            p = dict(par, symbols=",".join(g), limit=10000, feed="sip")
            if token: p["page_token"] = token
            r = chiedi(via, p)
            if r.status_code == 400 and not token:
                if len(g) == 1: saltati.append(g[0])
                else: coda += [g[:len(g) // 2], g[len(g) // 2:]]
                break
            r.raise_for_status(); j = r.json()
            for s, L in (j.get(chiave) or {}).items(): parte += [riga(s, x) for x in L]
            token = j.get("next_page_token")
            if not token: R += parte; break
    return R, saltati


def serie_utili():
    n = pd.read_parquet(D / "legami.parquet"); L = legame(); L = L[(L.a >= "2016-01-01") & (L.da <= "2024-12-31")]
    fornitori = set(n.cik[n.candidati.str.len() > 0]); clienti = {int(x) for c in n.candidati for x in c}
    pulisci = lambda x: sorted({s.split("#")[0] for s in x})
    return pulisci(L[L.cik.isin(fornitori)].sim), pulisci(L[L.cik.isin(fornitori | clienti)].sim)


if __name__ == "__main__":
    F, T = serie_utili(); print("serie fornitori", len(F), "tutte", len(T), flush=True)
    for nome, agg in (("barre_all", "all"), ("barre_raw", "raw")):
        if (D / f"{nome}.parquet").exists(): continue
        R, s = scarica("bars", "bars", T, dict(timeframe="1Day", start="2016-01-01", end="2024-12-31", adjustment=agg),
                       lambda s, b: (s, b["t"][:10], b["o"], b["c"], b["v"]), 50)
        d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"]); d["g"] = pd.to_datetime(d.g); d = d[d.g <= "2024-12-31"]
        d.to_parquet(D / f"{nome}.parquet", index=False); print(nome, len(d), d.sim.nunique(), "saltati", s, flush=True)
    if not (D / "aste.parquet").exists():
        R, s = scarica("auctions", "auctions", F, dict(start="2016-01-01", end="2024-12-31T23:59:00Z"), lambda s, x: (s, x["d"], scegli(x.get("o"))[0]), 50)
        d = pd.DataFrame(R, columns=["sim", "g", "ap"]); d["g"] = pd.to_datetime(d.g); d = d[(d.g <= "2024-12-31") & (d.ap > 0)].drop_duplicates(["sim", "g"])
        d.to_parquet(D / "aste.parquet", index=False); print("aste", len(d), d.sim.nunique(), "saltati", s, flush=True)
    print("FINITO")
