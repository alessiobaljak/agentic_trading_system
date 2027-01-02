"""Mappa larga: segnale delle offerte (finestra) all'ora X di New York -> rendimento di ogni coppia nelle ore dopo. Confronto con i segnali spostati di molti giorni (caso puro)."""
from __future__ import annotations
import sys
import numpy as np, pandas as pd
from forex.ricerca.coppie import TUTTE
from forex.ricerca.prova_084.base import TMP, NY, griglia, riassunto

G = pd.DatetimeIndex(np.load(TMP / "g.npy")); E = np.load(TMP / "E.npy")
ORE = np.arange(24); DURATE = (1, 2, 4, 8, 24, 72); FIN = (1, 3, 8, 24, 120, 480)
loc = G.tz_localize("UTC").tz_convert(NY)
GIORNO = (loc.tz_localize(None) + pd.Timedelta(hours=7)).normalize()


def posti(anni):
    """indice nella griglia di ogni giorno di scambio (righe) e ora di New York in punto (colonne)."""
    s = pd.DataFrame({"i": np.arange(len(G)), "g": GIORNO, "h": loc.hour, "m": loc.minute}); s = s[(s.m == 0) & s.g.dt.year.isin(anni)]
    return s.pivot_table(index="g", columns="h", values="i").reindex(columns=ORE)


def rend(P, coppie):
    """R[giorno, ora, durata, coppia]; la durata è in passi di mercato."""
    i = P.to_numpy(); ok = np.isfinite(i); k = np.where(ok, i, 0).astype(int); J = [TUTTE.index(c) for c in coppie]; e = E[:, J]; R = np.full((*i.shape, len(DURATE), len(J)), np.nan, np.float32)
    for d, h in enumerate(DURATE):
        f = np.minimum(k + 12 * h, len(G) - 1); x = e[f] - e[k]; x[~ok | (k + 12 * h >= len(G))] = np.nan; R[:, :, d] = np.clip(x, -.04, .04)
    return R


def segnali(nome, P, anni):
    r = riassunto(nome, G, anni); i = P.to_numpy(); ok = np.isfinite(i); k = np.where(ok, i, 0).astype(int); lm = np.log(r["mid"].ffill())
    cs = {c: r[c].fillna(0).cumsum() for c in ("n", "fl", "sud", "sqn", "qan", "qvn", "dmn", "mosse", "amp")}; out = {}
    def a(s): x = s.to_numpy()[k].astype(float); x[~ok] = np.nan; return pd.DataFrame(x, index=P.index, columns=P.columns)
    def z(x, media=True):
        b = x.shift(1).rolling(60, min_periods=20); return ((x - b.mean() if media else x) / b.std()).clip(-3, 3)
    for w in FIN:
        d = {c: a(s - s.shift(12 * w)) for c, s in cs.items()}; ret = a(lm - lm.shift(12 * w)); R, F, S = z(ret, False), z(d["fl"], False), z(d["sud"], False)
        Q = z(d["sqn"] / d["n"]); N = z(np.log(d["n"].clip(lower=1))); D = z(d["dmn"] / d["n"]); T = z(np.log((d["qan"] + d["qvn"]) / d["n"]))
        out |= {("prezzo", w): R, ("flusso", w): F, ("cambi", w): S, ("squil", w): Q, ("prezzo·attivita", w): R * N, ("prezzo·differenza", w): R * D, ("prezzo·profondita", w): R * T,
                ("attivita", w): N, ("differenza", w): D, ("profondita", w): T, ("flusso-prezzo", w): F - R, ("discordi", w): R * (np.sign(F) != np.sign(R)), ("concordi", w): R * (np.sign(F) == np.sign(R)), ("prezzo·squil", w): R * (np.sign(Q) == np.sign(R))}
    return out


def mappa(S, R):
    """t[segnale, ora, durata, coppia]"""
    X = np.stack([v.to_numpy() for v in S.values()]).astype(np.float32); T = np.full((len(X), 24, R.shape[2], R.shape[3]), np.nan, np.float32); M = T.copy()
    for s in range(len(X)):
        p = X[s][:, :, None, None] * R; ok = np.isfinite(p); n = ok.sum(0); p = np.where(ok, p, 0); m = p.sum(0) / np.maximum(n, 1); sd = np.sqrt((p * p).sum(0) / np.maximum(n, 1) - m * m)
        T[s] = np.where(n > 200, m / sd * np.sqrt(n), np.nan); M[s] = m
    for d, h in enumerate(DURATE): T[:, :, d] /= np.sqrt(max(1, h / 24))
    return T, M


if __name__ == "__main__":
    nome, anni = sys.argv[1], [int(a) for a in sys.argv[2].split(",")]; cop = sys.argv[3].split(",")
    P = posti(anni); R = rend(P, cop); S = segnali(nome, P, anni); T, M = mappa(S, R); chiavi = list(S)
    rng = np.random.default_rng(84); Z = []
    for _ in range(4):
        q = int(rng.integers(150, len(P) - 150)); Z.append(mappa({k: pd.DataFrame(np.roll(v.to_numpy(), q, 0)) for k, v in S.items()}, R)[0])
    Z = np.stack(Z); print("quota di |t| oltre 2, 3, 4: vero", [round(float(np.nanmean(np.abs(T) > s)) * 100, 3) for s in (2, 3, 4)], "mescolato", [round(float(np.nanmean(np.abs(Z) > s)) * 100, 3) for s in (2, 3, 4)])
    for k, n in enumerate(chiavi):
        if n[1] == FIN[0]: pass
    tipi = sorted({k[0] for k in chiavi}); print(pd.DataFrame({t: [round(float(np.nanmean(T[[i for i, k in enumerate(chiavi) if k == (t, w)]] ** 2)), 2) for w in FIN] for t in tipi}, index=FIN).T.to_string()); print("mescolato", round(float(np.nanmean(Z ** 2)), 2))
    o = np.argsort(-np.abs(np.nan_to_num(T)).ravel())[:25]
    for q in o: s, h, d, c = np.unravel_index(q, T.shape); print(chiavi[s], "ora", h, "durata", DURATE[d], cop[c], "t", round(float(T[s, h, d, c]), 1), "pb", round(1e4 * float(M[s, h, d, c]), 1))
