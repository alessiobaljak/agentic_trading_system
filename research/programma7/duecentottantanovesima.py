"""Prova 289 (DUECENTOTTANTANOVESIMA.md + verifica_duecentottantanovesima.md, regole 7a9f38f): la tendenza della moneta contro il Bitcoin
(RT-B) e contro l'indice del mercato (RT-M) come filtro delle scelte di G1 e F5, nel modo «sempre» e con la regola dei 5, come T1_s.
Motore, pesi e misure si importano dalle prove 257, 275 e 278, che non si toccano. Sviluppo: 4 gennaio 2021 - 29 dicembre 2024.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentottantanovesima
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
from research.programma7.duecentosettantacinquesima import MM, MIN_LATO, commit, conv, metriche, pesi_sm, periodi_G, simula

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantanovesima"
ID = "duecentottantanovesima"
SEME = 0
SCALA = {"G1": "giornaliera con candele a 1 ora", "F5": "settimanale con candele a 1 ora"}
RIF = {"G1": (QUI / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz", QUI / "risultati_duecentosettantacinquesima" / "giorni_T1_s.csv.gz"),
       "F5": (QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz", QUI / "risultati_duecentosettantottesima" / "giorni_F5_T1_s.csv.gz")}
VARIANTI = [(s, r) for s in ("G1", "F5") for r in ("RT-B", "RT-M")]


def rapporti_relativi(pan, ps):
    """I due rapporti (giorni del pannello x monete) e l'indice di mercato a pesi uguali delle monete dell'universo del giorno."""
    C = np.asarray(pan["close"], float)
    T, S = C.shape
    sim = list(pan["simboli"])
    b, e = sim.index("BTCUSDT"), sim.index("ETHUSDT")
    lun = ps["lunedi"] - pan["t0"]
    U = np.zeros((T, S), bool)
    for k, m in enumerate(lun):
        U[m:m + 7] = ps["U"][k][None, :]
    prima = int(lun[np.flatnonzero(ps["U"].sum(axis=1) > 0)[0]])
    r = np.full((T, S), np.nan)
    with np.errstate(all="ignore"):
        r[1:] = C[1:] / C[:-1] - 1
    ok = U & np.isfinite(r)
    n = ok.sum(axis=1)
    media = np.where(n > 0, np.where(ok, r, 0.0).sum(axis=1) / np.maximum(n, 1), 0.0)
    media[:prima] = 0.0
    indice = np.cumprod(1 + media)
    with np.errstate(all="ignore"):
        rb = C / C[:, [b]]
        rb[:, b] = C[:, b] / C[:, e]
        rm = C / indice[:, None]
    rm[:prima] = np.nan
    return {"RT-B": rb, "RT-M": rm}, indice, b


def stato(rapporto, idx):
    """+1 sopra la media dei 20 giorni, -1 sotto, 0 non calcolabile o segno zero. Solo righe prima del giorno di decisione."""
    media = pd.DataFrame(rapporto).rolling(20, min_periods=20).mean().to_numpy()
    idx = np.asarray(idx)
    out = np.zeros((len(idx), rapporto.shape[1]))
    ok = idx >= 1
    out[ok] = rapporto[idx[ok] - 1] - media[idx[ok] - 1]
    return np.nan_to_num(np.sign(out), nan=0.0).astype(np.int8)


def main() -> int:
    from research.programma6 import asticella as ast, ottava as ot, sesta as se, terza as te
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
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    r0 = int(righe[0])
    assert len(righe) == 208 and len(ps["lunedi"]) == 260 and r0 == 52
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    i21 = int(np.flatnonzero(anno == 2021)[-1])
    m2224 = anno >= 2022
    rel, indice, jb = rapporti_relativi(pan, ps)

    S = {"G1": {"W0": cx["W"]["G1"], "sig": cx["sig"], "idx": cx["idx"], "r0": 0, "data": giorni},
         "F5": {"W0": cx["W5"], "sig": sig_s, "idx": lun, "r0": r0, "data": ps["lunedi"]}}
    for X in S.values():
        X["T1"] = d278.tendenze278(pan, X["idx"])["T1"]
        X["RT-B"], X["RT-M"] = stato(rel["RT-B"], X["idx"]), stato(rel["RT-M"], X["idx"])

    def periodi(st, W):
        if st == "G1":
            return periodi_G({**cx, "W": {"X": W}}, "X")
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": W}})

    def corri(st, W):
        s = simula(periodi(st, W), None, True, "giusto")
        m, rg, wk = metriche(s, giorni, None)
        vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
        return {"s": s, "m": m, "rg": rg, "wk": wk, "W": W}

    def salva(c, nome):
        pd.DataFrame({"giorno": giorni, "rendimento": c["rg"], "capitale_fine_giorno": c["s"]["E"]}).to_csv(RIS / nome, index=False)

    # ------------------------------------------------ basi, tendenza assoluta e controlli
    base, ts, controlli = {}, {}, {}
    ctl_f5 = json.load(open(QUI / "risultati_duecentocinquantasettesima" / "controlli.json"))["F5_criterio_15"]["stop_174"]
    for st, X in S.items():
        base[st] = corri(st, X["W0"])
        W_ts, _ = pesi_sm(X["W0"], X["sig"], X["T1"], "s")
        ts[st] = corri(st, W_ts)
        for nome, c, rif in (("base", base[st], RIF[st][0]), ("T1_s", ts[st], RIF[st][1])):
            d = pd.read_csv(rif)
            assert (d["giorno"].to_numpy() == giorni).all()
            cf = d["capitale_fine_giorno"].to_numpy()
            x = {"finale_mio": float(c["s"]["E"][-1]), "finale_salvato": float(cf[-1]), "differenza_finale": float(abs(c["s"]["E"][-1] / cf[-1] - 1)),
                 "differenza_massima_giornaliera": float(np.abs(c["s"]["E"] / cf - 1).max()),
                 "stessi_giorni_fermi": bool(np.array_equal(c["rg"] == 0, d["rendimento"].to_numpy() == 0)),
                 "stop": sorted((int(e["giorno"]), int(e["ora"])) for e in c["s"]["eventi"])}
            x["regge"] = bool(x["differenza_finale"] < 1e-3 and x["stessi_giorni_fermi"])
            if st == "F5" and nome == "base":
                x["regge"] = bool(x["regge"] and x["stop"] == sorted((int(a), int(b)) for a, b in ctl_f5))
            controlli[f"{st}_{nome}"] = x
            prove.registra(ID, f"controllo_{st}_{nome}", {"controllo": f"{st} {nome} contro {rif.name}", "soglia": 0.001}, SCALA[st], nd, x,
                           "regge" if x["regge"] else "NON regge", note="controllo, non variante", seme=SEME, commit=cm)
        salva(base[st], f"base_{st}.csv.gz")
        salva(ts[st], f"confronto_T1s_{st}.csv.gz")
        for nome, c in (("senza_filtro", base[st]), ("T1_s", ts[st])):
            prove.registra(ID, f"{st}_{nome}", {"strategia": st, "filtro": nome, "m": MM, "stop": 0.35, "periodo": "2021-01-04..2024-12-29"}, SCALA[st], nd,
                           c["m"], "riferimento", note="riferimento, non variante", seme=SEME, commit=cm)
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1, default=conv))
    log(f"[controlli] {time.time() - t0:.0f}s " + " ".join(f"{k}={v['regge']}({v['differenza_finale']:.1e})" for k, v in controlli.items()))
    if not all(v["regge"] for v in controlli.values()):
        log("UN CONTROLLO NON PASSA: mi fermo")
        return 1

    # ------------------------------------------------ cancello 0
    cancello = {}
    for st, rt in VARIANTI:
        X = S[st]
        nz = X["W0"][X["r0"]:] != 0
        a, b = X["T1"][X["r0"]:], X[rt][X["r0"]:]
        ok = nz & (a != 0) & (b != 0)
        cancello[f"{st}_{rt}"] = {"quota_uguali_calcolabili": float((a[ok] == b[ok]).mean()), "quota_uguali_tutte": float((a[nz] == b[nz]).mean()),
                                  "monete_periodo": int(nz.sum()), "calcolabili": int(ok.sum()), "sopra_0_90": bool((a[ok] == b[ok]).mean() > 0.90)}

    # ------------------------------------------------ le 4 varianti
    var, errori = {}, {}
    for st, rt in VARIANTI:
        nome = f"{st}_{rt}"
        parm = {"strategia": st, "filtro": rt, "modo": "s", "finestra": 20, "m": MM, "stop": 0.35, "min_lato": MIN_LATO, "periodo": "2021-01-04..2024-12-29"}
        try:
            W, stat = pesi_sm(S[st]["W0"], S[st]["sig"], S[st][rt], "s")
            v = corri(st, W) | {"parm": parm, "stat": stat, "st": st, "rt": rt}
            var[nome] = v
            salva(v, f"giorni_{nome}.csv.gz")
            prove.registra(ID, nome, parm, SCALA[st], nd, v["m"], "calcolata", note="esito dei 5 punti nella riga esito_", seme=SEME, commit=cm)
            log(f"[{nome}] {time.time() - t0:.0f}s")
        except Exception as ex_:  # anche fallita si registra
            errori[nome] = repr(ex_)
            prove.registra(ID, nome, parm, SCALA[st], 0, {"errore": repr(ex_)}, "ERRORE", seme=SEME, commit=cm)
            log(f"ERRORE {nome}: {ex_!r}")

    # ------------------------------------------------ misure
    g0 = int(giorni[0])
    lun_s = (g0 + 7 * np.arange(nd // 7)).astype(np.int64)
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days

    def sh(x):
        return float(x.mean() / x.std(ddof=1) * math.sqrt(365))

    def tdiff(d):
        neff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        sd = d.std(ddof=1)
        return {"media_settimana": float(d.mean()), "t_efficaci": float(d.mean() / (sd / math.sqrt(neff))) if sd > 0 else 0.0, "settimane_efficaci": float(neff)}

    def confronto(c, rif):
        d = c["wk"] - rif["wk"]
        d22 = d[sett22]
        senza = np.sort(d22)[:-5]
        return {"2021_2024": tdiff(d), "2022_2024": tdiff(d22), "2022_2024_senza_5_migliori": tdiff(senza)}

    def misure(st, c):
        E, rg, W = c["s"]["E"], c["rg"], c["W"]
        per = S[st]["data"]
        righe_dev = (per >= g0) & (per <= giorni[-1])
        Wd = W[righe_dev]
        nl, nc = (Wd > 0).sum(axis=1), (Wd < 0).sum(axis=1)
        mx = np.abs(Wd).max(axis=1) * MM
        e22 = float(E[-1] / E[i21])
        m = c["m"]
        return {"finale": float(E[-1]), "composto_2021_2024": m["rendimento_composto"], "composto_2022_2024": e22 - 1,
                "annuo_2021_2024": float(E[-1] ** (365 / nd) - 1), "annuo_2022_2024": float(e22 ** (365 / m2224.sum()) - 1),
                "sharpe_2021_2024": m["sharpe_365"], "sharpe_2022_2024": sh(rg[m2224]), "discesa_orarie_2021_2024": m["discesa_con_chiusure_orarie"],
                "per_anno": m["per_anno_composto"], "anni_positivi": int(sum(x > 0 for x in m["per_anno_composto"].values())),
                "perdite_2022_2024": float(rg[m2224 & (rg < 0)].sum()), "giorni_perdita_2022_2024": int((rg[m2224] < 0).sum()),
                "giorni_sotto_4_5_2021_2024": int((rg < -0.045).sum()), "giorni_sotto_4_5_2022_2024": int((rg[m2224] < -0.045).sum()),
                "giorno_peggiore": m["giorno_peggiore"], "costo_annuo_punti": m["costo_annuo_punti"], "stop": m["stop_scatti"],
                "comprate_media": float(nl.mean()), "vendute_media": float(nc.mean()), "comprate_min": int(nl.min()), "vendute_min": int(nc.min()),
                "peso_massimo": float(mx.max()), "peso_massimo_medio": float(mx.mean())}

    rif = {f"{st}_{k}": misure(st, d[st]) for st in S for k, d in (("base", base), ("T1_s", ts))}
    ts_vs_base = {st: confronto(ts[st], base[st]) for st in S}

    # Bitcoin sopra / sotto la media dei 50 giorni (chiusure prima del giorno)
    Cb = pd.Series(np.asarray(pan["close"], float)[:, jb])
    m50 = Cb.rolling(50, min_periods=50).mean().to_numpy()
    sopra = Cb.to_numpy()[cx["idx"] - 1] > m50[cx["idx"] - 1]

    def per_bitcoin(c):
        out = {}
        for per, mk in (("2021_2024", np.ones(nd, bool)), ("2022_2024", m2224)):
            for nome, s_ in (("sopra", sopra), ("sotto", ~sopra)):
                x = c["rg"][mk & s_]
                out[f"{nome}_{per}"] = {"giorni": int(len(x)), "media_giorno": float(x.mean()), "somma": float(x.sum())}
        return out

    bitcoin = {f"{st}_{k}": per_bitcoin(d[st]) for st in S for k, d in (("base", base), ("T1_s", ts))}
    bitcoin |= {n: per_bitcoin(v) for n, v in var.items()}

    # ------------------------------------------------ esame: una chiamata con le 4 serie, tutte candidate
    nuove, cand = {}, {}
    for n, v in var.items():
        k = f"289 {v['st']} {v['rt']}"
        nuove[k] = pd.Series(v["wk"], index=lun_s)
        cand[k] = {**te.numeri_settimana(nuove[k]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))

    tab = {}
    for n, v in var.items():
        st = v["st"]
        r, b, t = misure(st, v), rif[f"{st}_base"], rif[f"{st}_T1_s"]
        iv = ex["candidate"][f"289 {st} {v['rt']}"]["in_vigore"]
        p = {"p1_comp_e_2_anni_su_3": bool(r["composto_2022_2024"] > b["composto_2022_2024"]
                                          and sum(r["per_anno"][a] > b["per_anno"][a] for a in (2022, 2023, 2024)) >= 2),
             "p2_sharpe": bool(r["sharpe_2022_2024"] >= b["sharpe_2022_2024"]),
             "p3_perdite": bool(r["perdite_2022_2024"] > b["perdite_2022_2024"]),
             "p4_discesa": bool(r["discesa_orarie_2021_2024"] >= b["discesa_orarie_2021_2024"] - 0.03),
             "p5_esame": bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in r["per_anno"].values()))}
        lb = math.log((1 + b["composto_2022_2024"]))
        v_rt = math.log(1 + r["composto_2022_2024"]) - lb
        v_ts = math.log(1 + t["composto_2022_2024"]) - lb
        quota = v_rt / v_ts if v_ts > 0 else None
        lettura = "non si legge" if quota is None else ("della moneta" if quota >= 0.70 else ("clima di mercato" if quota < 0.30 else "misto"))
        rows = S[st]["data"] >= g0
        tab[n] = {**r, **p, "esito": "promettente" if all(p.values()) else "non promettente", "vantaggio_log": v_rt, "vantaggio_log_T1_s": v_ts,
                  "quota_vantaggio": quota, "lettura": lettura, "contro_base": confronto(v, base[st]), "contro_T1_s": confronto(v, ts[st]),
                  "lati_spenti_dai_5_comprati": int(v["stat"]["spento5"][rows, 0].sum()), "lati_spenti_dai_5_venduti": int(v["stat"]["spento5"][rows, 1].sum()),
                  "cancello_0": cancello[n],
                  "esame": {k: iv.get(k) for k in ("esito", "probabilita", "t", "t_semplice", "settimane_efficaci")},
                  "esame_intero": ex["candidate"][f"289 {st} {v['rt']}"]}
        prove.registra(ID, f"esito_{n}", v["parm"], SCALA[st], nd, {k: x for k, x in tab[n].items() if k != "esame_intero"}, tab[n]["esito"],
                       note="riga di sintesi dei 5 punti, non variante (stessa impronta di " + n + ")", seme=SEME, commit=cm)
    iv_ = ex["in_vigore"]
    (RIS / "tabella_varianti.json").write_text(json.dumps({"riferimenti": rif, "T1_s_contro_base": ts_vs_base, "varianti": tab, "errori": errori, "bitcoin_50": bitcoin,
                                                          "cancello_0": cancello, "conto": {k: iv_[k] for k in ("serie", "famiglie", "in_v", "deviazione_v")}},
                                                         indent=1, default=conv))
    for n, r in list(rif.items()) + list(tab.items()):
        log(f"{n:8s} 2224 {r['composto_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} disc {r['discesa_orarie_2021_2024']:.3f} anni+ {r['anni_positivi']} "
            f"g45 {r['giorni_sotto_4_5_2021_2024']} lati {r['comprate_media']:.1f}/{r['vendute_media']:.1f} peso {r['peso_massimo']:.2f}"
            + (f" punti {''.join(str(int(r[k])) for k in ('p1_comp_e_2_anni_su_3', 'p2_sharpe', 'p3_perdite', 'p4_discesa', 'p5_esame'))} q {r['quota_vantaggio']} es {r['esame']['probabilita']:.3f}" if "esito" in r else ""))
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
