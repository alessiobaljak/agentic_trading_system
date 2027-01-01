"""Prova 350: la notte con piu' somma quando il VIX e' alto (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_350.conto parita | prova | scorri"""
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_348 import conto as B          # blocca la rete; tavola, misure, esame e SPY come nella 348

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
TMP = DATI / "p350" / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
K, FETTA, AZIONE, FINRA, FINRA_MAX, DEBITO, TETTO = 1e4, 200.0, .0043, .000166, 8.30, .0675, 2.0
V = ("V0", "V1", "V2")


def prepara():
    f = B.posizioni(B.pronta(B.tavola()))
    cal = pd.DatetimeIndex(np.sort(f.g.unique()))
    assert cal.max() < B.FINE
    c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)
    d = {"cal": cal, "c": c.to_numpy(), "idx": cal.get_indexer(f.g), "P1": f.P1.to_numpy(), "ch": f.ch.to_numpy(), "y": f.y.fillna(0).to_numpy(),
         "lato": f.lato.to_numpy(), "giorni": f.giorni.to_numpy(), "gg": f.groupby("g").giorni.first().reindex(cal).to_numpy()}
    return f, d


def somme(cal):
    """m di ogni versione per notte, con il VIX di prima di g."""
    v = pd.read_csv(DATI / "p34_yahoo_VIX.csv", parse_dates=["Date"]).set_index("Date").Close.dropna()
    v = v[(v.index >= "2000-01-01") & (v.index <= B.FINE)]
    tab = pd.DataFrame({"vix": v, "mediana": v.expanding().median(), "p80": v.expanding().quantile(.8), "med252": v.rolling(252).median()})
    i = v.index.searchsorted(cal, side="left") - 1
    assert (i >= 251).all()
    t = tab.iloc[i]
    data = v.index[i]
    assert (data < cal).all() and t.notna().all().all()
    m = {"V0": np.clip(t.vix / t.mediana, 1, 1.9), "V1": np.where(t.vix > t.p80, 1.9, 1.0), "V2": np.where(t.vix > t.med252, 1.5, 1.0)}
    return {k: np.asarray(x, float) for k, x in m.items()}, data


def conto(d, m, extra=0.0):
    """d = prepara(); m = somma voluta per notte. Rende serie del conto e dettagli."""
    n, idx = len(d["cal"]), d["idx"]
    per = lambda x: np.bincount(idx, weights=x, minlength=n)
    q = np.floor(m[idx] * FETTA / (d["P1"] * 1.01))
    lordo = per(q * d["ch"]) / K
    tagliate = lordo > TETTO
    q = np.where(tagliate[idx], np.floor(q * TETTO / np.maximum(lordo[idx], 1e-12)), q)
    v = q * d["ch"]
    r = d["lato"] * d["y"] - Q.SEC - np.where(d["lato"] < 0, Q.PRESTITO / 360 * d["giorni"], 0) - 2 * extra
    com = 2 * AZIONE * q + np.minimum(FINRA * q, FINRA_MAX)
    lunghi = per(np.where(d["lato"] > 0, v, 0))
    interessi = DEBITO / 360 * d["gg"] * np.maximum(lunghi - K, 0)
    x = (per(v * r - com) - interessi) / K + d["c"] * np.maximum(0, 1 - m / 2)
    ix = d["cal"]
    return pd.Series(x, index=ix), pd.DataFrame({"m": m, "com": per(com), "interessi": interessi, "lordo": per(v) / K, "lordo_voluto": lordo,
                                                 "tagliata": tagliate, "comprato": lunghi / K, "quote": per(q)}, index=ix)


def parita():
    f, d = prepara()
    uno = np.ones(len(d["cal"]))
    out = {}
    for nome, file, col, extra in (("1", QUI.parent / "prova_258" / "risultati" / "serie.csv.gz", "originale_G1", 1e-4),
                                   ("2", QUI.parent / "prova_348" / "serie.csv.gz", "originale", 0.0)):
        x, _ = conto(d, uno, extra)
        s = pd.read_csv(file, index_col=0, parse_dates=True)[col]
        stessi = x.index.equals(s.index)
        scarto = float(np.abs(x.to_numpy() - s.reindex(x.index).to_numpy()).max())
        out[nome] = {"stessi_giorni": stessi, "differenza_massima": scarto, "passa": bool(stessi and scarto <= 1e-8)}
    m, data = somme(d["cal"])
    # 3: le posizioni sono la stessa tabella f per tutte le versioni e per le somme fisse; si controlla che sia quella dell'originale della 348
    g = B.posizioni(B.pronta(B.tavola()))
    uguali = bool(len(g) == len(f) and (g[["g", "sim", "lato"]].to_numpy() == f[["g", "sim", "lato"]].to_numpy()).all())
    out["3"] = {"posizioni": len(f), "passa": uguali}
    out["4"] = {"notti": len(d["cal"]), "data_vix_sempre_prima": bool((data < d["cal"]).all()), "distanza_massima_giorni": int((d["cal"] - data).days.max()),
                "passa": bool((data < d["cal"]).all())}
    (QUI / "parita.json").write_text(json.dumps(out, indent=1))
    for k, v in out.items():
        print("parita'", k, v)


def prova():
    assert all(v["passa"] for v in json.loads((QUI / "parita.json").read_text()).values()), "parita' non passate"
    f, d = prepara()
    cal = d["cal"]
    c = pd.Series(d["c"], index=cal)
    S0 = B.spy_dati().reindex(cal)
    spy = S0.cc
    assert spy.notna().all()
    m, _ = somme(cal)
    mm = {"originale": np.ones(len(cal)), **m, **{f"{v}_fissa": np.full(len(cal), m[v].mean()) for v in V}}
    X, X1, D = {}, {}, {}
    for k, a in mm.items():
        X[k], D[k] = conto(d, a)
        X1[k], _ = conto(d, a, 1e-4)
        D[k].to_csv(TMP / f"notti_{k}.csv.gz")
    pd.DataFrame({**X, **{f"{k}|+0,01%": X1[k] for k in mm}, "SPY": spy, "contanti": c}).to_csv(QUI / "serie.csv.gz")

    T = {}
    for nome, x in [*X.items(), *((f"{k}|+0,01%", x) for k, x in X1.items()), ("SPY", spy)]:
        anni, oltre, cc = B.composti(x), B.composti(x - c), B.composti(c)
        t = {"annuo": 100 * B.annuo(x), "discesa": 100 * B.discesa(x), "mesi_su_100": B.mesi(x)[0], "notte_peggiore": 100 * float(x.min()), "sharpe_oltre_contanti": E.sharpe(x - c),
             "anni_conto_in_perdita": " ".join(str(a) for a in anni if anni[a] <= 0),
             "anni_in_perdita_oltre_interessi": " ".join(str(a) for a in anni if oltre[a] <= 0 or anni[a] - cc[a] <= 0 or (x - c)[x.index.year == a].sum() <= 0),
             "annuo_senza_2020_2021": 100 * B.annuo(x[~x.index.year.isin([2020, 2021])])}
        if nome in D:
            a = D[nome]
            t.update(m_medio=float(a.m.mean()), notti_sopra_1=float((a.m > 1).mean()), lordo_medio=float(a.lordo.mean()), lordo_massimo=float(a.lordo.max()),
                     notti_tagliate=int(a.tagliata.sum()), comprato_massimo=float(a.comprato.max()), com_dollari_anno=float(a.com.mean() * 252),
                     interessi_dollari_anno=float(a.interessi.mean() * 252))
            t.update({f"m_{y}": float(v) for y, v in a.m.groupby(a.index.year).mean().items()})
        t.update({str(k): 100 * v for k, v in anni.items()})
        T[nome] = t
    pd.DataFrame(T).T.to_csv(QUI / "tabella.csv")

    sh = [E.sharpe(X[v] - c) for v in V]
    esami = {}
    for k in ("originale", *V):
        r, j, cap, perdita = B.esame_intero(X[k], spy, c, sh)
        esami[k] = {"misure": r["misure"], "in_vigore": r["in_vigore"], "sconto": r["esame"]["sconto"], "giudizio": j, "giorni_veri": cap, "anni_in_perdita_composto": perdita}
    (QUI / "esami.json").write_text(json.dumps(esami, indent=1, default=float))

    df = {v: X[v] - X[f"{v}_fissa"] for v in V}
    ds = {v: X[v] - spy for v in V}
    cf = {v: B.contro(X[v], None, c, E.sharpe(X[f"{v}_fissa"] - c), {"tutte": [E.sharpe(a) for a in df.values()]}, df[v]) for v in V}
    cs = {v: B.contro(X[v], None, c, E.sharpe(spy - c), {"tutte": [E.sharpe(a) for a in ds.values()]}, ds[v]) for v in V}
    v0, o, fi = X["V0"], X["originale"], X["V0_fissa"]
    senza = ~cal.year.isin([2020, 2021])
    e0, a, b = esami["V0"], cf["V0"], cs["V0"]
    cond = {
        "1": {"passa": bool(B.annuo(v0) > B.annuo(spy) and B.discesa(v0) >= B.discesa(spy)), "V0": B.annuo(v0), "SPY": B.annuo(spy), "discesa_V0": B.discesa(v0), "discesa_SPY": B.discesa(spy)},
        "2": {"passa": bool(B.annuo(v0) > B.annuo(o) and E.sharpe(v0 - c) >= E.sharpe(o - c)), "V0": B.annuo(v0), "originale": B.annuo(o), "sharpe_V0": E.sharpe(v0 - c), "sharpe_originale": E.sharpe(o - c)},
        "3": {"passa": bool(B.annuo(v0) > B.annuo(fi) and B.discesa(v0) >= B.discesa(fi) - .01 and a["prob_sharpe_sopra"] >= .8 and a["prob_differenza_con_sconto"] >= .8),
              "V0": B.annuo(v0), "fissa": B.annuo(fi), "discesa_V0": B.discesa(v0), "discesa_fissa": B.discesa(fi), "m_medio": float(m["V0"].mean()), **a},
        "4": {"passa": bool(b["prob_sharpe_sopra"] >= .8 and b["prob_differenza_con_sconto"] >= .8), **b},
        "5": {"passa": bool(B.annuo(v0[senza]) > B.annuo(fi[senza])), "V0": B.annuo(v0[senza]), "fissa": B.annuo(fi[senza])},
        "7": {"passa": bool(e0["giudizio"]["passa"] and not e0["anni_in_perdita_composto"]), "scritta": e0["giudizio"]["scritta"], "anni_composto": e0["anni_in_perdita_composto"],
              "t": e0["in_vigore"]["t_robusto"], "t_giorni_veri": e0["giorni_veri"]["t"], "probabilita_con_sconto": e0["sconto"]["probabilita"],
              "giorni_efficaci": e0["in_vigore"]["giorni_efficaci"], "giorni": e0["misure"]["giorni"]},
    }
    (QUI / "condizioni.json").write_text(json.dumps(cond, indent=1, default=float))
    (QUI / "contro.json").write_text(json.dumps({"somma_fissa": cf, "SPY": cs}, indent=1, default=float))
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    R = []
    for k in mm:
        for extra, x in ((0.0, X[k]), (1e-4, X1[k])):
            par = {"versione": k, "m_medio": round(float(mm[k].mean()), 6), "conto": K, "scarto_in_piu": extra, "asta_per_azione": AZIONE, "finra": FINRA, "prestito": Q.PRESTITO, "debito": DEBITO}
            R.append(dict(ora_utc=ora, prova=350, variante=k, parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
                          scala="notte (chiusura-apertura)", commit="non letto", seme="nessuno", giorni=len(x), annuo_composto=round(B.annuo(x), 4), discesa=round(B.discesa(x), 4),
                          sharpe_oltre_contanti=round(E.sharpe(x - c), 3), esito="fissata, decide" if k == "V0" and not extra else "accanto"))
    pd.DataFrame(R).to_csv(QUI / "varianti.csv", index=False)
    print(" ".join(f"{k}:{v['passa']}" for k, v in cond.items()))


def scorri():
    f, d = prepara()
    m = somme(d["cal"])[0]["V0"]
    soglia = B.annuo(conto(d, m)[0])
    rng = np.random.default_rng(350)
    R = []
    for i in range(1000):
        k = int(rng.integers(60, len(m) - 60 + 1))
        x = conto(d, np.roll(m, k))[0]
        R.append(dict(giro=i, passo=k, annuo=B.annuo(x), discesa=B.discesa(x)))
    R = pd.DataFrame(R)
    R.to_csv(QUI / "scorrimenti.csv", index=False)
    n = int((R.annuo >= soglia).sum())
    (QUI / "condizione6.json").write_text(json.dumps({"passa": n <= 50, "pari_o_sopra": n, "mediana": float(R.annuo.median()), "massimo": float(R.annuo.max()), "V0": soglia}, indent=1))
    print("condizione 6: pari o sopra", n, "su 1000; mediana", round(100 * R.annuo.median(), 2), "massimo", round(100 * R.annuo.max(), 2), "V0", round(100 * soglia, 2))


if __name__ == "__main__":
    {"parita": parita, "prova": prova, "scorri": scorri}[sys.argv[1]]()
