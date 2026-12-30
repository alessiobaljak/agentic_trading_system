"""Prova 245: aste dei fondi entrati in un gruppo, 2017-2024 (solo GET, con lo stesso freno delle barre)."""
import pandas as pd
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_245.comune import D, QUI
from stock.ricerca.prova_245.scarica import piano

if __name__ == "__main__":
    S = sorted(pd.read_csv(QUI / "gruppi.csv", keep_default_na=False).fondo.unique())
    c = D / "aste"; c.mkdir(exist_ok=True)
    for n, i in enumerate(range(0, len(S), 25)):
        f = c / f"{n:03d}.parquet"
        if f.exists(): continue
        R, tok = [], None
        while True:
            p = dict(symbols=",".join(S[i:i + 25]), start="2017-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")
            if tok: p["page_token"] = tok
            j = piano("v2/stocks/auctions", p)
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    ap, n_ap, _ = scegli(r.get("o")); R.append((s, r["d"], ap, n_ap))
            tok = j.get("next_page_token")
            if not tok: break
        d = pd.DataFrame(R, columns=["s", "g", "ap", "ap_n"]); d["g"] = pd.to_datetime(d.g); d.to_parquet(f)
        print(n, len(S) // 25, flush=True)
    print("fatto")
