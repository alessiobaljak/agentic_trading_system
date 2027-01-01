"""Le tre versioni della prova 349, l'esame, il segnale rimescolato e le informazioni accanto. Seme 349.
Uso: python3 -m stock.ricerca.prova_349.prova   ->  esiti.json, operazioni.csv, righe in varianti.csv"""
import csv, datetime as dt, json, math, subprocess
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_349 import conto as C, dati
from stock.ricerca.prova_349.indici import D
from stock.ricerca.prova_349.simboli import SERIE

QUI = Path(__file__).parent


def mercato():
    y = pd.read_csv(D.parent / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    g = y.index[(y.index >= "2016-01-04") & (y.index <= "2024-12-31")]
    tot = y["Adj Close"].pct_change()
    div = ((1 + tot) * y.Close.shift(1) - y.Close).reindex(g)
    p = pd.read_parquet(D / "pff.parquet").set_index("g").reindex(g)
    ap = pd.Series(dict(json.loads((D / "aste" / "PFF.json").read_text()))); ap.index = pd.to_datetime(ap.index)
    ced = json.loads((D / "cedole.json").read_text())
    return dict(giorni=g, tasso=contanti_giornalieri(g).to_numpy(), cal=np.r_[1, np.diff(g.values).astype("timedelta64[D]").astype(int)],
                spy=dict(c=y.Close.reindex(g).to_numpy(), div=np.where(div > 0.05, div, 0.0)), spy_r=tot.reindex(g),
                pff=dict(c=p.c.ffill().to_numpy(), asta=ap.reindex(g).fillna(p.c.ffill()).to_numpy(), div=cedole(ced, "PFF", g, vettore=True),
                         basso=(p.l <= 0.9 * p.c.shift(1)).to_numpy(), senza_asta=int(ap.reindex(g).isna().sum())), ced=ced)


def cedole(ced, sim, g, vettore=False, da=None):
    d = {}
    for x in ced:
        if x.get("symbol") != sim: continue
        t = pd.Timestamp(x["ex_date"])
        if da is not None and t < da: continue
        if g[0] <= t <= g[-1]:
            i = int(g.searchsorted(t)); d[i] = d.get(i, 0.0) + float(x["rate"])
    if not vettore: return d
    v = np.zeros(len(g))
    for i, q in d.items(): v[i] = q
    return v


def carica(M, righe, asta_di):
    """righe = (chiave, sim, barre g/c): chiusure per seduta, prezzo d'esecuzione (asta o chiusura), cedole."""
    g, out = M["giorni"], {}
    for chiave, sim, b in righe:
        s = b.set_index("g").c
        c = s.reindex(g).ffill()
        f = D / "aste" / asta_di(chiave)
        a = pd.Series(dict(json.loads(f.read_text())), dtype=float); a.index = pd.to_datetime(a.index)
        a = a.reindex(g)
        a = a.where(s.reindex(g).notna())
        out[chiave] = dict(sim=sim, c=c.to_numpy(), asta=a.fillna(c).to_numpy(), con_asta=a.notna().to_numpy(), scambia=s.reindex(g).notna().to_numpy(),
                           primo=s.index[0], ultimo=s.index[-1], div=cedole(M["ced"], sim, g, da=s.index[0]))
    return out


def casi_di(M, S, P, ritardo=0):
    g, out = M["giorni"], []
    for r in S.itertuples():
        k = P[r.chiave]
        if r.primo not in g: continue
        e = int(g.get_loc(r.primo)) + ritardo
        if e >= len(g) - 1 or g[e] > k["ultimo"]: continue
        while not k["scambia"][e] and e < len(g) - 2: e += 1
        x = C.uscita(g, e)
        if x <= e: continue
        out.append(dict(k, chiave=r.chiave, tipo=r.tipo, e=e, x=x, dec=r.prezzo if ritardo == 0 else k["c"][e - 1]))
    return out


def per_operazione(M, casi):
    P, g, R = M["pff"], M["giorni"], []
    for k in casi:
        e, x = k["e"], k["x"]
        t = k["asta"][x] / k["asta"][e] - 1 + sum(v for i, v in k["div"].items() if e < i <= x) / k["asta"][e]
        p = P["asta"][x] / P["asta"][e] - 1 + P["div"][e + 1:x + 1].sum() / P["asta"][e]
        cal = (g[x] - g[e]).days
        R.append(dict(serie=k["chiave"], tipo=k["tipo"], entrata=g[e].date(), uscita=g[x].date(), prezzo_entrata=k["asta"][e], prezzo_uscita=k["asta"][x], asta_entrata=bool(k["con_asta"][e]),
                      asta_uscita=bool(k["con_asta"][x]), lordo=t, pff=p, netto_scoperto=t - 2 * C.SERIE_SPESA, netto_coperto=t - p - 2 * C.SERIE_SPESA - 2 * C.PFF_SPESA - C.PRESTITO * cal / 365))
    return pd.DataFrame(R)


def mesi(x):
    g = (1 + x).groupby([x.index.year, x.index.month]).agg(["prod", "size"])
    return float((g["prod"][g["size"] >= 10] > 1).mean())


def misure(M, esito):
    x = pd.Series(esito["r"], index=M["giorni"]); m = E.misure(x)
    anni = len(x) / 252
    return x, dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], mesi_su_cento=100 * mesi(x), spese_dollari=esito["spese"], finale=esito["finale"],
                   prestito=esito["prestito"], debito=esito["debito"], interessi=esito["interessi"], cedole=esito["cedole"], spese_annue_pct=100 * esito["spese"] / anni / float(np.mean(10000 * np.cumprod(1 + x))),
                   investito=float(esito["investito"].mean()), venduto=float(esito["corto"].mean()), lordo_max=esito["lordo_max"], margine_min=esito["margine_min"], coperture_saltate=esito["coperture_saltate"],
                   anni={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)})


def criterio(m, spy):
    return bool(m["annuo"] > spy["annuo"] and m["discesa"] >= spy["discesa"])


def esami(M, X, spy_x):
    c = contanti_giornalieri(M["giorni"])
    sh = [E.sharpe(x - c) for x in X.values()]; shd = [E.sharpe(x - spy_x) for x in X.values()]
    out = {}
    for v, x in X.items():
        a = E.esame(x, confronto=spy_x, contanti=c, sharpe_versioni=sh, n_versioni=3)
        d = E.esame(x - spy_x, sharpe_versioni=shd, n_versioni=3)
        iv, m = a["in_vigore"], a["misure"]; n = min(iv["giorni_efficaci"], len(x)); spm = a["confronto_spy"]["misure"]["sharpe"]
        comp = {int(k): float((1 + s).prod() - (1 + c.reindex(s.index)).prod()) for k, s in x.groupby(x.index.year)}
        out[v] = dict(giudizio=giudizio(a), t=iv["t_robusto"], t_giorni_veri=m["sharpe"] * math.sqrt(n / 252), giorni_efficaci=iv["giorni_efficaci"], giorni=len(x),
                      prob_esame=a["esame"]["sconto"]["probabilita"], prob_senza_sconto=iv["probabilita"], sharpe_oltre=m["sharpe"], sharpe_spy_oltre=spm,
                      prob_sharpe_sopra_spy=a["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_sharpe_sopra_spy_giorni_veri=E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], spm),
                      prob_differenza=d["esame"]["sconto"]["probabilita"], anni_somma=a["per_anno"], anni_composto_oltre=comp)
    return out


def main():
    M = mercato(); S = dati.elenco()
    mi = {j["chiave"]: j for j in map(json.loads, (D / "minuti.jsonl").open())}
    cambi = json.loads((D / "cambi.json").read_text())
    vecchio_nome = set()
    for r in S.itertuples():                      # il «debutto» è solo un cambio di nome di una serie già quotata
        if any(x.get("new_symbol") == r.sim and abs((pd.Timestamp(x.get("process_date") or x.get("ex_date")) - r.primo).days) <= 10 for x in cambi): vecchio_nome.add(r.chiave)
    S["senza_minuti"] = [mi[k]["n"] == 0 for k in S.chiave]
    S["dollari"] = [mi[k]["dollari"] if mi[k]["n"] else None for k in S.chiave]
    S["prezzo"] = [mi[k]["prezzo"] if mi[k]["n"] else None for k in S.chiave]
    barre = {k: pd.read_parquet(SERIE / f"{k}.parquet") for k in S.chiave}
    for i, r in S[S.senza_minuti].iterrows():
        b = barre[r.chiave].iloc[0]; S.loc[i, "dollari"], S.loc[i, "prezzo"] = b.v * b.vw, b.c
    S["dentro"] = (S.dollari >= 1e5) & S.prezzo.between(23, 27) & ~S.chiave.isin(vecchio_nome) & (S.primo >= "2016-01-05")
    U = S[S.dentro]
    P = carica(M, [(k, k.rsplit("_", 1)[0], barre[k]) for k in S.chiave], lambda k: f"{k}.json")
    casi = {"A": casi_di(M, U, P), "B": casi_di(M, U, P, ritardo=5)}; casi["C"] = casi["A"]
    opz = {"A": {}, "B": {}, "C": dict(copertura=False, spy=True)}
    esiti = {v: C.conto(M, casi[v], **opz[v]) for v in "ABC"}
    X, ms = {}, {}
    for v in "ABC": X[v], ms[v] = misure(M, esiti[v])
    spy_x = M["spy_r"]
    sm = E.misure(spy_x); spy = dict(annuo=sm["annuo_composto"], discesa=sm["discesa_max"], sharpe=sm["sharpe"], mesi_su_cento=100 * mesi(spy_x),
                                     anni={int(a): float((1 + s).prod() - 1) for a, s in spy_x.groupby(spy_x.index.year)})
    es = esami(M, X, spy_x)
    ops = {v: per_operazione(M, casi[v]) for v in "AB"}
    ops["A"].to_csv(QUI / "operazioni.csv", index=False)
    stat = {v: dict(n=len(o), per_anno=o.entrata.map(lambda d: d.year).value_counts().sort_index().to_dict(), giorni_calendario=float(o.apply(lambda r: (r.uscita - r.entrata).days, axis=1).mean()),
                    **{k: float(o[k].mean()) for k in ("lordo", "pff", "netto_scoperto", "netto_coperto")}, mediana_coperto=float(o.netto_coperto.median()), vinte=float((o.netto_coperto > 0).mean()),
                    asta_entrata=float(o.asta_entrata.mean()), asta_uscita=float(o.asta_uscita.mean()), anni_coperto=o.groupby(o.entrata.map(lambda d: d.year)).netto_coperto.mean().to_dict(),
                    anni_lordo=o.groupby(o.entrata.map(lambda d: d.year)).lordo.mean().to_dict()) for v, o in ops.items()}
    info = {}
    for nome, cc, kw in [("spese doppie sulle serie", casi["A"], dict(spese_serie=2 * C.SERIE_SPESA)), ("prestito zero", casi["A"], dict(prestito=0.0)), ("prestito cinque volte", casi["A"], dict(prestito=0.15)),
                         ("solo privilegiati", [k for k in casi["A"] if k["tipo"] == "privilegiato"], {}), ("solo obbligazioni", [k for k in casi["A"] if k["tipo"] == "obbligazione"], {}),
                         ("senza copertura, senza SPY", casi["A"], dict(copertura=False))]:
        _, m = misure(M, C.conto(M, cc, **kw)); info[nome] = dict(m, criterio=criterio(m, spy), operazioni=len(cc))
    # segnale rimescolato
    v = pd.read_parquet(D / "vecchie.parquet")
    Pv = carica(M, [("v_" + k, k, d) for k, d in v.groupby("sim")], lambda k: f"{k}.json")
    pool = [dict(k, chiave=n, tipo="vecchia", vecchia=True) for n, k in Pv.items()]
    pool += [dict(k, chiave=n, tipo="elenco", vecchia=False) for n, k in P.items() if n in set(S.chiave[S.c1.between(23, 27)])]
    rng = np.random.default_rng(349); g = M["giorni"]
    adatti = {}
    for e in {k["e"] for k in casi["A"]}:
        adatti[e] = [i for i, p in enumerate(pool) if p["scambia"][e] and (p["vecchia"] or (g[e] - p["primo"]).days >= 365)]
    giri, passa, rim = 500, 0, []
    for _ in range(giri):
        usati, fin, lista = {}, {}, []
        for k in casi["A"]:
            cand = adatti[k["e"]]; presi = usati.setdefault(k["e"], set())
            while True:
                i = int(cand[rng.integers(len(cand))])
                if i not in presi and not (pool[i]["sim"] in fin and fin[pool[i]["sim"]] > k["e"]): break
            presi.add(i); fin[pool[i]["sim"]] = k["x"]
            lista.append(dict(pool[i], e=k["e"], x=k["x"], dec=pool[i]["c"][k["e"] - 1] if k["e"] else pool[i]["c"][0]))
        _, m = misure(M, C.conto(M, lista))
        passa += criterio(m, spy); rim.append(m["annuo"])
    rimescolato = dict(giri=giri, passa=passa, su_cento=100 * passa / giri, candidati_medi=float(np.mean([len(a) for a in adatti.values()])), candidati_minimi=min(len(a) for a in adatti.values()),
                       annuo_medio=float(np.mean(rim)), annuo_95=float(np.quantile(rim, 0.95)), giri_sotto_la_A=float(np.mean(np.array(rim) < ms["A"]["annuo"])))
    n_anno = stat["A"]["per_anno"]
    leggibile = stat["A"]["n"] >= 400 and all(n_anno.get(a, 0) >= 25 for a in range(2016, 2025))
    elenco = dict(serie_trovate=len(S), nell_universo=int(S.dentro.sum()), costruite=int(S.costruito.sum()), costruite_nell_universo=int(U.costruito.sum()), cambi_di_nome=len(vecchio_nome), senza_minuti=int(U.senza_minuti.sum()),
                  fuori_prezzo=int((~S.prezzo.between(23, 27)).sum()), fuori_scambi=int((S.dollari < 1e5).sum()), pff_senza_asta=M["pff"]["senza_asta"])
    out = dict(elenco=elenco, leggibile=leggibile, spy=spy, versioni=ms, esami=es, criterio={v: criterio(ms[v], spy) for v in "ABC"}, operazioni=stat, informazioni=info, rimescolato=rimescolato)
    (QUI / "esiti.json").write_text(json.dumps(out, indent=1, default=str))
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as fh:
        w = csv.writer(fh)
        if nuovo: w.writerow("quando versione operazioni rendimento_annuo discesa sharpe criterio esame seme".split())
        for v in "ABC":
            w.writerow([dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), v, stat["A" if v == "C" else v]["n"], round(ms[v]["annuo"], 4), round(ms[v]["discesa"], 4), round(ms[v]["sharpe"], 2),
                        "sì" if criterio(ms[v], spy) else "no", es[v]["giudizio"]["scritta"], 349])
    print(json.dumps(elenco), leggibile, {v: (stat["A" if v == "C" else v]["n"], round(ms[v]["annuo"], 4), round(ms[v]["discesa"], 3)) for v in "ABC"}, "SPY", round(spy["annuo"], 4), round(spy["discesa"], 3), "rimescolato", rimescolato["su_cento"])


if __name__ == "__main__":
    main()
