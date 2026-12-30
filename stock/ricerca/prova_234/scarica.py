"""Scarico dei dati della prova 234 (solo fino al 31/12/2024). Alpaca: al massimo ~85 richieste al minuto, sola lettura.
Uso: python3 -m stock.ricerca.prova_234.scarica yahoo|giorni|quarti|aste|1558"""
import sys, time, threading
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import requests
from stock.ricerca import scarica_opzioni as so
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_234.comune import D, CASA, VALUTE, AMERICA, ASOF
I, F = "2016-01-01", "2024-12-31T23:59:00Z"
ULT, SER, OK = [0.0], threading.Lock(), [0, 0]


def chiedi(percorso, par):
    """ogni tentativo, anche quello respinto, passa dallo stesso orologio: mai oltre ~92 richieste al minuto in tutto."""
    for k in range(900):
        with SER:
            time.sleep(max(0.0, ULT[0] + 0.65 - time.time())); ULT[0] = time.time()
        try:
            r = requests.get(so.BASE + percorso, params=par, timeout=90)
        except requests.RequestException:
            time.sleep(min(2 + 2 * k, 20)); continue
        OK[r.status_code != 200] += 1
        if r.status_code == 200: return r.json()
        if r.status_code == 429 or r.status_code >= 500: time.sleep(2.0); continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def pagine(percorso, chiave, sim, par):
    tok = None
    while True:
        p = dict(par, symbols=",".join(sim), limit=10000, feed="sip")
        if tok: p["page_token"] = tok
        j = chiedi(percorso, p)
        for s, L in (j.get(chiave) or {}).items():
            for r in L: yield s, r
        tok = j.get("next_page_token")
        if not tok: break


def gruppi(S, n=25):
    """simboli ancora vivi a blocchi; gli usciti dalla borsa uno per uno con la loro data."""
    V = [s for s in S if s not in ASOF]
    return [(V[k:k + n], {}) for k in range(0, len(V), n)] + [([s], {"asof": ASOF[s]}) for s in S if s in ASOF]


def giorni():
    for adj in ("raw", "split", "all"):
        R = [(s, x["t"][:10], x["o"], x["c"], x["v"]) for S, extra in gruppi(AMERICA + VALUTE) for s, x in pagine("v2/stocks/bars", "bars", S, dict(timeframe="1Day", start=I, end=F, adjustment=adj, **extra))]
        pd.DataFrame(R, columns=["sim", "g", "o", "c", "v"]).to_parquet(D / f"giorni_{adj}.parquet"); print(adj, len(R), flush=True)


def quarti():
    """barre di 15 minuti dalle 14:00 per i titoli e i cambi (una richiesta al giorno, resta l'ultima chiusa entro le 15:45); per lo SPY tutte quelle dalle 4:00."""
    G = sorted(pd.read_parquet(D / "giorni_raw.parquet").query("sim=='SPY'").g.unique()); t0 = time.time()
    vivi = [s for s in AMERICA + VALUTE if s not in ASOF and s != "SPY"]

    def righe(S, **par):
        return [(s, x["t"], x["c"]) for s, x in pagine("v2/stocks/bars", "bars", S, dict(timeframe="15Min", adjustment="raw", **par))]

    def pezzo(nome, R):
        f = D / f"q_{nome}.parquet"
        if f.exists(): return
        x = R(); pd.DataFrame(x, columns=["sim", "t", "c"]).to_parquet(f); print(nome, len(x), "ok", OK[0], "respinte", OK[1], round(time.time() - t0), flush=True)

    def giorno(g):
        da, fi = (pd.Timestamp(f"{g} {h}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in ("14:00", "15:30"))
        return righe(vivi, start=da, end=fi)

    for a in range(2017, 2025):
        if (D / f"quarti_{a}.parquet").exists(): continue
        fine = dict(start=f"{a}-01-01", end=f"{a}-12-31T23:59:00Z")
        pezzo(f"spy_{a}", lambda: righe(["SPY"], **fine))
        for s, data in ASOF.items():
            if str(a) <= data[:4]: pezzo(f"usciti_{a}_{s}", lambda s=s, data=data: righe([s], asof=data, **fine))
        Ga = [x for x in G if x[:4] == str(a)]
        with ThreadPoolExecutor(3) as ex:
            for m in range(1, 13):
                Gm = [x for x in Ga if int(x[5:7]) == m]
                pezzo(f"vivi_{a}_{m:02d}", lambda Gm=Gm: [r for L in ex.map(giorno, Gm) for r in L])
        d = pd.concat([pd.read_parquet(f) for f in D.glob("q_*.parquet") if str(a) in f.stem.split("_")])
        t = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
        d["g"] = t.dt.tz_localize(None).dt.normalize(); d["min"] = t.dt.hour * 60 + t.dt.minute
        spy = d[(d.sim == "SPY") & (d["min"] >= 240) & (d["min"] <= 930)]
        alt = d[(d.sim != "SPY") & (d["min"] >= 840) & (d["min"] <= 930)].sort_values("min").groupby(["sim", "g"], as_index=False).tail(1)
        pd.concat([spy, alt])[["sim", "g", "min", "c"]].to_parquet(D / f"quarti_{a}.parquet")
        for f in D.glob("q_*.parquet"):                     # i file di passaggio si cancellano
            if str(a) in f.stem.split("_"): f.unlink()
        print("ANNO", a, len(spy) + len(alt), flush=True)


def aste():
    t0 = time.time()
    for k, (S, extra) in enumerate(gruppi(AMERICA, 6)):
        f = D / f"aste_{S[0]}.parquet"
        if f.exists(): continue
        R = [(s, r["d"], *scegli(r.get("o")), *scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])) for s, r in pagine("v2/stocks/auctions", "auctions", S, dict(start=I, end=F, **extra))]
        pd.DataFrame(R, columns=["sim", "g", "ap", "ap_n", "ap_x", "ch", "ch_n", "ch_x"]).to_parquet(f)
        if k % 4 == 0: print(k, len(R), round(time.time() - t0), flush=True)
    print("aste fatte", round(time.time() - t0))


def p1558():
    """solo per l'informazione «entrata alle 15:58»: ultima barra al minuto chiusa entro le 15:58, un giorno per richiesta."""
    G = sorted(pd.read_parquet(D / "giorni_raw.parquet").query("sim=='SPY'").g.unique()); t0 = time.time()
    def giorno(g):
        da, fi = (pd.Timestamp(f"{g} {h}", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for h in ("15:50", "15:57"))
        u = {}
        for s, x in pagine("v2/stocks/bars", "bars", AMERICA, dict(timeframe="1Min", start=da, end=fi, adjustment="raw")): u[s] = x["c"]
        return [(s, g, c) for s, c in u.items()]

    for a in range(2016, 2025):
        f = D / f"m1558_{a}.parquet"
        if f.exists(): continue
        with ThreadPoolExecutor(3) as ex: R = [r for L in ex.map(giorno, [x for x in G if x[:4] == str(a)]) for r in L]
        pd.DataFrame(R, columns=["sim", "g", "c"]).to_parquet(f); print(a, len(R), "ok", OK[0], "respinte", OK[1], round(time.time() - t0), flush=True)


def yahoo():
    import yfinance as yf
    (D / "yahoo").mkdir(exist_ok=True)
    for s in sorted(set(CASA.values())) + sorted(CASA) + ["SPY"]:
        f = D / "yahoo" / f"{s}.csv"
        if f.exists(): continue
        d = yf.download(s, start="2015-01-01", end="2025-01-01", progress=False, auto_adjust=False, actions=True, multi_level_index=False)
        if len(d): d[d.index <= "2024-12-31"].to_csv(f)
        time.sleep(1.0)
    manca = [s for s in sorted(set(CASA.values())) if not (D / "yahoo" / f"{s}.csv").exists()]
    print("case senza dati", manca, "USA senza Yahoo", [s for s in sorted(CASA) if not (D / "yahoo" / f"{s}.csv").exists()])


if __name__ == "__main__":
    dict(yahoo=yahoo, giorni=giorni, quarti=quarti, aste=aste, **{"1558": p1558})[sys.argv[1]]()
