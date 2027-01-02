"""Prova 384, ricerca nei dati: tutti i dati del giorno insieme (terreno: `TRECENTOTTANTAQUATTRESIMA.md`).

Ogni giorno alle 00:00 si mettono in classifica le 100 monete più scambiate, si comprano quelle in cima e si vendono quelle in fondo, metà del conto per lato.
Il punteggio viene da tre fonti, che nelle ricette stanno insieme o da sole:
  * **formula**: cinque misure scritte a mano (premio del perpetuo nelle ultime 8 ore e nell'ultima, quota di volume, chi compra a mercato in 7 giorni, funding in salita);
  * **lineare**: un modello lineare su tutte le misure, rifatto ogni 30 giorni solo col passato;
  * **alberi**: alberi di decisione sulle stesse misure, rifatti ogni 30 giorni solo col passato.

Le ricette congelate (spiegate in `RISULTATI_TRECENTOTTANTAQUATTRESIMA.md`) sono in `RICETTE`. Il programma va da solo su qualunque anno:

    python3 -m research.programma7.trecentottantaquattresima --ricetta A --al 2022-12-31                      # anni di ricerca
    python3 -m research.programma7.trecentottantaquattresima --ricetta A --al 2024-12-31 --fonte sviluppo     # SOLO chi giudica
    python3 -m research.programma7.trecentottantaquattresima --ricerca misure                                 # le famiglie di tentativi

Gli alberi sul 2021-2024 chiedono circa un'ora con due processori: le previsioni si salvano pezzo per pezzo in `--appoggio` e il programma riparte da dove era.
"""
from __future__ import annotations

import argparse
import json
import os
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

RADICE = Path(__file__).resolve().parents[2]
USCITA = RADICE / "research" / "programma7" / "risultati_trecentottantaquattresima"
SEME = 384
INIZIO = "2021-01-01"          # primo giorno con posizioni
OGNI = 30                      # i modelli si rifanno quando il giorno dall'epoca è multiplo di 30
MONETE = 100                   # le più scambiate fra quelle con 30 giorni pieni
PRIMO_ALBERO = "2020-10-01"    # da qui gli alberi fanno previsioni (prima ci sono troppo pochi giorni)
COMMISSIONE, SCARTO, SCARTO_GRANDI = 0.0005, 0.0002, 0.0001
GRANDI = ("BTCUSDT", "ETHUSDT", "SOLUSDT")

FORMULA = {"preh8": -1.0, "quota": -1.0, "tak7": 1.0, "preult": -1.0, "dfun3_30": -1.0}
ALBERI = dict(max_iter=300, learning_rate=0.03, max_leaf_nodes=20, min_samples_leaf=200, l2_regularization=50.0, max_features=0.2, max_bins=32,
              early_stopping=False, random_state=SEME)
SEMI_ALBERI = (SEME, SEME + 1000)              # la fonte «alberi» è la media di due modelli uguali con semi diversi
MEZZA_VITA_ALBERI, MEZZA_VITA_LINEARE, LAMBDA = 365.0, 180.0, 0.3
NEUTRI = ("vol_usd", "betam", "vol30")         # il portafoglio non scommette su grandezza, sensibilità al mercato, volatilità

RICETTE = {
    "A": {"fonti": {"alberi": 1.0, "lineare": 1.0, "formula": 1.0}, "volatilita": 0.45},
    "B": {"fonti": {"lineare": 1.0, "formula": 1.0}, "volatilita": 0.45},
    "C": {"fonti": {"formula": 1.0}, "volatilita": 0.35},
}
CONTO = {"leva_massima": 3.0, "tetto": 0.05, "zona": 0.5, "banda": 0.03, "protezione_vendute": 0.40, "freno_da": 0.15, "freno": 0.5}


# ---------------------------------------------------------------- dati
def _modulo(fonte: str):
    if fonte == "ricerca":
        from research.src import anni_di_ricerca as m
    elif fonte == "sviluppo":              # 2021-2024: solo per chi giudica, mai per chi cerca
        from research.src import lettori as m
    else:
        raise ValueError(fonte)
    return m


def carica(fonte: str = "ricerca", fine: str | None = None) -> dict:
    """Tutto quello che serve, in matrici giorni x monete (o ore x monete), fermo a ``fine`` compreso."""
    from research.src import lettori as le
    m = _modulo(fonte)
    pan = m.giornaliere()
    t0, S, T, N = int(pan["t0"]), list(pan["simboli"]), *pan["close"].shape
    d = {"t0": t0, "S": S, "N": N}
    d["premio"] = m.premio_orario(pan).astype(np.float32)
    d["pronti"] = m.volume_a_pronti(pan)
    pos = m.posizioni(pan)
    d["oi"], d["tutti"] = pos["oi"], pos["tutti"]
    for c in ("open", "high", "low", "close"):
        d["h_" + c] = np.full((T * 24, N), np.nan, dtype=np.float32)
    d["h_funding"] = np.zeros((T * 24, N), dtype=np.float32)
    mancano = []
    for j, s in enumerate(S):
        try:
            o = m.ore(s)
        except le.DatoMancante:
            mancano.append(s)
            continue
        i = o.index.to_numpy() - t0 * 24
        ok = (i >= 0) & (i < T * 24)
        for c in ("open", "high", "low", "close"):
            d["h_" + c][i[ok], j] = o[c].to_numpy()[ok]
    d["senza_ore"] = mancano
    for c in ("open", "high", "low", "close", "funding", "quote_volume", "taker_buy_quote_volume"):
        d[c] = pan[c].astype(float)
    d["viva"] = np.isfinite(d["close"]) & (d["quote_volume"] > 0)
    apertura = pd.DataFrame(d["h_open"].astype(float)).ffill().to_numpy()
    d["senza_funding"] = []
    for j, s in enumerate(S):              # funding per una moneta posseduta, all'ora che finisce con il regolamento
        try:
            f = m.funding(s)
        except le.DatoMancante:
            d["senza_funding"].append(s)
            continue
        h = np.round(f["ts"].to_numpy() / 3_600_000).astype(int) - t0 * 24
        ok = (h >= 1) & (h <= T * 24)
        h, r = h[ok], f["tasso"].to_numpy()[ok]
        np.add.at(d["h_funding"][:, j], h - 1, np.nan_to_num(r * apertura[np.minimum(h, T * 24 - 1), j]))
    d["h_funding"] *= np.repeat(d["viva"], 24, 0)
    if fine:
        taglio = int(pd.Timestamp(fine).value // 86_400_000_000_000) + 1 - t0
        d = {k: (v[:taglio * (24 if v.shape[0] == T * 24 else 1)] if isinstance(v, np.ndarray) else v) for k, v in d.items()}
        T = d["close"].shape[0]
    d["T"] = T
    d["giorni"] = pd.to_datetime((np.arange(T) + t0) * 86400, unit="s")
    return prepara(d)


def prepara(d: dict) -> dict:
    viva = d["viva"]
    nan = lambda x: np.where(viva, x, np.nan)
    d["C"] = nan(d["close"])
    d["Cf"] = pd.DataFrame(d["C"]).ffill().to_numpy()
    d["Q"] = nan(d["quote_volume"])
    r = np.full_like(d["Cf"], np.nan)
    r[1:] = d["Cf"][1:] / d["Cf"][:-1] - 1
    d["R"] = np.where(viva, r, np.nan)
    d["LR"] = np.log1p(d["R"])
    d["med30"] = pd.DataFrame(d["Q"]).rolling(30, min_periods=30).median().to_numpy()
    u = np.zeros_like(viva)
    for t in range(d["T"]):
        i = np.flatnonzero(np.isfinite(d["med30"][t]))
        u[t, i[np.argsort(-d["med30"][t, i], kind="stable")[:MONETE]]] = True
    d["U"] = u                             # le MONETE con la mediana del volume più alta nei 30 giorni chiusi
    # si opera solo chi ha premio e volatilità: almeno 5 delle ultime 8 ore, 18 delle 24, 30 rendimenti di fila
    ore = np.isfinite(d["premio"]).reshape(d["T"], 24, d["N"])
    completa = (ore[:, 16:].sum(1) >= 5) & (ore.sum(1) >= 18) & np.isfinite(pd.DataFrame(d["LR"]).rolling(30, min_periods=30).std().to_numpy())
    d["ciechi"] = (u & completa).sum(1) < 0.5 * u.sum(1)          # giorni in cui il premio manca quasi a tutte: non si decide niente, le posizioni restano
    d["O"] = u & completa & ~d["ciechi"][:, None]
    d["costo"] = np.array([COMMISSIONE + (SCARTO_GRANDI if s in GRANDI else SCARTO) for s in d["S"]])
    return d


# ---------------------------------------------------------------- misure
def _roll(x, n, f="sum", mp=None):
    return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or n), f)().to_numpy()


def _prima(x, n=1):
    y = np.full(np.shape(x), np.nan)
    y[n:] = np.asarray(x, float)[:-n]
    return y


def rango(x, m) -> np.ndarray:
    """Posto in classifica fra le monete di ``m``, da -0,5 a 0,5."""
    y = pd.DataFrame(np.where(m & np.isfinite(x), np.round(x, 12).astype(np.float32), np.nan))
    return ((y.rank(axis=1).sub(0.5)).div(y.notna().sum(axis=1), axis=0) - 0.5).to_numpy()


def misure(d: dict) -> dict:
    """{nome: giorni x monete}: tutto quello che si sa alla chiusura di ogni giorno."""
    warnings.filterwarnings("ignore", category=RuntimeWarning)
    f, lr, U, viva, T, N = {}, d["LR"], d["U"], d["viva"], d["T"], d["N"]
    log, X = np.log, pd.DataFrame(lr)
    ib = d["S"].index("BTCUSDT")
    H, L = np.where(viva, d["high"], np.nan), np.where(viva, d["low"], np.nan)
    mk, b = np.nanmean(np.where(U, lr, np.nan), 1), lr[:, ib]
    # prezzo
    for n in (1, 2, 3, 5, 7, 10, 14, 21, 30, 60, 90, 120):
        f[f"mom{n}"] = _roll(lr, n)
    f["mom30_7"], f["mom60_14"], f["mom90_30"] = f["mom30"] - f["mom7"], f["mom60"] - f["mom14"], f["mom90"] - f["mom30"]
    for n in (7, 14, 30, 60):
        f[f"vol{n}"] = _roll(lr, n, "std")
    sd = f["vol30"]
    for n in (1, 3, 7, 14, 30, 60):
        f[f"mz{n}"] = f[f"mom{n}"] / sd
    for nome, s, n in (("betam", mk, 60), ("betab", b, 60), ("betab30", b, 30)):
        s = pd.Series(s)
        f[nome] = X.rolling(n, min_periods=n).cov(s).div(s.rolling(n, min_periods=n).var(), axis=0).to_numpy()
    res = lr - _prima(f["betam"]) * mk[:, None]
    for n in (1, 3, 7, 14, 30, 60):
        f[f"res{n}"] = _roll(res, n)
    f["ivol30"] = _roll(res, 30, "std")
    f["r2"] = 1 - (f["ivol30"] / sd) ** 2
    f["skew30"], f["kurt30"] = _roll(lr, 30, "skew"), _roll(lr, 30, "kurt")
    for n in (30, 7):
        f[f"max{n}"], f[f"min{n}"] = _roll(lr, n, "max"), _roll(lr, n, "min")
    lc = log(d["C"])
    for n in (7, 14, 30, 60, 90):
        a, z = lc - log(_roll(H, n, "max")), lc - log(_roll(L, n, "min"))
        f[f"dalmax{n}"], f[f"dalmin{n}"], f[f"pos{n}"] = a, z, z / (z - a)
    f["clv"] = (d["C"] - L) / (H - L)
    f["clv7"], f["clv30"] = _roll(f["clv"], 7, "mean"), _roll(f["clv"], 30, "mean")
    f["ran1"] = log(H / L)
    f["ran7"] = _roll(f["ran1"], 7, "mean")
    f["ranrel"], f["ran7_30"] = f["ran1"] / _roll(f["ran1"], 30, "mean"), f["ran7"] / _roll(f["ran1"], 30, "mean")
    f["ac30"] = X.rolling(30, min_periods=30).corr(X.shift(1)).to_numpy()
    f["dow4"] = np.nanmean([_prima(lr, k) for k in (6, 13, 20, 27)], 0)
    f["dow8"] = np.nanmean([_prima(lr, 6 + 7 * i) for i in range(8)], 0)
    f["dow8r"] = f["dow8"] - f["mom60"] / 60
    f["prezzo"] = lc
    f["eff30"] = f["mom30"] / _roll(np.abs(lr), 30)
    # volume
    q, lv = d["Q"], log(d["Q"])
    f["vol_usd"] = log(d["med30"])
    f["dv1"] = lv - log(_roll(q, 30, "mean"))
    for nome, a, z in (("dv7", 7, 30), ("dv30", 30, 90), ("dv3_90", 3, 90)):
        f[nome] = log(_roll(q, a, "mean") / _roll(q, z, "mean"))
    f["quota"] = lv - log(np.nansum(np.where(U, q, np.nan), 1))[:, None]
    f["dquota7"] = _roll(f["quota"], 7, "mean") - _roll(f["quota"], 30, "mean")
    f["amih30"] = log(_roll(np.abs(lr) / q, 30, "mean"))
    f["amih7_30"] = log(_roll(np.abs(lr) / q, 7, "mean")) - f["amih30"]
    sv = np.sign(lr) * q
    f["obv7"], f["obv30"] = _roll(sv, 7) / _roll(q, 7), _roll(sv, 30) / _roll(q, 30)
    f["pvcorr30"] = X.rolling(30, min_periods=30).corr(pd.DataFrame(f["dv1"])).to_numpy()
    f["eta"] = np.where(viva, np.minimum(np.cumsum(viva, 0), 2000), np.nan)
    f["neta"] = 1 / f["eta"]
    # chi compra a mercato
    tb = np.where(viva, d["taker_buy_quote_volume"], np.nan)
    im = 2 * tb / q - 1
    f["tak1"] = im
    for n in (3, 7, 14, 30, 60):
        f[f"tak{n}"] = _roll(2 * tb - q, n) / _roll(q, n)
    f["tak7z"] = (f["tak7"] - _roll(im, 60, "mean")) / _roll(im, 60, "std")
    f["tak1z"] = (im - _roll(im, 30, "mean")) / _roll(im, 30, "std")
    f["tak7_60"] = f["tak7"] - f["tak60"]
    # funding
    F = np.where(viva, d["funding"], np.nan)
    for n in (1, 3, 7, 14, 30, 60):
        f[f"fun{n}"] = _roll(F, n, "mean")
    f["dfun1_7"], f["dfun3_30"], f["dfun7_30"] = f["fun1"] - f["fun7"], f["fun3"] - f["fun30"], f["fun7"] - f["fun30"]
    f["funsd30"] = _roll(F, 30, "std")
    f["funz"] = np.where(f["funsd30"] > 1e-9, f["dfun7_30"] / np.where(f["funsd30"] > 1e-9, f["funsd30"], 1), np.nan)
    # premio del perpetuo sul pronti
    P = d["premio"].reshape(T, 24, N).astype(float)
    conta = np.isfinite(P).sum(1)
    f["pre1"] = np.where(conta >= 18, np.nanmean(P, 1), np.nan)
    for n in (3, 7, 30):
        f[f"pre{n}"] = _roll(f["pre1"], n, "mean", max(1, n * 2 // 3))
    f["preult"] = P[:, 23]
    f["dpre1_7"], f["dpre1_30"], f["dpre7_30"] = f["pre1"] - f["pre7"], f["pre1"] - f["pre30"], f["pre7"] - f["pre30"]
    f["presd"], f["preintra"] = _roll(f["pre1"], 30, "std", 20), np.nanstd(P, 1)
    f["pref"] = f["pre3"] - f["fun3"] / 3

    def ultime(a):
        x = P[:, -a:]
        return np.where(np.isfinite(x).sum(1) >= max(1, a * 2 // 3), np.nanmean(x, 1), np.nan)
    for a in (2, 4, 8, 12):
        f[f"preh{a}"] = ultime(a)
    f["preh1_24"], f["preh4_24"] = f["preult"] - f["pre1"], f["preh4"] - f["pre1"]
    f["preult_7"], f["preult_3"], f["preult_z"] = f["preult"] - f["pre7"], f["preult"] - f["pre3"], (f["preult"] - f["pre30"]) / f["presd"]
    f["premax1"], f["premin1"], f["preh8_16"] = np.nanmax(P, 1), np.nanmin(P, 1), ultime(8) - np.nanmean(P[:, :16], 1)
    # volume a pronti
    sp = np.where(d["pronti"] > 0, d["pronti"], np.nan)
    f["sp1"] = log(sp / q)
    f["sp7"], f["sp30"] = log(_roll(sp, 7, "mean") / _roll(q, 7, "mean")), log(_roll(sp, 30, "mean") / _roll(q, 30, "mean"))
    f["dsp1_30"], f["dsp7_30"] = f["sp1"] - f["sp30"], f["sp7"] - f["sp30"]
    f["dvs7"] = log(_roll(sp, 7, "mean") / _roll(sp, 30, "mean"))
    # interesse aperto e conti comprati/venduti
    oi = log(np.where(d["oi"] > 0, d["oi"], np.nan))
    oc = oi - log(d["Cf"])
    for n in (1, 3, 7, 14, 30):
        f[f"doi{n}"], f[f"doc{n}"] = oi - _prima(oi, n), oc - _prima(oc, n)
    f["oiv"], f["oiv30"] = oi - log(_roll(q, 7, "mean")), oi - log(_roll(q, 30, "mean"))
    f["ls"] = log(np.where(d["tutti"] > 0, d["tutti"], np.nan))
    f["dls1"], f["dls7"] = f["ls"] - _prima(f["ls"], 1), f["ls"] - _prima(f["ls"], 7)
    f["lsz"] = (f["ls"] - _roll(f["ls"], 30, "mean")) / _roll(f["ls"], 30, "std")
    # dentro il giorno, dalle ore
    hc = pd.DataFrame(d["h_close"].astype(float)).ffill().to_numpy()
    hr = np.full_like(hc, np.nan)
    hr[1:] = log(hc[1:] / hc[:-1])
    hr = hr.reshape(T, 24, N)
    for k, a, z in (("asia", 0, 8), ("eu", 8, 14), ("usa", 14, 21), ("sera", 20, 24)):
        f[k] = np.where(viva, np.nansum(hr[:, a:z], 1), np.nan)
        for n in (7, 30):
            f[f"{k}{n}"] = _roll(f[k], n)
    f["ult12"], f["ult1"] = np.nansum(hr[:, 12:], 1), hr[:, 23]
    q2, su, giu = np.nansum(hr ** 2, 1), np.nansum(np.maximum(hr, 0) ** 2, 1), np.nansum(np.minimum(hr, 0) ** 2, 1)
    rv = np.where(viva, np.sqrt(q2), np.nan)
    f["rv1"], f["rv7"], f["rv30"] = rv, _roll(rv, 7, "mean"), _roll(rv, 30, "mean")
    f["rv1_30"], f["rv7_30"] = rv / f["rv30"], f["rv7"] / f["rv30"]
    f["rsj1"] = (su - giu) / rv ** 2
    for n in (7, 30):
        f[f"rsj{n}"] = _roll(su - giu, n) / _roll(rv ** 2, n)
    f["hmax7"], f["hmin7"] = _roll(np.nanmax(hr, 1), 7, "max"), _roll(np.nanmin(hr, 1), 7, "min")
    f["hskew7"] = _roll(np.nanmean(hr ** 3, 1), 7) / _roll(np.nanmean(hr ** 2, 1), 7) ** 1.5
    f["eff7"] = np.abs(f["mom7"]) / _roll(np.nansum(np.abs(hr), 1), 7)
    hz = np.nan_to_num(hr)
    mh = np.nan_to_num(np.nanmean(np.where(U[:, None, :], hz, np.nan), 2))
    for a in (1, 2, 4, 8):
        f[f"h{a}z"] = hz[:, -a:].sum(1) / sd
        f[f"lagm{a}"] = (hz[:, -a:].sum(1) - f["betam"] * mh[:, -a:].sum(1)[:, None]) / sd
    for a in (1, 2, 4, 8, 12):
        f[f"lag{a}"] = (hz[:, -a:].sum(1) - f["betab"] * hz[:, -a:, ib].sum(1)[:, None]) / sd
    # monete simili: quello che resta tolti sei movimenti comuni di 60 giorni, e la distanza dalle 8 più legate
    per = {n: np.full((T, N), np.nan) for n in (1, 3, 5, 10, 20)}
    sim, pr2 = {n: np.full((T, N), np.nan) for n in (1, 3, 7)}, np.full((T, N), np.nan)
    for t in range(90, T):
        i = np.flatnonzero(U[t] & np.isfinite(lr[t - 59:t + 1]).all(0) & (np.std(lr[t - 59:t + 1], axis=0) > 1e-9))      # un prezzo fermo non ha legami
        if len(i) < 25:
            continue
        x = lr[t - 59:t + 1][:, i]
        z = (x - x.mean(0)) / x.std(0)
        u, s, v = np.linalg.svd(z, full_matrices=False)
        k = min(6, len(i) // 5)
        e = z - (u[:, :k] * s[:k]) @ v[:k]
        for n in per:
            per[n][t, i] = e[-n:].sum(0) / np.sqrt(n)
        pr2[t, i] = 1 - e.var(0)
        c = np.round(z.T @ z / 60, 10)
        np.fill_diagonal(c, -9)
        o = np.argsort(-c, 1, kind="stable")[:, :8]
        for n in sim:
            w = z[-n:].sum(0)
            sim[n][t, i] = w[o].mean(1) - w
    f.update({f"pca{n}": v for n, v in per.items()}, pcar2=pr2, **{f"simili{n}": v for n, v in sim.items()})
    # incroci
    for a, z in (("mom1", "dv1"), ("mom7", "dv7"), ("mom30", "vol30"), ("mom1", "vol_usd"), ("mom7", "vol_usd"), ("preult", "vol30"), ("preult", "mom1"),
                 ("fun1", "mom7"), ("fun1", "vol30"), ("tak1", "mom1"), ("mom3", "ran1"), ("res1", "dv1"), ("ult1", "vol_usd"), ("doi1", "mom1"), ("doc7", "mom7"), ("ls", "mom7")):
        f[f"{a}x{z}"] = np.where(U, np.nan_to_num(rango(f[a], U)) * np.nan_to_num(rango(f[z], U)), np.nan)
    return {k: np.where(np.isfinite(v), v, np.nan) for k, v in f.items()}


def stato(d: dict) -> np.ndarray:
    """Sette misure uguali per tutte le monete: com'è il mercato oggi (solo per gli alberi)."""
    U, mk = d["U"], np.nanmean(np.where(d["U"], d["LR"], np.nan), 1)[:, None]
    fm = np.nanmean(np.where(U, d["funding"], np.nan), 1)[:, None]
    s = [_roll(mk, n)[:, 0] for n in (1, 3, 7, 30)] + [_roll(mk, 30, "std")[:, 0], _roll(fm, 7, "mean")[:, 0], np.nanstd(np.where(U, d["LR"], np.nan), 1)]
    return np.nan_to_num(np.stack(s, 1)).astype(np.float32)


FUORI = ("sp1", "sp7", "sp30", "dsp1_30", "dsp7_30", "dvs7", *(f"do{x}{n}" for x in "ic" for n in (1, 3, 7, 14, 30)), "oiv", "oiv30", "ls", "dls1", "dls7", "lsz", "doi1xmom1", "doc7xmom7", "lsxmom7")
# guardate ma tenute fuori dai modelli: non aggiungono niente, e l'interesse aperto in casa c'è solo per un elenco di monete fatto dopo


# ---------------------------------------------------------------- modelli
def tabella(d: dict, f: dict) -> dict:
    """Una riga per ogni giorno e moneta dell'universo: i posti in classifica delle misure (zero se la misura manca) e il rendimento del giorno dopo."""
    ts, js = np.nonzero(d["O"])
    nomi = [k for k in f if k not in FUORI]
    X = np.empty((len(ts), len(nomi)), dtype=np.float32)
    for k, n in enumerate(nomi):
        X[:, k] = np.nan_to_num(rango(f[n], d["O"]))[ts, js]
    return {"ts": ts, "js": js, "X": X, "nomi": nomi, "y": obiettivo(d, f)[ts, js]}


def obiettivo(d: dict, f: dict) -> np.ndarray:
    """Rendimento del giorno dopo, funding compreso, tolta la media del giorno, diviso la volatilità e tagliato a 4."""
    tot = np.nan_to_num(d["LR"]) - np.nan_to_num(d["funding"])
    y = np.full_like(tot, np.nan)
    y[:-1] = tot[1:]
    y = np.where(d["O"], y, np.nan)
    y = np.clip((y - np.nanmean(y, 1, keepdims=True)) / f["vol30"], -4, 4)
    return y - np.nanmean(y, 1, keepdims=True)


def lineare(d: dict, tab: dict, lam: float = LAMBDA, mezza_vita: float | None = MEZZA_VITA_LINEARE, minimo: int = 120, colonne=None) -> np.ndarray:
    """Modello lineare rifatto ogni 30 giorni; alla chiusura del giorno t conosce i rendimenti fino al giorno t."""
    X = tab["X"] if colonne is None else tab["X"][:, colonne]
    K, T, P = X.shape[1], d["T"], np.full(d["U"].shape, np.nan)
    inizio = np.searchsorted(tab["ts"], np.arange(T + 1))
    dec = 1.0 if mezza_vita is None else 0.5 ** (1 / mezza_vita)
    G, B, n, co = np.zeros((K, K)), np.zeros(K), 0.0, None
    soglia = minimo * (1 if mezza_vita is None else min(1, mezza_vita / 365))
    for t in range(T):
        if t >= 1:
            a, z = inizio[t - 1], inizio[t]
            x, y = X[a:z].astype(float), tab["y"][a:z]
            ok = np.isfinite(y)
            G, B, n = G * dec, B * dec, n * dec
            if ok.sum() >= 15:
                x, y = x[ok], y[ok]
                G, B, n = G + x.T @ x / len(y), B + x.T @ y / len(y), n + 1
        if n >= soglia and (co is None or (t + d["t0"]) % OGNI == 0):
            co = np.linalg.solve(G / n + lam * np.eye(K) / 12, B / n)
        if co is not None:
            a, z = inizio[t], inizio[t + 1]
            P[t, tab["js"][a:z]] = X[a:z].astype(float) @ co
    return P


def alberi(d: dict, tab: dict, appoggio: Path | None = None, mezza_vita: float = MEZZA_VITA_ALBERI, colonne=None, nome: str = "alberi", **altro) -> np.ndarray:
    """Alberi rifatti ogni 30 giorni (giorno dall'epoca multiplo di 30), solo con i rendimenti già chiusi; ogni pezzo di 30 giorni si salva in ``appoggio``."""
    from sklearn.ensemble import HistGradientBoostingRegressor
    from threadpoolctl import threadpool_limits
    X = tab["X"] if colonne is None else tab["X"][:, colonne]
    ts, y, T = tab["ts"], tab["y"], d["T"]
    X = np.concatenate([X, stato(d)[ts]], 1)
    P, primo = np.full(d["U"].shape, np.nan), int((pd.Timestamp(PRIMO_ALBERO) - d["giorni"][0]).days)
    for t in range(primo - (primo + d["t0"]) % OGNI, T, OGNI):
        r = (ts >= max(t, primo)) & (ts < t + OGNI)
        if not r.any():
            continue
        file = appoggio / f"{nome}_{t + d['t0']}.npy" if appoggio else None
        if file is not None and file.exists() and len(p := np.load(file)) == r.sum():
            P[ts[r], tab["js"][r]] = p
            continue
        m = (ts <= t - 1) & np.isfinite(y)
        with threadpool_limits(2):
            mod = HistGradientBoostingRegressor(**{**ALBERI, **altro}).fit(X[m], y[m], sample_weight=0.5 ** ((t - ts[m]) / mezza_vita))
            p = mod.predict(X[r])
        P[ts[r], tab["js"][r]] = p
        if file is not None:
            np.save(file, p)
    return P


def formula(d: dict, f: dict, pesi: dict = FORMULA) -> np.ndarray:
    return np.where(d["O"], sum(p * np.nan_to_num(rango(f[k], d["O"])) for k, p in pesi.items()), np.nan)


# ---------------------------------------------------------------- dal punteggio ai pesi
def normale(P, m) -> np.ndarray:
    y = np.where(m & np.isfinite(P), P, np.nan)
    return np.nan_to_num((y - np.nanmean(y, 1, keepdims=True)) / np.nanstd(y, 1, keepdims=True))


def neutro(z, d, f, quali=NEUTRI) -> np.ndarray:
    """Toglie dal punteggio quello che farebbe scommettere il portafoglio su grandezza, sensibilità al mercato e volatilità."""
    sd, o = f["vol30"], z.copy()
    car = [np.nan_to_num(rango(f[k], d["O"])) for k in quali]
    for t in range(d["T"]):
        i = np.flatnonzero(d["O"][t] & np.isfinite(sd[t]) & (sd[t] > 0))
        if len(i) < 20:
            continue
        A = np.stack([np.ones(len(i))] + [c[t, i] for c in car], 1) / sd[t, i][:, None]
        o[t, i] = z[t, i] - A @ np.linalg.lstsq(A, z[t, i], rcond=None)[0]
    return o


def pesi(z, d, f, tetto: float | None = None, zona: float | None = None) -> np.ndarray:
    """Peso = punteggio diviso volatilità, zero se il punteggio sta entro ``zona`` dalla media; metà conto comprata, metà venduta; nessuna moneta oltre ``tetto``."""
    sd, tetto, zona = f["vol30"], CONTO["tetto"] if tetto is None else tetto, CONTO["zona"] if zona is None else zona
    z = normale(np.where(d["O"], z, np.nan), d["O"])
    z = np.sign(z) * np.maximum(np.abs(z) - zona, 0)
    w = np.where(d["O"] & np.isfinite(sd) & (sd > 0), z, 0) / np.where(np.isfinite(sd) & (sd > 0), sd, 1)

    def meta(w):
        a, b = np.maximum(w, 0).sum(1, keepdims=True), np.maximum(-w, 0).sum(1, keepdims=True)
        return np.where((a > 0) & (b > 0), np.where(w > 0, w * 0.5 / np.where(a > 0, a, 1), w * 0.5 / np.where(b > 0, b, 1)), 0)
    w = np.where(((w > 0).sum(1) >= 5)[:, None] & ((w < 0).sum(1) >= 5)[:, None], w, 0)
    w = meta(w)
    for _ in range(5):
        w = meta(np.clip(w, -tetto, tetto))
    return np.clip(w, -tetto * 1.25, tetto * 1.25)


def volatilita_attesa(W, d, n: int = 60) -> np.ndarray:
    """Quanto si sarebbe mosso al giorno il portafoglio di oggi negli ultimi ``n`` giorni."""
    o, R = np.full(d["T"], np.nan), np.nan_to_num(d["R"])
    for t in range(n, d["T"]):
        i = np.flatnonzero(W[t])
        if len(i) > 5:
            o[t] = (R[t - n + 1:t + 1][:, i] @ W[t, i]).std()
    return o


@njit(cache=True)
def _segue(W, R, viva, sg, costo, kappa, ciechi, massimo):
    T, N = W.shape
    o, w = np.zeros((T, N)), np.zeros(N)
    for t in range(T):
        if t > 0:
            g = (w * R[t]).sum()
            w = w * (1 + R[t]) / (1 + g)
        if ciechi[t]:                          # il premio manca quasi a tutte: si tengono le posizioni
            o[t] = w
            continue
        u, G = W[t], np.abs(W[t]).sum()
        if G == 0:
            w = np.zeros(N)
            continue
        s, b, pende, S_ = np.zeros(N), np.zeros(N), np.zeros(N), 0.0
        for j in range(N):
            if not viva[t, j]:
                w[j] = 0.0
            if u[j] != 0 or w[j] != 0:
                s[j] = sg[t, j] if sg[t, j] > 0 else 0.05
                S_ += 0.8 / s[j]
        for j in range(N):
            if s[j] > 0:
                pende[j] = G / (S_ * s[j] ** 2)
                b[j] = costo[j] * pende[j] / kappa
        lo, hi, n = -5 * costo.max() / kappa - 0.02, 5 * costo.max() / kappa + 0.02, w
        for _ in range(40):                    # il comune spostamento che tiene uguali comprate e vendute
            mu = (lo + hi) / 2
            n = np.where(s > 0, np.minimum(np.maximum(w, u - mu * pende - b), u - mu * pende + b), 0.0)
            if n.sum() > 0:
                lo = mu
            else:
                hi = mu
        w = n / max(1.0, np.abs(n).sum() / massimo)
        o[t] = w
    return o


def segue(W, d, f, kappa: float | None = None) -> np.ndarray:
    """La zona di non scambio: ogni moneta si sposta solo fino al bordo di una fascia intorno al peso voluto, larga quanto il costo diviso la varianza.
    Con poco movimento la fascia si allarga da sola e si scambia meno."""
    return _segue(np.nan_to_num(W), np.nan_to_num(d["R"]), d["viva"], np.nan_to_num(f["vol30"]), d["costo"], CONTO["banda"] if kappa is None else kappa, d["ciechi"], CONTO["leva_massima"])


def portafoglio(ricetta: str, d: dict, f: dict, tab: dict | None = None, appoggio: Path | None = None) -> np.ndarray:
    """I pesi voluti alla chiusura di ogni giorno, leva compresa."""
    fonti, z = RICETTE[ricetta]["fonti"], np.zeros(d["U"].shape)
    ok = np.ones(d["T"], bool)             # un giorno conta solo quando tutte le fonti della ricetta danno un punteggio
    for k, p in fonti.items():
        P = formula(d, f) if k == "formula" else lineare(d, tab) if k == "lineare" else np.mean([alberi(d, tab, appoggio, nome=f"alberi_{s}", random_state=s) for s in SEMI_ALBERI], axis=0)
        ok &= np.isfinite(P).any(1)
        z += p * normale(P, d["O"])
    return dal_punteggio(np.where(ok[:, None], z, 0), d, f, RICETTE[ricetta]["volatilita"])


def dal_punteggio(z, d: dict, f: dict, volatilita: float = 0.45) -> np.ndarray:
    """Dal punteggio ai pesi: neutralità, pesi, leva per la volatilità annua voluta (al massimo 3 volte il conto), zona di non scambio."""
    W = pesi(neutro(z, d, f), d, f)
    v = volatilita_attesa(W, d)
    leva = np.minimum(CONTO["leva_massima"], volatilita / np.sqrt(365) / np.where(v > 0, v, np.inf))
    return segue(W * np.nan_to_num(leva)[:, None], d, f)


# ---------------------------------------------------------------- il conto
def minimi(simboli) -> tuple:
    filtri = json.loads((RADICE / "research" / "src" / "minimi_binance.json").read_text(encoding="utf-8"))["filtri"]
    passo, minimo = np.zeros(len(simboli)), np.full(len(simboli), 5.0)
    for j, s in enumerate(simboli):
        x = filtri.get(s.partition("_prima_del_")[0])
        if x:
            passo[j], minimo[j] = x["passo"], max(5.0, x["valore_minimo"])
    return passo, minimo


@njit(cache=True)
def _segna(op, n, giorno, moneta, lato, giorni, guadagno, valore):
    op[n, 0], op[n, 1], op[n, 2], op[n, 3], op[n, 4], op[n, 5] = giorno, moneta, lato, giorni, guadagno, valore
    return n + 1


@njit(cache=True)
def _conto(W, px, cl, hf, viva, passo, minn, co, ho, hl, hh, hc, cap, da, a_, prot, slitta, freno_da, freno):
    N = W.shape[1]
    T = W.shape[0]
    q, cash, picco = np.zeros(N), cap, cap
    eq, peg, eqh = np.full(T, cap), np.full(T, cap), np.full(T * 24, cap)
    g = np.zeros((T, 9))           # spese, funding, scambiato, lordo, netto, guadagno comprate, guadagno vendute, peso più grande, freno
    op = np.zeros((400000, 6))     # giorno d'uscita, moneta, lato, giorni, guadagno in USDT, valore massimo
    nop, ini, gua, vmax = 0, np.zeros(N), np.zeros(N), np.zeros(N)
    saltati = fatti = protezioni = 0
    for t in range(da, a_ + 1):
        e0 = cash
        for j in range(N):
            if q[j] != 0:
                e0 += q[j] * px[t, j]
        if e0 <= 0:
            eq[t:], peg[t:], eqh[t * 24:] = 0, 0, 0
            break
        picco = max(picco, e0)
        k = freno if 1 - e0 / picco > freno_da else 1.0
        g[t, 8] = k
        for fase in range(2):                              # prima uscite e riduzioni, poi aperture
            for j in range(N):
                p = px[t, j]
                if not viva[t, j] or not p > 0:
                    continue
                tg = k * W[t - 1, j] * e0 / p
                if passo[j] > 0:
                    tg = np.sign(tg) * np.floor(round(abs(tg) / passo[j], 9)) * passo[j]
                if tg != 0 and abs(tg) * p < 5.0:
                    if fase == 1 and q[j] == 0:
                        saltati += 1
                    tg = 0.0
                dq = tg - q[j]
                if abs(dq) * p < 1e-9:
                    continue
                if fase == 0 and not ((abs(tg) < abs(q[j]) and tg * q[j] >= 0) or tg * q[j] < 0):
                    continue
                chiude = q[j] != 0 and (tg == 0 or tg * q[j] < 0)
                if chiude:
                    v = abs(q[j]) * p
                    cash += q[j] * p - v * co[j]
                    g[t, 0] += v * co[j]; g[t, 2] += v; gua[j] -= v * co[j]; fatti += 1
                    if nop < len(op):
                        nop = _segna(op, nop, t, j, np.sign(q[j]), t - ini[j], gua[j], vmax[j])
                    q[j] = 0.0
                    if tg == 0:
                        continue
                    if abs(tg) * p < minn[j]:
                        saltati += 1
                        continue
                    if fase == 0:
                        continue
                    dq = tg
                elif abs(dq) * p < minn[j]:
                    saltati += 1
                    continue
                if q[j] == 0:
                    ini[j], gua[j], vmax[j] = t, 0.0, 0.0
                v = abs(dq) * p
                cash -= dq * p + v * co[j]
                g[t, 0] += v * co[j]; g[t, 2] += v; gua[j] -= v * co[j]; fatti += 1
                q[j] = tg
                vmax[j] = max(vmax[j], abs(tg) * p)
        for j in range(N):
            if q[j] != 0:
                x = q[j] * px[t, j] / e0
                g[t, 3] += abs(x); g[t, 4] += x; g[t, 7] = max(g[t, 7], abs(x))
        peggio = 1e18
        for h in range(24):
            a = t * 24 + h
            for j in range(N):                             # protezione delle vendute: il prezzo tocca +40% dall'apertura del giorno
                if q[j] < 0 and prot > 0 and hh[a, j] >= px[t, j] * (1 + prot):
                    p = max(px[t, j] * (1 + prot), ho[a, j]) * (1 + slitta)
                    v = -q[j] * p
                    cash += q[j] * p - v * co[j]
                    u = q[j] * (p - px[t, j])
                    g[t, 0] += v * co[j]; g[t, 2] += v; g[t, 6] += u / e0; gua[j] += u - v * co[j]; protezioni += 1
                    if nop < len(op):
                        nop = _segna(op, nop, t, j, -1.0, t - ini[j], gua[j], vmax[j])
                    q[j] = 0.0
            x = y = cash
            for j in range(N):
                if q[j] != 0:
                    x += q[j] * (hl[a, j] if q[j] > 0 else hh[a, j])
                    if t < a_ or h < 23:                   # il regolamento della mezzanotte finale è già fuori
                        u = -q[j] * hf[a, j]
                        cash += u; y += u; g[t, 1] += u; gua[j] += u
                        g[t, 5 if q[j] > 0 else 6] += u / e0
                    y += q[j] * hc[a, j]
            peggio = min(peggio, x)
            eqh[a] = y
        peg[t] = peggio
        e = cash
        for j in range(N):
            if q[j] == 0:
                continue
            u = q[j] * (cl[t, j] - px[t, j])
            g[t, 5 if q[j] > 0 else 6] += u / e0
            prossimo = px[t + 1, j] if t + 1 < T else cl[t, j]
            fine = t == a_ or not viva[t + 1:min(t + 8, T), j].any()
            gua[j] += q[j] * ((cl[t, j] if fine else prossimo) - px[t, j])
            if fine:                                       # contratto finito o ultimo giorno: chiude all'ultima chiusura
                v = abs(q[j]) * cl[t, j]
                cash += q[j] * cl[t, j] - v * co[j]
                g[t, 0] += v * co[j]; g[t, 2] += v; gua[j] -= v * co[j]; fatti += 1
                if nop < len(op):
                    nop = _segna(op, nop, t, j, np.sign(q[j]), t + 1 - ini[j], gua[j], vmax[j])
                q[j] = 0.0
        e = cash
        for j in range(N):
            if q[j] != 0:
                e += q[j] * cl[t, j]
        eq[t] = e
    return eq, peg, eqh, g, op[:nop], saltati, fatti, protezioni


def conto(W, d: dict, cap: float = 1000.0, dal: str = INIZIO, al: str | None = None, costo=None, ore_dopo: int = 0, protezione: float | None = None,
          slitta: float = 0.001, freno: bool = True) -> dict:
    """Il conto vero: quantità intere, minimi, funding uno per uno, spese su ogni ordine, protezione delle vendute, freno dopo una discesa del 15%."""
    gg = d["giorni"]
    da, a_ = int(np.flatnonzero(gg >= dal)[0]), int(np.flatnonzero(gg <= (al or str(gg[-1])))[-1])
    pieno = lambda x: pd.DataFrame(x.astype(float)).ffill().to_numpy()
    hc = pieno(d["h_close"])
    apri = np.where(d["viva"] & np.isfinite(d["open"]), d["open"], np.nan)
    px = np.where(np.isfinite(apri), apri, d["Cf"])
    if ore_dopo:
        px = hc[np.arange(d["T"]) * 24 + ore_dopo - 1]
    vale = lambda k: np.where(np.isfinite(d[k]), d[k], hc).astype(float)
    passo, minn = minimi(d["S"])
    r = _conto(np.nan_to_num(W), px, d["Cf"], d["h_funding"].astype(float), d["viva"], passo, minn, d["costo"] if costo is None else np.full(d["N"], costo), vale("h_open"),
               vale("h_low"), vale("h_high"), hc, cap, da, a_, CONTO["protezione_vendute"] if protezione is None else protezione, slitta, CONTO["freno_da"] if freno else 9.0, CONTO["freno"])
    eq, peg, eqh, g, op, saltati, fatti, prot = r
    s = slice(da, a_ + 1)
    prima = np.r_[cap, eq[da:a_]]
    cima = np.maximum.accumulate(np.r_[cap, eq[s]])[:-1]
    e_ore = eqh[da * 24:(a_ + 1) * 24]
    giorno = pd.DataFrame({"giorno": np.arange(da, a_ + 1) + d["t0"], "netto": np.where(prima > 0, eq[s] / np.where(prima > 0, prima, 1) - 1, 0), "spese": g[s, 0] / prima, "funding": g[s, 1] / prima,
                           "scambiato": g[s, 2] / prima, "lordo_posizioni": g[s, 3], "netto_posizioni": g[s, 4], "comprate": g[s, 5], "vendute": g[s, 6], "peso_massimo": g[s, 7], "freno": g[s, 8]})
    o = pd.DataFrame(op, columns=["giorno", "moneta", "lato", "giorni", "guadagno", "valore"])
    o["giorno"] = o["giorno"].astype(int) + d["t0"]
    o["moneta"] = [d["S"][int(j)] for j in o["moneta"]]
    return {"giorni": giorno, "operazioni": o, "fine": float(eq[a_]), "discesa": float((1 - eq[s] / np.maximum(cima, eq[s])).max()),
            "discesa_ore": float((1 - e_ore / np.maximum.accumulate(np.r_[cap, e_ore])[1:]).max()), "discesa_prezzi_peggiori": float((1 - np.minimum(peg[s], eq[s]) / cima).max()),
            "saltati": int(saltati), "fatti": int(fatti), "protezioni": int(prot)}


def sharpe(x) -> float:
    return float(np.mean(x) / np.std(x) * np.sqrt(365)) if np.std(x) > 0 else 0.0


def settimane(giorno: pd.DataFrame) -> pd.DataFrame:
    """Settimane intere dal lunedì, ognuna il prodotto dei suoi giorni, dal 4 gennaio 2021."""
    lun = (giorno["giorno"] + 3) // 7 * 7 - 3
    s = (1 + giorno["netto"]).groupby(lun).agg(["prod", "size"])
    s = s[(s["size"] == 7) & (s.index >= 18631)]
    return pd.DataFrame({"settimana": s.index, "netto": s["prod"].to_numpy() - 1})


def riassunto(r: dict) -> dict:
    g, o = r["giorni"], r["operazioni"]
    anno = pd.to_datetime(g["giorno"] * 86400, unit="s").dt.year
    ao = pd.to_datetime(o["giorno"] * 86400, unit="s").dt.year
    out = {"sharpe": sharpe(g["netto"]), "fine": r["fine"], "discesa": r["discesa"], "discesa_ore": r["discesa_ore"], "discesa_prezzi_peggiori": r["discesa_prezzi_peggiori"],
           "saltati": r["saltati"], "fatti": r["fatti"], "protezioni": r["protezioni"], "anni": {}}
    for a, x in g.groupby(anno):
        y = o[ao == a]
        w = y["guadagno"] / y["valore"].where(y["valore"] > 0)
        out["anni"][int(a)] = {"composto": float((1 + x["netto"]).prod() - 1), "somma": float(x["netto"].sum()), "sharpe": sharpe(x["netto"]), "spese": float(x["spese"].sum()), "funding": float(x["funding"].sum()),
                               "comprate": float(x["comprate"].sum()), "vendute": float(x["vendute"].sum()), "scambiato": float(x["scambiato"].sum()), "lordo_medio": float(x["lordo_posizioni"].mean()),
                               "operazioni": int(len(y)), "vinte": float((w > 0).mean()), "vincita_media": float(w[w > 0].mean()), "perdita_media": float(w[w < 0].mean()), "durata_media": float(y["giorni"].mean()),
                               "giorno_peggiore": float(x["netto"].min()), "giorni_freno": int((x["freno"] < 1).sum())}
    return out


# ---------------------------------------------------------------- la ricerca: le famiglie di tentativi, tutte sugli anni 2020-2022
SEMESTRI = (("2020b", "2020-07-01", "2020-12-31"), ("2021a", "2021-01-01", "2021-06-30"), ("2021b", "2021-07-01", "2021-12-31"), ("2022a", "2022-01-01", "2022-06-30"), ("2022b", "2022-07-01", "2022-12-31"))


def veloce(W, d: dict) -> np.ndarray:
    """Il conto in fretta, senza minimi: pesi della sera prima, spese su quello che si scambia, funding, protezione delle vendute al 40%."""
    W, R, F = np.nan_to_num(W), np.nan_to_num(d["R"]), np.nan_to_num(d["funding"])
    corre = np.where(d["viva"], d["high"] / d["open"], 0) >= 1 + CONTO["protezione_vendute"]
    RV = np.where(corre, CONTO["protezione_vendute"] + 0.002, R)
    w = np.zeros_like(W)
    w[1:] = W[:-1]
    g = (np.maximum(w, 0) * R + np.minimum(w, 0) * RV).sum(1)
    portato = np.zeros_like(W)
    portato[1:] = w[:-1] * (1 + R[:-1]) / (1 + g[:-1, None])
    return g - (w * F).sum(1) - (np.abs(w - portato) * d["costo"]).sum(1)


def _voti(n, d) -> dict:
    g = d["giorni"]
    tutto = (g >= "2021-01-01") & (g <= "2022-12-31")
    return {"sharpe": sharpe(n[tutto]), "anno": float(n[tutto].mean() * 365), **{k: sharpe(n[(g >= a) & (g <= z)]) for k, a, z in SEMESTRI}}


def _quinti(x, m) -> np.ndarray:
    r = rango(x, m)
    a, b = (r > 0.3).astype(float), (r < -0.3).astype(float)
    na, nb = a.sum(1, keepdims=True), b.sum(1, keepdims=True)
    return np.where((na >= 5) & (nb >= 5), 0.5 * a / np.maximum(na, 1) - 0.5 * b / np.maximum(nb, 1), 0)


def cerca(famiglia: str, appoggio: Path | None = None) -> pd.DataFrame:
    """Rifà una famiglia di tentativi. Una riga per versione: Sharpe sul 2021-2022 e per semestre, con le spese."""
    d = carica("ricerca")
    f = misure(d)
    U, righe = d["O"], []
    pp = lambda z: dal_punteggio(z, d, f)
    if famiglia == "misure":                       # ogni misura da sola: il quinto alto contro il quinto basso, cinque durate, nei due versi
        for k, x in f.items():
            W = _quinti(x, U)
            for h in (1, 3, 7, 14, 28):
                w = _roll(W, h, "mean", 1)
                righe += [{"versione": f"{'+' if s > 0 else '-'}{k} {h} giorni", **_voti(veloce(s * w, d), d)} for s in (1, -1)]
    elif famiglia == "formula":                    # il punteggio a mano, una misura alla volta, scelto su un pezzo e riprovato sull'altro
        g, R = d["giorni"], {k: np.nan_to_num(rango(x, U)) for k, x in f.items()}
        pezzi = {"2021": (g.year == 2021), "2022": (g.year == 2022), "2021-2022": (g.year >= 2021)}
        for nome, dentro in pezzi.items():
            z, scelte = np.zeros(U.shape), []
            for _ in range(8):
                prova = sorted(((sharpe(veloce(pesi(np.where(U, z + s * x, 0), d, f), d)[dentro]), k, s) for k, x in R.items() for s in (-1, 1) if (k, s) not in scelte), reverse=True)
                z, scelte = z + prova[0][2] * R[prova[0][1]], scelte + [prova[0][1:]]
                righe.append({"versione": f"scelta sul {nome}: " + " ".join(("+" if s > 0 else "-") + k for k, s in scelte), "scelta_su": prova[0][0], **_voti(veloce(pesi(np.where(U, z, 0), d, f), d), d)})
        righe.append({"versione": "formula delle ricette", **_voti(veloce(pp(normale(formula(d, f), U)), d), d)})
    elif famiglia in ("lineare", "mescolati"):
        tab, volte = tabella(d, f), range(1) if famiglia == "lineare" else range(30)
        rng, inizio = np.random.default_rng(SEME), np.searchsorted(tab["ts"], np.arange(d["T"] + 1))
        for s in volte:
            X = tab["X"]
            if famiglia == "mescolati":            # ogni moneta riceve i segnali di un'altra, sempre la stessa: il legame si rompe, la durata dei segnali resta
                k1, k2, X = rng.permutation(d["N"]), rng.permutation(d["N"]), np.empty_like(tab["X"])
                for a, z in zip(inizio[:-1], inizio[1:]):
                    X[a + np.argsort(k1[tab["js"][a:z]])] = tab["X"][a + np.argsort(k2[tab["js"][a:z]])]
            for mv in (90.0, 180.0, 365.0, None) if famiglia == "lineare" else (180.0, 365.0, None):
                for lam in (0.1, 0.3, 1.0) if famiglia == "lineare" else (0.3, 1.0):
                    P = lineare(d, {**tab, "X": X}, lam, mv)
                    righe.append({"versione": f"{'giro ' + str(s + 1) + ' ' if famiglia == 'mescolati' else ''}memoria {mv} lambda {lam}", **_voti(veloce(pp(normale(P, U)), d), d)})
    elif famiglia == "alberi":                     # circa dieci minuti a versione
        tab = tabella(d, f)
        for nome, k in (("scelti", {}), ("piccoli", {"max_iter": 200, "max_leaf_nodes": 6}), ("enormi", {"max_iter": 400, "max_leaf_nodes": 31, "min_samples_leaf": 100}), ("memoria150", {"mezza_vita": 150.0}), ("memoria730", {"mezza_vita": 730.0}),
                        ("seme2", {"random_state": SEMI_ALBERI[1]})):
            righe.append({"versione": nome, **_voti(veloce(pp(normale(alberi(d, tab, appoggio, nome=f"ricerca_{nome}", **k), U)), d), d)})
    else:
        raise ValueError(famiglia)
    return pd.DataFrame(righe).sort_values("sharpe", ascending=False)


def _riga(nome, r) -> str:
    s = riassunto(r)
    return (f"{nome:28s} Sharpe {s['sharpe']:.2f} | " + ", ".join(f"{a} {v['composto'] * 100:+.0f}% ({v['sharpe']:.1f})" for a, v in s["anni"].items())
            + f" | discesa {s['discesa'] * 100:.0f}%, a ore {s['discesa_ore'] * 100:.0f}%, prezzi peggiori {s['discesa_prezzi_peggiori'] * 100:.0f}%")


def main(argv=None):
    p = argparse.ArgumentParser(description="Prova 384: le ricette congelate")
    p.add_argument("--ricetta", choices=[*RICETTE, "tutte"], default="tutte")
    p.add_argument("--fonte", choices=("ricerca", "sviluppo"), default="ricerca", help="«sviluppo» legge il 2023-2024: solo chi giudica")
    p.add_argument("--dal", default=INIZIO)
    p.add_argument("--al", default="2022-12-31")
    p.add_argument("--appoggio", default=None, help="cartella dove salvare le previsioni degli alberi, per ripartire")
    p.add_argument("--uscita", default=str(USCITA))
    p.add_argument("--controlli", action="store_true", help="anche 10.000 USDT, un'ora dopo, scarto 0,10%%, senza protezione e senza freno")
    p.add_argument("--ricerca", choices=("misure", "formula", "lineare", "alberi", "mescolati"), help="rifà una famiglia di tentativi, sempre e solo fino al 2022")
    a = p.parse_args(argv)
    appoggio = Path(a.appoggio) if a.appoggio else None
    if appoggio:
        appoggio.mkdir(parents=True, exist_ok=True)
    if a.ricerca:
        x = cerca(a.ricerca, appoggio)
        Path(a.uscita).mkdir(parents=True, exist_ok=True)
        x.round(4).to_csv(Path(a.uscita) / f"ricerca_famiglia_{a.ricerca}.csv", index=False)
        print(len(x), "versioni; le prime 12:\n" + x.head(12).round(2).to_string(index=False))
        return
    d = carica(a.fonte, a.al)
    f = misure(d)
    quali = list(RICETTE) if a.ricetta == "tutte" else [a.ricetta]
    tab = tabella(d, f) if any(set(RICETTE[r]["fonti"]) - {"formula"} for r in quali) else None
    anno = d["giorni"].year
    print("monete operate su quelle dell'universo, per anno:", {int(y): round(float(d["O"][anno == y].sum() / max(d["U"][anno == y].sum(), 1)), 3) for y in sorted(set(anno))}, "giorni senza premio:", [str(x.date()) for x in d["giorni"][d["ciechi"] & d["U"].any(1)]][:12])
    print(f"{a.fonte}: {d['giorni'][0].date()} - {d['giorni'][-1].date()}, {d['N']} monete, {len(f)} misure; senza ore {d['senza_ore']}, senza funding {d['senza_funding']}", flush=True)
    out = Path(a.uscita)
    out.mkdir(parents=True, exist_ok=True)
    pre = "ricerca_" if a.fonte == "ricerca" else ""
    for r in quali:
        W = portafoglio(r, d, f, tab, appoggio)
        x = conto(W, d, 1000.0, a.dal, a.al)
        print(_riga(f"{r} 1.000 USDT", x), flush=True)
        settimane(x["giorni"]).to_csv(out / f"{pre}settimane_{r}.csv", index=False)
        x["giorni"].to_csv(out / f"{pre}giorni_{r}.csv", index=False)
        x["operazioni"].to_csv(out / f"{pre}operazioni_{r}.csv.gz", index=False)
        tutto = {"principale": riassunto(x)}
        if a.controlli:
            for nome, k in (("10.000 USDT", {"cap": 10000.0}), ("un'ora dopo", {"ore_dopo": 1}), ("scarto 0,10%", {"costo": 0.0015}), ("senza protezione", {"protezione": 0.0}), ("senza freno", {"freno": False}),
                            ("protezione che scivola 5%", {"slitta": 0.05})):
                y = conto(W, d, **{"cap": 1000.0, "dal": a.dal, "al": a.al, **k})
                tutto[nome] = riassunto(y)
                print(_riga(f"{r} {nome}", y), flush=True)
        (out / f"{pre}riassunto_{r}.json").write_text(json.dumps(tutto, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
