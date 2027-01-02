"""Ricerca: tabella dei segnali, uno per colonna, noti alle 11:00 di New York del giorno g (prezzi dell'ora 11 compresi il primo; chiusure e tassi del giorno prima)."""
import numpy as np, pandas as pd
from forex.ricerca import anni_di_ricerca as ar
from forex.ricerca.prova_083.base import TMP, NY


def altro(nome, g, ora=11):
    f = TMP / f"altro_{nome}_{ora}_{ar.FINE.year}.parquet"
    if not f.exists():
        an = []
        for a in ar.STORIA:
            try: an.append(ar.altri_minuti(nome, [a]))
            except FileNotFoundError: pass
        d = pd.concat(an); t = d.index.tz_localize("UTC").tz_convert(NY).tz_localize(None); k = (t + pd.Timedelta(hours=7)).normalize(); m = t.hour < ora
        pd.DataFrame({"p": d.c[m & (t.hour >= 0)].groupby(k[m & (t.hour >= 0)]).last()}).to_parquet(f)
    return pd.read_parquet(f).p.reindex(g).ffill(limit=5)


def zz(x, n=250):                                       # quanto e' insolito rispetto al suo passato
    return ((x - x.rolling(n, min_periods=60).mean()) / x.rolling(n, min_periods=60).std()).clip(-3, 3)


def comuni(L) -> pd.DataFrame:
    g = L.g; X = {}; lu = np.log(L.uP)
    def mosse(n, p, ks=(1, 3, 5, 10, 20, 60)):
        r = p.diff(); s = np.sqrt((r ** 2).ewm(span=60, min_periods=20).mean()).shift(1)
        for k in ks: X[f"{n}_{k}"] = ((p - p.shift(k)) / s / np.sqrt(k)).clip(-3, 3)
    for n, s in {"borsa": "SPXUSD", "oro": "XAUUSD", "brent": "BCOUSD"}.items():
        p = np.log(altro(s, g)); mosse(n, p)
        if n == "borsa": v = np.sqrt((p.diff() ** 2).ewm(span=10).mean()); X["volborsa"] = zz(np.log(v)); X["volborsa_d"] = zz(np.log(v) - np.log(v).shift(10))
    mosse("euro", lu.EUR); mosse("yen", lu.JPY); mosse("aud", lu.AUD); mosse("dollaro", -(lu[["EUR", "JPY", "GBP", "AUD", "CAD", "CHF", "NZD", "SEK"]].mean(axis=1)))
    R = ar.rendimenti().reindex(g, method="ffill").shift(1)
    def mt(n, x):
        for k in (5, 20, 60): X[f"{n}_{k}"] = zz(x - x.shift(k))
    mt("due_usa", R.USD); mt("due_eur", R.EUR); mt("diff_usa_eur", R.USD - R.EUR); mt("diff_sek_eur", R.SEK - R.EUR)
    X["liv_usa_eur"] = zz(R.USD - R.EUR); X["liv_sek_eur"] = zz(R.SEK - R.EUR)
    I = np.log(ar.indici().reindex(g, method="ffill").shift(1))
    for v in ("ZAR", "TRY", "MXN", "NOK", "SEK", "SGD", "EUR"):
        for k in (5, 20, 60): X[f"ind_{v}_{k}"] = zz((I[v] - I[v].shift(k)) - (I.USD - I.USD.shift(k)))
    q = ar.posizioni(); q = q[q.valuta == "MXN"]; n = ((q.lev_money_positions_long - q.lev_money_positions_short) / q.open_interest_all); m = ((q.asset_mgr_positions_long - q.asset_mgr_positions_short) / q.open_interest_all)
    d = pd.DatetimeIndex(q.martedi) + pd.Timedelta(days=6)                      # noto il venerdi' sera: si usa dal lunedi' dopo
    for a, x in {"cot_lev": n, "cot_ges": m}.items():
        s = pd.Series(x.to_numpy(), d); X[a] = zz(s.reindex(g, method="ffill")); X[a + "_d"] = zz((s - s.shift(4)).reindex(g, method="ffill"))
    for v in ("SEK", "NOK", "PLN", "HUF", "CZK", "TRY", "ZAR", "MXN", "SGD"):
        pass
    fm = pd.Series(g, g).groupby([g.year, g.month]).rank(ascending=False); im = pd.Series(g, g).groupby([g.year, g.month]).rank()
    X["finemese"] = ((fm <= 4)).astype(float); X["iniziomese"] = (im <= 4).astype(float)
    return pd.DataFrame(X).reindex(g)
