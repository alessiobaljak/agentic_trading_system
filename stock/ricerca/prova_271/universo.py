"""Prova 271: tabella mensile (un titolo per mese) con valore di borsa e ricambio. Nessun rendimento di portafoglio.
Scrive dati/p271/mesi.parquet (tutte le serie con società e numero di azioni) e dati/p271/senza.parquet."""
import glob, re
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.legame import attacca, legame
from stock.ricerca.dati_comuni import elenco_titoli

DATI = Path(__file__).resolve().parents[1] / "dati"; OUT = DATI / "p271"; ELENCO = Path(__file__).resolve().parents[1] / "rettifiche_sbagliate.csv"
FINE = pd.Timestamp("2024-12-31"); FRAZ = 1.2; SCADE = 400
VOCI = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic", "WeightedAverageNumberOfShareOutstandingBasicAndDiluted"]
# fondi e prodotti quotati che depositano 10-K (oro, materie prime, valute, monete digitali) o sfuggiti al nome
FONDI_MANO = set("GLD IAU SGOL SLV SIVR PPLT PALL GLDM USO UNG UCO SCO BOIL KOLD DBC DBA DBB DBE DBO GSG UUP FXE FXY FXB FXF FXC FXA IBIT FBTC GBTC BITB ARKB BITO ETHE ETHA VXX UVXY SVXY VIXY UGL AGQ ZSL GLL EUO YCS OUNZ BAR CORN WEAT SOYB CPER USL BNO UGA".split())
NOMI_FONDI = r"\bETF\b|\bETN\b|iShares|SPDR|ProShares|Direxion|Invesco DB|Vanguard|\b[23]X\b|Leveraged|Select Sector|VelocityShares|Closed.End|\bFund\b|Depositary Receipt|American Depositary|\bADR\b|\bADS\b|Warrant|\bUnits?\b|\bRights?\b|Preferred"


def calendario():
    s = pd.read_csv(DATI / "SPY.csv", usecols=["Date"]).Date
    g = pd.DatetimeIndex(pd.to_datetime(s)); return g[(g >= "2016-01-01") & (g <= FINE)]


def barre():
    d = pd.read_parquet(OUT / "barre.parquet")
    f = OUT / "extra.parquet"
    if f.exists():
        e = pd.read_parquet(f); d["sim"] = d.sim.astype(str)
        d = pd.concat([d[~d.sim.isin(set(e.sim))], e], ignore_index=True)
    d["sim"] = d.sim.astype(str)
    d = d.sort_values(["sim", "g"], ignore_index=True); d["ca"] = d.ca.astype("float64")
    # giorni corretti nel verso sbagliato da Alpaca (come rettifiche.correggi): i prezzi «all» di prima si riscalano, la notte vale zero
    w = pd.read_csv(ELENCO, keep_default_na=False); sim = d.sim.to_numpy(); g = d.g.to_numpy(); ca = d.ca.to_numpy().copy(); o, c = d.o.to_numpy("float64"), d.c.to_numpy("float64")
    for s, giorno in w[["simbolo", "giorno"]].sort_values("giorno").itertuples(index=False):
        a, b = sim.searchsorted(s, "left"), sim.searchsorted(s, "right"); i = a + g[a:b].searchsorted(np.datetime64(giorno))
        if i <= a or i >= b or g[i] != np.datetime64(giorno) or not (ca[i] > 0 and ca[i - 1] > 0): continue
        base = o[i] * ca[i] / c[i] if o[i] > 0 else ca[i]
        ca[a:i] *= base / ca[i - 1]
    d["ca"] = ca
    return d


def frazionamenti(d):
    f = d.c.astype("float64") / d.ca.astype("float64")
    j = f.shift(1) / f; j[d.sim != d.sim.shift(1)] = np.nan
    s = d.loc[(j >= FRAZ) | (j <= 1 / FRAZ), ["sim", "g"]].assign(j=j)
    s = s[np.isfinite(s.j) & (s.j > 0)]
    w = pd.read_csv(ELENCO, keep_default_na=False); male = set(zip(w.simbolo, pd.to_datetime(w.giorno)))
    return s[[k not in male for k in zip(s.sim, s.g)]]


def numeri():
    """Due tabelle: (cik, noto, rif, azioni) dal frontespizio e dalle voci dei conti (con la priorità della voce)."""
    K = []
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        if Path(f).stem < "2014q4": continue
        k = pd.read_parquet(f, columns=["adsh", "tag", "ddate", "qtrs", "uom", "value", "cik", "form", "accettato", "name", "sic"])
        K.append(k)
    k = pd.concat(K, ignore_index=True)
    forme = k[["cik", "form", "name", "sic", "accettato"]].copy()
    x = k[k.tag.isin(VOCI) & (k.uom == "shares") & (k.value > 0)].copy()
    x["pri"] = x.tag.map({t: i for i, t in enumerate(VOCI)}); x["rif"] = pd.to_datetime(x.ddate, format="%Y%m%d", errors="coerce")
    x = x.sort_values(["adsh", "tag", "rif", "qtrs"], ascending=[True, True, False, True]).drop_duplicates(["adsh", "tag"])
    x = x[x.accettato <= FINE + pd.Timedelta(1, "D")]
    fr = pd.read_parquet(DATI / "azioni_frontespizio.parquet"); fr["rif"] = pd.to_datetime(fr.data)
    fr["noto"] = fr.depositato.dt.normalize().fillna(fr.rif + pd.Timedelta(75, "D"))
    x["noto"] = x.accettato.dt.normalize()
    return fr[["cik", "noto", "rif", "azioni", "adsh"]], x[["cik", "noto", "rif", "value", "pri", "tag", "adsh"]].rename(columns={"value": "azioni"}), forme


def scegli(fr, x, ultimi):
    """Per ogni fine mese: cik, azioni, riferimento per i frazionamenti, fonte."""
    R = []
    for t in ultimi:
        a = fr[(fr.noto <= t) & (fr.rif >= t - pd.Timedelta(SCADE, "D"))].sort_values(["cik", "rif", "noto"]).drop_duplicates("cik", keep="last")
        a = a.assign(da=a.rif, fonte="frontespizio")[["cik", "azioni", "da", "fonte"]]
        b = x[(x.noto <= t) & (x.rif >= t - pd.Timedelta(SCADE, "D")) & ~x.cik.isin(set(a.cik))]
        b = b.sort_values(["cik", "rif", "noto", "pri"], ascending=[True, False, False, True]).drop_duplicates("cik")
        b = b.assign(da=b.noto, fonte=b.tag)[["cik", "azioni", "da", "fonte"]]
        R.append(pd.concat([a, b]).assign(t=t))
    return pd.concat(R, ignore_index=True)


def main():
    cal = calendario(); ultimi = pd.Series(cal).groupby(cal.to_period("M")).max().tolist()
    d = barre(); d = d[d.g.isin(cal)].copy(); d["m"] = d.g.dt.to_period("M")
    d["dol"] = d.c.astype("float64") * d.v
    g = d.groupby(["sim", "m"], sort=True)
    M = g.agg(n=("g", "size"), vol=("v", "sum"), dol=("dol", "sum"), t=("g", "last"), c=("c", "last"), ca=("ca", "last")).reset_index()
    primo = d[d.g == cal[0]].set_index("sim").ca
    M["ult"] = M.t.to_numpy() == pd.Series(ultimi, index=pd.PeriodIndex(ultimi, freq="M")).reindex(M.m).to_numpy()
    M["prec"] = M.ca.shift(1); M.loc[(M.sim != M.sim.shift(1)) | (M.m != M.m.shift(1) + 1) | ~M.ult.shift(1, fill_value=False), "prec"] = np.nan
    gen = M.m == cal[0].to_period("M"); M.loc[gen, "prec"] = primo.reindex(M.loc[gen, "sim"]).to_numpy()
    M["ret"] = M.ca.astype("float64") / M.prec - 1
    M = M[M.ult].copy()
    M = attacca(M.rename(columns={"t": "g"}), legame()).rename(columns={"g": "t"})
    M["da_moduli"] = False
    if (OUT / "mappa.csv").exists():                                       # società grandi che il legame non ha: vale il simbolo scritto allora nei moduli
        for r in pd.read_csv(OUT / "mappa.csv", parse_dates=["da", "a"], keep_default_na=False).itertuples():
            k = (M.sim == r.sim) & M.cik.isna() & (M.t >= r.da) & (M.t <= r.a + pd.Timedelta(540, "D"))
            M.loc[k, "cik"] = r.cik; M.loc[k, "da_moduli"] = True
    a_mano = [(813828, "CBS"), (813828, "VIAC")]                              # Paramount con i simboli di prima
    if (OUT / "vecchi.csv").exists():
        a_mano += list(pd.read_csv(OUT / "vecchi.csv")[["cik", "sim"]].itertuples(index=False, name=None))
    for c, s in a_mano:
        M.loc[M.sim == s, "cik"] = c; M.loc[M.sim == s, "da_moduli"] = True
    # --- fondi e forestiere ---
    e = elenco_titoli(); nomi = e.set_index("simbolo").nome.astype(str)
    fondi = set(nomi[nomi.str.contains(NOMI_FONDI, case=False, regex=True)].index) | FONDI_MANO
    fr, x, forme = numeri()
    dom = forme[forme.form.str.match(r"10-[KQ]")].cik.unique()
    veicoli = set(forme[forme.sic.isin(["6221", "6722", "6726"])].cik.unique())
    M["fondo"] = M.sim.isin(fondi) | M.cik.isin(veicoli).fillna(False) | M.sim.str.contains(r"\.(?:PR|WS|U|R|W)", regex=True)
    N = scegli(fr, x, ultimi)
    N = N[N.cik.isin(dom)]
    N["cik"] = N.cik.astype("Int64")
    M = M.merge(N, on=["cik", "t"], how="left")
    # --- frazionamenti dopo la data del numero ---
    S = frazionamenti(d[["sim", "g", "c", "ca"]]); PER = {s: (v.g.to_numpy(), v.j.to_numpy()) for s, v in S.groupby("sim")}
    molt = np.ones(len(M))
    for i, (s, da, t) in enumerate(zip(M.sim, M.da, M.t)):
        p = PER.get(s)
        if p is None or pd.isna(da): continue
        m = (p[0] > np.datetime64(da)) & (p[0] <= np.datetime64(t))
        if m.any(): molt[i] = np.prod(p[1][m])
    M["molt"] = molt; M["az"] = M.azioni * molt
    M["cap"] = M.az * M.c; M["ric"] = M.vol / M.az
    M.to_parquet(OUT / "mesi.parquet", index=False)
    S.to_parquet(OUT / "frazionamenti.parquet", index=False)
    nom = forme.sort_values("accettato").drop_duplicates("cik", keep="last").set_index("cik")[["name", "form"]]
    nom.to_parquet(OUT / "nomi.parquet")
    print("serie-mese", len(M), "con società", round(M.cik.notna().mean(), 3), "con numero", int(M.az.notna().sum()), "senza all con numero", int((M.az.notna() & M.ca.isna()).sum()), "frazionamenti", len(S))


if __name__ == "__main__":
    main()
