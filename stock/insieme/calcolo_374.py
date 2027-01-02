"""Prova 374 (REGOLE_374.md, AMBIGUITA_374.md). Solo fino al 31/12/2024.
python3 -m stock.insieme.calcolo_374 parita | versioni | caso N M | scorri N M | passato | riassunto_caso"""
from __future__ import annotations
import glob
import itertools
import json
import math
import sys
import numpy as np
import pandas as pd

from stock.insieme import calcolo_224 as K
from stock.insieme import posizioni as P
from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.giudizio import giudizio

QUI = K.QUI
RIS = QUI / "risultati_374"
ST = P.STRUMENTI
UNDICI = K.UNDICI
QUATTRO = ["88", "35", "20", "VIX"]
SETTE = ["50", "56", "60", "61", "96", "116", "153"]
INIZIO, FINE = pd.Timestamp("2016-01-04"), pd.Timestamp("2024-12-31")
L_INIZIO, L_FINE = pd.Timestamp("2000-01-03"), pd.Timestamp("2015-12-31")
SCARTO, SEC, FINRA, DEBITO, CORTO = K.SCARTO, K.SEC, K.FINRA, K.DEBITO, K.CORTO
TETTO, BANDA, SOPRA, CAPITALE, MARG = 1.9, 0.05, 1.95, 10_000.0, 0.30
FILE_PREZZI = {"SPY": "SPY.csv", "QQQ": "QQQ.csv", "IEF": "p28_yahoo_IEF.csv", "TLT": "p61_yahoo_TLT.csv", "GLD": "p61_yahoo_GLD.csv",
               "DBC": "p61_yahoo_DBC.csv", "UUP": "p61_yahoo_UUP.csv"}
VERSIONI = {"A": [({k: 1.0}) for k in QUATTRO],
            "B": [({k: 1.0}) for k in QUATTRO] + [{k: 1 / 7 for k in SETTE}],
            "C": [({k: 1.9}) for k in ["88", "35", "20"]]}


def carica() -> dict:
    cal, ret, H = P.posizioni()
    cal_s = pd.Series(cal, index=cal)
    D = {"cal": cal, "gap": cal_s.diff().dt.days.fillna(1).to_numpy(float), "c": contanti_giornalieri(cal).to_numpy(float)}
    D["rn"] = np.column_stack([ret[s]["rn"].to_numpy() for s in ST])
    D["ri"] = np.column_stack([ret[s]["ri"].to_numpy() for s in ST])
    D["H"] = {k: (H[k][0][ST].to_numpy(float), H[k][1][ST].to_numpy(float)) for k in UNDICI}
    pr = []
    for s in ST:
        t = vault.taglia(pd.read_csv(P.RIC / "dati" / FILE_PREZZI[s], index_col=0, parse_dates=True))
        pr.append(t["Close"].reindex(cal).ffill().bfill().shift(1).bfill().to_numpy(float))
    D["prezzo"] = np.column_stack(pr)
    assert cal[-1] <= FINE
    return periodo(D, INIZIO, FINE)


def periodo(D, da, a) -> dict:
    D = dict(D)
    D["i0"] = int(D["cal"].searchsorted(da))
    D["i1"] = int(D["cal"].searchsorted(a, side="right"))
    D["idx"] = D["cal"][D["i0"]:D["i1"]]
    D["spy"] = pd.Series((1 + D["rn"][:, 0]) * (1 + D["ri"][:, 0]) - 1, index=D["cal"]).loc[D["idx"]]
    D["cc"] = pd.Series(D["c"], index=D["cal"]).loc[D["idx"]]
    return D


# ---------------------------------------------------------------- motore
def motore(D, blocchi, tetto=TETTO, doppie=False, ritardo=False, dettagli=False):
    """blocchi = elenco in ordine di precedenza di (wn, wd) gia' per la quota (T x 7). Rende la serie del conto sul periodo di D."""
    i0, i1 = D["i0"], D["i1"]
    bn = np.stack([b[0] for b in blocchi])
    bd = np.stack([b[1] for b in blocchi])
    if ritardo:
        bn = np.concatenate([np.zeros_like(bn[:, :1]), bn[:, :-1]], axis=1)
        bd = np.concatenate([np.zeros_like(bd[:, :1]), bd[:, :-1]], axis=1)

    def bersagli(b):
        tot = np.zeros(b.shape[1:])
        for w in b:
            if tetto is not None:
                g = np.abs(w).sum(1)
                spazio = np.maximum(tetto - np.abs(tot).sum(1), 0.0)
                f = np.where(g > spazio, spazio / np.maximum(g, 1e-12), 1.0)
                w = w * f[:, None]
            tot = tot + w
        return tot

    tn, td = bersagli(bn), bersagli(bd)
    k = 2.0 if doppie else 1.0
    scarto, sec, finra = SCARTO * k, SEC * k, FINRA * k
    rn, ri, pz, c, gap = D["rn"], D["ri"], D["prezzo"], D["c"], D["gap"]
    n = i1 - i0
    x = np.zeros(n)
    d = {m: np.zeros(n) for m in ("spese", "debito", "prestito", "interessi", "lorda_n", "lorda_g", "scambio")}
    V, prima, E_ = np.zeros(7), np.zeros(7), 1.0
    ordini, sotto1, margine, ritorni, morto = [], 0, 0, 0, False

    def ordine(target, t, i):
        nonlocal E_, V, prima, sotto1, ordini
        peso = V / E_
        manda = (np.abs(target - prima) > 1e-9) | (np.abs(peso - target) > BANDA)
        if tetto is not None and np.abs(peso).sum() > SOPRA:
            manda[:] = True
        prima = target
        tr = np.zeros(7)
        if not manda.any():
            return tr
        nuovo = np.where(manda, target * E_, V)
        for j in np.flatnonzero((nuovo < 0) & manda):
            nuovo[j] = -math.floor(-nuovo[j] * CAPITALE / pz[t, j]) * pz[t, j] / CAPITALE
        tr = nuovo - V
        piccolo = (np.abs(tr) * CAPITALE < 1.0) & (np.abs(tr) > 1e-9)
        sotto1 += int(piccolo.sum())
        tr[np.abs(tr) * CAPITALE < 1.0] = 0.0
        a = np.abs(tr)
        if not a.any():
            return tr
        vend = np.maximum(-tr, 0.0)
        cs = float((a * scarto).sum() + vend.sum() * sec + (vend / pz[t] * finra).sum())
        d["spese"][i] += cs / E_
        d["scambio"][i] += float(a.sum()) / E_
        if dettagli:
            ordini.extend((a[a > 0] * CAPITALE).tolist())
        E_ -= cs
        V = V + tr
        return tr

    ordine(tn[i0], i0, 0)
    base = 1.0
    for t in range(i0, i1):
        i = t - i0
        E0 = E_
        lungo = float(V[V > 0].sum())
        corto = float(-V[V < 0].sum())
        g = V * rn[t]
        E_ += float(g.sum())
        V = V + g
        interesse = max(E0 - lungo, 0.0) * c[t]
        debito = max(lungo - E0, 0.0) * DEBITO / 360 * gap[t]
        prest = corto * CORTO / 360 * gap[t]
        E_ += interesse - debito - prest
        d["interessi"][i], d["debito"][i], d["prestito"][i] = interesse / E0, debito / E0, prest / E0
        d["lorda_n"][i] = float(np.abs(V).sum()) / max(E_, 1e-9)
        margine += int(E_ < MARG * np.abs(V).sum())
        if E_ <= 0:
            x[i], morto = -1.0, True
            break
        tr_a = ordine(td[t], t, i)
        d["lorda_g"][i] = float(np.abs(V).sum()) / E_
        g = V * ri[t]
        E_ += float(g.sum())
        V = V + g
        margine += int(E_ < MARG * np.abs(V).sum())
        if E_ <= 0:
            x[i], morto = -1.0, True
            break
        if t + 1 < len(tn):
            tr_c = ordine(tn[t + 1], t, i)
            ritorni += int(((tr_a * tr_c) < 0).sum())
        x[i] = E_ / base - 1
        base = E_
    out = pd.Series(x, index=D["idx"])
    if not dettagli:
        return out
    o = np.array(ordini)
    anni = n / 252
    info = {"spese_punti": float(d["spese"].mean() * 25200), "debito_punti": float(d["debito"].mean() * 25200),
            "prestito_punti": float(d["prestito"].mean() * 25200), "interessi_punti": float(d["interessi"].mean() * 25200),
            "scambi_volte_anno": float(d["scambio"].mean() * 252),
            "giorni_in_mercato": float(((d["lorda_n"] > 1e-9) | (d["lorda_g"] > 1e-9)).mean()),
            "lorda_media_notte": float(d["lorda_n"].mean()), "lorda_max_notte": float(d["lorda_n"].max()),
            "lorda_media_giorno": float(d["lorda_g"].mean()), "lorda_max_giorno": float(d["lorda_g"].max()),
            "ordini_anno": len(o) / anni, "ordine_minimo": float(o.min()), "ordine_mediano": float(np.median(o)), "saltati_sotto_1_dollaro": sotto1,
            "ritorni_stesso_giorno": ritorni, "margine_non_basta": margine, "conto_a_zero": morto}
    return out, info


def blocchi(D, lista):
    return [(sum(q * D["H"][k][0] for k, q in b.items()), sum(q * D["H"][k][1] for k, q in b.items())) for b in lista]


def conto(D, lista, **kw):
    return motore(D, blocchi(D, lista), **kw)


def sola(D, k, ell=1.0, **kw):
    return motore(D, blocchi(D, [{k: ell}]), tetto=None, **kw)


# ---------------------------------------------------------------- misure
def mis(x, c):
    m = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
    return {"annuo": K.annuo(x), "discesa": K.discesa(x), "sharpe": K.shc(x, c), "mesi_in_guadagno": float((m > 0).mean()), "mese_peggiore": float(m.min()),
            "mesi": int(len(m)), "anni_rossi_netti": [a for a, v in K.per_anno(x).items() if v <= 0]}


def c1(x, spy):
    return bool(K.annuo(x) > K.annuo(spy) and K.discesa(x) >= K.discesa(spy))


def alla_stessa_discesa(D, k, dd):
    if K.discesa(sola(D, k, 2.0)) >= dd:
        return 2.0, sola(D, k, 2.0)
    lo, hi = 0.05, 2.0
    for _ in range(20):
        me = (lo + hi) / 2
        lo, hi = (me, hi) if K.discesa(sola(D, k, me)) >= dd else (lo, me)
    return lo, sola(D, k, lo)


def salva(nome, d):
    (RIS / f"{nome}.json").write_text(json.dumps(d, indent=1, default=float))


# ---------------------------------------------------------------- parti
def parita():
    K.RIS = RIS
    K.parita(K.carica())


def versioni(D):
    spy, c = D["spy"], D["cc"]
    X, I = {}, {}
    for v, l in VERSIONI.items():
        X[v], I[v] = conto(D, l, dettagli=True)
    sole = {k: sola(D, k) for k in UNDICI}
    migl = max(sole, key=lambda k: K.annuo(sole[k]))
    X["U11"] = conto(D, [{k: 1 / 11 for k in UNDICI}])
    X["U4"] = conto(D, [{k: 0.25 for k in QUATTRO}])
    X["migliore"] = sole[migl]
    X["SPY"] = spy
    S = [K.shc(X[v], c) for v in VERSIONI]
    Sd = [E.sharpe(X[v] - spy) for v in VERSIONI]
    r = {"migliore": migl, "SPY": mis(spy, c), "sole": {k: mis(s, c) for k, s in sole.items()}, "info": I}
    for nome in ("U11", "U4", "migliore"):
        r[nome] = mis(X[nome], c)
    for v in VERSIONI:
        x = X[v]
        a = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)
        b = E.esame(x - spy, sharpe_versioni=Sd, n_versioni=3)
        g = giudizio(a)
        pa, pb = a["confronto_spy"]["probabilita_di_battere_lo_spy"], b["esame"]["sconto"]["probabilita"]
        ell, xl = alla_stessa_discesa(D, migl, K.discesa(x))
        r[v] = {"mis": mis(x, c), "cond": {"1": c1(x, spy), "2": bool(pa >= 0.80 and pb >= 0.80), "3": bool(g["passa"])}, "p_a": pa, "p_b": pb,
                "t": a["in_vigore"]["t_robusto"], "p_sconto": a["esame"]["sconto"]["probabilita"], "esame": g["scritta"],
                "anni_oltre_interessi": a["per_anno_composto"], "stessa_discesa": {"ell": ell, **mis(xl, c)},
                "spese_doppie": mis(conto(D, VERSIONI[v], doppie=True), c), "ritardo": mis(conto(D, VERSIONI[v], ritardo=True), c)}
    r["confronti_doppie_ritardo"] = {"migliore": {"spese_doppie": mis(sola(D, migl, doppie=True), c), "ritardo": mis(sola(D, migl, ritardo=True), c)}}
    anni = pd.DataFrame({n: K.per_anno(x) for n, x in X.items()})
    anni["contanti"] = pd.Series(K.per_anno(c))
    for v in VERSIONI:
        anni[f"{v}_oltre_interessi"] = pd.Series(r[v]["anni_oltre_interessi"])
    anni.to_csv(RIS / "per_anno.csv", index_label="anno")
    pd.DataFrame(X).to_csv(RIS / "serie.csv.gz", index_label="data")
    pd.DataFrame(sole).to_csv(RIS / "serie_sole.csv.gz", index_label="data")
    r["giorni_in_mercato_sole"] = {k: giorni_in_mercato(D, k) for k in UNDICI}
    salva("versioni", r)
    with open(QUI / "varianti_374.csv", "w") as out:
        out.write("versione,annuo,discesa,sharpe_oltre_contanti,annuo_spy,discesa_spy,mesi_in_guadagno,c1,c2,c3,p_a,p_b,t_robusto,anni_rossi_netti,esame\n")
        for v in VERSIONI:
            z = r[v]
            m = z["mis"]
            out.write(f"{v},{m['annuo']:.4f},{m['discesa']:.4f},{m['sharpe']:.3f},{r['SPY']['annuo']:.4f},{r['SPY']['discesa']:.4f},{m['mesi_in_guadagno']:.3f},"
                      + ",".join("si" if z["cond"][i] else "no" for i in "123")
                      + f",{z['p_a']:.3f},{z['p_b']:.3f},{z['t']:.2f},{' '.join(map(str, m['anni_rossi_netti']))},\"{z['esame']}\"\n")
    for v in VERSIONI:
        print(v, {k: round(z, 3) for k, z in r[v]["mis"].items() if isinstance(z, float)}, r[v]["cond"], round(r[v]["p_a"], 3), round(r[v]["p_b"], 3), r[v]["esame"])
    for n in ("SPY", "U11", "U4", "migliore"):
        print(n, {k: round(z, 3) for k, z in r[n].items() if isinstance(z, float)})
    print("migliore", migl, "giorni in mercato", {k: round(z, 2) for k, z in r["giorni_in_mercato_sole"].items()})
    print((anni * 100).round(1).to_string())


def giorni_in_mercato(D, k):
    wn, wd = D["H"][k]
    i0, i1 = D["i0"], D["i1"]
    return float(((np.abs(wn[i0:i1]).sum(1) > 0) | (np.abs(wd[i0:i1]).sum(1) > 0)).mean())


def scelte(D):
    giorni = {k: giorni_in_mercato(D, k) for k in UNDICI}
    return [sorted(t, key=lambda k: (giorni[k], UNDICI.index(k))) for t in itertools.combinations(UNDICI, 4)]


def caso(D, da, a):
    out = {}
    for t in scelte(D)[da:a]:
        x = conto(D, [{k: 1.0} for k in t])
        out["+".join(t)] = {"sharpe": K.shc(x, D["cc"]), "annuo": K.annuo(x), "discesa": K.discesa(x), "rossi_dal_2018": [y for y, v in K.per_anno(x).items() if v <= 0 and y >= 2018],
                            "batte_spy": c1(x, D["spy"])}
    salva(f"caso_{da:03d}", out)
    print(len(out))


def scorri(D, da, a):
    i0, i1 = D["i0"], D["i1"]
    T = i1 - i0
    g = np.random.default_rng(374)
    passi = [int(g.integers(63, T - 63)) for _ in range(200)]
    orig = {k: D["H"][k] for k in QUATTRO}
    out = []
    for j in range(da, a):
        for k in QUATTRO:
            nuovo = []
            for w in orig[k]:
                b = w.copy()
                b[i0:i1] = np.roll(w[i0:i1], passi[j], axis=0)
                nuovo.append(b)
            D["H"][k] = tuple(nuovo)
        x = conto(D, VERSIONI["A"])
        out.append({"giro": j, "passo": passi[j], "sharpe": K.shc(x, D["cc"]), "annuo": K.annuo(x), "discesa": K.discesa(x)})
    salva(f"scorri_{da:03d}", out)
    print(len(out))


def riassunto_caso():
    s = {}
    for f in sorted(glob.glob(str(RIS / "caso_[0-9]*.json"))):
        s.update(json.loads(open(f).read()))
    g = []
    for f in sorted(glob.glob(str(RIS / "scorri_[0-9]*.json"))):
        g += json.loads(open(f).read())
    A = json.loads((RIS / "versioni.json").read_text())["A"]["mis"]
    nostro = s["+".join(QUATTRO)]
    assert abs(nostro["annuo"] - A["annuo"]) < 1e-9, "A fra le 330 non coincide"
    r = {"scelte": len(s), "giri": len(g)}
    for m in ("sharpe", "annuo"):
        v = np.array([z[m] for z in s.values()])
        h = np.array([z[m] for z in g])
        r[m] = {"A": A[m], "percentile_scelte": float((v < A[m]).mean()), "posto": int((v > A[m] + 1e-12).sum() + 1), "mediana_scelte": float(np.median(v)), "p95_scelte": float(np.percentile(v, 95)),
                "percentile_scorri": float((h < A[m]).mean()), "mediana_scorri": float(np.median(h)), "p95_scorri": float(np.percentile(h, 95))}
    r["scelte_senza_rossi_dal_2018"] = sum(not z["rossi_dal_2018"] for z in s.values())
    r["scelte_senza_rossi_e_batte_spy"] = sum((not z["rossi_dal_2018"]) and z["batte_spy"] for z in s.values())
    salva("caso", r)
    print(json.dumps(r, indent=1))


def venti(D, da, togli=()):
    """La regola della 20 (come in posizioni.py) sul calendario che parte da `da`."""
    cal = D["cal"]
    n = len(cal)
    sotto = cal[cal >= da]
    feste = pd.bdate_range(sotto[0], sotto[-1]).difference(sotto).difference(pd.to_datetime(list(togli)))
    base, ultima = n - len(sotto), -1
    p = np.zeros(n)
    for v in sorted({int(sotto.searchsorted(h, side="right") - 1) for h in feste}):
        e, x = v - 5, v + 5
        if e < 0 or x > len(sotto) - 1 or e < ultima:
            continue
        p[base + e + 1:base + x + 1] = 1.0
        ultima = x
    w = np.zeros((n, 7))
    w[:, 0] = p
    return (w, w.copy())


NON_PREVISTE = ["2001-09-11", "2001-09-12", "2001-09-13", "2001-09-14", "2004-06-11", "2007-01-02", "2012-10-29", "2012-10-30"]


def passato(D):
    # parita': stessa funzione dal 2016 = posizioni.py
    nuova = venti(D, INIZIO)
    assert np.array_equal(nuova[0], D["H"]["20"][0]) and np.array_equal(nuova[1], D["H"]["20"][1]), "la 20 rifatta non coincide"
    L = periodo(D, L_INIZIO, L_FINE)
    r = {}
    for nome, togli in (("A", ()), ("A_senza_chiusure_non_previste", NON_PREVISTE)):
        L["H"] = dict(D["H"])
        L["H"]["20"] = venti(D, L_INIZIO, togli)
        x, info = conto(L, VERSIONI["A"], dettagli=True)
        c = L["cc"]
        if nome == "A":
            X = {"A": x, "SPY": L["spy"], **{k: sola(L, k) for k in QUATTRO}}
            anni = pd.DataFrame({n: K.per_anno(s) for n, s in X.items()})
            anni["contanti"] = pd.Series(K.per_anno(c))
            e = E.esame(x, contanti=c, sharpe_versioni=[K.shc(x, c), K.shc(x, c)], n_versioni=1)
            anni["A_oltre_interessi"] = pd.Series(e["per_anno_composto"])
            anni.to_csv(RIS / "per_anno_2000_2015.csv", index_label="anno")
            pd.DataFrame(X).to_csv(RIS / "serie_2000_2015.csv.gz", index_label="data")
            r["info"] = info
            r["SPY"] = mis(L["spy"], c)
            r["sole"] = {k: mis(X[k], c) for k in QUATTRO}
            r["t_robusto"] = e["in_vigore"]["t_robusto"]
            r["A_spese_doppie"] = mis(conto(L, VERSIONI["A"], doppie=True), c)
            r["A_ritardo"] = mis(conto(L, VERSIONI["A"], ritardo=True), c)
            r["battere_spy_prob"] = E.esame(x, confronto=L["spy"], contanti=c, sharpe_versioni=[K.shc(x, c)] * 2, n_versioni=1)["confronto_spy"]["probabilita_di_battere_lo_spy"]
            print((anni * 100).round(1).to_string())
        r[nome] = mis(x, c)
    salva("passato", r)
    print({k: r[k] for k in ("A", "SPY", "A_senza_chiusure_non_previste", "A_spese_doppie", "A_ritardo")})
    print(r["t_robusto"], r["battere_spy_prob"], {k: (round(v["annuo"], 3), round(v["discesa"], 3)) for k, v in r["sole"].items()})


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    cosa = sys.argv[1]
    if cosa == "parita":
        parita()
    elif cosa == "riassunto_caso":
        riassunto_caso()
    elif cosa in ("caso", "scorri"):
        {"caso": caso, "scorri": scorri}[cosa](carica(), int(sys.argv[2]), int(sys.argv[3]))
    else:
        {"versioni": versioni, "passato": passato}[cosa](carica())
