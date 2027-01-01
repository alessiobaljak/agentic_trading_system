"""Prova 319: barre grezze (per i minimi della regola 201) e aste di chiusura. Solo GET, al massimo 18 al minuto, niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_319.scarica"""
import re, time
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_319.eventi import universo

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p319"
_ultima = [0.0]
CATTIVI = set()


def pagine(percorso, simboli, chiave, **par):
    """Tutte le pagine; se un simbolo non piace (400) si divide la lista."""
    fuori, tok = {}, None
    while True:
        p = dict(symbols=",".join(simboli), limit=10000, feed="sip", **par)
        if tok: p["page_token"] = tok
        time.sleep(max(0.0, 3.35 - (time.time() - _ultima[0]))); _ultima[0] = time.time()
        try:
            j = chiedi(percorso, p)
        except RuntimeError as e:
            if not str(e).startswith("400"): raise
            mal = re.search(r"invalid symbol: *([^\s\"}]+)", str(e))
            if mal and mal.group(1) in simboli:
                CATTIVI.add(mal.group(1)); simboli = [s for s in simboli if s != mal.group(1)]
                if not simboli: return {}
                tok = None; fuori = {}; continue
            if len(simboli) == 1: return {}
            m = len(simboli) // 2
            a = pagine(percorso, simboli[:m], chiave, **par); a.update(pagine(percorso, simboli[m:], chiave, **par)); return a
        for s, L in (j.get(chiave) or {}).items(): fuori.setdefault(s, []).extend(L)
        tok = j.get("next_page_token")
        if not tok: return fuori


def barre(simboli, i, f):
    R = []
    simboli = [s for s in simboli if s not in CATTIVI]
    for k in range(0, len(simboli), 200):
        x = pagine("v2/stocks/bars", simboli[k:k + 200], "bars", timeframe="1Day", start=i, end=f, adjustment="raw")
        R += [(s, b["t"][:10], b["l"], b["c"]) for s, L in x.items() for b in L]
    return pd.DataFrame(R, columns=["simbolo", "data", "l", "c"])


def main():
    G = universo(); K = G["K"]
    E = pd.read_csv(QUI / "eventi.csv", parse_dates=["data"])
    f = D / "barre_eventi.parquet"
    if not f.exists():
        barre(sorted(set(E.simbolo)), "2015-12-01", "2024-12-31").to_parquet(f, index=False)
    f = D / "aste.parquet"
    if not f.exists():
        R, vuoti = [], []
        for r in E.itertuples():                      # ingressi (fino a tre sedute dopo) e uscite a 126 e 252 sedute
            for a in (r.t, r.t + 126, r.t + 252):
                if a < len(K): vuoti.append((r.simbolo, K[a], K[min(a + 3, len(K) - 1)]))
        for i, (s, a, b) in enumerate(vuoti):
            x = pagine("v2/stocks/auctions", [s], "auctions", start=str(a.date()), end=str(b.date()) + "T23:59:00Z")
            for sim, L in x.items():
                for q in L:
                    ch = scegli([z for z in (q.get("c") or []) if z["t"][:10] == q["d"]])[0]
                    if ch: R.append((sim, q["d"], ch))
        x = pagine("v2/stocks/auctions", ["IWM"], "auctions", start="2016-01-01", end="2024-12-31T23:59:00Z")
        for sim, L in x.items():
            for q in L:
                ch = scegli([z for z in (q.get("c") or []) if z["t"][:10] == q["d"]])[0]
                if ch: R.append((sim, q["d"], ch))
        pd.DataFrame(R, columns=["simbolo", "data", "asta"]).drop_duplicates(["simbolo", "data"]).to_parquet(f, index=False)
    print("aste fatte", flush=True)
    f = D / "barre_finestre.parquet"                  # universo intorno a ogni data d'evento, per il rimescolato
    if not f.exists():
        R = []
        for i, t in enumerate(sorted(E.t.unique())):
            vivi = G["ok"][t - 1]; L = G["L"]; g = K[t - 1]
            j = L.j[(L.da <= g) & (L.a >= g)].astype(int).unique()
            sim = sorted({G["nome"][G["cols"][k]] for k in j if vivi[k]})
            x = barre(sim, str(K[t - 2].date()), str(K[min(t + 3, len(K) - 1)].date())); x["t"] = t; R.append(x)
            if i % 10 == 0: print(i, len(sim), flush=True)
        pd.concat(R).to_parquet(f, index=False, compression="zstd")
    print("FINE", flush=True)


if __name__ == "__main__":
    main()
