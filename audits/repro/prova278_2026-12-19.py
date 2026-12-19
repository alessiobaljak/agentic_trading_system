#!/usr/bin/env python3
"""Audit della prova 278 (la tendenza dei 20 giorni di ogni moneta su F5 e G11; regole `research/programma7/DUECENTOSETTANTOTTESIMA.md` con
`verifica_duecentosettantottesima.md`, «Chiuso prima del calcolo» e «Il periodo chiuso, aperto per decisione del proprietario»; codice
`duecentosettantottesima.py` e `duecentosettantottesima_chiuso.py`; risultati 73d3860 (sviluppo) e 141d3aa (periodo chiuso)), 19 dicembre 2026.
Al centro F5 T1_s (modo «sempre»), accanto G11 T1_s. Il periodo chiuso e' aperto per la prova 278 (`research/vault/aperture.json`): qui si legge
con le stesse funzioni della prova (`duecentosettantottesima_chiuso.contesto_aperto`), mai con il `main` e mai con `prove.registra`.

Uso (dalla radice del repository):
    python3 -I audits/repro/prova278_2026-12-19.py <parti separate da virgola> --cache DIR
Parti: `rifai` (le 7 varianti x 3 esecuzioni del programma del chiuso, confronto con `risultati_chiuso.json`, le serie salvate e lo sviluppo),
`taglio` (pesi di un lunedi' di F5 con il futuro del pannello rimescolato, anche nel 2025-2026), `parita` (pesi di F5 T1_s e T1_m rifatti con
le funzioni del bot `bot/portafoglio/f5.py` tendenza_20, sigma_30, filtro_tendenza), `ritardo` (tendenza di un giorno prima), `orario`
(entrata alle 00:00, 01:00, 04:00 del lunedi' e il martedi', candele orarie, a mercato e senza stop), `costi` (limiti oltre 0,05% e 0,10%,
mercato con le spese doppie), `sensi` (finestra 16/18/22/24, minimo del lato 4/6), `misure` (concentrazione, anni, climi, esposizione, monete),
`rischio` (peso per moneta, settimana peggiore al limite con massimi e minimi orari, liquidazione), `dati` (monete tenute: buchi, fermi,
funding stimato, ore mancanti), `esame` (F5 T1_s nell'esame dello sviluppo con le 24 serie, famiglia in V), `scelta` (massimo fra le 12 varianti
di F5 sul 2022-2024 contro il caso), `legame` (differenza settimanale di F5 T1_s contro quella di G1 T1_s della 275 sul chiuso), `cinque`
(quota della differenza nei primi 5 minuti del lunedi', candele da 5 minuti in `<cache>/../k5_278`), `stop` (settimane in cui il limite prudente
orario passa la soglia dello stop), `minuti` (quelle settimane al minuto col mark da 1 minuto in `<cache>/../m1_278`; dopo `stop`), `impatto` (stima
del chiuso con lo stop al minuto; dopo `minuti`), `caso` (la versione banale: stesso numero di monete tolte a caso, 40 estrazioni; e il filtro
rovesciato). Ordine consigliato: `rifai` (riempie la cache delle corse) poi le altre.
Esiti in `audits/repro/prova278_2026-12-19_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache.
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
from research.programma6 import cinquantaseiesima as cs  # noqa: E402
from research.programma6 import ottava as ot  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import sesta as se  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6 import ventiquattresima as vq  # noqa: E402
from research.programma6.motore import MAKER  # noqa: E402
from research.programma7 import duecentosettantacinquesima as p  # noqa: E402
from research.programma7 import duecentosettantacinquesima_chiuso as c275  # noqa: E402
from research.programma7 import duecentosettantottesima as d278  # noqa: E402
from research.programma7 import duecentosettantottesima_chiuso as c278  # noqa: E402

RIS_SV = RADICE / "research" / "programma7" / "risultati_duecentosettantottesima"
RIS_CH = RADICE / "research" / "programma7" / "risultati_duecentosettantottesima_chiuso"
RIS_275CH = RADICE / "research" / "programma7" / "risultati_duecentosettantacinquesima_chiuso"
T0 = time.time()
I0_GIORNO = 20087            # 30 dicembre 2024
FINE_SV = 20086              # 29 dicembre 2024


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def salva(parte, out):
    f = QUI / f"prova278_2026-12-19_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, default=p.conv, ensure_ascii=False))
    log("scritto", f.name)


# ------------------------------------------------------------------------------------------------------------- contesto (periodo aperto)
_CX = {}


def cx():
    if not _CX:
        c = c278.contesto_aperto()
        pr_ = c278.prepara(c)
        _CX.update({"cx": c, "pr": pr_})
        log("contesto aperto", len(c["giorni"]), "giorni; righe F5", len(c["ps"]["lunedi"]))
    return _CX["cx"], _CX["pr"]


def info():
    c, pr_ = cx()
    g = c["giorni"]
    i0 = int(np.flatnonzero(g == I0_GIORNO)[0])
    isv = int(np.flatnonzero(g == FINE_SV)[0])
    return c, pr_, g, i0, isv


def righe_F5(c):
    return np.flatnonzero(c["ps"]["lunedi"] >= se.INIZIO)


def pesi_F5(tn, modo, tend=None, min_lato=None):
    c, pr_ = cx()
    S = pr_["S"]["F5"]
    t = S["tend"][tn] if tend is None else tend
    vecchio = p.MIN_LATO
    if min_lato is not None:
        p.MIN_LATO = min_lato
    try:
        if modo == "e":
            return p.pesi_e(S["ct"], S["U"], S["sig"], t)[0]
        return p.pesi_sm(S["W0"], S["sig"], t, modo)[0]
    finally:
        p.MIN_LATO = vecchio


def corri_F5(W, esec=("tocco",), spese_extra=None):
    c, _ = cx()
    P = c278.periodi("F5", c, W)
    out = {}
    for e in esec:
        if e == "tocco":
            P2 = P
        elif e == "mercato":
            P2 = {**P, "sp_n": P["sp_m"], "apertura": P["ap_m"]}
        elif e == "mercato2":
            P2 = {**P, "sp_n": 2 * P["sp_m"], "apertura": (lambda k, f=P["ap_m"]: 2 * f(k))}
        elif e == "misto27":
            P2 = {**P, "sp_n": 0.73 * P["sp_n"] + 0.27 * P["sp_m"], "apertura": (lambda k, a=P["apertura"], b=P["ap_m"]: 0.73 * a(k) + 0.27 * b(k))}
        elif e.startswith("oltre"):
            P2 = {**P, "sp_n": spese_extra[e]}
        out[e] = {"s": p.simula(P2, None, True, "giusto"), "P": P2}
    return out


def numeri(s, rif=None):
    """Misure sullo sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024, corsa continua) e sul chiuso (dal 30 dicembre 2024, capitale a 1)."""
    c, pr_, g, i0, isv = info()
    E = s["E"]
    Eall = np.concatenate([[1.0], E])
    rg = E / Eall[:-1] - 1
    anno = pd.to_datetime(g * 86400, unit="s").year.to_numpy()
    o = {}
    sv = slice(0, isv + 1)
    E_sv = E[sv]
    i21 = int(np.flatnonzero(anno == 2021)[-1])
    X = np.concatenate([[1.0], s["Xh"]])
    o["sviluppo"] = {"composto_2021_2024": float(E_sv[-1] - 1), "composto_2022_2024": float(E_sv[-1] / E[i21] - 1),
                     "sharpe_2022_2024": float(c275.sh(rg[i21 + 1:isv + 1])), "sharpe_2021_2024": float(c275.sh(rg[sv])),
                     "per_anno": {int(a): float(np.prod(1 + rg[sv][anno[sv] == a]) - 1) for a in (2021, 2022, 2023, 2024)},
                     "discesa_oraria": float((X[:(isv + 1) * 24 + 1] / np.maximum.accumulate(X[:(isv + 1) * 24 + 1]) - 1).min())}
    E2 = E[i0:] / E[i0 - 1]
    rg2 = rg[i0:]
    X2 = s["Xh"][i0 * 24:] / E[i0 - 1]
    X2 = np.concatenate([[1.0], X2])
    o["chiuso"] = {"composto": float(E2[-1] - 1), "sharpe": float(c275.sh(rg2)), "per_anno": {int(a): float(np.prod(1 + rg2[anno[i0:] == a]) - 1) for a in (2025, 2026)},
                   "discesa_oraria": float((X2 / np.maximum.accumulate(X2) - 1).min()), "giorni": int(len(rg2)),
                   "stop": [(sc.data(int(e["giorno"])), int(e["ora"])) for e in s["eventi"] if e["giorno"] >= I0_GIORNO]}
    o["stop_tutti"] = [(sc.data(int(e["giorno"])), int(e["ora"])) for e in s["eventi"]]
    wk_all = Eall[7::7] / Eall[:-7:7] - 1
    o["_wk"] = wk_all
    if rif is not None:
        d = wk_all - rif["_wk"]
        lun_s = g[0] + 7 * np.arange(len(d))
        m_sv = lun_s + 6 <= FINE_SV
        m22 = m_sv & (lun_s >= sc.giorno(2022, 1, 3))
        m_ch = lun_s >= I0_GIORNO
        o["diff_settimane"] = {"sviluppo": c275.tdiff(d[m_sv]), "2022_2024": c275.tdiff(d[m22]), "chiuso": c275.tdiff(d[m_ch])}
    return o


def senza_wk(o):
    return {k: v for k, v in o.items() if k != "_wk"}


def carica(nome):
    f = CACHE / f"{nome}.pkl"
    return pickle.loads(f.read_bytes()) if f.exists() else None


def metti(nome, s):
    (CACHE / f"{nome}.pkl").write_bytes(pickle.dumps({k: s[k] for k in ("E", "Xh", "eventi", "spese_tot")}))


def base_e_T1s(esec="tocco"):
    b, t = carica(f"F5_base_{esec}"), carica(f"F5_T1_s_{esec}")
    if b is None or t is None:
        c, pr_ = cx()
        rb = corri_F5(pr_["W"]["F5"]["base"], (esec,))[esec]["s"]
        rt = corri_F5(pr_["W"]["F5"]["T1_s"], (esec,))[esec]["s"]
        metti(f"F5_base_{esec}", rb)
        metti(f"F5_T1_s_{esec}", rt)
        b, t = carica(f"F5_base_{esec}"), carica(f"F5_T1_s_{esec}")
    return b, t


# ------------------------------------------------------------------------------------------------------------- parti
def parte_rifai():
    c, pr_, g, i0, isv = info()
    run = c278.esegui(c, pr_)
    log("motore: 7 varianti x 3 esecuzioni")
    for (st_, v), r in run.items():
        for e in c278.ESECUZIONI:
            metti(f"{st_}_{v}_{e}", r[e]["s"])
    out_m, serie = c278.misura_tutto(c, pr_, run, i0)
    rif = json.loads((RIS_CH / "risultati_chiuso.json").read_text())
    out = {"ultimo_giorno": sc.data(int(g[-1])), "ultimo_giorno_prova": rif["ultimo_giorno_data"], "giorni_chiuso": int(len(g) - i0), "confronti": {}}
    peggiore = 0.0
    for e, vv in out_m["esecuzioni"].items():
        for nome, m in vv.items():
            r_ = rif["esecuzioni"][e][nome]
            dif = {k: abs(float(m[k]) - float(r_[k])) for k in ("rendimento_composto", "sharpe_365", "perdite_somma") if k in m}
            peggiore = max(peggiore, max(dif.values()))
            st_, v = nome.split("_", 1)
            fs = RIS_CH / f"giorni_{st_}_{v}_{e}.csv.gz"
            if fs.exists():
                sal = pd.read_csv(fs)
                E2 = serie[(st_, v, e)][1]
                dif["serie_salvata_max"] = float(np.abs(E2 / sal["capitale_fine_giorno"].to_numpy() - 1).max())
                peggiore = max(peggiore, dif["serie_salvata_max"])
            out["confronti"][f"{nome}_{e}"] = {"mio_composto": float(m["rendimento_composto"]), "prova_composto": float(r_["rendimento_composto"]), **dif}
    out["differenza_peggiore"] = peggiore
    # lo sviluppo: le serie della prova (file del 73d3860) contro la corsa continua aperta
    sv = {}
    for (st_, v), fn in c278.FILE_PROVA.items():
        sal = pd.read_csv(RIS_SV / fn)
        E = run[(st_, v)]["tocco"]["s"]["E"][:len(sal)]
        sv[f"{st_}_{v}"] = float(np.abs(E / sal["capitale_fine_giorno"].to_numpy() - 1).max())
    out["sviluppo_contro_file_della_prova_max"] = sv
    # il registro: numeri delle righe del chiuso contro i miei
    reg = pd.read_csv(RADICE / "research" / "trials" / "duecentosettantottesima_chiuso.csv")
    out["registro_righe"] = int(len(reg))
    rr = {}
    for _, row in reg.iterrows():
        mis = json.loads(row["misure"])
        idv = row["id_variante"]
        for e in out_m["esecuzioni"]:
            if idv.endswith("_" + e):
                nome = idv[: -len(e) - 1]
                if nome in out_m["esecuzioni"][e]:
                    rr[idv] = abs(float(mis["rendimento_composto"]) - float(out_m["esecuzioni"][e][nome]["rendimento_composto"]))
    out["registro_differenza_max"] = max(rr.values()) if rr else None
    out["registro_confrontate"] = len(rr)
    st = run[("F5", "T1_s")]["tocco"]["P"]["stat"]
    out["F5_T1_s_stat_ore"] = st
    out["F5_base_stat_ore"] = run[("F5", "base")]["tocco"]["P"]["stat"]
    log("differenza peggiore", peggiore, "sviluppo", sv)
    salva("rifai", out)


def parte_taglio():
    """Per alcuni lunedi' (anche del 2025-2026): tutte le righe del pannello dal lunedi' in poi rimescolate (prezzi, volumi, funding), poi
    universo, volatilita', funding dei 7 giorni, banda di F5, tendenze e pesi di T1_s, T1_m e T2_e rifatti: la riga del lunedi' deve restare uguale."""
    c, pr_ = cx()
    pan, ps = c["pan"], c["ps"]
    rng = np.random.default_rng(278)
    campione = [sc.giorno(2021, 3, 1), sc.giorno(2022, 6, 13), sc.giorno(2024, 3, 4), sc.giorno(2025, 1, 6), sc.giorno(2025, 4, 7),
                sc.giorno(2025, 10, 13), sc.giorno(2026, 6, 1), sc.giorno(2026, 11, 30)]
    lun_all = ps["lunedi"]
    Wt = {v: pr_["W"]["F5"][v] for v in ("base", "T1_s", "T1_m", "T2_e")}
    out = {}
    for gl in campione:
        k = int(np.flatnonzero(lun_all == gl)[0])
        i = int(gl - pan["t0"])
        pan2 = dict(pan)
        for key, v in pan.items():
            if isinstance(v, np.ndarray) and v.dtype.kind == "f" and v.shape[0] == pan["close"].shape[0]:
                v2 = v.copy()
                fut = v2[i:]
                if key == "funding":
                    v2[i:] = np.where(np.isfinite(fut), rng.normal(0, 0.002, fut.shape), fut)
                else:
                    v2[i:] = fut * np.exp(rng.normal(0, 0.4, fut.shape))
                pan2[key] = v2
        ps2 = te.pannello_settimane(pan2, log=lambda x: None, indicatori_si=False)
        lun2 = ps2["lunedi"] - pan2["t0"]
        sig2 = ot.sigma_30(pan2, lun2)
        ct2 = np.where(np.isfinite(sig2), -se.funding_7(pan2, lun2), np.nan)
        W52 = vq.pesi_banda(ct2, ps2["U"], sig2)
        t2 = d278.tendenze278(pan2, lun2)
        W2 = {"base": W52, "T1_s": p.pesi_sm(W52, sig2, t2["T1"], "s")[0], "T1_m": p.pesi_sm(W52, sig2, t2["T1"], "m")[0],
              "T2_e": p.pesi_e(ct2, ps2["U"], sig2, t2["T2"])[0]}
        k2 = int(np.flatnonzero(ps2["lunedi"] == gl)[0])
        r = {"universo_uguale": bool((ps2["U"][k2] == ps["U"][k]).all()),
             "pesi_uguali": {v: bool(np.allclose(W2[v][k2], Wt[v][k], atol=1e-15)) for v in Wt},
             "tendenza_T1_uguale": bool(np.array_equal(t2["T1"][k2], pr_["S"]["F5"]["tend"]["T1"][k])),
             "monete_con_peso_T1_s": int((Wt["T1_s"][k] != 0).sum())}
        # controllo che il rimescolo cambi davvero il lunedi' dopo
        if k + 1 < len(lun_all) and k2 + 1 < len(ps2["lunedi"]):
            r["il_lunedi_dopo_cambia"] = bool(not np.allclose(W2["T1_s"][k2 + 1], Wt["T1_s"][k + 1], atol=1e-12))
        out[sc.data(gl)] = r
        log(sc.data(gl), r)
    salva("taglio", out)


def parte_parita():
    """Pesi di F5 T1_s e T1_m di ogni lunedi' rifatti con le funzioni del bot (tendenza_20, sigma_30, filtro_tendenza) dai pesi di F5 della ricerca
    e dalle chiusure del pannello: devono essere uguali a quelli della prova."""
    from bot.portafoglio import f5 as bf
    c, pr_ = cx()
    pan, ps = c["pan"], c["ps"]
    C = np.asarray(pan["close"], float)
    t0 = int(pan["t0"])
    sim = pan["simboli"]
    W5 = pr_["W"]["F5"]["base"]
    sig = pr_["S"]["F5"]["sig"]
    out = {"righe": 0, "uguali_s": 0, "uguali_m": 0, "diff_max_s": 0.0, "diff_max_m": 0.0, "sigma_diff_max": 0.0, "tend_diverse": 0, "esempi": []}
    for k in range(len(ps["lunedi"])):
        nz = np.flatnonzero(W5[k])
        if len(nz) == 0:
            continue
        m = int(ps["lunedi"][k])
        pesi = {sim[j]: float(W5[k, j]) for j in nz}
        chius = {sim[j]: {d: float(C[d - t0, j]) for d in range(m - 40, m) if np.isfinite(C[d - t0, j])} for j in nz}
        sig_bot = {s: bf.sigma_30(chius[s], m) for s in pesi}
        sig_r = {sim[j]: float(sig[k, j]) for j in nz}
        out["sigma_diff_max"] = max(out["sigma_diff_max"], max(abs(sig_bot[s] / sig_r[s] - 1) for s in pesi))
        tend = {s: bf.tendenza_20(chius[s], m) for s in pesi}
        tr = {sim[j]: int(pr_["S"]["F5"]["tend"]["T1"][k, j]) for j in nz}
        out["tend_diverse"] += sum(tend[s] != tr[s] for s in pesi)
        out["righe"] += 1
        for modo in ("s", "m"):
            nuovi, _ = bf.filtro_tendenza(pesi, sig_bot, tend, modo)
            Wr = pr_["W"]["F5"]["T1_" + modo][k]
            ricerca = {sim[j]: float(Wr[j]) for j in np.flatnonzero(Wr)}
            chiavi = set(nuovi) | set(ricerca)
            dmax = max(abs(nuovi.get(s, 0.0) - ricerca.get(s, 0.0)) for s in chiavi)
            out[f"diff_max_{modo}"] = max(out[f"diff_max_{modo}"], dmax)
            if dmax < 1e-9 and set(nuovi) == set(ricerca):
                out[f"uguali_{modo}"] += 1
            elif len(out["esempi"]) < 5:
                out["esempi"].append({"lunedi": sc.data(m), "modo": modo, "diff": dmax})
    log(out)
    salva("parita", out)


def parte_ritardo():
    c, pr_ = cx()
    pan, ps = c["pan"], c["ps"]
    lun = ps["lunedi"] - pan["t0"]
    b, t = base_e_T1s()
    nb = numeri(b)
    out = {"F5": senza_wk(nb), "T1_s": senza_wk(numeri(t, nb))}
    for lag in (1, 2):
        tl = d278.tendenze278(pan, lun - lag)["T1"]
        s = corri_F5(pesi_F5("T1", "s", tl))["tocco"]["s"]
        out[f"T1_s_tendenza_di_{lag}_giorni_prima"] = senza_wk(numeri(s, nb))
        log(lag, out[f"T1_s_tendenza_di_{lag}_giorni_prima"]["chiuso"]["composto"])
    salva("ritardo", out)


def parte_orario():
    """Voce 14: pesi decisi con i dati delle 00:00 del lunedi', entrata all'apertura dell'ora h (0, 1, 4, 24 = martedi') e uscita all'ora h del
    lunedi' dopo, con le candele orarie (dove mancano, il rendimento della settimana). Conto settimanale senza stop, spese tutte a mercato."""
    c, pr_ = cx()
    ps = c["ps"]
    lun_all = ps["lunedi"]
    R0 = np.nan_to_num(ps["R"])
    Wv = {v: pr_["W"]["F5"][v] for v in ("base", "T1_s", "T1_m")}
    usate = np.flatnonzero(np.any([(w != 0).any(axis=0) for w in Wv.values()], axis=0))
    ORE = (0, 1, 4, 24)
    Rh = {h: R0.copy() for h in ORE}
    manca = 0
    coperte = {h: 0 for h in ORE}
    for j in usate:
        o = c["ore"](c["simboli"][j])
        if not len(o):
            manca += 1
            continue
        o = o[~o.index.duplicated(keep="last")]["open"]
        for h in ORE:
            a = o.reindex(lun_all * 24 + h).to_numpy(float)
            bb = o.reindex((lun_all + 7) * 24 + h).to_numpy(float)
            with np.errstate(all="ignore"):
                r = bb / a - 1
            ok = np.isfinite(r)
            Rh[h][ok, j] = r[ok]
            coperte[h] += int(ok.sum())
    righe = righe_F5(c)
    lg = lun_all[righe]
    m_sv = lg + 6 <= FINE_SV
    m_ch = lg >= I0_GIORNO
    out = {"monete_senza_ore": manca, "monete_usate": int(len(usate))}
    net = {}
    for v, W in Wv.items():
        out[v] = {}
        for h in ORE:
            d = te.conto(W * p.MM, Rh[h], ps["F"], c["costo"])
            x = d["netto"].to_numpy()[righe]
            net[(v, h)] = x
            out[v][f"ora_{h}"] = {"sviluppo_composto": float(np.prod(1 + x[m_sv]) - 1), "chiuso_composto": float(np.prod(1 + x[m_ch]) - 1),
                                  "chiuso_sharpe_sett": float(x[m_ch].mean() / x[m_ch].std(ddof=1) * math.sqrt(52))}
    for v in ("T1_s", "T1_m"):
        for h in ORE:
            dd = net[(v, h)] - net[("base", h)]
            out[f"diff_{v}_ora_{h}"] = {"sviluppo": c275.tdiff(dd[m_sv]), "chiuso": c275.tdiff(dd[m_ch])}
        a0 = out[f"diff_{v}_ora_0"]["chiuso"]["media_punti"]
        out[f"quota_persa_chiuso_{v}"] = {h: float(1 - out[f"diff_{v}_ora_{h}"]["chiuso"]["media_punti"] / a0) for h in ORE}
        s0 = out[f"diff_{v}_ora_0"]["sviluppo"]["media_punti"]
        out[f"quota_persa_sviluppo_{v}"] = {h: float(1 - out[f"diff_{v}_ora_{h}"]["sviluppo"]["media_punti"] / s0) for h in ORE}
    log({k: v for k, v in out.items() if k.startswith("quota")})
    salva("orario", out)


def _sp_oltre(W, oltre):
    """Spese settimanali di F5 (righe della prova) con i limiti riempiti solo oltre `oltre` dall'apertura delle 00:00 (c174.conta con costo_limite cambiato)."""
    from research.programma7 import centosettantaquattresima as c174
    c, _ = cx()
    vecchio = cs.costo_limite

    def nuovo(o, h, l, p1, compra, a_mercato):
        if (l < o * (1 - oltre)) if compra else (h > o * (1 + oltre)):
            return MAKER, True
        contro = (p1 / o - 1) if compra else (1 - p1 / o)
        return a_mercato + contro, False
    cs.costo_limite = nuovo
    try:
        ctx = {**c["ctx5"], "W5": W}
        righe = righe_F5(c)
        d = c174.conta(ctx, p.MM, int(righe[-1]) + 1)
    finally:
        cs.costo_limite = vecchio
    return d["spese"].to_numpy()[righe[0]:]


def parte_costi():
    c, pr_ = cx()
    out = {}
    res = {}
    for v in ("base", "T1_s", "T1_m"):
        W = pr_["W"]["F5"][v]
        extra = {"oltre5": _sp_oltre(W, 0.0005), "oltre10": _sp_oltre(W, 0.001)}
        res[v] = corri_F5(W, ("tocco", "oltre5", "oltre10", "misto27", "mercato", "mercato2"), extra)
    for e in res["base"]:
        nb = numeri(res["base"][e]["s"])
        out[e] = {"F5": senza_wk(nb)}
        for v in ("T1_s", "T1_m"):
            out[e][v] = senza_wk(numeri(res[v][e]["s"], nb))
        out[e]["spese_totali"] = {v: float(res[v][e]["s"]["spese_tot"]) for v in res}
        log(e, out[e]["F5"]["chiuso"]["composto"], out[e]["T1_s"]["chiuso"]["composto"], out[e]["T1_s"]["diff_settimane"]["chiuso"])
    salva("costi", out)


def parte_sensi():
    c, pr_ = cx()
    pan, ps = c["pan"], c["ps"]
    lun = ps["lunedi"] - pan["t0"]
    b, t = base_e_T1s()
    nb = numeri(b)
    out = {"T1_s (20, 5)": senza_wk(numeri(t, nb))}
    C = np.asarray(pan["close"], float)
    df = pd.DataFrame(C)
    for n in (16, 18, 22, 24):
        m = df.rolling(n, min_periods=n).mean().to_numpy()
        mm = np.full((len(lun), C.shape[1]), np.nan)
        ok = lun - 1 >= 0
        mm[ok] = m[lun[ok] - 1]
        tt = np.nan_to_num(np.sign(C[lun - 1] - mm), nan=0.0).astype(np.int8)
        s = corri_F5(pesi_F5("T1", "s", tt))["tocco"]["s"]
        out[f"finestra {n}"] = senza_wk(numeri(s, nb))
        log(n, out[f"finestra {n}"]["chiuso"]["composto"], out[f"finestra {n}"]["sviluppo"]["composto_2022_2024"])
    for ml in (4, 6, 8):
        s = corri_F5(pesi_F5("T1", "s", min_lato=ml))["tocco"]["s"]
        out[f"minimo del lato {ml}"] = senza_wk(numeri(s, nb))
        log(ml, out[f"minimo del lato {ml}"]["chiuso"]["composto"])
    salva("sensi", out)


def parte_misure():
    c, pr_, g, i0, isv = info()
    ps = c["ps"]
    b, t = base_e_T1s()
    out = {}
    btc = c["simboli"].index("BTCUSDT")
    R = np.nan_to_num(c["R"])
    mese = pd.to_datetime(g * 86400, unit="s").to_period("M")
    rb_m = pd.Series(R[:, btc]).groupby(mese).apply(lambda x: float(np.prod(1 + x) - 1))
    clima = rb_m.map(lambda x: "rialzo" if x > 0.10 else ("ribasso" if x < -0.10 else "laterale"))
    for periodo, sl in (("sviluppo", slice(0, isv + 1)), ("chiuso", slice(i0, len(g)))):
        out[periodo] = {}
        for nome, s in (("F5", b), ("T1_s", t)):
            E = s["E"]
            Eall = np.concatenate([[1.0], E])
            rg = (E / Eall[:-1] - 1)[sl]
            mm = mese[sl]
            E2 = np.cumprod(1 + rg)
            E2a = np.concatenate([[1.0], E2])
            dd = E2a / np.maximum.accumulate(E2a) - 1
            lunga = cur = 0
            for x in dd < 0:
                cur = cur + 1 if x else 0
                lunga = max(lunga, cur)
            lg_ = np.log1p(rg)
            top5 = np.argsort(rg)[-5:]
            senza5 = rg.copy()
            senza5[top5] = 0
            rm = pd.Series(rg).groupby(mm).apply(lambda x: float(np.prod(1 + x) - 1))
            top3m = rm.sort_values().index[-3:]
            senza3 = rg.copy()
            senza3[np.isin(mm, top3m)] = 0
            cl = {}
            for k_ in ("rialzo", "laterale", "ribasso"):
                msk = np.isin(mm, clima[clima == k_].index)
                cl[k_] = {"mesi": int(len(set(mm[msk]))), "media_giorno_punti": float(rg[msk].mean() * 100) if msk.any() else None,
                          "composto": float(np.prod(1 + rg[msk]) - 1)}
            out[periodo][nome] = {"composto": float(E2[-1] - 1), "volatilita_annua": float(rg.std(ddof=1) * math.sqrt(365)),
                                  "sortino": float(rg.mean() / math.sqrt((np.minimum(rg, 0) ** 2).mean()) * math.sqrt(365)),
                                  "discesa_giorni": float(dd.min()), "durata_discesa_piu_lunga_giorni": int(lunga),
                                  "quota_log_5_giorni_migliori": float(lg_[top5].sum() / lg_.sum()), "composto_senza_5_giorni_migliori": float(np.prod(1 + senza5) - 1),
                                  "quota_log_3_mesi_migliori": float(lg_[np.isin(mm, top3m)].sum() / lg_.sum()),
                                  "mesi_migliori": [(str(x), float(rm[x])) for x in top3m], "composto_senza_3_mesi_migliori": float(np.prod(1 + senza3) - 1),
                                  "climi": cl, "giorni_positivi": float((rg > 0).mean())}
    # le settimane: differenza T1_s - F5 sul chiuso, le 5 migliori, per moneta (lordo dei pesi diversi)
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    W0, W1s = pr_["W"]["F5"]["base"][righe] * p.MM, pr_["W"]["F5"]["T1_s"][righe] * p.MM
    Rw, Fw = np.nan_to_num(ps["R"][righe]), ps["F"][righe]
    Ew = lambda s: np.concatenate([[1.0], s["E"]])[::7]
    wb, wt = Ew(b)[1:] / Ew(b)[:-1] - 1, Ew(t)[1:] / Ew(t)[:-1] - 1
    for periodo, msk in (("sviluppo", lg + 6 <= FINE_SV), ("chiuso", lg >= I0_GIORNO)):
        d = (wt - wb)[msk]
        top = np.argsort(d)[-5:]
        lw = np.log1p(wt[msk]) - np.log1p(wb[msk])
        # contributo per moneta del prezzo e del funding (pesi T1_s - F5) e quota delle prime 5 monete
        contr = ((W1s - W0) * Rw - (W1s - W0) * Fw)[msk].sum(axis=0)
        ordn = np.argsort(contr)[::-1]
        tot = contr.sum()
        # quanto viene dal lato comprato e dal venduto
        Dl = np.where((W0 > 0) | (W1s > 0), W1s - W0, 0)
        Ds = np.where((W0 < 0) | (W1s < 0), W1s - W0, 0)
        out[periodo]["differenza_settimane"] = {
            "settimane": int(msk.sum()), "media_punti": float(d.mean() * 100), "settimane_meglio": float((d > 0).mean()),
            "quota_somma_5_settimane_migliori": float(d[top].sum() / d.sum()), "quota_log_5_settimane_migliori": float(lw[top].sum() / lw.sum()),
            "settimane_migliori": [(sc.data(int(lg[msk][k])), float(d[k])) for k in top],
            "media_senza_5_migliori_punti": float(np.delete(d, top).mean() * 100),
            "t_senza_5_migliori": c275.tdiff(np.delete(d, top))["t_settimane_efficaci"],
            "contributo_per_moneta_somma_punti": float(tot * 100),
            "prime_5_monete": [(c["simboli"][j], float(contr[j] * 100)) for j in ordn[:5]],
            "quota_prime_5_monete": float(contr[ordn[:5]].sum() / tot), "quota_prima_moneta": float(contr[ordn[0]] / tot),
            "ultime_3_monete": [(c["simboli"][j], float(contr[j] * 100)) for j in ordn[-3:]],
            "lato_comprato_punti": float(((Dl * Rw - Dl * Fw)[msk]).sum() * 100), "lato_venduto_punti": float(((Ds * Rw - Ds * Fw)[msk]).sum() * 100),
            "funding_della_differenza_punti": float((-(W1s - W0) * Fw)[msk].sum() * 100)}
        # esposizione netta e numero di monete per lato
        net = W1s.sum(axis=1)[msk]
        out[periodo]["esposizione_T1_s"] = {"netta_media": float(net.mean()), "netta_min": float(net.min()), "netta_max": float(net.max()),
                                           "comprate_mediana": float(np.median((W1s[msk] > 0).sum(axis=1))), "vendute_mediana": float(np.median((W1s[msk] < 0).sum(axis=1))),
                                           "comprate_min": int((W1s[msk] > 0).sum(axis=1).min()), "vendute_min": int((W1s[msk] < 0).sum(axis=1).min())}
        net0 = W0.sum(axis=1)[msk]
        out[periodo]["esposizione_F5"] = {"netta_media": float(net0.mean()), "netta_min": float(net0.min()), "netta_max": float(net0.max())}
        # rendimento medio per settimana contro il costo medio
        out[periodo]["settimana_media_T1_s_punti"] = float(wt[msk].mean() * 100)
        log(periodo, out[periodo]["differenza_settimane"]["quota_somma_5_settimane_migliori"], out[periodo]["differenza_settimane"]["prime_5_monete"])
    out["definizione_climi"] = "mese solare di Bitcoin (rendimento chiusura su chiusura composto) oltre +10% rialzo, sotto -10% ribasso, altrimenti laterale"
    salva("misure", out)


def parte_rischio():
    """Peso per moneta (con il 300%) al lunedi' e a meta' settimana, e la settimana peggiore al limite: per ogni ora, comprati al minimo
    e venduti al massimo della stessa ora (rispetto all'apertura del lunedi'), con le candele orarie di `rapporti_orari`."""
    from research.programma7 import centosettantaquattresima as c174
    c, pr_ = cx()
    ps = c["ps"]
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    out = {}
    for v in ("base", "T1_s"):
        W = pr_["W"]["F5"][v]
        Wm = W[righe] * p.MM
        pm = np.abs(Wm).max(axis=1)
        km = int(np.argmax(pm))
        G, st = c174.rapporti_orari({**c["ctx5"], "W5": W}, righe, lg, anno)
        peggio, chiusure_min, deriva_max = [], [], []
        for k, (nz, C, Lo, Hi) in enumerate(G):
            w = W[righe[k], nz] * p.MM
            X = np.where(w > 0, Lo, Hi)
            V = 1 + (X - 1) @ w
            Vc = 1 + (C - 1) @ w
            peggio.append(float(V.min() - 1))
            chiusure_min.append(float(Vc.min() - 1))
            # peso a meta' settimana: valore della posizione / conto alla chiusura di ogni ora
            pos = np.abs(w * C) / np.maximum(Vc, 1e-9)[:, None]
            deriva_max.append(float(pos.max()))
        peggio, chiusure_min, deriva_max = np.array(peggio), np.array(chiusure_min), np.array(deriva_max)
        ch = lg >= I0_GIORNO
        kk = int(np.argmin(peggio))
        out[v] = {"peso_moneta_max_lunedi": float(pm.max()), "data": sc.data(int(lg[km])), "moneta": c["simboli"][int(np.argmax(np.abs(Wm[km])))],
                  "lunedi_oltre_0.90": int((pm > 0.90).sum()), "lunedi_oltre_0.90_chiuso": int((pm[ch] > 0.90).sum()),
                  "lunedi_oltre_0.60": int((pm > 0.60).sum()), "peso_moneta_p99": float(np.percentile(pm, 99)),
                  "peso_max_chiuso": float(pm[ch].max()), "peso_max_meta_settimana": float(deriva_max.max()),
                  "settimane_meta_oltre_0.90": int((deriva_max > 0.90).sum()),
                  "peggiore_al_limite_settimana": float(peggio.min()), "data_peggiore": sc.data(int(lg[kk])),
                  "peggiore_al_limite_chiuso": float(peggio[ch].min()), "data_peggiore_chiuso": sc.data(int(lg[ch][np.argmin(peggio[ch])])),
                  "peggiore_chiusure_orarie": float(chiusure_min.min()), "settimane_limite_sotto_meno_35": int((peggio < -0.35).sum()),
                  "settimane_limite_sotto_meno_60": int((peggio < -0.60).sum()),
                  "lorda_max": float(np.abs(Wm).sum(axis=1).max()), "netta_min": float(Wm.sum(axis=1).min()), "netta_max": float(Wm.sum(axis=1).max()),
                  "comprate_min": int((Wm > 0).sum(axis=1).min()), "vendute_min": int((Wm < 0).sum(axis=1).min()),
                  "stat_ore": {k: x for k, x in st.items() if k != "per_anno"}, "stat_ore_per_anno": st.get("per_anno")}
        log(v, {k: out[v][k] for k in ("peso_moneta_max_lunedi", "peggiore_al_limite_settimana", "peggiore_al_limite_chiuso", "lunedi_oltre_0.90")})
    out["liquidazione"] = ("lorda 3 (ogni lato 1,5): con il margine di mantenimento all'1-5% del valore la liquidazione arriva fra -85% e -97% del conto; "
                           "il limite prudente orario (comprati al minimo e venduti al massimo della stessa ora) e' piu' severo di ogni percorso vero")
    salva("rischio", out)


def parte_dati():
    from research.programma6 import buchi_archivio as ba
    c, pr_ = cx()
    pan, ps = c["pan"], c["ps"]
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    ch = lg >= I0_GIORNO
    t0 = int(pan["t0"])
    out = {}
    fs = pan["funding_stimato"]
    V = pan["quote_volume"]
    Cc = pan["close"]
    for v in ("base", "T1_s"):
        W = pr_["W"]["F5"][v][righe]
        T = W != 0
        n_st = n_st_seg = n_zero = n_fermo = 0
        for k in np.flatnonzero(ch):
            i = int(lg[k] - t0)
            for j in np.flatnonzero(T[k]):
                n_st += bool(fs[i:i + 7, j].any())
                n_st_seg += bool(fs[i - 7:i, j].any())
                n_zero += bool((np.nan_to_num(V[i:i + 7, j]) == 0).any())
                n_fermo += bool((np.nan_to_num(V[i - 1, j]) == 0))
        out[v] = {"monete_settimana_chiuso": int(T[ch].sum()), "funding_stimato_nella_settimana": n_st, "funding_stimato_nel_segnale": n_st_seg,
                  "volume_zero_nella_settimana": n_zero, "volume_zero_la_domenica": n_fermo}
    # funding stimato per mese nel 2026 (tutte le monete)
    gi = np.arange(sc.giorno(2026, 1, 1), t0 + fs.shape[0])
    mesi = pd.to_datetime(gi * 86400, unit="s").to_period("M")
    q = fs[gi - t0].sum(axis=1)
    out["funding_stimato_giorni_moneta_per_mese_2026"] = {str(m): int(q[mesi == m].sum()) for m in sorted(set(mesi))}
    out["ultimo_giorno_pannello"] = sc.data(int(t0 + fs.shape[0] - 1))
    # buchi dell'archivio per le monete tenute da T1_s nel chiuso
    W = pr_["W"]["F5"]["T1_s"][righe]
    tenute = sorted(set(np.flatnonzero((W[ch] != 0).any(axis=0)).tolist()))
    buchi = {}
    for j in tenute:
        s = pan["simboli"][j]
        gg = [x for x in ba.giorni_mancanti(s, I0_GIORNO - 40) if x <= int(lg[-1]) + 6]
        if gg:
            buchi[s] = [sc.data(int(x)) for x in gg]
    out["buchi_monete_tenute_chiuso"] = {"monete_con_buchi": len(buchi), "monete_tenute": len(tenute), "giorni_moneta": int(sum(len(x) for x in buchi.values())),
                                         "esempi": dict(list(buchi.items())[:15])}
    # 28 ottobre 2026 nel pannello
    i28 = sc.giorno(2026, 10, 28) - t0
    out["28_ottobre_2026_chiusure_presenti"] = int(np.isfinite(Cc[i28]).sum()) if 0 <= i28 < Cc.shape[0] else None
    out["27_ottobre_2026_chiusure_presenti"] = int(np.isfinite(Cc[i28 - 1]).sum()) if 0 <= i28 - 1 < Cc.shape[0] else None
    log(out)
    salva("dati", out)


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
             "gruppo_n": len(c["gruppo"]), "varianti_278_nel_gruppo": sorted(x for x in c["gruppo"] if x.endswith("_278"))}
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
    """F5 T1_s (e F5 com'e', T1_m) nell'esame dello sviluppo con le 24 serie della prova (dai file salvati del 73d3860)."""
    g0 = int(se.INIZIO)
    lun_s = (g0 + 7 * np.arange(208)).astype(np.int64)
    nuove = {}
    for st_ in ("G11", "F5"):
        for tn in p.TEND:
            for modo in p.MODI:
                f = pd.read_csv(RIS_SV / f"giorni_{st_}_{tn}_{modo}.csv.gz")
                E = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
                nuove[f"{st_}_{tn}_{modo}_278"] = pd.Series(E[7::7] / E[:-7:7] - 1, index=lun_s)
    bm = ast.mazzo()
    out = {"F5_T1_s_come_candidata": esame_di(nuove, ["F5_T1_s_278", "F5_T1_m_278", "F5_T2_e_278", "G11_T1_s_278"], bm)}
    fb = pd.read_csv(RIS_SV / "base_F5_278.csv.gz")
    E = np.concatenate([[1.0], fb["capitale_fine_giorno"].to_numpy()])
    n2 = dict(nuove)
    n2["F5x300_278"] = pd.Series(E[7::7] / E[:-7:7] - 1, index=lun_s)
    out["F5_300_confronto"] = esame_di(n2, ["F5x300_278"], bm)
    log(out["F5_T1_s_come_candidata"].get("F5_T1_s_278"), out["F5_300_confronto"].get("F5x300_278"))
    salva("esame", out)


def parte_scelta():
    """Quanto e' insolito il massimo delle 12 varianti di F5 sul 2022-2024 (differenza settimanale contro F5, t con le settimane efficaci) se
    nessuna variante aiutasse: ricampionamento a blocchi di 8 settimane delle 12 differenze insieme, ciascuna portata a media zero."""
    g0 = int(se.INIZIO)
    lun_s = (g0 + 7 * np.arange(208)).astype(np.int64)
    m22 = lun_s >= sc.giorno(2022, 1, 3)
    fb = pd.read_csv(RIS_SV / "base_F5_278.csv.gz")
    Eb = np.concatenate([[1.0], fb["capitale_fine_giorno"].to_numpy()])
    wb = Eb[7::7] / Eb[:-7:7] - 1
    D, nomi = [], []
    for tn in p.TEND:
        for modo in p.MODI:
            f = pd.read_csv(RIS_SV / f"giorni_F5_{tn}_{modo}.csv.gz")
            E = np.concatenate([[1.0], f["capitale_fine_giorno"].to_numpy()])
            D.append((E[7::7] / E[:-7:7] - 1 - wb)[m22])
            nomi.append(f"{tn}_{modo}")
    D = np.array(D)
    tt = lambda X: X.mean(axis=1) / (X.std(axis=1, ddof=1) / math.sqrt(X.shape[1]))
    oss = tt(D)
    D0 = D - D.mean(axis=1, keepdims=True)
    rng = np.random.default_rng(2780)
    n, b = D.shape[1], 8
    mx = []
    for _ in range(4000):
        st = rng.integers(0, n - b + 1, size=int(math.ceil(n / b)))
        X = np.concatenate([D0[:, s_:s_ + b] for s_ in st], axis=1)[:, :n]
        mx.append(tt(X).max())
    mx = np.array(mx)
    out = {"t_semplice_2022_2024": dict(zip(nomi, oss.tolist())), "massimo_osservato": float(oss.max()), "variante_del_massimo": nomi[int(np.argmax(oss))],
           "quota_del_caso_con_massimo_almeno_cosi": float((mx >= oss.max()).mean()),
           "t_T1_s_da_sola_quota_del_caso": float((mx >= oss[nomi.index("T1_s")]).mean()),
           "nota": "t semplice (settimane come indipendenti) sulle 156 settimane del 2022-2024; il caso = le 12 differenze a media zero, blocchi di 8"}
    log(out["massimo_osservato"], out["quota_del_caso_con_massimo_almeno_cosi"])
    salva("scelta", out)


def parte_legame():
    """La differenza settimanale di F5 T1_s contro F5 sul chiuso, accanto a quella di G1 T1_s contro G1 (prova 275, chiuso, gia' visto alle 17:48)
    e di G11 T1_s contro G11: correlazione e quanto della differenza di F5 si spiega con quella di G1."""
    def wk(f):
        d = pd.read_csv(f)
        E = np.concatenate([[1.0], d["capitale_fine_giorno"].to_numpy()])
        n = (len(E) - 1) // 7
        return pd.Series(E[7:7 * n + 1:7] / E[:7 * n:7] - 1, index=d["giorno"].to_numpy()[:7 * n:7])
    out = {"file_275": sorted(x.name for x in RIS_275CH.glob("giorni_*tocco*"))}
    f5 = wk(RIS_CH / "giorni_F5_T1_s_tocco.csv.gz") - wk(RIS_CH / "giorni_F5_base_tocco.csv.gz")
    g11 = wk(RIS_CH / "giorni_G11_T1_s_tocco.csv.gz") - wk(RIS_CH / "giorni_G11_base_tocco.csv.gz")
    cand_t = [RIS_275CH / "giorni_T1_s_tocco.csv.gz"]
    cand_b = [RIS_275CH / "giorni_G1_tocco.csv.gz"]
    out["file_usati_275"] = [str(cand_t[0].name) if cand_t else None, str(cand_b[0].name) if cand_b else None]
    if cand_t and cand_b:
        g1 = wk(cand_t[0]) - wk(cand_b[0])
        x = pd.concat([f5.rename("F5"), g1.rename("G1"), g11.rename("G11")], axis=1).dropna()
        out["settimane_comuni"] = int(len(x))
        out["correlazione_F5_G1"] = float(x["F5"].corr(x["G1"]))
        out["correlazione_F5_G11"] = float(x["F5"].corr(x["G11"]))
        out["correlazione_G1_G11"] = float(x["G1"].corr(x["G11"]))
        bcoef = float(np.polyfit(x["G1"], x["F5"], 1)[0])
        res = x["F5"] - bcoef * x["G1"]
        out["F5_su_G1_coefficiente"] = bcoef
        out["F5_residuo_dopo_G1"] = c275.tdiff(res.to_numpy() - 0) | {"nota": "residuo con la media intera di F5 meno b x G1"}
        out["F5_diff"] = c275.tdiff(x["F5"].to_numpy())
        out["G1_diff"] = c275.tdiff(x["G1"].to_numpy())
        out["G11_diff"] = c275.tdiff(x["G11"].to_numpy())
        out["stesso_segno_F5_G1"] = float((np.sign(x["F5"]) == np.sign(x["G1"])).mean())
    log(out)
    salva("legame", out)


def parte_cinque():
    """Quanto della differenza T1_s - F5 (solo il prezzo) sta nei primi 5 minuti del lunedi' (il bot decide alle 00:05): candele da 5 minuti
    dell'archivio mensile (data.binance.vision, futures/um/monthly/klines/<S>/5m) scaricate in `<cache>/../k5_278` per i mesi-moneta della
    differenza dei pesi sul chiuso. Per ogni lunedi'-moneta coperto: apertura 00:00, 00:05, 01:00."""
    import zipfile
    import requests
    c, pr_ = cx()
    ps = c["ps"]
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    ch = lg >= I0_GIORNO
    D = (pr_["W"]["F5"]["T1_s"][righe] - pr_["W"]["F5"]["base"][righe]) * p.MM
    k5 = CACHE.parent / "k5_278"
    k5.mkdir(parents=True, exist_ok=True)
    pos = {s_: j for j, s_ in enumerate(c["simboli"])}
    # i mesi-moneta che coprono la differenza nel chiuso, in ordine di peso
    cand = []
    for k in np.flatnonzero(ch):
        for j in np.flatnonzero(D[k]):
            cand.append((abs(D[k, j]), c["simboli"][j], pd.to_datetime(int(lg[k]) * 86400, unit="s").strftime("%Y-%m")))
    agg = {}
    for w, s_, m in cand:
        agg[(s_, m)] = agg.get((s_, m), 0.0) + w
    tot = sum(agg.values())
    scelti, acc = [], 0.0
    for (s_, m), w in sorted(agg.items(), key=lambda x: -x[1]):
        scelti.append((s_, m))
        acc += w
        if acc >= 0.85 * tot:
            break
    scaricati = 0
    for s_, m in scelti:
        f = k5 / f"{s_}-5m-{m}.zip"
        if f.exists():
            continue
        u = f"https://data.binance.vision/data/futures/um/monthly/klines/{s_}/5m/{s_}-5m-{m}.zip"
        try:
            r = requests.get(u, timeout=60)
            if r.status_code == 200:
                f.write_bytes(r.content)
                scaricati += 1
        except Exception:
            pass
    o00, o05, o60 = (np.full(D.shape, np.nan) for _ in range(3))
    lun_idx = {int(x): q for q, x in enumerate(lg)}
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
        if t.max() > 1e14:
            t = t // 1000
        mi = t // 60000
        o = pd.Series(x[1].to_numpy(), index=mi)
        o = o[~o.index.duplicated()]
        for gd in np.unique(mi // 1440):
            q = lun_idx.get(int(gd))
            if q is not None:
                o00[q, j] = o.get(gd * 1440, np.nan)
                o05[q, j] = o.get(gd * 1440 + 5, np.nan)
                o60[q, j] = o.get(gd * 1440 + 60, np.nan)
    with np.errstate(all="ignore"):
        r05, r560 = o05 / o00 - 1, o60 / o05 - 1
    R0 = np.nan_to_num(ps["R"][righe])
    ok = np.isfinite(r05) & np.isfinite(r560) & (D != 0)
    cop = float(np.abs(D)[ok & ch[:, None]].sum() / np.abs(D)[ch].sum())
    Aa = np.where(ok, D * np.nan_to_num(r05), 0).sum(axis=1)[ch]
    Bb = np.where(ok, D * np.nan_to_num(r560), 0).sum(axis=1)[ch]
    Dd = np.where(ok, D * R0, 0).sum(axis=1)[ch]
    mt = lambda x: {"media_settimana_punti": float(x.mean() * 100), "t": float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if x.std() > 0 else 0.0}
    out = {"mesi_moneta_scelti": len(scelti), "scaricati_ora": scaricati, "copertura_della_differenza_dei_pesi_chiuso": cop,
           "prezzo_00_00_a_00_05": mt(Aa), "prezzo_00_05_a_01_00": mt(Bb), "prezzo_settimana_stesse_coppie": mt(Dd),
           "quota_della_settimana_nei_primi_5_minuti": float(Aa.sum() / Dd.sum()), "quota_nella_prima_ora": float((Aa + Bb).sum() / Dd.sum()),
           "nota": "solo il prezzo, pesi della differenza T1_s - F5 al 300%, senza spese e senza composizione; lunedi'-moneta con le tre aperture"}
    log(out)
    salva("cinque", out)


def parte_stop():
    """Voce 59: lo stop del motore guarda le chiusure orarie. Per ogni ora delle settimane: valore prudente (comprati al minimo e venduti al
    massimo dell'ora; per le monete senza candele orarie il minimo e il massimo del giorno dal pannello) contro la soglia dello stop (65% del
    massimo del conto fino a quell'ora). Conta le settimane in cui il valore prudente passa la soglia senza che lo stop sia scattato."""
    from research.programma7 import centosettantaquattresima as c174
    c, pr_ = cx()
    ps, pan = c["ps"], c["pan"]
    t0 = int(pan["t0"])
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    Hd, Ld, Od = pan["high"], pan["low"], pan["open"]
    out = {}
    for v in ("base", "T1_s"):
        W = pr_["W"]["F5"][v]
        s = carica(f"F5_{v}_tocco")
        G, st = c174.rapporti_orari({**c["ctx5"], "W5": W}, righe, lg, anno)
        Xh = s["Xh"]
        ripartenze = {int(e["riparte_periodo"]): None for e in s["eventi"]}
        fermi = set()
        for e in s["eventi"]:
            kk = int(np.searchsorted(lg, int(e["giorno"]), side="right") - 1)
            fermi.update(range(kk, int(e["riparte_periodo"])))
        inizio_fase = 0
        settimane = []
        dettagli = out.setdefault("_dettagli", {})
        for k, (nz, C, Lo, Hi) in enumerate(G):
            if k in ripartenze:
                inizio_fase = k * 168
            if k in fermi:
                continue                                    # settimana dello stop o fuori dal mercato
            w = W[righe[k], nz] * p.MM
            Lo, Hi = Lo.copy(), Hi.copy()
            i = int(lg[k] - t0)
            for q, j in enumerate(nz):
                if np.all(C[:-1, q] == 1.0) and np.all(Lo[:-1, q] == 1.0):          # moneta senza candele orarie in quella settimana
                    o0 = Od[i, j]
                    if np.isfinite(o0) and o0 > 0:
                        for dd in range(7):
                            lo_, hi_ = Ld[i + dd, j], Hd[i + dd, j]
                            if np.isfinite(lo_) and np.isfinite(hi_):
                                Lo[dd * 24:(dd + 1) * 24, q] = lo_ / o0
                                Hi[dd * 24:(dd + 1) * 24, q] = hi_ / o0
            X = np.where(w > 0, Lo, Hi)
            base_h = k * 168
            prima = Xh[inizio_fase:base_h]
            run_max = max(prima.max() if len(prima) else 1.0, 1.0 if inizio_fase == 0 else Xh[inizio_fase - 1])
            cap0 = Xh[base_h - 1] if base_h > 0 else 1.0
            if not np.isfinite(Xh[base_h:base_h + 168]).all() or (Xh[base_h:base_h + 168] == cap0).all():
                continue                                    # settimana fuori dal mercato dopo uno stop
            V = cap0 * (1 + (X - 1) @ w)
            soglia = 0.65 * np.maximum.accumulate(np.maximum(run_max, Xh[base_h:base_h + 168]))
            mrg = V / soglia - 1
            margine = float(mrg.min())
            settimane.append((int(lg[k]), margine, float((Xh[base_h:base_h + 168] / soglia - 1).min())))
            if margine < 0 and lg[k] >= I0_GIORNO:
                h0 = int(np.flatnonzero(mrg < 0)[0])
                peso_ord = np.argsort(-np.abs(w))
                dettagli.setdefault(v, []).append({"lunedi": sc.data(int(lg[k])), "prima_ora_sotto": h0, "giorno_ora": f"{sc.data(int(lg[k]) + h0 // 24)} {h0 % 24:02d}",
                                                   "cap_inizio": float(cap0), "soglia_all_ora": float(soglia[h0]), "valore_prudente": float(V[h0]),
                                                   "monete": [(c["simboli"][nz[q]], float(w[q])) for q in peso_ord],
                                                   "rendimento_settimana_motore": float(Xh[base_h + 167] / cap0 - 1)})
        a = np.array([x[1] for x in settimane])
        cl = np.array([x[2] for x in settimane])
        gi = np.array([x[0] for x in settimane])
        ch = gi >= I0_GIORNO
        sotto = [(sc.data(int(g_)), round(m_, 4), round(c_, 4)) for g_, m_, c_ in settimane if m_ < 0]
        out[v] = {"settimane": int(len(a)), "settimane_prudente_sotto_la_soglia": int((a < 0).sum()), "di_cui_chiuso": int((a[ch] < 0).sum()),
                  "elenco": sotto[:40], "elenco_chiuso": [x for x in sotto if x[0] >= "2025"], "margine_minimo_chiusure_orarie_chiuso": float(cl[ch].min()), "margine_minimo_prudente_chiuso": float(a[ch].min()),
                  "stop_del_motore": [(sc.data(int(e["giorno"])), int(e["ora"])) for e in s["eventi"]]}
        log(v, out[v]["settimane_prudente_sotto_la_soglia"], out[v]["di_cui_chiuso"], sotto[:8])
    salva("stop", out)


def parte_minuti():
    """Le settimane del chiuso in cui il valore prudente dell'ora passa la soglia dello stop (parte `stop`): il percorso al minuto col prezzo
    mark (data.binance.vision, futures/um/daily/markPriceKlines/<S>/1m) nel giorno dell'ora a rischio, agganciato alla chiusura oraria del
    motore dell'ora prima della mezzanotte di quel giorno. Il conto al minuto contro la soglia: lo stop sarebbe scattato?"""
    import io
    import zipfile
    import requests
    from research.programma7 import centosettantaquattresima as c174
    c, pr_ = cx()
    ps = c["ps"]
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    det = json.loads((QUI / "prova278_2026-12-19_esito_stop.json").read_text())["_dettagli"]
    k1 = CACHE.parent / "m1_278"
    k1.mkdir(parents=True, exist_ok=True)
    out = {}
    for v, L in det.items():
        W = pr_["W"]["F5"][v]
        s = carica(f"F5_{v}_tocco")
        Gall, _ = c174.rapporti_orari({**c["ctx5"], "W5": W}, righe, lg, anno)
        for x in L:
            gl = sc.giorno(*map(int, x["lunedi"].split("-")))
            k = int(np.flatnonzero(lg == gl)[0])
            nz, C, Lo, Hi = Gall[k]
            w = W[righe[k], nz] * p.MM
            h0 = int(x["prima_ora_sotto"])
            dd = h0 // 24
            giorno = gl + dd
            data = sc.data(int(giorno))
            M = np.ones((1440, len(nz)))
            coperte = 0.0
            for q, j in enumerate(nz):
                simb = c["simboli"][j]
                fz = k1 / f"{simb}-1m-{data}.zip"
                if not fz.exists():
                    u = f"https://data.binance.vision/data/futures/um/daily/markPriceKlines/{simb}/1m/{simb}-1m-{data}.zip"
                    try:
                        r = requests.get(u, timeout=60)
                        if r.status_code == 200:
                            fz.write_bytes(r.content)
                    except Exception:
                        pass
                ancora = C[dd * 24 - 1, q] if dd > 0 else 1.0           # chiusura oraria del motore alla mezzanotte del giorno (rispetto al lunedi')
                serie = None
                if fz.exists():
                    try:
                        with zipfile.ZipFile(fz) as z:
                            with z.open(z.namelist()[0]) as fh:
                                y = pd.read_csv(fh, header=None, usecols=[0, 1, 2, 3, 4])
                        y = y[pd.to_numeric(y[0], errors="coerce").notna()].astype(float)
                        tt = y[0].to_numpy(np.int64)
                        if tt.max() > 1e14:
                            tt = tt // 1000
                        mi = (tt // 60000) % 1440
                        o = pd.DataFrame({"o": y[1].to_numpy(), "h": y[2].to_numpy(), "l": y[3].to_numpy()}, index=mi)
                        o = o[~o.index.duplicated()].reindex(np.arange(1440)).ffill().bfill()
                        if np.isfinite(o.to_numpy()).all():
                            serie = o
                    except Exception:
                        serie = None
                if serie is not None:
                    rif = serie["o"].iloc[0]
                    M[:, q] = ancora * (serie["l"].to_numpy() if w[q] > 0 else serie["h"].to_numpy()) / rif
                    coperte += abs(w[q])
                else:                                                   # senza minuti: le chiusure orarie del motore (non prudenti)
                    M[:, q] = np.repeat(C[dd * 24:(dd + 1) * 24, q], 60)
            cap0 = x["cap_inizio"]
            V = cap0 * (1 + (M - 1) @ w)
            soglia = x["soglia_all_ora"]
            mnt = int(np.argmin(V))
            out[f"{v}_{x['lunedi']}"] = {"giorno": data, "soglia": soglia, "minimo_al_minuto_prudente": float(V.min()), "minuto": f"{mnt // 60:02d}:{mnt % 60:02d}",
                                         "margine": float(V.min() / soglia - 1), "stop_al_minuto": bool(V.min() <= soglia),
                                         "peso_coperto_dai_minuti": float(coperte / np.abs(w).sum()), "valore_prudente_orario": x["valore_prudente"]}
            log(v, x["lunedi"], out[f"{v}_{x['lunedi']}"])
    salva("minuti", out)


def parte_impatto():
    """Per la settimana del 31 agosto 2026 (T1_s, stop al minuto nella parte `minuti`): il percorso al minuto con l'apertura del mark di ogni
    minuto (non il caso peggiore), e cosa cambia nel chiuso se lo stop scatta: valore alla soglia, fuori fino al lunedi' dopo il giorno + 3,
    poi i rendimenti della serie della prova (stessi pesi). Una stima, non il motore."""
    import zipfile
    from research.programma7 import centosettantaquattresima as c174
    c, pr_, g, i0, isv = info()
    ps = c["ps"]
    righe = righe_F5(c)
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    W = pr_["W"]["F5"]["T1_s"]
    s = carica("F5_T1_s_tocco")
    G, _ = c174.rapporti_orari({**c["ctx5"], "W5": W}, righe, lg, anno)
    k1 = CACHE.parent / "m1_278"
    out = {}
    for lunedi, giorno_s in (("2026-08-31", "2026-09-02"), ("2026-08-03", "2026-08-06"), ("2025-03-24", "2025-03-26"), ("2026-08-17", "2026-08-22")):
        gl = sc.giorno(*map(int, lunedi.split("-")))
        gd = sc.giorno(*map(int, giorno_s.split("-")))
        k = int(np.flatnonzero(lg == gl)[0])
        nz, C, Lo, Hi = G[k]
        w = W[righe[k], nz] * p.MM
        dd = gd - gl
        M = np.ones((1440, len(nz)))
        for q, j in enumerate(nz):
            simb = c["simboli"][j]
            fz = k1 / f"{simb}-1m-{giorno_s}.zip"
            ancora = C[dd * 24 - 1, q] if dd > 0 else 1.0
            ok = False
            if fz.exists():
                with zipfile.ZipFile(fz) as z:
                    with z.open(z.namelist()[0]) as fh:
                        y = pd.read_csv(fh, header=None, usecols=[0, 1])
                y = y[pd.to_numeric(y[0], errors="coerce").notna()].astype(float)
                tt = y[0].to_numpy(np.int64)
                if tt.max() > 1e14:
                    tt = tt // 1000
                o = pd.Series(y[1].to_numpy(), index=(tt // 60000) % 1440)
                o = o[~o.index.duplicated()].reindex(np.arange(1440)).ffill().bfill()
                if np.isfinite(o.to_numpy()).all():
                    M[:, q] = ancora * o.to_numpy() / o.iloc[0]
                    ok = True
            if not ok:
                M[:, q] = np.repeat(C[dd * 24:(dd + 1) * 24, q], 60)
        base_h = k * 168
        cap0 = s["Xh"][base_h - 1]
        V = cap0 * (1 + (M - 1) @ w)
        det = json.loads((QUI / "prova278_2026-12-19_esito_stop.json").read_text())["_dettagli"]["T1_s"]
        soglia = next(x["soglia_all_ora"] for x in det if x["lunedi"] == lunedi)
        mn = int(np.argmin(V))
        r = {"minimo_al_minuto_apertura_mark": float(V.min()), "minuto": f"{mn // 60:02d}:{mn % 60:02d}", "soglia": soglia, "margine": float(V.min() / soglia - 1),
             "stop": bool(V.min() <= soglia)}
        if r["stop"]:
            E = s["E"]
            i_stop = int(np.flatnonzero(g == gd)[0])
            ripresa = gd + 3 + ((-(gd + 3 + 3)) % 7)                 # primo lunedi' >= giorno + 3
            i_rip = int(np.flatnonzero(g == ripresa)[0])
            chius = 0.0007 * 3.0                                       # chiusura a mercato di tutto (stima: commissione e scarto su una lorda di 3)
            v_stop = soglia * (1 - chius)
            fattore = v_stop / E[i_rip - 1]
            fin_nuovo = E[-1] * fattore / E[i0 - 1]
            r.update({"ripresa": sc.data(int(ripresa)), "valore_conto_motore_prima_della_ripresa": float(E[i_rip - 1]), "valore_dopo_lo_stop": float(v_stop),
                      "fattore": float(fattore), "chiuso_composto_motore": float(E[-1] / E[i0 - 1] - 1), "chiuso_composto_con_lo_stop_stima": float(fin_nuovo - 1),
                      "nota": "dopo la ripresa gli stessi rendimenti della serie (la ripresa del motore paga l'apertura intera: piccola differenza)"})
        out[lunedi] = r
        log(lunedi, r)
    salva("impatto", out)


def parte_caso():
    """La versione banale (voce 72): ogni lunedi' si tolgono da ogni lato lo stesso numero di monete che toglie T1_s, ma scelte a caso fra quelle
    del lato (dove T1_s non agisce, niente); poi inverso della volatilita' e somma 1 per lato, come `pesi_sm`. E il filtro rovesciato (via le
    monete d'accordo con la tendenza, stessa regola dei 5). Se il caso fa come T1_s, il guadagno viene dal togliere monete, non dalla tendenza."""
    c, pr_ = cx()
    S = pr_["S"]["F5"]
    W0, sig = S["W0"], S["sig"]
    tend = S["tend"]["T1"]
    Ws = pr_["W"]["F5"]["T1_s"]
    b, ts = base_e_T1s()
    nb = numeri(b)
    rif = senza_wk(numeri(ts, nb))
    rng = np.random.default_rng(27801)
    n_caso = 40
    ris = []
    for r_ in range(n_caso):
        W = W0.copy()
        for k in range(W0.shape[0]):
            for segno in (1.0, -1.0):
                lato = np.flatnonzero(W0[k] * segno > 0)
                tolte = int(((Ws[k, lato] == 0)).sum())
                if tolte == 0:
                    continue
                via = rng.choice(lato, size=tolte, replace=False)
                tenute = np.setdiff1d(lato, via)
                inv = 1.0 / sig[k, tenute]
                W[k, lato] = 0.0
                W[k, tenute] = segno * inv / inv.sum()
        s = corri_F5(W)["tocco"]["s"]
        n = numeri(s, nb)
        ris.append({"chiuso": n["chiuso"]["composto"], "sv22": n["sviluppo"]["composto_2022_2024"], "t_chiuso": n["diff_settimane"]["chiuso"]["t_settimane_efficaci"],
                    "media_chiuso": n["diff_settimane"]["chiuso"]["media_punti"], "t_22": n["diff_settimane"]["2022_2024"]["t_settimane_efficaci"],
                    "sharpe_chiuso": n["chiuso"]["sharpe"]})
        if r_ % 10 == 0:
            log("caso", r_, ris[-1])
    ch = np.array([x["chiuso"] for x in ris])
    s22 = np.array([x["sv22"] for x in ris])
    tc = np.array([x["t_chiuso"] for x in ris])
    out = {"T1_s": {"chiuso": rif["chiuso"]["composto"], "sv22": rif["sviluppo"]["composto_2022_2024"], "t_chiuso": rif["diff_settimane"]["chiuso"]["t_settimane_efficaci"]},
           "F5": {"chiuso": nb["chiuso"]["composto"], "sv22": nb["sviluppo"]["composto_2022_2024"]},
           "caso": {"estrazioni": n_caso, "chiuso_mediana": float(np.median(ch)), "chiuso_p10_p90": [float(np.percentile(ch, 10)), float(np.percentile(ch, 90))],
                    "chiuso_max": float(ch.max()), "quota_caso_almeno_T1_s_chiuso": float((ch >= rif["chiuso"]["composto"]).mean()),
                    "sv22_mediana": float(np.median(s22)), "sv22_max": float(s22.max()), "quota_caso_almeno_T1_s_sv22": float((s22 >= rif["sviluppo"]["composto_2022_2024"]).mean()),
                    "t_chiuso_mediana": float(np.median(tc)), "t_chiuso_max": float(tc.max()),
                    "sharpe_chiuso_mediana": float(np.median([x["sharpe_chiuso"] for x in ris]))}}
    # il filtro rovesciato: via dai lati le monete d'accordo con la tendenza (comprati in salita, venduti in discesa)
    Wr = p.pesi_sm(W0, sig, (-tend).astype(np.int8), "s")[0]
    s = corri_F5(Wr)["tocco"]["s"]
    n = senza_wk(numeri(s, nb))
    out["rovesciato"] = {"chiuso": n["chiuso"]["composto"], "sv22": n["sviluppo"]["composto_2022_2024"], "t_chiuso": n["diff_settimane"]["chiuso"]["t_settimane_efficaci"],
                         "media_chiuso": n["diff_settimane"]["chiuso"]["media_punti"], "sharpe_chiuso": n["chiuso"]["sharpe"]}
    log(out)
    salva("caso", out)


PARTI = {"rifai": parte_rifai, "taglio": parte_taglio, "parita": parte_parita, "ritardo": parte_ritardo, "orario": parte_orario, "costi": parte_costi,
         "sensi": parte_sensi, "misure": parte_misure, "rischio": parte_rischio, "dati": parte_dati, "esame": parte_esame, "scelta": parte_scelta,
         "legame": parte_legame, "cinque": parte_cinque, "stop": parte_stop, "minuti": parte_minuti, "impatto": parte_impatto, "caso": parte_caso}
for parte in A.parti.split(","):
    log("PARTE", parte)
    PARTI[parte]()
log("FINE")
