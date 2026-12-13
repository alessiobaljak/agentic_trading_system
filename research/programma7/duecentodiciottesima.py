"""Prova 218 (DUECENTODICIOTTESIMA.md, regole 5ac70df): la crescita dell'interesse aperto in monete fra le monete, a settimana.
Interesse aperto in monete di un giorno = oi_valore_fine (pannello_metrics) / chiusura del giorno (correzione scritta nelle regole).
Solo sviluppo (research/VAULT.md). Motore come la 214. Uso: python3 -m research.programma7.duecentodiciottesima [cancello|prova]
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
from research.programma7.centottantatreesima import nw_t
from research.programma7.duecentoquattordicesima import prepara, anni_di, parte_lunga

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentodiciottesima"
SEME = 218
ID = "duecentodiciottesima"
N_GIRI = 200
MIN_MON = 40
INIZIO_GIORNI = int((np.datetime64("2022-01-03") - np.datetime64("1970-01-01")).astype(int))


def media7(X, fine):
    """Media dei 7 giorni [fine-6, fine] di X (giorni x monete); servono almeno 5 giorni su 7 (lettura minore)."""
    f = X[fine - 6:fine + 1]
    k = np.isfinite(f).sum(axis=0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = np.nanmean(f, axis=0)
    return np.where(k >= 5, m, np.nan)


def segnali(pan, lun):
    from research.programma6 import undicesima as u
    pm = u.pannello_metrics(pan)
    C = pan["close"]
    with np.errstate(all="ignore"):
        oim = pm["oi"] / C
    oim[~np.isfinite(oim) | (oim <= 0)] = np.nan
    K, S = len(lun), C.shape[1]
    g28, g7 = np.full((K, S), np.nan), np.full((K, S), np.nan)
    for k, m in enumerate(lun):
        m = int(m)
        if m - 35 < 0:
            continue
        a = media7(oim, m - 1)
        with np.errstate(all="ignore"):
            g28[k] = np.log(a) - np.log(media7(oim, m - 29))
            g7[k] = np.log(a) - np.log(media7(oim, m - 8))
    g28[~np.isfinite(g28)] = np.nan
    g7[~np.isfinite(g7)] = np.nan
    return g28, g7


def rango_riga(x, idx):
    return pd.Series(x[idx]).rank(pct=True).to_numpy()


def main(modo: str) -> int:
    from research.programma6 import asticella as ast, ventiquattresima as vq
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    pan, ps, ctx, sig, S7, lun, se, sc, te = prepara()
    lun_all = ps["lunedi"]
    K, S = len(lun_all), len(ps["simboli"])
    g28, g7 = segnali(pan, lun)
    base = ps["U"] & np.isfinite(sig) & (sig > 0)
    n28, n7 = (base & np.isfinite(g28)).sum(axis=1), (base & np.isfinite(g7)).sum(axis=1)
    inper = (lun_all >= INIZIO_GIORNI) & (lun_all + 6 <= vault.GIORNO_FINE)
    valido = (n28 >= MIN_MON) & (n7 >= MIN_MON)
    righe = np.flatnonzero(inper & valido)
    saltati = [int(lun_all[k]) for k in np.flatnonzero(inper & ~valido)]
    assert int(lun_all[righe[-1]]) + 6 <= vault.GIORNO_FINE
    lg = lun_all[righe]
    anni_tot = len(righe) * 7 / 365.25
    rok = np.zeros(K, bool)
    rok[righe] = True
    G28 = np.where(rok[:, None] & base, g28, np.nan)
    G7 = np.where(rok[:, None] & base, g7, np.nan)
    W5 = np.where(rok[:, None], ctx["W5"], 0.0)
    WA = vq.pesi_banda(G28, ps["U"], sig)
    WC = vq.pesi_banda(G7, ps["U"], sig)
    WB = parte_lunga(WA)
    Wop = vq.pesi_banda(-G28, ps["U"], sig)
    W = {"F5": W5, "A": WA, "B": WB, "C": WC}
    # ---------- cancello 0 ----------
    giro = lambda M: np.abs(np.diff(np.vstack([np.zeros((1, M.shape[1])), M[righe]]), axis=0)).sum(axis=1)
    canc = {"settimane_giudicate": len(righe), "primo_lunedi_giorni": int(lg[0]), "ultimo_lunedi_giorni": int(lg[-1]), "lunedi_saltati_meno_di_40_monete": saltati,
            "monete_con_segnale_min_med_max_g28": [int(n28[righe].min()), float(n28[righe].mean()), int(n28[righe].max())],
            "monete_con_segnale_min_med_max_g7": [int(n7[righe].min()), float(n7[righe].mean()), int(n7[righe].max())],
            "F5": {"giro_medio_peso": float(giro(W5).mean()), "monete_lungo": float((W5[righe] > 0).sum(axis=1).mean()), "monete_corto": float((W5[righe] < 0).sum(axis=1).mean())}}
    C = pan["close"]
    for n in ("A", "B", "C"):
        Wn = W[n]
        stesso, rho, rmom = [], [], []
        for k in righe:
            v = Wn[k] != 0
            f = W5[k] != 0
            if v.any():
                stesso.append(float((np.sign(Wn[k, v]) == np.sign(W5[k, v]))[f[v]].sum() / v.sum()))
            u = np.flatnonzero(base[k] & np.isfinite(S7[k]) & np.isfinite(G28[k] if n != "C" else G7[k]))
            gg = (G28 if n != "C" else G7)[k]
            rho.append(float(pd.Series(gg[u]).corr(pd.Series(-S7[k, u]), method="spearman")))
            m = int(lun[k])
            with np.errstate(all="ignore"):
                r28 = C[m - 1] / C[m - 29] - 1
            u2 = np.flatnonzero(base[k] & np.isfinite(gg) & np.isfinite(r28))
            rmom.append(float(pd.Series(gg[u2]).corr(pd.Series(r28[u2]), method="spearman")))
        c = {"quota_stesso_lato_di_F5": float(np.mean(stesso)), "corr_rango_segnale_con_F5_(-S7)": float(np.nanmean(rho)),
             "corr_rango_segnale_con_rendimento_28g": float(np.nanmean(rmom)), "monete_lungo": float((Wn[righe] > 0).sum(axis=1).mean()),
             "monete_corto": float((Wn[righe] < 0).sum(axis=1).mean()), "giro_medio_peso": float(giro(Wn).mean()), "giro_F5": canc["F5"]["giro_medio_peso"]}
        ferma = []
        if c["quota_stesso_lato_di_F5"] > 0.35 and n != "B":
            ferma.append("stesso lato sopra 35%")
        if c["corr_rango_segnale_con_F5_(-S7)"] < -0.3 or c["corr_rango_segnale_con_F5_(-S7)"] > 0.5:
            ferma.append("correlazione con F5 fuori da -0,3..+0,5")
        if c["corr_rango_segnale_con_rendimento_28g"] > 0.6:
            ferma.append("correlazione con il rendimento a 28 giorni sopra 0,6 (momento)")
        c["motivi_di_stop"], c["passa"] = ferma, not ferma
        canc[n] = c
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=b.conv))
    log("[cancello 0] " + json.dumps({n: {k_: (round(v_, 3) if isinstance(v_, float) else v_) for k_, v_ in canc[n].items()} for n in ("A", "B", "C")}, default=b.conv)[:1400])
    log(f"settimane {len(righe)}, saltati {saltati}")
    if modo == "cancello":
        return 0
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    pc = {"esposizione": "200% (ogni lato 100%)", "banda": "entra 20%, esce sotto 40%", "spese": "a limite (0,02%) poi a mercato (0,05%)", "periodo": f"giudicato dal giorno {int(lg[0])} (sviluppo)",
          "dato": "oi_valore_fine/chiusura, media 7 giorni (>=5 su 7)"}
    par = {"F5": pc | {"pesi": "F5 inverso volatilita 30 giorni"}, "A": pc | {"segnale": "g28"}, "B": pc | {"esposizione": "100% solo acquisto", "segnale": "g28 lato lungo"},
           "C": pc | {"segnale": "g7"}, "opposto_di_A": pc | {"segnale": "-g28 (riferimento non giudicato)"}}
    Wtutti = dict(W, opposto_di_A=Wop)
    ser, info = {}, {}
    for nome, Wm in Wtutti.items():
        tv = time.time()
        try:
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            d = d.loc[d.index.isin(lg)].copy()
            assert len(d) == len(righe)
            x = d["netto"]
            vault.controlla_serie(x, "settimane")
            d.to_csv(RIS / f"settimane_{'riferimento' if nome == 'F5' else nome}.csv.gz")
            ser[nome] = x
            m = misure(x, anni_tot)
            a_ = anni_di(d.index)
            m |= {"spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "giro_medio": float(d["giro"].mean()),
                  "costo_medio_per_unita_di_giro": float(d["spese"].sum() / d["giro"].sum()), "composto_senza_settimana_migliore": composto_senza_migliore(x.to_numpy()),
                  "spese_per_anno": {int(a): float(d["spese"][a_ == a].mean() * 52) for a in np.unique(a_)},
                  "funding_per_anno": {int(a): float(d["funding"][a_ == a].mean() * 52) for a in np.unique(a_)}}
            info[nome] = m
            log(f"[{nome}] {time.time() - tv:.0f}s composto {m['rendimento_composto']:+.3f} discesa {m['discesa_max']:.3f} sharpe {m['sharpe_52']:.2f}")
        except Exception as e:
            prove.registra(ID, nome, par[nome], scala, len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise
    # ---------- controlli contro il caso ----------
    sh = {"A": [], "B": [], "C": []}
    tv = time.time()
    for i in range(N_GIRI):
        rng = np.random.default_rng(SEME + i)
        Mx = {}
        for nome_s, Gs in (("g28", G28), ("g7", G7)):
            M = np.full_like(Gs, np.nan)
            for k in righe:
                idx = np.flatnonzero(np.isfinite(Gs[k]))
                M[k, idx] = Gs[k, rng.permutation(idx)]
            Mx[nome_s] = M
        WAr = vq.pesi_banda(Mx["g28"], ps["U"], sig)
        for n, Wm in (("A", WAr), ("B", parte_lunga(WAr)), ("C", vq.pesi_banda(Mx["g7"], ps["U"], sig))):
            d = b.conta(dict(ctx, W5=Wm), 1.0)
            sh[n].append(float(te.numeri_settimana(d.loc[d.index.isin(lg)]["netto"])["sharpe"]))
        if i % 20 == 19:
            log(f"[controlli] {i + 1}/{N_GIRI} {time.time() - tv:.0f}s")
    mesc = {}
    for n in ("A", "B", "C"):
        a = np.array(sh[n])
        s = info[n]["sharpe_52"]
        mesc[n] = {"media": float(a.mean()), "p50": float(np.percentile(a, 50)), "p95": float(np.percentile(a, 95)), "massimo": float(a.max()),
                   "percentile_della_variante": float((a < s).mean() * 100), "sharpe_variante": s, "sharpe_controlli": a.tolist()}
    (RIS / "controlli.json").write_text(json.dumps(mesc, indent=1))
    # ---------- esame in vigore ----------
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}
    mis = lambda nome: {**te.numeri_settimana(ser[nome]), "annuo": info[nome]["annuo_composto"], "per_anno": info[nome]["per_anno_composto"]}
    nomi_es = ("A", "B", "C", "F5")
    ex = ast.esame({f"218 {n}": ser[n] for n in nomi_es}, {f"218 {n}": mis(n) for n in nomi_es}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    iv = {n: ex["candidate"][f"218 {n}"]["in_vigore"] for n in nomi_es}
    # ---------- confronti ----------
    rif = ser["F5"]
    btc = ps["R"][righe, ps["simboli"].index("BTCUSDT")]
    conf, esiti = {}, {}
    for nome in ("A", "B", "C"):
        v = ser[nome]
        mm = misure(0.75 * rif + 0.25 * v, anni_tot)
        corr_f5 = float(np.corrcoef(v.to_numpy(), rif.to_numpy())[0, 1])
        mi, mr = info[nome], info["F5"]
        sh_ok = bool(mi["sharpe_52"] >= 0.80)
        ivn = iv[nome]
        esame_ok = bool(str(ivn["esito"]).upper().startswith("PROMETTENTE"))
        cond = {"1_sharpe_0,80_e_esame_in_vigore": sh_ok and esame_ok,
                "2_miscela_75_25": bool(mm["sharpe_52"] >= mr["sharpe_52"] + 0.10 and mm["discesa_max"] >= mr["discesa_max"] - 0.03),
                "4_sopra_p95_controlli": bool(mesc[nome]["sharpe_variante"] > mesc[nome]["p95"]), "5_cancello0": bool(canc[nome]["passa"])}
        extra = {}
        if nome in ("A", "C"):
            cond["3_correlazione_con_F5_max_0,3"] = bool(corr_f5 <= 0.3)
        else:
            y = v.to_numpy()
            dif = y - btc
            X = np.column_stack([np.ones(len(btc)), btc])
            beta = np.linalg.lstsq(X, y, rcond=None)[0]
            u = y - X @ beta
            XtXi = np.linalg.inv(X.T @ X)
            Sg = (X * u[:, None]).T @ (X * u[:, None])
            for l in range(1, 5):
                G = (X[l:] * u[l:, None]).T @ (X[:-l] * u[:-l, None])
                Sg += (1 - l / 5) * (G + G.T)
            cov = XtXi @ Sg @ XtXi
            t_alfa = float(beta[0] / np.sqrt(cov[0, 0]))
            t_dif = nw_t(dif)
            extra = {"media_settimanale_B_meno_BTC": float(dif.mean()), "t_robusto_B_meno_BTC": t_dif, "alfa_settimanale": float(beta[0]), "beta_su_BTC": float(beta[1]), "t_robusto_alfa": t_alfa}
            cond["mercato_fermo_media_positiva_t_2"] = bool(dif.mean() > 0 and t_dif >= 2)
            cond["mercato_fermo_alfa_positivo_t_2"] = bool(beta[0] > 0 and t_alfa >= 2)
        conf[nome] = {"condizioni": cond, "promettente": bool(all(cond.values())),
                      "esame_in_vigore": {k: ivn[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")},
                      "miscela_75_25": {k: mm[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")},
                      "correlazione_con_F5": corr_f5, "percentile_controlli": mesc[nome]["percentile_della_variante"], **extra}
        esiti[nome] = "promettente" if conf[nome]["promettente"] else "non promettente"
    conf["F5"] = {"esame_in_vigore": {k: iv["F5"][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}}
    conf["opposto_di_A"] = {"correlazione_con_F5": float(np.corrcoef(ser["opposto_di_A"], rif)[0, 1])}
    for nome in Wtutti:
        rr = info[nome]
        mreg = {k: rr[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "spese_annue", "funding_annuo", "giro_medio", "composto_senza_settimana_migliore")}
        mreg["per_anno_composto"] = rr["per_anno_composto"]
        if nome in ("A", "B", "C"):
            mreg |= {"esame_in_vigore": {k: iv[nome][k] for k in ("esito", "probabilita", "t")}, "condizioni": conf[nome]["condizioni"], "percentile_controlli": mesc[nome]["percentile_della_variante"]}
        prove.registra(ID, nome, par[nome], scala, len(righe), mreg, esiti.get(nome, "riferimento"), note="solo sviluppo; oi_valore_fine/chiusura; settimane uguali per tutte", seme=SEME, commit=cm)
    prove.registra(ID, "controlli_rango_mescolato", {"giri": N_GIRI, "semi": f"{SEME}+i"}, scala, len(righe),
                   {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}, "riferimento", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello0": canc, "misure": info, "confronto": conf, "esiti": esiti,
                                                     "controlli": {n: {k: v for k, v in mesc[n].items() if k != "sharpe_controlli"} for n in mesc}}, indent=1, default=b.conv))
    for nome in ("A", "B", "C"):
        c = conf[nome]
        log(f"{nome} {esiti[nome]} {c['condizioni']} perc {c['percentile_controlli']:.0f} corrF5 {c['correlazione_con_F5']:.2f} t {c['esame_in_vigore']['t']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "prova"))
