"""Misura descrittiva (7 dicembre 2026, richiesta del proprietario): i giorni di G1 e le settimane di F5 in perdita, scomposti.

Stesse serie della ricerca a 200% senza stop (come research/programma7/capitale_finale.py, parita' controllata), dal 4 gennaio 2021
al 29 novembre 2026. Per ogni periodo: prezzo e funding del lato comprato e venduto, spese, mercato (Bitcoin e media delle 100 monete),
moneta peggiore di ogni lato. Non e' una variante: non cambia nessuna regola.

Uso (dalla radice del repo):  python3 -m research.programma7.misure_g1.perdite_g1_f5
Scrive: perdite_periodi_G1.csv, perdite_periodi_F5.csv (accanto allo script).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS_CF = QUI.parent / "risultati_capitale_finale"


def scomponi(W, R, F, costo, spese_lim, simboli, U, dati, btc):
    """W,R,F: righe = periodi. Ritorna DataFrame con la scomposizione."""
    R0 = np.nan_to_num(R)
    Fz = np.nan_to_num(F)
    n, S = W.shape
    nomi = np.array(simboli)
    deriva = np.zeros(S)
    righe = []
    for k in range(n):
        x = W[k]
        d = np.abs(x - deriva)
        pr = x * R0[k]
        fu = -x * Fz[k]            # contributo al netto (venduto con funding positivo incassa)
        sp_m = d * costo
        L, Sh = x > 0, x < 0
        netto_m = pr.sum() + fu.sum() - sp_m.sum()
        deriva = x * (1 + R0[k]) / (1 + (pr.sum() - sp_m.sum() - (-fu.sum()) )) if False else deriva
        # deriva come te.conto (con il netto a mercato)
        nm = pr.sum() - sp_m.sum() - Fz[k] @ x
        deriva = x * (1 + R0[k]) / (1 + nm) if 1 + nm > 0 else np.zeros(S)
        tot_m = sp_m.sum()
        sc_f = spese_lim[k] / tot_m if tot_m > 0 else 0.0
        sp = sp_m * sc_f
        tot = pr + fu - sp
        u = U[k]
        mercato = float(np.mean(R0[k][u])) if u.any() else np.nan
        r = {"data": dati[k], "netto": float(tot.sum()),
             "prezzo_comprato": float(pr[L].sum()), "prezzo_venduto": float(pr[Sh].sum()),
             "funding_comprato": float(fu[L].sum()), "funding_venduto": float(fu[Sh].sum()),
             "spese": float(sp.sum()), "spese_comprato": float(sp[L].sum()), "spese_venduto": float(sp[Sh].sum()),
             "btc": float(R0[k][btc]), "mercato_100": mercato, "monete": int((x != 0).sum()),
             "peso_max_venduta": float(-x[Sh].min()) if Sh.any() else 0.0, "peso_max_comprata": float(x[L].max()) if L.any() else 0.0}
        for lato, mask in (("venduta", Sh), ("comprata", L)):
            if mask.any():
                idx = np.flatnonzero(mask)
                j = idx[np.argmin(pr[idx])]
                r.update({f"peggiore_{lato}": nomi[j], f"peggiore_{lato}_peso": float(abs(x[j])), f"peggiore_{lato}_rend": float(R0[k][j]),
                          f"peggiore_{lato}_prezzo": float(pr[j]), f"peggiore_{lato}_totale": float(tot[j])})
            else:
                r.update({f"peggiore_{lato}": "", f"peggiore_{lato}_peso": 0.0, f"peggiore_{lato}_rend": 0.0, f"peggiore_{lato}_prezzo": 0.0, f"peggiore_{lato}_totale": 0.0})
        # le 3 monete che pesano di piu' (totale piu' negativo)
        o = np.argsort(tot)[:3]
        r["peggiori_3"] = ";".join(f"{nomi[j]}({'V' if x[j] < 0 else 'C'}{abs(x[j]) * 100:.0f}%,{R0[k][j] * 100:+.0f}%,{tot[j] * 100:+.2f})" for j in o if tot[j] < 0)
        righe.append(r)
    return pd.DataFrame(righe)


def main() -> int:
    from research.programma6 import cinquantaseiesima as cs, esecuzione as es, ottava as ot, seconda as sc, sesta as se
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import centosettantaquattresima as f5, prima as pr
    ctx = f5.contesto()
    pan, ps = ctx["pan"], ctx["ps"]
    simboli = pan["simboli"]
    assert list(simboli) == list(ps["simboli"])
    btc = list(simboli).index("BTCUSDT")
    costo = ctx["costo"]
    ore = ctx["ore"]
    lun_all = ps["lunedi"]
    fine = int(lun_all[-1]) + 7
    # ---- G1 giornaliero
    giorni = np.arange(se.INIZIO, fine, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, lun_all, ps["U"])
    sig = ot.sigma_30(pan, idx)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    sp, *_ = cs.spese_a_limite(W, R, giorni, simboli, costo, ore_di=ore)
    dati = [sc.data(int(g)) for g in giorni]
    g1 = scomponi(W, R, F, costo, np.asarray(sp), simboli, Ud, dati, btc)
    cap = pd.read_csv(RIS_CF / "giorni_G1_G1.csv.gz")
    c = cap["capitale_inizio_giorno_senza_stop"].to_numpy()
    nref = c[1:] / c[:-1] - 1
    n = min(len(nref), len(g1))
    print("parita G1: max |netto - riferimento| =", float(np.abs(g1["netto"].to_numpy()[:n] - nref[:n]).max()), "giorni", len(g1))
    g1.to_csv(QUI / "perdite_periodi_G1.csv", index=False)
    # ---- F5 settimanale
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    lg = lun_all[righe]
    d = f5.conta(ctx, 1.0, nrow).iloc[righe[0]:nrow]
    Wf = ctx["W5"][righe[0]:nrow]
    # per i pesi a deriva la serie deve partire dalla riga 0 (come te.conto), quindi scomposizione dal principio
    Wall = ctx["W5"][:nrow]
    sp_all = f5.conta(ctx, 1.0, nrow)["spese"].to_numpy()
    datif = [sc.data(int(x)) for x in lun_all[:nrow]]
    f = scomponi(Wall, ctx["R"][:nrow], ctx["F"][:nrow], costo, sp_all, simboli, ps["U"][:nrow], datif, btc)
    f = f.iloc[righe[0]:].reset_index(drop=True)
    ref = pd.read_csv(RIS_CF / "settimane_F5_F5_senza_stop.csv.gz")["netto"].to_numpy()
    n = min(len(ref), len(f))
    print("parita F5: max |netto - riferimento| =", float(np.abs(f["netto"].to_numpy()[:n] - ref[:n]).max()), "settimane", len(f))
    f.to_csv(QUI / "perdite_periodi_F5.csv", index=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
