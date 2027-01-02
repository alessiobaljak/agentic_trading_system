"""Prova 367: universo, barre giornaliere, operazioni societarie, scelti del giorno, barre al minuto e aste. Nessun rendimento.
Si può interrompere e rilanciare: riprende dai file già scritti. Alpaca in sola lettura, al massimo 60 richieste al minuto.
Uso: python3 scarica.py universo | giorni | societarie | scelti | minuti | tutto"""
import os, re, sys, time
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"   # un processore solo
from pathlib import Path
import numpy as np, pandas as pd, pyarrow as pa, requests

pa.set_cpu_count(1); pa.set_io_thread_count(1)
R = Path("/home/user/agentic_trading_system/stock/ricerca"); D = R / "dati"; P = D / "p367"
for c in ("giorni", "minuti", "gruppo", "aste", "tmp"): (P / c).mkdir(parents=True, exist_ok=True)
BASE, PASSO, ULT, NREQ = "https://data.alpaca.markets/", 1.05, [0.0], [0]
FONDO = re.compile(r"\b(?:ETF|ETFs|ETN|ETNs|ETP|Fund|Funds|Index|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|WisdomTree|VanEck|Global X|First Trust Exchange|Trust Units|Notes due|Warrants?|Rights?|Units?|Preferred|Depositary Shares each|VelocityShares|GraniteShares|Bull|Bear|Daily|Ultra|UltraShort|UltraPro|2X|3X)\b", re.I)   # come scout_conta.py
RIUSATI = {"BITA": "2021-01-01", "ULTI": "2020-01-01", "SDC": "2024-01-01", "INFO": "2022-03-01"}
SEME, GRUPPO, ANNI = 367, 25, range(2016, 2025)


def chiedi(via, par):
    for k in range(60):
        time.sleep(max(0, PASSO - (time.time() - ULT[0]))); ULT[0] = time.time(); NREQ[0] += 1
        try:
            r = requests.get(BASE + via, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:
            att = float(r.headers.get("Retry-After") or 0) or max(0.0, float(r.headers.get("X-RateLimit-Reset") or 0) - time.time())
            time.sleep(min(max(att, 10 + 2 * k), 120) + 1); continue
        if r.status_code >= 500:
            time.sleep(10 + 5 * k); continue
        raise ValueError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def pagine(via, par, chiave):
    tok = None
    while True:
        j = chiedi(via, dict(par, **({"page_token": tok} if tok else {})))
        yield j.get(chiave) or {}
        tok = j.get("next_page_token")
        if not tok:
            return


def barre(S, da, a, tf, asof=None):
    """Righe (simbolo, t, o, h, l, c, v, vw); un simbolo rifiutato si toglie e si riprova."""
    S = list(S)
    while S:
        par = dict(symbols=",".join(S), timeframe=tf, start=da, end=a, limit=10000, adjustment="split", feed="sip", **({"asof": asof} if asof else {}))
        try:
            return [(s, b["t"], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw") or b["c"]) for g in pagine("v2/stocks/bars", par, "bars") for s, L in g.items() for b in L]
        except ValueError as e:
            m = re.search(r"invalid symbol:? ?([A-Za-z0-9./\-]+)", str(e))
            if not (str(e).startswith("400") and m and m.group(1) in S):
                raise
            S.remove(m.group(1))
    return []


def universo():
    p = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "simbolo", "data", "c_a", "c_r", "dollari"])
    p = p[(p.dollari > 0) & (p.data <= "2024-12-31")]
    N = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    S = pd.Series(p.simbolo.unique()); fondi = set(S[S.map(N).fillna("").str.contains(FONDO)])
    fondo = p.simbolo.isin(fondi)
    for s, fino in RIUSATI.items():
        fondo &= ~((p.simbolo == s) & (p.data < fino))
    prova = p.simbolo.isin(["CBX", "IGZ", "ZBZX"]) | ((p.simbolo == "IBO") & (p.data < "2019-01-01"))
    p = p[~fondo & ~prova].copy(); del fondo, prova
    p["lun"] = p.groupby("col").data.transform("size")
    p = p.sort_values(["lun", "col", "data"], ascending=[False, True, True])
    n0 = len(p); p = p[~p.duplicated(["data", "c_r", "dollari"])]; print("doppioni di nome tolti (righe)", n0 - len(p))
    p = p.sort_values(["col", "data"]).reset_index(drop=True)
    p["med"] = p.groupby("col", sort=False).dollari.rolling(20).mean().to_numpy()
    cal = pd.DatetimeIndex(pd.read_csv(D / "SPY.csv", usecols=["Date"], parse_dates=["Date"]).Date); cal = cal[(cal >= "2016-01-01") & (cal <= "2024-12-31")]
    dopo = pd.Series(cal[1:], index=cal[:-1])
    p["k"] = p.c_a / p.c_r
    oggi = p[["col", "data", "k"]].rename(columns={"data": "T", "k": "kT"})
    q = p[p.med.notna()].copy()
    q["posto"] = q.groupby("data").med.rank(ascending=False, method="first")
    q = q[(q.posto > 30) & (q.posto <= 1030) & (q.c_r >= 5)]
    q["T"] = q.data.map(dopo); q = q[q["T"].notna()].merge(oggi, on=["col", "T"], how="left")
    q["salto"] = (q.kT / q.k - 1).abs() > 0.005
    q = q.sort_values(["T", "simbolo", "med"], ascending=[True, True, False]).drop_duplicates(["T", "simbolo"])
    q = q.rename(columns={"data": "prima", "simbolo": "sim"})[["col", "sim", "prima", "T", "c_r", "dollari", "posto", "salto"]]
    q.to_parquet(P / "universo.parquet", index=False)
    print("universo: righe", len(q), "| sedute", q["T"].nunique(), "| dal", q["T"].min().date(), "| per anno", q["T"].dt.year.value_counts().sort_index().to_dict())


def tabella(righe):
    d = pd.DataFrame(righe, columns=["sim", "t", "o", "h", "l", "c", "v", "vw"])
    d["data"] = pd.to_datetime(d.t.str[:10]).astype("datetime64[ns]")
    return d.drop(columns="t")


def unisci_barre(u, d):
    """Aggiunge barra di T, minimo e chiusura di T-1 e il controllo con la serie di casa."""
    a = d.rename(columns={"data": "T"})[["sim", "T", "o", "h", "l"]]
    b = d.rename(columns={"data": "prima", "l": "lp", "c": "cp", "v": "vp", "vw": "vwp"})[["sim", "prima", "lp", "cp", "vp", "vwp"]]
    z = u.merge(b, on=["sim", "prima"], how="left").merge(a, on=["sim", "T"], how="left")
    z["torna"] = (z.vp * z.vwp / z.dollari - 1).abs() <= 0.10
    return z


def giorni():
    u = pd.read_parquet(P / "universo.parquet")
    for a in ANNI:
        f = P / "giorni" / f"{a}.parquet"
        if f.exists():
            continue
        x = u[u["T"].dt.year == a]; S = sorted(x.sim.unique()); righe = []; t0 = time.time()
        for i in range(0, len(S), 100):
            righe += barre(S[i:i + 100], f"{a - 1}-12-15", f"{a}-12-31", "1Day")
        z = unisci_barre(x, tabella(righe).drop_duplicates(["sim", "data"])); z["asof"] = ""
        # chi non torna si richiede con asof alla data del caso (un simbolo per richiesta)
        male = z[~z.torna]; rif = male.groupby("sim")["T"].agg(["size", lambda s: s.sort_values().iloc[len(s) // 2]]); rif.columns = ["n", "quando"]
        rif = rif[rif.n >= 5].sort_values("n", ascending=False); ok = 0
        for s, r in rif.iterrows():
            asof = str(r.quando.date()); d = tabella(barre([s], f"{a - 1}-12-15", f"{a}-12-31", "1Day", asof=asof))
            if not len(d):
                continue
            m = unisci_barre(male[male.sim == s][u.columns], d.drop_duplicates(["sim", "data"])); m = m[m.torna].assign(asof=asof)
            if len(m):
                z = z[~z.col.isin(m.col) | ~z["T"].isin(m["T"]) | (z.sim != s)]; z = pd.concat([z, m], ignore_index=True); ok += len(m)
        z.sort_values(["T", "sim"]).to_parquet(f, index=False)
        print(a, "righe", len(z), "| tornano", round(float(z.torna.mean()), 4), "| richiesti con asof", len(rif), "recuperate", ok, "| richieste", NREQ[0], "|", round(time.time() - t0), "s", flush=True)


def societarie():
    f = P / "societarie.parquet"
    if f.exists():
        return
    R_ = []
    tipi = "cash_dividend,stock_dividend,forward_split,reverse_split,unit_split,spin_off"
    for a in ANNI:
        for g in pagine("v1/corporate-actions", dict(types=tipi, start=f"{a}-01-01", end=f"{a}-12-31", limit=1000), "corporate_actions"):
            for tipo, L in g.items():
                for x in L:
                    s = x.get("symbol") or x.get("source_symbol") or x.get("old_symbol")
                    if s and x.get("ex_date", x.get("effective_date")):
                        R_.append((s, x.get("ex_date", x.get("effective_date")), tipo))
        print("societarie", a, len(R_), flush=True)
    d = pd.DataFrame(R_, columns=["sim", "T", "tipo"]); d["T"] = pd.to_datetime(d["T"]).astype("datetime64[ns]"); d.to_parquet(f, index=False)


def scelti():
    z = pd.concat([pd.read_parquet(f) for f in sorted((P / "giorni").glob("*.parquet"))], ignore_index=True)
    print("righe universo", len(z), "| barra di T-1 che torna", round(float(z.torna.mean()), 4))
    if z.torna.mean() < 0.97:
        raise SystemExit("CONTROLLO FALLITO: meno del 97% delle barre torna con la serie di casa")
    z = z[z.torna & z.o.notna() & (z.lp > 0) & (z.cp > 0)]
    s = pd.read_parquet(P / "societarie.parquet")[["sim", "T"]].drop_duplicates().assign(soc=True)
    z = z.merge(s, on=["sim", "T"], how="left")
    E = pd.read_csv(R / "rettifiche_sbagliate.csv", keep_default_na=False); E = set(zip(E.simbolo, pd.to_datetime(E.giorno)))
    rett = np.array([(a, b) in E or (a, c) in E for a, b, c in zip(z.sim, z["T"], z.prima)])
    via = z.soc.notna() | z.salto | rett
    print("tolti per dividendo, frazionamento o correzione:", int(via.sum()), "| di cui solo dal salto di casa", int((z.soc.isna() & z.salto).sum()))
    z = z[~via].drop(columns=["soc", "salto"])
    giu = z[(z.o < z.lp) & (z.o / z.cp > 0.6)].copy(); giu["vuoto"] = (giu.lp - giu.o) / giu.cp
    S = giu.sort_values(["T", "vuoto", "col"], ascending=[True, False, True]).groupby("T").head(20)
    S.to_parquet(P / "scelti.parquet", index=False)
    calmi = z[z.o >= z.lp].sort_values(["T", "col"]); G = []
    for t, x in calmi.groupby("T"):
        rng = np.random.default_rng([SEME, t.toordinal()]); G.append(x.iloc[np.sort(rng.choice(len(x), min(GRUPPO, len(x)), replace=False))])
    pd.concat(G).to_parquet(P / "gruppo.parquet", index=False)
    print("aperture sotto il minimo:", len(giu), "| scelti", len(S), "| giorni", S["T"].nunique(), "| col massimo sopra il livello (tetto)", int((S.h >= S.lp).sum()), "| 2019", int(((S.h >= S.lp) & (S["T"].dt.year == 2019)).sum()))


def scegli(L):
    L = [x for x in (L or []) if x.get("p", 0) > 0]
    if not L:
        return np.nan, ""
    x = max(L, key=lambda z: z.get("s", 0)); return x["p"], x["t"]


def aste(x, t):
    righe = []; g = str(t.date())
    for asof, y in x.groupby("asof"):
        par = dict(symbols=",".join(sorted(y.sim)), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip", **({"asof": asof} if asof else {}))
        for pag in pagine("v2/stocks/auctions", par, "auctions"):
            for s, L in pag.items():
                for r in L:
                    if r["d"] == g:
                        righe.append((s, t, *scegli([c for c in (r.get("c") or []) if c["t"][:10] == g])))
    return pd.DataFrame(righe, columns=["sim", "T", "ch", "ora"])


def minuti_di(x, t, da, a):
    """Barre al minuto dei titoli di x fra i minuti da..a contati dalle 9:30 di New York."""
    zero = (pd.Timestamp(f"{t.date()} 09:30", tz="America/New_York")).tz_convert("UTC")
    righe = []
    for asof, y in x.groupby("asof"):
        righe += barre(sorted(y.sim), (zero + pd.Timedelta(minutes=int(da))).isoformat(), (zero + pd.Timedelta(minutes=int(a))).isoformat(), "1Min", asof=asof or None)
    d = pd.DataFrame(righe, columns=["sim", "t", "o", "h", "l", "c", "v", "vw"])
    d["m"] = ((pd.to_datetime(d.t, utc=True) - zero).dt.total_seconds() // 60).astype("int16") if len(d) else pd.Series(dtype="int16")
    d["T"] = t
    return d[["sim", "T", "m", "o", "h", "l", "c"]]


def entrata(b, livello):
    """b = barre del titolo nel giorno, in ordine di minuto. Rende (esito, indice della barra d'acquisto)."""
    m = b.m.to_numpy()
    if not len(m) or m[0] != 0:
        return "senza apertura alle 9:31", -1
    i = int(np.searchsorted(m, 1))
    alle931 = b.o.iat[i] if i < len(m) and m[i] == 1 else b.c.iat[0]
    if alle931 > livello * (1 + 1e-9):
        return "già sopra alle 9:31", -1
    su = np.flatnonzero((m >= 1) & (b.h.to_numpy() >= livello * (1 - 1e-9)))
    return ("comprato", int(su[0])) if len(su) else ("non scatta", -1)


def minuti():
    S = pd.read_parquet(P / "scelti.parquet"); G = pd.read_parquet(P / "gruppo.parquet"); t0 = time.time()
    for mese, sm in S.groupby(S["T"].dt.to_period("M")):
        if (P / "aste" / f"{mese}.parquet").exists():
            continue
        gm = G[G["T"].dt.to_period("M") == mese]; M, Q, A = [], [], []
        for t, x in sm.groupby("T"):
            g = gm[gm["T"] == t]
            insieme = pd.concat([x, g])[["sim", "asof"]]
            a = aste(insieme, t); A.append(a)
            ore = pd.to_datetime(a.ora[a.ora.astype(str) != ""], utc=True).dt.tz_convert("America/New_York").dt.hour
            fine = 209 if len(ore) and ore.median() < 14 else 389
            d = minuti_di(x, t, 0, fine); M.append(d)
            fill = []
            per = dict(tuple(d.sort_values("m").groupby("sim")))
            for r in x.itertuples():
                if r.sim in per:
                    esito, i = entrata(per[r.sim], r.lp)
                    if esito == "comprato":
                        fill.append(int(per[r.sim].m.iat[i]))
            if fill and len(g):
                Q.append(minuti_di(g, t, min(fill), min(max(fill) + 15, fine)))
        pd.concat(M).to_parquet(P / "minuti" / f"{mese}.parquet", index=False, compression="zstd")
        pd.concat(Q).to_parquet(P / "gruppo" / f"{mese}.parquet", index=False, compression="zstd")
        pd.concat(A).to_parquet(P / "aste" / f"{mese}.parquet", index=False, compression="zstd")
        print(mese, "fatto | richieste", NREQ[0], "|", round(time.time() - t0), "s", flush=True)
    print("SCARICO COMPLETO", flush=True)


if __name__ == "__main__":
    passi = {"universo": universo, "giorni": giorni, "societarie": societarie, "scelti": scelti, "minuti": minuti}
    if sys.argv[1] == "tutto":
        if not (P / "universo.parquet").exists():
            universo()
        giorni(); societarie()
        if not (P / "scelti.parquet").exists():
            scelti()
        minuti()
    else:
        passi[sys.argv[1]]()
    print("richieste ad Alpaca in questo giro:", NREQ[0])
