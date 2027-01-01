"""Prova 319: il filtro del paragrafo. La frase deve stare in un paragrafo che nomina la SEC, con la società stessa come destinataria, e non chiuso."""
import html, re

FRASE = re.compile(r"received a subpoena|issued a subpoena|formal order of investigation", re.I)
SEC = re.compile(r"\bSEC\b|(?i:securities and exchange commission|division of enforcement)|\b[Tt]he Commission\b")
CHIUSA = re.compile(r"no further action|(closed|terminated|concluded) (its|the|this|that) [\w\- ]{0,30}?(investigation|inquiry)|"
                    r"(investigation|inquiry|matter) [^.]{0,60}?(has been|was|had been|is now) (closed|terminated|concluded)|not intend(ed|s)? to recommend", re.I)
ALTRI = re.compile(r"Department of Justice|\bDOJ\b|Attorney'?’?s? Office|U\.?S\.? Attorney|United States Attorney|grand jury|Attorney General|Trade Commission|\bFTC\b|"
                   r"Futures Trading|\bCFTC\b|Utilit\w+ Commission|Department of \w+|Inspector General|FINRA")
IPOTESI = re.compile(r"\b(if|If|may|might|could|would|should|Should|whether|Whether)\b[^.;]{0,70}$")
NON_SOCIETA = r"(?!['’]s? (former |then |current )?(chief|officer|director|employee|auditor|independent|customer|client|supplier|ceo|cfo|chairman|founder))"


def pulisci(testo):
    """Testo a paragrafi (uno per riga)."""
    t = re.sub(r"(?is)<(script|style|ix:header)\b.*?</\1>", " ", testo)
    if re.search(r"(?i)<(p|div|br|html)\b", t):
        t = re.sub(r"[\r\n]+", " ", t)
        t = re.sub(r"(?i)</(p|div|li|h\d|tr)>|<br\s*/?>|<(p|div|li|h\d|tr)\b[^>]*>", "\n", t)
        t = re.sub(r"(?i)</?(td|table)\b[^>]*>", " ", t)
    else:
        t = re.sub(r"(?<!\n)\n(?!\s*\n)", " ", t.replace("\r", ""))
    t = html.unescape(re.sub(r"<[^>]+>", "", t))
    t = re.sub(r"[^\S\n]+", " ", t.replace("\xa0", " "))
    return [x.strip() for x in t.split("\n") if x.strip()]


def frasi_di(p):
    q = re.sub(r"\b(U\.S|Inc|Co|Corp|Ltd|No|Mr|Ms|Dr|L\.P|N\.V|St|Jr)\.", lambda m: m.group(1).replace(".", "") + "§", p)
    return re.split(r"(?<=[.!?])[\"”]? +(?=[A-Z(\"“])", q)


SENZA = re.compile(r"\s*(for\b|seeking|requesting|calling|requiring|in connection|relating|related|regarding|concerning|asking|\.|$)")


def soggetto(nomi):
    s = [r"[Ww]e", r"(?:[Tt]he )?[Cc]ompany", r"[Tt]he (?:Corporation|Registrant|Partnership|Bank|Firm|Trust)"] + [re.escape(n) for n in nomi]
    return r"\b(?:" + "|".join(s) + r")\b" + NON_SOCIETA


def nostra(frase, par, nomi):
    """La società è la destinataria nella frase con le parole cercate?"""
    S = soggetto(nomi); O = r"(?:\bus\b|" + S + ")"
    for m in FRASE.finditer(frase):
        if IPOTESI.search(frase[:m.start()]): continue
        k = m.group(0).lower(); prima, dopo = frase[:m.end()], frase[m.end():]
        if k == "received a subpoena":
            if re.search(S + r"[^;]{0,200}?(?i:received a subpoena)$", prima): return True
        elif k == "issued a subpoena":
            if re.match(r"[^;]{0,120}?\b(to|from|of) " + O, dopo) or re.search(S + r"[^;]{0,60}?(was|were|been) issued a subpoena$", prima): return True
            # «the SEC issued a subpoena seeking ...» senza destinatario scritto, in un paragrafo che parla della società
            if (re.search(r"SEC\b|Securities and Exchange Commission|Division|[Ss]taff|the Commission", prima) and SENZA.match(dopo)
                    and re.search(r"\b(?:us|we|our|We|Our)\b|" + S, par)): return True
        else:
            if re.search(r"\bus\b|" + S, frase): return True
            if re.search(r"(?:" + S + r")[^.]{0,120}?(received|informed|learned|notified|advised|subpoena)", par): return True
    return False


def valido(testo, nomi):
    """Il primo paragrafo buono, oppure (None, motivo)."""
    motivo = "senza frase"
    for p in pulisci(testo):
        if not FRASE.search(p): continue
        if not SEC.search(p): motivo = "non nomina la SEC"; continue
        if CHIUSA.search(p): motivo = "chiusa"; continue
        buone = [f.replace("§", ".") for f in frasi_di(p) if FRASE.search(f) and nostra(f, p, nomi)]
        buone = [f for f in buone if SEC.search(f) or not ALTRI.search(f)]
        if buone: return p[:2500], "ok", buone[0][:600]
        motivo = "non destinataria"
    return None, motivo, ""


def sigle(*nomi):
    """La sigla dalle iniziali del nome (AEP, UCT)."""
    fuori = set()
    for n in nomi:
        w = [x for x in re.sub(r"/.*$|\(.*?\)|[.,']", " ", str(n)).split() if x.lower() not in ("inc", "corp", "co", "ltd", "plc", "llc", "lp", "the", "of", "and", "&", "de")]
        if len(w) >= 3: fuori.add("".join(x[0] for x in w).upper())
        if len(w) >= 2: fuori.add("".join(x[0] for x in w[:3]).upper())
    return [s for s in fuori if len(s) >= 3]


def nomi_brevi(*nomi):
    """Il nome breve: senza suffissi legali, intero e la prima parola se è distintiva."""
    comuni = {"american", "national", "united", "first", "general", "global", "international", "new", "the", "us", "china", "advanced", "applied", "western", "southern"}
    fuori = set()
    for n in nomi:
        n = re.sub(r"/.*$|\(.*?\)", " ", str(n)).strip()
        n = re.sub(r"(?i)[,.]? +(inc|corp|corporation|co|company|ltd|plc|llc|lp|l\.p|n\.v|sa|holdings?|group|trust|bancorp|the)\b\.?", "", n).strip(" ,.&")
        if len(n) < 3: continue
        forme = [n]
        p = n.split()[0].strip(",.")
        if len(n.split()) > 1 and len(p) >= 4 and p.lower() not in comuni: forme.append(p)
        for f in forme: fuori |= {f, f.title(), f.upper()}
    return sorted(fuori, key=len, reverse=True)
