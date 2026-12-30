"""Prova 227: membri dell'S&P 500 giorno per giorno, dalle due pagine di Wikipedia (lista di oggi + tabella dei cambi). Solo nomi e date, nessun prezzo.
    python3 -m stock.ricerca.prova_227.membri"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import requests

from stock.ricerca.prova_067 import tabella

D = Path(__file__).resolve().parents[1] / "dati" / "p227"
AGENTE = {"User-Agent": "ricerca-azioni/1.0"}
PAGINE = {"cambi": "Historical_components_of_the_S%26P_500", "oggi": "List_of_S%26P_500_companies"}


def pagina(nome: str) -> str:
    f = D / f"wiki_{nome}.txt"
    if not f.exists():
        D.mkdir(parents=True, exist_ok=True)
        r = requests.get(f"https://en.wikipedia.org/w/index.php?title={PAGINE[nome]}&action=raw", headers=AGENTE, timeout=120)
        r.raise_for_status(); f.write_text(r.text, encoding="utf-8")
    return f.read_text(encoding="utf-8")


def simbolo(x: str) -> str:
    x = x.strip().upper().replace("-", ".")
    return x if re.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?", x) else ""


def oggi() -> pd.DataFrame:
    t = pagina("oggi"); i = t.index('id="constituents"'); blocco = t[i:t.index("\n|}", i)]
    out = []
    for riga in blocco.split("\n|-")[1:]:
        piatta = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", riga, flags=re.S)
        m = re.search(r"\{\{(?:NyseSymbol|NasdaqSymbol|BZX link|nyse link|nasdaq link|cboe|New York Stock Exchange link)\|([^}|]+)", piatta, flags=re.I) or re.search(r"\n\|\s*\{\{[^|}]+\|([A-Z.\-]{1,7})\}\}", piatta) or re.search(r"\n\|\s*\[https?://\S+\s+([A-Z.\-]{1,7})\]", piatta)
        c = re.findall(r"(?:\|\||\n\|)\s*(\d{7,10})\b", piatta)
        if not m:
            if c: out.append(("?", piatta[:80], 0))
            continue
        out.append((simbolo(m[1]), "", int(c[-1]) if c else 0))
    return pd.DataFrame(out, columns=["sim", "nota", "cik"])


def cambi() -> pd.DataFrame:
    t = tabella.leggi(pagina("cambi"))
    for c in ("entra", "esce", "motivo", "nome_entra", "nome_esce"):
        t[c] = t[c].fillna("")
    t["entra"], t["esce"] = t.entra.map(simbolo), t.esce.map(simbolo)
    t["effettiva"] = pd.to_datetime(t.effettiva)
    return t[["effettiva", "entra", "esce", "nome_entra", "nome_esce", "motivo", "n_celle"]]


# cambi di nome dopo l'ingresso: simbolo scritto nella riga dei cambi -> simbolo della lista di oggi (si riempie solo se il conteggio non torna)
RINOMI: dict[str, str] = {"FLT": "CPAY", "RE": "EG", "SATS": "ECHO", "CDAY": "DAY", "UA.C": "UA"}


def membri(d, c=None, o=None) -> dict:
    """{simbolo: data di uscita o None} alla data d (cambi con effetto dopo d annullati)."""
    c = cambi() if c is None else c; o = oggi() if o is None else o
    S = {s: None for s in o.sim}; problemi = []
    for r in c[c.effettiva > pd.Timestamp(d)].sort_values("effettiva", ascending=False).itertuples():
        if r.entra:
            k = r.entra if r.entra in S else RINOMI.get(r.entra, r.entra)
            if k in S: del S[k]
            else: problemi.append(("entrato ma non in lista", r.effettiva.date(), r.entra))
        if r.esce:
            if r.esce in S: problemi.append(("uscito ma ancora in lista", r.effettiva.date(), r.esce))
            S[r.esce] = r.effettiva
    return S, problemi


if __name__ == "__main__":
    c, o = cambi(), oggi()
    print("oggi", len(o), "senza simbolo", (o.sim.isin(["", "?"])).sum(), "senza cik", (o.cik == 0).sum(), "cambi", len(c), "righe strane", (c.n_celle != 7).sum(), "senza data", c.effettiva.isna().sum())
    for d in ["2016-03-10", "2017-03-09", "2018-03-08", "2019-03-07", "2020-03-12", "2021-03-11", "2022-03-10", "2023-03-09", "2024-03-07", "2024-12-12"]:
        S, p = membri(d, c, o); print(d, len(S), len(p))
    S, p = membri("2016-03-10", c, o)
    for x in p[:12]: print(x)
