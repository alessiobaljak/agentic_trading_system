"""Il conto della prova 300: corti sulle società degli eventi, IWM comprato per lo stesso valore, costi di stock/README.md. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_300.conto   (dalla radice del repository)"""
import csv, json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd

QUI = Path(__file__).parent; sys.path.insert(0, str(QUI))
from candidati import Universo, P, DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie

SEME, FINE, TENUTA, MASSIMO, QUOTA, BASE = 300, pd.Timestamp("2024-12-31"), 50, 20, 0.05, 10000.0


def mercato():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    K = s.loc["2016-01-04":FINE].index
    i = pd.read_csv(DATI / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz", usecols=["ora", "Close"])
    i.index = pd.to_datetime(i.ora.str[:10]); iwm = i.Close.reindex(K)
    assert iwm.notna().all(), "buchi in IWM"
    return K, s.pct_change().reindex(K), iwm.to_numpy(float)


def prezzi(colonne, K):
    b = pd.read_parquet(DATI / "barre_complete.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "dollari"], filters=[("col", "in", sorted(colonne))])
    b = b[(b.dollari > 0) & (b.data <= FINE)]
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(K) for k in ("o_a", "c_a", "c_r")}
    del b
    R = pd.read_csv(ELENCO, keep_default_na=False); quali = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in T["c_a"].columns[[x.split("~")[0] == {"UTX": "RTX"}.get(s, s) for x in T["c_a"].columns]]:
            if T["c_r"].at[g, c] > 0:
                quali.setdefault(s, c)
    if quali:
        cc, oo = correggi(pd.DataFrame({s: T["c_a"][c] for s, c in quali.items()}), pd.DataFrame({s: T["o_a"][c] for s, c in quali.items()}))
        for s, c in quali.items():
            T["c_a"][c] = cc[s]
    for k in T:
        controlla_serie(T[k])
    ultima = {c: int(np.flatnonzero(T["c_a"][c].notna().to_numpy())[-1]) for c in T["c_a"].columns}
    return (T["c_a"].ffill().to_numpy(float), T["c_r"].to_numpy(float), T["c_r"].ffill().to_numpy(float),
            {c: n for n, c in enumerate(T["c_a"].columns)}, {n: ultima[c] for n, c in enumerate(T["c_a"].columns)})


class Dati:
    def __init__(self, colonne):
        self.K, self.spy, self.iwm = mercato()
        self.A, self.R, self.Rf, self.j, self.ultima = prezzi(colonne, self.K)
        self.cont = contanti_giornalieri(self.K).to_numpy(float)
        self.salto = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]
        t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
        self.difficili = set(t.simbolo[t.facile_prestito.astype(str) == "False"])
        self.colonna = {n: c for c, n in self.j.items()}


def segnali(D, ev):
    """ev: tabella con giorno (pubblicazione), col, cik, med. Entrata alla chiusura della prima seduta dopo il giorno."""
    S = {}
    pos = D.K.searchsorted(ev.giorno.to_numpy(), side="right")
    for t, r in zip(pos, ev.itertuples()):
        if t < len(D.K):
            S.setdefault(int(t), []).append((-r.med, D.j[r.col], r.cik, r.col))
    return {t: sorted(v) for t, v in S.items()}


def gira(D, S, prestito=0.03, scarto=0.0, dettaglio=False):
    T = len(D.K); eq = BASE; pos = []; q_iwm = 0; r = np.zeros(T)
    n_op = 0; spese = 0.0; interessi = 0.0; saltati = dict(pieno=0, gia=0, senza_prezzo=0, quota_zero=0); forzate = 0; difficili = 0; rendimenti = []

    def commissioni(n, valore, vende):
        c = (0.0043 + 0.000003) * n + scarto * valore
        if vende:
            c += 20.6e-6 * valore + min(0.000166 * n, 8.30)
        return c

    for t in range(T):
        prima = eq
        if t:
            corti = 0.0; base = 0.0; pnl = 0.0
            for p in pos:
                v = p["n"] * p["p0"] * D.A[t, p["j"]] / p["a0"]
                base += p["v"] * (math.ceil(p["n"] / 100) * 100 / p["n"] if p["dura"] else 1.0)
                pnl -= v - p["v"]; p["v"] = v
            iwm_ieri = q_iwm * D.iwm[t - 1]
            pnl += q_iwm * (D.iwm[t] - D.iwm[t - 1])
            fin = prestito * base * D.salto[t] / 365 + 0.0675 * max(iwm_ieri - prima, 0.0) * D.salto[t] / 360
            inc = D.cont[t] * max(prima - iwm_ieri, 0.0)
            eq += pnl - fin + inc; spese += fin; interessi += inc
        mosso = False

        def chiudi(p):
            nonlocal eq, spese, n_op, mosso
            c = commissioni(p["n"], p["v"], False); eq -= c; spese += c; n_op += 1; mosso = True
            rendimenti.append((D.K[p["t0"]], D.K[t], D.colonna[p["j"]], p["v"] / (p["n"] * p["p0"]) - 1, D.iwm[t] / D.iwm[p["t0"]] - 1))
            pos.remove(p)

        for p in list(pos):
            u = D.ultima[p["j"]]
            if t - p["t0"] >= TENUTA or (t >= u and u < T - 1):
                chiudi(p)
        for _, j, cik, col in S.get(t, []):
            if any(p["j"] == j or p["cik"] == cik for p in pos):
                saltati["gia"] += 1; continue
            if len(pos) >= MASSIMO:
                saltati["pieno"] += 1; continue
            px = D.R[t, j]
            if not px > 0 or (t >= D.ultima[j] and t < T - 1):
                saltati["senza_prezzo"] += 1; continue
            n = int(QUOTA * eq // px)
            if n < 1:
                saltati["quota_zero"] += 1; continue
            v = n * px; c = commissioni(n, v, True); eq -= c; spese += c; n_op += 1; mosso = True
            dura = col.split("~")[0] in D.difficili
            difficili += dura
            pos.append(dict(j=j, cik=cik, n=n, p0=px, a0=D.A[t, j], v=v, t0=t, dura=dura))

        def pareggia():
            nonlocal eq, spese, q_iwm, n_op
            voluto = int(sum(p["v"] for p in pos) // D.iwm[t]); d = voluto - q_iwm
            if d:
                c = commissioni(abs(d), abs(d) * D.iwm[t], d < 0); eq -= c; spese += c; q_iwm = voluto; n_op += 1

        if mosso:
            pareggia()
        while pos:
            serve = 0.30 * q_iwm * D.iwm[t]
            for p in pos:
                px = D.Rf[t, p["j"]]; azioni = p["v"] / px
                serve += max(2.5 * azioni, p["v"]) if px < 5 else max(5 * azioni, 0.30 * p["v"])
            if eq >= serve:
                break
            forzate += 1; chiudi(max(pos, key=lambda p: p["v"])); pareggia()
        if eq <= 0:
            raise RuntimeError("conto a zero")
        r[t] = eq / prima - 1 if t else eq / BASE - 1
    x = pd.Series(r, index=D.K)
    if not dettaglio:
        return x
    return x, dict(aperte=sum(1 for _ in rendimenti) + len(pos), operazioni=n_op, spese=spese, interessi=interessi, finale=eq,
                   saltati=saltati, chiusure_forzate=forzate, difficili_da_prestare=difficili, chiuse=rendimenti)


def v3(ev):
    i = pd.read_csv(P / "insider.csv", parse_dates=["depositato", "giorno"])
    K = mercato()[0]; G = {c: x for c, x in i.groupby("cik")}; tieni = []
    for r in ev.itertuples():
        x = G.get(r.cik)
        if x is None:
            tieni.append(False); continue
        k = K.searchsorted(r.giorno); da = K[max(k - 60, 0)] if k >= 60 else r.giorno - pd.Timedelta(days=87)
        y = x[(x.giorno >= da) & (x.giorno < r.giorno) & (x.depositato < r.giorno)]
        tieni.append(y.azioni[y.codice == "S"].sum() > y.azioni[y.codice == "P"].sum())
    return ev[np.array(tieni)]


def riga(x, spy):
    m, s = E.misure(x), E.misure(spy)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], spy_annuo=s["annuo_composto"], spy_discesa=s["discesa_max"], spy_sharpe=s["sharpe"])


def criterio(x, spy):
    k = riga(x, spy)
    return bool(k["annuo"] > k["spy_annuo"] and k["discesa"] >= k["spy_discesa"])


def registra(nome, dati):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "versione", "stato", "dettaglio"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M", time.gmtime()), nome, *dati])


def main():
    ev = pd.read_csv(QUI / "eventi.csv", parse_dates=["giorno"])
    V = {"V1": ev[ev.tema == 1], "V2": ev[ev.upload >= 2]}
    V["V3"] = v3(V["V1"])
    U = Universo(); giorni = sorted(set(V["V1"].giorno))
    u = U.al(giorni); u = u[~u.col.isin(U.estere)]
    del U
    pool = {g: (x.col.to_numpy(), x.cik.to_numpy(), x["med"].to_numpy()) for g, x in u.groupby("giorno")}
    D = Dati(set(u.col) | set(ev.col))
    spy = D.spy.iloc[1:]
    cont = contanti_giornalieri(D.K[1:])
    X, det = {}, {}
    for nome, e in V.items():
        try:
            x, det[nome] = gira(D, segnali(D, e), dettaglio=True)
        except Exception as errore:
            registra(nome, ["errore", repr(errore)]); raise
        X[nome] = x.iloc[1:]
        registra(nome, ["calcolata", json.dumps({**riga(X[nome], spy), "eventi": len(e), "operazioni": det[nome]["operazioni"]})])
    sh = [E.sharpe(x - cont) for x in X.values()]
    out = {}
    for nome, x in X.items():
        z = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(z)
        anni = pd.DataFrame({"conto": (1 + x).groupby(x.index.year).prod() - 1, "spy": (1 + spy).groupby(spy.index.year).prod() - 1,
                             "contanti": (1 + cont).groupby(cont.index.year).prod() - 1, "oltre_somma": pd.Series(z["per_anno"])})
        anni["oltre_composto"] = anni.conto - anni.contanti
        ch = pd.DataFrame(det[nome].pop("chiuse"), columns=["entrata", "uscita", "col", "titolo", "iwm"])
        ch.to_csv(QUI / f"operazioni_{nome}.csv", index=False)
        anni["n_chiuse"] = ch.groupby(ch.uscita.dt.year).size()
        anni["titoli_medio"] = ch.groupby(ch.uscita.dt.year).titolo.mean()
        anni["iwm_medio"] = ch.groupby(ch.uscita.dt.year).iwm.mean()
        anni.to_csv(QUI / f"anni_{nome}.csv")
        x.rename("rendimento").to_csv(QUI / f"serie_{nome}.csv")
        iv = z["in_vigore"]; m = z["misure"]; n_eff = min(iv["giorni_efficaci"], len(x))
        cs = E.misure(spy - cont)
        vero = dict(t=m["sharpe"] * math.sqrt(n_eff / 252),
                    p_spy=E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=cs["sharpe"]))
        e = V[nome]
        out[nome] = dict(**riga(x, spy), **det[nome], eventi=len(e), criterio1=criterio(x, spy), p_sconto=z["esame"]["sconto"]["probabilita"],
                         p_spy=z["confronto_spy"]["probabilita_di_battere_lo_spy"], t=iv["t_robusto"], t_65=z["controllo_65_ritardi"]["t_robusto"],
                         giorni=len(x), giorni_efficaci=iv["giorni_efficaci"], sharpe_oltre=m["sharpe"], spy_sharpe_oltre=cs["sharpe"],
                         t_giorni_veri=vero["t"], p_spy_giorni_veri=vero["p_spy"], esame=g["scritta"],
                         anni_perdita_composto=[int(a) for a in anni.index[anni.oltre_composto <= 0]],
                         prestito_zero=riga(gira(D, segnali(D, e), prestito=0.0).iloc[1:], spy),
                         scarto_005=riga(gira(D, segnali(D, e), scarto=0.0005).iloc[1:], spy))
    # segnale rimescolato: stesse date e stesso numero di segnali, società a caso dello stesso universo
    rng = np.random.default_rng(SEME); quanti = V["V1"].groupby("giorno").size(); R = []
    for giro in range(100):
        righe = []
        for g, n in quanti.items():
            col, cik, med = pool[g]; k = rng.choice(len(col), size=n, replace=False)
            righe += [(g, col[i], cik[i], med[i]) for i in k]
        x = gira(D, segnali(D, pd.DataFrame(righe, columns=["giorno", "col", "cik", "med"]))).iloc[1:]
        R.append(dict(giro=giro, **riga(x, spy), passa=criterio(x, spy)))
    R = pd.DataFrame(R); R.to_csv(QUI / "rimescolato.csv", index=False)
    out["rimescolato"] = dict(passa_su_100=int(R.passa.sum()), annuo_mediano=float(R.annuo.median()), annuo_95=float(R.annuo.quantile(.95)),
                              quota_con_annuo_sotto_V1=float((R.annuo < out["V1"]["annuo"]).mean()))
    ev1 = V["V1"]; out["facile_prestito_oggi_V1"] = {str(k): int(v) for k, v in ev1.col.str.split("~").str[0].isin(D.difficili).map({True: "difficile", False: "facile o ignoto"}).value_counts().items()}
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for n in V:
        o = out[n]
        print(n, f"ev {o['eventi']} ap {o['aperte']} annuo {o['annuo']:.4f} dd {o['discesa']:.3f} sh {o['sharpe']:.2f} | spy {o['spy_annuo']:.4f} {o['spy_discesa']:.3f} {o['spy_sharpe']:.2f} | p {o['p_sconto']:.3f} pspy {o['p_spy']:.3f} t {o['t']:.2f}")
        print(n, o["esame"][:200])
    print(out["rimescolato"])


if __name__ == "__main__":
    main()
