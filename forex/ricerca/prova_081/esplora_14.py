"""Prova 081, quattordicesimo giro: un modello lineare che impara dai cambi ufficiali dal 1999 (solo passato, riallenato ogni anno), misure di solo prezzo fra valute; giudicato sul 2016-2020."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import lab, segnali as sg
from forex.ricerca.prova_081.lab import G10, EM, VAL, CAL, prezzi, riga, tabella, quote, sh, prova
d = ar.cambi_bce(); X = pd.DataFrame({v: np.log(d["USD"]) - (np.log(d[v]) if v != "EUR" else 0) for v in VAL})
def misure(L, col, rel=True):
    """Misure per valuta: ritorni passati a più finestre e distanza dalla media lunga, tolta la media del giorno, divise per la volatilità."""
    L = L[col]; v = L.diff().ewm(halflife=60, min_periods=60).std(); f = {}
    for k in (1, 5, 10, 21, 42, 63, 126, 252): f[f"r{k}"] = (L - L.shift(k)) / v / np.sqrt(k)
    for k in (30, 60, 130): f[f"m{k}"] = (L - L.rolling(k).mean()) / v / np.sqrt(k)
    for a in (1, 3, 5): f[f"v{a}"] = (L - L.rolling(256 * a, min_periods=250).mean()) / v / np.sqrt(256 * a)
    return {k: (x.sub(x.mean(axis=1), axis=0) if rel else x).clip(-4, 4) for k, x in f.items()}, v
def impara(col, avanti, lam, rel=True, finestra=None, nomi=None):
    F, v = misure(X, col, rel); nomi = nomi or list(F); y = (X[col].shift(-avanti) - X[col]) / v / np.sqrt(avanti); y = y.sub(y.mean(axis=1), axis=0) if rel else y; y = y.clip(-4, 4)
    G, _ = misure(prezzi(11), col, rel)
    # la storia dei prezzi a un minuto parte dal 2013: le misure lunghe del conto vengono dai cambi ufficiali del giorno prima
    Fi = {k: sg.ieri(F[k]) for k in nomi}; out = pd.DataFrame(0.0, index=sg.GG, columns=col); coef = {}
    for a in range(2016, ar.FINE.year + 1):
        fine = pd.Timestamp(f"{a}-01-01") - pd.Timedelta(days=int(avanti * 1.6) + 5); i = X.index[(X.index < fine) & (X.index >= (pd.Timestamp("2000-06-01") if not finestra else fine - pd.DateOffset(years=finestra)))]
        A = np.column_stack([F[k].loc[i].to_numpy().ravel() for k in nomi]); b = y.loc[i].to_numpy().ravel(); m = np.isfinite(A).all(1) & np.isfinite(b); A, b = A[m], b[m]
        w = np.linalg.solve(A.T @ A + lam * len(b) * np.eye(len(nomi)), A.T @ b); coef[a] = w; s = out.index.year == a; out[s] = sum(w[n] * Fi[k][s].fillna(0.0) for n, k in enumerate(nomi))
    return out, pd.DataFrame(coef, index=nomi)
if __name__ == "__main__":
    R = []; lung = ["r21", "r63", "r126", "r252", "m60", "m130", "v1", "v3", "v5"]
    for cn, c in (("g10", G10), ("g7", [x for x in G10 if x not in ("SEK", "NOK")]), ("tutte", VAL)):
        for av in (5, 21, 63):
            for lam in (.01, .3):
                for fin in (None, 8):
                    o, k = impara(c, av, lam, True, fin); R.append(riga(f"{cn} avanti{av} lam{lam} fin{fin}", quote(o, lisciato=3)))
                    if cn == "g10" and lam == .01 and fin is None: print(av); print(k.round(3).T.to_string())
        for av in (21, 63): o, k = impara(c, av, .1, True, None, lung); R.append(riga(f"{cn} lunghe avanti{av}", quote(o, lisciato=3)))
    print(tabella(R))
