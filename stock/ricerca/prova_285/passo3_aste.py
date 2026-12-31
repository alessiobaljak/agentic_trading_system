"""Prova 285, passo 3: prezzi delle aste e operazioni societarie dei simboli che passano il filtro. Solo lettura, fino al 31/12/2024."""
import json
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_285.passo2_prezzi import D, FINE, alpaca
from stock.ricerca.scarica_aste import scegli


def aste(simboli, inizio, asof):
    R, tok = [], None
    while True:
        p = dict(symbols=",".join(simboli), start=inizio, end="2024-12-31T23:59:00Z", limit=10000, feed="sip", asof=asof)
        if tok:
            p["page_token"] = tok
        j = alpaca("v2/stocks/auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                a = scegli(r.get("o"))[0]
                b = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]
                R.append((s, r["d"], a, b))
        tok = j.get("next_page_token")
        if not tok:
            break
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"])
    d["g"] = pd.to_datetime(d.g)
    return d[d.g <= FINE]


def main():
    e = pd.read_csv(D / "filtro.csv", parse_dates=["data", "entrata"])
    e = e[e.passa]
    (D / "aste").mkdir(exist_ok=True)
    out = []
    for asof, g in e.groupby("asof"):
        f = D / "aste" / f"{asof}.parquet"
        if not f.exists() or set(g.sim) - set(pd.read_parquet(f, columns=["sim"]).sim):
            aste(sorted(set(g.sim)), str(g.entrata.min().date()), asof).to_parquet(f)
            print("aste", asof, len(g), flush=True)
        a = pd.read_parquet(f)
        for x in g.itertuples():
            out.append(a[a.sim == x.sim].assign(cik=x.cik))
    pd.concat(out, ignore_index=True).to_parquet(D / "aste_eventi.parquet")
    f = D / "operazioni_societarie.json"
    if True:
        S = sorted(set(e.sim))
        tutte = {}
        for k in range(0, len(S), 80):
            tok = None
            while True:
                p = dict(symbols=",".join(S[k:k + 80]), start="2016-01-01", end="2024-12-31", limit=1000,
                         types="forward_split,reverse_split,unit_split,stock_dividend,spin_off,cash_merger,stock_merger,stock_and_cash_merger,name_change,worthless_removal")
                if tok:
                    p["page_token"] = tok
                j = alpaca("v1/corporate-actions", p)
                for t, L in (j.get("corporate_actions") or {}).items():
                    tutte.setdefault(t, []).extend(L)
                tok = j.get("next_page_token")
                if not tok:
                    break
        f.write_text(json.dumps(tutte))
    print("operazioni", {k: len(v) for k, v in json.loads(f.read_text()).items()})


if __name__ == "__main__":
    main()
