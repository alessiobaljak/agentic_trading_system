"""Prova 213 (DUECENTOTREDICESIMA.md, regole dea727b): F5 con la misura di ogni moneta imparata dai dati.
A = 501 combinazioni di moltiplicatori scelte ogni lunedi' con le 52 settimane prima; B = modello ad alberi in avanti a finestra.
Solo sviluppo (research/VAULT.md). Motore = quello della 212 (e 174).
Uso: python3 -m research.programma7.duecentotredicesima [cancello|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotredicesima"
SEME = 213
ID = "duecentotredicesima"
N_COMB, N_GIRI_A, N_GIRI_B = 500, 200, 20
ING_A = (0, 2, 4, 6, 8, 11)          # ingredienti 1, 3, 5, 7, 9, 12 (indici da 0)
VALORI = np.array([0.5, 1.0, 1.5])
NOMI_ING = ["forza", "funding7", "cambio_funding", "funding30", "vol30", "rend7", "rend28", "log_volume", "acquisti_mercato",
            "escursione7", "settimane_in_portafoglio", "media_ultimi12", "btc28", "btc_sopra_media100", "dispersione_funding"]


def anni_di(idx):
    return pd.to_datetime(np.asarray(idx) * 86400, unit="s").year


def prepara():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    P = np.full(ct.shape, np.nan)
    for k in range(ct.shape[0]):
        idx = np.flatnonzero(ps["U"][k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            continue
        P[k, idx] = pd.Series(ct[k, idx]).rank(pct=True).to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return pan, ps, ctx, P, sig, S7, lun, se, sc, te


def ingredienti(pan, ps, W5, P, sig, S7, lun):
    """X[k] (n_pos x 15) per ogni settimana, risultati, volatilita', indici delle posizioni. Tutto noto il lunedi' alle 00:00."""
    C, H, L, V, TB = (np.nan_to_num(pan[k], nan=np.nan) for k in ("close", "high", "low", "quote_volume", "taker_buy_quote_volume"))
    Fd = np.nan_to_num(pan["funding"])
    Fc = np.vstack([np.zeros((1, Fd.shape[1])), np.cumsum(Fd, axis=0)])
    jb = ps["simboli"].index("BTCUSDT")
    K = W5.shape[0]
    R0, F0 = np.nan_to_num(ps["R"]), np.nan_to_num(ps["F"])
    side = np.sign(W5)
    pos, X, RES, VOL, SIDE = [], [], [], [], []
    streak = np.zeros(W5.shape)
    hist = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for k in range(K):
            m = int(lun[k])
            if k > 0:
                streak[k] = np.where((side[k - 1] != 0) & (side[k] == side[k - 1]), streak[k - 1] + 1, 0)  # provvisorio: ricalcolato sotto
            idx = np.flatnonzero(W5[k] != 0)
            pos.append(idx)
            if len(idx) == 0 or m < 100:
                X.append(np.zeros((len(idx), 15))); RES.append(np.zeros(len(idx))); VOL.append(np.zeros(len(idx))); SIDE.append(side[k, idx]); continue
            s = side[k, idx]
            # settimane consecutive col lo stesso lato (senza la corrente)
            n_st = np.zeros(len(idx))
            for q, j in enumerate(idx):
                c, kk = 0, k - 1
                while kk >= 0 and side[kk, j] == s[q]:
                    c += 1; kk -= 1
                n_st[q] = c
            x = np.full((len(idx), 15), np.nan)
            x[:, 0] = np.abs(P[k, idx] - 0.5)
            x[:, 1] = -s * S7[k, idx]
            somma28 = Fc[m - 7, idx] - Fc[m - 35, idx]
            x[:, 2] = -s * (S7[k, idx] - somma28 / 4.0)
            x[:, 3] = -s * (Fc[m, idx] - Fc[m - 30, idx])
            x[:, 4] = sig[k, idx]
            x[:, 5] = s * (C[m - 1, idx] / C[m - 8, idx] - 1)
            x[:, 6] = s * (C[m - 1, idx] / C[m - 29, idx] - 1)
            vm = np.nanmean(V[m - 30:m, idx], axis=0)
            x[:, 7] = np.log(np.where(vm > 0, vm, np.nan))
            vs = np.nansum(V[m - 7:m, idx], axis=0)
            x[:, 8] = s * (np.nansum(TB[m - 7:m, idx], axis=0) / np.where(vs > 0, vs, np.nan) - 0.5)
            x[:, 9] = np.nanmean((H[m - 7:m, idx] - L[m - 7:m, idx]) / C[m - 7:m, idx], axis=0)
            x[:, 10] = n_st
            x[:, 11] = [np.mean(hist[j][-12:]) if j in hist else 0.0 for j in idx]
            x[:, 12] = C[m - 1, jb] / C[m - 29, jb] - 1
            x[:, 13] = float(C[m - 1, jb] > np.nanmean(C[m - 100:m, jb]))
            u = ps["U"][k] & np.isfinite(S7[k])
            x[:, 14] = np.std(S7[k, u], ddof=1) if u.sum() > 1 else np.nan
            for c in range(15):                                # mancante = mediana del lunedi'
                f = ~np.isfinite(x[:, c])
                if f.any():
                    md = np.nanmedian(x[:, c]) if (~f).any() else 0.0
                    x[f, c] = md if np.isfinite(md) else 0.0
            res = s * (R0[k, idx] - F0[k, idx])
            for q, j in enumerate(idx):                        # entra nella storia solo dopo: noto dal lunedi' k+1
                hist.setdefault(int(j), []).append(float(res[q]))
            X.append(x); RES.append(res); VOL.append(sig[k, idx] * np.sqrt(7.0)); SIDE.append(s)
    return pos, X, RES, VOL, SIDE


def pesi_da_m(W5, pos, MM):
    """W5 x m per posizione, ogni lato a somma 1; se un lato ha somma zero, F5."""
    out = np.zeros_like(W5)
    for k, idx in enumerate(pos):
        if len(idx) == 0:
            continue
        w5 = W5[k, idx]
        w = np.abs(w5) * MM[k]
        for sg in (1.0, -1.0):
            mk = w5 * sg > 0
            if not mk.any():
                continue
            tot = w[mk].sum()
            out[k, idx[mk]] = sg * (w[mk] / tot if tot > 0 else np.abs(w5[mk]) / np.abs(w5[mk]).sum())
    return out


def combinazioni():
    rng = np.random.default_rng(SEME)
    visti = {tuple([1] * 18)}
    lista = [np.ones(18, int)]
    while len(lista) < N_COMB + 1:
        c = rng.integers(0, 3, size=18)
        t = tuple(c.tolist())
        if t in visti:
            continue
        visti.add(t)
        lista.append(c)
    # l'indice 1 dei valori e' 1,0: la combinazione F5 e' tutta a 1 (indice 1)
    return np.array(lista)


def prepara_A(pos, X, RES, W5, comb):
    """tier[k] (6 x n) e matrice dei rendimenti senza costi G (501 x K) di ogni combinazione, settimana per settimana."""
    mult = VALORI[comb].reshape(len(comb), 6, 3)           # (501, 6, 3)
    K = len(pos)
    tier, G = [], np.zeros((len(comb), K))
    for k, idx in enumerate(pos):
        n = len(idx)
        if n == 0:
            tier.append(None); continue
        t = np.zeros((6, n), int)
        for a, i in enumerate(ING_A):
            ordine = np.argsort(X[k][:, i], kind="stable")
            for g, parte in enumerate(np.array_split(ordine, 3)):
                t[a, parte] = g
        tier.append(t)
        M = np.clip(np.prod(np.stack([mult[:, a, t[a]] for a in range(6)]), axis=0), 0.25, 3.0)   # (501, n)
        w5 = np.abs(W5[k, idx]); sg = np.sign(W5[k, idx])
        for s_ in (1.0, -1.0):
            mk = sg == s_
            if mk.any():
                G[:, k] += (M[:, mk] * (w5[mk] * RES[k][mk])).sum(axis=1) / (M[:, mk] * w5[mk]).sum(axis=1)
    return mult, tier, G


def m_combinazione(mult, tier_k, c):
    return np.clip(np.prod([mult[c, a, tier_k[a]] for a in range(6)], axis=0), 0.25, 3.0)


def scelta_A(G, pos):
    """Indice della combinazione di ogni settimana: la migliore per Sharpe sulle 52 settimane prima; F5 (0) prima del via."""
    K = G.shape[1]
    ha = np.array([len(p) > 0 for p in pos])
    scelta = np.zeros(K, int)
    k0 = None
    for k in range(K):
        if k < 52 or ha[:k].sum() < 52:
            continue
        if k0 is None:
            k0 = k
        w = G[:, k - 52:k]
        sd = w.std(axis=1, ddof=1)
        with np.errstate(all="ignore"):
            sh = np.where(sd > 0, w.mean(axis=1) / sd, -np.inf)
        scelta[k] = int(np.argmax(sh))          # a parita' la prima
    return scelta, k0


def pesi_B(W5, pos, X, RES, VOL, SIDE, k0, mescola=None):
    from sklearn.ensemble import HistGradientBoostingRegressor
    K = len(pos)
    MM = [np.ones(len(p)) for p in pos]
    imp, modello = [], None
    for k in range(k0, K):
        if (k - k0) % 4 == 0:
            tr = [q for q in range(k) if len(pos[q]) > 0]
            Xt = np.vstack([X[q] for q in tr])
            yt = np.concatenate([RES[q] / VOL[q] for q in tr]) if mescola is None else \
                np.concatenate([RES[q][mescola.permutation(len(RES[q]))] / VOL[q] for q in tr])
            ok = np.isfinite(yt) & np.isfinite(Xt).all(axis=1)
            modello = HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=50, l2_regularization=1.0,
                                                    early_stopping=False, random_state=SEME).fit(Xt[ok], yt[ok])
            if mescola is None:
                from sklearn.inspection import permutation_importance
                pi = permutation_importance(modello, Xt[ok], yt[ok], n_repeats=1, random_state=SEME, n_jobs=1).importances_mean
                imp.append((k, pi))
        if len(pos[k]) == 0:
            continue
        pr = modello.predict(X[k])
        sd = pr.std()
        z = (pr - pr.mean()) / sd if sd > 0 else np.zeros(len(pr))
        MM[k] = np.clip(1.0 + z, 0.0, 3.0)
    return MM, imp


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, P, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    W5 = ctx["W5"]
    pos, X, RES, VOL, SIDE = ingredienti(pan, ps, W5, P, sig, S7, lun)
    comb = combinazioni()
    mult, tier, G = prepara_A(pos, X, RES, W5, comb)
    scelta, k0 = scelta_A(G, pos)
    log(f"[A] primo lunedi' con 52 settimane: riga {k0} giorno {int(lun_all[k0])}; inizio giudizio riga {int(righe[0])}; settimane senza posizioni {sum(len(p)==0 for p in pos)}; {time.time()-t0:.0f}s")
    MA = [m_combinazione(mult, tier[k], scelta[k]) if len(pos[k]) else np.zeros(0) for k in range(len(pos))]
    WA = pesi_da_m(W5, pos, MA)
    MB, imp = pesi_B(W5, pos, X, RES, VOL, SIDE, k0)
    WB = pesi_da_m(W5, pos, MB)
    log(f"[B] primo modello fatto {time.time()-t0:.0f}s")
    W = {"riferimento": W5, "A": WA, "B": WB}
    canc = {"settimane": len(righe), "k0": int(k0), "k0_giorno": int(lun_all[k0]), "k0_prima_del_giudizio": bool(k0 <= righe[0])}
    attive = (np.abs(W5[righe]) > 0).any(axis=1)
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    for n in ("A", "B"):
        dist = 0.5 * np.abs(W[n][righe] - W5[righe]).sum(axis=1)
        canc[n] = {"distanza_media_da_F5_tutte_le_settimane": float(dist.mean()), "distanza_media_settimane_con_posizioni": float(dist[attive].mean()),
                   "giro_medio_settimanale_peso": float(giro(W[n]).mean())}
    canc["F5"] = {"giro_medio_settimanale_peso": float(giro(W5).mean())}
    sc_g = scelta[righe]
    canc["A"]["combinazioni_diverse_scelte"] = int(len(np.unique(sc_g)))
    canc["A"]["quota_settimane_con_cambio"] = float((np.diff(sc_g) != 0).mean())
    canc["A"]["quota_F5_scelta"] = float((sc_g == 0).mean())
    if imp:
        M_ = np.array([p for _, p in imp])
        rk = [float(pd.Series(M_[i]).corr(pd.Series(M_[i + 1]), method="spearman")) for i in range(len(M_) - 1)]
        canc["B"]["importanza_media"] = {NOMI_ING[i]: float(M_[:, i].mean()) for i in range(15)}
        canc["B"]["importanza_correlazione_rango_fra_riallenamenti_media"] = float(np.nanmean(rk))
        canc["B"]["importanza_correlazione_rango_min"] = float(np.nanmin(rk))
        canc["B"]["riallenamenti"] = len(imp)
    canc["somma_lati_ok"] = bool(all(np.allclose(W[n][righe][attive].clip(min=0).sum(axis=1), 1) and np.allclose(-W[n][righe][attive].clip(max=0).sum(axis=1), 1) for n in ("A", "B")))
    canc["stesse_monete_di_F5"] = bool(all(((W[n] != 0) == (W5 != 0)).all() for n in ("A", "B")))
    canc["per_variante"] = {n: ("quasi F5: si ferma" if canc[n]["distanza_media_da_F5_tutte_le_settimane"] < 0.05 else "passa") for n in ("A", "B")}
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    pd.DataFrame({"giorno": lun_all[righe], "combinazione_A": sc_g}).to_csv(RIS / "scelte_A.csv", index=False)
    if imp:
        pd.DataFrame([p for _, p in imp], columns=NOMI_ING, index=[int(lun_all[k]) for k, _ in imp]).rename_axis("giorno").to_csv(RIS / "importanze_B.csv")
    log(f"[cancello 0] {json.dumps(canc, default=b.conv)[:1200]}")
    if modo == "cancello":
        return 0
    nomi = [n for n in ("A", "B") if canc["per_variante"][n] == "passa"]
    pc = {"esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": "2021-01-04..2024 (sviluppo)"}
    par = {"riferimento": pc | {"pesi": "inverso volatilita 30 giorni (F5)"},
           "A": pc | {"pesi": "F5 x prodotto 6 moltiplicatori (terzi), 501 combinazioni, scelta ogni lunedi' sulle 52 settimane prima", "combinazioni": 501, "clip": "0,25-3"},
           "B": pc | {"pesi": "F5 x (1+z) 0..3, HistGradientBoosting max_depth 3 lr 0,05 200 iter, riallenato ogni 4 lunedi', 15 ingredienti"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, info = {}, {}
    for nome in ["riferimento"] + nomi:
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=W[nome]), 1.0)
            d = d.loc[d.index >= se.INIZIO].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controlli contro il caso ----------
    mesc = {}
    def sh_di(Wm):
        d = b.conta(dict(ctx, W5=Wm), 1.0)
        return float(te.numeri_settimana(d.loc[d.index >= se.INIZIO]["netto"])["sharpe"])
    for nome in nomi:
        sh = []
        tv = time.time()
        n_giri = N_GIRI_A if nome == "A" else N_GIRI_B
        for i in range(n_giri):
            rng = np.random.default_rng(SEME + i)
            if nome == "A":
                sc_r = np.zeros(len(pos), int)
                sc_r[k0:] = rng.integers(0, len(comb), size=len(pos) - k0)
                MM = [m_combinazione(mult, tier[k], sc_r[k]) if len(pos[k]) else np.zeros(0) for k in range(len(pos))]
            else:
                MM, _ = pesi_B(W5, pos, X, RES, VOL, SIDE, k0, mescola=rng)
            sh.append(sh_di(pesi_da_m(W5, pos, MM)))
            if i % 10 == 9:
                log(f"[controlli {nome}] {i + 1}/{n_giri} {time.time() - tv:.0f}s")
        sh = np.array(sh)
        s = info[nome]["sharpe_52"]
        mesc[nome] = {"sharpe_controlli": sh.tolist(), "media": float(sh.mean()), "p95": float(np.percentile(sh, 95)),
                      "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s}
        (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    ex = ast.esame({f"213 {n}": ser[n] for n in nomi}, {f"213 {n}": mis(n) for n in nomi}, base=(serie_m, soli)) if nomi else None
    exr = ast.esame({"213 F5": ser["riferimento"]}, {"213 F5": mis("riferimento")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti": None if ex is None else {k: v for k, v in ex.items() if k != "gruppi"},
                                                 "F5": {k: v for k, v in exr.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["213 F5"]["in_vigore"]
    rif = ser["riferimento"]
    confr, esiti = {}, {}
    for nome in nomi:
        v = ser[nome]
        diff = (v - rif).to_numpy()
        ma = np.ones(len(v), bool)
        ma[int(np.argmax(diff))] = False
        comp_senza = float(np.prod(1 + v.to_numpy()[ma]) - 1)
        comp_rif_senza = float(np.prod(1 + rif.to_numpy()[ma]) - 1)
        pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
        iv = ex["candidate"][f"213 {nome}"]["in_vigore"]
        mi, mr = info[nome], info["riferimento"]
        c1 = mi["sharpe_52"] >= mr["sharpe_52"] + 0.10
        c2 = mi["discesa_max"] >= mr["discesa_max"] - 0.03
        anni_pos = sum(1 for x in pad.values() if x > 0)
        c3 = bool(anni_pos >= 3 and comp_senza > comp_rif_senza)
        c4 = mesc[nome]["sharpe_variante"] > mesc[nome]["p95"]
        confr[nome] = {"condizioni": {"1_sharpe_piu_0,10": bool(c1), "2_discesa_non_oltre_3_punti": bool(c2), "3_diff_3_anni_su_4_e_senza_migliore": c3,
                                      "4_sopra_p95_controlli": bool(c4)},
                       "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()),
                       "composto_senza_max_diff": comp_senza, "composto_rif_senza_max_diff": comp_rif_senza,
                       "diff_per_anno_composto": pad, "anni_con_diff_positiva": anni_pos,
                       "percentile_controlli": mesc[nome]["percentile_della_variante"],
                       "esame_in_vigore": {k: iv[k] for k in CH}, "esame_F5_da_sola": {k: ivr[k] for k in CH}}
        confr[nome]["promettente"] = all(confr[nome]["condizioni"].values())
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in ["riferimento"] + nomi:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                   "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome != "riferimento":
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "t_differenza": confr[nome]["t_robusto_differenza"],
                     "condizioni": confr[nome]["condizioni"], "percentile_controlli": mesc[nome]["percentile_della_variante"], "distanza_da_F5": canc[nome]["distanza_media_da_F5_tutte_le_settimane"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        if nome not in nomi:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"cancello0": canc[nome]}, "ferma_cancello0", note="sotto il 5% da F5", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in nomi:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} t {c['t_robusto_differenza']:.2f} perc {c['percentile_controlli']:.0f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
