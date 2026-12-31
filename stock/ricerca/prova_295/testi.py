"""Prova 295: legge i documenti (senza salvarli), dice se la frase sta nella relazione del revisore, tiene solo il pezzo letto. Riprende da dove era.
Uso: python3 -m stock.ricerca.prova_295.testi scarica | campione | eventi"""
import html, json, re, sys
import numpy as np, pandas as pd
from stock.ricerca.prova_295 import dati as dt

LETTI = dt.D / "letti.jsonl"
FRASE = re.compile(r"\braises?d?\s+(?:a\s+|an\s+)?substantial\s+doubt")
ASSUME = re.compile(r"(?:prepared|presented)\s+assuming")
INIZIO = re.compile(r"we\s+have\s+audited|we\s+audited|we\s+were\s+engaged\s+to\s+audit|opinions?\s+on\s+the\s+(?:consolidated\s+)?financial\s+statements")
FUORI = re.compile(r"total\s+current\s+assets|total\s+liabilities\s+and|/s/")
NEGATA = re.compile(r"(?:\bnot\b|\bnor\b)(?:\W+\w+){0,2}?\W+raised?s?\s+(?:a\s+)?substantial|\bno\s+(?:conditions|events)\b[^.]{0,120}raises?\s+substantial|\b(?:may|might|could|would)\s+raise|\bif\b[^.]{0,200}raises?\s+substantial|alleviat\w*\s+(?:the\s+)?substantial\s+doubt|substantial\s+doubt[^.]{0,120}\b(?:has been|was|is)\s+alleviated")
NOTE = re.compile(r"which\s+contemplates?|contemplates\s+the\s+realization|we\s+have\s+concluded|management\s+(?:has\s+)?(?:concluded|determined)")


def piano(x):
    x = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", x)
    x = re.sub(r"(?i)</(p|div|tr|table|h\d)>|<br\s*/?>", " ", x)
    x = re.sub(r"(?s)<[^>]+>", "", x)
    return re.sub(r"\s+", " ", html.unescape(x)).lower()


def giudica(t):
    """(vale, pezzo): vale se almeno un'occorrenza della frase è nella relazione del revisore e non è negata."""
    primo = ""
    for m in FRASE.finditer(t):
        i = m.start()
        pezzo = t[max(0, i - 1500):i + 500]
        primo = primo or pezzo
        prima = t[max(0, i - 2200):i]
        a = list(ASSUME.finditer(prima))
        if not a:
            continue
        tra = prima[a[-1].start():] + t[i:i + 120]
        frase = t[max(t.rfind(". ", 0, i), i - 500):i + 120]
        if NOTE.search(tra) or NEGATA.search(frase):
            continue
        lungo = t[max(0, i - 9000):i]
        s = list(INIZIO.finditer(lungo))
        if not s or FUORI.search(lungo[s[-1].start():]):
            continue
        return True, pezzo
    return False, primo


VEICOLO = re.compile(r"business plan is dependent on the completion of a business combination|(?:complete|consummate) a (?:proposed )?business combination by|cease all operations|blank check|mandatory liquidation")


def letti():
    if not LETTI.exists():
        return {}
    return {r["adsh"]: r for r in map(json.loads, LETTI.read_text().splitlines())}


def leggi_deposito(cik, adsh, righe):
    """righe: i documenti del deposito trovati dalla ricerca. Si leggono in ordine di probabilità finché uno vale."""
    ordine = lambda t: 0 if str(t).startswith("10-K") else 1 if str(t).startswith("EX-13") else 2 if not str(t).startswith("EX-23") else 3
    pezzo, n, mancanti = "", 0, 0
    for r in sorted(righe, key=lambda r: ordine(r.tipo))[:6]:
        f = r.id.split(":", 1)[1]
        x = dt.prendi(f"https://www.sec.gov/Archives/edgar/data/{cik}/{adsh.replace('-', '')}/{f}")
        if x is None or f.lower().endswith(".pdf"):
            mancanti += 1; continue
        t = piano(x.content.decode("utf-8", "replace")); n += 1
        vale, p = giudica(t)
        if vale:
            return dict(adsh=adsh, cik=int(cik), vale=True, doc=f, pezzo=p, documenti=n, mancanti=mancanti, going="going concern" in t)
        pezzo = pezzo or p
    return dict(adsh=adsh, cik=int(cik), vale=False, doc="", pezzo=pezzo, documenti=n, mancanti=mancanti, going=None)


def precedenti(ind, cik, data, adsh):
    x = ind[(ind.cik == cik) & (ind.data < data) & (ind.adsh != adsh)]
    return x.sort_values("data").tail(2)


def scarica():
    """Prima i candidati; poi, solo per chi ha il giudizio, i due 10-K prima che hanno la frase."""
    c = pd.read_parquet(dt.D / "candidati.parquet"); d = dt.trovati(); ind = pd.read_parquet(dt.D / "indice.parquet")
    ind = ind[ind.cik.isin(set(c.cik))]
    righe = {k: list(x.itertuples()) for k, x in d[d.cik.isin(set(c.cik))].groupby(["cik", "adsh"])}
    gia = letti(); n = 0
    with LETTI.open("a") as out:
        def uno(cik, adsh):
            nonlocal n
            if adsh not in gia:
                gia[adsh] = leggi_deposito(cik, adsh, righe[(cik, adsh)])
                out.write(json.dumps(gia[adsh]) + "\n"); out.flush(); n += 1
                if n % 200 == 0:
                    print("letti", n, flush=True)
            return gia[adsh]
        for r in c.sort_values(["data", "cik"]).itertuples():
            if not uno(r.cik, r.adsh)["vale"]:
                continue
            for p in precedenti(ind, r.cik, r.data, r.adsh).itertuples():
                if (r.cik, p.adsh) in righe:
                    uno(r.cik, p.adsh)
    print("fatto", len(gia), flush=True)


def eventi():
    """Primo giudizio: vale, c'è almeno un 10-K prima, nessuno dei due prima ha il giudizio."""
    c = pd.read_parquet(dt.D / "candidati.parquet"); ind = pd.read_parquet(dt.D / "indice.parquet"); L = letti()
    ind = ind[ind.cik.isin(set(c.cik))]; E = []; conta = dict(candidati=len(c), col_giudizio=0, senza_10k_prima=0, ripetuti=0, veicolo=0)
    for r in c.sort_values(["data", "cik"]).itertuples():
        if not L[r.adsh]["vale"]:
            continue
        conta["col_giudizio"] += 1
        if VEICOLO.search(L[r.adsh]["pezzo"]):
            conta["veicolo"] += 1; continue
        p = precedenti(ind, r.cik, r.data, r.adsh)
        if not len(p):
            conta["senza_10k_prima"] += 1; continue
        if any(L.get(a, {}).get("vale", False) for a in p.adsh):
            conta["ripetuti"] += 1; continue
        E.append(dict(cik=r.cik, adsh=r.adsh, data=r.data, giorno=r.giorno, col=r.col))
    E = pd.DataFrame(E).drop_duplicates(["cik", "data"])
    E.to_csv(dt.QUI / "eventi.csv", index=False)
    print(conta, "| eventi", len(E), E.data.dt.year.value_counts().sort_index().to_dict())


def campione():
    """100 documenti a caso fra tutti quelli letti, per il controllo a mano."""
    L = [r for r in letti().values()]
    k = np.random.default_rng(295).choice(len(L), 100, replace=False)
    R = [L[i] for i in k]
    with (dt.QUI / "campione100.txt").open("w") as f:
        for n, r in enumerate(R):
            f.write(f"### {n} {r['adsh']} regola={'SI' if r['vale'] else 'no'}\n{r['pezzo'][-1100:]}\n")
    pd.DataFrame(dict(n=range(100), adsh=[r["adsh"] for r in R], regola=[int(r["vale"]) for r in R])).to_csv(dt.QUI / "campione100.csv", index=False)
    print("si", sum(r["vale"] for r in R), "no", 100 - sum(r["vale"] for r in R), "su", len(L), "| si in tutto", sum(r["vale"] for r in L))


if __name__ == "__main__":
    {"scarica": scarica, "eventi": eventi, "campione": campione}[sys.argv[1]]()
