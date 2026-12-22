"""Prova 138: completa i dati. (1) Simboli tolti per errore dal filtro sui nomi (corretto prima di ogni rendimento, vedi AMBIGUITA.md) e
simboli di 1-4 lettere che non stanno in nessun elenco (trappola 47: l'elenco di Alpaca è incompleto), cercati con barre mensili 2016-2024.
Si aggiungono solo le serie con un pezzo che comincia dopo il 1/7/2016 e, per quelle fuori elenco, almeno un mese da 50 milioni di $.
Lancio dalla radice dopo scarica.py: PYTHONDONTWRITEBYTECODE=1 python3 -u -m stock.ricerca.prova_138.completa
"""
import itertools
import string
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca.prova_138 import scarica as S

SOGLIA_MESE = 5e7


def mensili(lotto):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(lotto), "timeframe": "1Month", "start": S.INIZIO, "end": S.FINE, "limit": 10000,
               "adjustment": "raw", "feed": "sip"}
        if pagina:
            par["page_token"] = pagina
        j = S.get("https://data.alpaca.markets/v2/stocks/bars", par)
        if j is None:
            if len(lotto) == 1:
                return []
            m = len(lotto) // 2
            return mensili(lotto[:m]) + mensili(lotto[m:])
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["c"], b["v"]) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


def main():
    D = S.DATI
    vecchio = pd.read_csv(D / "elenco.csv", keep_default_na=False)
    nuovo = S.elenco()
    chiesti = set(vecchio[vecchio["non_societa"] == 0]["simbolo"])
    riammessi = sorted(set(nuovo[nuovo["non_societa"] == 0]["simbolo"]) - chiesti)
    noti = set(vecchio["simbolo"])
    tutti = ["".join(p) for n in range(1, 5) for p in itertools.product(string.ascii_uppercase, repeat=n)]
    tutti = [s for s in tutti if s not in noti]
    f = D / "forza_bruta.csv.gz"
    if not f.exists():
        lotti = [tutti[i:i + 200] for i in range(0, len(tutti), 200)]
        righe = []
        with ThreadPoolExecutor(3) as ex:
            for n, r in enumerate(ex.map(mensili, lotti), 1):
                righe += r
                if n % 200 == 0:
                    print("forza bruta", n, "/", len(lotti), flush=True)
        pd.DataFrame(righe, columns=["simbolo", "data", "chiusura", "volume"]).to_csv(f, index=False)
    m = pd.read_csv(f, keep_default_na=False, dtype={"simbolo": str})
    m["dol"] = m["chiusura"] * m["volume"]
    g = m.groupby("simbolo")["dol"].max()
    nascosti = sorted(s for s in g[g >= SOGLIA_MESE].index if not s.endswith(("ZZT", "TEST")))
    print("riammessi dal nome", len(riammessi), "con barre fuori elenco", m["simbolo"].nunique(), "scelti", len(nascosti), flush=True)
    cal = S.calendario()
    raw = pd.read_csv(D / "raw.csv.gz", keep_default_na=False, dtype={"simbolo": str}, parse_dates=["data"])
    da = [s for s in riammessi + nascosti if s not in set(raw["simbolo"])]
    nuove = []
    for i in range(0, len(da), 50):
        x = S.in_quadro(S.barre(da[i:i + 50], "raw")).sort_values(["simbolo", "data"])
        nuove += [gg for _, gg in x.groupby("simbolo") if S.pezzi_nuovi(gg, cal)]
    agg = pd.concat(nuove) if nuove else pd.DataFrame(columns=raw.columns)
    s2 = sorted(set(agg["simbolo"]))
    if s2:
        vecchie = pd.read_csv(D / "all.csv.gz", keep_default_na=False, dtype={"simbolo": str}, parse_dates=["data"])
        alls = [S.in_quadro(S.barre(s2[i:i + 50], "all")) for i in range(0, len(s2), 50)]
        pd.concat([vecchie] + alls).drop_duplicates(["simbolo", "data"]).to_csv(D / "all.csv.gz", index=False)
        pd.concat([raw, agg]).to_csv(D / "raw.csv.gz", index=False)
    extra = pd.DataFrame({"simbolo": [s for s in s2 if s not in set(nuovo["simbolo"])], "nome": "", "non_societa": 0, "facile_oggi": 0})
    pd.concat([nuovo, extra]).to_csv(D / "elenco.csv", index=False)
    pd.Series(s2, name="simbolo").to_csv(D / "aggiunti.csv", index=False)
    print("aggiunte serie", len(s2), "righe", len(agg), flush=True)
    print("FINITO")


if __name__ == "__main__":
    main()
