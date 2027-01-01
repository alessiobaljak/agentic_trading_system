"""Prova 327: la data dell'assemblea dal testo. Uso: python3 -m stock.ricerca.prova_327.estrai  ->  estratti.csv e conteggi per anno."""
import json, re
import pandas as pd

from stock.ricerca.prova_327.comune import D, QUI

MESI = "January February March April May June July August September October November December".split()
M = "(?:" + "|".join(MESI) + "|Jan\\.|Feb\\.|Mar\\.|Apr\\.|Aug\\.|Sept?\\.|Oct\\.|Nov\\.|Dec\\.)"
DATA = re.compile(rf"(?i)\b(?:({M})\s*(\d{{1,2}})(?:\s*(?:st|nd|rd|th))?\s*,?\s*(20\d\d)|(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:day of\s+)?({M}),?\s*(20\d\d))\b")
ANCORA = re.compile(r"(?i:\bheld\b|will be conducted|will take place|will convene|meeting date|date and time|date & time|time and date|date, time)|\bDate:|\bDATE:|\bWhen:?|\bWHEN:?")
PRIMA_NO = re.compile(r"(?i)\b(record|was|were|mail|mailing|filing|release|distribution|payment|grant|effective|expiration)\s*$")
IN_MEZZO_NO = re.compile(r"(?i)record date|of record|close of business|mailed|on or about|no later than|deadline|received by|\bbefore\b")
DISTANZA = 220


def giorno(m):
    mese = m.group(1) or m.group(5); g = m.group(2) or m.group(4); a = m.group(3) or m.group(6)
    n = next(i for i, x in enumerate(MESI, 1) if x.lower().startswith(mese.lower().rstrip(".")[:3]))
    try: return pd.Timestamp(year=int(a), month=n, day=int(g))
    except ValueError: return None


def date_assemblea(t):
    """Le date che seguono una frase sull'assemblea, con il punto del testo."""
    out = []
    for a in ANCORA.finditer(t):
        if PRIMA_NO.search(t[max(0, a.start() - 20):a.start()]): continue
        m = DATA.search(t, a.end(), a.end() + DISTANZA)
        if not m or IN_MEZZO_NO.search(t[a.end():m.start()]): continue
        g = giorno(m)
        if g is not None: out.append((g, a.start(), m.end()))
    return out


def leggi(t, deposito):
    """(stato, data)."""
    testa = t[:6000].lower()
    if "special meeting" in testa and "annual meeting" not in testa: return "straordinaria", None
    tutte = date_assemblea(t)
    buone = sorted({g for g, _, _ in tutte if 20 <= (g - deposito).days <= 70})
    if len(buone) == 1: return "buona", buone[0]
    if len(buone) > 1: return "due date diverse", None
    return ("fuori dai 20-70 giorni" if tutte else "data non trovata"), None


def main():
    c = pd.read_parquet(D / "casi.parquet"); p = c[c.stato == "passa"].copy()
    T = {}
    for r in (D / "avvisi.jsonl").open():
        x = json.loads(r); T[x["percorso"]] = x["testo"]
    ris = [leggi(T[x.percorso], x.data) if x.percorso in T else ("non scaricato", None) for x in p.itertuples()]
    p["esito"] = [a for a, _ in ris]; p["assemblea"] = [b for _, b in ris]
    p.to_csv(QUI / "estratti.csv", index=False)
    t = pd.crosstab(c.data.dt.year, c.stato); t.to_csv(QUI / "conteggi_filtro.csv")
    e = pd.crosstab(p.data.dt.year, p.esito); e.to_csv(QUI / "conteggi_date.csv")
    print(e.T.to_string()); print(p.esito.value_counts().to_dict())


if __name__ == "__main__":
    main()
