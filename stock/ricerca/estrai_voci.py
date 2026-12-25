"""Seconda estrazione delle voci di un bilancio annuale (25/12/2026). La prima (`scarica_bilanci.parte`) scambiava i rimandi dentro il testo
(«vedi la voce 1A, fattori di rischio») per titoli e tagliava la voce lì: 11 sbagliate su 50 (prova 187). Qui un titolo vale solo se apre un blocco
della pagina (paragrafo, riga di tabella) e non continua come una frase. La voce è il pezzo più lungo fra un titolo d'inizio e il primo titolo di fine."""
import html, re

S = r"[\s\xa0.:,\-–—|]*"
T = r"(?m)^[ \t•·*▪]*(?:part\s+i{1,2}[\s.,:\-–—|]+)?"
DOPO = r"(?![ \t]*[\"”'’)\],;]|[ \t]+(?:of|in|and|or|for|above|below|included|contained|under|section|to|as|which|beginning|on\s+page|set\s+forth|is|are|was|were|also|describes?|discusse[sd]|may|provides?)\b(?![ \t]+(?:general|overview|propert)))"
INIZIO = {"B": rf"{T}item(?:s)?{S}(?:1|i)(?![0-9a-z]){S}(?:(?:and|&){S}(?:item{S})?2{S})?(?:(?:general\s+)?(?:description\s+of\s+)?(?:the\s+|our\s+)?business)(?:es)?\b(?:\s+(?:and|&)\s+propert(?:y|ies))?{DOPO}",
          "R": rf"{T}item{S}1{S}\(?a\)?{S}(?:certain\s+|our\s+)?risk\s*factors\b{DOPO}",
          "D": rf"{T}item{S}7(?![0-9a]){S}management.{{0,3}}s?.{{0,2}}\s*discussion\b"}
_R = rf"{T}item{S}1{S}\(?a\)?{S}(?:certain\s+|our\s+)?risk\s*factors\b{DOPO}"
_U = rf"{T}item{S}1{S}\(?b\)?{S}unresolved\b|{T}item{S}1{S}\(?c\)?{S}cyber"
_P = rf"{T}item{S}2(?![0-9]){S}(?:description\s+of\s+)?(?:our\s+)?propert(?:y|ies)\b{DOPO}"
_L = rf"{T}item{S}3(?![0-9]){S}legal\s+proceedings\b{DOPO}"
FINE = {"B": "|".join(x.replace("(?m)", "") for x in (_R, _U, _P, _L)), "R": "|".join(x.replace("(?m)", "") for x in (_U, _P, _L)),
        "D": rf"{T}item{S}7{S}\(?a\)?{S}(?:quantitative|qualitative)|{T}item{S}8(?![0-9]){S}(?:consolidated|financial\s+statements)".replace("(?m)", "")}
INIZIO = {k: re.compile(v) for k, v in INIZIO.items()}; FINE = {k: re.compile("(?m)" + v) for k, v in FINE.items()}


def testo_a_righe(pagina):
    t = re.sub(r"(?is)<ix:header.*?</ix:header>|<script.*?</script>|<style.*?</style>|<!--.*?-->", " ", pagina); t = re.sub(r"[\r\n]+", " ", t)
    t = re.sub(r"(?i)</?(?:p|div|tr|table|h\d|li|ul|ol|hr|body)(?:\s[^>]*)?/?>|<br[^>]*>", "\n", t); t = re.sub(r"(?i)</t[dh]>", " ", t)
    t = html.unescape(re.sub(r"<[^>]*>", "", t)).lower().replace("’", "'").replace("\u200b", "").replace("\ufeff", "")
    return re.sub(r"\s*\n\s*", "\n", re.sub(r"[^\S\n]+", " ", t))


def voce(t, p):
    """t = testo_a_righe(pagina). Vuota se non si trova o è sotto 200 parole."""
    fini = [m.start() for m in FINE[p].finditer(t)]; meglio = ""
    for m in INIZIO[p].finditer(t):
        f = next((x for x in fini if x > m.end()), None)
        if f and f - m.end() > len(meglio): meglio = t[m.end():f]
    return meglio.strip() if len(meglio.split()) >= 200 else ""
