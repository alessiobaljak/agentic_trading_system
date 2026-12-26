"""Prova 190: quali documenti sono collocamenti di soli soci con sottoscrittore e prezzo fisso (AMBIGUITA.md, punti 5-14). Solo testo, nessun prezzo di borsa.
Uso: python3 -m stock.ricerca.prova_190.classifica"""
import gzip, re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_190.scarica import D, DOC, principali

COPERTINA, PRIME = 9000, 30000
MESI = "January|February|March|April|May|June|July|August|September|October|November|December"
NUM = r"(\d{1,3}(?:,\d{3})+)"
DOLL = r"\$ ?(\d{1,4}(?:,\d{3})*\.\d{1,5})"
HOLD = r"(?:sell(?:ing)? (?:stock|share|unit|security ?)holders?|selling holders?)"


def leggi(acc):
    with gzip.open(DOC / f"{acc}.txt.gz", "rt", encoding="utf-8") as g:
        g.readline(); return g.read()


def pulisci(t):
    """Toglie la tabella della tassa di registrazione (ha un «prezzo» che non è di vendita)."""
    i = re.search(r"(?i)calculation\s+of\s+(the\s+)?(registration|filing)\s+fee", t[:6000])
    if i:
        j = re.search(r"(?i)prospectus\s+supplement|table of contents|filed pursuant", t[i.end() + 150:i.end() + 4000])
        t = t[:i.start()] + "\n" + t[i.end() + 150 + j.start() if j else i.end() + 2000:]
    return t


def piatto(t): return re.sub(r"\s+", " ", t)


def prezzo(c):
    """(prezzo al pubblico, prezzo pagato dal sottoscrittore ai soci); None se manca."""
    pub = acq = None
    for p in (rf"(?i)(?:public offering price|price to (?:the )?public|initial public offering price|offering price to (?:the )?public)(?: of)?(?: per (?:share|ordinary share|common share))?[ :.…(\d)]{{0,40}}{DOLL}",
              rf"(?i)price to (?:the )?public\b[^$]{{0,200}}?per (?:share|ordinary share|common share)(?: of (?:Class [A-C] )?(?:common stock|ordinary shares))?[ :.…(\d)]{{0,30}}{DOLL}",
              rf"(?i)(?:public offering price|price to (?:the )?public|offering price)\b.{{0,40}}?\b(?:is|of|will be) {DOLL} per",
              rf"(?i)(?:offering|offered|offer)\b[^.$]{{0,200}}?\bat a (?:public offering )?price (?:to the public )?of {DOLL} per (?:share|ordinary|common)",
              rf"(?i)per (?:share|ordinary share|common share) (?:of common stock )?total (?:\(\d\) )?(?:public )?(?:offering price|price to (?:the )?public)[ :.…(\d)]{{0,20}}{DOLL}"):
        m = re.search(p, c)
        if m: pub = float(m.group(1).replace(",", "")); break
    for p in (rf"(?i)(?:agreed|agrees|will) (?:to )?(?:purchase|buy)\b[^$]{{0,300}}?\bat (?:a |the )?(?:purchase )?price (?:of |equal to )?{DOLL}",
              rf"(?i)underwriters?\b[^.]{{0,120}}?\b(?:purchased?|purchasing|buy(?:ing)?)\b[^$]{{0,200}}?(?:at|for) (?:a price of )?{DOLL} per",
              rf"(?i)(?:purchase price|price per share paid by the underwriters?)(?: of| is| will be)? {DOLL}"):
        m = re.search(p, c)
        if m: acq = float(m.group(1).replace(",", "")); break
    return pub, acq


def quote(c):
    """Numero di azioni offerte (base, senza l'opzione): il primo «N Shares» della copertina."""
    for p in (rf"{NUM} (?:[Ss]hares|SHARES)\b", rf"{NUM} (?:(?:Class [A-C] )?(?:[Oo]rdinary|[Cc]ommon|ORDINARY|COMMON) (?:[Ss]hares|SHARES|[Ss]tock))",
              rf"(?i)(?:offering|selling|sell)(?: an aggregate of| up to)? {NUM}"):
        m = re.search(p, c)
        if m: return int(m.group(1).replace(",", ""))
    return None


def data_prezzo(t, fine):
    """Data del prospetto del prezzo: «dated ...» oppure una riga di sola data nelle prime pagine; la più recente non oltre 15 giorni prima del deposito."""
    d = rf"(?:{MESI}) \d{{1,2}}, ?\d{{4}}"
    v = re.findall(rf"(?i)(?:the date of this prospectus(?: supplement)? is|prospectus(?: supplement)?,? dated) ({d})", piatto(t)) + re.findall(rf"(?im)^(?:dated )?({d})\.?$", t)
    v = [pd.Timestamp(re.sub(r",\s*", ", ", x).title()) for x in v]
    v = [x for x in v if 0 <= (fine - x).days <= 15]
    return str(max(v).date()) if v else ""


def emette(c, nome):
    """Il soggetto di «is offering N shares» è la società stessa (prima parola del suo nome) e non il socio venditore."""
    parola = re.split(r"[^A-Za-z0-9&']+", nome.strip())[0] if nome else ""
    if len(parola) < 3 or parola.lower() == "the": return False
    schema = rf"(?i)\b{re.escape(parola)}\b[^.()]{{0,60}}?\b(?:Inc\.?|Corp\.?|Corporation|Company|Incorporated|Ltd\.?|Limited|plc|N\.V\.),?(?: \([^)]{{0,60}}\))? is (?:also )?(?:offering|selling) (?:an aggregate of )?\d{{1,3}}(?:,\d{{3}})+"
    for m in re.finditer(schema, c):
        if not re.search(r"(?i)selling|shareholder|stockholder", c[max(0, m.start() - 80):m.end()]): return True
    return False


def classifica(t, deposito, nome=""):
    t = pulisci(t); c = piatto(t[:COPERTINA]); p = piatto(t[:PRIME]); testa = c[:2500]
    r = dict(esito="", prezzo=None, prezzo_pubblico=None, prezzo_soci=None, quote=None, data_prezzo="", comuni=False)

    def no(m): r["esito"] = m; return r
    if re.search(r"(?i)subject to completion|preliminary prospectus supplement|information in this (preliminary )?prospectus( supplement)? is not complete", c[:5000]): return no("preliminare")
    if re.search(r"(?i)at[- ]the[- ]market (offering|issuance|equity)|equity (distribution|sales) agreement|sales agency|\"at the market\"|at-the-market", c[:6000]): return no("vendite al mercato a poco a poco")
    if re.search(r"(?i)(senior|subordinated|convertible|exchangeable) (\w+ )?notes|notes due 20\d\d|\bdebentures\b", testa): return no("obbligazioni")
    if re.search(r"(?i)preferred (stock|shares|units)|depositary shares|depository shares", testa[:1500]): return no("privilegiate o depositary shares")
    if re.search(r"(?i)common units|limited partner(ship)? (interests|units)", testa[:1500]): return no("quote di società in accomandita")
    if re.search(r"(?i)closed-end (management )?(investment company|fund)|exchange[- ]traded (fund|note)", c): return no("fondo")
    if not re.search(r"(?i)common stock|ordinary shares|common shares|class [a-c] (common )?(stock|shares)|subordinate voting shares", testa): return no("non azioni comuni")
    if not re.search(rf"(?i){HOLD}", c): return no("nessun socio venditore in copertina")
    if re.search(r"(?i)forward sale agreement|forward purchaser|forward seller", c): return no("vendita a termine della società")
    if re.search(rf"(?i)\bwe are (also )?(offering|selling|issuing)\b(?! no\b| any\b)[^.]{{0,40}}?\d{{1,3}}(,\d{{3}})+|\bwe are (also )?(offering|selling) (up to )?\$|\bwe are (offering|selling) (the |our )?(shares|common stock|ordinary shares|class)", c): return no("misto: vende anche la società")
    if emette(c, nome) or re.search(r"(?i)shares (of [^.]{0,40}?)?(are |being )?(offered|sold) by us\b(?! or)", c) and not re.search(r"(?i)\bno shares[^.]{0,80}(offered|sold) by us", c): return no("misto: vende anche la società")
    if re.search(r"(?i)\bconcurrent(ly)?\b[^.]{0,250}?\b(we are|(the )?company is) (also )?(offering|selling|issuing)\b|\b(we|the company) (is|are) (also |concurrently )(offering|selling|issuing) \d{1,3}(,\d{3})+|shares of common stock by the company\b|newly[- ]issued shares (offered|being offered|to be sold) (by us|in this offering)", c): return no("misto: vende anche la società")
    if re.search(r"(?i)proceeds(, before (expenses|fees),)?,? to us\b[^.]{0,60}\$ ?\d|\bwe will (also )?receive (the |all of the )?(net )?proceeds (from|of) (the sale of )?(the |our )?(shares|common stock|ordinary)( (we are |being )?(offered|sold) by us| by us|\b(?![^.]{0,80}selling))", c): return no("misto: vende anche la società")
    if not re.search(r"(?i)(will not (receive|be receiving)|not receiving|won't receive|not entitled to receive) (any )?(of )?(the |such )?(net |cash )?proceeds|not receive any of the (net )?proceeds|no proceeds (to us|will be received)", p): return no("non dice che la società non riceve i soldi")
    if not re.search(r"(?i)underwriters?\b[^.]{0,120}?\b(agreed|agrees) to (severally )?(purchase|buy)|\b(agreed|agrees) to (purchase|buy|sell)\b[^.]{0,160}?\bunderwriter|underwriting discounts?( and commissions)?( ?\(\d\))?[ :.…]{0,10}(\$ ?)?\d+\.\d|granted (to )?(the )?(several )?underwriters?\b|underwriters? (expects?|proposes?) to (deliver|offer)|underwriters? (is|are) (also )?(offering|purchasing|buying)\b|underwriters? (will|has) purchased?\b|underwriting agreement (with|between|among|dated)|price to (the )?(public|investors)( ?\(\d\))? underwriting|underwriters? (have|has) (been granted )?(a |an |the )?(\d+[- ]day )?option|see \"underwriting\b|\bthe underwriters? (expects?|proposes?|will)\b", p): return no("senza sottoscrittore")
    pub, acq = prezzo(c)
    if pub is None and acq is None: pub, acq = prezzo(p)
    r["prezzo_pubblico"], r["prezzo_soci"] = pub, acq
    r["prezzo"] = pub if pub is not None else acq
    if r["prezzo"] is None: return no("senza prezzo fisso")
    r["quote"] = quote(c); r["data_prezzo"] = data_prezzo(t[:PRIME], pd.Timestamp(deposito)); r["esito"] = "valido"
    return r


def tutti():
    d = principali(); R = []
    for x in d.itertuples():
        if (DOC / f"{x.acc}.txt.gz").exists(): R.append(dict(acc=x.acc, file=x.file, ciks=x.ciks, forma=x.forma, deposito=x.data, nome=x.nome, sic=x.sic, **classifica(leggi(x.acc), x.data, x.nome)))
    return pd.DataFrame(R)


if __name__ == "__main__":
    r = tutti(); r.to_csv(D / "classificati.csv", index=False); print(len(r)); print(r.esito.value_counts().to_string())
