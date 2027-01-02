"""Riconto della prova 19 (la fabbrica) sui soli fondi SPY, QQQ, IWM: pannello, segnali e griglia dal codice d'origine; cambiano costi e prezzo dello stop.

    python3 -m stock.ricerca.prova_376.p019
"""
from stock.ricerca.prova_376 import comune as K
import numpy as np
import pandas as pd

from stock.ricerca.prova_019 import motore as MT, segnali as SG
from stock.ricerca.prova_019.griglia import griglia
from stock.ricerca.prova_019.pannello import FILE, Pannello

MIO = K.MIEI / "p19_fondi.npz"


def pannello():
    """Solo le righe dei tre fondi del pannello d'origine, lette una matrice alla volta."""
    if not MIO.exists():
        z = np.load(FILE, allow_pickle=False); f = z["fondo"]; out = {}
        for k in z.files:
            a = z[k]; out[k] = a[f] if a.ndim and len(a) == len(f) and k not in ("simboli", "date") else a
            del a
        np.savez(MIO, **out)
    return Pannello(np.load(MIO, allow_pickle=False))


def esegui(P, pc, limite, dopo=True):
    """motore.operazioni() d'origine; con dopo=True chi esce per stop esce all'apertura del minuto dopo. Rende entrata, uscita, tipo, minuto d'uscita."""
    r, e, d = pc["r"], pc["e"], pc["lato"]; m = len(r)
    op = MT.operazioni(P, r, e, d, x=pc["x"], stop=pc["stop"], target=pc["target"], target_add=pc["target_add"], limite=limite)
    if m == 0: return op, None
    p_in = (P.C[r, e - 1] if limite else P.O[r, e]).astype(float); p_out = p_in * op["p_out_rel"]; ferm = op["c_out"] == MT.C_STOP
    fine = np.full(m, 389) if pc["x"] is None else np.minimum(np.asarray(pc["x"]), 389); kout = fine.copy()
    if ferm.any():
        # il minuto dello stop: il primo della finestra in cui il prezzo lo tocca (stessa finestra del codice d'origine)
        s0 = np.full(m, 0)
        if limite:
            lim = p_in; f = np.full(m, -1)
            for k in (2, 1, 0):
                b = e + k; f = np.where(np.where(d > 0, P.L[r, b] < lim, P.H[r, b] > lim), b, f)
            s0 = f + 1
        else: s0 = e
        fc = np.where(fine >= 389, 388, fine - 1); st = np.asarray(pc["stop"], float)[:, None]
        win = (MT.AR[None, :] >= s0[:, None]) & (MT.AR[None, :] <= fc[:, None]); tocca = np.where((d > 0)[:, None], P.L[r] <= st, P.H[r] >= st) & win
        bs = tocca.argmax(1); kout = np.where(ferm, bs + 1, kout)
        if dopo:
            nuovo = np.where(bs >= 388, P.C[r, 388], P.O[r, np.minimum(bs + 1, 389)]).astype(float); p_out = np.where(ferm, nuovo, p_out)
    return op, dict(p_in=p_in, p_out=p_out, ferm=ferm, kout=kout)


def conto(P, pc, limite, liv, idx, cc, col, op, q):
    if liv == "origine" or q is None:
        x = MT.serie(P, op, pc["peso"]); w = np.broadcast_to(np.asarray(pc["peso"], float), op["lordo"].shape); sp = float((w * (op["spese"] + op["tassa"])).sum())
    else:
        r, d = pc["r"], pc["lato"]; l = col[liv][r]; rap = q["p_out"] / q["p_in"]
        ein = np.where(op["e"] <= 4, 2 * l, l) if not limite else np.full(len(r), 0.0 if liv == "zero" else MT.C_LIMITE)
        eout = np.where(q["kout"] <= 4, 2 * l, l) + np.where(q["ferm"], K.scivolo(liv), 0.0)
        vend = np.where(d > 0, q["p_out"], q["p_in"]); c = ein + eout * rap + K.tassa(vend, liv) * np.where(d > 0, rap, 1.0)
        w = np.broadcast_to(np.asarray(pc["peso"], float), rap.shape) * op["eseguita"]
        x = np.bincount(P.day[r], weights=w * (d * (rap - 1) - c), minlength=P.nd); sp = float((w * c).sum())
    return dict(conto=pd.Series(x[idx], index=P.date[idx]) + cc, op=int(op["eseguita"].sum()), spese=sp)


def main():
    P = pannello(); idx = np.flatnonzero(P.Nu > 0); cc = K.contanti(P.date[idx])
    col = {liv: np.array([K.lato(s, liv) for s in P.nome]) for liv in K.LIVELLI}
    g = [v for v in griglia() if v.get("forma") != "classifica" and v["famiglia"] != "ricerca automatica"]
    print("righe", P.n, "giorni", len(idx), "strumenti", sorted(set(P.nome)), "versioni titolo per titolo", len(g), {f: round(K.lato(f, "vere") * 100, 4) for f in ("SPY", "QQQ", "IWM")})
    S = {liv: {} for liv in K.LIVELLI + ("origine",)}; piani = {}; diff = 0.0; PO = {}
    for v in g:
        b = SG.nome_base(v["nome"]); lim = v["esecuzione"] == "limite"
        if b not in piani: piani[b] = SG.piano(P, v)
        pc = piani[b]; op, q = esegui(P, pc, lim); _, q0 = esegui(P, pc, lim, dopo=False)
        if q0 is not None:                                                          # la mia scomposizione ridà il lordo del codice d'origine
            diff = max(diff, float(np.abs(np.where(op["eseguita"], pc["lato"] * (q0["p_out"] / q0["p_in"] - 1) - op["lordo"], 0)).max()))
        for liv in S: S[liv][v["nome"]] = conto(P, pc, lim, liv, idx, cc, col, op, q)
        PO[v["nome"]] = conto(P, pc, lim, "vere", idx, cc, col, op, q0)
    print("differenza massima fra il mio lordo e quello d'origine:", f"{diff:.1e}"); assert diff < 1e-9
    prima = {}
    for k, s in S["vere"].items():
        y = s["conto"] - cc; prima[k] = K.E.sharpe(y[y.index.year <= 2020]) if s["op"] else -9.0
    strette = [v["nome"] for v in g if v.get("forma") == "fondi_sempre_dentro"]; spy = K.spy_totale(); fondi = {k: "SPY QQQ IWM" for k in S["vere"]}
    fa = max(strette, key=prima.get); fb = max(prima, key=prima.get)
    print("2016-2020 stretta:", fa, round(prima[fa], 2), "| larga:", fb, round(prima[fb], 2))
    R1 = K.giudica_tutte(19, {liv: {k: S[liv][k] for k in strette} for liv in S}, spy, fissata=fa, fondi=fondi, n=3, lettura="stretta", note="le 3 versioni fatte solo sui fondi; fissata = migliore del 2016-2020")
    K.stampa(R1, fa, 3)
    R2 = K.giudica_tutte(19, S, spy, fissata=fb, fondi=fondi, n=len(g), lettura="larga", note="la parte sui fondi delle versioni titolo per titolo; fissata = migliore del 2016-2020")
    K.stampa(R2, fb, 8)
    K.giudica_tutte(19, {"vere": PO}, spy, fissata=fb, fondi=fondi, n=len(g), lettura="larga stop al prezzo esatto", note="accanto: prezzo dello stop d'origine, spese vere")


if __name__ == "__main__":
    main()
