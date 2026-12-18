"""Prova 260 (DUECENTOSESSANTESIMA.md, regole 2e1e3e6): la folla dei conti di Binance (count_long_short_ratio) fra le monete, a settimana come F5.
Dato: riassunti giornalieri di metrics (research/data/p6m, come le prove 185 e 218). Solo sviluppo (research/VAULT.md). Motore come la 218/174.
Uso: python3 -m research.programma7.duecentosessantesima [cancello|prova]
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

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantaseiesima import composto_senza_migliore, misure
from research.programma7.duecentoquattordicesima import prepara, anni_di

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosessantesima"
SEME = 260
ID = "duecentosessantesima"
MIN_PERIODO, MIN_STOP, MAX_SOTTO = 70, 60, 8


def segnale_c(pan, lun):
    """log(c): c = media dei valori giornalieri non vuoti di venerdi', sabato e domenica prima del lunedi' (almeno 1 dei 3 giorni: lettura delle regole)."""
    from research.programma6 import undicesima as u
    X = u.pannello_metrics(pan)["tutti"]
    out = np.full((len(lun), X.shape[1]), np.nan)
    for k, m in enumerate(lun):
        m = int(m)
        if m < 3:
            continue
        f = X[m - 3:m]
        n = np.isfinite(f).sum(axis=0)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            c = np.nanmean(f, axis=0)
        with np.errstate(all="ignore"):
            out[k] = np.where((n >= 1) & (c > 0), np.log(c), np.nan)
    out[~np.isfinite(out)] = np.nan
    return out


def residuo_rango(lc, S7, base):
    """B: per ogni lunedi' regressione per rango (con intercetta) del rango di c sul rango del funding a 7 giorni; si tiene il residuo."""
    R = np.full_like(lc, np.nan)
    for k in range(lc.shape[0]):
        i = np.flatnonzero(base[k] & np.isfinite(lc[k]) & np.isfinite(S7[k]))
        if len(i) < 20:
            continue
        y = pd.Series(lc[k, i]).rank(pct=True).to_numpy()
        x = pd.Series(S7[k, i]).rank(pct=True).to_numpy()
        X = np.column_stack([np.ones(len(i)), x])
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        R[k, i] = y - X @ beta
    return R


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    K = len(lun_all)
    lc = segnale_c(pan, lun)
    base = ps["U"] & np.isfinite(sig) & (sig > 0)
    n_c = (ps["U"] & np.isfinite(lc)).sum(axis=1)
    inper = lun_all + 6 <= vault.GIORNO_FINE
    # ---------- cancello 0, punto 1: periodo ----------
    primo = int(np.flatnonzero(inper & (n_c >= MIN_PERIODO))[0])
    sotto, run, ok_run = 0, 0, True
    for k in range(primo, K):
        if not inper[k]:
            break
        if n_c[k] < MIN_STOP:
            run += 1
            sotto = max(sotto, run)
        else:
            run = 0
    ok_run = sotto <= MAX_SOTTO
    righe_tutte = np.flatnonzero(inper & (np.arange(K) >= primo))
    valido = n_c >= MIN_STOP
    righe = np.flatnonzero(inper & (np.arange(K) >= primo) & valido)
    saltati = [int(lun_all[k]) for k in righe_tutte if not valido[k]]
    anni_per = (int(lun_all[righe_tutte[-1]]) + 7 - int(lun_all[primo])) / 365.25
    anni_tot = len(righe) * 7 / 365.25
    lg = lun_all[righe]
    rok = np.zeros(K, bool)
    rok[righe] = True
    LC = np.where(rok[:, None] & base, lc, np.nan)
    R = residuo_rango(LC, S7, base)
    W5 = np.where(rok[:, None], ctx["W5"], 0.0)
    WA = vq.pesi_banda(np.where(np.isfinite(LC), -LC, np.nan), ps["U"], sig)
    WB = vq.pesi_banda(np.where(np.isfinite(R), -R, np.nan), ps["U"], sig)
    W = {"F5": W5, "A": WA, "B": WB}
    canc = {"periodo": {"primo_lunedi_giorni": int(lun_all[primo]), "ultimo_lunedi_giorni": int(lun_all[righe_tutte[-1]]), "anni_periodo": anni_per,
                        "settimane_giudicate": len(righe), "lunedi_saltati_sotto_60_monete": saltati, "massimo_lunedi_di_fila_sotto_60": sotto,
                        "monete_con_segnale_min_med_max": [int(n_c[righe].min()), float(n_c[righe].mean()), int(n_c[righe].max())],
                        "regola_ok": bool(ok_run and anni_per >= 2.5)}}
    por_anno = pd.Series(n_c[righe_tutte], index=pd.to_datetime(lun_all[righe_tutte], unit="D").year).groupby(level=0).agg(["min", "mean", "max"])
    canc["periodo"]["monete_con_segnale_per_anno"] = {int(a): [int(r["min"]), round(float(r["mean"]), 1), int(r["max"])] for a, r in por_anno.iterrows()}
    for n in ("A", "B"):
        Wn = W[n]
        stesso, rho = [], []
        for k in righe:
            v, f = Wn[k] != 0, W5[k] != 0
            if v.any() and f.any():
                stesso.append(float((np.sign(Wn[k, v]) == np.sign(W5[k, v]))[f[v]].sum() / v.sum()))
            gg = (LC if n == "A" else R)[k]
            u = np.flatnonzero(base[k] & np.isfinite(S7[k]) & np.isfinite(gg))
            rho.append(float(pd.Series(gg[u]).corr(pd.Series(-S7[k, u]), method="spearman")))
        rc = float(np.nanmean(rho))
        # c (non il residuo) contro il segnale di F5: il punto 2 delle regole parla del rango di c
        rc_c = float(np.nanmean([float(pd.Series(LC[k, u2]).corr(pd.Series(-S7[k, u2]), method="spearman"))
                                 for k in righe for u2 in [np.flatnonzero(base[k] & np.isfinite(S7[k]) & np.isfinite(LC[k]))]]))
        canc[n] = {"quota_stesso_lato_di_F5": float(np.mean(stesso)), "corr_rango_segnale_con_F5_(-S7)": rc, "corr_rango_di_c_con_F5": rc_c,
                   "monete_lungo": float((Wn[righe] > 0).sum(axis=1).mean()), "monete_corto": float((Wn[righe] < 0).sum(axis=1).mean())}
    # il punto 2 (45% / 0,6) si applica ad A (rango di c); per B il segnale e' il residuo, ma si riporta lo stesso
    ferma = []
    if not canc["periodo"]["regola_ok"]:
        ferma.append("periodo meno di 2,5 anni o piu' di 8 lunedi' di fila sotto 60 monete")
    if canc["A"]["quota_stesso_lato_di_F5"] > 0.45:
        ferma.append("A: stesso lato di F5 sopra 45%")
    if abs(canc["A"]["corr_rango_di_c_con_F5"]) > 0.6:
        ferma.append("A: correlazione per rango di c con il segnale di F5 sopra 0,6 in valore assoluto")
    canc["motivi_di_stop"], canc["passa"] = ferma, not ferma
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log("[cancello 0] " + json.dumps(canc, default=b.conv)[:1800])
    if modo == "cancello" or ferma:
        if ferma:
            prove.registra(ID, "cancello0", {"regola": "periodo, 45%, 0,6"}, "settimanale", len(righe), {"cancello0": canc}, "fermata_al_cancello", seme=SEME, commit=cm)
        return 0
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    pc = {"esposizione": "200% (ogni lato 100%), riportato anche 300%", "banda": "entra 20%, esce sotto 40%", "spese": "a limite (0,02%) poi a mercato (0,05%)",
          "periodo": f"giudicato dal giorno {int(lg[0])} (sviluppo)", "dato": "count_long_short_ratio, media dei valori giornalieri di ven-sab-dom, log"}
    par = {"F5": pc | {"pesi": "F5 inverso volatilita 30 giorni"}, "A": pc | {"segnale": "long c basso, short c alto"},
           "B": pc | {"segnale": "residuo del rango di c sul rango del funding a 7 giorni, long residuo basso"}}
    ser, info, d300 = {}, {}, {}
    for nome, Wm in W.items():
        try:
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            d = d.loc[d.index.isin(lg)].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{'F5' if nome == 'F5' else nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            d3 = b.conta(dict(ctx, W5=Wm), 1.5)
            d3 = d3.loc[d3.index.isin(lg)]
            d300[nome] = misure(d3["netto"], anni_tot)
            log(f"[{nome}] composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}
    mis = lambda nome: {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    nomi_es = ("A", "B", "F5")
    ex = ast.esame({f"260 {n}": ser[n] for n in nomi_es}, {f"260 {n}": mis(n) for n in nomi_es}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    iv = {n: ex["candidate"][f"260 {n}"]["in_vigore"] for n in nomi_es}
    rif = ser["F5"]
    conf, esiti = {}, {}
    for nome in ("A", "B"):
        v = ser[nome]
        mm = misure(0.75 * rif + 0.25 * v, anni_tot)
        corr = float(np.corrcoef(v.to_numpy(), rif.to_numpy())[0, 1])
        ivn = iv[nome]
        esame_ok = bool(str(ivn["esito"]).upper().startswith("PROMETTENTE"))
        senza = info[nome]["composto_senza_settimana_migliore"]
        cond = {"esame_in_vigore": esame_ok, "correlazione_con_F5_sotto_0,5": bool(corr < 0.5), "regge_senza_settimana_migliore(composto>0)": bool(senza > 0)}
        conf[nome] = {"condizioni": cond, "promettente": bool(all(cond.values())), "correlazione_con_F5": corr,
                      "esame_in_vigore": {k: ivn.get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                      "miscela_75_25_dopo_F5": {k: mm[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52")}}
        esiti[nome] = "promettente" if conf[nome]["promettente"] else "non promettente"
    conf["F5"] = {"esame_in_vigore": {k: iv["F5"].get(k) for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo")}}
    for nome in W:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        mreg["a_300"] = {k: d300[nome][k] for k in ("rendimento_composto", "discesa_max", "sharpe_52")}
        if nome in conf and "condizioni" in conf[nome]:
            mreg |= {"esame_in_vigore": {k: iv[nome][k] for k in ("esito", "probabilita", "t")}, "condizioni": conf[nome]["condizioni"], "correlazione_con_F5": conf[nome]["correlazione_con_F5"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo sviluppo; riassunti giornalieri p6m; settimane uguali per tutte", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "a_300": d300, "confronto": conf, "esiti": esiti}, indent=1, default=b.conv))
    for nome in ("A", "B"):
        c = conf[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} corrF5 {c['correlazione_con_F5']:.2f} t {c['esame_in_vigore']['t']} esito {c['esame_in_vigore']['esito']}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
