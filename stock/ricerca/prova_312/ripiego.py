"""Prova 312: per i casi senza barre (o con un altro titolo) con asof del giorno, rifà la richiesta senza asof (il simbolo di oggi, come le barre giornaliere).
Nessun rendimento (AMBIGUITA.md, punto 12)."""
import pandas as pd

import scarica as S


def main():
    P = S.P
    c = pd.read_csv(P / "casi_prezzi.csv", keep_default_na=False)
    m = c[c.stato != "buono"]
    print("casi da rifare", len(m), "giorni", m.giorno.nunique(), flush=True)
    R, A, U = [], [], []
    for i, (g, x) in enumerate(m.groupby("giorno")):
        assert g <= "2024-12-31"
        sim = sorted(x.simbolo.unique())
        j = S.tutte("v2/stocks/bars", "bars", sim, {"timeframe": "1Min", "start": S.ora(g, "09:30"), "end": S.ora(g, "10:00"), "adjustment": "raw"})
        for s, L in j.items():
            R += [(s, g, pd.Timestamp(r["t"]).tz_convert(S.NY).strftime("%H:%M"), r["o"], r["c"], r["v"]) for r in L]
        if not j:
            continue
        a = S.tutte("v2/stocks/auctions", "auctions", sorted(j), {"start": g, "end": g + "T23:59:00Z"})
        senza = set(j)
        for s, L in a.items():
            for r in L:
                z = [y for y in (r.get("c") or []) if y["t"][:10] == r["d"] and y.get("p", 0) > 0]
                if z and r["d"] == g:
                    A.append((s, g, max(z, key=lambda y: y.get("s", 0))["p"]))
                    senza.discard(s)
        if senza:
            u = S.tutte("v2/stocks/bars", "bars", sorted(senza), {"timeframe": "1Min", "start": S.ora(g, "15:50"), "end": S.ora(g, "16:00"), "adjustment": "raw"})
            for s, L in u.items():
                U += [(s, g, pd.Timestamp(r["t"]).tz_convert(S.NY).strftime("%H:%M"), r["o"], r["c"], r["v"]) for r in L]
        if i % 25 == 24:
            print(i + 1, flush=True)
    col = ["simbolo", "giorno", "ora", "o", "c", "v"]
    pd.DataFrame(R, columns=col).to_parquet(P / "minuti_ripiego.parquet", index=False)
    pd.DataFrame(U, columns=col).to_parquet(P / "ultimi_ripiego.parquet", index=False)
    pd.DataFrame(A, columns=["simbolo", "giorno", "chiusura_asta"]).drop_duplicates(["simbolo", "giorno"]).to_parquet(P / "aste_ripiego.parquet", index=False)
    print("fatto", flush=True)


if __name__ == "__main__":
    main()
