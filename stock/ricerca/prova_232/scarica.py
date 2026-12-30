"""Prova 232: barre mensili (per trovare le serie), giornaliere grezze e corrette, aste di chiusura. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_232.scarica mensili | giornaliere   (le aste le scarica dati.py aste)"""
import re, sys, time, threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.simboli import simboli_noti

D = Path(__file__).resolve().parents[1] / "dati" / "p232"
FINE = "2024-12-31"
ASOF = [""] + [f"{a}-12-31" for a in range(2016, 2025)]
_blocco, _ultimo = threading.Lock(), [0.0]
RIFIUTATI = set()


def chiedi(via, par):
    for t in range(12):
        with _blocco:                                             # sotto le 180 richieste al minuto: altre prove usano le stesse chiavi
            time.sleep(max(0, _ultimo[0] + 0.34 - time.time())); _ultimo[0] = time.time()
        try: r = requests.get("https://data.alpaca.markets/" + via, params=par, timeout=90)
        except requests.RequestException: time.sleep(5 + t); continue
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 + t); continue
        return r
    raise RuntimeError("Alpaca non risponde")


def pagine(via, chiave, simboli, par):
    """Rende {simbolo: [righe]}; un simbolo che Alpaca rifiuta si isola dividendo il gruppo."""
    out, tok = {}, None
    while True:
        r = chiedi(via, dict(par, symbols=",".join(simboli), limit=10000, **({"page_token": tok} if tok else {})))
        if r.status_code in (400, 422) and not tok:
            m = re.search(r"invalid symbol: ([^\"\s,}]+)", r.text)
            if m and m.group(1) in simboli:
                RIFIUTATI.add(m.group(1)); simboli = [x for x in simboli if x != m.group(1)]
                if not simboli: return {}
                continue
            if len(simboli) == 1: return {}
            m = len(simboli) // 2
            return {**pagine(via, chiave, simboli[:m], par), **pagine(via, chiave, simboli[m:], par)}
        r.raise_for_status(); j = r.json()
        for s, L in (j.get(chiave) or {}).items(): out.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok: return out


def barre(simboli, tf, tipo, asof, inizio="2016-01-01"):
    par = {"timeframe": tf, "start": inizio, "end": FINE, "adjustment": tipo, "feed": "sip"}
    if asof: par["asof"] = asof
    R = pagine("v2/stocks/bars", "bars", simboli, par)
    righe = [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw", b["c"])) for s, L in R.items() for b in L]
    d = pd.DataFrame(righe, columns=["sim", "g", "o", "c", "v", "vw"])
    d["g"] = pd.to_datetime(d.g); d = d[d.g <= FINE]
    return d.astype({"o": "float32", "c": "float32", "v": "float64", "vw": "float32"})


def mensili():
    s = simboli_noti(); print("simboli noti", len(s))
    for a in ASOF:
        f = D / f"mensili_{a or 'oggi'}.parquet"
        if f.exists(): continue
        t = time.time()
        with ThreadPoolExecutor(16) as ex: L = list(ex.map(lambda i: barre(s[i:i + 200], "1Month", "raw", a), range(0, len(s), 200)))
        d = pd.concat(L, ignore_index=True); d.to_parquet(f, compression="zstd", index=False)
        print(a or "oggi", len(d), d.sim.nunique(), round(time.time() - t), "rifiutati", len(RIFIUTATI), flush=True)


def giornaliere():
    E = pd.read_csv(D / "serie.csv", dtype={"sim": str, "asof": str}, keep_default_na=False)
    for a, x in E.groupby("asof"):
        s = sorted(x.sim)
        for tipo in ("raw", "all"):
            f = D / f"giorni_{tipo}_{a or 'oggi'}.parquet"
            if f.exists(): continue
            with ThreadPoolExecutor(16) as ex: L = list(ex.map(lambda i: barre(s[i:i + 25], "1Day", tipo, a), range(0, len(s), 25)))
            d = pd.concat(L, ignore_index=True); d = d[d.v > 0]
            d.to_parquet(f, compression="zstd", index=False); print(a or "oggi", tipo, len(x), len(d), flush=True)


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True); {"mensili": mensili, "giornaliere": giornaliere}[sys.argv[1]]()
