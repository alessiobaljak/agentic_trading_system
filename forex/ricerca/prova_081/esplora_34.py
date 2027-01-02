"""Prova 081, trentaquattresimo giro: quanto dura l'effetto della borsa americana sul dollaro nei giorni dopo, pezzo per pezzo, e se resta tolto il movimento del dollaro stesso;
e la stessa ricerca con la borsa di altri periodi."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_081 import ricette as rc, lab
from forex.ricerca.prova_081.base import istanti_new_york
from forex.ricerca.prova_081.lab import riga, tabella, G10, sh, prova
CAL = rc.CAL; p = rc.prezzi("L"); m, n = (x.to_numpy() for x in rc.posti()); norm = ~((m <= 2) | (n <= 5))
d = ar.altri_minuti("SPXUSD")["c"]; i = d.index.values.astype("datetime64[us]").astype("int64")
def foto(ist):
    q = ist.tz_convert("UTC").tz_localize(None).values.astype("datetime64[us]").astype("int64"); k = np.maximum(np.searchsorted(i, q) - 1, 0); return pd.Series(np.where((q - i[k] < 4 * 3.6e9) & (q > i[k]), np.log(d.to_numpy()[k]), np.nan), index=CAL)
ORE = {"ieri 16": foto((CAL - pd.offsets.BDay(1) + pd.Timedelta(hours=16)).tz_localize("America/New_York")), "oggi 9:25": foto((CAL + pd.Timedelta(hours=9, minutes=25)).tz_localize("America/New_York")), "ora": foto(istanti_new_york(CAL, "L"))}
s = ORE["ora"].ffill(); r = s.diff(); sd = r.ewm(halflife=40, min_periods=40).std(); y = lab.mercato("L")["avanti"][rc.EUROPA].mean(axis=1); dol = -p[G10].mean(axis=1).reindex(CAL).diff()
def reg(Y, X, ok):
    A = np.column_stack([np.ones(len(CAL))] + [x.to_numpy() for x in X.values()]); b = Y.to_numpy() * 1e4; ok = ok & np.isfinite(A).all(1) & np.isfinite(b); A, b = A[ok], b[ok]; c, *_ = np.linalg.lstsq(A, b, rcond=None); e = b - A @ c; V = np.linalg.inv(A.T @ A); S = V @ (A.T * e ** 2) @ A @ V; return {k: f"{c[j + 1]:.1f} ({c[j + 1] / S[j + 1, j + 1] ** .5:.1f})" for j, k in enumerate(X)}
tutti = np.ones(len(CAL), bool); c = lambda x: (x / sd).clip(-3, 3)
L = {f"{k} giorni fa": c(r.shift(k)) for k in range(6)}; print("rendimento del giorno dopo dell'Europa, punti base per una deviazione (t)")
for nome, ok in (("tutti", tutti), ("normali", norm), ("fino al 2018", norm & (CAL.year <= 2018)), ("dopo", norm & (CAL.year > 2018)), ("senza marzo 2020", norm & ~((CAL >= "2020-02-20") & (CAL <= "2020-04-15")))): print(nome, reg(y, {**L, "dollaro 1": c(dol * sd / dol.ewm(halflife=40, min_periods=40).std())}, ok))
P3 = {"mattina (9:25-ora)": c(ORE["ora"] - ORE["oggi 9:25"]), "notte (16-9:25)": c(ORE["oggi 9:25"] - ORE["ieri 16"]), "pomeriggio ieri (ora-16)": c(ORE["ieri 16"] - ORE["ora"].shift(1))}
for nome, ok in (("pezzi, tutti", tutti), ("pezzi, normali", norm), ("pezzi, senza marzo 2020", norm & ~((CAL >= "2020-02-20") & (CAL <= "2020-04-15")))): print(nome, reg(y, P3, ok))
print("foto mancanti per anno", ORE["ora"].isna().groupby(CAL.year).sum().to_dict())
def scan(r):
    s = r.cumsum(); sd = r.ewm(halflife=40, min_periods=40).std(); o = []
    for k in (1, 2, 3, 5):
        z = (s.diff(k) / sd / np.sqrt(k)).clip(-2, 2)
        for so in (0, 1.0):
            for g in (rc.EUROPA, G10): x = np.where(norm, z.where(z.abs() >= so, 0.0) / 2, 0.0); o.append(sh(prova(pd.DataFrame({v: x / len(g) for v in g}, index=CAL).fillna(0.0), "L")))
    return max(o), np.mean(o)
v = scan(r.fillna(0.0)); g = np.random.default_rng(81); M = np.array([scan(pd.Series(np.roll(r.fillna(0.0).to_numpy(), int(g.integers(30, len(CAL) - 30))), index=CAL)) for _ in range(200)]); print("vero: migliore", round(v[0], 2), "media", round(v[1], 2), "| borsa di altri periodi: migliore media", M[:, 0].mean().round(2), "95", np.quantile(M[:, 0], .95).round(2), "max", M[:, 0].max().round(2), "| media delle versioni 95", np.quantile(M[:, 1], .95).round(2), "max", M[:, 1].max().round(2))
