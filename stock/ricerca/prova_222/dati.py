"""Prova 222: scarico dei dati (fino al 31/12/2024) in dati/p222/ e controlli, senza nessun rendimento di strategia."""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import dati_comuni, vault
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli

DEST = Path(__file__).resolve().parents[1] / "dati" / "p222"
SIMBOLI = ("SPY", "QQQ")
INIZIO, FINE = "2016-01-01", "2024-12-31"
AGGIUNTI = {"2016-03-18": 1.050, "2018-06-15": 1.246, "2024-12-20": 1.966}   # SPY, da REGOLE.md «Aggiunta sui dati»
SENZA_NELLE_BARRE = ["2016-03-18", "2018-06-15"]


def pagine(percorso, par):
    tok = None
    while True:
        j = chiedi(percorso, {**par, **({"page_token": tok} if tok else {})})
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def giornaliere(s, agg):
    dati_comuni.DATI = DEST                              # il caricatore ufficiale, ma scrive solo in dati/p222/
    d = dati_comuni.barre_alpaca(s, "1Day", INIZIO, "2025-01-01", agg)
    d.index = d.index.tz_localize(None).normalize()
    return vault.taglia(d)


def aste():
    f = DEST / "aste.csv"
    if not f.exists():
        R = []
        for j in pagine("v2/stocks/auctions", dict(symbols="SPY,QQQ", start=INIZIO, end=FINE + "T23:59:00Z", limit=10000, feed="sip")):
            for s, L in (j.get("auctions") or {}).items():
                for r in L:
                    a = scegli(r.get("o")); c = scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])
                    R.append((s, r["d"], a[0], a[2], c[0], c[2]))
        pd.DataFrame(R, columns=["sim", "g", "ap", "ap_x", "ch", "ch_x"]).to_csv(f, index=False)
    d = pd.read_csv(f, parse_dates=["g"]).drop_duplicates(["sim", "g"], keep="last")
    return d[d.g <= vault.FINE_SVILUPPO]


def dividendi():
    f = DEST / "dividendi.csv"
    if not f.exists():
        R = []
        for anno in range(2016, 2025):
            for j in pagine("v1/corporate-actions", dict(symbols="SPY,QQQ", types="cash_dividend", start=f"{anno}-01-01", end=f"{anno}-12-31", limit=1000)):
                R += [(x["symbol"], x["ex_date"], x["rate"]) for x in (j.get("corporate_actions") or {}).get("cash_dividends", [])]
        pd.DataFrame(R, columns=["sim", "g", "div"]).drop_duplicates().to_csv(f, index=False)
    d = pd.read_csv(f, parse_dates=["g"])
    return d[d.g <= vault.FINE_SVILUPPO]


def venerdi(cal):
    """Per ogni mese: [(venerdì di calendario, è il terzo, giorno dell'evento, sera prima)]. Festa: la seduta prima."""
    fuori = {}
    for m in pd.period_range(INIZIO[:7], FINE[:7], freq="M"):
        vv = [v for v in pd.date_range(m.start_time, m.end_time.normalize(), freq="W-FRI")]
        L = []
        for n, v in enumerate(vv):
            g = cal.searchsorted(v, side="right") - 1          # ultima seduta fino al venerdì
            if g >= 1 and (v - cal[g]).days <= 3:
                L.append((v, n == 2, cal[g], cal[g - 1]))
        fuori[m] = L
    return fuori


def minuti_0931(giorni):
    f = DEST / "barre0931.csv"
    fatto = pd.read_csv(f, parse_dates=["g"]) if f.exists() else pd.DataFrame(columns=["sim", "g", "p0931", "ora"])
    manca = [g for g in giorni if g <= vault.FINE_SVILUPPO and g not in set(fatto.g)]
    R = []
    for g in manca:
        i = pd.Timestamp(f"{g.date()} 09:31", tz="America/New_York")
        par = dict(symbols="SPY,QQQ", timeframe="1Min", start=i.isoformat(), end=(i + pd.Timedelta(seconds=59)).isoformat(), limit=100, adjustment="raw", feed="sip")
        for j in pagine("v2/stocks/bars", par):
            for s, bb in (j.get("bars") or {}).items():
                R += [(s, g, b["o"], b["t"]) for b in bb]
    if R:
        fatto = pd.concat([fatto, pd.DataFrame(R, columns=["sim", "g", "p0931", "ora"])]) if len(fatto) else pd.DataFrame(R, columns=["sim", "g", "p0931", "ora"])
        fatto.to_csv(f, index=False)
    return fatto


def carica():
    DEST.mkdir(parents=True, exist_ok=True)
    B = {s: giornaliere(s, "raw") for s in SIMBOLI}
    T = {s: giornaliere(s, "all") for s in SIMBOLI}
    cal = B["SPY"].index
    A, D = aste(), dividendi()
    P = {}
    for s in SIMBOLI:
        a = A[A.sim == s].set_index("g").reindex(cal)
        div = D[D.sim == s].groupby("g")["div"].sum().reindex(cal).fillna(0.0)
        P[s] = pd.DataFrame(dict(ap=a.ap.fillna(B[s].Open.reindex(cal)), ch=a.ch.fillna(B[s].Close.reindex(cal)), div=div,
                                 asta_ap=a.ap, asta_ch=a.ch, bap=B[s].Open.reindex(cal), bch=B[s].Close.reindex(cal),
                                 vol=B[s].Volume.reindex(cal), adj=T[s].Close.reindex(cal), ap_x=a.ap_x, ch_x=a.ch_x), index=cal)
    for g, v in AGGIUNTI.items():
        assert P["SPY"].loc[g, "div"] == 0.0
        P["SPY"].loc[g, "div"] = v
    V = venerdi(cal)
    M = minuti_0931(sorted({g for L in V.values() for _, _, g, _ in L}))
    for s in SIMBOLI:
        P[s]["p0931"] = M[M.sim == s].drop_duplicates("g").set_index("g").p0931.reindex(cal)
    return cal, P, V, D


def controlli():
    cal, P, V, D = carica()
    ev = [(g, p) for L in V.values() for _, t, g, p in L if t]
    tutti = sorted({g for L in V.values() for _, _, g, _ in L})
    err = []
    if len(cal) != 2264: err.append(f"sedute {len(cal)}, attese 2264")
    if cal.max() > vault.FINE_SVILUPPO: err.append("giorni oltre il 2024")
    if len(ev) != 108: err.append(f"eventi {len(ev)}")
    spost = [str(g.date()) for g, _ in ev if g.weekday() != 4]
    print("sedute", len(cal), cal.min().date(), cal.max().date(), "| eventi", len(ev), "di giovedì:", spost, "| venerdì di ogni tipo", len(tutti))
    for s in SIMBOLI:
        x = P[s]
        if x.index.duplicated().any() or x.bch.isna().any(): err.append(s + " barre mancanti o doppie")
        if (x.vol <= 0).any(): err.append(s + " barre a volume zero")
        if x.p0931.reindex(tutti).isna().any(): err.append(s + f" barre 09:31 mancanti {int(x.p0931.reindex(tutti).isna().sum())}")
        dap = (x.asta_ap / x.bap - 1).abs(); dch = (x.asta_ch / x.bch - 1).abs()
        d931 = (x.p0931 / x.ap - 1).abs().reindex(tutti)
        y = pd.read_csv(DEST.parent / f"yahoo_{s}.csv", index_col=0, parse_dates=True).reindex(cal)
        dy = (x.ch / y.Close - 1).abs()
        if dy.isna().any() or dy.max() > .002 or d931.max() > .03: err.append(s + " prezzi lontani")
        r = x.ch.pct_change(); scarto = (((x.bch + x["div"]) / x.bch.shift(1) - 1) - x.adj.pct_change()).abs()
        if s == "SPY": scarto = scarto.drop(pd.DatetimeIndex(SENZA_NELLE_BARRE))
        if scarto.max() > .002 or r.abs().max() > .15: err.append(s + " rendimento grezzo più dividendi diverso dalle barre corrette")
        if s == "SPY" and int((x["div"] != 0).sum()) != 36: err.append("dividendi SPY non 36")
        print(f"{s}: aste mancanti ap {int(x.asta_ap.isna().sum())} ch {int(x.asta_ch.isna().sum())}; borse asta {x.ap_x.value_counts().to_dict()} / {x.ch_x.value_counts().to_dict()}")
        print(f"{s}: asta-barra in punti base media/max ap {1e4*dap.mean():.2f}/{1e4*dap.max():.0f}, ch {1e4*dch.mean():.2f}/{1e4*dch.max():.0f}; 09:31 contro asta max {1e4*d931.max():.0f}; dividendi {int((x['div']>0).sum())}; scarto max con barre corrette {1e4*scarto.max():.2f}")
    return err


if __name__ == "__main__":
    e = controlli()
    print("CONTROLLI:", "tutti passati" if not e else e)
