"""Prova 215. Uso: python3 -m stock.ricerca.prova_215.prova controlli | corri"""
import json, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_215.comune import *
from stock.ricerca.legame import legame, attacca
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame

INIZIO, SEME = pd.Timestamp("2017-01-01"), 215000


def leggi(s, t):
    d = pd.read_csv(cache_file(s, t))
    d.index = pd.to_datetime(d.ora.astype(str).str[:10])
    return d[(d.Volume > 0) & (d.index <= FINE) & ~d.index.duplicated()]


def leggi_spy(t):
    d = pd.read_csv(DATI / f"alpaca_SPY_1Day_2016-01-01_2024-12-31_{t}.csv.gz")
    d.index = pd.to_datetime(d.ora.astype(str).str[:10])
    return d[d.index <= FINE]


def carica():
    spy, spyr = leggi_spy("all"), leggi_spy("raw")
    cal = spy.index
    A = {k: {} for k in ("C", "O", "V", "CR", "DV")}
    for s in (D / "candidati.txt").read_text().split():
        if not (cache_file(s, "raw") and cache_file(s, "all")): continue
        a, r = leggi(s, "all"), leggi(s, "raw")
        if a.empty or r.empty: continue
        A["C"][s], A["O"][s], A["V"][s] = a.Close, a.Open, a.Volume
        A["CR"][s], A["DV"][s] = r.Close, r.Close * r.Volume
    A = {k: pd.DataFrame(v).reindex(cal).astype("float64") for k, v in A.items()}
    A["C"], A["O"] = correggi(A["C"].where(A["C"] > 0), A["O"].where(A["O"] > 0), mercato=spy.Close.pct_change())
    return cal, spy.Close.astype(float), spyr.Close.reindex(cal).astype(float), A


def universo(cal, A, dep):
    """Per ogni mese le 500 societa' (una serie per societa'), solo con dati di prima del primo del mese."""
    L = legame(); F = fondi(); sim = [s for s in A["DV"].columns if s not in F]; dv = A["DV"][sim]
    atti = {c: g.t.to_numpy() for c, g in dep.groupby("cik")}
    U, info = {}, []
    for m in pd.date_range("2017-01-01", "2024-12-01", freq="MS"):
        i = cal.searchsorted(m); w = dv.iloc[i - 63:i]
        med = w.median()[w.count() >= 40].sort_values(ascending=False)
        x = attacca(pd.DataFrame({"g": m, "sim": med.index, "med": med.to_numpy()}), L)
        a, b = np.datetime64(m - pd.Timedelta(days=400)), np.datetime64(m)
        dom = [pd.notna(c) and int(c) in atti and bool(((atti[int(c)] >= a) & (atti[int(c)] < b)).any()) for c in x.cik]
        y = x[dom].drop_duplicates("cik").head(500)
        U[m] = y.assign(cik=y.cik.astype(int), rango=np.arange(1, len(y) + 1))[["sim", "cik", "rango"]].reset_index(drop=True)
        testa = x.head(500)
        info.append(dict(mese=m, societa=len(y), rango_grezzo_ultimo=int(x.index.get_loc(y.index[-1])) + 1,
                         top500_senza_legame=int(testa.cik.isna().sum()), nomi_senza=" ".join(testa[testa.cik.isna()].sim.head(100))))
    return U, pd.DataFrame(info)


def depositi():
    d = pd.read_parquet(D / "depositi.parquet")
    d["t"] = pd.to_datetime(d.utc).dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    return d.sort_values(["cik", "t"])


def annunci(cal, dep):
    """Per societa': ore di tutti gli 8-K 2.02 e giorni degli annunci (primo di ogni finestra di 45 giorni)."""
    cal2 = pd.bdate_range("2014-01-01", "2015-12-31").append(cal)
    x = dep[(dep.form == "8-K") & dep.v202]
    g = x.t.dt.normalize() + pd.to_timedelta((x.t.dt.hour >= 16).astype(int), unit="D")
    k = cal2.searchsorted(g); x = x.assign(D=cal2[np.minimum(k, len(cal2) - 1)])[k < len(cal2)]
    ore, giorni = {}, {}
    for c, y in x.groupby("cik"):
        ore[c] = y.t.to_numpy(); tenuti = []
        for d in y.D:
            if not tenuti or (d - tenuti[-1]).days >= 45: tenuti.append(d)
        giorni[c] = tenuti
    return ore, giorni


def eventi(cal, U, ore, giorni, A):
    n = len(cal); att = {}; finestre = {}
    for c, L in giorni.items():
        for d in L:
            iE = cal.searchsorted(d + pd.Timedelta(days=364))
            if iE >= n or iE - 5 < 0: continue          # E oltre il 2024: l'evento non entra (contati a parte)
            att.setdefault(iE - 5, {})[c] = iE
            finestre.setdefault(c, []).append((iE - 5, iE + 3))
    V = A["V"].to_numpy(); col = {s: j for j, s in enumerate(A["V"].columns)}; iD = {c: cal.get_indexer(L) for c, L in giorni.items()}
    memo = {}

    def rapporto(j, i):
        if (j, i) not in memo:
            a, b = V[i - 1:i + 2, j], V[max(0, i - 61):i - 1, j]
            memo[j, i] = a.mean() / np.nanmean(b) if i >= 61 and i + 1 < n and np.isfinite(a).all() and np.isfinite(b).sum() >= 50 else np.nan
        return memo[j, i]

    def misura(c, j, e):
        R = []
        for i in iD.get(c, [])[::-1]:
            if i < 0 or i + 1 >= e: continue
            r = rapporto(j, i)
            if np.isfinite(r): R.append(r)
            if len(R) == 8: break
        return float(np.mean(R)) if len(R) >= 3 else np.nan

    E, cont = [], dict(attesi=0, gia_depositato=0, senza_barra_entrata=0)
    primo = cal.searchsorted(INIZIO)
    for e in range(primo, n):
        m = cal[e].replace(day=1); u = U[m]; oggi = att.get(e)
        if not oggi: continue
        mis = {c: misura(c, col[s], e) for s, c in zip(u.sim, u.cik)}
        v = np.array([x for x in mis.values() if np.isfinite(x)]); soglia = np.quantile(v, 2 / 3) if len(v) else np.inf
        for s, c, rk in u[u.cik.isin(oggi)].itertuples(index=False):
            iE = oggi[c]; cont["attesi"] += 1
            da = np.datetime64(cal[iE] - pd.Timedelta(days=45)); a = np.datetime64(cal[e] + pd.Timedelta(hours=15, minutes=45))
            if ((ore[c] >= da) & (ore[c] <= a)).any(): cont["gia_depositato"] += 1; continue
            if not np.isfinite(A["C"].iat[e, col[s]]): cont["senza_barra_entrata"] += 1; continue
            E.append(dict(e=e, x=iE + 3, sim=s, cik=c, rango=rk, misura=mis[c], soglia=soglia, v1=bool(mis[c] >= soglia), attesa=cal[iE], entrata=cal[e], n_misure=len(v)))
    return pd.DataFrame(E), cont, finestre


def spese(dollari, prezzo_grezzo, vendita):
    q = dollari / prezzo_grezzo; f = 0.0043 * q
    if vendita: f += 20.60e-6 * dollari + min(8.30, 0.000166 * q)
    return f


def simula(cal, spy, spyr, P, G, ev, peso, scarto=False):
    """ev: righe (e, x, j, rango). P: chiusure corrette riportate avanti; G: chiusure grezze riportate avanti."""
    i0 = cal.searchsorted(INIZIO) - 1; n = len(cal)
    entra = {}
    for r in ev: entra.setdefault(r[0], []).append(r)
    s, pos = 100000.0, []; eq = np.zeros(n - i0); fuori = np.zeros(n - i0); eq[0] = s; saltati = ridotti = 0
    S, SR = spy.to_numpy(), spyr.to_numpy()
    for t in range(i0 + 1, n):
        s *= S[t] / S[t - 1]
        for p in pos: p[0] *= P[t, p[2]] / P[t - 1, p[2]]
        netto, resto = 0.0, []
        for p in pos:
            if p[1] == t:
                v = p[0]; f = spese(v, G[t, p[2]], True) + (v * (0.0002 if p[3] <= 100 else 0.0005) if scarto else 0)
                s += v - f; netto -= v - f
            else: resto.append(p)
        pos = resto
        if t in entra:
            tot = s + sum(p[0] for p in pos); L = entra[t]; a = peso * tot
            if len(L) * a > s: a = max(s, 0) * (1 - 2e-4) / len(L); ridotti += len(L)
            for e, x, j, rk in L:
                if a < 1: saltati += 1; continue
                f = spese(a, G[t, j], False) + (a * (0.0002 if rk <= 100 else 0.0005) if scarto else 0)
                pos.append([a - f, x, j, rk]); s -= a; netto += a
        if netto: s -= spese(abs(netto), SR[t], netto > 0) + (abs(netto) * 0.0002 if scarto else 0)
        tot = s + sum(p[0] for p in pos); eq[t - i0] = tot; fuori[t - i0] = 1 - s / tot
    x = pd.Series(eq, index=cal[i0:]).pct_change().iloc[1:]
    return x, float(fuori[1:].mean()), float(fuori.max()), saltati, ridotti


def tot_dd(x):
    c = np.cumprod(1 + np.asarray(x)); c = np.r_[1.0, c]
    return float(c[-1] - 1), float((c / np.maximum.accumulate(c) - 1).min())


def controlli(cal, A, dep, U, info, ore, giorni, ev, cont):
    app = [d for d in giorni.get(320193, []) if 2016 <= d.year <= 2024]
    ann = {}
    for m in U:
        for c in U[m].cik:
            if m.month == 12: ann.setdefault(m.year, []).append(sum(d.year == m.year for d in giorni.get(c, [])))
    ora = dep[(dep.form == "8-K") & dep.v202].t; minuti = ora.dt.hour * 60 + ora.dt.minute
    info.to_csv(RIS / "universo_mesi.csv", index=False)
    pd.concat([u.assign(mese=m) for m, u in U.items()]).to_csv(RIS / "universo.csv.gz", index=False)
    ev.to_csv(RIS / "eventi.csv", index=False)
    print("sedute", len(cal), str(cal[0].date()), str(cal[-1].date()), "| titoli con barre", A["C"].shape[1], "| Apple annunci 2016-2024:", len(app))
    print("universo: societa' min/max", info.societa.min(), info.societa.max(), "| posto grezzo dell'ultima: mediana", info.rango_grezzo_ultimo.median(), "max", info.rango_grezzo_ultimo.max())
    print("fra le prime 500 serie senza legame: media", round(info.top500_senza_legame.mean(), 1), "max", info.top500_senza_legame.max())
    q = pd.Series(" ".join(info.nomi_senza).split()).value_counts(); print("senza legame piu' frequenti:", " ".join(f"{k}:{v}" for k, v in q.head(45).items()))
    for y, L in ann.items(): L = np.array(L); print(y, f"ann/societa' media {L.mean():.2f} senza {np.mean(L == 0):.3f} <=2 {np.mean(L <= 2):.3f}", end="; ")
    print("\n8-K 2.02 in seduta (9:30-16:00):", round(float(((minuti >= 570) & (minuti < 960)).mean()), 3))
    g = ev.groupby(ev.entrata.dt.year); print("eventi", cont, "| V2", g.size().to_dict(), "| V1", g.v1.sum().to_dict(), "| titoli con misura, media", round(float(ev.n_misure.mean())))


def main():
    RIS.mkdir(exist_ok=True)
    cal, spy, spyr, A = carica(); dep = depositi(); U, info = universo(cal, A, dep); ore, giorni = annunci(cal, dep)
    ev, cont, finestre = eventi(cal, U, ore, giorni, A)
    if sys.argv[1] == "controlli": return controlli(cal, A, dep, U, info, ore, giorni, ev, cont)
    col = {s: j for j, s in enumerate(A["C"].columns)}
    Cp = A["C"].ffill().to_numpy(); G = A["CR"].where(A["CR"] > 0).ffill().to_numpy(); Ct = A["C"].to_numpy()
    ev["j"] = ev.sim.map(col)
    righe = lambda d: [(int(r.e), int(r.x), int(r.j), int(r.rango)) for r in d.itertuples()]
    sel = {"V1": (ev[ev.v1], 0.025), "V2": (ev, 0.01)}
    spyx = spy.pct_change()
    X, T = {}, {}
    for nome, (d, w) in sel.items():
        for scarto in (False, True):
            k = nome + ("_scarto" if scarto else "")
            x, media, massimo, saltati, ridotti = simula(cal, spy, spyr, Cp, G, righe(d), w, scarto)
            X[k] = x; tot, dd = tot_dd(x)
            T[k] = dict(eventi=len(d), rendimento_totale=tot, annuo=(1 + tot) ** (252 / len(x)) - 1, discesa=dd, sharpe=float(x.mean() / x.std() * 252 ** .5),
                        quota_fuori_spy=media, quota_fuori_max=massimo, saltati_senza_soldi=saltati, entrate_ridotte=ridotti)
    idx = X["V1"].index; sp = spyx.reindex(idx); cc = contanti_giornalieri(idx)
    stot, sdd = tot_dd(sp); T["SPY"] = dict(rendimento_totale=stot, annuo=(1 + stot) ** (252 / len(sp)) - 1, discesa=sdd, sharpe=float(sp.mean() / sp.std() * 252 ** .5))
    sh = lambda s: float(s.mean() / s.std() * 252 ** .5)
    oltre = [sh(X[k] - cc) for k in ("V1", "V2")]; diff = [sh(X[k] - sp) for k in ("V1", "V2")]
    es = {}
    for k in ("V1", "V2"):
        a = esame(X[k], confronto=sp, contanti=cc, sharpe_versioni=oltre, n_versioni=2)
        b = esame(X[k] - sp, sharpe_versioni=diff, n_versioni=2)
        es[k] = dict(intero=a, differenza=b)
    # rimescolato su V1
    rng = np.random.default_rng(SEME); v1 = ev[ev.v1]; liberi = {}
    for e, g in v1.groupby("e"):
        u = U[cal[e].replace(day=1)]
        ok = [(col[s], rk) for s, c, rk in u.itertuples(index=False) if not any(a <= e <= b for a, b in finestre.get(c, ())) and np.isfinite(Ct[e, col[s]])]
        liberi[e] = (ok, list(zip(g.x.astype(int),)))
    giri = []
    for n in range(100):
        finti = []
        for e, (ok, uscite) in liberi.items():
            scelti = rng.choice(len(ok), size=len(uscite), replace=False)
            finti += [(int(e), int(u[0]), ok[k][0], int(ok[k][1])) for u, k in zip(uscite, scelti)]
        x = simula(cal, spy, spyr, Cp, G, finti, 0.025)[0]; tot, dd = tot_dd(x)
        giri.append(dict(giro=n, rendimento=tot, discesa=dd, passa=bool(tot > stot and abs(dd) <= abs(sdd))))
    giri = pd.DataFrame(giri); giri.to_csv(RIS / "rimescolati.csv", index=False)
    # contorno: eventi contro SPY negli stessi giorni, per anno e per titolo
    S = spy.to_numpy(); z = v1.copy(); fine = len(cal) - 1
    z["sopra"] = [Cp[min(r.x, fine), r.j] / Cp[r.e, r.j] - S[min(r.x, fine)] / S[r.e] for r in z.itertuples()]
    ta = z.groupby("sim").sopra.sum().sort_values(ascending=False)
    cont.update(eventi_v1_media_sopra_spy=float(z.sopra.mean()), eventi_v2_media_sopra_spy=float(np.mean([Cp[min(r.x, fine), r.j] / Cp[r.e, r.j] - S[min(r.x, fine)] / S[r.e] for r in ev.itertuples()])),
                v1_media_per_anno={int(k): float(v) for k, v in z.groupby(z.entrata.dt.year).sopra.mean().items()}, v1_somma_totale=float(ta.sum()), v1_somma_dei_10_titoli_migliori=float(ta.head(10).sum()),
                uscite_senza_barra=int(sum(not np.isfinite(Ct[min(r.x, fine), r.j]) for r in ev.itertuples())),
                entrate_con_uscita_oltre_il_2024=int((ev.x > fine).sum()), eventi_per_anno_v1={int(k): int(v) for k, v in v1.groupby(v1.entrata.dt.year).size().items()},
                eventi_per_anno_v2={int(k): int(v) for k, v in ev.groupby(ev.entrata.dt.year).size().items()})
    anni = pd.DataFrame({k: (1 + v).groupby(v.index.year).prod() - 1 for k, v in [("V1", X["V1"]), ("V2", X["V2"]), ("SPY", sp)]}); anni.to_csv(RIS / "anni.csv")
    pd.DataFrame({**X, "SPY": sp}).to_csv(RIS / "serie.csv")
    a, b = es["V1"]["intero"], es["V1"]["differenza"]
    lettura = dict(c1=bool(T["V1"]["rendimento_totale"] > stot and abs(T["V1"]["discesa"]) <= abs(sdd)), c2_prob_sharpe=a["confronto_spy"]["probabilita_di_battere_lo_spy"],
                   c2_prob_differenza=b["esame"]["sconto"]["probabilita"], c3_giri_che_passano=int(giri.passa.sum()))
    lettura["passa"] = bool(lettura["c1"] and lettura["c2_prob_sharpe"] >= .8 and lettura["c2_prob_differenza"] >= .8 and lettura["c3_giri_che_passano"] <= 5)
    json.dump(dict(tabella=T, esame=es, lettura=lettura, contorno=cont, rimescolati=dict(rendimento_mediano=float(giri.rendimento.median()), min=float(giri.rendimento.min()), max=float(giri.rendimento.max()), batte_rendimento_spy=int((giri.rendimento > stot).sum()))),
              open(RIS / "misure.json", "w"), indent=1, default=float)
    ora = pd.Timestamp.now("UTC").strftime("%Y-%m-%d %H:%M:%S")
    V = [dict(ora_utc=ora, prova=215, variante=k, ruolo="informazione: con scarto" if k.endswith("scarto") else ("fissata" if k == "V1" else "accanto"), peso=0.025 if k.startswith("V1") else 0.01, filtro="terzo alto del volume" if k.startswith("V1") else "tutti gli attesi",
              seme=SEME, **{m: T[k][m] for m in ("eventi", "rendimento_totale", "annuo", "discesa", "sharpe", "quota_fuori_spy")}) for k in ("V1", "V2", "V1_scarto", "V2_scarto")]
    f = QUI / "varianti.csv"; pd.DataFrame(V).to_csv(f, mode="a", header=not f.exists(), index=False)
    print(pd.DataFrame(T).T[["eventi", "rendimento_totale", "annuo", "discesa", "sharpe", "quota_fuori_spy"]].astype(float).round(4).to_string())
    print(lettura)


if __name__ == "__main__":
    main()
