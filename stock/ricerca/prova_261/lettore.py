"""Prova 261: le regole di lettura del testo. Dai testi in dati/p261/testi agli eventi (un deposito, con l'importo), poi il primo ogni 90 giorni.
Uso: python3 -m stock.ricerca.prova_261.lettore [seme]  ->  dati/p261/letti.csv e, per il controllo a mano, campione.txt (50 eventi a caso)"""
import gzip, re, sys
from pathlib import Path
import numpy as np, pandas as pd

Q = Path(__file__).parent; D = Q.parent / "dati" / "p261"; T = D / "testi"

FRASE = re.compile(r"(?i)accelerated\s+share\s+repurchase")
VERBO = re.compile(r"(?i)\bentered\s+into\b|\bwill\s+enter\s+into\b|\bintends\s+to\s+enter\s+into\b|\bexecuted\b|\bto\s+repurchase\b.{0,200}?\bunder\s+an\s+accelerated\b")
ESCLUDE = re.compile(r"(?i)\bcompletion\b|\bcompleted\b|\bfinal\s+settlement\b|\bpreviously[\s-]+announced\b")
IMPORTO = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)(?:\s*(billion|million)\b)?", re.I)
PER_AZIONE = re.compile(r"(?i)^\W{0,3}(per|a)\s+(share|common\s+share)|^\s*(par|per)\b")
PROGRAMMA = re.compile(r"(?i)^\s*(of\s+)?(share|stock|common\s+stock)?[\s-]*(re)?(purchase|buyback)[\s-]+(program|authorization|plan)|^\s*(share\s+|stock\s+)?authorization|^\s*(remaining|authorized)")
AUTORIZZATO = re.compile(r"(?i)\b(authoriz\w+|remaining|remains|available)\b([^\w.;•]+[\w$,]+(\.\d+)?){0,6}[^\w.;•]*$")
ABBR = re.compile(r"\b(Inc|Co|Corp|Ltd|No|Mr|Ms|Mrs|Dr|St|Jr|Sr|approx|U\.S|N\.A|L\.P|p\.m|a\.m|Jan|Feb|Aug|Sept|Sep|Oct|Nov|Dec)\.")

# Correzioni dopo il primo controllo a mano (27 corretti su 50), decise il 30 dicembre 2026 alle 23:25 UTC, prima di ogni rendimento:
# solo 8-K e allegati 99; importo entro 400 caratteri dalla frase; l'autorizzazione esclude solo nello stesso pezzo di frase;
# fuori gli accordi con tutte le date più vecchie di 20 giorni e i racconti di un periodo chiuso senza parole al futuro.
MESI = dict(january=1, february=2, march=3, april=4, may=5, june=6, july=7, august=8, september=9, october=10, november=11, december=12,
            jan=1, feb=2, mar=3, apr=4, jun=6, jul=7, aug=8, sept=9, sep=9, oct=10, nov=11, dec=12)
NOMI = r"(January|February|March|April|May|June|July|August|September|October|November|December|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\b\.?"
GIORNO = re.compile(NOMI + r"\s+(\d{1,2})(?!\d)(?:\s*,?\s*(\d{4}))?")
MESE = re.compile(r"(?:\b(?:[Ii]n|[Dd]uring|[Ss]ince)\s+" + NOMI + r"(?:\s+(?:of\s+)?(\d{4}))?(?!\s*\d))|(?:" + NOMI + r"\s+(\d{4}))")
FUTURO = re.compile(r"(?i)\bwill\s+enter\b|\bintends?\s+to\s+enter\b|\bexpects?\b|\bto\s+be\s+executed\b|\bplans\s+to\s+enter\b")
PERIODO = re.compile(r"(?i)\bduring\s+(the|its)\s+(\w+\s+){0,2}?(quarter|year|period)\b|\bin\s+(the|its)\s+(first|second|third|fourth)\s+(fiscal\s+)?quarter\b|\bat\s+year[\s-]+end\b|\byear[\s-]+to[\s-]+date\b|\bduring\s+the\s+(three|six|nine|twelve)\s+months\b")


def date_scritte(fin, dep):
    R = []

    def data(a, m, g):
        try:
            return pd.Timestamp(a, m, g)
        except ValueError:
            return None

    for m in GIORNO.finditer(fin):
        mese, g = MESI[m.group(1).lower()], int(m.group(2))
        x = data(int(m.group(3)) if m.group(3) else dep.year, mese, g)
        if x is not None and not m.group(3) and (x - dep).days > 45:
            x = data(dep.year - 1, mese, g)
        R.append(x)
    for m in MESE.finditer(fin):
        nome = m.group(1) or m.group(3); anno = m.group(2) or m.group(4)
        mese = MESI[nome.lower()]
        a = int(anno) if anno else dep.year - (mese > dep.month)
        R.append(pd.Timestamp(a, mese, 1) + pd.offsets.MonthEnd(0))
    return [x for x in R if x is not None and (x - dep).days <= 45]


def vecchia(fin, dep):
    d = date_scritte(fin, dep)
    if d and (dep - max(d)).days > 20:
        return "accordo vecchio"
    if PERIODO.search(fin) and not FUTURO.search(fin):
        return "racconto di un periodo chiuso"
    return ""


def frasi(testo):
    s = re.sub(r"\s+", " ", testo)
    s = re.sub(r"(\$\s?\d[\d,]*)\s\.(\d)", r"\1.\2", s)
    s = ABBR.sub(lambda m: m.group(1).replace(".", "\x00") + "\x00", s)
    return [x.replace("\x00", ".") for x in re.split(r"(?<=[.!?])[\"']?\s+(?=[A-Z\"'(•$])", s)]


def valore(m):
    v = float(m.group(1).replace(",", ""))
    u = (m.group(2) or "").lower()
    return v * (1e9 if u == "billion" else 1e6 if u == "million" else 1)


def importo(finestra, inizio_centro, fine_centro):
    """L'importo più vicino alla frase cercata; prima quelli nella stessa frase."""
    posti = [m.start() for m in FRASE.finditer(finestra) if inizio_centro <= m.start() < fine_centro]
    buoni = []
    for m in IMPORTO.finditer(finestra):
        v = valore(m)
        if v < 1e6 or v > 1e11:
            continue
        dopo, prima = finestra[m.end():m.end() + 70], finestra[max(0, m.start() - 80):m.start()]
        if PER_AZIONE.search(dopo) or PROGRAMMA.search(dopo) or AUTORIZZATO.search(prima):
            continue
        fuori = not inizio_centro <= m.start() < fine_centro
        dist = min(abs(m.start() - p) for p in posti)
        if dist > 400:
            continue
        buoni.append((fuori, dist, v))
    return min(buoni) if buoni else None


def leggi(testo, dep):
    """Rende (distanza, importo, finestra) della finestra buona migliore, o None; e il motivo dello scarto."""
    F = frasi(testo); buoni = []; motivi = set()
    for i, f in enumerate(F):
        if not FRASE.search(f):
            continue
        prima, centro, dopo = (F[i - 1] if i else ""), f, (F[i + 1] if i + 1 < len(F) else "")
        prima, dopo = prima[-1500:], dopo[:1500]
        centro_c = centro if len(centro) <= 3000 else centro[max(0, FRASE.search(centro).start() - 1500):FRASE.search(centro).start() + 1500]
        fin = prima + " " + centro_c + " " + dopo
        a = len(prima) + 1; b = a + len(centro_c)
        if not VERBO.search(fin):
            motivi.add("senza verbo"); continue
        if ESCLUDE.search(fin):
            motivi.add("parola che esclude"); continue
        v = vecchia(fin, dep)
        if v:
            motivi.add(v); continue
        z = importo(fin, a, b)
        if z is None:
            motivi.add("senza importo"); continue
        buoni.append((z[0], z[1], z[2], fin))
    if buoni:
        return min(buoni, key=lambda x: x[:2]), ""
    return None, "; ".join(sorted(motivi)) or "frase assente"


def eventi():
    d = pd.read_csv(D / "trovati.csv")
    R = []
    for acc, g in d.groupby("acc", sort=False):
        migliori, motivi = [], []
        for x in g.itertuples():
            tipo = str(x.tipo).upper()
            if not (tipo.startswith("8-K") or tipo.startswith("EX-99")):
                motivi.append("allegato legale"); continue
            with gzip.open(T / f"{x.acc}__{x.documento}.txt.gz", "rt", encoding="utf-8") as h:
                z, m = leggi(h.read(), pd.Timestamp(x.data))
            if z:
                migliori.append((z[0], z[1], z[2], z[3], x.documento))
            else:
                motivi.append(m)
        x = g.iloc[0]
        r = dict(acc=acc, cik=x.cik, societa=x.nome, data=x.data, modulo=x.form, voci=x.voci if isinstance(x.voci, str) else "", documento=x.documento,
                 importo=np.nan, finestra="", evento=False, motivo="; ".join(sorted(set(motivi))))
        if migliori:
            b = min(migliori, key=lambda z: z[:2])
            r.update(evento=True, importo=b[2], finestra=b[3], documento=b[4], motivo="")
        R.append(r)
    E = pd.DataFrame(R)
    E["data"] = pd.to_datetime(E.data)
    E = E.sort_values(["data", "acc"]).reset_index(drop=True)
    ultimo, primo = {}, []
    for x in E.itertuples():
        if not x.evento:
            primo.append(False); continue
        u = ultimo.get(x.cik)
        primo.append(u is None or (x.data - u).days > 90)
        ultimo[x.cik] = x.data
    E["primo"] = primo
    return E


def main():
    E = eventi()
    E.to_csv(D / "letti.csv", index=False)
    v = E[E.primo & (E.data >= "2016-01-01")]
    seme = int(sys.argv[1]) if len(sys.argv) > 1 else 261
    visti = set(pd.read_csv(Q / "controllo_a_mano.csv").acc) if seme != 261 else set()          # «altri 50»: non i già letti
    c = v[~v.acc.isin(visti)]; c = c.sample(min(50, len(c)), random_state=seme).sort_values("data")
    with open(D / "campione.txt", "w", encoding="utf-8") as h:
        for n, x in enumerate(c.itertuples(), 1):
            h.write(f"=== {n} | {x.data.date()} | {x.societa[:60]} | voci {x.voci} | {x.acc} | {x.documento}\nIMPORTO {x.importo / 1e6:,.1f} milioni\n{x.finestra[:1100]}\n")
    c[["data", "societa", "acc", "documento", "importo"]].to_csv(D / "campione.csv", index=False)
    print("depositi", len(E), "con evento", int(E.evento.sum()), "primi 2016-2024", len(v), v.data.dt.year.value_counts().sort_index().to_dict())
    print("scarti", E[~E.evento].motivo.value_counts().head(6).to_dict())


if __name__ == "__main__":
    main()
