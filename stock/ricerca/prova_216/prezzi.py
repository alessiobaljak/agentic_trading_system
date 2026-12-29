"""Prova 216: barre giornaliere (grezze e corrette), aste e dividendi dei casi inclusi. Solo lettura, niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_216.prezzi"""
import time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca import vault
QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p216"
BASE = "https://data.alpaca.markets/"


def chiedi(via, par):
    for t in range(10):
        r = requests.get(BASE + via, params=par, timeout=60)
        if r.status_code == 429 or r.status_code >= 500: time.sleep(3 * (t + 1)); continue
        r.raise_for_status(); return r.json()
    raise RuntimeError("Alpaca non risponde")


def barre(sim, da, a, asof, adj):
    R, tok = [], None
    while True:
        par = dict(timeframe="1Day", start=str(da.date()), end=str(min(a, vault.FINE_SVILUPPO).date()), limit=10000, adjustment=adj, feed="sip", asof=str(asof.date()))
        if tok: par["page_token"] = tok
        j = chiedi(f"v2/stocks/{sim}/bars", par); R += j.get("bars") or []; tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R)
    d["g"] = pd.to_datetime(d.t.str[:10]); d = d[d.v > 0].set_index("g")[["o", "c", "v"]]
    vault.controlla_serie(d, prova=216)
    return d


def main():
    casi = pd.read_csv(QUI / "casi.csv"); casi = casi[casi.incluso == "si"]
    B, A, V = [], [], []
    for r in casi.itertuples():
        d0 = pd.Timestamp(r.accettazione_utc[:10]); fine = pd.Timestamp(r.efficacia) + pd.Timedelta(days=30)
        for adj in ("raw", "all"):
            b = barre(r.simbolo, d0 - pd.Timedelta(days=45), fine, d0, adj).assign(sim=r.simbolo, adj=adj); B.append(b.reset_index())
        g = B[-2].g
        tok = None
        while True:
            par = dict(symbols=r.simbolo, start=str(d0.date()), end=str(min(fine, vault.FINE_SVILUPPO).date()) + "T23:59:00Z", limit=10000, feed="sip", asof=str(d0.date()))
            if tok: par["page_token"] = tok
            j = chiedi("v2/stocks/auctions", par)
            for x in (j.get("auctions") or {}).get(r.simbolo, []):
                c = [z for z in (x.get("c") or []) if z.get("x") and z.get("p", 0) > 0 and z.get("c") in ("6", "M")]
                if c: z = max(c, key=lambda q: q.get("s", 0)); A.append((r.simbolo, x["d"], z["p"], z.get("s", 0), z["c"]))
            tok = j.get("next_page_token")
            if not tok: break
        j = chiedi("v1/corporate-actions", dict(symbols=r.simbolo, types="cash_dividend", start=str(d0.date()), end=str(min(fine, vault.FINE_SVILUPPO).date())))
        V += [(r.simbolo, x["ex_date"], float(x["rate"])) for x in j.get("corporate_actions", {}).get("cash_dividends", [])]
    pd.concat(B).to_csv(D / "barre.csv.gz", index=False)
    pd.DataFrame(A, columns=["sim", "g", "p", "s", "codice"]).to_csv(D / "aste.csv", index=False)
    pd.DataFrame(V, columns=["sim", "ex", "importo"]).to_csv(D / "dividendi.csv", index=False)
    for r in casi.itertuples():
        b = pd.concat(B); b = b[(b.sim == r.simbolo) & (b.adj == "raw")].set_index("g")
        d0 = pd.Timestamp(r.accettazione_utc[:10]); e = pd.Timestamp(r.efficacia)
        pre = b[b.index < d0]; dopo = b[(b.index >= d0) & (b.index < e)]
        print(r.simbolo, "barre", len(b), "da", b.index.min().date(), "a", b.index.max().date(), "| prima", round(pre.c.iloc[-1], 3), "| dopo", round(dopo.c.iloc[0], 3), "..", round(dopo.c.iloc[-1], 3), "| vol mediano", int(dopo.v.median()), "| aste", sum(a[0] == r.simbolo for a in A))
    print("dividendi", V)


if __name__ == "__main__": main()
