"""Prova 274: le aste d'apertura dei giorni di ribilancio, solo per i titoli che servono. Uso: python3 -m stock.ricerca.prova_274.aste_scarica"""
import numpy as np, pandas as pd
from stock.ricerca.prova_272 import completa as K
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_274 import membri as M, pannello as P


def giorni_di_ribilancio(p):
    FM = M.fine_mese(p)
    giorni = np.sort(p.g.unique())
    return {m: pd.Timestamp(giorni[giorni > np.datetime64(FM[m])][0]) for m in pd.period_range(M.PRIMO, M.ULTIMO, freq="M")}


def main():
    p, _ = P.pannello()
    G = giorni_di_ribilancio(p)
    T = pd.concat([pd.read_parquet(P.C / f"{n}.parquet", columns=["mese", "col", "sim"]) for n in ("membri_V1", "membri_V2", "rimescolabili")])
    T["mese"] = pd.PeriodIndex(T.mese, freq="M")
    per = {m: dict(zip(x.col, x.sim)) for m, x in T.groupby("mese")}
    f = P.C / "aste.parquet"
    R = pd.read_parquet(f).values.tolist() if f.exists() else []
    fatti = {r[0] for r in R}
    for i, (m, g) in enumerate(sorted(G.items())):
        giorno = f"{g:%Y-%m-%d}"
        if giorno in fatti:
            continue
        S = sorted(set(per.get(m, {}).values()) | set(per.get(m - 1, {}).values()))
        for j in range(0, len(S), 200):
            tok = None
            while True:
                q = dict(symbols=",".join(S[j:j + 200]), start=giorno, end=giorno + "T23:59:00Z", limit=10000, feed="sip")
                if tok:
                    q["page_token"] = tok
                a = K.chiedi("auctions", q)
                for s, L in (a.get("auctions") or {}).items():
                    for x in L:
                        if x["d"] == giorno:
                            ap = scegli(x.get("o"))[0]
                            if ap:
                                R.append([giorno, s, ap])
                tok = a.get("next_page_token")
                if not tok:
                    break
        pd.DataFrame(R, columns=["g", "sim", "ap"]).to_parquet(f)
        if i % 12 == 0:
            print(giorno, len(S), len(R), flush=True)
    print("FINITO", len(R))


if __name__ == "__main__":
    main()
