"""Prova 247 (RR): l'inversione del residuo dal mercato fra le monete, a settimana come F5.
Regole in `DUECENTOQUARANTASETTESIMA.md` (commit dfc094e). Solo periodo di sviluppo (research/VAULT.md): nessun dato dopo il 31 dicembre 2024.
Motori importati senza cambiarli: 231 (conti, spese a limite, correlazione per rango), 232 (mescola), 189/196 (pesi, contesto), 224 e 205 (F5 + 20% Bitcoin).

Uso (dalla radice del repo):
  python3 -m research.programma7.duecentoquarantasettesima cancello   # fase 1: cancello 0, prima di ogni rendimento
  python3 -m research.programma7.duecentoquarantasettesima calcolo    # fase 2: rendimenti, esame, caso, confronto con F5, compagne
"""
from __future__ import annotations

import json
import math
import sys
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
from research.programma7 import centonovantaseiesima as p196
from research.programma7 import duecentotrentaduesima as m2
from research.programma7 import duecentotrentunesima as m
from research.programma7 import prima as pr
from research.programma7.centottantanovesima import pesi, pesi_g1, quota_comune
from research.programma7.duecentocinquesima import quota as quota_btc
from research.programma7.duecentoventiquattresima import riferimento_g1
from research.src import prove, vault

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantasettesima"
ID, SEME, GIRI = "duecentoquarantasettesima", 247, 200
PRIMO_LUNEDI = 18729                  # 12 aprile 2021: 98 giorni dopo il 4 gennaio 2021 (regole, sezione 3)
FIN_STIMA, FIN_SEGNALE = 90, 7        # stima sui 90 giorni da i-97 a i-8; segnale sugli ultimi 7 (A) o 3 (B) giorni
MIN_STIMA = 70
SCALA = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
PAR = {"A": {"segnale": "somma dei residui dal mercato, 7 giorni", "min_validi": 6}, "B": {"segnale": "somma dei residui dal mercato, 3 giorni", "min_validi": 3}}
PAR_COMUNE = {"stima": "regressione con intercetta di r su m, 90 giorni da i-97 a i-8 (minimo 70)", "verso": "short il quinto con il residuo piu' alto, long il piu' basso",
              "quinti": "entrata 20%, uscita oltre 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%", "esposizione": 2.0,
              "spese": "a limite 0,02% con candele a 1 ora, altrimenti mercato 0,05% + scarto", "primo_lunedi": PRIMO_LUNEDI, "caso_giri": GIRI}


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par | PAR_COMUNE if idv in PAR else par, SCALA, n, mis, esito, note=note, seme=SEME)


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


# ----------------------------------------------------------------------------- contesto e segnale
def contesto() -> dict:
    ctx = p196.contesto()                                   # pannello di sviluppo, ps, sigma_30, rendimenti giornalieri r, costi
    ps = ctx["ps"]
    righe = np.flatnonzero((ps["lunedi"] >= PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    assert int(ps["lunedi"][righe[0]]) == PRIMO_LUNEDI and int(ps["lunedi"][righe[-1]]) == m.ULTIMO_LUN, (int(ps["lunedi"][righe[-1]]), m.ULTIMO_LUN)
    ctx["righe"] = righe
    return ctx


def segnali(ctx) -> tuple:
    """(A, B): matrici [lunedi' x monete]; NaN dove il segnale non c'e'. Stima solo sui 90 giorni prima degli ultimi 7."""
    pan, ps, r = ctx["pan"], ctx["ps"], ctx["r"]
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), r.shape[1]
    A, B = np.full((nl, S), np.nan), np.full((nl, S), np.nan)
    for k in ctx["righe"]:
        L = int(ps["lunedi"][k])
        i = L - t0
        w = r[i - (FIN_STIMA + FIN_SEGNALE):i]                              # 97 righe: i-97 .. i-1
        giorni = np.arange(L - (FIN_STIMA + FIN_SEGNALE), L)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
        mk = np.nanmean(np.where(Ud & np.isfinite(w), w, np.nan), axis=1)    # media dell'universo del giorno
        we, me = w[:FIN_STIMA], mk[:FIN_STIMA]
        ok = np.isfinite(we) & np.isfinite(me)[:, None]
        n = ok.sum(0)
        mm, rr = np.where(ok, me[:, None], np.nan), np.where(ok, we, np.nan)
        mr, mmed = np.nanmean(rr, 0), np.nanmean(mm, 0)
        cov, var = np.nansum((rr - mr) * (mm - mmed), 0), np.nansum((mm - mmed) ** 2, 0)
        beta = np.where(var > 0, cov / var, np.nan)
        ws, ms = w[FIN_STIMA:], mk[FIN_STIMA:]
        oks = np.isfinite(ws) & np.isfinite(ms)[:, None]
        e = np.where(oks, (ws - mr) - beta * (ms[:, None] - mmed), np.nan)
        buono = (n >= MIN_STIMA) & np.isfinite(beta)
        A[k] = np.where(buono & (oks.sum(0) >= 6), np.nansum(e, 0), np.nan)
        B[k] = np.where(buono & (oks[-3:].sum(0) == 3), np.nansum(e[-3:], 0), np.nan)
    return A, B


def salta_settimane_corte(X, ctx):
    """Cancello 0, punto 1: sotto le 40 monete con il segnale dentro l'universo la settimana salta. Restituisce (X pulita, conteggi, settimane saltate)."""
    U, righe = ctx["ps"]["U"], ctx["righe"]
    n = (np.isfinite(X) & U).sum(1)
    X = X.copy()
    saltate = [int(k) for k in righe if n[k] < 40]
    for k in saltate:
        X[k] = np.nan
    return X, n[righe], saltate


# ----------------------------------------------------------------------------- fase 1: cancello 0
def media_rango(a, b, U, righe) -> float:
    return m.corr_rango(a[righe], b[righe], U[righe])


def cancello() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    ctx = contesto()
    ps, pan, righe, U = ctx["ps"], ctx["pan"], ctx["righe"], ctx["ps"]["U"]
    t0 = int(pan["t0"])
    A, B = segnali(ctx)
    lun = ps["lunedi"]
    out = {"commit": cm, "primo_lunedi": sc.data(int(lun[righe[0]])), "ultimo_lunedi": sc.data(int(lun[righe[-1]])), "lunedi": int(len(righe))}
    S7 = se.funding_7(pan, lun - t0)
    W5 = pesi(ctx, -S7)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(lun[k])]]
    C = pan["close"]
    idx = lun - t0
    with np.errstate(all="ignore"):
        r7 = np.where(idx[:, None] >= 8, C[np.maximum(idx - 1, 0)] / C[np.maximum(idx - 8, 0)] - 1, np.nan)
        r3 = np.where(idx[:, None] >= 8, C[np.maximum(idx - 1, 0)] / C[np.maximum(idx - 4, 0)] - 1, np.nan)
    A196, _ = p196.segnali(ctx)
    ferma = {}
    for v, X, ret, nome_ret in (("A", A, r7, "7 giorni"), ("B", B, r3, "3 giorni")):
        Xs, n_sig, saltate = salta_settimane_corte(X, ctx)
        W = pesi(ctx, -Xs)
        o = {"monete_con_segnale": {"min": int(n_sig.min()), "mediana": float(np.median(n_sig)), "max": int(n_sig.max())}, "settimane_sotto_40": len(saltate),
             "lunedi_saltati": [sc.data(int(lun[k])) for k in saltate], "monete_in_lista_mediana": float(np.median([(W[k] != 0).sum() for k in righe]))}
        qf5, qg1 = quota_comune(W, W5, righe), quota_comune(W, WG, righe)
        o["quota_stesso_lato_F5"] = qf5["stesso_lato"]["media"]
        o["quota_stesso_lato_G1"] = qg1["stesso_lato"]["media"]
        o["quota_stesso_lato_F5_massimo"], o["quota_stesso_lato_G1_massimo"] = qf5["stesso_lato"]["max"], qg1["stesso_lato"]["max"]
        o["quota_lunga_e_corta_F5"], o["quota_lunga_e_corta_G1"] = m.quota_lato(W[righe], W5[righe]), m.quota_lato(W[righe], WG[righe])
        o["quota_qualunque_lato_F5"] = qf5["qualunque_lato"]["media"]
        # segnali nel verso "long l'alto": F5 = -funding a 7 giorni, RR = -residuo (corr > 0: stessa direzione di F5)
        o["rango_con_segnale_F5"] = media_rango(-Xs, -S7, U, righe)
        o["rango_con_rendimento_grezzo_" + nome_ret.replace(" ", "_")] = media_rango(-Xs, -ret, U, righe)
        o["rango_con_196_A_scarto_tipico"] = media_rango(Xs, A196, U, righe)
        stop = []
        if max(o["quota_stesso_lato_F5"], o["quota_stesso_lato_G1"]) > 0.40:
            stop.append("quota sullo stesso lato sopra 40%")
        if abs(o["rango_con_segnale_F5"]) > 0.5:
            stop.append("rango con il segnale di F5 sopra 0,5 in valore assoluto")
        if abs(o["rango_con_rendimento_grezzo_" + nome_ret.replace(" ", "_")]) > 0.9:
            stop.append("rango con l'inversione grezza sopra 0,9 in valore assoluto")
        if o["rango_con_segnale_F5"] < -0.3:
            o["nota"] = "e' il contrario di F5"
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
        reg(f"{v}_cancello0", PAR[v], len(righe), {k: x for k, x in o.items() if k not in ("motivi", "lunedi_saltati")}, "FERMATA" if stop else "passato", "; ".join(stop))
        if stop:
            reg(v, PAR[v], 0, {}, "non_calcolata", "fermata dal cancello 0 prima di ogni rendimento")
        ferma[v] = bool(stop)
        print(f"[cancello {v}] segnale min/med {o['monete_con_segnale']['min']}/{o['monete_con_segnale']['mediana']:.0f}, sotto 40: {len(saltate)}; stesso lato F5 {100*o['quota_stesso_lato_F5']:.1f}% G1 {100*o['quota_stesso_lato_G1']:.1f}%; "
              f"rango F5 {o['rango_con_segnale_F5']:+.2f}, grezzo {o['rango_con_rendimento_grezzo_' + nome_ret.replace(' ', '_')]:+.2f}, 196A {o['rango_con_196_A_scarto_tipico']:+.2f}; {'FERMATA ' + str(stop) if stop else 'passa'}")
    out["rango_A_con_B"] = media_rango(-A, -B, U, righe)
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1, default=conv, ensure_ascii=False), encoding="utf-8")
    return 0


# ----------------------------------------------------------------------------- fase 2: rendimenti
def esegui(ctx, c, Xs):
    W = pesi(ctx, -Xs)[ctx["righe"][0]:ctx["righe"][-1] + 1]
    d = m.conto(W, c["R"], c["F"], c["costo"], c["dec"], c["simboli"])
    d.index = c["dec"]
    return W, d


def comp(x) -> float:
    return float(np.prod(1 + np.asarray(x, float)) - 1)


def disc(x) -> float:
    return m.disc(np.asarray(x, float))


def calcolo() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    canc = json.loads((RIS / "cancello.json").read_text())
    ctx = contesto()
    ps, pan, righe = ctx["ps"], ctx["pan"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    sl = slice(righe[0], righe[-1] + 1)
    c = {"dec": lg, "R": ps["R"][sl], "F": ps["F"][sl], "costo": ctx["costo"], "simboli": pan["simboli"], "sig": ctx["sig"][sl]}
    A, B = segnali(ctx)
    X = {"A": salta_settimane_corte(A, ctx)[0], "B": salta_settimane_corte(B, ctx)[0]}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    f5 = pd.read_csv(QUI.parent / "programma6" / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)["netto"]
    g1f = pd.read_csv(QUI / "risultati_prima" / "settimane_G1.csv.gz", index_col=0)["netto"]
    f5, g1f = f5[(f5.index >= lg[0]) & (f5.index <= lg[-1])], g1f[(g1f.index >= lg[0]) & (g1f.index <= lg[-1])]       # tagliate subito
    assert list(f5.index) == list(lg), "F5 non copre gli stessi lunedi'"
    vault.controlla_serie(f5, "settimane")
    qb = quota_btc(pan, pd.Index(lg), False)
    rif_btc = riferimento_g1(f5, qb)                                # 80% F5 + 20% Bitcoin, ribilanciato ogni lunedi'
    sett, dett, ris, W_ = {}, {}, {}, {}
    mazzo_comune = {"F5": m.sh(f5), "F5_composto": comp(f5), "F5_discesa": disc(f5), "rif_btc_sharpe": m.sh(rif_btc), "rif_btc_composto": comp(rif_btc), "rif_btc_discesa": disc(rif_btc)}
    # controllo del codice: spese a limite veloci contro quelle del motore ufficiale (una volta)
    primo_ok = next(v for v in X if not canc[v]["si_ferma"])
    W0, _ = esegui(ctx, c, X[primo_ok])
    ctl = m.controllo_veloce_spese(c, W0)
    reg("controllo_spese_veloci", {}, len(W0), {"differenza_max": ctl}, "passato" if ctl < 1e-9 else "ATTENZIONE")
    print(f"[controllo] spese veloci contro ufficiali: differenza max {ctl:.2e}")
    for v in ("A", "B"):
        if canc[v]["si_ferma"]:
            continue
        try:
            W, d = esegui(ctx, c, X[v])
            vault.controlla_serie(d["netto"], "settimane")
            x = d["netto"].to_numpy()
            eq = np.cumprod(1 + x)
            ianni = len(x) * 7 / 365.25
            comp_a = ast.per_anno_composto(d["netto"])
            imax = int(np.argmax(x))
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            mi = {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / ianni) - 1),
                  "sharpe_52": m.sh(d["netto"]), "discesa_max": disc(x), "per_anno_composto": comp_a, "anni_positivi": f"{sum(q > 0 for q in comp_a.values())}/{len(comp_a)}",
                  "spese_annue": float(d["spese"].mean() * 52), "funding_annuo": float(d["funding"].mean() * 52), "lordo_annuo": float(d["lordo"].mean() * 52),
                  "giro_medio": float(d["giro"].mean()), "costo_medio_per_giro": float(d["spese"].sum() / d["giro"].sum()), "settimane_senza_posizioni": int((d["monete"] == 0).sum()),
                  "settimana_migliore": sc.data(int(lg[imax])), "composto_senza_settimana_migliore": comp(np.delete(x, imax)), "composto_senza_2021": comp(x[anno != 2021]),
                  "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52)}
            for nome, rif in (("F5", f5), ("G1", g1f)):
                j = d.index.intersection(rif.index)
                y, z = d.loc[j, "netto"].to_numpy(), rif.loc[j].to_numpy()
                bb = np.polyfit(z, y, 1)
                res = y - (bb[0] * z + bb[1])
                mi[f"corr_{nome}"], mi[f"corr_{nome}_settimane"] = float(np.corrcoef(y, z)[0, 1]), int(len(j))
                mi[f"sharpe_dopo_{nome}"], mi[f"beta_su_{nome}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52)), float(bb[0])
                mi[f"t_alfa_{nome}"] = float(bb[1] / (res.std(ddof=2) / math.sqrt(len(j))))
            # confronto con F5 sugli stessi lunedi'
            mi["F5_stesse_settimane"] = {"rendimento_composto_annuo": float(np.prod(1 + f5.to_numpy()) ** (1 / ianni) - 1), "sharpe_52": m.sh(f5), "discesa_max": disc(f5)}
            peggiori = np.argsort(f5.to_numpy())[:10]
            mi["dieci_settimane_peggiori_di_F5"] = {"perdita_F5_somma": float(f5.to_numpy()[peggiori].sum()), "variante_somma": float(x[peggiori].sum()),
                                                    "variante_positive": int((x[peggiori] > 0).sum()), "date": [sc.data(int(lg[q])) for q in sorted(peggiori)]}
            # compagne: F5 con la variante (quote fisse 80/20 e 90/10) contro F5 sola e contro F5 + 20% Bitcoin
            comp_ = {"F5_sola": {"composto": comp(f5), "sharpe": m.sh(f5), "discesa": disc(f5)},
                     "F5_piu_20_btc": {"composto": comp(rif_btc), "sharpe": m.sh(rif_btc), "discesa": disc(rif_btc)}}
            for q in (0.20, 0.10):
                mx = (1 - q) * f5 + q * d["netto"]
                comp_[f"F5_{int(100 * (1 - q))}_{v}_{int(100 * q)}"] = {"composto": comp(mx), "sharpe": m.sh(mx), "discesa": disc(mx), "anni_positivi_composto": ast.per_anno_composto(mx)}
            for k_, mx in comp_.items():
                if k_.startswith("F5_8") or k_.startswith("F5_9"):
                    mx["batte_F5_sola"] = bool(mx["composto"] > comp_["F5_sola"]["composto"] and mx["sharpe"] > comp_["F5_sola"]["sharpe"])
                    mx["batte_F5_piu_20_btc"] = bool(mx["composto"] > comp_["F5_piu_20_btc"]["composto"] and mx["sharpe"] > comp_["F5_piu_20_btc"]["sharpe"])
                    mx["discesa_non_peggiore_di_entrambe"] = bool(mx["discesa"] >= comp_["F5_sola"]["discesa"] and mx["discesa"] >= comp_["F5_piu_20_btc"]["discesa"])
                    mx["conta"] = bool(mx["batte_F5_sola"] and mx["batte_F5_piu_20_btc"] and mx["discesa_non_peggiore_di_entrambe"])
            mi["compagne"] = comp_
            sett[v], dett[v], ris[v], W_[v] = d["netto"], d, mi, W
            print(f"[{v}] Sharpe {mi['sharpe_52']:.2f} annuo {100 * mi['rendimento_composto_annuo']:+.1f}% disc {100 * mi['discesa_max']:.1f}% anni {mi['anni_positivi']} corr F5 {mi['corr_F5']:+.2f} G1 {mi['corr_G1']:+.2f} "
                  f"senza migliore {100 * mi['composto_senza_settimana_migliore']:+.0f}%", flush=True)
        except Exception as e:  # noqa: BLE001
            reg(v, PAR[v], 0, {"errore": repr(e)}, "ERRORE", traceback.format_exc()[-400:])
            raise
    # ---------- il caso: segnale di ogni lunedi' rimescolato fra le monete valide, stesso motore, stessi costi
    for v in sett:
        E = np.isfinite(X[v]) & ps["U"] & np.isfinite(ctx["sig"]) & (ctx["sig"] > 0)
        sr = []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME + i)
            xm = m2.mescola(X[v], E, rng)
            _, si = esegui(ctx, c, xm)
            sr.append(m.sh(si["netto"]))
        ris[v]["caso"] = {"p95": float(np.percentile(sr, 95)), "mediana": float(np.median(sr)), "massimo": float(np.max(sr)),
                          "percentile_della_variante": float((np.array(sr) < ris[v]["sharpe_52"]).mean() * 100)}
        reg(f"{v}_a_caso", {"giri": GIRI, "semi": f"{SEME}+i"}, GIRI, ris[v]["caso"], "controllo")
        print(f"[{v}] a caso p95 {ris[v]['caso']['p95']:.2f} mediana {ris[v]['caso']['mediana']:.2f} percentile della variante {ris[v]['caso']['percentile_della_variante']:.0f}")
    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo] for n, s in serie_m.items()}
    nuove = {f"247 {k}": s for k, s in sett.items()}
    mis = {f"247 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    for v in sett:
        iv = ex["candidate"][f"247 {v}"]["in_vigore"]
        mi = ris[v]
        mi["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        mi["esame"]["gruppo"] = ex["candidate"][f"247 {v}"]["gruppo"]
        mi["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"247 {v}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        mi["esame"]["t_robusto"] = {k: iv[k] for k in iv if "robusto" in str(k)}
        cond = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "sopra_p95_del_caso": bool(mi["sharpe_52"] > mi["caso"]["p95"]),
                "corr_F5_sotto_0_3": bool(abs(mi["corr_F5"]) < 0.3), "regge_senza_settimana_migliore": bool(mi["composto_senza_settimana_migliore"] > 0)}
        mi["condizioni"], mi["promettente"] = cond, bool(all(cond.values()))
        sett[v].rename("netto").to_csv(RIS / f"settimane_{v}.csv.gz")
        dett[v].to_csv(RIS / f"conto_{v}.csv.gz")
        reg(v, PAR[v], mi["settimane"], {"sharpe_52": mi["sharpe_52"], "annuo": mi["rendimento_composto_annuo"], "discesa_max": mi["discesa_max"], "t": iv["t"], "p": iv["probabilita"],
                                          "per_anno": mi["per_anno_composto"], "corr_F5": mi["corr_F5"], "corr_G1": mi["corr_G1"], "sharpe_dopo_F5": mi["sharpe_dopo_F5"],
                                          "spese_annue": mi["spese_annue"], "funding_annuo": mi["funding_annuo"], "senza_settimana_migliore": mi["composto_senza_settimana_migliore"],
                                          "p95_caso": mi["caso"]["p95"]},
            iv["esito"] + ("; promettente" if mi["promettente"] else "; non promettente"), note="regole dfc094e; costi del motore ufficiale")
        print(f"[{v}] esame {iv['esito']} t {iv['t']:.2f} p {iv['probabilita']:.2f} | condizioni {cond} | promettente {mi['promettente']}")
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: x for k, x in ex.items() if k != "gruppi"}}, indent=1, default=conv), encoding="utf-8")
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "riferimenti": mazzo_comune, "controllo_spese": ctl, "varianti": ris}, indent=1, default=conv), encoding="utf-8")
    return 0


if __name__ == "__main__":
    try:
        fn = {"cancello": cancello, "calcolo": calcolo}[sys.argv[1]]
        raise SystemExit(fn())
    except SystemExit:
        raise
    except Exception as e:  # noqa: BLE001
        reg("errore", {"fase": sys.argv[1:]}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
