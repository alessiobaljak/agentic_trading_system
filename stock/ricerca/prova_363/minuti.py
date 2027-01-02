"""Passo 5: i riempimenti piu' estremi di A controllati contro le barre al minuto di Alpaca (raw, sip, sola lettura, al massimo 35 richieste al minuto).
Scelta senza guardare i guadagni: i 20 minimi piu' in basso del limite, i 10 sfiorati, i 10 presi in apertura piu' sotto il limite."""
import time
import numpy as np, pandas as pd, requests
from comune import *
import motore as Mo

M = Mo.Mercato()
t = pd.read_csv(P / "tratte_A.csv", parse_dates=["segnale", "entrata"])
t["fondo_q"], t["gap"] = t.minimo / t.limite, t.pagato / t.limite
scelti = pd.concat([t.nsmallest(20, "fondo_q").assign(gruppo="profondo"), t.nlargest(10, "fondo_q").assign(gruppo="sfiorato"),
                    t.nsmallest(10, "gap").assign(gruppo="apertura")]).drop_duplicates(["col", "entrata"])


def minuti(sim, giorno, asof):
    righe, pagina = [], None
    while True:
        par = {"symbols": sim, "timeframe": "1Min", "start": f"{giorno}T09:00:00Z", "end": f"{giorno}T22:00:00Z", "limit": 10000, "adjustment": "raw", "feed": "sip"}
        if asof:
            par["asof"] = giorno
        if pagina:
            par["page_token"] = pagina
        time.sleep(1.8)
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(30)
            continue
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(sim, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    if not righe:
        return None
    d = pd.DataFrame(righe)
    ora = pd.to_datetime(d.t).dt.tz_convert("America/New_York")
    return d[(ora.dt.strftime("%H:%M") >= "09:30") & (ora.dt.strftime("%H:%M") < "16:00")]


out = []
for x in scelti.itertuples():
    i, k = M.cols.index(x.col), M.giorni.get_loc(x.entrata)
    chius = M.grezzo[k, i]
    scala = chius / M.c[k, i]
    lim = x.limite * (M.c[k - 1, i] / M.grezzo[k - 1, i]) * scala
    d, modo = minuti(x.simbolo, str(x.entrata.date()), False), "senza data"
    if d is None or not len(d) or abs(d.c.iloc[-1] / chius - 1) > 0.05:
        d, modo = minuti(x.simbolo, str(x.entrata.date()), True), "con data"
    if d is None or not len(d):
        out.append(dict(simbolo=x.simbolo, entrata=x.entrata.date(), gruppo=x.gruppo, esito="senza barre al minuto"))
        continue
    sotto = d[d.l < lim - 1e-9]
    aperto = x.apertura < x.limite
    out.append(dict(simbolo=x.simbolo, entrata=x.entrata.date(), gruppo=x.gruppo, modo=modo, quote=x.azioni, limite=round(lim, 3), pagato=round(x.pagato * lim / x.limite, 3),
                    minimo_giorno=round(x.minimo * lim / x.limite, 3), minimo_minuti=round(d.l.min(), 3), primo_apertura=d.o.iloc[0], chiusura_minuti=d.c.iloc[-1], chiusura_giorno=round(chius, 3),
                    minuti_sotto=len(sotto), scambi_sotto=int(sotto.v.sum()), scambi_tutti_sotto=int(d[d.h < lim].v.sum()), apertura_sotto=bool(aperto),
                    primo_volume=int(d.v.iloc[0]), ora_primo_sotto=(pd.to_datetime(sotto.t.iloc[0]).tz_convert("America/New_York").strftime("%H:%M") if len(sotto) else ""),
                    eseguibile=bool(len(sotto) and sotto.v.sum() >= x.azioni)))
o = pd.DataFrame(out)
o.to_csv(P / "minuti_controllo.csv", index=False)
v = o[o.minimo_minuti.notna()]
print("casi", len(o), "con barre al minuto", len(v), "eseguibili (minuti sotto il limite con abbastanza scambi)", int(v.eseguibile.sum()))
print("chiusura dei minuti diversa oltre 5%:", int((abs(v.chiusura_minuti / v.chiusura_giorno - 1) > 0.05).sum()),
      "| minimo dei minuti diverso oltre 0,5% dal giornaliero:", int((abs(v.minimo_minuti / v.minimo_giorno - 1) > 0.005).sum()))
print("aperture sotto il limite:", int(v.apertura_sotto.sum()), "di cui apertura al minuto entro 1% dal pagato:", int((abs(v[v.apertura_sotto].primo_apertura / v[v.apertura_sotto].pagato - 1) <= 0.01).sum()))
print("scambi sotto il limite / nostre quote: minimo %.1f mediana %.0f" % ((v.scambi_sotto / v.quote).min(), (v.scambi_sotto / v.quote).median()))
