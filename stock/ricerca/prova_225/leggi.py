"""Prova 225: legge le date PDUFA dai tratti di testo scaricati. Nessun prezzo. Uso: python3 -m stock.ricerca.prova_225.leggi"""
import gzip, json, re
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
D = QUI.parent / "dati" / "p225"
MESI = "January|February|March|April|May|June|July|August|September|October|November|December|Jan\\.|Feb\\.|Mar\\.|Apr\\.|Aug\\.|Sept?\\.|Oct\\.|Nov\\.|Dec\\."
DATA = re.compile(r"\b(?:(?P<m>" + MESI + r") ?(?P<d>\d{1,2})(?:st|nd|rd|th)?(?!\d)(?:,? (?P<y>20\d\d))?|(?P<d2>\d{1,2}) (?P<m2>" + MESI + r") (?P<y2>20\d\d))", re.I)
CHIAVE = re.compile(r"PDUFA|Prescription Drug User Fee|goal date|target action date|action due date", re.I)
FINE_FRASE = re.compile(r"(?<!U\.S)(?<!\bU)(?<!Inc)(?<!\bDr)(?<!\bMr)(?<!No)(?<!Act)[.!?] (?=[A-Z\"\u201c])|[;\u2022]")
NO = re.compile(r"advisory|committee|webcast|conference|\bcall\b|meeting", re.I)
DOPO = re.compile(r"^[\s,\)\-:|]*(?:\(?(?:as|is|was|will be|represents)\)? )?(?:under )?(?:(?:the|its|a|an|our) )?(?:(?:new|revised|assigned|target|targeted|expected|currently|current|scheduled|anticipated|upcoming|FDA(?:'s|\u2019s)?) )*(?:PDUFA|Prescription Drug User Fee|target action|goal date|user fee|action date|action due date)"
                  r"|^[\s,\-:]*(?:(?!and |with |has |set |the )[\w\-\u00ae\u2122]+ ){1,2}PDUFA (?:goal|action|target|date)", re.I)
ESTESA = re.compile(r"extend|extension|\bnew (?:PDUFA|goal|target|user fee|action)|revised|updated (?:PDUFA|goal|target)", re.I)


def date_di(pezzo, deposito):
    """Rende [(data, estesa, tratto)] per un tratto di testo di un deposito del giorno `deposito`."""
    trovate = list(DATA.finditer(pezzo)); chiavi = list(CHIAVE.finditer(pezzo)); fuori = []; vecchie = set()
    for i, m in enumerate(trovate):
        mese = (m["m"] or m["m2"]).lower()[:3]; giorno = int(m["d"] or m["d2"]); anno = m["y"] or m["y2"]
        try:
            n = "jan feb mar apr may jun jul aug sep oct nov dec".split().index(mese) + 1
            if anno: g = pd.Timestamp(int(anno), n, giorno)
            else:
                g = pd.Timestamp(deposito.year, n, giorno)
                if g <= deposito: g = pd.Timestamp(deposito.year + 1, n, giorno)
        except ValueError: continue
        ok = False
        prima = [k for k in chiavi if k.end() <= m.start() and m.start() - k.end() <= 170]
        if prima:
            tra = pezzo[prima[-1].end():m.start()]
            if not FINE_FRASE.search(tra) and not NO.search(tra):
                altre = [x for x in trovate[:i] if x.start() >= prima[-1].end()]
                if not altre: ok = True
                elif len(altre) == 1 and re.search(r"\bfrom\b", pezzo[prima[-1].end():altre[0].start()], re.I) and re.match(r"^,? (?:to|until) ", pezzo[altre[0].end():m.start()]):
                    ok = True; vecchie.add(altre[0].start())                 # «from A to B»: vale B
        if not ok and DOPO.match(pezzo[m.end():m.end() + 90]): ok = True
        if ok and deposito < g <= deposito + pd.Timedelta(450, "D"):
            a = max(m.start() - 220, 0)
            fuori.append((m.start(), g, bool(ESTESA.search(pezzo[a:m.end() + 60])), pezzo[a:m.end() + 120]))
    return [(g, e, t) for p, g, e, t in fuori if p not in vecchie]


def leggi():
    e = pd.read_csv(D / "ricerca.csv", parse_dates=["data"]).set_index("id"); R = []; n = 0
    with gzip.open(D / "documenti.jsonl.gz", "rt") as f:
        for x in f:
            y = json.loads(x)
            if y["stato"] != "ok": continue
            n += 1; r = e.loc[y["id"]]
            for p in y["pezzi"]:
                for g, est, t in date_di(p, r.data):
                    R.append(dict(id=y["id"], acc=y["id"].split(":")[0], cik=int(r.cik), nome=r.nome, deposito=r.data, data=g, estesa=est, tratto=t))
    d = pd.DataFrame(R)
    d = d.groupby(["acc", "cik", "data"], as_index=False).agg(id=("id", "first"), nome=("nome", "first"), deposito=("deposito", "first"), estesa=("estesa", "max"), tratto=("tratto", "first"))
    return d, n


if __name__ == "__main__":
    d, n = leggi(); d.to_csv(D / "date_lette.csv", index=False)
    print("documenti letti", n, "con data", d.id.nunique(), "coppie deposito-data", len(d), "societa'", d.cik.nunique(), "coppie societa'-data", len(d.drop_duplicates(["cik", "data"])))
