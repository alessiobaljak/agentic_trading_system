"""Prova 244: prezzi di Alpaca (sola lettura, al massimo 60 richieste al minuto, fino al 31/12/2024).
casi: barre giornaliere raw e all intorno a ogni caso (asof per le righe «simbolo»). largo: tutte le serie del legame, per il controllo a caso."""
import re, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.prova_244.casi import D, DATI, candidati, legame_pulito

URL = "https://data.alpaca.markets/v2/stocks/"
FINE = "2024-12-31"
_ultima = [0.0]
_turno = threading.Lock()


def chiama(cosa, par):
    for k in range(8):
        with _turno: time.sleep(max(0, _ultima[0] + 1.02 - time.time())); _ultima[0] = time.time()          # 60 al minuto in tutto, fra i fili
        try: r = requests.get(URL + cosa, params=par, timeout=90)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code == 429 or r.status_code >= 500: time.sleep(5 * (k + 1)); continue
        if r.status_code in (400, 404, 422): return None
        r.raise_for_status(); return r.json()
    raise RuntimeError(f"Alpaca non risponde: {cosa}")


def a_pagine(cosa, campo, simboli, par):
    """{simbolo: [righe]} seguendo le pagine; se Alpaca rifiuta il gruppo lo divide."""
    fuori, pagina = {}, None
    while True:
        j = chiama(cosa, {**par, "symbols": ",".join(simboli), "limit": 10000, "feed": "sip", **({"page_token": pagina} if pagina else {})})
        if j is None:
            assert not pagina
            if len(simboli) == 1: return {}
            m = len(simboli) // 2
            return {**a_pagine(cosa, campo, simboli[:m], par), **a_pagine(cosa, campo, simboli[m:], par)}
        for s, b in (j.get(campo) or {}).items(): fuori.setdefault(s, []).extend(b)
        pagina = j.get("next_page_token")
        if not pagina: return fuori


def barre(simboli, inizio, fine, asof=None):
    par = {"timeframe": "1Day", "start": inizio, "end": min(fine, FINE), **({"asof": asof} if asof else {})}
    parti = []
    for agg in ("raw", "all"):
        B = a_pagine("bars", "bars", simboli, {**par, "adjustment": agg})
        d = pd.DataFrame([(s, b["t"][:10], b["o"], b["c"], b["v"]) for s, bb in B.items() for b in bb], columns=["serie", "g", "o", "c", "v"])
        parti.append(d if agg == "raw" else d[["serie", "g", "o", "c"]].rename(columns={"o": "o_a", "c": "c_a"}))
    j = parti[0].merge(parti[1], on=["serie", "g"]).rename(columns={"o": "o_r", "c": "c_r"})
    j["g"] = pd.to_datetime(j.g); return j[j.g <= FINE]


def casi():
    p, x = candidati(); x = x.copy()
    x["asof"] = x.depositato.where(x.tipo == "simbolo")
    x["gruppo"] = x["asof"].dt.strftime("%Y-%m-%d").fillna("m" + x.depositato.dt.strftime("%Y-%m"))
    cart = D / "pezzi"; cart.mkdir(exist_ok=True)
    def finestra(y):
        return (max(y.depositato.min() - pd.Timedelta(days=50), pd.Timestamp("2016-01-01")).strftime("%Y-%m-%d"), (y.depositato.max() + pd.Timedelta(days=110)).strftime("%Y-%m-%d"))
    def uno(y, asof):
        s = sorted(y.serie.unique()); i, f = finestra(y)
        parti = [barre(s[k:k + 70], i, f, asof) for k in range(0, len(s), 70)]
        z = pd.concat(parti); return y[["caso", "serie"]].merge(z, on="serie")
    def gruppo(n, nome, y):
        f = cart / f"{nome}.parquet"
        if f.exists(): return
        asof = None if nome.startswith("m") else nome
        z = uno(y, asof)
        manca = y[~y.caso.isin(z.caso)] if len(z) else y
        if len(manca):                                              # seconda strada: l'altro modo
            z = pd.concat([z, uno(manca, None if asof else manca.depositato.max().strftime("%Y-%m-%d"))])
        z.to_parquet(cart / f"{nome}.tmp"); (cart / f"{nome}.tmp").rename(f)
        if n % 100 == 0: print(n, nome, len(z), flush=True)
    with ThreadPoolExecutor(5) as ex:
        list(ex.map(lambda t: gruppo(t[0], *t[1]), enumerate(x.groupby("gruppo"))))
    z = pd.concat([pd.read_parquet(f) for f in cart.glob("*.parquet")]).drop_duplicates(["caso", "serie", "g"])
    z.to_parquet(D / "casi_barre.parquet")
    for f in cart.glob("*.parquet"): f.unlink()
    cart.rmdir(); print("FINITO casi", len(z), z.caso.nunique(), "su", x.caso.nunique())


def largo():
    """Serie del legame: prima i file già in casa, poi Alpaca per il resto."""
    tutte = sorted(set(legame_pulito().serie))
    casa, resto = [], []
    for s in tutte:
        a, r = (DATI / f"alpaca_{s}_1Day_2015-01-01_{FINE}_{k}.csv.gz" for k in ("all", "raw"))
        if a.exists() and r.exists():
            try:
                x = pd.read_csv(r, usecols=["ora", "Open", "Close", "Volume"]); y = pd.read_csv(a, usecols=["ora", "Open", "Close"])
            except ValueError: resto.append(s); continue
            j = x.merge(y, on="ora", suffixes=("_r", "_a"))
            casa.append(pd.DataFrame({"serie": s, "g": pd.to_datetime(j.ora.str[:10]), "o_r": j.Open_r, "c_r": j.Close_r, "v": j.Volume, "o_a": j.Open_a, "c_a": j.Close_a}))
        else: resto.append(s)
    print("serie", len(tutte), "in casa", len(casa), "da scaricare", len(resto), flush=True)
    parti = [pd.concat(casa)] if casa else []
    with ThreadPoolExecutor(5) as ex:
        for n, z in enumerate(ex.map(lambda i: barre(resto[i:i + 40], "2016-01-01", FINE), range(0, len(resto), 40))):
            parti.append(z)
            if n % 20 == 0: print(n * 40, flush=True)
    z = pd.concat(parti); z = z[(z.g <= FINE) & (z.v > 0) & (z.g >= "2016-01-01")]
    for k in ("o_r", "c_r", "o_a", "c_a", "v"): z[k] = z[k].astype("float32")
    z["serie"] = z.serie.astype("category"); z.to_parquet(D / "largo.parquet", index=False); print("FINITO largo", len(z), z.serie.nunique())


if __name__ == "__main__":
    for c in sys.argv[1:]: {"casi": casi, "largo": largo}[c]()
