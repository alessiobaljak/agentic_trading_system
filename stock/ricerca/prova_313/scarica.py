"""Prova 313: scarichi da Alpaca (al massimo 15 richieste al minuto). Uso: python3 -m stock.ricerca.prova_313.scarica fraz|aste|resto"""
import sys, time, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

D = Path(__file__).resolve().parent.parent / "dati" / "p313"; PASSO = 4.1; ULT = [0.0]


def lento(percorso, par):
    time.sleep(max(0.0, ULT[0] + PASSO - time.time())); ULT[0] = time.time()
    return chiedi(percorso, par)


def fraz():
    R = []
    for anno in range(2015, 2025):
        tok = None
        while True:
            p = {"types": "forward_split,reverse_split,stock_dividend", "start": f"{anno}-01-01", "end": f"{anno}-12-31", "limit": 1000}
            if tok: p["page_token"] = tok
            j = lento("v1/corporate-actions", p)
            for k, L in j["corporate_actions"].items():
                for x in L:
                    f = x["new_rate"] / x["old_rate"] if "new_rate" in x else 1 + x.get("rate", 0)
                    R.append((x.get("symbol"), x.get("ex_date"), f, k))
            tok = j.get("next_page_token")
            if not tok: break
    d = pd.DataFrame(R, columns=["simbolo", "giorno", "fattore", "tipo"]).dropna().drop_duplicates(["simbolo", "giorno"])
    d.to_csv(D / "frazionamenti.csv", index=False); print("frazionamenti", len(d), d.giorno.min(), d.giorno.max())


def giorni_di_scambio(K):
    """Per ogni mese: entrata (prima seduta), uscite (5a, 10a, ultima)."""
    s = pd.Series(np.arange(len(K)), index=K)
    return {str(m): (int(x.iloc[0]), int(x.iloc[4]), int(x.iloc[9]), int(x.iloc[-1])) for m, x in s.groupby(K.to_period("M"))}


def resto():
    """Secondo giro: i simboli senza asta nel primo (cambio di simbolo) si richiedono senza `asof`, col simbolo di oggi."""
    A = pd.read_parquet(D / "segnale.parquet", columns=["mese", "simbolo"]); mesi = sorted(A.mese.unique()); n = 0
    (D / "resto").mkdir(exist_ok=True)
    for f in sorted((D / "aste").glob("*.parquet")):
        g = f.stem; dest = D / "resto" / f.name
        if dest.exists(): continue
        m = str(pd.Period(g[:7], "M") - 1); sim = set(A[A.mese == m].simbolo.str.split("~").str[0])
        d = pd.read_parquet(f); S = sorted(sim - set(d.sim[d.ap.notna() | d.ch.notna()]))
        R, tok = [], None
        while S:
            p = dict(symbols=",".join(S), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            j = lento("v2/stocks/auctions", p); n += 1
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    if r["d"] == g: R.append((s, scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
            tok = j.get("next_page_token")
            if not tok: break
        pd.DataFrame(R, columns=["sim", "ap", "ch"]).to_parquet(dest)
    print("FATTO richieste", n)


def aste():
    A = pd.read_parquet(D / "segnale.parquet", columns=["mese", "simbolo"])
    K = pd.DatetimeIndex(pd.read_csv(D.parent / "SPY.csv", parse_dates=["Date"]).Date)
    K = K[(K >= "2016-01-04") & (K <= "2024-12-31")]
    G = giorni_di_scambio(K); mesi = sorted(A.mese.unique()); (D / "aste").mkdir(exist_ok=True); n = 0; rifiutati = set()
    for m, dopo in zip(mesi[:-1], mesi[1:]):
        if dopo < "2016-03": continue
        sim = sorted(set(A[A.mese == m].simbolo.str.split("~").str[0]))
        for t in G[dopo]:
            g = str(K[t].date()); dest = D / "aste" / f"{g}.parquet"
            if dest.exists(): continue
            R, tok, S = [], None, [s for s in sim if s not in rifiutati]
            while True:
                p = dict(symbols=",".join(S), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip", asof=g)
                if tok: p["page_token"] = tok
                try:
                    j = lento("v2/stocks/auctions", p)
                except RuntimeError as e:
                    cattivo = re.search(r"invalid symbol: ([^\"\\]+)", str(e))
                    if not cattivo or cattivo.group(1).strip() not in S: raise
                    rifiutati.add(cattivo.group(1).strip()); S.remove(cattivo.group(1).strip()); continue
                n += 1
                for s, L in (j.get("auctions") or {}).items():
                    for r in L:
                        R.append((s, scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
                tok = j.get("next_page_token")
                if not tok: break
            pd.DataFrame(R, columns=["sim", "ap", "ch"]).to_parquet(dest)
        if dopo.endswith("12"): print(dopo, "richieste", n, flush=True)
    print("FATTO richieste", n, "simboli rifiutati", sorted(rifiutati))


if __name__ == "__main__":
    {"fraz": fraz, "aste": aste, "resto": resto}[sys.argv[1]]()
