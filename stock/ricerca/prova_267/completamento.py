"""Prova 267, passo 2: per ogni società il primo 8-K, dopo la prima pratica 424B3, che annuncia la conclusione (candidati da controllare a mano).
Uso: python3 -m stock.ricerca.prova_267.completamento  ->  dati/p267/candidati.csv e candidati.txt"""
import gzip, html, re
import pandas as pd
from stock.ricerca.prova_267.elenco import D, depositi, prendi

T = D / "testi"; T.mkdir(exist_ok=True)
NOMI = r"(conversion|offering|reorganization)"
FRASI = [rf"(announc\w+|report\w+)\b.{{0,120}}\b(completion|consummation|closing) of .{{0,200}}{NOMI}",
         rf"\b(completed|consummated|closed) (its|the|their) .{{0,160}}{NOMI}",
         rf"{NOMI}\b.{{0,200}}\b(was|were|has been|have been|had been) (successfully )?(completed|consummated|closed)",
         rf"(announc\w+)\b.{{0,200}}{NOMI}.{{0,100}}\b(completed|consummated|closed)\b"]


def pulisci(s):
    s = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", s)
    s = re.sub(r"(?s)<[^>]+>", " ", s)
    s = html.unescape(s).replace("\xa0", " ").replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s)


def testo(cik, acc):
    f = T / f"{acc}.txt.gz"
    if f.exists():
        return gzip.open(f, "rt", encoding="utf-8").read()
    r = prendi(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}.txt")
    grezzo = r.text if r is not None else ""
    pezzi = []
    for doc in re.findall(r"(?s)<DOCUMENT>(.*?)</DOCUMENT>", grezzo):
        tipo = re.search(r"<TYPE>([^\n<]+)", doc)
        if tipo and re.match(r"8-K|EX-99", tipo.group(1)):
            pezzi.append(pulisci(doc.split("<TEXT>", 1)[-1])[:60000])
    t = " || ".join(pezzi)
    with gzip.open(f, "wt", encoding="utf-8") as h:
        h.write(t)
    return t


def trova(t):
    for p in FRASI:
        for m in re.finditer(p, t, re.I):
            giro = t[max(0, m.start() - 60):m.end() + 60]
            if not re.search(r"\b(will|expects?|expected|anticipat\w+|upon|subject to|following the)\b", t[max(0, m.start() - 30):m.end()], re.I):
                return m, giro
    return None, None


def main():
    s = pd.read_csv(D / "societa.csv")
    s = s[s.sic.astype(str).isin(["6035", "6036", "6022"])]
    R, righe = [], []
    for n, x in enumerate(s.itertuples()):
        j = depositi(x.cik)
        k = sorted((d for d in j["depositi"] if d["form"] in ("8-K", "8-K12B", "8-K12G3") and x.prima <= d["filingDate"] <= "2024-12-31"), key=lambda d: d["acceptanceDateTime"])
        visti, trovato = 0, None
        for d in k:
            if visti >= 40 or (pd.Timestamp(d["filingDate"]) - pd.Timestamp(x.prima)).days > 900:
                break
            visti += 1
            t = testo(x.cik, d["accessionNumber"])
            m, giro = trova(t)
            if m:
                trovato = (d, t, giro); break
        riga = dict(cik=x.cik, nome=x.nome, sic=x.sic, prima=x.prima, tickers=x.tickers, visti=visti, ottok=len(k))
        if trovato:
            d, t, giro = trovato
            sim = sorted(set(re.findall(r"(?:under the (?:trading |ticker )?symbol|symbol(?: of)?|(?:Nasdaq|NASDAQ|NYSE)[^:()]{0,30}:)\s*[\"'(]*\s*([A-Z]{3,5})\b", t)))
            riga.update(acc=d["accessionNumber"], data=d["filingDate"], ora=d["acceptanceDateTime"], voci=d["items"], forma=d["form"], simboli=" ".join(sim))
            borsa = re.findall(r"[^.]{0,160}(?:trad(?:e|ing)|quoted)[^.]{0,200}(?:symbol|Market|OTC|Pink)[^.]{0,100}", t)[:2]
            righe.append(f"## {n} {x.cik} {x.nome} | prima {x.prima} | 8-K {d['filingDate']} voci {d['items']} | simboli {sim} | oggi {x.tickers}\n  F: {giro[:330]}\n  B: {' // '.join(b[:260] for b in borsa)}")
        else:
            righe.append(f"## {n} {x.cik} {x.nome} | prima {x.prima} | NESSUN 8-K trovato ({visti} letti su {len(k)}) | oggi {x.tickers}")
        R.append(riga)
        if n % 10 == 0:
            print(n, len(s), flush=True)
    pd.DataFrame(R).to_csv(D / "candidati.csv", index=False)
    (D / "candidati.txt").write_text("\n".join(righe), encoding="utf-8")
    print("trovati", sum("acc" in r for r in R), "su", len(R))


if __name__ == "__main__":
    main()
