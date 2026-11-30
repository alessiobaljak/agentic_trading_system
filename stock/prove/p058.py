"""Prova 58 — chi è in ritardo con i conti: vendute allo scoperto le aziende dell'S&P 500 che alla data dell'anno prima non hanno ancora
pubblicato i risultati, coperte con lo SPY, fino al comunicato (idea I65; Johnson e So 2018).

    python -m stock.prove.p058            # servono le chiavi di Alpaca: gira su GitHub (azioni-ricerca)
    python -m stock.prove.p058 --finta    # prova del programma in locale, con le date dei comunicati date ad altre aziende a caso
                                          # (non è il risultato)

Regole: `P058_conti_in_ritardo.md` (scritte e committate prima del calcolo). Le date dei comunicati (moduli 8-K, voce 2.02, della SEC):
`dati/P030_comunicati.csv.gz`, come la prova 30; la composizione dell'indice: `dati/P028_membri.csv.gz`; i prezzi con il simbolo di
allora. Le posizioni sono quelle della prova 53 (il 5% del conto per operazione, al massimo 20, ognuna coperta con lo SPY), eseguite con
il simulatore delle prove 30-57; i costi, l'esame, la miscela e il salvataggio come le prove 56 e 57.
"""
from __future__ import annotations

import bisect
import sys
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta

import numpy as np
import pandas as pd

from stock.dati import controlli
from stock.prove.p001 import (
    CAPITALE,
    IB_FISSO,
    MEZZO_SCARTO,
    PB,
    QUI,
    carica_serie,
    comprare_e_tenere,
    salva_serie,
)
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p030 import membri_al
from stock.prove.p031 import LIQUIDA_DOPO
from stock.prove.p032 import campionamento, t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3
from stock.prove.p056 import in_marzo_aprile_2020
from stock.simulatore import asticella
from stock.simulatore.costi import Costi
from stock.simulatore.finestre import finestre
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import StatoConto, Storia, simula_conto

DAL, FINO = date(2017, 1, 2), date(2024, 12, 31)
ANNO = timedelta(days=364)                # la data attesa: il deposito più 364 giorni (prova 30)
SENZA_PRIMA = timedelta(days=304)         # nessun comunicato da 304 giorni dopo il deposito (364 meno 60) fino a oggi
TRENTA = timedelta(days=30)               # l'uscita se il comunicato non arriva: 30 giorni di calendario dalla data attesa
QUOTA, MASSIMO = 0.05, 20                 # il 5% del conto per operazione, al massimo 20 insieme (prova 53)
PRESTITO = 0.005                          # il prestito dei venduti allo scoperto, l'anno
LEVA = 3.0                                # il controllo della leva del simulatore: non deve fermare la regola (200% all'ingresso)
FONDO = "SPY"
MOTIVI = ("comunicato", "30 giorni", "indice")
CONTATORI = ("coperture tolte", "senza prezzo", "zero azioni")
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
COMUNICATI = QUI / "dati" / "P030_comunicati.csv.gz"
RISULTATI = QUI / "P058_risultati.md"
AMBIGUITA = [
    ("* **I giorni di borsa** sono quelli dello SPY (le sue barre di Alpaca), come la prova 30: il file dei membri ha solo i fine mese. La "
     "prima decisione è martedì 3 gennaio 2017 (il 2 la borsa era chiusa); l'ultima è il 30 dicembre 2024, il penultimo giorno di borsa: "
     "una decisione del 31 dicembre si eseguirebbe nel 2025, nel periodo chiuso."),
    ("* **I membri** di un giorno sono quelli dell'ultimo fine mese del file uguale o prima del giorno (`membri_al` della prova 30); il "
     "simbolo dei comunicati (`simbolo_allora`) si confronta così com'è con quello dei membri, come la prova 30."),
    ("* **La data attesa e «in ritardo»**: ogni deposito del file dà una data attesa (anche due depositi vicini dello stesso trimestre). Un "
     "membro è in ritardo alla chiusura del giorno di borsa g se ha un deposito d con d + 364 giorni prima di g (strettamente) e nessun "
     "deposito da d + 304 giorni a g, compresi i due capi. Un deposito con la data di g si conosce alla chiusura di g (la lettura "
     "letterale di «fino a oggi»): chi deposita quel giorno non è in ritardo, anche se il modulo arriva dopo la chiusura. Si usano solo i "
     "depositi fino a g. Con più date attese passate vale la più lontana nel passato (la stessa della precedenza). Il file comincia il 4 "
     "gennaio 2016: la prima data attesa possibile è il 2 gennaio 2017."),
    ("* **«Il primo giorno in cui è in ritardo» e chi aspetta**: ogni ritardo (il titolo e la sua data attesa) entra al massimo una volta. "
     "Chi non trova posto resta candidato nei giorni dopo finché è in ritardo, è membro e non sono passati 30 giorni dalla data attesa (con "
     "i 30 giorni passati uscirebbe alla stessa chiusura in cui entra: non entra). Un membro senza la barra del giorno (senza il prezzo non "
     "si può vendere) aspetta allo stesso modo, e si conta."),
    ("* **Il massimo di 20** si conta sulle posizioni che restano dopo gli ordini della chiusura: un titolo che esce a quella chiusura "
     "lascia il posto (gli ordini partono insieme all'apertura dopo); un titolo ancora in mano, anche se esce a quella chiusura, non "
     "rientra."),
    ("* **Il 5% del conto**: il valore del conto alla chiusura della decisione diviso la chiusura del titolo, azioni intere per difetto; lo "
     "SPY per lo stesso valore (le azioni vendute per la chiusura del titolo, divise la chiusura dello SPY), azioni intere per difetto. Lo "
     "SPY comprato per chi entra e venduto per chi esce lo stesso giorno va in un solo ordine (la somma). Tutto a mercato all'apertura del "
     "giorno di borsa dopo, con il simulatore delle prove 30-57 (prima le vendite). Ogni copertura resta quella comprata all'ingresso, "
     "senza ribilanciare, e si vende all'uscita del suo titolo. Un titolo che costa più del 5% del conto (zero azioni) tiene il posto "
     "ma non si vende, e si conta."),
    ("* **L'uscita**, alla chiusura del primo di questi giorni di borsa: (a) il giorno di borsa dopo il primo deposito che segue la "
     "decisione d'ingresso (un deposito in un giorno senza borsa: il primo giorno di borsa dopo); (b) «se il comunicato non arriva»: il "
     "primo giorno di borsa almeno 30 giorni di calendario dopo la data attesa, se fino a quel giorno compreso non c'è un deposito (se c'è, "
     "vale (a) anche se cade dopo); (c) il primo giorno di borsa in cui il titolo non è membro. A pari giorno il motivo si scrive "
     "nell'ordine delle regole."),
    ("* **Titoli senza prezzi dopo l'ingresso**: un'uscita senza la barra del giorno si riprova alla prima barra; un titolo che resta 5 "
     "giorni di borsa senza barra si chiude all'ultima chiusura (il simulatore delle prove 31-57). Se la vendita allo scoperto non parte "
     "(nessuna barra il giorno dopo) o il titolo viene chiuso così, alla chiusura dopo si vende anche il suo SPY, e si conta."),
    ("* **La leva**: 20 × 5% venduti e 20 × 5% di SPY fanno il 200% del conto all'ingresso; il controllo della leva del simulatore è a 3 "
     "volte il conto perché non fermi la regola (gli ordini rifiutati si contano). I contanti non vanno mai sotto zero (la vendita allo "
     "scoperto paga lo SPY)."),
    ("* **Alla fine**: le posizioni ancora aperte il 31 dicembre 2024 si valutano alla chiusura di quel giorno, senza i costi d'uscita."),
    ("* **I costi** come le prove 30-57: metà dello scarto misurato (i titoli non misurati con il valore dei non misurati), slittamento di "
     "mezzo punto base, Interactive Brokers «fisso», prestito dello 0,5% l'anno su ogni notte di borsa dei venduti; lo SPY con la metà del "
     "suo scarto misurato."),
    ("* **I contanti rendono il tasso dei buoni del Tesoro** (`METODO.md`, sezione 4, dalla prova 54; le regole non lo nominano e le prove "
     "55-57 non lo hanno usato: deciso dalla sessione principale il 30 novembre 2026, prima del calcolo). Come la prova 54: il DTB3 di FRED "
     "del giorno prima (l'ultimo valore pubblicato con data prima del giorno di borsa) diviso 360, interesse semplice, per i giorni di "
     "calendario dalla chiusura di borsa prima, sulla parte del conto in contanti alla chiusura prima (contanti diviso valore del conto, "
     "dal simulatore), compresi i soldi della vendita allo scoperto: la vendita paga lo SPY e il conto resta quasi tutto in contanti. Si "
     "aggiunge ai rendimenti di ogni giorno di ciascuna delle tre versioni (con i costi, costi doppi, senza costi), ognuna con i suoi "
     "contanti. **L'esame e la serie salvata usano questa serie**; lo Sharpe resta sui rendimenti grezzi, come per lo SPY. Accanto, da "
     "leggere, la serie con i contanti a zero (come le prove 55-57). Se FRED non risponde il programma si ferma: l'esame non si fa con i "
     "contanti a zero."),
    ("* **«Il titolo meno lo SPY» (da leggere)**: dall'apertura del giorno dopo l'ingresso all'apertura del giorno dopo l'uscita (gli "
     "ordini veri), con i prezzi rettificati per dividendi e frazionamenti come la prova 30, senza costi; «nei giorni del comunicato»: "
     "dalla chiusura dell'ultimo giorno di borsa prima del deposito alla chiusura del giorno di borsa dopo il deposito, per le operazioni "
     "chiuse dal comunicato. Positivo se il titolo fa meglio dello SPY: la strategia, che lo vende, guadagna quando è negativo. Le "
     "operazioni senza uno dei prezzi, o ancora aperte alla fine, restano fuori e si contano."),
    ("* **«Quanti giorni di ritardo»**: dalla data attesa al deposito, in giorni di calendario, per le operazioni chiuse dal comunicato; "
     "accanto, dalla data attesa alla decisione d'ingresso, per tutte."),
    ("* **I giorni in contanti**: i giorni di borsa dal primo ordine al 31 dicembre 2024 senza nessuna posizione alla chiusura."),
    ("* **I trimestri**: quelli delle finestre di `METODO.md` (sezione 4) dal primo giorno del mese del primo ordine in poi, come le prove "
     "55-57."),
    ("* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); "
     "accanto il valore con tutti i gruppi nella varianza."),
]


# --- le date attese, il ritardo, la scelta e l'uscita (senza rete) ----------------------------------------------------------------------
def data_attesa(depositi: Sequence[date], oggi: date) -> date | None:
    """La data attesa (deposito + 364 giorni) per cui alla chiusura di `oggi` l'azienda è in ritardo, o None. `depositi` in ordine;
    si guardano solo quelli fino a `oggi` compreso. In ritardo per il deposito d: d + 364 < oggi e nessun deposito da d + 304 a oggi,
    cioè l'ultimo deposito fino a oggi è prima di d + 304. Fra le date attese in ritardo, la più lontana nel passato."""
    k = bisect.bisect_right(depositi, oggi)
    if k == 0:
        return None
    ultimo = depositi[k - 1]
    i = bisect.bisect_right(depositi, ultimo - SENZA_PRIMA, 0, k)       # il primo deposito d con d + 304 > ultimo
    if i < k and depositi[i] + ANNO < oggi:
        return depositi[i] + ANNO
    return None


def in_ritardo(depositi: Mapping[str, Sequence[date]], membri: Iterable[str], oggi: date) -> dict[str, date]:
    """I `membri` in ritardo alla chiusura di `oggi`, ciascuno con la sua data attesa."""
    out = {}
    for s in sorted(set(membri)):
        a = data_attesa(depositi.get(s, ()), oggi)
        if a is not None:
            out[s] = a
    return out


def scegli_ingressi(candidati: Mapping[str, date], posti: int) -> list[str]:
    """I candidati (simbolo → data attesa) per i `posti` liberi: prima la data attesa più lontana nel passato, a parità in ordine
    alfabetico."""
    if posti <= 0:
        return []
    return sorted(candidati, key=lambda s: (candidati[s], s))[:posti]


def primo_giorno(giorni: Sequence[date], d: date, dopo: bool) -> date | None:
    """Il primo giorno di borsa dopo `d` (`dopo`) o uguale o dopo `d`; None se il calendario finisce prima."""
    k = (bisect.bisect_right if dopo else bisect.bisect_left)(giorni, d)
    return giorni[k] if k < len(giorni) else None


def uscita(giorni: Sequence[date], depositi: Sequence[date], attesa: date, ingresso: date,
           membro: Callable[[date], bool]) -> tuple[date | None, str, date | None]:
    """Il giorno di borsa alla cui chiusura si decide l'uscita, il motivo e il deposito che la fa (o None). Vale la prima di: il giorno
    di borsa dopo il primo deposito che segue l'ingresso; il primo giorno di borsa almeno 30 giorni dopo la data attesa, se fino a lui
    non c'è un deposito; il primo giorno di borsa in cui il titolo non è membro. Il giorno è None se cade dopo il calendario (la posizione
    resta aperta alla fine)."""
    k = bisect.bisect_right(depositi, ingresso)
    dep = depositi[k] if k < len(depositi) else None
    g30 = primo_giorno(giorni, attesa + TRENTA, dopo=False)
    if dep is not None and (g30 is None or dep <= g30):
        fine, motivo = primo_giorno(giorni, dep, dopo=True), MOTIVI[0]
    else:
        fine, motivo, dep = g30, MOTIVI[1], None
    i0 = bisect.bisect_right(giorni, ingresso)
    i1 = len(giorni) if fine is None else bisect.bisect_left(giorni, fine)     # fino al giorno prima di `fine`: a pari giorno, `fine`
    for g in giorni[i0:i1]:
        if not membro(g):
            return g, MOTIVI[2], None
    return fine, motivo, dep


@dataclass(frozen=True)
class Operazione:
    simbolo: str
    attesa: date
    ingresso: date              # la chiusura della decisione d'ingresso (ordine all'apertura dopo)
    uscita: date | None         # la chiusura della decisione d'uscita; None: ancora aperta alla fine
    motivo: str                 # comunicato, 30 giorni, indice (o «aperta alla fine»)
    deposito: date | None       # il deposito che fa l'uscita per il comunicato


def programma(giorni: Sequence[date], depositi: Mapping[str, Sequence[date]], membri_di: Callable[[date], set[str]],
              dal: date = DAL, fino: date = FINO, massimo: int = MASSIMO,
              vendibile: Callable[[str, date], bool] | None = None) -> tuple[list[Operazione], dict]:
    """Le operazioni della regola, giorno per giorno, dalle sole date (nessun prezzo, tranne `vendibile`: il titolo ha la barra del
    giorno della decisione). Le decisioni sono i giorni di borsa da `dal` a `fino` che hanno un giorno di borsa dopo (l'esecuzione).
    Restituisce anche: i ritardi visti (titolo, data attesa) → primo giorno da candidato; i conteggi di ogni giorno (giorno, membri in
    ritardo, candidati, posti liberi, ingressi, aperte dopo); i ritardi che hanno aspettato per la barra mancante."""
    giorni = sorted(giorni)
    decisioni = [g for g in giorni[:-1] if dal <= g <= fino]
    ops: list[Operazione] = []
    attive: list[Operazione] = []
    entrati: set[tuple[str, date]] = set()
    visti: dict[tuple[str, date], date] = {}
    senza_barra: set[tuple[str, date]] = set()
    conteggi = []
    for g in decisioni:
        attive = [op for op in attive if op.uscita is None or op.uscita >= g]
        occupati = {op.simbolo for op in attive}
        restano = sum(1 for op in attive if op.uscita is None or op.uscita > g)
        membri = membri_di(g)
        r = in_ritardo(depositi, membri, g)
        cand = {}
        for s, a in r.items():
            if (s, a) in entrati or s in occupati or g >= a + TRENTA:
                continue
            visti.setdefault((s, a), g)
            if vendibile is not None and not vendibile(s, g):
                senza_barra.add((s, a))
                continue
            cand[s] = a
        scelti = scegli_ingressi(cand, massimo - restano)
        for s in scelti:
            a = cand[s]
            u, motivo, dep = uscita(giorni, depositi.get(s, ()), a, g, lambda x, s=s: s in membri_di(x))
            if u is not None and primo_giorno(giorni, u, dopo=True) is None:
                u = None                                    # l'uscita decisa l'ultimo giorno si eseguirebbe dopo il periodo
            op = Operazione(s, a, g, u, motivo if u is not None else "aperta alla fine", dep if u is not None else None)
            ops.append(op)
            attive.append(op)
            entrati.add((s, a))
        conteggi.append((g, len(r), len(cand), max(massimo - restano, 0), len(scelti), restano + len(scelti)))
    return ops, {"visti": visti, "conteggi": conteggi, "senza_barra": senza_barra, "decisioni": decisioni}


def giorni_in_contanti(ops: Iterable[Operazione], giorni: Sequence[date], dal: date) -> int:
    """I giorni di borsa da `dal` senza nessuna posizione alla chiusura: una posizione è in mano dal giorno dopo l'ingresso al giorno
    della decisione d'uscita compreso (esce all'apertura dopo)."""
    dentro = np.zeros(len(giorni), dtype=int)
    pos = {g: i for i, g in enumerate(giorni)}
    for op in ops:
        a = pos[op.ingresso] + 1
        b = pos[op.uscita] + 1 if op.uscita is not None else len(giorni)
        dentro[a:b] += 1
    return int(sum(1 for g, n in zip(giorni, dentro) if g >= dal and n == 0))


# --- l'esecuzione nel simulatore -------------------------------------------------------------------------------------------------------
def strategia(ops: Iterable[Operazione], registro: dict | None = None, quota: float = QUOTA, fondo: str = FONDO):
    """Alla chiusura dell'ingresso: venduto allo scoperto il titolo per `quota` del conto e comprato `fondo` per lo stesso valore; alla
    chiusura dell'uscita: ricomprato il titolo e venduto il suo `fondo`. Ordini a mercato per l'apertura dopo (il simulatore). Un titolo
    venduto che il giorno dopo non è in mano (la vendita non è partita, o il simulatore lo ha chiuso perché sparito) perde la copertura
    alla chiusura dopo. `registro` conta: coperture tolte, ingressi senza prezzo, ingressi a zero azioni; e tiene in «cassa» la parte del
    conto in contanti alla chiusura di ogni giorno (per i contanti al tasso dei buoni del Tesoro)."""
    per_in: dict[date, list[Operazione]] = {}
    per_out: dict[date, list[Operazione]] = {}
    for op in ops:
        per_in.setdefault(op.ingresso, []).append(op)
        if op.uscita is not None:
            per_out.setdefault(op.uscita, []).append(op)
    reg = registro if registro is not None else {}
    for k in CONTATORI:
        reg.setdefault(k, 0)
    cassa = reg.setdefault("cassa", {})
    coperture: dict[str, tuple[int, date]] = {}          # titolo venduto → (azioni del fondo comprate con lui, giorno della decisione)

    def chiusura_di(storia: Storia, s: str, giorno: date) -> float | None:
        h = storia(s)
        if h is None or h.empty or h.index[-1] != giorno:
            return None
        p = float(h["close"].iloc[-1])
        return p if np.isfinite(p) and p > 0 else None

    def decidi(giorno: date, storia: Storia, stato: StatoConto) -> list:
        spy, ordini = 0, []
        v = stato.valore()
        cassa[giorno] = stato.contanti / v if v > 0 else 0.0
        for s, (m, g0) in sorted(coperture.items()):
            if g0 < giorno and stato.azioni.get(s, 0.0) >= 0:
                spy -= m
                del coperture[s]
                reg["coperture tolte"] += 1
        for op in per_out.get(giorno, []):
            q = stato.azioni.get(op.simbolo, 0.0)
            if q < 0:
                ordini.append((op.simbolo, Ordine(-q, "mercato", etichetta="uscita")))
            if op.simbolo in coperture:
                spy -= coperture.pop(op.simbolo)[0]
        entrano = per_in.get(giorno, [])
        if entrano:
            p_f = chiusura_di(storia, fondo, giorno)
            for op in entrano:
                p = chiusura_di(storia, op.simbolo, giorno)
                if p is None or p_f is None:
                    reg["senza prezzo"] += 1
                    continue
                n = int(quota * v / p)
                m = int(n * p / p_f)
                if n <= 0 or m <= 0:
                    reg["zero azioni"] += 1
                    continue
                ordini.append((op.simbolo, Ordine(-n, "mercato", etichetta="ingresso")))
                spy += m
                coperture[op.simbolo] = (m, giorno)
        if spy:
            ordini.append((fondo, Ordine(spy, "mercato", etichetta="copertura")))
        return ordini
    return decidi


# --- le letture accanto (senza costi) ---------------------------------------------------------------------------------------------------
def prezzi_rettificati(barre: pd.DataFrame, rett: pd.Series) -> tuple[dict[date, float], dict[date, float]]:
    """Le aperture e le chiusure rettificate (dividendi e frazionamenti) per giorno, come la prova 30: apertura × rettificata / chiusura."""
    if barre is None or barre.empty:
        return {}, {}
    giorni = pd.Index(controlli.date_ny(barre.index))
    c = rett.reindex(giorni).to_numpy(dtype=float)
    a = barre["open"].to_numpy(dtype=float) * c / barre["close"].to_numpy(dtype=float)
    return ({g: float(x) for g, x in zip(giorni, a) if np.isfinite(x) and x > 0},
            {g: float(x) for g, x in zip(giorni, c) if np.isfinite(x) and x > 0})


def relativo(p: Mapping[date, float], f: Mapping[date, float], g0: date | None, g1: date | None) -> float | None:
    """Il titolo meno il fondo fra due prezzi dello stesso tipo, o None se ne manca uno."""
    if g0 is None or g1 is None or not all(g in x for x in (p, f) for g in (g0, g1)):
        return None
    return (p[g1] / p[g0] - 1) - (f[g1] / f[g0] - 1)


def letture(ops: Iterable[Operazione], giorni: Sequence[date], prezzi: Mapping[str, tuple[dict, dict]],
            fondo: str = FONDO) -> dict:
    """Per ogni operazione il titolo meno lo SPY dall'apertura dopo l'ingresso all'apertura dopo l'uscita, e (chiuse dal comunicato) dalla
    chiusura prima del deposito alla chiusura del giorno di borsa dopo; i giorni di ritardo."""
    fa, fc = prezzi[fondo]
    tutta, comunicato, fuori = [], [], {"aperte alla fine": 0, "senza prezzi": 0, "comunicato senza prezzi": 0}
    ritardo, attesa_ingresso = [], []
    for op in ops:
        attesa_ingresso.append((op.ingresso - op.attesa).days)
        pa, pc = prezzi.get(op.simbolo, ({}, {}))
        if op.uscita is None:
            fuori["aperte alla fine"] += 1
        else:
            x = relativo(pa, fa, primo_giorno(giorni, op.ingresso, True), primo_giorno(giorni, op.uscita, True))
            if x is None:
                fuori["senza prezzi"] += 1
            else:
                tutta.append((op.ingresso, x))
        if op.motivo == MOTIVI[0] and op.deposito is not None:
            ritardo.append((op.deposito - op.attesa).days)
            k = bisect.bisect_left(giorni, op.deposito)
            prima = giorni[k - 1] if k > 0 else None
            y = relativo(pc, fc, prima, primo_giorno(giorni, op.deposito, True))
            if y is None:
                fuori["comunicato senza prezzi"] += 1
            else:
                comunicato.append((op.ingresso, y))
    return {"tutta": tutta, "comunicato": comunicato, "fuori": fuori, "ritardo": ritardo, "attesa_ingresso": attesa_ingresso}


# --- i dati -----------------------------------------------------------------------------------------------------------------------------
def carica_depositi(finta: bool = False) -> dict[str, list[date]]:
    """Simbolo di allora → date dei depositi dei comunicati (in ordine, senza doppioni). Con `finta`, le date di ogni azienda date a
    un'altra a caso: servono solo a provare il programma senza vedere il risultato vero."""
    c = pd.read_csv(COMUNICATI, dtype=str)
    c["deposito"] = pd.to_datetime(c["deposito"]).dt.date
    out = {str(s): sorted(set(d)) for s, d in c.groupby("simbolo_allora")["deposito"]}
    if finta:
        chiavi = sorted(out)
        valori = [out[s] for s in chiavi]
        out = {s: valori[i] for s, i in zip(chiavi, np.random.default_rng(58).permutation(len(chiavi)))}
    return out


def calcola(finta: bool = False) -> dict:
    fini, membri = fine_mese()

    def membri_di(g: date) -> set[str]:
        return membri_al(g, fini, membri)
    depositi = carica_depositi(finta)
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima dei prezzi: senza FRED ci si ferma subito
    if finta:
        TIPI.update(raw="1Day_raw", az="azioni", asof=None)
    else:
        scarica(["SPY", "QQQ"])
        scarica([FONDO], TIPI["raw"], TIPI["az"], TIPI["asof"])
    b_spy, r_spy, _ = prepara_titolo(FONDO, FINO, TIPI["raw"], TIPI["az"])
    giorni = sorted(d for d in r_spy.index if DAL <= d <= FINO)
    # chi può entrare: i membri in ritardo in almeno un giorno, prima dei prezzi (solo per sapere quali prezzi servono)
    _, info0 = programma(giorni, depositi, membri_di)
    simboli = sorted({s for s, _ in info0["visti"]})
    if not finta:
        scarica(simboli, TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {FONDO: b_spy}, {FONDO: r_spy}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({type(e).__name__})")
    ha = {s: set(rett[s].index) for s in rett}

    def vendibile(s: str, g: date) -> bool:
        return s in ha and g in ha[s]
    ops, info = programma(giorni, depositi, membri_di, vendibile=vendibile)
    prezzi = {s: prezzi_rettificati(barre[s], rett[s]) for s in {op.simbolo for op in ops} | {FONDO}}
    base_dati = {"ops": ops, "info": info, "giorni": giorni, "simboli": len(simboli), "senza": senza,
                 "con_depositi": len(set(simboli) & set(depositi)), "letture": letture(ops, giorni, prezzi)}
    if not ops:
        return {**base_dati, "g": None}
    usati = {op.simbolo for op in ops} | {FONDO}
    b = {s: barre[s] for s in usati}
    base = costi_per(sorted(usati - {FONDO}), scarti_misurati(ESITO_SCARTI), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    base[FONDO] = Costi(mezzo_scarto=MEZZO_SCARTO["SPY"], slittamento=0.5 * PB, **IB_FISSO)
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    registri: dict[str, dict] = {nome: {} for nome, _ in varianti}
    out = {nome: simula_conto(b, strategia(ops, registri[nome]), {s: f(base[s]) for s in b}, capitale=CAPITALE,
                              liquida_dopo=LIQUIDA_DOPO, leva_massima=LEVA) for nome, f in varianti}
    primo = out["costi"].esecuzioni["giorno"].min()
    zero = {k: rendimenti(v.valore[v.valore.index >= primo]) for k, v in out.items()}       # i contanti a zero (da leggere)
    g = {k: con_i_contanti(x, registri[k]["cassa"], tassi) for k, x in zero.items()}       # i contanti al tasso: l'esame
    return {**base_dati, "g": g, "zero": zero, "out": out, "registro": registri["costi"], "fonte_tassi": fonte_tassi,
            "contanti": giorni_in_contanti(ops, giorni, primo)}


# --- i risultati ------------------------------------------------------------------------------------------------------------------------
def trimestri(g: pd.Series) -> list[float]:
    """Il guadagno dei trimestri delle finestre di `METODO.md` (sezione 4) dal primo giorno del mese del primo giorno della serie."""
    a = g.index.min()
    dal = date(a.year, a.month, 1)
    return [float((1 + g[(g.index >= x) & (g.index < y)]).prod() - 1)
            for x, y in (f["prova"] for f in finestre(date(2016, 1, 1), date(2025, 1, 1), chiuso_dal=date(2025, 1, 1))) if x >= dal]


def con_i_contanti(g: pd.Series, cassa: Mapping[date, float], tassi: pd.Series) -> pd.Series:
    """La serie `g` con i contanti al tasso dei buoni del Tesoro (`METODO.md`, sezione 4): ogni giorno in più la parte del conto in
    contanti alla chiusura di borsa prima (`cassa`: giorno → contanti / valore del conto, per tutti i giorni del simulatore) per il
    rendimento dei contanti della prova 54 (il DTB3 del giorno prima /360 per i giorni di calendario dalla chiusura prima). Un giorno senza
    una chiusura prima in `cassa` non ne ha."""
    cal = list(g.index)
    giorni = sorted(cassa)
    r = contanti(giorni, tassi).reindex(cal).fillna(0.0)
    w = pd.Series(cassa, dtype=float).sort_index().shift(1).reindex(cal).fillna(0.0)
    return g + w * r


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte. Senza FRED il programma si ferma con un errore chiaro (l'esame non si fa con i
    contanti a zero); solo nella prova locale (`finta`) si va avanti con i contanti a zero, e si dice."""
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 12, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2016-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        if finta:
            return pd.Series([0.0], index=[date(1954, 1, 4)]), f"senza FRED ({type(e).__name__}): contanti a zero"
        raise SystemExit(f"prova 58 fermata: il tasso dei buoni del Tesoro (DTB3 di FRED) non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). L'esame vuole i contanti al tasso (METODO.md, sezione 4): non si fa con i contanti a zero. "
                         "Rilanciare il lavoro quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def contatori(c: dict) -> str:
    return ", ".join(f"{k} {c['registro'].get(k, 0)}" for k in CONTATORI)


def media_t(x: Sequence[float]) -> str:
    x = np.asarray(x, dtype=float)
    if len(x) == 0:
        return "nessuna operazione"
    return f"{x.mean():+.2%} per operazione (t {t_di(x):.2f}), mediana {np.median(x):+.2%}, positive {(x > 0).mean():.0%} su {len(x)}"


def per_anno(serie: Sequence[tuple[date, float]]) -> str:
    if not serie:
        return ""
    s = pd.Series([x for _, x in serie], index=[d.year for d, _ in serie]).groupby(level=0).mean()
    return " Per anno dell'ingresso (media): " + " ".join(f"{y}: {v:+.2%}" for y, v in s.items()) + "."


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui ritardi e sulle operazioni, che si scrivono anche senza nessuna operazione."""
    ops, info = c["ops"], c["info"]
    visti = info["visti"]
    entrati = {(op.simbolo, op.attesa) for op in ops}
    anni = sorted({g.year for g in visti.values()} | {op.ingresso.year for op in ops})
    v_anno = pd.Series([g.year for g in visti.values()]).value_counts() if visti else pd.Series(dtype=int)
    e_anno = pd.Series([op.ingresso.year for op in ops]).value_counts() if ops else pd.Series(dtype=int)
    mot = pd.crosstab(pd.Series([op.ingresso.year for op in ops], name="anno"), pd.Series([op.motivo for op in ops], name="m")) \
        if ops else pd.DataFrame()
    cont = pd.DataFrame(info["conteggi"], columns=["giorno", "ritardo", "candidati", "posti", "ingressi", "aperte"])
    pieni = int(((cont["candidati"] > cont["posti"])).sum()) if len(cont) else 0
    dec = info["decisioni"]
    righe = [
        (f"* Decisioni {len(dec)} ({dec[0] if dec else '—'} → {dec[-1] if dec else '—'}); membri in ritardo almeno un giorno {c['simboli']} "
         f"(con le date dei comunicati {c['con_depositi']}), senza prezzi {len(c['senza'])}"
         + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "") + "."),
        ("* **I ritardi** (membri in ritardo prima dei 30 giorni, per anno del primo giorno da candidato) e **le operazioni** (per anno "
         "dell'ingresso): " + "; ".join(f"{y}: {int(v_anno.get(y, 0))} ritardi, {int(e_anno.get(y, 0))} operazioni" for y in anni)
         + f". In tutto {len(visti)} ritardi, {len(ops)} operazioni; non entrati {len(set(visti) - entrati)} (di cui senza la barra in "
         f"almeno un giorno {len(info['senza_barra'] - entrati)})."),
        (f"* **Il tetto dei 20**: giorni con più candidati che posti {pieni} su {len(cont)}; membri in ritardo nello stesso giorno: mediana "
         f"{cont['ritardo'].median() if len(cont) else 0:.0f}, massimo {cont['ritardo'].max() if len(cont) else 0:.0f}; posizioni aperte "
         f"dopo la decisione: mediana {cont['aperte'].median() if len(cont) else 0:.0f}, massimo {cont['aperte'].max() if len(cont) else 0:.0f}."),
    ]
    if ops:
        righe.append("* **Le uscite** per anno dell'ingresso: " + "; ".join(
            f"{y}: " + ", ".join(f"{m} {int(mot.loc[y].get(m, 0))}" for m in (*MOTIVI, "aperta alla fine") if mot.loc[y].get(m, 0))
            for y in mot.index) + ".")
    return righe


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 58 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p058` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  "`P058_conti_in_ritardo.md` (committate prima). **Nessuna operazione: niente da esaminare** (da controllare le date dei "
                  "comunicati e i simboli dei membri)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(testo[-4:]))
        return
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    lt = c["letture"]
    if finta:
        print(f"PROVA LOCALE con le date dei comunicati date ad altre aziende (non è il risultato; {c['fonte_tassi']}): Sharpe "
              f"{sr(gc):.2f} (contanti a zero {sr(c['zero']['costi']):.2f}), senza costi {sr(g['senza costi']):.2f}, ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, senza barra {r.senza_barra}, liquidati "
              f"{len(r.liquidati)}, commissioni {r.commissioni:,.0f}; operazioni {len(c['ops'])}, ritardi {len(c['info']['visti'])}; "
              f"titolo meno SPY {media_t([x for _, x in lt['tutta']])}; giorni in contanti {c['contanti']}; {contatori(c)}; senza prezzi "
              f"{len(c['senza'])}")
        return
    spy = comprare_e_tenere("SPY", a, b)
    miscela = carica_serie()["P025_miscela"]
    salva_serie("P058_conti_in_ritardo", gc)
    comuni = miscela.index.intersection(gc.index)
    salva_serie("P058_miscela", 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
    tutte = carica_serie()
    nuova = tutte["P058_miscela"]
    ast = asticella.sharpe_corretto(gc, tutte)
    q = trimestri(gc)
    quota = sum(x > 0 for x in q) / len(q)
    sr_c, sr_2 = sr(gc), sr(g["costi doppi"])
    da_sola = sr_c > sr(spy) and ast["sharpe_corretto"] >= asticella.SOGLIA and sr_2 > 0 and quota >= 0.6
    corr = float(np.corrcoef(miscela.loc[comuni], gc.loc[comuni])[0, 1])
    spy_c = comprare_e_tenere("SPY", comuni.min(), comuni.max())
    t_parte = t_di(gc.to_numpy())
    t_senza = t_di(gc[[not (x.year == 2020 and x.month == 3) for x in gc.index]].to_numpy())
    vinte = campionamento(miscela.loc[comuni], gc.loc[comuni])
    entra = (sr(gc.loc[comuni]) > 0 and sr(g["costi doppi"].reindex(comuni).dropna()) > 0 and corr < 0.3
             and sr(nuova) > sr(miscela.loc[comuni]) and sr(nuova) > sr(spy_c) and t_parte >= 1.3 and t_senza >= 1.3 and vinte >= 0.8)
    anni = (1 + gc).groupby(pd.Index([x.year for x in gc.index])).prod() - 1
    ma = gc[[in_marzo_aprile_2020(x) for x in gc.index]]
    senza_ma = gc[[not in_marzo_aprile_2020(x) for x in gc.index]]
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - c["out"]["costi"].valore.iloc[-1])
    giorni_serie = len(gc)
    rit, ai = np.array(lt["ritardo"]), np.array(lt["attesa_ingresso"])
    cassa_media = float(pd.Series(c["registro"]["cassa"], dtype=float).reindex(gc.index).mean())
    z = c["zero"]
    testo = ["# Prova 58 — risultati", "",
             (f"Calcolato da `python -m stock.prove.p058` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
              f"`P058_conti_in_ritardo.md` (committate prima). Dal {a} al {b}. Nel conto dell'asticella: {len(tutte)} serie."), "",
             "**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):", "",
             *AMBIGUITA, "",
             *righe_dei_dati(c),
             (f"* **Il titolo meno lo SPY, dall'ingresso all'uscita, senza costi** (la strategia guadagna quando è negativo): "
              f"**{media_t([x for _, x in lt['tutta']])}**.{per_anno(lt['tutta'])}"),
             (f"* **Lo stesso nei soli giorni del comunicato** (il giorno del deposito e quello dopo, operazioni chiuse dal comunicato): "
              f"**{media_t([x for _, x in lt['comunicato']])}**.{per_anno(lt['comunicato'])} Fuori dalle due letture: {lt['fuori']}."),
             (f"* **Quanti giorni di ritardo**: dalla data attesa al deposito mediana "
              f"{(f'{np.median(rit):.0f}' if len(rit) else '—')} giorni (dal 25° al 75° percentile "
              f"{(f'{np.percentile(rit, 25):.0f}-{np.percentile(rit, 75):.0f}' if len(rit) else '—')}); dalla data attesa all'ingresso "
              f"mediana {(f'{np.median(ai):.0f}' if len(ai) else '—')}."),
             (f"* **I contanti al tasso dei buoni del Tesoro** ({c['fonte_tassi']}): contanti in media il {cassa_media:.0%} del conto "
              f"alla chiusura; il tasso aggiunge {tot(gc) - tot(c['zero']['costi']):+.1%} al guadagno totale con i costi "
              f"({tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a zero)."),
             (f"* **I giorni in contanti** (nessuna posizione alla chiusura): {c['contanti']} su {giorni_serie} giorni di borsa della serie "
              f"({c['contanti'] / giorni_serie:.0%})."),
             (f"* **I costi pagati**: ordini {len(r.esecuzioni)}, senza barra {r.senza_barra}, uscite rimandate {r.uscite_rimandate}, "
              f"liquidati {len(r.liquidati)}, rifiutati {r.rifiutati}; commissioni {r.commissioni:,.0f} dollari, scarto e slittamento "
              f"{r.costo_scarto:,.0f}; in tutto, con il prestito dei venduti, il conto (contanti a zero) finisce {costo_tutto:,.0f} dollari "
              f"sotto quello senza costi (capitale {CAPITALE:,.0f}). Nel simulatore: {contatori(c)}."),
             (f"* **Marzo-aprile 2020 a parte**: la strategia con i costi {tot(ma):+.1%} in quei due mesi; lo Sharpe con i costi senza quei "
              f"due mesi {sr(senza_ma):.2f}."), "",
             "| | La strategia | Tenere lo SPY |", "|---|---|---|",
             (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
              f"{tot(g['costi doppi']):+.1%} | {tot(spy):+.1%} |"),
             f"| **1.** Sharpe annuo con i costi | **{sr_c:.2f}** (senza costi {sr(g['senza costi']):.2f}) | {sr(spy):.2f} |",
             (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
              f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
              f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza {ast['sharpe_corretto_tutti']:.2f}; "
              f"t dello Sharpe {ast['t_sharpe']:.2f}) | — |"),
             f"| **3.** Sharpe con i costi doppi (> 0) | {sr_2:.2f} | — |",
             f"| **4.** Trimestri in guadagno (60%) | {sum(x > 0 for x in q)} su {len(q)} ({quota:.0%}) | — |",
             f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(spy):.1%} |",
             f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | — |",
             (f"| Sharpe con i contanti a zero (come le prove 55-57, da leggere): con i costi / senza costi / costi doppi | "
              f"{sr(z['costi']):.2f} / {sr(z['senza costi']):.2f} / {sr(z['costi doppi']):.2f} ({tot(z['costi']):+.1%} con i costi) | — |"),
             f"| **Esito da sola** | **{'passa la ricerca' if da_sola else 'bocciata'}** | |", "",
             (f"**Per entrare nella miscela** (giorni in comune dal {comuni.min()} al {comuni.max()}): Sharpe della parte "
              f"{sr(gc.loc[comuni]):.2f}, con i costi doppi {sr(g['costi doppi'].reindex(comuni).dropna()):.2f}; correlazione con la "
              f"miscela {corr:.2f} (soglia 0,3); miscela nuova {sr(nuova):.2f} contro {sr(miscela.loc[comuni]):.2f} della miscela e "
              f"{sr(spy_c):.2f} del tenere lo SPY; **t dello Sharpe della parte {t_parte:.2f}, senza marzo 2020 {t_senza:.2f} (soglia 1,3 "
              f"tutti e due)**; **miscela nuova più alta nel {vinte:.0%} dei campionamenti (soglia 80%)**. **Esito: "
              f"{'entra nella miscela (prima il revisore)' if entra else 'non entra'}**"), "",
             ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
              "famiglia «comunicato» (prove 30 e 34) non l'ha mai usato; servono le date dei comunicati 2024-2026 dalla SEC. Nel conto: 2 "
              "prove (la strategia e la miscela).")]
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join(testo[-14:]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
