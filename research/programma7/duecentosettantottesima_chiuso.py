"""Prova 278 sul periodo chiuso (DUECENTOSETTANTOTTESIMA.md, sezione «Il periodo chiuso, aperto per decisione del proprietario», regole ba19469).
Importa il codice della 278 (`duecentosettantottesima.py`: tendenze278), della 275 (pesi_e, pesi_sm, tendenze, motore `simula`, `metriche`) e della 275 sul chiuso
(`valori_orari`, `misure_orario`, `tdiff`, `settimane_da_serie`, `tabella_md`), senza cambiarli. Qui solo: il contesto con G11 e F5, le sette varianti, le esecuzioni.

Strategie e varianti (regole): G11 (com'e'), G11 T1_s (la scelta del 2021), G11 T1_m (solo da mostrare); F5 (com'e'), F5 T1_s (per decisione del proprietario, NON la scelta
del 2021), F5 T1_m e F5 T2_e (la scelta del 2021) solo da mostrare. 300%, stop del conto vero, ripartenza giusta (motore orario della 257).
Esecuzioni: tocco (ordini limite riempiti al tocco, la prova), misto27 (27% a mercato), mercato (tutto a mercato); per G11 anche orario_00 e orario_01
(entrata all'apertura delle 00:00 e delle 01:00, tutto a mercato, senza stop). Per F5 l'entrata ritardata non si calcola.

Due opzioni:
  sviluppo  (python3 -m research.programma7.duecentosettantottesima_chiuso sviluppo)
      solo sviluppo (fino al 29 dicembre 2024): rifa' le sette varianti nel motore della prova e controlla le serie di `risultati_duecentosettantottesima/` e le basi
      della 257 (capitale finale entro lo 0,1%, stop negli stessi giorni); fa girare a mercato e misto27 e l'entrata alle 00:00 e 01:00 (solo G11) sullo sviluppo, controlla
      la separabilita' delle spese e prova tutto il calcolo del chiuso a secco con l'inizio al 1 gennaio 2024. Scrive `controllo_sviluppo.json`. Non registra niente.
  chiuso    (python3 -m research.programma7.duecentosettantottesima_chiuso chiuso)
      chiama PRIMA `vault._deve_essere_aperto(278)` e solo dopo legge pannello e ore del periodo aperto. Il motore parte dal 4 gennaio 2021, le serie si leggono dal
      30 dicembre 2024 (giorno 20087) con il capitale riportato a 1. Ultimo giorno: il piu' piccolo fra l'ultimo giorno del pannello e l'ultimo lunedi' delle settimane
      intere piu' 6.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as p
from research.programma7 import duecentosettantacinquesima_chiuso as c275
from research.programma7 import duecentosettantottesima as d278

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantottesima_chiuso"
RIS_PROVA = d278.RIS
BASE257 = d278.BASE257
ID = "duecentosettantottesima_chiuso"
PROVA = 278
SEME = 278
GIORNO_INIZIO_CHIUSO = 20087          # 30 dicembre 2024 (dall'epoca), lunedi'
ESECUZIONI = ("tocco", "misto27", "mercato")
ORARIE = c275.ORARIE
# (strategia, nome della variante) -> (tendenza, modo) ; "base" = senza filtro
VARIANTI = {"G11": ("base", "T1_s", "T1_m"), "F5": ("base", "T1_s", "T1_m", "T2_e")}
SOLO_DA_MOSTRARE = {("G11", "T1_m"), ("F5", "T1_m"), ("F5", "T2_e")}
FILE_PROVA = {("G11", "base"): "base_G11_278.csv.gz", ("F5", "base"): "base_F5_278.csv.gz", ("G11", "T1_s"): "giorni_G11_T1_s.csv.gz", ("G11", "T1_m"): "giorni_G11_T1_m.csv.gz",
              ("F5", "T1_s"): "giorni_F5_T1_s.csv.gz", ("F5", "T1_m"): "giorni_F5_T1_m.csv.gz", ("F5", "T2_e"): "giorni_F5_T2_e.csv.gz"}
SCALA = d278.SCALA


# ------------------------------------------------------------------------------------------------------------- contesto
def contesto_aperto():
    """Come `duecentosettantacinquesima.contesto` (G11 e F5) ma con pannello e ore del periodo aperto. Giorni dal 4 gennaio 2021 al piu' piccolo fra l'ultimo giorno
    del pannello e l'ultimo lunedi' delle settimane intere + 6. Prima si controlla l'apertura scritta."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma7 import prima as pr, tredicesima as tre
    from research.src import vault
    vault._deve_essere_aperto(PROVA)
    pan = vault.pannello_aperto(PROVA)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_aperte(PROVA, s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    fine = min(int(pan["t0"]) + int(pan["close"].shape[0]) - 1, int(ps["lunedi"][-1]) + 6)
    giorni = np.arange(se.INIZIO, fine + 1, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W11 = vq.pesi_banda(np.where(np.isfinite(sig), tre.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -S7, np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    return {"Ud": Ud, "sig": sig, "idx": idx, "pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G11": W11}, "R": R, "F": F,
            "ctx5": ctx5, "W5": W5}


def prepara(cx):
    """Come l'inizio di `duecentosettantottesima.main`: contesti di G11 e di F5 (ct, U, sig, tendenze) e i pesi delle sette varianti. Controlli di partenza: pesi_e senza
    filtro ridà W11 e W5 esatti; le tendenze di G11 sono quelle della 275."""
    from research.programma6 import ottava as ot, sesta as se
    from research.programma7 import tredicesima as tre
    pan, ps, giorni = cx["pan"], cx["ps"], cx["giorni"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    ct_G11 = np.where(np.isfinite(cx["sig"]), tre.segnale_fresco(pan, cx["idx"], cx["Ud"]), np.nan)
    ct_F5 = np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    assert len(righe) > 0 and righe[-1] == len(ps["lunedi"]) - 1 and (np.diff(righe) == 1).all(), "righe di F5 non contigue"
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(len(righe) * 7)).astype(np.int64)
    if not (giorni_F[0] == giorni[0] and giorni_F[-1] == giorni[-1]):
        raise RuntimeError(f"i giorni di F5 ({giorni_F[0]}..{giorni_F[-1]}) non sono quelli di G11 ({giorni[0]}..{giorni[-1]})")
    S = {"G11": {"W0": cx["W"]["G11"], "ct": ct_G11, "U": cx["Ud"], "sig": cx["sig"]},
         "F5": {"W0": cx["W5"], "ct": ct_F5, "U": ps["U"], "sig": sig_s}}
    for st_, X in S.items():
        We0, _ = p.pesi_e(X["ct"], X["U"], X["sig"], None)
        assert np.array_equal(We0, X["W0"]), f"pesi_e senza filtro non ridà {st_}"
    t275 = p.tendenze(pan, cx["idx"])
    tG = d278.tendenze278(pan, cx["idx"])
    assert all(np.array_equal(t275[k], tG[k]) for k in p.TEND), "tendenze di G11 diverse dalla 275"
    S["G11"]["tend"], S["F5"]["tend"] = tG, d278.tendenze278(pan, lun)
    W = {}
    for st_, X in S.items():
        W[st_] = {}
        for v in VARIANTI[st_]:
            if v == "base":
                W[st_][v] = X["W0"]
                continue
            tn, modo = v.split("_")
            if modo == "e":
                W[st_][v] = p.pesi_e(X["ct"], X["U"], X["sig"], X["tend"][tn])[0]
            else:
                W[st_][v] = p.pesi_sm(X["W0"], X["sig"], X["tend"][tn], modo)[0]
    return {"S": S, "W": W, "giorni_F": giorni_F, "righe": righe}


# ------------------------------------------------------------------------------------------------------------- motore
def periodi_F5(cx):
    """Copia di `duecentocinquantasettesima.periodi_F5` senza l'asserzione sulle 208 righe (qui le righe sono di piu' sul chiuso); in piu' le spese a mercato."""
    from research.programma6 import cinquantaseiesima as cs, sesta as se
    from research.programma7 import centosettantaquattresima as c174
    ctx = cx["ctx5"]
    ps = cx["ps"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero(lun_all >= se.INIZIO)
    nrow = int(righe[-1]) + 1
    assert righe[0] + len(righe) - 1 == righe[-1], len(righe)
    tronc = c174.conta(ctx, p.MM, nrow)
    sen = tronc.iloc[righe[0]:nrow]
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    G, st = c174.rapporti_orari(ctx, righe, lg, anno)
    ap = {}
    W5, simboli, costo, ore = ctx["W5"], ctx["simboli"], ctx["costo"], ctx["ore"]

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * p.MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s[1])
        return ap[k]

    return {"nome": "F5", "H": 168, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
            "w": [W5[righe[k], G[k][0]] * p.MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(), "lordo": sen["lordo"].to_numpy(),
            "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura,
            "sp_m": sen["spese_mercato"].to_numpy(),
            "ap_m": (lambda k: float((np.abs(W5[righe[k]] * p.MM) * costo).sum())),
            "stat": {k: v for k, v in st.items() if k != "per_anno"}}


def periodi_G11(cx, Wv):
    """`duecentosettantacinquesima.periodi_G` per G11 con i pesi Wv; in piu' le spese a mercato."""
    from research.programma6 import terza as te
    P = p.periodi_G({**cx, "W": {"X": Wv}}, "X")
    Wm = Wv * p.MM
    P["sp_m"] = te.conto(Wm, cx["R"], cx["F"], cx["costo"])["spese"].to_numpy()
    P["ap_m"] = (lambda k, Wm=Wm: float((np.abs(Wm[k]) * cx["costo"]).sum()))
    return P


def periodi(st_, cx, Wv):
    return periodi_G11(cx, Wv) if st_ == "G11" else periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": Wv}})


def corri(st_, cx, Wv, esecuzioni=ESECUZIONI):
    """Il motore della prova (periodi + simula, regola None, stop, ripartenza giusta) con le tre regole di costo."""
    P = periodi(st_, cx, Wv)
    out = {}
    for c in esecuzioni:
        if c == "tocco":
            P2 = P
        elif c == "mercato":
            P2 = {**P, "sp_n": P["sp_m"], "apertura": P["ap_m"]}
        elif c == "misto27":
            ap_n, ap_m = P["apertura"], P["ap_m"]
            P2 = {**P, "sp_n": 0.73 * P["sp_n"] + 0.27 * P["sp_m"], "apertura": (lambda k, ap_n=ap_n, ap_m=ap_m: 0.73 * ap_n(k) + 0.27 * ap_m(k))}
        out[c] = {"s": p.simula(P2, None, True, "giusto"), "P": P2}
    return out


def spese_dal(P, i0, E_atteso):
    """Le spese (punti di capitale) dal giorno di indice i0 in poi: spese totali meno quelle della corsa sui soli periodi prima di i0 (la corsa dipende solo dal
    passato: si controlla che la serie dei giorni prima sia uguale). i0 deve cadere all'inizio di un periodo (per F5: un lunedi')."""
    ppg = P["H"] // 24
    assert i0 % ppg == 0, "i0 non e' all'inizio di un periodo"
    n = i0 // ppg
    Q = {**P, "n": n, "day0": P["day0"][:n], "nz": P["nz"][:n], "C": P["C"][:n], "w": P["w"][:n], "sp_n": P["sp_n"][:n], "lordo": P["lordo"][:n], "fund": P["fund"][:n]}
    s0 = p.simula(Q, None, True, "giusto")
    uguale = bool(np.array_equal(s0["E"], E_atteso[:i0]))
    return s0["spese_tot"], uguale


def esegui(cx, pr_):
    """Tutte le sette varianti, tre esecuzioni ciascuna."""
    return {(st_, v): corri(st_, cx, pr_["W"][st_][v]) for st_ in VARIANTI for v in VARIANTI[st_]}


# ------------------------------------------------------------------------------------------------------------- misure del chiuso (usate anche a secco sullo sviluppo)
def misura_tutto(cx, pr_, run, i0):
    """Le misure dal giorno i0 (capitale a 1), le serie e le differenze settimana per settimana. Ritorna (out, serie) con serie[(st, var, esecuzione)] = (rg, E2, wk)."""
    giorni = cx["giorni"]
    nd = len(giorni) - i0
    out = {"giorni": nd, "esecuzioni": {}}
    serie = {}
    for e in ESECUZIONI:
        out["esecuzioni"][e] = {}
        for (st_, v), r in run.items():
            s, P = r[e]["s"], r[e]["P"]
            assert len(s["Xh"]) == len(giorni) * 24, "Xh non e' orario per tutti i giorni"
            sp0, uguale = spese_dal(P, i0, s["E"])
            if not uguale:
                raise RuntimeError(f"la corsa sui periodi prima del chiuso non ridà la serie ({st_} {v}, {e}): spese non separabili")
            m, rg, E2, wk = c275.misure_motore(s, giorni, i0, s["spese_tot"] - sp0)
            out["esecuzioni"][e][f"{st_}_{v}"] = m
            serie[(st_, v, e)] = (rg, E2, wk)
    Wg = {v: pr_["W"]["G11"][v] for v in VARIANTI["G11"]}
    dh, cnt = c275.valori_orari(cx, Wg)
    out["orario_conteggi"] = cnt
    for h in ORARIE:
        e = f"orario_{h:02d}"
        out["esecuzioni"][e] = {}
        for v in VARIANTI["G11"]:
            m, x, E2 = c275.misure_orario(dh[h][v], giorni, i0)
            out["esecuzioni"][e][f"G11_{v}"] = m
            serie[("G11", v, e)] = (x, E2, c275.settimane_da_serie(E2, giorni[i0:]))
    for e in out["esecuzioni"]:
        for (st_, v, e2) in list(serie):
            if e2 != e or v == "base":
                continue
            m = out["esecuzioni"][e][f"{st_}_{v}"]
            m["diff_settimane_contro_senza_filtro_stessa_esecuzione"] = c275.tdiff(serie[(st_, v, e)][2] - serie[(st_, "base", e)][2])
            m["diff_settimane_contro_senza_filtro_tocco"] = c275.tdiff(serie[(st_, v, e)][2] - serie[(st_, "base", "tocco")][2])
            m["diff_giorni_media_punti"] = float((serie[(st_, v, e)][0] - serie[(st_, "base", e)][0]).mean() * 100)
    return out, serie


# ------------------------------------------------------------------------------------------------------------- sviluppo
def _vicino(a, b, tol=1e-3):
    return bool(abs(a - b) <= tol * max(1.0, abs(b)))


def sviluppo() -> int:
    t0 = time.time()
    cm = p.commit()
    cx = p.contesto()
    giorni = cx["giorni"]
    nd = len(giorni)
    assert nd == 1456 and giorni[-1] == 20086, (nd, giorni[-1])
    pr_ = prepara(cx)
    ris = {"commit": cm, "giorni": nd, "controlli": {}}
    fallite = []

    def esito(nome, ok, dettaglio):
        ris["controlli"][nome] = {"ok": bool(ok)} | dettaglio
        if not ok:
            fallite.append(nome)

    run = esegui(cx, pr_)
    print(f"[motore] {time.time() - t0:.0f}s: 7 varianti x 3 esecuzioni", flush=True)
    ctl_f5 = json.load(open(BASE257 / "controlli.json"))["F5_criterio_15"]["stop_174"]

    # 1. le basi contro la 257 (capitale finale entro lo 0,1%, stop e giorni fermi uguali) e le serie contro la prova
    for (st_, v), r in run.items():
        s = r["tocco"]["s"]
        E = s["E"]
        rg = E / np.concatenate([[1.0], E[:-1]]) - 1
        rif = pd.read_csv(RIS_PROVA / FILE_PROVA[(st_, v)])
        assert (rif["giorno"].to_numpy() == giorni).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        fermi_m = sorted(int(g) for g in giorni[rg == 0])
        fermi_r = sorted(int(g) for g in giorni[rif["rendimento"].to_numpy() == 0])
        d = {"finale_mio": float(E[-1]), "finale_prova": float(cf[-1]), "differenza_finale": float(abs(E[-1] / cf[-1] - 1)),
             "differenza_massima_giornaliera": float(np.abs(E / cf - 1).max()), "stop": [(int(e["giorno"]), int(e["ora"])) for e in s["eventi"]],
             "giorni_fermi_uguali": fermi_m == fermi_r}
        esito(f"{st_}_{v}_tocco_contro_serie_della_prova", d["differenza_finale"] < 1e-3 and d["differenza_massima_giornaliera"] < 1e-3 and d["giorni_fermi_uguali"], d)
        if v == "base":
            rif257 = pd.read_csv(BASE257 / f"base_{st_}.csv.gz")
            c257 = rif257["capitale_fine_giorno"].to_numpy()
            stop_m = sorted((int(e["giorno"]), int(e["ora"])) for e in s["eventi"])
            stop_ok = stop_m == sorted((int(a), int(b)) for a, b in ctl_f5) if st_ == "F5" else len(stop_m) == 1
            fermi257 = sorted(int(g) for g in giorni[rif257["rendimento"].to_numpy() == 0])
            esito(f"{st_}_base_contro_257", abs(E[-1] / c257[-1] - 1) < 1e-3 and fermi_m == fermi257 and stop_ok,
                  {"finale_mio": float(E[-1]), "finale_257": float(c257[-1]), "differenza_finale": float(abs(E[-1] / c257[-1] - 1)), "stop_miei": stop_m,
                   "stop_attesi": ctl_f5 if st_ == "F5" else "uno solo"})

    # 2. mercato e misto27 girano e sono coerenti (spese: tocco < misto27 < mercato; capitale finito e positivo)
    for (st_, v), r in run.items():
        sp = {e: float(r[e]["s"]["spese_tot"]) for e in ESECUZIONI}
        fin = {e: float(r[e]["s"]["E"][-1]) for e in ESECUZIONI}
        ok = (sp["tocco"] < sp["misto27"] < sp["mercato"]) and all(np.isfinite(x) and x > 0 for x in fin.values()) and all(len(r[e]["s"]["E"]) == nd for e in ESECUZIONI)
        esito(f"{st_}_{v}_esecuzioni_girano", ok, {"spese_totali": sp, "capitale_finale": fin, "stop": {e: len(r[e]["s"]["eventi"]) for e in ESECUZIONI}})

    # 3. a secco: tutto il calcolo del chiuso con inizio al 1 gennaio 2024 (lunedi'), compresa l'entrata alle 00:00 e 01:00 di G11
    i0 = int(np.flatnonzero(giorni == (pd.Timestamp("2024-01-01") - pd.Timestamp("1970-01-01")).days)[0])
    out, serie = misura_tutto(cx, pr_, run, i0)
    for e in out["esecuzioni"]:
        for nome, m in out["esecuzioni"][e].items():
            ok = np.isfinite(m["rendimento_composto"]) and np.isfinite(m["sharpe_365"]) and m["giorni"] == nd - i0
            esito(f"a_secco_{nome}_{e}", ok, {"composto_dal_2024": float(m["rendimento_composto"]), "sharpe": float(m["sharpe_365"])})
    esito("orario_monete_G11", out["orario_conteggi"]["monete_usate"] > 0, out["orario_conteggi"])
    # le spese dal 2024 sommano al totale (per le sette varianti e due esecuzioni)
    for (st_, v), r in run.items():
        for e in ("tocco", "mercato"):
            sp0, uguale = spese_dal(r[e]["P"], i0, r[e]["s"]["E"])
            tot = r[e]["s"]["spese_tot"]
            m, _, _ = p.metriche(r[e]["s"], giorni, None)
            esito(f"{st_}_{v}_{e}_spese_dal_2024", uguale and 0 < sp0 < tot and _vicino(tot / nd, m["costo_medio_giorno_punti"]),
                  {"spese_prima": float(sp0), "spese_totali": float(tot), "serie_prima_uguale": uguale})

    ris["tutti_passano"] = not fallite
    ris["fallite"] = fallite
    ris["a_secco_dal_2024_composto"] = {e: {n: round(float(m["rendimento_composto"]), 4) for n, m in vv.items()} for e, vv in out["esecuzioni"].items()}
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "controllo_sviluppo.json").write_text(json.dumps(ris, indent=1, default=p.conv))
    print(f"controlli {len(ris['controlli'])}, falliti {len(fallite)} {fallite} ({time.time() - t0:.0f}s)")
    for (st_, v) in (("G11", "base"), ("G11", "T1_s"), ("F5", "base"), ("F5", "T1_s"), ("F5", "T2_e")):
        c = ris["controlli"][f"{st_}_{v}_tocco_contro_serie_della_prova"]
        print(f"{st_} {v}: finale {c['finale_mio']:.4f} (prova {c['finale_prova']:.4f}) diff {c['differenza_finale']:.1e} max giorno {c['differenza_massima_giornaliera']:.1e}")
    return 0 if not fallite else 1


# ------------------------------------------------------------------------------------------------------------- chiuso
def chiuso() -> int:
    from research.src import prove, vault
    vault._deve_essere_aperto(PROVA)                      # prima di ogni lettura
    t0 = time.time()
    cm = p.commit()
    cx = contesto_aperto()                                 # legge pannello e ore del periodo aperto
    giorni = cx["giorni"]
    ultimo = int(giorni[-1])
    if ultimo < GIORNO_INIZIO_CHIUSO + 6:
        print("nessuna settimana intera nel periodo chiuso")
        return 1
    i0 = int(np.flatnonzero(giorni == GIORNO_INIZIO_CHIUSO)[0])
    nd = len(giorni) - i0
    ultimo_data = str(pd.to_datetime(ultimo * 86400, unit="s").date())
    pr_ = prepara(cx)
    RIS.mkdir(parents=True, exist_ok=True)
    run = esegui(cx, pr_)
    print(f"[motore] {time.time() - t0:.0f}s ultimo giorno {ultimo_data} ({nd} giorni)", flush=True)
    out, serie = misura_tutto(cx, pr_, run, i0)
    out.update({"commit": cm, "ultimo_giorno": ultimo, "ultimo_giorno_data": ultimo_data})
    # continuita' con lo sviluppo (informativa): la serie aperta fino al 29 dicembre 2024 contro quella salvata della prova
    cont = {}
    for (st_, v), r in run.items():
        rif = pd.read_csv(RIS_PROVA / FILE_PROVA[(st_, v)])
        E = r["tocco"]["s"]["E"][:len(rif)]
        cont[f"{st_}_{v}"] = {"differenza_finale_al_29_dic_2024": float(abs(E[-1] / rif["capitale_fine_giorno"].to_numpy()[-1] - 1)),
                              "differenza_massima_giornaliera": float(np.abs(E / rif["capitale_fine_giorno"].to_numpy() - 1).max())}
    out["continuita_con_lo_sviluppo"] = cont
    for (st_, v, e), (rg, E2, wk) in serie.items():
        pd.DataFrame({"giorno": giorni[i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(RIS / f"giorni_{st_}_{v}_{e}.csv.gz", index=False)
    (RIS / "risultati_chiuso.json").write_text(json.dumps(out, indent=1, default=p.conv))
    for e, vv in out["esecuzioni"].items():
        for nome, m in vv.items():
            st_, v = nome.split("_", 1)
            prove.registra(ID, f"{nome}_{e}", {"strategia": st_, "variante": v, "esecuzione": e, "periodo": f"{GIORNO_INIZIO_CHIUSO}..{ultimo}", "m": p.MM,
                                              "stop": 0.35 if not e.startswith("orario") else None}, SCALA[st_], nd,
                           {k: x for k, x in m.items() if k in ("rendimento_composto", "sharpe_365", "per_anno_composto", "spese_l_anno_punti", "perdite_somma")},
                           "aperto una volta", note="periodo chiuso aperto una volta per la prova 278" + ("; solo da mostrare" if (st_, v) in SOLO_DA_MOSTRARE else ""),
                           seme=SEME, commit=cm)

    nomi = {"tocco": "Ordini limite al tocco (la prova)", "misto27": "27% a mercato", "mercato": "Tutto a mercato", "orario_00": "Entrata alle 00:00, tutto a mercato, senza stop (solo G11)",
            "orario_01": "Entrata alle 01:00, tutto a mercato, senza stop (solo G11)"}
    etich = {"base": "com'e'", "T1_s": "T1_s", "T1_m": "T1_m (solo da mostrare)", "T2_e": "T2_e (solo da mostrare)"}
    md = ["# Prova 278, periodo chiuso (aperto una volta per decisione del proprietario)", "",
          f"Dal 30 dicembre 2024 al {ultimo_data}: {nd} giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentosettantottesima_chiuso.py`, commit {cm}. "
          "Nessuna decisione: i numeri vanno al proprietario. G11 T1_s e' la scelta del 2021; F5 T1_s e' stata scelta dal proprietario (la scelta del 2021 per F5 era T2_e, solo da mostrare, "
          "come T1_m). Perdite e spese in punti percentuali del capitale (perdite: somma dei rendimenti dei giorni in perdita).", ""]
    for e, tit in nomi.items():
        md += [f"## {tit}", ""]
        for st_ in VARIANTI:
            if e.startswith("orario") and st_ == "F5":
                continue
            md += c275.tabella_md(st_, [(f"{st_} {etich[v]}", out["esecuzioni"][e][f"{st_}_{v}"]) for v in VARIANTI[st_]])
            md += ["| differenza settimanale contro " + st_ + " com'e' (stessa esecuzione) | media (punti) | t (settimane efficaci) | settimane | efficaci |", "|---|---|---|---|---|"]
            for v in VARIANTI[st_][1:]:
                d = out["esecuzioni"][e][f"{st_}_{v}"]["diff_settimane_contro_senza_filtro_stessa_esecuzione"]
                md.append(f"| {st_} {v} | {d['media_punti']:+.3f} | {d['t_settimane_efficaci']:+.2f} | {d['settimane']} | {d['settimane_efficaci']:.0f} |")
            md.append("")
    md += ["Le serie dei giorni sono in `giorni_<strategia>_<variante>_<esecuzione>.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno). Il file completo dei numeri e' "
           "`risultati_chiuso.json`, con la continuita' del motore aperto fino al 29 dicembre 2024 contro le serie dello sviluppo."]
    (QUI / "RISULTATI_DUECENTOSETTANTOTTESIMA_CHIUSO.md").write_text("\n".join(md) + "\n")
    print(f"ultimo giorno {ultimo_data} ({nd} giorni) {time.time() - t0:.0f}s")
    for e in ("tocco", "mercato"):
        for st_, v in (("G11", "base"), ("G11", "T1_s"), ("F5", "base"), ("F5", "T1_s")):
            m = out["esecuzioni"][e][f"{st_}_{v}"]
            print(f"{e:8s} {st_:3s} {v:5s} composto {m['rendimento_composto'] * 100:+7.1f}% sharpe {m['sharpe_365']:.2f} anni {({a: round(x * 100, 1) for a, x in m['per_anno_composto'].items()})}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(sviluppo())
    if modo == "chiuso":
        sys.exit(chiuso())
    print("uso: sviluppo | chiuso")
    sys.exit(2)
