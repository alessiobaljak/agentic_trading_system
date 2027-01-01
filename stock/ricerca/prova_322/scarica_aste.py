"""Prova 322: aste d'apertura solo per i titoli toccati nei giorni di esecuzione. Al massimo 20 richieste al minuto (una ogni 3,1 secondi).
Le richieste usano lo strumento comune (scarica_opzioni.chiedi), che legge da se' le chiavi. Un file per giro in dati/p322/aste."""
import time, re
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_322 import motore as M

PASSO = 3.1
_ultima = [0.0]


def una(par):
    time.sleep(max(0, _ultima[0] + PASSO - time.time())); _ultima[0] = time.time()
    return chiedi("v2/stocks/auctions", par)


def giorno(g, sim):
    R, tok = {}, None
    while True:
        p = dict(symbols=",".join(sim), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        try:
            j = una(p)
        except RuntimeError as e:                       # un simbolo che Alpaca non accetta: si toglie e si richiede
            x = re.search(r"invalid symbol: ([^\"\s}]+)", str(e))
            if not x or x.group(1) not in sim: raise
            sim = [s for s in sim if s != x.group(1)]; continue
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if r["d"] == g: R[s] = (scegli(r.get("o"))[0], scegli([z for z in (r.get("c") or []) if z["t"][:10] == r["d"]])[0])
        tok = j.get("next_page_token")
        if not tok: return R


def scarica(m, coppie, nome):
    """coppie = {(indice del giorno, indice della serie)} da avere; scrive anche quelle senza risposta (nan), cosi' non si richiedono."""
    _, _, chiesta = m.aste()
    mancano = sorted((t, j) for t, j in coppie if not chiesta[t, j])
    if not mancano: return 0
    M.ASTE.mkdir(parents=True, exist_ok=True)
    per = {}
    for t, j in mancano: per.setdefault(t, []).append(j)
    righe, t0, pezzo = [], time.time(), 0
    for n, (t, js) in enumerate(per.items()):
        g = str(m.K[t].date())
        R = giorno(g, sorted({str(m.simbolo[j]) for j in js}))
        for j in js:
            ap, ch = R.get(str(m.simbolo[j]), (None, None))
            righe.append((m.K[t], str(m.cols[j]), np.nan if ap is None else ap, np.nan if ch is None else ch))
        if (n + 1) % 100 == 0 or n + 1 == len(per):
            pd.DataFrame(righe, columns=["g", "col", "ap", "ch"]).to_parquet(M.ASTE / f"{nome}_{pezzo:03d}.parquet"); righe = []; pezzo += 1
            print("giorni", n + 1, "di", len(per), "secondi", round(time.time() - t0), flush=True)
    return len(mancano)
