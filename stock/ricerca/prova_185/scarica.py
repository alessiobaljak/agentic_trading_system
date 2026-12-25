"""Prova 185: scarico dei dati. Niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_185.scarica alpaca | sec"""
import glob, gzip, json, os, sys, time
from pathlib import Path
import pandas as pd, requests
from stock.ricerca import vault, dati_comuni as dc
from stock.ricerca.prova_159 import cik as K

QUI = Path(__file__).resolve().parent
DATI = QUI / "dati"
P22 = dc.DATI / "p22_sec"
FINE = "2024-12-31"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
_u = {"a": 0.0, "s": 0.0}


def prendi(url, par=None, chi="a"):
    passo = 3.1 if chi == "a" else 0.55          # 20 al minuto verso Alpaca, sotto 2 al secondo verso la SEC
    for t in range(20):
        att = passo - (time.time() - _u[chi])
        if att > 0:
            time.sleep(att)
        _u[chi] = time.time()
        try:
            r = requests.get(url, params=par, timeout=90, headers=UA if chi == "s" else None)
        except requests.RequestException:
            time.sleep(5); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 404:
            return None
        if r.status_code == 400:
            raise ValueError(r.text[:200])
        time.sleep(30 if r.status_code in (403, 429) else 5)
    raise RuntimeError("troppi tentativi " + url)


def universo():
    u = dc.universo_mensile(500)
    return u[u.mese >= "2020-01-01"]


def azioni_societarie():
    f = DATI / "azioni_societarie.json.gz"
    if f.exists():
        return
    S = sorted(universo().simbolo.unique())
    out = {}
    for i in range(0, len(S), 50):
        par = {"symbols": ",".join(S[i:i + 50]), "types": "cash_dividend,forward_split,reverse_split,stock_dividend",
               "start": "2019-01-01", "end": FINE, "limit": 1000}
        while True:
            j = prendi("https://data.alpaca.markets/v1/corporate-actions", par)
            for k, v in j["corporate_actions"].items():
                out.setdefault(k, []).extend(r for r in v if str(r.get("ex_date", "")) <= FINE)
            if not j.get("next_page_token"):
                break
            par["page_token"] = j["next_page_token"]
        print("societarie", i, flush=True)
    for v in out.values():                       # le date di pagamento oltre il periodo non si salvano
        for r in v:
            for c in ("payable_date", "record_date", "process_date", "due_bill_redemption_date"):
                if str(r.get(c, "")) > FINE:
                    r.pop(c)
    with gzip.open(f, "wt") as o:
        json.dump(out, o)


def prezzi_grezzi():
    f = DATI / "grezzi.csv.gz"
    if f.exists():
        return
    S = sorted(universo().simbolo.unique())
    pezzi, manca = [], []
    for s in S:
        v = dc.DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_raw.csv.gz"
        if v.exists():
            d = pd.read_csv(v, usecols=["ora", "Close"])
            d["g"] = d.ora.str[:10]; d["sim"] = s
            pezzi.append(d[d.g >= "2020-01-01"][["sim", "g", "Close"]])
        else:
            manca.append(s)
    print("gia' scaricati", len(pezzi), "mancano", len(manca), flush=True)

    def molti(gruppo):
        par = {"symbols": ",".join(gruppo), "timeframe": "1Day", "start": "2020-01-01", "end": "2024-12-31T23:00:00-05:00",
               "limit": 10000, "adjustment": "raw", "feed": "sip"}
        righe = []
        while True:
            try:
                j = prendi("https://data.alpaca.markets/v2/stocks/bars", par)
            except ValueError:
                if len(gruppo) == 1:
                    return []
                m = len(gruppo) // 2
                return molti(gruppo[:m]) + molti(gruppo[m:])
            for s, bb in (j.get("bars") or {}).items():
                righe += [(s, b["t"][:10], b["c"]) for b in bb]
            if not j.get("next_page_token"):
                return righe
            par["page_token"] = j["next_page_token"]

    for i in range(0, len(manca), 50):
        pezzi.append(pd.DataFrame(molti(manca[i:i + 50]), columns=["sim", "g", "Close"]))
        print("grezzi", i, flush=True)
    d = pd.concat(pezzi)
    d = d[d.g <= FINE]
    d.to_csv(f, index=False)


def fondi():
    for s in ("SPY", "QQQ", "IWM"):
        for agg in ("raw", "all"):
            f = DATI / f"barre_{s}_{agg}.csv"
            if f.exists():
                continue
            j = prendi("https://data.alpaca.markets/v2/stocks/bars", {"symbols": s, "timeframe": "1Day", "start": "2020-01-01",
                       "end": "2024-12-31T23:00:00-05:00", "limit": 10000, "adjustment": agg, "feed": "sip"})
            assert not j.get("next_page_token")
            d = pd.DataFrame([(b["t"][:10], b["c"]) for b in j["bars"][s]], columns=["g", "c"])
            vault.controlla_serie(pd.DatetimeIndex(d.g)); d.to_csv(f, index=False)
        f = DATI / f"aste_{s}.csv"
        if f.exists():
            continue
        par = {"symbols": s, "start": "2020-01-01", "end": "2024-12-31T23:59:00Z", "limit": 10000, "feed": "sip"}
        R = []
        while True:
            j = prendi("https://data.alpaca.markets/v2/stocks/auctions", par)
            for r in j["auctions"].get(s, []):
                c = [x for x in (r.get("c") or []) if x["t"][:10] == r["d"] and x.get("p", 0) > 0]
                if c:
                    R.append((r["d"], max(c, key=lambda z: z.get("s", 0))["p"]))
            if not j.get("next_page_token"):
                break
            par["page_token"] = j["next_page_token"]
        d = pd.DataFrame(R, columns=["g", "asta"]); vault.controlla_serie(pd.DatetimeIndex(d.g)); d.to_csv(f, index=False)


def cik_simboli() -> dict:
    """{simbolo: {anno: cik}} dai moduli 3/4/5 di allora (+-270 giorni da meta' anno), poi dall'elenco di oggi."""
    u = universo()
    out = {}
    for s, g in u.groupby("simbolo"):
        for a in sorted(set(g.mese.dt.year)):
            c, _ = K.candidati(s, pd.Timestamp(a, 7, 1))
            if not c:
                continue
            o = K.oggi().get(s)
            out.setdefault(s, {})[str(a)] = o[0] if o and o[0] in [x[0] for x in c] else c[0][0]
    return out


def sec():
    m = cik_simboli()
    (DATI / "cik.json").write_text(json.dumps(m))
    ciks = sorted({c for v in m.values() for c in v.values()})
    nuovi = [c for c in ciks if not (P22 / f"fatti_{c:010d}.json.gz").exists() and not (DATI / f"azioni_{c:010d}.json").exists()]
    print(len(m), "simboli con CIK;", len(ciks), "CIK;", len(nuovi), "da scaricare", flush=True)
    for n, c in enumerate(nuovi):
        j = prendi(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{c:010d}/dei/EntityCommonStockSharesOutstanding.json", chi="s")
        R = []
        for v in (j or {}).get("units", {}).get("shares", []):
            if v.get("form") in ("10-K", "10-Q") and v["filed"] <= FINE:
                R.append([v["end"], v["val"], v["filed"]])
        (DATI / f"azioni_{c:010d}.json").write_text(json.dumps(R))
        if n % 100 == 0:
            print("sec", n, len(nuovi), flush=True)
    print("fatto")


if __name__ == "__main__":
    DATI.mkdir(exist_ok=True)
    if sys.argv[1] == "alpaca":
        azioni_societarie(); prezzi_grezzi(); fondi(); print("fatto")
    else:
        sec()
