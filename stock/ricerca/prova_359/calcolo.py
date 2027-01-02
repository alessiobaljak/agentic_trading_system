"""Prova 359: il conto. python3 calcolo.py versioni | rimescolato (vedi AMBIGUITA.md)."""
import contextlib, csv, datetime, io, json, math, random, sys, warnings
import numpy as np, pandas as pd
from base import P, RIC, DATI, CONTA, barre, casi, bacino, giorni_spy
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as ES
from stock.ricerca.giudizio import giudizio

PROVA = RIC / "prova_359"
SPY = giorni_spy()
G = SPY.index
N = len(G)
IX = {d: i for i, d in enumerate(G)}
CAL = np.r_[0, np.diff(G.values).astype("timedelta64[D]").astype(int)]
RF = contanti_giornalieri(G).to_numpy()


class Dati:
    """Prezzi per serie sui giorni di SPY: corretti (ffill), grezzi (ffill), barra presente, regola 201."""

    def __init__(self, cols, b, lows, finestre_col):
        x = b[b.col.isin(cols)].copy()
        sbagliati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
        x["k"] = x.groupby("simbolo").col.transform(lambda s: pd.factorize(s)[0])
        x.loc[~x.simbolo.isin(sbagliati), "k"] = -1
        for k in sorted(set(x.k) - {-1}):
            y = x[x.k == k]
            C = y.pivot(index="data", columns="simbolo", values="c_a")
            O = y.pivot(index="data", columns="simbolo", values="o_a")
            with contextlib.redirect_stdout(io.StringIO()):
                C, O = correggi(C, O)
            v = C.stack().reindex(pd.MultiIndex.from_frame(y[["data", "simbolo"]]))
            x.loc[y.index, "c_a"] = v.to_numpy()
        a = x.pivot(index="data", columns="col", values="c_a").reindex(G)
        r = x.pivot(index="data", columns="col", values="c_r").reindex(G)
        self.col = {c: j for j, c in enumerate(a.columns)}
        self.has = r.notna().to_numpy()
        self.adj = a.ffill().to_numpy()
        self.raw = r.ffill().to_numpy()
        self.simbolo = x.groupby("col").simbolo.first().to_dict()
        # fondo IWM in coda
        ia = pd.read_parquet(P / "iwm_all.parquet").set_index("data").c.reindex(G).ffill()
        ir = pd.read_parquet(P / "iwm_raw.parquet").set_index("data")
        self.col["IWM"] = self.adj.shape[1]
        self.col["SPY"] = self.adj.shape[1] + 1
        self.adj = np.column_stack([self.adj, ia.to_numpy(), SPY["Adj Close"].to_numpy()])
        self.raw = np.column_stack([self.raw, ir.c.reindex(G).ffill().to_numpy(), SPY["Close"].to_numpy()])
        self.has = np.column_stack([self.has, np.ones((N, 2), bool)])
        # regola 201: (finestra, col) -> saltare la vendita allo scoperto in E
        self.salta, self.senza_minimo = set(), set()
        q = (ir.l / ir.c).reindex(G).to_numpy()
        for e, cc in finestre_col.items():
            i = self.ie(e)
            minimi = lows[e]
            for c in cc:
                m = minimi.get(self.simbolo[c])
                for t in (i - 1, i):
                    j = self.col[c]
                    quota = np.nan if m is None else m.get(G[t], np.nan)
                    if np.isnan(quota):
                        quota = 1.0
                        self.senza_minimo.add((e, c))
                    if quota * self.adj[t, j] / self.adj[t - 1, j] <= 0.90:
                        self.salta.add((e, c))
            j = self.col["IWM"]
            if any(q[t] * self.adj[t, j] / self.adj[t - 1, j] <= 0.90 for t in (i - 1, i)):
                self.salta.add((e, "IWM"))

    @staticmethod
    def ie(e):
        return G.searchsorted(e, side="right") - 1

    @staticmethod
    def ientra(e):
        return G.searchsorted(e - pd.Timedelta(14, "D"), side="right") - 1


def minimi_per_finestra(d, finestre):
    """{finestra: {simbolo: Series(data -> minimo/chiusura)}} dalle barre grezze di Alpaca."""
    out = {}
    for e in finestre:
        x = d[e]
        x = x.assign(q=x.l / x.c)
        out[e] = {s: y.set_index("data").q for s, y in x.groupby("simbolo")}
    return out


def gira(D, liste, gambe=(1, 2), copertura=True, base_spy=False, scarto_n=0.0005, prestito=0.03, dettaglio=False):
    """liste = {finestra E: [col, ...]}. Rende (rendimenti giornalieri, informazioni)."""
    ordini = {}
    for e, cc in liste.items():
        i, a = D.ie(e), D.ientra(e)
        if not cc:
            continue
        quota = min(1 / len(cc), 0.10)
        if 1 in gambe:
            ordini.setdefault(a, []).append(("apri", e, 1, cc, quota))
            ordini.setdefault(i, []).insert(0, ("chiudi", e, 1, cc, quota))
        if 2 in gambe:
            ordini.setdefault(i, []).append(("apri", e, -1, cc, quota))
            ordini.setdefault(i + 5, []).insert(0, ("chiudi", e, -1, cc, quota))
    info = dict(operazioni=0, spese=dict(scarto=0.0, asta=0.0, tasse=0.0, prestito=0.0, debito=0.0), interessi=0.0, max_lordo=0.0,
                max_lunghi=0.0, chiusure_margine=0, saltate_201=0, senza_barra=0, investito=[], venduto=[], min_margine=99.0)
    pos = []                     # [col, verso, valore, finestra, verso_gamba]
    E = 10000.0
    J_SPY, J_IWM = D.col["SPY"], D.col["IWM"]

    def spesa(vende, j, t, valore):
        az = valore / D.raw[t, j]
        s = valore * (0.0002 if j in (J_SPY, J_IWM) else scarto_n)
        f = az * (0.0043 + 0.000003)
        tax = valore * 20.6e-6 + min(0.000166 * az, 8.30) if vende else 0.0
        info["spese"]["scarto"] += s
        info["spese"]["asta"] += f
        info["spese"]["tasse"] += tax
        return s + f + tax

    if base_spy:
        v = math.floor(E / D.raw[0, J_SPY]) * D.raw[0, J_SPY]
        pos.append([J_SPY, 1, v, None, 0])
        E -= spesa(False, J_SPY, 0, v)
    eq = np.empty(N)
    eq[0] = E
    for t in range(1, N):
        prima = E
        lunghi = sum(p[2] for p in pos if p[1] > 0)
        corti = sum(p[2] for p in pos if p[1] < 0)
        pnl = 0.0
        for p in pos:
            nuovo = p[2] * D.adj[t, p[0]] / D.adj[t - 1, p[0]]
            pnl += p[1] * (nuovo - p[2])
            p[2] = nuovo
        interessi = max(0.0, prima - lunghi) * RF[t]
        debito = max(0.0, lunghi - prima) * 0.0675 * CAL[t] / 360
        affitto = corti * prestito * CAL[t] / 360
        E = prima + pnl + interessi - debito - affitto
        info["interessi"] += interessi
        info["spese"]["debito"] += debito
        info["spese"]["prestito"] += affitto
        if pos:
            chiesto = 0.0
            for j, verso, v, e, g in pos:
                q = v / D.raw[t, j]
                if verso > 0:
                    chiesto += (0.30 if j in (J_SPY, J_IWM) else 0.25) * v
                else:
                    chiesto += max(2.5 * q, v) if D.raw[t, j] < 5 else max(5 * q, 0.30 * v)
            info["min_margine"] = min(info["min_margine"], E / chiesto)
            if E < chiesto:
                info["chiusure_margine"] += 1
                for j, verso, v, e, g in pos:
                    E -= spesa(verso > 0, j, t, v)
                pos = []
        for tipo, e, verso, cc, quota in ordini.get(t, []):
            if tipo == "chiudi":
                for p in [p for p in pos if p[3] == e and p[4] == verso]:
                    E -= spesa(p[1] > 0, p[0], t, p[2])
                    pos.remove(p)
                if base_spy:
                    libero = E - sum(p[2] for p in pos if p[1] > 0)
                    if libero > 0:
                        v = math.floor(libero / D.raw[t - 1, J_SPY]) * D.raw[t, J_SPY]
                        s = [p for p in pos if p[0] == J_SPY]
                        if v > 0:
                            if s:
                                s[0][2] += v
                            else:
                                pos.append([J_SPY, 1, v, None, 0])
                            E -= spesa(False, J_SPY, t, v)
                continue
            aperto = 0.0
            for c in cc:
                j = D.col[c]
                if not D.has[t, j]:
                    info["senza_barra"] += 1
                    continue
                if verso < 0 and (e, c) in D.salta:
                    info["saltate_201"] += 1
                    continue
                q = math.floor(quota * prima / D.raw[t - 1, j])
                if q < 1:
                    continue
                v = q * D.raw[t, j]
                pos.append([j, verso, v, e, verso])
                aperto += q * D.raw[t - 1, j]
                E -= spesa(verso < 0, j, t, v)
                info["operazioni"] += 1
            if aperto <= 0:
                continue
            if base_spy:
                s = [p for p in pos if p[0] == J_SPY][0]
                ho = s[2] / D.raw[t, J_SPY]
                nq = min(ho, math.ceil(aperto / D.raw[t - 1, J_SPY]))
                v = nq * D.raw[t, J_SPY]
                s[2] -= v
                E -= spesa(True, J_SPY, t, v)
            elif copertura:
                if -verso < 0 and (e, "IWM") in D.salta:
                    continue
                q = math.floor(aperto / D.raw[t - 1, J_IWM])
                if q >= 1:
                    v = q * D.raw[t, J_IWM]
                    pos.append([J_IWM, -verso, v, e, verso])
                    E -= spesa(-verso < 0, J_IWM, t, v)
        lu = sum(p[2] for p in pos if p[1] > 0)
        co = sum(p[2] for p in pos if p[1] < 0)
        if ordini.get(t):
            info["max_lordo"] = max(info["max_lordo"], (lu + co) / E)
            info["max_lunghi"] = max(info["max_lunghi"], lu / E)
            for tipo, e, verso, cc, quota in ordini[t]:
                if tipo == "apri":
                    nomi = sum(p[2] for p in pos if p[3] == e and p[4] == verso and p[0] not in (J_IWM, J_SPY))
                    info["investito"].append(nomi / E)
        eq[t] = E
    r = pd.Series(eq[1:] / np.r_[10000.0, eq[1:-1]] - 1, index=G[1:])
    info["finale"] = float(eq[-1])
    return r, info


def composto(r):
    eq = np.r_[1.0, np.cumprod(1 + r.to_numpy())]
    return float(eq[-1] ** (252 / len(r)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def mesi(r):
    g = r.groupby([r.index.year, r.index.month])
    m = [float((1 + s).prod() - 1) for _, s in g if len(s) >= 10]
    return 100 * np.mean([v > 0 for v in m])


def prepara(con_bacino=False):
    b = barre()
    z = casi(b)
    liste = {pd.Timestamp(e): list(x.col) for e, x in z.groupby("effettiva")}
    cb = pd.read_parquet(P / "casi_barre.parquet")
    d = {e: cb[cb.finestra == str(e.date())] for e in liste}
    col_fin = dict(liste)
    pool = veri = None
    if con_bacino:
        pool, veri = bacino(b, z)
        for e, u in pool.items():
            x = pd.read_parquet(P / "bacino" / f"{e.date()}.parquet")
            d[e] = pd.concat([d[e][["simbolo", "data", "l", "c"]], x[["simbolo", "data", "l", "c"]]]).drop_duplicates(["simbolo", "data"])
            col_fin[e] = liste[e] + list(u.index)
    tutte = set(c for cc in col_fin.values() for c in cc)
    D = Dati(tutte, b, minimi_per_finestra(d, liste), col_fin)
    return D, z, liste, pool, veri


def registra(nome, tipo, r, info, spy, c, nota=""):
    f = PROVA / "varianti.csv"
    nuovo = not f.exists()
    a, dd = composto(r)
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "tipo", "seme", "operazioni", "annuo_composto", "discesa", "sharpe_oltre_contanti", "spese_usd", "finale_usd", "nota"])
        w.writerow([datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), nome, tipo, "", info["operazioni"], round(a, 5), round(dd, 5),
                    round(ES.sharpe(r - c), 4), round(sum(info["spese"].values()), 1), round(info["finale"], 1), nota])


def versioni():
    D, z, liste, _, _ = prepara()
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    vend = set(nomi.index[nomi.vendibile_scoperto.astype(str) == "True"])
    facili = set(nomi.index[nomi.facile_prestito.astype(str) == "True"])
    filtra = lambda S: {e: [c for c in cc if D.simbolo[c] in S] for e, cc in liste.items()}
    spy = SPY["Adj Close"].pct_change().iloc[1:]
    c = pd.Series(RF[1:], index=G[1:])
    prove = [("A", "versione", liste, {}), ("B", "versione", liste, dict(gambe=(1,))), ("C", "versione", liste, dict(gambe=(1,), base_spy=True)),
             ("solo seconda gamba", "informazione", liste, dict(gambe=(2,))), ("A senza copertura", "informazione", liste, dict(copertura=False)),
             ("B senza copertura", "informazione", liste, dict(gambe=(1,), copertura=False))]
    for v, kw in (("A", {}), ("B", dict(gambe=(1,))), ("C", dict(gambe=(1,), base_spy=True))):
        prove += [(f"{v} scarto nomi 0", "informazione", liste, dict(kw, scarto_n=0.0)), (f"{v} prestito 0", "informazione", liste, dict(kw, prestito=0.0)),
                  (f"{v} prestito 15%", "informazione", liste, dict(kw, prestito=0.15)), (f"{v} solo vendibili oggi", "informazione", filtra(vend), kw),
                  (f"{v} solo facili oggi", "informazione", filtra(facili), kw)]
    R, I = {}, {}
    for nome, tipo, L, kw in prove:
        R[nome], I[nome] = gira(D, L, **kw)
        registra(nome, tipo, R[nome], I[nome], spy, c)
    pd.DataFrame(dict(R, spy=spy, contanti=c)).to_parquet(P / "rendimenti.parquet")
    out = {"versioni": {}, "nomi": len(z), "non_vendibili": sum(D.simbolo[x] not in vend for x in z.col), "non_facili": sum(D.simbolo[x] not in facili for x in z.col),
           "salta201": len([k for k in D.salta if k[1] != "IWM"]), "senza_minimo": len(D.senza_minimo)}
    sh = [ES.sharpe(R[k] - c) for k in "ABC"]
    shd = [ES.sharpe(R[k] - spy) for k in "ABC"]
    a_spy, dd_spy = composto(spy)
    out["spy"] = dict(annuo=a_spy, discesa=dd_spy, sharpe=ES.sharpe(spy - c), mesi=mesi(spy), anni={int(y): float((1 + s).prod() - 1) for y, s in spy.groupby(spy.index.year)})
    for nome, r in R.items():
        i = I[nome]
        a, dd = composto(r)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            es = ES.esame(r, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
            ed = ES.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
        gi = giudizio(es)
        x = r - c
        iv = es["in_vigore"]
        m = es["misure"]
        n_eff = min(iv["giorni_efficaci"], len(x))
        mc = es["confronto_spy"]["misure"]
        composti = {int(y): float((1 + r[r.index.year == y]).prod() - (1 + c[c.index.year == y]).prod()) for y in range(2016, 2025)}
        out["versioni"][nome] = dict(
            operazioni=i["operazioni"], annuo=a, discesa=dd, sharpe=ES.sharpe(x), sharpe_totale=ES.sharpe(r), mesi=mesi(r), finale=i["finale"],
            spese={k: round(v, 1) for k, v in i["spese"].items()}, interessi=i["interessi"], batte_spy=bool(a > a_spy and dd >= dd_spy),
            p_spy=es["confronto_spy"]["probabilita_di_battere_lo_spy"], p_diff=ed["esame"]["sconto"]["probabilita"], p_sconto_esame=es["esame"]["sconto"]["probabilita"],
            t=iv["t_robusto"], giorni_eff=iv["giorni_efficaci"], giorni=len(x), t_tetto=m["sharpe"] * math.sqrt(n_eff / 252),
            p_spy_tetto=ES.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], mc["sharpe"]),
            p_diff_tetto_giorni=ed["in_vigore"]["giorni_efficaci"],
            anni={int(y): float((1 + r[r.index.year == y]).prod() - 1) for y in range(2016, 2025)},
            anni_oltre_contanti_somma=es["per_anno"], anni_oltre_contanti_composto=es["per_anno_composto"], anni_conto_meno_contanti=composti,
            giudizio=gi["scritta"], anni_perdita=gi["anni_in_perdita"], max_lordo=i["max_lordo"], max_lunghi=i["max_lunghi"],
            chiusure_margine=i["chiusure_margine"], min_margine=i["min_margine"], saltate_201=i["saltate_201"], senza_barra=i["senza_barra"],
            investito=float(np.mean(i["investito"])) if i["investito"] else 0.0)
    (P / "versioni.json").write_text(json.dumps(out, indent=1, default=float))
    print("scritto", len(out["versioni"]), "| nomi", out["nomi"], "non vendibili", out["non_vendibili"], "non facili", out["non_facili"], "201", out["salta201"], "senza minimo", out["senza_minimo"])
    print("SPY annuo %.2f%% discesa %.1f%%" % (a_spy * 100, dd_spy * 100))
    for k in "ABC":
        v = out["versioni"][k]
        print(k, "annuo %.2f%% disc %.1f%% sh %.2f op %d mesi %.0f p %.3f/%.3f t %.2f |" % (v["annuo"] * 100, v["discesa"] * 100, v["sharpe"], v["operazioni"], v["mesi"], v["p_spy"], v["p_diff"], v["t"]), v["giudizio"])


def rimescolato():
    D, z, liste, pool, veri = prepara(True)
    spy = SPY["Adj Close"].pct_change().iloc[1:]
    c = pd.Series(RF[1:], index=G[1:])
    a_spy, dd_spy = composto(spy)
    vera = composto(gira(D, liste)[0])
    per_q = {e: {int(q): list(x.index) for q, x in u.groupby("quinto")} for e, u in pool.items()}
    R = []
    for seme in range(1, 101):
        rn = random.Random(seme)
        L, mancati = {}, 0
        for e, cc in liste.items():
            presi = []
            for q in veri[e]:
                libere = [k for k in per_q[e].get(int(q), []) if k not in presi]
                if libere:
                    presi.append(rn.choice(libere))
                else:
                    mancati += 1
            L[e] = presi
        r, i = gira(D, L)
        a, dd = composto(r)
        R.append((seme, a, dd, ES.sharpe(r - c), i["operazioni"], bool(a > a_spy and dd >= dd_spy), mancati, i["saltate_201"]))
    t = pd.DataFrame(R, columns=["seme", "annuo", "discesa", "sharpe", "operazioni", "passa", "mancati", "saltate_201"])
    t.to_csv(PROVA / "rimescolato.csv", index=False)
    print("bacino per finestra: min", min(len(u) for u in pool.values()), "max", max(len(u) for u in pool.values()), "| senza minimo", len(D.senza_minimo))
    print("passa il criterio", int(t.passa.sum()), "su 100 | annuo mediano %.2f%% | A vera %.2f%%" % (t.annuo.median() * 100, vera[0] * 100))
    print("giri con annuo sopra A:", int((t.annuo > vera[0]).sum()), "| 5-95:", (t.annuo.quantile([0.05, 0.95]) * 100).round(2).tolist(), "| mancati max", int(t.mancati.max()), "| op mediane", t.operazioni.median())


if __name__ == "__main__":
    {"versioni": versioni, "rimescolato": rimescolato}[sys.argv[1]]()
