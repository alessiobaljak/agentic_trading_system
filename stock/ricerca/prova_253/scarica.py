"""Dati della prova 253 (solo lettura da Alpaca, al massimo circa 57 richieste al minuto). Tutto entro il 31/12/2024, in ricerca/dati/p253/.
Uso: python3 -m stock.ricerca.prova_253.scarica barre | frazionamenti"""
import sys
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca.simboli import simboli_noti

QUI = Path(__file__).parent
DATI = QUI.parent / "dati" / "p253"
ULTIMA = [0.0]


def chiedi(percorso, par):
    for k in range(8):
        time.sleep(max(0.0, ULTIMA[0] + 1.05 - time.time()))
        ULTIMA[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(5 * (k + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 * (k + 1))
            continue
        if r.status_code == 400:
            return None
        r.raise_for_status()
        return r.json()
    raise RuntimeError("richiesta fallita " + percorso)


def barre(simboli, inizio, fine, agg, asof=None):
    """Barre giornaliere di un gruppo di simboli: lista di (sim, giorno, chiusura, volume)."""
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), timeframe="1Day", start=inizio, end=fine, limit=10000, adjustment=agg, feed="sip")
        if asof:
            p["asof"] = asof
        if tok:
            p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p)
        if j is None:                                   # un simbolo rifiutato: si divide il gruppo
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], inizio, fine, agg, asof) + barre(simboli[m:], inizio, fine, agg, asof)
        for s, L in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["c"], b["v"]) for b in L]
        tok = j.get("next_page_token")
        if not tok:
            return R


def tabella(simboli, inizio, fine, agg, asof=None, per=200):
    R = []
    for i in range(0, len(simboli), per):
        R += barre(simboli[i:i + per], inizio, fine, agg, asof)
    d = pd.DataFrame(R, columns=["sim", "g", "c", "v"])
    d["g"] = pd.to_datetime(d.g)
    return d[(d.v > 0) & (d.c > 0) & (d.g <= "2024-12-31")]


def date():
    return pd.read_csv(QUI / "date.csv", parse_dates=["classifica", "ricostituzione"]).set_index("anno")


def scarica_barre():
    S = simboli_noti()
    for anno, x in date().iterrows():
        if anno < 2016:
            continue
        f = DATI / f"grezze_{anno}.parquet"
        if f.exists():
            continue
        i = f"{x.classifica - pd.Timedelta(days=35):%Y-%m-%d}"
        d, r = f"{x.classifica:%Y-%m-%d}", f"{x.ricostituzione:%Y-%m-%d}"
        a = tabella(S, i, r, "raw").assign(asof=False)
        hanno = set(a.sim[a.g == x.classifica])
        b = tabella([s for s in S if s not in hanno], i, r, "raw", asof=d).assign(asof=True)
        nuovi = set(b.sim[b.g == x.classifica])
        a = a[~a.sim.isin(nuovi)]
        t = pd.concat([a, b[b.sim.isin(nuovi)]], ignore_index=True)
        t.to_parquet(f)
        print(anno, "righe", len(t), "serie al giorno", t.sim[t.g == x.classifica].nunique(), "di cui asof", len(nuovi), flush=True)


def frazionamenti():
    R, tok = [], None
    while True:
        p = dict(types="forward_split,reverse_split,stock_dividend", start="2015-01-01", end="2024-12-31", limit=1000)
        if tok:
            p["page_token"] = tok
        j = chiedi("v1/corporate-actions", p)
        for tipo, L in (j.get("corporate_actions") or {}).items():
            for a in L:
                molt = 1 + a["rate"] if tipo == "stock_dividends" else a["new_rate"] / a["old_rate"]
                R.append((a.get("symbol"), a["ex_date"], molt, tipo))
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(R, columns=["sim", "g", "molt", "tipo"])
    d.to_parquet(DATI / "frazionamenti.parquet")
    print("frazionamenti", len(d), d.tipo.value_counts().to_dict(), d.g.min(), d.g.max())


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    {"barre": scarica_barre, "frazionamenti": frazionamenti}[sys.argv[1]]()
