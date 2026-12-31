"""Prova 312: barre al minuto 9:30-10:00 (grezze, asof del giorno), aste di chiusura e ultimi 10 minuti dove l'asta manca. Solo letture, meno di 40 richieste al minuto."""
import time
from pathlib import Path

import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
P = QUI.parent / "dati" / "p312"
NY = "America/New_York"
_ultima = [0.0]


def chiedi(percorso, par):
    for t in range(10):
        time.sleep(max(0.0, _ultima[0] + 1.6 - time.time()))
        _ultima[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5 * (t + 1))
            continue
        if r.status_code in (400, 422):
            return None
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (t + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError("troppi tentativi")


def tutte(percorso, chiave, sim, par):
    """Rende {simbolo: righe}. Se il lotto ha un simbolo non valido, lo divide."""
    fuori, tok = {}, None
    while True:
        p = dict(par, symbols=",".join(sim), limit=10000, feed="sip")
        if tok:
            p["page_token"] = tok
        j = chiedi(percorso, p)
        if j is None:
            if len(sim) == 1:
                print("simbolo rifiutato", sim[0], flush=True)
                return {}
            m = len(sim) // 2
            return {**tutte(percorso, chiave, sim[:m], par), **tutte(percorso, chiave, sim[m:], par)}
        for s, L in (j.get(chiave) or {}).items():
            fuori.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok:
            return fuori


def ora(giorno, hm):
    return pd.Timestamp(f"{giorno} {hm}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def minuti(casi, da, a, nome):
    f = P / f"{nome}.parquet"
    R = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["simbolo", "giorno", "ora", "o", "c", "v"])
    fatti = set(R.giorno)
    nuovi = []
    giorni = [(g, sorted(x.simbolo.unique())) for g, x in casi.groupby("giorno") if g not in fatti]
    for i, (g, sim) in enumerate(giorni):
        assert g <= "2024-12-31"
        j = tutte("v2/stocks/bars", "bars", sim, {"timeframe": "1Min", "start": ora(g, da), "end": ora(g, a), "adjustment": "raw", "asof": g})
        for s, L in j.items():
            for r in L:
                nuovi.append((s, g, pd.Timestamp(r["t"]).tz_convert(NY).strftime("%H:%M"), r["o"], r["c"], r["v"]))
        if not j:
            nuovi.append(("", g, "", 0.0, 0.0, 0))
        if i % 100 == 99 or i == len(giorni) - 1:
            R = pd.concat([R, pd.DataFrame(nuovi, columns=R.columns)], ignore_index=True)
            R.to_parquet(f, index=False)
            nuovi = []
            print(nome, i + 1, "di", len(giorni), flush=True)
    return R


def aste(casi):
    f = P / "aste.parquet"
    if f.exists():
        return pd.read_parquet(f)
    R = []
    chiavi = set(zip(casi.simbolo, casi.giorno))
    for i, (mese, x) in enumerate(casi.groupby(casi.giorno.str[:7])):
        fine = x.giorno.max()
        sim = sorted(x.simbolo.unique())
        for k in range(0, len(sim), 40):
            j = tutte("v2/stocks/auctions", "auctions", sim[k:k + 40], {"start": x.giorno.min(), "end": fine + "T23:59:00Z", "asof": fine})
            for s, L in j.items():
                for r in L:
                    if (s, r["d"]) in chiavi:
                        c = [z for z in (r.get("c") or []) if z["t"][:10] == r["d"] and z.get("p", 0) > 0]
                        if c:
                            R.append((s, r["d"], max(c, key=lambda z: z.get("s", 0))["p"]))
        if i % 12 == 11:
            print("aste", mese, len(R), flush=True)
    # chi manca: un giorno alla volta, con il simbolo di quel giorno
    avuti = {(s, g) for s, g, _ in R}
    manca = casi[[k not in avuti for k in zip(casi.simbolo, casi.giorno)]]
    print("aste mancanti al primo giro", len(manca), flush=True)
    for g, x in manca.groupby("giorno"):
        j = tutte("v2/stocks/auctions", "auctions", sorted(x.simbolo.unique()), {"start": g, "end": g + "T23:59:00Z", "asof": g})
        for s, L in j.items():
            for r in L:
                c = [z for z in (r.get("c") or []) if z["t"][:10] == r["d"] and z.get("p", 0) > 0]
                if c and r["d"] == g:
                    R.append((s, g, max(c, key=lambda z: z.get("s", 0))["p"]))
    d = pd.DataFrame(R, columns=["simbolo", "giorno", "chiusura_asta"]).drop_duplicates(["simbolo", "giorno"])
    d.to_parquet(f, index=False)
    return d


def main():
    c = pd.read_csv(P / "casi.csv", keep_default_na=False)
    c = c[c.scaffale | (c.salto >= 0.20)].copy()
    c["giorno"] = c.data.str[:10]
    print("casi da scaricare", len(c), "giorni", c.giorno.nunique(), flush=True)
    minuti(c, "09:30", "10:00", "minuti")
    a = aste(c)
    avuti = set(zip(a.simbolo, a.giorno))
    senza = c[[k not in avuti for k in zip(c.simbolo, c.giorno)]]
    print("casi senza asta di chiusura", len(senza), flush=True)
    minuti(senza, "15:50", "16:00", "ultimi")
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
