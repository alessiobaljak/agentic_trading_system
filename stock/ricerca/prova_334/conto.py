"""Prova 334: il conto giorno per giorno, l'esame e il rimescolato. Seme 334. Uso: python3 -m stock.ricerca.prova_334.conto
Scrive varianti.csv (in sola aggiunta) e numeri.json. Le letture sono in AMBIGUITA.md."""
import csv, json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as X
from stock.ricerca.prova_334.segnali import CASA, DATI, lontana, spy_yahoo

QUI = Path(__file__).parent
CAPITALE, QUOTA, POSTI, SEME = 10_000.0, 0.05, 20, 334
warnings.filterwarnings("ignore", message="esame senza lo sconto")


def carica():
    y = spy_yahoo(); sedute = y.index
    p = pd.read_parquet(CASA / "prezzi_casi.parquet")
    d = pd.read_parquet(CASA / "candidati.parquet")
    p = p[p.col.isin(set(d.col))]
    pos = pd.Series(np.arange(len(sedute)), index=sedute)
    B = {}
    for col, x in p.groupby("col", sort=False):
        i = pos.reindex(x.data).to_numpy().astype(int)
        m = np.full((3, len(sedute)), np.nan); m[0, i], m[1, i], m[2, i] = x.o_a, x.c_a, x.c_r
        B[col] = m
    A = pd.read_parquet(CASA / "aste.parquet").rename(columns={"sim": "simbolo"})
    A2 = pd.read_parquet(CASA / "aste_alla_data.parquet").rename(columns={"sim": "simbolo"})
    for q, giorno in (("ap", "in_"), ("ch", "out")):
        z = d[["col", "simbolo", giorno]].rename(columns={giorno: "g"}).assign(q=q)
        z = z.merge(p.rename(columns={"data": "g"}).drop(columns="simbolo"), on=["col", "g"], how="left")
        scelta = np.full(len(z), np.nan)
        for fonte in (A, A2):
            w = z.merge(fonte, on=["simbolo", "g"], how="left")
            buona = (~lontana(w)).to_numpy() & np.isnan(scelta)
            scelta = np.where(buona, w[q].to_numpy(float), scelta)
        barra = (z.o_a * z.c_r / z.c_a if q == "ap" else z.c_r).to_numpy(float)
        ripiego = np.isnan(scelta) & ~np.isnan(barra)
        grezzo = np.where(ripiego, barra, scelta)
        d[q + "_grezzo"], d[q + "_ripiego"] = grezzo, ripiego
        d[q + "_adj"] = grezzo * (z.c_a / z.c_r).to_numpy(float)
    d["i_in"], d["i_out"] = pos.reindex(d.in_).to_numpy(), pos.reindex(d.out).to_numpy()
    d["c_prima"] = [B[c][2, i - 1] for c, i in zip(d.col, d.i_in)]
    d["senza_uscita"] = d.ch_adj.isna()
    for n in d.index[d.senza_uscita]:                                    # niente barra il giorno dell'uscita: ultimo prezzo noto
        m = B[d.col[n]]; j = np.flatnonzero(~np.isnan(m[1, : d.i_out[n] + 1]))[-1]
        d.loc[n, ["ch_adj", "ch_grezzo"]] = m[1, j], m[2, j]
    facili = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").facile_prestito.astype(str)
    d["facile"] = d.simbolo.map(facili).eq("True")
    # SPY: aste grezze portate al rendimento totale con il rapporto di Yahoo
    s = pd.read_parquet(CASA / "aste_spy.parquet").set_index("g").reindex(sedute)
    so = s.ap.where((s.ap / y.Open - 1).abs() < 0.02, y.Open); sc = s.ch.where((s.ch / y.Close - 1).abs() < 0.02, y.Close)
    k = y["Adj Close"] / y.Close
    inizio = int(sedute.searchsorted(pd.Timestamp("2016-01-04")))
    print("SPY senza asta usata: aperture", int((so != s.ap).iloc[inizio:].sum()), "chiusure", int((sc != s.ch).iloc[inizio:].sum()))
    S = dict(o=(so * k).to_numpy(), c=(sc * k).to_numpy(), o_r=so.to_numpy(), c_r=sc.to_numpy())
    return y, sedute, inizio, B, d, S


def commissione(n, valore, vendita):
    return 0.0043 * n + ((20.60e-6 * valore + min(0.000166 * n, 8.30)) if vendita else 0.0)


def conto(d, ver, ctx, lato=None, prestito=0.03, extra=0.0, solo_facili=False, dettagli=False):
    y, sedute, inizio, B, _, S, cont, ordini = ctx
    e = d[d.ver == ver].copy()
    if lato is not None: e["lato"] = lato
    e["forza"] = np.where(ordini, -e.seg.abs(), 0) if ordini else np.where(e.lato == 1, e.seg, -e.seg)
    base = 0.0005 if ver == "V2" else 0.0
    giorni = {i: g.sort_values("forza", kind="stable").to_dict("records") for i, g in e.groupby("i_in")}
    E, aperte, H, sc_prima = CAPITALE, [], 0.0, None
    lunghi, corti = 0.0, 0.0
    serie, T, G = [], [], []
    salti = dict(regola201=0, doppia=0, pieno=0, sopra_quota=0, senza_barra=0, non_facile=0)
    for i in range(inizio, len(sedute)):
        E0 = E
        costi = dict(commissioni=0.0, scarto=0.0, prestito=0.0, debito=0.0); interessi = 0.0; pnl = 0.0
        if i > inizio:
            notti = (sedute[i] - sedute[i - 1]).days
            costi["prestito"] = prestito / 360 * notti * corti
            costi["debito"] = 0.0675 / 360 * notti * max(0.0, lunghi - E0)
            interessi = cont[i - inizio] * max(0.0, E0 - lunghi)
        for q in aperte:
            o = B[q["col"]][0, i]
            if not np.isnan(o): pnl += q["lato"] * q["V0"] * (o - q["ult"]) / q["e0"]; q["ult"] = o
        if H: g = S["o"][i] / sc_prima - 1; pnl += H * g; H *= 1 + g

        def copri(dove):
            nonlocal H
            nuovo = -sum(q["lato"] * q["V0"] * q["ult"] / q["e0"] for q in aperte)
            delta = nuovo - H
            if delta: costi["commissioni"] += commissione(abs(delta) / S[dove][i], abs(delta), delta < 0)
            H = nuovo

        entrate = 0
        for c in giorni.get(i, ()):
            s = c["lato"]
            if s == -1 and c["ieri"] <= -0.10: salti["regola201"] += 1; continue
            if s == -1 and solo_facili and not c["facile"]: salti["non_facile"] += 1; continue
            if any(q["col"] == c["col"] for q in aperte): salti["doppia"] += 1; continue
            stesso = [q for q in aperte if q["lato"] == s]
            spazio = E0 - sum(q["V0"] * q["ult"] / q["e0"] for q in stesso)
            meta = min(QUOTA * E0, spazio)
            if len(stesso) >= POSTI or meta < 0.01 * E0: salti["pieno"] += 1; continue
            if not (c["ap_adj"] > 0): salti["senza_barra"] += 1; continue
            n = meta / c["c_prima"]
            if s == -1: n = math.floor(n)
            if n <= 0: salti["sopra_quota"] += 1; continue
            V0 = n * c["ap_grezzo"]
            cm = commissione(n, V0, s == -1); sl = V0 * (base + extra + (0.0005 if c["ap_ripiego"] else 0.0))
            costi["commissioni"] += cm; costi["scarto"] += sl
            aperte.append(dict(c, V0=V0, e0=c["ap_adj"], ult=c["ap_adj"], n=n, costo=cm + sl, E0=E0)); entrate += 1
        if entrate: copri("o_r")
        for q in aperte:
            p = q["ch_adj"] if q["i_out"] == i else B[q["col"]][1, i]
            if not np.isnan(p): pnl += q["lato"] * q["V0"] * (p - q["ult"]) / q["e0"]; q["ult"] = p
        if H: g = S["c"][i] / S["o"][i] - 1; pnl += H * g; H *= 1 + g
        fuori = [q for q in aperte if q["i_out"] == i]
        for q in fuori:
            val = q["V0"] * q["ult"] / q["e0"]
            cm = commissione(val / q["ch_grezzo"], val, q["lato"] == 1); sl = val * (base + extra + (0.0005 if q["ch_ripiego"] else 0.0))
            costi["commissioni"] += cm; costi["scarto"] += sl
            T.append((i, q["lato"], q["lato"] * (q["ch_adj"] / q["e0"] - 1), q["lato"] * q["V0"] * (q["ch_adj"] / q["e0"] - 1) - q["costo"] - cm - sl,
                      q["V0"] / q["E0"], q["simbolo"], sedute[q["i_in"]], bool(q["centro"]), bool(q["ap_ripiego"] or q["ch_ripiego"]), bool(q["senza_uscita"])))
        if fuori:
            aperte = [q for q in aperte if q["i_out"] != i]
            copri("c_r")
        E = E0 + pnl + interessi - sum(costi.values())
        assert E > 0
        sc_prima = S["c"][i]
        vl = [(q["lato"], q["V0"] * q["ult"] / q["e0"], q) for q in aperte]
        L = sum(v for s, v, _ in vl if s == 1); C = sum(v for s, v, _ in vl if s == -1)
        lunghi, corti = L + max(H, 0.0), C + max(-H, 0.0)
        margine = 0.25 * L + 0.30 * abs(H)
        for s, v, q in vl:
            if s == -1:
                sh = v / B[q["col"]][2, i] if B[q["col"]][2, i] > 0 else q["n"]; px = v / sh
                margine += max(2.5 * sh, v) if px < 5 else max(5 * sh, 0.30 * v)
        serie.append(E / E0 - 1)
        G.append((L / E, C / E, H / E, (L + C + abs(H)) / E, E < margine, interessi / E0, *(costi[k] / E0 for k in costi), *costi.values(), interessi, len(aperte)))
    idx = sedute[inizio:]
    r = pd.Series(serie, index=idx)
    if not dettagli: return r
    G = pd.DataFrame(G, index=idx, columns=["lunghi", "corti", "spy", "lordo", "sotto_margine", "r_int", "r_comm", "r_scarto", "r_prest", "r_deb", "d_comm", "d_scarto", "d_prest", "d_deb", "d_int", "n"])
    T = pd.DataFrame(T, columns=["i", "lato", "ret", "pnl", "peso", "simbolo", "entrata", "R_dentro", "ripiego", "senza_uscita"])
    return r, T, G, salti


def composto(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    q = np.cumprod(1 + x.to_numpy()); return float((q / np.maximum.accumulate(np.maximum(q, 1.0)) - 1).min())


def esami(r, spy, c, sh, shd):
    """sh, shd: gli Sharpe delle tre versioni (oltre i contanti; della differenza con lo SPY)."""
    E = X.esame(r, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
    D = X.esame(r - spy, sharpe_versioni=shd, n_versioni=3)
    iv, m, n = E["in_vigore"], E["misure"], len(r)
    neff = min(iv["giorni_efficaci"], n)
    ms = E["confronto_spy"]["misure"]
    p1 = E["confronto_spy"]["probabilita_di_battere_lo_spy"]
    out = dict(annuo=composto(r), discesa=discesa(r), spy_annuo=composto(spy), spy_discesa=discesa(spy), sharpe_oltre=m["sharpe"], spy_sharpe_oltre=ms["sharpe"],
               sharpe_semplice=X.sharpe(r), spy_sharpe_semplice=X.sharpe(spy), volatilita=m["volatilita"], p_sharpe=p1,
               p_sharpe_giorni_veri=X.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
               p_differenza=D["esame"]["sconto"]["probabilita"], p_esame=E["esame"]["sconto"]["probabilita"], t=iv["t_robusto"],
               t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252), giorni_efficaci=iv["giorni_efficaci"], giorni=n)
    out["criterio"] = bool(out["annuo"] > out["spy_annuo"] and out["discesa"] >= out["spy_discesa"])
    g = giudizio(E)
    out["esame"], out["anni_in_perdita"] = g["scritta"], g["anni_in_perdita"]
    a = (1 + r).groupby(r.index.year).prod() - 1; k = (1 + c).groupby(c.index.year).prod() - 1; s = (1 + spy).groupby(spy.index.year).prod() - 1
    out["anni_in_perdita_composto"] = [int(x) for x in a.index if a[x] <= k[x]]
    out["anni"] = {int(x): [float(a[x]), float(s[x]), float(k[x]), E["per_anno"][x]] for x in a.index}
    return out


def registra(ver, stato, m=None, nota=""):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_universale versione stato seme operazioni annuo discesa sharpe_oltre_contanti spy_annuo spy_discesa p_sharpe p_differenza t criterio esame nota".split())
        v = [m.get(k, "") for k in "operazioni annuo discesa sharpe_oltre spy_annuo spy_discesa p_sharpe p_differenza t criterio esame".split()] if m else [""] * 11
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), ver, stato, SEME, *v, nota])


def main():
    y, sedute, inizio, B, d, S = carica()
    idx = sedute[inizio:]
    c = contanti_giornalieri(idx)
    spy = y["Adj Close"].pct_change().loc[idx]
    ctx = (y, sedute, inizio, B, d, S, c.to_numpy(), False)
    V = ("V1", "V2", "V3")
    R = {v: conto(d, v, ctx, dettagli=True) for v in V}
    sh = [X.sharpe(R[v][0] - c) for v in V]; shd = [X.sharpe(R[v][0] - spy) for v in V]
    out = {}
    for k, v in enumerate(V):
        r, T, G, salti = R[v]
        m = esami(r, spy, c, sh, shd)
        anni = len(r) / 252
        corto = G.corti - (-G.spy).clip(lower=0) * 0                      # corti = soli titoli
        m.update(operazioni=len(T), comprate=int((T.lato == 1).sum()), vendute=int((T.lato == -1).sum()), salti=salti,
                 media_op={"comprate": float(T.ret[T.lato == 1].mean()), "vendute": float(T.ret[T.lato == -1].mean())},
                 spese_anno={n: float(G["r_" + n].sum() / anni) for n in ("comm", "scarto", "prest", "deb", "int")},
                 spese_dollari={n: float(G["d_" + n].sum()) for n in ("comm", "scarto", "prest", "deb", "int")},
                 comprato_medio=float(G.lunghi.mean()), venduto_medio=float(corto.mean()), spy_medio=float(G.spy.mean()), lordo_max=float(G.lordo.max()),
                 venduto_nei_giorni_con_posizioni=float(G.corti[G.n > 0].mean()), comprato_nei_giorni_con_posizioni=float(G.lunghi[G.n > 0].mean()),
                 giorni_senza_posizioni=float((G.n == 0).mean()), giorni_sotto_margine=int(G.sotto_margine.sum()), finale=float(10000 * np.prod(1 + r)),
                 R_dentro_operazioni=float(T.R_dentro.mean()), con_barra=int(T.ripiego.sum()), senza_barra_uscita=int(T.senza_uscita.sum()),
                 oltre_50=int((T.ret.abs() > 0.5).sum()), estremi=[(s, str(g.date()), int(l), round(float(x), 3)) for x, s, g, l in T.assign(a=T.ret.abs()).nlargest(5, "a")[["ret", "simbolo", "entrata", "lato"]].itertuples(index=False)],
                 pnl_lato={"comprate": float(T.pnl[T.lato == 1].sum()), "vendute": float(T.pnl[T.lato == -1].sum())},
                 op_anno={int(a): [int(len(x)), float(x.ret[x.lato == 1].mean()), float(x.ret[x.lato == -1].mean())] for a, x in T.groupby(T.entrata.dt.year)},
                 corr_spy=float(r.corr(spy)))
        # rimescolato: lati assegnati a caso fra i candidati dello stesso giorno
        rng = np.random.default_rng(SEME)
        e = d[d.ver == v]
        gruppi = list(e.groupby("i_in").indices.values()); base = e.lato.to_numpy()
        passa, rend = 0, []
        for _ in range(100):
            lato = base.copy()
            for g in gruppi: lato[g] = rng.permutation(base[g])
            x = conto(d, v, ctx[:-1] + (True,), lato=lato)
            rend.append(composto(x)); passa += composto(x) > composto(spy) and discesa(x) >= discesa(spy)
        m["rimescolato"] = dict(passa=int(passa), media=float(np.mean(rend)), minimo=float(min(rend)), massimo=float(max(rend)), battuti=int(sum(m["annuo"] > x for x in rend)))
        out[v] = m
        registra(v, "eseguita", m, f"rimescolato passa {passa}/100")
        info = {}
        for nome, par in (("prestito_0", dict(prestito=0.0)), ("prestito_15", dict(prestito=0.15)), ("senza_non_facili", dict(solo_facili=True)), ("scarto_0.05", dict(extra=0.0005))):
            x, Ti, _, _ = conto(d, v, ctx, dettagli=True, **par)
            a, b = list(sh), list(shd); a[k], b[k] = X.sharpe(x - c), X.sharpe(x - spy)
            mi = esami(x, spy, c, a, b); mi["operazioni"] = len(Ti); info[nome] = mi
            registra(v + " " + nome, "informazione", mi)
        m["informazione"] = info
        print(v, "op", len(T), "annuo", round(m["annuo"], 4), "spy", round(m["spy_annuo"], 4), "discesa", round(m["discesa"], 3), "p", round(m["p_sharpe"], 3), round(m["p_differenza"], 3),
              "t", round(m["t"], 2), "rim", passa, m["criterio"], flush=True)
        print(v, m["esame"])
    (QUI / "numeri.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    try: main()
    except Exception as errore:
        registra("tutte", "errore", nota=repr(errore)[:200]); raise
