"""Prova 272: tre versioni, segnale rimescolato, esame intero. Fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_272.prova      (scrive i numeri in dati/p272/esiti.json e la serie in dati/p272/serie.csv)"""
import json, math, os, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_272.dati import tavole, C
from stock.ricerca.prova_272.aste_scarica import prezzi
from stock.ricerca.prova_272 import conto
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie

VERSIONI = {"V1": dict(w_spy=1.0, n=50, w_corti=0.30), "V2": dict(w_spy=1.0, n=20, w_corti=0.30), "V3": dict(w_spy=0.7, n=50, w_corti=0.0)}
GIRI, SEME = 1000, 272


def prepara():
    T, nome, cal = tavole()
    U = pd.read_parquet(C / "universo.parquet")
    K = T["c_a"].index
    cols = sorted(set(U.col)); ix = {c: i for i, c in enumerate(cols)}
    P = T["c_a"][cols].ffill().values; RAW = T["c_r"][cols].ffill().values
    mesi = sorted(U.mese.unique())
    servono, prima, giorni, gruppi = {}, [], {}, {}
    for m in mesi:
        g = K[K.to_period("M") == pd.Period(m, "M") + 1][0]
        x = U[U.mese == m]
        assert x.decisione.iloc[0] < g
        servono[g] = sorted(set(x.col) | set(prima)); prima = list(x.col); giorni[m] = K.get_loc(g); gruppi[m] = x
    Ep = prezzi(servono, T, nome)
    k = T["c_a"] / T["c_r"]
    entrate = {}
    for g, cc in servono.items():
        i = K.get_loc(g); a = np.full(len(cols), np.nan); r = np.full(len(cols), np.nan)
        for c in cc:
            if (g, c) not in Ep:
                continue                                                   # nessuna barra quel giorno
            ap, barra, _ = Ep[g, c]
            px = ap if ap > 0 else barra
            r[ix[c]] = px; a[ix[c]] = px * k.at[g, c]
        entrate[i] = (a, r)
    s = cal.reindex(K)
    f = s["Adj Close"] / s["Close"]
    M = dict(K=K, P=P, RAW=RAW, entrate=entrate, spy_ap=(s.Open * f).values, spy_ch=s["Adj Close"].values, spy_ap_g=s.Open.values, spy_ch_g=s.Close.values)
    return M, U, mesi, giorni, gruppi, ix


def scelte_segnale(mesi, giorni, gruppi, ix, n):
    out = {}
    for m in mesi:
        x = gruppi[m].dropna(subset=["seg"])
        su = x.sort_values(["seg", "dol"], ascending=[False, False]).head(n).col
        giu = x.sort_values(["seg", "dol"], ascending=[True, False]).head(n).col
        assert not set(su) & set(giu)
        out[giorni[m]] = (np.array([[ix[c] for c in su]]), np.array([[ix[c] for c in giu]]))
    return out


def scelte_caso(mesi, giorni, gruppi, ix, n=50):
    rng = np.random.default_rng(SEME); out = {}
    for m in mesi:
        u = np.array([ix[c] for c in gruppi[m].col])
        z = np.argsort(rng.random((GIRI, len(u))), axis=1)[:, :2 * n]
        out[giorni[m]] = (u[z[:, :n]], u[z[:, n:]])
    return out


def composto(x):
    return float(np.prod(1 + np.asarray(x)) - 1)


def discesa(x):
    eq = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x))])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def riassunto(x, spy, c):
    anni = x.index.year
    n = len(x)
    return dict(giorni=n, totale=composto(x), annuo=float((1 + composto(x)) ** (252 / n) - 1), discesa=discesa(x),
                sharpe=E.sharpe(x), sharpe_oltre=E.sharpe(x - c), finale=10000 * (1 + composto(x)),
                per_anno={int(a): composto(x[anni == a]) for a in sorted(set(anni))},
                sopra_spy={int(a): composto(x[anni == a]) - composto(spy[anni == a]) for a in sorted(set(anni))})


def main():
    M, U, mesi, giorni, gruppi, ix = prepara()
    K = M["K"]; i0 = min(M["entrate"]); idx = K[i0:]
    spy = pd.Series(M["spy_ch"][i0:] / np.concatenate([[M["spy_ap"][i0]], M["spy_ch"][i0:-1]]) - 1, index=idx)
    c = contanti_giornalieri(idx)
    out = dict(periodo=[str(idx[0].date()), str(idx[-1].date())], versioni={}, spy=riassunto(spy, spy, c), contanti_annuo=float(c.mean() * 252))
    serie = {"SPY": spy}
    for v, p in VERSIONI.items():
        sc = scelte_segnale(mesi, giorni, gruppi, ix, p["n"])
        base = dict(w_spy=p["w_spy"], w_corti=p["w_corti"], n=p["n"])
        for nome, extra in (("", {}), ("_prestito0", dict(prestito=0.0)), ("_compensato", dict(compensa=True))):
            r, d = conto.gira(M, sc, **base, **extra)
            x = pd.Series(r[:, 0], index=idx); controlla_serie(x)
            serie[v + nome] = x
            out["versioni"][v + nome] = dict(riassunto(x, spy, c), diario={k: (float(z) if not isinstance(z, int) else z) for k, z in d.items()})
    pd.DataFrame(serie).to_csv(C / "serie.csv")
    # esame intero sulle tre versioni
    sh = [E.sharpe(serie[v] - c) for v in VERSIONI]
    shd = [E.sharpe(serie[v] - spy) for v in VERSIONI]
    for v in VERSIONI:
        x = serie[v]
        a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(a)
        ecc = x - c; n = len(ecc)
        iv = a["in_vigore"]; n_eff = min(iv["giorni_efficaci"], n)
        mis = a["misure"]
        cap = dict(n_eff=n_eff, t=mis["sharpe"] * math.sqrt(n_eff / 252),
                   p_senza=E.prob_non_fortuna(mis["sharpe"], n_eff, mis["asimmetria"], mis["curtosi"]),
                   p_batte=E.prob_non_fortuna(mis["sharpe"], n_eff, mis["asimmetria"], mis["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]))
        md = d["misure"]; idd = d["in_vigore"]
        cap["n_eff_diff"] = min(idd["giorni_efficaci"], n)
        cap["p_diff_senza"] = E.prob_non_fortuna(md["sharpe"], cap["n_eff_diff"], md["asimmetria"], md["curtosi"])
        anni_comp = {int(y): composto(x[x.index.year == y]) - composto(c[c.index.year == y]) for y in sorted(set(x.index.year))}
        out["versioni"][v]["esame"] = dict(t=iv["t_robusto"], n_eff=iv["giorni_efficaci"], rapporto=iv["rapporto"], sconto=a["esame"]["sconto"],
                                           motivi=a["esame"]["motivi"], anni_neg_somma=a["esame"]["anni_non_positivi"], per_anno_somma=a["per_anno"],
                                           per_anno_composto_oltre=a["per_anno_composto"], anni_composto_meno_interessi=anni_comp, p_batte_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"],
                                           sharpe=mis["sharpe"], sharpe_spy=a["confronto_spy"]["misure"]["sharpe"], scritta=g["scritta"],
                                           diff=dict(sharpe=md["sharpe"], t=idd["t_robusto"], n_eff=idd["giorni_efficaci"], sconto=d["esame"]["sconto"], annuo=md["annuo_somma"]),
                                           tetto=cap)
    # segnale rimescolato (stesso motore di V1)
    r, d = conto.gira(M, scelte_caso(mesi, giorni, gruppi, ix), w_spy=1.0, n=50, w_corti=0.30)
    tot = np.prod(1 + r, axis=0) - 1
    eq = np.vstack([np.ones(GIRI), np.cumprod(1 + r, axis=0)])
    dd = (eq / np.maximum.accumulate(eq, axis=0) - 1).min(axis=0)
    passa = (tot > composto(spy)) & (dd >= discesa(spy))
    v1 = out["versioni"]["V1"]
    out["caso"] = dict(giri=GIRI, seme=SEME, passano=int(passa.sum()), piu_dello_spy=int((tot > composto(spy)).sum()), discesa_ok=int((dd >= discesa(spy)).sum()),
                       totale_mediano=float(np.median(tot)), totale_q05=float(np.quantile(tot, .05)), totale_q95=float(np.quantile(tot, .95)),
                       battono_v1=int((tot >= v1["totale"]).sum()), forzate=d["forzate"])
    (C / "esiti.json").write_text(json.dumps(out, indent=1, default=float))
    print("periodo", out["periodo"], "SPY", round(out["spy"]["totale"], 4), "annuo", round(out["spy"]["annuo"], 4), "discesa", round(out["spy"]["discesa"], 4))
    for v, z in out["versioni"].items():
        print(f"{v:14s} totale {z['totale']:.4f} annuo {z['annuo']:.4f} discesa {z['discesa']:.4f} sharpe oltre {z['sharpe_oltre']:.3f}")
    for v in VERSIONI:
        e = out["versioni"][v]["esame"]
        print(v, "t", round(e["t"], 2), "p sconto", round(e["sconto"]["probabilita"], 3), "p batte", round(e["p_batte_spy"], 3), "p diff", round(e["diff"]["sconto"]["probabilita"], 3), e["scritta"])
    print("caso: passano", out["caso"]["passano"], "su", GIRI)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
