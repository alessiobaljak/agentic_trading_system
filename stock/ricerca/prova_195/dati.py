"""Prova 195 (REGOLE.md, AMBIGUITA.md): universo, annunci attesi, punteggi. Nessun rendimento. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_195.dati universo | eventi"""
import glob, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_184.scarica import moduli, simbolo

QUI = Path(__file__).parent; DATI = QUI.parent / "dati"; D = DATI / "p195"
NI = ["NetIncomeLoss", "ProfitLoss"]                                   # ordine di preferenza
AZIONI = ["EntityCommonStockSharesOutstanding", "CommonStockSharesOutstanding", "WeightedAverageNumberOfDilutedSharesOutstanding", "WeightedAverageNumberOfSharesOutstandingBasic"]
VERSIONI = {"V0": dict(prima=5, dopo=None, centile=80), "V1": dict(prima=1, dopo=1, centile=80), "V2": dict(prima=10, dopo=10, centile=80), "V3": dict(prima=5, dopo=None, centile=90)}
SENZA_ANNUNCIO = 10
CORTE = set(pd.to_datetime(["2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24",
                            "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"]))
FESTE_25 = pd.to_datetime(["2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25"])
G = np.timedelta64(1, "D")


def calendario():
    """(sedute dello SPY 2016-2024, le stesse più quelle del 2025 solo per contare le distanze)."""
    f = DATI / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz"; g = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(f, usecols=["ora"]).ora.str[:10]))
    cal = g[(g >= "2016-01-01") & (g <= vault.FINE_SVILUPPO)].unique().sort_values()
    return cal, cal.append(pd.bdate_range("2025-01-01", "2025-12-31").difference(FESTE_25))


def chiusura(g): return g + pd.Timedelta(hours=13 if g in CORTE else 16)


def riusati(m=None):
    """{simbolo: [(società nuova, primo giorno in cui lo usa)]} per le società che avevano prima un altro simbolo (almeno 5 moduli, e l'80% di quelli del primo anno)."""
    m = moduli() if m is None else m
    a = m.groupby(["sim", "cik"]).data.agg(["size", "min", "max"]).reset_index(); primo = m.groupby("cik").data.min()
    per = {c: (x.sim.to_numpy(), x.data.to_numpy()) for c, x in m.groupby("cik")}; out = {}
    for s, c, n, da, fino in a.itertuples(index=False):
        if n < 5: continue
        sim, data = per[c]; anno = (data >= np.datetime64(da)) & (data < np.datetime64(da + pd.Timedelta(days=365)))
        if (sim[anno] == s).mean() >= 0.8 and ((sim != s) & (data < np.datetime64(da))).sum() >= 2: out.setdefault(s, []).append((c, da))
    return out


def universo():
    from stock.ricerca.prova_184.prova import legame
    D.mkdir(parents=True, exist_ok=True)
    Z = pd.concat([pd.read_parquet(DATI / f"{f}.parquet", columns=["g", "sim", "P1"]) for f in ("p176_500_sviluppo", "p176_sviluppo")], ignore_index=True)
    Z = Z[(Z.g <= vault.FINE_SVILUPPO) & (Z.P1 >= 5)].reset_index(drop=True); Z["sim"] = Z.sim.str.split("~").str[0]
    n0 = len(Z); Z["cik"] = legame(Z); legate = float((Z.cik >= 0).mean()); Z = Z[Z.cik >= 0]
    R = riusati(); via = np.zeros(len(Z), bool); g = Z.g.to_numpy(); c = Z.cik.to_numpy()
    for s, idx in Z.groupby(Z.sim.map(simbolo).to_numpy()).indices.items():
        for c2, da in R.get(s, []): via[idx] |= (c[idx] != c2) & (g[idx] < np.datetime64(da))
    Z[via].groupby(["sim", "cik"]).g.agg(["size", "min", "max"]).reset_index().to_csv(QUI / "simboli_riusati_tolti.csv", index=False)
    print("righe", n0, "legate", round(legate, 3), "tolte per simbolo riusato", int(via.sum()), "coppie", int(Z[via].groupby(["sim", "cik"]).ngroups))
    Z = Z[~via]; Z = Z.assign(L=Z.sim.str.len()).sort_values(["g", "cik", "L", "sim"]).drop_duplicates(["g", "cik"])
    Z[["g", "cik", "sim", "P1"]].to_parquet(D / "universo.parquet"); print("righe finali", len(Z), Z.g.min().date(), Z.g.max().date())


def comunicati():
    """8-K con voce 2.02 accettati fino al 31/12/2024 (ora di New York): {cik: ore ordinate}."""
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet"); d = d[d.form == "8-K"]; d = d[d["items"].str.split(",").map(lambda v: "2.02" in v)]
    t = d.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York").dt.tz_localize(None); d = d.assign(t=t.astype("datetime64[ns]")); d = d[d.t < vault.FINE_SVILUPPO + pd.Timedelta(days=1)]
    return {int(c): np.sort(x.t.to_numpy()) for c, x in d.groupby("cik")}


def attesi_di(t):
    """Uno ogni 45 giorni almeno (il primo): date degli annunci di un anno prima."""
    R, ult = [], None
    for x in t.astype("datetime64[D]"):
        if ult is None or (x - ult) / G >= 45: R.append(x); ult = x
    return R


def fatti():
    """{cik: tavola dei numeri}, ordinata per ora di accettazione."""
    P = []
    for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet"))):
        d = pd.read_parquet(f, columns=["cik", "tag", "ddate", "qtrs", "uom", "value", "form", "accettato"])
        ni = d.tag.isin(NI) & d.qtrs.isin([1, 4]) & (d.uom == "USD"); az = d.tag.isin(AZIONI) & (d.uom == "shares"); P.append(d[ni | az].drop_duplicates())
    d = pd.concat(P, ignore_index=True); d = d[d.accettato < vault.FINE_SVILUPPO + pd.Timedelta(days=1)]
    d["fine"] = pd.to_datetime(d.ddate, format="%Y%m%d", errors="coerce"); d = d[d.fine.notna()]
    d["mese"] = d.fine.dt.year * 12 + d.fine.dt.month - 1; d["dk"] = d.form.str.startswith("10-K")
    d["pref"] = d.tag.map({t: i for i, t in enumerate(NI)}).fillna(-1).astype("int8")
    d = d.sort_values(["cik", "accettato"], kind="stable")
    return {int(c): x for c, x in d.groupby("cik", sort=False)}


class Societa:
    def __init__(self, x):
        k = x.pref.to_numpy() >= 0; y = x[k]
        self.a = y.accettato.to_numpy().astype("datetime64[ns]"); self.m = y.mese.to_numpy(); self.q = y.qtrs.to_numpy("int8"); self.p = y.pref.to_numpy(); self.v = y.value.to_numpy(float); self.dk = y.dk.to_numpy()
        z = x[~k]; self.az = [(z[z.tag == t].accettato.to_numpy().astype("datetime64[ns]"), z[z.tag == t].fine.to_numpy(), z[z.tag == t].value.to_numpy(float)) for t in AZIONI]
        self.cache = {}

    def serie(self, T):
        """{mese di fine: utile del trimestre} con i soli valori accettati entro T."""
        n = int(np.searchsorted(self.a, np.datetime64(T, "ns"), "right"))
        if n in self.cache: return self.cache[n]
        ult = {}
        for m, q, p, v, dk in zip(self.m[:n], self.q[:n], self.p[:n], self.v[:n], self.dk[:n]):
            if q == 4 and not dk: continue
            ult[(int(q), int(m), int(p))] = float(v)                    # in ordine di accettazione: resta l'ultimo
        per = {}
        for (q, m, p), v in sorted(ult.items(), key=lambda z: z[0][2], reverse=True): per[(q, m)] = v          # NetIncomeLoss (0) scrive per ultimo
        tri = {m: v for (q, m), v in per.items() if q == 1}; out = dict(tri)
        for (q, m), v in sorted(per.items()):
            if q != 4: continue
            tre = [next((tri[j] for j in (m - k, m - k - 1, m - k + 1) if j in tri), None) for k in (3, 6, 9)]
            if all(x is not None for x in tre): out[m] = v - sum(tre)
        self.cache[n] = out; return out


def fine_mese(m): return np.datetime64(f"{(m + 1) // 12:04d}-{(m + 1) % 12 + 1:02d}-01") - G


def trimestre(serie, d8k):
    """Mese di fine del trimestre annunciato un anno prima: l'ultima fine fra 115 giorni prima e 5 dopo l'8-K."""
    c = [m for m in serie if -5 <= (d8k - fine_mese(m)) / G <= 115]
    return max(c) if c else None


def venti(serie, m0):
    """I 20 trimestri da t-4 indietro fino a t-23 (mesi), o None."""
    seq = [m0]
    while len(seq) < 20:
        u = seq[-1]; c = [m for m in (u - 3, u - 2, u - 4) if m in serie]
        if not c: return None
        seq.append(c[0])
    return seq if all(seq[4 * k] == m0 - 12 * k for k in range(1, 5)) else None


def punteggio(serie, m0):
    """Media dei posti (20 = il più alto, a pari merito la media) dei 5 trimestri uguali a t."""
    seq = venti(serie, m0)
    if seq is None: return np.nan
    v = np.array([serie[m] for m in seq]); posti = pd.Series(v).rank(method="average").to_numpy()
    return float(posti[[0, 4, 8, 12, 16]].mean())


def seduta_dopo(t, calx):
    """Prima seduta che apre (9:30) dopo l'ora t."""
    g = t.normalize(); i = int(calx.searchsorted(g))
    if i < len(calx) and calx[i] == g and t >= g + pd.Timedelta(hours=9.5): i += 1
    return i


def una(versione, cal, calx, U, com, soc):
    p = VERSIONI[versione]; R = []
    for cik, tutti in com.items():
        for d8k in attesi_di(tutti):
            atteso = pd.Timestamp(d8k) + pd.Timedelta(days=364); i = int(calx.searchsorted(atteso)); e = i - p["prima"]; d = e - 1
            if d < 0 or d >= len(cal) or atteso < cal[0]: continue
            u = U.get((d, cik))
            if u is None: continue
            T = chiusura(cal[d]); r = dict(cik=cik, sim=u[0], p1=u[1], prima_8k=pd.Timestamp(d8k), atteso=atteso, i=i, e=e, d=d, punti=np.nan, mese=None, fine_t=pd.NaT, vero=pd.NaT, gia_uscito=False, azioni=np.nan)
            s = soc.get(cik)
            if s is not None:
                serie = s.serie(T); m0 = trimestre(serie, d8k)
                if m0 is not None:
                    r["mese"] = m0; r["punti"] = punteggio(serie, m0); r["fine_t"] = pd.Timestamp(fine_mese(m0)) + pd.Timedelta(days=364)
                for a, fine, v in s.az:                                   # azioni per il controllo del valore di borsa
                    ok = np.flatnonzero((a <= np.datetime64(T, "ns")) & (fine >= np.datetime64(T - pd.Timedelta(days=400), "ns")))
                    if len(ok): r["azioni"] = float(v[ok[np.argmax(fine[ok])]]); break
            if r["mese"] is not None:
                k = int(np.searchsorted(tutti, np.datetime64(r["fine_t"] - pd.Timedelta(days=10), "ns"), "right"))
                if k < len(tutti):
                    r["vero"] = pd.Timestamp(tutti[k]); r["gia_uscito"] = bool(e < len(calx) and r["vero"] <= chiusura(calx[e]))
            if p["dopo"] is None:
                x = i + SENZA_ANNUNCIO
                if r["mese"] is not None:
                    k = int(np.searchsorted(tutti, np.datetime64(chiusura(calx[e]), "ns"), "right"))
                    if k < len(tutti): x = min(x, seduta_dopo(pd.Timestamp(tutti[k]), calx))
            else: x = i + p["dopo"]
            r["x"] = x; R.append(r)
    A = pd.DataFrame(R).sort_values(["cik", "prima_8k"]).reset_index(drop=True)
    A = A[~(A.mese.notna() & A.duplicated(["cik", "mese"]))]
    A = A.sort_values(["d", "cik"]).reset_index(drop=True); A["soglia"] = soglie(A, cal, p["centile"])
    A["alto"] = A.punti > A.soglia; A["anno"] = [calx[e].year for e in A.e]; return A


def soglie(A, cal, centile):
    """Centile dei punteggi degli annunci attesi nei 365 giorni prima del giorno del calcolo."""
    B = A[A.punti.notna()].sort_values("atteso"); date = B.atteso.to_numpy(); v = B.punti.to_numpy(); out = np.full(len(A), np.nan)
    for d, idx in A.groupby("d").indices.items():
        g = np.datetime64(cal[d], "ns"); a, b = np.searchsorted(date, g - np.timedelta64(365, "D"), "left"), np.searchsorted(date, g, "left")
        if b > a: out[idx] = np.percentile(v[a:b], centile)
    return out


def carica_universo(cal):
    Z = pd.read_parquet(D / "universo.parquet"); gi = cal.get_indexer(Z.g); assert (gi >= 0).all()
    return {(int(i), int(c)): (s, float(p)) for i, c, s, p in zip(gi, Z.cik, Z.sim, Z.P1)}


def eventi():
    cal, calx = calendario(); U = carica_universo(cal); com = comunicati(); soc = {c: Societa(x) for c, x in fatti().items() if c in com}
    print("società con 8-K 2.02", len(com), "con numeri", len(soc), flush=True)
    for v in VERSIONI:
        A = una(v, cal, calx, U, com, soc); A.to_parquet(D / f"attesi_{v}.parquet"); print(v, "attesi", len(A), "con punteggio", int(A.punti.notna().sum()), "alti", int(A.alto.sum()), flush=True)


if __name__ == "__main__":
    {"universo": universo, "eventi": eventi}[sys.argv[1]]()
