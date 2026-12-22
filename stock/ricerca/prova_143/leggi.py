"""Prova 143: lettura automatica dei primi moduli SC TO-I con la parola «odd lot» (dati/offerte_lette.csv).
Uso: python3 leggi.py [--chiuso]. Nessun prezzo di borsa qui."""
from __future__ import annotations
import csv, gzip, json, re, sys
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
MESI = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
NUM = r"(?:US|U\.S\.)?\$\s?([\d,]+(?:\.\d+)?)"


def testo(d, k):
    j = json.load(gzip.open(d / "testi" / f"{k}.json.gz", "rt"))
    return j


def principale(j):
    """Modulo più l'offerta di acquisto (i primi documenti), senza a capo."""
    t = "\n".join(x[1] for x in j["documenti"][:4])
    return re.sub(r"\s+", " ", t)


def precedenza(t):
    """si / no / assente."""
    if not re.search(r"(?i)odd[\s-]+lots?", t):
        return "assente"
    no = [r"(?i)(no|not (?:be )?(?:any |an )?(?:offer|provid|giv|grant)\w*) (?:any |an )?[\"' ]*odd[\s-]+lot[\"' ]* (?:priority|preference)",
          r"(?i)there (?:is|will be) no [\"' ]*odd[\s-]+lot",
          r"(?i)odd[\s-]+lots?[\"' ]*(?:holders )?(?:will|shall) (?:not (?:receive|have|be (?:given|accorded|entitled))|be subject to (?:the )?proration)",
          r"(?i)including (?:shares (?:held|tendered) by )?[\"' ]*odd[\s-]+lot[\"' ]* (?:holders|owners)[^.]{0,60}(?:subject to proration|pro rata)",
          r"(?i)(?:does|do|will) not (?:provide|offer|give|apply|grant)[^.]{0,40}odd[\s-]+lot",
          r"(?i)no (?:preference|priority) (?:will be )?(?:given |accorded |afforded )?(?:to )?[^.]{0,80}odd[\s-]+lot"]
    no += [r"(?i)not (?:have|contain|include) any (?:special )?(?:pro[ -]?ration )?(?:provision|preference|priority)[^.]{0,30}odd[\s-]+lot",
           r"(?i)odd[\s-]+lots?[^.]{0,30} to be subject to the same pro[ -]?ration", r"(?i)odd[\s-]+lots? will be subject to the same pro[ -]?ration"]
    no += [r"(?i)without priority,? including [\"' ]*odd[\s-]+lot", r"(?i)we may elect to purchase all [^.]{0,60}odd[\s-]+lot"]
    for p in no:
        if re.search(p, t):
            return "no"
    si = [r"(?i)preference will be available", r"(?i)odd[\s-]+lot discounts", r"(?i)odd[\s-]+lot holder", r"(?i)odd lots; proration",
          r"(?i)before pro ?rating shares tendered by other", r"(?i)odd[\s-]+lot[\"' ]*(?:priority|preference)", r"(?i)except[^.]{0,80}odd[\s-]+lot", r"(?i)odd[\s-]+lots?[^.]{0,200}(?:priority|first|before|not (?:be )?(?:subject to )?prorat|without proration)",
          r"(?i)(?:first|priority|preference)[^.]{0,250}(?:odd[\s-]+lot|fewer than 100|less than 100|99 or fewer)",
          r"(?i)(?:fewer than 100|less than 100|99 or fewer)[^.]{0,250}(?:not be prorated|not be subject to proration|priority|first)"]
    return "si" if any(re.search(p, t) for p in si) else "dubbia"


def simbolo(t):
    pat = [r"(?i:under the (?:ticker |trading |stock )?symbols?)\s*(?:of )?[\"'(: ]*([A-Z][A-Za-z.\-]{0,7}?)[\"'.,;) ]",
           r"(?i:(?:ticker|trading|stock) symbols?)\s*(?:of |is )?[\"'(: ]+([A-Z][A-Z.\-]{0,6})[\"'.,;) ]",
           r"(?:NYSE(?: American| MKT| Arca)?|Nasdaq|NASDAQ(?:GS|GM|CM)?|Cboe(?: BZX)?)\s?(?:[A-Za-z ]{0,25})?:\s?([A-Z]{1,5}(?:\.[A-Z])?)\b",
           r"(?i:symbol)\s*[\"']\s*([A-Z][A-Za-z.\-]{0,7}?)\s*[\"',.]"]
    for p in pat:
        m = re.search(p, t)
        if m:
            return m.group(1).strip(".").strip()
    return ""


def borsa(t):
    m = re.search(r"(?i)(?:listed|traded|quoted|admitted)[^.]{0,80}?(New York Stock Exchange|NYSE|Nasdaq|Cboe|American Stock Exchange|OTC\w*|over.the.counter)", t)
    return m.group(1) if m else ""


def num(s):
    return float(s.replace(",", ""))


def prezzi(t):
    """(minimo, massimo, tipo)."""
    testa = t[:60000]
    # prezzo legato al valore del patrimonio del fondo: non esiste un prezzo minimo noto
    copertina = re.search(r"(?i)at a (?:per share )?purchase price of " + NUM + r" (?:net )?per (?:share|unit)", testa[:30000])
    if copertina and num(copertina.group(1)) >= 0.5:
        return num(copertina.group(1)), num(copertina.group(1)), "fisso"
    if re.search(r"(?i)(?:\d\d(?:\.\d+)?%|price equal to)[^.$]{0,60}(?:net asset value|\bNAV\b)|at (?:the )?net asset value per", testa[:30000]):
        return None, None, "nav"
    per = r"(?:,? ?(?:net )?per (?:share|Share|unit|Unit|ADS|common share|Class A share)[^$]{0,60}?)?"
    for p, ordine in [(r"(?i)not (?:greater|more|higher) than " + NUM + per + r"[\s,]*(?:and |n?or |but )*(?:not )?(?:less|lower) than " + NUM, (2, 1)),
                      (r"(?i)not (?:less|lower) than " + NUM + per + r"[\s,]*(?:and |n?or |but )*(?:not )?(?:greater|more|higher) than " + NUM, (1, 2))]:
        m = valido(p, testa)
        if m:
            return num(m.group(ordine[0])), num(m.group(ordine[1])), "asta"
    for p in [r"(?i)(?:purchase price|price|cash)(?: equal to| of)? " + NUM + r"(?: (?:net )?(?:in cash )?)?,? ?(?:net )?(?:in cash )?per (?:share|Share|common|ADS|unit)",
              r"(?i)(?:at|for) " + NUM + r"(?: (?:net |in cash )*)? ?per (?:share|Share|common share|ADS|unit)",
              r"(?i)" + NUM + r" (?:net )?per (?:share|ADS)"]:
        m = valido(p, testa[:40000])
        if m:
            return num(m.group(1)), num(m.group(1)), "fisso"
    return None, None, ""


def valido(p, t):
    """Prima occorrenza che non sia un valore nominale."""
    for m in re.finditer(p, t):
        if num(m.group(1)) >= 0.5 and not re.search(r"(?i)par value[^$]{0,15}$", t[max(0, m.start() - 40):m.start(1)]):
            return m
    return None


def scadenza(t):
    for p in [r"(?i)(?:will expire|expires?|expiration)[^$]{0,200}?\b(?:on|,)\s+(?:\w+day,?\s+)?(" + MESI + r" \d{1,2} ?, ?\d{4})",
              r"(?i)expir[^$]{0,250}?(" + MESI + r" \d{1,2} ?, ?\d{4})"]:
        m = re.search(p, t[:80000])
        if m:
            return pd.to_datetime(m.group(1).title()).strftime("%Y-%m-%d")
    return ""


def non_quotata(t):
    """Il testo dice che le azioni offerte non hanno un mercato."""
    return bool(re.search(r"(?i)(?:there is (?:currently |presently )?no (?:established )?(?:public |secondary |trading )+market (?:for|exists for)? ?(?:the |our |these )?(?:shares|units|class|common)"
                          r"|(?:shares|units|stock) (?:are|is) not (?:currently |presently )?(?:listed|traded)(?: or traded| for trading)? on (?:any|a|an) "
                          r"|no established (?:public )?trading market)", t[:250000]))


def fuori_borsa(t, sim):
    """Il simbolo è citato accanto a un mercato fuori borsa (OTC)."""
    if not sim:
        return False
    for m in re.finditer(r"(?i)symbol", t):
        pezzo = t[max(0, m.start() - 200):m.end() + 30]
        if sim in pezzo and re.search(r"OTC|(?i:over.the.counter)|Pink", pezzo):
            return True
    return False


def tipo(t, nome):
    testa = t[:12000]
    if re.search(r"(?i)offer to exchange[^.]{0,120}(?:eligible )?(?:options?|awards?|restricted stock)|eligible options?|option exchange", testa):
        return "opzioni"
    if re.search(r"(?i)offer (?:to|for) exchange[^.]{0,300}?(?:shares of )?(?:common stock|ordinary shares|common shares)|exchange offer[^.]{0,200}split", testa) \
            and re.search(r"(?i)split[\s-]off|for (?:shares of )?common stock of", t[:60000]):
        return "scambio"
    if re.search(r"(?i)(?:offer to (?:purchase|repurchase)|tender offer)[^.]{0,120}?(?:notes|debentures) due", testa) or \
            re.search(r"(?i)title of class of securities.{0,5}$", ""):
        return "obbligazioni"
    cop = re.search(r"(?i)\(Name of (?:Filing|filing).{0,400}?\(Title of Class", testa)
    m = re.search(r"(?i)(.{0,300})\(Title of Class", testa)
    if m and re.search(r"(?i)\bnotes?\b|debentures?|warrants?\b|options to purchase", m.group(1)) and not re.search(r"(?i)common stock|ordinary shares|common shares", m.group(1)):
        return "obbligazioni"
    return "contanti"


def main():
    chiuso = "--chiuso" in sys.argv
    d = QUI / ("dati_chiuso" if chiuso else "dati")
    idx = {}
    for r in csv.DictReader((d / "indice.csv").open()):
        if r["modulo"] == "SC TO-I":
            idx.setdefault(r["percorso"].split("/")[-1][:-4], r)
    righe = []
    for k, r in sorted(idx.items(), key=lambda x: (x[1]["data"], x[0])):
        if not (d / "testi" / f"{k}.json.gz").exists():
            continue
        j = testo(d, k)
        tutto = re.sub(r"\s+", " ", "\n".join(x[1] for x in j["documenti"]))
        if not re.search(r"(?i)odd[\s-]+lots?", tutto):
            continue
        t = principale(j)
        lo, hi, tp = prezzi(t if len(t) > 3000 else tutto)
        acc = j["accettato"] or r["data"].replace("-", "") + "000000"
        sim = simbolo(tutto)
        righe.append({"non_quotata": int(non_quotata(tutto)), "otc": int(fuori_borsa(tutto, sim)), "id": k, "cik": r["cik"], "nome": r["nome"], "data": f"{acc[:4]}-{acc[4:6]}-{acc[6:8]}", "accettato": acc,
                      "percorso": r["percorso"], "tipo": tipo(tutto, r["nome"]), "precedenza": precedenza(tutto), "simbolo": sim,
                      "borsa": borsa(tutto), "prezzo_min": lo, "prezzo_max": hi, "tipo_prezzo": tp, "scadenza": scadenza(tutto)})
    u = pd.DataFrame(righe)
    u.to_csv(d / "offerte_lette.csv", index=False)
    print(len(idx), "originali;", len(u), "con «odd lot»")
    print(u.groupby(["tipo", "precedenza"]).size().to_string())


if __name__ == "__main__":
    main()
