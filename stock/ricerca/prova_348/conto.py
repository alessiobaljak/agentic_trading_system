"""Prova 348: la notte con lo SPY al posto dei venduti (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_348.conto parita | prova | rimescolati"""
import hashlib
import json
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


def _no(*a, **k):
    raise RuntimeError("prova 348: nessuna richiesta di rete ammessa")


socket.socket.connect = _no
socket.socket.connect_ex = _no

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import pulita

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
TMP = DATI / "p348" / "tmp"
TMP.mkdir(parents=True, exist_ok=True)
FINE = pd.Timestamp("2024-12-31")
K, N, AZIONE, FINRA, FINRA_MAX = 1e4, 25, .0043, .000166, 8.30
FETTA = K / 2 / N
VERSIONI = ("originale", "V0", "V1", "V2")


def tavola():
    Z = pd.read_parquet(DATI / "p176d" / "tavola.parquet")
    assert Z.g.max() <= FINE
    return Z


def pronta(Z, p=None):
    P = pulita(Z if p is None else Z.assign(V2=p))
    return P[P.g < FINE]


def aste_spy():
    """Prezzi ufficiali d'asta dello SPY (dati/aste1500), fino al 31/12/2024."""
    d = pd.concat([pd.read_parquet(f, columns=["sim", "g", "ap", "ch"], filters=[("sim", "==", "SPY")]) for f in sorted((DATI / "aste1500").glob("*.parquet"))])
    d = d.assign(g=pd.to_datetime(d.g)).drop_duplicates("g", keep="last").set_index("g").sort_index()
    return d[d.index <= FINE]


def spy_dati():
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    y = y[y.index <= FINE]
    prima = y.Close.shift(1)
    d = prima - y.Close * y["Adj Close"].shift(1) / y["Adj Close"]
    d = d.where(d >= .05, 0.0)
    vietata = (y.Low / prima - 1) <= -.10
    A = aste_spy().reindex(y.index)
    return pd.DataFrame({"chiusura": A.ch, "prima": prima, "dividendo": d,
                         "notte": (A.ap.shift(-1) + d.shift(-1)) / A.ch - 1,
                         "notte_yahoo": (y.Open.shift(-1) + d.shift(-1)) / y.Close - 1,
                         "vietata": vietata | vietata.shift(1, fill_value=False),
                         "cc": y["Adj Close"].shift(-1) / y["Adj Close"] - 1})


def posizioni(P):
    z = P[P.P1 * 1.01 <= FETTA]
    f = Q.posizioni(z, z.V2, N)
    return f.assign(q=np.floor(FETTA / (f.P1 * 1.01)))


def gamba_titoli(f, cal, extra):
    """Guadagno netto (in dollari) e commissione piu' FINRA dei titoli in f, per notte."""
    v = f.q * f.ch
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra
    com = 2 * AZIONE * f.q + np.minimum(FINRA * f.q, FINRA_MAX)

    def per(s):
        return s.groupby(f.g).sum().reindex(cal).fillna(0)

    return per(v * r - com), per(com), per(v)


def gamba_spy(voluto, S, giorni, extra):
    """SPY venduto per il valore voluto (dollari, per notte). Rende netto, commissione, valore aperto, quote."""
    q = np.round(voluto / S.prima).where(~S.vietata, 0.0)
    v = q * S.chiusura
    com = 2 * AZIONE * q + np.minimum(FINRA * q, FINRA_MAX)
    netto = v * (-S.notte - Q.SEC - Q.PRESTITO / 360 * giorni - 2 * extra) - com
    return netto, com, v, q


def conto(f, S0, quale, extra=0.0):
    """f = posizioni() dell'originale; S0 = spy_dati(). Rende serie del conto e dettagli per notte."""
    cal = pd.DatetimeIndex(np.sort(f.g.unique()))
    c = pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0)
    lunghi, corti = f[f.lato > 0], f[f.lato < 0]
    nl, cl, vl = gamba_titoli(lunghi, cal, extra)
    d = {"valore_comprato": vl / K}
    zero = pd.Series(0.0, index=cal)
    nc, cc_, vc = zero, zero, zero
    if quale == "originale":
        nc, cc_, vc = gamba_titoli(corti, cal, extra)
    elif quale == "V1":
        ordine = corti.groupby("g").V2.rank(ascending=True, method="first")
        nc, cc_, vc = gamba_titoli(corti[ordine <= 12], cal, extra)
    S = S0.reindex(cal)
    assert S[["prima", "chiusura", "notte", "cc"]].notna().all().all(), "SPY: giorni mancanti"
    giorni = f.groupby("g").giorni.first().reindex(cal)
    ns, cs, vs, qs = zero, zero, zero, zero
    if quale != "originale":
        voluto = (vl - vc).clip(lower=0)
        if quale == "V2":
            paniere = (lunghi.q * lunghi.ch * lunghi.y.fillna(0)).groupby(lunghi.g).sum().reindex(cal).fillna(0) / vl
            beta = (paniere.rolling(60).cov(S.notte) / S.notte.rolling(60).var()).shift(1).fillna(1.0).clip(0, 1.5)
            voluto = beta * vl
            d["beta"] = beta
        ns, cs, vs, qs = gamba_spy(voluto, S, giorni, extra)
        d["saltata_201"] = S.vietata.astype(float)
    x = (nl + nc + ns) / K + c * .5
    d.update(x=x, com_comprati=cl, com_titoli_venduti=cc_, com_spy=cs, valore_titoli_venduti=vc / K, valore_spy=vs / K, quote_spy=qs, c=c,
             netto_comprati=nl / K, netto_venduti=(nc + ns) / K, notte_spy=S.notte, spy=S.cc)
    return x, pd.DataFrame(d)


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    v = (1 + x).cumprod()
    return float((v / v.cummax().clip(lower=1) - 1).min())


def composti(x):
    return {int(a): float((1 + v).prod() - 1) for a, v in x.groupby(x.index.year)}


def mesi(x):
    m = [float((1 + v).prod() - 1) for _, v in x.groupby(x.index.to_period("M")) if len(v) >= 10]
    return 100 * float(np.mean([v > 0 for v in m])), len(m)


def parita():
    Z = tavola()
    P = pronta(Z)
    f = posizioni(P)
    S0 = spy_dati()
    x, _ = conto(f, S0, "originale", 1e-4)
    salvata = pd.read_csv(QUI.parent / "prova_258" / "risultati" / "serie.csv.gz", index_col=0, parse_dates=True)["originale_G1"]
    stessi = x.index.equals(salvata.index)
    scarto = float(np.abs(x.to_numpy() - salvata.reindex(x.index).to_numpy()).max())
    ok1 = bool(stessi and scarto <= 1e-8)
    print(f"parita' 1: stessi giorni {stessi} ({len(x)}), differenza massima {scarto:.2e}: {'OK' if ok1 else 'FALLITA'}")
    # SPY (Nota della sessione): asta in tutte le notti, nessuna oltre 1% da Yahoo senza spiegazione; Yahoo e nspy per informazione
    cal = x.index
    n = S0.notte.reindex(cal)
    nspy = f.groupby("g").nspy.first().reindex(cal)
    info = {"notti": len(cal), "notti_senza_asta": int(n.isna().sum())}
    for nome, altra in (("yahoo", S0.notte_yahoo.reindex(cal)), ("nspy", nspy)):
        d = altra - n
        info[nome] = {"oltre_0,10%": int((d.abs() > .001).sum()), "oltre_1%": int((d.abs() > .01).sum()), "massima_differenza": float(d.abs().max()), "somma_con_segno": float(d.sum())}
    grandi = (S0.notte_yahoo.reindex(cal) - n)
    info["notti_oltre_1%_da_yahoo"] = {str(g.date()): round(float(v), 5) for g, v in grandi[grandi.abs() > .01].items()}
    stacchi = S0.dividendo.shift(-1).reindex(cal) > 0
    info["stacchi_trovati"] = int(stacchi.sum())
    info["notti_SEC201"] = [str(g.date()) for g in cal[S0.vietata.reindex(cal).to_numpy(bool)]]
    ok = info["notti_senza_asta"] == 0 and not info["notti_oltre_1%_da_yahoo"]
    (QUI / "parita.json").write_text(json.dumps({"parita_1": {"stessi_giorni": stessi, "differenza_massima": scarto, "passa": ok1}, "spy": {**info, "passa": bool(ok)}}, indent=1))
    print("SPY d'asta:", json.dumps(info), "OK" if ok else "FALLITA")
    # parita' 2: i comprati di V0, V1, V2 sono quelli dell'originale (stesso codice, stessa tabella f)
    base = conto(f, S0, "originale")[1]
    for v in ("V0", "V1", "V2"):
        d_ = conto(f, S0, v)[1]
        assert np.array_equal(d_.netto_comprati, base.netto_comprati) and np.array_equal(d_.com_comprati, base.com_comprati), v
    print("parita' 2: comprati identici in V0, V1, V2: OK")


def esame_intero(x, spy_, c, sharpe_v):
    r = E.esame(x, confronto=spy_, contanti=c, sharpe_versioni=sharpe_v, n_versioni=3)
    j = giudizio(r)
    m = r["misure"]
    n = min(r["in_vigore"]["giorni_efficaci"], m["giorni"])
    cap = {"giorni_efficaci": n, "t": m["sharpe"] * (n / 252) ** .5, "probabilita_senza_sconto": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"]),
           "prob_battere_spy": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"])}
    a, b, bc = composti(x - c), composti(x), composti(c)
    perdita = sorted(k for k in a if a[k] <= 0 or b[k] - bc[k] <= 0)
    return r, j, cap, perdita


def contro(x, base, c, sharpe_base, sharpe_diff, diff):
    """Le due probabilita' di battere `base` (AMBIGUITA 11 e 12)."""
    r = E.esame(x - c, sharpe_versioni=sharpe_diff["tutte"], n_versioni=3)
    m, n = r["misure"], r["in_vigore"]["giorni_efficaci"]
    p1 = E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=sharpe_base)
    p1c = E.prob_non_fortuna(m["sharpe"], min(n, m["giorni"]), m["asimmetria"], m["curtosi"], soglia_annua=sharpe_base)
    rd = E.esame(diff, sharpe_versioni=sharpe_diff["tutte"], n_versioni=3)
    md = rd["misure"]
    return {"prob_sharpe_sopra": p1, "prob_sharpe_sopra_giorni_veri": p1c, "prob_differenza_con_sconto": rd["esame"]["sconto"]["probabilita"],
            "prob_differenza_senza_sconto": rd["in_vigore"]["probabilita"], "giorni_efficaci": n, "giorni_efficaci_differenza": rd["in_vigore"]["giorni_efficaci"],
            "sharpe": m["sharpe"], "sharpe_confronto": sharpe_base, "sharpe_differenza": md["sharpe"], "t_differenza": rd["in_vigore"]["t_robusto"]}


def prova():
    pz = json.loads((QUI / "parita.json").read_text())
    assert pz["parita_1"]["passa"] and pz["spy"]["passa"], "parita' non passate"
    Z = tavola()
    f = posizioni(pronta(Z))
    S0 = spy_dati()
    X, X1, D = {}, {}, {}
    for v in VERSIONI:
        X[v], D[v] = conto(f, S0, v)
        X1[v], _ = conto(f, S0, v, 1e-4)
        D[v].to_csv(TMP / f"notti_{v}.csv.gz")
    cal = X["V0"].index
    spy_, c = D["V0"].spy, D["V0"].c
    pd.DataFrame({**X, **{f"{v}|+0,01%": X1[v] for v in VERSIONI}, "SPY": spy_, "contanti": c}).to_csv(QUI / "serie.csv.gz")

    T = {}
    for nome, x, d in [*((v, X[v], D[v]) for v in VERSIONI), *((f"{v}|+0,01%", X1[v], D[v]) for v in VERSIONI), ("SPY", spy_, None)]:
        anni = composti(x)
        oltre = composti(x - c)
        cc = composti(c)
        t = {"annuo": 100 * annuo(x), "discesa": 100 * discesa(x), "mesi_su_100": mesi(x)[0], "mesi_contati": mesi(x)[1], "notte_peggiore": 100 * float(x.min()),
             "sharpe_oltre_contanti": E.sharpe(x - c),
             "anni_conto_in_perdita": " ".join(str(a) for a in anni if anni[a] <= 0),
             "anni_in_perdita_oltre_interessi": " ".join(str(a) for a in anni if oltre[a] <= 0 or anni[a] - cc[a] <= 0 or (x - c)[x.index.year == a].sum() <= 0),
             "annuo_senza_2020_2021": 100 * annuo(x[~x.index.year.isin([2020, 2021])]),
             "sensibilita_allo_spy_notte": float(np.cov(x, D["V0"].notte_spy)[0, 1] / D["V0"].notte_spy.var()) if nome != "SPY" else 1.0}
        if d is not None and "|" not in nome:
            t.update(com_dollari_anno=float((d.com_comprati + d.com_titoli_venduti + d.com_spy).mean() * 252), com_comprati=float(d.com_comprati.mean() * 252),
                     com_titoli_venduti=float(d.com_titoli_venduti.mean() * 252), com_spy=float(d.com_spy.mean() * 252),
                     comprato_medio=float(d.valore_comprato.mean()), venduto_titoli_medio=float(d.valore_titoli_venduti.mean()), venduto_spy_medio=float(d.valore_spy.mean()),
                     lordo_massimo=float((d.valore_comprato + d.valore_titoli_venduti + d.valore_spy).max()),
                     contributo_comprati_somma_anno=100 * float(d.netto_comprati.mean() * 252), contributo_venduti_somma_anno=100 * float(d.netto_venduti.mean() * 252))
        t.update({str(a): 100 * v for a, v in anni.items()})
        t.update({f"oltre_{a}": 100 * v for a, v in oltre.items()})
        T[nome] = t
    pd.DataFrame(T).T.to_csv(QUI / "tabella.csv")

    sh = [E.sharpe(X[v] - c) for v in ("V0", "V1", "V2")]
    esami = {}
    for v in VERSIONI:
        r, j, cap, perdita = esame_intero(X[v], spy_, c, sh)
        esami[v] = {"misure": r["misure"], "in_vigore": r["in_vigore"], "sconto": r["esame"]["sconto"], "giudizio": j, "giorni_veri": cap, "anni_in_perdita_composto": perdita}
    (QUI / "esami.json").write_text(json.dumps(esami, indent=1, default=float))

    o, v0 = X["originale"], X["V0"]
    contro_o, contro_s = {}, {}
    do = {v: X[v] - o for v in ("V0", "V1", "V2")}
    ds = {v: X[v] - spy_ for v in ("V0", "V1", "V2")}
    for v in ("V0", "V1", "V2"):
        contro_o[v] = contro(X[v], o, c, E.sharpe(o - c), {"tutte": [E.sharpe(d) for d in do.values()]}, do[v])
        contro_s[v] = contro(X[v], spy_, c, E.sharpe(spy_ - c), {"tutte": [E.sharpe(d) for d in ds.values()]}, ds[v])
    senza = ~cal.year.isin([2020, 2021])
    e0 = esami["V0"]
    po, ps = contro_o["V0"], contro_s["V0"]
    cond = {
        "1": {"passa": bool(annuo(v0) > annuo(spy_) and discesa(v0) >= discesa(spy_)), "V0": annuo(v0), "SPY": annuo(spy_), "discesa_V0": discesa(v0), "discesa_SPY": discesa(spy_)},
        "2": {"passa": bool(annuo(v0) > annuo(o) and discesa(v0) >= discesa(o) - .01), "V0": annuo(v0), "originale": annuo(o), "discesa_V0": discesa(v0), "discesa_originale": discesa(o)},
        "3": {"passa": bool(po["prob_sharpe_sopra"] >= .8 and po["prob_differenza_con_sconto"] >= .8), **po},
        "4": {"passa": bool(ps["prob_sharpe_sopra"] >= .8 and ps["prob_differenza_con_sconto"] >= .8), **ps},
        "5": {"passa": bool(annuo(v0[senza]) > annuo(o[senza])), "V0": annuo(v0[senza]), "originale": annuo(o[senza])},
        "7": {"passa": bool(e0["giudizio"]["passa"] and not e0["anni_in_perdita_composto"]), "scritta": e0["giudizio"]["scritta"], "anni_composto": e0["anni_in_perdita_composto"],
              "t": e0["in_vigore"]["t_robusto"], "t_giorni_veri": e0["giorni_veri"]["t"], "probabilita_con_sconto": e0["sconto"]["probabilita"],
              "giorni_efficaci": e0["in_vigore"]["giorni_efficaci"], "giorni": e0["misure"]["giorni"]},
    }
    (QUI / "condizioni.json").write_text(json.dumps(cond, indent=1, default=float))
    (QUI / "contro.json").write_text(json.dumps({"originale": contro_o, "SPY": contro_s}, indent=1, default=float))
    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    R = []
    for nome in VERSIONI:
        for extra, x in ((0.0, X[nome]), (1e-4, X1[nome])):
            par = {"versione": nome, "per_lato": N, "conto": K, "scarto_in_piu": extra, "asta_per_azione": AZIONE, "finra": FINRA, "prestito": Q.PRESTITO}
            R.append(dict(ora_utc=ora, prova=348, variante=nome, parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
                          scala="notte (chiusura-apertura)", commit="non letto", seme="nessuno", giorni=len(x), annuo_composto=round(annuo(x), 4), discesa=round(discesa(x), 4),
                          sharpe_oltre_contanti=round(E.sharpe(x - c), 3), esito="fissata, decide" if nome == "V0" and not extra else "accanto"))
    pd.DataFrame(R).to_csv(QUI / "varianti.csv", index=False)
    for k, v in cond.items():
        print(k, v["passa"], end="; ")
    print()


def rimescolati():
    Z = tavola()
    S0 = spy_dati()
    soglia = annuo(pd.read_csv(QUI / "serie.csv.gz", index_col=0, parse_dates=True)["V0"])
    rng = np.random.default_rng(348)
    R = []
    for i in range(100):
        x, _ = conto(posizioni(pronta(Z, rng.random(len(Z)))), S0, "V0")
        R.append(dict(giro=i, annuo=annuo(x), discesa=discesa(x)))
        pd.DataFrame(R).to_csv(QUI / "rimescolati.csv", index=False)
    a = pd.DataFrame(R).annuo
    n = int((a >= soglia).sum())
    (QUI / "condizione6.json").write_text(json.dumps({"passa": n <= 5, "giri_pari_o_sopra": n, "mediana": float(a.median()), "massimo": float(a.max()), "V0": soglia}, indent=1))
    print("condizione 6: giri >= V0", n, "su 100; mediana", round(100 * a.median(), 2), "massimo", round(100 * a.max(), 2), "V0", round(100 * soglia, 2))


if __name__ == "__main__":
    {"parita": parita, "prova": prova, "rimescolati": rimescolati}[sys.argv[1]]()
