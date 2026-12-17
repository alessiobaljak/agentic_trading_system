"""Prova 252 (DUECENTOCINQUANTADUESIMA.md, regole e3ac5b7): le 82 formule senza settori di «101 Formulaic Alphas», scelte ogni mese sui 180 giorni prima,
segnale a ranghi nel motore di G1. Il codice che traduce le formule sta FUORI dal repository (diritti WorldQuant): si importa da
``ALPHA101_PERCORSO`` (se la variabile e' impostata) oppure da ``research/data/alpha101/alpha101.py``; l'impronta del file si scrive nei risultati.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentocinquantaduesima fase1   (formule, scelta mensile, cancello 0)
                              python3 -m research.programma7.duecentocinquantaduesima fase2   (rendimenti, controllo a caso, esame, compagne)
Solo il periodo di sviluppo (fino al 31 dicembre 2024).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiquattresima as vq
from research.programma7 import prima as g1
from research.programma7 import duecentotrentunesima as m231
from research.programma7.duecentoventiquattresima import sharpe, disc, comp, anni_neg, serie_del, riferimento_g1, misure as misure_w
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentocinquantaduesima"
ID = "duecentocinquantaduesima"
SEME = 252
GIRI_CASO = 100
GIRI_MESC = 200
STORIA = 180
MIN_MONETE = 20
D0 = sc.giorno(2021, 7, 1)                      # primo giorno di decisione
ULTIMO_LUN = 20080                              # 23 dicembre 2024 (ultima settimana finita)
FINE_GIORNI = ULTIMO_LUN + 7                    # esclusivo: ultimo giorno di decisione 29 dicembre 2024
PRIMO_LUN = int(g1.lunedi_del_giorno(np.array([D0]))[0]) + 7      # 5 luglio 2021: la prima settimana intera
CACHE = Path(os.environ.get("ALPHA101_CACHE", "/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/cache252"))


def carica_formule():
    p = Path(os.environ.get("ALPHA101_PERCORSO", str(QUI.parent / "data" / "alpha101" / "alpha101.py")))
    spec = importlib.util.spec_from_file_location("alpha101", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m, hashlib.sha256(p.read_bytes()).hexdigest()


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "giorno (decisione 00:00 UTC), settimane lunedi-domenica", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- formule e punteggi
def prepara_formule(log=print):
    A, impronta = carica_formule()
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    dec_tutti = np.arange(int(ps["lunedi"][0]), FINE_GIORNI, dtype=np.int64)
    Ud_tutti = g1.universo_del_giorno(dec_tutti, ps["lunedi"], ps["U"])
    pool = np.zeros(pan["close"].shape, bool)
    s_ = dec_tutti - 1 - t0
    pool[s_] = Ud_tutti
    A.imposta_pool(pool)
    D = A.derivati(*(pan[k] for k in ("open", "high", "low", "close", "quote_volume")))
    nomi, RK = [], []
    for num, f in A.formule(D):
        with np.errstate(all="ignore"):
            x = f()
        x = np.where(np.isfinite(x), x, np.nan)
        RK.append(A.rk(x).astype(np.float32))
        nomi.append(num)
    RK = np.stack(RK)
    log(f"formule calcolate: {len(nomi)}")
    return {"A": A, "impronta": impronta, "pan": pan, "ps": ps, "t0": t0, "RK": RK, "nomi": nomi, "pool": pool}


def punteggi(P: dict):
    """Rendimento lungo-corto giornaliero di ogni formula (decisione d: formula al giorno d-1, rendimento del giorno d); poi z mensili."""
    pan, ps, t0, RK = P["pan"], P["ps"], P["t0"], P["RK"]
    d_tr = np.arange(D0 - STORIA, FINE_GIORNI, dtype=np.int64)
    Ud = g1.universo_del_giorno(d_tr, ps["lunedi"], ps["U"])
    R = sc.rendimenti(pan)[d_tr - t0]
    LS = np.full((len(P["nomi"]), len(d_tr)), np.nan)
    for a in range(len(P["nomi"])):
        r = RK[a][d_tr - 1 - t0].astype(float)
        ok = Ud & np.isfinite(r)
        n = ok.sum(axis=1)
        top = ok & (r > 0.8)
        bot = ok & (r <= 0.2)
        rr = np.where(np.isfinite(R), R, np.nan)
        with np.errstate(all="ignore"):
            lung = np.nanmean(np.where(top, rr, np.nan), axis=1)
            cort = np.nanmean(np.where(bot, rr, np.nan), axis=1)
        v = (n >= MIN_MONETE) & np.isfinite(lung) & np.isfinite(cort)
        LS[a, v] = (lung - cort)[v]
    return d_tr, LS


def mesi_da_scegliere():
    """Il primo giorno di ogni mese dal 1 luglio 2021 al 1 dicembre 2024 (e' il giorno di decisione di quel mese)."""
    out = []
    for a in (2021, 2022, 2023, 2024):
        for m in range(1, 13):
            g = sc.giorno(a, m, 1)
            if D0 <= g < FINE_GIORNI:
                out.append((a, m, g))
    return out


def scelte(P: dict, d_tr, LS):
    """Per ogni mese: formule con z e segno; A (le 10 con |z| piu' alto), B (|z| >= 2, almeno 3)."""
    nomi = P["nomi"]
    mesi = mesi_da_scegliere()
    out = []
    for a, m, g in mesi:
        i1 = int(np.searchsorted(d_tr, g))
        w = LS[:, i1 - STORIA:i1]
        assert w.shape[1] == STORIA
        tutti = np.isfinite(w).all(axis=1)
        with np.errstate(all="ignore"):
            z = np.where(tutti, w.mean(axis=1) / w.std(axis=1, ddof=1) * np.sqrt(STORIA), np.nan)
        ordine = [k for k in np.argsort(-np.abs(np.where(np.isfinite(z), z, 0.0)), kind="stable") if np.isfinite(z[k])]
        sA = ordine[:10]
        sB = [k for k in ordine if abs(z[k]) >= 2]
        if len(sB) < 3:
            sB = []
        out.append({"mese": f"{a}-{m:02d}", "giorno": g, "disponibili": int(tutti.sum()), "z": z,
                    "A": [(nomi[k], int(np.sign(z[k]))) for k in sA], "B": [(nomi[k], int(np.sign(z[k]))) for k in sB],
                    "A_idx": [(k, int(np.sign(z[k]))) for k in sA], "B_idx": [(k, int(np.sign(z[k]))) for k in sB],
                    "pool_idx": [int(k) for k in np.flatnonzero(tutti)]})
    return out


def composito(P: dict, sc_mesi: list, scelta: list) -> np.ndarray:
    """Segnale composto dei giorni D0..FINE_GIORNI-1 (decisione d, formule al giorno d-1). ``scelta`` = per mese lista di (indice formula, segno)."""
    RK, t0 = P["RK"], P["t0"]
    giorni = np.arange(D0, FINE_GIORNI, dtype=np.int64)
    X = np.full((len(giorni), RK.shape[2]), np.nan)
    for k, m in enumerate(sc_mesi):
        a = m["giorno"]
        b = sc_mesi[k + 1]["giorno"] if k + 1 < len(sc_mesi) else FINE_GIORNI
        ch = scelta[k]
        if not ch:
            continue
        rows = giorni[(giorni >= a) & (giorni < b)] - 1 - t0
        acc = np.zeros((len(rows), RK.shape[2]))
        cnt = np.zeros((len(rows), RK.shape[2]))
        for f, sg in ch:
            r = RK[f][rows].astype(float)
            if sg < 0:
                r = 1.0 - r
            fin = np.isfinite(r)
            acc += np.where(fin, r, 0.0)
            cnt += fin
        with np.errstate(all="ignore"):
            x = np.where(cnt >= np.ceil(len(ch) / 2.0), acc / cnt, np.nan)
        X[np.flatnonzero((giorni >= a) & (giorni < b))] = x
    return X


# ----------------------------------------------------------------------------- motore di G1
def contesto(P: dict) -> dict:
    pan, ps, t0 = P["pan"], P["ps"], P["t0"]
    giorni = np.arange(D0, FINE_GIORNI, dtype=np.int64)
    idx = giorni - t0
    c = {"dec": giorni, "idx": idx, "U": g1.universo_del_giorno(giorni, ps["lunedi"], ps["U"]), "R": sc.rendimenti(pan)[idx],
         "F": np.nan_to_num(pan["funding"][idx]), "sig": ot.sigma_30(pan, idx), "costo": sc.costi_moneta(pan["simboli"]), "simboli": pan["simboli"]}
    c["fb7"] = se.funding_7(pan, idx)
    return c


def esegui_motore(c: dict, X: np.ndarray):
    Ur = c["U"] & np.isfinite(X)
    W = m231.pesi(X, Ur, c["sig"])
    d = m231.conto(W, c["R"], c["F"], c["costo"], c["dec"], c["simboli"])
    sett = g1.per_settimana(d, c["dec"])
    sett = sett[(sett.index >= PRIMO_LUN) & (sett.index <= ULTIMO_LUN)]
    return W, d, sett


# ----------------------------------------------------------------------------- cancello 0
def cancello(P: dict, c: dict, comps: dict) -> dict:
    pan, t0 = P["pan"], P["t0"]
    close = pan["close"]
    Wg = m231.pesi(-c["fb7"], c["U"] & np.isfinite(c["sig"]), c["sig"])
    lun_idx = np.flatnonzero(((c["dec"] + 3) % 7) == 0)         # giorni che sono lunedi'
    out = {}
    for v, X in comps.items():
        Ur = c["U"] & np.isfinite(X)
        W = m231.pesi(X, Ur, c["sig"])
        att = np.abs(W).sum(axis=1) > 0
        o = {"giorni": int(len(W)), "giorni_con_posizioni": int(att.sum())}
        if att.sum() == 0:
            o["si_ferma"], o["motivi"] = False, ["nessuna posizione"]
            out[v] = o
            continue
        q = m231.quota_lato(W[att], Wg[att])
        o["quota_stesso_lato_G1"] = q
        lm = np.zeros(len(W), bool)
        lm[lun_idx] = True
        am = att & lm
        o["quota_stesso_lato_F5_lunedi"] = m231.quota_lato(W[am], Wg[am])        # F5 = stessi pesi di G1 decisi il lunedi'
        o["corr_rango_G1"] = m231.corr_rango(X[att], -c["fb7"][att], Ur[att])
        o["corr_rango_F5_lunedi"] = m231.corr_rango(X[am], -c["fb7"][am], Ur[am])
        idx = c["idx"]
        with np.errstate(all="ignore"):
            r1 = close[idx - 1] / close[idx - 2] - 1
            r7 = close[idx - 1] / close[idx - 8] - 1
        o["corr_rango_rend1"] = m231.corr_rango(X[att], r1[att], Ur[att])
        o["corr_rango_rend7"] = m231.corr_rango(X[att], r7[att], Ur[att])
        o["giro_medio_giornaliero"] = float(np.abs(np.diff(W[att], axis=0)).sum(axis=1).mean() / 2) if att.sum() > 1 else None
        qs = [o["quota_stesso_lato_G1"][l] for l in ("long", "short")] + [o["quota_stesso_lato_F5_lunedi"][l] for l in ("long", "short")]
        stop = []
        if max(qs) >= 0.45:
            stop.append("quota stesso lato >= 45%")
        for k in ("corr_rango_G1", "corr_rango_F5_lunedi"):
            if o[k] >= 0.40:
                stop.append(f"{k} >= +0,40")
            elif o[k] <= -0.40:
                o["nota"] = "e' il contrario di F5/G1 (non ferma)"
        for k in ("corr_rango_rend1", "corr_rango_rend7"):
            if abs(o[k]) >= 0.80:
                stop.append(f"{k} in valore assoluto >= 0,80")
        o["costi_da_inversione"] = bool(o["giro_medio_giornaliero"] and o["giro_medio_giornaliero"] > 0.40)
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
    return out


def fase1(log=print):
    RIS.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    t = time.time()
    P = prepara_formule(log)
    d_tr, LS = punteggi(P)
    sc_mesi = scelte(P, d_tr, LS)
    np.savez_compressed(CACHE / "rk.npz", RK=P["RK"], nomi=np.array(P["nomi"]))
    np.savez_compressed(CACHE / "ls.npz", d_tr=d_tr, LS=LS)
    comps = {"A": composito(P, sc_mesi, [m["A_idx"] for m in sc_mesi]), "B": composito(P, sc_mesi, [m["B_idx"] for m in sc_mesi])}
    c = contesto(P)
    g = cancello(P, c, comps)
    riga_mesi = []
    for m in sc_mesi:
        riga_mesi.append({"mese": m["mese"], "formule_selezionabili": m["disponibili"], "A": m["A"], "B": m["B"],
                          "z_A": [round(float(m["z"][k]), 2) for k, _ in m["A_idx"]]})
    (RIS / "formule_scelte_per_mese.json").write_text(json.dumps(riga_mesi, indent=1, ensure_ascii=False), encoding="utf-8")
    meta = {"impronta_traduzione_formule_sha256": P["impronta"], "formule": len(P["nomi"]), "numeri": P["nomi"], "cancello0": g,
            "secondi": round(time.time() - t, 1)}
    (RIS / "cancello0.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    reg("formule", {"numero": len(P["nomi"]), "impronta": P["impronta"][:16]}, len(P["nomi"]), {"disponibili_min_mese": min(m["disponibili"] for m in sc_mesi),
        "disponibili_max_mese": max(m["disponibili"] for m in sc_mesi)}, "calcolato")
    for v, o in g.items():
        reg(f"{v}_cancello0", {"regola": "cancello 0 contro F5 e G1"}, o["giorni"], {k: o[k] for k in o if k != "motivi"},
            "FERMATA" if o["si_ferma"] else "passato", "; ".join(o["motivi"]))
        if o["si_ferma"]:
            reg(v, {"nota": "non calcolata"}, 0, {}, "non_calcolata", "fermata dal cancello 0 prima di ogni rendimento")
    return g, sc_mesi


# ----------------------------------------------------------------------------- fase 2: rendimenti, controllo a caso, esame, compagne
def misure_serie(x: pd.Series) -> dict:
    m = misure_w(x)
    m["volatilita_52"] = float(x.std(ddof=1) * np.sqrt(52))
    return m


def estrazione_a_caso(P, sc_mesi, rng, vera_B):
    A_, B_ = [], []
    for k, m in enumerate(sc_mesi):
        pool = np.array(m["pool_idx"])
        for lista, n in ((A_, min(10, len(pool))), (B_, len(vera_B[k]))):
            if n == 0 or len(pool) == 0:
                lista.append([])
                continue
            n = min(n, len(pool))
            f = rng.choice(pool, size=n, replace=False)
            sg = rng.choice([-1, 1], size=n)
            lista.append(list(zip(f.tolist(), sg.tolist())))
    return A_, B_


def fase2(log=print):
    RIS.mkdir(exist_ok=True)
    t_start = time.time()
    P = prepara_formule(log)
    d_tr, LS = punteggi(P)
    sc_mesi = scelte(P, d_tr, LS)
    c = contesto(P)
    scelta = {"A": [m["A_idx"] for m in sc_mesi], "B": [m["B_idx"] for m in sc_mesi]}
    ris, serie, giornalieri = {}, {}, {}
    for v in ("A", "B"):
        X = composito(P, sc_mesi, scelta[v])
        W, d, sett = esegui_motore(c, X)
        vault.controlla_serie(sett["netto"], "settimane")
        sett.to_csv(RIS / f"settimane_{v}.csv.gz")
        sett[["netto"]].to_csv(RIS / f"settimane_{v}_netto.csv.gz")
        dd = d.assign(giorno=c["dec"])
        dd.to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        serie[v], giornalieri[v] = sett["netto"], d
    # base: F5 e G1 sulle stesse settimane (tagliate subito alla fine dello sviluppo)
    idx = serie["A"].index
    f5f = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    f5f = f5f[f5f.index <= ULTIMO_LUN]
    nuove = {k: s.astype(float)[s.index <= ULTIMO_LUN] if m_ >= 184 else s.astype(float)
             for k, s, m_ in ((k, s, int(k.split()[0])) for k, s in ast.serie_nuove().items())}
    g1f = nuove["57 G1"]
    g1f = g1f[g1f.index <= ULTIMO_LUN]
    basi = {"F5": serie_del(f5f, idx), "G1": serie_del(g1f, idx)}
    assert all(d_ in f5f.index and d_ in g1f.index for d_ in idx), "settimane mancanti nelle basi"
    vault.controlla_serie(f5f, "settimane")
    vault.controlla_serie(g1f, "settimane")
    # misure
    for v in ("A", "B"):
        m = misure_serie(serie[v])
        d = giornalieri[v]
        nd = len(d)
        m["discesa_fine_giorno"] = disc(d["netto"].to_numpy())
        m["spese_annue"], m["funding_annuo"] = float(d["spese"].sum() / nd * 365), float(d["funding"].sum() / nd * 365)
        m["giro_medio_giornaliero"] = float(d["giro"].mean())
        m["costo_medio_per_giro"] = float(d["spese"].sum() / max(1e-12, d["giro"].sum()))
        m["giorni_con_posizioni"] = int((d["long"] != 0).sum() if "long" in d else 0)
        m["corr_F5"], m["corr_G1"] = float(np.corrcoef(serie[v], basi["F5"])[0, 1]), float(np.corrcoef(serie[v], basi["G1"])[0, 1])
        ris[v] = m
    for nb, b in basi.items():
        ris[nb] = misure_serie(b)
    # formule scelte
    from collections import Counter
    cnt = {v: Counter() for v in ("A", "B")}
    flip = {v: Counter() for v in ("A", "B")}
    for m in sc_mesi:
        for v in ("A", "B"):
            for n, sg in m[v]:
                cnt[v][n] += 1
                flip[v][n] += int(sg < 0)
    sele = {v: {"piu_scelte": [(n, k, flip[v][n]) for n, k in cnt[v].most_common(12)], "mesi_senza_posizione": sum(1 for m in sc_mesi if not m[v]),
                "mesi": len(sc_mesi)} for v in ("A", "B")}
    # controllo a caso
    sh_caso = {"A": [], "B": []}
    for i in range(GIRI_CASO):
        rng = np.random.default_rng(SEME + i)
        sa, sb = estrazione_a_caso(P, sc_mesi, rng, scelta["B"])
        for v, ss in (("A", sa), ("B", sb)):
            X = composito(P, sc_mesi, ss)
            _, _, sett = esegui_motore(c, X)
            sh_caso[v].append(sharpe(sett["netto"]))
        if i % 20 == 19:
            log(f"giri a caso {i + 1}/{GIRI_CASO}  {time.time() - t_start:.0f}s")
    caso = {}
    for v in ("A", "B"):
        a = np.array(sh_caso[v])
        s_v = sharpe(serie[v])
        caso[v] = {"sharpe_vero": s_v, "percentile": float((a < s_v).mean() * 100), "p95": float(np.percentile(a, 95)), "mediana": float(np.median(a)),
                   "sopra_p95": bool(s_v > np.percentile(a, 95))}
    # esame in vigore
    esami = {}
    try:
        mazzo = dict(nuove)
        mazzo["252 A"], mazzo["252 B"] = serie["A"], serie["B"]
        es = ast.esame(mazzo, ["252 A", "252 B"])
        for v in ("A", "B"):
            cc = es["candidate"][f"252 {v}"]
            esami[v] = json.loads(json.dumps({"in_vigore": cc["in_vigore"], "regola_di_prima": cc["non_ufficiali"]["regola_fino_al_27_novembre"]}, default=str))
    except Exception as e:  # noqa: BLE001
        esami = {"errore": repr(e), "tb": traceback.format_exc()[-600:]}
    # regola delle compagne
    qd = quota(vault.pannello_sviluppo(), pd.Index(idx), False)
    a205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "settimane_A.csv.gz", index_col=0)["netto"]
    comp_r = {}
    for nb, b in basi.items():
        if nb == "F5" and all(d_ in a205.index for d_ in idx):
            rif = a205.reindex(idx).astype(float)
            rif_note = "F5 + 20% Bitcoin dalla prova 205"
        else:
            rif = riferimento_g1(b, qd)
            rif_note = "80% base + 20% Bitcoin ribilanciato con 0,05%"
        sb, db, nn = sharpe(b), disc(b), anni_neg(b)
        sr, dr = sharpe(rif), disc(rif)
        for v in ("A", "B"):
            cs_ = serie[v]
            m = 0.8 * b + 0.2 * cs_
            sm = sharpe(m)
            rng = np.random.default_rng(SEME)
            gains = np.array([sharpe(0.8 * b.to_numpy() + 0.2 * rng.permutation(cs_.to_numpy())) - sb for _ in range(GIRI_MESC)])
            p95 = float(np.percentile(gains, 95))
            r = {"base": nb, "sharpe_base": sb, "sharpe_miscela": sm, "guadagno": sm - sb, "discesa_base": db, "discesa_miscela": disc(m),
                 "anni_neg_base": nn, "anni_neg_miscela": anni_neg(m), "sharpe_rif_btc": sr, "discesa_rif_btc": dr, "rif_btc": rif_note, "p95_mescolate": p95,
                 "c1_sharpe_piu_0_10": bool(sm - sb >= 0.10), "c2_discesa": bool(disc(m) >= db), "c3_anni_negativi": bool(anni_neg(m) <= nn),
                 "c4_meglio_rif_btc": bool(sm > sr), "c5_sopra_p95_mescolate": bool(sm - sb > p95), "c6_sopra_p95_caso": caso[v]["sopra_p95"]}
            r["passa"] = all(r[k] for k in r if k.startswith("c") and k[1].isdigit())
            comp_r[f"{v}_{nb}"] = r
    # salvataggi e registro
    out = {"commit": prove._commit(), "impronta_traduzione_formule_sha256": P["impronta"], "settimane": int(len(idx)), "prima_settimana": int(idx[0]), "ultima_settimana": int(idx[-1]),
           "misure": ris, "formule_scelte": sele, "caso": caso, "esame": esami, "compagne": comp_r, "secondi": round(time.time() - t_start)}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")
    pd.DataFrame({"A": sh_caso["A"], "B": sh_caso["B"]}).to_csv(RIS / "caso_sharpe_100_giri.csv", index=False)
    for v in ("A", "B"):
        e = esami.get(v, {}).get("in_vigore", {}) if isinstance(esami, dict) else {}
        prom = bool(e.get("passa", e.get("promettente", False))) if isinstance(e, dict) else False
        reg(v, {"varianti": {"A": "10 formule con |z| piu' alto", "B": "|z|>=2, almeno 3"}[v], "storia": STORIA, "min_monete": MIN_MONETE},
            len(idx), {k: ris[v][k] for k in ("sharpe_52", "rendimento_composto", "discesa_max", "anni_negativi", "spese_annue", "funding_annuo", "corr_F5", "corr_G1")},
            "calcolata", note="esame in vigore: " + json.dumps(e, default=str)[:300])
        reg(f"{v}_caso", {"giri": GIRI_CASO, "semi": f"{SEME}+i"}, GIRI_CASO, caso[v], "sopra p95" if caso[v]["sopra_p95"] else "non sopra p95")
        for nb in basi:
            r = comp_r[f"{v}_{nb}"]
            reg(f"{v}_compagna_{nb}", {"peso_candidata": 0.2, "giri_mescolati": GIRI_MESC}, len(idx), {k: r[k] for k in r if k not in ("rif_btc",)},
                "passa" if r["passa"] else "non passa")
    log(json.dumps({v: {k: round(float(ris[v][k]), 3) for k in ("sharpe_52", "rendimento_composto", "discesa_max", "corr_F5", "corr_G1") if k in ris[v]} for v in ris}))
    return out


if __name__ == "__main__":
    fase = sys.argv[1] if len(sys.argv) > 1 else "fase1"
    try:
        if fase == "fase1":
            g, sc_mesi = fase1()
            for v, o in g.items():
                print(v, "FERMATA" if o["si_ferma"] else "passato", o.get("motivi"), {k: o[k] for k in o if k.startswith(("quota", "corr"))})
        else:
            fase2()
    except Exception as e:  # noqa: BLE001
        reg(fase, {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
