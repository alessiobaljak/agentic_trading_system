"""Le 41 coppie da sole (sezione 9): la coppia ab tiene (S_a - S_b)/2 volte il conto, stessa ora e stessa soglia."""
from __future__ import annotations
import json
import warnings
import numpy as np
import pandas as pd
from forex.ricerca import esame, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_085 import motore
from forex.ricerca.prova_085.calcola import PASSAGGI, QUI
from forex.ricerca.prova_085.segnali import IX, VAL, calendario, carica, segnali

ESCLUSE = ("TRY", "DKK", "HKD", "SGD")


def accordo(P):
    tutte = np.concatenate([P, -P.sum(2, keepdims=True)], axis=2)          # la quindicesima è il dollaro
    somma, lordo = tutte.sum(0), np.abs(tutte).sum(0)
    return np.where(lordo > 1e-12, somma / np.where(lordo > 1e-12, lordo, 1), 0.0)


def una(m, coppia, pr, x):
    """pr = motore.Prezzi della coppia dal 2016; x = obiettivo in quote del conto per ogni giorno dal 2016."""
    t0 = m.dal
    quota = coppia[3:]
    sb_dec = np.ones(len(x)) if quota == "USD" else m.s_dec[t0:, IX[quota]]
    sb_ora = np.ones(len(x)) if quota == "USD" else m.s[t0:, IX[quota]]
    sb_sera = np.ones(len(x)) if quota == "USD" else m.s_sera[t0:, IX[quota]]
    p_dec = np.where(pr.subito, pr.px, pr.prima)
    compra = pr.px * (1 + pr.diff) * (1 + pr.slip)
    vendi = pr.px * (1 - pr.slip)
    E, q, ultimo, netto, dopo = motore.START, 0.0, 0.0, np.zeros(len(x)), 0.0

    def ordine(dq, t):
        nonlocal q, ultimo, E
        E += q * (pr.px[t] - ultimo) * sb_ora[t]
        E -= dq * ((compra[t] if dq > 0 else vendi[t]) - pr.px[t]) * sb_ora[t]
        q += dq
        if abs(q) < 1e-7:
            q = 0.0
        ultimo = pr.px[t]

    for t in range(len(x)):
        ieri = E
        if dopo:
            ordine(dopo, t - 1)
            dopo = 0.0
        V = p_dec[t] * sb_dec[t]
        E_ora = E + q * (p_dec[t] - ultimo) * sb_dec[t]
        h, obiettivo = q * V / E_ora, x[t]
        if abs(obiettivo) < 1e-9:
            obiettivo = 0.0
        if abs(obiettivo - h) > 0.10 or (q != 0 and (obiettivo == 0 or obiettivo * h < 0)):
            nuovo = obiettivo * E_ora / V
            fai = nuovo != q
            if fai and not pr.subito[t]:
                if nuovo * q < 0:
                    nuovo = 0.0
                elif abs(nuovo) >= abs(q):
                    fai = False
                if fai and not pr.prima_di_domani[t]:
                    fai = False
                if fai and pr.dopo_sera[t]:
                    dopo, fai = nuovo - q, False
            if fai:
                ordine(nuovo - q, t)
        E += q * (pr.sera[t] - ultimo) * sb_sera[t]
        ultimo = pr.sera[t]
        if q != 0:
            E += pr.notte[1 if q > 0 else -1][t] * abs(q) * pr.sera[t] * sb_sera[t]
        netto[t] = E / ieri - 1
    return pd.Series(netto, m.gg[t0:])


def main():
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    d = carica()
    gg, P, I, S = segnali(d)
    m = motore.Mondo()
    acc = accordo(P)[m.dal:]
    ordine_val = VAL + ["USD"]
    lista = [c for c in TUTTE if c[:3] not in ESCLUSE and c[3:] not in ESCLUSE]
    assert len(lista) == 41, len(lista)
    serie = {}
    for c in lista:
        pr = motore.Prezzi(c, m.gg[m.dal:], range(2016, 2025))
        serie[c] = una(m, c, pr, (acc[:, ordine_val.index(c[:3])] - acc[:, ordine_val.index(c[3:])]) / 2)
    sh = [esame.sharpe(s.to_numpy()) for s in serie.values()]
    righe = []
    for c, s in serie.items():
        e = esame.esame(s, sh)
        righe.append({"coppia": c, "rendimento_annuo": e["rendimento_annuo"], "totale": float(np.prod(1 + s) - 1), "sharpe": e["sharpe"], "t_robusto": e["t_robusto"],
                      "probabilita_con_41": e["probabilita"], "discesa": e["discesa_max"], "anni_in_perdita": len(e["anni_in_perdita"]), "passa": e["passa"]})
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "coppie_da_sole.csv", index=False, float_format="%.5f")
    riass = {"in_guadagno": int((t["totale"] > 0).sum()), "passano": int(t["passa"].sum()), "migliore": t.loc[t["sharpe"].idxmax()].to_dict(), "peggiore": t.loc[t["sharpe"].idxmin()].to_dict(),
             "meno_anni_in_perdita": int(t["anni_in_perdita"].min()), "mediana_rendimento": float(t["rendimento_annuo"].median())}
    (PASSAGGI / "coppie.json").write_text(json.dumps(riass, indent=1, default=str))
    print(json.dumps(riass, default=str))


if __name__ == "__main__":
    main()
