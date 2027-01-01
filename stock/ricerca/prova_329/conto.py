"""Prova 329: il conto delle tre versioni, l'esame, il segnale rimescolato. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_329.conto    (scrive in prova_329/risultati e aggiunge righe a varianti.csv)"""
import csv, glob, json, math
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.vault import controlla_serie
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_329.scarica import CORTE

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_329"); R = QUI / "risultati"
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); C = D / "p329"
SEC, TAF, TAFMAX, ASTA, PARTE, CONTO, N = 20.60e-6, 0.000166, 8.30, 0.0043, 0.05, 10000.0, 20
SEME, GIRI = 329, 100
# nome: (prestito l'anno, scarto per lato, salta i difficili, interessi sui contanti, senza spese)
MODI = {"conto": (0.03, 0, False, False, False), "prestito zero": (0.0, 0, False, False, False), "prestito cinque volte": (0.15, 0, False, False, False),
        "senza i difficili": (0.03, 0, True, False, False), "scarto 0,02%": (0.03, 0.0002, False, False, False), "con interessi sui contanti": (0.03, 0, False, True, False),
        "senza spese": (0.0, 0, False, False, True)}


def carica():
    B = pd.read_parquet(C / "barre.parquet"); spy = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    spy = spy[(spy.index >= "2016-01-01") & (spy.index <= "2024-12-31")]; dopo = dict(zip(spy.index[:-1], spy.index[1:]))
    A = pd.concat([pd.read_parquet(f) for f in glob.glob(str(C / "aste" / "*.parquet"))]).drop_duplicates(["sim", "g"], keep="last").rename(columns={"sim": "simbolo", "g": "data"})
    M = pd.concat([pd.read_parquet(f) for f in glob.glob(str(C / "minuto" / "*.parquet"))]).drop_duplicates(["sim", "g"]).rename(columns={"sim": "simbolo", "g": "data"})
    return B, spy, dopo, A, M


def prezzi(B, A):
    """Per ogni barra: prezzi d'asta grezzi controllati sulla barra; dove mancano o distano oltre il 5% vale la barra."""
    x = B.merge(A, on=["simbolo", "data"], how="left"); o = x.o_a / x.k
    oa = (x.ap > 0) & ((x.ap / o - 1).abs() <= 0.05); ch = (x.ch > 0) & ((x.ch / x.c_r - 1).abs() <= 0.05)
    x["aperta"] = np.where(oa & ch, x.ap, o); x["chiusa_g"] = np.where(oa & ch, x.ch, x.c_r); x["chiusa"] = np.where(ch, x.ch, x.c_r)
    x["senza_ap"] = ~(oa & ch); x["senza_ch"] = ~ch
    return x.set_index(["col", "data"])[["aperta", "chiusa_g", "chiusa", "k", "senza_ap", "senza_ch"]]


def giornate_v1(P, dopo, u):
    u = u[u.data.isin(dopo)].copy(); u["esec"] = u.data.map(dopo)
    q = P.reindex(pd.MultiIndex.from_arrays([u.col, u.esec]))
    u["e"], u["x"], u["manca"] = q.aperta.to_numpy(), q.chiusa_g.to_numpy(), q.senza_ap.to_numpy()
    u["rif"] = u.c_r; u["prezzo"] = u.c_r; u["calo"] = (u.c_a / u.ca_prima - 1) <= -0.10 + 1e-9; u["giorni"] = 1.0
    return u


def giornate_v2(P, dopo, u, M):
    u = u[u.data.isin(dopo)].merge(M, on=["simbolo", "data"], how="left")
    senza = u.p.isna(); storto = (u.p / u.c_r - 1).abs() > 0.20
    CONTI["v2 candidati senza scambio nel minuto"] = int(senza.sum()); CONTI["v2 candidati scartati: prezzo del minuto lontano oltre 20%"] = int(storto.sum())
    u = u[~senza & ~storto & u.p.between(5, 250)]
    u = u.sort_values(["data", "med_prima"], ascending=[True, False], kind="stable"); u = u[u.groupby("data").cumcount() < 500].copy()
    u["med"] = u.med_prima; u["esec"] = u.data.map(dopo)
    a = P.reindex(pd.MultiIndex.from_arrays([u.col, u.data])); b = P.reindex(pd.MultiIndex.from_arrays([u.col, u.esec]))
    u["e"] = a.chiusa.to_numpy(); u["x"] = u.e * (b.chiusa.to_numpy() * b.k.to_numpy()) / (u.e * a.k.to_numpy())
    u["manca"] = a.senza_ch.to_numpy() | b.senza_ch.fillna(True).to_numpy().astype(bool)
    u["rif"] = u.p; u["prezzo"] = u.p; u["calo"] = (u.p * u.k / u.ca_prima - 1) <= -0.10 + 1e-9; u["giorni"] = (u.esec - u.data).dt.days.astype(float)
    return u


def etichette(u, largo=10, tetto=None):
    c = (np.round(u.prezzo * 100).astype("int64")) % 100
    ok = np.ones(len(u), bool) if tetto is None else (u.prezzo <= tetto).to_numpy()
    sopra = c.between(1, largo).to_numpy() & ok; sotto = c.between(100 - largo, 99).to_numpy() & ok
    return sopra, sotto, np.where(sopra, c, 100 - c)


def scelte(u, sopra, sotto, dist):
    out = []
    for m in (sopra, sotto):
        x = u[m].assign(_d=dist[m]).sort_values(["data", "_d", "med"], ascending=[True, True, False], kind="stable")
        out.append(x[x.groupby("data").cumcount() < N])
    return out


def giorno(eq, lunghi, corti, giorni, modo, notte, tasso):
    prest, scarto, salta, interessi, gratis = modo
    spese = 0.0; lordo = [0.0, 0.0]; valore = [0.0, 0.0]; aperte = [0, 0]; salti = {"calo": 0, "senza prezzo": 0, "quota": 0, "difficile": 0}
    for lato, p in enumerate((lunghi, corti)):
        if p is None: continue
        rif, e, x, calo, dif = p
        m = np.isfinite(e) & np.isfinite(x)
        salti["senza prezzo"] += int((~m).sum())
        if lato == 1:
            salti["calo"] += int((calo & m).sum()); m = m & ~calo
            if salta: salti["difficile"] += int((dif & m).sum()); m = m & ~dif
        n = np.floor(PARTE * eq / rif[m]); e, x = e[m], x[m]
        salti["quota"] += int((n == 0).sum()); k = n > 0; n, e, x = n[k], e[k], x[k]
        aperte[lato] = len(n); valore[lato] = float(n @ e); lordo[lato] = float(n @ (x - e)) * (1 if lato == 0 else -1)
        if not gratis:
            vendita = n * (x if lato == 0 else e)
            spese += SEC * vendita.sum() + np.minimum(TAF * n, TAFMAX).sum() + 2 * ASTA * n.sum() + scarto * float(n @ (e + x))
            if lato == 1: spese += valore[1] * prest * (giorni / 360 if notte else 1 / 252)
    extra = eq * tasso if interessi else 0.0
    return (sum(lordo) - spese + extra) / eq, spese, lordo[0] / eq, lordo[1] / eq, valore[0] / eq, valore[1] / eq, aperte, salti


def corri(G, date, modo, notte, tasso):
    L, S = G; eq = CONTO; righe = []; tot = {"calo": 0, "senza prezzo": 0, "quota": 0, "difficile": 0}
    for g, esec, n_g in date:
        r, spese, gl, gc, vl, vc, ap, salti = giorno(eq, L.get(g), S.get(g), n_g, modo, notte, tasso.get(esec, 0.0))
        eq *= 1 + r; assert eq > 0
        righe.append((esec, r, spese, gl, gc, vl, vc, ap[0], ap[1]))
        for k in tot: tot[k] += salti[k]
    d = pd.DataFrame(righe, columns=["data", "r", "spese", "lordo_comprati", "lordo_venduti", "comprato", "venduto", "n_comprati", "n_venduti"]).set_index("data")
    return d, tot, eq


def riassunto(r):
    e = np.r_[1.0, np.cumprod(1 + r.to_numpy(float))]
    return {"annuo": float(e[-1] ** (252 / len(r)) - 1), "discesa": float((e / np.maximum.accumulate(e) - 1).min()), "sharpe": E.sharpe(r), "finale": float(CONTO * e[-1])}


def composto_oltre(r, c):
    return {int(a): float((1 + s).prod() - (1 + c[s.index]).prod()) for a, s in r.groupby(r.index.year)}


def rimescola(u, sopra, sotto, date, rng):
    base = {g: (y.rif.to_numpy(float), y.e.to_numpy(float), y.x.to_numpy(float), y.calo.to_numpy(bool)) for g, y in u.assign(_i=0).groupby("data")}
    k = pd.DataFrame({"data": u.data, "a": sopra, "b": sotto}).groupby("data").sum().clip(upper=N)
    num = {g: (int(a), int(b)) for g, a, b in zip(k.index, k.a, k.b)}
    out = []
    for _ in range(GIRI):
        eq, rr = CONTO, []
        for g, esec, n_g in date:
            v = base[g]; a, b = num[g]; idx = rng.choice(len(v[0]), a + b, replace=False)
            P = [tuple(z[i] for z in v) + (np.zeros(len(i), bool),) for i in (idx[:a], idx[a:])]
            r = giorno(eq, P[0], P[1], n_g, MODI["conto"], False, 0.0)[0]; eq *= 1 + r; rr.append(r)
        out.append(riassunto(pd.Series(rr)))
    return out


def registra(versione, stato, testo):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["ora_utc", "versione", "stato", "dettaglio"])
        w.writerow([pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), versione, stato, testo])


CONTI = {}


def main():
    R.mkdir(exist_ok=True)
    for v, t in (("V1", "fissata: centesimi 01-10 e 90-99, apertura t+1 - chiusura t+1"), ("V2", "segnale 15:45 di t, chiusura t - chiusura t+1"), ("V3", "01-05 e 95-99, prezzo fino a 100, apertura - chiusura t+1")):
        registra(v, "avviata", t)
    B, spy, dopo, A, M = carica(); P = prezzi(B, A)
    u1 = pd.read_parquet(C / "u1.parquet"); u2 = pd.read_parquet(C / "u2.parquet")
    V1 = giornate_v1(P, dopo, u1); V2 = giornate_v2(P, dopo, u2, M)
    t = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    facili = set(t.simbolo[t.facile_prestito.astype(str).str.lower().isin(["true", "1", "si", "sì"])]); assert len(facili) > 1000
    tutti = set(pd.concat([V1.simbolo, V2.simbolo])); difficili = tutti - facili
    CONTI["titoli non facili da prestare oggi o assenti dall'elenco"] = f"{len(difficili)} su {len(tutti)}"
    serie, info, RIS = {}, {}, {}
    for nome, u, largo, tetto, notte in (("V1", V1, 10, None, False), ("V2", V2, 10, None, True), ("V3", V1, 5, 100, False)):
        sopra, sotto, dist = etichette(u, largo, tetto); L, S = scelte(u, sopra, sotto, dist)
        date = [(g, dopo[g], float((dopo[g] - g).days)) for g in sorted(u.data.unique())]
        L_, S_ = [x.assign(dif=x.simbolo.isin(difficili)) for x in (L, S)]
        G = [{g: (y.rif.to_numpy(float), y.e.to_numpy(float), y.x.to_numpy(float), y.calo.to_numpy(bool), y.dif.to_numpy(bool)) for g, y in x.groupby("data")} for x in (L_, S_)]
        c = contanti_giornalieri(pd.DatetimeIndex([e for _, e, _ in date])); tasso = c.to_dict()
        varie = {}
        for m, modo in MODI.items():
            d, salti, fine = corri(G, date, modo, notte, tasso); varie[m] = (d, salti)
        d, salti = varie["conto"]; controlla_serie(d, prova=329); d.to_csv(R / f"{nome}_giorni.csv.gz")
        serie[nome] = varie
        info[nome] = {"giorni": len(d), "operazioni": int(d.n_comprati.sum() + d.n_venduti.sum()), "comprate": int(d.n_comprati.sum()), "vendute": int(d.n_venduti.sum()), "salti": salti,
                      "comprato_medio": float(d.comprato.mean()), "venduto_medio": float(d.venduto.mean()), "venduto_max": float(d.venduto.max()), "comprato_max": float(d.comprato.max()),
                      "spese_dollari": float(d.spese.sum()), "spese_annue": float((d.spese / (CONTO * (1 + d.r).cumprod().shift(1).fillna(1))).mean() * 252),
                      "lordo_comprati_punti_base": float(d.lordo_comprati.mean() * 1e4), "lordo_venduti_punti_base": float(d.lordo_venduti.mean() * 1e4),
                      "senza_asta_tra_le_scelte": int(L.manca.sum() + S.manca.sum()), "scelte": len(L) + len(S), "giorni_meno_di_20": int(((pd.Series(sopra).groupby(u.data.to_numpy()).sum() < N) | (pd.Series(sotto).groupby(u.data.to_numpy()).sum() < N)).sum())}
        if nome == "V1": V1_et = (u, sopra, sotto, date)
    idx = serie["V1"]["conto"][0].index
    X = {v: serie[v]["conto"][0].r for v in serie}
    SP = {v: spy.pct_change().reindex(x.index) for v, x in X.items()}; CO = {v: contanti_giornalieri(x.index) for v, x in X.items()}
    assert all(s.notna().all() for s in SP.values())
    info_giorni = {v: [str(x.index[0].date()), str(x.index[-1].date()), len(x)] for v, x in X.items()}
    sh = [E.sharpe(x - CO[v]) for v, x in X.items()]; sh_d = [E.sharpe(x - SP[v]) for v, x in X.items()]
    for v, x in X.items():
        s, c = SP[v], CO[v]; SPY = riassunto(s); SPY["per_anno"] = {int(a): float((1 + y).prod() - 1) for a, y in s.groupby(s.index.year)}
        e = E.esame(x, confronto=s, contanti=c, sharpe_versioni=sh, n_versioni=3); j = giudizio(e)
        dif = E.esame(x - s, sharpe_versioni=sh_d, n_versioni=3)
        iv = e["in_vigore"]; n = min(iv["giorni_efficaci"], len(x)); m = e["misure"]
        capp = {"giorni": n, "t": m["sharpe"] * math.sqrt(n / 252),
                "prob_con_sconto": e["esame"]["sconto"]["probabilita"],
                "prob_battere_spy": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], e["confronto_spy"]["misure"]["sharpe"])}
        RIS[v] = {**riassunto(x), **info[v], "spy": SPY, "periodo": info_giorni[v], "sharpe_oltre_contanti": m["sharpe"], "sharpe_spy_oltre_contanti": e["confronto_spy"]["misure"]["sharpe"],
                  "t_robusto": iv["t_robusto"], "giorni_efficaci": iv["giorni_efficaci"], "prob_esame": e["esame"]["sconto"]["probabilita"],
                  "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"], "prob_differenza": dif["esame"]["sconto"]["probabilita"], "capp": capp,
                  "anni_somma_oltre": e["per_anno"], "anni_composti_oltre": composto_oltre(x, c),
                  "anni": {int(a): float((1 + y).prod() - 1) for a, y in x.groupby(x.index.year)}, "giudizio": j["scritta"], "anni_in_perdita": j["anni_in_perdita"],
                  "altri": {k: {**riassunto(d.r), "anni_in_perdita": [a for a, z in E.per_anno(d.r - c)[0].items() if not z > 0], "salti": sl,
                                "prob_battere_spy": E.esame(d.r, confronto=s, contanti=c, sharpe_versioni=sh, n_versioni=3)["confronto_spy"]["probabilita_di_battere_lo_spy"]} for k, (d, sl) in serie[v].items() if k != "conto"}}
        r = RIS[v]
        registra(v, "calcolata", f"annuo {r['annuo']:.4f}; discesa {r['discesa']:.4f}; sharpe {r['sharpe']:.3f}; operazioni {r['operazioni']}; spese {r['spese_dollari']:.0f} $; SPY {SPY['annuo']:.4f} {SPY['discesa']:.4f}; {r['giudizio']}")
    SPY = RIS["V1"]["spy"]
    giri = rimescola(*V1_et, np.random.default_rng(SEME))
    passa = sum(g["annuo"] > SPY["annuo"] and g["discesa"] >= SPY["discesa"] for g in giri)
    mesc = {"giri": GIRI, "passano": int(passa), "annuo_mediano": float(np.median([g["annuo"] for g in giri])), "annuo_min": min(g["annuo"] for g in giri), "annuo_max": max(g["annuo"] for g in giri),
            "v1_supera_giri": int(sum(RIS["V1"]["annuo"] > g["annuo"] for g in giri))}
    registra("V1 rimescolata", "calcolata", f"{GIRI} giri, seme {SEME}: passano {passa}")
    (R / "risultati.json").write_text(json.dumps({"spy": SPY, "versioni": RIS, "rimescolato": mesc, "conti": CONTI, "periodo": [str(idx[0].date()), str(idx[-1].date()), len(idx)]}, indent=1, ensure_ascii=False, default=float))
    for v, r in RIS.items():
        print(v, f"annuo {r['annuo']:.2%} disc {r['discesa']:.1%} sh {r['sharpe']:.2f} t {r['t_robusto']:.2f} pspy {r['prob_battere_spy']:.2f} pdif {r['prob_differenza']:.2f} pes {r['prob_esame']:.2f} anni- {r['anni_in_perdita']}")
    print("SPY", f"{SPY['annuo']:.2%} {SPY['discesa']:.1%}", "rimescolato", mesc["passano"], "annuo mediano", f"{mesc['annuo_mediano']:.2%}")


if __name__ == "__main__":
    main()
