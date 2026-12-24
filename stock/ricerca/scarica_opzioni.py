"""Barre al minuto delle opzioni con scadenza in giornata (parte A) e il giorno prima della scadenza (parte B), da Alpaca, dal 1° febbraio 2024.
Uso: python3 -m stock.ricerca.scarica_opzioni SPY 2024-02-01 2024-12-31
A: tutte le barre del giorno di scadenza (9:30-16:15). B: seduta precedente, 15:30-16:15. Put da -4,5% a +1,5% del prezzo di riferimento, call al contrario.
Prezzo di riferimento: apertura non aggiustata (A), chiusura non aggiustata (B). Un file per giorno in dati/opzioni/<SIMBOLO>/, fuori da git.
"""
import random, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd, requests

BASE = "https://data.alpaca.markets/"
CART = Path(__file__).with_name("dati") / "opzioni"
NY = "America/New_York"


def chiedi(percorso, par):
    for k in range(900):
        try:
            r = requests.get(BASE + percorso, params=par, timeout=60)
        except requests.RequestException:
            time.sleep(min(2 + 2 * k, 20)); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429:                       # limite di 200 richieste al minuto, diviso fra i lavori in corso
            time.sleep(0.6 + random.random()); continue
        if r.status_code >= 500:
            time.sleep(min(3 + 2 * k, 20)); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def barre_azione(s, inizio, fine, tf):
    righe, tok = [], None
    while True:
        p = dict(symbols=s, timeframe=tf, start=inizio, end=fine, limit=10000, adjustment="raw", feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi("v2/stocks/bars", p); righe += (j.get("bars") or {}).get(s, []); tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(righe); d["t"] = pd.to_datetime(d["t"], utc=True).dt.tz_convert(NY)
    return d


def simboli(s, scad, rif):
    b, a = rif * 0.045, rif * 0.015
    y = scad.strftime("%y%m%d")
    P = [f"{s}{y}P{int(k)*1000:08d}" for k in range(int(np.floor(rif - b)), int(np.ceil(rif + a)) + 1)]
    C = [f"{s}{y}C{int(k)*1000:08d}" for k in range(int(np.floor(rif - a)), int(np.ceil(rif + b)) + 1)]
    return P + C


def barre_opzioni(sym, da, a):
    out = []
    for i in range(0, len(sym), 90):
        tok = None
        while True:
            p = dict(symbols=",".join(sym[i:i + 90]), timeframe="1Min", start=da.isoformat(), end=a.isoformat(), limit=10000)
            if tok: p["page_token"] = tok
            j = chiedi("v1beta1/options/bars", p)
            for k, v in (j.get("bars") or {}).items():
                for x in v: out.append((k, x["t"], x["o"], x["h"], x["l"], x["c"], x["vw"], x["v"], x["n"]))
            tok = j.get("next_page_token")
            if not tok: break
    d = pd.DataFrame(out, columns=["sim", "t", "o", "h", "l", "c", "vw", "v", "n"])
    if len(d):
        t = pd.to_datetime(d["t"], utc=True).dt.tz_convert(NY)
        d["min"] = (t.dt.hour * 60 + t.dt.minute).astype("int16"); d["tipo"] = d["sim"].str[-9]; d["k"] = d["sim"].str[-8:].astype(int) / 1000
        d = d.drop(columns=["t", "sim"])
    return d


def un_giorno(s, prima, g, ap, ch_prima):
    c = CART / s; c.mkdir(parents=True, exist_ok=True)
    for parte, giorno, rif, h1, h2 in (("A", g, ap, "09:30", "16:15"), ("B", prima, ch_prima, "15:30", "16:15")):
        f = c / f"{parte}_{g:%Y-%m-%d}.parquet"
        if f.exists(): continue
        da, a = (pd.Timestamp(f"{giorno:%Y-%m-%d} {h}", tz=NY) for h in (h1, h2))
        barre_opzioni(simboli(s, g, rif), da, a).to_parquet(f)


def main(s, inizio, fine):
    c = CART / s; c.mkdir(parents=True, exist_ok=True)
    d = barre_azione(s, (pd.Timestamp(inizio) - pd.Timedelta(days=7)).strftime("%Y-%m-%d"), fine + "T23:59:00Z", "1Day")
    d["g"] = d["t"].dt.tz_localize(None).dt.normalize(); d = d.set_index("g")
    L = [(d.index[i - 1], d.index[i], d["o"].iloc[i], d["c"].iloc[i - 1]) for i in range(1, len(d)) if d.index[i] >= pd.Timestamp(inizio)]
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex:
        for n, _ in enumerate(ex.map(lambda x: un_giorno(s, *x), L)):
            if n % 50 == 0: print(n, len(L), round(time.time() - t0), flush=True)
    m = barre_azione(s, inizio, fine + "T23:59:00Z", "1Min"); m.to_parquet(c / f"minuti_{inizio}_{fine}.parquet"); print("fatto", len(m), round(time.time() - t0))


if __name__ == "__main__":
    main(*sys.argv[1:4])
