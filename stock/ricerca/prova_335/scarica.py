"""Prova 335, passo 2: aste di chiusura dei giorni di entrata e uscita e ultimo prezzo prima delle 15:45 del giorno R (gamba dopo). Al massimo 37 richieste al minuto, riprende da dove era.
Uso: python3 -m stock.ricerca.prova_335.scarica aste|minuti  (un processo solo alla volta: il limite è per l'insieme)"""
import re, sys, time
import pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.scarica_aste import scegli
from stock.ricerca.prova_335.prepara import D, CORTI, NY

PASSO, ULT, CONTO, RIFIUTATI = 1.62, [0.0], [0], set()


def lento(percorso, par):
    """Richiesta lenta; toglie i simboli che Alpaca non accetta."""
    S = par["symbols"].split(",")
    while True:
        time.sleep(max(0.0, ULT[0] + PASSO - time.time())); ULT[0] = time.time(); CONTO[0] += 1
        try:
            return chiedi(percorso, {**par, "symbols": ",".join(S)})
        except RuntimeError as e:
            m = re.search(r"invalid symbol: ([^\"\\]+)", str(e))
            if not m or m.group(1).strip() not in S: raise
            RIFIUTATI.add(m.group(1).strip()); S.remove(m.group(1).strip())


def pagine(percorso, S, par, chiave):
    R = []
    for i in range(0, len(S), 500):
        tok = None
        while True:
            j = lento(percorso, {**par, "symbols": ",".join(S[i:i + 500]), "limit": 10000, "feed": "sip", **({"page_token": tok} if tok else {})})
            for s, L in (j.get(chiave) or {}).items(): R += [(s, x) for x in L]
            tok = j.get("next_page_token")
            if not tok: break
    return R


def main(cosa):
    K = pd.read_pickle(D / "tavole.pkl")["K"]; c = pd.read_parquet(D / "casi.parquet"); n = len(K)
    if cosa == "aste":
        x = pd.concat([c[["ie", "simbolo"]].rename(columns={"ie": "i"}), c[["iu", "simbolo"]].rename(columns={"iu": "i"})])
    else:
        x = c[c.gamba == "dopo"][["ie", "simbolo"]].rename(columns={"ie": "i"})
    per = {i: set(v.simbolo) for i, v in x[x.i < n].groupby("i")}
    giorni = range(n) if cosa == "aste" else sorted(per)
    cart = D / cosa; cart.mkdir(exist_ok=True); t0 = time.time()
    for k, i in enumerate(giorni):
        g = str(K[i].date()); dest = cart / f"{g}.parquet"
        if dest.exists(): continue
        S = sorted(per.get(i, set()) | ({"SPY"} if cosa == "aste" else set()))
        if cosa == "aste":
            L = pagine("v2/stocks/auctions", S, dict(start=g, end=g + "T23:59:00Z"), "auctions")
            d = pd.DataFrame([(s, scegli([y for y in (r.get("c") or []) if y["t"][:10] == r["d"]])[0]) for s, r in L if r["d"] == g], columns=["sim", "ch"])
        else:
            h = 12 if g in CORTI else 15
            ini, fin = (pd.Timestamp(f"{g} {h}:{m}", tz=NY).tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ") for m in (30, 44))
            L = pagine("v2/stocks/bars", S, dict(timeframe="1Min", start=ini, end=fin, adjustment="raw"), "bars")
            d = pd.DataFrame([(s, r["t"], r["c"]) for s, r in L], columns=["sim", "t", "p"]).sort_values("t").drop_duplicates("sim", keep="last")[["sim", "p"]]
        d.to_parquet(D / "tmp" / "parziale.parquet"); (D / "tmp" / "parziale.parquet").rename(dest)
        if k % 100 == 0: print(cosa, k, "di", len(giorni), "richieste", CONTO[0], "secondi", round(time.time() - t0), flush=True)
    print("FATTO", cosa, "richieste", CONTO[0], "simboli rifiutati", sorted(RIFIUTATI), flush=True)


if __name__ == "__main__":
    for cosa in sys.argv[1:]:
        main(cosa)
