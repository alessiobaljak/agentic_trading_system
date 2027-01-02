"""Prova 068: calcolo di tutte le coppie, a pezzi. Uso: python3 -m forex.ricerca.prova_068.corri inizio fine"""
import os, sys
import numpy as np
import pandas as pd
from numba import njit
from forex.ricerca.prova_068.motore import GRUPPO, ALTRE, CORSE, NY, TMP, VERSIONI, SPECIALE, carica, em
from forex.ricerca.prova_068.operazioni import cambio, segnali_di, operazioni

BASE = int(em(pd.DatetimeIndex(["2016-01-01"]))[0])
N = 3295 * 1440


def giorno_di_scambio() -> np.ndarray:
    i = pd.DatetimeIndex((BASE + np.arange(N)).astype("datetime64[m]"))
    return (em(i.tz_localize("UTC").tz_convert(NY).tz_localize(None)) + 420) // 1440


@njit(cache=False)
def segna(U, R, g, t, c, d, ti, tj, i, lato, pe, size, r, md):
    """U: valore aperto nel giorno minuto per minuto; R: guadagno chiuso nel minuto dell'uscita."""
    for q in range(len(ti)):
        p = i[q]; prima = 0.0; val = 0.0
        for m in range(ti[q], tj[q]):
            k = m - BASE
            if m > ti[q] and g[k] != g[k - 1]: prima = val
            while p + 1 < len(t) and t[p + 1] <= m: p += 1
            mark = c[p] if lato[q] > 0 else c[p] * (1 + d[p] * md)
            val = size[q] * lato[q] * (mark / pe[q] - 1)
            U[k] += val - prima
        k = tj[q] - BASE
        if tj[q] > ti[q] and g[k] != g[k - 1]: prima = val
        R[k] += size[q] * r[q] - prima


if __name__ == "__main__":
    coppie = (GRUPPO + ALTRE)[int(sys.argv[1]):int(sys.argv[2])]
    g = giorno_di_scambio()
    for c in coppie:
        if os.path.exists(TMP + f"tmp/conta_{c}.csv"): continue
        P = carica(c); cu = cambio(c); tabelle = []; pezzi = []; conte = []
        minuti = {}
        for v in VERSIONI:
            S, (gio, comp) = segnali_di(P, v)
            for corsa in CORSE:
                df, pz, conta = operazioni(c, P, cu, S, corsa)
                if c in GRUPPO and corsa == "netto":
                    y = df[df.giorno != SPECIALE]
                    U = np.zeros(N, np.float64); R = np.zeros(N, np.float64)
                    segna(U, R, g, P["t"], P["c"], P["d"], y.entrata.to_numpy(), y.uscita.to_numpy(), y.i.to_numpy(), y.lato.to_numpy().astype(np.float64),
                          y.pe.to_numpy(), y.taglia.to_numpy(), (y.r + y.lira * 0).to_numpy(), 1.0)
                    nz = np.flatnonzero((U != 0) | (R != 0))
                    minuti[f"m{v}"] = nz.astype(np.int32); minuti[f"U{v}"] = U[nz].astype(np.float32); minuti[f"R{v}"] = R[nz].astype(np.float32)
                df = df.drop(columns=["i", "j", "pe", "ce"]); df["versione"] = v; df["corsa"] = corsa
                pz["versione"] = v; pz["corsa"] = corsa
                tabelle.append(df); pezzi.append(pz)
                conte.append(dict(coppia=c, versione=v, corsa=corsa, giorni=gio, campo_completo=comp, segnali=int((S[:, 1] != SPECIALE).sum()),
                                  senza_prezzo=int(conta[0]), oltre=int(conta[1]), occupato=int(conta[2])))
        t = pd.concat(tabelle, ignore_index=True)
        for k in ("r", "notte_pos", "notte_neg", "lira", "differenza", "scarto", "taglia", "R"): t[k] = t[k].astype(np.float32)
        for k in ("T", "entrata", "uscita"): t[k] = t[k].astype(np.int32)
        for k in ("giorno", "ritardo"): t[k] = t[k].astype(np.int32)
        t.drop(columns="T").to_parquet(TMP + f"tmp/op_{c}.parquet", compression="zstd", index=False)
        p = pd.concat(pezzi, ignore_index=True); p["r"] = p["r"].astype(np.float32); p.to_parquet(TMP + f"tmp/pz_{c}.parquet", compression="zstd", index=False)
        if minuti:
            # somma sui minuti del gruppo, una coppia alla volta
            f = TMP + "tmp/giorno.npy"
            A = np.load(f) if os.path.exists(f) else np.zeros((6, N), np.float32)
            fatte = open(TMP + "tmp/sommate.txt").read().split() if os.path.exists(TMP + "tmp/sommate.txt") else []
            if c not in fatte:
                for n, v in enumerate(VERSIONI):
                    A[2 * n][minuti[f"m{v}"]] += minuti[f"U{v}"]; A[2 * n + 1][minuti[f"m{v}"]] += minuti[f"R{v}"]
                np.save(f, A); open(TMP + "tmp/sommate.txt", "a").write(c + "\n")
        pd.DataFrame(conte).to_csv(TMP + f"tmp/conta_{c}.csv", index=False)
        print(c, end=" ", flush=True)
