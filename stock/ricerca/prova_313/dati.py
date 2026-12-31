"""Prova 313: prezzi, universo, dieci liste e segnale (nessun rendimento). Uso: python3 -m stock.ricerca.prova_313.dati"""
import re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import taglia
from stock.ricerca.scarica_conti import VOCI

DATI = Path(__file__).resolve().parent.parent / "dati"; D = DATI / "p313"; FINE = pd.Timestamp("2024-12-31")
FONDO = re.compile(r"\b(?:ETF|ETFs|ETN|ETNs|ETP|Fund|Funds|iShares|iPath|SPDR|ProShares|Direxion|VelocityShares|MicroSectors|PowerShares|Trust Units|QQQ Trust|[23]X)\b|"
                   r"^(?:Vanguard|WisdomTree (?!Investments|Inc)|VanEck|Global X|Invesco (?!Ltd|Mortgage)|First Trust (?!Bancorp))", re.I)
NOTI = set("VXX VXXB VIXY UVXY SVXY TVIX XIV UGAZ DGAZ UWT DWT UWTI DWTI USLV DSLV JNUG JDST NUGT DUST UCO SCO BOIL KOLD USO UNG AGQ ZSL GUSH DRIP LABU LABD SOXL SOXS TQQQ SQQQ "
           "SPY IVV VOO QQQ IWM DIA GLD SLV TLT HYG LQD EEM EFA XLE XLF XLK XLV XLI XLP XLU XLY XLB XLRE XLC GDX GDXJ VTI".split())
R_TAGS = ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet", "RevenueFromContractWithCustomerIncludingAssessedTax"]
COSTI = ["CostOfRevenue", "CostOfGoodsAndServicesSold", "CostOfGoodsSold"]
NI = ["NetIncomeLoss", "NetIncomeLossAvailableToCommonStockholdersBasic", "ProfitLoss"]
CFO = ["NetCashProvidedByUsedInOperatingActivities", "NetCashProvidedByUsedInOperatingActivitiesContinuingOperations"]
SE = ["StockholdersEquity", "StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest"]
AZ = ["CommonStockSharesOutstanding", "EntityCommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"]


def prezzi():
    """Tavole giorni x serie: apertura e chiusura corrette, chiusura grezza, dollari."""
    leg = pd.read_parquet(DATI / "legame_tutte.parquet", columns=["col"])
    p = pd.read_parquet(DATI / "barre_tutte.parquet", filters=[("col", "in", sorted(set(leg.col)))])
    p = p[(p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.o_a > 0) & (p.data <= FINE)]
    nome = p.groupby("col").simbolo.first()
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)).astype("float64" if k in ("o_a", "c_a") else "float32") for k in ("o_a", "c_a", "c_r", "dollari")}
    del p
    R = pd.read_csv(ELENCO, keep_default_na=False); K = T["c_a"].index
    per_simbolo = nome.reset_index().groupby("simbolo").col.apply(list).to_dict(); quali = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in per_simbolo.get({"UTX": "RTX"}.get(s, s), []):
                if T["c_r"].at[g, c] > 0: quali.setdefault(s, c)
    cc, oo = correggi(pd.DataFrame({s: T["c_a"][c] for s, c in quali.items()}), pd.DataFrame({s: T["o_a"][c] for s, c in quali.items()}))
    for s, c in quali.items(): T["c_a"][c] = cc[s]; T["o_a"][c] = oo[s]
    return T, nome


def conti():
    P = []
    ciks = set(pd.read_parquet(DATI / "legame_tutte.parquet", columns=["cik"]).cik.dropna().astype(int))
    for f in sorted((DATI / "conti").glob("*.parquet")):
        if f.stem < "2013q1": continue
        x = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "sic", "form", "period", "accettato"])
        x = x[x.value.notna() & x.cik.isin(ciks) & x.uom.isin(["USD", "shares"]) & (x.accettato <= FINE + pd.Timedelta(1, "D"))]
        x = x[x.form.str[:4].isin(["10-K", "10-Q", "20-F", "40-F"])].drop(columns="uom")
        x["ddate"] = pd.to_datetime(x.ddate.astype(str), format="%Y%m%d", errors="coerce")
        x["period"] = pd.to_datetime(x.period.astype(str), format="%Y%m%d", errors="coerce")
        x = x.astype({"tag": pd.CategoricalDtype(sorted(VOCI)), "qtrs": "float32"}).drop(columns="form")
        P.append(x)
    x = pd.concat(P, ignore_index=True)
    x["giorno"] = x.accettato.dt.normalize()
    sic = x.drop_duplicates("cik", keep="last").set_index("cik").sic
    x = x[x.ddate.notna() & x.period.notna()].drop_duplicates(["adsh", "tag", "ddate", "qtrs"])[["cik", "tag", "ddate", "qtrs", "value", "period", "giorno", "accettato"]]
    x["tag"] = x.tag.astype(object)
    return x.sort_values(["cik", "accettato"], ignore_index=True), sic


class Societa:
    """I numeri di una società noti prima del giorno d."""
    def __init__(self, x):
        self.r = list(zip(x.giorno.values.astype("datetime64[D]").astype(int), x.tag, x.ddate.values.astype("datetime64[D]").astype(int), x.qtrs.astype(int), x.value, x.period.values.astype("datetime64[D]").astype(int)))
        self.i = 0; self.v = {}                      # (voce, trimestri) -> {giorno del dato: valore}; l'ultimo deposito vince

    def avanza(self, d):
        while self.i < len(self.r) and self.r[self.i][0] < d:
            _, tag, dd, q, val, _p = self.r[self.i]
            self.v.setdefault((tag, q), {})[dd] = val; self.i += 1

    def vicino(self, tag, q, quando, toll=45):
        s = self.v.get((tag, q))
        if not s: return None
        k = min(s, key=lambda z: abs(z - quando))
        return s[k] if abs(k - quando) <= toll else None

    def ultimo(self, tags, q, d, vecchio=500):
        """(giorno del dato, valore, voce) più recente fra le voci, in ordine di preferenza a parità."""
        best = None
        for t in tags:
            s = self.v.get((t, q))
            if s:
                k = max(s)
                if k >= d - vecchio and (best is None or k > best[0]): best = (k, s[k], t)
        return best

    def dodici(self, tags, d):
        """Ultimi 12 mesi di un flusso: (fine, valore)."""
        anno = self.ultimo(tags, 4, d)
        meglio = (anno[0], anno[1]) if anno else None
        for t in tags:
            for q in (3, 2, 1):
                s = self.v.get((t, q))
                if not s: continue
                k = max(s)
                if k < d - 500 or (meglio and k <= meglio[0]): continue
                prima = self.vicino(t, q, k - 365, 20); intero = self.vicino(t, 4, k - int(q * 91.3), 20)
                if prima is not None and intero is not None: meglio = (k, intero + s[k] - prima)
        return meglio


def universo(T, nome, K, fine_mese, sic):
    cols = np.array(T["c_a"].columns); j = {c: i for i, c in enumerate(cols)}
    med = T["dollari"].fillna(0).rolling(63, min_periods=15).median().to_numpy()
    cr = T["c_r"].to_numpy()
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    brutti = NOTI | {s for s, n in tit.items() if FONDO.search(n)}
    fondi = {int(c) for c, s in sic.items() if str(s) in ("6221", "6722", "6726")}
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    L = L[L.col.isin(cols) & ~L.simbolo.isin(brutti) & L.cik.notna() & ~L.cik.isin(fondi)].copy(); L["cik"] = L.cik.astype(int); L["j"] = L.col.map(j)
    U = []
    for t in fine_mese:
        g = K[t]; x = L[(L.da <= g) & (L.a >= g)]
        x = x[(cr[t, x.j] >= 5) & (med[t, x.j] > 0)]
        x = x.assign(med=med[t, x.j.to_numpy()]).sort_values("med", ascending=False).drop_duplicates("j").drop_duplicates("cik").head(1000)
        U.append(x[["cik", "j", "med"]].assign(t=t))
    return pd.concat(U, ignore_index=True), sorted({tit.get(c, "") for c in L.simbolo.unique() if re.search(r"Trust\b|Index|Shares Trust", tit.get(c, ""), re.I)})


def main():
    D.mkdir(parents=True, exist_ok=True)
    T, nome = prezzi(); K = T["c_a"].index
    cols = np.array(T["c_a"].columns)
    fine_mese = [int(t) for t in pd.Series(np.arange(len(K)), index=K).groupby(K.to_period("M")).last()]
    X, sic = conti()
    U, sospetti = universo(T, nome, K, fine_mese, sic)
    (D / "nomi_con_trust.txt").write_text("\n".join(sospetti))
    X = X[X.cik.isin(set(U.cik))].copy()
    Soc = {int(c): Societa(g) for c, g in X.groupby("cik", sort=False)}; del X
    fr = pd.read_parquet(DATI / "azioni_frontespizio.parquet"); fr = fr[(fr.azioni >= 1e6) & fr.cik.isin(set(U.cik))].copy()
    fr["data"] = pd.to_datetime(fr.data)
    fr["noto"] = fr.depositato.dt.normalize().fillna(fr.data + pd.Timedelta(75, "D"))
    giorni = lambda s: s.values.astype("datetime64[D]").astype(int)
    FR = {int(c): (giorni(g.noto), giorni(g.data), g.azioni.to_numpy(float)) for c, g in fr.groupby("cik")}
    op = pd.read_csv(D / "frazionamenti.csv")
    FZ = {}
    for s, g, f in op[["simbolo", "giorno", "fattore"]].itertuples(index=False):
        FZ.setdefault(s, []).append((np.datetime64(g, "D").astype(int), f))

    def fattore(s, da, a):
        return float(np.prod([f for g, f in FZ.get(s, []) if da < g <= a])) if s in FZ else 1.0

    def azioni(cik, d, quando):
        """Azioni note prima di d riferite al dato più vicino a `quando`: (giorno del dato, numero)."""
        if cik in FR:
            noto, data, n = FR[cik]; m = (noto < d) & (np.abs(data - quando) <= (500 if quando == d else 75))
            if m.any():
                i = np.flatnonzero(m); k = i[np.argmin(np.abs(data[i] - quando))]
                if quando != d or data[k] >= d - 200: return data[k], n[k]
        S = Soc.get(cik)
        if S:
            for tag in AZ:
                for q in (0, 1, 2, 3, 4):
                    s = S.v.get((tag, q))
                    if s:
                        k = min(s, key=lambda z: abs(z - quando))
                        if abs(k - quando) <= (500 if quando == d else 75) and s[k] >= 1e6: return k, s[k]
        return None

    ca = T["c_a"].to_numpy(); cr = T["c_r"].to_numpy(); cf = T["c_a"].ffill(limit=5).to_numpy()
    with np.errstate(invalid="ignore"):
        rg = ca[1:] / cf[:-1] - 1
    rg = np.vstack([np.full((1, ca.shape[1]), np.nan), rg])
    R = []
    for m, t in enumerate(fine_mese):
        g = K[t]; d = int(np.datetime64(g, "D").astype(int)); u = U[U.t == t]; jj = u.j.to_numpy()
        V = {k: np.full(len(u), np.nan) for k in range(1, 11)}
        if m >= 1:
            V[8] = ca[t, jj] / cf[fine_mese[m - 1], jj] - 1
        if m >= 12 and g.year >= 2017:
            V[7] = cf[fine_mese[m - 1], jj] / cf[fine_mese[m - 12], jj] - 1
        if t >= 20:
            x = rg[t - 20:t + 1][:, jj]; n = np.isfinite(x).sum(0)
            V[9] = np.where(n >= 15, np.max(np.where(np.isfinite(x), x, -np.inf), axis=0), np.nan)
        if t >= 251 and g.year >= 2017:
            x = ca[t - 251:t + 1][:, jj]; n = np.isfinite(x).sum(0)
            V[10] = np.where(n >= 240, ca[t, jj] / np.max(np.where(np.isfinite(x), x, -np.inf), axis=0) - 1, np.nan)     # più vicino a zero = meglio
        for i, (cik, j) in enumerate(zip(u.cik, jj)):
            S = Soc.get(int(cik))
            if S: S.avanza(d)
            s = nome[cols[j]]
            az = azioni(int(cik), d, d)
            cap = None
            if az:
                n_oggi = az[1] * fattore(s, az[0], d); cap = n_oggi * float(cr[t, j])
                prima = azioni(int(cik), d, d - 365)
                if prima and az[0] - prima[0] > 250:
                    V[6][i] = az[1] / (prima[1] * fattore(s, prima[0], az[0])) - 1
            if not S: continue
            se = S.ultimo(SE, 0, d); at = S.ultimo(["Assets"], 0, d); ni = S.dodici(NI, d); cfo = S.dodici(CFO, d)
            if cap and cap > 0:
                if se: V[1][i] = se[1] / cap
                if ni: V[2][i] = ni[1] / cap
            if at and at[1] > 0:
                gp = S.dodici(["GrossProfit"], d)
                if not gp or gp[0] < at[0] - 200:
                    ri = S.dodici(R_TAGS, d); co = S.dodici(COSTI, d)
                    gp = (ri[0], ri[1] - co[1]) if ri and co and abs(ri[0] - co[0]) <= 20 else None
                if gp: V[3][i] = gp[1] / at[1]
                pa = S.vicino("Assets", 0, at[0] - 365)
                if pa and pa > 0: V[4][i] = at[1] / pa - 1
                if ni and cfo and abs(ni[0] - cfo[0]) <= 20: V[5][i] = (ni[1] - cfo[1]) / at[1]
        alto = {1: True, 2: True, 3: True, 4: False, 5: False, 6: False, 7: True, 8: False, 9: False, 10: True}
        tab = u.assign(mese=str(g.to_period("M")), col=cols[jj], simbolo=[nome[c] for c in cols[jj]])
        for k, v in V.items():
            voto = np.zeros(len(u), int); ok = np.flatnonzero(np.isfinite(v))
            esiste = len(ok) >= 50
            if esiste:
                q = int(round(len(ok) / 5))
                ordine = ok[np.lexsort((-u.med.to_numpy()[ok], -v[ok] if alto[k] else v[ok]))]
                voto[ordine[:q]] = 1
                peggio = ok[np.lexsort((-u.med.to_numpy()[ok], v[ok] if alto[k] else -v[ok]))]
                voto[peggio[:q]] = -1
            tab[f"l{k}"] = voto; tab[f"c{k}"] = len(ok); tab[f"e{k}"] = esiste
        R.append(tab)
    A = pd.concat(R, ignore_index=True)
    A["netto"] = A[[f"l{k}" for k in range(1, 11)]].sum(axis=1)
    A["segnale"] = np.nan
    mesi = list(A.mese.unique())
    for a, b in zip(mesi[:-1], mesi[1:]):
        p = A[A.mese == a].set_index("cik"); q = A[A.mese == b]
        s = np.zeros(len(q))
        for k in range(1, 11):
            if p[f"e{k}"].iloc[0] and q[f"e{k}"].iloc[0]:
                s += q[f"l{k}"].to_numpy() - q.cik.map(p[f"l{k}"]).fillna(0).to_numpy()
        A.loc[q.index, "segnale"] = s
    A.to_parquet(D / "segnale.parquet", index=False)
    cop = A.groupby(A.mese.str[:4])[[f"c{k}" for k in range(1, 11)]].mean().round(0).astype(int)
    print("universo per mese", int(A.groupby("mese").size().min()), int(A.groupby("mese").size().max()))
    print(cop.to_string())


if __name__ == "__main__":
    main()
