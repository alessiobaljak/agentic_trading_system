"""Prova 248 (DUECENTOQUARANTOTTESIMA.md, regole dfc094e): SW, la stagionalita' a ritardi periodici di ogni moneta, a settimana come F5.
A = media di R_j ai ritardi 4,8,...,24 settimane (long l'alto, short il basso); B = media dei ritardi fuori stagione (short l'alto, long il basso).
Solo periodo di sviluppo (research/VAULT.md): dati con research/src/vault.py, nessuna serie oltre il 31 dicembre 2024.
Uso (dalla radice del repo): python3 -m research.programma7.duecentoquarantottesima cancello | prova
Scrive in research/programma7/risultati_duecentoquarantottesima/ e in research/trials/duecentoquarantottesima.csv.
"""
from __future__ import annotations

import json
import math
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centonovantaseiesima as c196
from research.programma7.centottantanovesima import commit, conv, composto_senza, pesi, pesi_g1, quota_comune

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantottesima"
ID, SEME = "duecentoquarantottesima", 248
PRIMO_LUNEDI = 18806            # 2021-06-28
GIRI = 200
MIN_UNIVERSO = 40
RIT_A = [4, 8, 12, 16, 20, 24]
RIT_B = [j for j in range(2, 24) if j not in RIT_A]       # 2,3,5,6,7,9,...,23 (17 ritardi)
MIN_A, MIN_B = 5, 14
SCALA = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"


def contesto():
    ctx = c196.contesto()
    ps = ctx["ps"]
    from research.src import vault
    righe = np.flatnonzero((ps["lunedi"] >= PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    assert int(ps["lunedi"][righe[0]]) == PRIMO_LUNEDI
    ctx["righe"] = righe
    return ctx


def segnali(ctx):
    """(A, B, T24, S4): matrici [lunedi' x monete]. R_j = ln(close[dom - 7(j-1)] / close[dom - 7j]); dom = domenica prima del lunedi'."""
    pan, ps = ctx["pan"], ctx["ps"]
    C = pan["close"]
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), C.shape[1]
    A, B, T24, S4 = (np.full((nl, S), np.nan) for _ in range(4))
    for k in ctx["righe"]:
        dom = int(ps["lunedi"][k]) - 1 - t0
        R = np.full((25, S), np.nan)
        with np.errstate(all="ignore"):
            for j in range(1, 25):
                a, b = C[dom - 7 * (j - 1)], C[dom - 7 * j]
                v = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
                R[j] = np.where(v, np.log(np.where(v, a, 1) / np.where(v, b, 1)), np.nan)
            ra, rb = R[RIT_A], R[RIT_B]
            A[k] = np.where(np.isfinite(ra).sum(0) >= MIN_A, np.nanmean(ra, 0), np.nan)
            B[k] = np.where(np.isfinite(rb).sum(0) >= MIN_B, np.nanmean(rb, 0), np.nan)
            a, b = C[dom], C[dom - 168]
            v = np.isfinite(a) & np.isfinite(b) & (a > 0) & (b > 0)
            T24[k] = np.where(v, np.log(np.where(v, a, 1) / np.where(v, b, 1)), np.nan)
            r4 = R[1:5]
            S4[k] = np.where(np.isfinite(r4).all(0), r4.sum(0), np.nan)
    return A, B, T24, S4


def maschera_universo(ctx, X):
    """Segnale nullo (NaN) dove la moneta e' fuori dall'universo o il lunedi' ha meno di 40 monete con il segnale."""
    U = ctx["ps"]["U"]
    Y = np.where(U & np.isfinite(X), X, np.nan)
    for k in ctx["righe"]:
        if np.isfinite(Y[k]).sum() < MIN_UNIVERSO:
            Y[k] = np.nan
    return Y


def rango_medio(ctx, X, Y):
    c = []
    for k in ctx["righe"]:
        m = np.isfinite(X[k]) & np.isfinite(Y[k]) & ctx["ps"]["U"][k]
        if m.sum() >= 10:
            c.append(pd.Series(X[k][m]).corr(pd.Series(Y[k][m]), method="spearman"))
    return float(np.nanmean(c)), int(len(c))


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    A0, B0, T24, S4 = segnali(ctx)
    U = ps["U"]
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe))}
    nU = U[righe].sum(1)
    out["universo"] = {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}
    segn = {"A": A0, "B": B0}
    for nome, X in segn.items():
        n = (np.isfinite(X[righe]) & U[righe]).sum(1)
        out[f"monete_con_segnale_{nome}"] = {"min": int(n.min()), "mediana": float(np.median(n)), "max": int(n.max()), "lunedi_sotto_40": int((n < MIN_UNIVERSO).sum()),
                                             "elenco_n_sotto_40": [int(x) for x in n[n < MIN_UNIVERSO]]}
    A, B = maschera_universo(ctx, A0), maschera_universo(ctx, B0)
    S7 = se.funding_7(pan, ps["lunedi"] - pan["t0"])
    W5, WA, WB = pesi(ctx, -S7), pesi(ctx, A), pesi(ctx, -B)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    out["monete_in_lista"] = {n: float(np.median([(W[k] != 0).sum() for k in righe])) for n, W in (("A", WA), ("B", WB), ("F5", W5), ("G1", WG))}
    qc = {f"{x}_con_{y}": quota_comune(Wx, Wy, righe) for x, Wx in (("A", WA), ("B", WB)) for y, Wy in (("F5", W5), ("G1", WG))}
    out["quota_in_comune"] = qc
    rr = {}
    for nome, X, pun in (("A", A, A), ("B", B, -B)):
        r, n = rango_medio(ctx, X, S7)
        al, _ = rango_medio(ctx, pun, -S7)
        rr[nome] = {"rango_segnale_con_funding7": r, "rango_allineamento_con_F5(punteggio vs -funding7)": al, "lunedi_contati": n}
    out["rango_con_F5"] = rr
    mom = {}
    for nome, X in (("A", A), ("B", B)):
        r24, _ = rango_medio(ctx, X, T24)
        r4, _ = rango_medio(ctx, X, S4)
        mom[nome] = {"rango_con_totale_24_settimane": r24, "rango_con_somma_R1_R4": r4}
    out["rango_con_momento"] = mom
    out["A_dentro_il_totale"] = {"ritardi_di_A_su_24": 6 / 24, "ritardi_di_B_su_24": len(RIT_B) / 24}
    ferma = {}
    for nome in ("A", "B"):
        m_ = []
        if qc[f"{nome}_con_F5"]["stesso_lato"]["media"] > 0.40 or qc[f"{nome}_con_G1"]["stesso_lato"]["media"] > 0.40:
            m_.append("quota sullo stesso lato sopra 40%")
        if abs(rr[nome]["rango_segnale_con_funding7"]) > 0.5:
            m_.append("rango con F5 sopra 0,5")
        if abs(mom[nome]["rango_con_totale_24_settimane"]) > 0.8:
            m_.append("rango con il totale a 24 settimane sopra 0,8")
        ferma[nome] = m_
    out["si_ferma"] = ferma
    out["contrario_di_F5"] = {n: bool(rr[n]["rango_allineamento_con_F5(punteggio vs -funding7)"] < -0.3) for n in rr}
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; universo {out['universo']}")
    for n in ("A", "B"):
        print(f"[cancello] {n}: monete con segnale {out['monete_con_segnale_' + n]['min']}/{out['monete_con_segnale_' + n]['mediana']}/{out['monete_con_segnale_' + n]['max']} sotto40 {out['monete_con_segnale_' + n]['lunedi_sotto_40']}"
              f" | stesso lato F5 {100 * qc[n + '_con_F5']['stesso_lato']['media']:.0f}% G1 {100 * qc[n + '_con_G1']['stesso_lato']['media']:.0f}%"
              f" | rango F5 {rr[n]['rango_segnale_con_funding7']:+.3f} (allineamento {rr[n]['rango_allineamento_con_F5(punteggio vs -funding7)']:+.3f})"
              f" | rango 24sett {mom[n]['rango_con_totale_24_settimane']:+.3f} R1-4 {mom[n]['rango_con_somma_R1_R4']:+.3f} | ferma: {ferma[n]}")
    return out


def serie_stat(x: np.ndarray) -> dict:
    sd = x.std(ddof=1)
    eq = np.cumprod(1 + x)
    anni_tot = len(x) * 7 / 365.25
    return {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
            "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "discesa_max_fine_settimana": float((eq / np.maximum.accumulate(eq) - 1).min())}


def sharpe(x) -> float:
    x = np.asarray(x, float)
    sd = x.std(ddof=1)
    return float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0


def conto_variante(ctx, punteggio, ore):
    from research.programma6 import cinquantaseiesima as cs, terza as te
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    W = pesi(ctx, punteggio)[righe[0]:righe[-1] + 1]
    R, F = ps["R"][righe[0]:righe[-1] + 1], ps["F"][righe[0]:righe[-1] + 1]
    c = te.conto(W, R, F, ctx["costo"])
    c.index = lg
    sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, lg, ps["simboli"], ctx["costo"], ore_di=ore)
    c["spese_mercato"] = c["spese"]
    c["spese"] = sp
    c["netto"] = c["lordo"] - c["spese"] - c["funding"]
    return c, (n_tot, n_lim, n_senza)


def prova() -> int:
    from research.programma6 import asticella as ast, seconda as sc, terza as te
    from research.programma7.duecentocinquesima import quota
    from research.programma7.duecentoventiquattresima import riferimento_g1
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello.json").read_text())
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A0, B0, _, _ = segnali(ctx)
    A, B = maschera_universo(ctx, A0), maschera_universo(ctx, B0)
    punteggi = {"A": A, "B": -B}
    par_comune = {"ritardi_A": RIT_A, "ritardi_B": RIT_B, "min_ritardi": {"A": MIN_A, "B": MIN_B}, "min_universo": MIN_UNIVERSO, "quinti": "entrata 20%, uscita oltre 40% (come F5)",
                  "pesi": "inverso della volatilita' a 30 giorni, lato 100%", "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto",
                  "stop": "nessuno", "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)", "giri_caso": GIRI}
    par = {"A": par_comune | {"variante": "A stagionale: long l'alto, short il basso"}, "B": par_comune | {"variante": "B fuori stagione: short l'alto, long il basso"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(d / f, index_col=0)["netto"] for k, d, f in
           (("F5", QUI.parent / "programma6", "risultati_controllo_parita/settimane_F5.csv.gz"), ("G1", QUI, "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    for k in rif:
        assert all(int(d) in rif[k].index for d in lg), f"{k}: settimane mancanti"
        vault.controlla_serie(rif[k], "settimane")
    f5 = rif["F5"].loc[lg]
    qd = quota(vault.pannello_sviluppo(), pd.Index(lg), False)
    base_btc = riferimento_g1(f5, qd)
    peggiori = f5.sort_values().index[:10]
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        if cg["si_ferma"][nome]:
            prove.registra(ID, nome, par[nome], SCALA, 0, {"cancello": cg["si_ferma"][nome]}, "ferma al cancello", note="cancello 0 sezione 5", seme=SEME, commit=cm)
            print(f"[{nome}] ferma al cancello {cg['si_ferma'][nome]}")
            continue
        try:
            c, (n_tot, n_lim, n_senza) = conto_variante(ctx, punteggi[nome], ore)
            vault.controlla_serie(c["netto"], "settimane")
            x = c["netto"].to_numpy()
            comp = ast.per_anno_composto(c["netto"])
            i_max = int(np.argmax(x))
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            m = serie_stat(x) | {"per_anno_composto": comp, "per_anno_somma": ast.per_anno(c["netto"]), "anni_positivi": f"{sum(v > 0 for v in comp.values())}/{len(comp)}",
                                 "spese_annue_punti": float(c["spese"].mean() * 52), "spese_mercato_annue_punti": float(c["spese_mercato"].mean() * 52),
                                 "funding_annuo_punti": float(c["funding"].mean() * 52), "lordo_annuo_punti": float(c["lordo"].mean() * 52),
                                 "giro_medio_settimana": float(c["giro"].mean()), "costo_medio_per_unita_di_giro": float(c["spese"].sum() / c["giro"].sum()),
                                 "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean()), "settimane_senza_posizioni": int((c["monete"] == 0).sum()),
                                 "composto_senza_settimana_migliore": composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
                                 "composto_senza_2021": float(np.prod(1 + x[anno != 2021]) - 1),
                                 "composto_senza_settimana_migliore_e_senza_2021": float(np.prod(1 + np.delete(x, i_max)[np.delete(anno, i_max) != 2021]) - 1),
                                 "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52), "ordini": {"variazioni": n_tot, "eseguite_con_il_limite": n_lim, "senza_candele_a_1_ora": n_senza}}
            for k in ("F5", "G1"):
                z = rif[k].loc[lg].to_numpy()
                bb = np.polyfit(z, x, 1)
                res = x - (bb[0] * z + bb[1])
                se_ = res.std(ddof=2) / math.sqrt(len(x))
                m[f"corr_{k}"] = float(np.corrcoef(x, z)[0, 1])
                m[f"sharpe_dopo_{k}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52))
                m[f"t_intercetta_{k}"] = float(bb[1] / se_)
                m[f"beta_su_{k}"] = float(bb[0])
            m["nelle_10_settimane_peggiori_di_F5"] = {"F5_somma": float(f5.loc[peggiori].sum()), "variante_somma": float(c["netto"].loc[peggiori].sum()),
                                                      "variante_settimane_positive": int((c["netto"].loc[peggiori] > 0).sum())}
            # contro il caso: segnale rimescolato fra le monete valide di ogni lunedi', semi SEME+i, stesso motore e costi
            base = A if nome == "A" else B
            giri = []
            for i in range(GIRI):
                rng = np.random.default_rng(SEME + i)
                Q = base.copy()
                for k in righe:
                    idx = np.flatnonzero(np.isfinite(Q[k]))
                    if len(idx):
                        Q[k, idx] = Q[k, idx][rng.permutation(len(idx))]
                cc, _ = conto_variante(ctx, Q if nome == "A" else -Q, ore)
                giri.append(sharpe(cc["netto"].to_numpy()))
            giri = np.array(giri)
            m["caso"] = {"p95": float(np.percentile(giri, 95)), "media": float(giri.mean()), "quota_giri_sotto_il_vero": float((giri < m["sharpe_52"]).mean()),
                         "sopra_p95": bool(m["sharpe_52"] > np.percentile(giri, 95))}
            np.savetxt(RIS / f"caso_sharpe_{nome}.csv", giri, fmt="%.6f")
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f} caso p95 {m['caso']['p95']:.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], SCALA, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    if not sett:
        return 1
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"248 {k}": v for k, v in sett.items()}
    mis = {f"248 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    # confronto con F5 e regola delle compagne
    f5a = f5.to_numpy()
    bt = base_btc.to_numpy()
    ris_f5 = serie_stat(f5a) | {"per_anno_composto": ast.per_anno_composto(f5)}
    ris_btc = serie_stat(bt)
    for nome in sett:
        iv = ex["candidate"][f"248 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno") if k in iv}
        m["esame"]["in_vigore_completo"] = {k: v for k, v in iv.items() if k not in ("per_anno",)}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"248 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"248 {nome}"]["gruppo"]
        regge = m["composto_senza_settimana_migliore"] > 0
        prom = iv["esito"] == "PROMETTENTE" and m["caso"]["sopra_p95"] and abs(m["corr_F5"]) < 0.3 and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "sopra_95_percentile_del_caso": m["caso"]["sopra_p95"],
                           "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3), "regge_senza_settimana_migliore": bool(regge)}
        x = sett[nome].to_numpy()
        if iv["esito"] == "PROMETTENTE" or abs(m["corr_F5"]) < 0.3:
            comp_ = {}
            for q in (0.2, 0.1):
                mix = (1 - q) * f5a + q * x
                s_ = serie_stat(mix)
                comp_[f"{int(q * 100)}%"] = s_ | {"batte_F5_sola": bool(s_["sharpe_52"] > ris_f5["sharpe_52"] and s_["rendimento_composto_totale"] > ris_f5["rendimento_composto_totale"]),
                                                  "batte_F5_piu_20_btc": bool(s_["sharpe_52"] > ris_btc["sharpe_52"] and s_["rendimento_composto_totale"] > ris_btc["rendimento_composto_totale"]),
                                                  "discesa_non_peggiore_di_F5": bool(s_["discesa_max_fine_settimana"] >= ris_f5["discesa_max_fine_settimana"])}
                comp_[f"{int(q * 100)}%"]["compagna_conta"] = bool(comp_[f"{int(q * 100)}%"]["batte_F5_sola"] and comp_[f"{int(q * 100)}%"]["batte_F5_piu_20_btc"]
                                                                   and comp_[f"{int(q * 100)}%"]["discesa_non_peggiore_di_F5"])
            m["compagne"] = comp_
        else:
            m["compagne"] = "non calcolata: esame non promettente e correlazione con F5 non bassa"
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], SCALA, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"], "caso_p95": m["caso"]["p95"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole dfc094e; costi del motore ufficiale; 200 giri del caso", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello": {k: cg[k] for k in ("lunedi", "primo_lunedi", "ultimo_lunedi")}, "F5_stesse_settimane": ris_f5,
                                                   "F5_piu_20_bitcoin": ris_btc, "varianti": ris}, indent=1, default=conv))
    print(f"F5 stesse settimane: sharpe {ris_f5['sharpe_52']:.2f} annuo {100 * ris_f5['rendimento_composto_annuo']:+.1f}% disc {100 * ris_f5['discesa_max_fine_settimana']:.1f}% | F5+20%BTC sharpe {ris_btc['sharpe_52']:.2f}")
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | caso sopra p95 {m['caso']['sopra_p95']} | promettente {m['promettente']}")
    print(f"[fatto] {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "cancello":
        cancello()
        raise SystemExit(0)
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
