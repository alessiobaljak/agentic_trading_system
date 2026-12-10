"""Il banco di prova, lotto 5: i segnali delle idee della forma D (rotazione fra fondi, e i suoi due allargamenti) con la loro
scheda (`BANCO.md`, `banco/SCHEDA_Ixxx.md`, committate prima di qualsiasi calcolo). Importato, il file registra le idee in `banco.SEGNALI`;
`python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I139 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I139            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I139)

Registrate: I139 (il momento a tre anni fra 37 fondi azionari americani, i 4 migliori), I141 (le piccolissime, IWC, dopo un mese in
cui il mercato ha battuto i contanti; lo SPY dopo gli altri mesi) e, dall'8 dicembre 2026 con i due allargamenti della forma D scritti in
`BANCO.md` quel giorno prima del calcolo: I126 (i mesi «con notizie» sui settori: 3 fondi nei mesi ripetitivi e con notizie, tutti i 10
nei terzi mesi, `k` «variabile») e I97 (ANGL comprato e HYG venduto allo scoperto, metà del conto per parte riportata a metà ogni mese
all'asta di chiusura, la `coppia` fissa). Nessuna usa la SEC.

Ogni segnale legge solo la `vista` del banco: le chiusure rettificate di Alpaca dei fondi fino alla chiusura del giorno della decisione e,
per la I141, il DTB3 di FRED con la data in cui è pubblico nell'indice (il caricatore della I118, `banco_lotto1.carica_dtb3`: il giorno
lavorativo dopo l'osservazione, alle 16:15 di New York); nessun caricatore nuovo, i prezzi dei fondi vengono da Alpaca nel lavoro di GitHub
come gli altri e quello che viene dal 1° gennaio 2025 il banco lo toglie appena letto. I punti che le schede lasciano aperti, chiusi con la
lettura più prudente prima di qualsiasi calcolo: `AMBIGUITA`; quello che il calcolo conta (`CONTATI`) si scrive nei risultati, accanto.

**Con `--finta`**: dall'8 dicembre 2026 le fonti finte del banco danno prezzi finti anche ai fondi della scheda della forma D
(`banco.fondi_della_scheda`), così `--finta` gira fino in fondo con le posizioni (prima la I139 e la I141 restavano in contanti). I test
(`stock/tests/test_banco_lotto5.py`) fanno girare tutto il calcolo, l'esame e il testo con le fonti finte più i fondi delle schede.
"""
from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from datetime import date
from typing import Any

from stock.prove import banco
from stock.prove import banco_lotto1 as l1
from stock.prove import banco_lotto4b as l4b
from stock.prove.banco import SPY, Vista, registra

# Le idee del lotto che il banco non sa ancora provare, con il perché: nessuna dall'8 dicembre 2026.
NON_REGISTRATE: dict[str, str] = {}

# I126: i 10 fondi di settore esistenti nel 2016 (XLC, nato nel giugno 2018, fuori), 3 fondi nei mesi ripetitivi e con notizie
SETTORI = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "XLRE")
K_I126 = 3

# I139: 37 fondi azionari americani non a leva esistenti nel 2016, il decimo più alto arrotondato in su (k = 4), il rendimento di 36 mesi
INDICE_E_STILE = ("SPY", "QQQ", "DIA", "MDY", "IJR", "IWM", "IWF", "IWD", "IWO", "IWN")
INDUSTRIE = ("XAR", "XBI", "XES", "XHB", "XHE", "XHS", "XME", "XOP", "XPH", "XRT", "XSD", "XSW", "XTL", "XTN", "KBE", "KRE", "KIE")
FONDI_I139 = (*INDICE_E_STILE, *SETTORI, *INDUSTRIE)
K_I139 = math.ceil(len(FONDI_I139) / 10)
MESI_I139 = 36

# I141: le piccolissime (Russell Microcap) e il mercato grande
PICCOLE, GRANDI = "IWC", SPY

# I97: gli angeli caduti comprati e le obbligazioni ad alto rendimento vendute allo scoperto
ANGELI, ALTO_RENDIMENTO = "ANGL", "HYG"

REGISTRATE = ("I139", "I141", "I126", "I97")

# Quello che il calcolo conta (idea → chiave → l'insieme dei casi, così rifare il conto non li conta due volte): va nei risultati con le
# ambiguità (`ambiguita_di`).
CONTATI: dict[str, dict[str, set]] = {}
NOMI_CONTATI = {
    "storia_corta": "decisioni senza la fine mese di 36 mesi prima nel calendario del banco (in contanti)",
    "senza_chiusure": "fondi senza una delle due chiusure, contati per decisione (quel mese in contanti)",
    "senza_r": "decisioni senza il rendimento dello SPY oltre i contanti (in contanti)",
    "alla_pari": "decisioni con il rendimento dello SPY oltre i contanti esattamente zero (lo SPY)",
}

# (le idee a cui vale, il testo); «tutte»: le idee registrate di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("I139 I141 I126", "* **I dati** (lotto 5): le chiusure rettificate di Alpaca dei fondi della scheda (la vista del banco, con il calendario "
     "dal 2 novembre 2015 al 31 dicembre 2024) e, per la I141, il DTB3 di FRED; nessun caricatore nuovo e nessun dato della SEC. Le "
     "decisioni sono quelle della forma D del banco: ogni ultimo giorno di borsa del mese, da fine gennaio 2016 a fine novembre 2024; "
     "un mese in cui un fondo dell'elenco non ha il segnale (o la chiusura del giorno) sta in contanti, e si conta sotto."),
    ("I139", "* **Il rendimento dei 36 mesi** (I139): la chiusura rettificata del fondo nel giorno della decisione D divisa quella "
     "dell'ultimo giorno di borsa del mese 36 mesi prima del mese di D (nel calendario del banco: per D il 30 novembre 2018, il 30 "
     "novembre 2015), meno 1. Servono tutte e due le chiusure di quel fondo in quei due giorni (nessun prezzo preso da un altro giorno, "
     "come le I118 e I120); senza, il fondo non ha il segnale e il mese sta in contanti (la regola della forma D), contato."),
    ("I139", "* **Il primo mese** (I139): il calendario e le barre del banco partono dal 2 novembre 2015 (`banco.CALENDARIO_DAL`, "
     "`p027.DAL`), quindi la prima fine mese con 36 mesi di prezzi è il **30 novembre 2018** (dalla chiusura del 30 novembre 2015): "
     "73 decisioni, da fine novembre 2018 a fine novembre 2024. La scheda (sezione 4) scrive fra parentesi «fine 2017», una stima fatta "
     "come se l'archivio avesse i prezzi da inizio 2015, che non ha: vale la regola scritta («dal primo mese con 36 mesi di prezzi "
     "nell'archivio delle prove»). I 34 mesi prima stanno in contanti e non entrano nell'esame (la serie comincia dalla prima "
     "esecuzione, come le prove 13 e 70)."),
    ("I139", "* **L'elenco e la scelta** (I139): i 37 fondi della scheda, fissi (lo SPY è fra i fondi e resta anche il confronto "
     "dell'esame); k = 4, il decimo più alto di 37 arrotondato in su; a pari rendimento in ordine alfabetico (la regola della forma D). Un "
     "fondo con il segnale ma senza la chiusura del giorno della decisione mette anche lui il mese in contanti (la forma D)."),
    ("I141", "* **Il rendimento dello SPY oltre i contanti** (I141): R = la chiusura rettificata dello SPY di Alpaca (la vista del banco) "
     "dell'ultimo giorno di borsa del mese della decisione divisa quella dell'ultimo giorno di borsa del mese prima, meno 1, meno i "
     "contanti degli stessi giorni composti giorno per giorno (lo stesso conto della I120, `banco_lotto4b.rendimento_oltre`). **R > 0 "
     "(strettamente): IWC; R zero o sotto: lo SPY** (la scheda: «zero o negativo»). Senza una delle due chiusure dello SPY o senza il "
     "DTB3: niente segnale, il mese in contanti (la forma D), contato."),
    ("I141", "* **I contanti del segnale** (I141): il DTB3 composto come il banco (`p054.contanti`: per ogni giorno il DTB3 dell'ultima "
     "osservazione prima del giorno, /360, per i giorni di calendario dalla chiusura prima). **Nella vista il DTB3 entra con la data "
     "della pubblicazione** (il giorno lavorativo dopo l'osservazione, alle 16:15 di New York, come le I118 e I120): alla chiusura della "
     "decisione il tasso del giorno prima non è ancora pubblico, e per l'ultimo giorno vale quello prima (la lettura prudente: un giorno "
     "di interessi)."),
    ("I141", "* **La forma** (I141): la forma D del banco con i due fondi IWC e SPY e k = 1; il segnale dà 1 al fondo da tenere e 0 "
     "all'altro (verso +1), così l'ordine alfabetico della forma D (IWC prima di SPY) non decide mai, nemmeno con R = 0. Se uno dei due "
     "fondi non ha la chiusura del giorno della decisione, quel mese sta in contanti (la regola della forma D) anche se il fondo da "
     "tenere ce l'ha. Il rischio scritto nella scheda (il prezzo del fondo si aggiorna subito anche quando le sue azioni scambiano poco) "
     "resta: si legge, non si corregge."),
    ("I126", "* **La forma** (I126): la forma D del banco con il primo allargamento di `BANCO.md` dell'8 dicembre 2026 (`k` «variabile»): "
     "a ogni fine mese il segnale dà i fondi da tenere il mese dopo, a pesi uguali per il 98% del conto, con gli ordini all'apertura del "
     "giorno di borsa dopo. I 10 fondi della scheda (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY, XLRE; XLC, nato nel giugno 2018, fuori); "
     "lo SPY per il mercato (non si compra). Un mese in cui il segnale non dà l'elenco, o un fondo dei 10 non ha la chiusura del giorno "
     "della decisione, sta in contanti (anche nei terzi mesi: la regola della forma D, la lettura prudente), contato nei risultati."),
    ("I126", "* **Il rendimento oltre il mercato** (I126): per un mese, la chiusura rettificata del fondo dell'ultimo giorno di borsa del "
     "mese divisa quella dell'ultimo giorno di borsa del mese prima, meno 1, meno lo stesso conto dello SPY (le chiusure della vista del "
     "banco; nessun prezzo preso da un altro giorno). Un fondo senza una delle due chiusure non ha il valore: il mese in contanti (la "
     "scheda vuole i 3 fra tutti i 10)."),
    ("I126", "* **I mesi** (I126, sezione 3 della scheda): t è il mese dopo quello della decisione. **t ripetitivo** (febbraio, maggio, "
     "agosto, novembre): i **3** fondi con il rendimento oltre il mercato **più alto** nel mese t − 1 (quello appena finito, con notizie). "
     "**t con notizie** (gennaio, aprile, luglio, ottobre): i **3** con quello **più basso** nel mese t − 2 (l'ultimo ripetitivo: due mesi "
     "prima, nr(t) della tabella 9). **t terzo mese** (marzo, giugno, settembre, dicembre): **tutti i 10** a pesi uguali, senza guardare i "
     "rendimenti (la scheda: «non in contanti»). A pari valore in ordine alfabetico (come la forma D). La prima decisione è la fine di "
     "gennaio 2016 (febbraio, ripetitivo: il rendimento di gennaio 2016 dalla chiusura del 31 dicembre 2015); l'ultima la fine di "
     "novembre 2024 (dicembre, terzo mese)."),
    ("I97", "* **La forma** (I97): la forma D del banco con il secondo allargamento di `BANCO.md` dell'8 dicembre 2026, la coppia fissa di "
     "fondi (`coppia`, come la prova 63): **ANGL comprato e HYG venduto allo scoperto, il 50% del valore del conto ciascuno**, nessun "
     "segnale e nessun parametro (la scheda). L'ingresso all'apertura del primo giorno di borsa del 2016 (la scheda: «si parte "
     "all'apertura del primo giorno di borsa di gennaio 2016»), con le azioni calcolate sulle chiusure del 31 dicembre 2015; i riporti a "
     "metà all'asta di chiusura dell'ultimo giorno di borsa di ogni mese da gennaio 2016 a novembre 2024 (107 riporti), con le chiusure "
     "di quel giorno (solo la taglia); a fine dicembre 2024 la chiusura di tutto del banco."),
    ("I97", "* **I dati e i costi** (I97): le barre e le chiusure rettificate di Alpaca di ANGL e HYG (le cedole mensili dentro: le "
     "incassa il comprato, le paga il venduto) e dello SPY per l'esame; nessun caricatore nuovo. I costi del banco per ogni ordine all'asta "
     "(`p011.costi_per`: per un fondo senza lo scarto misurato 5 punti base più 2) e il prestito di HYG allo 0,5% l'anno ogni notte, 1% con "
     "i costi doppi (la scheda: nei periodi agitati il costo vero può salire; non si misura, si scrive). Senza le barre di uno dei due "
     "fondi il programma si ferma."),
    ("I97", "* **Quello che la coppia non copre** (I97, la scheda): ANGL e HYG hanno durata e qualità diverse (più BB in ANGL): la "
     "differenza contiene anche i tassi e il rischio di credito; non si copre, la regola resta la più semplice. Nessun segnale sui "
     "declassamenti recenti (chiederebbe i giudizi storici delle agenzie, a pagamento: sarebbe un'altra variante)."),
]


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def righe_contati(codice: str) -> list[str]:
    """La riga dei conteggi di un'idea (vuota se il calcolo non ne ha fatti)."""
    c = CONTATI.get(codice)
    if not c:
        return []
    return ["* **Contati nel calcolo** (quanto pesano le regole scritte prima): "
            + "; ".join(f"{nome}: {len(c[k])}" for k, nome in NOMI_CONTATI.items() if k in c) + "."]


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea registrata di questo lotto; dopo un calcolo, anche i suoi conteggi."""
    if codice not in REGISTRATE:
        return []
    return [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()] + righe_contati(codice)


# --- attrezzi --------------------------------------------------------------------------------------------------------------------------
def rendimento_fra(vista: Vista, simbolo: str, inizio: date, fine: date) -> float | None:
    """La chiusura rettificata di `simbolo` in `fine` divisa quella in `inizio`, meno 1, con le chiusure della vista di quei due giorni
    (nessun prezzo preso da un altro giorno); None se ne manca una (o se `fine` è dopo la vista)."""
    ch = vista.chiusure
    if simbolo not in ch.columns or inizio not in ch.index or fine not in ch.index:
        return None
    p0, p1 = float(ch.at[inizio, simbolo]), float(ch.at[fine, simbolo])
    if not (math.isfinite(p0) and math.isfinite(p1)) or p0 <= 0:
        return None
    return p1 / p0 - 1.0


# --- I139: il momento a tre anni fra i fondi (forma D, k = 4) -------------------------------------------------------------------------
def momento_lungo(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I139: per ogni fondo il rendimento totale dalla chiusura dell'ultimo giorno di borsa del mese `mesi` (36) mesi prima di
    quello di `giorno` alla chiusura di `giorno`; un fondo senza una delle due chiusure non ha il segnale."""
    inizio = l4b.ultimo_del_mese(vista.giorni, *l4b.aggiungi_mesi(giorno.year, giorno.month, -int(p["mesi"])))
    if inizio is None:
        _segna("I139", "storia_corta", [giorno])
        return {}
    out = {}
    for s in fondi:
        r = rendimento_fra(vista, s, inizio, giorno)
        if r is None:
            _segna("I139", "senza_chiusure", [(giorno, s)])
        else:
            out[s] = r
    return out


# --- I141: le piccolissime dopo un mese buono del mercato (forma D, k = 1) -------------------------------------------------------------
def piccole_dopo_il_mercato(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I141: R = il rendimento dello SPY nel mese di `giorno` oltre i contanti; con R > 0 vale 1 il fondo delle piccolissime e 0
    lo SPY, con R zero o sotto il contrario; senza R niente (il mese in contanti)."""
    r = l4b.rendimento_oltre(vista, giorno.year, giorno.month, l4b.dtb3_visibile(vista))
    if r is None:
        _segna("I141", "senza_r", [giorno])
        return {}
    if r == 0:
        _segna("I141", "alla_pari", [giorno])
    piccole, grandi = p["piccole"], p["grandi"]
    return {piccole: 1.0, grandi: 0.0} if r > 0 else {piccole: 0.0, grandi: 1.0}


# --- I126: i mesi «con notizie» sui settori al netto del mercato (forma D con k «variabile») -------------------------------------
def oltre_il_mercato(vista: Vista, fondi: Sequence[str], anno: int, mese: int) -> dict[str, float] | None:
    """Il rendimento di ogni fondo nel mese (dall'ultimo giorno di borsa del mese prima all'ultimo del mese, chiusure rettificate della
    vista) meno quello dello SPY negli stessi giorni; i fondi senza una delle due chiusure restano fuori; None senza lo SPY o senza i
    due giorni nel calendario della vista."""
    giorni = vista.giorni
    fine = l4b.ultimo_del_mese(giorni, anno, mese)
    inizio = l4b.ultimo_del_mese(giorni, *l4b.aggiungi_mesi(anno, mese, -1))
    if fine is None or inizio is None:
        return None
    m = rendimento_fra(vista, SPY, inizio, fine)
    if m is None:
        return None
    out = {}
    for s in fondi:
        r = rendimento_fra(vista, s, inizio, fine)
        if r is not None:
            out[s] = r - m
    return out


def scelta_i126(vista: Vista, giorno: date, fondi: Sequence[str], k: int = K_I126) -> list[str] | None:
    """Scheda I126, sezione 3: i fondi da tenere a pesi uguali nel mese t dopo `giorno` (in ordine alfabetico). t ripetitivo (febbraio,
    maggio, agosto, novembre): i k con il rendimento oltre il mercato più alto nel mese t − 1; t con notizie (gennaio, aprile, luglio,
    ottobre): i k con quello più basso nel mese t − 2; t terzo mese: tutti i fondi. A pari valore in ordine alfabetico (come la forma D);
    None se un fondo non ha il valore (il mese in contanti, come la forma D con k «variabile»)."""
    a, m = l4b.aggiungi_mesi(giorno.year, giorno.month, 1)
    posto = (m - 1) % 3                       # 0: t «con notizie», 1: t «ripetitivo», 2: il terzo mese
    if posto == 2:
        return sorted(fondi)
    x = oltre_il_mercato(vista, fondi, *l4b.aggiungi_mesi(a, m, -2 if posto == 0 else -1))
    if x is None or len(x) < len(set(fondi)):
        return None
    verso = 1 if posto == 1 else -1           # ripetitivo: continua (i più alti); con notizie: torna indietro (i più bassi)
    return sorted(sorted(x, key=lambda s: (-verso * x[s], s))[:k])


def mesi_con_notizie(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> list[str] | None:
    """Scheda I126 nella forma D con k «variabile»: l'elenco dei fondi da tenere nel mese dopo `giorno` (`scelta_i126`, con i 3 fondi della
    scheda nei mesi ripetitivi e con notizie e tutti nei terzi mesi); None senza i valori (il mese in contanti)."""
    return scelta_i126(vista, giorno, fondi, int(p["fondi_scelti"]))


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I139", "D", momento_lungo, {"verso": 1, "k": K_I139, "fondi": FONDI_I139, "mesi": MESI_I139, "famiglia": "il momento",
                                      "scheda": _scheda("I139")})
registra("I141", "D", piccole_dopo_il_mercato, {"verso": 1, "k": 1, "fondi": (PICCOLE, GRANDI), "piccole": PICCOLE, "grandi": GRANDI,
                                                "famiglia": "piccole contro grandi", "scheda": _scheda("I141")}, carica=l1.carica_dtb3)
registra("I126", "D", mesi_con_notizie, {"k": banco.VARIABILE, "fondi": SETTORI, "fondi_scelti": K_I126, "famiglia": "settori",
                                         "scheda": _scheda("I126")})
registra("I97", "D", banco.nessun_segnale, {"coppia": (ANGELI, ALTO_RENDIMENTO), "famiglia": "obbligazioni delle aziende",
                                            "scheda": _scheda("I97")})
