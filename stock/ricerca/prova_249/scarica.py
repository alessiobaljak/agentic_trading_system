"""Prova 249: scarico dei dati in stock/ricerca/dati/p249/. Niente dopo il 31/12/2024. Uso: python3 -m stock.ricerca.prova_249.scarica mensili|giornaliere|conti|aste"""
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca.dati_comuni import FONDI, elenco_titoli
from stock.ricerca.simboli import simboli_noti

DATI = Path(__file__).parents[1] / "dati"
D = DATI / "p249"
UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
ULTIMA = [0.0]


def alpaca(percorso, par, passo=1.05):
    for k in range(8):
        time.sleep(max(0, ULTIMA[0] + passo - time.time()))
        ULTIMA[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=120)
        except requests.RequestException:
            time.sleep(5 * (k + 1))
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10)
            continue
        if r.status_code == 400 and "symbol" in r.text:
            return {"rifiutato": r.json().get("message", "")}
        r.raise_for_status()
        return r.json()
    raise RuntimeError("Alpaca non risponde: " + percorso)


def barre(simboli, intervallo, aggiustamento):
    R, tok = [], None
    while True:
        par = dict(symbols=",".join(simboli), timeframe=intervallo, start="2016-01-01", end="2024-12-31", limit=10000, adjustment=aggiustamento, feed="sip")
        if tok:
            par["page_token"] = tok
        j = alpaca("v2/stocks/bars", par)
        if "rifiutato" in j:  # un simbolo che Alpaca rifiuta: si toglie quello nominato, altrimenti si divide il gruppo
            x = j["rifiutato"].split(":")[-1].strip()
            print("rifiutato", j["rifiutato"][:60], flush=True)
            if x in simboli and len(simboli) > 1:
                return barre([s for s in simboli if s != x], intervallo, aggiustamento)
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return barre(simboli[:m], intervallo, aggiustamento) + barre(simboli[m:], intervallo, aggiustamento)
        for s, bb in (j.get("bars") or {}).items():
            R += [(s, b["t"][:10], b["o"], b["c"], b["v"], b.get("vw")) for b in bb]
        tok = j.get("next_page_token")
        if not tok:
            return R


def tavola(R):
    d = pd.DataFrame(R, columns=["sim", "g", "o", "c", "v", "vw"])
    d["g"] = pd.to_datetime(d.g)
    assert not len(d) or d.g.max() <= pd.Timestamp("2024-12-31")
    return d


def fondi():
    n = elenco_titoli().set_index("simbolo")["nome"].astype(str)
    f = n[n.str.contains(r"\bETF\b|\bETN\b|\bFund\b|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|\b[23]X\b|Leveraged|Ultra|\bIndex\b|Select Sector|VelocityShares|\bTrust Series\b", case=False, regex=True)].index
    return set(f) | set(FONDI)


def mensili():
    F = fondi()
    S = [s for s in simboli_noti() if s not in F]
    R = []
    t0 = time.time()
    for i in range(0, len(S), 200):
        R += barre(S[i:i + 200], "1Month", "raw")
        if i % 1000 == 0:
            print("secondi", round(time.time() - t0), flush=True)
            print("mensili", i, len(S), len(R), flush=True)
    tavola(R).to_parquet(D / "mensili_raw.parquet")
    print("fatto mensili", len(S), "simboli chiesti,", len(R), "barre")


def mensili2():
    """I simboli tolti dal filtro largo sul nome che il legame da' a una societa' (per esempio Ultra Clean, American Vanguard)."""
    L = pd.read_parquet(DATI / "legame.parquet", columns=["sim"])
    S = sorted(fondi() & set(L.sim) - set(FONDI))
    R = []
    for i in range(0, len(S), 200):
        R += barre(S[i:i + 200], "1Month", "raw")
    d = pd.concat([pd.read_parquet(D / "mensili_raw.parquet"), tavola(R)]).drop_duplicates(["sim", "g"])
    d.to_parquet(D / "mensili_raw.parquet")
    print("aggiunti", len(S), "simboli,", len(R), "barre")


def candidati():
    m = tavola([]) if False else pd.read_parquet(D / "mensili_raw.parquet")
    m = m[(m.v > 0) & (m.c >= 3)]
    m = m.assign(d=m.v * m.vw.fillna(m.c))
    return sorted(set(m.sort_values("d", ascending=False).groupby("g").head(1800).sim))


def giornaliere():
    S = candidati()
    print("candidati", len(S), flush=True)
    for agg in ("raw", "all"):
        (D / f"barre_{agg}").mkdir(exist_ok=True)
        fatti = set()
        for f in (D / f"barre_{agg}").glob("*.parquet"):
            fatti |= set(pd.read_parquet(f, columns=["sim"]).sim)
        mancano = []
        for s in [x for x in S if x not in fatti]:
            if not (DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{agg}.csv.gz").exists():
                mancano.append(s)
        print(agg, "da scaricare", len(mancano), flush=True)
        for k, i in enumerate(range(0, len(mancano), 20)):
            f = D / f"barre_{agg}" / f"{mancano[i]}_{len(mancano[i:i + 20])}.parquet"
            tavola(barre(mancano[i:i + 20], "1Day", agg)).to_parquet(f)
            if k % 25 == 0:
                print(agg, k, len(mancano) // 20, flush=True)
    print("fatto giornaliere")


def conti():
    cik = [int(x) for x in (D / "cik.txt").read_text().split()]
    f = D / "debito.parquet"
    R, fatti = [], set()
    parti = D / "conti_parti"
    parti.mkdir(exist_ok=True)
    for p in parti.glob("*.parquet"):
        x = pd.read_parquet(p)
        fatti |= set(x.cik)
    da_fare = [c for c in cik if c not in fatti]
    ses = requests.Session()
    ultima, errori, t0 = 0.0, [], time.time()
    for n, c in enumerate(da_fare):
        righe = None
        for k in range(5):
            time.sleep(max(0, ultima + 1.0 - time.time()))
            ultima = time.time()
            try:
                r = ses.get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{c:010d}.json", headers=UA, timeout=120)
            except requests.RequestException:
                time.sleep(5)
                continue
            if r.status_code == 404:
                righe = []
                break
            if r.status_code != 200:
                time.sleep(15 * (k + 1))
                continue
            g = (r.json().get("facts") or {}).get("us-gaap") or {}
            righe = [(c, tag, x.get("end"), x.get("filed"), x.get("val"), x.get("form"), x.get("accn"))
                     for tag in ("LongTermDebtCurrent", "Assets") for x in ((g.get(tag) or {}).get("units") or {}).get("USD", [])
                     if x.get("filed", "9") <= "2024-12-31"]
            break
        if righe is None:
            errori.append(c)
        else:
            R += righe or [(c, "vuoto", None, None, None, None, None)]
        if len({x[0] for x in R}) >= 200 or n == len(da_fare) - 1:
            pd.DataFrame(R, columns=["cik", "tag", "end", "filed", "val", "form", "accn"]).to_parquet(parti / f"{int(time.time()*10)}.parquet")
            R = []
            print("conti", n + 1, len(da_fare), "errori", len(errori), "secondi", round(time.time() - t0), flush=True)
    d = pd.concat([pd.read_parquet(p) for p in parti.glob("*.parquet")])
    d = d[d.tag != "vuoto"]
    d.to_parquet(f)
    print("fatto conti:", len(cik), "societa', con dati", d.cik.nunique(), "errori", len(errori), errori[:10])


def aste():
    """Aste dei giorni di ribilanciamento: richieste in aste_richieste.json {giorno: [simboli]}."""
    Q = json.loads((D / "aste_richieste.json").read_text())
    (D / "aste").mkdir(exist_ok=True)

    def scegli(L):
        L = [x for x in (L or []) if x.get("p", 0) > 0]
        return max(L, key=lambda z: z.get("s", 0))["p"] if L else None

    for n, (g, S) in enumerate(sorted(Q.items())):
        f = D / "aste" / f"{g}.parquet"
        if f.exists():
            continue
        R = []
        for i in range(0, len(S), 300):
            tok = None
            while True:
                p = dict(symbols=",".join(S[i:i + 300]), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
                if tok:
                    p["page_token"] = tok
                j = alpaca("v2/stocks/auctions", p)
                for s, L in (j.get("auctions") or {}).items():
                    R += [(s, r["d"], scegli(r.get("o"))) for r in L]
                tok = j.get("next_page_token")
                if not tok:
                    break
        d = pd.DataFrame(R, columns=["sim", "g", "ap"])
        d["g"] = pd.to_datetime(d.g)
        d.to_parquet(f)
        if n % 20 == 0:
            print("aste", n, len(Q), flush=True)
    print("fatto aste")


if __name__ == "__main__":
    D.mkdir(parents=True, exist_ok=True)
    {"mensili": mensili, "mensili2": mensili2, "giornaliere": giornaliere, "conti": conti, "aste": aste}[sys.argv[1]]()
