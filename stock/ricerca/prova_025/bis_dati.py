"""Prova 25 bis: barre (2015-2024, rettificate e non), aste di chiusura mancanti. Nessun dato dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_025.bis_dati barre | aste"""
import sys, time
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.vault import FINE_SVILUPPO

DATI = Path(__file__).parent.parent / "dati"; D = DATI / "p025bis"; FINE = "2024-12-31T23:59:00Z"
PASSO = 0.75   # secondi fra le richieste: al massimo 80 al minuto


def simboli():
    S = set()
    for f in ("p176_500_sviluppo", "p176_sviluppo"): S |= set(pd.read_parquet(DATI / f"{f}.parquet", columns=["sim"]).sim.unique())
    return sorted(S)


def lento(percorso, par, stato=[0.0]):
    time.sleep(max(0.0, PASSO - (time.time() - stato[0]))); stato[0] = time.time()
    return chiedi(percorso, par)


def barre():
    S = simboli(); (D / "barre").mkdir(parents=True, exist_ok=True)
    for agg in ("all", "raw"):
        for k in range(0, len(S), 50):
            f = D / "barre" / f"{agg}_{k // 50:03d}.parquet"
            if f.exists(): continue
            R, tok = [], None
            while True:
                p = dict(symbols=",".join(S[k:k + 50]), timeframe="1Day", start="2015-01-01", end=FINE, limit=10000, adjustment=agg, feed="sip")
                if tok: p["page_token"] = tok
                j = lento("v2/stocks/bars", p)
                for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"][:10], x["c"], x["v"]) for x in L]
                tok = j.get("next_page_token")
                if not tok: break
            d = pd.DataFrame(R, columns=["sim", "g", "c", "v"]); d["g"] = pd.to_datetime(d.g); assert d.g.max() <= FINE_SVILUPPO
            d.astype({"c": "float64", "v": "float64"}).to_parquet(f, compression="zstd")
            if k % 500 == 0: print(agg, k, "su", len(S), time.strftime("%H:%M:%S"), flush=True)
    print("barre fatte", flush=True)


def aste():
    """Chiusure d'asta per i simboli delle tavole che non sono già in aste500 / aste1500."""
    ho = set()
    for c in ("aste500", "aste1500"):
        for f in (DATI / c).glob("*.parquet"): ho |= set(pd.read_parquet(f, columns=["sim"]).sim.unique())
    S = [s for s in simboli() if s not in ho]; (D / "aste").mkdir(parents=True, exist_ok=True); print("simboli senza aste", len(S), flush=True)
    for k in range(0, len(S), 20):
        f = D / "aste" / f"{k // 20:03d}.parquet"
        if f.exists(): continue
        R, tok = [], None
        while True:
            p = dict(symbols=",".join(S[k:k + 20]), start="2016-01-01", end=FINE, limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            j = lento("v2/stocks/auctions", p)
            for s, L in (j.get("auctions") or {}).items():
                for r in L: R.append((s, r["d"], *scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])))
            tok = j.get("next_page_token")
            if not tok: break
        d = pd.DataFrame(R, columns=["sim", "g", "ch", "ch_n", "ch_x"]); d["g"] = pd.to_datetime(d.g); assert not len(d) or d.g.max() <= FINE_SVILUPPO
        d.to_parquet(f); print(k, "su", len(S), flush=True)
    print("aste fatte", flush=True)


if __name__ == "__main__": {"barre": barre, "aste": aste}[sys.argv[1]]()
