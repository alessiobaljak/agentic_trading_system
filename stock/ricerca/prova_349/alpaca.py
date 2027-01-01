"""Letture da Alpaca (solo dati), al massimo circa 37 richieste al minuto."""
import time
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi

_ultima = [0.0]


def _una(percorso, par):
    time.sleep(max(0, 1.62 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
    return chiedi(percorso, par)


def pagine(percorso, par, chiave):
    """{simbolo: [righe]}. Un simbolo che Alpaca rifiuta si toglie (la richiesta si divide)."""
    S = par["symbols"].split(","); out, tok = {}, None
    while True:
        p = dict(par, limit=10000, **({"page_token": tok} if tok else {}))
        try:
            j = _una(percorso, p)
        except RuntimeError as e:
            if not str(e).startswith("400") and not str(e).startswith("422"): raise
            if len(S) == 1: return {}
            for meta in (S[:len(S) // 2], S[len(S) // 2:]): out.update(pagine(percorso, dict(par, symbols=",".join(meta)), chiave))
            return out
        for s, L in (j.get(chiave) or {}).items(): out.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok: return out


def giorni(simboli, inizio="2016-01-01", fine="2024-12-31", asof=None):
    par = dict(symbols=",".join(simboli), timeframe="1Day", start=inizio, end=fine, adjustment="raw", feed="sip")
    if asof: par["asof"] = asof
    out = {}
    for s, L in pagine("v2/stocks/bars", par, "bars").items():
        d = pd.DataFrame(L); d["g"] = pd.to_datetime(d.t.str[:10]); d = d[d.v > 0]
        if len(d): out[s] = d[["g", "o", "h", "l", "c", "v", "vw", "n"]].sort_values("g").reset_index(drop=True)
    return out


def minuti(s, giorno, asof=None):
    par = dict(symbols=s, timeframe="1Min", start=f"{giorno}T09:30:00-05:00" if not estiva(giorno) else f"{giorno}T09:30:00-04:00",
               end=f"{giorno}T15:44:59-04:00" if estiva(giorno) else f"{giorno}T15:44:59-05:00", adjustment="raw", feed="sip")
    if asof: par["asof"] = asof
    return pagine("v2/stocks/bars", par, "bars").get(s, [])


def estiva(g):
    return pd.Timestamp(g + " 12:00", tz="America/New_York").utcoffset().total_seconds() == -4 * 3600


def aste(s, asof=None, inizio="2016-01-01", fine="2024-12-31"):
    """Prezzo d'asta di chiusura per giorno: lo scambio più grande con codice 6 o M (come scarica_aste.scegli)."""
    par = dict(symbols=s, start=inizio, end=fine + "T23:59:00Z", feed="sip")
    if asof: par["asof"] = asof
    R = []
    for r in pagine("v2/stocks/auctions", par, "auctions").get(s, []):
        L = [x for x in (r.get("c") or []) if x.get("p", 0) > 0 and x["t"][:10] == r["d"] and x.get("c") in ("6", "M")]
        if L: R.append((r["d"], max(L, key=lambda z: z.get("s", 0))["p"]))
    return R
