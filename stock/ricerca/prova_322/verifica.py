"""Prova 322: controllo del segno e della grandezza fatto senza il motore (nessuna versione nuova: i 20 piu' alti meno i 20 piu' bassi, apertura su apertura, senza spese)."""
import numpy as np, pandas as pd
from stock.ricerca.prova_322 import motore as M

m = M.Mercato(); P, _, _ = m.aste()
with np.errstate(invalid="ignore", divide="ignore"):
    A = P * m.O / m.RO                      # aste dove scaricate, altrimenti barre
S = m.segnali(m.fine_sett, 5, m.W)
g = sorted(S); R = []
for s, n in zip(g[:-1], g[1:]):
    U = m.universo[s]; U = U[np.isfinite(S[s][U]) & (m.RC[s][U] <= 450)]
    o = U[np.argsort(S[s][U], kind="stable")]
    r = A[n + 1] / A[s + 1] - 1
    lungo, corto, tutti = r[o[-20:]], r[o[:20]], r[U]
    own = m.C[s] / m.C[s - 5] - 1
    R.append(dict(data=m.K[s], lungo=np.nanmean(lungo), corto=np.nanmean(corto), universo=np.nanmean(tutti), estremo=np.nanmax(np.abs(np.r_[lungo, corto])),
                  ic=pd.Series(S[s][U]).corr(pd.Series(r[U]), method="spearman"), ic_proprio=pd.Series(S[s][U]).corr(pd.Series(own[U]), method="spearman")))
d = pd.DataFrame(R).set_index("data")
d["diff"] = d.lungo - d.corto
print("settimane", len(d), "media settimanale: lungo", round(d.lungo.mean() * 1e4, 1), "corto", round(d.corto.mean() * 1e4, 1), "universo", round(d.universo.mean() * 1e4, 1), "(punti base)")
print("lungo meno corto, annuo per 0,9", round(float(d["diff"].mean() * 52 * 0.9), 4), "t semplice", round(float(d["diff"].mean() / d["diff"].std() * len(d) ** 0.5), 2), "mediana settimana (pb)", round(d["diff"].median() * 1e4, 1))
print("senza le 5 settimane peggiori", round(float(d["diff"].sort_values().iloc[5:].mean() * 52 * 0.9), 4), "mossa singola piu' grande", round(float(d.estremo.max()), 2))
print("correlazione media segnale-rendimento dopo", round(float(d.ic.mean()), 4), "| segnale-rendimento proprio delle 5 sedute", round(float(d.ic_proprio.mean()), 3))
