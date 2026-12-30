"""Misura preliminare della prova 224: nessuna scelta, nessuna versione. Solo 2016-2024. Uscite in stock/insieme/misura/."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import pandas as pd

from stock.insieme import posizioni as P
from stock.ricerca.contanti import contanti_giornalieri

QUI = Path(__file__).resolve().parent
OUT = QUI / "misura"
DA = pd.Timestamp("2018-01-02")          # tutte e 13 presenti (la 176 parte nel 2018)


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    e = (1 + x).cumprod()
    return float((e / np.maximum.accumulate(np.maximum(e, 1.0)) - 1).min())


def main():
    OUT.mkdir(exist_ok=True)
    cal, ret, H = P.posizioni()
    S = P.serie()
    R = pd.DataFrame({k: s.reindex(cal) for k, s in S.items()}).loc[DA:].fillna(0.0)
    cal = R.index
    c = contanti_giornalieri(cal)
    spy = ret["SPY"].loc[cal]
    spy = (1 + spy["rn"]) * (1 + spy["ri"]) - 1
    # 1 parita' delle posizioni ricostruite
    par = []
    for k, (wn, wd) in H.items():
        g = P.lordo(wn.index, ret, wn, wd)
        g = g.reindex(cal)
        if k == "60":      # la serie salvata va da apertura ad apertura
            o = (1 + ret["SPY"]["ri"].shift(1)) * (1 + ret["SPY"]["rn"]) - 1
            g = (wn["SPY"] * o).reindex(cal)
        x = R[k]
        par.append({"strategia": k, "correlazione": float(np.corrcoef(g.fillna(0), x)[0, 1]), "annuo_lordo_ricostruito": annuo(g.fillna(0)), "annuo_salvato": annuo(x)})
    pd.DataFrame(par).to_csv(OUT / "parita.csv", index=False)
    # 2 ognuna da sola
    righe = []
    for k in R:
        x = R[k]; e = x - c
        righe.append({"strategia": k, "annuo": annuo(x), "discesa": discesa(x), "sharpe_oltre_contanti": float(e.mean() / e.std() * np.sqrt(252))})
    for nome, x in (("parti uguali", R.mean(axis=1)), ("SPY", spy)):
        e = x - c
        righe.append({"strategia": nome, "annuo": annuo(x), "discesa": discesa(x), "sharpe_oltre_contanti": float(e.mean() / e.std() * np.sqrt(252))})
    T = pd.DataFrame(righe); T.to_csv(OUT / "sole.csv", index=False)
    # 3 somiglianza e chi guadagna quando le altre perdono
    C = R.corr(); C.to_csv(OUT / "correlazione.csv")
    M = (1 + R).resample("ME").prod() - 1
    ms = (1 + spy).resample("ME").prod() - 1
    mc = (1 + c).resample("ME").prod() - 1
    brutti = ms <= ms.quantile(0.2)
    altri = []
    for k in R:
        resto = M.drop(columns=k).mean(axis=1)
        altri.append({"strategia": k, "media_mese_quando_le_altre_perdono": float((M[k] - mc)[resto < 0].mean()), "mesi": int((resto < 0).sum()),
                      "media_nel_quinto_peggiore_dei_mesi_SPY": float((M[k] - mc)[brutti].mean())})
    pd.DataFrame(altri).to_csv(OUT / "quando_le_altre_perdono.csv", index=False)
    # 4 un conto solo, a parti uguali: quanto si annulla e quanto capitale lavora (13 e 176: azioni di notte, lorda 1)
    K = list(H)
    nn = len(K) + 2
    out = {}
    for nome, i in (("notte", 0), ("giorno", 1)):
        netto = sum(H[k][i].loc[cal] for k in K) / nn
        somma = sum(H[k][i].loc[cal].abs() for k in K) / nn
        azioni = (2.0 / nn) if i == 0 else 0.0
        out[f"esposizione_media_{nome}_somma"] = float(somma.sum(axis=1).mean() + azioni)
        out[f"esposizione_media_{nome}_conto_solo"] = float(netto.abs().sum(axis=1).mean() + azioni)
        out[f"esposizione_massima_{nome}_conto_solo"] = float(netto.abs().sum(axis=1).max() + azioni)
        out[f"SPY_medio_{nome}"] = float(netto["SPY"].mean())
    # cambi: sequenza apertura(t), chiusura(t)
    seq = []
    for k in K:
        a = np.empty((2 * len(cal), len(P.STRUMENTI)))
        a[0::2], a[1::2] = H[k][0].loc[cal].to_numpy(), H[k][1].loc[cal].to_numpy()
        seq.append(a / nn)
    seq = np.stack(seq)
    sep = np.abs(np.diff(seq, axis=1)).sum(axis=(0, 1))
    uni = np.abs(np.diff(seq.sum(axis=0), axis=0)).sum(axis=0)
    anni = len(cal) / 252
    for j, s in enumerate(P.STRUMENTI):
        out[f"scambi_anno_{s}_separati"] = float(sep[j] / anni)
        out[f"scambi_anno_{s}_conto_solo"] = float(uni[j] / anni)
    out["scambi_anno_separati"] = float(sep.sum() / anni)
    out["scambi_anno_conto_solo"] = float(uni.sum() / anni)
    out["quante_con_SPY_in_media_su_9"] = float(sum((H[k][0].loc[cal, "SPY"] > 0).astype(int) for k in K).mean())
    pd.Series(out).to_csv(OUT / "conto_solo.csv")
    print(pd.DataFrame(par).round(2).to_string(index=False))
    print(T.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
