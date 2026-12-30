"""Prova 224: versioni, confronti, lettura scritta prima (REGOLE_224.md sezioni 6, 7 e 10). Il motore è in calcolo_224.py."""
from __future__ import annotations
import itertools
import json
import numpy as np
import pandas as pd

from stock.insieme import calcolo_224 as K
from stock.insieme import posizioni as P
from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_217 import motore as M217

RIS = K.RIS
V = ["A", "B", "C"]
DA176 = pd.Timestamp("2018-01-02")


def salva(nome, d):
    (RIS / f"{nome}.json").write_text(json.dumps(d, indent=1, default=float))


def mis(x, c):
    return {"annuo": K.annuo(x), "discesa": K.discesa(x), "sharpe": K.shc(x, c)}


def c1(x, spy):
    return bool(K.annuo(x) > K.annuo(spy) and K.discesa(x) >= K.discesa(spy))


def c2(x, b):
    return bool((K.annuo(x) > K.annuo(b) and K.discesa(x) >= K.discesa(b)) or (K.annuo(x) >= K.annuo(b) and K.discesa(x) - K.discesa(b) >= 0.05))


def c3(x, u, c):
    return bool(K.annuo(x) > K.annuo(u) and K.shc(x, c) > K.shc(u, c) and K.discesa(x) >= K.discesa(u))


def episodio(x, contro):
    s = (x - contro).rolling(60).sum()
    fine = int(np.nanargmax(s.to_numpy()))
    return x.index[fine - 59:fine + 1]


def alla_stessa_discesa(D, k, dd):
    lo, hi = 0.05, 2.0
    if K.discesa(K.sola(D, k, hi)) >= dd:
        lo = hi
    else:
        for _ in range(25):
            me = (lo + hi) / 2
            lo, hi = (me, hi) if K.discesa(K.sola(D, k, me)) >= dd else (lo, me)
    return lo, K.sola(D, k, lo)


def esami(serie: dict, spy, c, nomi: list, n: int):
    """Condizioni 5 e 6 per le serie in `nomi`, con gli Sharpe di quelle stesse come versioni."""
    S = [K.shc(serie[v], c) for v in nomi]
    Sd = [E.sharpe(serie[v] - spy) for v in nomi]
    out = {}
    for v in nomi:
        a = E.esame(serie[v], confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=n)
        b = E.esame(serie[v] - spy, sharpe_versioni=Sd, n_versioni=n)
        g = giudizio(a)
        out[v] = {"p_a": a["confronto_spy"]["probabilita_di_battere_lo_spy"], "p_b": b["esame"]["sconto"]["probabilita"], "esame": g["scritta"],
                  "esame_passa": g["passa"], "anni_in_perdita": g["anni_in_perdita"], "t": a["in_vigore"]["t_robusto"],
                  "p_sconto": a["esame"]["sconto"]["probabilita"], "sharpe": K.shc(serie[v], c)}
    return out


def controlli(D, v, cmp_, spy, c, base, base_u, per_u=False):
    out = {}
    for nome, kw in (("ritardo", {"ritardo": True}), ("spese_doppie", {"doppie": True})):
        x = K.versione(D, v, **kw)
        u = K.versione(D, cmp_, **kw)
        out[nome] = {"x": mis(x, c), "u": mis(u, c), "c1": c1(x, spy), "c3": c3(x, u, c)}
    ep = episodio(base, spy if per_u else base_u)
    x, u, s = base.drop(ep), base_u.drop(ep), spy.drop(ep)
    out["senza_episodio"] = {"da": str(ep[0].date()), "a": str(ep[-1].date()), "x": mis(x, c), "u": mis(u, c), "spy": mis(s, c), "c1": c1(x, s), "c3": c3(x, u, c)}
    return out


def versioni(D):
    spy, c = D["spy"], D["cc"]
    X, INFO = {}, {}
    for v in ("A", "B", "C", "U", "U176"):
        X[v], INFO[v] = K.versione(D, v, dettagli=True)
    sole = {k: K.sola(D, k) for k in K.UNDICI}
    migliore = max(sole, key=lambda k: K.annuo(sole[k]))
    X["migliore"] = sole[migliore]
    X["SPY"] = spy
    x176 = D["s176"].reindex(spy.index).loc[DA176:].fillna(0.0)
    r = {"migliore": migliore, "sole": {k: mis(s, c) for k, s in sole.items()}, "176_sola_2018": mis(x176, c)}
    es = esami(X, spy, c, V, 3)
    es_u = esami(X, spy, c, ["A", "B", "C", "U"], 4)["U"]
    for v in V:
        x = X[v]
        cmp_ = "U176" if v == "C" else "U"
        ell, xl = alla_stessa_discesa(D, migliore, K.discesa(x))
        cond = {"1": c1(x, spy), "2": c2(x, X["migliore"]), "3": c3(x, X[cmp_], c), "4": bool(K.annuo(x) > K.annuo(xl))}
        d = {"mis": mis(x, c), "contro": cmp_, "stessa_discesa": {"ell": ell, **mis(xl, c)}}
        if v == "C":
            y = x.loc[DA176:]
            d["c2_contro_176"] = c2(y, x176)
            d["dal_2018"] = mis(y, c)
            d["U176_dal_2018"] = mis(X["U176"].loc[DA176:], c)
            d["spy_dal_2018"] = mis(spy.loc[DA176:], c)
            cond["2"] = cond["2"] and d["c2_contro_176"]
        d["controlli"] = controlli(D, v, cmp_, spy, c, x, X[cmp_])
        cond["5"] = bool(es[v]["p_a"] >= 0.80 and es[v]["p_b"] >= 0.80)
        cond["6"] = bool(es[v]["esame_passa"])
        cond["7"] = bool(all(d["controlli"][n][q] for n in d["controlli"] for q in ("c1", "c3")))
        d["esame"], d["cond"] = es[v], cond
        r[v] = d
    du = {"mis": mis(X["U"], c), "esame": es_u, "c1": c1(X["U"], spy), "c5": bool(es_u["p_a"] >= 0.80 and es_u["p_b"] >= 0.80), "c6": bool(es_u["esame_passa"])}
    du["controlli"] = controlli(D, "U", "U", spy, c, X["U"], X["U"], per_u=True)
    du["c1_nei_controlli"] = bool(all(du["controlli"][n]["c1"] for n in du["controlli"]))
    du["proponibile"] = bool(du["c1"] and du["c5"] and du["c6"] and du["c1_nei_controlli"])
    r["U"] = du
    r["U176"] = {"mis": mis(X["U176"], c)}
    r["SPY"] = mis(spy, c)
    r["info"] = INFO
    for v in ("A", "B", "C", "U", "U176"):
        x1 = K.versione(D, v, m=False)
        r.setdefault("m1", {})[v] = mis(x1, c)
    # anni
    anni = pd.DataFrame({v: K.per_anno(X[v]) for v in ("A", "B", "C", "U", "U176", "migliore", "SPY")})
    anni["contanti"] = pd.Series(K.per_anno(c))
    anni.to_csv(RIS / "per_anno.csv", index_label="anno")
    pd.DataFrame(X).to_csv(RIS / "serie.csv.gz", index_label="data")
    pd.DataFrame(sole).to_csv(RIS / "serie_sole.csv.gz", index_label="data")
    # parti uguali a fette separate (informazione)
    S = P.serie()
    cal = D["cal"]
    p = {"cal": cal, "R": np.column_stack([S[k].reindex(cal).fillna(0.0) for k in K.UNDICI]), "c": D["c"],
         "spy": (1 + D["rn"][:, 0]) * (1 + D["ri"][:, 0]) - 1, "L": np.array([1, 1, 1, 1, 1.5, 2.5, 1, 1, 1.25, 2, 1.0])}
    on = np.ones(11, bool)
    ordini = {d + 2: M217.decidi(d, p, on, True, tetto=None)["q"] for d in M217.decisioni(cal) if d >= 63 and cal[d] >= pd.Timestamp("2016-04-01")}
    f = M217.simula(p, ordini, D["i0"])
    r["U_a_fette"] = mis(f["x"], c) | {"debito_punti": float(f["prestito"].mean() * 252 * 100)}
    # contributi e scambi risparmiati in A
    q = K.q_A()
    wn, wd = K.unisci(D, q)
    m = K.moltiplicatore(D, wn, wd)
    i0 = D["i0"]
    r["contributi_A"] = {k: float(((m[:, None] * q[k] * D["H"][k][0] * D["rn"]).sum(1) + (m[:, None] * q[k] * D["H"][k][1] * D["ri"]).sum(1))[i0:].mean() * 252) for k in K.UNDICI}

    def giri(a, b):
        s = np.empty((2 * len(m), 7))
        s[0::2], s[1::2] = a * m[:, None], b * m[:, None]
        return np.abs(np.diff(s[2 * i0:], axis=0)).sum() / (len(m) - i0) * 252

    r["scambi_A"] = {"separati": float(sum(giri(q[k] * D["H"][k][0], q[k] * D["H"][k][1]) for k in K.UNDICI)), "uniti": float(giri(wn, wd))}
    f176 = pd.read_parquet(K.RIC / "dati" / "p176d" / "posizioni.parquet", columns=["g", "ch"])
    f176 = f176[f176.g <= "2024-12-31"]
    r["176_oltre_100_dollari"] = float((f176.ch > 100).mean())
    salva("versioni", r)
    with open(K.QUI / "varianti_224.csv", "w") as out:
        out.write("versione,annuo,discesa,sharpe_oltre_contanti,annuo_spy,discesa_spy,c1,c2,c3,c4,c5,c6,c7,p_a,p_b,t_robusto,anni_in_perdita,esame\n")
        for v in V:
            d = r[v]
            out.write(f"{v},{d['mis']['annuo']:.4f},{d['mis']['discesa']:.4f},{d['mis']['sharpe']:.3f},{r['SPY']['annuo']:.4f},{r['SPY']['discesa']:.4f},"
                      + ",".join("si" if d["cond"][str(i)] else "no" for i in range(1, 8))
                      + f",{d['esame']['p_a']:.3f},{d['esame']['p_b']:.3f},{d['esame']['t']:.2f},{' '.join(map(str, d['esame']['anni_in_perdita']))},\"{d['esame']['esame']}\"\n")
    for v in V:
        d = r[v]
        print(v, {k: round(z, 3) for k, z in d["mis"].items()}, d["cond"], round(d["esame"]["p_a"], 3), round(d["esame"]["p_b"], 3), d["esame"]["esame"])
    print("U", r["U"]["mis"], r["U"]["c1"], r["U"]["c5"], r["U"]["c6"], r["U"]["c1_nei_controlli"], r["U"]["esame"])
    print("migliore", migliore, r["sole"][migliore], "SPY", r["SPY"], "fette", r["U_a_fette"])


def caso_terne(D):
    c = D["cc"]
    s = {"+".join(t): K.shc(K.conto(D, K.q_A(list(t))), c) for t in itertools.combinations(K.UNDICI, 3)}
    nostro = s["+".join([k for k in K.UNDICI if k in K.TURNO])]
    r = {"terne": len(s), "sharpe_A": nostro, "percentile": float(np.mean([v < nostro for v in s.values()])), "mediana": float(np.median(list(s.values()))),
         "p95": float(np.percentile(list(s.values()), 95)), "migliore": max(s, key=s.get)}
    salva("caso_terne", r)
    print(r)


def caso_scorri(D):
    c, i0 = D["cc"], D["i0"]
    T = len(D["cal"]) - i0
    g = np.random.default_rng(224)
    nostro = K.shc(K.versione(D, "A"), c)
    orig = {k: D["H"][k] for k in K.TURNO}
    s, ann = [], []
    for _ in range(200):
        n = int(g.integers(63, T - 63))
        for k in K.TURNO:
            nuovo = []
            for a in orig[k]:
                b = a.copy()
                b[i0:] = np.roll(a[i0:], n, axis=0)
                nuovo.append(b)
            D["H"][k] = tuple(nuovo)
        x = K.versione(D, "A")
        s.append(K.shc(x, c))
        ann.append(K.annuo(x))
    D["H"].update(orig)
    r = {"giri": 200, "sharpe_A": nostro, "percentile": float(np.mean([v < nostro for v in s])), "mediana": float(np.median(s)), "p95": float(np.percentile(s, 95)),
         "annuo_mediano": float(np.median(ann))}
    salva("caso_scorri", r)
    print(r)


def caso_famiglie(D):
    c = D["cc"]
    g = np.random.default_rng(224)
    nostro = K.shc(K.versione(D, "B"), c)
    s = []
    for _ in range(200):
        p = list(g.permutation(K.UNDICI))
        fam = {"a": p[:6], "b": p[6:8], "c": p[8:10], "d": p[10:]}
        s.append(K.shc(K.conto(D, K.q_B(fam)), c))
    r = {"giri": 200, "sharpe_B": nostro, "percentile": float(np.mean([v < nostro for v in s])), "mediana": float(np.median(s)), "p95": float(np.percentile(s, 95))}
    salva("caso_famiglie", r)
    print(r)


def senza(D):
    c, spy = D["cc"], D["spy"]
    righe = []
    for k in K.UNDICI:
        a = K.conto(D, {n: q for n, q in K.q_A().items() if n != k})
        u = K.conto(D, {n: 0.1 for n in K.UNDICI if n != k})
        righe.append({"senza": k, **{f"A_{n}": v for n, v in mis(a, c).items()}, **{f"U_{n}": v for n, v in mis(u, c).items()}, "c1": c1(a, spy), "c3": c3(a, u, c)})
    t = pd.DataFrame(righe)
    t.to_csv(RIS / "senza_una.csv", index=False)
    print(t.round(3).to_string(index=False))


def esegui(cosa, D):
    {"versioni": versioni, "caso_terne": caso_terne, "caso_scorri": caso_scorri, "caso_famiglie": caso_famiglie, "senza": senza}[cosa](D)
