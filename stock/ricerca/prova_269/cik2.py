"""Prova 269: numero SEC per nome, poi la scheda di ogni società (codice SIC di oggi, tipo di bilancio depositato). Nessun rendimento.
La scheda usa solo nome, sic e tipi di modulo con la loro data fino al 31/12/2024; i moduli dopo si buttano alla lettura."""
import json
import re

import pandas as pd

from stock.ricerca.prova_269.cik import leggi_sec
from stock.ricerca.prova_269.nomi_a_mano import NOMI
from stock.ricerca.prova_269.universo import P


def chiave(n):
    n = re.sub(r"/[A-Z ]{2,5}/?$", "", n.upper().replace("&", "AND"))
    n = re.sub(r"[^A-Z0-9]", "", n)
    return re.sub(r"(INCORPORATED|CORPORATION|COMPANY|CORP|INC|LTD|PLC|NV|CO|SA|AG)$", "", n)


def per_nome():
    f = P / "cik_nomi.json"
    if f.exists():
        return json.loads(f.read_text())
    testo = leggi_sec("https://www.sec.gov/Archives/edgar/cik-lookup-data.txt").decode("latin-1")
    cerca = {chiave(v): s for s, v in NOMI.items()}
    trovati = {}
    for riga in testo.splitlines():
        p = riga.rsplit(":", 2)
        if len(p) == 3 and p[1].isdigit() and chiave(p[0]) in cerca:
            trovati.setdefault(cerca[chiave(p[0])], []).append(int(p[1]))
    f.write_text(json.dumps(trovati))
    return trovati


def scheda(cik):
    f = P / "schede.jsonl"
    j = json.loads(leggi_sec(f"https://data.sec.gov/submissions/CIK{cik:010d}.json"))
    r = j.get("filings", {}).get("recent", {})
    conta = {}
    for forma, data in zip(r.get("form", []), r.get("filingDate", [])):
        if data <= "2024-12-31" and forma in ("10-K", "10-K405", "10-KT", "20-F", "40-F", "10-Q"):
            conta[forma] = conta.get(forma, 0) + 1
    x = {"cik": cik, "nome": j.get("name", ""), "sic": str(j.get("sic") or ""), "moduli": conta, "stato": j.get("stateOfIncorporation", "")}
    with f.open("a") as o:
        o.write(json.dumps(x) + "\n")
    return x


def schede():
    f = P / "schede.jsonl"
    return {x["cik"]: x for x in map(json.loads, f.read_text().splitlines())} if f.exists() else {}


def main():
    t = per_nome()
    S = schede()
    scelto = {}
    for s, lista in t.items():
        # fra più società con lo stesso nome: quella che ha depositato più bilanci
        v = []
        for k in sorted(set(lista))[:6]:
            x = S.get(k) or scheda(k)
            S[k] = x
            v.append((sum(x["moduli"].values()), k))
        scelto[s] = max(v)[1]
    (P / "cik_a_mano.json").write_text(json.dumps(scelto))
    c = pd.read_parquet(P / "candidati_cik.parquet")
    for s, k in scelto.items():
        c.loc[(c.sim == s) & c.cik.isna(), "cik"] = k
    c.to_parquet(P / "candidati_cik.parquet")
    tutti = sorted(int(k) for k in c[c.posto <= 700].cik.dropna().unique())
    fare = [k for k in tutti if k not in S]
    print("nomi trovati", len(scelto), "su", len(NOMI), "mancano:", " ".join(sorted(set(NOMI) - set(scelto))))
    print("schede da fare", len(fare), flush=True)
    errori = []
    for i, k in enumerate(fare):
        try:
            scheda(k)
        except Exception as e:
            errori.append((k, type(e).__name__))
    print("errori", len(errori), errori[:5])


if __name__ == "__main__":
    main()
