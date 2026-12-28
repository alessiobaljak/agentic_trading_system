"""Azioni societarie di Alpaca (sola lettura) per i titoli degli eventi e, per i titoli spariti, i depositi 8-K della SEC. Nessun rendimento."""
import json, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.prova_206 import eventi as V

TIPI = "spin_off,cash_merger,stock_merger,stock_and_cash_merger,worthless_removal,name_change,redemption,stock_dividend,rights_distribution"


def scarica(simboli):
    f = V.D / "azioni_societarie.json"
    if f.exists(): return json.loads(f.read_text())
    out = {}
    for i in range(0, len(simboli), 40):
        par = {"symbols": ",".join(simboli[i:i + 40]), "types": TIPI, "start": "2016-01-01", "end": "2024-12-31", "limit": 1000}
        while True:
            r = requests.get("https://data.alpaca.markets/v1/corporate-actions", params=par, timeout=60)
            if r.status_code == 429: time.sleep(3); continue
            r.raise_for_status(); j = r.json()
            for k, v in (j.get("corporate_actions") or {}).items(): out.setdefault(k, []).extend(v)
            if not j.get("next_page_token"): break
            par["page_token"] = j["next_page_token"]
    f.write_text(json.dumps(out)); return out


if __name__ == "__main__":
    e = pd.read_csv(V.RIS / "eventi_prezzi.csv", parse_dates=["E"]); e = e[e.stato == "ok"]
    A = scarica(sorted(set(e.esce)))
    for k, v in A.items(): d = pd.DataFrame(v); c = [x for x in ("ex_date", "effective_date", "process_date") if x in d]; print(k, len(d), d[c[0]].min(), d[c[0]].max())
    cal = V.calendario(); n = len(cal); R = []
    for r in e.itertuples():
        a = V.leggi(r.esce, "all").reindex(cal).Close.to_numpy(); i = int(cal.searchsorted(r.E)); idx = np.flatnonzero(np.isfinite(a[i:])) + i
        buco = next((k for k in range(len(idx) - 1) if idx[k + 1] - idx[k] > 10), None)
        ult = idx[buco] if buco is not None else idx[-1]
        if ult < min(i + 504, n - 1): R.append((r.E.date(), r.esce, r.nome, r.indice, cal[ult].date(), int(ult - i), buco is not None, round(float(a[ult]), 2)))
    S = pd.DataFrame(R, columns=["E", "simbolo", "nome", "indice", "ultima_barra", "sedute_dopo_E", "vuoto_poi_riprende", "ultimo_prezzo"]); S.to_csv(V.RIS / "serie_interrotte.csv", index=False)
    print(len(S)); print(S.to_string(index=False))
