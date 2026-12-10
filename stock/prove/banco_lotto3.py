"""Il banco di prova, lotto 3: i segnali delle idee sugli eventi dei dividendi (forma C), con le schede `banco/SCHEDA_Ixxx.md` committate
prima di qualsiasi calcolo. Importato, il file registra le idee in `banco.SEGNALI`; `python -m stock.prove.banco` lo carica da solo
(`banco.carica_lotti`).

    python -m stock.prove.banco --idea I127 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I127            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I127)

Registrate: I127 (gli annunci dei dividendi speciali) e I149 (il giorno dello stacco del dividendo, registrata l'8 dicembre 2026 con la
forma C all'asta di chiusura, l'allargamento di `BANCO.md` dello stesso giorno: comprato all'asta di chiusura dell'ultimo giorno di borsa
prima dello stacco, venduto a quella del giorno dello stacco, lo SPY venduto alla stessa asta). Nessuna usa la SEC.

I dati: i dividendi in contanti di Alpaca con i campi `special`, `foreign` e `sub_type` (`stock/dati/dividendi_campi.py`, caricatore nuovo
con la cache fuori dal repository) e i titoli delle notizie dell'archivio di Alpaca (`stock/dati/notizie.py`, prova 28b; mai nel
repository). Per la I127 il caricatore della scheda unisce le due cose in una tabella degli annunci con **l'ora della prima notizia
nell'indice**, il momento in cui l'evento è pubblico per la scheda: la vista del banco la taglia come tutti i dati in più. Per la I149 i
dividendi regolari hanno nell'indice la data di stacco (la scheda assume la data nota dal giorno di borsa prima) e le notizie la loro ora;
la funzione guarda le notizie solo fino alle 15:50 del giorno d'ingresso (precisazione della scheda dell'8 dicembre 2026), e accanto ai
risultati c'è il controllo dei dividendi nelle barre (`controllo_dei_dividendi`).
Gli stacchi e le notizie dal 1° gennaio 2025 si tolgono appena letti. Con `--finta` tutto è finto e non chiede niente alla rete. I punti che la scheda lascia aperti, chiusi
con la lettura più prudente prima di qualsiasi calcolo: `AMBIGUITA`; quello che il calcolo conta (`CONTATI`, gli speciali per anno prima
di guardare i prezzi compresi) si scrive nei risultati, accanto alle ambiguità.
"""
from __future__ import annotations

import bisect
import re
import zlib
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from stock.dati import dividendi_campi
from stock.prove import banco
from stock.prove.banco import SPY, Evento, Vista, registra

NY = ZoneInfo("America/New_York")
FINO = banco.FINO
FINESTRA = 60                                # I127: le notizie nei 60 giorni di calendario prima della data di stacco
NOTIZIE_DAL = date(2016, 1, 1)               # l'inizio dell'archivio delle notizie di Alpaca
ANNI = range(2016, 2025)
SPECIALE = re.compile(r"\bspecial\b", re.IGNORECASE)                       # «special» come parola (non «especially», «specialty»)
DIVIDENDO = re.compile(r"\b(?:dividend|distribution)s?\b", re.IGNORECASE)   # «dividend(s)» o «distribution(s)» come parola

# Le idee del lotto che il banco non sa ancora provare, con il perché. Vuoto dall'8 dicembre 2026: la I149 aspettava la forma C all'asta di
# chiusura, scritta in `BANCO.md` e in `banco.py` quel giorno, ed è registrata qui sotto.
NON_REGISTRATE: dict[str, str] = {}
STACCHI_DAL = date(2016, 1, 4)              # I149: le date di stacco dal 4 gennaio 2016 (la scheda)
GIORNI_PRIMA = 2                             # I149: una prima notizia meno di 2 giorni di borsa prima dello stacco toglie l'evento
SENZA_PRECEDENTE = 92                        # I149: senza uno stacco regolare prima, la finestra delle notizie è di 92 giorni
DIVIDENDO_SOLO = re.compile(r"\bdividends?\b", re.IGNORECASE)   # I149: «dividend(s)» come parola (la scheda: «dividend»)
CHIAVI_I149 = ("campi_vuoti_reg", "esteri_o_sottotipo_reg", "doppi", "fuori_periodo", "stacco_fuori_calendario", "notizia_tardi",
               "notizia_tardi_pomeriggio", "senza_notizia_reg", "notizia_dopo_asta", "stacchi")
SOGLIA_DIVIDENDI = 0.01                      # I149, controllo dei dati: oltre l'1% degli eventi entrati, una riga accanto all'esito
# I149: (simbolo, data di stacco) → l'importo del dividendo regolare di `dividendi_campi` (per i doppi il primo), per il controllo dei
# dividendi nelle barre (revisione del banco dell'8 dicembre 2026); riparte da zero con il caricatore.
IMPORTI_I149: dict[tuple[str, date], float] = {}

# Quello che il calcolo conta (idea → chiave → l'insieme dei casi, così rifare il conto non li conta due volte): va nei risultati con le
# ambiguità (`ambiguita_di`). I casi sono (simbolo, data di stacco), o (simbolo, giorno 0) per gli eventi e i salti della funzione.
CONTATI: dict[str, dict[str, set]] = {}
INFO: dict[str, list[str]] = {}
NOMI_CONTATI = {
    "esteri_o_sottotipo": "speciali esteri o con un sottotipo (interessi, restituzione di capitale), tolti",
    "campi_vuoti": "dividendi senza il campo special, o speciali senza il campo foreign, tolti",
    "secondo_nei_60": "speciali con lo stacco entro 60 giorni da quello dello speciale prima dello stesso titolo, saltati",
    "finestra_prima": "speciali con i 60 giorni prima dello stacco che cominciano prima del 1° gennaio 2016 (prima dell'archivio delle "
                      "notizie), saltati",
    "senza_notizia": "speciali senza una notizia con «special» e «dividend» (o «distribution») nel titolo nei 60 giorni prima dello "
                     "stacco, saltati",
    "fuori_sp500": "annunci di titoli fuori dall'S&P 500 nel giorno 0, saltati",
    "giorno0_fuori": "annunci con il giorno 0 dopo il 31 dicembre 2024 o senza il giorno +1 nel calendario, saltati",
    "senza_dati": "simboli rifiutati da Alpaca, senza i dividendi con i campi",
    "campi_vuoti_reg": "dividendi non speciali con il campo special o foreign vuoto, tolti",
    "esteri_o_sottotipo_reg": "dividendi regolari esteri o con un sottotipo (interessi, restituzione di capitale), tolti",
    "doppi": "dividendi regolari con lo stesso simbolo e la stessa data di stacco di un altro (un evento solo), contati una volta",
    "fuori_periodo": "stacchi regolari prima del 4 gennaio 2016 o dopo il 31 dicembre 2024 (servono solo alla finestra delle notizie)",
    "stacco_fuori_calendario": "stacchi in un giorno che non è di borsa nel calendario del banco (o senza due giorni di borsa prima), "
                               "saltati",
    "notizia_tardi": "stacchi con la prima notizia sul dividendo, fra quelle uscite prima delle 15:50 del giorno d'ingresso, meno di 2 "
                     "giorni di borsa prima dello stacco, tolti (la scheda, punto 7)",
    "notizia_tardi_pomeriggio": "di questi, con la notizia il giorno d'ingresso fra le 12:50 e le 15:50 (dopo l'asta se quel giorno è una "
                                "mezza seduta: il limite scritto in BANCO.md; il numero è un massimo)",
    "senza_notizia_reg": "stacchi senza nessuna notizia sul dividendo nella finestra fino alle 15:50 del giorno d'ingresso, tenuti (la data "
                         "si assume nota: la scheda)",
    "notizia_dopo_asta": "di questi, con la prima notizia della finestra uscita dalle 15:50 del giorno d'ingresso in poi (dopo l'ordine "
                         "all'asta: non si guarda, sarebbe uno sguardo nel futuro; precisazione dell'8 dicembre 2026)",
}


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def _per_anno(casi: Iterable[tuple[str, date]]) -> str:
    n: dict[int, int] = {}
    for _, g in casi:
        n[g.year] = n.get(g.year, 0) + 1
    anni = sorted(set(ANNI) | set(n))
    return "; ".join(f"{a}: {n[a]}" if n.get(a) else f"{a}: 0 (anno senza eventi)" for a in anni)


def righe_contati(codice: str) -> list[str]:
    """Le righe dei caricatori e dei conteggi di un'idea (vuote se il calcolo non ne ha fatti)."""
    out = [f"* **Letto dai caricatori** ({codice}): " + "; ".join(INFO[codice]) + "."] if INFO.get(codice) else []
    c = CONTATI.get(codice)
    if not c:
        return out
    if "speciali" in c:
        out.append("* **Gli speciali per anno di stacco** (contati senza guardare i prezzi; special vero, foreign falso, senza sottotipo, "
                   "fra tutti i simboli chiesti): " + _per_anno(c["speciali"]) + ".")
    if "eventi" in c:
        out.append("* **Gli annunci che diventano eventi, per anno del giorno 0** (con la notizia, nell'S&P 500 nel giorno 0; i salti del "
                   "banco sono nella riga degli eventi nel conto): " + _per_anno(c["eventi"]) + ".")
    if "stacchi" in c:
        out.append("* **Gli stacchi regolari che diventano eventi, per anno di stacco** (prima dei salti del banco: fuori dall'S&P 500, "
                   "decisione prima del 2016, oltre il massimo, nella riga degli eventi nel conto): " + _per_anno(c["stacchi"]) + ".")
    altri = [f"{nome}: {len(c[k])}" for k, nome in NOMI_CONTATI.items() if k in c]
    if altri:
        out.append("* **Contati prima del banco** (quanto pesano le regole scritte prima): " + "; ".join(altri) + ".")
    return out


# (le idee a cui vale, il testo); «tutte»: le idee registrate di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("I127", "* **I dividendi** (I127): quelli in contanti delle azioni societarie di Alpaca chiesti con i campi `special`, `foreign` e "
     "`sub_type` (`stock/dati/dividendi_campi.py`: le stesse richieste dell'archivio, dal 1° novembre 2015, fino a 120 giorni dopo la fine; "
     "gli stacchi dal 1° gennaio 2025 tolti appena letti; la cache fuori dal repository) per tutti i simboli dei membri dell'S&P 500 dal "
     "2016. **Uno speciale** ha `special` vero, `foreign` falso e nessun `sub_type`; un campo che manca non si indovina: un dividendo "
     "senza `special`, o uno speciale senza `foreign`, si toglie e si conta. Due righe uguali (stesso simbolo, stacco, importo e campi) "
     "contano una volta. Un simbolo che Alpaca rifiuta non ha dividendi e si conta."),
    ("I127", "* **La notizia** (I127): fra le notizie dell'archivio di Alpaca (solo il **titolo**, non il riassunto) quelle con il simbolo "
     "fra i loro simboli e nel titolo la parola «special» e la parola «dividend» o «distribution» (anche al plurale), senza badare a "
     "maiuscole e minuscole; **parole intere** (la lettura più stretta: «especially» o «specialty» non contano). **I 60 giorni prima "
     "della data di stacco**: la data di New York della notizia dallo stacco meno 60 giorni allo stacco meno 1 (una notizia del giorno "
     "dello stacco non è «prima»); vale la prima per ora. **Se i 60 giorni cominciano prima del 1° gennaio 2016** (l'inizio "
     "dell'archivio: stacchi fino al 29 febbraio 2016) la prima notizia potrebbe essere fuori dall'archivio: l'evento si salta e si "
     "conta, come quelli senza notizia."),
    ("I127", "* **Il secondo speciale nei 60 giorni** (I127): uno speciale con lo stacco entro 60 giorni di calendario dopo lo stacco dello "
     "speciale prima dello stesso titolo (fra quelli della scheda, anche se quello prima è stato saltato) si salta e si conta; in più il "
     "banco salta e conta un evento su un titolo ancora aperto («titolo già aperto»)."),
    ("I127", "* **Il giorno 0, l'ingresso e l'uscita** (I127): il giorno 0 è quello della regola del banco sull'ora della notizia "
     "(`banco.giorno_d_ingresso`: lo stesso giorno se la notizia esce prima delle 9:30 di New York di un giorno di borsa, altrimenti il "
     "primo giorno di borsa dopo). All'evento del banco si dà come pubblicazione **la sola data del giorno +1**, che il banco tratta come "
     "pubblica dopo la chiusura: la decisione alla chiusura del +1, l'ingresso all'apertura del giorno **+2**; con N = 19 l'uscita "
     "all'apertura del giorno **+21** (tenute le sedute da +2 a +20, la scheda). Gli ingressi dello stesso giorno hanno tutti la stessa "
     "data: fra loro l'ordine del banco è alfabetico (non per ora della notizia), e conta solo oltre i 40 eventi aperti."),
    ("I127", "* **L'S&P 500 del giorno 0** (I127, la scheda): la composizione dell'ultimo fine mese uguale o prima del giorno 0 "
     "(`vista.membri`), controllata dalla funzione della scheda; per questo nel banco `universo` è None (altrimenti il banco la "
     "controllerebbe alla data che gli si passa, il giorno +1). I prezzi sono quelli dei membri dell'S&P 500 dal 2016, come le altre idee."),
    ("I127", "* **Niente sguardo nel futuro** (I127): la tabella degli annunci ha nell'indice **l'ora della prima notizia**, il momento in "
     "cui l'evento è pubblico per la scheda, e porta il simbolo, lo stacco e l'importo, cioè quello che la notizia annuncia: Alpaca non "
     "dà la data della dichiarazione e il campo `special` si assume noto con la notizia (la scheda). La vista del banco taglia la tabella "
     "come tutti i dati in più; la funzione decide ogni evento con la sola riga del suo annuncio e la composizione dell'indice del giorno 0. "
     "Le notizie dal 1° gennaio 2025 (ora di New York) si tolgono appena lette."),
    ("I127", "* **Gli speciali per anno** (I127, la scheda: contati prima del calcolo e senza guardare i prezzi): nei risultati gli speciali "
     "per anno di stacco fra tutti i simboli chiesti (membri dell'S&P 500 in un giorno qualunque dal 2016) e gli annunci che diventano "
     "eventi per anno del giorno 0; un anno senza nessuno si scrive come «anno senza eventi» e non si corregge a mano."),
    ("I149", "* **I dividendi regolari** (I149): quelli in contanti delle azioni societarie di Alpaca con i campi (`stock/dati/"
     "dividendi_campi.py`, lo stesso caricatore della I127, per tutti i simboli dei membri dell'S&P 500 dal 2016; gli stacchi dal 1° "
     "gennaio 2025 tolti appena letti). **Regolare** vuol dire `special` falso, `foreign` falso e nessun `sub_type` (la scheda); gli "
     "speciali sono della I127 e qui non si guardano; un dividendo non speciale con `special` o `foreign` vuoto non si indovina: si toglie e "
     "si conta; uno estero o con un sottotipo si toglie e si conta. Due dividendi regolari dello stesso simbolo con la stessa data di "
     "stacco (anche con importi diversi) fanno **un evento solo**, e si contano. L'importo non serve: il dividendo entra nel conto dalle "
     "barre di Alpaca (la colonna del dividendo del simulatore, accreditato a chi tiene il titolo alla chiusura prima dello stacco), come "
     "nelle chiusure rettificate."),
    ("I149", "* **L'evento e i giorni** (I149): ogni stacco regolare D dal 4 gennaio 2016 al 31 dicembre 2024 che è un giorno di borsa del "
     "calendario del banco (gli altri si saltano e si contano). La scheda assume la data di stacco **nota dal giorno di borsa prima** (Alpaca "
     "non dà la data della dichiarazione): all'evento del banco si dà come pubblicazione **l'inizio (00:00 di New York) del giorno di borsa "
     "prima di D**, così la forma C all'asta di chiusura (`BANCO.md`, 8 dicembre 2026) compra all'**asta di chiusura del giorno di borsa "
     "prima di D** e, con N = 1, vende all'**asta di chiusura di D**, con lo SPY venduto per lo stesso valore alla stessa asta (un ordine "
     "al giorno). Le azioni si calcolano con le chiusure del giorno di borsa due prima di D (la decisione del banco alla chiusura prima "
     "dell'asta). Il banco salta e conta gli stacchi con quella decisione prima del 2016 (gli stacchi del 4 e del 5 gennaio 2016). La tabella "
     "dei dividendi ha nell'indice la data di stacco D, dopo il giorno della pubblicazione assunta: la vista del banco la taglia più tardi "
     "del necessario, mai prima."),
    ("I149", "* **La notizia sul dividendo** (I149, punto 7 della scheda, prima del calcolo e senza i prezzi): fra le notizie dell'archivio "
     "di Alpaca (solo il **titolo**) quelle con il simbolo fra i loro simboli e la parola **«dividend»** (o «dividends», parola intera, "
     "senza badare a maiuscole e minuscole; «distribution» non conta: la scheda dice «dividend»). **La finestra**: dalla data di New York "
     "del giorno dopo lo stacco regolare prima dello stesso simbolo (fra quelli della scheda, anche prima del 2016 o tolti per altro; una "
     "notizia del giorno di quello stacco non conta), o dai 92 giorni di calendario prima di D (un trimestre) senza uno stacco prima, **fino "
     "alle 15:50 di New York del giorno d'ingresso** (il giorno di borsa prima di D, escluse le 15:50: l'ultimo momento per l'ordine "
     "all'asta di chiusura; precisazione della scheda dell'8 dicembre 2026). **Si toglie e si conta** lo stacco con la prima notizia della "
     "finestra **dopo il giorno di borsa due prima di D** (cioè meno di 2 giorni di borsa prima dello stacco: il giorno d'ingresso prima "
     "delle 15:50, o i giorni senza borsa fra i due). **Una notizia uscita dalle 15:50 del giorno d'ingresso in poi non toglie niente**: "
     "l'ordine all'asta è già dato, e usarla sarebbe uno sguardo nel futuro (prima di questa precisazione la finestra arrivava al giorno "
     "prima di D e toglieva anche questi casi). **Senza nessuna notizia** nella finestra fino alle 15:50 lo stacco resta (la scheda toglie "
     "solo le notizie tardive; la data si assume nota) e si conta, con a parte quelli che hanno una notizia dopo le 15:50. **Il limite "
     "delle mezze sedute** (`BANCO.md`): le 15:50 non ne tengono conto; una notizia fra le 12:50 e le 15:50 di un giorno d'ingresso che è "
     "una mezza seduta (ordini all'asta fino alle 12:50) toglierebbe un evento con un fatto uscito dopo l'asta: si contano le notizie che "
     "tolgono un evento in quella fascia, in tutti i giorni (un massimo). Le notizie prima del 1° gennaio 2016 non ci sono (l'archivio "
     "comincia lì): per gli stacchi dei primi mesi del 2016 una notizia tardiva può nascondere una dichiarazione più vecchia fuori "
     "dall'archivio (si toglie lo stesso: la lettura prudente)."),
    ("I149", "* **L'S&P 500, i pesi e il massimo** (I149): l'S&P 500 del giorno della pubblicazione assunta (il giorno di borsa prima di D, "
     "`universo` «sp500» del banco: la composizione dell'ultimo fine mese uguale o prima). Pesi uguali, il 2% del conto per stacco (la "
     "scheda). Tutti gli stacchi di un giorno hanno la stessa pubblicazione: oltre i 40 eventi aperti il banco prende i primi in **ordine "
     "alfabetico** (la scheda) e conta gli altri; con N = 1 le uscite della stessa asta lasciano il posto prima delle entrate."),
    ("I149", "* **I costi** (I149): quelli del banco per ogni ordine all'asta (`p011.costi_per`, metà scarto e slittamento come un ordine a "
     "mercato, come la prova 73; `BANCO.md`), non i «4-5 punti base per giro» della stima dello scettico (che resta una previsione, sezione "
     "6 della scheda). La misura dell'esercizio anticipato delle opzioni non si usa (la scheda: dati a pagamento)."),
    ("I149", "* **Il controllo dei dividendi** (I149, controllo dei dati della revisione del banco dell'8 dicembre 2026, non cambia nessuna "
     "regola): gli eventi vengono da `dividendi_campi`, il dividendo nel conto dalle barre di Alpaca (`p003.prepara_titolo`, archivio "
     "`azioni_allora`): due caricatori e due archivi. Nei risultati, accanto, si contano gli eventi entrati con il dividendo zero nella "
     "barra del giorno dello stacco (o senza la barra) e quelli con un importo diverso di oltre l'1% da quello di `dividendi_campi` (per i "
     "doppi, il primo importo; un dividendo speciale dello stesso giorno entra nella barra e conta come diverso); se insieme sono più "
     "dell'1% degli eventi entrati, una riga accanto all'esito lo dice al revisore (un dividendo mancante costa 50-100 punti base, il "
     "guadagno atteso è di 1-5)."),
]

REGISTRATE = ("I127", "I149")


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea registrata di questo lotto; dopo un calcolo, anche quello che i caricatori
    hanno letto e quello che il calcolo ha contato."""
    if codice not in REGISTRATE:
        return []
    return [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()] + righe_contati(codice)


# --- I127: gli annunci dei dividendi speciali (forma C, comprato, N = 19, ingresso al giorno +2) ----------------------------------------
def titolo_speciale(titolo: str) -> bool:
    """Il titolo ha la parola «special» e la parola «dividend» o «distribution» (anche al plurale, maiuscole o minuscole)."""
    return bool(SPECIALE.search(titolo)) and bool(DIVIDENDO.search(titolo))


def _vero_o_falso(x: Any) -> bool | None:
    """Vero o falso (anche di numpy); tutto il resto (None, un numero vuoto, un testo) è un campo che manca."""
    return bool(x) if isinstance(x, (bool, np.bool_)) else None


def _data_ny(t: pd.Timestamp) -> date:
    return t.tz_convert(NY).date() if t.tzinfo is not None else t.date()


def speciali_della_scheda(div: pd.DataFrame) -> tuple[list[tuple[str, date, float]], dict[str, set]]:
    """I dividendi speciali della scheda (special vero, foreign falso, senza sub_type), in ordine di simbolo e di stacco, una volta sola;
    gli speciali esteri o con un sottotipo e i dividendi senza i campi si contano."""
    conti: dict[str, set] = {"speciali": set(), "esteri_o_sottotipo": set(), "campi_vuoti": set()}
    visti, out = set(), []
    for s, g, x, sp, fo, sub in zip(div["simbolo"], div["stacco"], div["importo"], div["special"], div["foreign"], div["sub_type"]):
        sp, fo = _vero_o_falso(sp), _vero_o_falso(fo)
        if sp is None or (sp is True and fo is None):
            conti["campi_vuoti"].add((s, g))
            continue
        if sp is not True:
            continue
        if fo is not False or str(sub or ""):
            conti["esteri_o_sottotipo"].add((s, g))
            continue
        if (s, g, float(x)) in visti:
            continue
        visti.add((s, g, float(x)))
        conti["speciali"].add((s, g))
        out.append((s, g, float(x)))
    return sorted(out), conti


def annunci_speciali(div: pd.DataFrame, notizie: pd.DataFrame, finestra: int = FINESTRA, dal: date = NOTIZIE_DAL
                     ) -> tuple[pd.DataFrame, dict[str, set]]:
    """Scheda I127: per ogni speciale (`speciali_della_scheda`), la prima notizia con il simbolo fra i suoi e «special» e «dividend» (o
    «distribution») nel titolo, con la data di New York dallo stacco meno `finestra` giorni allo stacco meno 1. La tabella degli annunci ha
    nell'indice l'ora di quella notizia (UTC) e le colonne simbolo, stacco, importo. Si saltano e si contano: lo speciale entro `finestra`
    giorni dallo stacco dello speciale prima dello stesso titolo; quello con la finestra che comincia prima di `dal` (l'archivio delle
    notizie); quello senza notizia."""
    speciali, conti = speciali_della_scheda(div)
    conti.update({"secondo_nei_60": set(), "finestra_prima": set(), "senza_notizia": set()})
    per_simbolo: dict[str, list[tuple[date, pd.Timestamp]]] = {}
    for t, simboli, titolo in zip(notizie.index, notizie["simboli"], notizie["titolo"]):
        if titolo_speciale(str(titolo)):
            for s in simboli:
                per_simbolo.setdefault(s, []).append((_data_ny(t), t))
    for v in per_simbolo.values():
        v.sort()
    righe, prima = [], {}
    for s, g, x in speciali:
        precedente, prima[s] = prima.get(s), g
        if precedente is not None and (g - precedente).days <= finestra:
            conti["secondo_nei_60"].add((s, g))
            continue
        inizio = g - timedelta(days=finestra)
        if inizio < dal:
            conti["finestra_prima"].add((s, g))
            continue
        v = per_simbolo.get(s, [])
        k = bisect.bisect_left(v, (inizio,))
        trovate = [t for d, t in v[k:] if d < g]
        if not trovate:
            conti["senza_notizia"].add((s, g))
            continue
        righe.append((min(trovate), s, g, x))
    righe.sort(key=lambda r: (r[0], r[1], r[2]))
    indice = pd.DatetimeIndex([r[0] for r in righe], name="creata")
    indice = indice.tz_localize("UTC") if indice.tz is None else indice.tz_convert("UTC")
    tab = pd.DataFrame({"simbolo": [r[1] for r in righe], "stacco": [r[2] for r in righe], "importo": [r[3] for r in righe]},
                       index=indice)
    return tab, conti


def dividendi_speciali(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I127: per ogni annuncio (l'ora della prima notizia), il giorno 0 (lo stesso giorno se la notizia esce prima delle 9:30 di un
    giorno di borsa, altrimenti il giorno di borsa dopo); se il titolo è nell'S&P 500 nel giorno 0, l'evento con la sola data del giorno +1
    (il banco entra all'apertura del giorno +2 ed esce dopo N = 19 giorni di borsa, all'apertura del +21)."""
    ann = vista.extra("annunci_speciali")
    cal = vista.giorni
    pos = {d: i for i, d in enumerate(cal)}
    membri: dict[date, set[str]] = {}
    out = []
    for t, s in zip(ann.index, ann["simbolo"]):
        g0 = banco.giorno_d_ingresso(t.to_pydatetime(), cal)
        if g0 is None or g0 > FINO or pos[g0] + 1 >= len(cal):
            _segna("I127", "giorno0_fuori", [(s, g0 or _data_ny(t))])
            continue
        if g0 not in membri:
            membri[g0] = set(vista.membri(g0))
        if s not in membri[g0]:
            _segna("I127", "fuori_sp500", [(s, g0)])
            continue
        _segna("I127", "eventi", [(s, g0)])
        out.append(Evento(s, cal[pos[g0] + 1]))
    return out


def _finti(simboli: Iterable[str]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Dividendi e notizie finti (senza rete), dal 2015 al 2025 (quelli dal 2025 si tolgono come nel caricatore vero): per ogni titolo
    quattro dividendi regolari l'anno con la loro notizia; uno speciale l'anno con probabilità 1/4 (1 su 20 estero, 1 su 20 restituzione
    di capitale), con la notizia dell'annuncio fra 3 e 45 giorni prima dello stacco nell'85% dei casi, un promemoria due giorni dopo e,
    prima, una notizia con «especially» che non conta."""
    div, nt = [], []

    def notizia(g: date, ora: int, minuto: int, simboli: tuple[str, ...], titolo: str) -> None:
        nt.append((datetime.combine(g, time(ora, minuto), NY), simboli, titolo))
    for s in sorted(set(simboli) - {SPY, "MANCA"}):
        rng = np.random.default_rng(zlib.crc32(s.encode()) + 127)
        for a in range(2015, 2026):
            for m in (3, 6, 9, 12):
                g = date(a, m, int(rng.integers(5, 25)))
                div.append({"simbolo": s, "stacco": g, "importo": 0.5, "special": False, "foreign": False, "sub_type": ""})
                notizia(g - timedelta(days=20), 8, 0, (s,), f"{s} Declares Quarterly Dividend")
            if rng.random() < 0.25:
                g = date(a, int(rng.integers(1, 13)), int(rng.integers(1, 29)))
                u = rng.random()
                div.append({"simbolo": s, "stacco": g, "importo": round(float(rng.uniform(0.5, 5.0)), 2), "special": True,
                            "foreign": bool(u < 0.05), "sub_type": "return_of_capital" if 0.05 <= u < 0.1 else ""})
                if rng.random() < 0.85:
                    k = int(rng.integers(3, 46))
                    notizia(g - timedelta(days=k), int(rng.integers(0, 24)), int(rng.integers(0, 60)), (s,),
                            f"{s} Declares Special Cash Dividend")
                    notizia(g - timedelta(days=k - 2), 12, 0, (s, SPY), f"Reminder: {s} special dividends ahead")
                    notizia(g - timedelta(days=k + 1), 12, 0, (s,), f"{s} especially strong quarter; dividend unchanged")
    d = dividendi_campi.tabella(r for r in div if r["stacco"] <= FINO)             # tolti appena letti, come il caricatore vero
    t = pd.DataFrame({"simboli": [x[1] for x in nt], "titolo": [x[2] for x in nt]},
                     index=pd.DatetimeIndex([x[0] for x in nt], name="creata").tz_convert("UTC"))
    t = t[t.index < pd.Timestamp(FINO + timedelta(days=1), tz=NY)].sort_index(kind="stable")
    return d, t


def carica_speciali(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I127: i dividendi con i campi e le notizie sui dividendi (finti con `finta`), uniti nella tabella degli annunci (l'ora della prima
    notizia nell'indice). I conteggi dell'idea ripartono da zero: il banco chiama il caricatore una volta, prima del segnale."""
    CONTATI.pop("I127", None)
    INFO.pop("I127", None)
    voluti = sorted(set(simboli) - {SPY})
    if finta:
        div, nt = _finti(voluti)
    else:
        div = dividendi_campi.dividendi(voluti)
        nt = dividendi_campi.titoli_sui_dividendi(voluti)
        _segna("I127", "senza_dati", ((s, FINO) for s in div.attrs.get("senza", ())))
    ann, conti = annunci_speciali(div, nt)
    for k, v in conti.items():
        _segna("I127", k, v)
    INFO["I127"] = [f"dividendi in contanti {len(div)} di {div['simbolo'].nunique() if len(div) else 0} simboli (chiesti {len(voluti)})",
                    f"notizie con «dividend» o «distribution» nel titolo {len(nt)}" + (" (finte)" if finta else ""),
                    f"annunci con la notizia {len(ann)}"]
    return {"annunci_speciali": ann}


# --- I149: il giorno dello stacco del dividendo (forma C all'asta di chiusura, comprato, N = 1) ---------------------------------------
def dividendi_regolari(div: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, set]]:
    """Scheda I149: i dividendi regolari (special falso, foreign falso, senza sub_type), uno per simbolo e data di stacco, in una tabella con
    la data di stacco nell'indice e le colonne simbolo e importo (il primo importo per data); gli speciali non si guardano (sono della
    I127); i dividendi non speciali con un campo vuoto, quelli esteri o con un sottotipo e i doppi si contano."""
    conti: dict[str, set] = {"campi_vuoti_reg": set(), "esteri_o_sottotipo_reg": set(), "doppi": set()}
    visti: dict[tuple[str, date], float] = {}
    for s, g, x, sp, fo, sub in zip(div["simbolo"], div["stacco"], div["importo"], div["special"], div["foreign"], div["sub_type"]):
        sp, fo = _vero_o_falso(sp), _vero_o_falso(fo)
        if sp is True:
            continue
        if sp is None or fo is None:
            conti["campi_vuoti_reg"].add((s, g))
            continue
        if fo is not False or str(sub or ""):
            conti["esteri_o_sottotipo_reg"].add((s, g))
            continue
        if (s, g) in visti:
            conti["doppi"].add((s, g))
            continue
        visti[(s, g)] = float(x)
    righe = sorted(visti, key=lambda r: (r[1], r[0]))
    tab = pd.DataFrame({"simbolo": [s for s, _ in righe], "importo": [visti[r] for r in righe]},
                       index=pd.Index([g for _, g in righe], dtype=object, name="stacco"))
    return tab, conti


def notizie_per_simbolo(notizie: pd.DataFrame) -> dict[str, list[tuple[date, datetime]]]:
    """Scheda I149: per ogni simbolo le notizie con la parola «dividend» nel titolo, come (data di New York, ora di New York senza fuso),
    in ordine."""
    out: dict[str, list[tuple[date, datetime]]] = {}
    for t, simboli, titolo in zip(notizie.index, notizie["simboli"], notizie["titolo"]):
        if not DIVIDENDO_SOLO.search(str(titolo)):
            continue
        ora = (t.tz_convert(NY) if t.tzinfo is not None else t).tz_localize(None).to_pydatetime()
        for s in simboli:
            out.setdefault(s, []).append((ora.date(), ora))
    for v in out.values():
        v.sort()
    return out


def stacchi_regolari(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I149: per ogni stacco regolare D dal 4 gennaio 2016 al 31 dicembre 2024 (un giorno di borsa), se la prima notizia con
    «dividend» e il simbolo nella finestra (dal giorno dopo lo stacco regolare prima dello stesso simbolo, o dai 92 giorni prima, **fino alle
    15:50 di New York del giorno d'ingresso**, il giorno di borsa prima di D: precisazione della scheda dell'8 dicembre 2026) non arriva
    dopo il giorno di borsa due prima di D, l'evento con la pubblicazione all'inizio del giorno di borsa prima di D: il banco (forma C
    all'asta di chiusura, N = 1) compra all'asta di chiusura di quel giorno e vende a quella di D. Una notizia dalle 15:50 del giorno
    d'ingresso in poi non toglie niente (sarebbe uno sguardo nel futuro): lo stacco resta come senza notizia, contato a parte."""
    reg, nt = vista.extra("dividendi_regolari"), vista.extra("notizie_dividendi")
    cal = vista.giorni
    pos = {d: i for i, d in enumerate(cal)}
    notizie = notizie_per_simbolo(nt)
    precedente: dict[str, date] = {}
    out = []
    for s, g in sorted(zip(reg["simbolo"], reg.index)):              # per simbolo, in ordine di stacco
        prima, precedente[s] = precedente.get(s), g
        if g < STACCHI_DAL or g > FINO:
            _segna("I149", "fuori_periodo", [(s, g)])
            continue
        i = pos.get(g)
        if i is None or i < GIORNI_PRIMA:
            _segna("I149", "stacco_fuori_calendario", [(s, g)])
            continue
        d1, d2 = cal[i - 1], cal[i - GIORNI_PRIMA]
        limite = datetime.combine(d1, banco.ULTIMA_ORA_ASTA)          # le notizie si guardano fino a qui (escluso)
        inizio = prima + timedelta(days=1) if prima is not None else g - timedelta(days=SENZA_PRECEDENTE)
        v = notizie.get(s, [])
        k = bisect.bisect_left(v, (inizio,))
        if k < len(v) and v[k][1] < limite:
            giorno, ora = v[k]
            if giorno > d2:
                _segna("I149", "notizia_tardi", [(s, g)])
                if giorno == d1 and ora.time() >= banco.ULTIMA_ORA_ASTA_MEZZA_SEDUTA:
                    _segna("I149", "notizia_tardi_pomeriggio", [(s, g)])
                continue
        else:
            _segna("I149", "senza_notizia_reg", [(s, g)])
            if k < len(v) and v[k][0] < g:                           # c'è, ma dopo l'ordine all'asta: non si guarda
                _segna("I149", "notizia_dopo_asta", [(s, g)])
        _segna("I149", "stacchi", [(s, g)])
        out.append(Evento(s, datetime.combine(d1, time(0, 0))))
    return out


def carica_regolari(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I149: i dividendi con i campi e le notizie sui dividendi (finti con `finta`, gli stessi della I127): la tabella dei dividendi regolari
    (la data di stacco nell'indice) e le notizie con «dividend» nel titolo (l'ora nell'indice). I conteggi dell'idea ripartono da zero."""
    CONTATI.pop("I149", None)
    INFO.pop("I149", None)
    IMPORTI_I149.clear()
    for k in CHIAVI_I149:                                # ogni conteggio nei risultati, anche quando è zero
        _segna("I149", k, [])
    voluti = sorted(set(simboli) - {SPY})
    if finta:
        div, nt = _finti(voluti)
    else:
        div = dividendi_campi.dividendi(voluti)
        nt = dividendi_campi.titoli_sui_dividendi(voluti)
        _segna("I149", "senza_dati", ((s, FINO) for s in div.attrs.get("senza", ())))
    reg, conti = dividendi_regolari(div)
    for k, v in conti.items():
        _segna("I149", k, v)
    IMPORTI_I149.update({(s, g): float(x) for s, g, x in zip(reg["simbolo"], reg.index, reg["importo"])})
    nt = nt[[bool(DIVIDENDO_SOLO.search(str(x))) for x in nt["titolo"]]]
    INFO["I149"] = [f"dividendi in contanti {len(div)} di {div['simbolo'].nunique() if len(div) else 0} simboli (chiesti {len(voluti)})",
                    f"regolari (uno per simbolo e data di stacco) {len(reg)}",
                    f"notizie con «dividend» nel titolo {len(nt)}" + (" (finte)" if finta else "")]
    return {"dividendi_regolari": reg, "notizie_dividendi": nt}


def controllo_dei_dividendi(c: dict) -> dict:
    """I149, controllo dei dati (revisione del banco dell'8 dicembre 2026; non cambia nessuna regola né l'esito): fra gli eventi entrati,
    quelli con il dividendo zero (o senza la barra) nella barra di Alpaca del giorno dello stacco (l'uscita, con N = 1) e quelli con un
    importo diverso di oltre l'1% da quello di `dividendi_campi` (`IMPORTI_I149`). Una volta per calcolo (in `c`)."""
    if "controllo_dividendi" in c:
        return c["controllo_dividendi"]
    barre = c.get("barre") or {}
    per_giorno: dict[str, dict[date, float]] = {}
    zero, diversi, senza_importo, n = set(), set(), set(), 0
    for ev in ((c.get("registri") or {}).get("costi") or {}).get("eseguiti", []):
        s, D = ev["simbolo"], ev["uscita"]
        if D is None:
            continue
        n += 1
        if s not in per_giorno:
            b = barre.get(s)
            per_giorno[s] = ({} if b is None or not len(b) else
                             dict(zip(banco.controlli.date_ny(b.index), b["dividendo"].to_numpy(float))))
        x = per_giorno[s].get(D, float("nan"))
        if not (np.isfinite(x) and x > 0):
            zero.add((s, D))
            continue
        atteso = IMPORTI_I149.get((s, D))
        if atteso is None or not atteso > 0:
            senza_importo.add((s, D))
        elif abs(x / atteso - 1) > SOGLIA_DIVIDENDI:
            diversi.add((s, D))
    quota = (len(zero) + len(diversi)) / n if n else 0.0
    c["controllo_dividendi"] = {"eventi": n, "zero": len(zero), "diversi": len(diversi), "senza_importo": len(senza_importo),
                                "quota": quota, "oltre": quota > SOGLIA_DIVIDENDI}
    return c["controllo_dividendi"]


def righe_accanto(codice: str, c: dict, e: dict) -> list[str]:
    """Le letture accanto (non cambiano l'esito). I149: il controllo dei dividendi nelle barre."""
    if codice != "I149" or c.get("g") is None:
        return []
    k = controllo_dei_dividendi(c)
    return [f"* **Il dividendo nelle barre** (I149, controllo dei dati, non cambia l'esito): fra i {k['eventi']} eventi entrati, "
            f"{k['zero']} con il dividendo zero (o senza la barra) nella barra di Alpaca del giorno dello stacco e {k['diversi']} con un "
            f"importo diverso di oltre l'1% da quello di `dividendi_campi`; insieme il {k['quota']:.1%} (soglia per il revisore 1%)"
            + (f"; {k['senza_importo']} senza l'importo di `dividendi_campi`" if k["senza_importo"] else "") + "."]


def righe_esito(codice: str, c: dict, e: dict) -> list[str]:
    """Accanto all'esito (non lo cambia). I149: se il controllo dei dividendi supera l'1% degli eventi entrati, la riga per il revisore."""
    if codice != "I149" or c.get("g") is None:
        return []
    k = controllo_dei_dividendi(c)
    if not k["oltre"]:
        return []
    return [f"* **Il controllo dei dividendi supera l'1%** (da leggere, non cambia l'esito): il {k['quota']:.1%} degli eventi entrati "
            f"({k['zero']} senza il dividendo nella barra del giorno dello stacco, {k['diversi']} con un importo diverso di oltre l'1%). "
            "**Da guardare dal revisore prima di ogni sì**: un dividendo mancante costa 50-100 punti base, il guadagno atteso è di 1-5."]


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I127", "C", dividendi_speciali, {"verso": 1, "giorni": 19, "universo": None, "finestra": FINESTRA, "famiglia": "dividendi",
                                           "scheda": _scheda("I127")}, carica=carica_speciali)
registra("I149", "C", stacchi_regolari, {"verso": 1, "giorni": 1, "universo": "sp500", "ordini": banco.ASTA, "famiglia": "dividendi",
                                         "scheda": _scheda("I149")}, carica=carica_regolari)
