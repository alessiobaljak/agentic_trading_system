"""Prova 229: la data della giornata letta dal testo del deposito, l'ora di accettazione, gli eventi e i rinvii. Nessun prezzo.
Uso: python3 -m stock.ricerca.prova_229.eventi leggi|ore|annunci|rinvii|campione"""
import gzip, json, re, sys
from pathlib import Path
from urllib.parse import quote
import pandas as pd

from stock.ricerca.prova_225.scarica import get
from stock.ricerca.prova_229.scarica import scarica

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p229"
NY = "America/New_York"
M = "january february march april may june july august september october november december".split()
MESE = r"(?:january|february|march|april|may|june|july|august|september|october|november|december|jan\.|feb\.|mar\.|apr\.|aug\.|sept?\.|oct\.|nov\.|dec\.)"
DATA = re.compile(r"\b(%s)\s+(\d{1,2})(?:st|nd|rd|th)?\b(?!,?\d)(?:\s*,?\s*(20\d\d))?|\b(\d{1,2})(?:st|nd|rd|th)?\s+(%s),?\s+(20\d\d)" % (MESE, MESE), re.I)
QUANDO = r"(?:investor(?:s|['’]s)?|analyst(?:s|['’]s)?)(?:\s*(?:and|&|/)\s*(?:investor|analyst)s?['’]?)?\s+day"
GIORNATA = re.compile(QUANDO, re.I)
ORGANIZZA = re.compile(r"\b(?:will\s+(?:\w+\s+){0,2}?(?:host|hold|conduct)|to\s+(?:host|hold|conduct)|announc\w+|(?:is|are)\s+(?:hosting|holding)|plans?\s+to|(?:will|to)\s+be\s+(?:held|hosted)|scheduled)\b", re.I)


def frasi(t):
    t = re.sub(r"\b([ap])\.\s?m\.", r"\1m", t, flags=re.I)
    t = re.sub(r"\b(Inc|Corp|Co|Ltd|Mr|Ms|Mrs|Dr|St|No|U\.S|Jan|Feb|Mar|Apr|Aug|Sept|Sep|Oct|Nov|Dec)\.", r"\1", t)
    return re.split(r"(?<=[.!?;])[\"”]?\s+(?=[A-Z“\"(•])", t)


def date_in(s, dopo):
    for m in DATA.finditer(s):
        nome, g, a = (m[1], m[2], m[3]) if m[1] else (m[5], m[4], m[6])
        mese = next(i + 1 for i, x in enumerate(M) if x.startswith(nome.lower()[:3]))
        try:
            if a: d = pd.Timestamp(int(a), mese, int(g))
            else:
                d = pd.Timestamp(dopo.year, mese, int(g))
                if d <= dopo: d = pd.Timestamp(dopo.year + 1, mese, int(g))
                if (d - dopo).days > 250: continue
        except ValueError: continue
        if dopo < d <= dopo + pd.Timedelta(days=400): yield m.start(), m.end(), d


def leggi_data(pezzi, deposito):
    """Il giorno della giornata: la data futura, nella stessa frase di «investor day» e di un verbo che dice che la società la tiene, più vicina alle parole.
    Se non c'è, la frase dopo quando comincia con «The event / The meeting / It will». Rende (data, frase) o (None, '')."""
    buoni = []
    for p in pezzi:
        F = frasi(p)
        for i, s in enumerate(F):
            G = list(GIORNATA.finditer(s))
            if not G: continue
            testo, grado = s, 0
            if not ORGANIZZA.search(s): grado = 2
            dd = list(date_in(s, deposito))
            if not dd and i + 1 < len(F) and re.match(r"\W*(The (event|meeting|conference|program|day|presentation)|It|This event)\b[^.]{0,60}\b(will|is scheduled)", F[i + 1]):
                testo, grado = s + " " + F[i + 1], max(grado, 1)
                G = list(GIORNATA.finditer(testo)); dd = list(date_in(testo, deposito))
            for a, b, d in dd:
                dist, giornata = min((max(g.start() - b, a - g.end(), 0), g) for g in G) if False else min(((max(g.start() - b, a - g.end(), 0), g.start()) for g in G))
                if dist > 250: continue
                prima = testo[max(a - 60, 0):a]
                if re.search(r"(conference call|webcast replay|replay|record date|payable|quarter ended|ended|annual meeting)\W+(\w+\W+){0,4}$", prima, re.I) and dist > 40: continue
                buoni.append((grado, dist, len(buoni), d, testo.strip()[:500]))
    if not buoni: return None, ""
    g, dist, _, d, s = min(buoni)
    return (d, s) if g < 2 or dist <= 60 else (None, "")


def documenti(nome):
    with gzip.open(D / nome, "rt") as g:
        return {y["id"]: y for y in map(json.loads, g) if y["stato"] == "ok"}


def leggi():
    R = pd.read_csv(D / "ricerca.csv", parse_dates=["data"]); doc = documenti("documenti.jsonl.gz"); O = []
    for r in R.itertuples():
        if r.id not in doc: continue
        d, s = leggi_data(doc[r.id]["pezzi"], r.data)
        O.append(dict(id=r.id, acc=r.id.split(":")[0], cik=r.cik, nome=r.nome, sic=r.sic, tipo=r.tipo, deposito=r.data.date(), data=None if d is None else d.date(), frase=s))
    d = pd.DataFrame(O); d.to_csv(D / "date_lette.csv", index=False)
    print("documenti letti", len(d), "con data", int(d.data.notna().sum()), "depositi con data", d[d.data.notna()].acc.nunique(), "società", d[d.data.notna()].cik.nunique())


def ore_di(tab):
    """acc -> ora di accettazione in ora di New York."""
    f = D / "ore.csv"
    O = dict(pd.read_csv(f, parse_dates=["ora"]).values) if f.exists() else {}
    manca = tab[~tab.acc.isin(O)].drop_duplicates("acc")
    p = pd.read_parquet(QUI.parent / "dati" / "p184" / "depositi.parquet", columns=["acc", "utc"]).drop_duplicates("acc")
    p = p[p.acc.isin(set(tab.acc))]
    casa = {a: u.tz_localize("UTC").tz_convert(NY).tz_localize(None) for a, u in zip(p.acc, p.utc)}

    def pagina(cik, acc):
        r = get(f"https://www.sec.gov/Archives/edgar/data/{cik}/{acc.replace('-', '')}/{acc}-index.htm")
        m = re.search(r"Accepted</div>\s*<div[^>]*>([\d\-: ]{19})<", r.text) if r is not None else None
        return pd.Timestamp(m[1]) if m else None
    controllo = [x for x in tab[tab.acc.isin(casa)].drop_duplicates("acc").sample(min(5, len(casa)), random_state=1).itertuples()] if not f.exists() else []
    for x in controllo: print("controllo ora", x.acc, "in casa", casa[x.acc], "pagina SEC", pagina(x.cik, x.acc))
    chieste = 0
    for x in manca.itertuples():
        t = casa.get(x.acc)
        if t is None:
            t = pagina(x.cik, x.acc); chieste += 1
            if t is None: t = pd.Timestamp(x.deposito) + pd.Timedelta(hours=17.5)
        O[x.acc] = t
    pd.DataFrame({"acc": list(O), "ora": list(O.values())}).to_csv(f, index=False)
    print("ore: in tutto", len(O), "chieste alla SEC", chieste)
    return O


def ore():
    d = pd.read_csv(D / "date_lette.csv"); ore_di(d[d.data.notna()])


def calendario():
    """Sedute 2016-2024 dai giorni dello SPY, più il calendario 2025-2026 (solo per contare le sedute fino alla data: nessun prezzo)."""
    s = pd.read_csv(QUI.parent / "dati" / "SPY.csv", usecols=["Date"], parse_dates=["Date"]).Date
    a = pd.DatetimeIndex(s[(s >= "2016-01-01") & (s <= "2024-12-31")])
    feste = ["2025-01-01", "2025-01-09", "2025-01-20", "2025-02-17", "2025-04-18", "2025-05-26", "2025-06-19", "2025-07-04", "2025-09-01", "2025-11-27", "2025-12-25",
             "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07", "2026-11-26", "2026-12-25"]
    return a.append(pd.bdate_range("2025-01-01", "2026-12-31").difference(pd.DatetimeIndex(feste)))


def entrata(cal, ora):
    """Indice della prima seduta che inizia (09:30) dopo l'ora di accettazione."""
    i = cal.searchsorted(ora.normalize())
    if i < len(cal) and cal[i] == ora.normalize() and ora >= ora.normalize() + pd.Timedelta(hours=9.5): i += 1
    return int(i)


def annunci():
    """Una riga per giornata: il primo deposito con una data decide; una data diversa mentre la prima è da venire è un cambio."""
    d = pd.read_csv(D / "date_lette.csv", parse_dates=["data"]).dropna(subset=["data"])
    d = d[d.acc != "0001571049-17-004690"]          # AMBIGUITA.md punto 18: data di un dividendo letta come nuova data
    O = ore_di(d); d["ora"] = d.acc.map(O); cal = calendario()
    d["ordine"] = d.tipo.map(lambda t: 0 if str(t).startswith("EX-99") else 1)
    d = d.sort_values(["cik", "ora", "ordine", "id"]).drop_duplicates(["cik", "acc"])
    E = []
    for cik, x in d.groupby("cik"):
        aperti = []
        for r in x.itertuples():
            stesso = [e for e in aperti if abs((r.data - e["data"]).days) <= 3 or (e["nuova"] is not None and abs((r.data - e["nuova"]).days) <= 3)]
            if stesso: continue
            prima = [e for e in aperti if e["data"] > r.ora.normalize() and e["cambio"] is None and (r.ora - e["ora"]).days <= 180]
            if prima:
                prima[0]["cambio"], prima[0]["nuova"] = r.ora, r.data
                continue
            aperti.append(dict(cik=int(cik), nome=r.nome, sic=r.sic, id=r.id, acc=r.acc, ora=r.ora, data=r.data, cambio=None, nuova=None, frase=r.frase))
        E += aperti
    for e in E:
        i = entrata(cal, e["ora"]); j = int(cal.searchsorted(e["data"], side="right")) - 1
        e["entrata"], e["sedute"] = cal[i], j - i
        e["motivo"] = "" if 5 <= j - i <= 120 else "meno di 5 sedute" if j - i < 5 else "oltre 120 sedute"
        if not e["motivo"] and e["entrata"] > pd.Timestamp("2024-12-31"): e["motivo"] = "entrata dopo il 2024"
    E = pd.DataFrame(E)
    E.to_csv(D / "annunci.csv", index=False)
    print("giornate", len(E), "con distanza giusta", int((E.motivo == "").sum()), E.motivo.value_counts().to_dict(), "cambi di data", int(E.cambio.notna().sum()))


DISDETTA = re.compile(r"\b(postpon\w+|cancel\w*|resched\w+|called off)\b", re.I)


def rinvii():
    """Tutti gli 8-K della società che nominano la giornata, fra annuncio ed evento: si cerca «rinviata/annullata» accanto."""
    E = pd.read_csv(D / "annunci.csv", parse_dates=["ora", "data"]); E = E[E.motivo.fillna("") == ""]
    f = D / "rinvii_ricerca.csv"
    if not f.exists():
        parz = D / "rinvii_parziale.jsonl"
        fatte = {}
        if parz.exists():
            for x in parz.read_text().splitlines():
                y = json.loads(x); fatte[y["chiave"]] = y["righe"]
        righe = {}
        for k, e in enumerate(E.itertuples()):
            a, b = e.ora.strftime("%Y-%m-%d"), min(e.data, pd.Timestamp("2024-12-31")).strftime("%Y-%m-%d")
            for q in ("investor day", "analyst day"):
                chiave = f"{e.cik}|{a}|{b}|{q}"
                if chiave not in fatte:
                    url = ("https://efts.sec.gov/LATEST/search-index?q=%s&forms=8-K&dateRange=custom&startdt=%s&enddt=%s&ciks=%010d" % (quote(f'"{q}"'), a, b, e.cik))
                    r = None
                    for t in range(4):
                        r = get(url)
                        if r is not None and r.status_code == 200 and "hits" in r.json(): break
                        print("riprovo", chiave, None if r is None else r.status_code, flush=True)
                    if r is None or r.status_code != 200 or "hits" not in r.json(): raise RuntimeError("ricerca senza risposta " + url)
                    fatte[chiave] = [dict(id=h["_id"], data=h["_source"]["file_date"], cik=int(e.cik)) for h in r.json()["hits"]["hits"]]
                    with parz.open("a") as g: g.write(json.dumps({"chiave": chiave, "righe": fatte[chiave]}) + "\n")
                for h in fatte[chiave]:
                    if h["id"].split(":")[0] != e.acc: righe[h["id"]] = h
            if k % 20 == 19: print("rinvii cercati", k + 1, flush=True)
        t = pd.DataFrame(righe.values(), columns=["id", "data", "cik"]); assert not len(t) or t.data.max() <= "2024-12-31"; t.to_csv(f, index=False); parz.unlink(missing_ok=True)
    t = pd.read_csv(f)
    scarica(t, "rinvii.jsonl.gz")
    doc = documenti("rinvii.jsonl.gz"); T = []
    for r in t.itertuples():
        for p in doc.get(r.id, {}).get("pezzi", []):
            for s in frasi(p):
                m, g = DISDETTA.search(s), GIORNATA.search(s)
                if m and g and min(abs(m.start() - g.end()), abs(g.start() - m.end())) <= 100 and not re.search(r"forward-looking|risks?\b|could|may\b", s, re.I):
                    T.append(dict(id=r.id, acc=r.id.split(":")[0], cik=r.cik, deposito=r.data, frase=s.strip()[:400]))
    T = pd.DataFrame(T, columns=["id", "acc", "cik", "deposito", "frase"]).drop_duplicates("id"); T.to_csv(D / "rinvii.csv", index=False)
    print("documenti", len(t), "frasi di rinvio", len(T), "società", T.cik.nunique())


def campione():
    """50 giornate a caso (seme 229) con la frase da cui è presa la data: si controllano a mano."""
    E = pd.read_csv(D / "annunci.csv"); x = E[E.motivo.fillna("") == ""].sample(50, random_state=int(sys.argv[2]) if len(sys.argv) > 2 else 229)
    x[["id", "nome", "ora", "data", "sedute", "frase"]].to_csv(QUI / "controllo_50.csv", index=False)
    for k, r in enumerate(x.itertuples()):
        s = r.frase; m = GIORNATA.search(s); i = m.start() if m else 0
        print(k, r.nome[:28], "|", r.ora[:10], "->", r.data[:10], "|", s[max(i - 130, 0):i + 190])


if __name__ == "__main__": {"leggi": leggi, "ore": ore, "annunci": annunci, "rinvii": rinvii, "campione": campione}[sys.argv[1]]()
