"""Controllo 15.4, da dove viene la differenza: lo stesso conto con meno guide. Nessun guadagno."""
import numpy as np
import pandas as pd

from forex.ricerca.prova_089 import comune as C, comune_prova as P, motore as M, segnali as S
from forex.ricerca.prova_089.controlli import QUINDICI

serie = S.serie_della_prova()
g = C.giorni_di_scambio()
T = C.griglia(g)[:, :43]
sel = np.nonzero((g >= "2018-01-01") & (g <= "2020-12-31"))[0]
I10 = T[sel, 0][:, None] + 10 * np.arange(127)[None, :]
spente = P.spente()
segno = [1.0 if C.PAIA[v].endswith("USD") else -1.0 for v in C.VALUTE]


def mosse(I, giorni):
    val = np.stack([segno[j] * (np.log(C.prezzo(serie[C.PAIA[v]], I)) - np.log(C.prezzo(serie[C.PAIA[v]], I - 10)))
                    for j, v in enumerate(C.VALUTE[:12])], -1)
    gu = np.zeros(I.shape + (8,))
    for i, s in enumerate(C.GUIDE):
        gu[..., i] = np.nan_to_num(np.log(C.prezzo(serie[s], I)) - np.log(C.prezzo(serie[s], I - 10)))
        gu[np.isin(giorni.year, spente.get(s, [])), :, i] = 0.0
    return val, gu


def nove(val, gu, j):
    sette = [i for i in range(7) if i != j]
    ok = np.isfinite(val[..., sette])
    com = np.nan_to_num(val[..., sette]).sum(-1) / np.maximum(ok.sum(-1), 1)
    return np.concatenate([gu, com[..., None]], -1)


val, gu = mosse(T, g)
val10, gu10 = mosse(I10, g[sel])
minuto = (18 * 60 + 10 + 10 * np.arange(127)) % 1440
giorno = (minuto >= 180) & (minuto <= 940)
out = []
for nome, colonne in (("nove guide", list(range(9))), ("borsa americana, petrolio, oro", [0, 6, 7]), ("otto senza dollaro comune", list(range(8)))):
    chiesto = np.zeros(I10.shape + (C.DOLLARO + 1,))
    for j in range(12):
        X = nove(val, gu, j)[..., colonne]
        y = val[..., j]
        ok = np.isfinite(y)
        Xo = np.where(ok[..., None], X, 0.0)
        A = S.passato(np.einsum("dki,dkj->dij", Xo, Xo), 120)[sel]
        b = S.passato(np.einsum("dki,dk->di", Xo, np.nan_to_num(y)), 120)[sel]
        n = len(colonne)
        pen = 0.01 * np.trace(A, axis1=1, axis2=2) / n
        beta = np.linalg.solve(A + pen[:, None, None] * np.eye(n), b[:, :, None])[:, :, 0]
        chiesto[..., j] = np.einsum("dki,di->dk", nove(val10, gu10, j)[..., colonne], beta)
    tot = np.zeros(2)
    for p in QUINDICI:
        a, b_ = M.lati(p)
        s = M.spesa_stimata(p)
        costo = np.where(giorno, s[0], s[1])[None, :]
        zero = np.zeros(I10.shape)
        ma = val10[..., a] if a < 12 else zero
        mb = val10[..., b_] if b_ < 12 else zero
        D = chiesto[..., a] - chiesto[..., b_]
        occ = np.isfinite(ma - mb) & (np.abs(D) >= 4 * costo) & (np.sign(D) * np.nan_to_num(D - (ma - mb)) >= 1.5 * costo)
        tot += [occ.sum() / 3, occ[:, ::3].sum() / 3]
    out.append({"guide": nome, "l_anno_ogni_10_minuti": round(tot[0]), "l_anno_agli_istanti": round(tot[1])})
t = pd.DataFrame(out)
t.to_csv(C.QUI / "diagnosi_occasioni.csv", index=False)
print(t.to_string(index=False))
