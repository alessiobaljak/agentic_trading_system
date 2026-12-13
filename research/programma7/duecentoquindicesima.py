"""Prova 215 (DUECENTOQUINDICESIMA.md, regole f141ded): solo acquisto, le monete che battono la mediana scelte da una procedura che impara in avanti.
A = Ridge su 14 ranghi (finestra mobile 104 settimane), B = alberi (finestra che cresce); 10 monete, 100%, banda 10/20.
Solo sviluppo (research/VAULT.md). Motore = quello della 174 (come la 212 e la 213).
Uso: python3 -m research.programma7.duecentoquindicesima [cancello|prova]
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "2"                                  # al massimo 2 processori (brief)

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
RIS = QUI / "risultati_duecentoquindicesima"
SEME = 215
ID = "duecentoquindicesima"
N_GIRI_A, N_GIRI_B = 200, 20
N_ING = 14
N_TOP, N_BANDA = 10, 20
NOMI_ING = ["rend7", "rend28", "rend90", "chiusura_su_max90", "vol30", "vol_propria90", "beta_btc90", "log_volume30", "volume7_su_30",
            "quota_acquisti7", "escursione7", "funding7", "cambio_funding", "log_giorni_dalla_prima_candela"]


def anni_di(idx):
    return pd.to_datetime(np.asarray(idx) * 86400, unit="s").year


def prepara():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    from research.programma6 import ventiquattresima as vq
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return pan, ps, ctx, sig, S7, lun, se, sc, te


def rango(x):
    """Rango percentuale fra le monete di quel lunedi' da -0,5 a +0,5; il mancante vale 0 (come terza.ranghi)."""
    out = np.zeros(len(x))
    f = np.isfinite(x)
    if f.sum() >= 2:
        rk = pd.Series(x[f]).rank(method="average").to_numpy()
        out[f] = (rk - 1) / (f.sum() - 1) - 0.5
    return out


def ingredienti(pan, ps, sig, S7, lun, te):
    """Per ogni settimana: indici delle monete dell'universo, X (n x 14 ranghi), y (obiettivo, nan se manca il rendimento).
    Tutto e' noto il lunedi' alle 00:00 (dati fino al giorno prima)."""
    C, H, L, V, TB = (pan[k] for k in ("close", "high", "low", "quote_volume", "taker_buy_quote_volume"))
    Fd = np.nan_to_num(pan["funding"])
    Fc = np.vstack([np.zeros((1, Fd.shape[1])), np.cumsum(Fd, axis=0)])
    jb = ps["simboli"].index("BTCUSDT")
    with np.errstate(all="ignore"):
        r = np.vstack([np.full((1, C.shape[1]), np.nan), C[1:] / C[:-1] - 1])
    prima = np.array([np.flatnonzero(np.isfinite(C[:, j]))[0] if np.isfinite(C[:, j]).any() else 10 ** 9 for j in range(C.shape[1])])
    K = len(lun)
    R = ps["R"]
    pos, X, Y, RAW = [], [], [], []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for k in range(K):
            m = int(lun[k])
            idx = np.flatnonzero(ps["U"][k] & np.isfinite(sig[k]) & (sig[k] > 0))
            if len(idx) < te.MIN_MONETE or m < 100:
                pos.append(np.zeros(0, int)); X.append(np.zeros((0, N_ING))); Y.append(np.zeros(0)); continue
            raw = np.full((len(idx), N_ING), np.nan)
            raw[:, 0] = C[m - 1, idx] / C[m - 8, idx] - 1
            raw[:, 1] = C[m - 1, idx] / C[m - 29, idx] - 1
            raw[:, 2] = C[m - 1, idx] / C[m - 91, idx] - 1
            raw[:, 3] = C[m - 1, idx] / np.nanmax(H[m - 90:m, idx], axis=0)
            raw[:, 4] = sig[k, idx]
            rj, rb = r[m - 90:m][:, idx], r[m - 90:m, jb][:, None]
            ok = np.isfinite(rj) & np.isfinite(rb)
            cnt = ok.sum(axis=0)
            rjz, rbz = np.where(ok, rj, 0.0), np.where(ok, rb, 0.0)
            mj, mb = rjz.sum(axis=0) / np.maximum(cnt, 1), rbz.sum(axis=0) / np.maximum(cnt, 1)
            dj, db = np.where(ok, rjz - mj, 0.0), np.where(ok, rbz - mb, 0.0)
            cov, var = (dj * db).sum(axis=0) / np.maximum(cnt - 1, 1), (db * db).sum(axis=0) / np.maximum(cnt - 1, 1)
            beta = np.where(var > 0, cov / np.where(var > 0, var, 1), np.nan)
            res = dj - beta * db
            vp = np.sqrt((res * res * ok).sum(axis=0) / np.maximum(cnt - 2, 1))
            raw[:, 5] = np.where(cnt >= 60, vp, np.nan)
            raw[:, 6] = np.where(cnt >= 60, beta, np.nan)
            vm = np.nanmean(V[m - 30:m, idx], axis=0)
            raw[:, 7] = np.log(np.where(vm > 0, vm, np.nan))
            v7 = np.nanmean(V[m - 7:m, idx], axis=0)
            raw[:, 8] = v7 / np.where(vm > 0, vm, np.nan)
            vs = np.nansum(V[m - 7:m, idx], axis=0)
            raw[:, 9] = np.nansum(TB[m - 7:m, idx], axis=0) / np.where(vs > 0, vs, np.nan)
            raw[:, 10] = np.nanmean((H[m - 7:m, idx] - L[m - 7:m, idx]) / C[m - 7:m, idx], axis=0)
            raw[:, 11] = S7[k, idx]
            raw[:, 12] = S7[k, idx] - (Fc[m - 7, idx] - Fc[m - 35, idx]) / 4.0
            raw[:, 13] = np.log(np.clip(m - prima[idx], 1, 1095))
            raw[~np.isfinite(raw)] = np.nan
            x = np.column_stack([rango(raw[:, c]) for c in range(N_ING)])
            ret = R[k, idx]
            f = np.isfinite(ret)
            med = np.median(ret[f]) if f.any() else np.nan
            y = (ret - med) / (sig[k, idx] * np.sqrt(7.0))
            pos.append(idx); X.append(x); Y.append(y); RAW.append(raw)
    return pos, X, Y


def prima_k0(pos):
    """Primo lunedi' con 52 settimane finite (con righe) da cui imparare."""
    n = 0
    for k in range(len(pos)):
        if n >= 52:
            return k
        if len(pos[k]) > 0:
            n += 1
    return None


def modello_A():
    from sklearn.linear_model import Ridge
    return Ridge(alpha=100, fit_intercept=True)


def modello_B():
    from sklearn.ensemble import HistGradientBoostingRegressor
    return HistGradientBoostingRegressor(max_depth=3, learning_rate=0.05, max_iter=200, min_samples_leaf=50, l2_regularization=1.0,
                                         early_stopping=False, random_state=SEME)


def previsioni(nome, pos, X, Y, k0, perm=None):
    """Previsioni di ogni settimana da k0 (lista di array). Riallenamento ogni 4 lunedi' a partire da k0.
    perm: lista di permutazioni dell'obiettivo dentro ogni settimana (controllo di B)."""
    K = len(pos)
    P = [None] * K
    mod = None
    for k in range(k0, K):
        if (k - k0) % 4 == 0:
            ini = max(0, k - 104) if nome == "A" else 0
            tr = [q for q in range(ini, k) if len(pos[q]) > 0]
            Xt = np.vstack([X[q] for q in tr])
            yt = np.concatenate([Y[q] if perm is None else Y[q][perm[q]] for q in tr])
            ok = np.isfinite(yt)
            mod = (modello_A() if nome == "A" else modello_B()).fit(Xt[ok], yt[ok])
        if len(pos[k]) > 0:
            P[k] = mod.predict(X[k])
    return P


def portafoglio(pos, P, sig, S, k0, nome_perm=None):
    """Pesi: ogni lunedi' le 10 monete con la previsione piu' alta (a parita' l'ordine dei simboli), in acquisto, 100%, inverso di sigma30;
    una moneta gia' in portafoglio resta se e' nelle prime 20 (banda come F5); nessuna vendita."""
    K = len(pos)
    W = np.zeros((K, S))
    tenute = set()
    for k in range(K):
        if k < k0 or len(pos[k]) == 0 or P[k] is None:
            tenute = set()
            continue
        idx, p = pos[k], P[k]
        ordine = np.argsort(-p, kind="stable")                    # decrescente; a parita' l'ordine dei simboli (idx e' crescente)
        rk = np.empty(len(idx), int)
        rk[ordine] = np.arange(1, len(idx) + 1)
        rango_di = dict(zip(idx.tolist(), rk.tolist()))
        sel = {j for j in tenute if rango_di.get(j, 10 ** 9) <= N_BANDA} | {j for j, q in rango_di.items() if q <= N_TOP}
        tenute = sel
        s = sorted(sel)
        inv = 1.0 / sig[k, s]
        W[k, s] = inv / inv.sum()
    return W


def ols_nw(y, x, lag=4):
    """y = a + b x con t di Newey e West (4 ritardi): (a, t_a, b, t_b)."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    Z = np.column_stack([np.ones(len(y)), x])
    beta = np.linalg.lstsq(Z, y, rcond=None)[0]
    u = y - Z @ beta
    n = len(y)
    Zu = Z * u[:, None]
    S = Zu.T @ Zu / n
    for l in range(1, lag + 1):
        G = Zu[l:].T @ Zu[:-l] / n
        S += (1 - l / (lag + 1)) * (G + G.T)
    A = np.linalg.inv(Z.T @ Z / n)
    V = A @ S @ A / n
    se_ = np.sqrt(np.diag(V))
    return float(beta[0]), float(beta[0] / se_[0]), float(beta[1]), float(beta[1] / se_[1])


def main(modo: str) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    S = len(ps["simboli"])
    W5 = ctx["W5"]
    jb = ps["simboli"].index("BTCUSDT")
    pos, X, Y = ingredienti(pan, ps, sig, S7, lun, te)
    k0 = prima_k0(pos)
    # regola: si giudica dal 4 gennaio 2021 se il pannello ha l'anno prima, altrimenti dal primo lunedi' possibile (k0)
    inizio_g = max(int(se.INIZIO), int(lun_all[k0]))
    righe = np.flatnonzero(lun_all >= inizio_g)
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anni_tot = len(righe) * 7 / 365.25
    an = anni_di(lg)
    log(f"[dati] settimane {len(pos)}; primo lunedi' con 52 settimane: riga {k0} giorno {int(lun_all[k0])}; inizio giudizio riga {int(righe[0])} giorno {int(lun_all[righe[0]])} (INIZIO {int(se.INIZIO)}); {time.time()-t0:.0f}s")
    PA = previsioni("A", pos, X, Y, k0)
    log(f"[A] previsioni fatte {time.time()-t0:.0f}s")
    PB = previsioni("B", pos, X, Y, k0)
    log(f"[B] previsioni fatte {time.time()-t0:.0f}s")
    W = {"riferimento": W5, "A": portafoglio(pos, PA, sig, S, k0), "B": portafoglio(pos, PB, sig, S, k0)}
    # riferimenti: paniere uguale delle monete dell'universo (100%) e Bitcoin da solo
    Wp = np.zeros_like(W5)
    for k in range(len(pos)):
        if len(pos[k]):
            Wp[k, pos[k]] = 1.0 / len(pos[k])
    Wb = np.zeros_like(W5)
    Wb[:, jb] = 1.0
    # ---------- cancello 0 ----------
    canc = {"settimane": len(righe), "k0": int(k0), "k0_giorno": int(lun_all[k0]), "k0_prima_del_giudizio": bool(k0 <= righe[0])}
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    lungo_f5 = W5 > 0
    for n, P_ in (("A", PA), ("B", PB)):
        Wn = W[n]
        att = [k for k in righe if (Wn[k] != 0).any()]
        quota = float(np.mean([((Wn[k] > 0) & lungo_f5[k]).sum() / (Wn[k] > 0).sum() for k in att]))
        quota_peso = float(np.mean([Wn[k][lungo_f5[k]].sum() for k in att]))
        caso = float(np.mean([lungo_f5[k][pos[k]].mean() for k in att]))
        cr = []
        for k in att:
            idx = pos[k]
            a_, b_ = pd.Series(P_[k]).rank().to_numpy(), pd.Series(-S7[k, idx]).rank().to_numpy()
            cr.append(float(np.corrcoef(a_, b_)[0, 1]) if a_.std() > 0 and b_.std() > 0 else np.nan)
        cr = np.array(cr)
        mon = np.unique(np.flatnonzero((Wn[righe] > 0).any(axis=0)))
        rj_btc = ps["R"][:, jb]
        rv = b.conta(dict(ctx, W5=Wn), 1.0).loc[lambda d: d.index >= inizio_g]["netto"].to_numpy()
        a0, ta0, bb, tb = ols_nw(rv, rj_btc[righe])
        canc[n] = {"settimane_con_posizioni": len(att), "quota_stesso_lato_lungo_F5_monete": quota, "quota_stesso_lato_lungo_F5_peso": quota_peso,
                   "quota_a_caso_media_universo": caso, "correlazione_rango_media": float(np.nanmean(cr)), "correlazione_rango_min": float(np.nanmin(cr)),
                   "correlazione_rango_max": float(np.nanmax(cr)), "monete_diverse_in_4_anni": int(len(mon)),
                   "monete_in_portafoglio_medie": float(np.mean([(Wn[k] > 0).sum() for k in att])), "giro_medio_settimanale_peso": float(giro(Wn).mean()),
                   "beta_a_bitcoin": bb, "t_beta": tb, "alfa_su_bitcoin_settimanale": a0, "t_alfa": ta0}
        c = canc[n]
        c["esito"] = "FERMA" if c["quota_stesso_lato_lungo_F5_monete"] > 0.40 else "passa"
        c["correlazione_in_soglie"] = bool(-0.3 <= c["correlazione_rango_media"] <= 0.5)
        c["monete_diverse_meno_di_15"] = bool(len(mon) < 15)
        c["cancello_passato"] = bool(c["esito"] == "passa" and c["correlazione_in_soglie"])
    canc["F5"] = {"giro_medio_settimanale_peso": float(giro(W5).mean())}
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    for n in ("A", "B"):
        c = canc[n]
        log(f"[cancello {n}] quota {c['quota_stesso_lato_lungo_F5_monete']:.3f} (a caso {c['quota_a_caso_media_universo']:.3f}) corr {c['correlazione_rango_media']:+.3f} "
            f"monete diverse {c['monete_diverse_in_4_anni']} giro {c['giro_medio_settimanale_peso']:.2f} beta {c['beta_a_bitcoin']:.2f} -> {c['esito']}, corr in soglie {c['correlazione_in_soglie']}")
    if modo == "cancello":
        return 0
    nomi = [n for n in ("A", "B") if canc[n]["esito"] == "passa"]      # sopra il 40% di monete come F5: la variante si ferma (regola)
    pc = {"esposizione": "100% solo acquisto", "monete": "prime 10 per previsione, banda 10/20", "pesi": "inverso volatilita 30 giorni",
          "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": "2021-01-04..2024 (sviluppo)", "ingredienti": 14, "k0": int(k0)}
    par = {"riferimento": {"strategia": "F5 (lungo e corto, 200%)"}, "paniere": {"strategia": "paniere uguale delle monete dell'universo, 100% acquisto"},
           "bitcoin": {"strategia": "Bitcoin da solo, 100% acquisto"},
           "A": pc | {"modello": "Ridge alpha=100, finestra mobile 104 settimane, riallenato ogni 4 lunedi'"},
           "B": pc | {"modello": "HistGradientBoosting max_depth 3 lr 0,05 200 iter min_leaf 50 l2 1, finestra che cresce, riallenato ogni 4 lunedi'"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    ser, info = {}, {}
    nomi_ser = {"riferimento": W5, "paniere": Wp, "bitcoin": Wb} | {n: W[n] for n in nomi}
    for nome, Wn in nomi_ser.items():
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=Wn), 1.0)
            d = d.loc[d.index >= inizio_g].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()) if d["giro"].sum() > 0 else float("nan"),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- miscela 75% F5 + 25% variante ----------
    for n in nomi:
        mix = 0.75 * ser["riferimento"] + 0.25 * ser[n]
        vault.controlla_serie(mix, "settimane")
        mix.to_frame("netto").to_csv(RIS / f"settimane_miscela_{n}.csv.gz")
        ser[f"miscela_{n}"] = mix
        info[f"miscela_{n}"] = misure(mix, anni_tot)
    # ---------- controlli contro il caso ----------
    def sh_di(Wm):
        d = b.conta(dict(ctx, W5=Wm), 1.0)
        return float(te.numeri_settimana(d.loc[d.index >= inizio_g]["netto"])["sharpe"])
    mesc = {}
    for nome in nomi:
        sh = []
        tv = time.time()
        n_giri = N_GIRI_A if nome == "A" else N_GIRI_B
        P_ = PA if nome == "A" else PB
        for i in range(n_giri):
            rng = np.random.default_rng(SEME + i)
            if nome == "A":
                Pm = [None if p is None else p[rng.permutation(len(p))] for p in P_]       # previsioni mescolate dentro ogni settimana
            else:
                perm = [rng.permutation(len(p)) for p in pos]                              # obiettivi mescolati dentro ogni settimana, modello rialleniato
                Pm = previsioni("B", pos, X, Y, k0, perm=perm)
            sh.append(sh_di(portafoglio(pos, Pm, sig, S, k0)))
            if i % 20 == 19 or (nome == "B" and i % 5 == 4):
                log(f"[controlli {nome}] {i + 1}/{n_giri} {time.time() - tv:.0f}s")
        sh = np.array(sh)
        s = info[nome]["sharpe_52"]
        mesc[nome] = {"sharpe_controlli": sh.tolist(), "media": float(sh.mean()), "p95": float(np.percentile(sh, 95)), "p50": float(np.percentile(sh, 50)),
                      "massimo": float(sh.max()), "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s, "giri": n_giri}
        (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    ex = ast.esame({f"215 {n}": ser[n] for n in nomi}, {f"215 {n}": mis(n) for n in nomi}, base=(serie_m, soli)) if nomi else None
    exr = ast.esame({"215 F5": ser["riferimento"]}, {"215 F5": mis("riferimento")}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti": None if ex is None else {k: v for k, v in ex.items() if k != "gruppi"}, "F5": {k: v for k, v in exr.items() if k != "gruppi"}},
                                                indent=1, default=b.conv))
    ivr = exr["candidate"]["215 F5"]["in_vigore"]
    rif, pan_s, btc_s = ser["riferimento"], ser["paniere"], ser["bitcoin"]
    rbtc = ps["R"][righe, jb]
    confr, esiti = {}, {}
    for nome in nomi:
        v = ser[nome]
        diff_p = (v - pan_s).to_numpy()
        iv = ex["candidate"][f"215 {nome}"]["in_vigore"]
        mi, mr, mm = info[nome], info["riferimento"], info[f"miscela_{nome}"]
        pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + pan_s.to_numpy()[an == a])) for a in np.unique(an)}
        a_d, ta_d, b_d, tb_d = ols_nw(diff_p, rbtc)                  # parte nuova meno paniere, sul Bitcoin
        a_v, ta_v, b_v, tb_v = ols_nw(v.to_numpy(), rbtc)            # parte nuova da sola, sul Bitcoin (lettura alternativa)
        c1 = bool(mi["sharpe_52"] >= 0.80 and iv["t"] >= 3 and iv["ogni_anno_positivo"])
        c2 = bool(mm["sharpe_52"] >= mr["sharpe_52"] + 0.10 and mm["discesa_max"] >= mr["discesa_max"] - 0.03)
        t_d = nw_t(diff_p)
        c3 = bool(diff_p.mean() > 0 and t_d >= 2 and a_d > 0 and ta_d >= 2)
        c3_alt = bool(diff_p.mean() > 0 and t_d >= 2 and a_v > 0 and ta_v >= 2)
        c4 = bool(mesc[nome]["sharpe_variante"] > mesc[nome]["p95"])
        c5 = bool(canc[nome]["cancello_passato"])
        confr[nome] = {"condizioni": {"1_sharpe_0,80_t3_ogni_anno": c1, "2_miscela_75_25": c2, "3_a_mercato_fermo": c3, "4_sopra_p95_controlli": c4, "5_cancello0": c5},
                       "dettaglio": {"sharpe": mi["sharpe_52"], "t_robusto_esame": iv["t"], "ogni_anno_positivo": iv["ogni_anno_positivo"],
                                     "miscela_sharpe": mm["sharpe_52"], "F5_sharpe": mr["sharpe_52"], "miscela_discesa": mm["discesa_max"], "F5_discesa": mr["discesa_max"],
                                     "miscela_composto": mm["rendimento_composto"], "F5_composto": mr["rendimento_composto"],
                                     "diff_paniere_media_settimanale": float(diff_p.mean()), "diff_paniere_t": t_d,
                                     "diff_paniere_annua_composta": float(np.prod(1 + v.to_numpy()) / np.prod(1 + pan_s.to_numpy()) - 1),
                                     "alfa_diff_su_bitcoin": a_d, "t_alfa_diff": ta_d, "beta_diff_su_bitcoin": b_d, "t_beta_diff": tb_d,
                                     "alfa_variante_su_bitcoin": a_v, "t_alfa_variante": ta_v, "beta_variante_su_bitcoin": b_v, "t_beta_variante": tb_v,
                                     "c3_con_lettura_alternativa_alfa_variante": c3_alt,
                                     "diff_paniere_per_anno_composto": pad, "percentile_controlli": mesc[nome]["percentile_della_variante"], "p95_controlli": mesc[nome]["p95"]},
                       "esame_in_vigore": {k: iv[k] for k in CH}, "esame_F5_da_sola": {k: ivr[k] for k in CH}}
        confr[nome]["promettente"] = all(confr[nome]["condizioni"].values())
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for n in ("A", "B"):
        if n not in nomi:
            prove.registra(ID, n, par[n], scala, len(righe), {"cancello0": canc[n]}, "ferma_cancello0", note="quota di monete sul lato lungo di F5 sopra il 40%", seme=SEME, commit=cm)
    for nome in ["riferimento", "paniere", "bitcoin"] + nomi:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio",
                                   "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome in nomi:
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "condizioni": confr[nome]["condizioni"],
                     "percentile_controlli": mesc[nome]["percentile_della_variante"], "cancello0": canc[nome]["esito"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": confr, "esiti": esiti,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in nomi:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} perc {c['dettaglio']['percentile_controlli']:.0f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
