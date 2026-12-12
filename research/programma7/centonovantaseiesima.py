"""Prova 196 (CENTONOVANTASEIESIMA.md, regole d374ad7): la volatilita' propria delle monete, a settimana come F5.
A = scarto tipico dei residui della regressione sul mercato (30 giorni); B = Parkinson (massimo e minimo). Short l'alta, long la bassa.
Solo periodo di sviluppo (research/VAULT.md): dati con research/src/vault.py, nessuna serie oltre il 31 dicembre 2024.
Uso (dalla radice del repo): python3 -m research.programma7.centonovantaseiesima cancello | prova
Scrive in research/programma7/risultati_centonovantaseiesima/ e in research/trials/centonovantaseiesima.csv.
"""
from __future__ import annotations

import json, math, sys, time, traceback, warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7.centottantanovesima import commit, conv, composto_senza, pesi, pesi_g1, quota_comune

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantaseiesima"
ID, SEME = "centonovantaseiesima", 196
FINESTRA, MIN_VALIDI = 30, 25
INIZIO_LUNEDI = 18666            # 2021-02-08: primo lunedi' con 30 giorni di storia dal 4 gennaio 2021 (lettura 1 in VERIFICA/RISULTATI)


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    C = pan["close"]
    with np.errstate(all="ignore"):
        r = C[1:] / C[:-1] - 1
    r = np.vstack([np.full((1, C.shape[1]), np.nan), r])
    r[~np.isfinite(r)] = np.nan
    righe = np.flatnonzero((ps["lunedi"] >= INIZIO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "r": r, "righe": righe, "costo": sc.costi_moneta(ps["simboli"])}


def segnali(ctx, ddof=1):
    """(A, B): matrici [lunedi' x monete]; NaN dove il segnale non c'e'. Solo righe fino alla domenica prima."""
    from research.programma7 import prima as pr
    pan, ps, r = ctx["pan"], ctx["ps"], ctx["r"]
    H, Lw = pan["high"], pan["low"]
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), r.shape[1]
    A = np.full((nl, S), np.nan)
    B = np.full((nl, S), np.nan)
    for k in ctx["righe"]:
        L = int(ps["lunedi"][k])
        i = L - t0
        w = r[i - FINESTRA:i]
        giorni = np.arange(L - FINESTRA, L)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
        with np.errstate(all="ignore"):
            m = np.nanmean(np.where(Ud & np.isfinite(w), w, np.nan), axis=1)
            ok = np.isfinite(w) & np.isfinite(m)[:, None]
            n = ok.sum(0)
            mm = np.where(ok, m[:, None], np.nan)
            rr = np.where(ok, w, np.nan)
            mr, mmed = np.nanmean(rr, 0), np.nanmean(mm, 0)
            cov = np.nansum((rr - mr) * (mm - mmed), 0)
            var = np.nansum((mm - mmed) ** 2, 0)
            beta = np.where(var > 0, cov / var, np.nan)
            res = (rr - mr) - beta * (mm - mmed)          # residuo r - a - b m (a = mr - b mmed)
            ssq = np.nansum(res ** 2, 0)
            sd = np.sqrt(ssq / (n - ddof))
            A[k] = np.where(n >= MIN_VALIDI, sd, np.nan)
            h, l = H[i - FINESTRA:i], Lw[i - FINESTRA:i]
            v = np.isfinite(h) & np.isfinite(l) & (l > 0) & (h >= l)
            q = np.where(v, np.log(np.where(v, h, 1) / np.where(v, l, 1)) ** 2, np.nan)
            nb = v.sum(0)
            B[k] = np.where(nb >= MIN_VALIDI, np.sqrt(np.nanmean(q, 0) / (4 * math.log(2))), np.nan)
    return A, B


def quota_short(Wx, Wy, righe) -> dict:
    """Quota dei corti di X che sono corti anche in Y, per lunedi' (descrittivo)."""
    q = []
    for k in righe:
        sx, sy = Wx[k] < 0, Wy[k] < 0
        if sx.sum() and sy.sum():
            q.append((sx & sy).sum() / sx.sum())
    q = np.array(q)
    return {"lunedi": int(len(q)), "media": float(q.mean()), "mediana": float(np.median(q)), "max": float(q.max())}


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, r, pan = ctx["ps"], ctx["righe"], ctx["r"], ctx["pan"]
    A, B = segnali(ctx)
    U = ps["U"]
    nA, nB, nU = (np.isfinite(A[righe]) & U[righe]).sum(1), (np.isfinite(B[righe]) & U[righe]).sum(1), U[righe].sum(1)
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "monete_con_segnale_A": {"min": int(nA.min()), "mediana": float(np.median(nA)), "max": int(nA.max())},
           "monete_con_segnale_B": {"min": int(nB.min()), "mediana": float(np.median(nB)), "max": int(nB.max())},
           "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())},
           "lunedi_con_meno_di_20_monete_A": int((nA < 20).sum()), "lunedi_con_meno_di_20_monete_B": int((nB < 20).sum())}
    S7 = se.funding_7(pan, ps["lunedi"] - pan["t0"])
    # beta a 90 giorni sul Bitcoin (minimo 60 giorni validi)
    jb = ps["simboli"].index("BTCUSDT")
    beta90 = np.full(A.shape, np.nan)
    for k in righe:
        i = int(ps["lunedi"][k]) - int(pan["t0"])
        w = r[i - 90:i]
        b = w[:, jb]
        ok = np.isfinite(w) & np.isfinite(b)[:, None]
        n = ok.sum(0)
        with np.errstate(all="ignore"):
            bb, ww = np.where(ok, b[:, None], np.nan), np.where(ok, w, np.nan)
            cv = np.nansum((ww - np.nanmean(ww, 0)) * (bb - np.nanmean(bb, 0)), 0)
            vv = np.nansum((bb - np.nanmean(bb, 0)) ** 2, 0)
            beta90[k] = np.where((n >= 60) & (vv > 0), cv / vv, np.nan)
    def rango(X, Y):
        c = [pd.Series(np.where(U[k], X[k], np.nan)).corr(pd.Series(np.where(U[k], Y[k], np.nan)), method="spearman") for k in righe]
        return float(np.nanmean(c))
    out["correlazione_rango_media"] = {"A_con_funding7": rango(A, S7), "B_con_funding7": rango(B, S7), "A_con_beta90_btc": rango(A, beta90), "B_con_beta90_btc": rango(B, beta90), "A_con_B": rango(A, B)}
    W5, WA, WB = pesi(ctx, -S7), pesi(ctx, -A), pesi(ctx, -B)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    out["monete_in_lista"] = {n: float(np.median([(W[k] != 0).sum() for k in righe])) for n, W in (("A", WA), ("B", WB), ("F5", W5), ("G1", WG))}
    out["quota_in_comune"] = {f"{x}_con_{y}": quota_comune(Wx, Wy, righe) for x, Wx in (("A", WA), ("B", WB)) for y, Wy in (("F5", W5), ("G1", WG))}
    out["quota_in_comune"]["A_con_B"] = quota_comune(WA, WB, righe)
    out["quota_dello_short_gia_short_in_F5"] = {"A": quota_short(WA, W5, righe), "B": quota_short(WB, W5, righe)}
    out["si_ferma"] = bool(any(v["qualunque_lato"]["media"] > 0.6 for k, v in out["quota_in_comune"].items() if k != "A_con_B"))
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; segnale A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}; si ferma: {out['si_ferma']}")
    print("[cancello] rango", {k: round(v, 3) for k, v in out["correlazione_rango_media"].items()})
    for k, v in out["quota_in_comune"].items():
        print(f"[cancello] {k}: qualunque lato media {100 * v['qualunque_lato']['media']:.0f}% (max {100 * v['qualunque_lato']['max']:.0f}%, sopra 60%: {v['qualunque_lato']['lunedi_sopra_60']}/{v['lunedi']}), stesso lato {100 * v['stesso_lato']['media']:.0f}%")
    print("[cancello] short gia' short in F5:", {k: round(v["media"], 3) for k, v in out["quota_dello_short_gia_short_in_F5"].items()})
    return out



def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A, B = segnali(ctx)
    punteggi = {"A": -A, "B": -B}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra": FINESTRA, "min_validi": MIN_VALIDI, "segno": "short la volatilita' alta, long la bassa", "quinti": "entrata 20%, uscita sotto 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno",
                  "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A scarto tipico dei residui sul mercato"},
           "B": par_comune | {"variante": "B Parkinson (massimo e minimo)"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}        # tagliate subito: nessun dato del periodo chiuso
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        try:
            W = pesi(ctx, punteggi[nome])[righe[0]:righe[-1] + 1]
            R, F = ps["R"][righe[0]:righe[-1] + 1], ps["F"][righe[0]:righe[-1] + 1]
            c = te.conto(W, R, F, ctx["costo"])
            c.index = lg
            sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, lg, ps["simboli"], ctx["costo"], ore_di=ore)
            c["spese_mercato"] = c["spese"]
            c["spese"] = sp
            c["netto"] = c["lordo"] - c["spese"] - c["funding"]
            vault.controlla_serie(c["netto"], "settimane")
            x = c["netto"].to_numpy()
            sd = x.std(ddof=1)
            eq = np.cumprod(1 + x)
            anni_tot = len(x) * 7 / 365.25
            comp = ast.per_anno_composto(c["netto"])
            i_max = int(np.argmax(x))
            senza21 = x[anno != 2021]
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            m = {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
                 "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "discesa_max_fine_settimana": float((eq / np.maximum.accumulate(eq) - 1).min()),
                 "per_anno_composto": comp, "per_anno_somma": ast.per_anno(c["netto"]), "anni_positivi": f"{sum(v > 0 for v in comp.values())}/{len(comp)}",
                 "spese_annue_punti": float(c["spese"].mean() * 52), "spese_mercato_annue_punti": float(c["spese_mercato"].mean() * 52),
                 "funding_annuo_punti": float(c["funding"].mean() * 52), "lordo_annuo_punti": float(c["lordo"].mean() * 52),
                 "giro_medio_settimana": float(c["giro"].mean()), "costo_medio_per_unita_di_giro": float(c["spese"].sum() / c["giro"].sum()),
                 "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean()), "settimane_senza_posizioni": int((c["monete"] == 0).sum()),
                 "composto_senza_settimana_migliore": composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
                 "composto_senza_2021": float(np.prod(1 + senza21) - 1), "composto_senza_settimana_migliore_e_senza_2021": float(np.prod(1 + np.delete(x, i_max)[np.delete(anno, i_max) != 2021]) - 1),
                 "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52),
                 "ordini": {"variazioni": n_tot, "eseguite_con_il_limite": n_lim, "senza_candele_a_1_ora": n_senza}}
            for k in ("F5", "G1"):
                j = c["netto"].index.intersection(rif[k].index)
                y, z = c.loc[j, "netto"].to_numpy(), rif[k].loc[j].to_numpy()
                bb = np.polyfit(z, y, 1)
                res = y - (bb[0] * z + bb[1])
                se_ = res.std(ddof=2) / math.sqrt(len(j))
                m[f"corr_{k}"] = float(np.corrcoef(y, z)[0, 1])
                m[f"corr_{k}_settimane"] = int(len(j))
                m[f"sharpe_dopo_{k}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52))
                m[f"t_intercetta_{k}"] = float(bb[1] / se_)
                m[f"beta_su_{k}"] = float(bb[0])
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo (come le prove 184-187) ----------
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"196 {k}": v for k, v in sett.items()}
    mis = {f"196 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"196 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"196 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"196 {nome}"]["gruppo"]
        regge = m["composto_senza_settimana_migliore"] > 0
        prom = iv["esito"] == "PROMETTENTE" and abs(m["corr_F5"]) < 0.3 and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3), "regge_senza_settimana_migliore": bool(regge)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole d374ad7; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello": {k: cg[k] for k in ("lunedi", "primo_lunedi", "ultimo_lunedi")}, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | promettente {m['promettente']}")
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
