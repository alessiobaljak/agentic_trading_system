"""Prova 274: il conto da 10.000 $, l'esame e il segnale rimescolato. Uso: python3 -m stock.ricerca.prova_274.prova [giri]"""
import contextlib, io, json, math, sys, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import giudizio as GZ
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_274 import membri as M, pannello as P
from stock.ricerca.prova_274.aste_scarica import giorni_di_ribilancio

QUI = Path(__file__).parent
CAPITALE, FINE = 10000.0, pd.Timestamp("2024-12-31")
SEC, FINRA, FINRA_MAX, REGISTRO, ASTA = 20.60e-6, 0.000166, 8.30, 0.000003, 0.0043
FUORI_ASTA, SCARTO_SPY = 0.0005, 0.0002


def fondo(nome):
    d = pd.read_csv(P.D / f"{nome}.csv", index_col=0, parse_dates=True)
    d = d[d.index <= FINE]
    return d.Open * d["Adj Close"] / d.Close, d["Adj Close"], d.Open


class Mercato:
    def __init__(self, p, cols, G):
        x = p[p.col.isin(cols) & (p.g >= "2016-04-01") & (p.g <= FINE)]
        giorni = pd.DatetimeIndex(np.sort(p.g[(p.g >= "2016-04-01") & (p.g <= FINE)].unique()))
        self.giorni = giorni[giorni >= min(G.values())]
        t = {k: x.pivot(index="g", columns="col", values=k).reindex(index=self.giorni) for k in ("o_a", "c_a", "c_r")}
        col = list(t["c_a"].columns)
        so, sc, sr = (s.reindex(self.giorni) for s in fondo("SPY"))
        assert so.notna().all() and sc.notna().all(), "buchi in SPY"
        self.col = col + ["SPY"]
        self.i = {c: j for j, c in enumerate(self.col)}
        O = np.column_stack([t["o_a"].to_numpy(float), so.to_numpy()])
        C = np.column_stack([t["c_a"].to_numpy(float), sc.to_numpy()])
        CR = np.column_stack([t["c_r"].to_numpy(float), (sr * 1.0).to_numpy()])
        CR[:, -1] = sr.to_numpy() * sc.to_numpy() / sc.to_numpy()
        self.barra = np.isfinite(C) & np.isfinite(O) & (O > 0) & (C > 0)
        self.C = pd.DataFrame(C).ffill().to_numpy()
        fattore = np.where(self.barra, C / CR, np.nan)
        fattore[:, -1] = sc.to_numpy() / pd.read_csv(P.D / "SPY.csv", index_col=0, parse_dates=True).Close.reindex(self.giorni).to_numpy()
        self.fattore = pd.DataFrame(fattore).ffill().to_numpy()
        # prezzo di scambio ai ribilanci: asta d'apertura, altrimenti apertura della barra con lo scarto
        A = pd.read_parquet(P.C / "aste.parquet"); A["g"] = pd.to_datetime(A.g)
        A = A.drop_duplicates(["g", "sim"]).pivot(index="g", columns="sim", values="ap").reindex(index=self.giorni)
        simbolo = x.drop_duplicates("col").set_index("col").sim
        ap = np.full_like(O, np.nan)
        for j, c in enumerate(col):
            if simbolo[c] in A.columns:
                ap[:, j] = A[simbolo[c]].to_numpy(float) * fattore[:, j]
        with np.errstate(invalid="ignore"):
            buona = self.barra & np.isfinite(ap) & (np.abs(ap / O - 1) <= .05)
        self.prezzo = np.where(buona, ap, O)
        self.scarto = np.where(buona, 0.0, FUORI_ASTA)
        self.scarto[:, -1] = SCARTO_SPY
        self.buona = buona
        # ultima barra di chi smette prima della fine
        ultima = np.zeros_like(self.barra)
        for j in range(len(col)):
            k = np.flatnonzero(self.barra[:, j])
            if len(k) and self.giorni[k[-1]] < FINE:
                ultima[k[-1], j] = True
        self.ultima = ultima
        self.cont = contanti_giornalieri(self.giorni).to_numpy()


def spese(delta, grezzo, scarto):
    """delta in dollari (positivo = acquisto); grezzo = prezzo non corretto. Vettori."""
    az = np.abs(delta) / grezzo
    vende = np.minimum(delta, 0) < 0
    return (az * (ASTA + REGISTRO) + np.where(vende, np.abs(delta) * SEC + np.minimum(az * FINRA, FINRA_MAX) * (az > 0), 0.0)
            + np.abs(delta) * scarto)


def conto(mk, pesi, G):
    """pesi: {mese: {col: peso}}. Rende la serie giornaliera dei rendimenti e i conteggi."""
    N = len(mk.col)
    u, cassa, prima = np.zeros(N), CAPITALE, CAPITALE
    quando = {g: m for m, g in G.items()}
    R, st = [], {"spese": [], "scambiato": [], "scambi": 0, "fuori_asta": 0, "senza_barra": 0, "uscite": 0, "estremi": []}
    for t, g in enumerate(mk.giorni):
        cassa *= 1 + mk.cont[t]
        if g in quando:
            w = np.zeros(N)
            for c, v in pesi[quando[g]].items():
                w[mk.i[c]] = v
            b = mk.barra[t]
            pr = np.where(b, mk.prezzo[t], mk.C[t - 1] if t else np.nan)
            pr = np.nan_to_num(pr)
            ha = u > 0
            valore = u * pr
            totale = cassa + valore.sum()
            muovi = b & (ha | (w > 0))
            st["senza_barra"] += int((~b & (w > 0)).sum())
            idx = np.flatnonzero(muovi)
            grezzo = pr[idx] / mk.fattore[t, idx]
            costo = 0.0
            for _ in range(2):
                delta = w[idx] * (totale - costo) - valore[idx]
                sp = spese(delta, grezzo, mk.scarto[t, idx])
                costo = float(sp.sum())
            u[idx] = w[idx] * (totale - costo) / pr[idx]
            cassa += -delta.sum() - costo
            st["spese"].append(costo / totale); st["scambiato"].append(float(np.abs(delta).sum()) / totale)
            st["scambi"] += int((np.abs(delta) > .01).sum()); st["fuori_asta"] += int((~mk.buona[t, idx[idx < N - 1]] & (np.abs(delta[idx < N - 1]) > .01)).sum())
        chiusura = np.nan_to_num(mk.C[t])
        esce = np.flatnonzero(mk.ultima[t] & (u > 0))
        if len(esce):
            v = u[esce] * chiusura[esce]
            sp = spese(-v, chiusura[esce] / mk.fattore[t, esce], np.full(len(esce), FUORI_ASTA))
            cassa += float(v.sum() - sp.sum()); u[esce] = 0.0; st["uscite"] += len(esce)
        if t and (u > 0).any():
            h = np.flatnonzero(u > 0)
            with np.errstate(invalid="ignore", divide="ignore"):
                r = mk.C[t, h] / mk.C[t - 1, h] - 1
            st["estremi"] += [(str(g.date()), mk.col[j], round(float(x), 2)) for j, x in zip(h, r) if x > 1.5 or x < -.7]
        ora = cassa + float((u * chiusura).sum())
        R.append(ora / prima - 1); prima = ora
    return pd.Series(R, index=mk.giorni), st


def pesi_da(M_):
    out = {}
    for m, x in M_.groupby("mese"):
        n = len(x); w = 1.0 / max(n, 30)
        d = {c: w for c in x.col}
        if n < 30:
            d["SPY"] = 1.0 - w * n
        out[m] = d
    return out


def discesa(r):
    eq = np.cumprod(1 + r.to_numpy())
    return float((eq / np.maximum.accumulate(np.maximum(eq, 1.0)) - 1).min())


def base(r, c):
    eq = float(np.prod(1 + r))
    return {"giorni": len(r), "totale": eq - 1, "annuo": eq ** (252 / len(r)) - 1, "discesa": discesa(r), "sharpe_oltre_contanti": E.sharpe(r - c),
            "conto_finale": CAPITALE * eq}


def anni_composti(r, c):
    return {int(a): float(np.prod(1 + x) - np.prod(1 + c[x.index])) for a, x in r.groupby(r.index.year)}


def main(giri):
    p, _ = P.pannello()
    G = giorni_di_ribilancio(p)
    T = {n: pd.read_parquet(P.C / f"{n}.parquet") for n in ("membri_V1", "membri_V2", "rimescolabili")}
    for x in T.values():
        x["mese"] = pd.PeriodIndex(x.mese, freq="M")
    cols = set().union(*(set(x.col) for x in T.values()))
    mk = Mercato(p, cols, G)
    g = mk.giorni
    so, sc, _ = fondo("SPY"); qo, qc, _ = fondo("QQQ")
    def tieni(o, c):
        s = c.reindex(g).pct_change(); s.iloc[0] = c[g[0]] / o[g[0]] - 1; return s
    spy, qqq = tieni(so, sc), tieni(qo, qc)
    cont = pd.Series(mk.cont, index=g)
    ser, stat = {}, {}
    for v in ("V1", "V2"):
        ser[v], stat[v] = conto(mk, pesi_da(T[f"membri_{v}"]), G)
    pd.DataFrame({**ser, "SPY": spy, "QQQ": qqq, "contanti": cont}).to_csv(QUI / "serie.csv")
    sh = [E.sharpe(ser[v] - cont) for v in ser]
    shd = [E.sharpe(ser[v] - spy) for v in ser]
    out = {"SPY": base(spy, cont), "QQQ": base(qqq, cont), "anni_SPY": anni_composti(spy, cont)}
    for v, r in ser.items():
        es = E.esame(r, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=2)
        ed = E.esame(r - spy, sharpe_versioni=shd, n_versioni=2)
        x = r - cont; n = len(x); iv = es["in_vigore"]; m = es["misure"]; ne = min(iv["giorni_efficaci"], n)
        st = stat[v]
        anni = anni_composti(r, cont)
        out[v] = {**base(r, cont), "piu_dello_spy_con_discesa_non_peggiore": bool(np.prod(1 + r) > np.prod(1 + spy) and discesa(r) >= discesa(spy)),
                  "p_sharpe_sopra_spy": es["confronto_spy"]["probabilita_di_battere_lo_spy"],
                  "p_sharpe_sopra_spy_giorni_veri": E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=es["confronto_spy"]["misure"]["sharpe"]),
                  "p_differenza_con_sconto": ed["esame"]["sconto"]["probabilita"], "sharpe_differenza": E.sharpe(r - spy),
                  "esame": es["esame"], "giudizio": GZ.giudizio(es)["scritta"], "giorni_efficaci": iv["giorni_efficaci"], "giorni": n,
                  "t_robusto": iv["t_robusto"], "t_giorni_veri": m["sharpe"] * math.sqrt(ne / 252), "probabilita": es["esame"]["sconto"]["probabilita"],
                  "probabilita_senza_sconto": iv["probabilita"], "probabilita_senza_sconto_giorni_veri": E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]),
                  "anni_somma": es["per_anno"], "anni_composto_oltre": anni, "anni_conto": es["per_anno_composto"],
                  "spese_annue": float(np.sum(st["spese"]) / (n / 252)), "giro_annuo": float(np.sum(st["scambiato"]) / (n / 252)),
                  "scambi": st["scambi"], "fuori_asta": st["fuori_asta"], "senza_barra": st["senza_barra"], "uscite": st["uscite"], "estremi": st["estremi"]}
    # segnale rimescolato
    R = T["rimescolabili"]; conta = T["membri_V1"].groupby("mese").size()
    pool = {m: x.col.to_numpy() for m, x in R.sort_values(["mese", "col"]).groupby("mese")}
    passa, tot, dd = 0, [], []
    for seme in range(giri):
        rng = np.random.default_rng(seme)
        pesi = {}
        for m in sorted(G):
            n = int(conta[m]); scelti = rng.choice(pool[m], size=min(n, len(pool[m])), replace=False)
            w = 1.0 / max(len(scelti), 30); d = {c: w for c in scelti}
            if len(scelti) < 30:
                d["SPY"] = 1.0 - w * len(scelti)
            pesi[m] = d
        r, _ = conto(mk, pesi, G)
        t, k = float(np.prod(1 + r)) - 1, discesa(r)
        tot.append(t); dd.append(k); passa += bool(t > out["SPY"]["totale"] and k >= out["SPY"]["discesa"])
    if giri:
        q = lambda a: [float(np.quantile(a, x)) for x in (0, .5, .95, 1)]
        out["rimescolato"] = {"giri": giri, "passano": passa, "totale_min_mediana_95_max": q(tot), "discesa_min_mediana_95_max": q(dd),
                              "giri_con_rendimento_sopra_V1": int(sum(t >= out["V1"]["totale"] for t in tot))}
    (QUI / "esiti.json").write_text(json.dumps(out, indent=1, default=str))
    for k in ("SPY", "QQQ", "V1", "V2"):
        o = out[k]
        print(f"{k}: tot {o['totale']:.1%} annuo {o['annuo']:.2%} discesa {o['discesa']:.1%} sharpe {o['sharpe_oltre_contanti']:.2f} finale {o['conto_finale']:.0f}")
    for v in ser:
        o = out[v]
        print(f"{v}: pSh {o['p_sharpe_sopra_spy']:.2f}/{o['p_sharpe_sopra_spy_giorni_veri']:.2f} pDiff {o['p_differenza_con_sconto']:.2f} t {o['t_robusto']:.2f}/{o['t_giorni_veri']:.2f} p {o['probabilita']:.2f} eff {o['giorni_efficaci']}/{o['giorni']}")
        print(v, o["giudizio"], "| anni composti<=0:", [a for a, x in o["anni_composto_oltre"].items() if x <= 0])
        print(v, f"spese {o['spese_annue']:.2%} giro {o['giro_annuo']:.2f} fuori asta {o['fuori_asta']}/{o['scambi']} uscite {o['uscite']} estremi {len(o['estremi'])} senza barra {o['senza_barra']}")
    if giri:
        print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
