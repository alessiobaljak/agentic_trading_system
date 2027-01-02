"""Prova 081, trentanovesimo giro: la retta che impara da tutte le misure lente, più da vicino: freni, orizzonti, sole misure di prezzo o tutte, allenamento dal 2013 o dal 2015,
legame con le tre famiglie e media delle due. Sempre fuori dagli anni di allenamento."""
import numpy as np, pandas as pd, contextlib, io, sys
with contextlib.redirect_stdout(io.StringIO()):
    import forex.ricerca.prova_081.esplora_21 as e21
from forex.ricerca.prova_081 import lab, segnali as sg, ricette as rc
from forex.ricerca.prova_081.lab import G10, prezzi, quote, z, sh, prova
P = prezzi(11); V = lab.vol(); F = dict(e21.F)
for k in (1, 5, 10, 21, 42, 63, 126, 252): F[f"mom{k}"] = (P - P.shift(k)) / V
for k in (20, 60, 130, 260): F[f"media{k}"] = (P - P.rolling(k).mean()) / V
for a in (1, 3, 5): F[f"valore{a}"] = sg.valore(a)
for k in (5, 21, 63): F[f"borsa{k}"] = sg.borse() - sg.borse().shift(k); F[f"dueanni{k}"] = sg.due_anni() - sg.due_anni().shift(k); F[f"sorprese{k}"] = sg.indice_sorprese(k)
F["interessi"] = sg.interessi()
for m in ("gestori", "veloci", "piccoli"):
    for k in (13, 26, 52): F[f"{m}{k}"] = sg.fondi_giorno(m, lambda t: (t - t.rolling(k, min_periods=13).mean()) / t.rolling(k, min_periods=13).std())
X = {k: z(f[[x for x in G10 if x in f]]).clip(-3, 3).reindex(index=P.index, columns=G10) for k, f in F.items() if len([x for x in G10 if x in f]) >= 5}; NOMI = list(X); PREZZO = [k for k in NOMI if k.startswith(("mom", "media", "valore", "dal ", "momento", "vol", "camb vol", "asim", "massimo", "minimo", "beta dollaro"))]
def gira(av, par, nomi, da="2015-01-01", passo=6, inizio="2017-01-01"):
    I = P.index[P.index >= da]; A = np.nan_to_num(np.stack([X[k].loc[I].to_numpy() for k in nomi], axis=2)); y = (P[G10].shift(-av) - P[G10]) / V[G10] / np.sqrt(av / 260); y = y.sub(y.mean(axis=1), axis=0).clip(-4, 4).loc[I].to_numpy(); out = pd.DataFrame(0.0, index=I, columns=G10)
    for t0 in pd.date_range(inizio, "2020-12-01", freq=f"{passo}MS"):
        tr = I < t0 - pd.Timedelta(days=int(av * 1.5) + 4); te = (I >= t0) & (I < t0 + pd.DateOffset(months=passo)); a, b = A[tr].reshape(-1, len(nomi)), y[tr].ravel(); ok = np.isfinite(b); a, b = a[ok], b[ok]; w = np.linalg.solve(a.T @ a + par * len(b) * np.eye(len(nomi)), a.T @ b); out.loc[te] = (A[te].reshape(-1, len(nomi)) @ w).reshape(-1, len(G10))
    return out
if __name__ == "__main__":
    fam = rc.fra_valute(sum(rc.fra_valute(f) for f in (rc.fondi(), rc.ritorno(rc.prezzi(11).reindex(rc.GG).ffill()), rc.fiducia()))); xf = prova(quote(fam, lisciato=8))["2017":]; R = [{"nome": "tre famiglie", "netto": sh(xf)}]; ALTRE = [k for k in NOMI if k not in PREZZO]
    for nome, nm in (("tutte", NOMI), ("solo prezzo", PREZZO), ("altre", ALTRE)):
        for av in (10, 21, 42):
            for par in (.3, 1.0, 3.0):
                o = gira(av, par, nm); x = prova(quote(o.reindex(P.index), lisciato=8))["2017":]; e = z(o).clip(-2.5, 2.5).reindex(P.index).fillna(0.0) + fam.reindex(P.index).fillna(0.0); xe = prova(quote(e, lisciato=8))["2017":]; R.append({"nome": f"{nome} avanti{av} freno{par}", "netto": sh(x), **{str(a): x[str(a)].sum() * 100 for a in range(2017, 2021)}, "legame con famiglie": np.corrcoef(x, xf)[0, 1], "media con famiglie": sh(xe)})
    print(pd.DataFrame(R).set_index("nome").round(2).to_string())
