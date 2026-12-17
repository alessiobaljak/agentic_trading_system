"""Prova 246 (DUECENTOQUARANTASEIESIMA.md, regole dfc094e): la variabilita' del volume scambiato fra le monete, a settimana come F5.
A = coefficiente di variazione a 90 giorni di quote_volume; B = deviazione standard di ln(quote_volume) a 30 giorni. Short l'alta, long la bassa.
Solo periodo di sviluppo (research/VAULT.md). Motore, pesi e spese importati dalle prove 189 e 196, non modificati.
Uso (dalla radice del repo): python3 -m research.programma7.duecentoquarantaseiesima cancello | prova
"""
from __future__ import annotations

import json, math, sys, time, traceback, warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centonovantaseiesima as p196
from research.programma7.centottantanovesima import commit, conv, composto_senza, pesi, pesi_g1, quota_comune

warnings.filterwarnings("ignore", category=RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoquarantaseiesima"
ID, SEME = "duecentoquarantaseiesima", 246
PRIMO_LUNEDI = 18722            # 2021-04-05
GIRI = 200
MIN_MONETE_LUNEDI = 40
CFG = {"A": (90, 70), "B": (30, 25)}          # (finestra, minimo giorni validi)


def contesto():
    ctx = p196.contesto()
    ps = ctx["ps"]
    ctx["righe"] = np.flatnonzero((ps["lunedi"] >= PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= __import__("research.src.vault", fromlist=["x"]).GIORNO_FINE))
    assert ctx["righe"][0] + len(ctx["righe"]) - 1 == ctx["righe"][-1]
    return ctx


def segnali(ctx):
    """(A, B, livello): matrici [lunedi' x monete], NaN dove manca. Solo giorni fino alla domenica prima, solo volume > 0."""
    pan, ps = ctx["pan"], ctx["ps"]
    Q = pan["quote_volume"].astype(float)
    t0 = int(pan["t0"])
    nl, S = len(ps["lunedi"]), Q.shape[1]
    A, B, LV = (np.full((nl, S), np.nan) for _ in range(3))
    for k in ctx["righe"]:
        i = int(ps["lunedi"][k]) - t0
        w90 = Q[i - 90:i]
        v = np.isfinite(w90) & (w90 > 0)
        n = v.sum(0)
        x = np.where(v, w90, np.nan)
        with np.errstate(all="ignore"):
            cv = np.nanstd(x, axis=0, ddof=1) / np.nanmean(x, axis=0)
        A[k] = np.where(n >= 70, cv, np.nan)
        w30 = Q[i - 30:i]
        v = np.isfinite(w30) & (w30 > 0)
        n = v.sum(0)
        lx = np.where(v, np.log(np.where(v, w30, 1.0)), np.nan)
        with np.errstate(all="ignore"):
            B[k] = np.where(n >= 25, np.nanstd(lx, axis=0, ddof=1), np.nan)
            LV[k] = np.where(n >= 25, np.nanmean(lx, axis=0), np.nan)
    # settimane con meno di 40 monete con il segnale nell'universo: il segnale diventa NaN (la settimana salta)
    saltate = {}
    for nome, M in (("A", A), ("B", B)):
        for k in ctx["righe"]:
            nn = int((np.isfinite(M[k]) & ps["U"][k]).sum())
            if nn < MIN_MONETE_LUNEDI:
                M[k] = np.nan
                saltate.setdefault(nome, []).append((int(ps["lunedi"][k]), nn))
    return A, B, LV, saltate


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe, pan = ctx["ps"], ctx["righe"], ctx["pan"]
    A, B, LV, saltate = segnali(ctx)
    U = ps["U"]
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "lettura_1_t0_pannello": sc.data(int(pan["t0"])), "primo_lunedi_giorno": int(ps["lunedi"][righe[0]])}
    # le monete contate PRIMA di saltare: ricalcolo senza il taglio
    for nome, M in (("A", A), ("B", B)):
        n = (np.isfinite(M[righe]) & U[righe]).sum(1)
        out[f"monete_con_segnale_{nome}"] = {"min": int(n.min()), "mediana": float(np.median(n)), "max": int(n.max())}
        out[f"settimane_saltate_{nome}"] = saltate.get(nome, [])
    nU = U[righe].sum(1)
    out["universo"] = {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())}
    S7 = se.funding_7(pan, ps["lunedi"] - pan["t0"])
    sig = ctx["sig"]
    A196, _B196 = p196.segnali(ctx)

    def rango(X, Y):
        c = [pd.Series(np.where(U[k], X[k], np.nan)).corr(pd.Series(np.where(U[k], Y[k], np.nan)), method="spearman") for k in righe]
        return float(np.nanmean(c))
    sg = {"A": A, "B": B}
    out["correlazione_rango_media"] = {}
    for n, M in sg.items():
        out["correlazione_rango_media"].update({f"{n}_con_funding7_F5": rango(M, S7), f"{n}_con_livello_ln_volume_30": rango(M, LV), f"{n}_con_sigma30": rango(M, sig), f"{n}_con_196A": rango(M, A196)})
    out["correlazione_rango_media"]["A_con_B"] = rango(A, B)
    W5 = pesi(ctx, -S7)
    giorni, Wg = pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    WV = {n: pesi(ctx, -M) for n, M in sg.items()}
    out["monete_in_lista"] = {n: float(np.median([(W[k] != 0).sum() for k in righe])) for n, W in (("A", WV["A"]), ("B", WV["B"]), ("F5", W5), ("G1", WG))}
    out["quota_in_comune"] = {f"{x}_con_{y}": quota_comune(WV[x], Wy, righe) for x in ("A", "B") for y, Wy in (("F5", W5), ("G1", WG))}
    ferma = {}
    for n in ("A", "B"):
        cr = out["correlazione_rango_media"]
        motivi = []
        for y in ("F5", "G1"):
            q = out["quota_in_comune"][f"{n}_con_{y}"]["stesso_lato"]["media"]
            if q > 0.40:
                motivi.append(f"stesso lato di {y} {100 * q:.0f}% sopra 40%")
        if abs(cr[f"{n}_con_funding7_F5"]) > 0.5:
            motivi.append(f"rango con F5 {cr[f'{n}_con_funding7_F5']:+.2f}")
        if abs(cr[f"{n}_con_livello_ln_volume_30"]) > 0.7:
            motivi.append(f"rango con il livello del volume {cr[f'{n}_con_livello_ln_volume_30']:+.2f} sopra 0,7")
        if abs(cr[f"{n}_con_sigma30"]) > 0.8:
            motivi.append(f"rango con la volatilita' {cr[f'{n}_con_sigma30']:+.2f} sopra 0,8")
        ferma[n] = motivi
        if cr[f"{n}_con_funding7_F5"] < -0.3:
            out.setdefault("contrario_di_F5", []).append(n)
    out["si_ferma"] = ferma
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']} t0 pannello {out['lettura_1_t0_pannello']}; monete A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}; saltate A {len(out['settimane_saltate_A'])} B {len(out['settimane_saltate_B'])}")
    print("[cancello] rango", {k: round(v, 3) for k, v in out["correlazione_rango_media"].items()})
    for k, v in out["quota_in_comune"].items():
        print(f"[cancello] {k}: qualunque lato {100 * v['qualunque_lato']['media']:.0f}%, stesso lato {100 * v['stesso_lato']['media']:.0f}% (max {100 * v['stesso_lato']['max']:.0f}%)")
    print("[cancello] si ferma:", ferma)
    return out


def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.programma7.duecentocinquesima import quota
    from research.programma7.duecentoventiquattresima import sharpe as sh, disc, comp, anni_neg, riferimento_g1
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

    A, B, _LV, _s = segnali(ctx)
    sig_ = {"A": A, "B": B}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"segno": "short la variabilita' alta del volume, long la bassa", "quinti": "entrata 20%, uscita oltre 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno", "giri_caso": GIRI,
                  "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A coefficiente di variazione a 90 giorni (minimo 70 giorni)"},
           "B": par_comune | {"variante": "B deviazione standard di ln(volume) a 30 giorni (minimo 25 giorni)"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    ult = vault.GIORNO_FINE - 6

    def leggi(f):
        x = pd.read_csv(QUI.parent / f, index_col=0)["netto"]
        return x[(x.index >= lg[0]) & (x.index <= ult)]          # tagliata subito: nessun dato del periodo chiuso
    rif = {"F5": leggi("programma6/risultati_controllo_parita/settimane_F5.csv.gz"), "G1": leggi("programma7/risultati_prima/settimane_G1.csv.gz")}
    for x in rif.values():
        vault.controlla_serie(x, "settimane")
        assert all(d in x.index for d in lg), "settimane di riferimento mancanti"
    f5 = rif["F5"].loc[lg].astype(float)
    qd = quota(vault.pannello_sviluppo(), pd.Index(lg), False)
    btc_rif = riferimento_g1(f5, qd)
    sett, dett, ris = {}, {}, {}
    W_var = {}
    ferme = cg["si_ferma"]

    def conto(W, lordo_solo=False):
        R, F = ps["R"][righe[0]:righe[-1] + 1], ps["F"][righe[0]:righe[-1] + 1]
        c = te.conto(W, R, F, ctx["costo"])
        c.index = lg
        sp, n_tot, n_lim, n_senza = cs.spese_a_limite(W, R, lg, ps["simboli"], ctx["costo"], ore_di=ore)
        c["spese_mercato"] = c["spese"]
        c["spese"] = sp
        c["netto"] = c["lordo"] - c["spese"] - c["funding"]
        return c, (n_tot, n_lim, n_senza)

    for nome in ("A", "B"):
        if ferme[nome]:
            prove.registra(ID, nome, par[nome], scala, 0, {"cancello": ferme[nome]}, "FERMATA al cancello 0", note="; ".join(ferme[nome]), seme=SEME, commit=cm)
            print(f"[{nome}] fermata dal cancello 0: {ferme[nome]}", flush=True)
            continue
        try:
            W = pesi(ctx, -sig_[nome])[righe[0]:righe[-1] + 1]
            W_var[nome] = W
            c, (n_tot, n_lim, n_senza) = conto(W)
            vault.controlla_serie(c["netto"], "settimane")
            x = c["netto"].to_numpy()
            sd = x.std(ddof=1)
            eq = np.cumprod(1 + x)
            anni_tot = len(x) * 7 / 365.25
            cmp_ = ast.per_anno_composto(c["netto"])
            i_max = int(np.argmax(x))
            b_ = np.polyfit(btc.to_numpy(), x, 1)
            m = {"settimane": int(len(x)), "rendimento_composto_totale": float(eq[-1] - 1), "rendimento_composto_annuo": float(eq[-1] ** (1 / anni_tot) - 1),
                 "sharpe_52": float(x.mean() / sd * math.sqrt(52)) if sd > 0 else 0.0, "discesa_max_fine_settimana": float((eq / np.maximum.accumulate(eq) - 1).min()),
                 "per_anno_composto": cmp_, "anni_positivi": f"{sum(v > 0 for v in cmp_.values())}/{len(cmp_)}",
                 "spese_annue_punti": float(c["spese"].mean() * 52), "spese_mercato_annue_punti": float(c["spese_mercato"].mean() * 52),
                 "funding_annuo_punti": float(c["funding"].mean() * 52), "lordo_annuo_punti": float(c["lordo"].mean() * 52),
                 "giro_medio_settimana": float(c["giro"].mean()), "costo_medio_per_unita_di_giro": float(c["spese"].sum() / c["giro"].sum()),
                 "monete_medie_aperte": float(c["monete"][c["monete"] > 0].mean()), "settimane_senza_posizioni": int((c["monete"] == 0).sum()),
                 "composto_senza_settimana_migliore": composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
                 "composto_senza_2021": float(np.prod(1 + x[anno != 2021]) - 1),
                 "beta_btc": float(b_[0]), "extra_btc_annuo": float(b_[1] * 52),
                 "ordini": {"variazioni": n_tot, "eseguite_con_il_limite": n_lim, "senza_candele_a_1_ora": n_senza}}
            for k in ("F5", "G1"):
                z = rif[k].loc[lg].to_numpy(float)
                bb = np.polyfit(z, x, 1)
                res = x - (bb[0] * z + bb[1])
                se_ = res.std(ddof=2) / math.sqrt(len(x))
                m[f"corr_{k}"] = float(np.corrcoef(x, z)[0, 1])
                m[f"sharpe_dopo_{k}"] = float(bb[1] / res.std(ddof=2) * math.sqrt(52))
                m[f"t_intercetta_{k}"] = float(bb[1] / se_)
                m[f"beta_su_{k}"] = float(bb[0])
            # contro F5 sugli stessi lunedi'
            fx = f5.to_numpy()
            m["F5_stessi_lunedi"] = {"annuo": float(np.prod(1 + fx) ** (1 / anni_tot) - 1), "sharpe_52": sh(fx), "discesa": disc(fx), "per_anno": ast.per_anno_composto(f5)}
            peg = np.argsort(fx)[:10]
            m["10_settimane_peggiori_F5"] = {"F5_somma": float(fx[peg].sum()), "variante_somma": float(x[peg].sum()), "variante_positive": int((x[peg] > 0).sum())}
            # compagne
            mb = {}
            for tag, kf in (("come_224", 1.0), ("F5_al_300", 1.5)):
                bF = kf * f5
                rb = riferimento_g1(bF, qd)
                for qv in (0.2, 0.1):
                    mix = (1 - qv) * bF + qv * pd.Series(x, index=lg)
                    mb[f"{tag}_{int(qv * 100)}"] = {"composto": comp(mix), "discesa": disc(mix), "sharpe": sh(mix), "anni_neg": anni_neg(mix),
                                                    "F5_composto": comp(bF), "F5_discesa": disc(bF), "F5_sharpe": sh(bF),
                                                    "rif_btc_composto": comp(rb), "rif_btc_discesa": disc(rb), "rif_btc_sharpe": sh(rb)}
                    r = mb[f"{tag}_{int(qv * 100)}"]
                    r["batte_entrambe"] = bool(r["composto"] > max(r["F5_composto"], r["rif_btc_composto"]) and r["sharpe"] > max(r["F5_sharpe"], r["rif_btc_sharpe"]))
                    r["discesa_non_peggiore"] = bool(r["discesa"] >= max(r["F5_discesa"], r["rif_btc_discesa"]) - 1e-12)
                    r["compagna"] = bool(r["batte_entrambe"] and r["discesa_non_peggiore"])
            m["compagne"] = mb
            sett[nome], dett[nome], ris[nome] = c["netto"], c, m
            print(f"[{nome}] {time.time() - t0:.0f}s sharpe {m['sharpe_52']:.2f} annuo {100 * m['rendimento_composto_annuo']:+.1f}% disc {100 * m['discesa_max_fine_settimana']:.1f}% corr F5 {m['corr_F5']:+.2f} G1 {m['corr_G1']:+.2f}", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
            traceback.print_exc()
    if not sett:
        return 1
    # ---------- contro il caso: il segnale di ogni lunedi' rimescolato fra le monete valide ----------
    U = ps["U"]
    for nome in sett:
        sharpes = []
        for i in range(GIRI):
            rng = np.random.default_rng(SEME + i)
            M = sig_[nome].copy()
            for k in righe:
                idx = np.flatnonzero(np.isfinite(M[k]) & U[k])
                if len(idx) > 1:
                    M[k, idx] = M[k, rng.permutation(idx)]
            W = pesi(ctx, -M)[righe[0]:righe[-1] + 1]
            c, _ = conto(W)
            sharpes.append(sh(c["netto"].to_numpy(float)))
            if i == 0:
                print(f"[caso {nome}] un giro {time.time() - t0:.0f}s", flush=True)
        sharpes = np.array(sharpes)
        ris[nome]["caso"] = {"giri": GIRI, "p50": float(np.percentile(sharpes, 50)), "p95": float(np.percentile(sharpes, 95)), "max": float(sharpes.max()),
                             "quota_giri_sotto_il_vero": float((sharpes < ris[nome]["sharpe_52"]).mean()), "sopra_p95": bool(ris[nome]["sharpe_52"] > np.percentile(sharpes, 95))}
        print(f"[caso {nome}] {time.time() - t0:.0f}s vero {ris[nome]['sharpe_52']:.2f} p95 {ris[nome]['caso']['p95']:.2f}", flush=True)
    # ---------- esame in vigore, mazzo tagliato al periodo di sviluppo ----------
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ult] for n, s in serie_m.items()}
    nuove = {f"246 {k}": v for k, v in sett.items()}
    mis = {f"246 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"246 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"246 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"246 {nome}"]["gruppo"]
        m["esame"]["t_robusto_dichiarato"] = {k: v for k, v in iv.items() if "rob" in k.lower()}
        regge = m["composto_senza_settimana_migliore"] > 0
        prom = iv["esito"] == "PROMETTENTE" and m["caso"]["sopra_p95"] and abs(m["corr_F5"]) < 0.3 and regge
        m["promettente"] = bool(prom)
        m["condizioni"] = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "sopra_p95_caso": m["caso"]["sopra_p95"], "corr_F5_sotto_0_3": bool(abs(m["corr_F5"]) < 0.3), "regge_senza_settimana_migliore": bool(regge)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"conto_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["settimane"],
                       {"sharpe_52": m["sharpe_52"], "annuo": m["rendimento_composto_annuo"], "discesa_max": m["discesa_max_fine_settimana"], "t": iv["t"], "p": iv["probabilita"],
                        "per_anno": m["per_anno_composto"], "corr_F5": m["corr_F5"], "corr_G1": m["corr_G1"], "sharpe_dopo_F5": m["sharpe_dopo_F5"], "caso_p95": m["caso"]["p95"],
                        "spese_annue": m["spese_annue_punti"], "funding_annuo": m["funding_annuo_punti"], "senza_settimana_migliore": m["composto_senza_settimana_migliore"]},
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole dfc094e; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "cancello": {k: cg[k] for k in ("lunedi", "primo_lunedi", "ultimo_lunedi")}, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | caso {m['caso']['sopra_p95']} | senza migliore {100 * m['composto_senza_settimana_migliore']:+.0f}% | promettente {m['promettente']}")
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
