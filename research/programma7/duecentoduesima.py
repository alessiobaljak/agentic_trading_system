"""Prova 202 (DUECENTODUESIMA.md, regole b75b8d9): il rendimento per fascia oraria fra le monete, a settimana come F5.
A = ore piene (lunedi'-venerdi', 13:00-21:00 UTC), long l'alto; B = fine settimana (sabato e domenica), short l'alto. 28 giorni, quinti, pesi di F5.
Solo periodo di sviluppo (research/VAULT.md): ore con research/src/vault.py, nessuna serie oltre il 31 dicembre 2024.

Uso (dalla radice del repo, con PYTHONPATH=.):
  python3 -m research.programma7.duecentoduesima cancello   # cancello 0 (liste e segnali, mai rendimenti dei lunedi')
  python3 -m research.programma7.duecentoduesima prova      # le due varianti A e B, l'esame e i criteri (rifiuta se il cancello si ferma)
Scrive in research/programma7/risultati_duecentoduesima/ e in research/trials/duecentoduesima.csv.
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

from research.programma7 import centottantanovesima as c189      # solo funzioni di calcolo (pesi, pesi_g1, quota_comune, composto_senza)

warnings.filterwarnings("ignore", category=RuntimeWarning)

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoduesima"
ID, SEME = "duecentoduesima", 202
GIORNI, ORE_FIN, SOGLIA = 28, 28 * 24, 0.90
INIZIO_LUNEDI = 18659            # 2021-02-01 (lettura 1 in VERIFICA.md)
ORE_PIENE = range(13, 21)        # candele che cominciano alle 13..20 UTC = 13:00-21:00 (lettura 2)
MIN_MONETE = 40
commit, conv = c189.commit, c189.conv


def contesto():
    from research.programma6 import ottava as ot, seconda as sc, terza as te
    from research.src import vault
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    righe = np.flatnonzero((ps["lunedi"] >= INIZIO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    return {"pan": pan, "ps": ps, "sig": sig, "righe": righe, "lun": lun, "costo": sc.costi_moneta(ps["simboli"])}


def rendimenti_orari(ctx, ore):
    """Matrice [ora x moneta] dei rendimenti orari log(chiusura/chiusura dell'ora prima), NaN dove manca una delle due; righe da H0."""
    from research.src import vault
    ps = ctx["ps"]
    righe = ctx["righe"]
    H0 = (int(ps["lunedi"][righe[0]]) - GIORNI) * 24 - 1
    H1 = vault.ORA_FINE
    S = len(ps["simboli"])
    usate = np.flatnonzero(ps["U"][righe].any(0))
    C = np.full((H1 - H0, S), np.nan)
    for j in usate:
        o = ore(ps["simboli"][j])
        if len(o) == 0:
            continue
        o = o[(o.index >= H0) & (o.index < H1)]
        C[o.index.to_numpy() - H0, j] = o["close"].to_numpy(dtype=float)
    with np.errstate(all="ignore"):
        r = np.log(C[1:] / C[:-1])                  # riga i = ora H0+1+i
    r[~np.isfinite(r)] = np.nan
    return r, H0 + 1


def segnali(ctx, ore, ore_piene=ORE_PIENE):
    """(A, B, T, NA, NB): [lunedi' x monete] solo per le monete dell'universo del lunedi'; NaN dove la fascia ha meno del 90% delle ore."""
    ps = ctx["ps"]
    r, h0 = rendimenti_orari(ctx, ore)
    nl, S = len(ps["lunedi"]), r.shape[1]
    A, B, T = (np.full((nl, S), np.nan) for _ in range(3))
    NA, NB = np.zeros((nl, S), dtype=int), np.zeros((nl, S), dtype=int)
    for k in ctx["righe"]:
        L = int(ps["lunedi"][k])
        ore_f = np.arange(L * 24 - ORE_FIN, L * 24)            # le 672 ore fino alla domenica 23:00 (ora L*24-1): ultimo rendimento = chiusura delle 00:00 del lunedi'
        dow = ((ore_f // 24) + 3) % 7                          # 0 = lunedi' (il giorno 0 dall'epoca e' un giovedi')
        hod = ore_f % 24
        mA = (dow <= 4) & np.isin(hod, list(ore_piene))
        mB = dow >= 5
        w = r[ore_f - h0]
        u = np.flatnonzero(ps["U"][k])
        for m, M, N, soglia in ((mA, A, NA, mA.sum()), (mB, B, NB, mB.sum())):
            x = w[m][:, u]
            n = np.isfinite(x).sum(0)
            M[k, u] = np.where(n >= SOGLIA * soglia, np.nansum(x, 0), np.nan)
            N[k, u] = n
        xt = w[:, u]
        nt = np.isfinite(xt).sum(0)
        T[k, u] = np.where(nt >= SOGLIA * ORE_FIN, np.nansum(xt, 0), np.nan)
    return A, B, T, NA, NB


def cancello() -> dict:
    from research.programma6 import seconda as sc, sesta as se
    from research.src import vault
    t0 = time.time()
    RIS.mkdir(parents=True, exist_ok=True)
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A, B, T, NA, NB = segnali(ctx, ore)
    nA = (np.isfinite(A[righe])).sum(1)
    nB = (np.isfinite(B[righe])).sum(1)
    nU = ps["U"][righe].sum(1)
    out = {"commit": commit(), "primo_lunedi": sc.data(int(ps["lunedi"][righe[0]])), "ultimo_lunedi": sc.data(int(ps["lunedi"][righe[-1]])), "lunedi": int(len(righe)),
           "monete_con_segnale_A": {"min": int(nA.min()), "mediana": float(np.median(nA)), "max": int(nA.max())},
           "monete_con_segnale_B": {"min": int(nB.min()), "mediana": float(np.median(nB)), "max": int(nB.max())},
           "universo": {"min": int(nU.min()), "mediana": float(np.median(nU)), "max": int(nU.max())},
           "lunedi_con_meno_di_40_A": int((nA < MIN_MONETE).sum()), "lunedi_con_meno_di_40_B": int((nB < MIN_MONETE).sum()),
           "primo_lunedi_con_almeno_40_A_e_B": sc.data(int(ps["lunedi"][righe][(nA >= MIN_MONETE) & (nB >= MIN_MONETE)][0])) if ((nA >= MIN_MONETE) & (nB >= MIN_MONETE)).any() else None}
    punt = {"A": A.copy(), "B": -B}
    S7 = se.funding_7(ctx["pan"], ps["lunedi"] - ctx["pan"]["t0"])
    W5 = c189.pesi(ctx, -S7)
    giorni, Wg = c189.pesi_g1(ctx)
    pos = {int(g): q for q, g in enumerate(giorni)}
    WG = np.zeros_like(W5)
    for k in righe:
        WG[k] = Wg[pos[int(ps["lunedi"][k])]]
    Wx = {n: c189.pesi(ctx, punteggi_con_minimo(p, righe)) for n, p in punt.items()}
    out["monete_in_lista"] = {n: float(np.median([(W[k] != 0).sum() for k in righe])) for n, W in {**Wx, "F5": W5, "G1": WG}.items()}
    out["quota_in_comune"] = {f"{x}_con_{y}": c189.quota_comune(Wx[x], Wy, righe) for x in Wx for y in ("F5", "G1") for Wy in [W5 if y == "F5" else WG]}
    out["quota_in_comune"]["A_con_B"] = c189.quota_comune(Wx["A"], Wx["B"], righe)

    def rango(P, Q):
        v = []
        for k in righe:
            a, b = P[k], Q[k]
            ok = np.isfinite(a) & np.isfinite(b) & ps["U"][k]
            if ok.sum() >= 10:
                v.append(pd.Series(a[ok]).corr(pd.Series(b[ok]), method="spearman"))
        v = np.array(v)
        return {"media": float(np.nanmean(v)), "mediana": float(np.nanmedian(v)), "minimo": float(np.nanmin(v)), "massimo": float(np.nanmax(v)), "lunedi": int(len(v))}
    out["rango_con_F5"] = {"A": rango(punt["A"], -S7), "B": rango(punt["B"], -S7)}
    out["rango_con_momento_28_giorni"] = {"A": rango(A, T), "B": rango(B, T)}
    out["rango_A_con_B"] = rango(A, B)
    # sensibilita' della lettura 2 (ore piene 13..21 compreso): solo l'accordo fra le liste
    A2, _, _, _, _ = segnali(ctx, ore, ore_piene=range(13, 22))
    Wa2 = c189.pesi(ctx, punteggi_con_minimo(A2, righe))
    out["sensibilita_ore_piene_13_21_compreso"] = {"lista_in_comune_stesso_lato": c189.quota_comune(Wx["A"], Wa2, righe)["stesso_lato"]["media"], "rango_medio": rango(A, A2)["media"]}
    fermo = []
    for n in ("A", "B"):
        qs = max(out["quota_in_comune"][f"{n}_con_F5"]["stesso_lato"]["media"], out["quota_in_comune"][f"{n}_con_G1"]["stesso_lato"]["media"])
        if qs > 0.40:
            fermo.append(f"{n}: quota stesso lato {qs:.2f} > 0,40")
        if abs(out["rango_con_F5"][n]["media"]) > 0.5:
            fermo.append(f"{n}: rango con F5 {out['rango_con_F5'][n]['media']:+.2f} oltre 0,5")
        if abs(out["rango_con_momento_28_giorni"][n]["media"]) > 0.8:
            fermo.append(f"{n}: rango con il momento {out['rango_con_momento_28_giorni'][n]['media']:+.2f} oltre 0,8")
    out["si_ferma"] = fermo
    out["note"] = [f"{n}: il rango con F5 e' sotto -0,3: e' il contrario di F5" for n in ("A", "B") if out["rango_con_F5"][n]["media"] < -0.3]
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(f"[cancello] {time.time() - t0:.0f}s lunedi {out['lunedi']} {out['primo_lunedi']}..{out['ultimo_lunedi']}; monete A {out['monete_con_segnale_A']} B {out['monete_con_segnale_B']}; lunedi <40: A {out['lunedi_con_meno_di_40_A']} B {out['lunedi_con_meno_di_40_B']}")
    for k, v in out["quota_in_comune"].items():
        print(f"[quota] {k}: stesso lato media {100 * v['stesso_lato']['media']:.0f}% (max {100 * v['stesso_lato']['max']:.0f}%), qualunque lato {100 * v['qualunque_lato']['media']:.0f}%")
    print(f"[rango] con F5: A {out['rango_con_F5']['A']['media']:+.3f} B {out['rango_con_F5']['B']['media']:+.3f}; con il momento: A {out['rango_con_momento_28_giorni']['A']['media']:+.3f} B {out['rango_con_momento_28_giorni']['B']['media']:+.3f}; A con B {out['rango_A_con_B']['media']:+.3f}")
    print(f"[lettura 2] liste 13-21 compreso: {100 * out['sensibilita_ore_piene_13_21_compreso']['lista_in_comune_stesso_lato']:.0f}% in comune, rango {out['sensibilita_ore_piene_13_21_compreso']['rango_medio']:.3f}")
    print(f"[cancello] si ferma: {fermo or 'no'}; note: {out['note'] or '-'}")
    return out


def punteggi_con_minimo(P, righe):
    """Le settimane con meno di 40 monete con il segnale saltano (punteggio tutto NaN: nessuna posizione)."""
    P = P.copy()
    for k in righe:
        if np.isfinite(P[k]).sum() < MIN_MONETE:
            P[k] = np.nan
    return P


# ------------------------------------------------------------------------------------------------ la prova
def prova() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, terza as te
    from research.src import prove, vault
    t0, cm = time.time(), commit()
    RIS.mkdir(parents=True, exist_ok=True)
    cg = json.loads((RIS / "cancello0.json").read_text())
    if cg["si_ferma"]:
        print("[stop] il cancello 0 si ferma:", cg["si_ferma"])
        return 3
    ctx = contesto()
    ps, righe = ctx["ps"], ctx["righe"]
    lg = ps["lunedi"][righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    A, B, _, _, _ = segnali(ctx, ore)
    punteggi = {"A": punteggi_con_minimo(A, righe), "B": punteggi_con_minimo(-B, righe)}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"
    par_comune = {"finestra_giorni": GIORNI, "soglia_ore": SOGLIA, "min_monete": MIN_MONETE, "quinti": "entrata 20%, uscita sotto 40% (come F5)", "pesi": "inverso della volatilita' a 30 giorni, lato 100%",
                  "esposizione": 2.0, "spese": "a limite (0,02%) con candele a 1 ora, altrimenti a mercato 0,05% + scarto", "stop": "nessuno",
                  "periodo": f"{sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"A": par_comune | {"variante": "A ore piene (lun-ven 13-21 UTC), long il quinto piu' alto"},
           "B": par_comune | {"variante": "B fine settimana (sab e dom), short il quinto piu' alto"}}
    btc = pd.Series(ps["R"][:, ps["simboli"].index("BTCUSDT")], index=ps["lunedi"]).loc[lg]
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= lg[0]) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    sett, dett, ris = {}, {}, {}
    for nome in ("A", "B"):
        try:
            W = c189.pesi(ctx, punteggi[nome])[righe[0]:righe[-1] + 1]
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
                 "composto_senza_settimana_migliore": c189.composto_senza(x, i_max), "settimana_migliore": sc.data(int(lg[i_max])), "rendimento_settimana_migliore": float(x[i_max]),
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
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}
    nuove = {f"202 {k}": v for k, v in sett.items()}
    mis = {f"202 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["rendimento_composto_annuo"], "per_anno": ris[k]["per_anno_composto"]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"202 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"202 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"202 {nome}"]["gruppo"]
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
                       iv["esito"] + ("; promettente" if prom else "; non promettente"), note="regole b75b8d9; costi del motore ufficiale", seme=SEME, commit=cm)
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
