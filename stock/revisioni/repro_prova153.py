"""Riproduzione indipendente della prova 153 (V1 fissata e V6 controllo spostato). Codice del revisore: nessun import dalla prova ne' dalla 88.
Prezzi scaricati dal revisore (Yahoo: chiusura grezza e dividendi; Alpaca: barre da 5 minuti), solo fino al 31/12/2024.

    python3 repro_prova153.py CARTELLA_DATI --scarica     # scarica in CARTELLA_DATI y_*.csv (Yahoo) e a5_*.csv (Alpaca, chiavi dal proxy)
    python3 repro_prova153.py CARTELLA_DATI --scarti      # scarto denaro-lettera vero di IEF e SPY alle 15:40 dei giorni d'ordine (Alpaca)
    python3 repro_prova153.py CARTELLA_DATI               # calcola e scrive repro_prova153_esito.json accanto a questo file
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats

QUI = Path(__file__).resolve().parent
DL = Path(sys.argv[1])
RIC = QUI.parent / "ricerca"
FINE = pd.Timestamp("2024-12-31")

def scarica():
    import time, requests
    S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0"
    NY = "America/New_York"; sec = lambda g: int(pd.Timestamp(g, tz="UTC").timestamp())
    for s in ("SPY", "IEF", "TLT"):
        r = S.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}", timeout=60,
                  params={"period1": sec("2002-07-01"), "period2": sec("2025-01-01"), "interval": "1d", "events": "div,splits"})
        r.raise_for_status(); x = r.json()["chart"]["result"][0]; q = x["indicators"]["quote"][0]
        gi = lambda v: pd.to_datetime(v, unit="s", utc=True).tz_convert(NY).tz_localize(None).normalize()
        d = pd.DataFrame({"close": q["close"], "open": q["open"], "volume": q["volume"], "adj": x["indicators"]["adjclose"][0]["adjclose"]}, index=gi(x["timestamp"]))
        dv = pd.Series({gi(v["date"]): v["amount"] for v in x["events"]["dividends"].values()})
        d["div"] = dv.reindex(d.index).fillna(0.0); d[d.index <= FINE].to_csv(DL / f"y_{s}.csv", index_label="data")
    for s in ("SPY", "IEF"):
        par = {"symbols": s, "timeframe": "5Min", "start": "2016-01-01", "end": "2024-12-31T23:00:00-05:00", "limit": 10000, "adjustment": "raw", "feed": "sip"}
        righe = []
        while True:
            r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=90)
            if r.status_code == 429 or r.status_code >= 500: time.sleep(4); continue
            r.raise_for_status(); j = r.json(); righe += [(b["t"], b["o"], b["c"], b["v"]) for b in (j.get("bars") or {}).get(s, [])]
            if not j.get("next_page_token"): break
            par["page_token"] = j["next_page_token"]
        d = pd.DataFrame(righe, columns=["t", "o", "c", "v"]); o = pd.to_datetime(d.pop("t"), utc=True).dt.tz_convert(NY)
        d["g"], d["ora"] = o.dt.strftime("%Y-%m-%d"), o.dt.strftime("%H:%M")
        d[(d["ora"] >= "09:30") & (d["ora"] <= "16:00") & (d["g"] <= "2024-12-31")].to_csv(DL / f"a5_{s}.csv", index=False)
if "--scarica" in sys.argv: scarica(); raise SystemExit("scaricato")
P1, P2, P3 = ("2016-01-04", "2024-12-31"), ("2003-01-01", "2015-12-31"), ("2003-01-01", "2024-12-31")
SEC = 0.0000206

def leggi(s):
    d = pd.read_csv(DL / f"y_{s}.csv", index_col=0, parse_dates=True)
    assert d.index.max() <= FINE and d.index.is_monotonic_increasing and not d.index.duplicated().any()
    return d
Y = {s: leggi(s) for s in ("SPY", "IEF", "TLT")}
CAL = Y["IEF"].index
P = {s: Y[s]["close"].reindex(CAL).to_numpy(float) for s in Y}
D = {s: Y[s]["div"].reindex(CAL).to_numpy(float) for s in Y}
assert all(np.isfinite(P[s]).all() for s in P)
TR = {s: np.r_[0.0, (P[s][1:] + D[s][1:]) / P[s][:-1] - 1] for s in P}          # rendimento totale: prezzo grezzo + dividendo
f = pd.read_csv(RIC / "prova_135" / "dati" / "fred_DTB3_1996.csv", index_col=0, parse_dates=True).iloc[:, 0]
f = pd.to_numeric(f, errors="coerce").dropna(); f = f[f.index <= FINE]
TASSO3M = f.reindex(f.index.union(CAL)).ffill().shift(1).reindex(CAL).to_numpy(float) / 100
CASH = TASSO3M / 252
GG = np.r_[0, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]

# ------------------------------------------------------------------ calendario del revisore
def finestre(k=3, uscita=0, sposta=0, cal=CAL):
    """T0 = ultima seduta del mese. Entrata alla chiusura di T0-k+sposta, uscita alla chiusura di T0+uscita+sposta."""
    ym = cal.year * 12 + cal.month
    t0 = [i for i in range(len(cal)) if i == len(cal) - 1 or ym[i + 1] != ym[i]]
    w = [(t - k + sposta, t + uscita + sposta) for t in t0]
    return [(a, b) for a, b in w if a >= 0 and b < len(cal) and a < b]

def pasqua(a):
    g = a % 19; c = a // 100; h = (c - c // 4 - (8 * c + 13) // 25 + 19 * g + 15) % 30
    i = h - (h // 28) * (1 - (h // 28) * (29 // (h + 1)) * ((21 - g) // 11)); j = (a + a // 4 + i + 2 - c + c // 4) % 7
    l = i - j; m = 3 + (l + 40) // 44
    return pd.Timestamp(a, m, l + 28 - 31 * (m // 4))

def feste_nyse(a):
    """Solo le feste previste in anticipo (nessuna chiusura straordinaria)."""
    n = lambda m, wd, k: [d for d in pd.date_range(f"{a}-{m:02d}-01", periods=31) if d.month == m and d.weekday() == wd][k]
    def oss(d, sab=True): return d - pd.Timedelta(days=1) if d.weekday() == 5 and sab else (d + pd.Timedelta(days=1) if d.weekday() == 6 else d)
    r = [oss(pd.Timestamp(a, 1, 1), sab=False), n(1, 0, 2), n(2, 0, 2), pasqua(a) - pd.Timedelta(days=2), n(5, 0, -1), oss(pd.Timestamp(a, 7, 4)),
         n(9, 0, 0), n(11, 3, 3), oss(pd.Timestamp(a, 12, 25))]
    if a >= 2022: r.append(oss(pd.Timestamp(a, 6, 19)))
    return r

def calendario_previsto():
    fe = set(x for a in range(2002, 2025) for x in feste_nyse(a))
    return pd.DatetimeIndex([d for d in pd.bdate_range("2002-07-30", "2024-12-31") if d not in fe])

# ------------------------------------------------------------------ il conto in quote e contanti
def conto(fin, tit="IEF", w=1.0, ws=1.0, tasso=0.0675, base=360, cs=0.0002, ct=0.0002, sec=SEC, div="reinvestiti", rap=None, tasso_v=None,
          regolamento=0):
    """Quote vere a prezzi grezzi. div='reinvestiti': il dividendo compra quote alla chiusura dello stacco (come il prezzo rettificato);
    div='contanti': resta nei contanti fino all'ordine dopo. rap[(i, simbolo)] = prezzo dell'ordine / chiusura.
    regolamento=n: gli interessi corrono dal giorno di regolamento (n sedute dopo l'ordine) invece che da quello dello scambio."""
    n = len(CAL); ap, ch = {a for a, _ in fin}, {b for _, b in fin}
    assert not (ap & ch)
    qs, qt, K = 1.0 / P["SPY"][0], 0.0, 0.0
    Kst = [0.0] * n                                   # contanti a fine giornata (data di scambio)
    out = np.zeros((n, 6)); E = 1.0
    for i in range(1, n):
        ps, pt = P["SPY"][i], P[tit][i]
        prec = Kst[max(i - 1 - regolamento, 0)]
        t = tasso if tasso_v is None else tasso_v[i]
        inter = max(-prec, 0.0) * t / base * GG[i]
        K -= inter
        cassa_div = qs * D["SPY"][i] + qt * D[tit][i]
        if div == "reinvestiti": qs += qs * D["SPY"][i] / ps; qt += qt * D[tit][i] / pt
        else: K += cassa_div
        costo = 0.0; ordine = i in ap or i in ch
        if ordine:
            rs, rt = (1.0, 1.0) if rap is None else (rap.get((i, "SPY"), 1.0), rap.get((i, tit), 1.0))
            xs, xt = ps * rs, pt * rt
            v = qs * xs + qt * xt + K; obs, obt = (ws, w) if i in ap else (1.0, 0.0)
            e = v
            for _ in range(60):
                ds, dt = obs * e / xs - qs, obt * e / xt - qt
                costo = abs(ds) * xs * cs + abs(dt) * xt * ct + (max(-ds, 0) * xs + max(-dt, 0) * xt) * sec
                e = v - costo
            qs, qt = qs + ds, qt + dt
            K = v - costo - qs * xs - qt * xt
            if abs(K) < 1e-13: K = 0.0
        En = qs * ps + qt * pt + K
        Kst[i] = K
        out[i] = (En / E - 1, inter / E, costo / E, (qs * ps + qt * pt) / En, float(-prec > 0.01) * GG[i], float(ordine))
        E = En
    d = pd.DataFrame(out, index=CAL, columns=["x", "int", "costi", "leva", "gg", "ordine"]); d["spy"] = TR["SPY"]; d["c"] = CASH
    return d.iloc[1:]

T = lambda d, p: d.loc[p[0]:p[1]]
ann = lambda x: float(np.prod(1 + np.asarray(x)) ** (252 / len(x)) - 1)
def dd(x):
    e = np.r_[1.0, np.cumprod(1 + np.asarray(x))]; return float((e / np.maximum.accumulate(e) - 1).min())
def nw(x, L=20):
    u = np.asarray(x) - np.mean(x); n = len(u); s = u @ u / n
    for k in range(1, L + 1): s += 2 * (1 - k / (L + 1)) * (u[k:] @ u[:-k]) / n
    return s
def t_nw(x, L=20, tetto=True):
    x = np.asarray(x); v = nw(x, L); v = max(v, x.var()) if tetto else v
    return float(x.mean() / np.sqrt(v / len(x)))
def mis(d):
    x, s, c = d["x"], d["spy"], d["c"]; ex, es = x - c, s - c; a = x - s; sh = ex.mean() / ex.std() * 252 ** .5
    shs = es.mean() / es.std() * 252 ** .5
    return dict(conto=ann(x), spy=ann(s), dd=dd(x), dd_spy=dd(s), sharpe=float(sh), sharpe_spy=float(shs), t=t_nw(ex, tetto=False), t_tetto=t_nw(ex),
                agg=float(a.mean() * 252), agg_comp=ann(x) - ann(s), t_agg=t_nw(a), t_agg_semplice=float(a.mean() / a.std() * len(a) ** .5),
                inter=float(d["int"].sum() / len(d) * 252), costi=float(d["costi"].sum() / len(d) * 252), leva_max=float(d["leva"].max()),
                notti_sopra2=int((d["leva"] > 2 + 1e-9).sum()), gg_debito=float(d["gg"].sum() / len(d) * 252), ordini=int(d["ordine"].sum()),
                criterio=bool(ann(x) > ann(s) and dd(x) >= dd(s)))
ESITO = {}

# ------------------------------------------------------------------ ore d'ordine (barre da 5 minuti di Alpaca, grezze)
def rapporti(minuti_prima=None, apertura=False):
    """rap[(i, s)] = prezzo d'ordine / chiusura Yahoo dello stesso giorno: apertura della barra che comincia N minuti prima della chiusura (13:00 a
    orario ridotto), o apertura della seduta."""
    out, pos = {}, {str(g.date()): i for i, g in enumerate(CAL)}
    for s in ("SPY", "IEF"):
        for g, d in pd.read_csv(DL / f"a5_{s}.csv").groupby("g"):
            if g not in pos: continue
            m = (780 if g in RIDOTTI else 960) - (minuti_prima or 0); k = f"{m//60:02d}:{m%60:02d}"; c = d[d["ora"] <= k]
            p = d["o"].iloc[0] if apertura else (c["o"].iloc[-1] if c["ora"].iloc[-1] == k else c["c"].iloc[-1])
            out[(pos[g], s)] = p / P[s][pos[g]]
    return out
RIDOTTI = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27",
           "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"}

# ------------------------------------------------------------------ calendari a caso e finestre spostate (veloce, additivo)
def veloce(fin, tasso=0.0675, lato=0.0002):
    a = np.zeros(len(CAL))
    for i, j in fin:
        a[i + 1:j + 1] += TR["IEF"][i + 1:j + 1] - GG[i + 1:j + 1] * tasso / 360
        a[i] -= lato; a[j] -= lato + SEC
    return a
def sel(p): return (CAL >= p[0]) & (CAL <= p[1])
def criterio_veloce(a, p):
    m = sel(p); s = TR["SPY"][m]; x = s + a[m]
    return ann(x) > ann(s) and dd(x) >= dd(s)

# ------------------------------------------------------------------ calcoli
def principale():
    V1, V5, V6 = finestre(3), finestre(5), finestre(3, sposta=10)
    def prova(nome, d, ps=(P1, P2)):
        r = {p[0][:4] + "_" + p[1][:4]: mis(T(d, p)) for p in ps}; ESITO[nome] = r
        print(f"{nome:36s}", " | ".join(f"{k} agg {m['agg']*100:+5.2f} t {m['t_agg']:+5.2f} conto {m['conto']*100:5.2f} dd {m['dd']*100:6.2f} crit {int(m['criterio'])}" for k, m in r.items()))
    d1, d6 = conto(V1), conto(V6)
    prova("V1", d1, (P1, P2, P3)); prova("V6", d6, (P1, P2, P3)); prova("V5", conto(V5)); prova("V2 TLT 45%", conto(V1, tit="TLT", w=.45))
    loro = pd.read_csv(RIC / "prova_153/risultati/rendimenti_giornalieri.csv", index_col=0, parse_dates=True)
    ESITO["scarto_giornaliero_massimo_2016_2024"] = {v: float((d["x"] - loro[f"{v}_sul_conto"].reindex(d.index)).abs()[P1[0]:].max()) for v, d in (("V1", d1), ("V6", d6))}
    m = ESITO["V1"]["2016_2024"]; z = T(d1, P1); e = (z["x"] - z["c"]).to_numpy(); ne = m["t"] ** 2 / m["sharpe"] ** 2 * 252; sr, s0 = m["sharpe"] / 252 ** .5, m["sharpe_spy"] / 252 ** .5
    den = (1 - stats.skew(e, bias=False) * sr + (stats.kurtosis(e, bias=False) + 2) / 4 * sr * sr) ** .5
    ESITO["prob_battere_spy"] = {"giorni_efficaci": float(stats.norm.cdf((sr - s0) * (ne - 1) ** .5 / den)), "tetto": float(stats.norm.cdf((sr - s0) * (len(e) - 1) ** .5 / den))}
    ESITO["contanti_mai_a_credito"] = bool((d1["leva"] > 1 - 1e-9).all())
    prova("dividendi in contanti", conto(V1, div="contanti"))
    prev = calendario_previsto(); ESITO["chiusure_straordinarie"] = [str(x.date()) for x in prev.difference(CAL)]; assert not len(CAL.difference(prev))
    a, b, c = (CAL.get_loc(pd.Timestamp(g)) for g in ("2012-10-24", "2012-10-26", "2012-10-31")); prova("calendario previsto (ott. 2012)", conto([(b, c) if f == (a, c) else f for f in V1]))
    for w in (1.2, 1.1, .95, .9, .8, .5): prova(f"IEF {w:.0%}", conto(V1, w=w))
    for q in (.0525, .054, .0608, .0743, .081, .0875, .10, .12, .15, .18): prova(f"tasso {q:.2%}", conto(V1, tasso=q))
    prova("interessi dal regolamento (+1)", conto(V1, regolamento=1), (P1, P2, P3)); prova("V6 regolamento +1", conto(V6, regolamento=1)); prova("regolamento +1, IEF 95%", conto(V1, regolamento=1, w=.95), (P1, P2, P3))
    for sp in (.025, .03, .035): prova(f"buoni 3 mesi + {sp:.1%}, regolamento", conto(V1, tasso_v=TASSO3M + sp, regolamento=1))
    for q in (0, .0001, .0003, .0005, .001): prova(f"costo IEF {q:.2%}", conto(V1, ct=q))
    for mn in (60, 20, 15, 5): prova(f"ordini {mn} minuti prima", conto(V1, rap=rapporti(mn)), (P1,))
    prova("V6 20 minuti prima", conto(V6, rap=rapporti(20)), (P1,)); prova("95%, regolamento, 20 min prima", conto(V1, rap=rapporti(20), regolamento=1, w=.95), (P1,))
    dopo = finestre(3, uscita=0, sposta=1); prova("apertura della seduta dopo", conto(dopo, rap=rapporti(apertura=True)), (P1,)); prova("un giorno dopo", conto(dopo)); prova("un giorno prima", conto(finestre(3, sposta=-1)))
    m3 = lambda a: [round(float(a[sel(p)].mean() * 25200), 2) for p in (P1, P2)]
    ESITO["finestre_vicine"] = {f"T-{k}..T{u:+d}": m3(veloce(finestre(k, uscita=u))) for u in (-1, 0, 1, 2) for k in range(1, 9) if k > -u}
    ESITO["spostamenti"] = {f"{s:+d}": m3(veloce(finestre(3, sposta=s))) for s in range(-10, 11)}
    ec = (TR["IEF"] - GG * .0675 / 360) * 1e4; ESITO["giorno_per_giorno_pb"] = {f"T0{o:+d}": [[round(float(v.mean()), 1), round(float(v.mean() / v.std(ddof=1) * len(v) ** .5), 1)]
        for p in (P1, P2) for v in [ec[[b + o for _, b in V1 if 0 <= b + o < len(CAL) and sel(p)[b + o]]]]] for o in range(-5, 3)}
    for q in (("2003-01-01", "2018-12-31"), ("2019-01-01", "2024-12-31"), ("2020-01-01", "2024-12-31"), ("2021-01-01", "2024-12-31"), ("2009-01-01", "2015-12-31"), ("2016-01-04", "2019-12-31")): prova(f"periodo {q[0][:4]}-{q[1][:4]}", d1, (q,))
    for k in ("2020-02", "2020-03"): prova(f"senza la finestra {k}", conto([f for f in V1 if CAL[f[1]].strftime("%Y-%m") != k]), (P1,))
    for p in (P1, P2):
        w = pd.Series([float(np.prod(1 + TR["IEF"][a+1:b+1]) - 1 - .0675 / 360 * GG[a+1:b+1].sum() - .0004 - SEC) for a, b in V1 if sel(p)[b]]).sort_values(ascending=False)
        ESITO["finestre " + p[0][:4]] = {"numero": len(w), "positive": float((w > 0).mean()), "media_pb": float(w.mean() * 1e4), "t": float(w.mean() / w.std() * len(w) ** .5), "quota_prime_5": float(w[:5].sum() / w.sum()), "senza_prime_5_annuo": float(w[5:].sum() / len(w) * 12)}
    rng = np.random.default_rng(153); ym = CAL.year * 12 + CAL.month; mesi = [np.flatnonzero(ym == k) for k in np.unique(ym)]; R = []
    for _ in range(3000):
        F, u = [], -1
        for g in mesi:
            lo, hi = max(g[0] - 1, u + 1, 0), g[-1] - 3
            if hi >= lo: x = int(rng.integers(lo, hi + 1)); F.append((x, x + 3)); u = x + 3
        a = veloce(F); R.append((*m3(a), criterio_veloce(a, P1), criterio_veloce(a, P2)))
    R = np.array(R, float); v = m3(veloce(V1))
    ESITO["calendari_a_caso"] = {"media": R[:, :2].mean(0).tolist(), "p95": np.percentile(R[:, :2], 95, 0).tolist(), "quota_almeno_V1": [(R[:, 0] >= v[0]).mean(), (R[:, 1] >= v[1]).mean()], "passa_criterio": R[:, 2:].mean(0).tolist(),
                                 "passa_lettura": ((R[:, 2] > 0) & (R[:, 1] > 0)).mean()}
    for p in (P1, P2, P3):
        z = (T(d1, p)["x"] - T(d1, p)["spy"]).to_numpy(); sr = z.mean() / z.std(ddof=1); eg = .5772156649; r = {"sharpe": sr * 252 ** .5}
        for n in (1, 2, 5, 8, 33):
            e0 = 0 if n == 1 else ((1 - eg) * stats.norm.ppf(1 - 1 / n) + eg * stats.norm.ppf(1 - 1 / (n * np.e))) / len(z) ** .5
            r[f"N{n}"] = float(stats.norm.cdf((sr - e0) * (len(z) - 1) ** .5 / (1 - stats.skew(z) * sr + (stats.kurtosis(z) + 2) / 4 * sr * sr) ** .5))
        ESITO["prob_parte_aggiunta " + p[0][:4] + "-" + p[1][:4]] = r
    x, s = T(d1, P1)["x"].to_numpy(), T(d1, P1)["spy"].to_numpy(); N = len(x); u = []
    for _ in range(4000): i = (rng.integers(0, N, N // 63 + 1)[:, None] + np.arange(63)).ravel()[:N] % N; u.append((ann(x[i]) > ann(s[i]), dd(x[i]) >= dd(s[i])))
    u = np.array(u); ESITO["ricampionamento_63_giorni"] = {"rende_piu": u[:, 0].mean(), "discesa_non_peggiore": u[:, 1].mean(), "criterio": u.all(1).mean()}
    (QUI / "repro_prova153_esito.json").write_text(json.dumps(ESITO, indent=1, default=float, ensure_ascii=False), encoding="utf-8")

def scarti():
    """Mediana dello scarto intero (denaro-lettera) nel minuto delle 15:40 (12:40 a orario ridotto) dei giorni d'ordine della V1, in punti base."""
    import time, requests
    R = []
    for s in ("IEF", "SPY"):
        for g in sorted({CAL[i] for f in finestre(3) for i in f if CAL[i] >= pd.Timestamp(P1[0])}):
            k = str(g.date()); o = pd.Timestamp(f"{k} {'12:40' if k in RIDOTTI else '15:40'}", tz="America/New_York").tz_convert("UTC")
            for _ in range(20):
                r = requests.get(f"https://data.alpaca.markets/v2/stocks/{s}/quotes", params={"start": o.isoformat(), "end": (o + pd.Timedelta(minutes=1)).isoformat(), "limit": 1000, "feed": "sip"}, timeout=60)
                if r.status_code != 429 and r.status_code < 500: break
                time.sleep(3)
            r.raise_for_status(); b = np.array([(x["bp"], x["ap"]) for x in r.json().get("quotes") or [] if 0 < x["bp"] < x["ap"] < 1.01 * x["bp"]])
            if len(b): R.append((s, k, float(np.median((b[:, 1] - b[:, 0]) / b.mean(1)) * 1e4)))
            time.sleep(0.3)
    d = pd.DataFrame(R, columns=["fondo", "giorno", "pb"]); d.to_csv(DL / "scarti.csv", index=False)
    print(d.groupby("fondo")["pb"].describe(percentiles=[.5, .95]).round(2).to_string())

if __name__ == "__main__":
    scarti() if "--scarti" in sys.argv else principale()
