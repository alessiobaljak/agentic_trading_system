"""Stesso conto senza i titoli che il giorno dell'ordine erano sulla lista delle soglie (Nasdaq, NYSE, Arca, American). Solo informazione."""
import json, datetime
import pandas as pd
from stock.ricerca.prova_281.conto import *
from stock.ricerca.prova_281.prova import misura, ordini, RIS


def main():
    U, P = carica(); S = selezioni(U); M = aste(P); K = P["K"]
    d = pd.read_parquet(OUT / "soglie.parquet"); d = d[d.stato == "ok"]
    liste = {pd.Timestamp(g): {pulito(s) for s in x.sim} for g, x in d.groupby("g")}
    togli = {}; quanti = {}
    for g, sel, _ in S:
        i = K.get_loc(g); z = liste.get(g, set())
        for v in "ABC":
            t = [c for c in sel[v] if pulito(P["nome"][c]) in z]
            quanti[v] = quanti.get(v, 0) + len(t); togli.setdefault(v, set()).update((i, c) for c in t)
    ora = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    R, out = [], {}
    for v in "ABC":
        r = conto(P, ordini(P, S, v), M, togli=togli[v]); m = misura(r["serie"])
        out[v] = dict(**m, tolti=quanti[v], posti_medi=r["C"]["posti_medi"])
        R.append(dict(ora=ora, versione=v + " senza lista delle soglie", tipo="solo informazione", annuo=m["annuo"], totale=m["totale"], discesa=m["discesa"], sharpe=m["sharpe"], giorni=len(r["serie"]), esito=""))
        print(v, "annuo %.2f%% tot %.0f%% dd %.1f%% sh %.2f" % (100 * m["annuo"], 100 * m["totale"], 100 * m["discesa"], m["sharpe"]), "| posti tolti", quanti[v], "medi", round(r["C"]["posti_medi"], 2))
    json.dump(out, open(RIS / "senza_soglie.json", "w"), indent=1)
    pd.DataFrame(R).to_csv(QUI / "varianti.csv", mode="a", header=False, index=False)


from stock.ricerca.serie_complete import pulito

if __name__ == "__main__":
    main()
