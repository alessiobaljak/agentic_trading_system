"""Prova 319: per ogni società il primo deposito con una delle frasi; società (submissions) e testo. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_319.documenti"""
import json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_319.sec import get
from stock.ricerca.prova_319.filtro import valido, nomi_brevi, sigle
from stock.ricerca.prova_309.dati import prezzi

QUI = Path(__file__).resolve().parent
DATI = QUI.parent / "dati"; D = DATI / "p319"


def primi():
    """Società con il primo deposito dal 2016, con una serie nel legame e dentro l'universo in quei giorni (scelta larga)."""
    h = pd.read_csv(D / "ricerca.csv", parse_dates=["data"])
    primo = h.groupby("cik").data.min()
    x = h[h.data == h.cik.map(primo)].drop_duplicates(["cik", "id"])
    n = dict(tutte=len(primo), primo_prima_del_2016=int((primo < "2016-01-01").sum()))
    x = x[x.data >= "2016-01-01"]
    T, _ = prezzi(); K = T["c_a"].index
    ok = (T["c_r"] >= 5) & (T["dollari"].fillna(0).rolling(20, min_periods=20).median() >= 2e6)
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); buone = []
    for cik, g in x.groupby("cik"):
        t = K.searchsorted(g.data.iloc[0]); gg = K[max(t - 2, 0): t + 3]
        q = L[(L.cik == cik) & (L.da <= gg[-1]) & (L.a >= gg[0]) & L.col.isin(ok.columns)]
        if len(q) and ok.loc[gg, list(q.col)].to_numpy().any(): buone.append(cik)
    n["primo_dal_2016"] = int(x.cik.nunique()); n["in_universo"] = len(buone)
    return x[x.cik.isin(buone)], n


def societa(cik, giorno):
    r = get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json")
    if r is None or r.status_code != 200: return None
    j = r.json()
    tab = [j["filings"]["recent"]]
    g = str(giorno.date())
    for f in j["filings"].get("files", []):
        if f["filingFrom"] <= g <= f["filingTo"]:
            q = get("https://data.sec.gov/submissions/" + f["name"])
            if q is not None and q.status_code == 200: tab.append(q.json())
    ore = {}
    for t in tab:
        ore.update(zip(t["accessionNumber"], t["acceptanceDateTime"]))
    return dict(nome=j.get("name", ""), sic=str(j.get("sic", "")), borse=j.get("exchanges", []), simboli=j.get("tickers", []),
                prima=[x["name"] for x in j.get("formerNames", [])], ore=ore)


def main():
    x, n = primi()
    (QUI / "conteggi_ricerca.json").write_text(json.dumps(n)); print(n, "documenti", len(x), flush=True)
    f = D / "documenti.jsonl"; fatti = set()
    if f.exists(): fatti = {json.loads(r)["cik"] for r in f.open()}
    for i, (cik, g) in enumerate(x.groupby("cik")):
        if cik in fatti: continue
        giorno = g.data.iloc[0]
        s = societa(int(cik), giorno)
        if s is None: print("senza società", cik, flush=True); continue
        nomi = nomi_brevi(s["nome"], *s["prima"], str(g.nome.iloc[0]).split("(")[0])
        nomi += sigle(s["nome"], *s["prima"]) + [x for x in s["simboli"][:1] if len(x) >= 3]
        docs = []
        g = g.sort_values("id")
        for r in g.itertuples():
            acc, file = r.id.split(":", 1)
            d = dict(acc=acc, file=file, radice=r.radice, ora=s["ore"].get(acc, ""), stato="non testo", paragrafo="", frase="")
            if re.search(r"\.(htm|html|txt)$", file, re.I):
                q = get(f"https://www.sec.gov/Archives/edgar/data/{r.primo_cik}/{acc.replace('-', '')}/{file}")
                if q is None or q.status_code != 200: d["stato"] = "non scaricato"
                else:
                    par, stato, frase = valido(q.text[:30_000_000], nomi)
                    d.update(stato=stato, paragrafo=par or "", frase=frase)
            docs.append(d)
        with f.open("a") as h:
            h.write(json.dumps(dict(cik=int(cik), data=str(giorno.date()), nome=s["nome"], sic=s["sic"], borse=s["borse"], docs=docs)) + "\n")
        if i % 100 == 0: print(i, flush=True)
    print("FINE", flush=True)


if __name__ == "__main__":
    main()
