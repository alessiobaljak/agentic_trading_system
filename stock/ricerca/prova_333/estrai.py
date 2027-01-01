"""Prova 333: dal testo di un DEF 14A la data di registrazione («record date»), la data dell'assemblea e se è l'assemblea annuale."""
import re
import pandas as pd

MESI = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
M = r"(?:January|February|March|April|May|June|July|August|September|October|November|December|Jan\.|Feb\.|Mar\.|Apr\.|Aug\.|Sept\.|Sep\.|Oct\.|Nov\.|Dec\.)"
DATA = re.compile(rf"\b({M})\s*(\d{{1,2}})\s*(?:st|nd|rd|th)?\s*(?:,\s*|\s+)(20\d\d)\b|\b(\d{{1,2}})(?:st|nd|rd|th)?\s+(?:day of\s+)?({M}),?\s+(20\d\d)\b|\b(\d{{1,2}})/(\d{{1,2}})/((?:20)?[12]\d)\b"
                  rf"|\b({M})\s*(\d{{1,2}})(?:st|nd|rd|th)?\b(?!\s*,?\s*\d)", re.I)
CHIAVI = re.compile(r"(?i)record\s+date|of\s+record|close\s+of\s+business\s+on|record\s+(?:as\s+of|at|on)\b|record\s+holders")


def date_in(t, deposito):
    """(inizio, fine, data) di ogni data scritta nel testo; senza anno vale l'anno più vicino prima del deposito."""
    for m in DATA.finditer(t):
        g = m.groups()
        try:
            if g[0]: d = pd.Timestamp(int(g[2]), MESI[g[0][:3].lower()], int(g[1]))
            elif g[3]: d = pd.Timestamp(int(g[5]), MESI[g[4][:3].lower()], int(g[3]))
            elif g[6]: d = pd.Timestamp(int(g[8]) % 100 + 2000, int(g[6]), int(g[7]))
            else:
                d = pd.Timestamp(deposito.year, MESI[g[9][:3].lower()], int(g[10]))
                if d > deposito + pd.Timedelta(20, "D"): d = d - pd.DateOffset(years=1)
        except (ValueError, KeyError):
            continue
        yield m.start(), m.end(), d


def ritagli(t):
    zone = []
    for m in CHIAVI.finditer(t):
        a, b = max(0, m.start() - 220), m.end() + 220
        if zone and a <= zone[-1][1]: zone[-1][1] = max(zone[-1][1], b)
        else: zone.append([a, b])
        if len(zone) > 25: break
    return " || ".join(t[a:b] for a, b in zone)[:12000]


def assemblea(testa):
    m = re.search(r"CONFORMED PERIOD OF REPORT:\s*(20\d{6})", testa)
    return pd.to_datetime(m.group(1), format="%Y%m%d", errors="coerce") if m else pd.NaT


def record(testo, testa, deposito):
    """(data, punti) oppure (NaT, 0)."""
    riunione = assemblea(testa); voti = {}
    for z in testo.split(" || "):
        for a, b, d in date_in(z, deposito):
            if not -80 <= (d - deposito).days <= 20: continue
            if pd.notna(riunione) and riunione > deposito and not 5 <= (riunione - d).days <= 90: continue
            prima = z[max(0, a - 140):a].lower(); dopo = z[b:b + 90].lower()
            p = 0
            if re.search(r"(holders?|owners|members|shareowners)(\s+of\s+[\w\s]{0,30}?(stock|shares))?\s+of\s+record\b[^.;]{0,90}$", prima): p += 5
            if re.search(r"of\s+record\s+(as\s+of|at|on)\s+[^.;]{0,60}$", prima): p += 3
            if re.search(r"record\s+date\b[^.;]{0,100}$", prima): p += 4
            if re.search(r"^[^.;]{0,20}?(\(|,)?\s*(is\s+|as\s+|was\s+)?(the\s+|our\s+)?[\"“']?\s*(the\s+)?record\s+date", dopo): p += 5
            if re.search(r"(fixed|set|established|selected|determined|chosen)\s+[^.;]{0,50}$", prima) and "record" in dopo: p += 3
            if re.search(r"close\s+of\s+business\s+(on\s+)?[^.;]{0,30}$", prima): p += 2
            if re.search(r"^[^.]{0,60}(record|entitled\s+to\s+(notice|vote))", dopo): p += 1
            if re.search(r"(mailed|mailing|proxy statement|dividend|beneficial(ly)? own|outstanding as of)[^.;]{0,60}$", prima) and p < 5: p -= 2
            if re.search(r"(to be held|will be held|meeting on|received by|no later than|before)\s+[^.;]{0,30}$", prima): p -= 4
            if p > 0: voti[d] = voti.get(d, 0) + p
    if not voti: return pd.NaT, 0
    d = max(voti, key=lambda x: (voti[x], -abs((deposito - x).days - 10)))
    return (d, voti[d]) if voti[d] >= 3 else (pd.NaT, 0)
