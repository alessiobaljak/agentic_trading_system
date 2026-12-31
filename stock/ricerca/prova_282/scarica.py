"""Prova 282: scarico da Alpaca (barre al minuto di seduta, barre giornaliere, aste). Al massimo 20 richieste al minuto, con ripresa. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_282.scarica bassi | minuti [controllo]"""
import os, sys, time
import numpy as np, pandas as pd, requests
from stock.ricerca.prova_282.comune import *

URL = "https://data.alpaca.markets/v2/stocks/"
ULTIMA = [0.0]
RICHIESTE = [0]


def chiedi(percorso, par):
    for k in range(60):
        attesa = 3.05 - (time.time() - ULTIMA[0])
        if attesa > 0:
            time.sleep(attesa)
        ULTIMA[0] = time.time()
        RICHIESTE[0] += 1
        try:
            r = requests.get(URL + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(5 + k); continue
        raise ValueError(f"{r.status_code} {r.text[:120]}")
    raise RuntimeError("troppi tentativi")


def pagine(percorso, simboli, par, chiave):
    """Tutte le pagine; se un simbolo non valido fa rifiutare la richiesta si divide la lista. Rende [(simbolo, riga)]."""
    R, tok = [], None
    while True:
        try:
            j = chiedi(percorso, {**par, "symbols": ",".join(simboli), "limit": 10000, **({"page_token": tok} if tok else {})})
        except ValueError:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return pagine(percorso, simboli[:m], par, chiave) + pagine(percorso, simboli[m:], par, chiave)
        for s, L in (j.get(chiave) or {}).items():
            R += [(s, x) for x in L]
        tok = j.get("next_page_token")
        if not tok:
            return R


def seduta(giorno):
    a = pd.Timestamp(f"{giorno:%Y-%m-%d} 09:30", tz="America/New_York")
    b = pd.Timestamp(f"{giorno:%Y-%m-%d} 15:59", tz="America/New_York")
    return a.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ"), b.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")


def minuti(giorno, simboli, asof=False, inizio=None, fine=None):
    i, f = seduta(giorno)
    par = dict(timeframe="1Min", start=inizio or i, end=fine or f, adjustment="raw", feed="sip")
    if asof:
        par["asof"] = f"{giorno:%Y-%m-%d}"
    R = pagine("bars", simboli, par, "bars")
    d = pd.DataFrame([(s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for s, x in R], columns=["sim", "t", "o", "h", "l", "c", "v"])
    t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
    d["m"] = (t.dt.hour * 60 + t.dt.minute).astype("int16")          # minuti dalla mezzanotte di New York
    return d.drop(columns="t")


def coerenti(d, attesi):
    """Simboli le cui barre al minuto sono la serie voluta: ultima chiusura entro il 15% della chiusura giornaliera e minimo non lontano."""
    if d.empty:
        return set()
    u = d.sort_values("m").groupby("sim").c.last()
    return {s for s, c in u.items() if s in attesi and abs(c / attesi[s] - 1) <= 0.15}


def giorno_candidati(giorno, righe):
    """righe: universo del giorno da scaricare (simbolo, c_r). Prima senza asof, poi con asof per chi non torna. Con SPY."""
    attesi = dict(zip(righe.simbolo, righe.c_r))
    S = sorted(attesi)
    d = minuti(giorno, S + ["SPY"])
    ok = coerenti(d, attesi)
    spy_ = d[d.sim == "SPY"]
    d = d[d.sim.isin(ok)]
    resta = [s for s in S if s not in ok]
    if resta:
        e = minuti(giorno, resta, asof=True)
        ok2 = coerenti(e, attesi)
        d = pd.concat([d, e[e.sim.isin(ok2)]])
        ok |= ok2
    stato = pd.DataFrame(dict(sim=S, trovato=[s in ok for s in S]))
    return pd.concat([d, spy_]), stato


def scarica_giorni(C, cartella, nome="avanzamento"):
    """C: tavola (data, simbolo, c_r). Un file per giorno in dati/p282/<cartella>/; salta i simboli già fatti."""
    dest = D / cartella
    dest.mkdir(parents=True, exist_ok=True)
    G = list(C.groupby("data"))
    t0 = time.time()
    for n, (g, x) in enumerate(G):
        f, fs = dest / f"{g:%Y%m%d}.parquet", dest / f"{g:%Y%m%d}.stato.parquet"
        if fs.exists():
            st = pd.read_parquet(fs)
            x = x[~x.simbolo.isin(set(st.sim))]
            if x.empty:
                continue
        d, st = giorno_candidati(g, x)
        if fs.exists():
            vecchie = pd.read_parquet(f)
            d = pd.concat([vecchie, d[~d.sim.isin(set(vecchie.sim))]])
            st = pd.concat([pd.read_parquet(fs), st])
        d.to_parquet(f, index=False, compression="zstd")
        st.to_parquet(fs, index=False)
        if n % 25 == 0 or n == len(G) - 1:
            (QUI / f"{nome}.txt").write_text(f"{n + 1}/{len(G)} giorni, {RICHIESTE[0]} richieste, {round(time.time() - t0)} s, ultimo {g:%Y-%m-%d}\n")
    print("fatto", len(G), "giorni,", RICHIESTE[0], "richieste,", round(time.time() - t0), "s")


def bassi():
    """Minimo giornaliero per le serie che nel pannello della 176 non ci sono (quelle aggiunte, «~x»)."""
    u = pd.read_parquet(D / "universo.parquet")
    S = sorted(u[u.basso.isna()].simbolo.unique())
    R = []
    for i in range(0, len(S), 25):
        for adj in ("raw",):
            L = pagine("bars", S[i:i + 25], dict(timeframe="1Day", start="2016-01-01", end="2024-12-31T23:00:00Z", adjustment=adj, feed="sip"), "bars")
            R += [(s, x["t"][:10], x["l"], x["c"]) for s, x in L]
    d = pd.DataFrame(R, columns=["simbolo", "data", "l", "c"])
    d["data"] = pd.to_datetime(d.data)
    d[d.data <= FINE].to_parquet(D / "bassi_x.parquet", index=False)
    print("barre giornaliere", len(d), "simboli", d.simbolo.nunique(), "di", len(S), "richieste", RICHIESTE[0])


def candidati():
    u = pd.read_parquet(D / "universo.parquet")
    b = pd.read_parquet(D / "bassi_x.parquet")
    u = u.merge(b.assign(q=b.l / b.c)[["simbolo", "data", "q"]], on=["simbolo", "data"], how="left")
    u["basso"] = u.basso.fillna(u.q * u.c_r)
    return u, u[u.basso <= 0.92 * u.ref].copy()


def giorni_controllo():
    K = sedute()
    K = K[(K >= "2020-01-01") & (K <= FINE)]
    return sorted(K[np.random.default_rng(282).choice(len(K), 20, replace=False)])


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "bassi":
        bassi()
        u, c = candidati()
        print("senza minimo dopo:", int(u.basso.isna().sum()), "| candidati", len(c), "| titoli-giorno per anno", c.data.dt.year.value_counts().sort_index().to_dict())
        n = c.groupby("data").size()
        print("giorni", len(n), "| stima richieste", int(np.ceil((n + 1) * 390 / 10000).sum()))
    else:
        u, c = candidati()
        if len(sys.argv) > 2:
            c = c[c.data.isin(giorni_controllo())]
        scarica_giorni(c[["data", "simbolo", "c_r"]], "minuti", "avanzamento_minuti")
    sys.stdout.flush()
    os._exit(0)
