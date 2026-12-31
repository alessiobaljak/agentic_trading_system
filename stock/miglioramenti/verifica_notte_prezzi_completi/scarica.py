"""Scarico della verifica (REGOLE.md, punto 4): sola lettura dei dati di mercato di Alpaca, al massimo 24 richieste al minuto, niente dopo il 31/12/2024.
Si può rilanciare: ogni richiesta ha il suo file in dati/p176d_v6 e quelle già fatte si saltano. Uso: python3 -m stock.miglioramenti.verifica_notte_prezzi_completi.scarica"""
import time
import pandas as pd
from stock.miglioramenti.verifica_notte_prezzi_completi import conta as C
from stock.ricerca.prova_272.completa import chiedi          # aspetta 2,5 secondi fra una richiesta e l'altra
from stock.ricerca.prova_162.scarica import CORTE
from stock.ricerca.scarica_aste import scegli

OUT = C.D / "p176d_v6"
NY = "America/New_York"


def pagine(percorso, par):
    tok = None
    while True:
        j = chiedi(percorso, {**par, "limit": 10000, "feed": "sip", **({"page_token": tok} if tok else {})})
        yield j
        tok = j.get("next_page_token")
        if not tok:
            return


def salva(righe, colonne, f):
    t = f.with_suffix(".tmp")
    pd.DataFrame(righe, columns=colonne).to_parquet(t, index=False)
    t.rename(f)


def main():
    OUT.mkdir(exist_ok=True)
    e = C.nuove()
    S = sorted(e.sim.unique())
    f = OUT / "giorni_all.parquet"
    if not f.exists():
        R = []
        for j in pagine("bars", dict(symbols=",".join(S), timeframe="1Day", start="2016-01-01", end="2024-12-31", adjustment="all")):
            R += [(s, b["t"][:10], b["o"], b["c"], b["v"]) for s, L in (j.get("bars") or {}).items() for b in L]
        salva([r for r in R if r[1] <= "2024-12-31"], ["sim", "g", "o", "c", "v"], f)
    f = OUT / "aste.parquet"
    if not f.exists():
        R = []
        for j in pagine("auctions", dict(symbols=",".join(S), start="2016-01-01", end="2024-12-31T23:59:00Z")):
            for s, L in (j.get("auctions") or {}).items():
                R += [(s, r["d"], scegli(r.get("o"))[0], scegli([x for x in (r.get("c") or []) if x["t"][:10] == r["d"]])[0]) for r in L if r["d"] <= "2024-12-31"]
        d = pd.DataFrame(R, columns=["sim", "g", "ap", "ch"])
        d["g"] = pd.to_datetime(d.g)
        salva(d, list(d.columns), f)
    g = pd.read_csv(C.QUI / "giorni_idonei.csv", parse_dates=["data"])
    m = g[g.come == "manca"]
    giorni = {d: sorted(x.sim) for d, x in m.groupby("data")}
    assert max(giorni) <= C.FINE
    L = [(k, a, b, d) for k, a, b in (("p1", "15:40", "15:44"), ("q", "15:13", "15:29")) for d in sorted(giorni)]
    t0, fatte = time.time(), 0
    for i, (k, h1, h2, d) in enumerate(L):
        f = OUT / f"{k}_{d:%Y-%m-%d}.parquet"
        if not f.exists():
            d3 = pd.Timedelta(hours=3 if str(d.date()) in CORTE else 0)          # mezze sedute, come completo_sviluppo.py
            z = lambda h: (pd.Timestamp(f"{d:%Y-%m-%d} {h}", tz=NY) - d3).isoformat()
            R = []
            for j in pagine("bars", dict(symbols=",".join(giorni[d]), timeframe="1Min", start=z(h1), end=z(h2), adjustment="raw")):
                R += [(s, pd.Timestamp(y["t"]).minute, y["vw"], y["v"]) for s, x in (j.get("bars") or {}).items() for y in x]
            salva(R, ["sim", "min", "vw", "v"], f)
            fatte += 1
        if i % 100 == 0 or i == len(L) - 1:
            (OUT / "avanzamento.txt").write_text(f"{i + 1} di {len(L)} finestre | richieste in questo giro {fatte} | secondi {time.time() - t0:.0f}\n")
    print("scarico finito", len(L), "finestre")


if __name__ == "__main__":
    main()
