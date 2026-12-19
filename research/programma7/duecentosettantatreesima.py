"""Prova 273 (DUECENTOSETTANTATREESIMA.md, regole 1cb8466): un agente che decide da solo quando uscire da ogni moneta di G1.
G1 al 300% nel motore orario della prova 257 (importato, non cambiato). Il motore con uscite per moneta e le candele delle posizioni sono
copiati dalla prova 272 (non importati: la 272 gira in parallelo e puo' cambiare), con la stessa contabilita' di spese e funding.

A: presa e stop a a*sigma e b*sigma (sigma = deviazione standard dei rendimenti giornalieri della moneta nei 30 giorni prima), 6x6 coppie.
B: alberi a gradiente che prevedono il resto della giornata della moneta nel verso della posizione, ogni ora 0-22; si chiude se il previsto e' sotto -c.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantatreesima
"""
from __future__ import annotations

import gzip
import io
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7
from research.programma7 import duecentocinquantottesima as m8

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantatreesima"
ID = "duecentosettantatreesima"
SEME = 273
AV = np.array([np.inf, 0.5, 1.0, 1.5, 2.0, 3.0])       # a e b in unita' di sigma; il primo e' «nessuno»
EXTRA_STOP = 0.0005
MAKER = 0.0002
NESSUNA = 99
SOGLIA = m7.SOGLIA_STOP
C_B1 = 0.0011
C_B2 = 0.0022
NOMI_F = ["guadagno", "massimo", "minimo", "distanza_dal_massimo", "rend_1h", "rend_3h", "volatilita_su_sigma", "volume_ieri_su_media", "funding_pagato_ultimo",
          "ore_al_prossimo_regolamento", "guadagno_bitcoin", "guadagno_conto", "lato", "peso", "ora"]


# ----------------------------------------------------------------------------------------------------------------- candele e tabelle
def costruisci_tabelle(cx, P):
    """Come la 272: per ogni giorno massimi e minimi orari dei rapporti al prezzo delle 00:00 di ogni moneta tenuta, nel verso della posizione."""
    giorni, simboli, ore = cx["giorni"], cx["simboli"], cx["ore"]
    nd = len(giorni)
    g0 = int(giorni[0])
    oraidx = np.arange(g0 * 24, (g0 + nd) * 24, dtype=np.int64)
    T = [dict(hi=np.ones((24, len(P["nz"][k]))), lo=np.ones((24, len(P["nz"][k]))), senza_candele=np.zeros(len(P["nz"][k]), bool)) for k in range(nd)]
    pos = [{int(j): q for q, j in enumerate(P["nz"][k])} for k in range(nd)]
    per_moneta = {}
    for k in range(nd):
        for j in P["nz"][k]:
            per_moneta.setdefault(int(j), []).append(k)
    for j, ks in per_moneta.items():
        b = ore(simboli[j])
        if b.empty:
            for k in ks:
                q = pos[k][j]
                T[k]["hi"][:, q] = P["C"][k][:, q]
                T[k]["lo"][:, q] = P["C"][k][:, q]
                T[k]["senza_candele"][q] = True
            continue
        hi_r = b["high"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        lo_r = b["low"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        cl_r = b["close"].reindex(oraidx).to_numpy(float).reshape(nd, 24)
        op_r = b["open"].reindex(oraidx).to_numpy(float).reshape(nd, 24)[:, 0]
        for k in ks:
            q = pos[k][j]
            o0 = op_r[k]
            c = P["C"][k][:, q]
            if (not np.isfinite(o0)) or (not np.isfinite(cl_r[k]).any()):
                T[k]["hi"][:, q] = c
                T[k]["lo"][:, q] = c
                T[k]["senza_candele"][q] = True
            else:
                T[k]["hi"][:, q] = np.where(np.isfinite(hi_r[k]), hi_r[k] / o0, c)
                T[k]["lo"][:, q] = np.where(np.isfinite(lo_r[k]), lo_r[k] / o0, c)
    for k in range(nd):
        w = P["w"][k]
        lungo = w > 0
        hi, lo = T[k]["hi"], T[k]["lo"]
        T[k]["fav"] = np.where(lungo[None, :], hi - 1, 1 - lo)
        T[k]["adv"] = np.where(lungo[None, :], lo - 1, 1 - hi)
        T[k]["lungo"] = lungo
    return T


def tabelle_A(T, P, sig):
    """Per ogni giorno e livello di a (e di b): l'ora del primo tocco (ore 0-22) di a*sigma a favore e di b*sigma contro."""
    for k in range(len(T)):
        nz = P["nz"][k]
        s = sig[k, nz]
        fav, adv = T[k]["fav"][:23], T[k]["adv"][:23]
        nq = len(nz)
        tp = np.full((nq, len(AV)), NESSUNA, dtype=int)
        sl = np.full((nq, len(AV)), NESSUNA, dtype=int)
        for i in range(1, len(AV)):
            with np.errstate(invalid="ignore"):
                m = fav >= AV[i] * s[None, :]
                tp[:, i] = np.where(m.any(axis=0), m.argmax(axis=0), NESSUNA)
                m = adv <= -AV[i] * s[None, :]
                sl[:, i] = np.where(m.any(axis=0), m.argmax(axis=0), NESSUNA)
        T[k]["tpA"], T[k]["slA"], T[k]["sig"] = tp, sl, s


class Costi:
    """Costo per unita' di una variazione a ordine limite all'apertura di un giorno (come la 272 e `cinquantaseiesima.spese_a_limite`)."""

    def __init__(self, cx):
        from research.programma6 import cinquantaseiesima as cs
        self.cs, self.cx, self.cache = cs, cx, {}

    def __call__(self, j, giorno, compra):
        key = (j, giorno, compra)
        if key not in self.cache:
            cx = self.cx
            b = cx["ore"](cx["simboli"][j])
            ora = int(giorno) * 24
            if b.empty or ora not in b.index or ora + 1 not in b.index or not np.isfinite(b.loc[[ora, ora + 1]].to_numpy()).all():
                self.cache[key] = float(cx["costo"][j])
            else:
                self.cache[key] = float(self.cs.costo_limite(b.loc[ora, "open"], b.loc[ora, "high"], b.loc[ora, "low"], b.loc[ora + 1, "open"], compra, cx["costo"][j])[0])
        return self.cache[key]


# ----------------------------------------------------------------------------------------------------------------- il motore con uscite
def simula5(P, T, cx, D, costi, esc, stop=True):
    """G1 con uscite per moneta. esc(k, nz, w, C, T_k) -> None oppure (eh, lev, rate, e_stop): ora di uscita (NESSUNA = resta), prezzo di uscita
    in rapporto alle 00:00, costo per unita' di valore, True se e' uno stop (per i conti). Contabilita' identica a `simula4` della 272."""
    H, n = 24, P["n"]
    day0, costo = P["day0"], P["costo"]
    R0 = np.nan_to_num(cx["R"])
    F = np.nan_to_num(cx["F"])
    cap, massimo, cap_fase, fuori_fino, piatto = 1.0, 1.0, 1.0, -1, False
    E = np.zeros(n)
    Xh = np.zeros(n * H)
    spese_g = np.zeros(n)
    attivo = np.zeros(n, bool)
    eventi, uscite = [], []
    chiuse_ieri = None
    n_tp = n_sl = n_ex = 0
    ex_giorno = np.zeros(n, int)
    for k in range(n):
        base = k * H
        if k < fuori_fino:
            Xh[base:base + H] = cap
            E[k] = cap
            chiuse_ieri = None
            continue
        if k == fuori_fino:
            cap_fase, massimo, piatto = cap, cap, True
        attivo[k] = True
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        if piatto and k > 0:
            spseg = P["apertura"](k)
            corr = 0.0
        else:
            spseg = P["sp_n"][k]
            corr = 0.0
            if chiuse_ieri is not None and len(chiuse_ieri):
                for g in chiuse_ieri:
                    q = int(np.searchsorted(nz, g))
                    wk = float(w[q]) if q < len(nz) and nz[q] == g else 0.0
                    if wk != 0.0:
                        corr += abs(wk) * costi(int(g), day0[k], wk > 0)
                    d = float(D[k, g])
                    if d != 0.0:
                        corr -= abs(d) * costi(int(g), day0[k], d > 0)
            spseg = spseg + corr
        piatto = False
        chiuse_ieri = None
        r_esc = esc(k, nz, w, C, T[k])
        if r_esc is None:
            eh = np.full(len(nz), NESSUNA)
        else:
            eh, lev, rate, e_stop = r_esc
        usc = eh < NESSUNA
        run_max = massimo
        capS = cap
        if usc.any():
            costo_q = np.abs(w) * lev * rate
            Cm = C.copy()
            costcum = np.zeros(24)
            for q in np.flatnonzero(usc):
                Cm[eh[q]:, q] = lev[q]
                costcum[eh[q]:] += costo_q[q]
            V = 1 + (Cm - 1) @ w - spseg - costcum
        else:
            V = 1 + (C - 1) @ w - spseg
        ev = None
        for t in range(H):
            v = capS * V[t]
            run_max = max(run_max, v)
            Xh[base + t] = v
            if stop and v <= max(SOGLIA * run_max, SOGLIA * cap_fase):
                ev = t
                break
        if ev is None:
            if usc.any():
                fq = w * F[k, nz]
                adj = float((w[usc] * ((lev[usc] - 1) - R0[k, nz][usc]) - costo_q[usc] + fq[usc] * (1 - (eh[usc] + 1) / 24)).sum())
                r = P["lordo"][k] - spseg - P["fund"][k] + adj
                chiuse_ieri = nz[usc]
                n_tp += int((usc & ~e_stop).sum())
                n_sl += int((usc & e_stop).sum())
                n_ex += int(usc.sum())
                ex_giorno[k] = int(usc.sum())
                uscite.append((int(day0[k]), int(usc.sum())))
                spese_g[k] = spseg + float(costo_q[usc].sum())
            else:
                r = P["lordo"][k] - spseg - P["fund"][k]
                spese_g[k] = spseg
            cap = capS * (1 + r)
            massimo = max(run_max, cap)
            E[k] = cap
            continue
        t = ev
        if usc.any():
            aperte = ~(usc & (eh <= t))
            chius = float((np.abs(w[aperte]) * C[t][aperte] * costo[nz][aperte]).sum())
            fq = w * F[k, nz]
            f = float((fq * (np.minimum(eh, t) + 1) / 24).sum())
            ex_t = int((usc & (eh <= t)).sum())
            n_ex += ex_t
            ex_giorno[k] = ex_t
        else:
            chius = float((np.abs(w) * C[t] * costo[nz]).sum())
            f = P["fund"][k] * (t + 1) / H
        spese_g[k] = spseg + float(costcum[t] if usc.any() else 0.0) + chius
        r = (V[t] - 1) - f - chius
        cap = capS * (1 + r)
        E[k] = cap
        Xh[base + t + 1:base + H] = cap
        fuori_fino = int(np.searchsorted(day0, m7.lun_ok(int(day0[k]) + 3), side="left"))
        eventi.append({"giorno": int(day0[k]), "ora": t, "conto_dopo": float(cap)})
    return {"E": E, "Xh": Xh, "eventi": eventi, "uscite": uscite, "tp": n_tp, "sl": n_sl, "n_uscite": n_ex, "spese_g": spese_g, "attivo": attivo, "ex_giorno": ex_giorno}


def esc_A(T, sig_unused, ia_ib_di_giorno, day0, costo):
    def f(k, nz, w, C, Tk):
        a, b = ia_ib_di_giorno(int(day0[k]))
        if a == 0 and b == 0:
            return None
        tpf, slf = Tk["tpA"][:, a], Tk["slA"][:, b]
        eh = np.minimum(tpf, slf)
        e_stop = (eh < NESSUNA) & (slf <= tpf)
        s = Tk["sig"]
        lungo = Tk["lungo"]
        with np.errstate(invalid="ignore"):
            lev = np.where(e_stop, np.where(lungo, 1 - AV[b] * s, 1 + AV[b] * s), np.where(lungo, 1 + AV[a] * s, 1 - AV[a] * s))
        rate = np.where(e_stop, costo[nz] + EXTRA_STOP, MAKER)
        return eh, lev, rate, e_stop
    return f


def esc_B(pred_giorno, c, costo):
    """pred_giorno[k] = matrice (23, nq) del resto previsto di ogni moneta (NaN = nessuna previsione); si chiude alla prima ora con previsto < -c."""
    def f(k, nz, w, C, Tk):
        pr = pred_giorno[k]
        if pr is None:
            return None
        m = pr < -c
        if not m.any():
            return None
        eh = np.where(m.any(axis=0), m.argmax(axis=0), NESSUNA)
        lev = C[np.minimum(eh, 23), np.arange(len(nz))]
        return eh, lev, costo[nz], np.zeros(len(nz), bool)
    return f


# ----------------------------------------------------------------------------------------------------------------- informazioni di B
def livello_dati(close, qv, fund, idx):
    """Per ogni giorno k (indice m = idx[k] nel pannello), solo con dati dei giorni prima di m: sigma a 30 giorni, volume di ieri su media dei 30 giorni prima,
    funding di ieri diviso 3 (un regolamento medio)."""
    from research.programma6 import ottava as ot
    sig = ot.sigma_30({"close": close}, idx)
    vx = np.full((len(idx), close.shape[1]), np.nan)
    fp = np.zeros((len(idx), close.shape[1]))
    for k, m in enumerate(idx):
        if m >= 31:
            with np.errstate(all="ignore"):
                med = np.nanmean(qv[m - 31:m - 1], axis=0)
                vx[k] = np.where(med > 0, qv[m - 1] / med, np.nan)
        if m >= 1:
            fp[k] = np.nan_to_num(fund[m - 1]) / 3
    return sig, vx, fp


def info_giorno(C, fav, adv, w, s, sig, vx, fp, btcr):
    """Le 15 informazioni di ogni moneta alla chiusura di ogni ora 0-22 (righe h*nq + q): usano solo le righe fino all'ora h."""
    nq = C.shape[1]
    Cc = C[:23]
    gain = (Cc - 1) * s
    mx = np.maximum.accumulate(fav[:23], axis=0)
    mn = np.minimum.accumulate(adv[:23], axis=0)
    prev = np.vstack([np.ones((1, nq)), Cc[:22]])
    prev3 = np.vstack([np.ones((3, nq)), Cc[:20]])
    r1 = (Cc / prev - 1) * s
    r3 = (Cc / prev3 - 1) * s
    with np.errstate(all="ignore"):
        vol = np.sqrt(np.cumsum(np.log(Cc / prev) ** 2, axis=0)) / sig[None, :]
    h = np.arange(23)[:, None] * np.ones((1, nq))
    nxt = 8 - ((h + 1) % 8)
    btc = (btcr[:23] - 1)[:, None] * np.ones((1, nq))
    conto = ((Cc - 1) @ w)[:, None] * np.ones((1, nq))
    cols = [gain, mx, mn, mx - gain, r1, r3, vol, np.ones((23, 1)) * vx[None, :], np.ones((23, 1)) * (s * fp)[None, :], nxt, btc, conto,
            np.ones((23, 1)) * s[None, :], np.ones((23, 1)) * np.abs(w)[None, :], h]
    return np.stack([c.reshape(-1) for c in cols], axis=1).astype(np.float32)


def controllo_futuro(cx, P, T, rng, n_prove=40):
    """Le informazioni fino all'ora h non cambiano se si alterano i dati dopo h. Due parti: (1) le serie del giorno (candele, massimi, minimi, Bitcoin) con ore > h
    alterate a caso; (2) i livelli di giorno (sigma, volume di ieri, funding di ieri) con il pannello dal giorno stesso in poi alterato."""
    pan = cx["pan"]
    nd = len(cx["giorni"])
    idx = cx["giorni"] - pan["t0"]
    sig, vx, fp = livello_dati(pan["close"], pan["quote_volume"], pan["funding"], idx)
    btc_b = cx["ore"]("BTCUSDT")
    oraidx = np.arange(int(cx["giorni"][0]) * 24, (int(cx["giorni"][0]) + nd) * 24, dtype=np.int64)
    btc_c = btc_b["close"].reindex(oraidx).ffill().to_numpy(float).reshape(nd, 24)
    btc_o = btc_b["open"].reindex(oraidx).to_numpy(float).reshape(nd, 24)[:, 0]
    btcr_all = btc_c / btc_o[:, None]
    diff_max = 0.0
    ok = True
    for _ in range(n_prove):
        k = int(rng.integers(40, nd))
        nq = len(P["nz"][k])
        if nq == 0:
            continue
        h0 = int(rng.integers(0, 23))
        C, fav, adv, w = P["C"][k], T[k]["fav"], T[k]["adv"], P["w"][k]
        s = np.sign(w)
        a = info_giorno(C, fav, adv, w, s, sig[k, P["nz"][k]], vx[k, P["nz"][k]], fp[k, P["nz"][k]], btcr_all[k])
        C2, fav2, adv2, b2 = C.copy(), fav.copy(), adv.copy(), btcr_all[k].copy()
        C2[h0 + 1:] = rng.uniform(0.5, 1.5, C2[h0 + 1:].shape)
        fav2[h0 + 1:] = rng.uniform(-0.5, 1.0, fav2[h0 + 1:].shape)
        adv2[h0 + 1:] = rng.uniform(-1.0, 0.5, adv2[h0 + 1:].shape)
        b2[h0 + 1:] = rng.uniform(0.5, 1.5, b2[h0 + 1:].shape)
        bb = info_giorno(C2, fav2, adv2, w, s, sig[k, P["nz"][k]], vx[k, P["nz"][k]], fp[k, P["nz"][k]], b2)
        righe = (np.arange(23 * nq) // nq) <= h0
        d = np.nanmax(np.abs(a[righe] - bb[righe]))
        diff_max = max(diff_max, float(d))
        ok &= bool(np.array_equal(a[righe], bb[righe], equal_nan=True))
        # (2) i livelli di giorno con il pannello alterato dal giorno k in poi
        m = int(idx[k])
        c2, q2, f2 = pan["close"].copy(), pan["quote_volume"].copy(), pan["funding"].copy()
        for arr in (c2, q2, f2):
            arr[m:] = rng.uniform(0.1, 10.0, arr[m:].shape)
        sg2, vx2, fp2 = livello_dati(c2, q2, f2, idx[k:k + 1])
        ok &= bool(np.array_equal(sg2[0], sig[k], equal_nan=True) and np.array_equal(vx2[0], vx[k], equal_nan=True) and np.array_equal(fp2[0], fp[k]))
    return {"controlli": n_prove, "differenza_massima": diff_max, "regge": bool(ok)}, (sig, vx, fp, btcr_all)


def costruisci_dataset(cx, P, T, liv):
    sig, vx, fp, btcr = liv
    X, Y, G, Hh, Q, S = [], [], [], [], [], []
    off = []
    pos = 0
    for k in range(len(cx["giorni"])):
        nz, C, w = P["nz"][k], P["C"][k], P["w"][k]
        nq = len(nz)
        if nq == 0:
            off.append((pos, 0))
            continue
        s = np.sign(w)
        x = info_giorno(C, T[k]["fav"], T[k]["adv"], w, s, sig[k, nz], vx[k, nz], fp[k, nz], btcr[k])
        y = ((C[23][None, :] / C[:23] - 1) * s[None, :]).reshape(-1)
        X.append(x)
        Y.append(y.astype(np.float32))
        G.append(np.full(23 * nq, k, np.int32))
        Hh.append(np.repeat(np.arange(23), nq).astype(np.int8))
        Q.append(np.tile(np.arange(nq), 23).astype(np.int32))
        S.append(np.tile(T[k]["senza_candele"], 23))
        off.append((pos, 23 * nq))
        pos += 23 * nq
    return {"X": np.concatenate(X), "y": np.concatenate(Y), "k": np.concatenate(G), "h": np.concatenate(Hh), "q": np.concatenate(Q), "senza": np.concatenate(S), "off": off}


def previsione_B(DS, anno_giorno, Y, log):
    from sklearn.ensemble import HistGradientBoostingRegressor
    ak = anno_giorno[DS["k"]]
    tr = (ak < Y) & ~DS["senza"]
    te = ak == Y
    mod = HistGradientBoostingRegressor(max_depth=4, max_iter=300, learning_rate=0.05, early_stopping=False, random_state=SEME)
    mod.fit(DS["X"][tr], DS["y"][tr])
    pred = np.full(len(DS["y"]), np.nan, np.float32)
    pred[te] = mod.predict(DS["X"][te])
    log(f"[modello {Y}] allenato su {int(tr.sum())} righe, provato su {int(te.sum())}")
    return pred


def tabella_previsione(DS, pred, anno_giorno, Y, c):
    te = (anno_giorno[DS["k"]] == Y) & ~DS["senza"]
    df = pd.DataFrame({"k": DS["k"][te], "p": pred[te].astype(float), "v": DS["y"][te].astype(float)})
    rp = df.groupby("k")["p"].rank()
    rv = df.groupby("k")["v"].rank()
    df["rp"], df["rv"] = rp, rv
    g = df.groupby("k")
    mp, mv_ = g["rp"].transform("mean"), g["rv"].transform("mean")
    df["a"], df["b"], df["c2"] = (df["rp"] - mp) * (df["rv"] - mv_), (df["rp"] - mp) ** 2, (df["rv"] - mv_) ** 2
    s = df.groupby("k")[["a", "b", "c2"]].sum()
    cg = (s["a"] / np.sqrt(s["b"] * s["c2"])).dropna()
    t = float(cg.mean() / (cg.std(ddof=1) / math.sqrt(len(cg))))
    glob = float(df["p"].rank().corr(df["v"].rank()))
    df["quinto"] = pd.qcut(df["p"].rank(method="first"), 5, labels=False)
    q = df.groupby("quinto").agg(previsto=("p", "mean"), vero=("v", "mean"), righe=("v", "size"))
    return {"anno": Y, "righe": int(len(df)), "giorni": int(len(cg)), "correlazione_per_rango": glob, "correlazione_media_dei_giorni": float(cg.mean()), "t_giorni": t,
            "quinti_previsto": q["previsto"].tolist(), "quinti_vero": q["vero"].tolist(), "differenza_quinto5_meno_quinto1": float(q["vero"].iloc[-1] - q["vero"].iloc[0]),
            "quota_righe_sotto_meno_c1": float((df["p"] < -C_B1).mean()), "quota_righe_sotto_meno_c2": float((df["p"] < -C_B2).mean()),
            "vero_medio_delle_righe_sotto_meno_c1": float(df.loc[df["p"] < -C_B1, "v"].mean()) if (df["p"] < -C_B1).any() else None,
            "vero_medio_di_tutte": float(df["v"].mean())}


# ----------------------------------------------------------------------------------------------------------------- scelta di A
def csv_bytes(giorni, rg, E):
    b = io.StringIO()
    pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(b, index=False)
    return b.getvalue().encode()


def liscio(val, m=6):
    M = val.reshape(m, m)
    Pd = np.full((m + 2, m + 2), np.nan)
    Pd[1:-1, 1:-1] = M
    acc = np.zeros((m, m))
    cnt = np.zeros((m, m))
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            bl = Pd[1 + di:m + 1 + di, 1 + dj:m + 1 + dj]
            ok = np.isfinite(bl)
            acc += np.where(ok, bl, 0.0)
            cnt += ok
    return (acc / cnt).ravel()


def scegli(Es, Xs, n):
    """Come la 258 e la 272: composto lisciato sulle vicine, discesa non piu' profonda di quella senza regola; a parita' la coppia piu' larga."""
    comp = np.array([E[n - 1] for E in Es]) - 1
    dd = np.array([(np.concatenate([[1.0], X[:n * 24]]) / np.maximum.accumulate(np.concatenate([[1.0], X[:n * 24]])) - 1).min() for X in Xs])
    punt = liscio(np.log(np.maximum(1 + comp, 1e-12)))
    ok = dd >= dd[0] - 1e-12
    cand = np.flatnonzero(ok)
    a_w = np.repeat(AV, 6)
    b_w = np.tile(AV, 6)
    chiave = np.lexsort((b_w[cand], a_w[cand], np.round(punt[cand], 12)))
    return int(cand[chiave[-1]]), comp, dd, punt


def nome_coppia(i):
    a, b = divmod(i, 6)
    return [None if a == 0 else float(AV[a]), None if b == 0 else float(AV[b])]


def main() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma6 import cinquantunesima as cu
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = m7.commit()
    log = lambda x: print(x, flush=True)
    rng = np.random.default_rng(SEME)
    cx = m7.contesto()
    P = m7.periodi_G(cx, "G1")
    giorni = cx["giorni"]
    nd = len(giorni)
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    T = costruisci_tabelle(cx, P)
    D = cu.variazioni(cx["W"]["G1"] * m7.MM, cx["R"])
    costi = Costi(cx)
    costo = P["costo"]
    day0 = P["day0"]
    log(f"[pronto] {time.time() - t0:.0f}s")

    # ---------------- 1. controllo: nessuna uscita = base_G1 della 257, byte per byte
    s0 = simula5(P, T, cx, D, costi, lambda *a: None)
    rg0 = s0["E"] / np.concatenate([[1.0], s0["E"][:-1]]) - 1
    with gzip.open(m7.RIS / "base_G1.csv.gz", "rb") as f:
        ok0 = bool(f.read() == csv_bytes(giorni, rg0, s0["E"]))
    par = {"commit": cm, "nessuna_uscita_uguale_a_base_G1_257_byte_per_byte": ok0}
    prove.registra(ID, "controllo_base", {"controllo": "nessuna uscita contro base_G1 della 257"}, "giornaliera con candele a 1 ora", nd, par, "identica" if ok0 else "DIVERSA",
                   note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo base] {par}")
    if not ok0:
        (RIS / "controlli.json").write_text(json.dumps(par, indent=1))
        log("SENZA USCITE NON RIDA' LA BASE: mi fermo")
        return 1

    # ---------------- 2. controllo contro lo sguardo nel futuro
    cf, liv = controllo_futuro(cx, P, T, rng)
    par["sguardo_nel_futuro"] = cf
    prove.registra(ID, "controllo_futuro", {"controllo": "informazioni fino all'ora h invariate alterando i dati dopo h", "prove": cf["controlli"]}, "giornaliera con candele a 1 ora", nd, cf,
                   "regge" if cf["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[controllo futuro] {cf}")
    (RIS / "controlli.json").write_text(json.dumps(par, indent=1))
    if not cf["regge"]:
        log("LE INFORMAZIONI GUARDANO IL FUTURO: mi fermo")
        return 1
    sig = liv[0]
    tabelle_A(T, P, sig)

    # ---------------- 3. A: le 36 coppie su tutto il 2021-2024
    Es, Xs, runs = [], [], []
    for a in range(6):
        for b in range(6):
            s = simula5(P, T, cx, D, costi, esc_A(T, None, lambda g, a=a, b=b: (a, b), day0, costo))
            Es.append(s["E"])
            Xs.append(s["Xh"])
            runs.append(s)
            Ep = np.concatenate([[1.0], s["E"]])
            rgp = s["E"] / Ep[:-1] - 1
            X = np.concatenate([[1.0], s["Xh"]])
            sh = float(rgp.mean() / rgp.std(ddof=1) * math.sqrt(365))
            prove.registra(ID, f"A_coppia_a{a}_b{b}", {"a_sigma": None if a == 0 else float(AV[a]), "b_sigma": None if b == 0 else float(AV[b]), "periodo": "2021-01-04..2024-12-29",
                                                        "m": m7.MM}, "giornaliera con candele a 1 ora", nd,
                           {"composto": float(s["E"][-1] - 1), "sharpe_365": sh, "discesa_oraria": float((X / np.maximum.accumulate(X) - 1).min()), "uscite_presa": s["tp"], "uscite_stop": s["sl"],
                            "stop_conto_vero": len(s["eventi"])}, "cercata sul 2021-2024", note="la prova in avanti decide", seme=SEME, commit=cm)
    log(f"[36 coppie] {time.time() - t0:.0f}s")
    gi, comp, dd, punt = scegli(Es, Xs, nd)
    idxn = ["nessuna"] + [f"a{x:g}" for x in AV[1:]]
    colsn = ["nessuno"] + [f"b{x:g}" for x in AV[1:]]
    pd.DataFrame(comp.reshape(6, 6), index=idxn, columns=colsn).to_csv(RIS / "mappa_composto_36.csv")
    pd.DataFrame(dd.reshape(6, 6), index=idxn, columns=colsn).to_csv(RIS / "mappa_discesa_36.csv")
    scelte = {}
    for Y in (2022, 2023, 2024):
        n_pref = int((anno < Y).sum())
        g_, c_, d_, p_ = scegli(Es, Xs, n_pref)
        scelte[Y] = {"indice": g_, "coppia_a_b_in_sigma": nome_coppia(g_), "composto_sul_prima": float(c_[g_]), "discesa_sul_prima": float(d_[g_]),
                     "discesa_senza_regola_sul_prima": float(d_[0]), "composto_senza_regola_sul_prima": float(c_[0])}
        prove.registra(ID, f"A_scelta_{Y}", {"anno_applicato": Y, "scelta_su": f"2021-01-04..{Y - 1}-12-31"}, "scelta sugli anni prima", n_pref, scelte[Y], "scelta", seme=SEME, commit=cm)
        log(f"[scelta A {Y}] a,b = {scelte[Y]['coppia_a_b_in_sigma']} (composto prima {scelte[Y]['composto_sul_prima']:+.2f}, senza {scelte[Y]['composto_senza_regola_sul_prima']:+.2f})")
    epoca = {Y: (pd.Timestamp(f"{Y}-01-01") - pd.Timestamp("1970-01-01")).days for Y in (2022, 2023, 2024, 2025)}

    def coppia_giorno(g):
        for Y in (2022, 2023, 2024):
            if epoca[Y] <= g < epoca[Y + 1]:
                return divmod(scelte[Y]["indice"], 6)
        return (0, 0)
    sA = simula5(P, T, cx, D, costi, esc_A(T, None, coppia_giorno, day0, costo))

    # ---------------- 4. B: il modello per anno, la tabella della previsione, le due soglie
    DS = costruisci_dataset(cx, P, T, liv)
    log(f"[dataset] {len(DS['y'])} righe {time.time() - t0:.0f}s")
    anno_g = anno
    pred = np.full(len(DS["y"]), np.nan, np.float32)
    tab_prev = []
    for Y in (2022, 2023, 2024):
        p = previsione_B(DS, anno_g, Y, log)
        m_ = ~np.isnan(p)
        pred[m_] = p[m_]
        tp_ = tabella_previsione(DS, pred, anno_g, Y, C_B1)
        tab_prev.append(tp_)
        prove.registra(ID, f"B_previsione_{Y}", {"anno_provato": Y, "allenato_su": f"2021..{Y - 1}", "modello": "HistGradientBoostingRegressor profondita' 4, 300 alberi, passo 0,05, seme 273"},
                       "ore 0-22 di ogni moneta tenuta", tp_["righe"], tp_, "misura", seme=SEME, commit=cm)
        log(f"[previsione {Y}] rango {tp_['correlazione_per_rango']:+.4f} t {tp_['t_giorni']:.1f} quinti vero {[round(x * 100, 3) for x in tp_['quinti_vero']]}")
    pd.DataFrame(tab_prev).to_json(RIS / "tabella_previsione_B.json", orient="records", indent=1)
    pred_giorno = []
    for k in range(nd):
        o, n_ = DS["off"][k]
        if n_ == 0 or anno[k] < 2022:
            pred_giorno.append(None)
            continue
        nq = n_ // 23
        pr = pred[o:o + n_].reshape(23, nq).astype(float)
        pr[:, T[k]["senza_candele"]] = np.nan
        pred_giorno.append(pr)
    sB1 = simula5(P, T, cx, D, costi, esc_B(pred_giorno, C_B1, costo))
    sB2 = simula5(P, T, cx, D, costi, esc_B(pred_giorno, C_B2, costo))
    log(f"[B1 B2] {time.time() - t0:.0f}s")

    # ---------------- 5. le serie in avanti, il confronto con G1 com'e', l'esame
    i0 = int(np.flatnonzero(anno == 2022)[0])
    serie = {"A": sA, "B1": sB1, "B2": sB2, "senza_regola": s0}
    mm, rr, EE, wkk, lun = {}, {}, {}, {}, {}
    for nome, s in serie.items():
        s["chiusure"] = [{"giorno": g} for g, _ in s["uscite"]]
        mm[nome], rr[nome], EE[nome], wkk[nome], lun[nome] = m8.serie_in_avanti(s, giorni, i0)
        vault.controlla_serie(pd.Series(rr[nome], index=giorni[i0:]), "giorni")
        pd.DataFrame({"giorno": giorni[i0:], "rendimento": rr[nome], "capitale_fine_giorno": EE[nome]}).to_csv(RIS / f"giorni_avanti_{nome}.csv.gz", index=False)
    nuove, cand_ = {}, {}
    for v in ("A", "B", "C", "D"):
        f = pd.read_csv(m7.RIS / f"giorni_G1_{v}.csv.gz")
        Eall = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
        w_ = Eall[7::7] / Eall[:-7:7] - 1
        nuove[f"257 G1 {v}"] = pd.Series(w_, index=(giorni[0] + 7 * np.arange(len(w_))).astype(np.int64))
    for nome in ("A", "B1", "B2"):
        n_ = f"273 G1 {nome}"
        nuove[n_] = pd.Series(wkk[nome], index=lun[nome].astype(np.int64))
        cand_[n_] = {**te.numeri_settimana(nuove[n_]), "annuo": float(mm[nome]["rendimento_composto"]), "per_anno": mm[nome]["per_anno_composto"]}
    ex = ast.esame(nuove, cand_)
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=m7.conv))
    mb = mm["senza_regola"]
    esiti, ris = {}, {}
    ndf = len(giorni) - i0
    for nome in ("A", "B1", "B2"):
        mv = mm[nome]
        diff = pd.Series(wkk[nome] - wkk["senza_regola"])
        neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
        sdv = diff.std(ddof=1)
        tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
        iv = ex["candidate"][f"273 G1 {nome}"]["in_vigore"]
        p1 = bool(mv["sharpe_365"] >= mb["sharpe_365"] + 0.10 and mv["rendimento_composto"] > mb["rendimento_composto"])
        p2 = bool(mv["discesa_con_chiusure_orarie"] >= mb["discesa_con_chiusure_orarie"] - 1e-12)
        p3 = bool(all(x > 0 for x in mv["per_anno_composto"].values()))
        p4 = bool(iv["esito"] == "PROMETTENTE")
        esito = "promettente" if (p1 and p2 and p3 and p4) else "non promettente"
        s = serie[nome]
        attivi = s["attivo"][i0:]
        n_ex = int(s["ex_giorno"][i0:].sum())
        spese = float(s["spese_g"][i0:].sum())
        spese_b = float(s0["spese_g"][i0:].sum())
        ris[nome] = {"p1": p1, "p2": p2, "p3": p3, "p4": p4, "esito": esito, "con_regola": mv, "senza_regola": mb, "esame": iv, "diff_settimane_media": float(diff.mean()),
                     "diff_settimane_t_efficaci": tt, "uscite_totali": n_ex, "giorni_attivi": int(attivi.sum()), "monete_chiuse_al_giorno_sui_giorni_attivi": float(n_ex / max(1, attivi.sum())),
                     "monete_chiuse_al_giorno_su_tutti": float(n_ex / ndf), "monete_tenute_in_media_nei_giorni_attivi": float(np.mean([len(P["nz"][k]) for k in range(i0, nd) if s["attivo"][k]])),
                     "giorni_con_uscite": int((s["ex_giorno"][i0:] > 0).sum()), "stop_conto_vero": int(sum(1 for e in s["eventi"] if e["giorno"] >= giorni[i0])),
                     "costo_medio_giorno_punti": spese / ndf, "costo_medio_giorno_punti_senza_regola": spese_b / ndf, "uscite_presa": s["tp"], "uscite_stop": s["sl"]}
        if nome == "A":
            ris[nome]["scelte"] = {str(k): v for k, v in scelte.items()}
        esiti[nome] = esito
        prove.registra(ID, f"G1_in_avanti_{nome}", {"periodo": "2022-01-01..2024-12-29", "variante": nome, "c": {"B1": C_B1, "B2": C_B2}.get(nome),
                                                    "scelte_A": {str(k): v["coppia_a_b_in_sigma"] for k, v in scelte.items()} if nome == "A" else None},
                       "giornaliera con candele a 1 ora", mv["giorni"], ris[nome], esito, seme=SEME, commit=cm)
        log(f"{nome}: {esito} comp {mv['rendimento_composto']:+.2f}/{mb['rendimento_composto']:+.2f} sharpe {mv['sharpe_365']:.2f}/{mb['sharpe_365']:.2f} "
            f"disc {mv['discesa_con_chiusure_orarie']:.3f}/{mb['discesa_con_chiusure_orarie']:.3f} punti {int(p1)}{int(p2)}{int(p3)}{int(p4)} chiuse/giorno {ris[nome]['monete_chiuse_al_giorno_sui_giorni_attivi']:.2f}")
    top = np.argsort(-np.where(dd >= dd[0] - 1e-12, punt, -np.inf))[:8]
    (RIS / "risultati.json").write_text(json.dumps({"controlli": par, "previsione_B": tab_prev, "scelte_A": scelte, "migliore_2021_2024_A": {"coppia": nome_coppia(gi), "composto": float(comp[gi]), "discesa": float(dd[gi])},
                                                    "prime_8_A": [{"coppia": nome_coppia(i), "composto": float(comp[i]), "lisciato_log": float(punt[i]), "discesa": float(dd[i])} for i in top],
                                                    "in_avanti": ris}, indent=1, default=m7.conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
