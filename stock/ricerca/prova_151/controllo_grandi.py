"""Prova 151, correzione chiesta DOPO i primi rendimenti: i salti oltre il 40% sono veri? Per ognuno: rapporto, operazioni societarie entro
7 giorni (anche sotto i simboli precedenti e successivi), e confronto con Yahoo. Non guarda nessun rendimento. Scrive risultati/salti_grandi.csv.
Lancio: python3 -W ignore -m stock.ricerca.prova_151.controllo_grandi
"""
import gzip
import json
import logging

import pandas as pd

from stock.ricerca.prova_151 import scarica as sc


def main():
    e = pd.read_csv(sc.DATI / "eventi.csv.gz", parse_dates=["data", "data_prima"], dtype={"simbolo": str}, keep_default_na=False)
    b = e[e["salto"].abs() > 0.40].sort_values("salto")
    ca = json.loads(gzip.open(sc.P134 / "azioni_societarie.json.gz", "rt").read())
    lega = {}
    for x in ca.get("name_changes", []) + ca.get("unit_splits", []):
        v, n = x.get("old_symbol"), x.get("new_symbol")
        if v and n and v != n:
            lega.setdefault(v, set()).add(n)
            lega.setdefault(n, set()).add(v)
    eventi = []                                   # (simbolo, data, testo)
    for tipo, lista in ca.items():
        if tipo == "cash_dividends":
            continue
        for x in lista:
            d = x.get("ex_date") or x.get("effective_date") or x.get("process_date")
            for campo in ("symbol", "source_symbol", "old_symbol", "new_symbol", "acquiree_symbol", "acquirer_symbol", "alternate_symbol"):
                if x.get(campo):
                    rap = f" {x.get('old_rate')}->{x.get('new_rate')}" if x.get("new_rate") else ""
                    cambio = f" {x.get('old_symbol')}>{x.get('new_symbol')}" if tipo in ("name_changes", "unit_splits") else ""
                    eventi.append((x[campo], pd.Timestamp(d), f"{tipo}{rap}{cambio} {pd.Timestamp(d).date()}"))
    az = pd.DataFrame(eventi, columns=["s", "d", "testo"]).drop_duplicates()
    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)
    righe = []
    for t in b.itertuples():
        nomi = {t.simbolo} | set(str(t.alias).split())
        coda = list(nomi)
        while coda:
            for n in lega.get(coda.pop(), ()):
                if n not in nomi:
                    nomi.add(n)
                    coda.append(n)
        z = az[az["s"].isin(nomi) & ((az["d"] - t.data).abs() <= pd.Timedelta(days=7))]
        yahoo = {}
        for s in [t.simbolo] + sorted(nomi - {t.simbolo}):
            try:
                d = yf.Ticker(s.replace(".", "-")).history(start=t.data - pd.Timedelta(days=12), end=min(t.data + pd.Timedelta(days=1),
                                                           pd.Timestamp("2025-01-01")), auto_adjust=False, actions=True)
            except Exception:
                continue
            if not len(d):
                continue
            d.index = d.index.tz_localize(None).normalize()
            if t.data in d.index and t.data_prima in d.index:
                yahoo[s] = round(float((d.loc[t.data, "Open"] + d.loc[t.data].get("Dividends", 0)) / d.loc[t.data_prima, "Close"] - 1), 3)
        righe.append({"data": t.data.date(), "simbolo": t.simbolo, "col": t.col, "nomi": " ".join(sorted(nomi)), "salto": round(t.salto, 3),
                      "rapporto_grezzo": round(t.o_r / t.c_r_prima, 3), "modulo": t.modulo, "yahoo": json.dumps(yahoo),
                      "operazioni": "; ".join(sorted(set(z["testo"])))})
    r = pd.DataFrame(righe)
    r.to_csv(sc.QUI / "risultati" / "salti_grandi.csv", index=False)
    with pd.option_context("display.width", 250, "display.max_colwidth", 90):
        for x in r.itertuples():
            print(x.data, x.simbolo, x.salto, x.rapporto_grezzo, int(x.modulo), x.yahoo, x.operazioni[:110])


if __name__ == "__main__":
    main()
