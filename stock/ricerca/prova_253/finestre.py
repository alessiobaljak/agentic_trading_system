"""Barre corrette (apertura e chiusura) e aste dei candidati (posizioni 1001-3000) nella finestra di ogni anno. Uso: python3 -m stock.ricerca.prova_253.finestre"""
import pandas as pd

from stock.ricerca.prova_253.scarica import DATI, chiedi, date


def barre(simboli, inizio, fine, asof):
    R = []
    for i in range(0, len(simboli), 100):
        gruppo, tok = simboli[i:i + 100], None
        while True:
            p = dict(symbols=",".join(gruppo), timeframe="1Day", start=inizio, end=fine, limit=10000, adjustment="all", feed="sip")
            if asof:
                p["asof"] = asof
            if tok:
                p["page_token"] = tok
            j = chiedi("v2/stocks/bars", p)
            if j is None:
                raise RuntimeError("gruppo rifiutato " + gruppo[0])
            for s, L in (j.get("bars") or {}).items():
                R += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in L]
            tok = j.get("next_page_token")
            if not tok:
                break
    d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"])
    d["g"] = pd.to_datetime(d.g)
    return d[(d.v > 0) & (d.c > 0) & (d.g <= "2024-12-31")]


def aste(simboli, giorno, asof):
    """Lo scambio d'asta più grande di apertura e di chiusura del giorno (come scarica_aste.py)."""
    R = []
    for i in range(0, len(simboli), 200):
        tok = None
        while True:
            p = dict(symbols=",".join(simboli[i:i + 200]), start=giorno, end=giorno + "T23:59:00Z", limit=10000, feed="sip")
            if asof:
                p["asof"] = asof
            if tok:
                p["page_token"] = tok
            j = chiedi("v2/stocks/auctions", p)
            if j is None:
                raise RuntimeError("aste rifiutate")
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    if r["d"] != giorno:
                        continue
                    v = []
                    for k in ("o", "c"):
                        x = [z for z in (r.get(k) or []) if z.get("p", 0) > 0 and z["t"][:10] == giorno]
                        v.append(max(x, key=lambda z: z.get("s", 0))["p"] if x else None)
                    R.append((s, giorno, *v))
            tok = j.get("next_page_token")
            if not tok:
                break
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"])
    d["g"] = pd.to_datetime(d.g)
    return d


def giorni(anno, G, sedute):
    """Giorni di entrata V1 (classifica + 2 sedute), entrata V3 (ricostituzione - 10) e uscita."""
    d, r = G.classifica[anno], G.ricostituzione[anno]
    i, j = sedute.get_loc(d), sedute.get_loc(r)
    return sedute[i + 2], sedute[j - 10], r


def sedute_spy():
    s = pd.read_csv(DATI.parent / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[s.Date <= "2024-12-31"])


def main():
    G, T = date(), sedute_spy()
    for anno in range(2017, 2025):
        fb, fa = DATI / f"corrette_{anno}.parquet", DATI / f"aste_{anno}.parquet"
        if fb.exists() and fa.exists():
            continue
        x = pd.read_parquet(DATI / f"fascia_{anno}.parquet") if (DATI / f"fascia_{anno}.parquet").exists() else None
        if x is None:                                  # 2016: la classifica basta (la fascia dipende dalla classifica 2015)
            y = pd.read_parquet(DATI / f"classifica_{anno}.parquet")
            x = y[(y.posizione >= 1001) & (y.posizione <= 3000)]
        d = f"{G.classifica[anno]:%Y-%m-%d}"
        e1, e3, r = giorni(anno, G, T)
        B, A = [], []
        for asof, gruppo in ((None, x.sim[~x["asof"]]), (d, x.sim[x["asof"]])):
            S = sorted(gruppo)
            if not S:
                continue
            B.append(barre(S, f"{G.classifica[anno] - pd.Timedelta(days=5):%Y-%m-%d}", f"{r:%Y-%m-%d}", asof))
            for g in (e1, e3, r):
                A.append(aste(S, f"{g:%Y-%m-%d}", asof))
        A.append(aste(["SPY", "IWM"], f"{e1:%Y-%m-%d}", None))
        A += [aste(["SPY", "IWM"], f"{g:%Y-%m-%d}", None) for g in (e3, r)]
        pd.concat(B, ignore_index=True).to_parquet(fb)
        pd.concat(A, ignore_index=True).to_parquet(fa)
        print(anno, "candidati", len(x), "barre", sum(len(b) for b in B), "aste", sum(len(a) for a in A), flush=True)


if __name__ == "__main__":
    main()
