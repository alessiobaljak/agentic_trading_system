"""Prova 223, l'oro di notte: versioni A, B, C, rimescolati e parti fuori dal voto, 2016-2024. Regole in REGOLE.md, letture in AMBIGUITA.md."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import contanti, vault
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_223 import dati

QUI = Path(__file__).resolve().parent
BASE = 10_000.0
ASTA, SCARTO, SEC, FINRA, FINRA_MAX, DEBITO = 0.0043, 0.0002, 20.60e-6, 0.000166, 8.30, 0.0675
VERSIONI = {"A": dict(quota=1.0, corto=0.0), "B": dict(quota=2.0, corto=0.0), "C": dict(quota=1.0, corto=1.0)}
PARAMETRI = {"A": "notte 1.0 (fissata)", "B": "notte 2.0", "C": "notte 1.0 + giorno venduto 1.0"}


def vendita(q, p):
    return SEC * q * p + min(FINRA * q, FINRA_MAX) if q else 0.0


def simula(P, quota=1.0, corto=0.0, scelta=None):
    """scelta[t] vera = notte, falsa = seduta comprata (solo rimescolato). Il valore del giorno t è dopo tutte le operazioni, prima dell'acquisto della sera."""
    X = {c: P[c].to_numpy(float) for c in ("ap", "ch", "p0931", "p1550", "massimo")}
    cal = P.index
    E, valori = BASE, [BASE]
    info = dict(ordini=0, margine_min=np.inf, notte=[], giorno=[], debito=0.0)

    def margine(conto, richiesto):
        if richiesto: info["margine_min"] = min(info["margine_min"], conto / richiesto)

    for t in range(1, len(cal)):
        E0 = E
        di_notte = scelta is None or scelta[t]
        if di_notte and quota:
            c, a = X["ch"][t - 1], X["ap"][t]
            q = int(quota * E // c)
            E -= ASTA * q
            margine(E, 0.25 * q * c)
            debito = max(0.0, q * c - E) * DEBITO / 360 * (cal[t] - cal[t - 1]).days
            margine(E + q * (a - c), 0.25 * q * a)
            E += q * (a - c) - debito - ASTA * q - vendita(q, a)
            info["debito"] += debito; info["ordini"] += 2
        elif not di_notte:
            a, c = X["ap"][t], X["ch"][t]
            q = int(quota * E // a)
            E += q * (c - a) - 2 * ASTA * q - vendita(q, c); info["ordini"] += 2
        E1 = E
        if corto:
            p, f = X["p0931"][t], X["p1550"][t]
            n = int(corto * E // p)
            for prezzo in (p, f, max(p, f, X["massimo"][t])):
                margine(E - n * (prezzo - p), max(5 * n, 0.30 * n * prezzo))
            E += n * (p - f) - SCARTO * n * (p + f) - vendita(n, p); info["ordini"] += 2
        assert E > 0
        info["notte"].append(E1 / E0 - 1); info["giorno"].append((E - E1) / E0)
        valori.append(E)
    v = pd.Series(valori, index=cal)
    return (v / v.shift(1) - 1).iloc[1:], info


def tenuto(P):
    q = int(BASE // P.ch.iloc[0])
    v = BASE - ASTA * q + q * (P.ch - P.ch.iloc[0])
    x = v / v.shift(1) - 1
    x.iloc[1] = v.iloc[1] / BASE - 1
    return x.iloc[1:]


def breve(x, s):
    m, n = es.misure(x), es.misure(s)
    return dict(totale=float((1 + x).prod() - 1), totale_spy=float((1 + s).prod() - 1), annuo=m["annuo_composto"], discesa=m["discesa_max"],
                annuo_spy=n["annuo_composto"], discesa_spy=n["discesa_max"], sharpe=m["sharpe"],
                c1=bool(m["annuo_composto"] > n["annuo_composto"] and abs(m["discesa_max"]) <= abs(n["discesa_max"])))


def per_anno(x):
    return {str(a): float(k) for a, k in ((1 + x).groupby(x.index.year).prod() - 1).items()}


def main():
    n_dati, err = dati.controlli()
    if err: raise SystemExit(f"controllo dei dati fallito: {err}")
    cal, P = dati.carica()
    vault.controlla_serie(P, prova=223)
    y = pd.read_csv(QUI.parent / "dati" / "SPY.csv", index_col=0, parse_dates=True)["Adj Close"]
    y = y.reindex(cal)
    assert y.notna().all()
    spy = (y / y.shift(1) - 1).iloc[1:]
    cx = contanti.contanti_giornalieri(cal).iloc[1:]
    S = {v: simula(P, **k) for v, k in VERSIONI.items()}
    sh = [es.sharpe(S[v][0] - cx) for v in S]; shd = [es.sharpe(S[v][0] - spy) for v in S]
    R, rimescolati = {}, []
    for v, (x, info) in S.items():
        e = es.esame(x, spy, contanti=cx, sharpe_versioni=sh, n_versioni=3)
        d = es.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(e)
        p1 = e["confronto_spy"]["probabilita_di_battere_lo_spy"]; p2 = d["esame"]["sconto"]["probabilita"]
        R[v] = dict(breve(x, spy), sharpe_oltre=es.sharpe(x - cx), sharpe_oltre_spy=es.sharpe(spy - cx), sharpe_differenza=es.sharpe(x - spy),
                    p1=p1, p2=p2, c2=bool(min(p1, p2) >= .8), t=e["in_vigore"]["t_robusto"], prob=e["esame"]["sconto"]["probabilita"],
                    c4=bool(g["passa"]), esame=g["scritta"], anni=per_anno(x), anni_spy=per_anno(spy),
                    anni_oltre={str(a): k for a, k in e["per_anno"].items()}, finale=float(BASE * (1 + x).prod()), ordini=info["ordini"],
                    margine_min=float(info["margine_min"]), debito=float(info["debito"]),
                    notte_pb=float(np.mean(info["notte"]) * 1e4), giorno_pb=float(np.mean(info["giorno"]) * 1e4), media_pb=float(x.mean() * 1e4))
        if VERSIONI[v]["corto"]: continue
        giri = []
        for seme in range(100):
            scelta = np.random.default_rng(seme).random(len(cal)) < 0.5
            xg, ig = simula(P, scelta=scelta, **VERSIONI[v])
            giri.append(dict(breve(xg, spy), versione=v, seme=seme, media_pb=float(xg.mean() * 1e4), ordini=ig["ordini"], sharpe_oltre=es.sharpe(xg - cx)))
        G = pd.DataFrame(giri)
        c3 = dict(passano_c1=int(G.c1.sum()), giri_sotto=int((G.media_pb < R[v]["media_pb"]).sum()), media_giri_pb=float(G.media_pb.mean()),
                  p95_pb=float(G.media_pb.quantile(.95)), max_pb=float(G.media_pb.max()), annuo_medio=float(G.annuo.mean()), annuo_max=float(G.annuo.max()))
        c3["passa"] = bool(c3["passano_c1"] <= 5 and c3["giri_sotto"] >= 95)
        R[v]["c3"] = c3
        rimescolati += giri
    F = {}
    xt = tenuto(P)
    F["GLD comprato e tenuto"] = dict(breve(xt, spy), sharpe_oltre=es.sharpe(xt - cx), anni=per_anno(xt))
    xg, _ = simula(P, quota=0.0, corto=1.0)
    F["solo giorno venduto"] = dict(breve(xg, spy), sharpe_oltre=es.sharpe(xg - cx), anni=per_anno(xg))
    ris = QUI / "risultati"; ris.mkdir(exist_ok=True)
    (ris / "risultati.json").write_text(json.dumps(dict(dati=n_dati, versioni=R, fuori_dal_voto=F), indent=1, ensure_ascii=False))
    pd.DataFrame({**{v: S[v][0] for v in S}, "SPY": spy, "contanti": cx}).to_csv(ris / "serie.csv.gz")
    pd.DataFrame(rimescolati).to_csv(ris / "rimescolati.csv", index=False)
    registra(len(spy), R, rimescolati)
    for v, r in R.items():
        print(v, " ".join(f"{k}={r[k]:.4f}" for k in ("annuo", "discesa", "sharpe_oltre", "p1", "p2", "t", "prob")), r["c1"], round(r["finale"]), f"margine={r['margine_min']:.2f}")
        print("  ", r["esame"], "| notte/giorno pb", round(r["notte_pb"], 2), round(r["giorno_pb"], 2), "| c3", {k: round(a, 3) for k, a in r.get("c3", {}).items()})
    a = R["A"]
    print("SPY annuo", round(a["annuo_spy"], 4), "discesa", round(a["discesa_spy"], 4), "sharpe oltre", round(a["sharpe_oltre_spy"], 3))
    for n, f in F.items(): print(n, " ".join(f"{k}={f[k]:.4f}" for k in ("annuo", "discesa", "sharpe_oltre")))


def registra(n, R, giri):
    ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    codice = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:10]

    def riga(v, par, seme, ordini, m, esito, note):
        h = hashlib.sha256(par.encode()).hexdigest()[:8]
        return (f'{ora},223,{v},"{par}",aste e minuti,{seme},{ordini},{n},{m["totale"]:.5f},{m["totale_spy"]:.5f},{m["discesa"]:.5f},'
                f'{m["sharpe_oltre"]:.4f},{esito},"{note}; impronta={h}; codice={codice}"\n')
    with open(QUI / "varianti.csv", "a", encoding="utf-8") as f:
        for v, r in R.items():
            c3 = r["c3"]["passa"] if "c3" in r else "non definito"
            f.write(riga(v, PARAMETRI[v], "", r["ordini"], r, "calcolata", f'c1={r["c1"]} c2={r["c2"]} c3={c3}; {r["esame"]}'))
        for g in giri:
            f.write(riga("rimescolato " + g["versione"], PARAMETRI[g["versione"]] + ", notte o seduta a sorte", g["seme"], g["ordini"], g, "controllo",
                         f'c1={g["c1"]} media_pb={g["media_pb"]:.3f}'))


if __name__ == "__main__":
    main()
