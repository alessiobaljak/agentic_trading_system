"""Prova 240 (DUECENTOQUARANTESIMA.md, regole 89b8a2c): tutte le combinazioni fra tutte le strategie provate.
Coppie (3 quote), terne (quote uguali), combinazione grande (aggiunta una alla volta da F5), correzione White (Reality Check) con
500 giri, scelta sul 2021-2022 guardata sul 2023-2024, regola delle compagne, esame in vigore da mostrare, fattibilita'.
Solo sviluppo (fino al 23 dicembre 2024, ultimo lunedi' con la settimana finita entro il 31 dicembre 2024); il 2025-2026 solo come scritto
nelle regole (conferma debole per le combinazioni di sole prove prima della 184).
Uso (dalla radice del repo):  python3 -m research.programma7.duecentoquarantesima
Tutto e' funzione della media e della covarianza delle serie (quote fisse, ribilanciate ogni lunedi' senza spese): per questo e' veloce.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import (sharpe, disc, comp, anni_neg, serie_del, riferimento_g1, LUNEDI, CONF0, ULTIMO, numero)
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantesima"
ID = "duecentoquarantesima"
SEME = 240
GIRI = 500
BLOCCO = 4.0
MIN_SETT = 150
SOGLIA_GUADAGNO = 0.02
MAX_STRATEGIE = 10
QUOTE = (0.5, 0.7, 0.3)                      # quota della prima strategia (ordine dei nomi)
SQ = math.sqrt(52)
EPS = 1e-16
IN_PAPER = {"57 G1": "paper+demo", "88 G1N": "paper", "69 G11": "paper", "24 F5": "paper"}
APT = tuple(f"149 APTUSDT_{a}_{b}" for a in ("4h", "1d") for b in "ABC")


def carica():
    """La biblioteca: (nomi ordinati, matrice settimane x strategie, serie grezze per la conferma)."""
    nuove = ast.serie_nuove()
    f5f = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    assert f5f.index.is_unique and all(d in f5f.index for d in LUNEDI), "F5 corretta: settimane mancanti"
    vault.controlla_serie(f5f[f5f.index <= ULTIMO], "settimane")
    grezze = {}
    for k, v in nuove.items():
        if k in ast.BOCCIATE_DAL_REVISORE:
            continue
        x = v[(v.index >= LUNEDI[0]) & (v.index <= ULTIMO)]
        if len(x) >= MIN_SETT:
            grezze[k] = v
    assert "24 F5" not in grezze
    grezze["24 F5"] = f5f
    nomi = sorted(grezze)
    X = np.column_stack([serie_del(grezze[n], LUNEDI).to_numpy(float) for n in nomi])
    assert np.isfinite(X).all() and X.shape[0] == len(LUNEDI)
    return nomi, X, grezze


def sh(mean, var):
    var = np.asarray(var)
    return np.where(var > EPS, mean / np.sqrt(np.where(var > EPS, var, 1.0)) * SQ, 0.0)


def momenti(X):
    return X.mean(0), np.cov(X.T, ddof=1)


class Pre:
    """Maschere delle terne, calcolate una volta."""
    def __init__(self, n):
        self.masks = [np.arange(n - i - 1)[:, None] < np.arange(n - i - 1)[None, :] for i in range(n)]


def coppie(m, C, ii, jj):
    dg = np.diag(C)
    out = []
    for w in QUOTE:
        mean = w * m[ii] + (1 - w) * m[jj]
        var = w * w * dg[ii] + (1 - w) ** 2 * dg[jj] + 2 * w * (1 - w) * C[ii, jj]
        out.append(sh(mean, var))
    return np.array(out)                      # 3 x npairs


def blocco_terne(m, C, dg, i):
    js = np.arange(i + 1, len(m))
    mm, dd, ci, cc = m[js], dg[js], C[i, js], C[np.ix_(js, js)]
    mean = (m[i] + mm[:, None] + mm[None, :]) / 3
    var = (dg[i] + dd[:, None] + dd[None, :] + 2 * (ci[:, None] + ci[None, :] + cc)) / 9
    return sh(mean, var)


def grande(m, C, f5, soglia=SOGLIA_GUADAGNO, massimo=MAX_STRATEGIE):
    dg = np.diag(C)
    sel = [f5]
    cur = float(sh(m[f5], C[f5, f5]))
    while len(sel) < massimo:
        k = len(sel)
        sm, sc = m[sel].sum(), C[np.ix_(sel, sel)].sum()
        S = sh((sm + m) / (k + 1), (sc + 2 * C[sel, :].sum(0) + dg) / (k + 1) ** 2)
        S[sel] = -np.inf
        b = int(np.argmax(S))
        if S[b] - cur < soglia:
            break
        sel.append(b)
        cur = float(S[b])
    return sel, cur


def serie_comb(X, comb):
    """comb = [(indice, quota)]"""
    return sum(w * X[:, i] for i, w in comb)


def blocchi(rng, T, L=BLOCCO):
    idx = np.empty(T, dtype=int)
    idx[0] = rng.integers(T)
    nuovo, start = rng.random(T) < 1.0 / L, rng.integers(T, size=T)
    for t in range(1, T):
        idx[t] = start[t] if nuovo[t] else (idx[t - 1] + 1) % T
    return idx


def osservato(X, f5, pre, topn=50):
    """Classifiche osservate: coppie (3 quote), terne, grande; D (Sharpe meno Sharpe di F5) per ogni combinazione."""
    N = X.shape[1]
    m, C = momenti(X)
    dg = np.diag(C)
    sf5 = float(sh(m[f5], C[f5, f5]))
    ii, jj = np.triu_indices(N, 1)
    Sp = coppie(m, C, ii, jj)
    St, Dt = [], []
    top = []
    for i in range(N - 2):
        S = blocco_terne(m, C, dg, i)
        Dt.append(S - sf5)
        Sm = np.where(pre.masks[i], S, -np.inf).ravel()
        k = min(topn, int(pre.masks[i].sum()))
        sel = np.argpartition(-Sm, k - 1)[:k]
        n = len(m) - i - 1
        for s in sel:
            top.append((float(Sm[s]), i, i + 1 + s // n, i + 1 + s % n))
    top.sort(key=lambda t: (-t[0], t[1], t[2], t[3]))
    sel, sg = grande(m, C, f5)
    return {"m": m, "C": C, "sf5": sf5, "ii": ii, "jj": jj, "Sp": Sp, "Dp": Sp - sf5, "Dt": Dt, "terne_top": top[:topn],
            "grande": sel, "S_grande": sg, "D_grande": sg - sf5}


def giro(X, f5, pre, idx, obs, mean_obs):
    """Un giro del ricampionamento: massimo di (D* - D) sui tre tipi, con la grande rifatta; stessa cosa sulle medie."""
    Xb = X[idx]
    m, C = momenti(Xb)
    dg = np.diag(C)
    sf5 = float(sh(m[f5], C[f5, f5]))
    ii, jj = obs["ii"], obs["jj"]
    Vp = float((coppie(m, C, ii, jj) - sf5 - obs["Dp"]).max())
    Vt = -np.inf
    for i in range(X.shape[1] - 2):
        S = blocco_terne(m, C, dg, i)
        v = np.where(pre.masks[i], S - sf5 - obs["Dt"][i], -np.inf).max()
        Vt = max(Vt, float(v))
    sel, sg = grande(m, C, f5)
    Vg = float(sg - sf5 - obs["D_grande"])
    # versione sulle medie settimanali (alternativa, accanto)
    a = m - obs["m"]
    af = a[f5]
    t = np.sort(a)[::-1]
    Mp = max(w * t[0] + (1 - w) * t[1] for w in QUOTE) - af
    Mt = (t[0] + t[1] + t[2]) / 3 - af
    Mg = float(m[sel].mean() - af - (obs["m"][obs["grande"]].mean() - obs["m"][f5]) )
    return Vp, Vt, Vg, float(Mp), float(Mt), float(Mg)


def reality_check(X, f5, pre, obs, giri, seme, log=None):
    T = X.shape[0]
    rng = np.random.default_rng(seme)
    m = obs["m"]
    a = m
    t = np.sort(a)[::-1]
    Op = max(w * t[0] + (1 - w) * t[1] for w in QUOTE) - m[f5]
    Ot = (t[0] + t[1] + t[2]) / 3 - m[f5]
    Og = float(m[obs["grande"]].mean() - m[f5])
    osserv = {"sharpe": [float(obs["Dp"].max()), float(max(d.max() for d in obs["Dt"])), float(obs["D_grande"])],
              "medie": [float(Op), float(Ot), Og]}
    righe, tempi = [], []
    for g in range(giri):
        t0 = time.time()
        idx = blocchi(rng, T)
        righe.append(giro(X, f5, pre, idx, obs, None))
        tempi.append(time.time() - t0)
        if g == 0 and log:
            log(f"primo giro {tempi[0]:.1f} s -> stima {tempi[0] * giri / 60:.1f} minuti per {giri} giri")
            if tempi[0] * giri > 3 * 3600:
                raise SystemExit("STOP: stima oltre le 3 ore")
    R = np.array(righe)
    sv = np.array(osserv["sharpe"])
    mv = np.array(osserv["medie"])
    p = float((R[:, :3].max(1) >= sv.max()).mean())
    pm = float((R[:, 3:].max(1) >= mv.max()).mean())
    per_tipo = {n: float((R[:, k] >= sv[k]).mean()) for k, n in enumerate(("coppie", "terne", "grande"))}
    return {"osservato": osserv, "p_sharpe": p, "p_medie": pm, "p_per_tipo_sharpe": per_tipo, "giri": giri, "secondi_per_giro": float(np.mean(tempi)),
            "giri_massimi": R}


def misure_serie(x, f5s, rif, sr, dr, sb, db, nb):
    s = pd.Series(np.asarray(x, float), index=LUNEDI[:len(x)] if len(x) == len(LUNEDI) else None)
    return s


def riga(nome_comb, X, nomi, comb, f5s, rif, sr, dr, sb, db, nb):
    x = pd.Series(serie_comb(X, comb), index=LUNEDI)
    s, d, na = sharpe(x), disc(x), anni_neg(x)
    r = {"combinazione": " + ".join(f"{nomi[i]}" for i, _ in comb), "quote": "/".join(f"{w:.2f}" for _, w in comb), "n_strategie": len(comb),
         "sharpe": s, "composto": comp(x), "discesa": d, "anni_neg": na, "corr_F5": float(np.corrcoef(x, f5s)[0, 1]),
         "guadagno_sharpe": s - sb,
         "c1_sharpe_piu_0_10": bool(s - sb >= 0.10), "c2_discesa": bool(d >= db), "c3_anni_neg": bool(na <= nb),
         "c4_meglio_rif_btc": bool(s > sr and d >= dr), "in_paper_o_demo": ";".join(f"{nomi[i]}={IN_PAPER.get(nomi[i], 'no')}" for i, _ in comb)}
    r["compagne"] = bool(r["c1_sharpe_piu_0_10"] and r["c2_discesa"] and r["c3_anni_neg"] and r["c4_meglio_rif_btc"])
    return r, x


def periodo_serie(grezze, nomi, comb, fine_max=None):
    """Conferma 2025-2026: solo se tutte le strategie hanno numero di prova < 184 (o sono F5)."""
    if any(not (n == "24 F5" or numero(n) < 184) for n in (nomi[i] for i, _ in comb)):
        return None
    fine = min(int(grezze[nomi[i]].index.max()) for i, _ in comb)
    ci = np.arange(CONF0, fine + 1, 7)
    return ci


def conferma(grezze, nomi, comb, g11n, f5n="24 F5"):
    ci = periodo_serie(grezze, nomi, comb)
    if ci is None:
        return {"conferma": "chiusa (contiene prove dalla 184)"}
    if len(ci) < 26:
        return {"conferma": f"troppo corta ({len(ci)} settimane)"}
    x = sum(w * serie_del(grezze[nomi[i]], ci).to_numpy() for i, w in comb)
    b = serie_del(grezze[f5n], ci).to_numpy()
    g = serie_del(grezze[g11n], ci).to_numpy()
    fg = 0.5 * b + 0.5 * g
    return {"conf_settimane": int(len(ci)), "conf_composto": comp(x), "conf_composto_F5": comp(b), "conf_composto_F5G11": comp(fg),
            "conf_discesa": disc(x), "conf_discesa_F5": disc(b), "conf_sharpe": sharpe(x), "conf_sharpe_F5": sharpe(b),
            "conf_meglio_di_F5": bool(comp(x) >= comp(b) and disc(x) >= disc(b))}


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    t00 = time.time()
    nomi, X, grezze = carica()
    N, T = X.shape[1], X.shape[0]
    f5 = nomi.index("24 F5")
    g11 = nomi.index("69 G11")
    print(f"strategie {N}, settimane {T} ({LUNEDI[0]}..{LUNEDI[-1]}), F5 in colonna {f5}")
    pre = Pre(N)
    n_comb = 3 * N * (N - 1) // 2 + N * (N - 1) * (N - 2) // 6 + 1
    f5s = X[:, f5]
    f5ser = pd.Series(f5s, index=LUNEDI)
    sb, db, nb = sharpe(f5ser), disc(f5ser), anni_neg(f5ser)
    qd = quota(vault.pannello_sviluppo(), pd.Index(LUNEDI), False)
    rif = riferimento_g1(f5ser, qd)
    sr, dr = sharpe(rif), disc(rif)
    fg = pd.Series(0.5 * f5s + 0.5 * X[:, g11], index=LUNEDI)
    print(f"F5: Sharpe {sb:.3f} disc {db:.3f} anni neg {nb} | F5+20% BTC {sr:.3f} {dr:.3f} | F5+G11 50/50 {sharpe(fg):.3f} {disc(fg):.3f}")

    # --- classifiche osservate
    t0 = time.time()
    obs = osservato(X, f5, pre)
    print(f"classifiche osservate in {time.time() - t0:.0f} s; combinazioni calcolate {n_comb}")
    ii, jj, Sp = obs["ii"], obs["jj"], obs["Sp"]
    flat = Sp.ravel()                                   # 3 x npairs, riga = quota
    ordine = np.lexsort((np.tile(jj, 3), np.tile(ii, 3), -flat))[:50]
    righe_c, righe_t, serie_top = [], [], {}
    for rk, o in enumerate(ordine):
        q, p = divmod(int(o), len(ii))
        w = QUOTE[q]
        a, b = int(ii[p]), int(jj[p])
        r, x = riga("c", X, nomi, [(a, w), (b, 1 - w)], f5s, rif, sr, dr, sb, db, nb)
        assert abs(r["sharpe"] - flat[o]) < 1e-8, (r["sharpe"], flat[o])
        r["rango"] = rk + 1
        r["tipo"] = "coppia"
        righe_c.append(r)
        if rk < 10:
            serie_top[f"coppia_{rk + 1:02d}"] = (r, x, [(a, w), (b, 1 - w)])
    for rk, (s, i, j, k) in enumerate(obs["terne_top"]):
        r, x = riga("t", X, nomi, [(i, 1 / 3), (j, 1 / 3), (k, 1 / 3)], f5s, rif, sr, dr, sb, db, nb)
        assert abs(r["sharpe"] - s) < 1e-8, (r["sharpe"], s)
        r["rango"] = rk + 1
        r["tipo"] = "terna"
        righe_t.append(r)
        if rk < 10:
            serie_top[f"terna_{rk + 1:02d}"] = (r, x, [(i, 1 / 3), (j, 1 / 3), (k, 1 / 3)])
    sel = obs["grande"]
    rg, xg = riga("g", X, nomi, [(i, 1 / len(sel)) for i in sel], f5s, rif, sr, dr, sb, db, nb)
    rg["rango"] = 1
    rg["tipo"] = "grande"
    serie_top["grande"] = (rg, xg, [(i, 1 / len(sel)) for i in sel])
    # passi della grande
    passi, cur = [], None
    for k in range(1, len(sel) + 1):
        xs = X[:, sel[:k]].mean(1)
        passi.append({"passo": k, "aggiunta": nomi[sel[k - 1]], "sharpe": sharpe(pd.Series(xs, index=LUNEDI))})
    pd.DataFrame(righe_c).to_csv(RIS / "classifica_coppie.csv", index=False)
    pd.DataFrame(righe_t).to_csv(RIS / "classifica_terne.csv", index=False)
    pd.DataFrame([rg]).to_csv(RIS / "combinazione_grande.csv", index=False)
    pd.DataFrame(passi).to_csv(RIS / "combinazione_grande_passi.csv", index=False)
    # miglior sharpe per quota e conteggi utili
    per_quota = {f"{w:.1f}": float(Sp[q].max()) for q, w in enumerate(QUOTE)}

    # --- conferma 2025-2026 (debole) per le liste mostrate, esame in vigore accanto (solo da mostrare)
    base = ast.mazzo()
    esami, conf = {}, {}
    for nome, (r, x, comb) in serie_top.items():
        conf[nome] = conferma(grezze, nomi, comb, "69 G11")
        try:
            es = ast.esame({f"240 {nome}": x}, [f"240 {nome}"], base=base)
            c = es["candidate"][f"240 {nome}"]
            esami[nome] = json.loads(json.dumps({"in_vigore": c["in_vigore"], "regola_di_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]}, default=str))
        except Exception as e:  # noqa: BLE001
            esami[nome] = {"errore": repr(e)}
        x.rename("netto").to_frame().to_csv(RIS / f"miscela_{nome}.csv.gz")
    # conferma per tutte le prime 50
    for lista, pref in ((righe_c, "coppia"), (righe_t, "terna")):
        for r in lista:
            pass
    rif.rename("netto").to_frame().to_csv(RIS / "miscela_riferimento_btc_sviluppo.csv.gz")
    fg.rename("netto").to_frame().to_csv(RIS / "miscela_F5_G11_50_50_sviluppo.csv.gz")

    # --- la scelta sul 2021-2022 guardata sul 2023-2024
    h = T // 2
    X1, X2 = X[:h], X[h:]
    obs1 = osservato(X1, f5, pre, topn=1)
    S1 = obs1["Sp"]
    q1, p1 = divmod(int(np.argmax(S1.ravel())), len(obs1["ii"]))
    cp = [(int(obs1["ii"][p1]), QUOTE[q1]), (int(obs1["jj"][p1]), 1 - QUOTE[q1])]
    s1, i1, j1, k1 = obs1["terne_top"][0]
    ct = [(i1, 1 / 3), (j1, 1 / 3), (k1, 1 / 3)]
    cgr = [(i, 1 / len(obs1["grande"])) for i in obs1["grande"]]
    b2 = pd.Series(f5s[h:], index=LUNEDI[h:])
    fg2 = pd.Series(fg.to_numpy()[h:], index=LUNEDI[h:])
    scelta = []
    for tipo, cb, s_in in (("coppia", cp, float(S1.max())), ("terna", ct, s1), ("grande", cgr, obs1["S_grande"])):
        x1 = pd.Series(serie_comb(X1, cb), index=LUNEDI[:h])
        x2 = pd.Series(serie_comb(X2, cb), index=LUNEDI[h:])
        scelta.append({"tipo": tipo, "combinazione": " + ".join(nomi[i] for i, _ in cb), "quote": "/".join(f"{w:.2f}" for _, w in cb),
                       "sharpe_2021_22": sharpe(x1), "sharpe_F5_2021_22": sharpe(pd.Series(f5s[:h], index=LUNEDI[:h])),
                       "sharpe_2023_24": sharpe(x2), "composto_2023_24": comp(x2), "discesa_2023_24": disc(x2),
                       "sharpe_F5_2023_24": sharpe(b2), "composto_F5_2023_24": comp(b2), "discesa_F5_2023_24": disc(b2),
                       "sharpe_F5G11_2023_24": sharpe(fg2), "composto_F5G11_2023_24": comp(fg2), "discesa_F5G11_2023_24": disc(fg2),
                       "meglio_di_F5": bool(sharpe(x2) > sharpe(b2)), "meglio_di_F5G11": bool(sharpe(x2) > sharpe(fg2))})
        assert abs(sharpe(x1) - s_in) < 1e-8
    pd.DataFrame(scelta).to_csv(RIS / "scelta_2021_2022_su_2023_2024.csv", index=False)

    # --- correzione White: 500 giri (e la stessa senza le 6 serie di APT, accanto)
    print(f"correzione: {GIRI} giri, seme {SEME}")
    rc = reality_check(X, f5, pre, obs, GIRI, SEME, log=print)
    pd.DataFrame(rc["giri_massimi"], columns=["V_coppie", "V_terne", "V_grande", "M_coppie", "M_terne", "M_grande"]).to_csv(RIS / "reality_check_giri.csv", index=False)
    keep = [k for k, n in enumerate(nomi) if n not in APT]
    f5k = keep.index(f5)
    Xk = X[:, keep]
    prek = Pre(len(keep))
    obsk = osservato(Xk, f5k, prek, topn=1)
    rck = reality_check(Xk, f5k, prek, obsk, GIRI, SEME)
    # la migliore in assoluto
    migliori = {"coppia": righe_c[0], "terna": righe_t[0], "grande": rg}
    mt = max(migliori, key=lambda k: migliori[k]["sharpe"])
    out = {"commit": cm, "strategie": N, "settimane": T, "combinazioni_calcolate": n_comb, "combinazioni": {"coppie_x_3_quote": 3 * N * (N - 1) // 2, "terne": N * (N - 1) * (N - 2) // 6, "grande": 1},
           "F5": {"sharpe": sb, "discesa": db, "anni_neg": nb}, "rif_btc": {"sharpe": sr, "discesa": dr}, "F5G11": {"sharpe": sharpe(fg), "discesa": disc(fg), "composto": comp(fg)},
           "miglior_sharpe_per_quota_coppie": per_quota, "migliore_in_assoluto": mt,
           "reality_check": {k: v for k, v in rc.items() if k != "giri_massimi"}, "reality_check_senza_APT": {k: v for k, v in rck.items() if k != "giri_massimi"} | {"strategie": len(keep), "migliore_sharpe": float(max(obsk["Dp"].max(), max(d.max() for d in obsk["Dt"]), obsk["D_grande"]) + obsk["sf5"])},
           "scelta_2021_22": scelta, "esami": esami, "conferma": conf, "grande": {"strategie": [nomi[i] for i in sel], "passi": passi},
           "tempo_secondi": time.time() - t00}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    # compagne e fattibilita' per le prime 10
    comp_rows = []
    for nome, (r, x, comb) in serie_top.items():
        comp_rows.append({"nome": nome} | {k: r[k] for k in ("combinazione", "quote", "n_strategie", "sharpe", "guadagno_sharpe", "composto", "discesa", "anni_neg", "corr_F5",
                                                           "c1_sharpe_piu_0_10", "c2_discesa", "c3_anni_neg", "c4_meglio_rif_btc", "compagne", "in_paper_o_demo")}
                         | {"esame_in_vigore": json.dumps(esami[nome].get("in_vigore"), default=str)[:300]} | conf[nome])
    pd.DataFrame(comp_rows).to_csv(RIS / "compagne_e_fattibilita_prime10.csv", index=False)

    # --- registro delle varianti
    for q, w in enumerate(QUOTE):
        prove.registra(ID, f"coppie_quota_{int(w * 100)}", {"quota_prima": w, "strategie": N, "combinazioni": N * (N - 1) // 2}, "settimanale, sviluppo 2021-01-04..2024-12-23", T,
                       {"miglior_sharpe": float(Sp[q].max())}, "classificata", seme=SEME, commit=cm)
    prove.registra(ID, "terne", {"strategie": N, "combinazioni": N * (N - 1) * (N - 2) // 6}, "settimanale, sviluppo", T, {"miglior_sharpe": righe_t[0]["sharpe"]}, "classificata", seme=SEME, commit=cm)
    prove.registra(ID, "grande", {"partenza": "F5", "soglia": SOGLIA_GUADAGNO, "massimo": MAX_STRATEGIE}, "settimanale, sviluppo", T, {"sharpe": rg["sharpe"], "n": rg["n_strategie"]}, "classificata", seme=SEME, commit=cm)
    prove.registra(ID, "reality_check_sharpe", {"giri": GIRI, "blocco": BLOCCO, "statistica": "differenza di Sharpe dalla F5, massimo su coppie, terne, grande rifatta"}, "settimanale, sviluppo", T,
                   {"p": rc["p_sharpe"], "p_per_tipo": rc["p_per_tipo_sharpe"]}, "passa" if rc["p_sharpe"] < 0.05 else "non passa", seme=SEME, commit=cm)
    prove.registra(ID, "reality_check_medie", {"giri": GIRI, "blocco": BLOCCO, "statistica": "differenza delle medie settimanali (accanto)"}, "settimanale, sviluppo", T, {"p": rc["p_medie"]}, "solo da mostrare", seme=SEME, commit=cm)
    prove.registra(ID, "reality_check_senza_APT", {"giri": GIRI, "strategie": len(keep)}, "settimanale, sviluppo", T, {"p": rck["p_sharpe"]}, "solo da mostrare", seme=SEME, commit=cm)
    for r in scelta:
        prove.registra(ID, f"scelta_2021_22_{r['tipo']}", {"tipo": r["tipo"]}, "settimanale, 2021-22 scelta, 2023-24 vista", h, {k: v for k, v in r.items() if k.startswith(("sharpe", "meglio"))}, "solo da mostrare", seme=SEME, commit=cm)
    # --- schermo
    print(f"migliore coppia: {righe_c[0]['combinazione']} {righe_c[0]['quote']} Sharpe {righe_c[0]['sharpe']:.2f} (F5 {sb:.2f})")
    print(f"migliore terna: {righe_t[0]['combinazione']} Sharpe {righe_t[0]['sharpe']:.2f}")
    print(f"grande: {rg['n_strategie']} strategie, Sharpe {rg['sharpe']:.2f}, disc {rg['discesa']:.3f}, anni neg {rg['anni_neg']}")
    print(f"correzione: p Sharpe {rc['p_sharpe']:.3f} per tipo {rc['p_per_tipo_sharpe']} | p medie {rc['p_medie']:.3f} | senza APT {rck['p_sharpe']:.3f}")
    for r in scelta:
        print(f"scelta 21-22 {r['tipo']}: Sharpe 23-24 {r['sharpe_2023_24']:.2f} vs F5 {r['sharpe_F5_2023_24']:.2f} vs F5G11 {r['sharpe_F5G11_2023_24']:.2f}")
    print(f"tempo {time.time() - t00:.0f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
