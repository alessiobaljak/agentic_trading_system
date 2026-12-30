"""Prova 254, primo passo: pannello, società, capitalizzazione, date dei ribilanciamenti, liste previste, entranti e uscenti. Nessun rendimento della strategia.
Uso: python3 -m stock.ricerca.prova_254.liste   ->  dati/p254/pannello.pkl, eventi.csv, fondi_esclusi.csv, controlli.txt"""
import glob, json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.legame import legame, attacca
from stock.ricerca.rettifiche import correggi

Q = Path(__file__).parent; D = Q.parent / "dati"; P = D / "p254"; FINE = pd.Timestamp("2024-12-31")
TAG = ["WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted", "WeightedAverageNumberOfDilutedSharesOutstanding",
       "CommonStockSharesOutstanding"]


def spy_yahoo():
    s = pd.read_csv(D / "SPY.csv", index_col=0, parse_dates=True); s = s[s.index <= FINE]
    adj = "AdjClose" if "AdjClose" in s.columns else "Adj Close"
    return pd.DataFrame({"Open": s.Open, "Close": s.Close, "Adj": s[adj]}).loc["2015-12-01":]


def pannello():
    d = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "v_a", "dollari"])
    d = d[(d.v_a > 0) & (d.c_a > 0) & (d.c_r > 0) & (d.data <= FINE)]
    base = d.col.str.split("~").str[0]; n = d[["col"]].assign(b=base).drop_duplicates().groupby("b").size()
    nome = {c: (b if n[b] == 1 else c) for c, b in zip(d.col, base)}; d = d.assign(k=d.col.map(nome))
    T = {x: d.pivot(index="data", columns="k", values=x).sort_index() for x in ("o_a", "c_a", "c_r", "dollari")}
    cal = spy_yahoo().loc["2016-01-01":].index
    T = {x: t.reindex(cal) for x, t in T.items()}
    T["c_a"], T["o_a"] = correggi(T["c_a"], T["o_a"])
    simbolo = d.drop_duplicates("k").set_index("k").simbolo
    return T, simbolo, cal


def ciks(T, simbolo):
    """Società di ogni serie (k) per anno: legame per simbolo, per serie identica di p196, poi elenco SEC."""
    L = legame(); R = pd.read_parquet(D / "p196" / "barre_CR.parquet"); R.index = pd.to_datetime(R.index); C = T["c_r"]; R = R.reindex(C.index)
    giorni = C.index[::21]; a = np.nan_to_num(C.loc[giorni].to_numpy("float64"), nan=-1.0); b = np.nan_to_num(R.loc[giorni].to_numpy("float64"), nan=-2.0)
    gemella = {}
    for j, k in enumerate(C.columns):
        v = a[:, j] > 0
        if v.sum() < 3: continue
        ug = (np.abs(b[v] - a[v, j][:, None]) < 0.005).sum(0); m = int(ug.argmax())
        if ug[m] >= max(3, 0.8 * v.sum()): gemella[k] = R.columns[m]
    M = pd.DataFrame([(g, k) for g in C.index[C.index.to_series().dt.month != C.index.to_series().shift(-1).dt.month] for k in C.columns], columns=["g", "k"])
    M = M[C.stack(future_stack=True).reindex(pd.MultiIndex.from_frame(M)).notna().to_numpy()].reset_index(drop=True)
    out = pd.array([pd.NA] * len(M), dtype="Int64")
    for chiavi in (M.k.map(gemella), M.k.map(simbolo)):
        x = attacca(M[["g"]].assign(sim=chiavi.fillna("-").astype(str)), L).cik.array
        out = pd.array(np.where(pd.isna(out), x, out), dtype="Int64")
    J = json.load(open(D / "sec_company_tickers.json")); S = {v["ticker"].replace("-", "."): v["cik_str"] for v in J.values()}
    x = pd.array(M.k.map(simbolo).map(S), dtype="Int64"); out = pd.array(np.where(pd.isna(out), x, out), dtype="Int64")
    M["cik"] = out
    M.loc[M.k.map(simbolo) == "SIVBQ", "cik"] = 719739                                # SVB: nel legame solo dal 2023
    # una serie senza società in un mese prende quella del mese vicino
    M["cik"] = M.sort_values("g").groupby("k").cik.transform(lambda s: s.ffill().bfill())
    return M, gemella


def conti():
    F = [f for f in sorted(glob.glob(str(D / "conti" / "*.parquet"))) if Path(f).stem >= "2014q1"]
    voci = TAG + ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "ProfitLoss", "EarningsPerShareBasic", "EarningsPerShareDiluted"]
    d = pd.concat([pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "value", "cik", "name", "sic", "form", "accettato"], filters=[("tag", "in", voci)]) for f in F])
    d = d[d.accettato <= FINE + pd.Timedelta("1D")]
    soc = d.sort_values("accettato").drop_duplicates("cik", keep="last").set_index("cik")[["name", "sic"]]
    d = d[d.form.str.match(r"10-[KQ]")].copy(); d["ddate"] = d.ddate.astype(str)
    d = d.sort_values(["adsh", "tag", "ddate", "qtrs"], ascending=[True, True, False, True]).drop_duplicates(["adsh", "tag"])
    v = d.pivot(index="adsh", columns="tag", values="value"); info = d.drop_duplicates("adsh").set_index("adsh")[["cik", "accettato"]]
    az = pd.Series(np.nan, index=v.index)
    for t in TAG:
        if t in v: az = az.fillna(v[t].where(v[t] > 1000))
    if (P / "classi.parquet").exists():                                          # più classi: si sommano le classi (classi.py)
        c = pd.read_parquet(P / "classi.parquet"); c = c[c.segments.str.fullmatch(r"ClassOfStock=[^;]+;") & (c.coreg == "") & c.tag.isin(TAG) & (c.value > 0)]; c["ddate"] = c.ddate.astype(str)
        c = c.sort_values(["adsh", "tag", "ddate", "qtrs"], ascending=[True, True, False, True]); c = c[c.ddate == c.groupby(["adsh", "tag"]).ddate.transform("max")].drop_duplicates(["adsh", "tag", "segments"])
        somma = c.groupby(["adsh", "tag"]).value.sum().unstack(); altro = pd.Series(np.nan, index=somma.index)
        for t in TAG:
            if t in somma: altro = altro.fillna(somma[t].where(somma[t] > 1000))
        az = az.fillna(altro.reindex(az.index))
    for n in ("NetIncomeLossAvailableToCommonStockholdersBasic", "NetIncomeLoss", "ProfitLoss"):
        for e in ("EarningsPerShareBasic", "EarningsPerShareDiluted"):
            if e in v and n in v:
                r = (v[n] / v[e].where(v[e].abs() >= 0.05)); az = az.fillna(r.where(r > 1000))
    s = info.join(az.rename("azioni")).dropna().sort_values(["cik", "accettato"])
    med = s.groupby("cik").azioni.transform(lambda x: x.rolling(8, min_periods=1).median())
    s["azioni"] = s.azioni.where(((s.azioni / med) < 30) & ((s.azioni / med) > 1 / 30), med)
    return s, soc


def frazionamenti(T):
    """Fattore cumulato dei frazionamenti: salti netti del rapporto grezzo/corretto."""
    f = (T["c_r"] / T["c_a"]).ffill(); r = f.shift(1) / f
    buoni = [1.5, 2, 2.5, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 40, 50]; buoni = np.array(buoni + [1 / x for x in buoni])
    x = r.to_numpy("float64"); y = np.ones_like(x); i, j = np.where(np.isfinite(x) & ((x > 1.4) | (x < 0.72)))
    for a, b in zip(i, j):
        m = buoni[np.argmin(np.abs(np.log(buoni / x[a, b])))]
        if abs(np.log(m / x[a, b])) < 0.03: y[a, b] = m
    return pd.DataFrame(y, index=r.index, columns=r.columns).cumprod()


def calendario_eventi(cal):
    E = []
    for y in range(2016, 2025):
        for m, tipo in ((5, "msci"), (11, "msci"), (3, "sp"), (9, "sp")):
            if tipo == "msci": reb = cal[(cal.year == y) & (cal.month == m)][-1]
            else:
                ven = pd.date_range(f"{y}-{m:02d}-01", periods=31, freq="D"); ven = [g for g in ven if g.month == m and g.weekday() == 4][2]; reb = cal[cal <= ven][-1]
            i = cal.get_loc(reb)
            if i >= 11: E.append(dict(tipo=tipo, reb=reb, segnale=cal[i - 11], entrata=cal[i - 10]))
    return sorted(E, key=lambda e: e["reb"])


def main():
    P.mkdir(exist_ok=True); T, simbolo, cal = pannello(); M, gemella = ciks(T, simbolo); azioni, soc = conti(); F = frazionamenti(T)
    fondi = soc[soc.sic.isin(["6221", "6726"]) | soc["name"].str.contains(r"\bETF\b|\bETN\b|\bFUNDS?\b", case=False, regex=True)]
    fondi.to_csv(Q / "fondi_esclusi.csv"); C = T["c_a"]; dol = T["dollari"].rolling(63, min_periods=1).mean()
    sett = C.resample("W-FRI").last(); rs = sett / sett.shift(1) - 1; rg = C / C.shift(1) - 1
    tb = pd.read_csv(D / "fred_DTB3.csv" if (D / "fred_DTB3.csv").exists() else D / "p61_fred_DTB3.csv"); tb.columns = ["g", "t"]; tb = pd.Series(pd.to_numeric(tb.t, errors="coerce").to_numpy(), index=pd.to_datetime(tb.g)).dropna() / 100
    per_cik = {c: x for c, x in azioni.groupby("cik")}
    mesi = pd.DatetimeIndex(sorted(M.g.unique()))

    def universo(s, n):
        prima = mesi[mesi <= s][-1]; m = M[(M.g == prima) & M.cik.notna()]
        vivi = C.loc[s]; righe = []
        for k, c in zip(m.k, m.cik):
            if c in fondi.index or c not in per_cik or not vivi.get(k, np.nan) > 0: continue
            x = per_cik[c]; x = x[x.accettato < s + pd.Timedelta(hours=16)]
            if x.empty or (s - x.accettato.iloc[-1]).days > 400: continue
            az, quando = x.azioni.iloc[-1], x.accettato.iloc[-1]
            prima_dep = F[k][:quando.normalize()]; fatt = F.at[s, k] / (prima_dep.iloc[-1] if len(prima_dep) else 1.0)
            righe.append((k, int(c), T["c_r"].at[s, k] * az * fatt, dol.at[s, k]))
        u = pd.DataFrame(righe, columns=["k", "cik", "cap", "dol"]).sort_values("dol", ascending=False).drop_duplicates("cik")
        return u.sort_values("cap", ascending=False).head(n)

    def prezzo(s, mesi_prima):
        return C.loc[:s - pd.DateOffset(months=mesi_prima)].ffill(limit=5).iloc[-1] if (s - pd.DateOffset(months=mesi_prima)) >= C.index[0] else pd.Series(np.nan, index=C.columns)

    def classifica(e):
        s = e["segnale"]; u = universo(s, 600 if e["tipo"] == "msci" else 500); k = list(u.k)
        p1, p13 = prezzo(s, 1)[k], prezzo(s, 13)[k]
        if e["tipo"] == "msci":
            p7 = prezzo(s, 7)[k]; rf = tb[:s].iloc[-1]; w = rs.loc[:s, k].iloc[-156:]; vol = w.std() * np.sqrt(52); vol = vol.where(w.count() >= 52)
            z = []
            for base, anni in ((p7, 0.5), (p13, 1.0)):
                v = (p1 / base - 1 - rf * anni) / vol; z.append((v - v.mean()) / v.std())
            punti = (z[0] + z[1]) / 2
        else:
            w = rg.loc[s - pd.DateOffset(months=13):s - pd.DateOffset(months=1), k]; vol = w.std().where(w.count() >= 200)
            v = (p1 / p13 - 1) / vol; punti = (v - v.mean()) / v.std()
        return punti.replace([np.inf, -np.inf], np.nan).dropna().sort_values(ascending=False, kind="stable"), u

    E = calendario_eventi(cal); liste, righe, note = {}, [], []
    for tipo, n in (("msci", 125), ("sp", 100)):
        prec = None
        for e in [x for x in E if x["tipo"] == tipo]:
            punti, u = classifica(e)
            note.append(f"{tipo} {e['reb'].date()} universo {len(u)} con punteggio {len(punti)} ultima cap {u.cap.min() / 1e9:.1f} mld")
            if len(punti) < 300: prec = None; continue
            lista = list(punti.index[:n]); cik = dict(zip(u.k, u.cik))
            if prec is not None:
                pl, pc = prec
                ent = [k for k in lista if cik[k] not in pc.values()]; usc = [k for k in pl if pc[k] not in {cik[x] for x in lista}]
                pool = [k for k in punti.index[:250] if cik[k] in set(pc.values())]
                righe.append(dict(tipo=tipo, ribilanciamento=e["reb"].date(), segnale=e["segnale"].date(), entrata=e["entrata"].date(), n_lista=len(lista), n_entranti=len(ent), n_uscenti=len(usc),
                                  entranti=" ".join(ent), uscenti=" ".join(usc), lista=" ".join(lista), pool_caso=" ".join(pool)))
            prec = (lista, {k: cik[k] for k in lista})
    ev = pd.DataFrame(righe).sort_values("ribilanciamento"); ev.to_csv(Q / "eventi.csv", index=False)
    cik_k = M.dropna(subset=["cik"]).drop_duplicates("k", keep="last").set_index("k").cik
    pd.to_pickle(dict(T=T, simbolo=simbolo, cal=cal, cik=cik_k, soc=soc), P / "pannello.pkl")
    # controlli dei dati: grandi società senza numero di azioni
    s = pd.Timestamp("2020-11-12"); top = T["dollari"].rolling(63, min_periods=1).mean().loc[s].where(C.loc[s].notna()).nlargest(700).index
    m = M[M.g == mesi[mesi <= s][-1]].set_index("k").cik
    senza = [k for k in top if pd.isna(m.get(k, pd.NA))]; senza_conti = [k for k in top if not pd.isna(m.get(k, pd.NA)) and m[k] not in per_cik]
    note.append(f"fra le 700 più scambiate al {s.date()}: senza società {len(senza)}: {' '.join(senza)}")
    note.append(f"con società ma senza 10-K/10-Q (straniere o fondi) {len(senza_conti)}: {' '.join(senza_conti)}")
    note.append(f"serie {C.shape[1]}, con gemella p196 {len(gemella)}, sedute {len(cal)}")
    (Q / "controlli.txt").write_text("\n".join(note) + "\n", encoding="utf-8")
    print(ev[["tipo", "ribilanciamento", "n_entranti", "n_uscenti"]].to_string(index=False))


if __name__ == "__main__": main()
