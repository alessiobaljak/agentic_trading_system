"""Prova 252: il lettore dei testi. Un solo programma per tutti i depositi: dice se c'è un avviso di rimborso di una convertibile dato dalla società,
con quale data di rimborso e quale prezzo di conversione. Uso: python3 -m stock.ricerca.prova_252.lettore  ->  dati/p252/letti.csv (una riga per deposito)."""
import gzip, re
from pathlib import Path
import pandas as pd

D = Path(__file__).parents[1] / "dati" / "p252"

MESI = "January|February|March|April|May|June|July|August|September|October|November|December"
MESI_CORTI = r"(?:Jan|Feb|Mar|Apr|Aug|Sept|Sep|Oct|Nov|Dec)\."
DATA = re.compile(rf"\b({MESI}|{MESI_CORTI})\s*(\d{{1,2}})\s*,\s*(20\d\d)\b")
# verbi con cui la società dice di avere dato (o di dare ora) l'avviso
AVVISO = re.compile(r"(?i)("
    r"\b(issu(?:ed|es|ing)|deliver(?:ed|s|ing)|sent|sends|sending|provided|provides|providing|gave|gives|giving|given|mailed|mails|mailing|distributed|caused)\b(?:[^.;]|\.(?=\d)){0,160}?\b(notices? of (?:\w+ ){0,2}redemption|(?:\w+ )?redemption notices?)"
    r"|\b(notices? of (?:\w+ ){0,2}redemption)\b(?:[^.;]|\.(?=\d)){0,120}?\b(was|were|has been|have been) (issued|delivered|sent|given|provided|mailed|distributed)"
    r"|\b(announc(?:ed|es|ing|ement of))\b(?:[^.;]|\.(?=\d)){0,220}?\b(redemption|redeem|call(?:ed|ing|s)? (?:\w+ ){0,8}?(?:notes|debentures|preferred|stock|shares)(?:[^.;]|\.(?=\d)){0,80}?for redemption|calling)"
    r"|\b(?:has|have|had) (?:irrevocably )?(?:called|elected to redeem|elected to call|exercised (?:its|our) (?:\w+ ){0,3}(?:right|option) to (?:redeem|call))\b"
    r"|\b(?:is|are) (?:hereby )?(?:calling|redeeming)\b"
    r"|\b(?:hereby )?(?:elects|elected) to redeem\b"
    r"|\b(?:hereby )?calls? for (?:\w+ )?redemption\b"
    r"|\bnotice is hereby given\b(?:[^.;]|\.(?=\d)){0,250}?\bredeem"
    r"|\b(?:will|shall) (?:\w+ )?redeem (?:all|\$[\d,.]+|an aggregate|the remaining|[\d,]+ (?:shares|of))"
    r")")
CONDIZIONE = re.compile(r"(?i)\b(if|may|might|in the event|unless|shall (?:state|be|not|have|deliver|give|send|provide|redeem)|would|could|whenever|when|any notice|each notice|each redemption notice|date on which|date that|date the|on which|prior to the date|no later than|not less than|trading day)\b")
CONVERTIBILE = re.compile(r"(?i)convertible|conversion (rate|price|right)")
NUM = r"([\d,]+(?:\.\d+)?)"
SOLDI = r"(?:US)?\$\s?"
PREZZO = [re.compile(x) for x in (
    rf"(?i)conversion price\b[^$.;]{{0,30}}?(?:of|is|equal to|equals|equivalent to|being)\s*(?:currently |approximately |about |roughly )*{SOLDI}{NUM}(?! (?:million|billion))",
    rf"(?i)conversion price\b(?:(?!\$)[^;]){{0,200}}?(?:approximately |of |is |to |equal to )\s*{SOLDI}{NUM}\s*(?:per (?:common )?share|per share of)",
    rf"(?i)(?:initial |current )?conversion price\s*[:\-]?\s*{SOLDI}{NUM}",
    rf"(?i){SOLDI}{NUM}\s*(?:per share )?conversion price",
)]
PAROLE = r"(?:validly )?(?:shares?|of the (?:Company|Corporation)'?s? )"
TASSO = [re.compile(x) for x in (
    # tasso per 1.000 $ di capitale
    rf"(?i){NUM}\s*(?:\(\w+\)\s*)?shares?\b[^;]{{0,120}}?\b(?:per|for each|for every)\s*(?:each )?\$\s?1,000\b",
    rf"(?i)conversion rate\b[^;]{{0,120}}?\b(?:per|for each)\s*\$\s?1,000\b[^;]{{0,120}}?\b(?:is|of|equal to|will be|was)\s*(?:currently |approximately )*{NUM}\s*shares",
    rf"(?i)\$\s?1,000\s*(?:in )?(?:principal|original principal)[^;]{{0,160}}?\b(?:into|equal to|is|of)\s*(?:currently |approximately |up to )*{NUM}\s*(?:\(\w+\)\s*)?shares",
    rf"(?i)conversion rate\b[^;]{{0,60}}?\b(?:is|of|equal to)\s*(?:currently |approximately )*{NUM}\s*(?:shares[^;]{{0,80}}?)?(?:per|for each)\s*\$\s?1,000",
)]
# privilegiate: azioni ordinarie per ogni privilegiata, e valore di liquidazione della privilegiata
PER_PRIV = re.compile(rf"(?i){NUM}\s*(?:\(\w+\)\s*)?shares? of (?:\w+['’]?s? ){{0,4}}?common stock[^;]{{0,100}}?\b(?:per|for each|for every)\s*(?:one )?share of (?:\w+[ %.\d]*){{0,8}}?preferred")
PER_PRIV2 = re.compile(rf"(?i)each (?:\w+ )?share of (?:[\w.%]+ ){{0,8}}?preferred stock[^;]{{0,160}}?\binto\s*(?:approximately )?{NUM}\s*(?:\(\w+\)\s*)?shares")
LIQUIDAZIONE = re.compile(rf"(?i)liquidation (?:preference|value|amount)(?: of)?\s*(?:of |is |equal to )?\$\s?{NUM}|{SOLDI}{NUM}\s*(?:per share )?liquidation (?:preference|value)")


def numero(s):
    try: return float(s.replace(",", ""))
    except ValueError: return 0.0


def frase_prima(t, i):
    """Il pezzo di frase prima del punto i."""
    p = t[max(0, i - 260):i]
    k = max(p.rfind(". "), p.rfind("; "), p.rfind("\n"))
    return p[k + 1:]


def ancore(t):
    for m in AVVISO.finditer(t):
        prima = frase_prima(t, m.start())
        dentro = m.group(0)
        if CONDIZIONE.search(prima) or re.search(r"(?i)\b(if|may|shall state|in the event|would)\b", dentro):
            continue
        if re.search(r"(?i)\b(after|upon|following|until|prior to|before|in connection with)\s+(?:the |we |our |the company |any |a )?(?:has |have )?$", prima) or re.search(r"(?i)\b(after|once) (?:we|the company) (?:has |have )?$", prima):
            continue
        yield m


def date_rimborso(t, m, giorno):
    """La data di rimborso vicina all'avviso: fra 10 e 90 giorni dal deposito."""
    a, b = max(0, m.start() - 500), min(len(t), m.end() + 1800)
    pez = t[a:b]; R = []
    for x in DATA.finditer(pez):
        try: d = pd.Timestamp(f"{x.group(1)[:3]} {x.group(2)}, {x.group(3)}")
        except ValueError: continue
        if not 10 <= (d - giorno).days <= 90: continue
        attorno = pez[max(0, x.start() - 200):x.start()]; dopo = pez[x.end():x.end() + 80]
        if re.search(r"(?i)redemption date\W{0,6}(?:of|is|will be|shall be|to be)?\W{0,30}$|redemption date\b[^.]{0,60}$|\bredeem(?:ed|s)?\b(?:[^.]|\.(?=\d)){0,220}\b(?:on|as of)\s*(?:\w+day,? )?$|\bredemption\b(?:[^.]|\.(?=\d)){0,160}\bon\s*(?:\w+day,? )?$", attorno) or re.match(r'(?i)\W{0,6}\(?\s*(?:such date,?\s*)?(?:the\s*)?"?\s*redemption date|,?\s*will be redeemed', dopo):
            forte = bool(re.search(r"(?i)redemption date\W{0,30}$", attorno) or re.match(r'(?i)\W{0,6}\(\s*(?:the\s*)?"?\s*(?:\w+ )?redemption date', dopo))
            R.append((0 if forte else 1, abs(a + x.start() - m.end()), d))
    return min(R)[2] if R else None


def prezzo_conversione(t, i):
    """(prezzo, modo) con il numero più vicino all'avviso; prima il tasso per 1.000 $, poi il prezzo scritto, poi le privilegiate."""
    T, P = [], []
    for r in TASSO:
        for x in r.finditer(t):
            v = numero(x.group(1))
            if 1 < v < 1000: T.append((abs(x.start() - i), 1000 / v))
    for r in PREZZO:
        for x in r.finditer(t):
            v = numero(x.group(1))
            if 0.5 < v < 3000: P.append((abs(x.start() - i), v))
    if not T and ("$1,000" in t or "Convertible Notes" in t):                                     # «the current conversion rate is 58.3324», senza «per $1,000» nella stessa frase
        for x in re.finditer(r"(?i)conversion rate\b[^.;$]{0,60}?\b(?:is|of|equals)\s*(?:currently )?(\d{1,3}\.\d{3,6})\b", t):
            v = float(x.group(1))
            if 1 < v < 1000: T.append((abs(x.start() - i), 1000 / v))
    if T:
        return min(T)[1], "tasso per 1000"
    if P:
        return min(P)[1], "prezzo scritto"
    liq = [numero(g) for x in LIQUIDAZIONE.finditer(t) for g in x.groups() if g]
    n = [(abs(x.start() - i), numero(x.group(1))) for r in (PER_PRIV, PER_PRIV2) for x in r.finditer(t)]
    n = [(d, v) for d, v in n if 0.01 < v < 1000]
    if n and liq:
        return max(set(liq), key=liq.count) / min(n)[1], "privilegiata"
    return None, ""


def leggi_testo(t, giorno):
    """Rende (stato, data di rimborso, prezzo, modo, posizione). stato: nessun avviso / non convertibile / senza data / senza prezzo / avviso."""
    t = re.sub(r"\s+", " ", t)
    A = list(ancore(t))
    if not A: return ("nessun avviso", None, None, "", None)
    C = [m for m in A if CONVERTIBILE.search(t[max(0, m.start() - 2500):m.end() + 1500])]
    C = [m for m in C if not re.search(r"(?i)\bwarrants?\b", m.group(0))]
    if not C: return ("non convertibile", None, None, "", A[0].start())
    for m in C:
        d = date_rimborso(t, m, giorno)
        if d is None: continue
        p, modo = prezzo_conversione(t, m.start())
        return ("avviso" if p else "senza prezzo", d, p, modo, m.start())
    return ("senza data", None, None, "", C[0].start())


ORDINE = ["avviso", "senza prezzo", "senza data", "non convertibile", "nessun avviso"]


def main():
    d = pd.read_csv(D / "trovati.csv")
    R = []
    for acc, g in d.groupby("acc", sort=False):
        giorno = pd.Timestamp(g.data.iloc[0]); testi = {}
        for f in sorted((D / "testi").glob(f"{acc}__*.gz")):
            with gzip.open(f, "rt", encoding="utf-8") as h:
                testi[f.name.split("__", 1)[1][:-7]] = h.read()
        esiti = [(leggi_testo(t, giorno), n) for n, t in testi.items()]
        if not esiti:
            continue
        (stato, dr, p, modo, pos), nome = min(esiti, key=lambda e: ORDINE.index(e[0][0]))
        if stato == "senza prezzo":                                # il prezzo può stare in un altro allegato dello stesso deposito
            for n, t in testi.items():
                p2, modo2 = prezzo_conversione(re.sub(r"\s+", " ", t), 0)
                if p2: stato, p, modo = "avviso", p2, modo2 + " (altro allegato)"; break
        x = g.iloc[0]
        R.append(dict(acc=acc, cik=x.cik, nome=x.nome, data=x.data, form=x.form, stato=stato, rimborso=None if dr is None else str(dr.date()), prezzo_conv=None if p is None else round(p, 4),
                      modo=modo, documento=nome, posizione=pos, frase=x.frase, documenti=len(testi)))
    out = pd.DataFrame(R)
    out.to_csv(D / "letti.csv", index=False)
    print("depositi letti", len(out), out.stato.value_counts().to_dict())


if __name__ == "__main__":
    main()
