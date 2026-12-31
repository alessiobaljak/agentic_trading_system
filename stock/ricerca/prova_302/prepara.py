"""Prova 302: eventi (comunicato dei conti), universo, intensità dei riacquisti, date di entrata e uscita. Nessun rendimento. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_302.prepara mancanti | eventi"""
import glob, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie, pulito
from stock.ricerca.rettifiche import correggi, ELENCO

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_302")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p302"
FINE = pd.Timestamp("2024-12-31")
REP = "PaymentsForRepurchaseOfCommonStock"
CFO = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
AZ = ["CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]
FONDO = re.compile(r"\b(ETF|ETN|FUND|SPDR|ISHARES|PROSHARES|DIREXION|VANGUARD)\b", re.I)
NY = "America/New_York"


def sedute():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-01") & (s.Date <= FINE)])


def tavole(K):
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[b.data.isin(K)]
    nome = b.drop_duplicates("col").set_index("col").simbolo
    T = {k: b.pivot(index="data", columns="col", values=k).reindex(K) for k in ("o_a", "c_a", "c_r", "dollari")}
    del b
    R = pd.read_csv(ELENCO, keep_default_na=False)
    for s, giorni in R.groupby("simbolo").giorno:
        cols = [c for c in nome.index[nome.isin([s, "RTX" if s == "UTX" else s])] if any(pd.Timestamp(g) in K and T["c_r"].at[pd.Timestamp(g), c] > 0 for g in giorni)]
        for c in cols:
            cc, oo = correggi(pd.DataFrame({s: T["c_a"][c]}), pd.DataFrame({s: T["o_a"][c]}))
            T["c_a"][c], T["o_a"][c] = cc[s], oo[s]
    return T, nome


def universo(T, nome, K):
    """Matrici del giorno prima: mediana a 63 sedute, rango, prezzo."""
    med = T["dollari"].fillna(0).rolling(63).median()
    n = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    fondi = nome.index[nome.map(lambda s: bool(FONDO.search(n.get(s, ""))))]
    med[fondi] = np.nan
    prima_r, prima_d = T["c_r"].shift(1), T["dollari"].shift(1)
    med = med.shift(1).where((prima_r >= 5) & (med.shift(1) > 0))
    righe = []
    for g in K[63:]:
        x = med.loc[g].dropna().sort_values(ascending=False).head(1100)
        u = pd.DataFrame(dict(col=x.index, med=x.values, prezzo=prima_r.loc[g, x.index].values, d1=prima_d.loc[g, x.index].values))
        doppio = u.d1.notna() & u.duplicated(["prezzo", "d1"])
        u = u[~doppio].head(1000).assign(data=g)
        righe.append(u[["data", "col", "med", "prezzo"]])
    U = pd.concat(righe, ignore_index=True)
    U = attacca_serie(U).dropna(subset=["cik"])
    U["cik"] = U.cik.astype("int64")
    return U.sort_values(["data", "med"], ascending=[True, False]).drop_duplicates(["data", "cik"])


def comunicati(K):
    d = pd.read_parquet(D / "p184" / "depositi.parquet", columns=["cik", "form", "items", "acc", "utc"])
    x = C / "depositi_nuovi.parquet"
    if x.exists():
        d = pd.concat([d, pd.read_parquet(x)], ignore_index=True)
    d = d[(d.form == "8-K") & d["items"].str.contains("2.02", regex=False)].drop_duplicates(["cik", "acc"])
    ny = d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None)
    d = d.assign(ora=ny)[(ny >= "2015-12-01") & (ny < "2025-01-01")]
    apertura = K + pd.Timedelta("09:30:00")
    primo = apertura.searchsorted(d.ora.values, side="left")
    d = d.assign(i=primo + 1)
    d = d[d.i < len(K)]
    d = d.assign(data=K[d.i.to_numpy()])
    return d.sort_values("ora").drop_duplicates(["cik", "data"])[["cik", "data", "i", "ora"]]


def depositi_conti():
    F, V = [], []
    for f in sorted(glob.glob(str(D / "conti" / "*.parquet"))):
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "period", "accettato"])
        d = d[d.accettato < "2025-01-01"]
        F.append(d[["adsh", "cik", "form", "period", "accettato"]].drop_duplicates("adsh"))
        V.append(d[d.tag.isin(CFO + AZ)])
    for f in sorted(glob.glob(str(D / "conti_voci" / "*.parquet"))):
        d = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "period", "accettato"], filters=[("tag", "==", REP)])
        d = d[d.accettato < "2025-01-01"]
        V.append(d)
    F = pd.concat(F, ignore_index=True).drop_duplicates("adsh")
    F = F[F.form.str.match(r"10-[KQ]")]
    F["periodo"] = pd.to_datetime(F.period, format="%Y%m%d", errors="coerce")
    F = F.dropna(subset=["periodo"])
    V = pd.concat(V, ignore_index=True)
    V = V[V.adsh.isin(set(F.adsh))]
    V["d"] = pd.to_datetime(V.ddate.astype(str), format="%Y%m%d", errors="coerce")
    return F, V


def per_deposito(F, V):
    m = V.merge(F[["adsh", "periodo"]], on="adsh")
    m = m[(m.d == m.periodo) & m.qtrs.isin([1, 2, 3, 4]) & (m.uom == "USD")]
    rep, cfo = {}, {}
    for a, q, v in m[m.tag == REP][["adsh", "qtrs", "value"]].itertuples(index=False):
        rep.setdefault(a, {})[int(q)] = float(v)
    for a, q in m[m.tag.isin(CFO)][["adsh", "qtrs"]].itertuples(index=False):
        cfo.setdefault(a, set()).add(int(q))
    return rep, cfo


def trimestre(x, rep, cfo, T):
    """x: depositi della società noti a T, in ordine (periodo, accettato). Rende (riacquisti del trimestre o nan, periodo)."""
    ultimo = x.periodo.iloc[-1]
    if (T - ultimo).days > 200:
        return np.nan, None
    def ytd(a, k):
        if k in rep.get(a, {}):
            return rep[a][k]
        return 0.0 if k in cfo.get(a, ()) else None
    for a in x.adsh[x.periodo == ultimo].iloc[::-1]:
        ks = cfo.get(a) or set(rep.get(a, {}))
        if not ks:
            continue
        k = max(ks)
        v = ytd(a, k)
        if v is None:
            return np.nan, ultimo
        if k > 1:
            gg = (ultimo - x.periodo).dt.days
            p = None
            for b in x.adsh[(gg >= 70) & (gg <= 110)].iloc[::-1]:
                p = ytd(b, k - 1)
                if p is not None:
                    break
            if p is None:
                return np.nan, ultimo
            v -= p
        return (v if v >= 0 else np.nan), ultimo
    return np.nan, ultimo


def azioni(V, F):
    a = pd.read_parquet(D / "azioni_frontespizio.parquet")
    a["data"] = pd.to_datetime(a.data)
    noto = (a.depositato.dt.normalize() + pd.Timedelta(1, "D")).fillna(a.data + pd.Timedelta(75, "D"))
    parti = [pd.DataFrame(dict(cik=a.cik, noto=noto, data=a.data, rif=a.data, v=a.azioni))]
    m = V[V.tag.isin(AZ) & (V.uom == "shares")].merge(F[["adsh", "periodo"]], on="adsh")
    for tag in AZ:
        x = m[(m.tag == tag) & ((m.qtrs == 0) if tag == AZ[0] else True)]
        x = x.sort_values(["cik", "accettato", "d"]).drop_duplicates(["adsh"], keep="last")
        parti.append(pd.DataFrame(dict(cik=x.cik, noto=x.accettato.dt.normalize() + pd.Timedelta(1, "D"), data=x.d, rif=x.accettato.dt.normalize(), v=x.value)))
    return [{int(c): (g.noto.to_numpy(), g.data.to_numpy(), g.rif.to_numpy(), g.v.to_numpy(float)) for c, g in p[p.v >= 1e6].sort_values(["cik", "noto", "data"]).groupby("cik")} for p in parti]


def numero(N, cik, t):
    for j, fonte in enumerate(N):
        z = fonte.get(cik)
        if z is None:
            continue
        noto, data, rif, v = z
        ok = np.flatnonzero((noto <= t.to_datetime64()) & (data >= (t - pd.Timedelta(540, "D")).to_datetime64()))
        if len(ok):
            i = ok[data[ok] == data[ok].max()][-1]
            return v[i], pd.Timestamp(rif[i]), j
    return np.nan, None, -1


def main(cosa):
    C.mkdir(exist_ok=True)
    K = sedute()
    T, nome = tavole(K)
    U = universo(T, nome, K)
    if cosa == "mancanti":
        have = set(pd.read_csv(D / "p184" / "settori.csv").cik)
        m = sorted(set(U.cik) - have)
        pd.DataFrame(dict(cik=m, giorni=U[U.cik.isin(m)].groupby("cik").size().reindex(m).values)).to_csv(C / "cik_mancanti.csv", index=False)
        print("società nell'universo", U.cik.nunique(), "non in p184", len(m), "righe-giorno mancanti", round(float(U.cik.isin(m).mean()), 4))
        return
    U.to_parquet(C / "universo.parquet")
    E = comunicati(K)
    E = E.merge(U, on=["cik", "data"])
    F, V = depositi_conti()
    V = V[V.cik.isin(set(E.cik))]
    F = F[F.cik.isin(set(E.cik))]
    rep, cfo = per_deposito(F, V)
    N = azioni(V, F)
    FF = {int(c): g.sort_values(["periodo", "accettato"]) for c, g in F.groupby("cik")}
    s = pd.read_parquet(D / "p253" / "frazionamenti.parquet")
    s["g"] = pd.to_datetime(s.g); s["sim"] = s.sim.fillna("").map(pulito)
    s = s[(s.molt > 0) & (s.molt != 1) & (s.g <= FINE)].drop_duplicates(["sim", "g", "molt"])
    S = {k: list(zip(g.g, g.molt)) for k, g in s.groupby("sim")}
    righe = []
    for r in E.itertuples():
        g = r.data
        taglio = g + pd.Timedelta("15:45:00")
        x = FF.get(r.cik)
        x = x[x.accettato <= taglio] if x is not None else None
        q, periodo, fine_tri, i_u = np.nan, None, None, -1
        if x is not None and len(x):
            q, periodo = trimestre(x, rep, cfo, g)
            E0 = x.periodo.iloc[-1]
            if (g - E0).days <= 400:
                k = 1
                while (fine_tri := E0 + pd.offsets.MonthEnd(3 * k)) < g:
                    k += 1
                meta = pd.Timestamp(fine_tri.year, fine_tri.month, 15)
                j = K.searchsorted(meta) - 1
                uscita = K[j]
                if meta > FINE:
                    i_u = len(K)                              # esce dopo la fine dei dati: resta aperta
                elif r.i < j:
                    i_u = j
                else:
                    i_u = -1
        n, rif, fonte = numero(N, r.cik, g)
        molt = 1.0
        if rif is not None:
            for gg, m in S.get(pulito(nome[r.col]), []):
                if rif < gg <= g - pd.Timedelta(1, "D"):
                    molt *= m
        valore = n * molt * r.prezzo
        righe.append((q, q / valore if valore > 0 else np.nan, valore, fonte, i_u, periodo))
    z = pd.DataFrame(righe, columns=["q", "intensita", "valore", "fonte", "iu", "periodo"])
    E = pd.concat([E.reset_index(drop=True), z], axis=1)
    E["simbolo"] = E.col.map(nome)
    E.to_parquet(C / "eventi.parquet")
    v = E[E.iu >= 0]
    r = v[v.intensita >= 0.01]
    print("eventi nell'universo", len(E), "con uscita valida", len(v), "ricompratrici", len(r), "a riacquisti zero", int((v.q == 0).sum()), "non si sa", int(v.intensita.isna().sum()))
    print("primo evento", E.data.min().date(), "| società", E.cik.nunique(), "| intensità >10%", int((r.intensita > .10).sum()), ">25%", int((r.intensita > .25).sum()), ">100%", int((r.intensita > 1).sum()))
    print("fonte azioni (ricompratrici)", r.fonte.value_counts().to_dict())
    print(r.data.dt.year.value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main(sys.argv[1])
