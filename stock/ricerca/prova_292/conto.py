"""Passo 6: il conto da 10.000 $, le tre versioni, l'esame, il segnale rimescolato (seme 292). Scrive varianti.csv (solo aggiunte), risultati.json e le serie."""
import contextlib, csv, datetime as dt, io, json, math, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_292.sec import D

QUI = Path(__file__).parent; DATI = D.parent
SCARTO, AZ, SEC, FINRA, FINRA_MAX, IWM_SC, PRESTITO, DEBITO = 0.002, 0.0043, 20.60e-6, 0.000166, 8.30, 0.0002, 0.03, 0.0675
VERSIONI = {"V1": dict(quota=0.15, tetto=0.75, iwm=True, alla_chiusura=False), "V2": dict(quota=0.15, tetto=0.75, iwm=True, alla_chiusura=True),
            "V3": dict(quota=0.20, tetto=1.00, iwm=False, alla_chiusura=False)}
CONTA = {}


def carica():
    spy = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    cal = spy[(spy.index >= "2016-01-04") & (spy.index <= "2024-12-31")].index
    rs = spy.pct_change().reindex(cal)
    iwm = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz"); iwm.index = pd.to_datetime(iwm["ora"].astype(str).str[:10])
    g = pd.read_parquet(D / "iwm_grezze.parquet"); g.index = pd.to_datetime(g.g)
    a = pd.read_parquet(D / "aste_iwm.parquet"); a.index = pd.to_datetime(a.g)
    I = pd.DataFrame(dict(o=iwm.Open, c=iwm.Close, or_=g.o, cr=g.c, asta=a.ch)).reindex(cal)
    assert I[["o", "c", "or_", "cr"]].notna().all().all(), "buchi in IWM"
    k = I.asta * I.c / I.cr
    I["uscita"] = k.where((I.asta / I.cr - 1).abs() < 0.01, I.c); CONTA["IWM giorni senza asta buona"] = int((~((I.asta / I.cr - 1).abs() < 0.01)).sum())
    return cal, rs, I


def eventi(cal):
    e = pd.read_parquet(D / "eventi_tutti.parquet"); e = e[e.motivo == ""].reset_index(drop=True)
    p = S.barre(["col", "data", "o_a", "c_a", "c_r", "dollari"]); p = p[(p.dollari > 0) & p.col.isin(set(e.col))]
    A = pd.read_parquet(D / "aste.parquet"); A = A[A.g != ""].copy(); A["g"] = pd.to_datetime(A.g); A = A.drop_duplicates(["col", "g"]).set_index(["col", "g"]).ch
    rett = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    barre = {k: x.set_index("data").sort_index() for k, x in p.groupby("col")}
    L = []; uso = dict(senza_asta=0, asta_lontana=0, uscita_dopo=0, ultima=0, senza_giorno2=0)
    for r in e.itertuples():
        b = barre[r.col][["o_a", "c_a", "c_r"]].astype(float)
        o_r = b.o_a * b.c_r / b.c_a                                          # apertura non corretta, prima delle rettifiche
        if r.simbolo in rett:
            with contextlib.redirect_stdout(io.StringIO()):
                C, O = correggi(b[["c_a"]].set_axis([r.simbolo], axis=1), b[["o_a"]].set_axis([r.simbolo], axis=1))
            b = b.assign(c_a=C[r.simbolo], o_a=O[r.simbolo])
        i0 = cal.get_indexer([r.d0])[0]; assert i0 >= 0
        g2, g5 = cal[i0 + 1], cal[i0 + 4]
        ev = dict(col=r.col, simbolo=r.simbolo, anno=r.d0.year, grande=bool(r.cap >= 1e9), cap=r.cap, i2=i0 + 1)
        if g2 not in b.index: uso["senza_giorno2"] += 1; L.append(dict(ev, apre=False)); continue
        dopo = b.index[b.index >= g5]
        if len(dopo): gx = dopo[0]; uso["uscita_dopo"] += int(gx != g5)
        else: gx = b.index[-1]; uso["ultima"] += 1
        ix = cal.get_indexer([gx])[0]; ix = max(ix, i0 + 4) if not len(dopo) else ix

        def chiusura(g):
            a = A.get((r.col, g), np.nan)
            if not a > 0: uso["senza_asta"] += 1; return b.c_a[g]
            if abs(a / b.c_r[g] - 1) > 0.05: uso["asta_lontana"] += 1; return b.c_a[g]
            return a * b.c_a[g] / b.c_r[g]
        m = b.c_a.reindex(cal[i0 + 1:ix + 1]).ffill()
        L.append(dict(ev, apre=True, ix=ix, ap=b.o_a[g2], ap_r=o_r[g2], ch2=chiusura(g2), ch2_r=b.c_r[g2], uscita=chiusura(gx), segni={i0 + 1 + k: v for k, v in enumerate(m.values)}))
    CONTA.update(uso)
    return L


def conto(L, v, cal, I, c):
    cassa, eq, lungo, corto = 10000.0, 10000.0, 0.0, 0.0
    entrate, uscite = {}, {}
    for e in L:
        if e["apre"]: entrate.setdefault(e["i2"], []).append(e)
    aperte, S_ = [], dict(operazioni=0, senza_quote=0, iwm_zero=0, spese=0.0, interessi=0.0, prestito=0.0, debito=0.0, forzate=0, massimo=0, lunghi_max=0.0)
    serie = np.empty(len(cal)); Io, Ic, Ior, Icr, Iu = (I[k].to_numpy() for k in ("o", "c", "or_", "cr", "uscita")); tassi = c.to_numpy(); prima = cal[0]
    for t, g in enumerate(cal):
        giorni = (g - prima).days; prima = g
        inte = tassi[t] * max(0.0, eq - lungo); deb = DEBITO / 360 * giorni * max(0.0, lungo - eq); pre = PRESTITO / 360 * giorni * corto
        cassa += inte - deb - pre; S_["interessi"] += inte; S_["debito"] += deb; S_["prestito"] += pre; S_["spese"] += deb + pre
        nuovi = entrate.get(t, [])
        if nuovi:
            quota = min(v["quota"], max(0.0, v["tetto"] - lungo / eq) / len(nuovi))
            for e in nuovi:
                pr = e["ch2_r"] if v["alla_chiusura"] else e["ap_r"]; n = int(quota * eq // pr)
                if n < 1: S_["senza_quote"] += 1; continue
                v0 = n * pr; costo = AZ * n + (0 if v["alla_chiusura"] else SCARTO * v0); cassa -= v0 + costo; S_["spese"] += costo; S_["operazioni"] += 1
                pos = dict(e=e, n=n, v0=v0, p0=e["ch2"] if v["alla_chiusura"] else e["ap"], m=0, w0=0.0, q0=1.0)
                if v["iwm"]:
                    praw = Icr[t] if v["alla_chiusura"] else Ior[t]; m = int(v0 // praw)
                    if m < 1: S_["iwm_zero"] += 1
                    else:
                        w0 = m * praw; costo = SEC * w0 + min(FINRA * m, FINRA_MAX) + AZ * m + (0 if v["alla_chiusura"] else IWM_SC * w0)
                        cassa += w0 - costo; S_["spese"] += costo
                        pos.update(m=m, w0=w0, q0=Iu[t] if v["alla_chiusura"] else Io[t])
                aperte.append(pos)
        S_["massimo"] = max(S_["massimo"], len(aperte))

        def chiudi(p, px, pi):
            nonlocal cassa
            val = p["v0"] * px / p["p0"]; costo = SEC * val + min(FINRA * p["n"], FINRA_MAX) + AZ * p["n"]
            cassa += val - costo - p["w0"] * pi / p["q0"] - AZ * p["m"]; S_["spese"] += costo + AZ * p["m"]
        restano = []
        for p in aperte:
            if p["e"]["ix"] <= t: chiudi(p, p["e"]["uscita"], Iu[t])
            else: restano.append(p)
        aperte = restano
        lungo = sum(p["v0"] * p["e"]["segni"][t] / p["p0"] for p in aperte); corto = sum(p["w0"] * Ic[t] / p["q0"] for p in aperte); eq = cassa + lungo - corto
        if aperte and eq < 0.25 * lungo + 0.30 * corto:
            S_["forzate"] += 1
            for p in aperte: chiudi(p, p["e"]["segni"][t], Ic[t])
            aperte = []; lungo = corto = 0.0; eq = cassa
        assert eq > 0
        S_["lunghi_max"] = max(S_["lunghi_max"], lungo / eq); serie[t] = eq
    x = pd.Series(serie, index=cal); x = x / x.shift(1).fillna(10000.0) - 1
    return x, S_


def breve(x):
    eq = np.cumprod(1 + x.to_numpy()); picco = np.maximum.accumulate(np.maximum(eq, 1.0))
    return dict(totale=float(eq[-1] - 1), annuo=float(eq[-1] ** (252 / len(x)) - 1), discesa=float((eq / picco - 1).min()))


def passa1(a, s):
    return a["totale"] > s["totale"] and a["discesa"] >= s["discesa"]


def per_evento(L, v, cal, I):
    R = []
    for e in L:
        if not e["apre"]: continue
        t, ix = e["i2"], e["ix"]; p0 = e["ch2"] if v["alla_chiusura"] else e["ap"]; pr = e["ch2_r"] if v["alla_chiusura"] else e["ap_r"]
        n = e["uscita"] / p0 - 1 - (0 if v["alla_chiusura"] else SCARTO) - SEC - 2 * AZ / pr
        if v["iwm"]:
            q0 = I.uscita.iloc[t] if v["alla_chiusura"] else I.o.iloc[t]
            n -= I.uscita.iloc[ix] / q0 - 1 + SEC + (0 if v["alla_chiusura"] else IWM_SC) + PRESTITO / 360 * (cal[ix] - cal[t]).days + 2 * AZ / I.cr.iloc[t]
        R.append((e["anno"], e["grande"], n))
    return pd.DataFrame(R, columns=["anno", "grande", "netto"])


def scrivi(riga):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "versione", "stato", "operazioni", "totale", "annuo", "discesa", "sharpe_oltre_contanti", "spese_dollari", "nota"])
        w.writerow([dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")] + riga)


def main():
    warnings.simplefilter("ignore")
    cal, rs, I = carica(); c = contanti_giornalieri(cal); L = eventi(cal); G = [e for e in L if e["grande"]]
    spy = breve(rs); X, St = {}, {}
    for nome, v in VERSIONI.items():
        try:
            X[nome], St[nome] = conto(G, v, cal, I, c)
        except Exception as ex:
            scrivi([nome, "errore", "", "", "", "", "", "", repr(ex)]); raise
        b = breve(X[nome]); scrivi([nome, "eseguita", St[nome]["operazioni"], round(b["totale"], 4), round(b["annuo"], 4), round(b["discesa"], 4), round(E.sharpe(X[nome] - c), 3), round(St[nome]["spese"], 1), ""])
    X["SPY"] = rs; pd.DataFrame(X).to_csv(QUI / "serie_giornaliere.csv.gz")
    sh = [E.sharpe(X[n] - c) for n in VERSIONI]; shd = [E.sharpe(X[n] - rs) for n in VERSIONI]
    out = dict(spy=dict(spy, sharpe=E.sharpe(rs - c)), conteggi=CONTA, versioni={})
    for n, v in VERSIONI.items():
        x = X[n]; r = E.esame(x, confronto=rs, contanti=c, sharpe_versioni=sh, n_versioni=3); d = E.esame(x - rs, sharpe_versioni=shd, n_versioni=3); gi = giudizio(r)
        iv = r["in_vigore"]; m = r["misure"]; nn = min(iv["giorni_efficaci"], len(x)); shs = r["confronto_spy"]["misure"]["sharpe"]
        anni = {}
        for a, y in x.groupby(x.index.year):
            tot, con, sp = float((1 + y).prod() - 1), float((1 + c[y.index]).prod() - 1), float((1 + rs[y.index]).prod() - 1)
            anni[int(a)] = dict(strategia=tot, contanti=con, spy=sp, somma_oltre=r["per_anno"][int(a)])
        ev = per_evento(L, v, cal, I)
        out["versioni"][n] = dict(breve(x), sharpe=m["sharpe"], stat=St[n], esame=gi["scritta"], motivi=gi["motivi"], passa1=passa1(breve(x), spy),
            prob_sharpe_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_diff=d["esame"]["sconto"]["probabilita"], t=iv["t_robusto"], prob=r["esame"]["sconto"]["probabilita"],
            giorni_efficaci=iv["giorni_efficaci"], giorni=len(x), t_cap=m["sharpe"] * math.sqrt(nn / 252), prob_cap=r["esame"]["sconto"]["probabilita"],
            prob_sharpe_spy_cap=E.prob_non_fortuna(m["sharpe"], nn, m["asimmetria"], m["curtosi"], soglia_annua=shs), anni=anni,
            anni_perdita_composto=[a for a, y in anni.items() if y["strategia"] - y["contanti"] <= 0],
            evento={str(k): [float(y.netto.mean()), float(y.netto.median()), int(len(y))] for k, y in ev.groupby("grande")},
            evento_anno={int(a): float(y.netto.mean()) for a, y in ev[ev.grande].groupby("anno")})
    rng = np.random.default_rng(292); n_anno = pd.Series([e["anno"] for e in G]).value_counts().sort_index(); pool = {a: [e for e in L if e["anno"] == a] for a in n_anno.index}
    giri = []
    for k in range(100):
        sc = [pool[a][i] for a, nb in n_anno.items() for i in rng.choice(len(pool[a]), size=nb, replace=False)]
        b = breve(conto(sc, VERSIONI["V1"], cal, I, c)[0]); giri.append(dict(b, passa=passa1(b, spy)))
    out["rimescolato"] = dict(passano=int(sum(g["passa"] for g in giri)), totale_mediano=float(np.median([g["totale"] for g in giri])),
                              totale_sotto_v1=float(np.mean([g["totale"] < out["versioni"]["V1"]["totale"] for g in giri])), mucchio={int(a): len(p) for a, p in pool.items()})
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    print("conteggi", CONTA); print("SPY", {k: round(v, 3) for k, v in out["spy"].items()})
    for n, o in out["versioni"].items():
        print(n, "op", o["stat"]["operazioni"], "tot %.3f annuo %.4f dd %.3f sh %.2f spese %.0f" % (o["totale"], o["annuo"], o["discesa"], o["sharpe"], o["stat"]["spese"]))
        print("   c1", o["passa1"], "pSh %.3f pDiff %.3f t %.2f (%.2f) p %.3f" % (o["prob_sharpe_spy"], o["prob_diff"], o["t"], o["t_cap"], o["prob"]), o["esame"])
    print("rimescolato", out["rimescolato"]["passano"], "mediana", round(out["rimescolato"]["totale_mediano"], 3))


if __name__ == "__main__":
    main()
