"""Prova 369: dati, universo e 40 mattoni (formule di dati/p369/tmp/conta2.py). `altera` = data da cui si guastano i prezzi (controllo dello sguardo in avanti)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "ARROW_NUM_THREADS"):
    os.environ[_v] = "1"
import resource, sys
resource.setrlimit(resource.RLIMIT_DATA, (3 * 2**30, resource.getrlimit(resource.RLIMIT_DATA)[1]))     # mai oltre 3 GB: meglio fermarsi che togliere memoria agli altri
sys.path.insert(0, "/home/user/agentic_trading_system")
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from stock.ricerca import rettifiche

pa.set_cpu_count(1); pa.set_io_thread_count(1); pa.set_memory_pool(pa.system_memory_pool())
D = "/home/user/agentic_trading_system/stock/ricerca/dati/"
FONDI = ["yahoo_XL%s" % x for x in "B E F I K P U V Y".split()] + ["p28_yahoo_EW%s" % x for x in "A C D G H I J K L M N O P Q S U W".split()] + ["yahoo_SPY", "yahoo_QQQ", "yahoo_IWM", "yahoo_DIA"]
TOLTI = {"SPCK", "BST", "KYN", "ADX", "TYG", "CBX", "IGZ", "ZBZX"}
PREZZI = ["o_a", "h_a", "l_a", "c_a", "c_r"]
FINE = pd.Timestamp("2024-12-31")


GUASTO_SPY = None       # data da cui si guasta anche lo SPY (solo controllo dello sguardo in avanti)


def spy():
    s = pd.read_csv(D + "SPY.csv", parse_dates=["Date"]).set_index("Date").loc[:FINE]
    if GUASTO_SPY:
        m = s.index >= pd.Timestamp(GUASTO_SPY)
        r = np.random.default_rng(11)
        for col in ("Adj Close", "Close", "Open"):
            s.loc[m, col] = s.loc[m, col].to_numpy(float) * np.exp(r.normal(0, .15, int(m.sum())))
    a = s["Adj Close"]
    r2 = a.diff()
    rs = 100 * r2.clip(lower=0).ewm(alpha=.5, adjust=False).mean() / r2.abs().ewm(alpha=.5, adjust=False).mean()
    return pd.DataFrame(dict(c=a, o=s.Open * a / s.Close, grezzo_o=s.Open, grezzo_c=s.Close, su=a > a.rolling(200).mean(), rsi=rs < 10, g5=a / a.shift(5) - 1))


def _guasta(d, col_data, altera, colonne, seme=7):
    m = (d[col_data] >= pd.Timestamp(altera)).to_numpy()
    r = np.random.default_rng(seme)
    for c in colonne:
        d.loc[m, c] = d.loc[m, c].to_numpy(float) * np.exp(r.normal(0, .15, int(m.sum())))


def azioni(altera=None):
    """Rende (d, nomi): d.col e' il numero della serie nell'ordine (simbolo, col), nomi[d.col] il suo nome. Le colonne si leggono una alla volta, per la memoria."""
    num = ["dollari", "v_a"] + PREZZI
    def colonna(c, dizionario=False):
        x = pq.read_table(D + "p176d_barre.parquet", columns=[c], read_dictionary=[c] if dizionario else [], use_threads=False).column(0)
        return x.to_pandas() if dizionario else x.to_numpy()
    buone = np.flatnonzero((colonna("data").astype("datetime64[ns]") <= FINE.to_datetime64()) & (colonna("v_a") > 0))
    m = pq.read_table(D + "p272/giorni_mancanti.parquet", use_threads=False).to_pandas()
    m = m[m.v > 0].reset_index(drop=True)
    m = pd.DataFrame(dict(col=m.sim + "~m", simbolo=m.sim, data=pd.to_datetime(m.g), dollari=m.v * m.vw, v_a=m.v * m.c_r / m.c_a,
                          o_a=m.o_a, h_a=np.nan, l_a=np.nan, c_a=m.c_a, c_r=m.c_r))
    codici, nomi = {}, {}
    for c in ("simbolo", "col"):
        a = colonna(c, True).iloc[buone]
        tutti = np.array(sorted(set(a.cat.categories) | set(m[c])), dtype=object)
        k = pd.Index(tutti)
        codici[c] = np.concatenate([k.get_indexer(a.cat.categories)[a.cat.codes.to_numpy()], k.get_indexer(m[c])]).astype(np.int32)
        nomi[c] = tutti
        del a
    giorno = np.concatenate([colonna("data").astype("datetime64[ns]")[buone], m.data.to_numpy().astype("datetime64[ns]")])
    sim = codici["simbolo"]
    tolti = np.flatnonzero(pd.Index(nomi["simbolo"]).isin(TOLTI))
    ibo = pd.Index(nomi["simbolo"]).get_indexer(["IBO"])[0]
    tieni = ~np.isin(sim, tolti) & ~((sim == ibo) & (giorno < np.datetime64("2019-01-01")))
    indice = np.flatnonzero(tieni)
    ordine = indice[np.lexsort((giorno[indice], codici["col"][indice], sim[indice]))]
    del tieni, indice
    d = dict(col=codici.pop("col")[ordine], data=giorno[ordine])
    sim = codici.pop("simbolo")[ordine]
    del giorno
    for c in num:
        d[c] = np.concatenate([colonna(c).astype("float64")[buone], m[c].to_numpy(float)])[ordine]
    del m, ordine, buone
    pa.default_memory_pool().release_unused()
    if altera:
        mm = d["data"] >= np.datetime64(altera)
        r = np.random.default_rng(7)
        for c in num:
            d[c][mm] *= np.exp(r.normal(0, .15, int(mm.sum())))
    elenco = set(pd.read_csv(rettifiche.ELENCO, keep_default_na=False).simbolo)
    righe = np.flatnonzero(np.isin(sim, np.flatnonzero(pd.Index(nomi["simbolo"]).isin(elenco))))
    x = pd.DataFrame({c: d[c][righe] for c in ("col", "data", "c_a", "o_a", "h_a", "l_a")}, index=righe)
    x["simbolo"] = nomi["simbolo"][sim[righe]]
    quale = x.groupby("simbolo").col.transform(lambda s: pd.factorize(s)[0])
    for k in range(int(quale.max()) + 1):
        y = x[quale == k]
        T = {c: y.pivot(index="data", columns="simbolo", values=c) for c in ("c_a", "o_a", "h_a", "l_a")}
        C = rettifiche.correggi(T["c_a"], T["o_a"], altri=[T["h_a"], T["l_a"]])[0]
        # correggi() riscala i prezzi PRIMA del giorno sbagliato, con un fattore noto solo quel giorno: l'arrotondamento cambiava i pareggi di prima.
        # Stessa correzione, riferita all'inizio della serie: i prezzi di prima restano identici al bit, si riscalano quelli da quel giorno.
        q = C / T["c_a"]
        q = (q / q.bfill().iloc[0]).round(10)
        fattore = q.to_numpy()[q.index.get_indexer(y.data), q.columns.get_indexer(y.simbolo)]
        for c in ("c_a", "o_a", "h_a", "l_a"):
            d[c][y.index.to_numpy()] = y[c].to_numpy() * np.where(np.isfinite(fattore), fattore, 1.0)
    del x, sim, righe
    # il numero della serie cresce nell'ordine (simbolo, col), che non e' l'ordine alfabetico di col («AA~1» viene prima di «A~0»)
    cambio = np.r_[True, d["col"][1:] != d["col"][:-1]]
    nomi_serie = nomi["col"][d["col"][cambio]]
    d["col"] = (np.cumsum(cambio) - 1).astype(np.int32)
    return pd.DataFrame(d, copy=False), nomi_serie


def mattoni(d, S):
    """d: righe ordinate per (serie, data) con colonne col, data, o_a, h_a, l_a, c_a, v_a. Rende (nomi, matrice righe x 40)."""
    k = [d.col]
    def roll(s, n, f): return getattr(s.groupby(k, sort=False).rolling(n, min_periods=n), f)().reset_index(level=0, drop=True).sort_index()
    def sh(s, n=1): return s.groupby(k, sort=False).shift(n)
    def ema(s, n): return s.groupby(k, sort=False).ewm(span=n, adjust=False, min_periods=n).mean().reset_index(level=0, drop=True).sort_index()
    def wil(s, n): return s.groupby(k, sort=False).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().reset_index(level=0, drop=True).sort_index()
    o, h, l, c, v = d.o_a, d.h_a, d.l_a, d.c_a, d.v_a
    pc = sh(c); dc = c - pc
    def rsi(n):
        su, giu = wil(dc.clip(lower=0), n), wil((-dc).clip(lower=0), n)
        return 100 * su / (su + giu)
    rng = (h - l).replace(0, np.nan)
    ibs = (c - l) / rng
    m20, s20 = roll(c, 20, "mean"), roll(c, 20, "std")
    macd = ema(c, 12) - ema(c, 26); sig = ema(macd, 9); su = macd > sig
    prima = sh(su)
    k14 = 100 * (c - roll(l, 14, "min")) / (roll(h, 14, "max") - roll(l, 14, "min"))
    tp = (h + l + c) / 3; mtp = roll(tp, 20, "mean"); mad = roll((tp - mtp).abs(), 20, "mean")
    cci = (tp - mtp) / (0.015 * mad)
    flusso = tp * v; ptp = sh(tp)
    pos, neg = roll(flusso.where(tp > ptp, 0.0), 14, "sum"), roll(flusso.where(tp < ptp, 0.0), 14, "sum")
    mfi = 100 * pos / (pos + neg)
    s50, s200 = roll(c, 50, "mean"), roll(c, 200, "mean")
    tr = pd.concat([h - l, (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    atr = wil(tr, 20); e20 = ema(c, 20)
    up, dn = h - sh(h), sh(l) - l
    pdm = up.where((up > dn) & (up > 0), 0.0); mdm = dn.where((dn > up) & (dn > 0), 0.0)
    a14 = wil(tr, 14); pdi, mdi = 100 * wil(pdm, 14) / a14, 100 * wil(mdm, 14) / a14
    adx = wil((100 * (pdi - mdi).abs() / (pdi + mdi)).fillna(0), 14)
    vm = sh(roll(v, 20, "mean"))
    giu1 = (dc < 0).astype(float); su1 = (dc > 0).astype(float)
    spy_su = d.data.map(S.su).fillna(False).astype(bool)
    spy_rsi = d.data.map(S.rsi).fillna(False).astype(bool)
    spy5 = d.data.map(S.g5)
    r_2, r_14 = rsi(2), rsi(14)
    B = {"rsi2<10": r_2 < 10, "rsi2>90": r_2 > 90, "rsi14<30": r_14 < 30, "rsi14>70": r_14 > 70, "ibs<0.2": ibs < .2, "ibs>0.8": ibs > .8,
         "sotto_boll": c < m20 - 2 * s20, "sopra_boll": c > m20 + 2 * s20, "macd_su": su & ~prima.fillna(True).astype(bool), "macd_giu": ~su & prima.fillna(False).astype(bool),
         "stoc<20": k14 < 20, "stoc>80": k14 > 80, "cci<-100": cci < -100, "cci>100": cci > 100, "mfi<20": mfi < 20, "mfi>80": mfi > 80,
         "c>m50": c > s50, "c<m50": c < s50, "c>m200": c > s200, "c<m200": c < s200, "m50>m200": s50 > s200,
         "max20": c >= roll(c, 20, "max"), "min20": c <= roll(c, 20, "min"), "vicino_max252": c >= .95 * roll(h, 252, "max"),
         "3giu": roll(giu1, 3, "sum") == 3, "3su": roll(su1, 3, "sum") == 3, "salto_su": o > pc * 1.02, "salto_giu": o < pc * .98,
         "vol>2x": v > 2 * vm, "vol<0.5x": v < .5 * vm, "nr7": (h - l) <= roll(h - l, 7, "min"), "dentro": (h < sh(h)) & (l > sh(l)),
         "adx>25": adx > 25, "giorno_largo": (h - l) > 2 * sh(atr), "sotto_keltner": c < e20 - 2 * atr, "sopra_keltner": c > e20 + 2 * atr,
         "spy>m200": spy_su, "spy<m200": ~spy_su, "spy_rsi2<10": spy_rsi, "5g_peggio_spy": (c / sh(c, 5) - 1 - spy5) < -.05}
    return list(B), np.column_stack([B[n].fillna(False).to_numpy(bool) for n in B])


def _eccesso(g, serie, O, C, S_o, S_c):
    """g = giorno del segnale, serie = colonna. Eccesso netto delle 4 uscite (chiusura della 1a, 3a, 5a, 10a seduta) e segno di entrata eseguita."""
    n = len(S_c)
    e = np.minimum(g + 1, n - 1)
    entra = O[e, serie]
    vale = (g + 1 < n) & (entra > 0)
    E = np.zeros((len(g), 4), np.float32)
    for j, h in enumerate((1, 3, 5, 10)):
        x = np.minimum(g + h, n - 1)
        with np.errstate(invalid="ignore", divide="ignore"):
            r = C[x, serie] / entra - 1 - (S_c[x] / S_o[e] - 1) - 0.001
        E[:, j] = np.where(vale & (g + h < n), r, 0.0)
    return E, vale


def blocco_S(altera=None):
    S = spy()
    d, nomi_col = azioni(altera)
    giorni = pd.DatetimeIndex(np.unique(d.data.to_numpy()))
    nbarre = d.groupby("col", sort=False).cumcount().to_numpy() + 1
    # mediana a pezzi di 500 serie, per la memoria (le righe di una serie sono contigue; d.col va da 0 in su)
    tagli = np.r_[np.searchsorted(d.col.to_numpy(), np.arange(0, len(nomi_col), 500)), len(d)]
    med = pd.concat([d.dollari.iloc[a:b].groupby(d.col.iloc[a:b], sort=False).rolling(60, min_periods=60).median().reset_index(level=0, drop=True).sort_index()
                     for a, b in zip(tagli[:-1], tagli[1:])])
    med = med.groupby(d.col, sort=False).shift(1)
    ok = (d.c_r >= 5) & (nbarre >= 252) & med.notna()
    rango = med.where(ok).groupby(d.data).rank(ascending=False, method="first").to_numpy()
    U = rango <= 1000
    rango = rango[U].astype(np.int32); med = med.to_numpy()[U]
    del ok, nbarre
    d.drop(columns=["dollari"], inplace=True)
    codice = d.col.to_numpy()
    usate = np.unique(codice[U])          # gia' in ordine (simbolo, col)
    nuova = np.full(len(nomi_col), -1, np.int32); nuova[usate] = np.arange(len(usate), dtype=np.int32)
    # i mattoni a pezzi di 400 serie, per la memoria: le righe di una serie sono contigue
    inizi = np.searchsorted(codice, usate, "left"); fini = np.searchsorted(codice, usate, "right")
    M, nomi = [], None
    for i in range(0, len(usate), 400):
        righe = np.concatenate([np.arange(a, b) for a, b in zip(inizi[i:i + 400], fini[i:i + 400])])
        pezzo = d[["col", "data", "o_a", "h_a", "l_a", "c_a", "v_a"]].iloc[righe].reset_index(drop=True)
        nomi, B = mattoni(pezzo, S)
        M.append(B[U[righe]])
    M = np.vstack(M)
    tieni = np.flatnonzero(nuova[codice] >= 0)
    gi = giorni.get_indexer(d.data.to_numpy()[tieni]); se = nuova[codice[tieni]]
    tav = {}
    for c in ("o_a", "c_a", "c_r"):
        a = np.full((len(giorni), len(usate)), np.nan); a[gi, se] = d[c].to_numpy()[tieni]; tav[c] = a
    O, C, R = tav.pop("o_a"), tav.pop("c_a"), tav.pop("c_r")
    C = pd.DataFrame(C).ffill().to_numpy()
    g = giorni.get_indexer(d.data.to_numpy()[U]).astype(np.int32); serie = nuova[codice[U]]
    del d, gi, se, tieni, codice
    So, Sc = S.o.reindex(giorni).to_numpy(), S.c.reindex(giorni).to_numpy()
    assert not np.isnan(Sc).any() and not np.isnan(So).any(), "manca lo SPY in un giorno"
    E, vale = _eccesso(g, serie, O, C, So, Sc)
    return dict(nomi=nomi, M=M, g=g, serie=serie, med=med, rango=rango, E=E, vale=vale, O=O, C=C, R=R, giorni=giorni, colonne=nomi_col[usate])


def blocco_F(altera=None):
    S = spy()
    L = []
    for f in FONDI:
        t = pd.read_csv(D + f + ".csv", parse_dates=["Date"])
        t = t[(t.Date <= "2015-12-31") & (t.Close > 0)].sort_values("Date")     # i fondi si tengono tutti: il volume zero si butta solo nelle barre di Alpaca
        k = t.AdjClose / t.Close
        L.append(pd.DataFrame(dict(col=f, data=t.Date.astype("datetime64[ns]"), o_a=t.Open * k, h_a=t.High * k, l_a=t.Low * k, c_a=t.AdjClose, v_a=t.Volume.astype(float))))
    d = pd.concat(L, ignore_index=True)
    if altera:
        _guasta(d, "data", altera, ["o_a", "h_a", "l_a", "c_a", "v_a"])
    nomi, M = mattoni(d, S)
    giorni = S.loc["1999-01-01":"2015-12-31"].index
    dentro = (d.data >= "1999-01-01").to_numpy()
    u = d[dentro]
    serie = pd.Categorical(u.col, categories=FONDI).codes.astype(np.int32)
    g = giorni.get_indexer(u.data)
    assert (g >= 0).all(), "giorno di un fondo che lo SPY non ha"
    O = np.full((len(giorni), 30), np.nan); C = O.copy()
    O[g, serie] = u.o_a.to_numpy(); C[g, serie] = u.c_a.to_numpy()
    C = pd.DataFrame(C).ffill().to_numpy()
    So, Sc = S.o.reindex(giorni).to_numpy(), S.c.reindex(giorni).to_numpy()
    E, vale = _eccesso(g.astype(np.int32), serie, O, C, So, Sc)
    return dict(nomi=nomi, M=M[dentro], g=g.astype(np.int32), serie=serie, E=E, vale=vale, giorni=giorni)
