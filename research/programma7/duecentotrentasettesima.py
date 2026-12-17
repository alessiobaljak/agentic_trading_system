"""Prova 237 (DUECENTOTRENTASETTESIMA.md, regole 44ef758): F5 con gli stessi acquisti e vendite e i pesi a varianza minima (matrice ridotta, 90 giorni).
A limiti 0,5-2 volte il peso di F5, B 0,25-4 volte. Solo sviluppo (research/VAULT.md). Motore come la 187 (300% con stop) e la 212 (200%).
Uso: python3 -m research.programma7.duecentotrentasettesima [cancello|prova]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from scipy.stats import spearmanr

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.centottantasettesima import contesto_sviluppo
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentasettesima"
SEME = 237
ID = "duecentotrentasettesima"
N_CASO = 100
FINESTRA, MIN_RIT, RIDUZ = 90, 60, 0.5
LIMITI = {"A": (0.5, 2.0), "B": (0.25, 4.0)}
M = 1.5


def anni_di(idx):
    return pd.to_datetime(np.asarray(idx) * 86400, unit="s").year


def rendimenti_log(pan):
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = np.log(C[1:] / C[:-1])
    r[~np.isfinite(r)] = np.nan
    return np.vstack([np.full((1, C.shape[1]), np.nan), r])          # riga d = rendimento del giorno d (chiusura d su chiusura d-1)


def covarianza(LR, m, idx):
    """Covarianza campionaria dei giorni m-90..m-1 per le monete idx; None se una moneta ha meno di 60 rendimenti validi. Ritorna (S, coppie_senza_dato)."""
    if m - FINESTRA < 0:
        return None
    X = LR[m - FINESTRA:m][:, idx]
    if (np.isfinite(X).sum(axis=0) < MIN_RIT).any():
        return None
    S = pd.DataFrame(X).cov(min_periods=MIN_RIT).to_numpy()
    nan_off = int(np.isnan(S).sum())
    return np.nan_to_num(S, nan=0.0), nan_off


def risolvi(S, w5, segno, lati, a, b_):
    n = len(w5)
    C = RIDUZ * S + RIDUZ * np.diag(np.diag(S))
    f = lambda w: float((segno * w) @ C @ (segno * w))
    g = lambda w: 2.0 * segno * (C @ (segno * w))
    cons = [{"type": "eq", "fun": (lambda w, mk=mk, t=t: w[mk].sum() - t), "jac": (lambda w, mk=mk: mk.astype(float))} for mk, t in lati]
    res = minimize(f, w5.copy(), jac=g, method="SLSQP", bounds=list(zip(a * w5, b_ * w5)), constraints=cons, options={"ftol": 1e-12, "maxiter": 500})
    w = res.x
    ok = bool(res.success) and bool(np.all(w >= a * w5 - 1e-6)) and bool(np.all(w <= b_ * w5 + 1e-6)) and all(abs(w[mk].sum() - t) < 1e-6 for mk, t in lati) and bool(np.all(np.isfinite(w)))
    return w, ok, res, C


def pesi_variante(W5, LR, lun_idx, nrow, nome, righe_set, rng=None, pool=None):
    """Pesi della variante per le righe 0..nrow-1. Con rng: la matrice e' quella di un altro lunedi' estratto a caso dal pool (stesse monete)."""
    a, b_ = LIMITI[nome]
    W = W5.copy()
    st = {k: {"tornata": None, "coppie_nan": 0, "min_autovalore": None, "iter": 0} for k in range(nrow)}
    for k in range(nrow):
        riga = W5[k]
        idx = np.flatnonzero(riga)
        if len(idx) == 0:
            continue
        m = int(lun_idx[k])
        if rng is None:
            r = covarianza(LR, m, idx)
        else:
            r = None
            for _ in range(20):
                j = int(rng.choice(pool[pool != k]))
                r = covarianza(LR, int(lun_idx[j]), idx)
                if r is not None:
                    break
        if r is None:
            st[k]["tornata"] = "meno_di_60_rendimenti"
            continue
        S, nan_off = r
        st[k]["coppie_nan"] = nan_off
        segno = np.sign(riga[idx])
        w5 = np.abs(riga[idx])
        lati = [(segno > 0, float(w5[segno > 0].sum())), (segno < 0, float(w5[segno < 0].sum()))]
        lati = [(mk, t) for mk, t in lati if mk.any()]
        w, ok, res, C = risolvi(S, w5, segno, lati, a, b_)
        st[k]["iter"] = int(res.nit)
        st[k]["min_autovalore"] = float(np.linalg.eigvalsh(C).min())
        if not ok:
            st[k]["tornata"] = "non_converge:" + str(res.message)[:40]
            continue
        for mk, t in lati:                                   # solo per cancellare resti numerici entro 1e-6
            w[mk] *= t / w[mk].sum()
        W[k, idx] = segno * w
    return W, st


def cancello(W5, W, righe, st, nome):
    a, b_ = LIMITI[nome]
    attive = (np.abs(W5[righe]) > 0).any(axis=1)
    dist = 0.5 * np.abs(W[righe] - W5[righe]).sum(axis=1)          # somma sui due lati (massimo 2)
    corr, sul, neff, wmax, neff5 = [], [], [], [], []
    corr_tutte_tornate_escluse = []
    for k in righe:
        for sg in (1.0, -1.0):
            lato = np.flatnonzero(W5[k] * sg > 0)
            if len(lato) == 0:
                continue
            w5 = np.abs(W5[k, lato]); w = np.abs(W[k, lato])
            neff.append(1 / (w ** 2).sum()); neff5.append(1 / (w5 ** 2).sum()); wmax.append(w.max())
            if len(lato) >= 3 and w.std() > 0 and w5.std() > 0:
                c = spearmanr(w, w5).statistic
                corr.append(c)
                if st[k]["tornata"] is None:
                    corr_tutte_tornate_escluse.append(c)
            if st[k]["tornata"] is None and len(lato) >= 2:
                sul.append(float(np.mean((np.abs(w - a * w5) < 1e-6 * np.maximum(w5, 1e-12) + 1e-9) | (np.abs(w - b_ * w5) < 1e-6 * np.maximum(w5, 1e-12) + 1e-9))))
    tor = [k for k in righe if st[k]["tornata"] is not None and (W5[k] != 0).any()]
    motivi = {}
    for k in tor:
        motivi[st[k]["tornata"].split(":")[0]] = motivi.get(st[k]["tornata"].split(":")[0], 0) + 1
    aut = [st[k]["min_autovalore"] for k in righe if st[k]["min_autovalore"] is not None]
    return {"distanza_media_somma_due_lati_tutte_le_settimane": float(dist.mean()), "distanza_media_somma_due_lati_settimane_con_posizioni": float(dist[attive].mean()),
            "distanza_media_per_lato_tutte_le_settimane": float(dist.mean() / 2), "distanza_media_per_lato_settimane_con_posizioni": float(dist[attive].mean() / 2),
            "correlazione_rango_media": float(np.mean(corr)), "correlazione_rango_media_senza_settimane_tornate": float(np.mean(corr_tutte_tornate_escluse)),
            "quota_pesi_sul_limite_media": float(np.mean(sul)) if sul else None,
            "peso_massimo_per_moneta_massimo": float(np.max(wmax)), "peso_massimo_medio": float(np.mean(wmax)),
            "numero_efficace_monete_per_lato_medio": float(np.mean(neff)), "numero_efficace_F5": float(np.mean(neff5)),
            "settimane_con_posizioni": int(attive.sum()), "settimane_tornate_ai_pesi_F5": len(tor), "motivi_tornata": motivi,
            "quota_settimane_tornate": float(len(tor) / max(1, attive.sum())),
            "settimane_con_coppie_senza_60_giorni_comuni": int(sum(1 for k in righe if st[k]["coppie_nan"] > 0)),
            "settimane_con_matrice_ridotta_non_definita_positiva": int(sum(1 for x in aut if x < -1e-14)),
            "autovalore_minimo_peggiore": float(min(aut)) if aut else None}


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    warnings.filterwarnings("ignore")
    ctx = contesto_sviluppo()
    pan, ps, W5, simboli, costo = ctx["pan"], ctx["ps"], ctx["W5"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    nrow = int(righe[-1]) + 1
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    anni_tot = len(righe) * 7 / 365.25
    lun_idx = lun_all - pan["t0"]
    LR = rendimenti_log(pan)
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni) commit {cm}; "
        f"giorni di prezzo prima del primo lunedi {int(lun_idx[righe[0]])}")
    # ---------- pesi e cancello 0 ----------
    W, ST = {"riferimento": W5}, {}
    canc = {"settimane": len(righe)}
    for n in ("A", "B"):
        tv = time.time()
        W[n], ST[n] = pesi_variante(W5, LR, lun_idx, nrow, n, set(righe))
        canc[n] = cancello(W5, W[n], righe, ST[n], n)
        log(f"[pesi {n}] {time.time() - tv:.0f}s distanza(somma lati) {canc[n]['distanza_media_somma_due_lati_settimane_con_posizioni']:.3f} corr rango "
            f"{canc[n]['correlazione_rango_media']:.3f} sul limite {canc[n]['quota_pesi_sul_limite_media']:.2f} tornate {canc[n]['settimane_tornate_ai_pesi_F5']}")
    canc["stesse_monete_di_F5"] = bool(all(((W[n] != 0) == (W5 != 0)).all() for n in ("A", "B")))
    canc["somma_lati_ok"] = bool(all(np.allclose(W[n][righe].clip(min=0).sum(axis=1), W5[righe].clip(min=0).sum(axis=1)) and
                                     np.allclose(-W[n][righe].clip(max=0).sum(axis=1), -W5[righe].clip(max=0).sum(axis=1)) for n in ("A", "B")))
    ferma = {}
    for n in ("A", "B"):
        c = canc[n]
        # lettura prudente: si ferma solo se tutte le letture della distanza sono sotto il 5%, oppure la correlazione e' sopra 0,95
        dmax = max(c["distanza_media_per_lato_tutte_le_settimane"], c["distanza_media_per_lato_settimane_con_posizioni"],
                   c["distanza_media_somma_due_lati_tutte_le_settimane"], c["distanza_media_somma_due_lati_settimane_con_posizioni"])
        dmin = min(c["distanza_media_per_lato_tutte_le_settimane"], c["distanza_media_per_lato_settimane_con_posizioni"],
                   c["distanza_media_somma_due_lati_tutte_le_settimane"], c["distanza_media_somma_due_lati_settimane_con_posizioni"])
        ferma[n] = {"distanza_sotto_5pc_in_tutte_le_letture": bool(dmax < 0.05), "distanza_sotto_5pc_in_almeno_una_lettura": bool(dmin < 0.05),
                    "correlazione_sopra_0,95": bool(c["correlazione_rango_media"] > 0.95), "ottimizzazione_di_bordo": bool((c["quota_pesi_sul_limite_media"] or 0) > 0.70)}
    canc["ferma"] = ferma
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    pd.DataFrame({"lunedi": lg, **{f"{n}_tornata": [ST[n][k]["tornata"] or "" for k in righe] for n in ("A", "B")}}).to_csv(RIS / "settimane_tornate.csv", index=False)
    if modo == "cancello":
        return 0
    stop_var = [n for n in ("A", "B") if not (ferma[n]["distanza_sotto_5pc_in_tutte_le_letture"] or ferma[n]["correlazione_sopra_0,95"])]
    pc = {"esposizione": "200% (ogni lato 100%) e 300% con stop", "banda": "entra 20%, esce sotto 40%", "finestra": FINESTRA, "riduzione": RIDUZ, "min_rendimenti": MIN_RIT,
          "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": "2021-01-04..2024 (sviluppo)", "solutore": "SLSQP ftol 1e-12 maxiter 500"}
    par = {"riferimento": pc | {"pesi": "inverso volatilita 30 giorni (F5)"},
           "A": pc | {"limiti": "0,5-2 volte F5"}, "B": pc | {"limiti": "0,25-4 volte F5"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora; sviluppo fino al 31 dicembre 2024"
    nomi = ["riferimento"] + stop_var
    # ---------- serie al 200% (come la 212) e al 300% con stop (come la 187) ----------
    ser, info, d200, stop300, ser300 = {}, {}, {}, {}, {}
    ap_cache = {}

    def apertura_di(nome, ctx2):
        def f(k):
            if (nome, k) not in ap_cache:
                W2 = np.vstack([np.zeros(W5.shape[1]), ctx2["W5"][righe[k]]])
                s_, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
                ap_cache[(nome, k)] = float(s_[1])
            return ap_cache[(nome, k)]
        return f
    for nome in nomi:
        tv = time.time()
        try:
            tr = b.conta(dict(ctx, W5=W[nome]), 1.0, nrow)
            d = tr.iloc[righe[0]:nrow].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{nome}_dettaglio.csv.gz")
            x.rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
            ser[nome], d200[nome] = x, d
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "volatilita_annua": float(x.std(ddof=1) * np.sqrt(52)),
                  "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            btc = ps["R"][righe, list(simboli).index("BTCUSDT")]
            ok = np.isfinite(btc)
            m["beta_verso_bitcoin"] = float(np.polyfit(btc[ok], x.to_numpy()[ok], 1)[0])
            info[nome] = m
            # 300% con stop
            ctx2 = dict(ctx, W5=W[nome] * M)
            tr3 = b.conta(ctx2, 1.0, nrow)
            d3 = tr3.iloc[righe[0]:nrow].copy()
            G, stc = b.rapporti_orari(ctx2, righe, lg, anno)
            s = b.simula(ctx2, righe, lg, G, d3, 1.0, True, "1", apertura_di(nome, ctx2))
            m3, ws = b.metriche(s, lg, anno, d3["netto"].to_numpy())
            vault.controlla_serie(ws, "settimane")
            ws.rename("netto").to_csv(RIS / f"settimane_{nome}_300_con_stop.csv.gz")
            m3["_rit"] = s["rit"]
            m3["composto_senza_settimana_migliore"] = float(np.prod(np.delete(1 + s["rit"], int(np.argmax(s["rit"])))) - 1)
            stop300[nome], ser300[nome] = m3, ws
            log(f"[{nome}] {time.time() - tv:.0f}s 200%: comp {m['rendimento_composto']:+.3f} disc {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f} | "
                f"300% stop {m3['stop_scatti']} comp {m3['rendimento_composto']:+.2f} disc {m3['discesa_fine_settimana']:.3f}")
        except Exception as e:
            for n_ in ([nome] if nome != "riferimento" else ["riferimento"]):
                prove.registra(ID, n_, par[n_], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- parita' con F5 del controllo di parita' (solo sviluppo) ----------
    par_f = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    par_f = par_f.loc[(par_f.index >= se.INIZIO) & (par_f.index + 6 <= vault.GIORNO_FINE)]
    parita = {"settimane_file": len(par_f), "stesse_settimane": bool(np.array_equal(par_f.index.to_numpy(), d200["riferimento"].index.to_numpy()))}
    if parita["stesse_settimane"]:
        for col_m, col_f in (("netto", "netto"), ("netto_mercato", "netto"), ("lordo", "lordo"), ("funding", "funding")):
            dd = d200["riferimento"][col_m].to_numpy() - par_f[col_f].to_numpy()
            parita[f"scarto_{col_m}_vs_{col_f}_max_assoluto"] = float(np.abs(dd).max())
            parita[f"scarto_{col_m}_vs_{col_f}_media"] = float(dd.mean())
    log(f"[parita] {json.dumps(parita)[:400]}")
    # ---------- controllo contro il caso ----------
    caso = {}
    pool = righe.copy()
    for nome in stop_var:
        sh = []
        tv = time.time()
        for i in range(1, N_CASO + 1):
            Wm, _ = pesi_variante(W5, LR, lun_idx, nrow, nome, set(righe), rng=np.random.default_rng(SEME + i), pool=pool)
            d = b.conta(dict(ctx, W5=Wm), 1.0, nrow).iloc[righe[0]:nrow]
            sh.append(float(te.numeri_settimana(d["netto"])["sharpe"]))
            if i % 20 == 0:
                log(f"[caso {nome}] {i}/{N_CASO} {time.time() - tv:.0f}s")
        sh = np.array(sh)
        s = info[nome]["sharpe_52"]
        caso[nome] = {"sharpe_caso": sh.tolist(), "media": float(sh.mean()), "p95": float(np.percentile(sh, 95)), "percentile_della_variante": float((sh < s).mean() * 100), "sharpe_variante": s}
        (RIS / "controllo_caso.json").write_text(json.dumps(caso, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}

    def mis(nome):
        return {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}

    def mis3(nome):
        return {**te.numeri_settimana(ser300[nome]), "annuo": stop300[nome]["annuo_composto"], "per_anno": stop300[nome]["per_anno_composto"]}
    ex = ast.esame({f"237 {n}": ser[n] for n in stop_var}, {f"237 {n}": mis(n) for n in stop_var}, base=(serie_m, soli)) if stop_var else None
    exr = ast.esame({"237 F5": ser["riferimento"]}, {"237 F5": mis("riferimento")}, base=(serie_m, soli))
    ex3 = ast.esame({f"237 {n} 300": ser300[n] for n in nomi}, {f"237 {n} 300": mis3(n) for n in nomi}, base=(serie_m, soli))
    CH = ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")
    (RIS / "esame.json").write_text(json.dumps({"varianti_200": None if ex is None else {k: v for k, v in ex.items() if k != "gruppi"},
                                                 "F5_200": {k: v for k, v in exr.items() if k != "gruppi"},
                                                 "tutte_300_con_stop": {k: v for k, v in ex3.items() if k != "gruppi"}}, indent=1, default=b.conv))
    ivr = exr["candidate"]["237 F5"]["in_vigore"]
    # ---------- confronto con F5 e condizioni ----------
    rif = ser["riferimento"]
    confr, esiti = {}, {}
    for nome in stop_var:
        v = ser[nome]
        diff = (v - rif).to_numpy()
        i_max = int(np.argmax(diff))
        ma = np.ones(len(v), bool); ma[i_max] = False
        comp_senza, comp_rif_senza = float(np.prod(1 + v.to_numpy()[ma]) - 1), float(np.prod(1 + rif.to_numpy()[ma]) - 1)
        an = anni_di(v.index)
        pad = {int(a): float(np.prod(1 + v.to_numpy()[an == a]) - np.prod(1 + rif.to_numpy()[an == a])) for a in np.unique(an)}
        iv = ex["candidate"][f"237 {nome}"]["in_vigore"]
        mi, mr = info[nome], info["riferimento"]
        s3, r3 = stop300[nome], stop300["riferimento"]
        diff3 = s3["_rit"] - r3["_rit"]
        cond = {"1_sharpe_piu_0,10": bool(mi["sharpe_52"] >= mr["sharpe_52"] + 0.10),
                "2_discesa_non_piu_profonda": bool(mi["discesa_max"] >= mr["discesa_max"] - 1e-12),
                "3_diff_composto_positivo_3_anni_su_4_e_senza_migliore": bool(float(np.prod(1 + v.to_numpy()) - np.prod(1 + rif.to_numpy())) > 0 and sum(1 for x in pad.values() if x > 0) >= 3 and comp_senza > comp_rif_senza),
                "4_sopra_p95_caso": bool(caso[nome]["sharpe_variante"] > caso[nome]["p95"]),
                "5_cancello0_passato": True,
                "6_stop_300_non_piu_di_F5": bool(s3["stop_scatti"] <= r3["stop_scatti"]),
                "7_esame_in_vigore_PROMETTENTE": bool(iv["esito"] == "PROMETTENTE")}
        confr[nome] = {"condizioni": cond, "t_robusto_differenza": nw_t(diff), "media_diff_settimanale": float(diff.mean()), "correlazione_con_F5": float(np.corrcoef(v, rif)[0, 1]),
                       "composto_senza_max_diff": comp_senza, "composto_rif_senza_max_diff": comp_rif_senza, "diff_per_anno_composto": pad,
                       "anni_con_diff_positiva": sum(1 for x in pad.values() if x > 0), "percentile_caso": caso[nome]["percentile_della_variante"],
                       "stop_300": {"variante": s3["stop_scatti"], "F5": r3["stop_scatti"], "discesa_fine_settimana_variante": s3["discesa_fine_settimana"], "discesa_fine_settimana_F5": r3["discesa_fine_settimana"],
                                    "discesa_caso_peggiore_variante": s3["discesa_dentro_caso_peggiore"], "discesa_caso_peggiore_F5": r3["discesa_dentro_caso_peggiore"],
                                    "composto_variante": s3["rendimento_composto"], "composto_F5": r3["rendimento_composto"], "sharpe_variante": s3["settimanale_da_equity"]["sharpe"], "sharpe_F5": r3["settimanale_da_equity"]["sharpe"],
                                    "liquidazioni_1pc_variante": s3["liquidazioni_1pc"], "liquidazioni_1pc_F5": r3["liquidazioni_1pc"],
                                    "t_robusto_differenza_300": nw_t(diff3), "media_diff_300": float(diff3.mean())},
                       "riportato_alla_stessa_volatilita": {"variante_rendimento_annuo_scalato": float(mi["annuo_composto"] * mr["volatilita_annua"] / mi["volatilita_annua"]), "F5_annuo": mr["annuo_composto"]},
                       "esame_in_vigore": {k: iv[k] for k in CH}, "esame_in_vigore_300": {k: ex3["candidate"][f"237 {nome} 300"]["in_vigore"][k] for k in CH},
                       "esame_F5_da_sola": {k: ivr[k] for k in CH}}
        confr[nome]["promettente"] = all(cond.values())
        esiti[nome] = "promettente" if confr[nome]["promettente"] else "non promettente"
    for nome in nomi:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore", "beta_verso_bitcoin")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        mreg["300_con_stop"] = {k: stop300[nome][k] for k in ("rendimento_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore", "stop_scatti", "liquidazioni_1pc")}
        if nome != "riferimento":
            mreg |= {"esame_in_vigore": {k: confr[nome]["esame_in_vigore"][k] for k in ("esito", "probabilita", "t")}, "t_differenza": confr[nome]["t_robusto_differenza"],
                     "condizioni": confr[nome]["condizioni"], "percentile_caso": caso[nome]["percentile_della_variante"], "cancello0": canc[nome]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo periodo di sviluppo", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        if nome not in stop_var:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"cancello0": canc[nome]}, "ferma_cancello0", note="quasi F5 o stessa classifica", seme=SEME, commit=cm)

    def pulisci(o):
        if isinstance(o, dict):
            return {k: pulisci(v) for k, v in o.items() if not str(k).startswith("_") and k != "sharpe_caso"}
        return o
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "parita": parita, "misure": info,
                                                     "stop_300": {n: pulisci({k: v for k, v in stop300[n].items() if k != "stop_eventi"}) for n in stop300},
                                                     "confronto": confr, "esiti": esiti, "caso": pulisci(caso)}, indent=1, default=b.conv))
    for nome in stop_var:
        c = confr[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} t {c['t_robusto_differenza']:.2f} perc {c['percentile_caso']:.0f} esame {c['esame_in_vigore']['esito']} p {c['esame_in_vigore']['probabilita']:.2f}")
    log(f"F5 da sola: {ivr['esito']} p {ivr['probabilita']:.2f}  FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
