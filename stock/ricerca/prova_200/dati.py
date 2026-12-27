"""Prove 200 e 201: elenco dei candidati e scarico (Alpaca in sola lettura, Yahoo per le cedole). Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_200.dati elenco | barre | aste | cedole"""
import re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import pandas as pd, requests
from stock.ricerca.scarica_opzioni import chiedi

QUI = Path(__file__).parent; R = QUI.parent; D = R / "dati" / "p200"
INIZIO, FINE = "2016-01-01", "2024-12-31"
DENTRO = r"preferred|preference|notes? due|senior notes|subordinated notes|debentures|perpetual"
FUORI = r"\bfunds?\b|\bETF\b|\bETN\b|exchange.traded|convertible|mandatory|ordinary shares|american depositary|gabelli"
TIPO = re.compile(r"\b(\d+(\.\d+)?\s*(%|percent)|depositary|series|ser\b|fixed|floating|cumulative|non.cumulative|redeemable|perpetual|preferred|preference|senior|junior|subordinated|notes?|debentures?|due|\$)", re.I)
FORME = {"inc", "corp", "corporation", "company", "co", "holdings", "holding", "ltd", "limited", "the", "llc", "lp", "plc", "incorporated", "group", "trust", "n", "a", "sa", "nv", "de", "new"}
CODA = re.compile(r"\b(class [a-z]\b|common|ordinary|shares? of beneficial|capital stock).*$", re.I)


def leggi_elenco():
    return pd.read_csv(R / "dati" / "titoli_alpaca.csv", keep_default_na=False)     # «NA» è un simbolo, non un vuoto


def candidati():
    d = leggi_elenco(); n = d.nome
    return d[n.str.contains(DENTRO, case=False, regex=True) & ~n.str.contains(FUORI, case=False, regex=True)].drop_duplicates("simbolo")


def parole(s):
    return tuple(w for w in re.findall(r"[a-z0-9]+", s.lower().replace("&", " and ").replace("'", "")) if w not in FORME)


def legami():
    d = leggi_elenco(); C = candidati(); altri = d[~d.simbolo.isin(C.simbolo) & ~d.simbolo.str.contains(r"\.PR|\.WS|\.U$", regex=True)]
    nomi = {}
    for r in altri.itertuples():
        nome = str(r.nome); k = parole(CODA.sub("", nome))
        if k: nomi.setdefault(k, []).append((0 if re.search("common", nome, re.I) else 1, len(r.simbolo), r.simbolo))
    sim = set(altri.simbolo); out = []
    for r in C.itertuples():
        if ".PR" in r.simbolo:
            x = r.simbolo.split(".PR")[0]; out.append((r.simbolo, x if x in sim else "", "radice", r.nome)); continue
        m = TIPO.search(str(r.nome)); k = parole(str(r.nome)[:m.start()] if m else str(r.nome))
        out.append((r.simbolo, sorted(nomi[k])[0][2] if k in nomi else "", "nome", r.nome))
    return pd.DataFrame(out, columns=["sim", "ordinaria", "modo", "nome"])


def elenco():
    D.mkdir(parents=True, exist_ok=True); C = candidati(); L = legami(); L.to_csv(QUI.parent / "prova_201" / "legami.csv", index=False)
    print("candidati", len(C), C.stato.value_counts().to_dict(), "| con ordinaria", int((L.ordinaria != "").sum()), L[L.ordinaria != ""].modo.value_counts().to_dict())


def a_blocchi(S, f, per):
    A = [S[k:k + per] for k in range(0, len(S), per)]; t0 = time.time()
    with ThreadPoolExecutor(4) as ex:
        for n, _ in enumerate(ex.map(f, enumerate(A))):
            if n % 10 == 0: print(n + 1, len(A), round(time.time() - t0), flush=True)


def pagine(percorso, par, chiave):
    tok = None
    while True:
        p = dict(par)
        if tok: p["page_token"] = tok
        j = chiedi(percorso, p); yield j.get(chiave) or {}
        tok = j.get("next_page_token")
        if not tok: return


def scarica_barre(S, adj, cart):
    c = D / cart; c.mkdir(parents=True, exist_ok=True)

    def uno(a):
        n, sim = a; f = c / f"{n:03d}.parquet"
        if f.exists(): return
        buoni, righe = list(sim), []
        while True:
            try:
                righe = []
                for x in pagine("v2/stocks/bars", dict(symbols=",".join(buoni), timeframe="1Day", start=INIZIO, end=FINE, limit=10000, adjustment=adj, feed="sip"), "bars"):
                    righe += [(s, b["t"][:10], b["c"], b["v"]) for s, L in x.items() for b in L]
                break
            except RuntimeError as e:                                          # simbolo che l'interfaccia rifiuta
                m = re.search(r"invalid symbol: ([^\"}]+)", str(e))
                if not m or m.group(1).strip() not in buoni: raise
                buoni.remove(m.group(1).strip()); print("rifiutato", m.group(1), flush=True)
        d = pd.DataFrame(righe, columns=["sim", "g", "c", "v"]); d["g"] = pd.to_datetime(d.g); d.to_parquet(f)
    a_blocchi(S, uno, 25)


def barre():
    C = sorted(candidati().simbolo); O = sorted(set(legami().ordinaria) - {""})
    scarica_barre(C, "raw", "barre"); scarica_barre(O, "all", "ord"); scarica_barre(["PFF", "SPY"], "all", "rif")


def aste():
    c = D / "aste"; c.mkdir(parents=True, exist_ok=True)

    def uno(a):
        n, sim = a; f = c / f"{n:03d}.parquet"
        if f.exists(): return
        righe = []
        for x in pagine("v2/stocks/auctions", dict(symbols=",".join(sim), start=INIZIO, end=FINE + "T23:59:00Z", limit=10000, feed="sip"), "auctions"):
            for s, L in x.items():
                for r in L:
                    y = [z for z in (r.get("c") or []) if z.get("c") == "6" and z.get("p", 0) > 0 and z["t"][:10] == r["d"]]
                    if y: z = max(y, key=lambda q: q.get("s", 0)); righe.append((s, r["d"], z["p"], z.get("s", 0)))
        d = pd.DataFrame(righe, columns=["sim", "g", "p", "q"]); d["g"] = pd.to_datetime(d.g); d.to_parquet(f)
    a_blocchi(sorted(pd.concat([pd.read_parquet(f) for f in (D / "barre").glob("*.parquet")]).sim.unique()), uno, 25)


def yahoo(s):
    y = s.replace(".PR", "-P").replace(".", "-")
    for k in range(5):
        try:
            r = requests.get("https://query1.finance.yahoo.com/v8/finance/chart/" + y, params=dict(period1=1451606400, period2=1735689599, interval="1d", events="div"), headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
        except requests.RequestException: time.sleep(2 + 3 * k); continue
        if r.status_code == 404: return "assente", []
        if r.status_code != 200: time.sleep(5 + 10 * k); continue
        x = r.json()["chart"]["result"][0]
        return "presente", [(s, pd.Timestamp(v["date"], unit="s", tz="UTC").tz_convert("America/New_York").strftime("%Y-%m-%d"), v["amount"]) for v in (x.get("events") or {}).get("dividends", {}).values()]
    return f"errore {r.status_code}", []


def cedole():
    S = sorted(pd.concat([pd.read_parquet(f) for f in (D / "barre").glob("*.parquet")]).sim.unique()); A, Y, stato = [], [], []
    for k in range(0, len(S), 50):
        for x in pagine("v1/corporate-actions", dict(symbols=",".join(S[k:k + 50]), types="cash_dividend", start=INIZIO, end=FINE, limit=1000), "corporate_actions"):
            A += [(v["symbol"], v["ex_date"], v["rate"]) for v in x.get("cash_dividends", [])]
    pd.DataFrame(A, columns=["sim", "g", "importo"]).to_parquet(D / "cedole_alpaca.parquet"); print("alpaca", len(A), flush=True)
    with ThreadPoolExecutor(3) as ex:
        for n, (s, (st, L)) in enumerate(zip(S, ex.map(yahoo, S))):
            Y += L; stato.append((s, st))
            if n % 100 == 0: print(n, len(Y), flush=True)
    pd.DataFrame(Y, columns=["sim", "g", "importo"]).to_parquet(D / "cedole_yahoo.parquet"); s = pd.DataFrame(stato, columns=["sim", "stato"]); s.to_csv(D / "yahoo_stato.csv", index=False); print("yahoo", len(Y), s.stato.value_counts().to_dict())


if __name__ == "__main__":
    {"elenco": elenco, "barre": barre, "aste": aste, "cedole": cedole}[sys.argv[1]]()
