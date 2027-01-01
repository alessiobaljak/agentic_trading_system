"""Prova 346 (REGOLE_346.md con la Nota della sessione, AMBIGUITA_346.md). Solo fino al 31/12/2024.
PYTHONPATH=. python3 -B -m stock.insieme.calcolo_346 parita | versioni | caso"""
from __future__ import annotations
import json
import sys
from functools import lru_cache
from pathlib import Path
import numpy as np
import pandas as pd

from stock.insieme import calcolo_224 as C
from stock.insieme.lettura_224 import c1, c2, c3, episodio, esami, mis
from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente, pulita
from stock.ricerca.prova_176.conto_vero import conto as conto_vero

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_346"
K, AZIONE = 10_000.0, 0.0043
INIZIO = pd.Timestamp("2018-01-02")
PEZZI = ["conto224", "vix", "feste", "notte"]
TAVOLE = {"pulita": pulita, "prudente": prudente, "come_e": lambda z: z}


@lru_cache(maxsize=None)
def tavola(nome):
    Z = TAVOLE[nome](pd.read_parquet(TAV["sviluppo"]))
    return Z[pd.to_datetime(Z.g) <= vault.FINE_SVILUPPO]


@lru_cache(maxsize=None)
def notte(quota, com=1.0, extra=0.0, intere=True, quale="pulita", n=25):
    """Per notte (data della decisione): guadagno, comprato e venduto in frazioni del conto, commissione pagata."""
    Z = tavola(quale)
    fetta = K * quota / 2 / n
    z = Z[Z.P1 * 1.01 <= fetta] if intere else Z
    f = Q.posizioni(z, z.V2, n)
    q = np.floor(fetta / (f.P1 * 1.01)) if intere else fetta / f.ch.where(f.ch > 0, f.P1)
    v = q * f.ch.where(f.ch > 0, f.P1)
    r = f.lato * f.y.fillna(0) - Q.SEC - np.where(f.lato < 0, Q.PRESTITO / 360 * f.giorni, 0) - 2 * extra
    d = pd.DataFrame({"g": pd.to_datetime(f.g), "pl": (v * r - 2 * AZIONE * com * q) / K, "lungo": np.where(f.lato > 0, v, 0) / K,
                      "corto": np.where(f.lato < 0, v, 0) / K, "com": 2 * AZIONE * com * q / K})
    return d.groupby("g")[["pl", "lungo", "corto", "com"]].sum().sort_index()


# ---------------------------------------------------------------- pezzi e versioni
def dati():
    D = C.carica()
    wn, wd = C.unisci(D, C.q_A())
    m = C.moltiplicatore(D, wn, wd)
    D["P"] = {"conto224": (tetta(wn * m[:, None], C.TETTO), tetta(wd * m[:, None], C.TETTO)), "vix": D["H"]["VIX"],
              "feste": (2 * D["H"]["20"][0], 2 * D["H"]["20"][1])}
    return D


def dal_2018(D):
    D["i0"] = int(D["cal"].searchsorted(INIZIO))
    D["idx"] = D["cal"][D["i0"]:]
    D["spy"] = pd.Series((1 + D["rn"][:, 0]) * (1 + D["ri"][:, 0]) - 1, index=D["cal"]).iloc[D["i0"]:]
    D["cc"] = pd.Series(D["c"], index=D["cal"]).iloc[D["i0"]:]
    return D


def tetta(w, lim):
    g = np.abs(w).sum(1)
    return w * np.where(g > lim, lim / np.maximum(g, 1e-12), 1.0)[:, None]


def borsa(D, quote: dict, lim=None):
    """quote = {pezzo: quota}; somma fondo per fondo e tetto sulle posizioni unite. Rende (wn, wd) prima e dopo il tetto."""
    z = np.zeros_like(D["rn"])
    wn = sum((q * D["P"][k][0] for k, q in quote.items()), z)
    wd = sum((q * D["P"][k][1] for k, q in quote.items()), z)
    return (wn, wd) if lim is None else (tetta(wn, lim), tetta(wd, lim))


TERZI = {"conto224": 1 / 3, "vix": 1 / 3, "feste": 1 / 3}
QUARTI = {"conto224": 1 / 4, "vix": 1 / 4, "feste": 1 / 4}
# nome: (quote di borsa, tetto, quota della notte, notte a quote intere)
DEF = {"A": (TERZI, 0.9, 1.0, True), "B": ({"conto224": 1.0}, 0.9, 1.0, True), "C": (TERZI, 1.9, 0.0, True),
       "U vera": (QUARTI, None, 0.25, True), "U teorica": (QUARTI, None, 0.25, False),
       "conto224": ({"conto224": 1.0}, None, 0.0, True), "vix": ({"vix": 1.0}, None, 0.0, True), "feste": ({"feste": 1.0}, None, 0.0, True),
       "notte": ({}, None, 1.0, True)}


def motore(D, wn, wd, nt=None, doppie=False, dettagli=False):
    """Come calcolo_224.motore; nt = tabella per notte (pl, lungo, corto) o None."""
    T = len(D["cal"])
    k = 2.0 if doppie else 1.0
    z = np.zeros(T)
    if nt is None:
        pl, nl, nc = z, z, z
    else:
        pl, nl, nc = (nt[n].reindex(D["cal"]).shift(1).fillna(0.0).to_numpy(float) for n in ("pl", "lungo", "corto"))
    scarto, sec, finra = C.SCARTO * k, C.SEC * k, C.FINRA * k
    rn, ri, pz, c, gap = D["rn"], D["ri"], D["prezzo"], D["c"], D["gap"]
    i0 = D["i0"]
    E_ = 1.0
    V = np.zeros(7)
    x = np.zeros(T - i0)
    d = {n: np.zeros(T - i0) for n in ("spese", "debito", "prestito", "interessi", "lorda_n", "lorda_g", "scambio")}
    margine = 0

    def ordine(tw, t, i):
        nonlocal E_, V
        tg = tw * E_
        for j in np.flatnonzero(tg < 0):
            tg[j] = -np.floor(-tg[j] * K / pz[t, j]) * pz[t, j] / K
        tr = tg - V
        a = np.abs(tr)
        vend = np.maximum(-tr, 0.0)
        cs = float((a * scarto).sum() + vend.sum() * sec + (vend / pz[t] * finra).sum())
        d["spese"][i] += cs / E_
        d["scambio"][i] += float(a.sum()) / E_
        E_ -= cs
        V = tg

    ordine(wn[i0], i0, 0)
    iniz = 1.0
    for t in range(i0, T):
        i = t - i0
        base = iniz
        E0 = E_
        lungo = float(V[V > 0].sum()) + nl[t] * E0
        corto = float(-V[V < 0].sum())
        ng = V * rn[t]
        E_ += float(ng.sum()) + pl[t] * E0
        V = V + ng
        interesse = max(E0 - lungo, 0.0) * c[t]
        debito = max(lungo - E0, 0.0) * C.DEBITO / 360 * gap[t]
        prestito = corto * C.CORTO / 360 * gap[t]
        E_ += interesse - debito - prestito
        d["interessi"][i], d["debito"][i], d["prestito"][i] = interesse / E0, debito / E0, prestito / E0
        d["lorda_n"][i] = (float(np.abs(V).sum()) + (nl[t] + nc[t]) * E0) / max(E_, 1e-9)
        if E_ < 0.25 * (V[V > 0].sum() + nl[t] * E0) + 0.30 * (-V[V < 0].sum() + nc[t] * E0):
            margine += 1
        if E_ <= 0:
            raise RuntimeError("conto a zero")
        ordine(wd[t], t, i)
        d["lorda_g"][i] = float(np.abs(V).sum()) / E_
        g = V * ri[t]
        E_ += float(g.sum())
        V = V + g
        if t + 1 < T:
            ordine(wn[t + 1], t, i)
        x[i] = E_ / base - 1
        iniz = E_
    out = pd.Series(x, index=D["idx"])
    if not dettagli:
        return out
    info = {f"{n}_punti": float(v.mean() * 252 * 100) for n, v in d.items() if not n.startswith("lorda") and n != "scambio"}
    info |= {"scambi_volte_anno": float(d["scambio"].mean() * 252), "lorda_media_notte": float(d["lorda_n"].mean()), "lorda_max_notte": float(d["lorda_n"].max()),
             "lorda_media_giorno": float(d["lorda_g"].mean()), "lorda_max_giorno": float(d["lorda_g"].max()), "margine_non_basta": margine}
    return out, info


def serie(D, nome, ritardo=False, doppie=False, extra=0.0, ell=1.0, dettagli=False, senza=None, posizioni=None):
    quote, lim, qn, intere = DEF[nome]
    if senza:
        quote = {k: v for k, v in quote.items() if k != senza}
        qn = 0.0 if senza == "notte" else qn
    wn, wd = posizioni if posizioni is not None else borsa(D, quote, lim)
    wn, wd = wn * ell, wd * ell
    if ritardo:
        wn, wd = C._rit(wn), C._rit(wd)
    nt = None
    if qn:
        nt = notte(qn * ell, com=2.0 if doppie else 1.0, extra=extra + (1e-4 if doppie else 0.0), intere=intere)
    return motore(D, wn, wd, nt, doppie=doppie, dettagli=dettagli)


def lorda_max(D, nome):
    x, info = serie(D, nome, dettagli=True)
    return max(info["lorda_max_notte"], info["lorda_max_giorno"])


def stessa_discesa(D, k, dd, extra=0.0):
    hi = 2.0 / max(lorda_max(D, k), 1e-9)
    lo = 0.05
    f = lambda e: serie(D, k, ell=e, extra=extra)
    if C.discesa(f(hi)) >= dd:
        lo = hi
    else:
        for _ in range(16):
            me = (lo + hi) / 2
            lo, hi = (me, hi) if C.discesa(f(me)) >= dd else (lo, me)
    return lo, f(lo)


def anni_persi(x, c):
    return [a for a, v in sorted(E.per_anno(x - c.reindex(x.index).fillna(0.0))[0].items()) if not v > 0]


def mesi(x):
    g = (1 + x).groupby(x.index.strftime("%Y-%m"))
    r = (g.prod() - 1)[g.size() >= 10]
    return round(100 * float((r > 0).mean()), 1), float(r.min()), str(r.idxmin()), int(len(r))


def riga(x, c):
    su, peggio, quando, n = mesi(x)
    return mis(x, c) | {"mesi_su_cento": su, "mese_peggiore": peggio, "mese_peggiore_quando": quando, "mesi": n,
                        "anni_persi_oltre_interessi": anni_persi(x, c), "anni_persi_totali": [a for a, v in C.per_anno(x).items() if v < 0]}


# ---------------------------------------------------------------- lettura
def lettura(D, extra=0.0, con_controlli=True):
    spy, c = D["spy"], D["cc"]
    nomi = list(DEF)                                   # chi non ha la notte non cambia con `extra`
    X = {n: serie(D, n, extra=extra) for n in nomi}
    migliore = max(PEZZI, key=lambda k: C.annuo(X[k]))
    es = esami(X, spy, c, ["A", "B", "C"], 3)
    es_u = esami(X, spy, c, ["A", "B", "C", "U vera"], 4)["U vera"]
    r = {"migliore": migliore, "righe": {n: riga(X[n], c) for n in nomi} | {"SPY": riga(spy, c)}}
    for v in ("A", "B", "C"):
        x = X[v]
        ell, xl = stessa_discesa(D, migliore, C.discesa(x), extra)
        cond = {"1": c1(x, spy), "2": c2(x, X[migliore]), "3": bool(c3(x, X["U vera"], c) and c3(x, X["U teorica"], c)), "4": bool(C.annuo(x) > C.annuo(xl)),
                "5": bool(es[v]["p_a"] >= 0.80 and es[v]["p_b"] >= 0.80), "6": bool(es[v]["esame_passa"])}
        d = {"esame": es[v], "stessa_discesa": {"ell": ell, **mis(xl, c)}}
        if con_controlli:
            ctr = {}
            for nome, kw in (("ritardo", {"ritardo": True}), ("spese_doppie", {"doppie": True})):
                y, b = serie(D, v, extra=extra, **kw), serie(D, migliore, extra=extra, **kw)
                ctr[nome] = {"x": mis(y, c), "migliore": mis(b, c), "spy": mis(spy, c), "c1": c1(y, spy), "c2": c2(y, b), "anni_persi": anni_persi(y, c),
                             "confronti": {n: mis(serie(D, n, extra=extra, **kw), c) for n in PEZZI + ["U vera", "U teorica"]}}
            ep = episodio(x, X["U vera"])
            y, b, s = x.drop(ep), X[migliore].drop(ep), spy.drop(ep)
            ctr["senza_episodio"] = {"da": str(ep[0].date()), "a": str(ep[-1].date()), "x": mis(y, c), "migliore": mis(b, c), "spy": mis(s, c), "c1": c1(y, s),
                                     "c2": c2(y, b), "anni_persi": anni_persi(y, c), "confronti": {n: mis(X[n].drop(ep), c) for n in PEZZI + ["U vera", "U teorica"]}}
            cond["7"] = bool(all(z["c1"] and z["c2"] and not z["anni_persi"] for z in ctr.values()))
            d["controlli"] = ctr
        d["cond"] = cond
        r[v] = d
    r["U vera"] = {"esame": es_u, "cond": {"1": c1(X["U vera"], spy), "5": bool(es_u["p_a"] >= 0.80 and es_u["p_b"] >= 0.80), "6": bool(es_u["esame_passa"])}}
    return r, X


def sostituiti():
    Z = tavola("pulita")
    f = Q.posizioni(Z, Z.V2, 25)
    caro = f.P1 * 1.01 > 200.0
    per = caro.groupby(f.g).sum()
    g = Q.posizioni(Z[Z.P1 * 1.01 <= 200.0], Z[Z.P1 * 1.01 <= 200.0].V2, 25)
    return {"posizioni_senza_filtro": int(len(f)), "troppo_care": int(caro.sum()), "quota": float(caro.mean()), "quota_comprati": float(caro[f.lato > 0].mean()),
            "quota_venduti": float(caro[f.lato < 0].mean()), "per_notte": float(per.mean()), "notti_con_almeno_una": float((per > 0).mean()), "notti": int(len(per)),
            "posizioni_col_filtro_per_notte": float(len(g) / g.g.nunique())}


def versioni(D):
    spy, c = D["spy"], D["cc"]
    r, X = lettura(D)
    (RIS / "lettura.json").write_text(json.dumps(r, indent=1, default=float))
    pb, Xp = lettura(D, extra=1e-4, con_controlli=False)
    (RIS / "lettura_un_centesimo.json").write_text(json.dumps(pb, indent=1, default=float))
    pd.DataFrame(X | {"SPY": spy}).to_csv(RIS / "serie.csv.gz", index_label="data")
    pd.DataFrame({f"{n} +1pb": x for n, x in Xp.items() if DEF[n][2]}).to_csv(RIS / "serie_un_centesimo.csv.gz", index_label="data")
    anni = pd.DataFrame({n: C.per_anno(x) for n, x in (X | {"SPY": spy}).items()})
    anni["contanti"] = pd.Series(C.per_anno(c))
    anni.to_csv(RIS / "per_anno.csv", index_label="anno")
    info = {"versioni": {}}
    for n, (quote, lim, qn, intere) in DEF.items():
        _, i = serie(D, n, dettagli=True)
        wn, wd = borsa(D, quote)
        i0 = D["i0"]
        i["tetto_scatta_notte"] = float((np.abs(wn[i0:]).sum(1) > lim + 1e-9).mean()) if lim else 0.0
        i["tetto_scatta_giorno"] = float((np.abs(wd[i0:]).sum(1) > lim + 1e-9).mean()) if lim else 0.0
        if qn:
            nt = notte(qn, intere=intere)
            nt = nt[(nt.index >= INIZIO) & (nt.index < pd.Timestamp("2024-12-31"))]
            i |= {"notte_comprato": float(nt.lungo.mean()), "notte_venduto": float(nt.corto.mean()), "notte_commissione_punti": float(nt["com"].mean() * 252 * 100)}
        info["versioni"][n] = i

    def giri(wn, wd):
        s = np.empty((2 * len(wn), 7))
        s[0::2], s[1::2] = wn, wd
        return float(np.abs(np.diff(s[2 * D["i0"]:], axis=0)).sum() / (len(wn) - D["i0"]) * 252)

    uniti = giri(*borsa(D, TERZI))
    separati = sum(giri(*borsa(D, {k: q})) for k, q in TERZI.items())
    info["scambi_A_borsa"] = {"separati": separati, "uniti": uniti}
    info["sostituiti"] = sostituiti()
    info["senza"] = {}
    for k in PEZZI:
        x = serie(D, "A", senza=k)
        info["senza"][k] = riga(x, c) | {"c1": c1(x, spy)}
    (RIS / "info.json").write_text(json.dumps(info, indent=1, default=float))
    with open(QUI / "varianti_346.csv", "w") as out:
        out.write("versione,notte_in_piu,annuo,discesa,sharpe_oltre_contanti,mesi_su_cento,annuo_spy,discesa_spy,c1,c2,c3,c4,c5,c6,c7,p_a,p_b,t_robusto,anni_in_perdita,esame\n")
        for et, rr in (("no", r), ("0,01% per lato", pb)):
            for v in ("A", "B", "C"):
                d, m = rr[v], rr["righe"][v]
                out.write(f"{v},\"{et}\",{m['annuo']:.4f},{m['discesa']:.4f},{m['sharpe']:.3f},{m['mesi_su_cento']},{rr['righe']['SPY']['annuo']:.4f},{rr['righe']['SPY']['discesa']:.4f},"
                          + ",".join(("si" if d["cond"][str(i)] else "no") if str(i) in d["cond"] else "" for i in range(1, 8))
                          + f",{d['esame']['p_a']:.3f},{d['esame']['p_b']:.3f},{d['esame']['t']:.2f},{' '.join(map(str, d['esame']['anni_in_perdita']))},\"{d['esame']['esame']}\"\n")
    for et, rr in (("base", r), ("+1pb", pb)):
        t = pd.DataFrame(rr["righe"]).T[["annuo", "discesa", "sharpe", "mesi_su_cento", "mese_peggiore", "anni_persi_oltre_interessi", "anni_persi_totali"]]
        print(et, "migliore:", rr["migliore"])
        print(t.to_string())
        for v in ("A", "B", "C", "U vera"):
            d = rr[v]
            print(v, d["cond"], {k: (round(z, 3) if isinstance(z, float) else z) for k, z in d["esame"].items() if k in ("p_a", "p_b", "t")}, d.get("stessa_discesa"), d["esame"]["esame"])
    for v in ("A", "B", "C"):
        for n, z in r[v]["controlli"].items():
            print(v, n, "x", {k: round(q, 3) for k, q in z["x"].items()}, "migl", {k: round(q, 3) for k, q in z["migliore"].items()}, "spy", round(z["spy"]["annuo"], 3), round(z["spy"]["discesa"], 3), z["c1"], z["c2"], z["anni_persi"], z.get("da"), z.get("a"))
    print(json.dumps(info, default=float))
    print(anni.round(3).to_string())


def caso(D):
    c, i0 = D["cc"], D["i0"]
    T = len(D["cal"]) - i0
    g = np.random.default_rng(346)
    nostro = C.shc(serie(D, "A"), c)
    orig = {k: D["P"][k] for k in ("vix", "feste")}
    s, ann = [], []
    for _ in range(200):
        for k in ("vix", "feste"):
            n = int(g.integers(63, T - 63))
            nuovo = []
            for a in orig[k]:
                b = a.copy()
                b[i0:] = np.roll(a[i0:], n, axis=0)
                nuovo.append(b)
            D["P"][k] = tuple(nuovo)
        x = serie(D, "A")
        s.append(C.shc(x, c))
        ann.append(C.annuo(x))
    D["P"].update(orig)
    r = {"giri": 200, "sharpe_A": nostro, "percentile": float(np.mean([v < nostro for v in s])), "mediana": float(np.median(s)), "p95": float(np.percentile(s, 95)),
         "annuo_mediano": float(np.median(ann))}
    (RIS / "caso.json").write_text(json.dumps(r, indent=1))
    print(r)


# ---------------------------------------------------------------- parità
def parita(D):
    """D = dati() con il periodo della 224 (dal 2016)."""
    out = []
    salvate = pd.read_csv(C.RIS / "serie_sole.csv.gz", index_col=0, parse_dates=True)
    A = pd.read_csv(C.RIS / "serie.csv.gz", index_col=0, parse_dates=True)["A"]
    for nome, x, y in (("conto224", C.versione(D, "A"), A), ("vix", C.sola(D, "VIX"), salvate["VIX"]), ("feste_L1", C.sola(D, "20"), salvate["20"]),
                       ("motore_346_conto224", motore(D, *D["P"]["conto224"]), A), ("motore_346_vix", motore(D, *D["P"]["vix"]), salvate["VIX"])):
        out.append(riga_parita(nome, x, y))
    x, _ = conto_vero(tavola("prudente"), 1e4, 1, 25)
    s = pd.read_csv(Q.QUI.parent / "prova_176" / "risultati" / "serie_conto_finale.csv.gz", header=0, names=["periodo", "versione", "data", "r"])
    s = s[(s.periodo == "sviluppo") & (s.versione == "10 mila $, leva 1, +0 pb per lato")]
    y = pd.Series(s.r.to_numpy(float), index=pd.to_datetime(s.data))
    x.index = pd.to_datetime(x.index)
    out.append(riga_parita("notte_contro_conto_finale", x, vault.taglia(y)))
    out.append(riga_parita("notte_contro_serie_176", notte(1.0, extra=1e-4, intere=False, quale="come_e").pl, D["s176"]))
    t = pd.DataFrame(out)
    t["ok"] = (t.correlazione >= 0.998) & (t.scarto_punti.abs() <= 0.5)
    t.to_csv(RIS / "parita.csv", index=False)
    print(t.round(5).to_string(index=False))
    if not t.ok.all():
        raise SystemExit("parità non superata: mi fermo")


def riga_parita(nome, x, y):
    i = x.dropna().index.intersection(y.dropna().index)
    a, b = x.loc[i], y.loc[i]
    return {"pezzo": nome, "giorni": len(i), "correlazione": float(np.corrcoef(a, b)[0, 1]), "annuo_rifatto": C.annuo(a), "annuo_salvato": C.annuo(b),
            "scarto_punti": (C.annuo(a) - C.annuo(b)) * 100}


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    cosa = sys.argv[1]
    if cosa == "parita":
        parita(dati())
    else:
        {"versioni": versioni, "caso": caso}[cosa](dal_2018(dati()))
