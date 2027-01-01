"""Conta i casi del 2019 (nessun rendimento della regola): debutti da 424B4, prezzo di collocamento, chiusura della 10a seduta.
Uso: python3 conta.py"""
import re, time, json, html
from pathlib import Path
import requests, pandas as pd

QUI = Path(__file__).resolve().parent
DATI = QUI.parents[1]
S = requests.Session(); S.headers["User-Agent"] = "ricerca-azioni contatto@example.com"
ultimo = [0.0]


def prendi(url, limite=None):
    time.sleep(max(0, ultimo[0] + 2 - time.time())); ultimo[0] = time.time()
    r = S.get(url, timeout=90, stream=True); r.raise_for_status()
    pezzi, n = [], 0
    for p in r.iter_content(65536):
        pezzi.append(p); n += len(p)
        if limite and n >= limite:
            break
    r.close()
    return b"".join(pezzi).decode("latin-1")


def indice(anno):
    f = QUI / f"idx{anno}.csv"
    if f.exists():
        return pd.read_csv(f)
    R = []
    for q in (1, 2, 3, 4):
        for riga in prendi(f"https://www.sec.gov/Archives/edgar/full-index/{anno}/QTR{q}/form.idx").splitlines():
            if riga.startswith("424B4 "):
                m = re.match(r"424B4\s+(.*?)\s+(\d+)\s+(\d{4}-\d\d-\d\d)\s+(\S+)", riga)
                if m:
                    R.append(dict(nome=m[1], cik=int(m[2]), data=m[3], file=m[4]))
    d = pd.DataFrame(R); d.to_csv(f, index=False)
    return d


def leggi(testo):
    t = re.sub(r"<[^>]+>", " ", testo); t = html.unescape(t).replace("\xa0", " "); t = re.sub(r"[\x80-\xff]+", " ", t); t = re.sub(r"\s+", " ", t)
    cima = t[:40000]
    ipo = bool(re.search(r"initial public offering", cima, re.I))
    veicolo = bool(re.search(r"blank check", cima, re.I))
    fondo = bool(re.search(r"closed-end|business development company", cima[:15000], re.I))
    cand = re.findall(r"(?:initial public offering price|public offering price|offering price)[^.$]{0,80}\$\s?(\d{1,3}\.\d\d)", cima, re.I)
    cand += re.findall(r"\$\s?(\d{1,3}\.\d\d)\s+per\s+(?:share|ADS|American [Dd]epositary [Ss]hare|unit|ordinary share)", cima[:8000], re.I)
    return dict(ipo=ipo, veicolo=veicolo, fondo=fondo, prezzo=float(cand[0]) if cand else None)


def main():
    d = indice(2019).sort_values("data").drop_duplicates("cik")
    print("424B4 2019: righe, società", len(indice(2019)), len(d))
    L = pd.read_parquet(DATI / "legame_tutte.parquet")
    b = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "c_r", "dollari"])
    b = b[(b.dollari > 0) & b.col.isin(L.col[L.cik.isin(d.cik)])].sort_values(["col", "data"])
    primo = b.groupby("col").data.min()
    # serie della società che comincia fra 0 e 7 giorni dal deposito del prospetto
    m = d.merge(L[["cik", "col", "simbolo"]].drop_duplicates(["cik", "col"]), on="cik")
    m["primo"] = m.col.map(primo); m["d"] = (m.primo - pd.to_datetime(m.data)).dt.days
    m = m[m.d.between(-4, 7)].drop_duplicates("cik")
    print("con serie di prezzi che debutta al deposito:", len(m))
    out = QUI / "letti.csv"
    fatti = pd.read_csv(out) if out.exists() else pd.DataFrame(columns=["cik"])
    R = fatti.to_dict("records")
    for r in m[~m.cik.isin(fatti.cik)].itertuples():
        x = leggi(prendi("https://www.sec.gov/Archives/" + r.file, limite=500_000))
        R.append(dict(cik=r.cik, col=r.col, simbolo=r.simbolo, nome=r.nome, data=r.data, file=r.file, primo=str(r.primo.date()), **x))
        pd.DataFrame(R).to_csv(out, index=False)
    u = pd.DataFrame(R)
    print("letti", len(u), "IPO", int(u.ipo.sum()), "veicoli", int((u.ipo & u.veicolo).sum()), "senza prezzo", int((u.ipo & ~u.veicolo & u.prezzo.isna()).sum()))
    u = u[u.ipo & ~u.veicolo & ~u.fondo & u.prezzo.notna()]
    print("debutti con prezzo, non veicoli, non fondi:", len(u), "con prezzo >= 8:", int((u.prezzo >= 8).sum()))
    C = []
    for r in u[u.prezzo >= 8].itertuples():
        s = b[b.col == r.col].head(21)
        if len(s) < 21:
            continue
        C.append(dict(simbolo=r.simbolo, nome=r.nome, primo=r.primo, coll=r.prezzo, prima_chiusura=s.c_r.iloc[0], decima=s.c_r.iloc[9], ventesima=s.c_r.iloc[19],
                      dollari=s.dollari.iloc[:10].median() / 1e6, giorno10=str(s.data.iloc[9].date()), file=r.file))
    c = pd.DataFrame(C); c.to_csv(QUI / "casi2019.csv", index=False)
    c["r"] = c.decima / c.coll
    k = c[c.dollari >= 2]
    print("con 21 sedute:", len(c), "con scambi mediani >= 2 M$:", len(k))
    print("decima <= collocamento:", int((k.r <= 1).sum()), "fra 0,80 e 1:", int(k.r.between(0.8, 1).sum()), "fra 0,97 e 1:", int(k.r.between(0.97, 1).sum()), "sopra:", int((k.r > 1).sum()))


main()
