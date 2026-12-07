"""Il banco di prova, lotto 1: i segnali delle idee della coda con la loro scheda (`BANCO.md`, `banco/SCHEDA_Ixxx.md`, committate prima di
qualsiasi calcolo). Importato, il file registra le idee in `banco.SEGNALI`; `python -m stock.prove.banco` lo carica da solo
(`banco.carica_lotti`).

    python -m stock.prove.banco --idea I136 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I136            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I136)

Registrate: I118 (la coasimmetria), I128 (i numeri tondi), I131 (le misure dai rendimenti del mese), I136 (la convessità del percorso),
I138 (i giorni in calo), I146 (le plusvalenze latenti a V), I155 (il volume insolito), I96 (il seguito del mese nelle azioni molto
scambiate), I71 (le coppie di azioni), I103 (le due classi della stessa azienda). **Non registrata: I148** (`NON_REGISTRATE`).

Ogni segnale legge solo la `vista` del banco: le chiusure rettificate, le barre e i dati in più fino al giorno della decisione. Le forme C
ed E ricevono la vista fino al 31 dicembre 2024: qui le coppie si costruiscono giorno per giorno, ognuna con i soli dati fino alla sua
decisione (i test cambiano i dati dopo e controllano che le decisioni di prima non cambino). I dati in più (volumi, azioni in
circolazione, DTB3, dividendi) vengono dai caricatori che ci sono già (`archivio.carica`, `p039.carica_dati`, `banco.tassi_dei_buoni`,
`integrazioni.azioni_complete`), con la data in cui sono pubblici nell'indice; con `--finta` sono finti e non chiedono niente alla rete.
I punti che le schede lasciano aperti, chiusi con la lettura più prudente prima di qualsiasi calcolo: `AMBIGUITA`.
"""
from __future__ import annotations

import bisect
import calendar
import hashlib
import math
import zlib
from collections.abc import Mapping, Sequence
from datetime import date, timedelta
from typing import Any

import numpy as np
import pandas as pd

from stock.prove import banco
from stock.prove.banco import SPY, Coppia, Vista, registra

NON_REGISTRATE = {
    "I148": ("la scheda chiede un caricatore nuovo, i fatti delle aziende della SEC (`companyfacts`) con la data di deposito di ogni valore "
             "(patrimonio netto, ricavi, costo del venduto, spese generali, totale dei beni, azioni): non esiste (`stock/dati/conti.py` "
             "legge le «cornici», cioè gli ultimi valori corretti, senza la data di deposito e senza patrimonio e spese). La scheda stessa "
             "dice che si calcola dopo il caricatore del lotto 2: si registra allora."),
}

# Il controllo dell'elenco delle coppie della I103 sui bilanci annuali della SEC (scheda, sezioni 3 e 4: «si controlla ... prima del
# calcolo»): non fatto. Finché resta False il calcolo vero della I103 si ferma prima dei prezzi; la prova con --finta gira.
ELENCO_I103_CONTROLLATO = False

# (le idee a cui vale, il testo)
AMBIGUITA: list[tuple[str, str]] = [
    ("tutte", "* **Le date scritte nelle schede.** Le schede del lotto 1 contano la storia dal 4 gennaio 2016, il banco dà ai segnali i "
     "giorni dal 2 novembre 2015. Valgono le date scritte nella scheda prima del calcolo: I118 decisioni da fine gennaio 2021; I131 primo "
     "modello a fine dicembre 2016 con le variabili da fine febbraio 2016; I155 decisioni da fine marzo 2016; I146 da fine dicembre 2018; "
     "I71 prima formazione a fine dicembre 2016; I103 decisioni (le chiusure) dal 1° gennaio 2017. Prima, nessun segnale (contanti). "
     "Dentro le finestre si usano tutti i giorni che la vista ha, anche novembre e dicembre 2015."),
    ("I131 I138", "* **Il rendimento di un giorno** (come la prova 70): la chiusura rettificata di un giorno di borsa del calendario divisa "
     "per quella del giorno di borsa prima, meno 1, solo se ci sono tutte e due."),
    ("I146 I96 I155", "* **Il volume**: quello non rettificato delle barre di Alpaca (`1Day_allora`, tutte le borse, il simbolo di allora), "
     "letto dall'archivio del lavoro con `archivio.carica` con il giorno di New York; il volume del giorno D entra nella decisione di D (è "
     "noto prima dell'ordine all'apertura dopo, come la chiusura). Un giorno senza barra non ha volume."),
    ("I146 I96", "* **Le azioni in circolazione** (come la prova 39, `p039.carica_dati`): il codice SEC del simbolo è quello dell'ultimo "
     "modulo dei dirigenti depositato **prima** del giorno, entro 365 giorni (`codice_al`); il numero è l'ultimo di copertina con azioni "
     "sopra zero depositato **prima** del giorno (nello stesso deposito, la data di riferimento più recente), moltiplicato per i "
     "frazionamenti delle barre con la data dopo la data di riferimento e fino al giorno. Nella vista i codici entrano con il giorno del "
     "modulo e i numeri con il giorno del deposito. I codici cominciano il 4 gennaio 2016: nei primi mesi del 2016 molti titoli non hanno "
     "il numero."),
    ("I118", "* **I 61 fine mese** (I118): l'ultimo giorno di borsa di ognuno dei 60 mesi prima e il giorno della decisione; servono le "
     "chiusure rettificate del titolo e dello SPY in tutti i 61 giorni (nessun prezzo preso da un altro giorno), altrimenti niente segnale "
     "(senza lo SPY, per nessuno). Medie semplici sui 60 mesi; un titolo senza variazioni resta senza segnale."),
    ("I118", "* **Il tasso del mese** (I118): il DTB3 di FRED dell'ultima osservazione con la data non dopo l'ultimo giorno di calendario del "
     "mese in cui comincia il rendimento, diviso 100 e diviso 12; senza il tasso di un mese, nessun segnale. Nella vista il DTB3 entra con "
     "la data della pubblicazione (il giorno lavorativo dopo l'osservazione, alle 16:15 di New York): si usano solo i valori dei mesi "
     "prima, quindi la pubblicazione non conta mai."),
    ("I128", "* **La cifra** (I128): la chiusura quotata della barra del giorno (non rettificata), solo con la barra del giorno, arrotondata "
     "al centesimo (mezzo centesimo per eccesso); la cifra dei decimi. Il valore +1 (cifra 1), −1 (cifra 9), 0 le altre, con la scelta "
     "«gruppi» del banco: comprati i +1, venduti i −1, al massimo 50 per lato in ordine alfabetico, la soglia dei 100 sui titoli con la "
     "cifra."),
    ("I131", "* **Le variabili e il rendimento da prevedere** (I131): le 22 chiusure dei 22 giorni di borsa del calendario che finiscono a "
     "D, tutte (nessuna mancante); il rendimento da prevedere dalla chiusura di D a quella dell'ultimo giorno di borsa del mese dopo, che "
     "deve esserci (un titolo sparito nel mese non entra nell'allenamento); la media del mese si toglie sui membri con le variabili e il "
     "rendimento. L'allenamento usa i membri dell'S&P 500 di ogni fine mese e le coppie con il fine mese da fine febbraio 2016 e il mese "
     "dopo finito entro il giorno dell'allenamento (l'ultimo giorno di borsa di dicembre); il modello di dicembre serve da quel giorno a "
     "fine novembre dopo."),
    ("I131", "* **L'elastic net** (I131): `ElasticNetCV` di scikit-learn, `l1_ratio` 0,5 (metà della penalità sui valori assoluti e metà sui "
     "quadrati, nella forma della libreria), con la costante, variabili non riscalate, la griglia predefinita di 100 forze; la "
     "validazione: i mesi dell'allenamento in 5 blocchi consecutivi (`numpy.array_split`), ogni blocco a turno è la prova e gli altri "
     "quattro l'allenamento (senza mescolare); al massimo 50.000 giri. **Un modello con tutti i coefficienti a zero** dà a tutti la stessa "
     "previsione: nessun ordinamento, quell'anno senza segnale (contanti); a pari valore la scelta in ordine alfabetico comprerebbe e "
     "venderebbe gli stessi titoli. Il modello si calcola una volta per allenamento (la memoria è fatta sui dati stessi)."),
    ("I136", "* **Il mese** (I136): i giorni del calendario nel mese di D fino a D, con la chiusura rettificata in tutti; il filtro dei 5 "
     "dollari sulla chiusura quotata della barra di D."),
    ("I138", "* **I giorni con un rendimento** (I138): i rendimenti con la data nel mese di D, il primo dalla chiusura dell'ultimo giorno di "
     "borsa del mese prima (come la prova 70); almeno 15. Un rendimento esattamente zero conta solo nel denominatore."),
    ("I146", "* **La finestra** (I146): gli ultimi 1.260 giorni di borsa del calendario fino a D; quelli che il calendario non ha (prima del "
     "2 novembre 2015) contano come giorni senza dati, quindi la soglia è il 60% di 1.260, 756 giorni con dati. **Un giorno con dati** ha "
     "la barra (chiusura quotata), il volume e le azioni in circolazione; nei giorni senza dati V = 0 (nessun peso, il fattore 1 − V vale "
     "1). Un giorno con V da 1 in su (più scambi delle azioni in circolazione: un errore dei dati) lascia il titolo senza segnale quel "
     "mese. I prezzi: le chiusure quotate divise per i frazionamenti delle barre dopo il giorno e fino a D; i giorni con P_g uguale a P_D "
     "non entrano né nel guadagno né nella perdita. «10 giorni di scambi nel mese»: giorni del mese di D con la barra e il volume sopra "
     "zero."),
    ("I155", "* **I 50 giorni** (I155): gli ultimi 50 giorni di borsa del calendario fino a D, con la barra (chiusura quotata) e il volume in "
     "tutti; con la media dei blocchi dal 2 al 10 a zero, niente segnale."),
    ("I96", "* **Il giro del mese** (I96): la somma sui giorni del mese di D con il volume; servono le azioni in circolazione in tutti quei "
     "giorni, altrimenti il titolo resta fuori. La mediana sui membri con il giro; «sopra la mediana» vuol dire strettamente sopra. Il "
     "rendimento del mese con le chiusure rettificate di D e dell'ultimo giorno di borsa del mese prima, tutte e due."),
    ("I71", "* **La formazione** (I71): i giorni di borsa dei 12 mesi di calendario che finiscono con il mese della formazione (per fine "
     "dicembre 2016: gennaio-dicembre 2016), le chiusure rettificate in tutti; l'indice vale 1 il primo di quei giorni. «Ogni azione prende "
     "il compagno più vicino»: per ogni azione la coppia con la distanza più piccola (a pari distanza il compagno primo in ordine "
     "alfabetico); queste coppie in ordine di distanza (poi alfabetico), saltata quella con un'azione già presa, le prime 20. σ: la "
     "deviazione standard campionaria (divisa per n − 1) della differenza dei due indici nei giorni della formazione; con σ zero la coppia "
     "non si apre. Un portafoglio per ogni fine mese da dicembre 2016 a novembre 2024."),
    ("I71", "* **Gli scambi** (I71): le chiusure dei giorni di borsa dei 6 mesi dopo il mese della formazione (non la chiusura della "
     "formazione); «supera 2σ»: |differenza| > 2σ; si apre solo con le due chiusure del giorno e le due azioni nell'S&P 500 del giorno; "
     "comprata l'azione con l'indice più basso; «si incrociano»: la differenza ha il segno opposto a quello dell'apertura, o è zero. Un "
     "giorno senza una delle due chiusure non si decide niente. Una coppia chiusa può riaprire dalla chiusura dopo; l'ultimo giorno dei 6 "
     "mesi non si apre (si chiude tutto all'apertura dopo). **Lo stato aperta o chiusa è quello della regola** (come nello studio): "
     "un'apertura che il banco salta (il massimo di 40, un'azione già in un'altra coppia) non si ritenta il giorno dopo."),
    ("I103", "* **L'elenco** (I103): le coppie scritte nella scheda; le classi rinominate sono coppie separate con il simbolo di allora "
     "(VIAB/VIA, VIAC/VIACA, PARA/PARAA, CBS/CBS.A), ognuna con la sua storia, senza cucire i prezzi; A è la prima classe scritta, k 1.500 "
     "per Berkshire (A = BRK.A, B = BRK.B) e 1 per le altre. **Il controllo sui bilanci annuali** che la scheda chiede prima del calcolo "
     "non è nel programma: finché non è fatto (`ELENCO_I103_CONTROLLATO`) il calcolo vero si ferma. BRK.A costa più del 2% del conto: "
     "zero azioni, il banco salta la coppia e la conta."),
    ("I103", "* **I dividendi uguali** (I103): dall'archivio delle azioni societarie di Alpaca (`azioni_complete`, la data dello stacco "
     "nell'indice); dal primo giorno con le due chiusure, ogni stacco di A deve valere k volte quello di B lo stesso giorno; dal primo "
     "stacco diverso la coppia non apre più (una coppia già aperta esce con la sua regola); un simbolo senza l'archivio delle azioni "
     "societarie: la coppia non apre mai."),
    ("I103", "* **Lo scarto** (I103): «i 250 giorni di borsa prima» sono i 250 giorni prima con le due chiusure (senza il giorno stesso); "
     "«supera 0,01»: |x| > 0,01; con x > 0 la classe A è cara (comprata B, venduta A), con x < 0 il contrario; «cambia segno»: x con il "
     "segno opposto a quello dell'apertura, o zero; una classe nell'S&P 500 del giorno della decisione. Una coppia chiusa può riaprire dalla "
     "chiusura dopo."),
]


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea."""
    return [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()]


# --- piccoli attrezzi comuni ----------------------------------------------------------------------------------------------------------
def ultimi_dei_mesi(giorni: Sequence[date]) -> list[date]:
    """L'ultimo giorno di borsa di ogni mese dei `giorni` (in ordine); l'ultimo dei `giorni` (la decisione) chiude il suo mese."""
    return [d for i, d in enumerate(giorni) if i + 1 == len(giorni) or (giorni[i + 1].year, giorni[i + 1].month) != (d.year, d.month)]


def giorni_del_mese(giorni: Sequence[date], giorno: date) -> list[date]:
    """I giorni di borsa del mese di `giorno`, fino a `giorno` compreso."""
    k = bisect.bisect_right(giorni, giorno)
    inizio = bisect.bisect_left(giorni, date(giorno.year, giorno.month, 1))
    return list(giorni[inizio:k])


def barre_nei_giorni(vista: Vista, simbolo: str, giorni: Sequence[date]) -> pd.DataFrame | None:
    """Le barre (non rettificate) del simbolo nei `giorni`, vuote dove manca la barra; None se il simbolo non ha barre."""
    b = vista.barre(simbolo)
    if b is None or not len(b):
        return None
    return b[~b.index.duplicated(keep="last")].reindex(pd.Index(list(giorni), dtype=object))


def chiusura_quotata(vista: Vista, simbolo: str, giorno: date) -> float | None:
    """La chiusura non rettificata della barra di `giorno`, solo se c'è la barra di quel giorno."""
    b = vista.barre(simbolo)
    if b is None or not len(b) or b.index[-1] != giorno:
        return None
    x = float(b["close"].iat[-1])
    return x if math.isfinite(x) and x > 0 else None


def frazionamenti(vista: Vista, simbolo: str) -> dict[date, float]:
    """Giorno → rapporto dei frazionamenti nelle barre fino al giorno della vista (il giorno in cui il prezzo è già diviso)."""
    b = vista.barre(simbolo)
    if b is None or not len(b) or "frazionamento" not in b:
        return {}
    return {d: float(r) for d, r in zip(b.index, b["frazionamento"].to_numpy(float)) if np.isfinite(r) and r > 0 and r != 1.0}


def _log_frazionamenti(fr: Mapping[date, float]) -> tuple[np.ndarray, np.ndarray]:
    """Le date dei frazionamenti (datetime64[D], in ordine) e la somma cumulata dei logaritmi (con lo zero davanti)."""
    d = sorted(fr)
    return np.array(d, dtype="datetime64[D]"), np.concatenate([[0.0], np.cumsum([math.log(fr[x]) for x in d])])


def _fino(date_fr: np.ndarray, cum: np.ndarray, giorni: np.ndarray) -> np.ndarray:
    """La somma dei logaritmi dei frazionamenti con la data fino a ogni giorno compreso."""
    return cum[np.searchsorted(date_fr, giorni, side="right")]


def _d64(giorni: Sequence[date]) -> np.ndarray:
    return np.array(list(giorni), dtype="datetime64[D]")


class Circolazione:
    """Le azioni in circolazione di ogni simbolo giorno per giorno, come la prova 39, con i soli codici e depositi che la vista vede."""

    def __init__(self, vista: Vista):
        self._codici: dict[str, tuple[np.ndarray, np.ndarray]] = {}
        c = vista.extra("codici")
        if len(c):
            c = pd.DataFrame({"giorno": _d64(c.index), "simbolo": c["simbolo"].to_numpy(), "cik": c["cik"].to_numpy(np.int64)})
            for s, g in c.sort_values(["giorno", "cik"], kind="stable").groupby("simbolo", sort=False):
                self._codici[s] = (g["giorno"].to_numpy("datetime64[D]"), g["cik"].to_numpy(np.int64))
        self._azioni: dict[int, tuple[np.ndarray, np.ndarray, np.ndarray]] = {}
        a = vista.extra("azioni")
        if len(a):
            a = pd.DataFrame({"deposito": _d64(a.index), "cik": a["cik"].to_numpy(np.int64), "fine": _d64(a["fine"]),
                              "azioni": a["azioni"].to_numpy(float)})
            a = a[np.isfinite(a["azioni"]) & (a["azioni"] > 0)]
            for k, g in a.sort_values(["deposito", "fine"], kind="stable").groupby("cik", sort=False):
                self._azioni[int(k)] = (g["deposito"].to_numpy("datetime64[D]"), g["fine"].to_numpy("datetime64[D]"),
                                        g["azioni"].to_numpy(float))

    def nei_giorni(self, simbolo: str, giorni: np.ndarray, fr: Mapping[date, float]) -> np.ndarray:
        """Le azioni in circolazione di `simbolo` in ogni giorno (datetime64[D]); vuoto (nan) dove non si sanno."""
        out = np.full(len(giorni), np.nan)
        x = self._codici.get(simbolo)
        if x is None or not len(giorni):
            return out
        gd, ck = x
        k = np.searchsorted(gd, giorni, side="left") - 1          # l'ultimo modulo depositato prima del giorno
        ok = k >= 0
        kk = np.where(ok, k, 0)
        ok &= (giorni - gd[kk]) <= np.timedelta64(365, "D")
        cik = np.where(ok, ck[kk], -1)
        date_fr, cum = _log_frazionamenti(fr)
        for c in np.unique(cik[ok]):
            y = self._azioni.get(int(c))
            if y is None:
                continue
            dep, fine, n = y
            sel = cik == c
            j = np.searchsorted(dep, giorni[sel], side="left") - 1  # l'ultimo deposito prima del giorno
            v = j >= 0
            jj = np.where(v, j, 0)
            molt = np.exp(_fino(date_fr, cum, giorni[sel]) - _fino(date_fr, cum, fine[jj]))
            out[sel] = np.where(v, n[jj] * molt, np.nan)
        return out


# --- I118: la coasimmetria con il mercato (forma A, mese, verso −1) ---------------------------------------------------------------------
def tassi_dei_mesi(dtb3: pd.DataFrame, inizi: Sequence[date]) -> np.ndarray | None:
    """Il tasso di ogni mese (DTB3 / 100 / 12): l'ultima osservazione con la data non dopo l'ultimo giorno di calendario del mese di ogni
    giorno di `inizi`; None se ne manca uno."""
    if dtb3 is None or not len(dtb3):
        return None
    t = dtb3.sort_values("osservato", kind="stable")
    oss = _d64(t["osservato"])
    val = t["dtb3"].to_numpy(float)
    fine = _d64([date(d.year, d.month, calendar.monthrange(d.year, d.month)[1]) for d in inizi])
    k = np.searchsorted(oss, fine, side="right") - 1
    if (k < 0).any() or not np.isfinite(val[np.maximum(k, 0)]).all():
        return None
    return val[k] / 100.0 / 12.0


def coasimmetria(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I118: media(e_i × e_m²) / (√media(e_i²) × media(e_m²)) sui 60 rendimenti mensili oltre il tasso che finiscono al giorno,
    con e = rendimento meno la sua media dei 60 mesi; il mercato è lo SPY."""
    if giorno < p["dal"]:
        return {}
    n = int(p["mesi"])
    fini = ultimi_dei_mesi(vista.giorni)
    if len(fini) < n + 1 or fini[-1] != giorno:
        return {}
    fini = fini[-(n + 1):]
    rf = tassi_dei_mesi(vista.extra("dtb3"), fini[:-1])
    ch = vista.chiusure.loc[fini]
    if rf is None or SPY not in ch.columns:
        return {}
    m = ch[SPY].to_numpy(float)
    if not (np.isfinite(m).all() and (m > 0).all()):
        return {}
    em = m[1:] / m[:-1] - 1 - rf
    em = em - em.mean()
    vm = float((em ** 2).mean())
    nomi = [s for s in titoli if s in ch.columns and s != SPY]
    if vm <= 0 or not nomi:
        return {}
    x = ch[nomi].to_numpy(float)
    ok = np.isfinite(x).all(axis=0) & (x > 0).all(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ri = x[1:] / x[:-1] - 1 - rf[:, None]
        ei = ri - ri.mean(axis=0)
        num = (ei * (em ** 2)[:, None]).mean(axis=0)
        sd = np.sqrt((ei ** 2).mean(axis=0))
    return {s: float(a / (b * vm)) for s, k, a, b in zip(nomi, ok, num, sd) if k and b > 0}


def carica_dtb3(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """Il DTB3 di FRED (`banco.tassi_dei_buoni`; finto al 2% con `finta`) con la data della pubblicazione nell'indice: il giorno
    lavorativo dopo l'osservazione, alle 16:15 di New York."""
    t, _ = banco.tassi_dei_buoni(finta)
    oss = pd.DatetimeIndex(pd.to_datetime(list(t.index)))
    pubblicato = (oss + pd.offsets.BDay(1)) + pd.Timedelta(hours=16, minutes=15)
    return {"dtb3": pd.DataFrame({"osservato": list(t.index), "dtb3": t.to_numpy(float)}, index=pubblicato)}


# --- I128: la cifra dopo la virgola (forma A, giorno, gruppi) ---------------------------------------------------------------------------
def cifra_dei_decimi(prezzo: float) -> int:
    """La prima cifra dopo la virgola del prezzo arrotondato al centesimo (52,13 → 1; 51,94 → 9)."""
    centesimi = int(math.floor(prezzo * 100 + 0.5))
    return (centesimi // 10) % 10


def numeri_tondi(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I128: +1 con la cifra dei decimi 1 (da X,10 a X,19: comprati), −1 con la cifra 9 (venduti), 0 le altre, sulla chiusura
    quotata del giorno."""
    out = {}
    for s in titoli:
        c = chiusura_quotata(vista, s, giorno)
        if c is None:
            continue
        cifra = cifra_dei_decimi(c)
        out[s] = 1.0 if cifra == 1 else -1.0 if cifra == 9 else 0.0
    return out


# --- I131: le misure dai rendimenti giornalieri del mese (forma A, mese, verso +1) ----------------------------------------------------
_MODELLI: dict[str, Any] = {}


def variabili(chiusure: np.ndarray, k: int, giorni: int = 21) -> tuple[np.ndarray, np.ndarray]:
    """Le 42 variabili di ogni colonna alla riga `k`: i 21 rendimenti di un giorno che finiscono a `k` in ordine di tempo (dal più
    vecchio), poi gli stessi dal più piccolo al più grande; con la maschera di chi ha tutte le 22 chiusure."""
    if k < giorni:
        return np.empty((chiusure.shape[1], 2 * giorni)), np.zeros(chiusure.shape[1], dtype=bool)
    w = chiusure[k - giorni:k + 1]
    ok = np.isfinite(w).all(axis=0) & (w > 0).all(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        r = (w[1:] / w[:-1] - 1).T
    return np.hstack([r, np.sort(r, axis=1)]), ok


def dati_di_allenamento(vista: Vista, allenamento: date, p: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray, list[date]]:
    """Le coppie (titolo, mese) dell'allenamento del giorno `allenamento`: i membri di ogni fine mese F da `prime_variabili` con le 42
    variabili e il rendimento del mese dopo finito entro `allenamento`, meno la media del mese. (X, y, il fine mese di ogni riga.)"""
    giorni = vista.giorni
    k_fine = bisect.bisect_right(giorni, allenamento)
    giorni = giorni[:k_fine]
    pos = {d: i for i, d in enumerate(giorni)}
    ch = vista.chiusure.iloc[:k_fine]
    colonne = {s: j for j, s in enumerate(ch.columns)}
    arr = ch.to_numpy(float)
    fini = ultimi_dei_mesi(giorni)
    n = int(p["giorni"])
    xs, ys, mesi = [], [], []
    for f, f1 in zip(fini, fini[1:]):
        if f < p["prime_variabili"] or pos[f] < n:
            continue
        nomi = [s for s in vista.membri(f) if s in colonne and s != SPY]
        if not nomi:
            continue
        a = arr[pos[f] - n:pos[f1] + 1][:, [colonne[s] for s in nomi]]     # dalle 22 chiusure fino alla fine del mese dopo
        x, ok = variabili(a, n, n)
        with np.errstate(invalid="ignore", divide="ignore"):
            t = a[-1] / a[n] - 1
        ok &= np.isfinite(t)
        if not ok.any():
            continue
        xs.append(x[ok])
        ys.append(t[ok] - t[ok].mean())
        mesi += [f] * int(ok.sum())
    if not xs:
        return np.empty((0, 2 * int(p["giorni"]))), np.empty(0), []
    return np.vstack(xs), np.concatenate(ys), mesi


def blocchi_di_mesi(mesi: Sequence[date], n: int = 5) -> list[tuple[np.ndarray, np.ndarray]]:
    """La validazione incrociata: i mesi in `n` blocchi consecutivi; ogni blocco a turno è la prova, gli altri l'allenamento."""
    m = np.array([d.toordinal() for d in mesi])
    uniche = np.unique(m)
    out = []
    for b in np.array_split(uniche, n):
        prova = np.isin(m, b)
        out.append((np.flatnonzero(~prova), np.flatnonzero(prova)))
    return out


def modello(x: np.ndarray, y: np.ndarray, mesi: Sequence[date], p: Mapping[str, Any]):
    """L'elastic net della scheda I131 (scikit-learn, metà e metà, la forza scelta con i 5 blocchi di mesi); None se ci sono meno di 5
    mesi o se tutti i coefficienti sono zero (nessun ordinamento). Una volta per gli stessi dati."""
    if len(set(mesi)) < int(p["blocchi"]):
        return None
    h = hashlib.sha1()
    for v in (np.ascontiguousarray(x, dtype=float), np.ascontiguousarray(y, dtype=float),
              np.array([d.toordinal() for d in mesi], dtype=np.int64)):
        h.update(v.tobytes())
    h.update(repr((float(p["l1_ratio"]), int(p["blocchi"]))).encode())
    chiave = h.hexdigest()
    if chiave not in _MODELLI:
        from sklearn.linear_model import ElasticNetCV        # solo per la I131 (requirements-test.txt)
        m = ElasticNetCV(l1_ratio=float(p["l1_ratio"]), cv=blocchi_di_mesi(mesi, int(p["blocchi"])), max_iter=50_000)
        m.fit(x, y)
        _MODELLI[chiave] = m if np.any(m.coef_ != 0) else None
    return _MODELLI[chiave]


def misure_del_mese(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I131: il rendimento del mese dopo previsto dal modello dell'ultima fine di dicembre (allenato con i soli dati fino a quel
    giorno) con le 42 variabili del giorno."""
    fini = ultimi_dei_mesi(vista.giorni)
    dicembri = [f for f in fini if f.month == 12 and f >= p["primo_allenamento"]]
    if not dicembri or fini[-1] != giorno:
        return {}
    x, y, mesi = dati_di_allenamento(vista, dicembri[-1], p)
    m = modello(x, y, mesi, p) if len(y) else None
    if m is None:
        return {}
    ch = vista.chiusure
    nomi = [s for s in titoli if s in ch.columns and s != SPY]
    if not nomi:
        return {}
    xv, ok = variabili(ch[nomi].to_numpy(float), len(ch) - 1, int(p["giorni"]))
    if not ok.any():
        return {}
    previsti = m.predict(xv[ok])
    return {s: float(v) for s, v in zip([s for s, k in zip(nomi, ok) if k], previsti)}


# --- I136: la convessità del percorso del mese (forma A, mese, verso −1) ----------------------------------------------------------------
def convessita(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I136: (M − media) / M con M = (prima chiusura + ultima chiusura del mese) / 2 e media = la media delle chiusure del mese
    (rettificate); solo chi ha la chiusura in ogni giorno di borsa del mese e la chiusura quotata del giorno di almeno 5 dollari."""
    mese = giorni_del_mese(vista.giorni, giorno)
    if not mese or mese[-1] != giorno:
        return {}
    ch = vista.chiusure.loc[mese]
    out = {}
    for s in titoli:
        if s not in ch.columns or s == SPY:
            continue
        x = ch[s].to_numpy(float)
        if not (np.isfinite(x).all() and (x > 0).all()):
            continue
        q = chiusura_quotata(vista, s, giorno)
        if q is None or q < p["prezzo_minimo"]:
            continue
        m = (x[0] + x[-1]) / 2
        out[s] = float((m - x.mean()) / m)
    return out


# --- I138: lo squilibrio fra giorni su e giù (forma A, mese, verso +1) ----------------------------------------------------------------
def rendimenti_del_mese(vista: Vista, giorno: date) -> pd.DataFrame:
    """I rendimenti di un giorno con la data nel mese di `giorno` fino a `giorno` (il primo dall'ultima chiusura del mese prima), solo
    dove ci sono le due chiusure."""
    giorni = vista.giorni
    inizio = bisect.bisect_left(giorni, date(giorno.year, giorno.month, 1))
    ch = vista.chiusure.iloc[max(inizio - 1, 0):]
    return (ch / ch.shift(1) - 1).iloc[1:]


def giorni_in_calo(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I138: i giorni del mese con il rendimento sotto zero diviso i giorni con un rendimento; almeno 15 rendimenti."""
    if not vista.giorni or vista.giorni[-1] != giorno:
        return {}
    r = rendimenti_del_mese(vista, giorno)
    out = {}
    for s in titoli:
        if s not in r.columns or s == SPY:
            continue
        v = r[s].to_numpy(float)
        v = v[np.isfinite(v)]
        if len(v) < p["rendimenti_minimi"]:
            continue
        out[s] = float((v < 0).sum() / len(v))
    return out


# --- I146: le plusvalenze latenti a V (forma A, mese, verso +1) -------------------------------------------------------------------------
def plusvalenze_a_v(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I146: VNSP = guadagno − 0,17 × perdita, con i pesi dei giorni della finestra V_g × Π_{s>g}(1 − V_s) divisi per la loro
    somma, V il giro del giorno (volume / azioni in circolazione) e i prezzi rettificati solo per i frazionamenti."""
    if giorno < p["dal"] or not vista.giorni or vista.giorni[-1] != giorno:
        return {}
    finestra = int(p["finestra"])
    w_giorni = vista.giorni[-finestra:]
    wd = _d64(w_giorni)
    nel_mese = np.array([(d.year, d.month) == (giorno.year, giorno.month) for d in w_giorni])
    minimo = math.ceil(p["quota_dati"] * finestra - 1e-9)
    vol = vista.extra("volumi")
    vol = vol[~vol.index.duplicated(keep="last")].reindex(pd.Index(list(w_giorni), dtype=object))
    circ = Circolazione(vista)
    out = {}
    for s in titoli:
        if s == SPY or s not in vol.columns:
            continue
        b = barre_nei_giorni(vista, s, w_giorni)
        if b is None:
            continue
        close = b["close"].to_numpy(float)
        if not (np.isfinite(close[-1]) and close[-1] > 0):
            continue
        fr = frazionamenti(vista, s)
        v = vol[s].to_numpy(float)
        az = circ.nei_giorni(s, wd, fr)
        with np.errstate(invalid="ignore"):
            dati = np.isfinite(close) & (close > 0) & np.isfinite(v) & (v >= 0) & np.isfinite(az) & (az > 0)
            scambi = int((nel_mese & np.isfinite(close) & np.isfinite(v) & (v > 0)).sum())
        if int(dati.sum()) < minimo or scambi < p["giorni_mese"]:
            continue
        giro = np.where(dati, v / np.where(dati, az, 1.0), 0.0)
        if (giro >= 1).any():
            continue
        resto = np.ones(len(giro))                                   # Π_{s>g} (1 − V_s)
        resto[:-1] = np.cumprod((1 - giro)[::-1])[::-1][1:]
        pesi = giro * resto
        if pesi.sum() <= 0:
            continue
        pesi = pesi / pesi.sum()
        date_fr, cum = _log_frazionamenti(fr)
        prezzi = close / np.exp(cum[-1] - _fino(date_fr, cum, wd))   # in termini del giorno della decisione
        pd_ = prezzi[-1]
        rel = np.where(dati, (pd_ - np.where(dati, prezzi, pd_)) / pd_, 0.0)
        guadagno = float((pesi * rel)[dati & (prezzi < pd_)].sum())
        perdita = float((pesi * rel)[dati & (prezzi > pd_)].sum())
        out[s] = guadagno - p["peso_perdite"] * perdita
    return out


# --- I155: il volume insolito dell'ultima settimana (forma A, mese, verso +1) ------------------------------------------------------------
def volume_insolito(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I155: il volume in dollari (chiusura quotata × volume) degli ultimi 5 giorni di borsa fino al giorno diviso la media dei 9
    blocchi di 5 giorni prima; servono tutti i 50 giorni."""
    nb, gb = int(p["blocchi"]), int(p["giorni_blocco"])
    giorni = vista.giorni
    if giorno < p["dal"] or len(giorni) < nb * gb or giorni[-1] != giorno:
        return {}
    w = giorni[-nb * gb:]
    vol = vista.extra("volumi")
    vol = vol[~vol.index.duplicated(keep="last")].reindex(pd.Index(list(w), dtype=object))
    out = {}
    for s in titoli:
        if s == SPY or s not in vol.columns:
            continue
        b = barre_nei_giorni(vista, s, w)
        if b is None:
            continue
        dollari = b["close"].to_numpy(float) * vol[s].to_numpy(float)
        if not (np.isfinite(dollari).all() and (dollari >= 0).all()):
            continue
        blocchi = dollari[::-1].reshape(nb, gb).sum(axis=1)            # il blocco 1 sono gli ultimi 5 giorni
        base = float(blocchi[1:].mean())
        if base > 0:
            out[s] = float(blocchi[0] / base)
    return out


# --- I96: il seguito del mese nelle azioni molto scambiate (forma A, mese, verso +1) ----------------------------------------------------
def seguito_molto_scambiate(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I96: il rendimento del mese, solo per i membri con il giro del mese (somma di volume / azioni in circolazione) sopra la
    mediana dei membri con il giro."""
    giorni = vista.giorni
    mese = giorni_del_mese(giorni, giorno)
    if not mese or mese[-1] != giorno:
        return {}
    i0 = bisect.bisect_left(giorni, mese[0])
    if i0 == 0:
        return {}
    prima = giorni[i0 - 1]
    md = _d64(mese)
    vol = vista.extra("volumi")
    vol = vol[~vol.index.duplicated(keep="last")].reindex(pd.Index(mese, dtype=object))
    circ = Circolazione(vista)
    giri = {}
    for s in titoli:
        if s == SPY or s not in vol.columns:
            continue
        v = vol[s].to_numpy(float)
        c = np.isfinite(v)
        if not c.any():
            continue
        az = circ.nei_giorni(s, md, frazionamenti(vista, s))
        if not (np.isfinite(az[c]).all() and (az[c] > 0).all()):
            continue
        giri[s] = float((v[c] / az[c]).sum())
    if not giri:
        return {}
    mediana = float(np.median(list(giri.values())))
    ch = vista.chiusure
    out = {}
    for s, g in giri.items():
        if g <= mediana or s not in ch.columns:
            continue
        a, b = float(ch.at[prima, s]), float(ch.at[giorno, s])
        if math.isfinite(a) and math.isfinite(b) and a > 0 and b > 0:
            out[s] = b / a - 1
    return out


def carica_volumi(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I volumi non rettificati di Alpaca (giorni × simboli, il giorno di New York nell'indice), dall'archivio del lavoro (`1Day_allora`,
    già scaricato dal banco per i prezzi); con `finta` volumi finti, senza rete."""
    return {"volumi": _volumi_finti(simboli) if finta else _volumi_veri(simboli)}


def carica_volumi_e_azioni(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I volumi e le azioni in circolazione della prova 39 (codici SEC con il giorno del modulo, numeri di copertina con il giorno del
    deposito); con `finta` tutto finto, senza rete."""
    return {**carica_volumi(finta, simboli), **(_circolazione_finta(simboli) if finta else _circolazione_vera())}


def _volumi_veri(simboli: Sequence[str]) -> pd.DataFrame:
    from stock.dati import archivio, controlli
    colonne = {}
    for s in sorted(set(simboli)):
        raw = archivio.carica(s, banco.TIPI["raw"])
        if raw is None or raw.empty or "volume" not in raw:
            continue
        x = pd.Series(raw["volume"].to_numpy(float), index=pd.Index(list(controlli.date_ny(raw.index)), dtype=object))
        x = x[~x.index.duplicated(keep="last")]
        colonne[s] = x[[d <= banco.FINO for d in x.index]]
    if not colonne:
        return pd.DataFrame(index=pd.Index([], dtype=object))
    df = pd.DataFrame(colonne)
    return df.loc[sorted(df.index)]


def _circolazione_vera() -> dict[str, pd.DataFrame]:
    from stock.prove.p039 import carica_dati
    codici, azioni = carica_dati()
    c = pd.DataFrame([(g, s, k) for s, righe in codici.items() for g, k in righe], columns=["giorno", "simbolo", "cik"])
    a = pd.DataFrame([(d, k, f, n) for k, righe in azioni.items() for d, f, n in righe], columns=["deposito", "cik", "fine", "azioni"])
    return {"codici": c.sort_values(["giorno", "cik"], kind="stable").set_index("giorno"),
            "azioni": a.sort_values(["deposito", "fine"], kind="stable").set_index("deposito")}


def _base_finta(s: str) -> float:
    return 1e8 * (1 + zlib.crc32(s.encode()) % 9)


def _volumi_finti(simboli: Sequence[str]) -> pd.DataFrame:
    cal = banco.calendario_finto()
    dopo = np.array([d >= banco.FRAZIONA_FINTO for d in cal])
    out = {}
    for s in sorted(set(simboli)):
        rng = np.random.default_rng(zlib.crc32(s.encode()))
        v = np.round(_base_finta(s) * np.exp(rng.normal(math.log(0.005), 0.5, len(cal))))
        out[s] = v * np.where(dopo, 2.0, 1.0) if s == "T005" else v      # T005 si fraziona 2:1: dopo, il doppio delle azioni
    return pd.DataFrame(out, index=pd.Index(cal, dtype=object))


def _circolazione_finta(simboli: Sequence[str]) -> dict[str, pd.DataFrame]:
    cal = banco.calendario_finto()
    primi = [d for i, d in enumerate(cal) if i == 0 or cal[i - 1].month != d.month]
    depositi = [d for d in primi if d.month in (2, 5, 8, 11)]
    righe_c, righe_a = [], []
    for s in sorted(set(simboli)):
        k = 1_000_000 + zlib.crc32(s.encode()) % 8_999_999
        righe_c += [(d, s, k) for d in primi]
        for d in depositi:
            fine = d - timedelta(days=20)
            righe_a.append((d, k, fine, _base_finta(s) * (2.0 if s == "T005" and fine >= banco.FRAZIONA_FINTO else 1.0)))
    c = pd.DataFrame(righe_c, columns=["giorno", "simbolo", "cik"]).set_index("giorno")
    a = pd.DataFrame(righe_a, columns=["deposito", "cik", "fine", "azioni"]).set_index("deposito")
    return {"codici": c, "azioni": a}


# --- I71: le coppie di azioni (forma E) ---------------------------------------------------------------------------------------------
def coppie_di_azioni(vista: Vista, p: Mapping[str, Any]) -> list[Coppia]:
    """Scheda I71: ogni fine mese le 20 coppie di membri con la distanza più piccola fra gli indici del rendimento totale dei 12 mesi; nei
    6 mesi dopo, alla chiusura, una coppia chiusa si apre se la differenza degli indici supera 2σ (comprata l'azione rimasta indietro) e si
    chiude quando gli indici si incrociano o alla fine dei 6 mesi. Ogni decisione con i soli dati fino al suo giorno."""
    giorni = vista.giorni
    pos = {d: i for i, d in enumerate(giorni)}
    ch = vista.chiusure
    arr = ch.to_numpy(float)
    col = {s: j for j, s in enumerate(ch.columns)}
    mesi: dict[tuple[int, int], list[date]] = {}
    for d in giorni:
        mesi.setdefault((d.year, d.month), []).append(d)
    chiavi = sorted(mesi)
    nf, ns = int(p["formazione_mesi"]), int(p["scambi_mesi"])
    membri_di: dict[date, set[str]] = {}

    def membri(d: date) -> set[str]:
        if d not in membri_di:
            membri_di[d] = set(vista.membri(d))
        return membri_di[d]
    out: list[Coppia] = []
    for km, chiave in enumerate(chiavi):
        f = mesi[chiave][-1]
        if f < p["prima_formazione"] or km + 1 >= len(chiavi) or km + 1 < nf:
            continue
        formazione = [d for k in chiavi[km - nf + 1:km + 1] for d in mesi[k]]
        dopo = chiavi[km + 1:km + 1 + ns]
        scambi = [d for k in dopo for d in mesi[k]]
        ultimo = mesi[dopo[-1]][-1] if len(dopo) == ns else None       # None: i 6 mesi finiscono dopo il calendario
        nomi = [s for s in sorted(membri(f)) if s in col and s != SPY]
        if len(nomi) < 2:
            continue
        x = arr[np.ix_([pos[d] for d in formazione], [col[s] for s in nomi])]
        ok = np.isfinite(x).all(axis=0) & (x > 0).all(axis=0)
        nomi = [s for s, k in zip(nomi, ok) if k]
        x = x[:, ok]
        if len(nomi) < 2:
            continue
        basi = x[0].copy()
        xn = x / basi
        for i, j in scegli_coppie(xn, nomi, int(p["coppie"])):
            sigma = float(np.std(xn[:, i] - xn[:, j], ddof=1))
            if sigma > 0:
                out += scambi_di_una_coppia(nomi[i], nomi[j], basi[i], basi[j], sigma * p["soglia_sigma"], scambi, ultimo, arr, pos, col,
                                            membri)
    return out


def scegli_coppie(xn: np.ndarray, nomi: Sequence[str], quante: int) -> list[tuple[int, int]]:
    """Ogni azione con il compagno più vicino (somma dei quadrati delle differenze fra gli indici; a pari distanza il primo in ordine
    alfabetico); queste coppie dalla distanza più piccola (poi in ordine alfabetico), saltata quella con un'azione già presa; le prime
    `quante`."""
    q = (xn ** 2).sum(axis=0)
    dist = q[:, None] + q[None, :] - 2 * xn.T @ xn
    np.fill_diagonal(dist, np.inf)
    vicino = np.argmin(dist, axis=1)
    candidate = {(min(i, int(j)), max(i, int(j))) for i, j in enumerate(vicino)}
    esatta = {c: float(((xn[:, c[0]] - xn[:, c[1]]) ** 2).sum()) for c in candidate}
    usate, scelte = set(), []
    for i, j in sorted(candidate, key=lambda c: (esatta[c], nomi[c[0]], nomi[c[1]])):
        if i in usate or j in usate:
            continue
        scelte.append((i, j))
        usate |= {i, j}
        if len(scelte) == quante:
            break
    return scelte


def scambi_di_una_coppia(a: str, b: str, base_a: float, base_b: float, soglia: float, scambi: Sequence[date], ultimo: date | None,
                         arr: np.ndarray, pos: Mapping[date, int], col: Mapping[str, int], membri) -> list[Coppia]:
    """Le aperture e le chiusure di una coppia nei giorni degli scambi, decise alla chiusura di ogni giorno con i soli prezzi di quel
    giorno e di prima."""
    out, aperta = [], None                                           # aperta: (giorno, segno, comprata, venduta)
    for t in scambi:
        xa, xb = arr[pos[t], col[a]] / base_a, arr[pos[t], col[b]] / base_b
        if not (math.isfinite(xa) and math.isfinite(xb)):
            continue
        d = xa - xb
        if aperta is not None:
            if d * aperta[1] <= 0:
                out.append(Coppia(aperta[2], aperta[3], aperta[0], t))
                aperta = None
            continue
        if t == ultimo or abs(d) <= soglia:
            continue
        m = membri(t)
        if a in m and b in m:
            aperta = (t, 1 if d > 0 else -1, b if d > 0 else a, a if d > 0 else b)
    if aperta is not None:
        out.append(Coppia(aperta[2], aperta[3], aperta[0], ultimo))
    return out


# --- I103: le due classi della stessa azienda (forma E) --------------------------------------------------------------------------------
COPPIE_I103: tuple[tuple[str, str, float], ...] = (
    ("GOOGL", "GOOG", 1.0), ("FOXA", "FOX", 1.0), ("NWSA", "NWS", 1.0), ("UAA", "UA", 1.0), ("DISCA", "DISCK", 1.0),
    ("BRK.A", "BRK.B", 1500.0), ("BF.B", "BF.A", 1.0), ("LEN", "LEN.B", 1.0), ("VIAB", "VIA", 1.0), ("VIAC", "VIACA", 1.0),
    ("PARA", "PARAA", 1.0), ("CBS", "CBS.A", 1.0), ("HEI", "HEI.A", 1.0), ("MKC", "MKC.V", 1.0), ("BIO", "BIO.B", 1.0),
    ("LBTYA", "LBTYK", 1.0),
)
COPPIE_FINTE: tuple[tuple[str, str, float], ...] = (("T001", "T002", 1.0), ("T003", "T004", 1.0), ("T006", "T007", 1.0),
                                                    ("T010", "T011", 2.0))


def primo_stacco_diverso(div: pd.DataFrame, a: str, b: str, k: float, dal: date) -> date | None:
    """Il primo giorno, da `dal`, in cui lo stacco di A non vale k volte quello di B (un dividendo di una sola classe conta)."""
    if div is None or not len(div):
        return None
    x = div[[d >= dal for d in div.index]]
    da = x[x["simbolo"] == a].groupby(level=0)["importo"].sum()
    db = x[x["simbolo"] == b].groupby(level=0)["importo"].sum()
    for d in sorted(set(da.index) | set(db.index)):
        if not math.isclose(float(da.get(d, 0.0)), k * float(db.get(d, 0.0)), rel_tol=1e-6, abs_tol=1e-6):
            return d
    return None


def due_classi(vista: Vista, p: Mapping[str, Any]) -> list[Coppia]:
    """Scheda I103: x = log(A / (k × B)) meno la sua mediana dei 250 giorni prima; con |x| sopra l'1% si compra la classe economica e si
    vende l'altra, fino al cambio di segno di x. Ogni decisione con i soli dati fino al suo giorno."""
    n, soglia = int(p["giorni_normali"]), float(p["soglia"])
    div, senza = vista.extra("dividendi"), set(vista.extra("senza_azioni"))
    membri_di: dict[date, set[str]] = {}
    out: list[Coppia] = []
    for a, b, k in vista.extra("coppie"):
        if a in senza or b in senza:
            continue
        ca, cb = vista.chiusura(a), vista.chiusura(b)
        comuni = sorted(set(ca.index) & set(cb.index))
        if len(comuni) <= n:
            continue
        va, vb = ca.reindex(comuni).to_numpy(float), cb.reindex(comuni).to_numpy(float)
        if not ((va > 0).all() and (vb > 0).all()):
            continue
        g = np.log(va / (k * vb))
        errore = primo_stacco_diverso(div, a, b, k, comuni[0])
        aperta = None                                                # (giorno, segno, comprata, venduta)
        for i in range(n, len(comuni)):
            t = comuni[i]
            x = float(g[i] - np.median(g[i - n:i]))
            if aperta is not None:
                if x * aperta[1] <= 0:
                    out.append(Coppia(aperta[2], aperta[3], aperta[0], t))
                    aperta = None
                continue
            if t < p["dal"] or (errore is not None and t >= errore) or abs(x) <= soglia:
                continue
            if t not in membri_di:
                membri_di[t] = set(vista.membri(t))
            if a in membri_di[t] or b in membri_di[t]:
                aperta = (t, 1 if x > 0 else -1, b if x > 0 else a, a if x > 0 else b)
        if aperta is not None:
            out.append(Coppia(aperta[2], aperta[3], aperta[0], None))
    return out


def carica_due_classi(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """L'elenco delle coppie e i dividendi dell'archivio delle azioni societarie di Alpaca (la data dello stacco nell'indice); con `finta`
    quattro coppie di titoli finti, senza dividendi e senza rete. Il calcolo vero si ferma finché l'elenco non è controllato."""
    if finta:
        return {"coppie": COPPIE_FINTE, "dividendi": pd.DataFrame({"simbolo": [], "importo": []}, index=pd.Index([], dtype=object)),
                "senza_azioni": ()}
    if not ELENCO_I103_CONTROLLATO:
        raise SystemExit("banco fermato: l'elenco delle coppie della I103 va controllato sui bilanci annuali della SEC prima del calcolo "
                         "(SCHEDA_I103.md, sezioni 3 e 4); poi ELENCO_I103_CONTROLLATO = True in stock/prove/banco_lotto1.py")
    from stock.dati import archivio
    from stock.dati.integrazioni import azioni_complete
    righe, senza = [], []
    for s in sorted({x for a, b, _ in COPPIE_I103 for x in (a, b)}):
        az = archivio.carica(s, banco.TIPI["az"])
        if az is None:
            senza.append(s)
            continue
        az = azioni_complete(s, az)
        if az.empty:
            continue
        d = az[az["tipo"] == "dividendo"]
        righe += [(x, s, float(v)) for x, v in zip(d["data"], d["importo"]) if x <= banco.FINO]
    div = pd.DataFrame(righe, columns=["data", "simbolo", "importo"]).set_index("data")
    return {"coppie": COPPIE_I103, "dividendi": div, "senza_azioni": tuple(senza)}


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


SIMBOLI_I103 = tuple(sorted({x for a, b, _ in COPPIE_I103 for x in (a, b)}))

registra("I118", "A", coasimmetria, {"verso": -1, "passo": "mese", "mesi": 60, "dal": date(2021, 1, 1),
                                     "famiglia": "la volatilità del singolo titolo", "scheda": _scheda("I118")}, carica=carica_dtb3)
registra("I128", "A", numeri_tondi, {"verso": 1, "passo": "giorno", "scelta": "gruppi", "famiglia": "il prezzo nominale (nuova)",
                                     "scheda": _scheda("I128")})
registra("I131", "A", misure_del_mese, {"verso": 1, "passo": "mese", "giorni": 21, "prime_variabili": date(2016, 2, 1),
                                        "primo_allenamento": date(2016, 12, 1), "l1_ratio": 0.5, "blocchi": 5, "famiglia": "rimbalzo",
                                        "scheda": _scheda("I131")})
registra("I136", "A", convessita, {"verso": -1, "passo": "mese", "prezzo_minimo": 5.0, "famiglia": "rimbalzo",
                                   "scheda": _scheda("I136")})
registra("I138", "A", giorni_in_calo, {"verso": 1, "passo": "mese", "rendimenti_minimi": 15, "famiglia": "rimbalzo",
                                       "scheda": _scheda("I138")})
registra("I146", "A", plusvalenze_a_v, {"verso": 1, "passo": "mese", "finestra": 1260, "quota_dati": 0.6, "giorni_mese": 10,
                                        "peso_perdite": 0.17, "dal": date(2018, 12, 1), "famiglia": "plusvalenze latenti (nuova)",
                                        "scheda": _scheda("I146")}, carica=carica_volumi_e_azioni)
registra("I155", "A", volume_insolito, {"verso": 1, "passo": "mese", "blocchi": 10, "giorni_blocco": 5, "dal": date(2016, 3, 1),
                                        "famiglia": "volume insolito (nuova)", "scheda": _scheda("I155")}, carica=carica_volumi)
registra("I96", "A", seguito_molto_scambiate, {"verso": 1, "passo": "mese", "famiglia": "il momento dei titoli",
                                               "scheda": _scheda("I96")}, carica=carica_volumi_e_azioni)
registra("I71", "E", coppie_di_azioni, {"formazione_mesi": 12, "scambi_mesi": 6, "coppie": 20, "soglia_sigma": 2.0,
                                        "prima_formazione": date(2016, 12, 1), "famiglia": "rimbalzo", "scheda": _scheda("I71")})
registra("I103", "E", due_classi, {"giorni_normali": 250, "soglia": 0.01, "dal": date(2017, 1, 1), "simboli": SIMBOLI_I103,
                                   "famiglia": "rimbalzo", "scheda": _scheda("I103")}, carica=carica_due_classi)

REGISTRATE = ("I118", "I128", "I131", "I136", "I138", "I146", "I155", "I96", "I71", "I103")
