"""Prova 336: prezzi, universo, annunci, segnale, soglie, tutti i casi candidati (nessun rendimento delle operazioni) e i dati di Alpaca (al massimo 30 richieste al minuto).
Uso: python3 -m stock.ricerca.prova_336.segnali candidati | aste | calo      Letture in AMBIGUITA.md."""
import re, sys, time
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq, requests

from stock.ricerca import rettifiche, serie_complete
from stock.ricerca.scarica_aste import scegli

DATI = Path(__file__).parents[1] / "dati"; CASA = DATI / "p336"; TMP = CASA / "tmp"
FONDO = r"\bETF\b|\bETN\b|\bFund\b|\bIndex\b|iShares|SPDR|ProShares|Direxion"
PAUSA = 2.05                                                              # al massimo 30 richieste al minuto, ritentativi compresi
NY = "America/New_York"


def spy_yahoo():
    s = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    return s[(s.index >= "2015-01-01") & (s.index <= "2024-12-31")]


def prezzi():
    """Barre con volume, senza titoli di prova, con le rettifiche applicate."""
    p = pq.read_table(DATI / "barre_tutte.parquet", read_dictionary=["col", "simbolo"]).to_pandas()
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")]
    finti = p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((p.simbolo == "IBO") & (p.data <= "2018-12-31"))
    p = p[~finti].sort_values(["col", "data"]).reset_index(drop=True)
    E = pd.read_csv(rettifiche.ELENCO, keep_default_na=False)
    q = p[p.simbolo.isin(set(E.simbolo))].astype({"simbolo": str, "col": str})
    q = q.merge(E[["simbolo", "giorno"]].assign(data=pd.to_datetime(E.giorno)), on=["simbolo", "data"])
    rest = list(dict.fromkeys(q.col))
    while rest:                                                          # due serie con lo stesso simbolo: giri separati
        x = p[p.col.isin(rest)].astype({"simbolo": str, "col": str})
        ora = x.groupby("col").simbolo.first().drop_duplicates()
        rest = [c for c in rest if c not in ora.index]
        x = x[x.col.isin(ora.index)]
        C = x.pivot(index="data", columns="simbolo", values="c_a"); O = x.pivot(index="data", columns="simbolo", values="o_a")
        C2, O2 = rettifiche.correggi(C, O)
        v = C2.stack()
        p.loc[x.index, "c_a"] = v.reindex(pd.MultiIndex.from_arrays([x.data, x.simbolo])).to_numpy()
    return p.drop(columns="o_a")


def universo(p):
    """Per ogni mese «vale» (il mese dopo): prime 1.000 società per mediana degli scambi, prezzo grezzo di almeno 5 $."""
    mese = p.data.dt.year * 12 + p.data.dt.month - 1
    u = p.assign(mese=mese).groupby(["mese", "col"], observed=True, sort=False).agg(simbolo=("simbolo", "first"), dol=("dollari", "median"), n=("data", "size"), data=("data", "max"), prezzo=("c_r", "last")).reset_index()
    ultimo = u.groupby("mese").data.max()
    u = u[(u.n >= 10) & (u.data == u.mese.map(ultimo)) & (u.prezzo >= 5)].astype({"col": str, "simbolo": str}).reset_index(drop=True)
    u = serie_complete.attacca_serie(u, L=pd.read_parquet(DATI / "legame_tutte.parquet")).dropna(subset=["cik"])
    u["cik"] = u.cik.astype("int64")
    A = pd.read_parquet(DATI / "p334" / "annunci.parquet", columns=["cik"])
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = u.simbolo.map(nomi).fillna("").str.contains(FONDO, regex=True) & ~u.cik.isin(set(A.cik))
    print("righe universo tolte perché fondi", int(fondo.sum()))
    u = u[~fondo].sort_values(["mese", "dol"], ascending=[True, False]).drop_duplicates(["mese", "cik"])
    u = u[u.groupby("mese").cumcount() < 1000].copy()
    u["vale"] = u.mese + 1
    return u[["vale", "col", "simbolo", "cik"]]


def annunci(sedute):
    a = pd.read_parquet(DATI / "p334" / "annunci.parquet")
    a = a[~a.cik.between(1068125, 1068128)]
    ny = a.ny.dt.tz_localize(None); giorno = ny.dt.normalize()
    i = sedute.searchsorted(giorno)
    seduta = (i < len(sedute)) & (sedute[np.minimum(i, len(sedute) - 1)] == giorno.to_numpy())
    i = np.where(seduta & (ny.dt.hour >= 16).to_numpy(), i + 1, i)
    a = a.assign(ny=ny, iR=i)
    a = a[a.iR < len(sedute)].sort_values(["cik", "ny"]).reset_index(drop=True)
    a["R"] = sedute[a.iR.to_numpy()]
    primo, ult, cik = [], None, None
    for c, r in zip(a.cik.to_numpy(), a.R):
        ok = c != cik or (r - ult).days > 40
        if ok: cik, ult = c, r
        primo.append(ok)
    return a, a[primo]


def candidati():
    y = spy_yahoo(); sedute = y.index; n = len(sedute); spy = y["Adj Close"].to_numpy()
    mese_s = (sedute.year * 12 + sedute.month - 1).to_numpy()
    p = prezzi(); u = universo(p)
    p = p[p.col.isin(set(u.col))].astype({"col": str, "simbolo": str})
    p[["col", "simbolo", "data", "c_a", "c_r"]].to_parquet(TMP / "prezzi.parquet", index=False)
    pos = pd.Series(np.arange(n), index=sedute)
    C = {}
    for col, x in p.groupby("col", sort=False):
        s = np.full(n, np.nan); s[pos.reindex(x.data).to_numpy().astype(int)] = x.c_a.to_numpy(); C[col] = s
    del p
    tutti, primi = annunci(sedute)
    di = {(v, c): (col, s) for v, col, s, c in u.itertuples(index=False)}

    def reazione(col, i):                                                # titolo meno SPY, chiusura R-2 -> chiusura R+1
        if i - 2 < 0 or i + 1 >= n: return np.nan
        s = C[col]; return s[i + 1] / s[i - 2] - spy[i + 1] / spy[i - 2]

    pool = []                                                            # i segnali veri dell'universo, per le soglie
    for c, i in zip(primi.cik.to_numpy(), primi.iR.to_numpy()):
        if i - 2 < 0 or i + 1 >= n: continue
        m = di.get((mese_s[i - 2], c))
        if m is None: continue
        v = reazione(m[0], i)
        if np.isfinite(v): pool.append((i + 1, v))
    pool.sort(); pi = np.array([x[0] for x in pool]); pv = np.array([x[1] for x in pool])
    soglie = np.full((n, 4), np.nan); quanti = np.zeros(n, int)
    for t in range(n):
        a, b = np.searchsorted(pi, t - 63), np.searchsorted(pi, t); quanti[t] = b - a
        if b - a >= 200: soglie[t] = np.quantile(pv[a:b], [.1, .9, .2, .8])

    per_cik = {c: (g.R.to_numpy(), g.iR.to_numpy()) for c, g in primi.groupby("cik")}
    tutti_di = {c: (g.ny.to_numpy(), g.R.to_numpy()) for c, g in tutti.groupby("cik")}
    P = primi.assign(iP=sedute.searchsorted(primi.R + pd.Timedelta(364, "D")))
    P = P[P.iP < n].drop_duplicates(["cik", "iP"])
    out, conteggi = [], {}
    for tipo, base, fine in (("P", P, 2), ("R", primi.assign(iP=primi.iR), 1)):
        righe, annullati, senza_uni = [], 0, 0
        inizio = int(sedute.searchsorted(pd.Timestamp("2016-01-04")))
        for c, i in zip(base.cik.to_numpy(), base.iP.to_numpy()):
            e = i - 2
            if e <= inizio or i + fine >= n: continue
            m = di.get((mese_s[e], c))
            if m is None: senza_uni += 1; continue
            col, sim = m; data = np.datetime64(sedute[i])
            if tipo == "P":                                              # già un 2.02 nei 45 giorni prima di P, noto alle 15:45 di P-2
                ny, R = tutti_di[c]; ordine = np.datetime64(sedute[e] + pd.Timedelta("15:45:00"))
                if ((R >= data - np.timedelta64(45, "D")) & (R < data) & (ny < ordine)).any(): annullati += 1; continue
            R, iR = per_cik[c]
            k = np.flatnonzero((R >= data - np.timedelta64(130, "D")) & (R <= data - np.timedelta64(60, "D")))
            if not len(k): continue
            j = iR[k[-1]]
            mj = di.get((mese_s[max(j - 2, 0)], c))
            seg = reazione(col, j)                                       # stessa serie di oggi
            if not np.isfinite(seg) or j + 1 >= e: continue
            vera = per_cik[c][1]
            righe.append((tipo, col, sim, c, int(e), int(i + fine), float(seg), *soglie[e], bool(((vera >= i - 1) & (vera <= i + 2)).any())))
        d = pd.DataFrame(righe, columns=["tipo", "col", "simbolo", "cik", "i_in", "i_out", "seg", "q10", "q90", "q20", "q80", "centro"])
        d = d.drop_duplicates(["cik", "i_in"]).dropna(subset=["q10"]).sort_values(["i_in", "cik"]).reset_index(drop=True)
        conteggi[tipo] = dict(casi=len(d), annullati=annullati, fuori_universo=senza_uni, sotto_q10=int((d.seg < d.q10).sum()), sopra_q90=int((d.seg > d.q90).sum()),
                              R_vera_dentro=round(float(d.centro.mean()), 3), primo=str(sedute[d.i_in.min()].date()))
        out.append(d)
    pd.concat(out, ignore_index=True).to_parquet(CASA / "candidati.parquet", index=False)
    print(conteggi)


ultima = [0.0]; richieste = [0]


def chiedi(percorso, par):
    par = dict(par)
    for k in range(60):
        time.sleep(max(0.0, PAUSA - (time.time() - ultima[0]))); ultima[0] = time.time(); richieste[0] += 1
        try: r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=60)
        except requests.RequestException: time.sleep(min(2 + 2 * k, 20)); continue
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(min(2 + 2 * k, 30)); continue
        m = re.search(r"invalid symbol: ([^\"\s}]+)", r.text)
        if r.status_code == 400 and m:
            resto = [s for s in par["symbols"].split(",") if s != m.group(1)]
            print("simbolo non accettato", m.group(1), flush=True)
            if not resto: return {}
            par["symbols"] = ",".join(resto); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def pagine(percorso, chiave, sim, par, asof=None):
    tok = None
    for j0 in range(0, len(sim), 150):
        tok = None
        while True:
            q = dict(par, symbols=",".join(sim[j0:j0 + 150]), limit=10000, feed="sip")
            if asof: q["asof"] = asof
            if tok: q["page_token"] = tok
            j = chiedi(percorso, q)
            yield from (j.get(chiave) or {}).items()
            tok = j.get("next_page_token")
            if not tok: break


def aste_righe(sim, da, a, asof=None):
    R = []
    for s, L in pagine("v2/stocks/auctions", "auctions", sim, dict(start=da, end=a + "T23:59:00Z"), asof):
        for r in L: R.append((s, r["d"], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]))
    return R


def tavola(R):
    d = pd.DataFrame(R, columns=["simbolo", "g", "ch"]); d["g"] = pd.to_datetime(d.g)
    return d.astype({"ch": float}).drop_duplicates(["simbolo", "g"])


def casi():
    d = pd.read_parquet(CASA / "candidati.parquet"); y = spy_yahoo()
    p = pd.read_parquet(TMP / "prezzi.parquet").rename(columns={"data": "g"})
    return d, y.index, p


def lontana(z):
    """Vero dove l'asta di chiusura manca o è lontana più del 5% dalla barra grezza."""
    return ~(np.abs(z.ch / z.c_r - 1) <= 0.05)


def aste():
    d, sedute, p = casi()
    serve = pd.concat([d[["col", "simbolo"]].assign(g=sedute[d.i_in]), d[["col", "simbolo"]].assign(g=sedute[d.i_out])]).drop_duplicates()
    mesi = serve.groupby(serve.g.dt.to_period("M"))
    for k, (m, x) in enumerate(mesi):                                     # primo giro, per mese; un file per mese, si può riprendere
        f = TMP / f"aste_{m}.parquet"
        if f.exists(): continue
        tavola(aste_righe(sorted(set(x.simbolo)), str(x.g.min().date()), str(x.g.max().date()))).to_parquet(f, index=False)
        if k % 12 == 0: print("primo giro", k + 1, "di", mesi.ngroups, "richieste", richieste[0], flush=True)
    a = pd.concat([pd.read_parquet(f) for f in sorted(TMP.glob("aste_2*.parquet"))]).drop_duplicates(["simbolo", "g"])
    z = serve.merge(p.drop(columns="simbolo"), on=["col", "g"]).merge(a, on=["simbolo", "g"], how="left")
    storto = z[lontana(z)]
    print("prezzi che servono", len(z), "senza asta o lontani al primo giro", len(storto), flush=True)
    A2 = []
    for k, (m, x) in enumerate(storto.groupby(storto.g.dt.to_period("M"))):   # secondo giro: col nome alla fine del mese del caso
        f = TMP / f"aste2_{m}.parquet"
        if not f.exists():
            tavola(aste_righe(sorted(set(x.simbolo)), str(x.g.min().date()), str(x.g.max().date()), asof=str(x.g.max().date()))).to_parquet(f, index=False)
        A2.append(pd.read_parquet(f))
        if k % 12 == 0: print("secondo giro", k + 1, "richieste", richieste[0], flush=True)
    a2 = pd.concat(A2).drop_duplicates(["simbolo", "g"])
    w = storto.drop(columns="ch").merge(a2, on=["simbolo", "g"], how="left")
    ancora = int(lontana(w).sum())
    print("ancora senza dopo il secondo giro", ancora, "in", w[lontana(w)].g.nunique(), "giorni", flush=True)
    base = z[~lontana(z)][["col", "simbolo", "g", "ch"]]
    tutte = pd.concat([base, w[~lontana(w)][["col", "simbolo", "g", "ch"]]])
    tutte.to_parquet(CASA / "aste.parquet", index=False)
    tavola(aste_righe(["SPY"], "2016-01-01", "2024-12-31")).to_parquet(CASA / "aste_spy.parquet", index=False)
    print("fatto, richieste", richieste[0])


def calo():
    """Regola 201. Minimo del giorno P-2 (barre giornaliere grezze): solo dove scende almeno del 10% si chiede il prezzo delle 15:45."""
    d, sedute, p = casi()
    x = d[["col", "simbolo", "i_in"]].drop_duplicates().copy()
    x["g"], x["ieri"] = sedute[x.i_in], sedute[x.i_in - 1]
    x = x.merge(p.drop(columns="simbolo"), on=["col", "g"], how="left")
    x = x.merge(p[["col", "g", "c_a"]].rename(columns={"g": "ieri", "c_a": "c_ieri"}), on=["col", "ieri"], how="left")

    def giornaliere(sim, da, a, asof=None):
        R = []
        for s, L in pagine("v2/stocks/bars", "bars", sim, dict(start=da, end=a, timeframe="1Day", adjustment="raw"), asof):
            R += [(s, r["t"][:10], r["l"], r["c"]) for r in L]
        t = pd.DataFrame(R, columns=["simbolo", "g", "minimo", "chiusura"]); t["g"] = pd.to_datetime(t.g)
        return t.astype({"minimo": float, "chiusura": float}).drop_duplicates(["simbolo", "g"])

    parti = []
    for k, (m, q) in enumerate(x.groupby(x.g.dt.to_period("M"))):
        f = TMP / f"min_{m}.parquet"
        if not f.exists():
            t = giornaliere(sorted(set(q.simbolo)), str(q.g.min().date()), str(q.g.max().date()))
            z = q.merge(t, on=["simbolo", "g"], how="left"); bad = z[~(np.abs(z.chiusura / z.c_r - 1) <= 0.05)]
            if len(bad):
                t2 = giornaliere(sorted(set(bad.simbolo)), str(bad.g.min().date()), str(bad.g.max().date()), asof=str(bad.g.max().date()))
                w = bad.drop(columns=["minimo", "chiusura"]).merge(t2, on=["simbolo", "g"], how="left")
                z = pd.concat([z.drop(bad.index), w])
            z.to_parquet(f, index=False)
        parti.append(pd.read_parquet(f))
        if k % 12 == 0: print("minimi, mese", str(m), "richieste", richieste[0], flush=True)
    z = pd.concat(parti, ignore_index=True)
    z["buono"] = np.abs(z.chiusura / z.c_r - 1) <= 0.05
    z["calo_minimo"] = z.minimo * z.c_a / z.c_r / z.c_ieri - 1
    chiedere = z[(~z.buono) | (z.calo_minimo <= -0.10)]
    print("casi", len(z), "senza minimo affidabile", int((~z.buono).sum()), "con minimo sotto -10%", int((z.calo_minimo <= -0.10).sum()), "giorni da chiedere", chiedere.g.nunique(), flush=True)
    R = []
    for k, (g, q) in enumerate(chiedere.groupby("g")):
        f = TMP / f"m1545_{g.date()}.parquet"
        if not f.exists():
            da = (g + pd.Timedelta("15:30:00")).tz_localize(NY).isoformat(); a = (g + pd.Timedelta("15:44:00")).tz_localize(NY).isoformat()
            r = [(s, L[-1]["c"]) for s, L in pagine("v2/stocks/bars", "bars", sorted(set(q.simbolo)), dict(start=da, end=a, timeframe="1Min", adjustment="raw"), asof=str(g.date())) if L]
            pd.DataFrame(r, columns=["simbolo", "p1545"]).astype({"p1545": float}).drop_duplicates("simbolo", keep="last").to_parquet(f, index=False)
        R.append(pd.read_parquet(f).assign(g=g))
        if k % 100 == 0: print("15:45, giorno", k + 1, "di", chiedere.g.nunique(), "richieste", richieste[0], flush=True)
    m = pd.concat(R, ignore_index=True)
    z = z.merge(m, on=["simbolo", "g"], how="left")
    adj = z.p1545 * z.c_a / z.c_r / z.c_ieri - 1
    z["calo1545"] = np.where((np.abs(z.p1545 / z.c_r - 1) <= 0.25), adj, np.nan)
    manca = ((~z.buono) | (z.calo_minimo <= -0.10)) & z.calo1545.isna()
    z.loc[manca, "calo1545"] = (z.c_a / z.c_ieri - 1)[manca]             # senza prezzo delle 15:45: vale la chiusura, si conta
    z["ripiego1545"] = manca
    z.loc[z.calo_minimo > -0.10, "calo1545"] = z.calo1545.where(z.calo1545.notna(), z.calo_minimo)
    z[["col", "simbolo", "i_in", "calo_minimo", "calo1545", "ripiego1545", "buono"]].to_parquet(CASA / "calo.parquet", index=False)
    print("senza prezzo delle 15:45 (vale la chiusura)", int(manca.sum()), "blocco alle 15:45", int((z.calo1545 <= -0.10).sum()), "richieste", richieste[0])


if __name__ == "__main__":
    {"candidati": candidati, "aste": aste, "calo": calo}[sys.argv[1]]()
