"""Conta i casi del 2023 per le prove 369 e 370. Nessun rendimento: solo condizioni al giorno della chiusura."""
import itertools, numpy as np, pandas as pd, pyarrow.parquet as pq
D = "/home/user/agentic_trading_system/stock/ricerca/dati/"
col = ["seg", "simbolo", "data", "o_a", "h_a", "l_a", "c_a", "c_r", "dollari", "v_a"]
d = pq.read_table(D + "p176d_barre.parquet", columns=col).to_pandas()
d["data"] = pd.to_datetime(d["data"]).dt.tz_localize(None).dt.normalize()
d = d[(d.data >= "2021-10-01") & (d.data <= "2023-12-31") & (d.v_a > 0)]
d = d.sort_values(["simbolo", "seg", "data"]).reset_index(drop=True)
k = [d.simbolo, d.seg]
def roll(s, n, f): return getattr(s.groupby(k, sort=False).rolling(n, min_periods=n), f)().reset_index(level=[0, 1], drop=True).sort_index()
def sh(s, n=1): return s.groupby(k, sort=False).shift(n)
def ema(s, n): return s.groupby(k, sort=False).ewm(span=n, adjust=False, min_periods=n).mean().reset_index(level=[0, 1], drop=True).sort_index()
def wil(s, n): return s.groupby(k, sort=False).ewm(alpha=1 / n, adjust=False, min_periods=n).mean().reset_index(level=[0, 1], drop=True).sort_index()
o, h, l, c, v = d.o_a, d.h_a, d.l_a, d.c_a, d.v_a
pc = sh(c); dc = c - pc
def rsi(n):
    su, giu = wil(dc.clip(lower=0), n), wil((-dc).clip(lower=0), n)
    return 100 * su / (su + giu)
rng = (h - l).replace(0, np.nan)
ibs = (c - l) / rng
m20, s20 = roll(c, 20, "mean"), roll(c, 20, "std")
macd = ema(c, 12) - ema(c, 26); sig = ema(macd, 9); su = macd > sig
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
# SPY: chiusure dal file di casa
spy = pd.read_csv(D + "yahoo_SPY.csv", parse_dates=["Date"]).set_index("Date").AdjClose.loc[:"2023-12-31"]
r2 = spy.diff()
rs = 100 * r2.clip(lower=0).ewm(alpha=.5, adjust=False).mean() / r2.abs().ewm(alpha=.5, adjust=False).mean()
spy_su = d.data.map(spy > spy.rolling(200).mean()).fillna(False).astype(bool)
spy_rsi = d.data.map(rs < 10).fillna(False).astype(bool)
spy5 = d.data.map(spy / spy.shift(5) - 1)
r_2, r_14 = rsi(2), rsi(14)
B = {"rsi2<10": r_2 < 10, "rsi2>90": r_2 > 90, "rsi14<30": r_14 < 30, "rsi14>70": r_14 > 70, "ibs<0.2": ibs < .2, "ibs>0.8": ibs > .8,
     "sotto_boll": c < m20 - 2 * s20, "sopra_boll": c > m20 + 2 * s20, "macd_su": su & ~sh(su).fillna(True).astype(bool), "macd_giu": ~su & sh(su).fillna(False).astype(bool),
     "stoc<20": k14 < 20, "stoc>80": k14 > 80, "cci<-100": cci < -100, "cci>100": cci > 100, "mfi<20": mfi < 20, "mfi>80": mfi > 80,
     "c>m50": c > s50, "c<m50": c < s50, "c>m200": c > s200, "c<m200": c < s200, "m50>m200": s50 > s200,
     "max20": c >= roll(c, 20, "max"), "min20": c <= roll(c, 20, "min"), "vicino_max252": c >= .95 * roll(h, 252, "max"),
     "3giu": roll(giu1, 3, "sum") == 3, "3su": roll(su1, 3, "sum") == 3, "salto_su": o > pc * 1.02, "salto_giu": o < pc * .98,
     "vol>2x": v > 2 * vm, "vol<0.5x": v < .5 * vm, "nr7": (h - l) <= roll(h - l, 7, "min"), "dentro": (h < sh(h)) & (l > sh(l)),
     "adx>25": adx > 25, "giorno_largo": (h - l) > 2 * sh(atr), "sotto_keltner": c < e20 - 2 * atr, "sopra_keltner": c > e20 + 2 * atr,
     "spy>m200": spy_su, "spy<m200": ~spy_su, "spy_rsi2<10": spy_rsi, "5g_peggio_spy": (c / sh(c, 5) - 1 - spy5) < -.05}
# universo: prezzo grezzo >= 5, 250 barre (vicino_max252 ne chiede 252), primi 1000 per mediana degli scambi in dollari di 60 sedute
med = sh(roll(d.dollari, 60, "median"))
ok = (d.c_r >= 5) & s200.notna() & med.notna()
rank = med.where(ok).groupby(d.data).rank(ascending=False, method="first")
U = ((rank <= 1000) & (d.data.dt.year == 2023)).to_numpy()
M = np.array([B[n].fillna(False).to_numpy()[U] for n in B])
nomi = list(B)
print("universo 2023: righe", int(U.sum()), "sedute", d.data[U].nunique(), "mattoni", len(nomi))
tot = {1: M.sum(1)}
for r in (2, 3):
    tot[r] = np.array([np.logical_and.reduce(M[list(x)]).sum() for x in itertools.combinations(range(len(M)), r)])
for r, a in tot.items():
    print(f"regole con {r} mattoni: {len(a)}; con almeno 100 casi nel 2023: {(a >= 100).sum()}; con almeno 500: {(a >= 500).sum()}; mai vere: {(a == 0).sum()}")
print("quota dei casi per mattone (min, mediana, max):", round(float(M.mean(1).min()), 4), round(float(np.median(M.mean(1))), 3), round(float(M.mean(1).max()), 3))
# 10 casi a mano della regola RSI2<10 e c>m200 e volume>2x
sel = np.where(M[nomi.index("rsi2<10")] & M[nomi.index("c>m200")] & M[nomi.index("vol>2x")])[0]
idx = np.where(U)[0][np.random.default_rng(1).choice(sel, 10, replace=False)]
print("casi della regola di prova nel 2023:", len(sel))
for i in idx:
    print(d.simbolo[i], d.data[i].date(), "chiusure", [round(float(x), 2) for x in c.iloc[i - 3:i + 1]], "m200", round(float(s200[i]), 2), "volume/media", round(float(v[i] / vm[i]), 1), "grezzo", round(float(d.c_r[i]), 2))
# 370: immagini di 20 sedute complete, ultima seduta di ogni settimana
piena = (roll(d.h_a.notna().astype(float), 20, "sum") == 20).to_numpy()
sett = d.data.dt.isocalendar().week
fine = d.data == d.data.groupby([d.data.dt.year, sett]).transform("max")
print("370, immagini settimanali 2023:", int((U & piena & fine.to_numpy()).sum()))
for f in ["yahoo_XL%s" % x for x in "B E F I K P U V Y".split()] + ["p28_yahoo_EW%s" % x for x in "A C D G H I J K L M N O P Q S U W".split()] + ["yahoo_SPY", "yahoo_QQQ", "yahoo_IWM", "yahoo_DIA"]:
    t = pd.read_csv(D + f + ".csv", usecols=["Date"], parse_dates=["Date"])
    tot.setdefault("f", []).append(((t.Date >= "1999-01-01") & (t.Date <= "2015-12-31")).sum())
print("fondi:", len(tot["f"]), "giorni-fondo 1999-2015:", int(sum(tot["f"])))
