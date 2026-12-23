"""Prova 294 (DUECENTONOVANTAQUATTRESIMA.md, regole 6761540 chiuse in cab8594; verifica_duecentonovantaquattresima.md): la pressione di chi è
affollato, S = funding dei 7 giorni x D (interesse aperto di fine domenica / volume medio dei 7 giorni prima). Motore della 282 con lo stop
orario, F5 e F5 con la tendenza e il tetto al 50% per base; motori e caricatori importati, mai toccati.
Sviluppo: 3 gennaio 2022 - 29 dicembre 2024.   Uso (dalla radice):  python3 -m research.programma7.duecentonovantaquattresima
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as d257
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.programma7.centottantanovesima import quota_comune
from research.programma7.duecentocinquantasettesima import MM, commit, conv, metriche
from research.programma7.duecentonovantatreesima import costi_limite
from research.programma7.duecentosettantacinquesima import pesi_sm

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantaquattresima"
ID = "duecentonovantaquattresima"
SEME = 294
GIRI = 1000
SCALA = "settimanale con candele a 1 ora, stop orario"
PERIODO = "2022-01-03..2024-12-29"
BASE_DI = {"PA-A": "F5", "PA-B": "F5", "PA-C": "F5T50"}
g = lambda s: (dt.date.fromisoformat(s) - dt.date(1970, 1, 1)).days
data = lambda x: str(dt.date(1970, 1, 1) + dt.timedelta(int(x)))


def solo_cache(self, simb, giorno):
    fn = d282.MARK / f"{simb}-1m-{giorno}.npz"
    if fn.exists():
        z = np.load(fn)
        return float(z["o0"]), z["c"]
    if (d282.MARK / f"{simb}-1m-{giorno}.assente").exists():
        return None
    raise d282.Fermati(f"file mark non in cache: {simb} {giorno}")


def main() -> int:
    from research.programma6 import asticella as ast, ottava as ot, sesta as se, terza as te, undicesima as un, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = commit()
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    U, W5 = ps["U"], cx["W5"]
    sig = ot.sigma_30(pan, lun)
    tend = d278.tendenze278(pan, lun)["T1"]
    rows = np.flatnonzero((ps["lunedi"] >= g("2022-01-03")) & (ps["lunedi"] <= g("2024-12-23")))
    r0 = int(rows[0])
    i0 = r0 - int(np.flatnonzero(ps["lunedi"] >= se.INIZIO)[0])
    assert len(rows) == 156 and rows[-1] == len(ps["lunedi"]) - 1 and i0 == 52
    lun_s = ps["lunedi"][rows].astype(np.int64)
    giorni = (int(lun_s[0]) + np.arange(156 * 7)).astype(np.int64)
    assert giorni[-1] == 20086

    def reg(idv, parm, n, mis, esito, note=""):
        prove.registra(ID, idv, parm, SCALA, n, json.loads(json.dumps(mis, default=conv)), esito, note=note, seme=SEME, commit=cm)

    def tendenza_tetto(W):
        return d282.tetto(pesi_sm(W, sig, tend, "s")[0], 0.5)[0]

    # ------------------------------------------------ cancello di partenza (serie 2021-2024 salvate)
    WT = tendenza_tetto(W5)
    PF5, PT = d282.periodi(cx, W5), d282.periodi(cx, WT)
    controlli = {}

    def cfr(nome, E, path):
        d = pd.read_csv(path)
        c = d["capitale_fine_giorno"].to_numpy()
        x = {"differenza_finale": float(abs(E[-1] / c[-1] - 1)), "differenza_massima_giornaliera": float(np.abs(E / c - 1).max())}
        x["regge"] = bool(x["differenza_finale"] < 1e-3)
        controlli[nome] = x
        reg(f"controllo_{nome}", {"controllo": f"{nome} contro {path.name}", "soglia": 0.001}, len(E), x, "regge" if x["regge"] else "NON regge", "controllo, non variante")

    cfr("F5", d282.simula_m(PF5, "ora")["E"], d257.RIS / "base_F5.csv.gz")
    d282.Mark._scarica = solo_cache          # nel solo processo di questa prova: nessuno scarico, solo i file già in cache
    cfr("F5T50", d282.simula_m(PT, "minuto", d282.Mark())["E"], d282.RIS / "giorni_F5T_B.csv.gz")
    (RIS / "controlli.json").write_text(json.dumps(controlli, indent=1))
    print("cancello di partenza " + " ".join(f"{k} {v['regge']} ({v['differenza_finale']:.1e})" for k, v in controlli.items()))
    if not all(v["regge"] for v in controlli.values()):
        return 1

    # ------------------------------------------------ segnale
    V = np.asarray(pan["quote_volume"], float)
    oi = un.pannello_metrics(pan)["oi"]
    D = np.full(W5.shape, np.nan)
    for k in rows:
        m = lun[k]
        v = np.where(np.isfinite(V[m - 7:m]) & (V[m - 7:m] > 0), V[m - 7:m], np.nan)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            mv = np.nanmean(v, axis=0)
        D[k] = np.where((oi[m - 1] > 0) & (np.isfinite(v).sum(axis=0) >= 5), oi[m - 1] / mv, np.nan)
    S7 = se.funding_7(pan, lun)
    base = U & np.isfinite(sig) & (sig > 0)
    anno_w = pd.to_datetime(ps["lunedi"] * 86400, unit="s").year.to_numpy()
    copertura = {}
    for a in (2022, 2023, 2024):
        r = rows[anno_w[rows] == a]
        o = oi[lun[r] - 1]
        copertura[a] = {"monete_settimane": int(base[r].sum()), "con_D": int((base[r] & np.isfinite(D[r])).sum()),
                        "manca_domenica": int((base[r] & ~np.isfinite(o)).sum()), "zero_o_negativo": int((base[r] & (o <= 0)).sum()),
                        "zero_o_negativo_date": [(data(ps["lunedi"][k] - 1), ps["simboli"][j]) for k in r for j in np.flatnonzero(base[k] & (oi[lun[k] - 1] <= 0))],
                        "D_quantili_001_50_999_max": [float(x) for x in np.nanquantile(np.where(base[r], D[r], np.nan), [.001, .5, .999, 1])]}
    (RIS / "copertura.json").write_text(json.dumps(copertura, indent=1, default=conv))

    def punteggio(Dx, tipo):
        return S7 * (np.log1p(Dx) if tipo == "PA-B" else Dx)

    def lista(S):
        return vq.pesi_banda(np.where(np.isfinite(sig) & np.isfinite(S), -S, np.nan), U, sig)

    def pesi(Dx, tipo):
        W = lista(punteggio(Dx, tipo))
        return tendenza_tetto(W) if tipo == "PA-C" else W

    Wv = {n: pesi(D, n) for n in BASE_DI}

    # ------------------------------------------------ cancello 0
    canc = {}
    for n, W in Wv.items():
        S = punteggio(D, n)
        corr = []
        for k in rows:
            i = np.flatnonzero(base[k] & np.isfinite(S[k]))
            corr.append(pd.Series(S[k, i]).rank().corr(pd.Series(S7[k, i]).rank()))
        q = quota_comune(W, W5, rows)
        x = {"quota_stesso_lato_F5": q["stesso_lato"]["media"], "mediana": q["stesso_lato"]["mediana"], "massimo": q["stesso_lato"]["max"], "lunedi": q["lunedi"],
             "per_anno": {a: quota_comune(W, W5, rows[anno_w[rows] == a])["stesso_lato"]["media"] for a in (2022, 2023, 2024)},
             "corr_rango_S_funding": float(np.mean(corr)), "corr_min": float(np.min(corr)), "corr_max": float(np.max(corr)),
             "posizioni_medie": float((W[rows] != 0).sum(axis=1).mean())}
        if n == "PA-C":
            x["quota_stesso_lato_contro_la_sua_base"] = quota_comune(W, WT, rows)["stesso_lato"]["media"]
        x["ferma"] = bool(x["quota_stesso_lato_F5"] > 0.70 or x["corr_rango_S_funding"] > 0.9)
        canc[n] = x
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=conv))
    print("cancello 0 " + " | ".join(f"{n} {100 * c['quota_stesso_lato_F5']:.2f}% rango {c['corr_rango_S_funding']:.3f} {'FERMA' if c['ferma'] else 'passa'}" for n, c in canc.items()))
    parm = {n: {"variante": n, "punteggio": {"PA-A": "funding x D", "PA-B": "funding x log(1+D)", "PA-C": "funding x D, tendenza T1_s, tetto 50%"}[n],
                "base": BASE_DI[n], "banda": [0.2, 0.4], "m": MM, "stop": 0.35, "stop_controllo": "ora", "periodo": PERIODO} for n in BASE_DI}
    for n in BASE_DI:
        if canc[n]["ferma"]:
            reg(n, parm[n], 0, canc[n], "ferma al cancello 0", "nessun rendimento calcolato")
        else:
            reg(f"cancello0_{n}", parm[n], 156, canc[n], "passa", "cancello, non variante")
    vive = [n for n in BASE_DI if not canc[n]["ferma"]]
    if not vive:
        print(f"tutte ferme: la prova finisce qui ({time.time() - t0:.0f}s)")
        return 0

    # ------------------------------------------------ motore dal 3 gennaio 2022 con conto nuovo
    def dal2022(P):
        Q = {k: (v[i0:] if k in ("nz", "C", "Lo", "Hi", "w") else v) for k, v in P.items()}
        for k in ("day0", "lordo", "fund"):
            Q[k] = P[k][i0:]
        sp = np.array(P["sp_n"][i0:], float)
        sp[0] = P["apertura"](i0)                      # prima settimana: dal conto vuoto
        Q["sp_n"], Q["n"] = sp, 156
        Q["apertura"] = lambda k: P["apertura"](k + i0)
        return Q

    def corri(P):
        s = d282.simula_m(dal2022(P), "ora")
        m, rg, wk = metriche(s, giorni, None)
        vault.controlla_serie(pd.Series(rg, index=giorni), "giorni")
        return {"s": s, "m": m, "rg": rg, "wk": wk}

    basi = {"F5": corri(PF5)}
    if "PA-C" in vive:
        basi["F5T50"] = corri(PT)
    var = {n: corri(d282.periodi(cx, Wv[n])) for n in vive}

    def salva(c, nome):
        pd.DataFrame({"giorno": giorni, "rendimento": c["rg"], "capitale_fine_giorno": c["s"]["E"]}).to_csv(RIS / nome, index=False)

    def misure(c):
        m, rg, wk = c["m"], c["rg"], c["wk"]
        lr = np.log1p(wk)
        top = np.argsort(wk)[::-1][:5]
        return {"composto": m["rendimento_composto"], "annuo_composto": float((1 + m["rendimento_composto"]) ** (365 / len(rg)) - 1), "sharpe_365": m["sharpe_365"],
                "discesa_orarie": m["discesa_con_chiusure_orarie"], "discesa_fine_giorno": m["discesa_fine_giorno"], "per_anno": m["per_anno_composto"],
                "giorni": len(rg), "giorni_fermi": m["giorni_fermi"], "costo_annuo_punti": m["costo_annuo_punti"], "costo_medio_giorno_punti": m["costo_medio_giorno_punti"],
                "stop": [(data(e["giorno"]), e["ora"]) for e in c["s"]["eventi"]], "giorno_peggiore": m["giorno_peggiore"],
                "settimane_migliori": [(data(lun_s[i]), float(wk[i])) for i in top], "quota_log_5_migliori": float(lr[top].sum() / lr.sum()),
                "composto_senza_5_migliori": float(np.prod(1 + np.delete(wk, top)) - 1), "peso_massimo_lunedi": float(c["s"]["peso_lun"].max())}

    rif = {k: misure(v) for k, v in basi.items()}
    for k, v in basi.items():
        salva(v, f"base_{k}.csv.gz")
        reg(f"base_{k}", {"strategia": k, "m": MM, "stop": 0.35, "periodo": PERIODO}, len(giorni), rif[k], "riferimento", "riferimento, non variante")

    # ------------------------------------------------ controllo del caso
    R0 = np.nan_to_num(ps["R"])
    netto = costi_limite(cx)
    composto = lambda x: float(np.prod(1 + x[rows]) - 1)
    caso = {}
    for n in vive:
        def due(W):
            X = W * MM
            return composto((X * R0).sum(axis=1) - (X * ps["F"]).sum(axis=1)), composto(netto(X)[0])

        vera, vera_sp = due(Wv[n])
        rng = np.random.default_rng(SEME)
        validi = [np.flatnonzero(base[k] & np.isfinite(D[k])) for k in rows]
        tutti = np.empty((GIRI, 2))
        for i in range(GIRI):
            D2 = D.copy()
            for k, idx in zip(rows, validi):
                D2[k, idx] = D[k, rng.permutation(idx)]
            tutti[i] = due(pesi(D2, n))
        caso[n] = {"giri": GIRI, "vera_senza_spese_e_stop": vera, "p95": float(np.percentile(tutti[:, 0], 95)), "mediana": float(np.median(tutti[:, 0])),
                   "percentile_della_vera": float(100 * (tutti[:, 0] < vera).mean()), "passa": bool(vera > np.percentile(tutti[:, 0], 95)),
                   "con_spese": {"vera": vera_sp, "p95": float(np.percentile(tutti[:, 1], 95)), "mediana": float(np.median(tutti[:, 1])),
                                 "percentile_della_vera": float(100 * (tutti[:, 1] < vera_sp).mean())}}
        pd.DataFrame(tutti, columns=["senza_spese_e_stop", "con_spese_senza_stop"]).to_csv(RIS / f"caso_{n}.csv.gz", index_label="giro")
        reg(f"caso_{n}", parm[n] | {"giri": GIRI, "seme": SEME}, 156, caso[n], "controllo", "controllo del caso, non variante")

    # ------------------------------------------------ esame
    nuove, cand = {}, {}
    for n, v in var.items():
        salva(v, f"giorni_{n}.csv.gz")
        k = f"294 {n}"
        nuove[k] = pd.Series(v["wk"], index=lun_s)
        cand[k] = {**te.numeri_settimana(nuove[k]), "annuo": float(v["m"]["rendimento_composto"]), "per_anno": v["m"]["per_anno_composto"]}
    ex = ast.esame(nuove, cand)
    (RIS / "esame.json").write_text(json.dumps({k: x for k, x in ex.items() if k != "gruppi"}, indent=1, default=conv))

    # ------------------------------------------------ compagne
    def numeri_w(x):
        x = np.asarray(x, float)
        nw = te.numeri_settimana(pd.Series(x, index=lun_s))
        a = anno_w[rows]
        return {"composto": float(np.prod(1 + x) - 1), "sharpe_52": nw["sharpe"], "discesa_settimanale": nw["discesa_max"],
                "per_anno": {int(y): float(np.prod(1 + x[a == y]) - 1) for y in (2022, 2023, 2024)}}

    f5 = basi["F5"]["wk"]
    btc = R0[rows, list(pan["simboli"]).index("BTCUSDT")]
    wq = 0.2 * (1 + btc) / (0.8 * (1 + f5) + 0.2 * (1 + btc))
    spost = np.abs(wq - 0.2)
    spost[-1] = 0.0
    f5btc = 0.8 * f5 + 0.2 * btc - 0.0005 * spost
    compagne = {"F5_da_sola": numeri_w(f5), "F5_80_BTC_20": numeri_w(f5btc)} | {f"meta_F5_meta_{n}": numeri_w(0.5 * f5 + 0.5 * v["wk"]) for n, v in var.items()}

    tab = {}
    for n, v in var.items():
        r, b = misure(v), rif[BASE_DI[n]]
        iv = ex["candidate"][f"294 {n}"]["in_vigore"]
        su = sum(r["per_anno"][a] > b["per_anno"][a] for a in (2022, 2023, 2024))
        p = {"p1_composto_piu_alto": bool(r["composto"] > b["composto"]), "p2_almeno_2_anni_su_3": bool(su >= 2),
             "p3_sharpe_non_piu_basso": bool(r["sharpe_365"] >= b["sharpe_365"]), "p4_discesa_entro_3_punti": bool(r["discesa_orarie"] >= b["discesa_orarie"] - 0.03),
             "p5_sopra_il_caso_al_95": caso[n]["passa"], "p6_esame_in_vigore": bool(iv["esito"] == "PROMETTENTE")}
        esito = "promettente" if all(p.values()) else "non promettente"
        d = v["wk"] - basi[BASE_DI[n]]["wk"]
        neff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
        tab[n] = {**r, "punti": p, "esito": esito, "base": BASE_DI[n], "anni_sopra_la_base": int(su), "esame": iv,
                  "correlazione_settimanale_con_la_base": float(np.corrcoef(v["wk"], basi[BASE_DI[n]]["wk"])[0, 1]),
                  "differenza_dalla_base": {"media_settimana": float(d.mean()), "t_efficaci": float(d.mean() / (d.std(ddof=1) / np.sqrt(neff)))}}
        reg(n, parm[n], len(giorni), tab[n] | {"compagna": compagne[f"meta_F5_meta_{n}"]}, esito)
    iv_ = ex["in_vigore"]
    conto = {k: iv_[k] for k in ("serie", "famiglie", "in_v", "deviazione_v")}
    (RIS / "tabella_varianti.json").write_text(json.dumps({"riferimenti": rif, "varianti": tab, "caso": caso, "compagne": compagne, "conto": conto}, indent=1, default=conv))
    for n, r in list(rif.items()) + list(tab.items()):
        print(f"{n:6s} comp {r['composto']:+.3f} sh {r['sharpe_365']:.2f} disc {r['discesa_orarie']:.3f} anni " + " ".join(f"{x:+.3f}" for x in r["per_anno"].values())
              + (f" punti {''.join(str(int(x)) for x in r['punti'].values())} {r['esito']} caso {caso[n]['percentile_della_vera']:.1f} prob {r['esame']['probabilita']:.3f} t {r['esame']['t']:.2f}" if "punti" in r else ""))
    for n, c in compagne.items():
        print(f"{n} comp {c['composto']:+.3f} sh {c['sharpe_52']:.2f} disc {c['discesa_settimanale']:.3f}")
    print(f"fine {time.time() - t0:.0f}s conto {conto}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
