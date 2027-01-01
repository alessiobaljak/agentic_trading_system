"""Prova 318: scarico da Alpaca (al massimo 20 richieste al minuto), solo fino al 31/12/2024. Nessun rendimento.
  minimi   barre giornaliere grezze (minimo, chiusura) delle serie delle societa' con un primo deposito -> minimi.parquet (regola del calo del 10%)
  aste     aste di chiusura dei giorni di entrata e uscita (dopo eventi.py) -> aste.parquet
Uso: python3 -m stock.ricerca.prova_318.prezzi <passo>"""
import sys, time
from pathlib import Path
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi

RIC = Path(__file__).resolve().parent.parent
D = RIC / "dati" / "p318"
_u = [0.0]


def pagine(percorso, par):
    tok = None
    while True:
        time.sleep(max(0.0, _u[0] + 3.1 - time.time())); _u[0] = time.time()
        j = chiedi(percorso, {**par, "page_token": tok} if tok else par)
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def minimi():
    g = pd.read_parquet(D / "primi.parquet"); L = pd.read_parquet(RIC / "dati" / "legame_tutte.parquet")
    S = sorted(set(L[L.cik.isin(set(g[g.ha_prezzi].cik))].simbolo))
    R = []
    for k in range(0, len(S), 100):
        blocco = [s for s in S[k:k + 100] if s.replace(".", "").isalnum()]
        for j in pagine("v2/stocks/bars", dict(symbols=",".join(blocco), timeframe="1Day", start="2016-01-01", end="2024-12-31T23:59:00Z", limit=10000, adjustment="raw", feed="sip")):
            for s, x in (j.get("bars") or {}).items():
                R += [(s, b["t"][:10], b["l"], b["c"]) for b in x]
        print(k, len(R), flush=True)
    d = pd.DataFrame(R, columns=["simbolo", "data", "l", "c"]); d["data"] = pd.to_datetime(d.data)
    assert d.data.max() <= pd.Timestamp("2024-12-31")
    d.to_parquet(D / "minimi.parquet", index=False); print("minimi", len(d), d.simbolo.nunique(), "di", len(S))


def aste():
    q = pd.read_csv(D / "aste_richieste.csv", parse_dates=["data"])
    R = []
    for tr, x in q.groupby(q.data.dt.to_period("Q")):
        S = sorted(set(x.simbolo)); giorni = set(zip(x.simbolo, x.data.dt.strftime("%Y-%m-%d")))
        for k in range(0, len(S), 100):
            blocco = [s for s in S[k:k + 100] if s.replace(".", "").isalnum()]
            fine = min(tr.end_time.normalize(), pd.Timestamp("2024-12-31"))
            for j in pagine("v2/stocks/auctions", dict(symbols=",".join(blocco), start=str(tr.start_time.date()), end=str(fine.date()) + "T23:59:00Z", limit=10000, feed="sip")):
                for s, L in (j.get("auctions") or {}).items():
                    for r in L:
                        if (s, r["d"]) not in giorni:
                            continue
                        c = [z for z in (r.get("c") or []) if z["t"][:10] == r["d"] and z.get("p", 0) > 0]
                        if c:
                            R.append((s, r["d"], max(c, key=lambda z: z.get("s", 0))["p"]))
        print(tr, len(R), flush=True)
    d = pd.DataFrame(R, columns=["simbolo", "data", "asta"]).drop_duplicates(["simbolo", "data"], keep="last"); d["data"] = pd.to_datetime(d.data)
    d.to_parquet(D / "aste.parquet", index=False); print("aste", len(d), "chieste", len(q))


if __name__ == "__main__":
    {"minimi": minimi, "aste": aste}[sys.argv[1]]()
