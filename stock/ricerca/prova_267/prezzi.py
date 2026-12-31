"""Prova 267: barre giornaliere di Alpaca (grezze e corrette) delle casse quotate, con asof, in dati/p267. Barre a volume zero buttate.
Uso: python3 -m stock.ricerca.prova_267.prezzi"""
import time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_267.elenco import D

QUI = Path(__file__).parent
_u = [0.0]


def barre(sim, agg, asof):
    f = D / f"barre_{sim}_{asof}_{agg}.csv"
    if f.exists():
        return pd.read_csv(f, index_col=0, parse_dates=True)
    righe, pagina = [], None
    while True:
        par = {"symbols": sim, "timeframe": "1Day", "start": "2016-01-01", "end": "2024-12-31", "limit": 10000, "adjustment": agg, "feed": "sip", "asof": asof}
        if pagina:
            par["page_token"] = pagina
        time.sleep(max(0.0, 1.3 - (time.time() - _u[0]))); _u[0] = time.time()
        r = requests.get("https://data.alpaca.markets/v2/stocks/bars", params=par, timeout=60)
        if r.status_code == 429:
            time.sleep(10); continue
        r.raise_for_status()
        j = r.json()
        righe += (j.get("bars") or {}).get(sim, [])
        pagina = j.get("next_page_token")
        if not pagina:
            break
    if righe:
        d = pd.DataFrame(righe).rename(columns={"t": "giorno", "o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})
        d["giorno"] = pd.to_datetime(d.giorno, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
        d = d[(d.giorno <= "2024-12-31") & (d.Volume > 0)].set_index("giorno")[["Open", "High", "Low", "Close", "Volume"]]
    else:
        d = pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"], index=pd.Index([], name="giorno"))
    d.to_csv(f)
    d.index = pd.to_datetime(d.index)
    return d


def asof_di(conclusione):
    return min(pd.Timestamp(conclusione) + pd.Timedelta(days=30), pd.Timestamp("2024-12-31")).strftime("%Y-%m-%d")


def main():
    e = pd.read_csv(QUI / "eventi.csv")
    out = []
    for x in e[e.quotata].itertuples():
        a = asof_di(x.conclusione)
        r, t = barre(x.simbolo, "raw", a), barre(x.simbolo, "all", a)
        dopo = r[r.index > pd.Timestamp(x.conclusione)]
        prima = r[r.index <= pd.Timestamp(x.conclusione)]
        out.append(dict(cik=x.cik, simbolo=x.simbolo, fase=x.fase, conclusione=x.conclusione, barre=len(r), barre_dopo=len(dopo),
                        prima_barra=str(r.index.min())[:10], prima_dopo=str(dopo.index.min())[:10], apertura=dopo.Open.iloc[0] if len(dopo) else None,
                        ultima=str(r.index.max())[:10], ultimo=r.Close.iloc[-1] if len(r) else None, ultima_prima=prima.Close.iloc[-1] if len(prima) else None,
                        differenze_all_raw=len(t) - len(r)))
    o = pd.DataFrame(out)
    o.to_csv(QUI / "controllo_prezzi.csv", index=False)
    barre("KRE", "raw", "2024-12-31"); barre("KRE", "all", "2024-12-31")
    print("eventi quotati", len(o), "con barre dopo la conclusione", (o.barre_dopo > 0).sum(), "società con prezzi", o[o.barre_dopo > 0].cik.nunique())


if __name__ == "__main__":
    main()
