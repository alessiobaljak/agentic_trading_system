"""Prova 293: tre versioni, segnale rimescolato, esame intero. Fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_293.prova aste | conti"""
import json
import math
import sys
import time

import numpy as np
import pandas as pd

from stock.ricerca.prova_293 import conto
from stock.ricerca.prova_293.dati import universo, C, QUI
from stock.ricerca.prova_293.scarica_barre import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie

SEME, GIRI = 293, 100
VERSIONI = {"V1": dict(seg="v1", peso=1.0), "V2": dict(seg="v2", peso=1.0), "V3": dict(seg="v1", peso=1.5)}


def gruppi_mese(U, seg):
    x = U.dropna(subset=[seg])
    return {m: g for m, g in x.groupby("mese")}


def giorni_entrata(U, K):
    return {m: K.get_loc(K[K.to_period("M") == pd.Period(m, "M") + 1][0]) for m in sorted(U.mese.unique())}


def aste(U, T, nome, K):
    """asta di chiusura dei giorni d'entrata, per chi si compra o si chiude. Scrive dati/p293/aste.parquet."""
    g = giorni_entrata(U, K); servono = {}; prima = []
    for m, i in g.items():
        ora = list(U[U.mese == m].col); servono[i] = sorted(set(ora) | set(prima)); prima = ora
    f = C / "aste.parquet"
    note = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["g", "col", "ap"])
    fatti = set(note.g); R = list(note.itertuples(index=False, name=None)); t0 = time.time()
    for n, (i, cols) in enumerate(sorted(servono.items())):
        giorno = str(K[i].date())
        if giorno in fatti:
            continue
        mancano = [c for c in cols if T["c_r"].at[K[i], c] > 0]; trovati = {}
        for asof in (False, True):
            sim = {("TCF" if nome[c] == "TCFX" else nome[c]): c for c in mancano}
            if not sim:
                break
            tok = None
            while True:
                p = dict(symbols=",".join(sorted(sim)), start=giorno, end=giorno + "T23:59:00Z", limit=10000, feed="sip")
                if asof:
                    p["asof"] = giorno
                if tok:
                    p["page_token"] = tok
                j = chiedi("auctions", p)
                for s, L in (j.get("auctions") or {}).items():
                    for r in L:
                        if r["d"] == giorno and s in sim:
                            px = scegli(r.get("c"))[0]
                            if px and abs(px / T["c_r"].at[K[i], sim[s]] - 1) <= 0.10:
                                trovati[sim[s]] = px
                tok = j.get("next_page_token")
                if not tok:
                    break
            mancano = [c for c in mancano if c not in trovati]
        R += [(giorno, c, float(v)) for c, v in trovati.items()] + [(giorno, c, np.nan) for c in mancano]
        if n % 10 == 0 or n == len(servono) - 1:
            pd.DataFrame(R, columns=["g", "col", "ap"]).to_parquet(f, index=False); print("aste", n + 1, len(servono), round(time.time() - t0), flush=True)
    d = pd.DataFrame(R, columns=["g", "col", "ap"]); d.to_parquet(f, index=False)
    print("giorni", d.g.nunique(), "titoli-giorno", len(d), "senza asta (si usa la barra)", int(d.ap.isna().sum()))


def prepara(U, T, nome, cal):
    K = cal.index
    cols = sorted(set(U.col)); ix = {c: i for i, c in enumerate(cols)}
    P = T["c_a"][cols].ffill().values; RAW = T["c_r"][cols].ffill().values
    A = pd.read_parquet(C / "aste.parquet"); A["g"] = pd.to_datetime(A.g)
    A = A.pivot_table(index="g", columns="col", values="ap", dropna=False).reindex(columns=cols)
    g = giorni_entrata(U, K); entrate = {}; quanti = [0, 0]
    for m, i in g.items():
        barra = T["c_r"][cols].iloc[i].values; adj = T["c_a"][cols].iloc[i].values
        asta = A.loc[K[i]].values.astype(float)
        raw = np.where(np.isfinite(asta), asta, barra); raw = np.where(np.isfinite(barra), raw, np.nan)
        entrate[i] = (raw * adj / barra, raw)
        quanti[0] += int(np.isfinite(asta).sum()); quanti[1] += int(np.isfinite(raw).sum())
    cr = contanti_giornalieri(K).values
    return dict(K=K, P=P, RAW=RAW, entrate=entrate, cr=cr), ix, g, quanti


def scelte_di(U, seg, g, ix, permuta=0):
    """permuta > 0: R = permuta conti con i valori del segnale mescolati fra le società dello stesso mese."""
    rng = np.random.default_rng(SEME); G = gruppi_mese(U, seg); out = {}; R = max(1, permuta)
    for m, i in g.items():
        x = G.get(m)
        n = len(x) // 3 if x is not None and len(x) >= 20 else 0
        su = np.zeros((R, n), int); giu = np.zeros((R, n), int)
        if n:
            val = x[seg].values.astype(float); dol = x.dol.values; j = np.array([ix[c] for c in x.col])
            for r in range(R):
                v = rng.permutation(val) if permuta else val
                alto = np.lexsort((-dol, -v))[:n]; basso = np.lexsort((-dol, v))[:n]
                assert not set(alto) & set(basso)
                su[r], giu[r] = j[basso], j[alto]                    # lunghi = segnale basso, corti = segnale alto
        out[i] = (su, giu)
    return out


def composto(x):
    return float(np.prod(1 + np.asarray(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def riassunto(x, spy, c):
    anni = x.index.year
    return dict(giorni=len(x), totale=composto(x), annuo=float((1 + composto(x)) ** (252 / len(x)) - 1), discesa=discesa(x), sharpe=E.sharpe(x),
                sharpe_oltre=E.sharpe(x - c), finale=10000 * (1 + composto(x)), per_anno={int(a): composto(x[anni == a]) for a in sorted(set(anni))},
                spy_anno={int(a): composto(spy[anni == a]) for a in sorted(set(anni))})


def registra(riga):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with f.open("a", encoding="utf-8") as h:
        if nuovo:
            h.write("quando_utc,versione,tipo,stato,seme,totale,annuo,discesa,sharpe,spy_totale,spy_discesa,nota\n")
        h.write(riga + "\n")


def conti(U, T, nome, cal):
    M, ix, g, quanti = prepara(U, T, nome, cal)
    K = M["K"]; i0 = min(g.values()); idx = K[i0:]
    s = cal["Adj Close"].reindex(K)
    spy = s.pct_change().reindex(idx); spy.iloc[0] = 0.0
    c = contanti_giornalieri(idx); c.iloc[0] = 0.0
    out = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], spy=riassunto(spy, spy, c), aste=dict(usate=quanti[0], titoli_giorno=quanti[1]), versioni={})
    serie = {"SPY": spy, "contanti": c}
    for v, p in VERSIONI.items():
        sc = scelte_di(U, p["seg"], g, ix)
        for nome_v, extra in (("", {}), ("_prestito0", dict(prestito=0.0)), ("_compensato", dict(compensa=True))):
            ora = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())
            try:
                r, d = conto.gira(M, sc, peso=p["peso"], **extra)
            except Exception as err:
                registra(f"{ora},{v}{nome_v},{'versione' if not nome_v else 'informazione'},errore,{SEME},,,,,,,{type(err).__name__}")
                raise
            x = pd.Series(r[:, 0], index=idx); controlla_serie(x)
            serie[v + nome_v] = x
            z = out["versioni"][v + nome_v] = dict(riassunto(x, spy, c), diario={k: (int(w) if isinstance(w, (int, np.integer)) else float(w)) for k, w in d.items()})
            registra(f"{ora},{v}{nome_v},{'versione' if not nome_v else 'informazione'},calcolata,{SEME},{z['totale']:.6f},{z['annuo']:.6f},{z['discesa']:.6f},{z['sharpe']:.4f},{out['spy']['totale']:.6f},{out['spy']['discesa']:.6f},{'seg ' + p['seg'] + ' peso ' + str(p['peso'])}")
    pd.DataFrame(serie).to_csv(C / "serie.csv")
    sh = [E.sharpe(serie[v] - c) for v in VERSIONI]
    shd = [E.sharpe(serie[v] - spy) for v in VERSIONI]
    for v in VERSIONI:
        x = serie[v]
        a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        n = len(x); iv = a["in_vigore"]; mis = a["misure"]; n_eff = min(iv["giorni_efficaci"], n); md = d["misure"]; nd = min(d["in_vigore"]["giorni_efficaci"], n)
        tetto = dict(n_eff=n_eff, t=mis["sharpe"] * math.sqrt(n_eff / 252),
                     p_batte=E.prob_non_fortuna(mis["sharpe"], n_eff, mis["asimmetria"], mis["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]),
                     p_senza=E.prob_non_fortuna(mis["sharpe"], n_eff, mis["asimmetria"], mis["curtosi"]), n_eff_diff=nd,
                     p_diff_senza=E.prob_non_fortuna(md["sharpe"], nd, md["asimmetria"], md["curtosi"]))
        anni_comp = {int(y): composto(x[x.index.year == y]) - composto(c[c.index.year == y]) for y in sorted(set(x.index.year))}
        out["versioni"][v]["esame"] = dict(t=iv["t_robusto"], n_eff=iv["giorni_efficaci"], sconto=a["esame"]["sconto"], motivi=a["esame"]["motivi"],
                                           anni_neg_somma=a["esame"]["anni_non_positivi"], per_anno_somma=a["per_anno"], anni_composto_meno_interessi=anni_comp,
                                           p_batte_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"], sharpe=mis["sharpe"],
                                           sharpe_spy=a["confronto_spy"]["misure"]["sharpe"], scritta=giudizio(a)["scritta"],
                                           diff=dict(sharpe=md["sharpe"], t=d["in_vigore"]["t_robusto"], sconto=d["esame"]["sconto"], annuo=md["annuo_somma"]), tetto=tetto)
    # informazione: la serie con i primi quattro mesi del 2016 in contanti
    K0 = K[:i0]; prima = contanti_giornalieri(K0); prima.iloc[0] = 0.0
    x2 = pd.concat([prima, serie["V1"]]); s2 = s.pct_change(); s2.iloc[0] = 0.0
    out["dal_gennaio_2016"] = dict(v1_totale=composto(x2), v1_discesa=discesa(x2), spy_totale=composto(s2), spy_discesa=discesa(s2))
    ora = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime())
    r, d = conto.gira(M, scelte_di(U, "v1", g, ix, permuta=GIRI), peso=1.0)
    tot = np.prod(1 + r, axis=0) - 1
    eq = np.vstack([np.ones(GIRI), np.cumprod(1 + r, axis=0)])
    dd = (eq / np.maximum.accumulate(eq, axis=0) - 1).min(axis=0)
    passa = (tot > composto(spy)) & (dd >= discesa(spy))
    out["caso"] = dict(giri=GIRI, passano=int(passa.sum()), piu_dello_spy=int((tot > composto(spy)).sum()), discesa_ok=int((dd >= discesa(spy)).sum()),
                       totale_mediano=float(np.median(tot)), totale_q05=float(np.quantile(tot, .05)), totale_q95=float(np.quantile(tot, .95)),
                       battono_v1=int((tot >= out["versioni"]["V1"]["totale"]).sum()), forzate=d["forzate"])
    registra(f"{ora},V1_rimescolato_{GIRI}_giri,controllo,calcolata,{SEME},{np.median(tot):.6f},,,,{out['spy']['totale']:.6f},{out['spy']['discesa']:.6f},passano {int(passa.sum())} su {GIRI}; totale mediano")
    (C / "esiti.json").write_text(json.dumps(out, indent=1, default=float))
    stampa(out)


def stampa(out):
    sp = out["spy"]
    print("periodo", out["periodo"], "SPY tot", round(sp["totale"], 3), "annuo", round(sp["annuo"], 4), "disc", round(sp["discesa"], 3), "sh", round(sp["sharpe"], 2))
    for v, z in out["versioni"].items():
        d = z["diario"]
        print(f"{v:14s} tot {z['totale']:.3f} annuo {z['annuo']:.4f} disc {z['discesa']:.3f} sh {z['sharpe']:.2f} ap {d['aperte_lunghe']}+{d['aperte_corte']} scambi {d['scambi']} "
              f"spese {d['spese_scambio']:.0f} prest {d['prestito']:.0f} debito {d['interessi_debito']:.0f} non_aperti {d['corti_non_aperti']}/{d['corti_voluti']} forz {d['forzate']} cont {d['mesi_in_contanti']}/{d['ribilanciamenti']}")
    for v in VERSIONI:
        e = out["versioni"][v]["esame"]
        print(v, "t", round(e["t"], 2), "p_sconto", round(e["sconto"]["probabilita"], 3), "p_batte", round(e["p_batte_spy"], 3), "p_diff", round(e["diff"]["sconto"]["probabilita"], 3),
              "neff", e["n_eff"], "/", out["versioni"][v]["giorni"], "anni_neg", e["anni_neg_somma"], "composto", [a for a, w in e["anni_composto_meno_interessi"].items() if w <= 0])
        print("   tetto", {k: round(w, 3) for k, w in e["tetto"].items()}, e["scritta"])
    print("caso", out["caso"])
    print("dal 2016", out["dal_gennaio_2016"], "aste", out["aste"])


if __name__ == "__main__":
    U, T, nome, cal = universo()
    if sys.argv[1] == "aste":
        aste(U, T, nome, cal.index)
    else:
        conti(U, T, nome, cal)
