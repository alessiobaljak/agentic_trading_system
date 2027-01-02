"""Prova 376: i numeri con le spese di allora, nelle misure che usavano le prove d'origine, per il confronto che fa la sessione principale (io non posso aprire i loro varianti.csv).

    python3 -m stock.ricerca.prova_376.parita            # scrive parita.csv
    python3 -m stock.ricerca.prova_376.parita stop126    # la 126 con le spese vere e lo stop al prezzo d'origine (riga accanto in varianti.csv)

parita.csv: «sharpe_oltre» e «annuo_oltre» sono sul conto meno gli interessi (è la serie netta delle prove in giornata, che non contavano interessi);
«sharpe_conto» e «annuo_conto» sul conto intero. Le prove 1 e 17 hanno in più la serie come la misurava il codice d'origine.
"""
from stock.ricerca.prova_376 import comune as K
import sys

import numpy as np
import pandas as pd


def misure(x, cc):
    a, b = K.E.misure(x), K.E.misure(x - cc)
    return dict(giorni=len(x), sharpe_oltre=b["sharpe"], annuo_oltre=b["annuo_composto"], discesa_oltre=b["discesa_max"], sharpe_conto=a["sharpe"], annuo_conto=a["annuo_composto"], discesa_conto=a["discesa_max"])


def main():
    R = []
    for f in sorted(K.MIEI.glob("serie_*.csv.gz")):
        n = int(f.name[6:9]); d = pd.read_csv(f, index_col=0, parse_dates=True); col = [c for c in d if c.startswith("origine|")]
        if not col:                                                         # 164 e 19 larga: in serie ci sono solo le spese vere; i numeri d'origine stanno in varianti.csv
            continue
        for c in col:
            x = d[c].dropna(); R.append(dict(prova=n, versione=c[8:], misura="come le altre", **misure(x, K.contanti(x.index))))
    from stock.ricerca.prova_001 import prova as P1
    G = {s: P1.carica(s) for s in ("SPY", "QQQ")}; com = G["SPY"].index.intersection(G["QQQ"].index)
    for k, x in {"1 SPY": G["SPY"]["notte"], "2 QQQ": G["QQQ"]["notte"], "3 meta e meta": (G["SPY"]["notte"].reindex(com) + G["QQQ"]["notte"].reindex(com)) / 2}.items():
        x = x.dropna() - P1.COSTO; R.append(dict(prova=1, versione=k, misura=f"tutta la storia dal {x.index[0].date()}", **misure(x, 0 * x)))
    d = pd.read_csv(K.MIEI / "serie_017.csv.gz", index_col=0, parse_dates=True)
    for c in [c for c in d if c.startswith("origine|")]:
        x = d[c]; cc = K.contanti(x.index); x = x.where((x - cc).abs() > 1e-8, 0.0); R.append(dict(prova=17, versione=c[8:], misura="zero nei giorni senza riunione", **misure(x, 0 * x)))
    pd.DataFrame(R).round(5).to_csv(K.QUI / "parita.csv", index=False); print(len(R), "righe in parita.csv")


def stop126():
    from stock.ricerca.prova_376 import p126 as N
    P = N.P; cal, A = P.carica(); G = P.giornalieri(cal); valido = P.valido_giorni(cal); ind = pd.DatetimeIndex(cal); cc = K.contanti(cal); S = {}
    for v, cfg in P.CONFIG.items():
        F = cfg["fondo"]; O, H, L, C = (A[F][k] for k in ("Open", "High", "Low", "Close")); d, dist = N.segnali(cfg, A, G, valido); l = K.lato(F, "vere"); s = np.full(len(d), l)
        ok, e, x, er, xr, ferm = P.simula(O, H, L, C, d, cfg["barra"], dist, s, s, "media", cfg["stop"]); x = xr * (1 - d * (l + np.where(ferm, K.SCIVOLO_STOP, 0.0)))
        sh = np.where(ok, np.floor(10000 / np.where(ok, e, 1.0)), 0.0); vend = np.where(ok, np.where(d > 0, x, e), 1.0)
        pnl = np.where(ok, sh * d * (x - e) - sh * vend * K.tassa(vend, "vere"), 0.0); lordo = np.where(ok, sh * d * (xr - er), 0.0)
        S[v] = dict(conto=pd.Series(pnl / 10000, index=ind) + cc, op=int((ok & (sh > 0)).sum()), spese=float((lordo - pnl).sum() / 10000))
    R = K.giudica_tutte(126, {"vere": S}, K.spy_totale(), fissata="V4", fondi={v: c["fondo"] for v, c in P.CONFIG.items()}, n=6, lettura="stop al prezzo esatto", note="accanto: prezzo dello stop d'origine, spese vere")
    K.stampa(R, "V4")


if __name__ == "__main__":
    stop126() if sys.argv[1:] == ["stop126"] else main()
