"""Prova 185, controlli prima di ogni rendimento. Uso: python3 -m stock.ricerca.prova_185.controlli quota | date"""
import json, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
import requests
from stock.ricerca.prova_185 import segnale as S
from stock.ricerca.prova_159 import controllo_date as CD

RIS = S.QUI / "risultati"


def prepara():
    cal = S.calendario()
    div, fra = S.societarie()
    U, P = S.universo_per_mese(), S.prezzi_grezzi()
    cik_m = json.loads((S.DATI / "cik.json").read_text())
    return cal, div, fra, U, P, cik_m, S.pagamenti(div, cal, U, P, cik_m, fra)


def quota():
    cal, div, fra, U, P, cik_m, pag = prepara()
    pag.to_csv(S.DATI / "pagamenti.csv.gz", index=False)
    pag["noto"] = pag.azioni.notna()
    q = pag.groupby(pag.g.dt.year).noto.agg(["sum", "size", "mean"])
    q.to_csv(RIS / "controllo_quota.csv")
    print(q.round(3).to_string())
    o = S.ordinari(div)
    o = o[o.ex_date >= "2020-01-01"]
    senza = o.groupby(o.ex_date.dt.to_period("M")).payable_date.apply(lambda x: x.isna().mean())
    print("senza payable_date, gen-giu 2020:", senza.iloc[:6].round(2).tolist(), "; dopo:", round(float(senza.iloc[6:].mean()), 4))
    print("pagamenti per mese gen-giu 2020:", pag.groupby(pag.g.dt.to_period("M")).size().iloc[:6].tolist())
    print("resa oltre 10% tolti:", int((pag.resa > 0.10).sum()), "; senza prezzo per la resa:", int(pag.resa.isna().sum()))


def date():
    cal = S.calendario()
    pag = pd.read_csv(S.DATI / "pagamenti.csv.gz", parse_dates=["ex", "paga", "g"], keep_default_na=False, na_values=[""], dtype={"sim": str})
    doc = S.DATI / "documenti"
    doc.mkdir(exist_ok=True)
    CD.DOC = doc
    ultimo = [0.0]

    def prendi(url, params=None):                       # meno di 2 richieste al secondo
        for t in range(10):
            att = 0.55 - (time.time() - ultimo[0])
            if att > 0:
                time.sleep(att)
            ultimo[0] = time.time()
            try:
                r = requests.get(url, params=params, timeout=30, headers=CD.UA)
            except requests.RequestException:
                time.sleep(3); continue
            if r.status_code == 200:
                return r
            if r.status_code == 404:
                return None
            time.sleep(20 if r.status_code in (403, 429) else 2)
        raise RuntimeError("troppi tentativi " + url)

    CD.prendi = prendi
    f = S.DATI / "controllo_date.jsonl"
    fatti = [json.loads(l) for l in f.read_text().splitlines()] if f.exists() else []
    visti = {(x["simbolo"], x["P"]) for x in fatti}
    trovati = sum(x["esito"] != "non trovato" for x in fatti)
    ordine = np.random.default_rng(185).permutation(len(pag))
    t0 = time.time()
    for k in ordine:
        if trovati >= 50 or time.time() - t0 > 530:
            break
        r = pag.iloc[k]
        if (r.sim, str(r.paga.date())) in visti:
            continue
        x = CD.valuta(pd.Series({"simbolo": r.sim, "P": r.paga, "P_meno2": r.ex, "process_date": r.paga, "anno": r.g.year, "giro": 1}), cal)
        with f.open("a") as o:
            o.write(json.dumps(x) + "\n")
        fatti.append(x); visti.add((r.sim, str(r.paga.date())))
        trovati += x["esito"] != "non trovato"
    y = pd.DataFrame(fatti)
    y.drop(columns=["frase"]).to_csv(RIS / "controllo_date.csv", index=False)
    print("estratti", len(y), "trovati", trovati, y.esito.value_counts().to_dict())


if __name__ == "__main__":
    {"quota": quota, "date": date}[sys.argv[1]]()
