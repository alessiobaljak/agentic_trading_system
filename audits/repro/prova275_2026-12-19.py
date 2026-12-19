#!/usr/bin/env python3
"""Audit della prova 275 (la tendenza di ogni moneta per G1, regole `research/programma7/DUECENTOSETTANTACINQUESIMA.md` con la verifica,
commit 7a0b59c; codice `research/programma7/duecentosettantacinquesima.py`, risultati 5292d44), 19 dicembre 2026. Solo sviluppo.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova275_2026-12-19.py <parti separate da virgola> --cache DIR
Parti: `rifai` (base e 12 varianti con le funzioni della prova, mai il `main`; confronto con i file salvati e con il registro),
`taglio` (pesi di un giorno con il futuro del pannello rimescolato), `ritardo` (T1_s con la tendenza di un giorno prima), `costi`
(G1 e T1_s a limite al tocco, oltre 0,05% e 0,1%, 27% a mercato, tutto a mercato), `sensi` (finestra 16/18/22/24, minimo del lato 4/6),
`esame` (N, famiglia, famiglia in V, varianti di costo), `misure` (concentrazione, anni, climi, esposizione), `rischio` (giorno peggiore
al limite, ore dei giorni peggiori, peso per moneta), `dati` (monete tenute: buchi, fermi, funding stimato), `meccanismo` (lati, giorni
con il filtro, ricampionamento a blocchi della differenza), `orario` (entrata alle 00:00, 01:00, 04:00 con le candele orarie, a mercato e senza
stop), `cinque` (differenza di prezzo fra 00:00, 00:05 e 01:00 con le candele da 5 minuti in `<cache>/../k5`, scaricate da data.binance.vision).
Esiti in `audits/repro/prova275_2026-12-19_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache; non chiama mai
`prove.registra` ne' il `main` della prova.
"""
from __future__ import annotations

import argparse
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parti")
ARG.add_argument("--cache", required=True)
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import buchi_archivio as ba  # noqa: E402
from research.programma6 import cinquantaseiesima as cs  # noqa: E402
from research.programma6 import ottava as ot  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import sesta as se  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6 import ventiquattresima as vq  # noqa: E402
from research.programma6.motore import MAKER  # noqa: E402
from research.programma7 import duecentosettantacinquesima as p  # noqa: E402
from research.programma7 import prima as pr  # noqa: E402
from research.src import vault  # noqa: E402

RIS = RADICE / "research" / "programma7" / "risultati_duecentosettantacinquesima"
TRIALS = RADICE / "research" / "trials" / "duecentosettantacinquesima.csv"
T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def salva(parte, out):
    f = QUI / f"prova275_2026-12-19_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, default=p.conv, ensure_ascii=False))
    log("scritto", f.name)


# ------------------------------------------------------------------------------------------------------------- contesto unico
CX = p.contesto()
PAN, IDX, UD, SIG, GIORNI = CX["pan"], CX["idx"], CX["Ud"], CX["sig"], CX["giorni"]
ND = len(GIORNI)
W1 = CX["W"]["G1"]
CT = np.where(np.isfinite(SIG), -se.funding_7(PAN, IDX), np.nan)
TEND = p.tendenze(PAN, IDX)
ANNO = pd.to_datetime(GIORNI * 86400, unit="s").year.to_numpy()
M21, M2224 = ANNO == 2021, ANNO >= 2022
I21 = int(np.flatnonzero(M21)[-1])
LUN_S = (int(GIORNI[0]) + 7 * np.arange(ND // 7)).astype(np.int64)
SETT22 = LUN_S >= sc.giorno(2022, 1, 3)
R0 = np.nan_to_num(CX["R"])
log("contesto pronto", ND)


def pesi(tn, modo, tend=None):
    t = TEND[tn] if tend is None else tend
    if modo == "e":
        return p.pesi_e(CT, UD, SIG, t)[0]
    return p.pesi_sm(W1, SIG, t, modo)[0]


def sp_mercato(Wm):
    return te.conto(Wm, CX["R"], CX["F"], CX["costo"])["spese"].to_numpy()


def sp_oltre(Wm, oltre):
    vecchio = cs.costo_limite

    def nuovo(o, h, l, p1, compra, a_mercato):
        if (l < o * (1 - oltre)) if compra else (h > o * (1 + oltre)):
            return MAKER, True
        contro = (p1 / o - 1) if compra else (1 - p1 / o)
        return a_mercato + contro, False
    cs.costo_limite = nuovo
    try:
        s, *_ = cs.spese_a_limite(Wm, CX["R"], GIORNI, CX["simboli"], CX["costo"], ore_di=CX["ore"])
    finally:
        cs.costo_limite = vecchio
    return s


def corri(W, costi=("tocco",)):
    """Il motore della prova (periodi_G + simula, regola None, stop, ripartenza giusta) con una o piu' regole di costo."""
    P = p.periodi_G({**CX, "W": {"X": W}}, "X")
    Wm = W * p.MM
    out = {}
    base_sp, base_ap = P["sp_n"].copy(), P["apertura"]
    for c in costi:
        if c == "tocco":
            sp, ap = base_sp, base_ap
        elif c == "mercato":
            sp = sp_mercato(Wm)
            ap = (lambda k, Wm=Wm: float((np.abs(Wm[k]) * CX["costo"]).sum()))
        elif c == "misto27":
            sp = 0.73 * base_sp + 0.27 * sp_mercato(Wm)
            ap = (lambda k, Wm=Wm: 0.73 * base_ap(k) + 0.27 * float((np.abs(Wm[k]) * CX["costo"]).sum()))
        elif c.startswith("oltre"):
            o = float(c[5:]) / 10000
            sp = sp_oltre(Wm, o)
            ap = base_ap
        P2 = {**P, "sp_n": sp, "apertura": ap}
        s = p.simula(P2, None, True, "giusto")
        m, rg, wk = p.metriche(s, GIORNI, None)
        out[c] = {"s": s, "m": m, "rg": rg, "wk": wk, "stat": P["stat"]}
    return out


def tdiff(d):
    d = np.asarray(d, float)
    n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
    sd = d.std(ddof=1)
    return {"media_punti": float(d.mean() * 100), "t": float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0, "eff": float(n_eff)}


def sh(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(365))


def numeri(r, g1=None):
    s, m, rg, wk = r["s"], r["m"], r["rg"], r["wk"]
    E = s["E"]
    o = {"finale": float(E[-1]), "comp_2021_2024": float(E[-1] - 1), "comp_2022_2024": float(E[-1] / E[I21] - 1),
         "per_anno": m["per_anno_composto"], "sharpe_2021_2024": m["sharpe_365"], "sharpe_2022_2024": sh(rg[M2224]),
         "perdite_2022_2024": float(rg[M2224 & (rg < 0)].sum()), "discesa_oraria": m["discesa_con_chiusure_orarie"],
         "costo_annuo": m["costo_annuo_punti"], "stop": m["stop_scatti"], "stop_giorni": [(sc.data(int(e["giorno"])), int(e["ora"])) for e in s["eventi"]]}
    if g1 is not None:
        b = numeri(g1)
        o["criteri_contro_G1_stesso_costo"] = {
            "p1": bool(o["comp_2022_2024"] > b["comp_2022_2024"] and sum(o["per_anno"][a] > b["per_anno"][a] for a in (2022, 2023, 2024)) >= 2),
            "p2": bool(o["sharpe_2022_2024"] >= b["sharpe_2022_2024"]), "p3": bool(o["perdite_2022_2024"] > b["perdite_2022_2024"]),
            "p4": bool(o["discesa_oraria"] >= b["discesa_oraria"] - 0.03)}
        o["diff_sett_2021_2024"] = tdiff(wk - g1["wk"])
        o["diff_sett_2022_2024"] = tdiff((wk - g1["wk"])[SETT22])
    return o


def carica(nome):
    f = CACHE / f"{nome}.pkl"
    return pickle.loads(f.read_bytes()) if f.exists() else None


def metti(nome, r):
    (CACHE / f"{nome}.pkl").write_bytes(pickle.dumps({k: r[k] for k in ("s", "m", "rg", "wk", "stat")}))


def base_e_scelta():
    g1 = carica("G1_tocco")
    if g1 is None:
        g1 = corri(W1)["tocco"]
        metti("G1_tocco", g1)
    ts = carica("T1_s_tocco")
    if ts is None:
        ts = corri(pesi("T1", "s"))["tocco"]
        metti("T1_s_tocco", ts)
    return g1, ts


# ------------------------------------------------------------------------------------------------------------- parti
def parte_rifai():
    g1, _ = base_e_scelta()
    rif = pd.read_csv(RIS.parent / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz")
    out = {"base": {"diff_max_contro_257": float(np.abs(g1["s"]["E"] / rif["capitale_fine_giorno"].to_numpy() - 1).max()),
                    "finale": float(g1["s"]["E"][-1]), "stop": [(sc.data(int(e["giorno"])), int(e["ora"])) for e in g1["s"]["eventi"]]}}
    reg = pd.read_csv(TRIALS)
    reg = {r["id_variante"]: json.loads(r["misure"]) for _, r in reg.iterrows()}
    for tn in p.TEND:
        for modo in p.MODI:
            n = f"{tn}_{modo}"
            r = carica(f"{n}_tocco")
            if r is None:
                r = corri(pesi(tn, modo))["tocco"]
                metti(f"{n}_tocco", r)
            sal = pd.read_csv(RIS / f"giorni_{n}.csv.gz")
            nn = numeri(r, g1)
            rg_ = reg[n]
            out[n] = {"diff_max_file": float(np.abs(r["s"]["E"] / sal["capitale_fine_giorno"].to_numpy() - 1).max()),
                      "comp_mio": nn["comp_2021_2024"], "comp_registro": rg_["comp_2021_2024"],
                      "c22_mio": nn["comp_2022_2024"], "c22_registro": rg_["comp_2022_2024"],
                      "perdite_mie": nn["perdite_2022_2024"], "perdite_registro": rg_["perdite_2022_2024"],
                      "sharpe22_mio": nn["sharpe_2022_2024"], "sharpe22_registro": rg_["sharpe_2022_2024"],
                      "comp21_mio": float(np.prod(1 + r["rg"][M21]) - 1), "criteri": nn["criteri_contro_G1_stesso_costo"],
                      "stat_ore": r["stat"]}
            log(n, round(out[n]["diff_max_file"], 12), round(nn["comp_2021_2024"], 3))
    c21 = {n: out[n]["comp21_mio"] for n in out if n != "base"}
    out["scelta_rifatta"] = max(c21, key=c21.get)
    salva("rifai", out)


def parte_taglio():
    """Per alcuni giorni k: tutte le righe del pannello da quella del giorno k in poi rimescolate (prezzi, volumi, funding), poi universo,
    volatilita', funding dei 7 giorni, stato della banda, tendenze e pesi di T1_s e T1_e rifatti fino a k: devono restare uguali."""
    rng = np.random.default_rng(275)
    campione = [sc.giorno(2021, 3, 1), sc.giorno(2021, 5, 19), sc.giorno(2021, 11, 10), sc.giorno(2022, 5, 9), sc.giorno(2022, 11, 9),
                sc.giorno(2023, 3, 13), sc.giorno(2024, 3, 5), sc.giorno(2024, 8, 5)]
    Ws, We = pesi("T1", "s"), pesi("T1", "e")
    out = {}
    for g in campione:
        k = int(np.searchsorted(GIORNI, g))
        i = int(IDX[k])
        pan2 = dict(PAN)
        for key, v in PAN.items():
            if isinstance(v, np.ndarray) and v.dtype.kind == "f" and v.shape[0] == PAN["close"].shape[0]:
                v2 = v.copy()
                fut = v2[i:]
                if key == "funding":
                    v2[i:] = np.where(np.isfinite(fut), rng.normal(0, 0.002, fut.shape), fut)
                else:
                    v2[i:] = fut * np.exp(rng.normal(0, 0.4, fut.shape))
                pan2[key] = v2
        ps2 = te.pannello_settimane(pan2, log=lambda x: None, indicatori_si=False)
        gg = GIORNI[:k + 1]
        ii = gg - pan2["t0"]
        U2 = pr.universo_del_giorno(gg, ps2["lunedi"], ps2["U"])
        sig2 = ot.sigma_30(pan2, ii)
        ct2 = np.where(np.isfinite(sig2), -se.funding_7(pan2, ii), np.nan)
        W12 = vq.pesi_banda(ct2, U2, sig2)
        t2 = p.tendenze(pan2, ii)
        Ws2 = p.pesi_sm(W12, sig2, t2["T1"], "s")[0]
        We2 = p.pesi_e(ct2, U2, sig2, t2["T1"])[0]
        out[sc.data(g)] = {"universo_uguale": bool((U2[k] == UD[k]).all()),
                           "sigma_uguale": bool(np.array_equal(np.nan_to_num(sig2[k], nan=-9), np.nan_to_num(SIG[k], nan=-9))),
                           "W1_uguale": bool(np.allclose(W12[k], W1[k], atol=1e-15)),
                           "tendenze_uguali": {tn: bool(np.array_equal(t2[tn][k], TEND[tn][k])) for tn in p.TEND},
                           "T1_s_uguale": bool(np.allclose(Ws2[k], Ws[k], atol=1e-15)), "T1_e_uguale": bool(np.allclose(We2[k], We[k], atol=1e-15)),
                           "monete_rimescolate_giorno_k": int(np.isfinite(PAN["close"][i]).sum()),
                           "controllo_che_il_rimescolo_cambia_il_giorno_dopo": bool(not np.array_equal(p.tendenze(pan2, np.array([i + 1]))["T1"][0], p.tendenze(PAN, np.array([i + 1]))["T1"][0]))}
        log(sc.data(g), out[sc.data(g)])
    salva("taglio", out)


def parte_ritardo():
    g1, ts = base_e_scelta()
    out = {"T1_s": numeri(ts, g1)}
    for lag in (1, 2):
        t_l = p.tendenze(PAN, IDX - lag)["T1"]
        r = corri(pesi("T1", "s", t_l))["tocco"]
        out[f"T1_s_tendenza_di_{lag}_giorni_prima"] = numeri(r, g1)
        log(lag, out[f"T1_s_tendenza_di_{lag}_giorni_prima"]["comp_2021_2024"])
    salva("ritardo", out)


def parte_costi():
    modi = ("tocco", "oltre5", "oltre10", "misto27", "mercato")
    g = corri(W1, modi)
    t = corri(pesi("T1", "s"), modi)
    tm = corri(pesi("T1", "m"), ("tocco", "misto27", "mercato"))
    out = {}
    for c in modi:
        out[c] = {"G1": numeri(g[c]), "T1_s": numeri(t[c], g[c]), "T1_s_contro_G1_tocco": numeri(t[c], g["tocco"])["criteri_contro_G1_stesso_costo"]}
        if c in tm:
            out[c]["T1_m"] = numeri(tm[c], g[c])
        metti(f"G1_{c}", g[c])
        metti(f"T1_s_{c}", t[c])
        log(c, round(out[c]["G1"]["comp_2021_2024"], 2), round(out[c]["T1_s"]["comp_2021_2024"], 2), out[c]["T1_s"]["diff_sett_2022_2024"])
    salva("costi", out)


def parte_sensi():
    g1, ts = base_e_scelta()
    out = {"T1_s (20, 5)": numeri(ts, g1)}
    C = np.asarray(PAN["close"], float)
    df = pd.DataFrame(C)
    for n in (16, 18, 22, 24):
        m = df.rolling(n, min_periods=n).mean().to_numpy()[IDX - 1]
        t = np.nan_to_num(np.sign(C[IDX - 1] - m), nan=0.0).astype(np.int8)
        r = corri(pesi("T1", "s", t))["tocco"]
        out[f"finestra {n}"] = numeri(r, g1)
        log(n, round(out[f"finestra {n}"]["comp_2021_2024"], 2))
    vecchio = p.MIN_LATO
    for ml in (4, 6):
        p.MIN_LATO = ml
        try:
            r = corri(pesi("T1", "s"))["tocco"]
        finally:
            p.MIN_LATO = vecchio
        out[f"minimo del lato {ml}"] = numeri(r, g1)
        log(ml, round(out[f"minimo del lato {ml}"]["comp_2021_2024"], 2))
    salva("sensi", out)


def esame_di(nuove: dict, candidate: list, bm) -> dict:
    e = ast.esame(nuove=nuove, candidate=candidate, base=bm)
    sr_all = dict(bm[0])
    soli = list(bm[1])
    sr_all.update({n: ast.periodo(s) for n, s in nuove.items()})
    gr_b = ast._senza(e["gruppi"], sr_all, ast.BOCCIATE_DAL_REVISORE)
    N = e["in_vigore"]["famiglie"]
    out = {"_mazzo": {"famiglie": N, "in_v": e["in_vigore"]["in_v"], "dev_v": e["in_vigore"]["deviazione_v"], "serie": e["in_vigore"]["serie"]}}
    for n, c in e["candidate"].items():
        fam = next((g for g in gr_b if n in g["membri"]), None)
        r = {"probabilita": c["in_vigore"]["probabilita"], "t_robusto": c["in_vigore"]["t"], "sett_efficaci": c["in_vigore"]["settimane_efficaci"],
             "esito": c["in_vigore"]["esito"], "sharpe": c["misure"]["sharpe"], "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
             "controllo_13": (c["non_ufficiali"]["controllo_13_ritardi"] or {}).get("probabilita"), "gruppo_n": len(c["gruppo"]),
             "varianti_275_nel_gruppo": sorted(x for x in c["gruppo"] if x.endswith("_275"))}
        if fam is not None:
            tv = [(g["sharpe"], g["settimane"]) for g in gr_b if g is not fam]
            v = [s_ for s_, w in tv if abs(s_ * math.sqrt(w / 52)) <= 3] + [fam["sharpe"]]
            v += [float(x) for x in soli if abs(float(x) * math.sqrt(getattr(x, "settimane", 300) / 52)) <= 3]
            m = c["misure"]
            r["probabilita_famiglia_in_v"] = te.sharpe_corretto(m["sharpe"], c["in_vigore"]["settimane_efficaci"], m["asimmetria"], m["curtosi"], v, 52, n_prove=N)
            r["famiglia"] = {"membri": len(fam["membri"]), "sharpe": fam["sharpe"], "settimane": fam["settimane"]}
        out[n] = r
    return out


def parte_esame():
    bm = ast.mazzo()
    nuove = {}
    for tn in p.TEND:
        for modo in p.MODI:
            r = carica(f"{tn}_{modo}_tocco")
            nuove[f"{tn}_{modo}_275"] = pd.Series(r["wk"], index=LUN_S)
    out = {"come_la_prova": esame_di(nuove, ["T1_s_275"], bm)}
    log("esame", out["come_la_prova"]["T1_s_275"])
    # le stesse 12 con T1_s a costi diversi (la candidata sostituita, le altre uguali)
    for c in ("misto27", "mercato", "oltre10"):
        r = carica(f"T1_s_{c}")
        if r is None:
            continue
        n2 = dict(nuove)
        n2["T1_s_275"] = pd.Series(r["wk"], index=LUN_S)
        out[f"T1_s_{c}"] = esame_di(n2, ["T1_s_275"], bm)
        log(c, out[f"T1_s_{c}"]["T1_s_275"])
    # G1 al 300% con lo stop sullo stesso mazzo (per confronto, non decide)
    g = carica("G1_tocco")
    n3 = dict(nuove)
    n3["G1x300_275"] = pd.Series(g["wk"], index=LUN_S)
    out["G1_300_confronto"] = esame_di(n3, ["G1x300_275"], bm)
    salva("esame", out)


def parte_misure():
    g1, ts = base_e_scelta()
    out = {}
    btc = PAN["simboli"].index("BTCUSDT")
    rb = R0[:, btc]
    mese = pd.to_datetime(GIORNI * 86400, unit="s").to_period("M")
    rb_m = pd.Series(rb).groupby(mese).apply(lambda x: float(np.prod(1 + x) - 1))
    clima = rb_m.map(lambda x: "rialzo" if x > 0.10 else ("ribasso" if x < -0.10 else "laterale"))
    for nome, r in (("G1", g1), ("T1_s", ts)):
        rg = r["rg"]
        E = r["s"]["E"]
        Eall = np.concatenate([[1.0], E])
        dd = Eall / np.maximum.accumulate(Eall) - 1
        # durata della discesa piu' lunga (giorni sotto il massimo)
        sotto, lunga, cur = dd < 0, 0, 0
        for x in sotto:
            cur = cur + 1 if x else 0
            lunga = max(lunga, cur)
        neg = rg[rg < 0]
        sortino = float(rg.mean() / math.sqrt((np.minimum(rg, 0) ** 2).mean()) * math.sqrt(365))
        top5 = np.argsort(rg)[-5:]
        senza5 = rg.copy()
        senza5[top5] = 0
        rm = pd.Series(rg).groupby(mese).apply(lambda x: float(np.prod(1 + x) - 1))
        top3m = rm.sort_values().index[-3:]
        senza3 = rg.copy()
        senza3[np.isin(mese, top3m)] = 0
        lg = np.log1p(rg)
        out[nome] = {"giorni": ND, "volatilita_annua": float(rg.std(ddof=1) * math.sqrt(365)), "sortino": sortino,
                     "discesa_giorni_max": float(dd.min()), "durata_discesa_piu_lunga_giorni": lunga,
                     "quota_log_5_giorni_migliori": float(lg[top5].sum() / lg.sum()), "composto_senza_5_giorni_migliori": float(np.prod(1 + senza5) - 1),
                     "giorni_migliori": [(sc.data(int(GIORNI[k])), float(rg[k])) for k in top5],
                     "quota_log_3_mesi_migliori": float(lg[np.isin(mese, top3m)].sum() / lg.sum()), "mesi_migliori": [(str(m), float(rm[m])) for m in top3m],
                     "composto_senza_3_mesi_migliori": float(np.prod(1 + senza3) - 1),
                     "giorni_positivi": float((rg > 0).mean()), "media_giorno_punti": float(rg.mean() * 100),
                     "costo_medio_giorno_punti": float(r["m"]["costo_medio_giorno_punti"] * 100)}
        # climi (mesi di Bitcoin oltre +10% / sotto -10%)
        cl = {}
        for c in ("rialzo", "laterale", "ribasso"):
            mm = np.isin(mese, clima[clima == c].index)
            cl[c] = {"mesi": int((clima == c).sum()), "media_giorno_punti": float(rg[mm].mean() * 100), "composto": float(np.prod(1 + rg[mm]) - 1)}
        out[nome]["climi"] = cl
    d = ts["wk"] - g1["wk"]
    top5w = np.argsort(d)[-5:]
    out["differenza_settimane"] = {"somma_punti": float(d.sum() * 100), "quota_5_settimane_migliori": float(d[top5w].sum() / d.sum()),
                                   "settimane_migliori": [(sc.data(int(LUN_S[k])), float(d[k])) for k in top5w],
                                   "settimane_T1s_meglio": float((d > 0).mean()), "per_anno_punti": {int(a): float(d[pd.to_datetime(LUN_S * 86400, unit="s").year == a].sum() * 100) for a in (2021, 2022, 2023, 2024)}}
    out["definizione_climi"] = "mese solare di Bitcoin (rendimento apertura-apertura composto) oltre +10% rialzo, sotto -10% ribasso, altrimenti laterale"
    salva("misure", out)


def parte_rischio():
    Ws = pesi("T1", "s") * p.MM
    Wg = W1 * p.MM
    O, Hh, L = (PAN[k][IDX] for k in ("open", "high", "low"))
    out = {}
    with np.errstate(invalid="ignore", divide="ignore"):
        su, giu = np.nan_to_num(Hh / O - 1), np.nan_to_num(L / O - 1)
    for nome, Wm in (("G1", Wg), ("T1_s", Ws)):
        peggio = np.where(Wm > 0, Wm * giu, Wm * su).sum(axis=1)
        pm = np.abs(Wm).max(axis=1)
        nl, nc = (Wm > 0).sum(axis=1), (Wm < 0).sum(axis=1)
        k = int(np.argmin(peggio))
        km = int(np.argmax(pm))
        out[nome] = {"peggiore_limite_giorno": float(peggio.min()), "data": sc.data(int(GIORNI[k])), "p01_limite": float(np.percentile(peggio, 1)),
                     "peso_moneta_max": float(pm.max()), "data_peso_max": sc.data(int(GIORNI[km])), "moneta_peso_max": PAN["simboli"][int(np.argmax(np.abs(Wm[km])))],
                     "peso_moneta_p99": float(np.percentile(pm, 99)), "giorni_oltre_0.90": int((pm > 0.90).sum()), "giorni_oltre_0.60": int((pm > 0.60).sum()),
                     "lorda_max": float(np.abs(Wm).sum(axis=1).max()), "netta_min": float(Wm.sum(axis=1).min()), "netta_max": float(Wm.sum(axis=1).max()),
                     "monete_comprate_min": int(nl.min()), "monete_vendute_min": int(nc.min()), "comprate_mediana": float(np.median(nl)), "vendute_mediana": float(np.median(nc))}
        # le ore dei 4 giorni peggiori (voce 52)
        ore = {}
        for k in np.argsort(peggio)[:4]:
            g = int(GIORNI[k])
            lim = np.zeros(24)
            manca = 0
            for j in np.flatnonzero(Wm[k] != 0):
                o = CX["ore"](CX["simboli"][j])
                o = o[~o.index.duplicated(keep="last")].reindex(np.arange(g * 24, g * 24 + 24)) if len(o) else pd.DataFrame(index=np.arange(g * 24, g * 24 + 24), columns=["open", "high", "low", "close"], dtype=float)
                if o["low"].isna().any():
                    manca += 1
                    o = pd.DataFrame({"open": O[k, j], "high": Hh[k, j], "low": L[k, j]}, index=np.arange(g * 24, g * 24 + 24))
                p0 = O[k, j]
                lim += Wm[k, j] * ((o["low"].to_numpy() if Wm[k, j] > 0 else o["high"].to_numpy()) / p0 - 1)
            ore[sc.data(g)] = {"limite_giorno": float(peggio[k]), "limite_ora_peggiore": float(np.nan_to_num(lim).min()), "senza_ore": manca}
        out[nome]["ore_dei_giorni_peggiori"] = ore
        log(nome, out[nome]["peggiore_limite_giorno"], out[nome]["peso_moneta_max"])
    out["liquidazione"] = "margine di mantenimento 1-5% del valore: con lorda 3 la liquidazione arriva fra -85% e -97% del conto"
    salva("rischio", out)


def parte_dati():
    Ws = pesi("T1", "s")
    out = {}
    C, O, V = PAN["close"][IDX], PAN["open"][IDX], PAN["quote_volume"][IDX]
    O1 = PAN["open"][IDX + 1]
    fs = PAN["funding_stimato"][IDX]
    Cp = PAN["close"][IDX - 1]
    for nome, W in (("G1", W1), ("T1_s", Ws)):
        T = W != 0
        out[nome] = {"giorni_moneta_tenuti": int(T.sum()), "senza_apertura": int((T & ~np.isfinite(O)).sum()),
                     "senza_apertura_dopo": int((T & ~np.isfinite(O1)).sum()),
                     "fermi_volume_zero": int((T & (np.nan_to_num(V) == 0)).sum()), "fermi_chiusura_uguale_e_volume_zero": int((T & (np.nan_to_num(V) == 0) & (C == Cp)).sum()),
                     "funding_stimato": int((T & fs).sum()), "rendimento_oltre_100pct": int((T & (np.abs(R0) > 1.0)).sum()),
                     "rendimento_zero_esatto": int((T & (R0 == 0)).sum())}
    # buchi dell'archivio per le monete tenute da T1_s (giorni dentro la loro storia)
    tenute = sorted(set(np.flatnonzero((Ws != 0).any(axis=0)).tolist()))
    buchi = {}
    for j in tenute:
        s = PAN["simboli"][j]
        g = [x for x in ba.giorni_mancanti(s, int(GIORNI[0]) - 60) if x <= int(GIORNI[-1])]
        if g:
            buchi[s] = [sc.data(int(x)) for x in g]
    out["buchi_monete_tenute"] = {"monete_con_buchi": len(buchi), "monete_tenute": len(tenute), "giorni_moneta": int(sum(len(v) for v in buchi.values())),
                                  "esempi": dict(list(buchi.items())[:12])}
    # giorni di tenuta di T1_s in cui la tendenza non e' calcolabile (vale d'accordo)
    with np.errstate(invalid="ignore"):
        m20 = pd.DataFrame(PAN["close"]).rolling(20, min_periods=20).mean().to_numpy()[IDX - 1]
    nc = ~np.isfinite(PAN["close"][IDX - 1] - m20)
    out["tendenza_non_calcolabile_nei_lati_di_G1"] = int(((W1 != 0) & nc).sum())
    out["tendenza_non_calcolabile_tenute_T1_s"] = int(((Ws != 0) & nc).sum())
    # giorni del calendario in cui manca la chiusura a tutte le monete
    out["giorni_senza_chiusura_per_tutte"] = [sc.data(int(g)) for g, mm in zip(GIORNI, (~np.isfinite(C)).all(axis=1)) if mm]
    salva("dati", out)


def parte_meccanismo():
    g1, ts = base_e_scelta()
    Ws = pesi("T1", "s")
    out = {}
    for nome, W in (("G1", W1), ("T1_s", Ws)):
        d = te.conto(W * p.MM, CX["R"], CX["F"], CX["costo"])
        out[nome] = {"lordo_comprati_annuo_punti": None}
        Wm = W * p.MM
        lc = (np.where(Wm > 0, Wm, 0) * R0).sum(axis=1)
        lv = (np.where(Wm < 0, Wm, 0) * R0).sum(axis=1)
        fc = (np.where(Wm > 0, Wm, 0) * CX["F"]).sum(axis=1)
        fv = (np.where(Wm < 0, Wm, 0) * CX["F"]).sum(axis=1)
        out[nome] = {"prezzo_comprati_annuo_punti": float(lc.mean() * 36500), "prezzo_venduti_annuo_punti": float(lv.mean() * 36500),
                     "funding_pagato_comprati_annuo_punti": float(fc.mean() * 36500), "funding_pagato_venduti_annuo_punti": float(fv.mean() * 36500),
                     "spese_mercato_annue_punti": float(d["spese"].mean() * 36500), "giro_medio_giorno": float(d["giro"].mean())}
    applica = (Ws != W1).any(axis=1)
    dg = ts["rg"] - g1["rg"]
    out["giorni_con_filtro_attivo"] = int(applica.sum())
    out["differenza_media_giorno_punti_filtro_attivo"] = float(dg[applica].mean() * 100)
    out["differenza_media_giorno_punti_filtro_spento"] = float(dg[~applica].mean() * 100) if (~applica).any() else None
    # ricampionamento a blocchi della differenza settimanale (blocchi di 8 settimane), 2022-2024 e 2021-2024
    rng = np.random.default_rng(2751)
    d = ts["wk"] - g1["wk"]
    for nomep, x in (("2021_2024", d), ("2022_2024", d[SETT22])):
        n, b = len(x), 8
        medie = []
        for _ in range(4000):
            st = rng.integers(0, n - b + 1, size=int(math.ceil(n / b)))
            medie.append(np.concatenate([x[s_:s_ + b] for s_ in st])[:n].mean())
        medie = np.array(medie)
        out[f"ricampionamento_{nomep}"] = {"media_punti": float(x.mean() * 100), "quota_media_non_positiva": float((medie <= 0).mean()),
                                           "intervallo_90_punti": [float(np.percentile(medie, 5) * 100), float(np.percentile(medie, 95) * 100)]}
    salva("meccanismo", out)


def parte_orario():
    """Voce 14: pesi decisi con i dati delle 00:00, entrata all'apertura dell'ora h (0, 1, 4) e uscita all'ora h del giorno dopo, con le
    candele orarie (dove mancano, il rendimento del giorno). Conto giornaliero senza lo stop, spese tutte a mercato (terza.conto)."""
    Ws = pesi("T1", "s")
    Wm = pesi("T1", "m")
    usate = np.flatnonzero(((W1 != 0) | (Ws != 0) | (Wm != 0)).any(axis=0))
    out = {}
    Rh = {}
    for h in (0, 1, 4):
        Rh[h] = R0.copy()
    manca = 0
    for j in usate:
        o = CX["ore"](CX["simboli"][j])
        if not len(o):
            manca += 1
            continue
        o = o[~o.index.duplicated(keep="last")]["open"]
        for h in (0, 1, 4):
            a = o.reindex(GIORNI * 24 + h).to_numpy(float)
            b = o.reindex((GIORNI + 1) * 24 + h).to_numpy(float)
            with np.errstate(all="ignore"):
                r = b / a - 1
            ok = np.isfinite(r)
            Rh[h][ok, j] = r[ok]
    for nome, W in (("G1", W1), ("T1_s", Ws), ("T1_m", Wm)):
        out[nome] = {}
        for h in (0, 1, 4):
            d = te.conto(W * p.MM, Rh[h], CX["F"], CX["costo"])
            x = d["netto"].to_numpy()
            out[nome][f"ora_{h}"] = {"composto_senza_stop": float(np.prod(1 + x) - 1), "sharpe": sh(x), "media_giorno_punti": float(x.mean() * 100),
                                     "sharpe_2022_2024": sh(x[M2224])}
    for h in (0, 1, 4):
        dd = []
        for nome in ("T1_s", "T1_m"):
            a = te.conto(Ws * p.MM if nome == "T1_s" else Wm * p.MM, Rh[h], CX["F"], CX["costo"])["netto"].to_numpy()
            b = te.conto(W1 * p.MM, Rh[h], CX["F"], CX["costo"])["netto"].to_numpy()
            out[f"differenza_{nome}_ora_{h}"] = {"media_giorno_punti": float((a - b).mean() * 100), "t_giorni": float((a - b).mean() / ((a - b).std(ddof=1) / math.sqrt(len(a)))),
                                                 "media_2022_2024": float((a - b)[M2224].mean() * 100)}
    out["monete_senza_ore"] = int(manca)
    out["monete_usate"] = int(len(usate))
    salva("orario", out)


def parte_cinque():
    """Quanto della differenza T1_s - G1 (solo il prezzo) sta nei primi 5 minuti dopo le 00:00 (il bot decide alle 00:05): candele da 5
    minuti dell'archivio mensile (data.binance.vision, futures/um/monthly/klines/<S>/5m), scaricate in una cartella temporanea per i
    mesi-moneta che coprono l'80% della differenza dei pesi. Per ogni giorno-moneta coperto: apertura 00:00, 00:05, 01:00."""
    import zipfile
    k5 = CACHE.parent / "k5"
    Ws = pesi("T1", "s")
    D = (Ws - W1) * p.MM
    Wg = W1 * p.MM
    pos = {s_: j for j, s_ in enumerate(CX["simboli"])}
    g0 = int(GIORNI[0])
    o00 = np.full(D.shape, np.nan)
    o05 = np.full(D.shape, np.nan)
    o60 = np.full(D.shape, np.nan)
    lette = 0
    for f in sorted(k5.glob("*.zip")):
        s_ = f.name.split("-5m-")[0]
        j = pos.get(s_)
        if j is None:
            continue
        try:
            with zipfile.ZipFile(f) as z:
                with z.open(z.namelist()[0]) as fh:
                    x = pd.read_csv(fh, header=None, usecols=[0, 1])
        except Exception:
            continue
        x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        t = x[0].to_numpy(np.int64)
        if t.max() > 1e14:                      # microsecondi (file recenti)
            t = t // 1000
        mi = t // 60000
        o = pd.Series(x[1].to_numpy(), index=mi)
        o = o[~o.index.duplicated()]
        giorni_f = np.unique(mi // 1440)
        for gd in giorni_f:
            k = int(gd) - g0
            if 0 <= k < ND:
                o00[k, j] = o.get(gd * 1440, np.nan)
                o05[k, j] = o.get(gd * 1440 + 5, np.nan)
                o60[k, j] = o.get(gd * 1440 + 60, np.nan)
        lette += 1
    with np.errstate(all="ignore"):
        r05, r560, r60 = o05 / o00 - 1, o60 / o05 - 1, o60 / o00 - 1
    ok = np.isfinite(r05) & np.isfinite(r560) & (D != 0)
    okg = np.isfinite(r05) & np.isfinite(r560) & (Wg != 0)
    cop = float(np.abs(D)[ok].sum() / np.abs(D).sum())
    A = (np.where(ok, D * np.nan_to_num(r05), 0)).sum(axis=1)
    B = (np.where(ok, D * np.nan_to_num(r560), 0)).sum(axis=1)
    Dd = (np.where(ok, D * R0, 0)).sum(axis=1)
    Ga = (np.where(okg, Wg * np.nan_to_num(r05), 0)).sum(axis=1)
    def mt(x):
        return {"media_giorno_punti": float(x.mean() * 100), "t": float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))), "media_2022_2024": float(x[M2224].mean() * 100)}
    out = {"file_letti": lette, "copertura_della_differenza_dei_pesi": cop,
           "differenza_prezzo_00_00_a_00_05": mt(A), "differenza_prezzo_00_05_a_01_00": mt(B), "differenza_prezzo_giorno_intero_stesse_coppie": mt(Dd),
           "quota_del_giorno_nei_primi_5_minuti": float(A.sum() / Dd.sum()), "quota_del_giorno_nella_prima_ora": float((A + B).sum() / Dd.sum()),
           "G1_prezzo_00_00_a_00_05_coppie_coperte": mt(Ga),
           "nota": "solo il prezzo (pesi della differenza per il rendimento), senza spese e senza composizione; coppie giorno-moneta con le tre aperture"}
    salva("cinque", out)


PARTI = {"rifai": parte_rifai, "taglio": parte_taglio, "ritardo": parte_ritardo, "costi": parte_costi, "sensi": parte_sensi, "esame": parte_esame,
         "misure": parte_misure, "rischio": parte_rischio, "dati": parte_dati, "meccanismo": parte_meccanismo, "orario": parte_orario, "cinque": parte_cinque}
for parte in A.parti.split(","):
    log("PARTE", parte)
    PARTI[parte]()
log("FINE")
