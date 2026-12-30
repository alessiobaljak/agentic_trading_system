"""Prova 251: comunicati, pannello, universo e casi. Nessun rendimento di strategia. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_251.dati barre | controlli | casi"""
import random, re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca.rettifiche import correggi
from stock.ricerca.vault import FINE_SVILUPPO as FINE, controlla_serie
from stock.ricerca.prova_214.dati import lega, vietati          # codice riusato

DATI = Path(__file__).resolve().parents[1] / "dati"; D = DATI / "p251"; RIS = Path(__file__).parent / "risultati"
NY = "America/New_York"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}


def spy():
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date"); d = d[(d.index >= "2016-01-04") & (d.index <= FINE)]
    return pd.DataFrame({"O": d.Open * d["Adj Close"] / d.Close, "C": d["Adj Close"], "OR": d.Open})


def barre():
    D.mkdir(exist_ok=True); s = spy(); cal = s.index; controlla_serie(s)
    d = pd.read_parquet(DATI / "p176d_barre.parquet", columns=["simbolo", "col", "data", "o_a", "c_a", "c_r", "v_a", "dollari"])
    d = d[(d.data <= FINE) & (d.data >= cal[0]) & (d.v_a > 0) & (d.c_a > 0) & (d.c_r > 0)]
    d = d[~d.simbolo.isin(vietati()) & d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?")]
    assert not d.duplicated(["col", "data"]).any() and d.data.isin(cal).all()
    T = {k: d.pivot(index="data", columns="col", values=c).reindex(cal).astype("float64") for k, c in (("C", "c_a"), ("O", "o_a"), ("CR", "c_r"), ("DOL", "dollari"))}
    T["O"] = T["O"].where(T["O"] > 0)
    L = lega(T["CR"]); L.to_parquet(D / "legame.parquet", index=False)
    nomi = pd.Series([c.split("~")[0] for c in T["C"].columns], index=T["C"].columns); gruppo = nomi.groupby(nomi).cumcount(); mercato = s.C.pct_change()
    for k in sorted(gruppo.unique()):
        cc = gruppo.index[gruppo == k]
        C, O = correggi(T["C"][cc].set_axis(nomi[cc].to_numpy(), axis=1), T["O"][cc].set_axis(nomi[cc].to_numpy(), axis=1), mercato=mercato)
        T["C"][cc], T["O"][cc] = C.to_numpy(), O.to_numpy()
    for k, x in T.items(): x.astype("float64").to_parquet(D / f"barre_{k}.parquet", compression="zstd")
    print("serie", T["C"].shape[1], "giorni", len(cal), "serie con societa'", L.sim.nunique())


def comunicati():
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet"); d = d[(d.form == "8-K") & d["items"].str.split(",").map(lambda v: "2.02" in v)]
    d = d.assign(ny=d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)); d = d[d.ny < FINE + pd.Timedelta(days=1)]
    cal = spy().index; g = d.ny.dt.normalize(); i = cal.searchsorted(g)                      # primo giorno di borsa >= g
    i = i + ((i < len(cal)) & (cal[np.minimum(i, len(cal) - 1)] == g) & (d.ny.dt.hour >= 16))
    prima = g < cal[0]; d = d[(i < len(cal)) & ~prima.to_numpy()].assign(r=cal[i[(i < len(cal)) & ~prima.to_numpy()]])
    # giorni prima del calendario (2015) per le date previste: giorni di borsa di SPY.csv
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).Date; y = pd.DatetimeIndex(y[(y >= "2014-06-01") & (y < cal[0])])
    v = pd.read_parquet(DATI / "p184" / "depositi.parquet"); v = v[(v.form == "8-K") & v["items"].str.split(",").map(lambda z: "2.02" in z)]
    v = v.assign(ny=v.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)); v = v[(v.ny >= "2014-06-01") & (v.ny < cal[0])]
    gv = v.ny.dt.normalize(); j = y.searchsorted(gv); j = j + ((j < len(y)) & (y[np.minimum(j, len(y) - 1)] == gv) & (v.ny.dt.hour >= 16))
    tutti = y.append(cal); v = v.assign(r=tutti[j])
    a = pd.concat([v, d]).sort_values(["cik", "ny"])[["cik", "acc", "ny", "r"]]
    tieni = np.zeros(len(a), bool); ult_c, ult = None, None
    for k, (c, r) in enumerate(zip(a.cik.to_numpy(), a.r.to_numpy())):
        if c != ult_c or (r - ult) / np.timedelta64(1, "D") > 45: tieni[k] = True; ult_c, ult = c, r
    return a.assign(tenuto=tieni)


def controlli():
    RIS.mkdir(exist_ok=True); d = pd.read_parquet(DATI / "p184" / "depositi.parquet"); d = d[(d.form == "8-K") & d["items"].str.contains("2.02", regex=False) & (d.utc.dt.year >= 2015)]
    random.seed(251); R = []
    for i in random.sample(range(len(d)), 20):
        x = d.iloc[i]; a = x.acc.replace("-", ""); time.sleep(1.1)
        r = requests.get(f"https://www.sec.gov/Archives/edgar/data/{x.cik}/{a}/{x.acc}-index.htm", headers=UA, timeout=60); r.raise_for_status()
        pag = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', r.text).group(1); ny = x.utc.tz_localize("UTC").tz_convert(NY).strftime("%Y-%m-%d %H:%M:%S")
        voce = "2.02" in r.text; R.append((x.cik, x.acc, str(x.utc), ny, pag, ny == pag, voce))
    R = pd.DataFrame(R, columns=["cik", "acc", "utc", "new_york", "pagina", "uguale", "voce_2_02"]); R.to_csv(RIS / "controllo_ora.csv", index=False)
    print("ora uguale", int(R.uguale.sum()), "su 20; voce 2.02 sulla pagina", int(R.voce_2_02.sum()))
    a = comunicati(); t = a[a.tenuto & (a.r >= "2016-01-01")]
    n = t.groupby([t.r.dt.year, "cik"]).size(); print("comunicati tenuti per anno", t.r.dt.year.value_counts().sort_index().to_dict())
    print("per societa', mediana per anno", n.groupby(level=0).median().to_dict(), "| scartati dal filtro 45 giorni", round(float((~a.tenuto).mean()), 3))


def universo(T):
    """Serie x giorno: ammessa se fra le 1.000 piu' scambiate (63 giorni fino a quel giorno), prezzo >= 5, societa' americana riconosciuta."""
    cal = T["C"].index; med = T["DOL"].fillna(0).rolling(63).sum().where(T["CR"].notna())
    L = pd.read_parquet(D / "legame.parquet"); cols = T["C"].columns
    cik = pd.DataFrame(np.nan, index=cal, columns=cols)
    for x in L.itertuples():
        if x.sim in cik.columns: cik.loc[x.da:x.a, x.sim] = x.cik
    s = pd.read_parquet(DATI / "depositi_sec" / "depositi.parquet", columns=["cik", "form", "utc"]); s = s[s.form.isin(["10-K", "10-Q", "10-K/A", "10-Q/A"])]
    s = s[s.utc < FINE + pd.Timedelta(days=1)]; date = {c: x.utc.sort_values().to_numpy() for c, x in s.groupby("cik")}
    i, j = np.nonzero((cik.notna() & med.notna() & (T["CR"] >= 5)).to_numpy())
    u = pd.DataFrame({"i": i, "j": j, "cik": cik.to_numpy()[i, j].astype("int64"), "dol": med.to_numpy()[i, j]})
    u = u[u.i >= 62]
    ok = np.zeros(len(u), bool); g = cal.to_numpy()[u.i.to_numpy()]
    for c, idx in u.reset_index(drop=True).groupby("cik").indices.items():
        z = date.get(c)
        if z is None: continue
        q = g[idx]; k = np.searchsorted(z, q + np.timedelta64(16, "h"), side="right") - 1
        ok[idx] = (k >= 0) & (q - z[np.maximum(k, 0)] <= np.timedelta64(550, "D"))
    u = u[ok].sort_values(["i", "dol", "j"], ascending=[True, False, True]).drop_duplicates(["i", "cik"])
    u = u.groupby("i").head(1000).copy(); u["posto"] = u.groupby("i").cumcount()
    return u.reset_index(drop=True)


def carica():
    return {k: pd.read_parquet(D / f"barre_{k}.parquet") for k in ("C", "O", "CR", "DOL")}


def casi():
    T = carica(); s = spy(); cal = s.index; a = comunicati(); u = universo(T)
    u.to_parquet(D / "universo.parquet", index=False)
    sic = pd.read_csv(DATI / "p184" / "settori.csv").dropna(); sic = dict(zip(sic.cik.astype("int64"), (sic.sic.astype("int64") // 10)))
    u["sic3"] = u.cik.map(sic)
    C = T["C"].to_numpy(); ex = np.full(C.shape, np.nan); ex[1:] = C[1:] / C[:-1] - 1; ex -= s.C.pct_change().to_numpy()[:, None]
    giorno = {(i, c): (j, p) for i, c, j, p in zip(u.i, u.cik, u.j, u.posto)}
    membri = {k: x.cik.to_numpy() for k, x in u.dropna(subset=["sic3"]).groupby(["i", "sic3"])}
    rea = {c: x.r.to_numpy() for c, x in a[a.tenuto].groupby("cik")}                  # giorni di reazione (un comunicato per trimestre)
    grezzi = {c: (x.r.to_numpy(), x.ny.to_numpy()) for c, x in a.groupby("cik")}
    cn = cal.to_numpy(); R = []
    for c, giorni in rea.items():
        if c not in sic: continue
        for r0 in giorni:
            d = cal.searchsorted(pd.Timestamp(r0) + pd.Timedelta(days=364))
            if pd.Timestamp(r0) + pd.Timedelta(days=364) < cal[0] or d >= len(cal) or d < 3: continue
            i = d - 3
            if (i, c) not in giorno: continue
            j, posto = giorno[(i, c)]; t = cn[i]
            gr, gny = grezzi[c]
            if ((gr <= t) & (gr > t - np.timedelta64(45, "D"))).any(): continue
            if ((gny < cn[d - 2] + np.timedelta64(570, "m")) & (gny > t - np.timedelta64(45, "D")) & (gr > t)).any(): continue
            da = cn[d] - np.timedelta64(45, "D"); giorni_v, vicini = set(), 0
            for v in membri.get((i, sic[c]), ()):
                if v == c or v not in rea: continue
                z = rea[v]; z = z[(z >= da) & (z <= t)]
                if len(z): vicini += 1; giorni_v.update(z)
            if vicini < 2: continue
            k = cal.searchsorted(pd.DatetimeIndex(sorted(giorni_v))); x = ex[k, j]
            if not np.isfinite(x).any(): continue
            succ = gr[(gr > t)]
            R.append((int(c), int(j), int(i), int(d), float(np.nansum(x)), vicini, len(k), int(posto), int(cal.searchsorted(succ[0])) if len(succ) else -1))
    k = pd.DataFrame(R, columns=["cik", "j", "i", "d", "P", "vicini", "giorni_vicini", "posto", "reazione_vera"])
    k = k.sort_values(["i", "cik", "d"]).drop_duplicates(["i", "cik"]).reset_index(drop=True)
    k.to_parquet(D / "casi.parquet", index=False)
    l, c = scegli(k, k.P.to_numpy(), cal)
    e = cal[k.d.to_numpy() - 2].year; dentro = (k.d + 1 < len(cal)) & (e >= 2016)
    t = pd.DataFrame({"anno": e, "tutti": 1, "lunghi": l, "corti": c})[dentro].groupby("anno").sum()
    RIS.mkdir(exist_ok=True); t.to_csv(RIS / "casi_per_anno.csv")
    print(t.T.to_string()); n = u.groupby("i").size(); print("universo per giorno: mediana", int(n.median()), "min", int(n.min()), "| con SIC", round(float(u.sic3.notna().mean()), 3), "| vicini mediani per caso", int(k.vicini.median()))


def scegli(k, P, cal, minimo=50):
    """Lungo e corto di ogni caso con le soglie dei casi dei 90 giorni prima. k ordinato per i."""
    g = cal.to_numpy()[k.i.to_numpy()]; l = np.zeros(len(k), bool); c = np.zeros(len(k), bool)
    for t in np.unique(g):
        a, b, fine = np.searchsorted(g, t - np.timedelta64(90, "D")), np.searchsorted(g, t), np.searchsorted(g, t, side="right")
        if b - a < minimo: continue
        lo, hi = np.quantile(P[a:b], [0.2, 0.8]); l[b:fine] = P[b:fine] <= lo; c[b:fine] = P[b:fine] >= hi
    return l, c


if __name__ == "__main__": {"barre": barre, "controlli": controlli, "casi": casi}[sys.argv[1]]()
