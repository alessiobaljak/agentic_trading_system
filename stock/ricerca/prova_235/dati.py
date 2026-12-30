"""Prova 235: scarico e taglio dei dati. Tutto finisce in stock/ricerca/dati/p235/ e niente dopo il 31 dicembre 2024 viene salvato.
Uso (dalla radice del repo): python3 -m stock.ricerca.prova_235.dati"""
from __future__ import annotations
import io, time
from pathlib import Path
import pandas as pd
import requests

RADICE = Path(__file__).resolve().parents[1]
DATI = RADICE / "dati" / "p235"
FINE = pd.Timestamp("2024-12-31")
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
CBOE_VX = "https://cdn.cboe.com/data/us/futures/market_statistics/historical_data/VX/VX_{}.csv"
CBOE_VIX = "https://cdn.cboe.com/api/global/us_indices/daily_prices/VIX_History.csv"
TITOLI = ["SPY", "VIXY", "SVXY"]
# chiusure di borsa (calendario, non dati di mercato): servono solo per le scadenze e per contare le sedute fino a gennaio 2025
FESTE = pd.to_datetime([
    "2016-01-01", "2016-01-18", "2016-02-15", "2016-03-25", "2016-05-30", "2016-07-04", "2016-09-05", "2016-11-24", "2016-12-26",
    "2017-01-02", "2017-01-16", "2017-02-20", "2017-04-14", "2017-05-29", "2017-07-04", "2017-09-04", "2017-11-23", "2017-12-25",
    "2018-01-01", "2018-01-15", "2018-02-19", "2018-03-30", "2018-05-28", "2018-07-04", "2018-09-03", "2018-11-22", "2018-12-05", "2018-12-25",
    "2019-01-01", "2019-01-21", "2019-02-18", "2019-04-19", "2019-05-27", "2019-07-04", "2019-09-02", "2019-11-28", "2019-12-25",
    "2020-01-01", "2020-01-20", "2020-02-17", "2020-04-10", "2020-05-25", "2020-07-03", "2020-09-07", "2020-11-26", "2020-12-25",
    "2021-01-01", "2021-01-18", "2021-02-15", "2021-04-02", "2021-05-31", "2021-07-05", "2021-09-06", "2021-11-25", "2021-12-24",
    "2022-01-17", "2022-02-21", "2022-04-15", "2022-05-30", "2022-06-20", "2022-07-04", "2022-09-05", "2022-11-24", "2022-12-26",
    "2023-01-02", "2023-01-16", "2023-02-20", "2023-04-07", "2023-05-29", "2023-06-19", "2023-07-04", "2023-09-04", "2023-11-23", "2023-12-25",
    "2024-01-01", "2024-01-15", "2024-02-19", "2024-03-29", "2024-05-27", "2024-06-19", "2024-07-04", "2024-09-02", "2024-11-28", "2024-12-25",
    "2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17"])


def seduta_prima(g: pd.Timestamp) -> pd.Timestamp:
    while g.weekday() > 4 or g in FESTE:
        g -= pd.Timedelta(days=1)
    return g


def scadenza_mensile(anno: int, mese: int) -> pd.Timestamp:
    """Scadenza del contratto VIX del mese: 30 giorni prima del terzo venerdi' del mese dopo (mercoledi'; con le feste la seduta prima)."""
    dopo = pd.Timestamp(anno, mese, 1) + pd.offsets.MonthBegin(1)
    venerdi = dopo + pd.Timedelta(days=(4 - dopo.weekday()) % 7 + 14)
    return seduta_prima(seduta_prima(venerdi) - pd.Timedelta(days=30))


def scarica_vix() -> None:
    f = DATI / "VIX.csv"
    if f.exists():
        return
    r = requests.get(CBOE_VIX, headers=UA, timeout=60); r.raise_for_status()
    d = pd.read_csv(io.StringIO(r.text)); d["DATE"] = pd.to_datetime(d["DATE"], format="%m/%d/%Y")
    d[d["DATE"] <= FINE].to_csv(f, index=False)


def scarica_vx() -> None:
    f = DATI / "VX.csv.gz"
    if f.exists():
        return
    tutti = []
    for m in pd.date_range("2016-01-01", "2025-01-01", freq="MS"):
        s = scadenza_mensile(m.year, m.month)
        r = requests.get(CBOE_VX.format(s.strftime("%Y-%m-%d")), headers=UA, timeout=60)
        if r.status_code != 200:
            raise SystemExit(f"manca il contratto con scadenza {s.date()}: stato {r.status_code}")
        d = pd.read_csv(io.StringIO(r.text)); d["Trade Date"] = pd.to_datetime(d["Trade Date"])
        d = d[d["Trade Date"] <= FINE].copy(); d["scadenza"] = s; tutti.append(d)
        time.sleep(0.5)
    pd.concat(tutti).to_csv(f, index=False)


def alpaca(percorso: str, par: dict):
    """Pagine di data.alpaca.markets (le chiavi le aggiunge il proxy), una richiesta ogni 1,2 secondi."""
    tok = None
    while True:
        p = dict(par, **({"page_token": tok} if tok else {}))
        time.sleep(1.2)
        r = requests.get("https://data.alpaca.markets/" + percorso, params=p, timeout=90)
        if r.status_code == 429:
            time.sleep(10); continue
        r.raise_for_status(); j = r.json()
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def scarica_barre() -> None:
    for agg in ("raw", "split"):
        f = DATI / f"barre_{agg}.csv.gz"
        if f.exists():
            continue
        R = []
        for j in alpaca("v2/stocks/bars", dict(symbols=",".join(TITOLI), timeframe="1Day", start="2015-12-01", end="2024-12-31T23:59:00Z",
                                                 limit=10000, adjustment=agg, feed="sip")):
            for s, bb in (j.get("bars") or {}).items():
                R += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for b in bb]
        pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"]).to_csv(f, index=False)


def scarica_aste() -> None:
    f = DATI / "aste.csv.gz"
    if f.exists():
        return
    R = []

    def scegli(L):
        L = [x for x in (L or []) if x.get("p", 0) > 0]
        if not L:
            return (None, None, None)
        x = max(L, key=lambda z: z.get("s", 0)); return x["p"], x.get("s", 0), x["x"]

    for j in alpaca("v2/stocks/auctions", dict(symbols=",".join(TITOLI), start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, feed="sip")):
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                R.append((s, r["d"], *scegli(r.get("o")), *scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])))
    d = pd.DataFrame(R, columns=["sim", "g", "ap", "ap_n", "ap_x", "ch", "ch_n", "ch_x"])
    d[d["g"] <= "2024-12-31"].to_csv(f, index=False)


if __name__ == "__main__":
    DATI.mkdir(parents=True, exist_ok=True)
    scarica_vix(); scarica_vx(); scarica_barre(); scarica_aste()
    print("scaricato; MB totali", round(sum(f.stat().st_size for f in DATI.iterdir()) / 1e6, 2))
