"""Niente permessi per cercare o provare idee (il proprietario, 30 dicembre 2026: «fare in modo che la sessione stock smetta di continuare a chiedere conferma di cercare nuove idee, deve farlo sempre»; già il
22 novembre: «perché aspetti il mio via libera, le idee le devi provare in automatico»). Chiamato dal controllo di chiusura (`controllo_lingua.py`, hook di Stop) di ogni sessione: se la risposta finisce
chiedendo il permesso di cercare, provare o calcolare idee, la chiusura si blocca e la sessione va avanti da sola. Le domande che spettano al proprietario (demo, soldi veri, riavvii, spegnimenti, spese,
registrazioni, regole) passano sempre."""
import re

_CHIEDE = re.compile(r"\b(vuoi che|vuoi (?:provare|cercare|continuare)|posso|possiamo|devo|dobbiamo|procedo|procediamo|continuo|continuiamo|proseguo|parto|ti va|va bene se|sei d'accordo|mi dai (?:l'ok|il via)|dammi (?:l'ok|il via)|confermi|cerco|"
                     r"provo|apro la ricerca|preferisci che|aspetto (?:il tuo|la tua)|fammi sapere se|dimmi se)\b", re.I)
_RICERCA = re.compile(r"\b(ide[ae]|ricerc\w+|cercar\w*|cerco|cerchi|cerchiamo|scout|prov[ae] nuov[ae]|nuov[ae] prov[ae]|prossim[ae] prov[ae]|strategi[ae] nuov[ae]|nuov[ae] strategi[ae]|strategie che|provare|provo|provi|calcolo sul passato|"
                      r"backtest\w*|2021-2024|2016-2024)\b", re.I)
_SUO = re.compile(r"\b(demo|soldi veri|conto vero|riavvi\w*|spegn\w*|spent[aeio]|toglier\w*|togli\w*|spes[ae]|euro|dollari|pag[ao]\w*|abbonament\w*|registra(?:zione|rti|rsi)\w*|iscri\w*|chiav[ei]|account|regol[ae] (?:comuni|dell'esame|del proprietario)|"
                  r"cambi\w* (?:la|le) regol\w+|eccezion\w+|acquist\w+|comprare (?:i )?dati)\b", re.I)


def frasi(testo: str) -> list:
    """Le frasi della risposta, senza codice, citazioni fra « » e tabelle."""
    t = re.sub(r"```.*?```|`[^`]*`|«[^»]*»", " ", testo, flags=re.S)
    t = "\n".join(r for r in t.split("\n") if not r.lstrip().startswith(("|", ">")))
    return [f.strip() for f in re.split(r"(?<=[.?!])\s+|\n+", t) if f.strip()]


def chiede_permesso(testo: str) -> str:
    """La frase che chiede il permesso di cercare o provare idee, o una stringa vuota."""
    prima = ""
    for f in frasi(testo):
        domanda = f.rstrip("*_ ").endswith("?") or re.search(r"\b(aspetto (?:il tuo|la tua)|fammi sapere se|dimmi se|dammi (?:l'ok|il via))\b", f, re.I)
        contesto = f"{prima} {f}" if prima.rstrip("*_ ").endswith("?") else f      # «Accendo X sul demo? Vuoi che la provi lì?»
        if domanda and _CHIEDE.search(f) and _RICERCA.search(f) and not _SUO.search(contesto):
            return f
        prima = f
    return ""
