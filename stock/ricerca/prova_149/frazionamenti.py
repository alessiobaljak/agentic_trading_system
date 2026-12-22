"""Prova 149: raggruppamenti che la rettifica delle barre non applica (correzione fatta DOPO il primo calcolo, vedi RISULTATI.md).
1) azioni societarie di Alpaca (frazionamenti e cambi di simbolo): il raggruppamento registrato sotto il simbolo NUOVO manca nelle barre chieste
   col simbolo vecchio; si applica se il prezzo quel giorno salta di conseguenza.
2) senza registrazione: apertura almeno 2,5 volte la chiusura di prima con volume sotto 3 volte la media (una notizia vera fa esplodere i volumi):
   si annulla il salto della notte.
  python3 -B -m stock.ricerca.prova_149.frazionamenti   # scarica le azioni societarie 2016-2024"""
import json
import time

import numpy as np
import pandas as pd
import requests

from stock.ricerca.prova_149 import lega as L

FILE = L.DATI / "azioni_societarie.json"
TIPI = "reverse_split,forward_split,unit_split,name_change"


def scarica():
    out, pagina = {}, None
    while True:
        par = {"types": TIPI, "start": "2016-01-01", "end": "2024-12-31", "limit": 1000}
        if pagina:
            par["page_token"] = pagina
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=90)
        if r.status_code == 429:
            time.sleep(5)
            continue
        r.raise_for_status()
        j = r.json()
        for k, v in (j.get("corporate_actions") or {}).items():
            out.setdefault(k, []).extend(v)
        pagina = j.get("next_page_token")
        if not pagina:
            break
    FILE.write_text(json.dumps(out))
    print({k: len(v) for k, v in out.items()})


def leggi():
    j = json.loads(FILE.read_text())
    cambi, divisioni = {}, {}
    for a in j.get("name_changes", []):
        data = a.get("process_date") or a.get("ex_date")
        cambi.setdefault(a.get("old_symbol"), []).append((pd.Timestamp(data), a.get("new_symbol")))
    for tipo in ("reverse_splits", "forward_splits", "unit_splits"):
        for a in j.get(tipo, []):
            s = a.get("symbol") or a.get("old_symbol") or a.get("new_symbol")
            vecchio, nuovo = a.get("old_rate"), a.get("new_rate")
            data = a.get("ex_date") or a.get("effective_date") or a.get("process_date")
            if s and vecchio and nuovo and data:
                divisioni.setdefault(s, []).append((pd.Timestamp(data), vecchio / nuovo))     # > 1: raggruppamento
    return cambi, divisioni


def azioni_della_societa(legami: pd.DataFrame, cambi, divisioni) -> list:
    """[(data, k, simbolo)] dei frazionamenti dei simboli della società e di quelli in cui si sono trasformati."""
    coda = [(r.simbolo, pd.to_datetime(r.dal) - pd.Timedelta(days=200), pd.to_datetime(r.al) + pd.Timedelta(days=200)) for r in legami.itertuples()]
    visti, fuori = set(), []
    while coda:
        s, da, a = coda.pop()
        if s in visti:
            continue
        visti.add(s)
        fuori += [(t, k, s) for t, k in divisioni.get(s, []) if da <= t <= a]
        for t, nuovo in cambi.get(s, []):
            if da <= t <= a and nuovo:
                coda.append((nuovo, t - pd.Timedelta(days=10), pd.Timestamp("2024-12-31")))
    return sorted(set(fuori))


def correggi(d: pd.DataFrame, azioni: list, cik: int, registro: list) -> pd.DataFrame:
    """d = serie sul calendario (NaN senza barra). Porta i prezzi rettificati di prima sulla scala giusta."""
    def scala(t, k, come, simbolo):
        prima = d.index < t
        d.loc[prima, ["o_s", "c_s", "o_a", "c_a"]] *= k
        registro.append({"cik": cik, "simbolo": simbolo, "giorno": t.date(), "rapporto": round(float(k), 4), "come": come})

    for data, k, s in azioni:
        x = d[["o_s", "c_s", "c", "c_a"]].dropna()
        if not len(x) or not (x.index[0] < data <= x.index[-1]) or abs(k - 1) < 0.2:
            continue
        i = x.index.searchsorted(data)
        f = x["c"] / x["c_s"]
        intorno = f.iloc[max(0, i - 6):i + 6]
        if intorno.max() / intorno.min() > 1.15:                     # la rettifica c'è già
            continue
        salti = (x["o_s"] / x["c_s"].shift()).iloc[max(1, i - 4):i + 5]
        vicino = salti[(np.log(salti / k).abs() < np.log(salti).abs()) & (salti > 0)]        # più vicino a k che a nessun salto
        if not len(vicino):
            continue
        t = (np.log(vicino / k).abs()).idxmin()
        scala(t, k, "azione societaria di Alpaca non applicata", s)
    x = d[["o_s", "c_s", "v"]].dropna()
    salto = x["o_s"] / x["c_s"].shift()
    media = x["v"].shift().rolling(20, min_periods=5).mean()
    for t in x.index[(salto >= 2.5) & (x["v"] < 3 * media)]:
        scala(t, float(salto[t]), "salto senza volumi: annullato", "")
    return d


if __name__ == "__main__":
    scarica()
