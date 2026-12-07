"""Il banco di prova, lotto 3: i segnali delle idee sugli eventi dei dividendi (forma C), con le schede `banco/SCHEDA_Ixxx.md` committate
prima di qualsiasi calcolo. Importato, il file registra le idee in `banco.SEGNALI`; `python -m stock.prove.banco` lo carica da solo
(`banco.carica_lotti`).

    python -m stock.prove.banco --idea I127 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I127            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I127)

Registrata: I127 (gli annunci dei dividendi speciali). **Non registrata: I149** (il giorno dello stacco del dividendo): la sua scheda vuole
l'ingresso e l'uscita alle aste di chiusura, una forma che il banco di oggi non ha (`NON_REGISTRATE`). Nessuna usa la SEC.

I dati: i dividendi in contanti di Alpaca con i campi `special`, `foreign` e `sub_type` (`stock/dati/dividendi_campi.py`, caricatore nuovo
con la cache fuori dal repository) e i titoli delle notizie dell'archivio di Alpaca (`stock/dati/notizie.py`, prova 28b; mai nel
repository). Il caricatore della scheda unisce le due cose in una tabella degli annunci con **l'ora della prima notizia nell'indice**, il
momento in cui l'evento è pubblico per la scheda: la vista del banco la taglia come tutti i dati in più. Gli stacchi e le notizie dal 1°
gennaio 2025 si tolgono appena letti. Con `--finta` tutto è finto e non chiede niente alla rete. I punti che la scheda lascia aperti, chiusi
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

NON_REGISTRATE = {
    "I149": ("la scheda chiede l'ingresso e l'uscita **alle aste di chiusura**, dalla chiusura dell'ultimo giorno di borsa prima dello "
             "stacco alla chiusura del giorno dello stacco (N = 1), e lo dice da sola: «Nessuna delle cinque senza cambiarla». Il banco "
             "di oggi non ha questa forma: le forme C ed E comprano e vendono all'apertura (con l'apertura la finestra perderebbe proprio "
             "la notte dello stacco, sezione 2 della scheda), e il passo «notte» della forma B è un fondo solo, comprato all'asta di "
             "chiusura e venduto a quella di apertura, senza eventi per titolo né copertura con lo SPY. Serve un allargamento della forma "
             "C in `banco.py` (ingresso e uscita all'asta di chiusura, la copertura dello SPY in un solo ordine del giorno), scritto in "
             "`BANCO.md` prima di qualsiasi calcolo come gli allargamenti della forma B. Non si registra. I dati ci sono già: i dividendi "
             "regolari (special falso, foreign falso, senza sub_type) vengono dal caricatore nuovo `stock/dati/dividendi_campi.py`."),
}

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
]

REGISTRATE = ("I127",)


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


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I127", "C", dividendi_speciali, {"verso": 1, "giorni": 19, "universo": None, "finestra": FINESTRA, "famiglia": "dividendi",
                                           "scheda": _scheda("I127")}, carica=carica_speciali)
