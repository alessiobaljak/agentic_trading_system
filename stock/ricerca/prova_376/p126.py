"""Riconto della prova 126 (rottura dei primi 5 minuti su QQQ, SPY, TQQQ): dati, segnali e configurazioni dal codice d'origine; cambiano costi e prezzo dello stop.

    python3 -m stock.ricerca.prova_376.p126
"""
from stock.ricerca.prova_376 import comune as K
import numpy as np
import pandas as pd

from stock.ricerca.prova_126 import prova as P


def scarti_di_allora(A, cal, valido):
    """La tabella costi_minuto.csv rifatta con la formula di parte_a (mediana di metà ampiezza del minuto, minimo 0,02%)."""
    anno = np.array([g.year for g in cal]); T = {}
    for F in P.FONDI:
        for nome, s in (("entrata_9:35", 5), ("uscita_15:55", P.ULT)):
            amp = (A[F]["High"][:, s] - A[F]["Low"][:, s]) / A[F]["Close"][:, s] / 2
            for a in sorted(set(anno)):
                v = amp[(anno == a) & valido]; v = v[np.isfinite(v)]
                if len(v): T[(F, int(a), nome)] = max(P.MINIMO, float(np.median(v)))
    return T


def segnali(cfg, A, G, valido):
    """Le stesse righe di opera(): verso del giorno e distanza dello stop."""
    F = cfg["fondo"]; O, C = A[F]["Open"], A[F]["Close"]; b = cfg["barra"]; o0 = O[:, 0]
    with np.errstate(all="ignore"):
        cs = np.array([r[~np.isnan(r)][-1] if (~np.isnan(r)).any() else np.nan for r in C[:, :b]]); d = np.sign(cs - o0)
        if cfg["salto"]: d = np.where(np.sign(o0 - G[F]["prec"].to_numpy()) == d, d, 0)
    d = np.where(np.isnan(d) | np.isnan(o0), 0, d); atr = G[F]["atr"].to_numpy()
    return np.where(valido & (atr > 0), d, 0), 0.10 * np.nan_to_num(atr)


def opera(cfg, A, G, valido, livello, conto=10000.0):
    """simula()/opera() d'origine con lo stop eseguito all'apertura del primo minuto con prezzo dopo quello in cui è toccato."""
    F = cfg["fondo"]; O, H, L, C = (A[F][k] for k in ("Open", "High", "Low", "Close")); d, dist = segnali(cfg, A, G, valido); l = K.lato(F, livello); t0 = cfg["barra"]
    n = len(d); e_raw = O[:, t0]; ok = (d != 0) & ~np.isnan(e_raw); e = e_raw * (1 + d * l); stop_s = d * e - dist
    x_raw = np.full(n, np.nan); ferm = np.zeros(n, bool)
    for i in np.flatnonzero(ok):
        giorno = np.flatnonzero(~np.isnan(O[i]))
        if cfg["stop"]:
            k = np.arange(t0, P.LAST_STOP + 1); peggio = L[i, k] if d[i] > 0 else -H[i, k]
            with np.errstate(invalid="ignore"): toc = peggio <= stop_s[i]
            toc[0] = C[i, t0] * d[i] <= stop_s[i]                                   # lettura «media»: nel minuto d'entrata conta la chiusura
            if toc.any():
                q = giorno[giorno > k[toc.argmax()]]
                x_raw[i] = O[i, q[0]] if len(q) else C[i, giorno[-1]]; ferm[i] = True; continue
        q = giorno[giorno >= P.ULT]; x_raw[i] = O[i, q[0]] if len(q) else C[i, giorno[-1]]
    fuori = l + np.where(ferm, K.scivolo(livello), 0.0); x = x_raw * (1 - d * fuori)
    sh = np.where(ok, np.floor(conto / np.where(ok, e, 1.0)), 0.0); ok &= sh > 0
    vend = np.where(d > 0, x, e); t = np.where(ok, K.tassa(np.where(ok, vend, 1.0), livello) * vend * sh, 0.0)
    pnl = np.where(ok, sh * d * (x - e) - t, 0.0); lordo = np.where(ok, sh * d * (x_raw - e_raw), 0.0)
    return pnl / conto, int(ok.sum()), float((lordo - pnl).sum() / conto)


def main():
    cal, A = P.carica(); G = P.giornalieri(cal); valido = P.valido_giorni(cal); cc = K.contanti(cal); ind = pd.DatetimeIndex(cal); T = scarti_di_allora(A, cal, valido)
    S = {}
    for liv in K.LIVELLI:
        S[liv] = {}
        for v, cfg in P.CONFIG.items():
            x, op, sp = opera(cfg, A, G, valido, liv); S[liv][v] = dict(conto=pd.Series(x, index=ind) + cc, op=op, spese=sp)
    S["origine"] = {}
    for v, cfg in P.CONFIG.items():
        r = P.opera(cfg, A, G, cal, valido, T); S["origine"][v] = dict(conto=pd.Series(r["x"], index=ind) + cc, op=int(r["ok"].sum()), spese=float(np.nansum(r["lordo"] - r["netto"])))
    prima = {}
    for v in P.CONFIG:
        x = (S["vere"][v]["conto"] - cc); m = x.index.year <= 2020; Lv = P.scelta_leva(x[m], cc[m]); a, dd = P.mis_conto(Lv * x[m] + cc[m]); prima[v] = (a, Lv, dd)
    buone = [v for v in prima if prima[v][2] >= P.SOGLIA_DISCESA] or list(prima)
    fissata = max(buone, key=lambda v: prima[v][0])
    print("2016-2020, guadagno l'anno e leva:", {v: (round(a, 3), l) for v, (a, l, _) in prima.items()}, "-> fissata", fissata)
    R = K.giudica_tutte(126, S, K.spy_totale(), fissata=fissata, fondi={v: c["fondo"] for v, c in P.CONFIG.items()}, n=6, note="fissata = criterio del codice d'origine sul 2016-2020")
    K.stampa(R, fissata)


if __name__ == "__main__":
    main()
