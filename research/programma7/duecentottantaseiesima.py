"""Prova 286 (DUECENTOTTANTASEIESIMA.md, sezione «Chiuso prima del calcolo», regole f10a114; verifica_duecentottantaseiesima.md):
funding e tendenza dei 20 giorni in un solo punteggio P = w * rango(funding) + (1-w) * rango(D), per G1 e F5 al 300% con stop.
Motore orario e misure importati dalla 275 e dalla 257 (non si toccano); tendenze di F5 dalla 278 (non si toccano).
Periodo di sviluppo: 4 gennaio 2021 - 29 dicembre 2024.   Uso:  python3 -m research.programma7.duecentottantaseiesima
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
from research.programma7 import duecentosettantottesima as d278
from research.programma7.duecentosettantacinquesima import MM, commit, conv, metriche, pesi_e, pesi_sm, periodi_G, simula

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantaseiesima"
ID = "duecentottantaseiesima"
SEME = 0
BASE257 = QUI / "risultati_duecentocinquantasettesima"
T1S_FILE = {"G1": QUI / "risultati_duecentosettantacinquesima" / "giorni_T1_s.csv.gz", "F5": QUI / "risultati_duecentosettantottesima" / "giorni_F5_T1_s.csv.gz"}
SCALA = {"G1": "giornaliera con candele a 1 ora", "F5": "settimanale con candele a 1 ora"}
PESI_W = (0.5, 0.75)
SOGLIA_CANCELLO = 0.85


def tag(w):
    return str(w).replace(".", "_")


def rango_D(pan, idx, sig):
    """D = (C[i-1] - media20) / media20 / sigma_30, solo righe prima del giorno; indici negativi o meno di 20 chiusure = NaN."""
    C = np.asarray(pan["close"], float)
    m20 = pd.DataFrame(C).rolling(20, min_periods=20).mean().to_numpy()
    idx = np.asarray(idx)

    def leggi(M, j):
        out = np.full((len(j), M.shape[1]), np.nan)
        ok = j >= 0
        out[ok] = M[j[ok]]
        return out
    p1, mm = leggi(C, idx - 1), leggi(m20, idx - 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        D = np.where(mm > 0, (p1 - mm) / mm, np.nan) / sig
    return np.where(np.isfinite(D), D, np.nan)


def punteggio(ct, U, sig, D, w):
    """P = w * rango_funding + (1-w) * rango_D (percentuali tra le monete valide del giorno, 0-1, alto = da comprare); D mancante = 0,5.
    Fuori dalle monete valide (stesso criterio di pesi_e) P = NaN."""
    from research.programma6 import terza as te
    P = np.full(ct.shape, np.nan)
    for k in range(ct.shape[0]):
        ix = np.flatnonzero(U[k] & np.isfinite(ct[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(ix) < te.MIN_MONETE:
            continue
        rc = pd.Series(ct[k, ix]).rank(pct=True).to_numpy()
        rd = pd.Series(D[k, ix]).rank(pct=True).fillna(0.5).to_numpy()
        P[k, ix] = w * rc + (1 - w) * rd
    return P


def cancello0(P, Wp, W0, ct, r0):
    """Quota dei lati di P sullo stesso lato della base (media sui giorni con lato non vuoto in entrambi) e correlazione per rango P-segnale."""
    out = {}
    for nome, f in (("comprati", lambda W: W > 0), ("venduti", lambda W: W < 0)):
        a, b = f(Wp)[r0:], f(W0)[r0:]
        na, nb = a.sum(axis=1), b.sum(axis=1)
        ok = (na > 0) & (nb > 0)
        out[nome] = float(((a & b).sum(axis=1)[ok] / na[ok]).mean())
    cor = []
    for k in range(r0, P.shape[0]):
        m = np.isfinite(P[k]) & np.isfinite(ct[k])
        if m.sum() >= 5:
            cor.append(float(np.corrcoef(pd.Series(P[k, m]).rank().to_numpy(), pd.Series(ct[k, m]).rank().to_numpy())[0, 1]))
    out["correlazione_per_rango"] = float(np.mean(cor))
    out["monete_comprati_media"] = float((Wp[r0:] > 0).sum(axis=1).mean())
    out["monete_venduti_media"] = float((Wp[r0:] < 0).sum(axis=1).mean())
    out["monete_comprati_base"] = float((W0[r0:] > 0).sum(axis=1).mean())
    out["monete_venduti_base"] = float((W0[r0:] < 0).sum(axis=1).mean())
    out["passa"] = bool(out["comprati"] <= SOGLIA_CANCELLO and out["venduti"] <= SOGLIA_CANCELLO)
    return out


def main() -> int:
    from research.programma6 import asticella as ast, ottava as ot, sesta as se, terza as te
    from research.programma7 import tredicesima as tre  # noqa: F401
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    log = lambda x: print(x, flush=True)
    cx = d275.contesto()
    pan, ps, giorni = cx["pan"], cx["ps"], cx["giorni"]
    nd = len(giorni)
    assert nd == 1456 and giorni[0] == se.INIZIO and giorni[-1] == 20086
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    ct_G1 = np.where(np.isfinite(cx["sig"]), -se.funding_7(pan, cx["idx"]), np.nan)
    ct_F5 = np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    r0 = int(righe[0])
    assert len(righe) == 208 and len(ps["lunedi"]) == 260 and r0 == 52
    g0F = int(ps["lunedi"][r0])
    giorni_F = (g0F + np.arange(208 * 7)).astype(np.int64)
    assert giorni_F[0] == giorni[0] and giorni_F[-1] == 20086
    S = {
        "G1": {"W0": cx["W"]["G1"], "ct": ct_G1, "U": cx["Ud"], "sig": cx["sig"], "idx": cx["idx"], "r0": 0, "giorni": giorni},
        "F5": {"W0": cx["W5"], "ct": ct_F5, "U": ps["U"], "sig": sig_s, "idx": lun, "r0": r0, "giorni": giorni_F},
    }
    t275 = d275.tendenze(pan, cx["idx"])
    S["G1"]["tend"] = t275
    S["F5"]["tend"] = d278.tendenze278(pan, lun)
    for st_, X in S.items():
        We0, _ = pesi_e(X["ct"], X["U"], X["sig"], None)
        assert np.array_equal(We0, X["W0"]), f"pesi_e senza filtro non ridà {st_}"
        X["D"] = rango_D(pan, X["idx"], X["sig"])
        # controllo di partenza (verifica punto 3): w = 1 ridà la base ESATTA
        P1 = punteggio(X["ct"], X["U"], X["sig"], X["D"], 1.0)
        W1x, _ = pesi_e(P1, X["U"], X["sig"], None)
        if not np.array_equal(W1x, X["W0"]):
            log(f"CONTROLLO DI PARTENZA w=1 NON RIDA' {st_}: mi fermo")
            prove.registra(ID, f"controllo_w1_{st_}", {"controllo": "w=1 ridà la base esatta"}, SCALA[st_], 0, {}, "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
            return 1
        prove.registra(ID, f"controllo_w1_{st_}", {"controllo": "w=1 ridà la base esatta"}, SCALA[st_], 0, {"uguale": True}, "regge", note="controllo, non variante", seme=SEME, commit=cm)
        # coerenza del segno di D con T1 (punto 2)
        tg = np.sign(np.nan_to_num(X["D"]))
        m = X["tend"]["T1"] != 0
        log(f"[coerenza {st_}] segno di D = segno di T1 su {float((tg[m] == X['tend']['T1'][m]).mean()):.4f} delle letture")
    log(f"[pronto] {time.time() - t0:.0f}s: w=1 ridà G1 e F5 esatti")

    def periodi(st_, Wv):
        if st_ == "G1":
            return periodi_G({**cx, "W": {"X": Wv}}, "X")
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": Wv}})

    # ------------------------------------------------ basi (contro la 257) e T1_s (contro i file salvati, 1e-9)
    base, t1s, controlli = {}, {}, {}
    ctl_f5 = json.load(open(BASE257 / "controlli.json"))["F5_criterio_15"]["stop_174"]
    for st_, X in S.items():
        sb = simula(periodi(st_, X["W0"]), None, True, "giusto")
        mb, rgb, wkb = metriche(sb, X["giorni"], None)
        rif = pd.read_csv(BASE257 / f"base_{st_}.csv.gz")
        assert (rif["giorno"].to_numpy() == X["giorni"]).all()
        cf = rif["capitale_fine_giorno"].to_numpy()
        dif_fin = float(abs(sb["E"][-1] / cf[-1] - 1))
        stop_miei = sorted((int(e["giorno"]), int(e["ora"])) for e in sb["eventi"])
        stop_ok = stop_miei == sorted((int(a), int(b)) for a, b in ctl_f5) if st_ == "F5" else True
        fermi_ok = sorted(int(g) for g in X["giorni"][rgb == 0]) == sorted(int(g) for g in X["giorni"][rif["rendimento"].to_numpy() == 0])
        ok = bool(dif_fin < 1e-3 and stop_ok and fermi_ok)
        controlli[f"base_{st_}"] = {"finale_mio": float(sb["E"][-1]), "finale_257": float(cf[-1]), "differenza_finale": dif_fin, "stop_miei": stop_miei, "regge": ok}
        prove.registra(ID, f"controllo_base_{st_}_contro_257", {"controllo": f"{st_} 300% con stop contro base_{st_}.csv.gz della 257", "soglia": 0.001}, SCALA[st_], len(rgb),
                       controlli[f"base_{st_}"], "regge" if ok else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo base {st_}] finale {sb['E'][-1]:.4f} contro {cf[-1]:.4f} diff {dif_fin:.1e} stop {stop_miei} -> {ok}")
        base[st_] = (sb, mb, rgb, wkb)
        # T1_s ricalcolato con le funzioni importate
        Wt, _ = pesi_sm(X["W0"], X["sig"], X["tend"]["T1"], "s")
        stt = simula(periodi(st_, Wt), None, True, "giusto")
        mt, rgt, wkt = metriche(stt, X["giorni"], None)
        rt = pd.read_csv(T1S_FILE[st_])
        dmax = float(max(np.abs(rt["rendimento"].to_numpy() - rgt).max(), np.abs(rt["capitale_fine_giorno"].to_numpy() - stt["E"]).max()))
        okt = bool(dmax < 1e-9 and (rt["giorno"].to_numpy() == X["giorni"]).all())
        controlli[f"T1_s_{st_}"] = {"differenza_massima": dmax, "regge": okt, "finale": float(stt["E"][-1])}
        prove.registra(ID, f"controllo_T1_s_{st_}_contro_file", {"controllo": f"{st_} T1_s ricalcolato contro {T1S_FILE[st_].name}", "soglia": 1e-9}, SCALA[st_], len(rgt),
                       controlli[f"T1_s_{st_}"], "regge" if okt else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
        log(f"[controllo T1_s {st_}] differenza massima {dmax:.2e} -> {okt}")
        t1s[st_] = (stt, mt, rgt, wkt)
        (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
        if not (ok and okt):
            log("UN CONTROLLO DI PARTENZA NON PASSA: mi fermo")
            return 1
        pd.DataFrame({"giorno": X["giorni"], "rendimento": rgb, "capitale_fine_giorno": sb["E"]}).to_csv(RIS / f"base_{st_}_286.csv.gz", index=False)
        prove.registra(ID, f"{st_}_senza_filtro", {"strategia": st_, "m": MM, "stop": 0.35}, SCALA[st_], len(rgb), mb, "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
        prove.registra(ID, f"{st_}_T1_s", {"strategia": st_, "tendenza": "T1", "modo": "s", "m": MM, "stop": 0.35}, SCALA[st_], len(rgt), mt, "riferimento",
                       note="riferimento (la versione nel paper), non variante", seme=SEME, commit=cm)

    # ------------------------------------------------ cancello 0 e le 4 varianti
    var, errori, cancelli = {}, {}, {}
    for st_, X in S.items():
        for w in PESI_W:
            nome = f"{st_}_w{tag(w)}"
            parm = {"strategia": st_, "w": w, "m": MM, "stop": 0.35, "restart": "giusto", "quinto": "entra 20% esce 40%", "D_mancante": 0.5, "periodo": "2021-01-04..2024-12-29"}
            try:
                P = punteggio(X["ct"], X["U"], X["sig"], X["D"], w)
                Wv, _ = pesi_e(P, X["U"], X["sig"], None)
                cg = cancello0(P, Wv, X["W0"], X["ct"], X["r0"])
                cancelli[nome] = cg
                if not cg["passa"]:
                    prove.registra(ID, nome, parm, SCALA[st_], 0, cg, "fermata dal cancello 0", note="quota sullo stesso lato sopra 85%: non simulata", seme=SEME, commit=cm)
                    log(f"[{nome}] CANCELLO 0: FERMATA (comprati {cg['comprati']:.3f}, venduti {cg['venduti']:.3f})")
                    continue
                log(f"[{nome}] cancello 0 passa: comprati {cg['comprati']:.3f} venduti {cg['venduti']:.3f} corr {cg['correlazione_per_rango']:.3f}")
                s = simula(periodi(st_, Wv), None, True, "giusto")
                mv, rg, wk = metriche(s, X["giorni"], None)
                var[nome] = {"s": s, "m": mv, "rg": rg, "wk": wk, "parm": parm, "st_": st_, "w": w, "cg": cg}
                pd.DataFrame({"giorno": X["giorni"], "rendimento": rg, "capitale_fine_giorno": s["E"]}).to_csv(RIS / f"giorni_{nome}.csv.gz", index=False)
                vault.controlla_serie(pd.Series(rg, index=X["giorni"]), "giorni")
                prove.registra(ID, nome, parm, SCALA[st_], len(rg), {**mv, "cancello0": cg}, "calcolata", note="esito dei 5 punti nel rapporto (tabella_varianti.json)", seme=SEME, commit=cm)
                log(f"[{nome}] {time.time() - t0:.0f}s finale {s['E'][-1]:.3f}")
            except Exception as e:  # anche fallita si registra
                errori[nome] = repr(e)
                prove.registra(ID, nome, parm, SCALA[st_], 0, {"errore": repr(e)}, "ERRORE", seme=SEME, commit=cm)
                log(f"ERRORE {nome}: {e!r}")
    (RIS / "cancello0.json").write_text(json.dumps(cancelli, indent=1, default=conv))

    # ------------------------------------------------ scelta di w sul 2021 (parità entro 0,1 punti: w = 0,5)
    anno = {st_: pd.to_datetime(X["giorni"] * 86400, unit="s").year.to_numpy() for st_, X in S.items()}
    scelta, sc_all, ser = {}, {}, {}
    for st_ in S:
        m21 = anno[st_] == 2021
        c21 = {w: float(np.prod(1 + var[f"{st_}_w{tag(w)}"]["rg"][m21]) - 1) for w in PESI_W if f"{st_}_w{tag(w)}" in var}
        if not c21:
            continue
        mig = max(c21.values())
        parita = [w for w in PESI_W if w in c21 and mig - c21[w] < 0.001]
        scelta[st_] = f"w{tag(parita[0])}"; ser[st_] = f"w{parita[0]}"
        sc_all[st_] = {"scelta": scelta[st_], "rendimenti_2021": {str(k): v for k, v in c21.items()}, "in_parita": parita,
                       "base_2021": float(np.prod(1 + base[st_][2][m21]) - 1), "T1_s_2021": float(np.prod(1 + t1s[st_][2][m21]) - 1)}
    (RIS / "scelta_2021.json").write_text(json.dumps(sc_all, indent=1, default=conv))
    log("SCELTA SUL 2021: " + "; ".join(f"{k} {v['scelta']} ({v['rendimenti_2021']}; base {v['base_2021']:+.3f})" for k, v in sc_all.items()))

    # ------------------------------------------------ misure 2022-2024, cinque punti contro la base, gli stessi quattro contro T1_s, esame
    g0 = int(giorni[0])
    lun_s = (g0 + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    sh = lambda rg: float(rg.mean() / rg.std(ddof=1) * math.sqrt(365))

    def tolte_migliori(wk, n):
        x = np.sort(wk[sett22])[:-n]
        return float(np.prod(1 + x) - 1)

    def misure_rif(sim, m, rg, wk, st_):
        an = anno[st_]
        i21 = int(np.flatnonzero(an == 2021)[-1])
        mk = an >= 2022
        return {"comp": float(sim["E"][-1] / sim["E"][i21] - 1), "sharpe": sh(rg[mk]), "perdite": float(rg[mk & (rg < 0)].sum()), "giorni_perdita": int((rg[mk] < 0).sum()),
                "disc": m["discesa_con_chiusure_orarie"], "per_anno": m["per_anno_composto"], "comp_2021_2024": m["rendimento_composto"], "sharpe_2021_2024": m["sharpe_365"],
                "costo_annuo_punti": m["costo_annuo_punti"], "stop": m["stop_scatti"], "senza_5_migliori_settimane_2022_2024": tolte_migliori(wk, 5),
                "senza_10_migliori_settimane_2022_2024": tolte_migliori(wk, 10), "anni_positivi": int(sum(v > 0 for v in m["per_anno_composto"].values()))}

    def punti(r, ref):
        pa, pb = r["per_anno"], ref["per_anno"]
        return {"p1_comp_e_2_anni_su_3": bool(r["comp"] > ref["comp"] and sum(pa[a] > pb[a] for a in (2022, 2023, 2024)) >= 2),
                "p2_sharpe": bool(r["sharpe"] >= ref["sharpe"]), "p3_perdite": bool(r["perdite"] > ref["perdite"]), "p4_discesa": bool(r["disc"] >= ref["disc"] - 0.03)}

    refs = {st_: {"base": misure_rif(*base[st_], st_), "T1_s": misure_rif(*t1s[st_], st_)} for st_ in S}
    nuove, tab = {}, {st_: [] for st_ in S}
    for st_ in S:
        for w in PESI_W:
            nome = f"{st_}_w{tag(w)}"
            if nome not in var:
                continue
            v = var[nome]
            nuove[f"286 {st_}_w{w}"] = pd.Series(v["wk"], index=lun_s)
            r = misure_rif(v["s"], v["m"], v["rg"], v["wk"], st_)
            riga = {"variante": nome, **r, "cancello0": v["cg"], "comp_2021": sc_all[st_]["rendimenti_2021"][str(w)],
                    "costo_medio_giorno_punti": v["m"]["costo_medio_giorno_punti"], "giorno_peggiore": v["m"]["giorno_peggiore"]}
            riga["punti_contro_base"] = punti(r, refs[st_]["base"])
            riga["punti_contro_T1_s"] = punti(r, refs[st_]["T1_s"])
            tab[st_].append(riga)

    cand = {}
    for st_ in S:
        if st_ in scelta:
            nome = f"{st_}_{scelta[st_]}"
            cand[f"286 {st_}_{ser[st_]}"] = {**te.numeri_settimana(nuove[f"286 {st_}_{ser[st_]}"]), "annuo": float(var[nome]["m"]["rendimento_composto"]), "per_anno": var[nome]["m"]["per_anno_composto"]}
    ex, ex2 = None, {}
    if cand:
        ex = ast.esame(nuove, cand)
        (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))
        for st_ in S:
            if st_ in scelta:
                nome = f"286 {st_}_{ser[st_]}"
                try:
                    n2 = {k: x for k, x in nuove.items() if k.startswith(f"286 {st_}_")}
                    ex2[st_] = ast.esame(n2, {nome: cand[nome]})["candidate"][nome]["in_vigore"]
                except Exception as e:  # noqa: BLE001
                    ex2[st_] = {"errore": repr(e)}
        (RIS / "esame_con_2_per_strategia_non_ufficiale.json").write_text(json.dumps(ex2, indent=1, default=conv))
    esiti = {}
    for st_ in S:
        for riga in tab[st_]:
            if st_ in scelta and riga["variante"] == f"{st_}_{scelta[st_]}":
                iv = ex["candidate"][f"286 {st_}_{ser[st_]}"]["in_vigore"]
                riga["p5_esame"] = bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in riga["per_anno"].values()))
                riga["esame"] = {k: iv.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "N", "V") if k in iv} | {"esame_intero": iv}
                riga["esame_con_2_non_ufficiale"] = {k: ex2.get(st_, {}).get(k) for k in ("esito", "probabilita", "t", "N", "V")}
                riga["esito"] = "promettente" if all(riga["punti_contro_base"].values()) and riga["p5_esame"] else "non promettente"
                esiti[st_] = riga
                prove.registra(ID, f"esito_{st_}", var[riga["variante"]]["parm"], SCALA[st_], 1456, {k: x for k, x in riga.items() if k not in ("variante", "esame")} | {"esame": {k: x for k, x in riga["esame"].items() if k != "esame_intero"}},
                               riga["esito"], note="scelta sul 2021; riga di sintesi dei 5 punti, non variante", seme=SEME, commit=cm)
            else:
                riga["esito"] = "non scelta"
    for nome, msg in errori.items():
        tab[nome.split("_")[0]].append({"variante": nome, "esito": "ERRORE", "errore": msg})
    (RIS / "tabella_varianti.json").write_text(json.dumps({"riferimenti": refs, "tabella": tab, "scelta": sc_all, "cancello0": cancelli,
                                                          "esame_conto": {k: ex[k] for k in ex if k in ("N", "famiglie")} if ex else None}, indent=1, default=conv))
    for st_ in S:
        b = refs[st_]["base"]
        log(f"{st_} base: 22-24 {b['comp']:+.2f} sh {b['sharpe']:.2f} perd {b['perdite']:.2f} disc {b['disc']:.3f} | T1_s: 22-24 {refs[st_]['T1_s']['comp']:+.2f} sh {refs[st_]['T1_s']['sharpe']:.2f}")
        for r in tab[st_]:
            if "sharpe" in r:
                pb, pt = r["punti_contro_base"], r["punti_contro_T1_s"]
                log(f"  {r['variante']} {r['esito']}: 22-24 {r['comp']:+.2f} sh {r['sharpe']:.2f} disc {r['disc']:.3f} base {int(pb['p1_comp_e_2_anni_su_3'])}{int(pb['p2_sharpe'])}{int(pb['p3_perdite'])}{int(pb['p4_discesa'])}{int(r.get('p5_esame', 0))} "
                    f"T1_s {int(pt['p1_comp_e_2_anni_su_3'])}{int(pt['p2_sharpe'])}{int(pt['p3_perdite'])}{int(pt['p4_discesa'])}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
