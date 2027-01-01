"""Prova 321: conteggi e rendimenti. Uso: python3 -m stock.ricerca.prova_321.conto conta | rendi
`conta` prepara i titoli di ogni giorno e li conta per anno (nessun rendimento). `rendi` calcola le tre versioni, le informazioni accanto, il rimescolato e l'esame; registra in varianti.csv."""
import csv, json, sys, warnings, datetime as dt
import numpy as np, pandas as pd
from stock.ricerca.prova_321.comune import *
from stock.ricerca.prova_321.segnali import stato_elenco, gruppi, scelti

warnings.filterwarnings("ignore")
SEME = 321
GIORNI_FILE = D / "tmp" / "giorni.parquet"
SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043


def unisci(prefisso):
    return pd.concat([pd.read_parquet(f) for f in sorted(D.glob(prefisso + "_2*.parquet"))], ignore_index=True)


def prepara():
    """Una riga per versione, giorno e titolo scelto: gruppo, prezzo di entrata, di dimensionamento e di uscita, salta, dividendo."""
    S = sedute(); num = {g: i for i, g in enumerate(S)}
    op = pd.read_parquet(D / "societarie.parquet")
    div = op[op.tipo == "cash_dividends"].groupby(["sym", "giorno"]).rate.sum().to_dict()
    fatt = {(x.sym, x.giorno): (x.new_rate / x.old_rate if x.new_rate and x.old_rate else 1 + (x.rate or 0)) for x in op[op.tipo.isin(["forward_splits", "reverse_splits", "unit_splits", "stock_dividends"])].itertuples()}
    spin = set(zip(op.sym[op.tipo == "spin_offs"], op.giorno[op.tipo == "spin_offs"]))
    nomi = {}
    for g in S:
        e = leggi_elenco(g)
        if e is not None:
            nomi.update(dict(zip(e.sym, e.nome)))
    al = nomi_alpaca()
    fuori = {s for s, n in nomi.items() if motivo_fuori(s, n) or (motivo_fuori(s, str(al.get(s, n))) == "fondo")} - ordinarie_a_mano()
    a = unisci("aste"); a = a[(a.cond == "6") & a.x.isin(["T", "Q", "P", "N", "A"]) & (a.p > 0)].sort_values("s")
    asta = a.drop_duplicates(["g", "sym"], keep="last").set_index(["g", "sym"]).p.to_dict()
    rip = D / "ripiego.parquet"
    ripiego = pd.read_parquet(rip).set_index(["g", "sym"]).c.to_dict() if rip.exists() else {}
    R, mancanti = [], set()
    for mese in sorted(f.stem[-6:] for f in D.glob("min_*.parquet")):
        c = pd.read_parquet(D / f"cand_{mese}.parquet"); b = pd.read_parquet(D / f"min_{mese}.parquet")
        cg = dict(tuple(c.groupby("g")))
        for g, y in b.groupby("g"):
            if g not in cg:
                continue
            i = num[g]; nuovi, vecchi = stato_elenco(g, S[i - 1] if i else None)
            x = cg[g][~cg[g].sym.isin(fuori)]
            barre = {s: z.set_index("m") for s, z in y.groupby("sym")}
            for v in "AB":
                Gtutti = gruppi(v, g, x, y, nuovi, vecchi); G = scelti(Gtutti)
                if G.empty:
                    continue
                if v == "B" and i + 1 >= len(S):
                    continue
                esce = g if v == "A" else S[i + 1]
                for r in list(G.itertuples()) + [None]:
                    s = "IWM" if r is None else r.sym
                    z = barre.get(s)
                    if z is None:
                        continue
                    if v == "A":
                        entrata = z.o.get(660, np.nan); misura = entrata
                    else:
                        entrata = asta.get((g, s), np.nan)
                        prima = z.c[z.index <= 945]; misura = prima.iloc[-1] if len(prima) else np.nan
                    uscita = asta.get((esce, s), np.nan); senza_asta = False
                    if not uscita > 0:
                        mancanti.add((esce, s)); senza_asta = True
                        uscita = ripiego.get((esce, s), z.c.iloc[-1] if v == "A" else np.nan)
                    if v == "B" and not entrata > 0:
                        mancanti.add((g, s)); entrata = ripiego.get((g, s), np.nan)
                    k = fatt.get((s, esce), 1.0) if v == "B" else 1.0
                    ore = z.c[z.index <= 650]
                    R.append(dict(v=v, g=g, esce=esce, sym=s, gruppo="iwm" if r is None else r.gruppo, entrata=entrata, misura=misura, uscita=uscita, k=k,
                                  div=(div.get((s, esce), 0.0) if v == "B" else 0.0), salta=False if r is None else r.salta, calo=np.nan if r is None else r.calo,
                                  mattina=ore.iloc[-1] / z.o.iloc[0] - 1 if len(ore) else np.nan, senza_asta=senza_asta, spin=(s, esce) in spin and v == "B"))
    d = pd.DataFrame(R)
    d.to_parquet(GIORNI_FILE, index=False)
    pd.DataFrame(sorted(mancanti), columns=["g", "sym"]).to_csv(D / "tmp" / "senza_asta.csv", index=False)
    return d


def conta():
    d = prepara(); S = sedute()
    t = d[d.gruppo != "iwm"]
    for v in "AB":
        n = t[t.v == v].groupby(["g", "gruppo"]).size().unstack()
        n["anno"] = n.index.year
        a = n.groupby("anno").agg(giorni=("protetto", "size"), protetti=("protetto", "mean"), sfiorati=("sfiorato", "mean"))
        a["salta"] = t[(t.v == v) & t.salta].groupby(t.g.dt.year).size()
        a.to_csv(P / f"conteggi_{v}.csv")
        print(v, "giorni operativi", len(n)); print(a.round(1).to_string())
    print("righe", len(d), "senza entrata", int((~(d.entrata > 0)).sum()), "senza asta di uscita", int(d.senza_asta.sum()), "scorpori B", int(d.spin.sum()))


def giorno(E, L, Sh, scarto, prestito, asta_entrata, costi=True, fondo=False):
    """L, Sh: tavole [entrata, misura, uscita_rettificata, dividendo, k] dei comprati e dei venduti. Rende (guadagno in $, valore comprato, valore venduto, corte non aperte)."""
    if not len(L) or not len(Sh):
        return 0.0, 0.0, 0.0, 0
    lato = min(1.0, .2 * len(L)) if fondo else min(min(1.0, .2 * len(L)), min(1.0, .2 * len(Sh)))     # C: il tetto del 20% non vale per il fondo venduto, che copre la somma dei protetti
    q = np.floor(lato * E / len(Sh) / Sh[:, 1]); non = int((q == 0).sum())
    ve = q * Sh[:, 0]; V = ve.sum()
    if V <= 0:
        return 0.0, 0.0, 0.0, non
    val = V / len(L)
    n = val / (L[:, 0] * (1 + scarto))
    if not costi:                                   # stesso acquisto e vendita senza alcuna spesa (serve solo per sommare le spese)
        lordo = (n * (L[:, 2] * L[:, 4] + L[:, 3]) - val).sum() + (ve - q * (Sh[:, 2] * Sh[:, 4] + Sh[:, 3])).sum()
        return float(lordo), float(val * len(L)), float(V), non
    # comprati: entrata (con lo scarto), uscita in asta, commissione d'asta e tasse di vendita
    incasso = n * (L[:, 2] * L[:, 4] + L[:, 3])
    lunghi = (incasso - val).sum() - (ASTA * n * L[:, 4]).sum() - (SEC * n * L[:, 2] * L[:, 4]).sum() - np.minimum(FINRA * n * L[:, 4], FINRA_MAX).sum()
    corti = (ve * (1 - scarto) - q * (Sh[:, 2] * Sh[:, 4] + Sh[:, 3])).sum() - (ASTA * q * Sh[:, 4]).sum() - SEC * V - np.minimum(FINRA * q, FINRA_MAX).sum() - prestito / 360 * V
    if asta_entrata:
        lunghi -= ASTA * n.sum(); corti -= ASTA * q.sum()
    return float(lunghi + corti), float(val * len(L)), float(V), non


def tavole(d, v, facili=None, iwm=False):
    """{giorno di entrata: (comprati, venduti, esce)}."""
    x = d[(d.v == ("A" if v == "C" else v)) & (d.entrata > 0) & (d.uscita > 0) & (d.misura > 0)]
    F = {}
    for g, y in x.groupby("g"):
        L = y[y.gruppo == "protetto"]
        Sh = y[y.gruppo == "iwm"] if v == "C" else y[(y.gruppo == "sfiorato") & ~y.salta]
        if facili is not None and v != "C":
            Sh = Sh[Sh.sym.isin(facili)]
        if v == "C" and not (y.gruppo == "sfiorato").any():
            continue
        c = ["entrata", "misura", "uscita", "div", "k"]
        F[g] = (L[c].to_numpy(float), Sh[c].to_numpy(float), y.esce.iloc[0])
    return F


def corri(F, idx, contanti, v, scarto=.0005, prestito=.03):
    """Serie giornaliera del conto (da 10.000 $), con interessi sui contanti."""
    E = 10000.0; per_esce = {}
    for g, (L, Sh, esce) in F.items():
        per_esce[esce] = (g, L, Sh)
    r = np.zeros(len(idx)); info = dict(operazioni=0, giorni=0, spese=0.0, comprato=[], venduto=[], non_aperte=0, corte=0)
    Eprec = {}
    for i, g in enumerate(idx):
        interesse = contanti.iat[i]
        pnl = 0.0
        if g in per_esce:
            g0, L, Sh = per_esce[g]
            E0 = E if v != "B" else Eprec[g0]
            pnl, vl, vs, non = giorno(E0, L, Sh, scarto if v != "B" else info_scarto_b(scarto), prestito, v == "B", fondo=v == "C")
            info["non_aperte"] += non; info["corte"] += len(Sh)
            if vs > 0:
                info["giorni"] += 1; info["operazioni"] += len(L) + len(Sh) - non; info["comprato"].append(vl / E0); info["venduto"].append(vs / E0)
                lordo = giorno(E0, L, Sh, 0.0, 0.0, False, costi=False, fondo=v == "C")[0]
                info["spese"] += lordo - pnl
            if v == "B":
                interesse *= max(0.0, 1 - vl / E0)
        r[i] = pnl / E + interesse
        E *= 1 + r[i]; Eprec[g] = E
    info["finale"] = E
    return pd.Series(r, index=idx), info


def info_scarto_b(scarto):
    return 0.0 if scarto == .0005 else scarto      # B entra in asta: nessuno scarto, salvo nella riga di sola informazione


def sommario(r):
    eq = np.cumprod(1 + r.to_numpy())
    return dict(annuo=eq[-1] ** (252 / len(r)) - 1, discesa=float((eq / np.maximum.accumulate(np.maximum(eq, 1)) - 1).min()), sharpe=float(r.mean() / r.std() * np.sqrt(252)))


def rendi():
    from stock.ricerca.contanti import contanti_giornalieri
    from stock.ricerca.prova_001.esame import esame, sharpe, prob_non_fortuna
    from stock.ricerca.giudizio import giudizio
    from stock.ricerca.vault import controlla_serie
    d = pd.read_parquet(GIORNI_FILE)
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    idx = pd.DatetimeIndex(sedute()); spy = y.pct_change().reindex(idx); assert spy.notna().all()
    cont = contanti_giornalieri(idx); controlla_serie(spy)
    al = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False)
    facili = set(al.simbolo[al.facile_prestito.astype(str) == "True"])
    ss = sommario(spy); sh_spy = sharpe(spy - cont)
    serie, righe, T = {}, {}, {v: tavole(d, v) for v in "ABC"}
    for v in "ABC":
        r, info = corri(T[v], idx, cont, v); serie[v] = r; controlla_serie(r)
        m = sommario(r); anni = len(idx) / 252
        righe[v] = dict(operazioni=info["operazioni"], giorni=info["giorni"], annuo=m["annuo"], discesa=m["discesa"], sharpe=m["sharpe"], sharpe_oltre=sharpe(r - cont), finale=info["finale"],
                        spese_dollari=info["spese"], comprato=float(np.mean(info["comprato"])), venduto=float(np.mean(info["venduto"])), corte_non_aperte=info["non_aperte"], corte=info["corte"])
        righe[v]["criterio"] = bool(m["annuo"] > ss["annuo"] and m["discesa"] >= ss["discesa"])
    pd.DataFrame(serie).assign(spy=spy, contanti=cont).to_csv(P / "serie.csv")
    SV = [righe[v]["sharpe_oltre"] for v in "ABC"]; SD = [sharpe(serie[v] - spy) for v in "ABC"]
    for v in "ABC":
        r = serie[v]
        e = esame(r, confronto=spy, contanti=cont, sharpe_versioni=SV, n_versioni=3); j = giudizio(e)
        diff = esame(r - spy, sharpe_versioni=SD, n_versioni=3)
        iv = e["in_vigore"]; n_cap = min(iv["giorni_efficaci"], len(r)); mis = e["misure"]
        ecc = ((1 + r).groupby(r.index.year).prod() - (1 + cont).groupby(cont.index.year).prod())
        anno = pd.DataFrame(dict(conto=(1 + r).groupby(r.index.year).prod() - 1, spy=(1 + spy).groupby(spy.index.year).prod() - 1, oltre=ecc,
                                 somma=(r - cont).groupby(r.index.year).sum(), operazioni=d[(d.v == ("A" if v == "C" else v)) & (d.gruppo != "iwm")].groupby(d.g.dt.year).size()))
        anno.to_csv(P / f"anni_{v}.csv")
        righe[v].update(p_sharpe_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_diff=diff["esame"]["sconto"]["probabilita"], p_esame=e["esame"]["sconto"]["probabilita"],
                        t=iv["t_robusto"], giorni_eff=iv["giorni_efficaci"], giorni=righe[v]["giorni"], t_cap=mis["sharpe"] * np.sqrt(n_cap / 252),
                        p_sharpe_spy_cap=prob_non_fortuna(mis["sharpe"], n_cap, mis["asimmetria"], mis["curtosi"], soglia_annua=sh_spy),
                        p_diff_cap=min(diff["esame"]["sconto"]["probabilita"], 1.0), diff_giorni_eff=diff["in_vigore"]["giorni_efficaci"],
                        anni_persi=j["anni_in_perdita"], anni_persi_composti=[int(a) for a, z in ecc.items() if z <= 0], esame=j["scritta"])
    # informazioni accanto (non decidono)
    accanto = {}
    for v in "ABC":
        for nome, kw, fac in (("prestito zero", dict(prestito=0.0), None), ("prestito 5 volte", dict(prestito=.15), None), ("senza difficili", {}, facili), ("scarto 0,15%", dict(scarto=.0015), None)):
            F = T[v] if fac is None else tavole(d, v, facili=fac)
            r = corri(F, idx, cont, v, **kw)[0]; m = sommario(r)
            accanto[f"{v} {nome}"] = dict(m, criterio=bool(m["annuo"] > ss["annuo"] and m["discesa"] >= ss["discesa"]), anni_persi=[int(a) for a, z in ((1 + r).groupby(r.index.year).prod() - (1 + cont).groupby(cont.index.year).prod()).items() if z <= 0])
    # differenza fra i gruppi prima delle spese, mattina e calo
    g = d[(d.v == "A") & (d.gruppo != "iwm")].copy(); g["dopo"] = g.uscita / g.entrata - 1
    b = d[(d.v == "B") & (d.gruppo != "iwm")].copy(); b["dopo"] = (b.uscita * b.k + b["div"]) / b.entrata - 1
    gruppi_anno = {}
    for nome, x, col in (("A dopo le 11", g, "dopo"), ("B notte e giorno dopo", b, "dopo"), ("mattina fino alle 10:55", g, "mattina"), ("calo minimo alle 10:55", g, "calo")):
        z = x.groupby(["g", "gruppo"])[col].mean().unstack().dropna()
        t = z.groupby(z.index.year).mean(); t.loc["tutto"] = z.mean()
        t["differenza"] = t.protetto - t.sfiorato
        dif = z.protetto - z.sfiorato
        gruppi_anno[nome] = t; t.to_csv(P / f"gruppi_{nome.split()[0]}_{col}.csv")
        print(nome, "protetti %.4f sfiorati %.4f differenza %.4f t %.2f" % (z.protetto.mean(), z.sfiorato.mean(), dif.mean(), dif.mean() / dif.std() * np.sqrt(len(dif))))
    # rimescolato: le etichette si ridistribuiscono fra i titoli scelti del giorno (tutte le vendite si fanno)
    rng = np.random.default_rng(SEME); rim = {}
    for v in "AB":
        x = d[(d.v == v) & (d.entrata > 0) & (d.uscita > 0) & (d.misura > 0) & (d.gruppo != "iwm")]
        P_ = [(gg, yy[["entrata", "misura", "uscita", "div", "k"]].to_numpy(float), int((yy.gruppo == "protetto").sum()), yy.esce.iloc[0]) for gg, yy in x.groupby("g")]
        passa, annui = 0, []
        for giro in range(1000):
            F = {}
            for gg, M, n, esce in P_:
                p = rng.permutation(len(M)); F[gg] = (M[p[:n]], M[p[n:]], esce)
            m = sommario(corri(F, idx, cont, v)[0]); annui.append(m["annuo"]); passa += bool(m["annuo"] > ss["annuo"] and m["discesa"] >= ss["discesa"])
        rim[v] = dict(passa_su_1000=passa, annuo_mediano=float(np.median(annui)), annuo_95=float(np.quantile(annui, .95)), quanti_sotto_il_vero=float(np.mean(np.array(annui) < righe[v]["annuo"])))
        print("rimescolato", v, rim[v], flush=True)
    r = serie["A"] - cont; marzo = r[(r.index >= "2020-03-01") & (r.index <= "2020-03-31")].sum()
    fuori = dict(spy=dict(ss, sharpe_oltre=sh_spy), versioni=righe, accanto=accanto, rimescolato=rim, a_marzo_2020=float(marzo), a_totale_somma=float(r.sum()),
                 senza_entrata=int((~(d.entrata > 0)).sum()), senza_uscita=int((~(d.uscita > 0)).sum()), senza_asta_uscita=int(d.senza_asta.sum()))
    (P / "risultati.json").write_text(json.dumps(fuori, indent=1, default=float))
    nuovo = not (P / "varianti.csv").exists()
    with open(P / "varianti.csv", "a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["quando_utc", "versione", "seme", "operazioni", "annuo", "discesa", "sharpe", "p_sharpe", "p_differenza", "t", "criterio", "esame"])
        for v in "ABC":
            z = righe[v]
            w.writerow([dt.datetime.utcnow().isoformat(timespec="seconds"), v, SEME, z["operazioni"], round(z["annuo"], 5), round(z["discesa"], 5), round(z["sharpe"], 3), round(z["p_sharpe_spy"], 3), round(z["p_diff"], 3), round(z["t"], 2), z["criterio"], z["esame"]])
    print("spy", {k: round(v, 4) for k, v in ss.items()})
    for v in "ABC":
        print(v, {k: (round(float(x), 4) if isinstance(x, (float, np.floating)) else x) for k, x in righe[v].items()})


if __name__ == "__main__":
    conta() if sys.argv[1] == "conta" else rendi()
