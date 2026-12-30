"""Prova 232: serie, pannello, legame con le societa', universo del mese, aste. Solo fino al 31/12/2024. Nessun rendimento di strategia.
Uso: python3 -m stock.ricerca.prova_232.dati serie | universo | aste"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import attacca
from stock.ricerca.rettifiche import correggi, sospetti, ELENCO
from stock.ricerca.vault import controlla_serie
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_214.dati import lega, vietati          # codice riusato: legame sul pannello e filtro dei nomi
from stock.ricerca.prova_232.scarica import D, ASOF, FINE, pagine

DATI = D.parent


def spy():
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    d = d[(d.index >= "2016-01-04") & (d.index <= FINE)]
    return d["Adj Close"].astype(float)


def serie():
    """Unisce le serie (simbolo, asof) con almeno 3 mesi identici; tiene le candidate con un mese sopra 1 miliardo di dollari."""
    L = []
    for a in ASOF:
        d = pd.read_parquet(D / f"mensili_{a or 'oggi'}.parquet"); d["asof"] = a; L.append(d)
    d = pd.concat(L, ignore_index=True); d = d[d.v > 0].reset_index(drop=True)
    d["k"] = d.sim + "|" + d["asof"]; cod = pd.factorize(d.k)[0]; n = np.bincount(cod); padre = np.arange(len(n))

    def radice(i):
        while padre[i] != i: padre[i] = padre[padre[i]]; i = padre[i]
        return i
    m = pd.DataFrame({"g": d.g, "c": d.c, "v": d.v, "s": cod})
    m["primo"] = m.groupby(["g", "c", "v"]).s.transform("first")
    q = m[m.primo != m.s].groupby(["s", "primo"]).size()
    for (a, b), k in q.items():
        if k >= min(3, n[a], n[b]): padre[radice(a)] = radice(b)
    d["gruppo"] = np.array([radice(i) for i in range(len(n))])[cod]; d["dol"] = d.v * d.vw
    R, persi, tot = [], 0, 0
    info = d.groupby(["gruppo", "sim", "asof"]).agg(mesi=("g", "size"), dol=("dol", "max"), ultimo=("g", "max")).reset_index()
    info["oggi"] = info["asof"] == ""
    grandi = info.groupby("gruppo").dol.max(); grandi = set(grandi[grandi >= 1e9].index)
    for g, x in info[info.gruppo.isin(grandi)].groupby("gruppo"):
        r = x.sort_values(["mesi", "oggi", "ultimo"], ascending=False).iloc[0]; R.append((r.sim, r["asof"]))
        y = d[d.gruppo == g]; tot += y.g.nunique(); persi += y.g.nunique() - r.mesi
    E = pd.DataFrame(R, columns=["sim", "asof"]); E.to_csv(D / "serie.csv", index=False)
    print("serie scaricate:", len(n), "| gruppi:", d.gruppo.nunique(), "| candidate:", len(E), "| da asof passato:", int((E["asof"] != "").sum()), "| mesi persi scegliendo la serie piu' lunga:", persi, "su", tot)


def nome(sim, a): return sim if not a else f"{sim}~{a[:4]}"


def lungo():
    E = pd.read_csv(D / "serie.csv", dtype=str, keep_default_na=False); L = []
    for a, x in E.groupby("asof"):
        r, t = (pd.read_parquet(D / f"giorni_{k}_{a or 'oggi'}.parquet").drop_duplicates(["sim", "g"]) for k in ("raw", "all"))
        j = r.merge(t[["sim", "g", "o", "c"]], on=["sim", "g"], how="left", suffixes=("_r", "")); j["col"] = [nome(s, a) for s in j.sim]; j["asof"] = a; L.append(j)
    return pd.concat(L, ignore_index=True)


def universo():
    s = spy(); cal = s.index; controlla_serie(s)
    d = lungo(); rep = {}
    fuori = int((~d.g.isin(cal)).sum()); d = d[d.g.isin(cal) & (d.c_r > 0) & (d.c > 0) & (d.v > 0)].copy()
    rep["barre"], rep["barre_fuori_calendario"] = len(d), fuori
    # doppioni giornalieri fra serie diverse
    d["col_i"] = pd.factorize(d.col)[0]; n = np.bincount(d.col_i)
    d["primo"] = d.groupby(["g", "c_r", "v"]).col_i.transform("first")
    q = d[d.primo != d.col_i].groupby(["col_i", "primo"]).size(); togli = set()
    for (a, b), k in q.items():
        if k >= 0.6 * min(n[a], n[b]) and a not in togli and b not in togli: togli.add(a if n[a] <= n[b] else b)
    rep["serie_doppie_tolte"] = len(togli); d = d[~d.col_i.isin(togli)]
    giorni = d.groupby("g").size().reindex(cal).fillna(0); rep["serie_per_giorno_min_max"] = [int(giorni.min()), int(giorni.max())]
    rep["giorni_senza_barre"] = int((giorni == 0).sum())
    T = {k: d.pivot(index="g", columns="col", values=c).reindex(cal).astype("float64") for k, c in (("C", "c"), ("O", "o"), ("CR", "c_r"), ("V", "v"))}
    T["O"] = T["O"].where(T["O"] > 0)
    L = lega(T["CR"]); L.to_parquet(D / "legame.parquet", index=False)
    med = (T["CR"] * T["V"]).rolling(63, min_periods=63).median()
    mesi = cal.to_period("M"); primi = pd.Series(cal, index=mesi).groupby(level=0).min(); ultimi = pd.Series(cal, index=mesi).groupby(level=0).max()
    vie = vietati(); R = []
    for m in pd.period_range("2017-01", "2024-12", freq="M"):
        u = ultimi[m - 1]; x = pd.DataFrame({"med": med.loc[u], "px": T["CR"].loc[u]}).dropna(); x = x[x.px >= 5]
        x = x[[not ("~" not in c and c in vie) for c in x.index]]
        # attacca() lavora per serie: si passa la colonna, che e' il nome usato nel legame
        y = pd.DataFrame({"g": primi[m], "sim": x.index.to_numpy(), "col": x.index, "med": x["med"].to_numpy()})
        z = attacca(y, L); z = z[z.cik.notna()].nlargest(500, "med")
        R.append(pd.DataFrame({"mese": str(m), "col": z.col.to_numpy(), "cik": z.cik.astype("int64").to_numpy(), "med": z["med"].to_numpy(), "posto": np.arange(1, len(z) + 1)}))
    U = pd.concat(R, ignore_index=True); U.to_parquet(D / "universo.parquet", index=False)
    cols = sorted(U.col.unique())
    # correggi(): i nomi base possono ripetersi fra serie diverse, si passa a gruppi senza ripetizioni
    base = pd.Series([c.split("~")[0] for c in cols], index=cols); g = base.groupby(base).cumcount(); mercato = s.pct_change()
    for k in sorted(g.unique()):
        cc = g.index[g == k]
        C, O = correggi(T["C"][cc].set_axis(base[cc].to_numpy(), axis=1), T["O"][cc].set_axis(base[cc].to_numpy(), axis=1), mercato=mercato)
        T["C"][cc], T["O"][cc] = C.to_numpy(), O.to_numpy()
    for k in ("C", "CR", "V"): T[k][cols].astype("float32").to_parquet(D / f"barre_{k}.parquet", compression="zstd")
    noti = set(map(tuple, pd.read_csv(ELENCO, keep_default_na=False)[["simbolo", "giorno"]].to_numpy())); nuovi = []
    for c in cols:
        j = pd.concat([T["C"][c], T["CR"][c]], axis=1, keys="ar").dropna()
        for x in sospetti(j.a, j.r):
            if (c.split("~")[0], x[0]) not in noti: nuovi.append((c, *x))
    pd.DataFrame(nuovi, columns=["col", "giorno", "corretto", "grezzo", "fattore"]).to_csv(Path(__file__).with_name("sospetti_rettifiche.csv"), index=False)
    per = U.groupby("mese").size()
    rep.update({"serie_nell_universo": len(cols), "azioni_al_mese_min_max": [int(per.min()), int(per.max())], "serie_da_asof_passato": int(sum("~" in c for c in cols)), "sospetti_rettifiche_non_in_elenco": len(nuovi)})
    (Path(__file__).with_name("controllo_dati.json")).write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))


def aste():
    U = pd.read_parquet(D / "universo.parquet"); E = pd.read_csv(D / "serie.csv", dtype=str, keep_default_na=False)
    mappa = {nome(s, a): (s, a) for s, a in E.itertuples(index=False)}; lavori = []
    for a in ASOF:
        s = sorted(mappa[c][0] for c in U.col.unique() if mappa[c][1] == a)
        lavori += [(a, s[i:i + 50]) for i in range(0, len(s), 50)]

    def uno(l):
        a, s = l; par = {"start": "2016-12-01", "end": FINE + "T23:59:00Z", "feed": "sip", **({"asof": a} if a else {})}
        R = pagine("v2/stocks/auctions", "auctions", s, par)
        out = [(nome(k, a), r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]) for k, L in R.items() for r in L]
        return pd.DataFrame([x for x in out if x[2]], columns=["col", "g", "a"])
    with ThreadPoolExecutor(16) as ex: L = list(ex.map(uno, lavori))
    d = pd.concat(L, ignore_index=True); d["g"] = pd.to_datetime(d.g); d = d[d.g <= FINE].drop_duplicates(["col", "g"]); d["a"] = d.a.astype("float32")
    d.to_parquet(D / "aste.parquet", compression="zstd", index=False); print("aste:", len(d), "serie", d.col.nunique(), "ultimo giorno", str(d.g.max())[:10])


if __name__ == "__main__": {"serie": serie, "universo": universo, "aste": aste}[sys.argv[1]]()
