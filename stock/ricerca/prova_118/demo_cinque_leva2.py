"""Prova 118, SOLO RIPORTATO (21/12/2026, sessione principale, per il secondo demo a leva 2): le cinque strategie del secondo demo (20, 50, 56,
88, 96; senza la 13 e la 116) tenute come le tiene il demo (`stock/demo2/esegui.py`): parti fisse uguali mai ribilanciate, ognuna a leva L ogni
giorno, debito del gruppo (esposizione delle parti oltre il loro valore sommato) al 6,75%/360 diviso fra le parti dentro, anche sulla 88.
Accanto, la lettura della prova (parti uguali ribilanciate ogni mese, P.base2 + P.percorso «A»). Non entra nell'esame; il 2025-2026 non e' pulito.
Stesse serie e stessa contabilita' di prova.py e riportato.py; non apre dati nuovi. Scrive solo risultati/demo_cinque_leva2.csv.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_118.demo_cinque_leva2"""
import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g1
from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_118 import prova as P
from stock.ricerca.prova_118 import riportato as RP

ESCLUSE = (13, 116)
NOMI = [k for k in P.PARTI if k not in ESCLUSE]


def come_il_demo(conto, lunga, lorda, cassa, inside, L, idx):
    gc = np.r_[1, np.diff(idx.values).astype("timedelta64[D]").astype(int)].astype(float)
    V = np.ones(len(NOMI)); tot = [V.sum()]
    M = {k: [D[k].reindex(idx).fillna(0.0).to_numpy(float) for D in (conto, cassa, lunga, lorda, inside)] for k in NOMI}
    for t in range(len(idx)):
        esp = sum(L * M[k][2][t] * V[i] for i, k in enumerate(NOMI))
        debito = max(0.0, esp - V.sum())
        nuovo = np.array([V[i] * (1 + L * (M[k][0][t] + M[k][4][t] - M[k][1][t]) + M[k][1][t]) for i, k in enumerate(NOMI)])
        q = debito * P.DEBITO * gc[t]
        dentro = np.array([max(0.0, L * M[k][2][t] - 1) * V[i] for i, k in enumerate(NOMI)])
        if q > 0 and dentro.sum() > 0:
            nuovo -= q * dentro / dentro.sum()
        V = nuovo; tot.append(V.sum())
    tot = np.array(tot)
    return pd.Series(tot[1:] / tot[:-1] - 1, index=idx)


def dati_2025_2026():
    S = {}
    for n, (f, col) in RP.F.items():
        s = pd.read_csv(P.R / f, index_col=0, parse_dates=True)[col]
        S[n] = s[(s.index >= RP.INI) & (s.index <= RP.FIN)].dropna()
    cal = pd.DatetimeIndex(sorted(set().union(*[set(s.index) for s in S.values()])))
    c = g1.contanti(cal)
    spy = pd.read_csv(DATI / "p40c_yahoo_SPY.csv", index_col=0, parse_dates=True)["AdjClose"].astype(float).pct_change().reindex(cal)
    q116 = pd.read_csv(P.R / RP.F[116][0], index_col=0, parse_dates=True)["quota"].reindex(cal).fillna(0.0)
    co, lu_, lo_, ca_, in_ = {}, {}, {}, {}, {}
    zero = pd.Series(0.0, index=cal)
    for n in RP.F:                                  # stessa contabilita' di riportato.py
        s = S[n].reindex(cal); pres = s.notna(); r = s.fillna(0.0); ins = zero
        if n == 13:
            r = (r + c).where(pres, 0.0); lu = zero; lo = pres.astype(float); ca = c.where(pres, 0.0)
        elif n == 88:
            r = (r + c).where(pres, 0.0); lo = (S[88].reindex(cal).fillna(0.0).abs() > 1e-12).astype(float); lu = zero; ca = c.where(pres, 0.0)
        elif n == 96:
            q = (~((r - c).abs() < 1e-9)).astype(float); lu = q; lo = q; ca = c * (1 - q)
        elif n == 116:
            lu = q116; lo = q116; ca = c * (1 - q116).clip(lower=0); ins = (q116 - 1).clip(lower=0) * P.PRESTITO_116
        else:
            q = (r != 0).astype(float); lu = q; lo = q; ca = zero
        co[n], lu_[n], lo_[n], ca_[n], in_[n] = r, lu, lo, ca, ins
    return S, cal, c, spy, co, lu_, lo_, ca_, in_


def main():
    righe = []

    def riga(periodo, nome, x, c, spy):
        v = P.valuta(x, c, spy); a = v["per_anno_conto"]
        righe.append({"periodo": periodo, "riga": nome, "giorni": v["giorni"], "annuo_sul_conto": round(v["annuo_conto"], 4),
                      "discesa": round(v["discesa_max"], 4), "sharpe_oltre_contanti": round(v["sharpe"], 3), "t_robusto": round(v["t_robusto"], 2),
                      "prob_contro_spy": round(v["prob_spy"], 3), "anni_non_positivi": " ".join(str(y) for y, r in a.items() if r <= 0),
                      **{f"anno_{y}": round(r, 4) for y, r in a.items()}})
    for periodo in ("2016-2024", "2025-2026"):
        if periodo == "2016-2024":
            P.INIZIO_BASE = pd.Timestamp("2016-11-28")
            S, cal, c, spy, conto, lunga, lorda, cassa, inside = P.carica()
        else:
            S, cal, c, spy, conto, lunga, lorda, cassa, inside = dati_2025_2026()
            P.INIZIO_BASE = RP.INI
        B = P.base2(cal, c, conto, lunga, lorda, cassa, inside, S, escludi=ESCLUSE)
        idx = B["idx"]
        sp = spy.reindex(idx).dropna(); m = P.conto_misure(sp)
        righe.append({"periodo": periodo, "riga": "SPY stessi giorni", "giorni": len(sp), "annuo_sul_conto": round(m["annuo_conto"], 4),
                      "discesa": round(m["discesa_max"], 4)})
        riga(periodo, "prova: parti uguali ribilanciate ogni mese, leva 1", B["rb"], c, spy)
        df, _, _ = P.percorso(B, "A"); riga(periodo, "prova: parti uguali ribilanciate ogni mese, leva 2 (88 senza debito)", df["x"], c, spy)
        lunga = dict(lunga); lunga[88] = lorda[88].copy()           # come il demo: anche la 88 entra nel debito al 6,75%
        riga(periodo, "come il demo: parti fisse, leva 1", come_il_demo(conto, lunga, lorda, cassa, inside, 1.0, idx), c, spy)
        riga(periodo, "come il demo: parti fisse, leva 2, debito del gruppo", come_il_demo(conto, lunga, lorda, cassa, inside, 2.0, idx), c, spy)
    out = pd.DataFrame(righe); out.to_csv(P.RIS / "demo_cinque_leva2.csv", index=False)
    print(out[["periodo", "riga", "annuo_sul_conto", "discesa", "prob_contro_spy", "anni_non_positivi"]].to_string(index=False))


if __name__ == "__main__":
    main()
