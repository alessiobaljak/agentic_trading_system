"""Prova 364: controllo dei dati su Alpaca (sola lettura, una richiesta ogni 1,6 secondi, riprendibile).
1) barre al minuto grezze (09:30-16:00 di New York) di tutti i riempimenti di A, B e A facili; 2) aste d'apertura dei giorni di ricompra di A;
3) frazionamenti dichiarati attorno ai salti oltre il 60% dentro le tenute."""
import ast, json, time
from pathlib import Path
import pandas as pd, requests

P = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p364")
TMP = P / "tmp"
BASE = "https://data.alpaca.markets"


def chiedi(url, par):
    t = 0
    while True:
        time.sleep(1.6)
        try:
            r = requests.get(BASE + url, params=par, timeout=90)
        except requests.RequestException:
            t += 1
            if t > 20:
                raise
            time.sleep(20)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(20)
            continue
        if r.status_code in (400, 422):
            return {}
        r.raise_for_status()
        return r.json()


def minuti(simbolo, giorno, asof=None):
    par = {"symbols": simbolo, "timeframe": "1Min", "start": f"{giorno}T08:00:00Z", "end": f"{giorno}T23:59:00Z", "limit": 10000, "adjustment": "raw", "feed": "sip"}
    if asof:
        par["asof"] = asof
    bb = (chiedi("/v2/stocks/bars", par).get("bars") or {}).get(simbolo, [])
    d = pd.DataFrame(bb)
    if not len(d):
        return d
    ora = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York")
    m = ora.dt.hour * 60 + ora.dt.minute
    return d[(m >= 570) & (m < 960)]


casi = pd.concat([pd.read_parquet(TMP / f"casi_{n}.parquet") for n in ("A", "B", "A_facili")])
casi["giorno"] = casi.entrata.dt.strftime("%Y-%m-%d")
casi["limite_d"] = casi.prezzo_grezzo.where(~casi.apertura_sopra, casi.limite_grezzo)
casi = casi.drop_duplicates(["simbolo", "giorno", "limite_d"])
fatto = TMP / "minuti.jsonl"
gia = set()
if fatto.exists():
    gia = {(x["simbolo"], x["giorno"], x["limite"]) for x in map(json.loads, fatto.read_text().splitlines())}
with fatto.open("a") as f:
    for x in casi.itertuples():
        chiave = (x.simbolo, x.giorno, float(x.limite_d))
        if chiave in gia:
            continue
        def leggi(asof=None):
            d = minuti(x.simbolo, x.giorno, asof)
            r = dict(simbolo=x.simbolo, giorno=x.giorno, limite=float(x.limite_d), n=len(d))
            if len(d):
                sopra = d[d.h > x.limite_d * (1 + 1e-9)]
                r.update(massimo=float(d.h.max()), primo=float(d.o.iloc[0]), vol_sopra=int(sopra.v.sum()), minuti_sopra=len(sopra),
                         vol_tutto_sopra=int(d[d.l > x.limite_d].v.sum()), asof=bool(asof))
            return r
        r = leggi()
        # se la serie non c'è o il prezzo non torna (simbolo cambiato) si richiede con la data del caso
        if not r["n"] or abs(r["massimo"] / x.limite_d - 1) > 1.0 or r["massimo"] < x.limite_d * 0.9:
            s = leggi(x.giorno)
            if s["n"]:
                r = s
        f.write(json.dumps(r) + "\n")
        f.flush()
print("minuti finiti", flush=True)

A = pd.read_parquet(TMP / "casi_A.parquet")
aste = TMP / "aste.jsonl"
fatti = set()
if aste.exists():
    fatti = {json.loads(r)["giorno"] for r in aste.read_text().splitlines()}
with aste.open("a") as f:
    for g, gruppo in A[A.motivo == "uscita"].groupby(A.uscita.dt.strftime("%Y-%m-%d")):
        if g in fatti:
            continue
        j = chiedi("/v2/stocks/auctions", {"symbols": ",".join(sorted(set(gruppo.simbolo))), "start": g, "end": g, "limit": 10000, "feed": "sip"})
        prezzi = {}
        for s, giorni in (j.get("auctions") or {}).items():
            for d in giorni:
                o = d.get("o") or []
                if o:
                    prezzi[s] = max(o, key=lambda a: a.get("s", 0))["p"]
        f.write(json.dumps(dict(giorno=g, prezzi=prezzi)) + "\n")
        f.flush()
print("aste finite", flush=True)

salti = [ast.literal_eval(r) for r in (TMP / "salti.txt").read_text().splitlines()]
righe = []
for s, g, a, gz in salti:
    g0 = pd.Timestamp(g)
    j = chiedi("/v1/corporate-actions", {"symbols": s, "types": "forward_split,reverse_split,stock_dividend,spin_off",
                                          "start": str((g0 - pd.Timedelta(days=5)).date()), "end": str((g0 + pd.Timedelta(days=5)).date())})
    righe.append(dict(simbolo=s, giorno=g, corretto=a, grezzo=gz, azioni=j.get("corporate_actions") or {}))
(TMP / "salti_azioni.json").write_text(json.dumps(righe))
print("FINITO", flush=True)
