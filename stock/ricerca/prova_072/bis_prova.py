"""Prova 72 bis: le 4 versioni, la lettura scritta prima e i 20 rimescolati. Uso: python3 -m stock.ricerca.prova_072.bis_prova"""
import json, math, re, warnings
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_072 import bis_conto as K
from stock.ricerca.prova_072.bis_dati import barre, sedute

warnings.filterwarnings("ignore", category=DeprecationWarning)
QUI = Path(__file__).parent; RIS = QUI / "risultati_bis"


def mercato():
    cal = sedute(); s = dc.giornalieri_yahoo(["SPY"])["SPY"].reindex(cal)
    return cal, s.AdjOpen.to_numpy(float), s.AdjClose.to_numpy(float)


def scorpori(cal):
    e = pd.read_csv(RIS / "scorpori.csv", parse_dates=["giorno1"]); S = []
    for r in e[e.scorporo].itertuples():
        a, raw = barre(r.simbolo, "all"), barre(r.simbolo, "raw")
        vive = raw[raw.Volume > 0].index
        a = a[a.index.isin(vive)].reindex(cal)
        S.append(dict(sim=r.simbolo, riga=r.Index, i1=int(cal.searchsorted(r.giorno1)), o=a.Open.to_numpy(float), c=a.Close.to_numpy(float),
                      dol=(raw.PrezzoMedio * raw.Volume).reindex(cal).to_numpy(float), filtri={21: bool(r.filtri_g21), 63: bool(r.filtri_g63)}))
    return e, S


def operazioni(S, k, H):
    O = []
    for j, s in enumerate(S):
        if not s["filtri"][k]: continue
        x = K.operazione(s["o"], s["c"], s["i1"], k, H)
        if x: O.append((j, (x[0], x[1], x[2], s["o"], s["c"])))
    return O


def universo(cal, vietati):
    b = pd.read_parquet(dc.DATI / "p176d_barre.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b["data"] = pd.DatetimeIndex(b.data).tz_localize(None).normalize(); vault.controlla_serie(pd.DatetimeIndex(b.data))
    nomi = dc.elenco_titoli().set_index("simbolo").nome.astype(str)
    fondi = set(nomi[nomi.str.contains(r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b", case=False, regex=True)].index)
    b = b[~b.simbolo.isin(fondi | set(dc.FONDI) | vietati)]
    M = {}
    for x in ("o_a", "c_a", "c_r", "dollari"):
        p = b.pivot(index="data", columns="col", values=x).reindex(cal)
        M[x] = p.to_numpy("float32"); M["col"] = list(p.columns)
    return M


def candidati(M, s, k, e, cache):
    """Titoli dello stesso decimo di valore scambiato (mediana sedute k-20..k), con i due filtri e barra il giorno d'entrata."""
    t = s["i1"] + k - 1
    if t not in cache:
        med = np.nanmedian(M["dollari"][max(t - 20, 0):t + 1], axis=0); med[~np.isfinite(M["c_a"][t])] = np.nan
        cache[t] = med, np.nanquantile(med, np.arange(.1, 1, .1))
    med, tagli = cache[t]
    mio = float(np.nanmedian(s["dol"][max(t - 20, 0):t + 1])); d = int(np.searchsorted(tagli, mio))
    dec = np.where(np.isfinite(med), np.searchsorted(tagli, np.nan_to_num(med)), -1)
    with np.errstate(invalid="ignore"):
        buoni = (dec == d) & (med >= 2e6) & (M["c_r"][t] >= 3) & np.isfinite(M["o_a"][e])
    if not buoni.any():                                        # punto 23: nessuno passa i filtri nel decimo
        buoni = (dec == d) & np.isfinite(M["o_a"][e])
    return np.flatnonzero(buoni), d


def sostituisci(M, S, O, k, rng, cache):
    nuove, scelti = [], []
    for j, (e, u, ap, _, _) in O:
        C, _ = candidati(M, S[j], k, e, cache.setdefault((j, k), {}))
        q = int(rng.choice(C)); o = M["o_a"][:, q].astype(float); c = M["c_a"][:, q].astype(float)
        vive = np.flatnonzero(np.isfinite(c[:u + 1])); fine = int(vive[-1]); ult = np.flatnonzero(np.isfinite(c))[-1]
        oltre = np.flatnonzero(np.isfinite(c[u:]))
        if np.isfinite(c[u]): x, a = u, ap
        elif len(oltre): x, a = u + int(oltre[0]), ap
        else: x, a = int(ult), False
        nuove.append((j, (e, x, a, o, c))); scelti.append(M["col"][q])
    return nuove, scelti


def serie(eq, cal): return pd.Series(eq, index=cal).pct_change().dropna()


def quattro(OPS, spy_o, spy_c, cal):
    R = {}
    for v, (k, H, tetto, somma) in K.VERSIONI.items():
        eq, ap, minimo = K.conto([x for _, x in OPS[v]], spy_o, spy_c, tetto, somma); R[v] = (serie(eq, cal), ap, minimo)
    return R


def lettura(R, OPS, spy_o, spy_c, cal, spy, con):
    """Le 4 condizioni della V0 (le altre versioni si riportano con le stesse misure)."""
    sh = {v: E.sharpe(x - con) for v, (x, _, _) in R.items()}; shd = {v: E.sharpe(x - spy) for v, (x, _, _) in R.items()}
    out = {}
    ms = E.misure(spy)
    for v, (x, ap, minimo) in R.items():
        k, H, tetto, somma = K.VERSIONI[v]; d = x - spy; m = E.misure(x)
        ecc = np.array([K.per_operazione(op, spy_o, spy_c) for _, op in OPS[v]]); primi = set(np.argsort(ecc)[::-1][:3])
        eq3, _, _ = K.conto([op for i, (_, op) in enumerate(OPS[v]) if i not in primi], spy_o, spy_c, tetto, somma)
        x3 = serie(eq3, cal); d3 = x3 - spy
        anni = (1 + x).groupby(x.index.year).prod() - (1 + spy).groupby(spy.index.year).prod()
        a_d = d.groupby(d.index.year).sum(); a_d3 = d3.groupby(d3.index.year).sum()
        senza = {"senza_anno_migliore": float(d[d.index.year != a_d.idxmax()].mean() * 252), "senza_3_scorpori": float(d3.mean() * 252),
                 "senza_tutti_e_due": float(d3[d3.index.year != a_d3.idxmax()].mean() * 252)}
        t = float(d.mean() / math.sqrt(E.varianza_lunga(d, E.RITARDI) / len(d)))
        es = {n: E.esame(x, confronto=spy, contanti=con, sharpe_versioni=list(sh.values()), n_versioni=n) for n in (4, 12)}
        ed = {n: E.esame(d, sharpe_versioni=list(shd.values()), n_versioni=n) for n in (4, 12)}
        c = {"1": bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]),
             "2": bool((anni > 0).sum() >= 6 and senza["senza_tutti_e_due"] > 0), "3": bool(t >= 2),
             "4": bool(ed[4]["esame"]["sconto"]["probabilita"] >= .80)}
        out[v] = dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], spy_annuo=ms["annuo_composto"], spy_discesa=ms["discesa_max"], spy_sharpe=ms["sharpe"],
                      diff_annua=float(d.mean() * 252), anni={int(a): float(z) for a, z in anni.items()}, anni_positivi=int((anni > 0).sum()), **senza,
                      t=t, prob4=ed[4]["esame"]["sconto"]["probabilita"], prob12=ed[12]["esame"]["sconto"]["probabilita"],
                      esame_prob_spy=es[4]["confronto_spy"]["probabilita_di_battere_lo_spy"], esame_sconto4=es[4]["esame"]["sconto"]["probabilita"], esame_sconto12=es[12]["esame"]["sconto"]["probabilita"],
                      esame_t=es[4]["in_vigore"]["t_robusto"], esame_motivi=es[4]["esame"]["motivi"], condizioni=c, passa=all(c.values()),
                      comprati=len(OPS[v]), aperti_medi=float(ap[1:].mean()), aperti_massimo=int(ap.max()), medio=float(ecc.mean()), mediano=float(np.median(ecc)),
                      tre_migliori=float(np.sort(ecc)[::-1][:3].sum()), somma_eccessi=float(ecc.sum()), spy_minimo=float(minimo))
    return out


def registra(righe):
    f = RIS / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)


def riga(v, z, note=""):
    return dict(ora_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), prova="72bis", variante=v, comprati=z.get("comprati"), annuo=round(z["annuo"], 5), discesa=round(z["discesa"], 5),
                diff_annua=round(z["diff_annua"], 5), t=round(z["t"], 3), prob4=round(z["prob4"], 4), anni_positivi=z["anni_positivi"], condizioni="".join(k for k, b in z["condizioni"].items() if b), passa=z["passa"], note=note)


def main():
    cal, so, sc = mercato(); spy = serie(sc, cal); con = contanti_giornalieri(spy.index)
    e, S = scorpori(cal)
    OPS = {v: operazioni(S, k, H) for v, (k, H, _, _) in K.VERSIONI.items()}
    R = quattro(OPS, so, sc, cal); L = lettura(R, OPS, so, sc, cal, spy, con)
    registra([riga(v, z, "riesecuzione dopo errore nei rimescolati (righe precedenti identiche)") for v, z in L.items()])
    eq15, _, _ = K.conto([x for _, x in OPS["V0"]], so, sc, costo=.0015); x15 = serie(eq15, cal); m15 = E.misure(x15); d15 = x15 - spy
    L["V0_spese_015"] = dict(annuo=m15["annuo_composto"], discesa=m15["discesa_max"], diff_annua=float(d15.mean() * 252))
    registra([dict(ora_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), prova="72bis", variante="V0_spese_0,15% (accanto)", comprati=len(OPS["V0"]),
                   annuo=round(m15["annuo_composto"], 5), discesa=round(m15["discesa_max"], 5), diff_annua=round(L["V0_spese_015"]["diff_annua"], 5))])
    T = pd.DataFrame({"spy": spy, "contanti": con, **{v: R[v][0] for v in R}, "V0_spese_015": x15}); vault.controlla_serie(T)
    T.to_csv(RIS / "serie.csv.gz", float_format="%.8f")
    for c in ("comprato_V0", "entrata", "uscita", "eccesso_spy", "uscito_dalla_borsa", "salto_massimo"): e[c] = None
    comprati = {j: op for j, op in OPS["V0"]}
    for j, s in enumerate(S):
        i = s["riga"]; e.loc[i, "comprato_V0"] = j in comprati
        r = pd.Series(s["c"]).dropna().pct_change().abs().max(); e.loc[i, "salto_massimo"] = r
        if j in comprati:
            op = comprati[j]; ult = np.flatnonzero(np.isfinite(s["c"]))[-1]
            e.loc[i, ["entrata", "uscita", "eccesso_spy", "uscito_dalla_borsa"]] = [cal[op[0]].date(), cal[op[1]].date(), K.per_operazione(op, so, sc), bool(op[1] == ult and ult < len(cal) - 1 and op[1] < s["i1"] + 21 + 252 - 1)]
    e.to_csv(RIS / "scorpori.csv", index=False)
    (RIS / "lettura.json").write_text(json.dumps(L, indent=1), encoding="utf-8")
    for v in K.VERSIONI: z = L[v]; print(v, z["comprati"], f"{z['annuo']:.4f} {z['discesa']:.3f} spy {z['spy_annuo']:.4f} {z['spy_discesa']:.3f} t {z['t']:.2f} p {z['prob4']:.2f} anni {z['anni_positivi']}", z["condizioni"], flush=True)
    # rimescolati
    M = universo(cal, {s["sim"] for s in S}); cache, Z, scelte = {}, [], []
    for n in range(20):
        rng = np.random.default_rng(7200 + n); F = {}
        for v, (k, H, _, _) in K.VERSIONI.items():
            F[v], nomi = sostituisci(M, S, OPS[v], k, rng, cache)
            if v == "V0": scelte += [(n, S[j]["sim"], q) for (j, _), q in zip(F[v], nomi)]
        l = lettura(quattro(F, so, sc, cal), F, so, sc, cal, spy, con); Z.append(l["V0"])
        registra([riga(f"rimescolato_{n:02d}_{v}", z, f"seme {7200 + n}") for v, z in l.items()])
    Q = pd.DataFrame([{k: z[k] for k in ("annuo", "discesa", "diff_annua", "t", "prob4", "anni_positivi", "medio", "mediano", "passa")} | {"c" + k: b for k, b in z["condizioni"].items()} for z in Z])
    Q.to_csv(RIS / "rimescolati.csv", index=False); pd.DataFrame(scelte, columns=["giro", "scorporo", "sostituto"]).to_csv(RIS / "rimescolati_scelte.csv", index=False)
    print("rimescolati passano", int(Q.passa.sum()), {c: int(Q[c].sum()) for c in ("c1", "c2", "c3", "c4")}, "diff min/med/max", round(Q.diff_annua.min(), 4), round(Q.diff_annua.median(), 4), round(Q.diff_annua.max(), 4), "sotto la V0:", int((Q.diff_annua < L["V0"]["diff_annua"]).sum()))


if __name__ == "__main__":
    main()
