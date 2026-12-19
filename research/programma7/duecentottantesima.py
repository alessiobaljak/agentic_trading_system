"""Prova 280 (DUECENTOTTANTESIMA.md + verifica_duecentottantesima.md, regole adbe51f): il filtro di tendenza con cinque finestre fisse (10, 15, 20, 30, 50 giorni)
su G1 e F5 al 300% con stop. Motore orario e misure importati dalla 275 e dalla 257 (non si toccano); F5 letta come nella 278.
Quattro varianti (MV-m, MV-g) x (G1, F5); le dieci finestre singole sono «solo da mostrare».  Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024.
Uso:  python3 -m research.programma7.duecentottantesima
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7.duecentosettantacinquesima import (MM, MIN_LATO, commit, conta_tolte, conv, metriche, pesi_e, pesi_sm, periodi_G, simula)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantesima"
SOLO = RIS / "solo_mostra"
ID = "duecentottantesima"
SEME = 0
BASE257 = QUI / "risultati_duecentocinquantasettesima"
FIN = (10, 15, 20, 30, 50)
SCALA = {"G1": "giornaliera con candele a 1 ora", "F5": "settimanale con candele a 1 ora"}


def segni_finestre(pan, idx):
    """Per ogni finestra w: segno (+1 su, -1 giu', 0) di C[i-1] - media(C[i-w..i-1]) e 'valida' (calcolabile e segno != 0). Lettura con indice < 0 = non calcolabile."""
    C = np.asarray(pan["close"], float)
    df = pd.DataFrame(C)
    idx = np.asarray(idx)
    j = idx - 1
    ok = j >= 0
    jj = np.where(ok, j, 0)
    p1 = np.where(ok[:, None], C[jj], np.nan)
    out = {}
    for w in FIN:
        m = df.rolling(w, min_periods=w).mean().to_numpy()
        mm = np.where(ok[:, None], m[jj], np.nan)
        d = p1 - mm
        s = np.sign(d)                       # NaN resta NaN
        out[w] = s
    return out


def tend_singola(sg, w):
    """Come la 275/278: +1/-1, 0 = d'accordo (non calcolabile o segno 0)."""
    return np.nan_to_num(sg[w], nan=0.0).astype(np.int8)


def quote(sg):
    """q per il lato comprato (qL) e venduto (qS) e numero di finestre che contano n (punti 1-2 della verifica)."""
    su = sum((sg[w] > 0).astype(np.int16) for w in FIN)
    giu = sum((sg[w] < 0).astype(np.int16) for w in FIN)
    n = su + giu
    with np.errstate(divide="ignore", invalid="ignore"):
        qL = np.where(n > 0, su / n, 1.0)
        qS = np.where(n > 0, giu / n, 1.0)
    return qL, qS, n


def pesi_mv(W1, sig, qL, qS, modo):
    """MV-m: resta se q > 0,5 (conta per la regola dei 5 chi resta); MV-g: peso x q (conta chi ha q > 0). Poi pesi dell'inverso della volatilita', somma 1 per lato."""
    nd = W1.shape[0]
    out = W1.copy()
    stat = {"tolte": np.zeros((nd, 2)), "dimezzate": np.zeros((nd, 2)), "spento5": np.zeros((nd, 2), dtype=np.int32)}
    for lato, (L, q) in enumerate(((W1 > 0, qL), (W1 < 0, qS))):
        if modo == "m":
            f = np.where(q > 0.5, 1.0, 0.0)
        else:
            f = q
        resta = L & (f > 0)
        nres = resta.sum(axis=1)
        agisce = (L & (f < 1)).any(axis=1)
        applica = (nres >= MIN_LATO) & agisce
        stat["spento5"][:, lato] = ((nres < MIN_LATO) & agisce).astype(np.int32)
        with np.errstate(divide="ignore", invalid="ignore"):
            inv = np.where(L, 1.0 / sig, 0.0)
        num = inv * np.where(L, f, 0.0)
        den = num.sum(axis=1, keepdims=True)
        segno = 1.0 if lato == 0 else -1.0
        with np.errstate(divide="ignore", invalid="ignore"):
            nuovo = segno * num / den
        for k in np.flatnonzero(applica):
            out[k, L[k]] = nuovo[k, L[k]]
        stat["tolte"][:, lato] = np.where(applica, (L & (f == 0)).sum(axis=1), 0)
        stat["dimezzate"][:, lato] = np.where(applica, (L & (f > 0) & (f < 1)).sum(axis=1), 0)
    return out, stat


def main() -> int:
    from research.programma6 import asticella as ast, ottava as ot, sesta as se, terza as te
    from research.programma7 import duecentosettantottesima as d278
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    SOLO.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = d275.contesto()
    pan, ps, giorni = cx["pan"], cx["ps"], cx["giorni"]
    nd = len(giorni)
    assert nd == 1456 and giorni[0] == se.INIZIO and giorni[-1] == 20086
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    r0 = int(righe[0])
    assert len(righe) == 208 and len(ps["lunedi"]) == 260 and r0 == 52
    g0F = int(ps["lunedi"][r0])
    giorni_F = (g0F + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == giorni[0] and giorni_F[-1] == 20086
    S = {"G1": {"W0": cx["W"]["G1"], "sig": cx["sig"], "idx": cx["idx"], "r0": 0, "giorni": giorni},
         "F5": {"W0": cx["W5"], "sig": sig_s, "idx": lun, "r0": r0, "giorni": giorni_F}}
    for st_, X in S.items():
        X["sg"] = segni_finestre(pan, X["idx"])
        X["qL"], X["qS"], X["n"] = quote(X["sg"])
    # controllo: la finestra 20 ridà le tendenze T1 della 275 (G1) e della 278 (F5)
    assert np.array_equal(tend_singola(S["G1"]["sg"], 20), d275.tendenze(pan, cx["idx"])["T1"]), "finestra 20 di G1 diversa da T1 della 275"
    assert np.array_equal(tend_singola(S["F5"]["sg"], 20), d278.tendenze278(pan, lun)["T1"]), "finestra 20 di F5 diversa da T1 della 278"
    log(f"[pronto] {time.time() - t0:.0f}s: finestra 20 = T1 della 275 e della 278")

    def periodi(st_, Wv):
        if st_ == "G1":
            return periodi_G({**cx, "W": {"X": Wv}}, "X")
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": Wv}})

    # ------------------------------------------------ basi e controllo contro la 257
    base, controlli = {}, {}
    ctl_f5 = json.load(open(BASE257 / "controlli.json"))["F5_criterio_15"]["stop_174"]
    for st_, X in S.items():
        sb = simula(periodi(st_, X["W0"]), None, True, "giusto")
        mb, rgb, wkb = metriche(sb, X["giorni"], None)
        rif = pd.read_csv(BASE257 / f"base_{st_}.csv.gz")
        assert (rif["giorno"].to_numpy() == X["giorni"]).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        dif_fin = float(abs(sb["E"][-1] / cf[-1] - 1))
        dif_max = float(np.abs(sb["E"] / cf - 1).max())
        stop_miei = sorted((int(e["giorno"]), int(e["ora"])) for e in sb["eventi"])
        fermi_miei = sorted(int(g) for g in X["giorni"][rgb == 0])
        fermi_rif = sorted(int(g) for g in X["giorni"][rif["rendimento"].to_numpy() == 0])
        stop_ok = stop_miei == sorted((int(a), int(b)) for a, b in ctl_f5) if st_ == "F5" else len(stop_miei) == 1
        ok = bool(dif_fin < 1e-3 and fermi_miei == fermi_rif and stop_ok)
        controlli[st_] = {"finale_mio": float(sb["E"][-1]), "finale_257": float(cf[-1]), "differenza_finale": dif_fin, "differenza_massima_giornaliera": dif_max,
                          "stop_miei": stop_miei, "regge": ok}
        prove.registra(ID, f"controllo_base_{st_}_contro_257", {"controllo": f"{st_} 300% con stop, ripartenza giusta, contro base_{st_}.csv.gz della 257", "soglia": 0.001},
                       SCALA[st_], len(rgb), controlli[st_], "regge" if ok else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo {st_}] finale {sb['E'][-1]:.4f} contro {cf[-1]:.4f} diff {dif_fin:.2e} -> {ok}")
        (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
        if not ok:
            log("CONTROLLO DELLA BASE NON PASSA: mi fermo")
            return 1
        base[st_] = (sb, mb, rgb, wkb)
        pd.DataFrame({"giorno": X["giorni"], "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / f"base_{st_}_280.csv.gz", index=False)
        prove.registra(ID, f"{st_}_senza_filtro", {"strategia": st_, "m": MM, "stop": 0.35, "restart": "giusto", "periodo": "2021-01-04..2024-12-29"}, SCALA[st_], len(rgb), mb,
                       "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)

    def corri(st_, nome, Wv, st, parm, esito_riga, solo, nomefile):
        X = S[st_]
        try:
            s = simula(periodi(st_, Wv), None, True, "giusto")
            mv, rg, wk = metriche(s, X["giorni"], None)
            pd.DataFrame({"giorno": X["giorni"], "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(nomefile, index=False)
            vault.controlla_serie(pd.Series(rg, index=X["giorni"]), "giorni")
            prove.registra(ID, nome, parm, SCALA[st_], len(rg), mv, esito_riga, note=("solo da mostrare, non variante, non nel conto" if solo else "esito dei 5 punti nel rapporto (tabella_varianti.json)"),
                           seme=SEME, commit=cm)
            log(f"[{nome}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f}")
            return {"s": s, "m": mv, "rg": rg, "wk": wk, "st": {k: v[X["r0"]:] for k, v in st.items()}, "parm": parm, "st_": st_}
        except Exception as e:  # anche fallita si registra
            prove.registra(ID, nome, parm, SCALA[st_], 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}: {e!r}")
            return {"errore": repr(e)}

    # ------------------------------------------------ le 4 varianti e le 10 finestre singole
    var, mostra = {}, {}
    for st_, X in S.items():
        for modo in ("m", "g"):
            nome = f"MV_{modo}_{st_}"
            parm = {"strategia": st_, "filtro": "MV", "modo": modo, "finestre": list(FIN), "m": MM, "stop": 0.35, "restart": "giusto", "min_lato": MIN_LATO, "periodo": "2021-01-04..2024-12-29"}
            Wv, st = pesi_mv(X["W0"], X["sig"], X["qL"], X["qS"], modo)
            r = corri(st_, nome, Wv, st, parm, "calcolata", False, RIS / f"giorni_{st_}_MV_{modo}.csv.gz")
            var[nome] = r | {"Wv": Wv}
        for w in FIN:
            nome = f"mostra_{st_}_f{w}"
            parm = {"strategia": st_, "filtro": "finestra singola", "finestra": w, "modo": "s", "m": MM, "stop": 0.35, "restart": "giusto", "min_lato": MIN_LATO,
                    "periodo": "2021-01-04..2024-12-29"}
            Wv, st = pesi_sm(X["W0"], X["sig"], tend_singola(X["sg"], w), "s")
            st["tolte"] = conta_tolte(X["W0"], Wv)
            mostra[(st_, w)] = corri(st_, nome, Wv, st, parm, "solo da mostrare", True, SOLO / f"mostra_{st_}_f{w}.csv.gz")

    # ------------------------------------------------ controllo T1_s: finestra 20 contro 275 (G1) e 278 (F5)
    rifT = {"G1": QUI / "risultati_duecentosettantacinquesima" / "giorni_T1_s.csv.gz", "F5": QUI / "risultati_duecentosettantottesima" / "giorni_F5_T1_s.csv.gz"}
    ctlT = {}
    for st_ in S:
        m20 = mostra[(st_, 20)]
        if "errore" in m20:
            ctlT[st_] = {"regge": False, "errore": m20["errore"]}
            continue
        rf = pd.read_csv(rifT[st_])
        cf = rf["capitale_fine_giorno"].to_numpy()
        dif = float(abs(m20["s"]["E"][-1] / cf[-1] - 1))
        ctlT[st_] = {"finale_mio": float(m20["s"]["E"][-1]), "finale_rif": float(cf[-1]), "differenza_finale": dif,
                     "differenza_massima_giornaliera": float(np.abs(m20["s"]["E"] / cf - 1).max()), "regge": bool(dif < 1e-3)}
        prove.registra(ID, f"controllo_T1_s_{st_}_finestra20", {"controllo": f"finestra 20 contro T1_s di {'275' if st_ == 'G1' else '278'}", "soglia": 0.001}, SCALA[st_], len(cf),
                       ctlT[st_], "regge" if ctlT[st_]["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo T1_s {st_}] {ctlT[st_]['finale_mio']:.4f} contro {ctlT[st_]['finale_rif']:.4f} diff {dif:.2e} -> {ctlT[st_]['regge']}")
    (RIS / "controllo_T1_s.json").write_text(json.dumps(ctlT, indent=1, default=conv))

    # ------------------------------------------------ cancello 0
    canc = {}
    for st_, X in S.items():
        rr = slice(X["r0"], None)
        W0 = X["W0"][rr]
        qL, qS, t20 = X["qL"][rr], X["qS"][rr], tend_singola(X["sg"], 20)[rr]
        res = {}
        mv_resta, t1_resta, qdiff = [], [], []
        for L, q, contro in ((W0 > 0, qL, t20 < 0), (W0 < 0, qS, t20 > 0)):
            mv_resta.append((q > 0.5)[L])
            t1_resta.append((~contro)[L])
            qdiff.append((q - (~contro))[L])
        a, b, dq = np.concatenate(mv_resta), np.concatenate(t1_resta), np.concatenate(qdiff)
        stesso = float((a == b).mean())
        n11, n10, n01, n00 = (a & b).sum(), (a & ~b).sum(), (~a & b).sum(), (~a & ~b).sum()
        den = math.sqrt(float((n11 + n10) * (n01 + n00) * (n11 + n01) * (n10 + n00)))
        phi = float((n11 * n00 - n10 * n01) / den) if den > 0 else None
        res = {"monete_giorno": int(len(a)), "quota_stesso_stato": stesso, "phi": phi, "quota_tolte_MV_m": float((~a).mean()), "quota_tolte_T1_s": float((~b).mean()),
               "media_q_meno_T1_s_per_MV_g": float(dq.mean()), "sopra_0_95": bool(stesso > 0.95)}
        canc[st_] = res
        log(f"[cancello 0 {st_}] stesso stato {stesso:.4f} phi {phi:.3f} tolte MV-m {res['quota_tolte_MV_m']:.3f} T1_s {res['quota_tolte_T1_s']:.3f}")
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=conv))

    # ------------------------------------------------ misure 2022-2024, i 5 punti, l'esame
    anno = {st_: pd.to_datetime(X["giorni"] * 86400, unit="s").year.to_numpy() for st_, X in S.items()}
    g0 = int(giorni[0])
    lun_s = (g0 + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    sh = lambda rg: float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))

    def tdiff(d):
        n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return float(d.mean()), (float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0), float(n_eff)

    def senza_migliori(wk, k):
        return float(np.prod(1 + np.sort(wk)[:-k]) - 1)

    base22, tab, nuove, c22_mostra = {}, {}, {}, {}
    for st_, X in S.items():
        sb, mb, rgb, wkb = base[st_]
        an = anno[st_]
        i21 = int(np.flatnonzero(an == 2021)[-1])
        m2224 = an >= 2022
        base22[st_] = {"comp": float(sb["E"][-1] / sb["E"][i21] - 1), "sharpe": sh(rgb[m2224]), "perdite": float(rgb[m2224 & (rgb < 0)].sum()),
                       "giorni_perdita": int((rgb[m2224] < 0).sum()), "disc": mb["discesa_con_chiusure_orarie"], "per_anno": mb["per_anno_composto"], "mb": mb,
                       "senza_5_migliori_settimane": senza_migliori(wkb, 5), "senza_10_migliori_settimane": senza_migliori(wkb, 10)}
        for w in FIN:
            m = mostra[(st_, w)]
            if "errore" not in m:
                c22_mostra[(st_, w)] = float(m["s"]["E"][-1] / m["s"]["E"][i21] - 1)
        tab[st_] = []
        for modo in ("m", "g"):
            nome = f"MV_{modo}_{st_}"
            v = var[nome]
            if "errore" in v:
                tab[st_].append({"variante": nome, "esito": "ERRORE", "errore": v["errore"]})
                continue
            nuove[f"{nome}_280"] = pd.Series(v["wk"], index=lun_s)
            r = v["m"]
            c22 = float(v["s"]["E"][-1] / v["s"]["E"][i21] - 1)
            pa, pb = r["per_anno_composto"], base22[st_]["per_anno"]
            diff = v["wk"] - wkb
            d_all, d22 = tdiff(diff), tdiff(diff[sett22])
            riga = {"variante": nome, "comp_2021_2024": r["rendimento_composto"], "comp_2022_2024": c22, "per_anno": pa, "sharpe_2022_2024": sh(v["rg"][m2224]),
                    "sharpe_2021_2024": r["sharpe_365"], "perdite_2022_2024": float(v["rg"][m2224 & (v["rg"] < 0)].sum()),
                    "giorni_perdita_2022_2024": int((v["rg"][m2224] < 0).sum()), "discesa_orarie_2021_2024": r["discesa_con_chiusure_orarie"],
                    "costo_annuo_punti": r["costo_annuo_punti"], "costo_medio_giorno_punti": r["costo_medio_giorno_punti"], "stop": r["stop_scatti"],
                    "senza_5_migliori_settimane": senza_migliori(v["wk"], 5), "senza_10_migliori_settimane": senza_migliori(v["wk"], 10),
                    "tolte_media_comprati": float(v["st"]["tolte"][:, 0].mean()), "tolte_media_venduti": float(v["st"]["tolte"][:, 1].mean()),
                    "ridotte_media_comprati": float(v["st"]["dimezzate"][:, 0].mean()), "ridotte_media_venduti": float(v["st"]["dimezzate"][:, 1].mean()),
                    "lati_spenti_dai_5_comprati": int(v["st"]["spento5"][:, 0].sum()), "lati_spenti_dai_5_venduti": int(v["st"]["spento5"][:, 1].sum()),
                    "diff_settimane_2021_2024": {"media": d_all[0], "t_efficaci": d_all[1], "settimane_efficaci": d_all[2]},
                    "diff_settimane_2022_2024": {"media": d22[0], "t_efficaci": d22[1], "settimane_efficaci": d22[2]}}
            riga.update({"p1_comp_e_2_anni_su_3": bool(c22 > base22[st_]["comp"] and sum(pa[a] > pb[a] for a in (2022, 2023, 2024)) >= 2),
                         "p2_sharpe": bool(riga["sharpe_2022_2024"] >= base22[st_]["sharpe"]),
                         "p3_perdite": bool(riga["perdite_2022_2024"] > base22[st_]["perdite"]),
                         "p4_discesa": bool(r["discesa_con_chiusure_orarie"] >= base22[st_]["disc"] - 0.03)})
            tab[st_].append(riga)
            v["riga"] = riga

    cand = {}
    for nome, v in var.items():
        if "errore" in v:
            continue
        cand[f"{nome}_280"] = {**te.numeri_settimana(nuove[f"{nome}_280"]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))
    rob = {}
    for st_ in S:
        adv = {w: c22_mostra[(st_, w)] - base22[st_]["comp"] for w in FIN if (st_, w) in c22_mostra}
        adv_t1 = adv.get(20)
        rob[st_] = {"vantaggi_finestre_singole_punti": adv, "minimo": min(adv.values()) if adv else None, "massimo": max(adv.values()) if adv else None, "vantaggio_T1_s": adv_t1}
        for modo in ("m", "g"):
            nome = f"MV_{modo}_{st_}"
            riga = next((r for r in tab[st_] if r["variante"] == nome), None)
            if not riga or "comp_2022_2024" not in riga:
                continue
            vm = riga["comp_2022_2024"] - base22[st_]["comp"]
            if adv_t1 is None or adv_t1 <= 0:
                rob[st_][modo] = {"vantaggio_MV": vm, "robusta": "non applicabile"}
            else:
                a_ = vm >= 0.7 * adv_t1
                b_ = vm >= rob[st_]["minimo"]
                rob[st_][modo] = {"vantaggio_MV": vm, "rapporto_a_T1_s": vm / adv_t1, "a_70_per_cento": bool(a_), "b_non_sotto_la_peggiore": bool(b_), "robusta": bool(a_ and b_)}
            riga["robustezza"] = rob[st_][modo]
    (RIS / "robustezza.json").write_text(json.dumps(rob, indent=1, default=conv))
    for st_ in S:
        for riga in tab[st_]:
            if "p1_comp_e_2_anni_su_3" not in riga:
                continue
            nome = riga["variante"]
            iv = ex["candidate"][f"{nome}_280"]["in_vigore"]
            riga["p5_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in var[nome]["m"]["per_anno_composto"].values()))
            riga["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}
            riga["esito"] = "promettente" if all(riga[p] for p in ("p1_comp_e_2_anni_su_3", "p2_sharpe", "p3_perdite", "p4_discesa", "p5_esame")) else "non promettente"
            prove.registra(ID, f"esito_{nome}", var[nome]["parm"], SCALA[st_], 1456, {k: x for k, x in riga.items() if k != "variante"}, riga["esito"],
                           note="riga di sintesi dei 5 punti e della robustezza, non variante (stessa impronta di " + nome + ")", seme=SEME, commit=cm)
    (RIS / "tabella_varianti.json").write_text(json.dumps({"base": base22, "tabella": tab, "robustezza": rob, "cancello0": canc, "controllo_T1_s": ctlT,
                                                           "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")}}, indent=1, default=conv))
    # finestre singole accanto (rendimento 2022-2024, Sharpe, discesa), sempre per il rapporto
    sing = {}
    for (st_, w), m in mostra.items():
        if "errore" in m:
            continue
        an = anno[st_]
        sing[f"{st_}_f{w}"] = {"comp_2022_2024": c22_mostra[(st_, w)], "per_anno": m["m"]["per_anno_composto"], "sharpe_2022_2024": sh(m["rg"][an >= 2022]),
                               "discesa": m["m"]["discesa_con_chiusure_orarie"], "costo_annuo_punti": m["m"]["costo_annuo_punti"], "stop": m["m"]["stop_scatti"],
                               "comp_2021_2024": m["m"]["rendimento_composto"]}
    (RIS / "finestre_singole.json").write_text(json.dumps(sing, indent=1, default=conv))
    for st_ in S:
        b = base22[st_]
        log(f"{st_} base: 22-24 {b['comp']:+.2f} sh {b['sharpe']:.2f} perd {b['perdite']:.3f} disc {b['disc']:.3f}")
        for r in tab[st_]:
            if "p1_comp_e_2_anni_su_3" in r:
                log(f"  {r['variante']}: 22-24 {r['comp_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} perd {r['perdite_2022_2024']:.3f} disc {r['discesa_orarie_2021_2024']:.3f} "
                    f"punti {int(r['p1_comp_e_2_anni_su_3'])}{int(r['p2_sharpe'])}{int(r['p3_perdite'])}{int(r['p4_discesa'])}{int(r['p5_esame'])} -> {r['esito']}; robusta {r['robustezza']['robusta']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
