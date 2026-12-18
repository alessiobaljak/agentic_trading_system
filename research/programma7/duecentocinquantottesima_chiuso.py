"""Prova 258, periodo chiuso (DUECENTOCINQUANTOTTESIMA.md, sezione finale, regole 7e8b221).

Uso (dalla radice del repo):
  python3 -m research.programma7.duecentocinquantottesima_chiuso sviluppo   # (a) sceglie le 8 regole sul 2021-2024 e (b) controlla il programma sullo sviluppo
  python3 -m research.programma7.duecentocinquantottesima_chiuso chiuso     # (c) SOLO dopo l'apertura scritta `vault.segna_apertura(258, ...)`: una volta sola

(a) e (b) non toccano il periodo chiuso. (c) usa vault.pannello_aperto(258) e vault.ore_aperte(258, simbolo), che rifiutano senza l'apertura.
Le regole (a) sono scritte in `risultati_duecentocinquantottesima/regole_scelte_2021_2024.json` prima di (c); (c) le legge da li', non le ricalcola.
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
RIS = m8.RIS
RIS_C = QUI / "risultati_duecentocinquantottesima_chiuso"
ID = "duecentocinquantottesima"
SEME = 258
STRAT = m8.STRAT
PRIMO_GIORNO_CHIUSO = 20087          # lunedi' 30 dicembre 2024
GIORNO_FINE_SVILUPPO = 20086         # domenica 29 dicembre 2024
GRIGLIE = ("ST", "PK")


def costruisci(modo, primo=PRIMO_GIORNO_CHIUSO):
    """I periodi dei motori per G1, G11, G1N e F5 nei giorni da valutare. modo 'sviluppo': 4 gennaio 2021 - 29 dicembre 2024 (come la 257/258);
    modo 'chiuso': dal 30 dicembre 2024 all'ultimo giorno con le candele a 1 ora per tutte le monete in portafoglio."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma7 import centosettantaquattresima as c174, prima as pr, ventiquattresima as f5n
    from research.src import vault
    if modo in ("sviluppo", "finto"):          # "finto": la logica del chiuso su giorni dello sviluppo (solo per provare il programma)
        pan = vault.pannello_sviluppo()
        ore_f = vault.ore_sviluppo
    else:
        pan = vault.pannello_aperto(258)
        ore_f = lambda s: vault.ore_aperte(258, s)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = ore_f(s)
        return cache[s]

    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    ultimo_lun = int(ps["lunedi"][-1])
    giorni_all = np.arange(se.INIZIO, ultimo_lun + 7, dtype=np.int64)
    idx = giorni_all - pan["t0"]
    Ud = pr.universo_del_giorno(giorni_all, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    from research.programma7 import tredicesima as tre
    W1 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    W11 = vq.pesi_banda(np.where(np.isfinite(sig), tre.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    beta = f5n.beta_delle_monete(pan, Ud, idx)
    WN = f5n.scala_neutra(W1, beta)[0]
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -S7, np.nan), ps["U"], sig_s)

    i0 = 0 if modo == "sviluppo" else int(np.searchsorted(giorni_all, primo))
    i1 = len(giorni_all) if modo == "sviluppo" else None
    info = {"modo": modo, "ultimo_giorno_del_pannello": int(giorni_all[-1])}
    if modo != "sviluppo":
        # ultimo giorno usabile: tutti i giorni di fila dal 30 dicembre 2024 in cui ogni moneta in portafoglio (di una qualunque delle 4 strategie
        # e di F5) ha la candela a 1 ora dell'ultima ora del giorno
        nzW = (W1[i0:] != 0) | (W11[i0:] != 0) | (WN[i0:] != 0)
        # le monete senza nessuna candela a 1 ora (file vuoto) il motore le tratta con il solo giorno, come nello sviluppo: non contano
        def giorno_completo(k):
            g = int(giorni_all[i0 + k])
            monete = set(np.flatnonzero(nzW[k]))
            g_lun = g - ((g + 3) % 7)
            r5 = np.searchsorted(ps["lunedi"], g_lun, side="left")
            if r5 < len(ps["lunedi"]) and ps["lunedi"][r5] == g_lun:
                monete |= set(np.flatnonzero(W5[r5]))
            for j in monete:
                b = ore(simboli[j])
                if b.empty:
                    continue
                if (g * 24 + 23) not in b.index or not np.isfinite(b.loc[g * 24 + 23, "close"]):
                    return False
            return True
        ultimo = int(giorni_all[i0]) - 1
        for k in range(nzW.shape[0] - 1, -1, -1):          # dall'ultimo giorno del pannello all'indietro: il primo con tutte le candele
            if giorno_completo(k):
                ultimo = int(giorni_all[i0 + k])
                break
        i1 = int(np.searchsorted(giorni_all, ultimo, side="right"))
        info["ultimo_giorno_con_candele_per_tutte_le_monete"] = ultimo
    g_sl = giorni_all[i0:i1]
    nd = len(g_sl)
    cx2 = {"giorni": g_sl, "W": {"G1": W1[i0:i1], "G11": W11[i0:i1], "G1N": WN[i0:i1]}, "R": R[i0:i1], "F": F[i0:i1], "simboli": simboli, "costo": costo, "ore": ore}
    P = {s: m7.periodi_G(cx2, s) for s in ("G1", "G11", "G1N")}
    gs = {s: g_sl for s in ("G1", "G11", "G1N")}
    # F5: settimane intere dentro i giorni da valutare
    r_all = np.flatnonzero((ps["lunedi"] >= int(g_sl[0])) & (ps["lunedi"] + 6 <= int(g_sl[-1])))
    r0, r1 = int(r_all[0]), int(r_all[-1]) + 1
    r_pre = 0 if modo == "sviluppo" else r0          # sviluppo: come la 257 (conto dalle settimane prima del 2021); chiuso: conto nuovo che parte vuoto
    ctx = {"W5": W5[r_pre:r1], "R": ps["R"][r_pre:r1], "F": ps["F"][r_pre:r1], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"][r_pre:r1], "ore": ore}
    righe = np.flatnonzero(ctx["lunedi"] >= int(g_sl[0]))
    nrow = r1 - r_pre
    lg = ctx["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    from research.programma6 import cinquantaseiesima as cs
    tronc = c174.conta(ctx, m7.MM, nrow)
    sen = tronc.iloc[righe[0]:nrow]
    G, st = c174.rapporti_orari(ctx, righe, lg, anno)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(ctx["W5"].shape[1]), ctx["W5"][righe[k]] * m7.MM])
            s_, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ore)
            ap[k] = float(s_[1])
        return ap[k]
    P["F5"] = {"nome": "F5", "H": 168, "n": len(righe), "day0": lg.astype(np.int64), "nz": [g[0] for g in G], "C": [g[1] for g in G],
               "w": [ctx["W5"][righe[k], G[k][0]] * m7.MM for k in range(len(righe))], "sp_n": sen["spese"].to_numpy(), "lordo": sen["lordo"].to_numpy(),
               "fund": sen["funding"].to_numpy(), "costo": costo, "apertura": apertura}
    gs["F5"] = (lg[0] + np.arange(len(righe) * 7)).astype(np.int64)
    info["giorni_G"] = nd
    info["giorni_F5"] = len(gs["F5"])
    info["primo_giorno"], info["ultimo_giorno_G"], info["ultimo_giorno_F5"] = int(g_sl[0]), int(g_sl[-1]), int(gs["F5"][-1])
    return P, gs, info


def csv_bytes(giorni, rg, E):
    b = io.StringIO()
    pd.DataFrame({"giorno": giorni, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(b, index=False)
    return b.getvalue().encode()


def metriche(s, giorni):
    E = s["E"]
    nd = len(E)
    Eall = np.concatenate([[1.0], E])
    rg = E / Eall[:-1] - 1
    sd = rg.std(ddof=1)
    X = np.concatenate([[1.0], s["Xh"]])
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    nw = nd // 7
    wk = Eall[7::7][:nw] / Eall[0:7 * nw:7] - 1
    return {"giorni": nd, "rendimento_composto": float(E[-1] - 1), "sharpe_365": float(rg.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa_con_chiusure_orarie": float((X / np.maximum.accumulate(X) - 1).min()),
            "per_anno_composto": {int(a): float(np.prod(1 + rg[anno == a]) - 1) for a in sorted(set(anno))},
            "chiusure": len(s["chiusure"]), "stop_conto_vero": len(s["eventi"])}, rg, wk


def regola_json(i):
    return m8.regola_di(i)


def parte_a():
    """(a) la scelta sul 2021-2024 con la procedura scritta; (b) il controllo sullo sviluppo."""
    t0 = time.time()
    log = lambda x: print(x, flush=True)
    P, gs, info = costruisci("sviluppo")
    log(f"[sviluppo pronto] {time.time() - t0:.0f}s")
    EE, DD, scelte = {}, {}, {}
    for strat in STRAT:
        EE[strat], DD[strat] = m8.veloce(P[strat])
        nd = len(gs[strat])
        for gr in GRIGLIE:
            gi, punt, comp, dd, dbase = m8.scegli(EE[strat], DD[strat], nd, gr)
            scelte[f"{strat}_{gr}"] = {"indice": gi, "regola": regola_json(gi), "punteggio": punt, "composto_2021_2024_motore_veloce": comp,
                                       "discesa_2021_2024_motore_veloce": dd, "discesa_base": dbase}
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "regole_scelte_2021_2024.json").write_text(json.dumps(scelte, indent=1, default=m7.conv))
    # (b) controlli sullo sviluppo
    prima = json.load(open(RIS / "tabella_in_avanti.json"))["migliori_2021_2024"]
    ctrl = {"stesse_regole_gia_scritte": {}, "stessi_numeri": {}}
    for strat in STRAT:
        for gr in GRIGLIE:
            v = prima[strat][gr]["scelta"]
            n = scelte[f"{strat}_{gr}"]
            ctrl["stesse_regole_gia_scritte"][f"{strat}_{gr}"] = bool(v["indice"] == n["indice"])
            ctrl["stessi_numeri"][f"{strat}_{gr}"] = bool(abs(v["composto"] - n["composto_2021_2024_motore_veloce"]) < 1e-9 and abs(v["discesa"] - n["discesa_2021_2024_motore_veloce"]) < 1e-9)
    # il programma sullo sviluppo: le serie senza regola devono ridare le serie della 257 (G1, G11, F5) e della 258 (G1N, 2022-2024) byte per byte
    ident = {}
    for strat in ("G1", "G11", "F5"):
        s = m8.simula2(P[strat], lambda g: None, True)
        mt, rg, wk = metriche(s, gs[strat])
        rif_b = pd.read_csv(m7.RIS / f"base_{strat}.csv.gz")
        dmax = float(np.abs(s["E"] / rif_b["capitale_fine_giorno"].to_numpy() - 1).max())
        with gzip.open(m7.RIS / f"base_{strat}.csv.gz", "rb") as f:
            ctrl.setdefault("byte_per_byte", {})[f"base_{strat}"] = bool(f.read() == csv_bytes(gs[strat], rg, s["E"]))
        ctrl.setdefault("differenza_relativa_massima", {})[f"base_{strat}"] = dmax
        ident[f"base_{strat}"] = bool(dmax < 1e-12)
    s = m8.simula2(P["G1N"], lambda g: None, True)
    i0 = int(np.flatnonzero(pd.to_datetime(gs["G1N"] * 86400, unit="s").year == 2022)[0])
    mt, rg, wk = metriche({"E": s["E"][i0:] / s["E"][i0 - 1], "Xh": s["Xh"][i0 * 24:] / s["E"][i0 - 1], "chiusure": [], "eventi": []}, gs["G1N"][i0:])
    rif = pd.read_csv(RIS / "giorni_avanti_G1N_senza_regola.csv.gz")
    ident["G1N_senza_regola_2022_2024"] = bool(np.allclose(rif["capitale_fine_giorno"].to_numpy(), s["E"][i0:] / s["E"][i0 - 1], rtol=0, atol=1e-12))
    ctrl["serie_senza_regola_identiche"] = ident
    # la stessa funzione che usera' (c), con le regole scelte, sui giorni dello sviluppo (stesso motore pieno con stop del conto vero): numeri da confrontare
    sv = {}
    for strat in STRAT:
        for gr in GRIGLIE:
            rg_ = scelte[f"{strat}_{gr}"]["regola"]
            sb = m8.simula2(P[strat], lambda g: None, True)
            sr = m8.simula2(P[strat], lambda g, r=rg_: r, True)
            mb, _, wb = metriche(sb, gs[strat])
            mr, _, wr = metriche(sr, gs[strat])
            sv[f"{strat}_{gr}"] = {"regola": rg_, "composto": mr["rendimento_composto"], "composto_senza_regola": mb["rendimento_composto"],
                                   "sharpe": mr["sharpe_365"], "discesa": mr["discesa_con_chiusure_orarie"], "chiusure": mr["chiusure"], "stop_conto_vero": mr["stop_conto_vero"]}
    ctrl["numeri_motore_pieno_sullo_sviluppo_con_la_regola_scelta"] = sv
    ctrl["tutto_ok"] = bool(all(ctrl["stesse_regole_gia_scritte"].values()) and all(ctrl["stessi_numeri"].values()) and all(ident.values()))
    (RIS / "controllo_chiuso_sviluppo.json").write_text(json.dumps(ctrl, indent=1, default=m7.conv))
    log(f"[controllo] regole uguali: {ctrl['stesse_regole_gia_scritte']}")
    log(f"[controllo] numeri uguali: {all(ctrl['stessi_numeri'].values())}; serie senza regola identiche: {ident}; tutto ok: {ctrl['tutto_ok']}")
    for k, v in scelte.items():
        log(f"  {k}: {v['regola']} (composto {v['composto_2021_2024_motore_veloce']:+.2f}, discesa {v['discesa_2021_2024_motore_veloce']:.3f})")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0 if ctrl["tutto_ok"] else 1


def valuta_tutto(P, gs, info, scelte, registra, cm, log, cartella=None):
    from research.programma6 import asticella as ast
    from research.src import prove
    cartella = cartella or RIS_C
    cartella.mkdir(parents=True, exist_ok=True)
    out = {"info": info, "serie": {}}
    for strat in STRAT:
        sb = m8.simula2(P[strat], lambda g: None, True)
        mb, rgb, wkb = metriche(sb, gs[strat])
        pd.DataFrame({"giorno": gs[strat], "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(cartella / f"giorni_chiuso_{strat}_senza_regola.csv.gz", index=False)
        for gr in GRIGLIE:
            chiave = f"{strat}_{gr}"
            rg_ = tuple(scelte[chiave]["regola"]) if scelte[chiave]["regola"] is not None else None
            sr = m8.simula2(P[strat], lambda g, r=rg_: r, True)
            mr, rgr, wkr = metriche(sr, gs[strat])
            diff = pd.Series(wkr - wkb)
            neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
            sdv = diff.std(ddof=1)
            tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
            pd.DataFrame({"giorno": gs[strat], "rendimento": rgr, "capitale_fine_giorno": sr["E"]}).to_csv(cartella / f"giorni_chiuso_{strat}_{gr}.csv.gz", index=False)
            riga = {"regola": rg_, "con_regola": mr, "senza_regola": mb, "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt, "settimane": int(len(diff))}
            out["serie"][chiave] = riga
            if registra:
                prove.registra(ID, f"{chiave}_chiuso", {"strategia": strat, "griglia": gr, "regola": rg_, "periodo": f"{info['primo_giorno']}..{gs[strat][-1]} (giorni dall'epoca)"},
                               "giornaliera con candele a 1 ora (motore pieno, periodo chiuso)", mr["giorni"], riga, "periodo chiuso aperto una volta", note="nessuna decisione", seme=SEME, commit=cm)
            log(f"{chiave}: composto {mr['rendimento_composto']:+.3f} ({mb['rendimento_composto']:+.3f}) sharpe {mr['sharpe_365']:.2f} ({mb['sharpe_365']:.2f}) "
                f"disc {mr['discesa_con_chiusure_orarie']:.3f} ({mb['discesa_con_chiusure_orarie']:.3f}) chiusure {mr['chiusure']}")
    return out


def prova_finto():
    """Prova del programma (non e' il periodo chiuso): la stessa logica di (c) su giorni dello sviluppo, dal 1 gennaio 2024; nessun registro."""
    t0 = time.time()
    log = lambda x: print(x, flush=True)
    scelte = json.load(open(RIS / "regole_scelte_2021_2024.json"))
    P, gs, info = costruisci("finto", 19723)
    log(f"[finto pronto] {time.time() - t0:.0f}s {info}")
    out = valuta_tutto(P, gs, info, scelte, registra=False, cm="", log=log, cartella=QUI / "risultati_duecentocinquantottesima_chiuso_prova_finta")
    return 0


def parte_c():
    """(c) Il periodo chiuso: le 8 regole scritte in `regole_scelte_2021_2024.json`, fisse, contro la strategia senza regola, motore pieno."""
    from research.src import prove, vault
    t0 = time.time()
    log = lambda x: print(x, flush=True)
    scelte = json.load(open(RIS / "regole_scelte_2021_2024.json"))
    RIS_C.mkdir(parents=True, exist_ok=True)
    P, gs, info = costruisci("chiuso")
    log(f"[chiuso pronto] {time.time() - t0:.0f}s {info}")
    cm = m7.commit()
    out = valuta_tutto(P, gs, info, scelte, registra=True, cm=cm, log=log)
    (RIS_C / "risultati_chiuso.json").write_text(json.dumps(out, indent=1, default=m7.conv))
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(parte_a())
    if modo == "chiuso":
        sys.exit(parte_c())
    if modo == "finto":
        sys.exit(prova_finto())
    print("uso: sviluppo | chiuso")
    sys.exit(2)
