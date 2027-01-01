"""Prova 336: il conto giorno per giorno (tutto alle aste di chiusura), l'esame e il rimescolato. Seme 336. Uso: python3 -m stock.ricerca.prova_336.conto
Dopo `segnali candidati | aste | calo`. Scrive varianti.csv (in sola aggiunta) e numeri.json. Le letture sono in AMBIGUITA.md."""
import csv, json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as X
from stock.ricerca.prova_336.segnali import CASA, DATI, TMP, spy_yahoo

QUI = Path(__file__).parent
CAPITALE, SEME = 10_000.0, 336
VERSIONI = dict(V1=("P", "q10", "q90", 0.10, 10), V2=("P", "q20", "q80", 0.05, 20), V3=("R", "q10", "q90", 0.10, 10))
warnings.filterwarnings("ignore", message="esame senza lo sconto")


def carica():
    y = spy_yahoo(); sedute = y.index; n = len(sedute)
    d = pd.read_parquet(CASA / "candidati.parquet")
    p = pd.read_parquet(TMP / "prezzi.parquet")
    p = p[p.col.isin(set(d.col))]
    pos = pd.Series(np.arange(n), index=sedute)
    B = {}
    for col, x in p.groupby("col", sort=False):
        i = pos.reindex(x.data).to_numpy().astype(int)
        m = np.full((2, n), np.nan); m[0, i], m[1, i] = x.c_a, x.c_r
        B[col] = m
    A = pd.read_parquet(CASA / "aste.parquet")
    A = {(c, int(pos[g])): v for c, g, v in zip(A.col, A.g, A.ch)}
    for q, i_col in (("in", "i_in"), ("out", "i_out")):
        grezzo, adj, ripiego, senza = [], [], [], []
        for col, i in zip(d.col, d[i_col]):
            m = B[col]; v = A.get((col, i)); bar = not np.isnan(m[1, i]); j = i
            if not bar:
                if q == "in": grezzo.append(np.nan); adj.append(np.nan); ripiego.append(False); senza.append(True); continue
                j = np.flatnonzero(~np.isnan(m[1, : i + 1]))[-1]         # niente barra il giorno dell'uscita: ultimo prezzo noto
                v = None
            g = m[1, j] if v is None else v
            grezzo.append(g); adj.append(g * m[0, j] / m[1, j]); ripiego.append(v is None); senza.append(not bar)
        d[q + "_grezzo"], d[q + "_adj"], d[q + "_ripiego"], d[q + "_senza"] = grezzo, adj, ripiego, senza
    prima, ieri = [], []
    for col, i in zip(d.col, d.i_in):
        m = B[col]; noti = np.flatnonzero(~np.isnan(m[0, :i])); j = noti[-1]
        f = m[1, i] / m[0, i] if not np.isnan(m[1, i]) else m[1, j] / m[0, j]
        prima.append(m[0, j] * f)                                        # chiusura di prima, in azioni del giorno di entrata
        ieri.append(m[0, i - 1] / m[0, i - 2] - 1)
    d["c_prima"], d["ieri"] = prima, ieri
    K = pd.read_parquet(CASA / "calo.parquet")[["col", "i_in", "calo_minimo", "calo1545"]].drop_duplicates(["col", "i_in"])
    d = d.merge(K, on=["col", "i_in"], how="left")
    d["blocco"] = (d.ieri <= -0.10) | (d.calo1545 <= -0.10)
    facili = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").facile_prestito.astype(str)
    d["facile"] = d.simbolo.map(facili).eq("True")
    s = pd.read_parquet(CASA / "aste_spy.parquet").set_index("g").reindex(sedute)
    sc = s.ch.where((s.ch / y.Close - 1).abs() < 0.02, y.Close)
    inizio = int(sedute.searchsorted(pd.Timestamp("2016-01-04")))
    print("SPY: chiusure senza asta usata", int((sc != s.ch).iloc[inizio:].sum()))
    S = dict(c=(sc * y["Adj Close"] / y.Close).to_numpy(), c_r=sc.to_numpy())
    return y, sedute, inizio, B, d, S


def lati(e, ver, seg=None):
    _, lo, hi, _, _ = VERSIONI[ver]
    s = e.seg.to_numpy() if seg is None else seg
    lato = np.where(s < e[lo].to_numpy(), 1, np.where(s > e[hi].to_numpy(), -1, 0))
    return e.assign(lato=lato, forza=np.where(lato == 1, s, -s))


def commissione(n, valore, vendita):
    return 0.0043 * n + ((20.60e-6 * valore + min(0.000166 * n, 8.30)) if vendita else 0.0)


def conto(e, ver, ctx, prestito=0.03, extra=0.0, solo_facili=False, compensato=False, dettagli=False):
    """e: i casi della versione con la colonna lato."""
    sedute, inizio, B, S, cont = ctx
    _, _, _, QUOTA, POSTI = VERSIONI[ver]
    e = e[e.lato != 0].sort_values(["i_in", "forza"], kind="stable")
    giorni = {}
    for c in e.to_dict("records"): giorni.setdefault(c["i_in"], []).append(c)
    E, aperte, H = CAPITALE, [], 0.0
    lunghi = corti = 0.0
    serie, T, G = [], [], []
    salti = dict(regola201=0, doppia=0, pieno=0, sopra_quota=0, senza_barra=0, non_facile=0)
    for i in range(inizio, len(sedute)):
        E0 = E; costi = dict(commissioni=0.0, scarto=0.0, prestito=0.0, debito=0.0); interessi = pnl = 0.0
        if i > inizio:
            notti = (sedute[i] - sedute[i - 1]).days
            costi["prestito"] = prestito / 360 * notti * corti
            costi["debito"] = 0.0675 / 360 * notti * max(0.0, lunghi - E0 - (corti if compensato else 0.0))
            interessi = cont[i - inizio] * max(0.0, E0 - lunghi)
        if H: g = S["c"][i] / S["c"][i - 1] - 1; pnl += H * g; H *= 1 + g
        evento, resta = False, []
        for q in aperte:
            p = q["out_adj"] if q["i_out"] == i else B[q["col"]][0, i]
            if not np.isnan(p): pnl += q["lato"] * q["V0"] * (p - q["ult"]) / q["e0"]; q["ult"] = p
            if q["i_out"] != i: resta.append(q); continue
            evento = True
            val = q["V0"] * q["ult"] / q["e0"]
            cm = commissione(val / q["out_grezzo"], val, q["lato"] == 1); sl = val * (extra + (0.0005 if q["out_ripiego"] else 0.0))
            costi["commissioni"] += cm; costi["scarto"] += sl
            ret = q["lato"] * (q["out_adj"] / q["e0"] - 1)
            T.append((q["lato"], ret, q["V0"] * ret - q["costo"] - cm - sl, q["V0"] / q["E0"], q["simbolo"], sedute[q["i_in"]], bool(q["centro"]),
                      bool(q["in_ripiego"] or q["out_ripiego"]), bool(q["out_senza"]), bool(q["lato"] == -1 and q["calo_minimo"] <= -0.10)))
        aperte = resta
        for c in giorni.get(i, ()):
            s = c["lato"]
            if s == -1 and c["blocco"]: salti["regola201"] += 1; continue
            if s == -1 and solo_facili and not c["facile"]: salti["non_facile"] += 1; continue
            if any(q["col"] == c["col"] or q["cik"] == c["cik"] for q in aperte): salti["doppia"] += 1; continue
            stesso = [q for q in aperte if q["lato"] == s]
            spazio = E0 - sum(q["V0"] * q["ult"] / q["e0"] for q in stesso)
            meta = min(QUOTA * E0, spazio)
            if len(stesso) >= POSTI or meta < 0.01 * E0: salti["pieno"] += 1; continue
            if not (c["in_adj"] > 0): salti["senza_barra"] += 1; continue
            n = meta / c["c_prima"]
            if s == -1: n = math.floor(n)
            if n <= 0: salti["sopra_quota"] += 1; continue
            V0 = n * c["in_grezzo"]
            cm = commissione(n, V0, s == -1); sl = V0 * (extra + (0.0005 if c["in_ripiego"] else 0.0))
            costi["commissioni"] += cm; costi["scarto"] += sl; evento = True
            aperte.append(dict(c, V0=V0, e0=c["in_adj"], ult=c["in_adj"], costo=cm + sl, E0=E0))
        if evento:                                                       # copertura: la differenza con lo SPY all'asta
            nuovo = -sum(q["lato"] * q["V0"] * q["ult"] / q["e0"] for q in aperte)
            if nuovo < 0: nuovo = -math.floor(-nuovo / S["c_r"][i] + 1e-9) * S["c_r"][i]          # corto in azioni intere
            delta = nuovo - H
            if abs(delta) > 1e-6: costi["commissioni"] += commissione(abs(delta) / S["c_r"][i], abs(delta), delta < 0)
            H = nuovo
        E = E0 + pnl + interessi - sum(costi.values())
        assert E > 0
        vl = [(q["lato"], q["V0"] * q["ult"] / q["e0"], q) for q in aperte]
        L = sum(v for s, v, _ in vl if s == 1); C = sum(v for s, v, _ in vl if s == -1)
        lunghi, corti = L + max(H, 0.0), C + max(-H, 0.0)
        margine = 0.25 * L + 0.30 * abs(H)
        for s, v, q in vl:
            if s == -1:
                px = B[q["col"]][1, i]; px = px if px > 0 else q["in_grezzo"]; sh = v / px
                margine += max(2.5 * sh, v) if px < 5 else max(5 * sh, 0.30 * v)
        serie.append(E / E0 - 1)
        G.append((L / E, C / E, H / E, (L + C + abs(H)) / E, E < margine, len(aperte), interessi, *costi.values()))
    idx = sedute[inizio:]
    r = pd.Series(serie, index=idx)
    if not dettagli: return r
    G = pd.DataFrame(G, index=idx, columns=["lunghi", "corti", "spy", "lordo", "sotto_margine", "n", "d_int", "d_comm", "d_scarto", "d_prest", "d_deb"])
    T = pd.DataFrame(T, columns=["lato", "ret", "pnl", "peso", "simbolo", "entrata", "R_dentro", "ripiego", "senza_uscita", "toccato201"])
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
    out = dict(annuo=composto(r), discesa=discesa(r), spy_annuo=composto(spy), spy_discesa=discesa(spy), sharpe=X.sharpe(r), spy_sharpe=X.sharpe(spy),
               sharpe_oltre=m["sharpe"], spy_sharpe_oltre=ms["sharpe"], volatilita=m["volatilita"],
               p_sharpe=E["confronto_spy"]["probabilita_di_battere_lo_spy"],
               p_sharpe_giorni_veri=X.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], soglia_annua=ms["sharpe"]),
               p_differenza=D["esame"]["sconto"]["probabilita"], p_esame=E["esame"]["sconto"]["probabilita"], t=iv["t_robusto"],
               t_giorni_veri=m["sharpe"] * math.sqrt(neff / 252), t_65=E["controllo_65_ritardi"]["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=n)
    out["criterio"] = bool(out["annuo"] > out["spy_annuo"] and out["discesa"] >= out["spy_discesa"])
    g = giudizio(E)
    out["esame"], out["anni_in_perdita"] = g["scritta"], g["anni_in_perdita"]
    a = (1 + r).groupby(r.index.year).prod() - 1; k = (1 + c).groupby(c.index.year).prod() - 1; s = (1 + spy).groupby(spy.index.year).prod() - 1
    out["anni_in_perdita_composto"] = [int(x) for x in a.index if a[x] <= k[x]]
    out["anni"] = {int(x): [float(a[x]), float(s[x]), float(k[x]), E["per_anno"][x], discesa(r[r.index.year == x]), discesa(spy[spy.index.year == x])] for x in a.index}
    return out


def registra(ver, stato, m=None, nota=""):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    campi = "operazioni annuo discesa sharpe sharpe_oltre spy_annuo spy_discesa p_sharpe p_differenza t criterio esame".split()
    with f.open("a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow(["ora_universale", "versione", "stato", "seme", *campi, "nota"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), ver, stato, SEME, *([m.get(k, "") for k in campi] if m else [""] * len(campi)), nota])


def main():
    y, sedute, inizio, B, d, S = carica()
    idx = sedute[inizio:]
    c = contanti_giornalieri(idx)
    spy = y["Adj Close"].pct_change().loc[idx]
    ctx = (sedute, inizio, B, S, c.to_numpy())
    casi = {v: lati(d[d.tipo == VERSIONI[v][0]].reset_index(drop=True), v) for v in VERSIONI}
    R = {v: conto(casi[v], v, ctx, dettagli=True) for v in VERSIONI}
    sh = [X.sharpe(R[v][0] - c) for v in VERSIONI]; shd = [X.sharpe(R[v][0] - spy) for v in VERSIONI]
    out = {}
    pd.DataFrame({v: R[v][0] for v in VERSIONI} | {"spy": spy, "contanti": c}).to_csv(QUI / "serie.csv", float_format="%.8f")
    for k, v in enumerate(VERSIONI):
        r, T, G, salti = R[v]; e = casi[v]
        m = esami(r, spy, c, sh, shd)
        anni = len(r) / 252
        con = G.n > 0
        m.update(operazioni=len(T), comprate=int((T.lato == 1).sum()), vendute=int((T.lato == -1).sum()), salti=salti, candidati_estremi=int((e.lato != 0).sum()),
                 media_op={"comprate": float(T.ret[T.lato == 1].mean()), "vendute": float(T.ret[T.lato == -1].mean()), "tutte": float(T.ret.mean())},
                 spese_dollari={n: float(G["d_" + n].sum()) for n in ("comm", "scarto", "prest", "deb", "int")},
                 spese_anno={n: float((G["d_" + n] / (10000 * (1 + r).cumprod().shift(1, fill_value=1.0))).sum() / anni) for n in ("comm", "scarto", "prest", "deb", "int")},
                 comprato_medio=float(G.lunghi.mean()), venduto_medio=float(G.corti.mean()), comprato_con_posizioni=float(G.lunghi[con].mean()), venduto_con_posizioni=float(G.corti[con].mean()),
                 spy_medio=float(G.spy.mean()), spy_con_posizioni=float(G.spy[con].mean()), lordo_max=float(G.lordo.max()), giorni_oltre_200=int((G.lordo > 2.0).sum()),
                 giorni_senza_posizioni=float((~con).mean()), giorni_sotto_margine=int(G.sotto_margine.sum()), finale=float(10000 * np.prod(1 + r)), spy_finale=float(10000 * np.prod(1 + spy)),
                 R_dentro_operazioni=float(T.R_dentro.mean()), con_barra=int(T.ripiego.sum()), senza_barra_uscita=int(T.senza_uscita.sum()), vendute_con_minimo_sotto_10=int(T.toccato201.sum()),
                 oltre_50=int((T.ret.abs() > 0.5).sum()), estremi=[(t.simbolo, str(t.entrata.date()), int(t.lato), round(float(t.ret), 3)) for t in T.loc[T.ret.abs().nlargest(5).index].itertuples()],
                 pnl_lato={"comprate": float(T.pnl[T.lato == 1].sum()), "vendute": float(T.pnl[T.lato == -1].sum())},
                 op_anno={int(a): [int((x.lato == 1).sum()), int((x.lato == -1).sum()), float(x.ret[x.lato == 1].mean()), float(x.ret[x.lato == -1].mean())] for a, x in T.groupby(T.entrata.dt.year)},
                 corr_spy=float(r.corr(spy)))
        rng = np.random.default_rng(SEME)
        gruppi = list(e.groupby("i_in").indices.values()); base = e.seg.to_numpy()
        passa, rend, shr = 0, [], []
        for _ in range(100):
            seg = base.copy()
            for g in gruppi: seg[g] = rng.permutation(base[g])
            x = conto(lati(e, v, seg), v, ctx)
            rend.append(composto(x)); shr.append(X.sharpe(x - c)); passa += composto(x) > composto(spy) and discesa(x) >= discesa(spy)
        m["rimescolato"] = dict(passa=int(passa), media=float(np.mean(rend)), minimo=float(min(rend)), massimo=float(max(rend)), battuti=int(sum(m["annuo"] > x for x in rend)),
                                sharpe_medio=float(np.mean(shr)), casi_soli_nel_giorno=float(sum(len(g) == 1 for g in gruppi) / len(e)))
        out[v] = m
        registra(v, "eseguita", m, f"rimescolato passa {passa}/100")
        info = {}
        for nome, par in (("prestito_0", dict(prestito=0.0)), ("prestito_15", dict(prestito=0.15)), ("senza_non_facili", dict(solo_facili=True)),
                          ("scarto_0.05", dict(extra=0.0005)), ("debito_compensato", dict(compensato=True))):
            x, Ti, _, _ = conto(e, v, ctx, dettagli=True, **par)
            a, b = list(sh), list(shd); a[k], b[k] = X.sharpe(x - c), X.sharpe(x - spy)
            mi = esami(x, spy, c, a, b); mi["operazioni"] = len(Ti); info[nome] = mi
            registra(v + " " + nome, "informazione", mi)
        m["informazione"] = info
        print(v, "op", len(T), "annuo", round(m["annuo"], 4), "spy", round(m["spy_annuo"], 4), "disc", round(m["discesa"], 3), "p", round(m["p_sharpe"], 3), round(m["p_differenza"], 3),
              "t", round(m["t"], 2), "rim", passa, m["criterio"], flush=True)
        print(v, m["esame"])
    (QUI / "numeri.json").write_text(json.dumps(out, indent=1, default=str))


if __name__ == "__main__":
    try: main()
    except Exception as errore:
        registra("tutte", "errore", nota=repr(errore)[:200]); raise
