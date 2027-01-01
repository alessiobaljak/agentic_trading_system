"""Prova 328: aste di chiusura (Alpaca) e minimi giornalieri per la regola 201. Al massimo 30 richieste al minuto.
Uso: python3 -m stock.ricerca.prova_328.scarica"""
import time
import pandas as pd, requests
from stock.ricerca.prova_328.comune import D, FINE, sedute

BASE = "https://data.alpaca.markets/"
ultima_richiesta = [0.0]


def chiedi(percorso, par):
    for k in range(20):
        attesa = 2.1 - (time.time() - ultima_richiesta[0])
        if attesa > 0:
            time.sleep(attesa)
        ultima_richiesta[0] = time.time()
        r = requests.get(BASE + percorso, params=par, timeout=60)
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10)
            continue
        raise RuntimeError(f"{r.status_code} {r.text[:200]}")
    raise RuntimeError("troppi tentativi")


def chiusura(righe):
    L = [x for x in righe if x.get("p", 0) > 0]
    L = [x for x in L if x.get("c") in ("6", "M")] or L
    return max(L, key=lambda z: z.get("s", 0))["p"] if L else None


def aste(simboli, giorno, asof=None):
    assert giorno <= FINE
    g = str(giorno.date())
    p = dict(symbols=",".join(simboli), start=g, end=g + "T23:59:00Z", limit=10000, feed="sip")
    if asof:
        p["asof"] = asof
    out, tok = {}, None
    while True:
        if tok:
            p["page_token"] = tok
        j = chiedi("v2/stocks/auctions", p)
        for s, L in (j.get("auctions") or {}).items():
            for r in L:
                if r["d"] == g:
                    x = chiusura([z for z in (r.get("c") or []) if z["t"][:10] == g])
                    if x:
                        out[s] = x
        tok = j.get("next_page_token")
        if not tok:
            return out


def main():
    K = sedute()
    u = pd.read_parquet(D / "universo.parquet")
    s = pd.read_parquet(D / "scelte.parquet")
    servono = pd.concat([u[u.cosa == "V1"], s[s.cosa != "V1"]])
    richieste = {}                                    # giorno -> {simbolo}
    for x in servono.itertuples():
        for i in (x.e, x.u):
            richieste.setdefault(K[i], set()).add(x.simbolo)
    f = D / "aste.csv"
    fatte = pd.read_csv(f, keep_default_na=False) if f.exists() else pd.DataFrame(columns=["giorno", "simbolo"])
    gia = set(fatte.giorno)
    for n, (g, sim) in enumerate(sorted(richieste.items())):
        if str(g.date()) in gia:
            continue
        sim = sorted(x for x in sim if x.replace(".", "").isalnum())
        R = {}
        for k in range(0, len(sim), 100):
            R.update(aste(sim[k:k + 100], g))
        mancano = [x for x in sim if x not in R]
        for k in range(0, len(mancano), 100):          # secondo giro col nome di quel giorno
            R.update(aste(mancano[k:k + 100], g, asof=str(g.date())))
        pd.DataFrame(dict(giorno=str(g.date()), simbolo=sim, asta=[R.get(x) for x in sim])).to_csv(f, mode="a", header=not f.exists(), index=False)
        print(n + 1, len(richieste), g.date(), len(sim), "senza", len(sim) - len(R), flush=True)
    # minimi per la regola 201 (V2): barre grezze dei giorni intorno alla vendita
    righe = []
    for a, g in s[s.cosa == "V2"].groupby("anno"):
        e = int(g.e.iloc[0])
        p = dict(symbols=",".join(sorted(g.simbolo)), timeframe="1Day", start=str(K[e - 3].date()), end=str(K[e].date()) + "T23:59:00Z",
                 limit=10000, adjustment="raw", feed="sip")
        j = chiedi("v2/stocks/bars", p)
        assert not j.get("next_page_token")
        for sim, L in (j.get("bars") or {}).items():
            righe += [(a, sim, b["t"][:10], b["l"], b["c"]) for b in L]
    pd.DataFrame(righe, columns=["anno", "simbolo", "giorno", "minimo", "chiusura"]).to_csv(D / "minimi.csv", index=False)
    print("fatto")


if __name__ == "__main__":
    main()
