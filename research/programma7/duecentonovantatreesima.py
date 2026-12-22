"""Prova 293 (DUECENTONOVANTATREESIMA.md, regole 7b7489a con «Chiuso prima del calcolo»): inclinare i due lati di F5 (300%, stop del conto
vero) con il clima del mercato, senza cambiare le monete. Motore e misure importati dalle prove 257/275/278/289, che non si toccano.
Sviluppo: 4 gennaio 2021 - 29 dicembre 2024.   Uso (dalla radice):  python3 -m research.programma7.duecentonovantatreesima
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7.duecentosettantacinquesima import MM, commit, conv, metriche, pesi_sm, simula
from research.programma7.duecentosettantottesima import tendenze278
from research.programma7.duecentottantanovesima import rapporti_relativi

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantatreesima"
ID = "duecentonovantatreesima"
SEME = 0
SCALA = "settimanale con candele a 1 ora"
VARIANTI = ("IL-A", "IL-B", "IL-C")
PERIODO = "2021-01-04..2024-12-29"


def segnali(pan, ps, W5, Wts):
    """La quota comprata q di ogni riga (lunedi'), solo righe del pannello prima del lunedi'."""
    C = np.asarray(pan["close"], float)
    lun = ps["lunedi"] - pan["t0"]
    U = ps["U"]
    n = len(lun)
    m20 = pd.DataFrame(C).rolling(20, min_periods=20).mean().to_numpy()
    a = np.full(n, np.nan)
    for k, m in enumerate(lun):
        u = np.flatnonzero(U[k])
        ok = u[np.isfinite(C[m - 1, u]) & np.isfinite(m20[m - 1, u])]
        if len(ok):
            a[k] = (C[m - 1, ok] > m20[m - 1, ok]).mean()
    qa = np.where(np.isfinite(a), np.clip(a, 0.25, 0.75), 0.5)
    _, indice, _ = rapporti_relativi(pan, ps)
    prima = int(lun[np.flatnonzero(U.sum(axis=1) > 0)[0]])
    mi = pd.Series(indice).rolling(20, min_periods=20).mean().to_numpy()
    cal = (lun - 20) >= prima - 1
    qb = np.where(cal, np.where(indice[lun - 1] > mi[lun - 1], 2 / 3, 1 / 3), 0.5)
    nC, nV = (Wts > 0).sum(axis=1), (Wts < 0).sum(axis=1)
    qc = np.where((nC > 0) & (nV > 0), np.clip(nC / np.maximum(nC + nV, 1), 0.25, 0.75), 0.5)
    return {"IL-A": qa, "IL-B": qb, "IL-C": qc}


def inclina(W, q):
    q = np.broadcast_to(np.asarray(q, float), (len(W),))[:, None]
    return np.where(W > 0, W * (2 * q), W * (2 * (1 - q)))


def costi_limite(cx):
    """Costo per unita' di ogni (settimana, moneta, verso), identico a cs.spese_a_limite (calcolato una volta, a richiesta)."""
    from research.programma6 import cinquantaseiesima as cs, cinquantunesima as cu
    ps, simboli, costo, ore = cx["ps"], cx["simboli"], cx["costo"], cx["ore"]
    R, F, lun = ps["R"], ps["F"], ps["lunedi"]
    R0 = np.nan_to_num(R)
    memo = {}

    def c(w, j, compra):
        k = (w, j, compra)
        if k not in memo:
            b, ora = ore(simboli[j]), int(lun[w]) * 24
            if b.empty or ora not in b.index or ora + 1 not in b.index or not np.isfinite(b.loc[[ora, ora + 1]].to_numpy()).all():
                memo[k] = float(costo[j])
            else:
                memo[k] = float(cs.costo_limite(b.loc[ora, "open"], b.loc[ora, "high"], b.loc[ora, "low"], b.loc[ora + 1, "open"], compra, costo[j])[0])
        return memo[k]

    def netto(W):
        """W = pesi gia' con la leva (tutte le righe). Netto settimanale senza stop, e le spese."""
        D = cu.variazioni(W, R)
        spese = np.zeros(len(W))
        for w, j in zip(*np.nonzero(np.abs(D) > 1e-9)):
            spese[w] += abs(D[w, j]) * c(int(w), int(j), bool(D[w, j] > 0))
        return (W * R0).sum(axis=1) - spese - (W * F).sum(axis=1), spese

    return netto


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
    W5 = cx["W5"]
    Wts, stat_ts = pesi_sm(W5, sig_s, tendenze278(pan, lun)["T1"], "s")
    BASI = {"F5": W5, "F5T": Wts}
    BASE_DI = {"IL-A": "F5", "IL-B": "F5", "IL-C": "F5T"}

    def reg(idv, parm, n, mis, esito, note=""):
        prove.registra(ID, idv, parm, SCALA, n, json.loads(json.dumps(mis, default=conv)), esito, note=note, seme=SEME, commit=cm)

    def periodi(W):
        return d257.periodi_F5({**cx, "ctx5": {**cx["ctx5"], "W5": W}})

    def corri(W, P=None):
        P = P or periodi(W)
        s = simula(P, None, True, "giusto")
        m, rg, wk = metriche(s, giorni, None)
        vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
        return {"s": s, "m": m, "rg": rg, "wk": wk, "W": W, "P": P}

    def salva(c, nome):
        pd.DataFrame({"giorno": giorni, "rendimento": c["rg"], "capitale_fine_giorno": c["s"]["E"]}).to_csv(RIS / nome, index=False)

    # ------------------------------------------------ basi e cancello di partenza
    base, controlli = {}, {}
    RIF = {"F5": QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz",
           "F5T": QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz"}
    for st, W in BASI.items():
        base[st] = corri(W)
        d = pd.read_csv(RIF[st])
        assert (d["giorno"].to_numpy() == giorni).all()
        cf = d["capitale_fine_giorno"].to_numpy()
        E = base[st]["s"]["E"]
        x = {"differenza_finale": float(abs(E[-1] / cf[-1] - 1)), "differenza_massima_giornaliera": float(np.abs(E / cf - 1).max())}
        x["regge"] = bool(x["differenza_finale"] < 1e-3)
        controlli[st] = x
        reg(f"controllo_{st}", {"controllo": f"{st} contro {RIF[st].name}", "soglia": 0.001}, nd, x, "regge" if x["regge"] else "NON regge", "controllo, non variante")
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1))
    log("[cancello di partenza] " + " ".join(f"{k} {v['regge']} ({v['differenza_finale']:.1e})" for k, v in controlli.items()))
    if not all(v["regge"] for v in controlli.values()):
        log("IL CANCELLO DI PARTENZA NON PASSA: mi fermo")
        return 1
    for st, b in base.items():
        salva(b, f"base_{st}.csv.gz")
        reg(f"base_{st}", {"strategia": st, "m": MM, "stop": 0.35, "periodo": PERIODO}, nd, b["m"], "riferimento", "riferimento, non variante")

    q = segnali(pan, ps, W5, Wts)
    anno_w = pd.to_datetime(ps["lunedi"] * 86400, unit="s").year.to_numpy()
    m22w = (ps["lunedi"] >= se.INIZIO) & (anno_w >= 2022)      # righe (lunedi') del 2022-2024
    assert m22w.sum() == 156
    pd.DataFrame({"lunedi": ps["lunedi"][r0:], **{n: q[n][r0:] for n in VARIANTI}}).to_csv(RIS / "quote_q.csv.gz", index=False)
    netto = costi_limite(cx)

    # ------------------------------------------------ le 3 varianti, l'inclinazione ferma, le settimane spostate
    var, ferme, spost = {}, {}, {}
    idx22 = np.flatnonzero(m22w)
    for n in VARIANTI:
        st = BASE_DI[n]
        parm = {"variante": n, "base": st, "finestra": 20, "limiti": [0.25, 0.75] if n != "IL-B" else [1 / 3, 2 / 3], "m": MM, "stop": 0.35, "periodo": PERIODO}
        try:
            W = inclina(BASI[st], q[n])
            assert np.allclose(np.abs(W).sum(axis=1)[r0:], 2.0)     # due lati pieni: 2,0 x 1,5 = 300%
            v = corri(W) | {"parm": parm, "st": st}
            var[n] = v
            salva(v, f"giorni_{n}.csv.gz")
            reg(n, parm, nd, v["m"], "calcolata", "esito dei 6 punti nella riga esito_")
            qm = float(q[n][m22w].mean())
            f = corri(inclina(BASI[st], qm))
            ferme[n] = f | {"q": qm}
            salva(f, f"ferma_{n}.csv.gz")
            reg(f"ferma_{n}", parm | {"q_fisso": qm}, nd, f["m"], "controllo", "controllo (inclinazione ferma), non variante")
            vera, spese = netto(W * MM)
            assert np.abs(spese[r0:] - v["P"]["sp_n"]).max() < 1e-12, "spese diverse dal motore"
            vera_c = float(np.prod(1 + vera[m22w]) - 1)
            tutti = []
            for s_ in range(4, 156 - 4 + 1):
                q2 = q[n].copy()
                q2[idx22] = np.roll(q[n][idx22], s_)
                x, _ = netto(inclina(BASI[st], q2) * MM)
                tutti.append(float(np.prod(1 + x[m22w]) - 1))
            tutti = np.array(tutti)
            spost[n] = {"vera_senza_stop": vera_c, "spostamenti": len(tutti), "percentile_della_vera": float(100 * (tutti < vera_c).mean()),
                        "p90": float(np.percentile(tutti, 90)), "mediana": float(np.median(tutti)), "minimo": float(tutti.min()), "massimo": float(tutti.max()),
                        "sopra_p90": bool(vera_c > np.percentile(tutti, 90))}
            pd.DataFrame({"spostamento": np.arange(4, 153), "composto_2022_2024_senza_stop": tutti}).to_csv(RIS / f"spostate_{n}.csv.gz", index=False)
            reg(f"spostate_{n}", parm | {"spostamenti": "4..152 sulle 156 settimane 2022-2024"}, 156, spost[n], "controllo", "controllo (settimane spostate), non variante")
            log(f"[{n}] {time.time() - t0:.0f}s")
        except Exception as e:  # anche fallita si registra
            reg(n, parm, 0, {"errore": repr(e)}, "ERRORE")
            log(f"ERRORE {n}: {e!r}")
    if len(var) != 3 or len(spost) != 3:
        return 1

    # ------------------------------------------------ misure
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    i21 = int(np.flatnonzero(anno == 2021)[-1])
    m2224 = anno >= 2022
    lun_s = (int(giorni[0]) + 7 * np.arange(nd // 7)).astype(np.int64)
    assert np.array_equal(lun_s, ps["lunedi"][r0:])
    sett22 = lun_s >= (dt.date(2022, 1, 3) - dt.date(1970, 1, 1)).days
    assert sett22.sum() == 156
    btc = np.asarray(ps["R"])[r0:, list(pan["simboli"]).index("BTCUSDT")]
    sh = lambda x: float(x.mean() / x.std(ddof=1) * np.sqrt(365))

    def misure(c):
        E, rg, m = c["s"]["E"], c["rg"], c["m"]
        W = np.abs(c["W"][r0:]) * MM
        wk = c["wk"]
        e22 = float(E[-1] / E[i21])
        out = {"composto_2021_2024": m["rendimento_composto"], "composto_2022_2024": e22 - 1, "annuo_2021_2024": float(E[-1] ** (365 / nd) - 1),
               "annuo_2022_2024": float(e22 ** (365 / m2224.sum()) - 1), "sharpe_2021_2024": m["sharpe_365"], "sharpe_2022_2024": sh(rg[m2224]),
               "discesa_orarie_2021_2024": m["discesa_con_chiusure_orarie"], "per_anno": m["per_anno_composto"],
               "perdite_2022_2024": float(rg[m2224 & (rg < 0)].sum()), "giorni_sotto_4_5_2021_2024": int((rg < -0.045).sum()),
               "giorni_sotto_4_5_2022_2024": int((rg[m2224] < -0.045).sum()), "giorno_peggiore": m["giorno_peggiore"],
               "giorni": nd, "giorni_fermi": m["giorni_fermi"], "costo_annuo_punti": m["costo_annuo_punti"], "stop": m["stop_scatti"],
               "stop_date": [str(dt.date(1970, 1, 1) + dt.timedelta(int(e["giorno"]))) for e in c["s"]["eventi"]],
               "peso_massimo": float(W.max()), "settimane_con_peso_oltre_90": int((W.max(axis=1) > 0.9 + 1e-9).sum()),
               "comprate_media": float((c["W"][r0:] > 0).sum(axis=1).mean()), "vendute_media": float((c["W"][r0:] < 0).sum(axis=1).mean())}
        for per, mk in (("2021_2024", np.ones(208, bool)), ("2022_2024", sett22)):
            for nome, s_ in (("btc_oltre_piu5", btc > 0.05), ("btc_sotto_meno5", btc < -0.05)):
                x = wk[mk & s_]
                out[f"{nome}_{per}"] = {"settimane": int(len(x)), "media_settimana": float(x.mean()), "composto": float(np.prod(1 + x) - 1)}
            out[f"senza_5_migliori_{per}"] = float(np.prod(1 + np.sort(wk[mk])[:-5]) - 1)
        return out

    def tdiff(d):
        neff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        return {"media_settimana": float(d.mean()), "t_efficaci": float(d.mean() / (d.std(ddof=1) / np.sqrt(neff))), "settimane_efficaci": float(neff)}

    rif = {f"base_{k}": misure(v) for k, v in base.items()}

    # ------------------------------------------------ esame: una chiamata con le 3 serie, tutte candidate
    nuove, cand = {}, {}
    for n, v in var.items():
        k = f"293 {n}"
        nuove[k] = pd.Series(v["wk"], index=lun_s)
        cand[k] = {**te.numeri_settimana(nuove[k]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))

    tab = {}
    for n, v in var.items():
        st = v["st"]
        r, b, f = misure(v), rif[f"base_{st}"], misure(ferme[n])
        iv = ex["candidate"][f"293 {n}"]["in_vigore"]
        anni_su = sum(r["per_anno"][a] > b["per_anno"][a] for a in (2022, 2023, 2024))
        p = {"p1_composto_e_2_anni_su_3": bool(r["composto_2022_2024"] > b["composto_2022_2024"] and anni_su >= 2),
             "p2_sharpe": bool(r["sharpe_2022_2024"] >= b["sharpe_2022_2024"]),
             "p3_perdite": bool(r["perdite_2022_2024"] > b["perdite_2022_2024"]),
             "p4_discesa": bool(r["discesa_orarie_2021_2024"] >= b["discesa_orarie_2021_2024"] - 0.03),
             "p5_esame": bool(iv["esito"] == "PROMETTENTE" and all(x > 0 for x in r["per_anno"].values())),
             "p6_spostate_e_ferma": bool(spost[n]["sopra_p90"] and r["composto_2022_2024"] > f["composto_2022_2024"])}
        ne = np.abs(2 * q[n] - 1) * 300
        d = v["wk"] - base[st]["wk"]
        f5 = base["F5"]["wk"]
        cancello = {"netta_media_2021_2024": float(ne[r0:].mean()), "netta_media_2022_2024": float(ne[m22w].mean()), "passa": bool(ne[r0:].mean() >= 30),
                    "corr_differenza_F5_2022_2024": float(np.corrcoef(d[sett22], f5[sett22])[0, 1]), "corr_differenza_F5_2021_2024": float(np.corrcoef(d, f5)[0, 1]),
                    "corr_rango_q_F5_2022_2024": float(pd.Series(2 * q[n][r0:][sett22] - 1).rank().corr(pd.Series(f5[sett22]).rank())),
                    "corr_rango_q_F5_2021_2024": float(pd.Series(2 * q[n][r0:] - 1).rank().corr(pd.Series(f5).rank()))}
        esito = "promettente" if (all(p.values()) and cancello["passa"]) else "non promettente"
        tab[n] = {**r, **p, "esito": esito, "base": st, "anni_sopra_la_base_su_3": int(anni_su), "cancello_0": cancello, "q_media_2022_2024": ferme[n]["q"],
                  "q_media_2021_2024": float(q[n][r0:].mean()), "ferma": f, "spostate": spost[n],
                  "contro_base": {"2021_2024": tdiff(d), "2022_2024": tdiff(d[sett22])},
                  "esame": {k: iv.get(k) for k in ("esito", "probabilita", "t", "t_semplice", "settimane_efficaci")},
                  "esame_intero": ex["candidate"][f"293 {n}"]}
        reg(f"esito_{n}", v["parm"], nd, {k: x for k, x in tab[n].items() if k not in ("esame_intero", "ferma")}, esito,
            "riga di sintesi dei 6 punti, non variante (stessa impronta di " + n + ")")
    iv_ = ex["in_vigore"]
    conto = {k: iv_[k] for k in ("serie", "famiglie", "in_v", "deviazione_v")}
    (RIS / "tabella_varianti.json").write_text(json.dumps({"riferimenti": rif, "varianti": tab, "conto": conto}, indent=1, default=conv))
    for n, r in list(rif.items()) + list(tab.items()):
        log(f"{n:8s} 2124 {r['composto_2021_2024']:+.2f} 2224 {r['composto_2022_2024']:+.2f} sh {r['sharpe_2022_2024']:.2f} disc {r['discesa_orarie_2021_2024']:.3f} "
            f"g45 {r['giorni_sotto_4_5_2021_2024']} peso {r['peso_massimo']:.2f}"
            + (f" punti {''.join(str(int(r[k])) for k in r if k[:2] in ('p1','p2','p3','p4','p5','p6'))} es {r['esame']['probabilita']:.3f} ferma {r['ferma']['composto_2022_2024']:+.2f} pct {r['spostate']['percentile_della_vera']:.0f}" if "esito" in r else ""))
    log(f"conto {conto} FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
