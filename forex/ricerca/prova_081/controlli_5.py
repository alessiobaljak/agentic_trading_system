"""Prova 081: le versioni vicine alle ricette congelate, nel conto vero, una manopola alla volta."""
import pandas as pd
from forex.ricerca.prova_081 import ricette as rc
from forex.ricerca.prova_081.conto import riassunto
R = []
def una(nome, n, **k): s, d, G = rc.ricetta(n, **k); r = riassunto(s); R.append({"ricetta": n, "versione": nome, "annuo": r["annuo"] * 100, "sharpe": r["sharpe"], "t": r["t"], "discesa": r["discesa"] * 100, "mesi": r["mesi"], **{str(a): r[str(a)] * 100 for a in range(2016, 2021)}})
M = {"base": {}, "prima 1 giorno": dict(prima=1), "prima 3 giorni": dict(prima=3), "dopo 3 giorni": dict(dopo=3), "dopo 4 giorni": dict(dopo=4), "dopo 6 giorni": dict(dopo=6), "dopo 7 giorni": dict(dopo=7), "scala 0,5%": dict(scala=.005), "scala 2%": dict(scala=.02), "calendario semplice": dict(londra=False),
     "cinque valute europee": dict(valute=rc.EUROPA + ["SEK", "NOK"]), "nove valute": dict(valute=rc.NOVE), "euro e sterlina": dict(valute=["EUR", "GBP"]), "solo prima": dict(dopo=0), "metà dollaro dopo": dict(peso_dollaro=.5)}
for n, k in M.items(): una(n, 2, mese=k)
for n, k in {"base": {}, "solo famiglie": dict(impara=0.0), "solo modello": dict(pesi=(0, 0, 0)), "senza fondi": dict(pesi=(0, 1, 1)), "senza ritorno": dict(pesi=(1, 0, 1)), "senza fiducia": dict(pesi=(1, 1, 0)), "liscio 4": dict(lisciato=4), "liscio 15": dict(lisciato=15), "fiducia 42": dict(vita=42), "fiducia 126": dict(vita=126), "modello memoria 2 anni": dict(meta=2.0), "modello freno 3": dict(freno=3.0)}.items(): una(n, 3, famiglie=k)
for n, k in {"base": {}, "leva mese 3": dict(leva_mese=3), "rischio 5%": dict(rischio=.05), "rischio 12%": dict(rischio=.12)}.items(): una(n, 1, **k)
print(pd.DataFrame(R).set_index(["ricetta", "versione"]).round(2).to_string())
