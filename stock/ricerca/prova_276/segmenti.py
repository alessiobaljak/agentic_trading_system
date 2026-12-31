"""Prova 276: segmenti dei 10-K, industrie di Fama e French, dizionario. Nessun prezzo qui.
Uso: python3 -m stock.ricerca.prova_276.segmenti nomi     ->  dati/p276/nomi.csv (nome del segmento spezzato in parole, quanti depositi)"""
import re, sys, zipfile
from pathlib import Path

import pandas as pd

D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p276")
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_276")
SCARTA = {"elimination", "eliminations", "intersegment", "corporate", "other", "others", "reconciling", "reconciliation"}
TOTALI = set("operating reportable segment segments total consolidated all unallocated continuing discontinued operations business company and of the".split())


def parole(nome):
    """«AerospaceAndDefenseSegment» -> aerospace and defense segment."""
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", str(nome))
    s = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", s)
    return " ".join(re.sub(r"[^a-z]+", " ", s.lower()).split())


def depositi():
    s = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("sub_*.parquet"))], ignore_index=True).drop_duplicates("adsh")
    s["cik"], s["sic"] = s.cik.astype(int), pd.to_numeric(s.sic, errors="coerce")
    s["filed"], s["period"] = pd.to_datetime(s.filed, format="%Y%m%d"), pd.to_datetime(s.period, format="%Y%m%d", errors="coerce")
    return s[s.filed <= "2024-12-31"].sort_values("filed").reset_index(drop=True)


def segmenti():
    """Una riga per deposito e segmento buono: adsh, segmento, parole, value."""
    r = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("ric_*.parquet"))], ignore_index=True)
    r = r[r.value > 0].groupby(["adsh", "segmento"], as_index=False).value.max()
    P = {x: parole(x) for x in r.segmento.unique()}
    r["parole"] = r.segmento.map(P)
    buoni = {x: bool(p) and not (set(p.split()) & SCARTA) and not set(p.split()) <= TOTALI for x, p in P.items()}
    return r[r.segmento.map(buoni)].reset_index(drop=True)


def industrie():
    """Tabella Siccodes48: (numero, sigla, nome, intervalli [(da, a, descrizione)])."""
    with zipfile.ZipFile(D / "Siccodes48.zip") as z:
        t = z.read(z.namelist()[0]).decode("latin-1")
    I = []
    for riga in t.splitlines():
        if m := re.match(r"^\s{0,2}(\d{1,2})\s+(\S+)\s+(.*)$", riga):
            I.append((int(m[1]), m[2], m[3].strip(), []))
        elif m := re.match(r"^\s+(\d{4})-(\d{4})\s*(.*)$", riga):
            I[-1][3].append((int(m[1]), int(m[2]), m[3].strip()))
    return I


def da_sic(sic):
    T = industrie()
    m = {s: next((n for n, _, _, v in T if any(a <= s <= b for a, b, _ in v)), 0) for s in pd.unique(sic.dropna().astype(int))}
    return sic.map(m).fillna(0).astype(int)


def assegna(nomi_in_parole):
    """dizionario.csv: parole -> sigla dell'industria. Frase o parola intera; due industrie o nessuna -> 0."""
    d = pd.read_csv(QUI / "dizionario.csv")
    num = {sigla: n for n, sigla, _, _ in industrie()} | {"-": 0}       # «-» = nome vago, non assegnato
    voci = [(f" {p} ", num[i]) for p, i in zip(d.parole, d.industria)]
    out = {}
    for n in set(nomi_in_parole):
        x = f" {n} "
        trovate = [(p, i) for p, i in voci if p in x]
        # una frase più lunga vince sulle parole che contiene («real estate» batte «estate»)
        trovate = [(p, i) for p, i in trovate if not any(p != q and p in q for q, _ in trovate)]
        ind = {i for _, i in trovate}
        out[n] = ind.pop() if len(ind) == 1 else 0
    return out


if __name__ == "__main__" and sys.argv[1] == "nomi":
    s = depositi(); r = segmenti()
    r = r[r.adsh.isin(s.adsh)].merge(s[["adsh", "cik"]], on="adsh")
    n = r.groupby("parole").cik.nunique().sort_values(ascending=False).rename("societa")
    n.to_csv(D / "nomi.csv")
    print("depositi", len(s), "con segmenti", r.adsh.nunique(), "nomi diversi", len(n), "nomi con almeno 3 societa", int((n >= 3).sum()), "industrie", len(industrie()))
