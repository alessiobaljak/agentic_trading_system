"""Prova 241: Kelly dimezzato sulle regole B e C. Uso: python3 -m stock.ricerca.prova_241.prova [conta]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.prova_238 import motore as M

MINIMO = 20


def regola_b(close):
    m20 = close.rolling(20).mean()
    bassa = m20 - 2 * close.rolling(20).std(ddof=0)
    return M.stato((close < bassa) & (close > close.rolling(200).mean()), close > m20)


def regola_c(close):
    mn, mx = close.rolling(7).min(), close.rolling(7).max()
    return M.stato((close <= mn) & (close > close.rolling(200).mean()), close >= mx)


def quota(d, regola):
    """Quota decisa alla chiusura di ogni giorno (0 fuori). Rende (serie, registro degli ingressi)."""
    s = regola(d["Close"]).to_numpy()
    ops = M.operazioni(d, M.voluta_da(pd.Series(s, index=d.index)))
    chiuse = ops.dropna(subset=["netto"])
    uscite, netti = chiuse["uscita"].to_numpy(), chiuse["netto"].to_numpy()
    out, q, registro = np.zeros(len(s)), 0.0, []
    for i, t in enumerate(d.index):
        if s[i] and (i == 0 or not s[i - 1]):
            note = netti[uscite <= t.to_datetime64()]           # solo uscite già eseguite
            vinte, perse = note[note > 0], note[note <= 0]
            q, f = 0.0, np.nan
            if len(note) >= MINIMO and len(vinte) and len(perse):
                v, r = len(vinte) / len(note), vinte.mean() / abs(perse.mean())
                f = v - (1 - v) / r
                q = max(f, 0.0) / 2
            registro.append((t, len(note), f, q))
        out[i] = q if s[i] else 0.0
    return pd.Series(out, index=d.index), pd.DataFrame(registro, columns=["decisione", "operazioni_chiuse", "f", "quota"])


def versioni():
    spy = M.dati("SPY")
    qb, qc = quota(spy, regola_b)[0], quota(spy, regola_c)[0]
    par = {"mercato": "SPY", "kelly": 0.5, "minimo_operazioni": MINIMO}
    return [dict(nome="V1", titolo="regola B, quota f/2", d=spy, voluta=M.voluta_da(qb), base=0.0, parametri=dict(par, regola="B")),
            dict(nome="V2", titolo="regola C, quota f/2", d=spy, voluta=M.voluta_da(qc), base=0.0, parametri=dict(par, regola="C")),
            dict(nome="V3", titolo="SPY sempre + f/2 a debito (regola B)", d=spy, voluta=1 + M.voluta_da(qb), base=1.0, parametri=dict(par, regola="B", forma="100+f/2"))]


if __name__ == "__main__":
    spy = M.dati("SPY")
    if sys.argv[1:] == ["conta"]:
        for n, reg in (("B", regola_b), ("C", regola_c)):
            s = reg(spy["Close"])
            e = (s == 1) & (s.shift(1) != 1)
            print(n, "ingressi 16-24:", int(e.loc["2016":].sum()), "prima:", int(e.loc[:"2015"].sum()))
    else:
        righe = ["## Quota usata (solo informazione)", "| regola | media su tutti i giorni | media nei giorni dentro | ingressi 2016-2024 saltati | quota agli ingressi (minima - massima) |", "|---|---|---|---|---|"]
        for n, reg in (("B", regola_b), ("C", regola_c)):
            q, ing = quota(spy, reg)
            v = M.voluta_da(q).loc["2016":]
            i = ing[ing.decisione >= "2016-01-01"]
            i.to_csv(Path(__file__).parent / f"quote_{n}.csv", index=False)
            righe.append(f"| {n} | {100 * v.mean():.1f}% | {100 * v[v > 0].mean():.1f}% | {int((i.quota == 0).sum())} di {len(i)} | {100 * i.quota.min():.1f}% - {100 * i.quota.max():.1f}% |")
        M.valuta(241, Path(__file__).parent, versioni(), info_1993=False, extra="\n".join(righe),
                 note="La quota non supera la metà del conto: nella V1 la gran parte dei soldi resta ferma. Prova che la quota non guarda avanti: `test_quota.py`.")
