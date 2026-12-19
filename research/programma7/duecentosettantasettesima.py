"""Prova 277 (DUECENTOSETTANTASETTESIMA.md con «Chiuso prima del calcolo» e verifica_duecentosettantasettesima.md, commit 7e2b66c):
G1 con la tendenza di ogni moneta (T1, modi s e m della prova 275) deciso e ribilanciato a un'altra ora del giorno (parte A: 24 ore x 2 filtri
+ T3 e T6 per filtro = 52 varianti) e la decisione delle 00:00 eseguita in ritardo (parte B, solo da mostrare: G1, T1_s, T1_m, ore 0-8).

Motore: quello della 276 (duecentosettantaseiesima.py, che non si tocca: si importano contesto, simula, valori_00, metriche, tdiff...) con una sola
aggiunta in `periodi_ora`: i pesi di G1 a quell'ora (W0) passano da `pesi_sm` della 275 con la tendenza T1 calcolata dalle chiusure orarie.
Solo periodo di sviluppo (fino al 31 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.duecentosettantasettesima [--solo-controllo] [--solo-B] [--senza-B]
"""
from __future__ import annotations

import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentosettantaseiesima as q6
from research.programma7 import duecentosettantacinquesima as q5

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantasettesima"
RIS6 = QUI / "risultati_duecentosettantaseiesima"
RIS5 = QUI / "risultati_duecentosettantacinquesima"
ID = "duecentosettantasettesima"
SEME = 277
MM = q6.MM
SCALA = q6.SCALA
FILTRI = ("T1_s", "T1_m")
REV = QUI.parents[1] / "audits" / "repro" / "prova275_2026-12-19_esito_orario.json"
log = lambda x: print(x, flush=True)
conv = q6.conv


# --------------------------------------------------------------------------------------------- tendenza oraria
def tendenza_ora(cx, h, ripiego=False):
    """T1 all'ora h: segno di (chiusura dell'ora s-1) - media delle 20 chiusure s-1-24i (i = 0..19), dalle chiusure CLs (stesse della volatilita').
    Un prezzo mancante fra i 20 o il segno 0 valgono 0 (= «d'accordo»). Nel controllo con il ripiego le colonne senza candele a 1 ora hanno la
    tendenza del pannello giornaliero (funzione `tendenze` della 275). Restituisce (tend int8 [nd, S], numero monete-giorno non calcolabili nell'universo)."""
    giorni, nd, S, pos, CLs, hb2 = cx["giorni"], cx["nd"], cx["S"], cx["pos"], cx["CLs"], cx["hb2"]
    rows = giorni * 24 + h - hb2
    k20 = rows[:, None] - 1 - 24 * np.arange(20)[None, :]
    Cg = CLs[k20]                                         # (nd, 20, colonne con ore)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        media = Cg.mean(axis=1)                           # NaN se manca un prezzo
    P0 = Cg[:, 0]
    d = P0 - media
    nanm = ~np.isfinite(d)
    sg = np.nan_to_num(np.sign(d), nan=0.0).astype(np.int8)
    tend = np.zeros((nd, S), np.int8)
    nonc = 0
    for j, i in cx["pos"].items():
        tend[:, j] = sg[:, i]
        nonc += int((nanm[:, i] & cx["Ud"][:, j]).sum())
    if ripiego:
        assert h == 0
        tp = q5.tendenze(cx["pan"], cx["idx"])["T1"]
        for j in cx["senza_ore"]:
            tend[:, j] = tp[:, j]
    return tend, nonc


def periodi_ora(cx, h, filtro=None, ripiego=False):
    """Come `periodi_ora` della 276 (copiato, con una sola aggiunta: dopo W0 = pesi_banda, W0 passa da pesi_sm con la tendenza T1 all'ora h)."""
    from research.programma6 import cinquantaseiesima as cs, ventiquattresima as vq
    giorni, nd, S, simboli, costo = cx["giorni"], cx["nd"], cx["S"], cx["simboli"], cx["costo"]
    pos, OP, CL, CLs, hb2, FH, t0 = cx["pos"], cx["OP"], cx["CL"], cx["CLs"], cx["hb2"], cx["FH"], cx["t0"]
    s_abs = giorni * 24 + h
    rows = s_abs - hb2
    k31 = rows[:, None] - 1 - 24 * np.arange(31)[None, :]
    Cg = CLs[k31]
    with np.errstate(all="ignore"), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        r = Cg[:, :-1] / Cg[:, 1:] - 1
        n = np.isfinite(r).sum(axis=1)
        sd = np.nanstd(r, axis=1, ddof=1)
    del Cg, r
    sig = np.full((nd, S), np.nan)
    ok = (n >= 20) & (sd > 0)
    for j, i in pos.items():
        sig[:, j] = np.where(ok[:, i], sd[:, i], np.nan)
    escluse = list(cx["senza_ore"])
    Ud = cx["Ud"].copy()
    if ripiego:
        assert h == 0
        for j in escluse:
            sig[:, j] = cx["sig_g"][:, j]
    else:
        Ud[:, escluse] = False
    Fc = np.vstack([np.zeros((1, S)), np.cumsum(FH, axis=0)])
    base_f = t0 * 24
    F7 = np.round(Fc[s_abs - base_f] - Fc[s_abs - 168 - base_f], 12)
    del Fc
    W0 = vq.pesi_banda(np.where(np.isfinite(sig), -F7, np.nan), Ud, sig)
    # ------------------------------------------------ la sola aggiunta della 277: il filtro con la tendenza all'ora h
    fstat = {}
    if filtro is not None:
        tend, nonc = tendenza_ora(cx, h, ripiego=ripiego)
        Wf, st = q5.pesi_sm(W0, sig, tend, filtro)
        nl = max(1, int((W0 != 0).any(axis=1).sum()))
        fstat = {"tendenza_non_calcolabile_monete_giorno": nonc,
                 "tolte_media_comprati": float(st["tolte"][:, 0].mean()), "tolte_media_venduti": float(st["tolte"][:, 1].mean()),
                 "dimezzate_media_comprati": float(st["dimezzate"][:, 0].mean()), "dimezzate_media_venduti": float(st["dimezzate"][:, 1].mean()),
                 "giorni_lato_spenti_dai_5_comprati": int(st["spento5"][:, 0].sum()), "giorni_lato_spenti_dai_5_venduti": int(st["spento5"][:, 1].sum()),
                 "differenza_massima_pesi_da_G1": float(np.abs(Wf - W0).max())}
        W0f = Wf
    else:
        W0f = W0
    W = W0f * MM
    R0 = cx["R0"]
    nz_l, C_l, w_l, fc_l = [], [], [], []
    Rk = np.zeros((nd, S))
    senza_cand = 0
    tot = 0
    oraH = np.arange(24)
    for k in range(nd):
        nz = np.flatnonzero(W0[k])                    # le monete tolte dal filtro restano (peso 0): stessi C, stessi ordini di G1
        C = np.ones((24, len(nz)))
        rr = rows[k] + oraH
        for q, j in enumerate(nz):
            tot += 1
            i = pos.get(int(j))
            if i is None:
                if ripiego:
                    C[23, q] = 1 + R0[k, j]
                senza_cand += 1
                continue
            o0 = OP[rows[k], i]
            cc = CL[rr, i]
            if not np.isfinite(o0) or not np.isfinite(cc).any():
                if ripiego:
                    C[23, q] = 1 + R0[k, j]
                senza_cand += 1
                continue
            c = pd.Series(cc).ffill().fillna(o0).to_numpy()
            C[:, q] = c / o0
            o_next = OP[rows[k] + 24, i]
            if np.isfinite(o_next):
                C[23, q] = o_next / o0
        Rk[k, nz] = C[23] - 1
        w = W[k, nz]
        fh = FH[s_abs[k] - base_f + oraH][:, nz] @ w
        nz_l.append(nz)
        C_l.append(C)
        w_l.append(w)
        fc_l.append(np.cumsum(fh))
    lordo = np.array([(C_l[k][23] - 1) @ w_l[k] for k in range(nd)])
    fund = np.array([fc_l[k][-1] for k in range(nd)])
    cache_h = {}

    def ore_h(s):
        if s not in cache_h:
            b = cx["ore"](s)
            if len(b):
                b = b.copy()
                b.index = b.index - h
            cache_h[s] = b
        return cache_h[s]

    spese, n_tot, n_lim, n_senza = cs.spese_a_limite(W, Rk, giorni, simboli, costo, ore_di=ore_h)
    ap = {}

    def apertura(k):
        if k not in ap:
            W2 = np.vstack([np.zeros(S), W[k]])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([giorni[k], giorni[k]]), simboli, costo, ore_di=ore_h)
            ap[k] = float(s[1])
        return ap[k]

    return {"h": h, "n": nd, "day0": giorni, "nz": nz_l, "C": C_l, "w": w_l, "fcum": fc_l, "sp_n": spese, "lordo": lordo, "fund": fund,
            "costo": costo, "apertura": apertura, "W": W0f,
            "stat": {"monete_periodo_senza_candele": senza_cand, "su": tot, "ordini": [n_tot, n_lim, n_senza], "filtro": fstat}}


# --------------------------------------------------------------------------------------------- utilita'
def settimane(E):
    Eall = np.concatenate([[1.0], np.asarray(E, float)])
    return Eall[7::7] / Eall[:-7:7] - 1


def serie_276(nome):
    d = pd.read_csv(RIS6 / f"giorni_{nome}.csv.gz")
    return d["capitale_fine_giorno"].to_numpy(float)


def salva(nome, giorni_serie, rg, E, prefisso="giorni"):
    from research.src import vault
    ds = pd.Series(rg, index=giorni_serie)
    vault.controlla_serie(ds, "giorni")
    pd.DataFrame({"giorno": giorni_serie, "rendimento": rg, "capitale_fine_giorno": E}).to_csv(RIS / f"{prefisso}_{nome}.csv.gz", index=False)


def giorni_stop_275(filtro):
    """Giorno dello stop della 275: l'ultimo giorno prima di ogni serie di giorni a rendimento zero (giorni fermi dopo lo stop)."""
    d = pd.read_csv(RIS5 / f"giorni_{filtro}.csv.gz")
    z = (d["rendimento"].to_numpy() == 0)
    out = []
    for i in range(1, len(z)):
        if z[i] and not z[i - 1]:
            out.append(int(d["giorno"].iloc[i - 1]))
    return out, int(z.sum()), float(d["capitale_fine_giorno"].iloc[-1])


# --------------------------------------------------------------------------------------------- parte A
def controllo(cx, cm, prove):
    """I due controlli del motore: A a h = 0 con il ripiego (e le tendenze del pannello per le 99 colonne) contro le serie della 275."""
    esiti = {}
    tutti = True
    giorni = cx["giorni"]
    # numero di segni diversi fra la tendenza dalle ore a h = 0 e quella del pannello (solo colonne con ore, nell'universo)
    th, nonc = tendenza_ora(cx, 0)
    tp = q5.tendenze(cx["pan"], cx["idx"])["T1"]
    m = cx["Ud"].copy()
    m[:, cx["senza_ore"]] = False
    diversi = int(((th != tp) & m).sum())
    for f in FILTRI:
        modo = f[-1]
        P = periodi_ora(cx, 0, filtro=modo, ripiego=True)
        s = q6.simula(P)
        mt, rg, wk = q6.metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], giorni, len(s["eventi"]))
        stop_rif, fermi_rif, fin_rif = giorni_stop_275(f)
        stop_miei = [e["giorno"] for e in s["eventi"]]
        dif = abs(s["E"][-1] / fin_rif - 1)
        fermi_miei = int((rg == 0).sum())
        passa = bool(dif < 0.02 and stop_miei == stop_rif)
        c = {"filtro": f, "finale_mio": float(s["E"][-1]), "finale_275": fin_rif, "differenza_relativa": float(dif), "soglia": 0.02,
             "stop_miei": s["eventi"], "stop_275_giorni": stop_rif, "giorni_fermi_miei": fermi_miei, "giorni_fermi_275": fermi_rif,
             "stessi_giorni": stop_miei == stop_rif, "passa": passa, "segni_diversi_ore_contro_pannello_h0": diversi, "tendenza_non_calcolabile": nonc,
             "stat": P["stat"], "metriche": mt}
        esiti[f] = c
        (RIS / f"controllo_{f}_H0_ripiego.json").write_text(json.dumps(c, indent=1, default=conv))
        salva(f"{f}_H0_ripiego", giorni, rg, s["E"], prefisso="controllo")
        prove.registra(ID, f"controllo_{f}_H0_ripiego", {"controllo": f"{f} a h = 0 con il ripiego e la tendenza del pannello per le 99 colonne, contro le serie della 275 (entro 2%, stop negli stessi giorni)"},
                       SCALA, cx["nd"], c, "passa" if passa else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo {f}] finale {s['E'][-1]:.3f} contro {fin_rif:.3f} (diff {100 * dif:.2f}%), stop {stop_miei} contro {stop_rif}, segni diversi {diversi}: {passa}")
        tutti &= passa
        del P, s
    return tutti, esiti


def parte_A(cx, cm, prove, t_ini):
    from research.programma6 import asticella as ast, terza as te
    giorni, nd = cx["giorni"], cx["nd"]
    ris, serie_rg, wk, parts, errori = {}, {}, {}, {}, {}
    for f in FILTRI:
        modo = f[-1]
        for h in range(24):
            nome = f"{f}_H{h}"
            try:
                P = periodi_ora(cx, h, filtro=modo)
                s = q6.simula(P)
                m, rg, w_ = q6.metriche(s["E"], s["Xh"], s["spese_tot"], s["fund_tot"], giorni, len(s["eventi"]))
                m["stat"] = P["stat"]
                m["eventi_stop"] = s["eventi"]
                B, A = q6.valori_00(P, s, h)
                parts[(f, h)] = {"B": B, "A": A, "spese": s["spese_tot"], "fund": s["fund_tot"], "stop": len(s["eventi"])}
                salva(nome, giorni, rg, s["E"])
                ris[nome], serie_rg[nome], wk[nome] = m, rg, w_
                prove.registra(ID, nome, {"filtro": f, "ora_utc": h, "tendenza": "T1", "modo": modo}, SCALA, nd,
                               {"composto": m["rendimento_composto"], "sharpe": m["sharpe_365"], "discesa_orarie": m["discesa_con_chiusure_orarie"],
                                "per_anno": m["per_anno_composto"], "stop": m["stop_scatti"], "stat": m["stat"]},
                               "calcolata (criteri nella riga di fine corsa)", note="prima riga: misure, criteri a fine corsa", seme=SEME, commit=cm)
                log(f"[{nome}] {time.time() - t_ini:.0f}s comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f} stop {m['stop_scatti']}")
                del P, s
            except Exception as e:
                errori[nome] = repr(e)
                prove.registra(ID, nome, {"filtro": f, "ora_utc": h}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {nome}: {e!r}")
        for nome, ore_p in (("T3", (0, 8, 16)), ("T6", (0, 4, 8, 12, 16, 20))):
            vn = f"{f}_{nome}"
            try:
                if any((f, h) not in parts for h in ore_p):
                    raise RuntimeError(f"parti mancanti: {[h for h in ore_p if (f, h) not in parts]}")
                Vm = np.mean([parts[(f, h)]["B"] for h in ore_p], axis=0)
                Xh = np.mean([parts[(f, h)]["A"] for h in ore_p], axis=0)
                sp = float(np.mean([parts[(f, h)]["spese"] for h in ore_p]))
                fu = float(np.mean([parts[(f, h)]["fund"] for h in ore_p]))
                stp = int(sum(parts[(f, h)]["stop"] for h in ore_p))
                m, rg, w_ = q6.metriche(Vm, Xh, sp, fu, giorni, stp)
                m["parti"] = list(ore_p)
                m["nota"] = "spese e funding = media delle parti; stop = somma degli scatti delle parti"
                salva(vn, giorni, rg, Vm)
                ris[vn], serie_rg[vn], wk[vn] = m, rg, w_
                prove.registra(ID, vn, {"filtro": f, "parti_ore_utc": list(ore_p)}, SCALA, nd,
                               {"composto": m["rendimento_composto"], "sharpe": m["sharpe_365"], "discesa_orarie": m["discesa_con_chiusure_orarie"],
                                "per_anno": m["per_anno_composto"], "stop": m["stop_scatti"]},
                               "calcolata (criteri nella riga di fine corsa)", note="prima riga: misure, criteri a fine corsa", seme=SEME, commit=cm)
                log(f"[{vn}] comp {m['rendimento_composto']:+.2f} sharpe {m['sharpe_365']:.2f} disc {m['discesa_con_chiusure_orarie']:.3f}")
            except Exception as e:
                errori[vn] = repr(e)
                prove.registra(ID, vn, {"filtro": f, "ore_utc": list(ore_p)}, SCALA, 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {vn}: {e!r}")

    # ------------------------------------------------ esame con le 52 serie, differenze, criteri
    tab, conto = {}, {}
    ex = None
    try:
        nuove, cand = {}, {}
        for nome, w_ in wk.items():
            lun = (giorni[0] + 7 * np.arange(len(w_))).astype(np.int64)
            k = f"277 {nome.replace('_H', ' H').replace('_T3', ' T3').replace('_T6', ' T6')}"
            nuove[k] = pd.Series(w_, index=lun)
            cand[k] = {**te.numeri_settimana(nuove[k]), "annuo": ris[nome]["rendimento_composto"], "per_anno": ris[nome]["per_anno_composto"]}
        ex = ast.esame(nuove, cand)
        (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=conv))
        iv = ex["in_vigore"]
        conto = {"serie": iv.get("serie"), "famiglie": iv.get("famiglie"), "in_v": iv.get("in_v"), "serie_nuove": len(nuove)}
        log(f"[esame] {time.time() - t_ini:.0f}s {conto}")
    except Exception as e:
        conto = {"errore": repr(e)}
        log(f"ERRORE esame: {e!r}")
    chiave = lambda nome: f"277 {nome.replace('_H', ' H').replace('_T3', ' T3').replace('_T6', ' T6')}"
    for nome, r in ris.items():
        f = nome[:4]
        g1 = nome[5:]                                   # H<h>, T3, T6: la base G1 della 276 a quell'ora
        riga = {"variante": nome, "composto": r["rendimento_composto"], "sharpe": r["sharpe_365"], "discesa_orarie": r["discesa_con_chiusure_orarie"],
                "per_anno": r["per_anno_composto"], "spese_annue_punti": r["spese_annue_punti"],
                "funding_incassato_annuo_punti": r["funding_incassato_annuo_punti"], "stop": r["stop_scatti"]}
        if "stat" in r and r["stat"]:
            riga["filtro_stat"] = r["stat"].get("filtro")
        # contro G1 alla stessa ora (276), solo da mostrare
        try:
            wg = settimane(serie_276(g1))
            d = wk[nome] - wg
            t_, ne = q6.tdiff(d, ast_mod())
            e6 = serie_276(g1)
            riga |= {"contro_G1_276_media_settimana": float(d.mean()), "contro_G1_276_t": t_, "contro_G1_276_settimane_efficaci": ne,
                     "G1_276_composto": float(e6[-1] - 1)}
        except Exception as e:
            riga["contro_G1_276_errore"] = repr(e)
        if f"{f}_H0" in ris and nome != f"{f}_H0":
            diff = wk[nome] - wk[f"{f}_H0"]
            t_, ne = q6.tdiff(diff, ast_mod())
            riga |= {"diff_media_settimana": float(diff.mean()), "diff_t": t_, "settimane_efficaci": ne}
        if ex is not None:
            iv = ex["candidate"][chiave(nome)]["in_vigore"]
            riga |= {"esame_esito": iv["esito"], "esame_t": iv["t"], "esame_probabilita": iv["probabilita"]}
        tab[nome] = riga
    for f in FILTRI:
        h0 = ris.get(f"{f}_H0")
        if h0 is None:
            continue
        for h in range(1, 24):
            nome = f"{f}_H{h}"
            if nome not in tab:
                continue
            r = tab[nome]
            anni_meglio = sum(r["per_anno"][a] > h0["per_anno_composto"][a] for a in h0["per_anno_composto"])
            p1 = bool(r["composto"] > h0["rendimento_composto"] and anni_meglio >= 3)
            p2 = bool(r["diff_media_settimana"] > 0 and r["diff_t"] >= 3)
            vic = [x for x in (h - 1, h + 1) if 1 <= x <= 23]
            p3 = bool(any(f"{f}_H{x}" in tab and tab[f"{f}_H{x}"]["diff_media_settimana"] > 0 and tab[f"{f}_H{x}"]["diff_t"] >= 2 for x in vic))
            p4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
            r |= {"p1_rendimento_e_anni": p1, "anni_meglio_di_H0": int(anni_meglio), "p2_t_almeno_3": p2, "p3_vicina_con_t_2": p3, "p4_esame_e_anni": p4,
                  "esito": "passa" if (p1 and p2 and p3 and p4) else "non passa"}
        for sfx in ("T3", "T6"):
            nome = f"{f}_{sfx}"
            if nome not in tab:
                continue
            r = tab[nome]
            c1 = bool(r["sharpe"] > h0["sharpe_365"])
            c2 = bool(r["discesa_orarie"] >= h0["discesa_con_chiusure_orarie"] - 1e-12)
            c3 = bool(r["composto"] >= 0.95 * h0["rendimento_composto"])
            c4 = bool(ex is not None and r.get("esame_esito") == "PROMETTENTE" and all(v > 0 for v in r["per_anno"].values()))
            r |= {"c1_sharpe_piu_alto": c1, "c2_discesa_non_piu_profonda": c2, "c3_composto_95": c3, "c4_esame_e_anni": c4,
                  "esito": "passa" if (c1 and c2 and c3 and c4) else "non passa"}
    for nome, r in tab.items():
        if "esito" not in r:
            r["esito"] = "base di confronto (H0 del filtro)"
        prove.registra(ID, nome, {"filtro": nome[:4], "variante": nome[5:]}, SCALA, nd, {**r, "stat": ris[nome].get("stat"), "eventi_stop": ris[nome].get("eventi_stop")},
                       r["esito"], note="riga di fine corsa: criteri, esame con 52 serie, differenza contro G1 della 276", seme=SEME, commit=cm)
    for nome, msg in errori.items():
        tab[nome] = {"variante": nome, "esito": "ERRORE", "errore": msg}
    return tab, conto, errori


def ast_mod():
    from research.programma6 import asticella as ast
    return ast


# --------------------------------------------------------------------------------------------- parte B
def parte_B(cm, prove, t_ini):
    """Il metodo di `parte_orario` di audits/repro/prova275_2026-12-19.py (copiato, h = 0..8): pesi della 275 con tutte le monete, decisione alle
    00:00, esecuzione all'apertura dell'ora h e uscita all'ora h del giorno dopo, candele orarie (dove mancano, il rendimento del giorno), funding
    giornaliero del pannello (come la revisione, chiuso dalla sessione principale), tutto a mercato (te.conto), senza stop."""
    from research.programma6 import terza as te
    cx = q5.contesto()
    pan, idx, giorni, sig = cx["pan"], cx["idx"], cx["giorni"], cx["sig"]
    nd = len(giorni)
    W1 = cx["W"]["G1"]
    tend = q5.tendenze(pan, idx)["T1"]
    Wd = {"G1": W1, "T1_s": q5.pesi_sm(W1, sig, tend, "s")[0], "T1_m": q5.pesi_sm(W1, sig, tend, "m")[0]}
    R0 = np.nan_to_num(cx["R"])
    usate = np.flatnonzero(((W1 != 0) | (Wd["T1_s"] != 0) | (Wd["T1_m"] != 0)).any(axis=0))
    ore_B = range(0, 9)
    Rh = {h: R0.copy() for h in ore_B}
    manca = 0
    for j in usate:
        o = cx["ore"](cx["simboli"][j])
        if not len(o):
            manca += 1
            continue
        o = o[~o.index.duplicated(keep="last")]["open"]
        for h in ore_B:
            a = o.reindex(giorni * 24 + h).to_numpy(float)
            b = o.reindex((giorni + 1) * 24 + h).to_numpy(float)
            with np.errstate(all="ignore"):
                r = b / a - 1
            ok = np.isfinite(r)
            Rh[h][ok, j] = r[ok]
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    M2224 = anno >= 2022
    sh = lambda x: float(np.mean(x) / np.std(x, ddof=1) * math.sqrt(365))
    ser = {}
    for nome, W in Wd.items():
        for h in ore_B:
            d = te.conto(W * MM, Rh[h], cx["F"], cx["costo"])
            x = d["netto"].to_numpy()
            E = np.cumprod(1 + x)
            ser[(nome, h)] = (x, E)
            salva(f"{nome}_{h}", giorni, x, E, prefisso="ritardo")
    ast = ast_mod()
    out = {}
    for (nome, h), (x, E) in ser.items():
        r = {"composto_senza_stop": float(E[-1] - 1), "sharpe_365": sh(x), "media_giorno_punti": float(x.mean() * 100), "sharpe_2022_2024": sh(x[M2224])}
        wk = settimane(E)
        if h > 0:
            x0, E0 = ser[(nome, 0)]
            dd = wk - settimane(E0)
            t_, ne = q6.tdiff(dd, ast)
            r["contro_ora_0"] = {"media_settimana_punti": float(dd.mean() * 100), "t": t_, "settimane_efficaci": ne, "media_giorno_punti": float((x - x0).mean() * 100)}
        if nome != "G1":
            xg, Eg = ser[("G1", h)]
            dd = wk - settimane(Eg)
            t_, ne = q6.tdiff(dd, ast)
            r["contro_G1_stessa_ora"] = {"media_settimana_punti": float(dd.mean() * 100), "t": t_, "settimane_efficaci": ne, "media_giorno_punti": float((x - xg).mean() * 100)}
        out[f"{nome}_{h}"] = r
    # confronto con la revisione (ore 0, 1, 4)
    rev = json.loads(REV.read_text())
    conf = {}
    for nome in Wd:
        for h in (0, 1, 4):
            a = out[f"{nome}_{h}"]["composto_senza_stop"]
            b = rev[nome][f"ora_{h}"]["composto_senza_stop"]
            conf[f"{nome}_{h}"] = {"mio": a, "revisione": b, "differenza_relativa_sul_capitale": float(abs((1 + a) / (1 + b) - 1))}
    passa = all(v["differenza_relativa_sul_capitale"] < 0.001 for v in conf.values())
    (RIS / "ritardo_confronto_revisione.json").write_text(json.dumps({"confronto": conf, "passa_entro_0.1%": passa, "monete_senza_ore": manca, "monete_usate": int(len(usate))}, indent=1))
    (RIS / "ritardo_tabella.json").write_text(json.dumps(out, indent=1, default=conv))
    for k, r in out.items():
        nome, h = k.rsplit("_", 1)
        prove.registra(ID, f"B_{nome}_{h}", {"strategia": nome, "ora_esecuzione_utc": int(h), "decisione": "00:00", "funding": "pannello giornaliero", "stop": False},
                       "giornaliera, decisione alle 00:00 e esecuzione all'ora h", nd, r, "da mostrare", note="parte B, non variante", seme=SEME, commit=cm)
    prove.registra(ID, "controllo_B_contro_revisione", {"controllo": "B a h = 0, 1, 4 contro audits/repro/prova275_2026-12-19_esito_orario.json, entro 0,1% sul capitale"},
                   "giornaliera", nd, conf, "passa" if passa else "NON passa", note="controllo, non variante", seme=SEME, commit=cm)
    log(f"[B] {time.time() - t_ini:.0f}s confronto con la revisione entro 0,1%: {passa}")
    return out, conf


# --------------------------------------------------------------------------------------------- principale
def main() -> int:
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    solo_c, solo_B, senza_B = "--solo-controllo" in sys.argv, "--solo-B" in sys.argv, "--senza-B" in sys.argv
    t_ini = time.time()
    cm = q6.commit()
    if solo_B:
        parte_B(cm, prove, t_ini)
        return 0
    try:
        cx = q6.contesto()
    except Exception as e:
        prove.registra(ID, "controllo_dati", {"controllo": "regolamenti ora per ora, parita' col pannello"}, SCALA, 0, {"errore": repr(e)}, "NON regge",
                       note="controllo, non variante", seme=SEME, commit=cm)
        log(f"CONTROLLO DEI DATI NON PASSA: {e!r}")
        return 1
    log(f"[pronto] {time.time() - t_ini:.0f}s parita' regolamenti {cx['info_f']}")
    prove.registra(ID, "controllo_parita_regolamenti", {"controllo": "somma delle 24 ore del giorno = funding del pannello sui giorni non stimati, entro 1e-12"},
                   SCALA, cx["T"], cx["info_f"], "regge", note=f"controllo, non variante; {len(cx['senza_ore'])} colonne senza candele a 1 ora", seme=SEME, commit=cm)
    ok, esiti = controllo(cx, cm, prove)
    if not ok:
        log("CONTROLLO DEL MOTORE NON PASSA: mi fermo su tutto (anche B)")
        return 1
    if solo_c:
        return 0
    tab, conto, errori = parte_A(cx, cm, prove, t_ini)
    (RIS / "tabella_varianti.json").write_text(json.dumps({"tabella": tab, "conto_famiglie": conto, "controlli": {k: {x: v[x] for x in v if x not in ("stat", "metriche")} for k, v in esiti.items()},
                                                          "controllo_dati": cx["info_f"]}, indent=1, default=conv))
    log(f"A FINITA {time.time() - t_ini:.0f}s; famiglie {conto}; errori {list(errori)}")
    del cx
    if not senza_B:
        parte_B(cm, prove, t_ini)
    log(f"FINITA {time.time() - t_ini:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
