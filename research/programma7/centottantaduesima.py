"""Prova 182 (CENTOTTANTADUESIMA.md, regole 73015cd + letture chiuse 70c00f9): la combinazione di indicatori migliore di ogni moneta,
scelta di nuovo ogni mese (A: finestra di 12 mesi, B: 6 mesi) e il controllo C (combinazione a caso, 20 estrazioni, seme 18200+n).

Uso:  python3 -m research.programma7.centottantaduesima prepara   (candele, segnali e serie giornaliere di ogni combinazione, in research/data/p7_182/)
      python3 -m research.programma7.centottantaduesima conto      (scelta mese per mese, A, B, C, esame, rapporto numerico)
Le letture delle regole sono nel RISULTATI_CENTOTTANTADUESIMA.md (ultima sezione).
"""
from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

from research.programma5.strumenti import motore5 as m5
from research.programma6 import dati as d6
from research.programma6 import quarta as qa
from research.programma6 import seconda as sc

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantaduesima"
DATA = QUI.parent / "data" / "p7_182"
ID = "centottantaduesima"
SEME = 18200
TAKER = 0.0005
N_MONETE, GIORNI_VOL, STORIA_MIN = 30, 90, 60
MIN_MONETE_PRIMO = 20
PESO = 1.0 / 30
N_ESTRAZIONI = 20
G0 = sc.giorno(2020, 1, 1)                 # primo giorno della griglia
GFINE = sc.giorno(2026, 12, 1)             # escluso: l'ultimo mese intero e' novembre 2026 (lettura 7)
ND = GFINE - G0
H0 = G0 * 24
T = ND * 24                                # ore con una posizione; serve anche l'apertura dell'ora dopo
INTERVALLI = (24, 4, 1)                    # prima 1 giorno, poi 4 ore, poi 1 ora (spareggio)
NOMI = ["media_9_21", "media_20_50", "media_50_200", "canale_20", "canale_55", "supertrend", "macd", "momento_20", "momento_60", "rsi",
        "bollinger", "tendenza_richiamo", "tendenza_macd", "rottura_volume"]
FAMIGLIA = ["medie", "medie", "medie", "canale", "canale", "supertrend", "macd", "momento", "momento", "rsi", "bollinger",
            "tendenza_richiamo", "tendenza_macd", "rottura_volume"]
NB = len(NOMI)                             # 14 per intervallo (lettura 10: la lista delle regole ne elenca 14, non 12)
NC = 2 * NB * len(INTERVALLI)              # 84 combinazioni per moneta


def nome_combo(c: int) -> str:
    iv, r = divmod(c, 2 * NB)
    lunga = r >= NB
    return f"{ {24: '1g', 4: '4h', 1: '1h'}[INTERVALLI[iv]] }_{NOMI[r % NB]}{'_lunga' if lunga else ''}"


def famiglia_combo(c: int) -> str:
    return FAMIGLIA[(c % (2 * NB)) % NB]


def intervallo_combo(c: int) -> int:
    return INTERVALLI[c // (2 * NB)]


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


# ---------------------------------------------------------------------------------------------------------------------------------
# candele a 1 ora con il volume (stessa unione di esecuzione.ore_di, lettura 1)
# ---------------------------------------------------------------------------------------------------------------------------------

def _ore_zip(base: str) -> pd.DataFrame:
    file = sorted((qa.DATI / base / "ore").glob("*.zip"))
    if not file:
        return pd.DataFrame()
    df = pd.concat([m5._csv_da_zip(p, m5.KLINE) for p in file], ignore_index=True)
    df["ora"] = m5._ms(df["open_time"]) // 3_600_000
    df = df.drop_duplicates("ora", keep="last").set_index("ora").sort_index()
    df = df[["open", "high", "low", "close", "volume"]].astype(float)
    return df.reindex(np.arange(df.index.min(), df.index.max() + 1))


def ore_con_volume(s: str) -> pd.DataFrame:
    base, _, al = sc.simbolo_base(s)
    b = d6.barre(base, "1h")
    z = _ore_zip(base)
    if b.empty:
        out = z
    else:
        out = b[["open", "high", "low", "close", "volume"]].astype(float).copy()
        out.index = (b["minuto"].to_numpy() // 60).astype(np.int64)
        if not z.empty:
            out = out.combine_first(z[["open", "high", "low", "close", "volume"]]).sort_index()
    return out if al is None or out.empty else out[out.index < al * 24]


# ---------------------------------------------------------------------------------------------------------------------------------
# indicatori e posizioni volute alla chiusura di ogni candela
# ---------------------------------------------------------------------------------------------------------------------------------

@njit(cache=True)
def _atr(h, l, c, n):
    m = len(c)
    out = np.full(m, np.nan)
    tr = np.empty(m)
    tr[0] = h[0] - l[0]
    for i in range(1, m):
        tr[i] = max(h[i] - l[i], abs(h[i] - c[i - 1]), abs(l[i] - c[i - 1]))
    if m < n:
        return out
    s = 0.0
    for i in range(n):
        s += tr[i]
    out[n - 1] = s / n
    for i in range(n, m):
        out[i] = (out[i - 1] * (n - 1) + tr[i]) / n
    return out


@njit(cache=True)
def _supertrend(h, l, c, n, mult):
    m = len(c)
    atr = _atr(h, l, c, n)
    pos = np.zeros(m, np.int8)
    if m <= n:
        return pos
    fu = np.nan
    fl = np.nan
    d = 0
    for i in range(n - 1, m):
        hl2 = (h[i] + l[i]) / 2
        bu = hl2 + mult * atr[i]
        bl = hl2 - mult * atr[i]
        if i == n - 1:
            fu, fl = bu, bl
            d = 1 if c[i] > hl2 else -1
        else:
            fu_p, fl_p = fu, fl
            fu = bu if (bu < fu_p or c[i - 1] > fu_p) else fu_p
            fl = bl if (bl > fl_p or c[i - 1] < fl_p) else fl_p
            if d == -1 and c[i] > fu_p:
                d = 1
            elif d == 1 and c[i] < fl_p:
                d = -1
        pos[i] = d
    return pos


@njit(cache=True)
def _isteresi(le, lx, se, sx):
    m = len(le)
    pos = np.zeros(m, np.int8)
    p = 0
    for i in range(m):
        if p == 1 and lx[i]:
            p = 0
        if p == -1 and sx[i]:
            p = 0
        if p == 0:
            if le[i]:
                p = 1
            elif se[i]:
                p = -1
        pos[i] = p
    return pos


def _ema(x, span):
    return pd.Series(x).ewm(span=span, adjust=False).mean().to_numpy()


def _rsi(c, n=14):
    d = np.diff(c, prepend=np.nan)
    su = pd.Series(np.where(d > 0, d, 0.0)).where(~np.isnan(d))
    giu = pd.Series(np.where(d < 0, -d, 0.0)).where(~np.isnan(d))
    mu = su.ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    md = giu.ewm(alpha=1 / n, adjust=False, min_periods=n).mean().to_numpy()
    with np.errstate(all="ignore"):
        rs = mu / md
        r = 100 - 100 / (1 + rs)
    r = np.where(md == 0, 100.0, r)
    r[np.isnan(mu)] = np.nan
    return r


def segnali(o, h, l, c, v) -> np.ndarray:
    """Le 28 posizioni voluta (14 lungo/corto + 14 solo lunghe) alla chiusura di ogni candela. Array (28, n) di int8. Prima del
    periodo di avvio dell'indicatore la posizione e' 0."""
    n = len(c)
    S = np.zeros((2 * NB, n), np.int8)
    if n < 3:
        return S
    ser_h, ser_l, ser_v = pd.Series(h), pd.Series(l), pd.Series(v)
    warm = np.arange(n)

    def segno(x):
        return np.sign(np.nan_to_num(x)).astype(np.int8)

    for k, (a, b) in enumerate(((9, 21), (20, 50), (50, 200))):
        s = segno(_ema(c, a) - _ema(c, b))
        s[warm < b] = 0
        S[k] = s
    for k, N in ((3, 20), (4, 55)):
        up = (c > ser_h.rolling(N).max().shift(1).to_numpy())
        dn = (c < ser_l.rolling(N).min().shift(1).to_numpy())
        S[k] = _isteresi(up, dn, dn, up)
    s = _supertrend(h, l, c, 10, 3.0)
    S[5] = s
    macd = _ema(c, 12) - _ema(c, 26)
    hist = macd - _ema(macd, 9)
    s = segno(hist)
    s[warm < 34] = 0
    S[6] = s
    for k, N in ((7, 20), (8, 60)):
        with np.errstate(all="ignore"):
            s = segno(c / pd.Series(c).shift(N).to_numpy() - 1)
        s[warm < N] = 0
        S[k] = s
    rsi = _rsi(c)
    with np.errstate(all="ignore"):
        S[9] = _isteresi(rsi < 30, rsi > 50, rsi > 70, rsi < 50)
        sma = pd.Series(c).rolling(20).mean().to_numpy()
        sd = pd.Series(c).rolling(20).std(ddof=0).to_numpy()
        S[10] = _isteresi(c < sma - 2 * sd, c >= sma, c > sma + 2 * sd, c <= sma)
        e200 = _ema(c, 200)
        ok200 = warm >= 200
        S[11] = _isteresi((c > e200) & (rsi < 35) & ok200, rsi > 55, (c < e200) & (rsi > 65) & ok200, rsi < 45)
        s = np.where((c > e200) & (hist > 0), 1, np.where((c < e200) & (hist < 0), -1, 0)).astype(np.int8)
        s[~ok200] = 0
        S[12] = s
        up = (c > ser_h.rolling(20).max().shift(1).to_numpy())
        dn = (c < ser_l.rolling(20).min().shift(1).to_numpy())
        vol = ser_v.to_numpy() > 1.5 * ser_v.rolling(20).mean().shift(1).to_numpy()
        S[13] = _isteresi(up & vol, dn, dn & vol, up)
    S[NB:] = np.maximum(S[:NB], 0)
    return S


# ---------------------------------------------------------------------------------------------------------------------------------
# preparazione
# ---------------------------------------------------------------------------------------------------------------------------------

def mesi_operabili() -> list:
    return [(a, m) for a in range(2021, 2027) for m in range(1, 13) if (a, m) <= (2026, 11)]


def universo(pan: dict) -> tuple:
    """Come la prova 171: le 30 monete con la media piu' alta del volume in USDT nei 90 giorni prima del primo del mese, con almeno
    60 giorni di storia. Restituisce (U [mesi, S] bool, mesi)."""
    V, C, t0 = pan["quote_volume"], pan["close"], pan["t0"]
    ok = np.isfinite(C)
    primo = np.where(ok.any(axis=0), ok.argmax(axis=0), 10 ** 9)
    mesi = mesi_operabili()
    U = np.zeros((len(mesi), C.shape[1]), bool)
    for k, (a, m) in enumerate(mesi):
        r0 = sc.giorno(a, m, 1) - t0
        with np.errstate(all="ignore"):
            media = np.nanmean(V[r0 - GIORNI_VOL:r0], axis=0)
        cand = np.flatnonzero(np.isfinite(media) & ((r0 - primo) >= STORIA_MIN))
        U[k, cand[np.argsort(-media[cand], kind="stable")][:N_MONETE]] = True
    return U, mesi


def regolamenti(pan: dict, s: str):
    base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
    arch, nuovi, _, _ = sc._regolamenti(base)
    d = pd.concat([arch, nuovi], ignore_index=True).drop_duplicates("ts").sort_values("ts")
    giorno = d["ts"].to_numpy(np.int64) // 86_400_000
    m = np.ones(len(d), bool)
    if dal is not None:
        m &= giorno >= dal
    if al is not None:
        m &= giorno < al
    d = d[m]
    return d["ts"].to_numpy(np.int64), d["tasso"].to_numpy(float)


def griglia(s: str):
    """Ore su una griglia comune (T+1 ore: serve l'apertura dell'ora dopo l'ultima). Dentro la vita della moneta le ore che mancano
    si riempiono con l'ultima chiusura (volume 0): lettura 11. Restituisce (O,H,L,C,V, prima ora, ultima ora, ore riempite) o None."""
    d = ore_con_volume(s)
    if d.empty:
        return None
    r = d.index.to_numpy(np.int64) - H0
    m = (r >= 0) & (r <= T)
    G = {k: np.full(T + 1, np.nan) for k in ("open", "high", "low", "close", "volume")}
    ok = d[["open", "high", "low", "close"]].notna().all(axis=1).to_numpy()
    mm = m & ok
    for k in G:
        G[k][r[mm]] = d[k].to_numpy(float)[mm]
    real = np.isfinite(G["close"])
    if not real.any():
        return None
    f, l = int(np.argmax(real)), int(len(real) - 1 - np.argmax(real[::-1]))
    vuoto = ~real
    vuoto[:f] = False
    vuoto[l + 1:] = False
    ult = pd.Series(G["close"]).ffill().to_numpy()
    for k in ("open", "high", "low", "close"):
        G[k] = np.where(vuoto, ult, G[k])
    G["volume"] = np.where(vuoto, 0.0, G["volume"])
    return G["open"], G["high"], G["low"], G["close"], G["volume"], f, l, vuoto


def posizioni_ore(O, H, L, C, V, f, l) -> np.ndarray:
    """P [NC, T] int8: la posizione tenuta in ogni ora (dall'apertura dell'ora all'apertura dell'ora dopo)."""
    P = np.zeros((NC, T), np.int8)
    for iv, k in enumerate(INTERVALLI):
        n = (T + 1) // k
        n = T // k
        def agg(x, fun):
            return fun(x[:T].reshape(n, k), axis=1)
        ok = np.isfinite(O[:T]) & np.isfinite(C[:T])
        ok = ok.reshape(n, k).all(axis=1)
        idx = np.flatnonzero(ok)
        if len(idx) < 5:
            continue
        a, b = idx[0], idx[-1]
        o = O[:T].reshape(n, k)[:, 0]
        c = C[:T].reshape(n, k)[:, -1]
        h = agg(H, np.max)
        lo = agg(L, np.min)
        v = agg(V, np.sum)
        sl = slice(a, b + 1)
        S = segnali(o[sl], h[sl], lo[sl], c[sl], v[sl])
        full = np.zeros((2 * NB, n), np.int8)
        full[:, sl] = S
        # il segnale alla chiusura della candela i vale dall'apertura della candela i+1
        ore = np.concatenate([np.zeros((2 * NB, k), np.int8), np.repeat(full, k, axis=1)], axis=1)[:, :T]
        P[iv * 2 * NB:(iv + 1) * 2 * NB] = ore
    return P


def serie_moneta(s: str, pan: dict) -> dict | None:
    g = griglia(s)
    if g is None:
        return None
    O, H, L, C, V, f, l, vuoto = g
    P = posizioni_ore(O, H, L, C, V, f, l)
    with np.errstate(all="ignore"):
        ret = O[1:] / O[:-1] - 1
    ret = np.where(np.isfinite(ret), ret, 0.0)[:T]
    ts, tasso = regolamenti(pan, s)
    fr = np.zeros(T)
    if len(ts):
        h = (ts - 1) // 3_600_000 - H0
        m = (h >= 0) & (h < T)
        np.add.at(fr, h[m], tasso[m])
    kc = TAKER + m5.scarto(s)
    Pf = P.astype(np.float64)
    prezzo = Pf * ret[None, :]
    fund = -Pf * fr[None, :]
    dP = np.abs(np.diff(Pf, axis=1, prepend=0.0))
    costo = dP * kc

    def giorni(x):
        return x.reshape(NC, ND, 24).sum(axis=2)
    gl = giorni(np.where(Pf > 0, prezzo + fund, 0.0))
    gs = giorni(np.where(Pf < 0, prezzo + fund, 0.0))
    fd = giorni(fund)
    cs = giorni(costo)
    net = gl + gs - cs
    pf = P[:, ::24].copy()
    pl = np.concatenate([np.zeros((NC, 1), np.int8), P[:, 23::24][:, :-1]], axis=1)
    # punteggi di ogni mese (lettura 5): Sharpe dei rendimenti giornalieri netti, combinazione fatta correre da sola
    S1 = np.concatenate([np.zeros((NC, 1)), np.cumsum(net, axis=1)], axis=1)
    S2 = np.concatenate([np.zeros((NC, 1)), np.cumsum(net ** 2, axis=1)], axis=1)
    mesi = mesi_operabili()
    punteggi = np.full((2, len(mesi), NC), np.nan, np.float32)
    for i, (a, m_) in enumerate(mesi):
        m0 = sc.giorno(a, m_, 1) - G0
        for w, mesi_w in enumerate((12, 6)):
            y, mm = a, m_ - mesi_w
            while mm < 1:
                mm += 12
                y -= 1
            w0 = sc.giorno(y, mm, 1) - G0
            n = m0 - w0
            if w0 < 0 or n < 2:
                continue
            s1, s2 = S1[:, m0] - S1[:, w0], S2[:, m0] - S2[:, w0]
            mu = s1 / n
            var = (s2 - n * mu ** 2) / (n - 1)
            with np.errstate(all="ignore"):
                sh = np.where(var > 1e-18, mu / np.sqrt(np.maximum(var, 1e-18)), 0.0)
            punteggi[w, i] = sh
    riemp_g = vuoto[:T].reshape(ND, 24).sum(axis=1).astype(np.int16)
    return {"net": net.astype(np.float32), "gl": gl.astype(np.float32), "gs": gs.astype(np.float32), "fd": fd.astype(np.float32),
            "pf": pf, "pl": pl, "k": kc, "f": f, "l": l, "punteggi": punteggi, "riempite": riemp_g}


def prepara() -> None:
    t0 = time.time()
    DATA.mkdir(parents=True, exist_ok=True)
    pan = sc.pannello()
    U, mesi = universo(pan)
    col = np.flatnonzero(U.any(axis=0))
    simboli = [pan["simboli"][j] for j in col]
    print(f"[prepara] monete nell'universo di almeno un mese: {len(col)}; mesi {len(mesi)}", flush=True)
    D = {"net": [], "gl": [], "gs": [], "fd": [], "pf": [], "pl": []}
    k, f, l, punt, riemp, ok = [], [], [], [], [], []
    for n, s in enumerate(simboli):
        r = serie_moneta(s, pan)
        if r is None:
            ok.append(False)
            for key in D:
                D[key].append(None)
            k.append(TAKER + m5.scarto(s)); f.append(-1); l.append(-1)
            punt.append(np.full((2, len(mesi), NC), np.nan, np.float32)); riemp.append(np.zeros(ND, np.int16))
            continue
        ok.append(True)
        for key in D:
            D[key].append(r[key])
        k.append(r["k"]); f.append(r["f"]); l.append(r["l"]); punt.append(r["punteggi"]); riemp.append(r["riempite"])
        if (n + 1) % 20 == 0:
            print(f"[prepara] {n + 1}/{len(simboli)} {time.time() - t0:.0f}s", flush=True)
    out = {}
    for key, dt in (("net", np.float32), ("gl", np.float32), ("gs", np.float32), ("fd", np.float32), ("pf", np.int8), ("pl", np.int8)):
        arr = np.zeros((len(simboli), NC, ND), dt)
        for i, a in enumerate(D[key]):
            if a is not None:
                arr[i] = a
        out[key] = arr
    np.savez(DATA / "cache.npz", **out, k=np.array(k), f=np.array(f), l=np.array(l), punteggi=np.array(punt), riempite=np.array(riemp),
             ok=np.array(ok), U=U[:, col], col=col)
    (DATA / "simboli.json").write_text(json.dumps({"simboli": simboli, "mesi": mesi}))
    print(f"[prepara] fatto in {time.time() - t0:.0f}s; coin con candele {sum(ok)}/{len(ok)}", flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "prepara":
        prepara()
    elif len(sys.argv) > 1 and sys.argv[1] == "conto":
        from research.programma7 import centottantaduesima_conto as cc
        raise SystemExit(cc.main())
    else:
        print(__doc__)
