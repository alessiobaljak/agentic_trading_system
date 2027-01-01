"""Prova 353: poche proposte cancellate per ogni scambio. Regole in REGOLE.md, letture in AMBIGUITA.md.
Prima: stock/ricerca/dati/p353/tmp/scarica.py e universo.py. Poi: python3 -m stock.ricerca.prova_353.prova aste | versioni | rimescola"""
import contextlib, io, json, sys, time, warnings
from pathlib import Path
import numpy as np
import pandas as pd
import requests

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe, misure
from stock.ricerca.scarica_aste import scegli

R = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
D = R / "p353"
SEME = 353
CONTO = 10_000.0
QUOTA = 0.045
INIZIO, FINE = "2016-05-02", "2024-12-31"


def spy():
    d = pd.read_csv(R / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return d.loc[:FINE]


def carica():
    sys.path.insert(0, str(D / "tmp"))
    import universo
    u = pd.read_parquet(D / "universo.parquet")
    with contextlib.redirect_stdout(io.StringIO()), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        b = universo.prezzi()
    b = b[b.col.isin(set(u.col))]
    s = spy()
    cal = s.loc["2016-04-01":].index
    ca = b.pivot(index="data", columns="col", values="c_a").reindex(cal)
    cr = b.pivot(index="data", columns="col", values="c_r").reindex(cal)
    cols = list(ca.columns)
    m = {"cal": cal, "cols": cols, "idx": {c: i for i, c in enumerate(cols)}, "barra": ca.notna().to_numpy()}
    m["ca"], m["cr"] = ca.ffill().to_numpy(), cr.ffill().to_numpy()
    m["ultima"] = np.array([np.flatnonzero(x).max() if x.any() else -1 for x in m["barra"].T])
    giu = np.zeros_like(m["barra"])
    rit = m["ca"][1:] / m["ca"][:-1] - 1
    giu[1:] = (rit <= -0.10) & m["barra"][1:]
    giu[1:] |= giu[:-1].copy()
    m["giu"] = giu
    m["simbolo"] = b.groupby("col").simbolo.first().reindex(cols).to_numpy()
    m["spy_a"] = s["Adj Close"].reindex(cal).to_numpy()
    m["spy_r"] = s["Close"].reindex(cal).to_numpy()
    m["tasso"] = contanti_giornalieri(cal).to_numpy()
    t = pd.Series(cal, index=cal)
    m["operazioni"] = {cal.get_loc(x) for x in t.groupby([cal.year, cal.month]).first() if x >= pd.Timestamp(INIZIO)}
    m["entrate"] = {cal.get_loc(pd.Timestamp(e)): g for e, g in u.groupby("entrata")}
    nf = pd.read_csv(R / "titoli_alpaca.csv", keep_default_na=False)
    m["facili"] = set(nf[nf.facile_prestito.astype(str) == "True"].simbolo)
    return u, m


def resti(g):
    X = np.column_stack([np.ones(len(g)), np.log(g.dollari), np.log(g.prezzo), g.vol, g.nyse])
    y = np.log(g.qt.to_numpy())
    return y - X @ np.linalg.lstsq(X, y, rcond=None)[0]


def scelta(g, versione):
    """Rende [(col, lato, peso)] per un cambio."""
    g = g.sort_values("col").reset_index(drop=True)
    if versione == "B":
        gr = pd.qcut(g.dollari.rank(method="first"), 5, labels=False)
        compra, vende = [], []
        for _, x in g.groupby(gr):
            x = x.sort_values("qt")
            compra += list(x.col.head(4)); vende += list(x.col.tail(4))
    else:
        o = g.col.to_numpy()[np.argsort(resti(g), kind="stable")]
        compra, vende = list(o[:20]), list(o[-20:])
    if versione == "C":
        return [(c, 1, 0.025) for c in compra]
    return [(c, 1, QUOTA) for c in compra] + [(c, -1, QUOTA) for c in vende]


def spese(quote, prezzo, vende, asta, grande):
    f = 0.0043 * quote if asta else (0.0002 if grande else 0.0005) * quote * prezzo
    if vende:
        f += quote * prezzo * 20.60e-6 + min(0.000166 * quote, 8.30)
    return f


def simula(m, versione, aste=None, prestito=0.03, senza_difficili=False, interessi_tutto=False, cambi=None):
    cal, ca, cr, barra, idx = m["cal"], m["ca"], m["cr"], m["barra"], m["idx"]
    primo = min(m["entrate"])
    cassa, pos, lista, grandi = CONTO, {}, {}, set()      # pos: j -> unita' (in prezzi corretti, col segno)
    spy_u, eq_prec, lunghi_prec, corti_prec = 0.0, CONTO, 0.0, 0.0
    N = dict(operazioni=0, spese=0.0, prestito=0.0, debito=0.0, interessi=0.0, saltate_201=0, quote_zero=0, senza_asta=0,
             con_asta=0, spariti=0, margine=0, difficili=0, senza_barra=0)
    eq, venduto, comprato, righe = [], [], [], []

    def esegui(j, t, nuove):
        """Porta la posizione j a `nuove` quote vere (col segno)."""
        nonlocal cassa
        vecchie = pos.get(j, 0.0) * ca[t, j] / cr[t, j]
        delta = nuove - vecchie
        if abs(delta) < 0.5 and nuove != 0:
            return
        if delta == 0:
            return
        p, asta = cr[t, j], False
        if aste is not None:
            a = aste.get((m["simbolo"][j], cal[t]))
            if a is not None and abs(a / cr[t, j] - 1) <= 0.02:
                p, asta = a, True
                N["con_asta"] += 1
            else:
                N["senza_asta"] += 1
        else:
            asta = True
        f = spese(abs(delta), p, delta < 0, asta, j in grandi)
        unita = nuove * cr[t, j] / ca[t, j]
        prezzo = ca[t, j] * p / cr[t, j]
        cassa -= (unita - pos.get(j, 0.0)) * prezzo + f
        N["spese"] += f; N["operazioni"] += 1
        if nuove == 0:
            pos.pop(j, None)
        else:
            pos[j] = unita

    for t in range(primo, len(cal)):
        giorni = (cal[t] - cal[t - 1]).days if t > primo else 0
        if t > primo:
            base = eq_prec if interessi_tutto else max(0.0, eq_prec - lunghi_prec)
            i = base * m["tasso"][t]; p = corti_prec * prestito * giorni / 365
            d = max(0.0, lunghi_prec - eq_prec) * 0.0675 * giorni / 360
            cassa += i - p - d
            N["interessi"] += i; N["prestito"] += p; N["debito"] += d
        for j in [j for j in pos if t > m["ultima"][j]]:
            N["spariti"] += 1
            esegui(j, t, 0.0)
        val = {j: q * ca[t, j] for j, q in pos.items()}
        adesso = cassa + sum(val.values()) + spy_u * m["spy_a"][t]
        richiesto = 0.30 * spy_u * m["spy_a"][t]
        for j, v in val.items():
            n = abs(v / cr[t, j])
            if v >= 0:
                richiesto += 0.25 * v
            elif cr[t, j] < 5:
                richiesto += max(2.5 * n, -v)
            else:
                richiesto += max(5.0 * n, -0.30 * v)
        if adesso < richiesto:
            N["margine"] += 1
            for j in list(pos):
                esegui(j, t, 0.0)
            lista = {}
        if t in m["operazioni"]:
            nuovo = t in m["entrate"]
            if nuovo:
                g = m["entrate"][t] if cambi is None else cambi[t]
                lista = {idx[c]: (lato, peso) for c, lato, peso in scelta(g, versione)}
                grandi.clear(); grandi.update(idx[c] for c in g.nlargest(100, "dollari").col)
                for j in [j for j in pos if j not in lista or np.sign(pos[j]) != lista[j][0]]:
                    if barra[t, j]:
                        esegui(j, t, 0.0)
                    else:
                        N["senza_barra"] += 1
            # equita' nota il giorno prima
            for j, (lato, peso) in list(lista.items()):
                if not barra[t, j] or not barra[t - 1, j]:
                    N["senza_barra"] += 1
                    continue
                if not nuovo and j not in pos:
                    continue
                if lato < 0 and senza_difficili and m["simbolo"][j] not in m["facili"]:
                    N["difficili"] += 1
                    lista.pop(j)
                    continue
                n = lato * np.floor(peso * eq_prec / cr[t - 1, j])
                ora = pos.get(j, 0.0) * ca[t, j] / cr[t, j]
                if lato < 0 and n < ora - 0.5 and m["giu"][t, j]:
                    N["saltate_201"] += 1
                    if j not in pos:
                        lista.pop(j)
                    continue
                if n == 0:
                    N["quote_zero"] += 1
                esegui(j, t, n)
                if nuovo:
                    righe.append((cal[t], m["cols"][j], lato, n, cr[t - 1, j]))
            if versione == "C":
                n = np.floor(0.5 * eq_prec / m["spy_r"][t - 1])
                ora = spy_u * m["spy_a"][t] / m["spy_r"][t]
                if abs(n - ora) >= 0.5:
                    f = spese(abs(n - ora), m["spy_r"][t], n < ora, True, True)
                    unita = n * m["spy_r"][t] / m["spy_a"][t]
                    cassa -= (unita - spy_u) * m["spy_a"][t] + f
                    spy_u = unita
                    N["spese"] += f; N["operazioni"] += 1
        val = {j: q * ca[t, j] for j, q in pos.items()}
        s_val = spy_u * m["spy_a"][t]
        eq_prec = cassa + sum(val.values()) + s_val
        lunghi_prec = sum(v for v in val.values() if v > 0) + s_val
        corti_prec = -sum(v for v in val.values() if v < 0)
        eq.append(eq_prec); venduto.append(corti_prec / eq_prec); comprato.append(lunghi_prec / eq_prec)
    e = pd.Series(eq, index=cal[primo:])
    x = e.pct_change()
    x.iloc[0] = e.iloc[0] / CONTO - 1
    N["venduto_medio"] = float(np.mean(venduto)); N["comprato_medio"] = float(np.mean(comprato))
    N["lordo_massimo"] = float(np.max(np.array(venduto) + np.array(comprato)))
    return x, N, righe


def serie_spy(m, indice):
    a = pd.Series(m["spy_a"], index=m["cal"])
    return a.pct_change().reindex(indice)


def riassunto(x, c):
    mm = misure(x)
    mesi = pd.DataFrame({"x": x}).groupby([x.index.year, x.index.month]).x.agg([lambda v: (1 + v).prod() - 1, "size"])
    mesi.columns = ["r", "n"]
    mesi = mesi[mesi.n >= 10]
    anni = {int(a): (float((1 + v).prod() - 1), float((1 + v).prod() - (1 + c[v.index]).prod())) for a, v in x.groupby(x.index.year)}
    return dict(annuo=mm["annuo_composto"], discesa=mm["discesa_max"], sharpe=mm["sharpe"], sharpe_oltre=sharpe(x - c.reindex(x.index)),
                mesi_su_cento=float((mesi.r > 0).mean() * 100), anni=anni,
                perdita_composta=[a for a, v in anni.items() if v[1] <= 0])


def scarica_aste():
    u, m = carica()
    serve = {}
    date = sorted(m["operazioni"])
    for v in ("A", "B"):
        corrente = []
        for t in date:
            prima = corrente
            if t in m["entrate"]:
                corrente = [c for c, _, _ in scelta(m["entrate"][t], v)]
            serve.setdefault(t, set()).update(m["simbolo"][m["idx"][c]] for c in corrente + (prima if t in m["entrate"] else []))
    f = D / "aste.parquet"
    gia = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["sim", "g", "ch"])
    fatti = set(gia.g.astype(str).str[:10])
    righe = []
    for t in date:
        g = str(m["cal"][t].date())
        if g in fatti:
            continue
        tok = None
        while True:
            p = dict(symbols=",".join(sorted(serve[t])), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
            if tok:
                p["page_token"] = tok
            time.sleep(2.2)
            r = requests.get("https://data.alpaca.markets/v2/stocks/auctions", params=p, timeout=90)
            r.raise_for_status()
            j = r.json()
            for s, L in (j.get("auctions") or {}).items():
                for q in L:
                    righe.append((s, q["d"], scegli([z for z in (q.get("c") or []) if z["t"][:10] == q["d"]])[0]))
            tok = j.get("next_page_token")
            if not tok:
                break
    d = pd.concat([gia, pd.DataFrame(righe, columns=["sim", "g", "ch"])]).dropna(subset=["ch"])
    d["g"] = pd.to_datetime(d.g)
    d.to_parquet(f, index=False)
    print("giorni di operazioni", len(date), "| prezzi d'asta", len(d))


def leggi_aste():
    d = pd.read_parquet(D / "aste.parquet")
    return {(s, g): float(p) for s, g, p in zip(d.sim, d.g, d.ch)}


def senza_dubbi(u, m):
    """Solo informazione (AMBIGUITA 18): l'universo senza gli abbinamenti per volumi con correlazione di graduatoria sotto 0,80."""
    d = pd.read_csv(D / "dubbi.csv")
    via = set(zip(d[d.sp < 0.8].q, d[d.sp < 0.8].col))
    return {t: g[[(q, c) not in via for q, c in zip(g.trimestre, g.col)]] for t, g in m["entrate"].items()}


def versioni():
    u, m = carica()
    aste = leggi_aste()
    X, N, RG = {}, {}, {}
    for v in "ABC":
        X[v], N[v], RG[v] = simula(m, v, aste)
    idx = X["A"].index
    c = contanti_giornalieri(idx)
    sp = serie_spy(m, idx)
    sh = [sharpe(X[v] - c) for v in "ABC"]
    out = {"giorni": len(idx), "dal": str(idx[0].date()), "al": str(idx[-1].date()), "spy": riassunto(sp, c)}
    for v in "ABC":
        e = esame(X[v], confronto=sp, contanti=c, sharpe_versioni=sh, n_versioni=3)
        o = riassunto(X[v], c)
        o.update(conta=N[v], esame=e, giudizio=giudizio(e))
        out[v] = o
        pd.DataFrame(RG[v], columns=["data", "col", "lato", "quote", "prezzo_prima"]).to_csv(D / f"posizioni_{v}.csv", index=False)
    pd.DataFrame({**X, "SPY": sp, "contanti": c}).to_csv(D / "serie.csv")
    info = {"prestito_zero": dict(prestito=0.0), "prestito_cinque": dict(prestito=0.15), "senza_difficili": dict(senza_difficili=True),
            "interessi_su_tutto": dict(interessi_tutto=True), "senza_dubbi": dict(cambi=senza_dubbi(u, m)), "chiusure_delle_barre": dict()}
    for nome, k in info.items():
        for v in "ABC":
            x, n, _ = simula(m, v, None if nome == "chiusure_delle_barre" else aste, **k)
            e = esame(x, confronto=sp, contanti=c, sharpe_versioni=sh, n_versioni=3)
            o = riassunto(x, c)
            o.update(conta=n, giudizio=giudizio(e), prob_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], sconto=e["esame"]["sconto"])
            out[f"{nome}_{v}"] = o
    json.dump(out, open(D / "risultati.json", "w"), indent=1, default=float)
    s = out["spy"]
    print("SPY", round(s["annuo"] * 100, 2), round(s["discesa"] * 100, 1), round(s["sharpe"], 2), round(s["mesi_su_cento"]))
    for k, o in out.items():
        if isinstance(o, dict) and "conta" in o:
            print(k, round(o["annuo"] * 100, 2), round(o["discesa"] * 100, 1), round(o["sharpe"], 2), round(o["mesi_su_cento"]),
                  len(o["giudizio"]["anni_in_perdita"]), o["giudizio"]["passa"])


def rimescola(giri=200):
    u, m = carica()
    rng = np.random.default_rng(SEME)
    sp = None
    passa, annui = [], []
    for k in range(giri + 1):
        cambi = {}
        for t, g in m["entrate"].items():
            g = g.sort_values("col")
            cambi[t] = g if k == 0 else g.assign(qt=rng.permutation(g.qt.to_numpy()))
        x, _, _ = simula(m, "A", None, cambi=cambi)
        if sp is None:
            sp = serie_spy(m, x.index); ms = misure(sp)
        mm = misure(x)
        passa.append(bool(mm["annuo_composto"] > ms["annuo_composto"] and mm["discesa_max"] >= ms["discesa_max"]))
        annui.append(mm["annuo_composto"])
    o = dict(giri=giri, seme=SEME, passano=int(sum(passa[1:])), vera_barre=annui[0], mediana=float(np.median(annui[1:])),
             massimo=float(max(annui[1:])), quota_sotto_la_vera=float(np.mean(np.array(annui[1:]) < annui[0])))
    json.dump(o, open(D / "rimescolato.json", "w"), indent=1)
    print(o)


if __name__ == "__main__":
    {"aste": scarica_aste, "versioni": versioni, "rimescola": rimescola}[sys.argv[1]]()
