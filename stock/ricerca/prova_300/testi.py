"""Il testo delle lettere degli scambi candidati: si salvano solo i segni (oggetto 10-K/10-Q, tema dei ricavi, codice di settore), mai il testo. Riparte da dove era.
tema(): ricerca a testo intero della SEC (lettere che contengono le tre frasi), per trimestre di data della lettera. lettere(): si leggono le risposte dello scambio finché l'oggetto dice 10-K o 10-Q (al massimo 4)."""
import binascii, csv, html, re, subprocess, sys, time
from pathlib import Path
import pandas as pd
from sec import prendi
from candidati import candidati, P

TEMA = re.compile(r"revenue\s+recognition|ASC\s*(?:Topic\s*)?(?:605|606)\b", re.I)
ANNUALE = re.compile(r"\b10\s?-\s?[KQ](?:\b|SB|/A|T\b)", re.I)
FRASI = ['"revenue recognition"', '"ASC 605"', '"ASC 606"', '"ASC Topic 605"', '"ASC Topic 606"']


def tema(frasi=FRASI[:3]):
    F, L = P / "tema.csv", P / "tema_fatti.csv"
    fatti = set(L.read_text().split("\n")) if L.exists() else set()
    periodi = [(f"{a}-01-01", f"{a}-12-31") for a in range(2001, 2015)] + [(f"{q.start_time:%Y-%m-%d}", f"{q.end_time:%Y-%m-%d}") for q in pd.period_range("2015Q1", "2024Q4", freq="Q")]
    for frase in frasi:
        for a, b in periodi:
            k = f"{frase}|{a}"
            if k in fatti:
                continue
            da = 0; tot = None; presi = []
            while tot is None or da < tot:
                r = prendi("https://efts.sec.gov/LATEST/search-index", params={"q": frase, "forms": "CORRESP,UPLOAD", "dateRange": "custom", "startdt": a, "enddt": b, "from": da})
                h = r.json()["hits"]; tot = h["total"]["value"]
                if tot >= 10000:
                    raise RuntimeError(f"troppi risultati per un periodo solo: {k}")
                presi += [(x["_source"]["adsh"], x["_source"]["file_date"], x["_source"]["form"]) for x in h["hits"]]
                if not h["hits"]:
                    break
                da += len(h["hits"])
            with open(F, "a", newline="") as f:
                csv.writer(f).writerows([(*p, frase) for p in presi])
            with open(L, "a") as f:
                f.write(k + "\n")
    print("tema finito", len(pd.read_csv(F, header=None)[0].unique()), "documenti")


def testo_di(grezzo):
    """Il testo di tutti i documenti di un deposito (pagine web, testo, PDF)."""
    pezzi = []
    for doc in re.findall(r"<DOCUMENT>(.*?)</DOCUMENT>", grezzo, re.S):
        nome = re.search(r"<FILENAME>(\S+)", doc); nome = nome.group(1).lower() if nome else ""
        if nome.endswith((".jpg", ".gif", ".png", ".xlsx", ".zip")):
            continue
        uu = re.search(r"^begin \d{3} .*?\n(.*?)^end\s*$", doc, re.S | re.M)
        if uu:
            if not nome.endswith(".pdf"):
                continue
            dati = bytearray()
            for riga in uu.group(1).splitlines():
                if not riga:
                    continue
                try:
                    dati += binascii.a2b_uu(riga)
                except binascii.Error:
                    n = (((ord(riga[0]) - 32) & 63) * 4 + 5) // 3
                    dati += binascii.a2b_uu(riga[:n])
            q = subprocess.run(["pdftotext", "-q", "-", "-"], input=bytes(dati), capture_output=True, timeout=120)
            pezzi.append(q.stdout.decode("utf-8", "replace"))
        else:
            t = re.sub(r"(?is)<(style|script)\b.*?</\1>", " ", doc.split("<TEXT>", 1)[-1])
            t = re.sub(r"(?i)</(p|div|tr|h\d)>|<br\s*/?>", "\n", t)
            pezzi.append(html.unescape(re.sub(r"<[^>]+>", "", t)))
    t = "\n".join(pezzi)
    t = t.translate({0xa0: " ", 0x2010: "-", 0x2011: "-", 0x2012: "-", 0x2013: "-", 0x2014: "-", 0x2212: "-", 0x2002: " ", 0x2003: " ", 0x2009: " ", 0xad: None, 0x200b: None})
    return re.sub(r"\s+", " ", t)


def oggetto(t):
    m = re.search(r"\bR[Ee]\s?:", t[:12000])
    if not m:
        return t[:3000]
    pezzo = t[m.start():m.start() + 1500]
    d = re.search(r"\bDear\b|Ladies and Gentlemen", pezzo, re.I)
    return pezzo[:d.start()] if d else pezzo


def leggi(file):
    r = prendi("https://www.sec.gov/Archives/" + file, tentativi=3, timeout=45)
    if r is None:
        return dict(annuale=0, tema=0, sic="", lungo=-1)
    g = r.text
    t = testo_di(g)
    sic = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:[^\n]*\[(\d{4})\]", g[:5000])
    return dict(annuale=int(bool(ANNUALE.search(oggetto(t)))), tema=int(bool(TEMA.search(t))), sic=sic.group(1) if sic else "", lungo=len(t))


def lettere(minuti=110):
    e, _, c = candidati()
    c.to_csv(P / "candidati.csv", index=False)
    F = P / "lettere.csv"
    letti = {}
    if F.exists():
        letti = {r["file"]: r for r in csv.DictReader(open(F))}
    per = {k: x.sort_values(["scritta", "file"]) for k, x in e[e.sc.isin(c.sc)].groupby("sc")}
    nuovo = not F.exists()
    mancati = set()
    t0 = time.time(); fatti = 0
    with open(F, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["sc", "file", "modulo", "annuale", "tema", "sic", "lungo"])
        if nuovo:
            w.writeheader()
        for sc in c.sort_values("giorno").sc:
            x = per[sc]
            docs = x[x.modulo == "CORRESP"]
            docs = docs.head(4) if len(docs) else x[x.modulo == "UPLOAD"].head(2)
            for r in docs.itertuples():
                v = letti.get(r.file)
                if v is None:
                    if time.time() - t0 > minuti * 60:
                        print("interrotto a tempo: scambi fatti", fatti, "su", len(c)); return
                    try:
                        v = dict(sc=sc, file=r.file, modulo=r.modulo, **leggi(r.file))
                    except RuntimeError:                   # si salta e si riprova al giro dopo
                        mancati.add(r.file); continue
                    w.writerow(v); f.flush(); letti[r.file] = v
                if int(v["annuale"]):
                    break
            fatti += 1
    print("lettere finite: scambi", fatti, "documenti", len(letti), "mancati", len(mancati))


if __name__ == "__main__":
    m = float(sys.argv[1]) if len(sys.argv) > 1 else 110
    for _ in range(3):
        try:
            tema(); break
        except RuntimeError as errore:
            print("ricerca a testo intero:", errore); time.sleep(60)
    fine = time.time() + m * 60
    while (resta := (fine - time.time()) / 60) > 0:
        try:
            lettere(resta); break
        except RuntimeError as errore:            # la SEC ogni tanto non risponde per qualche minuto: si riprende da dove si era
            print("lettere:", errore, flush=True); time.sleep(120)
    tema(FRASI)
