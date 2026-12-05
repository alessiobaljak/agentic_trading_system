"""Prova 65 — i fondi dei paesi esteri reagiscono troppo allo SPY quando la loro borsa è chiusa: nei giorni grandi la posizione contraria
nel fondo, coperta con lo SPY, dall'asta di chiusura all'asta d'apertura del giorno di borsa dopo (idea I87; Levy e Lieberman 2013).

    python -m stock.prove.p065            # DTB3 di FRED, calendario e prezzi di Alpaca: gira su GitHub (azioni-ricerca, prova=p065)
    python -m stock.prove.p065 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Regole: `P065_fondi_esteri_reagiscono_troppo.md` (scritte e committate prima del calcolo). Il movimento dello SPY dopo la chiusura della
borsa di casa sulle barre di 30 minuti (le ore estere con `zoneinfo`, l'ora legale di ciascun paese), il giorno grande sull'80° percentile
dei 252 giorni di borsa prima, il tetto di 10 fondi. Il simulatore delle prove 31-62 non ha ordini all'asta di chiusura: qui un **conto
semplice in dollari** (ingresso alla chiusura rettificata, uscita all'apertura rettificata dopo; vedi `AMBIGUITA`), con le tre varianti di
costo, i contanti al tasso dei buoni del Tesoro (`p058.con_i_contanti` sulla parte del conto in contanti di ogni chiusura), ogni Sharpe, il
t, i trimestri e l'asticella oltre i contanti (`p059.esame_da_sola` ed `esame_miscela`) e le tre letture accanto (`simulatore/confronti.py`).
I prezzi restano fuori dal repository (`<cartella dati>/<SIMBOLO>/p065_*.csv.gz` e `<cartella dati>/p065/scarti.csv`): il lavoro si
riprende da dove si è fermato. Nel conto: 2 prove (la strategia e la miscela).
"""
from __future__ import annotations

import math
import random
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli
from stock.dati.scarto import fotografie_al_minuto, scarto_relativo
from stock.prove.p001 import CAPITALE, IB_FISSO, PB, QUI, carica_serie, salva_serie
from stock.prove.p027 import aspetta_fuori_dagli_ordini, passeggero
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import dtb3
from stock.prove.p058 import con_i_contanti
from stock.prove.p059 import esame_da_sola, esame_miscela, esito, oltre, per_anno, sui_giorni
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi

NY_NOME = "America/New_York"
NY, BERLINO, LONDRA = ZoneInfo(NY_NOME), ZoneInfo("Europe/Berlin"), ZoneInfo("Europe/London")
INDICE = "SPY"
EUROPA = ("EWG", "EWU", "EWQ", "EWL", "EWP", "EWI", "EWN", "EWD")
ASIA = ("EWJ", "EWH", "EWS", "EWT", "EWY", "EWA")
FONDI = EUROPA + ASIA
SIMBOLI = (*FONDI, INDICE)
CONTINENTE, REGNO_UNITO = (BERLINO, time(17, 30)), (LONDRA, time(16, 30))
CASA = {s: REGNO_UNITO if s == "EWU" else CONTINENTE for s in EUROPA}          # l'Asia e il Pacifico: nessuna (dall'apertura americana)
NOMI_CASA = {CONTINENTE: "Europa continentale e Svezia (17:30 di Berlino)", REGNO_UNITO: "Regno Unito (16:30 di Londra)",
             None: "Asia e Pacifico (dall'apertura americana)"}
PRIMA_BARRA, ULTIMA_BARRA = time(9, 30), time(15, 0)       # la prima barra della seduta; la barra delle 15:00-15:30
APERTURA_INTERA, CHIUSURA_INTERA = time(9, 30), time(16, 0)
DATI_DAL, FINO = date(2015, 1, 2), date(2024, 12, 31)
CALENDARIO_DAL, CALENDARIO_ENTRO = date(2015, 1, 1), date(2016, 1, 4)
DECISIONI_DAL = date(2016, 1, 4)
BARRE_ENTRO = date(2016, 1, 4)                # le barre al giorno dello SPY devono cominciare entro qui (ambiguità chiuse, 5 dic)
TRIMESTRI_DAL, CHIUSO_DAL = date(2016, 1, 1), date(2025, 1, 1)
STORIA, MINIMO_STORIA, PERCENTILE = 252, 200, 0.80
METODO_PERCENTILE = "linear"                 # vedi AMBIGUITA: l'80° percentile di numpy, interpolato; «sopra» è strettamente sopra
QUOTA, MASSIMO = 0.10, 10                    # il 10% del conto per fondo (e lo SPY per lo stesso valore), al massimo 10 fondi
BUCO_MASSIMO = 20                            # più giorni di borsa di fila senza barre al giorno: il fondo si toglie
SLITTAMENTO = 2 * PB                         # 2 punti base per lato (le aste)
PRESTITO = 0.005                             # il prestito del lato venduto, l'anno
GIORNI_PRESTITO = 360                        # vedi AMBIGUITA: per giorno di calendario dalla chiusura all'apertura, diviso 360
MEZZO_SCARTO_NON_MISURATO = 5 * PB           # se lo scarto non si può misurare
GIORNI_SCARTO, SEME_SCARTO = 60, 65          # vedi AMBIGUITA: 60 giorni a seduta intera estratti a caso, gli stessi per tutti
MINIMO_FOTOGRAFIE = 20                       # vedi AMBIGUITA: con meno fotografie lo scarto non è misurato
ORE_SCARTO = {"chiusura": time(15, 59), "apertura": time(9, 31)}
AZIONI_PER_ECCESSO = True                    # vedi AMBIGUITA: le azioni delle commissioni arrotondate per eccesso
SPY_PER_OGNI_FONDO = True                    # vedi AMBIGUITA: lo SPY di ogni fondo è un ordine suo (nessuna somma fra i fondi del giorno)
TEMPO_MASSIMO = timedelta(minutes=280)       # lo scarico si ferma prima dei 340 minuti del lavoro di GitHub (i file restano)
TIPI = {"all": "p065_1Day_all", "raw": "p065_1Day_raw"}
TIPO_MEZZORE = "p065_30Min_all_{anno}"
ANNI = range(DATI_DAL.year, FINO.year + 1)
INIZIO_UTC, FINE_UTC = datetime(2015, 1, 1, 5, tzinfo=UTC), datetime(2025, 1, 1, 5, tzinfo=UTC)
RISULTATI = QUI / "P065_risultati.md"
NOME, NOME_MISCELA = "P065_fondi_esteri", "P065_miscela"
MOTIVI = ("chiusura anticipata", "senza le barre di 30 minuti dello SPY", "meno di 200 giorni nella storia")
CONTATORI = ("saltati per il tetto", "ancora in mano", "senza la barra all'ingresso", "uscite rimandate", "aperte alla fine")
_INIZIO: list[datetime] = []                 # l'ora d'inizio del lancio vero (per il tempo massimo dello scarico)

AMBIGUITA = [
    ("* **Il conto** (le regole non lo dicono): il simulatore delle prove 31-62 esegue solo all'apertura dopo la decisione e non ha ordini "
     "all'asta di chiusura, quindi un **conto semplice in dollari**: alla chiusura delle 16:00 del giorno grande il fondo si compra (o si "
     "vende allo scoperto) per il 10% del valore del conto a quella chiusura (dopo le uscite del mattino, prima degli ingressi; lo stesso "
     "valore per tutti i fondi del giorno), al prezzo di chiusura della barra al giorno; lo SPY per lo stesso numero di dollari dall'altra "
     "parte. All'apertura del giorno di borsa dopo tutti e due si chiudono al prezzo d'apertura della barra al giorno. I prezzi sono quelli "
     "rettificati per dividendi e frazionamenti (`all`): un dividendo staccato all'apertura dell'uscita entra nel guadagno (il comprato lo "
     "incassa, il venduto lo paga). Le quote sono in dollari (azioni frazionarie)."),
    ("* **Le commissioni** (Interactive Brokers «fisso») vogliono il numero di azioni scambiate: dollari diviso il prezzo **come scambiato** "
     "(le barre al giorno `raw`, scaricate solo per questo: con i prezzi rettificati un raggruppamento delle azioni darebbe meno azioni), "
     "**arrotondate per eccesso**. All'uscita i dollari sono il valore della posizione all'apertura."),
    ("* **Lo SPY di ogni fondo è un ordine suo**: due fondi dello stesso giorno con lo SPY in versi opposti, o nello stesso verso, pagano "
     "ciascuno scarto, slittamento, commissioni e prestito della sua parte di SPY, senza sommarle (la lettura più prudente: le regole dicono "
     "«coperta con lo SPY per lo stesso valore», fondo per fondo)."),
    ("* **Il prestito** del lato venduto (il fondo o lo SPY): 0,5% l'anno sul valore venduto all'ingresso, **per giorno di calendario** dalla "
     "chiusura dell'ingresso all'apertura dell'uscita **diviso 360** (un fine settimana conta 3 giorni; la lettura più prudente, come la prova "
     "63). I costi doppi raddoppiano tutto, prestito compreso (`Costi.raddoppiati`)."),
    ("* **Lo scarto misurato** (`stock/dati/scarto.py`): **60 giorni** a seduta intera estratti a caso (seme 65) dal 4 gennaio 2016 al 31 "
     "dicembre 2024, gli stessi per i 14 fondi e lo SPY; in ogni giorno il minuto delle 15:59 e quello delle 9:31 (dalle 9:31:00 alle "
     "9:32:00), l'ultima quotazione valida degli ultimi 15 secondi del minuto, se non c'è di tutto il minuto (come le prove 36 e 42). Per "
     "ogni simbolo e minuto la **mediana**; **metà della mediana delle 15:59 all'ingresso, metà di quella delle 9:31 all'uscita**. Con meno "
     "di 20 fotografie lo scarto «non si può misurare»: 5 punti base di metà scarto (anche per lo SPY)."),
    ("* **Il giorno grande**: la storia sono i **252 giorni di borsa del calendario di Alpaca prima del giorno** (il giorno escluso); dentro, "
     "contano i giorni con un movimento (le chiusure anticipate e i giorni senza le barre dello SPY non ne hanno) e ne servono almeno 200. "
     "L'80° percentile è quello di numpy con l'interpolazione lineare; «sopra» vuol dire **strettamente sopra**. Il «percentile» della "
     "precedenza è la quota dei valori della storia strettamente sotto il movimento del giorno; a parità, l'ordine alfabetico."),
    ("* **Il movimento dello SPY**: Europa, dalla chiusura della barra di 30 minuti che finisce all'ora di chiusura di casa convertita "
     "all'ora di New York (11:30, o 12:30 nelle settimane in cui l'ora legale americana e quella europea non coincidono; se l'ora cadesse "
     "dentro una barra, la barra che la contiene) alla chiusura della barra delle 15:00-15:30; Asia e Pacifico, dall'apertura della barra "
     "delle 9:30 alla chiusura di quella delle 15:00-15:30. Le barre fuori seduta non contano. Se una delle due barre manca, quel giorno non "
     "ha movimento (nessuna decisione, si conta). Le feste e le chiusure anticipate delle borse di casa non si guardano: le regole fissano "
     "l'ora (in un giorno di festa a Francoforte il movimento parte lo stesso dalle 11:30)."),
    ("* **Le barre di 30 minuti dei fondi**: le regole le elencano fra i dati, ma nessuna regola le usa (il movimento è dello SPY, ingresso e "
     "uscita sono alle aste, con le barre al giorno): si scaricano e se ne contano soltanto i giorni."),
    ("* **Il fondo tolto**: più di 20 giorni di borsa di fila del calendario (dal primo giorno con la barra al giorno dello SPY, che deve "
     "essere entro il 4 gennaio 2016, al 31 dicembre 2024, anche alla fine) senza la barra al giorno rettificata: il fondo esce da tutta la "
     "prova e si dice. Se succede allo SPY (barre al giorno o di 30 minuti) il programma si ferma; anche se le barre al giorno dello SPY "
     "cominciano dopo il 4 gennaio 2016 (ambiguità chiuse il 5 dicembre)."),
    ("* **Le barre che mancano**: un fondo scelto (o lo SPY) senza la barra al giorno, rettificata o come scambiata, il giorno "
     "dell'ingresso non entra e si conta (il posto resta preso: la scelta si fa prima di conoscere la chiusura). All'uscita, una parte "
     "senza la barra del giorno di borsa dopo esce alla prima apertura in cui la barra c'è (si conta); intanto vale l'ultima chiusura vista, "
     "il fondo tiene il posto e non rientra («ancora in mano»)."),
    ("* **Il tetto di 10** conta i fondi ancora in mano alla chiusura, dopo le uscite del mattino (di solito nessuno: tutti escono "
     "all'apertura)."),
    ("* **La fine del periodo**: le decisioni del 31 dicembre 2024 (l'uscita sarebbe il 2 gennaio 2025) entrano, pagano i costi d'ingresso "
     "e valgono la chiusura del 31 dicembre 2024, senza uscita e senza costi d'uscita: il periodo chiuso non si usa. **L'inizio**: il conto "
     "è in contanti (100'000 dollari) alla chiusura del giorno di borsa prima della prima decisione, il primo giorno dal 4 gennaio 2016 con "
     "almeno 200 giorni di movimenti nella storia (il 4 gennaio 2016 se le barre ci sono dal 2015; altrimenti più tardi: lo dice la riga "
     "«Da quando»); il primo rendimento è quello di quel giorno, costi d'ingresso compresi. Lo SPY dell'esame sugli stessi giorni."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-63): ogni giorno la parte del conto in contanti alla chiusura prima "
     "(compresi i soldi della vendita allo scoperto: con le due parti uguali sono quasi tutto il conto) per il DTB3 del giorno prima /360 "
     "per i giorni di calendario. Senza FRED il programma si ferma prima di Alpaca; senza il calendario di Alpaca prima dei prezzi; il "
     "calendario deve cominciare entro il 4 gennaio 2016 e arrivare al 31 dicembre 2024. Seduta intera: dalle 9:30 alle 16:00."),
    ("* **Oltre i contanti** (come le prove 59-63, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti "
     "meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con i costi e con i "
     "contanti al tasso. **L'asticella** usa le serie salvate prima del lancio (senza le `P065_` di un lancio di prima) più le 2 della "
     "prova; **tenere lo SPY** sono le chiusure rettificate di Alpaca sui giorni della serie. **I trimestri**: quelli delle finestre di "
     "`METODO.md` dal 2016 (`p054.trimestri`). La soglia dello Sharpe corretto è 0,80."),
    ("* **Le letture accanto**: il guadagno della posizione prima dei costi è quello del fondo contrario meno lo SPY dalla chiusura "
     "dell'ingresso all'apertura dell'uscita vera, sulle sole operazioni entrate e uscite; nei giorni non grandi la stessa posizione "
     "(contraria al movimento) per ogni fondo e giorno con il movimento, la storia di 200 giorni e i prezzi, anche dove il tetto non "
     "c'entra. «Prima e dopo il 2020»: le decisioni fino al 2019 e dal 2020."),
]


# --- le ore di casa, le barre e il movimento (senza rete) ---------------------------------------------------------------------------------
def casa_di(fondo: str) -> tuple[ZoneInfo, time] | None:
    """La borsa di casa del fondo (zona e ora di chiusura), o None per l'Asia e il Pacifico (chiude prima dell'apertura americana)."""
    return CASA.get(fondo)


def chiusura_di_casa(giorno: date, casa: tuple[ZoneInfo, time] | None) -> datetime | None:
    """L'ora di chiusura della borsa di casa quel giorno, convertita all'ora di New York (ciascun paese con la sua ora legale)."""
    if casa is None:
        return None
    zona, ora = casa
    return datetime.combine(giorno, ora, tzinfo=zona).astimezone(NY)


def barra_d_inizio(ora_ny: datetime) -> time | None:
    """L'inizio della barra di 30 minuti che finisce all'ora data (se cade allo scoccare della mezz'ora) o che la contiene."""
    minuti = ora_ny.hour * 60 + ora_ny.minute + (ora_ny.second + ora_ny.microsecond / 1e6) / 60
    inizio = 30 * (math.ceil(minuti / 30 - 1e-12) - 1)
    return time(inizio // 60, inizio % 60) if inizio >= 0 else None


def mezzore_per_giorno(df: pd.DataFrame | None) -> dict[date, dict[time, tuple[float, float]]]:
    """Le barre di 30 minuti per giorno di New York e ora d'inizio: (apertura, chiusura)."""
    if df is None or df.empty:
        return {}
    idx = df.index.tz_convert(NY_NOME)
    out: dict[date, dict[time, tuple[float, float]]] = {}
    for g, t, o, c in zip(idx.date, idx.time, df["open"].to_numpy(float), df["close"].to_numpy(float)):
        out.setdefault(g, {})[t] = (float(o), float(c))
    return out


def movimento(barre_del_giorno: Mapping[time, tuple[float, float]] | None, giorno: date, casa) -> float | None:
    """Il movimento dello SPY dopo la chiusura di casa: Europa dalla chiusura della barra che finisce all'ora di casa (o la contiene),
    Asia dall'apertura della barra delle 9:30, fino alla chiusura della barra delle 15:00-15:30. None se manca una barra."""
    if not barre_del_giorno:
        return None
    ora = chiusura_di_casa(giorno, casa)
    if ora is None:
        b = barre_del_giorno.get(PRIMA_BARRA)
        p0 = b[0] if b else None
    else:
        inizio = barra_d_inizio(ora)
        if ora.date() != giorno or inizio is None or not PRIMA_BARRA <= inizio < ULTIMA_BARRA:
            return None
        b = barre_del_giorno.get(inizio)
        p0 = b[1] if b else None
    fine = barre_del_giorno.get(ULTIMA_BARRA)
    if p0 is None or fine is None or not (p0 > 0 and fine[1] > 0):
        return None
    return fine[1] / p0 - 1


def movimenti(intere: Iterable[date], spy30: Mapping[date, Mapping[time, tuple[float, float]]],
              case: Iterable = (CONTINENTE, REGNO_UNITO, None)) -> dict:
    """Per ogni borsa di casa: giorno a seduta intera → movimento dello SPY (i giorni senza le barre che servono non ci sono)."""
    giorni = sorted(intere)
    return {casa: {g: x for g in giorni if (x := movimento(spy30.get(g), g, casa)) is not None} for casa in case}


def giorno_grande(storia: Sequence[float] | np.ndarray, oggi: float) -> tuple[bool, float] | None:
    """Con i valori assoluti dei movimenti della storia (i NaN non contano): None con meno di 200 valori; altrimenti (il movimento di
    oggi è sopra l'80° percentile, la quota dei valori della storia strettamente sotto)."""
    v = np.asarray(storia, dtype=float)
    v = v[np.isfinite(v)]
    if len(v) < MINIMO_STORIA:
        return None
    a = abs(oggi)
    soglia = float(np.quantile(v, PERCENTILE, method=METODO_PERCENTILE))
    return a > soglia, float(np.mean(v < a))


def classifica(cal: Sequence[date], intere: set[date], m: Mapping[date, float], dal: date = DECISIONI_DAL,
               al: date = FINO) -> dict[date, tuple[float, bool, float] | str]:
    """Per ogni giorno di decisione del calendario: (movimento, grande, rango) oppure il motivo per cui non si decide (uno di `MOTIVI`).
    La storia: i 252 giorni di borsa del calendario prima del giorno (solo giorni passati)."""
    assoluti = np.array([abs(m[g]) if g in m else np.nan for g in cal], dtype=float)
    out: dict = {}
    for k, g in enumerate(cal):
        if not dal <= g <= al:
            continue
        if g not in intere:
            out[g] = MOTIVI[0]
        elif g not in m:
            out[g] = MOTIVI[1]
        else:
            r = giorno_grande(assoluti[max(k - STORIA, 0):k], m[g])
            out[g] = MOTIVI[2] if r is None else (m[g], *r)
    return out


@dataclass(frozen=True)
class Candidato:
    giorno: date
    fondo: str
    movimento: float
    rango: float                # la quota dei 252 giorni prima con il movimento assoluto più piccolo

    @property
    def segno(self) -> int:
        """+1: il fondo si compra (lo SPY è sceso); −1: il fondo si vende allo scoperto (lo SPY è salito)."""
        return -1 if self.movimento > 0 else 1


def candidati(stati: Mapping, fondi: Iterable[str]) -> tuple[list[Candidato], list[Candidato]]:
    """I giorni grandi (candidati) e quelli non grandi (per la lettura), per ogni fondo, dalla classificazione della sua borsa di casa."""
    grandi, normali = [], []
    for f in fondi:
        for g, st in stati[casa_di(f)].items():
            if isinstance(st, str):
                continue
            x, grande, rango = st
            (grandi if grande else normali).append(Candidato(g, f, x, rango))
    chiave = lambda c: (c.giorno, -c.rango, c.fondo)  # noqa: E731
    return sorted(grandi, key=chiave), sorted(normali, key=chiave)


def scegli(oggi: Iterable[Candidato], in_mano: set[str], massimo: int = MASSIMO) -> tuple[list[Candidato], list[Candidato], list[Candidato]]:
    """Il tetto: i posti sono `massimo` meno i fondi ancora in mano; prima il movimento più raro (il rango più alto), a parità l'ordine
    alfabetico. Restituisce (scelti, saltati per il tetto, ancora in mano)."""
    posti = max(massimo - len(in_mano), 0)
    scelti, saltati, gia = [], [], []
    for c in sorted(oggi, key=lambda c: (-c.rango, c.fondo)):
        if c.fondo in in_mano:
            gia.append(c)
        elif len(scelti) < posti:
            scelti.append(c)
        else:
            saltati.append(c)
    return scelti, saltati, gia


def buco_piu_lungo(con_barre: Iterable[date], cal: Sequence[date]) -> int:
    """Il numero più alto di giorni di borsa di fila del calendario senza una barra."""
    ci, fila, peggio = set(con_barre), 0, 0
    for g in cal:
        fila = 0 if g in ci else fila + 1
        peggio = max(peggio, fila)
    return peggio


# --- il conto (senza rete) ---------------------------------------------------------------------------------------------------------------
@dataclass
class Prezzi:
    """Per simbolo e giorno: apertura e chiusura rettificate (`all`) e come scambiate (`raw`)."""
    ap: dict[str, dict[date, float]]
    ch: dict[str, dict[date, float]]
    ap_raw: dict[str, dict[date, float]]
    ch_raw: dict[str, dict[date, float]]

    def __call__(self, quale: str, s: str, g: date) -> float | None:
        return getattr(self, quale).get(s, {}).get(g)


@dataclass
class Gamba:
    simbolo: str
    quante: float               # azioni sui prezzi rettificati, con il segno (sotto zero: allo scoperto)
    prezzo: float               # la chiusura rettificata dell'ingresso
    valore: float               # i dollari all'ingresso (positivi)
    ingresso: date
    uscita: date | None         # il giorno di borsa dell'uscita prevista (all'apertura); None: oltre la fine
    segnato: float              # l'ultimo prezzo rettificato visto (il valore alla chiusura)
    uscito: date | None = None
    prezzo_uscita: float | None = None
    rimandata: bool = False


@dataclass
class Operazione:
    candidato: Candidato
    valore: float
    fondo: Gamba
    spy: Gamba | None


@dataclass
class Registro:
    conta: Counter = field(default_factory=Counter)
    soldi: dict = field(default_factory=lambda: {"commissioni": 0.0, "scarto e slittamento": 0.0, "prestito": 0.0})
    giorni: list = field(default_factory=list)            # (giorno, candidati, posti, entrati)
    saltati: list = field(default_factory=list)


def costo(dollari: float, prezzo_raw: float, c: Costi, soldi: dict) -> float:
    """Scarto, slittamento e commissioni di un ordine di `dollari` (le azioni: dollari diviso il prezzo come scambiato)."""
    if dollari <= 0:
        return 0.0
    n = math.ceil(dollari / prezzo_raw - 1e-9) if AZIONI_PER_ECCESSO else int(dollari / prezzo_raw)
    comm, sc = c.commissione(n, prezzo_raw), dollari * (c.mezzo_scarto + c.slittamento)
    soldi["commissioni"] += comm
    soldi["scarto e slittamento"] += sc
    return comm + sc


def conto(giorni: Sequence[date], prima: date, dopo: Mapping[date, date | None], cand: Iterable[Candidato], p: Prezzi,
          costi_in: Mapping[str, Costi], costi_out: Mapping[str, Costi], quota: float = QUOTA, massimo: int = MASSIMO,
          per_ogni_fondo: bool = SPY_PER_OGNI_FONDO) -> dict:
    """Il conto in dollari dalla chiusura di `prima` (in contanti) a quella dell'ultimo giorno: all'apertura di ogni giorno escono le
    parti previste (al prezzo d'apertura rettificato, con i costi `costi_out` e il prestito del lato venduto); alla chiusura dei giorni con
    candidati si scelgono i fondi (`scegli`) e si entra al prezzo di chiusura rettificato, ogni fondo per `quota` del valore del conto e lo
    SPY per gli stessi dollari dall'altra parte (costi `costi_in`). Restituisce i rendimenti con i contanti a zero, la parte in contanti di
    ogni chiusura (`cassa`, compreso il giorno `prima`), le operazioni, i valori e il registro."""
    per_giorno: dict[date, list[Candidato]] = {}
    for c in cand:
        per_giorno.setdefault(c.giorno, []).append(c)
    reg = Registro()
    for k in CONTATORI:
        reg.conta[k] = 0
    contanti, gambe, ops = CAPITALE, [], []
    valori, cassa = {}, {prima: 1.0}
    for d in giorni:
        for gm in gambe:                                            # all'apertura: le uscite
            if gm.uscita is None or gm.uscita > d:
                continue
            px, raw = p("ap", gm.simbolo, d), p("ap_raw", gm.simbolo, d)
            if px is None or raw is None:
                if not gm.rimandata:
                    reg.conta["uscite rimandate"] += 1
                    gm.rimandata = True
                continue
            v = gm.quante * px
            c = costi_out[gm.simbolo]
            contanti += v - costo(abs(v), raw, c, reg.soldi)
            if gm.quante < 0:
                pr = gm.valore * c.prestito_annuo / GIORNI_PRESTITO * (d - gm.ingresso).days
                reg.soldi["prestito"] += pr
                contanti -= pr
            gm.uscito, gm.prezzo_uscita = d, px
        gambe = [gm for gm in gambe if gm.uscito is None]
        for gm in gambe:                                            # alla chiusura: il valore prima degli ingressi
            px = p("ch", gm.simbolo, d)
            if px is not None:
                gm.segnato = px
        oggi = per_giorno.get(d, [])
        if oggi:
            v_prima = contanti + sum(gm.quante * gm.segnato for gm in gambe)
            in_mano = {gm.simbolo for gm in gambe if gm.simbolo != INDICE}
            scelti, saltati, gia = scegli(oggi, in_mano, massimo)
            reg.conta["saltati per il tetto"] += len(saltati)
            reg.conta["ancora in mano"] += len(gia)
            reg.saltati += saltati
            n = quota * v_prima
            s_ch, s_raw = p("ch", INDICE, d), p("ch_raw", INDICE, d)
            entrati = []
            for c in scelti:
                f_ch, f_raw = p("ch", c.fondo, d), p("ch_raw", c.fondo, d)
                if None in (f_ch, f_raw, s_ch, s_raw):
                    reg.conta["senza la barra all'ingresso"] += 1
                    continue
                gf = Gamba(c.fondo, c.segno * n / f_ch, f_ch, n, d, dopo.get(d), f_ch)
                contanti -= gf.quante * f_ch + costo(n, f_raw, costi_in[c.fondo], reg.soldi)
                gambe.append(gf)
                entrati.append((c, gf))
            for gruppo in ([[x] for x in entrati] if per_ogni_fondo else [entrati] if entrati else []):
                q = sum(-c.segno * n / s_ch for c, _ in gruppo)
                gs = None
                if abs(q) * s_ch > 1e-9:
                    gs = Gamba(INDICE, q, s_ch, abs(q) * s_ch, d, dopo.get(d), s_ch)
                    contanti -= q * s_ch + costo(abs(q) * s_ch, s_raw, costi_in[INDICE], reg.soldi)
                    gambe.append(gs)
                ops += [Operazione(c, n, gf, gs) for c, gf in gruppo]
            reg.giorni.append((d, len(oggi), max(massimo - len(in_mano), 0), len(entrati)))
        v = contanti + sum(gm.quante * gm.segnato for gm in gambe)
        valori[d] = v
        cassa[d] = contanti / v
    reg.conta["aperte alla fine"] = sum(1 for gm in gambe if gm.simbolo != INDICE)
    val = pd.Series(valori, dtype=float)
    return {"rendimenti": val / val.shift(1).fillna(CAPITALE) - 1, "valori": val, "cassa": cassa, "operazioni": ops, "registro": reg}


# --- le letture accanto (senza costi) ----------------------------------------------------------------------------------------------------
def notte(p: Prezzi, fondo: str, d: date, e: date | None, segno: int) -> float | None:
    """Il guadagno della posizione (il fondo nel verso `segno` meno lo SPY nello stesso verso) dalla chiusura di `d` all'apertura di `e`,
    prima dei costi; None se manca un prezzo."""
    if e is None:
        return None
    x = (p("ch", fondo, d), p("ap", fondo, e), p("ch", INDICE, d), p("ap", INDICE, e))
    if any(v is None for v in x):
        return None
    return segno * ((x[1] / x[0] - 1) - (x[3] / x[2] - 1))


def letture(ops: Iterable[Operazione], normali: Iterable[Candidato], p: Prezzi, dopo: Mapping[date, date | None]) -> dict:
    """Le operazioni fatte (dall'ingresso all'uscita vera del fondo) e i giorni non grandi (dalla chiusura all'apertura dopo): ogni valore
    con il giorno della decisione e il fondo; i fuori si contano."""
    out = {"operazioni": [], "normali": []}
    fuori: Counter = Counter()
    for op in ops:
        x = notte(p, op.candidato.fondo, op.fondo.ingresso, op.fondo.uscito, op.candidato.segno)
        if x is None:
            fuori["operazioni: senza uscita o senza prezzi"] += 1
        else:
            out["operazioni"].append((op.candidato.giorno, op.candidato.fondo, x))
    for c in normali:
        x = notte(p, c.fondo, c.giorno, dopo.get(c.giorno), c.segno) if c.movimento != 0 else None
        if x is None:
            fuori["non grandi: senza prezzi, oltre la fine o movimento zero"] += 1
        else:
            out["normali"].append((c.giorno, c.fondo, x))
    out["fuori"] = fuori
    return out


# --- lo scarto ---------------------------------------------------------------------------------------------------------------------------
def giorni_del_campione(intere: Iterable[date], n: int = GIORNI_SCARTO, seme: int = SEME_SCARTO) -> list[date]:
    """I giorni della misura dello scarto: `n` giorni a seduta intera del periodo delle decisioni, estratti a caso con il seme."""
    dentro = sorted(g for g in intere if DECISIONI_DAL <= g <= FINO)
    return sorted(random.Random(seme).sample(dentro, min(n, len(dentro))))


def mezzi_scarti(misure: Mapping[tuple[str, str], Sequence], simboli: Iterable[str]) -> tuple[dict[str, dict[str, float]], dict]:
    """Per simbolo e minuto («chiusura» 15:59, «apertura» 9:31): metà della mediana degli scarti misurati, oppure 5 punti base con meno di
    20 fotografie. Il secondo valore: (quante fotografie, mediana) per la lettura."""
    out, info = {}, {}
    for s in simboli:
        out[s] = {}
        for m in ORE_SCARTO:
            v = np.array([x for x in misure.get((s, m), []) if x is not None and np.isfinite(x)], dtype=float)
            med = float(np.median(v)) if len(v) else float("nan")
            out[s][m] = med / 2 if len(v) >= MINIMO_FOTOGRAFIE else MEZZO_SCARTO_NON_MISURATO
            info[(s, m)] = (len(v), med)
    return out, info


def costi_di(mezzi: Mapping[str, Mapping[str, float]]) -> tuple[dict[str, Costi], dict[str, Costi]]:
    """I costi delle regole all'ingresso (metà dello scarto delle 15:59) e all'uscita (metà di quello delle 9:31): slittamento di 2 punti
    base, Interactive Brokers «fisso», prestito dello 0,5% l'anno del lato venduto."""
    def c(ms: float) -> Costi:
        return Costi(mezzo_scarto=ms, slittamento=SLITTAMENTO, prestito_annuo=PRESTITO, **IB_FISSO)
    return {s: c(m["chiusura"]) for s, m in mezzi.items()}, {s: c(m["apertura"]) for s, m in mezzi.items()}


def misura_un_minuto(simbolo: str, giorno: date, ora: time) -> float | None:
    """Lo scarto relativo all'ultima quotazione valida degli ultimi 15 secondi del minuto, se non c'è di tutto il minuto (prove 36 e 42)."""
    t = datetime.combine(giorno, ora, tzinfo=NY)
    minuto = pd.Timestamp(t).tz_convert("UTC")
    for da in (45, 0):
        aspetta_fuori_dagli_ordini()
        q = alpaca.quotazioni(simbolo, t + timedelta(seconds=da), t + timedelta(seconds=60), massimo=5000)
        fot = fotografie_al_minuto(q)
        if len(fot):
            fot = fot[fot.index == minuto]
        if len(fot):
            return float(scarto_relativo(fot).iloc[-1])
    return None


# --- le fonti dei dati e le fermate -----------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    calendario: Callable[[], pd.DataFrame]                                # data → apertura, chiusura (ora di New York)
    giorno: Callable[[list[str]], tuple[dict, dict]]                      # barre al giorno rettificate («all») e come scambiate («raw»)
    mezzore: Callable[[list[str]], dict]                                  # barre di 30 minuti rettificate
    scarti: Callable[[list[str], list[date]], dict]                       # (simbolo, «chiusura» o «apertura») → scarti misurati


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 65 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def controlla_tempo() -> None:
    """Lo scarico si ferma prima del tempo massimo del lavoro di GitHub: i file già scaricati restano, il lavoro dopo riprende."""
    if _INIZIO and datetime.now(UTC) - _INIZIO[0] > TEMPO_MASSIMO:
        raise SystemExit(f"prova 65 fermata: lo scarico dura da più di {TEMPO_MASSIMO.seconds // 60} minuti. I dati già scaricati restano: "
                         "rilanciare il lavoro, riprende da dove si è fermato.")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2015-2024, ci si ferma. Nella prova locale
    (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 10, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2015-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def calendario_vero() -> pd.DataFrame:
    try:
        return alpaca.calendario(CALENDARIO_DAL, FINO)
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata("il calendario dei giorni di borsa di Alpaca", e) from e


def giorno_vero(simboli: list[str]) -> tuple[dict, dict]:
    """Le barre al giorno dal 2 gennaio 2015 al 31 dicembre 2024, rettificate («all») e come scambiate («raw»), in archivio fuori dal
    repository; si scaricano solo quelle che mancano."""
    out = {}
    for chiave in ("all", "raw"):
        tipo = TIPI[chiave]
        mancano = [s for s in simboli if archivio.carica(s, tipo) is None]
        if mancano:
            controlla_tempo()
            aspetta_fuori_dagli_ordini()
            try:
                b = alpaca.barre_di_piu(mancano, "1Day", INIZIO_UTC, FINE_UTC, rettifica=chiave)
            except Exception as e:                      # qualsiasi errore della rete: ci si ferma (i file già scaricati restano)
                raise fermata(f"Alpaca (le barre al giorno «{chiave}»)", e) from e
            for s in mancano:
                archivio.salva(b.get(s, alpaca.barre_da_righe([])), s, tipo)
        out[chiave] = {s: archivio.carica(s, tipo) for s in simboli}
    return out["all"], out["raw"]


def mezzore_vere(simboli: list[str]) -> dict[str, pd.DataFrame]:
    """Le barre di 30 minuti rettificate, un file per simbolo e anno (2015-2024) fuori dal repository: si scaricano solo quelli che
    mancano, e il lavoro dopo riprende da lì."""
    out = {}
    for s in simboli:
        pezzi = []
        for anno in ANNI:
            tipo = TIPO_MEZZORE.format(anno=anno)
            df = archivio.carica(s, tipo)
            if df is None:
                controlla_tempo()
                aspetta_fuori_dagli_ordini()
                try:
                    df = alpaca.barre(s, "30Min", datetime(anno, 1, 1, 5, tzinfo=UTC), datetime(anno + 1, 1, 1, 5, tzinfo=UTC),
                                      rettifica="all")
                except Exception as e:                  # qualsiasi errore della rete: ci si ferma (i file già scaricati restano)
                    raise fermata(f"Alpaca (le barre di 30 minuti di {s}, {anno})", e) from e
                archivio.salva(df, s, tipo)
                df = archivio.carica(s, tipo)
            if len(df):
                pezzi.append(df)
        x = pd.concat(pezzi).sort_index() if pezzi else alpaca.barre_da_righe([])
        out[s] = x[~x.index.duplicated(keep="last")]
    return out


def file_scarti() -> Path:
    p = archivio.cartella_dati() / "p065"
    p.mkdir(parents=True, exist_ok=True)
    return p / "scarti.csv"


def scarti_veri(simboli: list[str], giorni: list[date]) -> dict[tuple[str, str], list[float]]:
    """Le misure dello scarto, con l'archivio fuori dal repository (una riga per simbolo, giorno e minuto, anche senza misura): si misura
    solo quello che manca. Un errore passeggero di Alpaca ferma la prova (le misure fatte restano)."""
    f = file_scarti()
    colonne = ["simbolo", "giorno", "momento", "scarto"]
    fatte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    visti = set(zip(fatte["simbolo"], fatte["giorno"].astype(str), fatte["momento"]))
    nuove: list[dict] = []

    def salva():
        if nuove:
            x = pd.DataFrame(nuove, columns=colonne)
            (pd.concat([fatte, x]) if len(fatte) else x).to_csv(f, index=False)
    try:
        for s in simboli:
            for g in giorni:
                for m, ora in ORE_SCARTO.items():
                    if (s, g.isoformat(), m) in visti:
                        continue
                    controlla_tempo()
                    try:
                        x = misura_un_minuto(s, g, ora)
                    except alpaca.ErroreAlpaca as e:
                        if passeggero(e):
                            raise
                        x = None
                    nuove.append({"simbolo": s, "giorno": g.isoformat(), "momento": m, "scarto": x})
            salva()
    except alpaca.ErroreAlpaca as e:
        salva()
        raise fermata("Alpaca (le quotazioni per lo scarto)", e) from e
    except BaseException:
        salva()
        raise
    tutte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    voluti = {g.isoformat() for g in giorni}
    out: dict[tuple[str, str], list[float]] = {}
    for s, g, m, x in zip(tutte["simbolo"], tutte["giorno"].astype(str), tutte["momento"], tutte["scarto"]):
        if s in simboli and g in voluti and pd.notna(x):
            out.setdefault((s, m), []).append(float(x))
    return out


def fonti_vere() -> Fonti:
    return Fonti(calendario_vero, giorno_vero, mezzore_vere, scarti_veri)


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}


def fonti_finte(seme: int = 65, effetto: float = 0.3) -> Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero: tutti i valori sono inventati): giorni feriali senza tre feste dal
    2 gennaio 2015, chiusure anticipate alle 13:00 il venerdì dopo il Ringraziamento e il 24 dicembre; lo SPY a barre di 30 minuti (più
    una barra fuori seduta alle 9:00); i fondi che il giorno dopo correggono `effetto` volte il movimento dello SPY dopo la loro chiusura di
    casa. EWN resta 25 giorni senza barre (si toglie), EWS perde qualche barra, EWJ ha i prezzi come scambiati 4 volte quelli rettificati
    fino al novembre 2016; le misure dello scarto di EWI alle 15:59 sono troppo poche."""
    rng = np.random.default_rng(seme)
    cal = [d.date() for d in pd.bdate_range(DATI_DAL.isoformat(), FINO.isoformat()) if (d.month, d.day) not in FESTE_FINTE]
    anticipate = {d for d in cal if (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29) or (d.month, d.day) == (12, 24)}
    cal_df = pd.DataFrame({"apertura": [pd.Timestamp(datetime.combine(d, APERTURA_INTERA)) for d in cal],
                           "chiusura": [pd.Timestamp(datetime.combine(d, time(13, 0) if d in anticipate else CHIUSURA_INTERA))
                                        for d in cal]}, index=pd.Index(cal))
    for k in ("apertura", "chiusura"):
        cal_df[k] = cal_df[k].dt.tz_localize(NY_NOME)
    intere = [d for d in cal if d not in anticipate]
    senza_fine, senza_europa = set(rng.choice(len(intere), 3, replace=False)), set(rng.choice(len(intere), 2, replace=False))
    senza_fine = {intere[i] for i in senza_fine}
    senza_europa = {intere[i] for i in senza_europa}
    righe, spy30, spy_ap, spy_ch = [], {}, [], []
    p = 200.0
    for d in cal:
        a = p * math.exp(rng.normal(0, 0.004))
        n = 7 if d in anticipate else 13
        ch = a * np.exp(np.cumsum(rng.normal(0.00003, 0.002, n)))
        ap = np.r_[a, ch[:-1]]
        barre = {time(9, 0): (p, p * (1 + rng.normal(0, 0.01)))}
        for j in range(n):
            m = 9 * 60 + 30 + 30 * j
            barre[time(m // 60, m % 60)] = (float(ap[j]), float(ch[j]))
        if d in senza_fine:
            barre.pop(ULTIMA_BARRA, None)
        if d in senza_europa:
            barre.pop(time(11, 0), None)
        spy30[d] = barre
        righe += [(d, t, o, c) for t, (o, c) in barre.items()]
        spy_ap.append(a)
        spy_ch.append(float(ch[-1]))
        p = float(ch[-1])

    def indice_di(gg, tt) -> pd.DatetimeIndex:
        return pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, t)) for g, t in zip(gg, tt)]).tz_localize(NY_NOME).tz_convert("UTC")

    def barre_da(ap, ch, idx) -> pd.DataFrame:
        ap, ch = np.asarray(ap, float), np.asarray(ch, float)
        return pd.DataFrame({"open": ap, "high": np.maximum(ap, ch) * 1.001, "low": np.minimum(ap, ch) * 0.999, "close": ch,
                             "volume": 1e6, "n": 100, "vwap": (ap + ch) / 2}, index=idx.rename("t"))
    mezz = {INDICE: barre_da([r[2] for r in righe], [r[3] for r in righe], indice_di([r[0] for r in righe], [r[1] for r in righe]))}
    giorni_idx = indice_di(cal, [time(0, 0)] * len(cal))
    tutte, raw = {INDICE: barre_da(spy_ap, spy_ch, giorni_idx)}, {}
    raw[INDICE] = tutte[INDICE].copy()
    mov = {casa: {d: movimento(spy30[d], d, casa) for d in intere} for casa in (CONTINENTE, REGNO_UNITO, None)}
    spy_notte = np.r_[0.0, np.log(np.array(spy_ap[1:]) / np.array(spy_ch[:-1]))]
    spy_giorno = np.log(np.array(spy_ch) / np.array(spy_ap))
    tolti_ewn = set(range(1100, 1125))
    for f in FONDI:
        ap, ch, prezzo, prima = [], [], 30.0 + rng.uniform(0, 20), 0.0
        for k, d in enumerate(cal):
            a = prezzo * math.exp(spy_notte[k] - effetto * prima + rng.normal(0, 0.003))
            c = a * math.exp(spy_giorno[k] + rng.normal(0, 0.004))
            ap.append(a)
            ch.append(c)
            prezzo, prima = c, (mov[casa_di(f)].get(d) or 0.0)
        tieni = np.ones(len(cal), dtype=bool)
        if f == "EWN":
            tieni[list(tolti_ewn)] = False
        if f == "EWS":
            tieni[rng.choice(len(cal), 20, replace=False)] = False
        b = barre_da(ap, ch, giorni_idx)[tieni]
        tutte[f] = b
        fattore = np.where(np.array(cal) < date(2016, 11, 7), 4.0, 1.0)[tieni] if f == "EWJ" else 1.0
        raw[f] = b.assign(open=b["open"] * fattore, close=b["close"] * fattore)
        un_giorno = indice_di([d for d, t in zip(cal, tieni) if t], [PRIMA_BARRA] * int(tieni.sum()))
        mezz[f] = barre_da(b["open"].to_numpy(), b["open"].to_numpy(), un_giorno)

    def scarti(simboli: list[str], giorni: list[date]) -> dict:
        r2 = np.random.default_rng(seme + 1)
        out = {}
        for i, s in enumerate(simboli):
            base = 0.4 if s == INDICE else 2.0 + 0.5 * i
            for m in ORE_SCARTO:
                n = 10 if (s, m) == ("EWI", "chiusura") else len(giorni)
                out[(s, m)] = list(np.exp(r2.normal(np.log(base * (1.6 if m == "apertura" else 1.0) * PB), 0.3, n)))
        return out
    return Fonti(lambda: cal_df, lambda simboli: ({s: tutte.get(s) for s in simboli}, {s: raw.get(s) for s in simboli}),
                 lambda simboli: {s: mezz.get(s) for s in simboli}, scarti)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def giorni_di_borsa(cal_df: pd.DataFrame) -> tuple[list[date], set[date]]:
    """I giorni del calendario fino al 31 dicembre 2024 e quelli a seduta intera (dalle 9:30 alle 16:00 di New York)."""
    giorni, intere = [], set()
    for d, a, c in zip(cal_df.index, cal_df["apertura"], cal_df["chiusura"]):
        if not CALENDARIO_DAL <= d <= FINO:
            continue
        giorni.append(d)
        if (pd.Timestamp(a).tz_convert(NY_NOME).time() == APERTURA_INTERA
                and pd.Timestamp(c).tz_convert(NY_NOME).time() == CHIUSURA_INTERA):
            intere.add(d)
    return sorted(giorni), intere


def controlla_calendario(cal: Sequence[date]) -> None:
    if not cal or cal[0] > CALENDARIO_ENTRO or cal[-1] < FINO:
        raise SystemExit(f"prova 65 fermata: il calendario dei giorni di borsa va dal {cal[0] if cal else '—'} al "
                         f"{cal[-1] if cal else '—'}; deve cominciare entro il {CALENDARIO_ENTRO} e arrivare al {FINO}.")


def per_giorno_ny(df: pd.DataFrame | None) -> tuple[dict[date, float], dict[date, float]]:
    """Aperture e chiusure per giorno di New York, fino al 31 dicembre 2024 (i prezzi non positivi o mancanti non ci sono)."""
    if df is None or df.empty:
        return {}, {}
    ap, ch = {}, {}
    for g, o, c in zip(controlli.date_ny(df.index), df["open"].to_numpy(float), df["close"].to_numpy(float)):
        if g > FINO:
            continue
        if np.isfinite(o) and o > 0:
            ap[g] = float(o)
        if np.isfinite(c) and c > 0:
            ch[g] = float(c)
    return ap, ch


def prezzi_da(tutte: Mapping[str, pd.DataFrame | None], raw: Mapping[str, pd.DataFrame | None]) -> Prezzi:
    p = Prezzi({}, {}, {}, {})
    for s in set(tutte) | set(raw):
        p.ap[s], p.ch[s] = per_giorno_ny(tutte.get(s))
        p.ap_raw[s], p.ch_raw[s] = per_giorno_ny(raw.get(s))
    return p


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    cal, intere = giorni_di_borsa(f.calendario())        # il calendario prima dei prezzi
    controlla_calendario(cal)
    tutte, raw = f.giorno(list(SIMBOLI))
    mezz = f.mezzore(list(SIMBOLI))
    p = prezzi_da(tutte, raw)
    primo = min((g for g in p.ch.get(INDICE, {}) if CALENDARIO_DAL <= g), default=None)
    if primo is None or primo > BARRE_ENTRO:
        raise SystemExit(f"prova 65 fermata: le barre al giorno dello SPY cominciano il {primo or '—'}; devono cominciare entro il "
                         f"{BARRE_ENTRO}.")
    cal_dati = [g for g in cal if g >= primo]            # i buchi si contano dal primo giorno con le barre dello SPY
    buchi = {s: buco_piu_lungo(p.ch.get(s, {}), cal_dati) for s in SIMBOLI}
    spy30 = mezzore_per_giorno(mezz.get(INDICE))
    buco30 = buco_piu_lungo([g for g in spy30 if any(PRIMA_BARRA <= t <= ULTIMA_BARRA for t in spy30[g])], cal_dati)
    if buchi[INDICE] > BUCO_MASSIMO or buco30 > BUCO_MASSIMO:
        raise SystemExit(f"prova 65 fermata: mancano le barre dello SPY (al giorno: {buchi[INDICE]} giorni di borsa di fila senza; di 30 "
                         f"minuti: {buco30}): il movimento e la copertura non si possono calcolare.")
    tolti = {s: b for s, b in buchi.items() if s != INDICE and b > BUCO_MASSIMO}
    fondi = [s for s in FONDI if s not in tolti]
    mov = movimenti(intere, spy30)
    stati = {casa: classifica(cal, intere, m) for casa, m in mov.items()}
    pronti = [g for st in stati.values() for g, x in st.items() if not isinstance(x, str)]
    if not pronti:
        raise SystemExit("prova 65 fermata: nessun giorno di decisione con almeno 200 giorni di movimenti nella storia.")
    grandi, normali = candidati(stati, fondi)
    campione = giorni_del_campione(intere)
    mezzi, info_scarti = mezzi_scarti(f.scarti([*fondi, INDICE], campione), [*fondi, INDICE])
    c_in, c_out = costi_di(mezzi)
    giorni = [g for g in cal if min(pronti) <= g <= FINO]      # dal primo giorno con 200 giorni di movimenti (ambiguità chiuse)
    prima = cal[cal.index(giorni[0]) - 1]
    dopo = {g: (cal[k + 1] if k + 1 < len(cal) else None) for k, g in enumerate(cal)}
    varianti = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
    out = {nome: conto(giorni, prima, dopo, grandi, p, {s: fn(x) for s, x in c_in.items()}, {s: fn(x) for s, x in c_out.items()})
           for nome, fn in varianti}
    zero = {k: v["rendimenti"] for k, v in out.items()}                                   # i contanti a zero (da leggere)
    g = {k: con_i_contanti(zero[k], out[k]["cassa"], tassi) for k in zero}                # i contanti al tasso: l'esame
    spy = sui_giorni(pd.Series(p.ch[INDICE]).sort_index(), [prima, *giorni])[0]
    mezz30 = {s: len({d for d in mezzore_per_giorno(mezz.get(s)) if CALENDARIO_DAL <= d <= FINO}) for s in FONDI}
    return {"cal": cal, "intere": intere, "giorni": giorni, "buchi": buchi, "tolti": tolti, "fondi": fondi, "mov": mov, "stati": stati,
            "grandi": grandi, "normali": normali, "campione": campione, "mezzi": mezzi, "info_scarti": info_scarti, "out": out,
            "zero": zero, "g": g, "spy": spy, "mezzore_fondi": mezz30, "primo": primo,
            "letture": letture(out["costi"]["operazioni"], normali, p, dopo)}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> tuple[dict, dict]:
    """L'esame da sola e quello della miscela, tutto oltre i contanti (le funzioni della prova 59)."""
    tutte_o = oltre(tutte, tassi)
    e = esame_da_sola(c["g"], c["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
    mi = esame_miscela(c["g"]["costi"], c["g"]["costi doppi"], tutte["P025_miscela"], c["spy"], tassi)
    return e, mi


# --- i risultati -------------------------------------------------------------------------------------------------------------------------
def media_pb(v: Iterable[float]) -> str:
    v = np.asarray(list(v), dtype=float)
    if not len(v):
        return "nessuna"
    t = t_di(v)
    if not np.isfinite(t):
        return f"{v.mean() / PB:+.1f} punti base su {len(v)}"
    return f"{v.mean() / PB:+.1f} punti base (t {t:.2f}), mediana {np.median(v) / PB:+.1f}, positive {(v > 0).mean():.0%} su {len(v)}"


def t_per_giorno(x: Iterable[tuple[date, str, float]]) -> str:
    """Il t sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti: ambiguità chiuse, 5 dicembre)."""
    x = list(x)
    if not x:
        return ""
    m = pd.Series([v for _, _, v in x], index=[d for d, _, _ in x]).groupby(level=0).mean().to_numpy()
    t = t_di(m)
    return f" (t sulla media di ogni giorno {t:.2f} su {len(m)} giorni)" if np.isfinite(t) else f" (su {len(m)} giorni)"


def divisioni(x: Sequence[tuple[date, str, float]], per_fondo: bool = True) -> str:
    """Europa contro Asia, per fondo, per anno della decisione, fino al 2019 e dal 2020."""
    if not x:
        return ""
    eu = [v for _, f, v in x if f in EUROPA]
    asia = [v for _, f, v in x if f in ASIA]
    testo = (f" Europa: {media_pb(eu)}{t_per_giorno(r for r in x if r[1] in EUROPA)}; Asia e Pacifico: {media_pb(asia)}"
             f"{t_per_giorno(r for r in x if r[1] in ASIA)}.")
    if per_fondo:
        s = pd.Series([v for _, _, v in x], index=[f for _, f, _ in x])
        pf = s.groupby(level=0).agg(["mean", "size"])                    # anche un fondo con una sola operazione
        testo += " Per fondo: " + ", ".join(f"{f} {pf.loc[f, 'mean'] / PB:+.1f} ({int(pf.loc[f, 'size'])})" for f in FONDI
                                            if f in pf.index) + "."
    a = pd.Series([v for _, _, v in x], index=[d.year for d, _, _ in x]).groupby(level=0).agg(["mean", "size"])
    testo += " Per anno: " + " ".join(f"{y}: {r['mean'] / PB:+.1f} ({int(r['size'])})" for y, r in a.iterrows()) + "."
    return (testo + f" Fino al 2019: {media_pb(v for d, _, v in x if d.year < 2020)}{t_per_giorno(r for r in x if r[0].year < 2020)}; "
            f"dal 2020: {media_pb(v for d, _, v in x if d.year >= 2020)}{t_per_giorno(r for r in x if r[0].year >= 2020)}.")


def righe_dei_dati(c: dict) -> list[str]:
    cal, intere, giorni = c["cal"], c["intere"], c["giorni"]
    anticipate = [g for g in giorni if g not in intere]
    reg = c["out"]["costi"]["registro"]
    cont = pd.DataFrame(reg.giorni, columns=["giorno", "candidati", "posti", "entrati"])
    ops = c["out"]["costi"]["operazioni"]
    anni = Counter(op.candidato.giorno.year for op in ops)
    anni_eu = Counter(op.candidato.giorno.year for op in ops if op.candidato.fondo in EUROPA)
    stati = "; ".join(f"{NOMI_CASA[casa]}: giorni grandi {sum(1 for x in st.values() if not isinstance(x, str) and x[1])}, non grandi "
                      f"{sum(1 for x in st.values() if not isinstance(x, str) and not x[1])}, "
                      + ", ".join(f"{m} {sum(1 for x in st.values() if x == m)}" for m in MOTIVI)
                      for casa, st in c["stati"].items())
    return [
        (f"* **Il calendario di Alpaca**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]}, a seduta intera {len(intere)}; nel periodo "
         f"delle decisioni ({giorni[0]} → {giorni[-1]}) {len(giorni)} giorni, di cui {len(anticipate)} chiusure anticipate (nessuna "
         "decisione)."),
        (f"* **Da quando**: le barre al giorno dello SPY cominciano il {c['primo']}; le decisioni dal {giorni[0]}, il primo giorno con "
         f"almeno {MINIMO_STORIA} giorni di movimenti nella storia (ambiguità chiuse il 5 dicembre: i buchi dei fondi si contano dal "
         f"{c['primo']})."),
        ("* **I fondi** (il buco più lungo senza la barra al giorno, in giorni di borsa di fila): "
         + ", ".join(f"{s} {b}" for s, b in c["buchi"].items()) + ". "
         + (("**Tolti** (più di 20): " + ", ".join(f"{s} ({b} giorni)" for s, b in c["tolti"].items()) + ".") if c["tolti"]
            else "Nessuno tolto.")),
        ("* **Le barre di 30 minuti dei fondi** (scaricate, non usate dalla regola), giorni con almeno una barra: "
         + ", ".join(f"{s} {n}" for s, n in c["mezzore_fondi"].items()) + "."),
        f"* **I giorni di decisione per borsa di casa**: {stati}.",
        (f"* **Il tetto dei 10**: candidati {len(c['grandi'])} in {len(cont)} giorni, entrati {len(ops)}; giorni con più candidati che "
         f"posti {int((cont['candidati'] > cont['posti']).sum()) if len(cont) else 0}; " + ", ".join(f"{k} {reg.conta[k]}" for k in CONTATORI)
         + "."),
        ("* **Le operazioni per anno** (fra parentesi quelle dell'Europa): " + "; ".join(f"{y}: {n} ({anni_eu.get(y, 0)})"
                                                                                       for y, n in sorted(anni.items())) + "."),
    ]


def righe_letture(c: dict) -> list[str]:
    lt = c["letture"]
    info = c["info_scarti"]
    fallback = [f"{s} {m}" for (s, m), (n, _) in info.items() if n < MINIMO_FOTOGRAFIE]
    return [
        (f"* **Il guadagno della posizione dalla chiusura all'apertura dopo, prima dei costi** (il fondo contrario meno lo SPY, le operazioni "
         f"fatte): **{media_pb(v for _, _, v in lt['operazioni'])}**{t_per_giorno(lt['operazioni'])}.{divisioni(lt['operazioni'])}"),
        (f"* **Lo stesso nei giorni non grandi** (dovrebbe essere vicino a zero; la posizione contraria al movimento per ogni fondo e giorno "
         f"con la storia): **{media_pb(v for _, _, v in lt['normali'])}**{t_per_giorno(lt['normali'])}.{divisioni(lt['normali'])} Fuori "
         "dalle "
         "letture: " + (", ".join(f"{k} {v}" for k, v in sorted(lt["fuori"].items())) or "nessuno") + "."),
        (f"* **Lo scarto misurato** ({len(c['campione'])} giorni a caso del periodo, seme {SEME_SCARTO}; la mediana dello scarto intero in "
         "punti base, alle 15:59 / alle 9:31, e le fotografie): "
         + ", ".join(f"{s} {info[(s, 'chiusura')][1] / PB:.2f} / {info[(s, 'apertura')][1] / PB:.2f} ({info[(s, 'chiusura')][0]}/"
                     f"{info[(s, 'apertura')][0]})" for s in [*c["fondi"], INDICE])
         + ". Con 5 punti base di metà scarto (meno di 20 fotografie): " + (", ".join(fallback) or "nessuno") + "."),
    ]


def righe_costi(c: dict) -> list[str]:
    o = c["out"]
    soldi = o["costi"]["registro"].soldi
    sotto = float(o["senza costi"]["valori"].iloc[-1] - o["costi"]["valori"].iloc[-1])
    sotto2 = float(o["senza costi"]["valori"].iloc[-1] - o["costi doppi"]["valori"].iloc[-1])
    gc = c["g"]["costi"]
    cassa = pd.Series(o["costi"]["cassa"], dtype=float).reindex(gc.index)
    return [
        (f"* **I costi pagati** (capitale {CAPITALE:,.0f} dollari, contanti a zero): commissioni {soldi['commissioni']:,.0f} dollari, "
         f"scarto e slittamento {soldi['scarto e slittamento']:,.0f}, prestito {soldi['prestito']:,.0f}; il conto finisce "
         f"{sotto:,.0f} dollari sotto quello senza costi (con i costi doppi {sotto2:,.0f})."),
        (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa.mean():.0%} del conto alla chiusura (la vendita allo "
         f"scoperto paga il comprato); guadagno totale con i costi {tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a "
         "zero."),
    ]


def tabella(c: dict, e: dict) -> list[str]:
    g, go, ast, sp = c["g"], e["go"], e["ast"], c["spy"]
    gc = g["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    return ["| | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}) | {len(sp)} |",
            (f"| Guadagno totale senza costi / con i costi / costi doppi | {tot(g['senza costi']):+.1%} / {tot(gc):+.1%} / "
             f"{tot(g['costi doppi']):+.1%} | {tot(sp):+.1%} |"),
            (f"| **1.** Sharpe annuo oltre i contanti, con i costi | **{sr(go['costi']):.2f}** (senza costi {sr(go['senza costi']):.2f}) "
             f"| {sr(e['spy_o']):.2f} |"),
            (f"| **2.** Sharpe corretto (soglia {asticella.SOGLIA:.2f}) | {ast['sharpe_corretto']:.2f} (lo Sharpe annuo del migliore fra "
             f"prove senza vantaggio {ast['soglia_giornaliera'] * np.sqrt(252):.2f}; gruppi {ast['gruppi']}, di cui "
             f"{ast['gruppi_perdenti']} perdenti fuori dalla varianza; con tutti i gruppi nella varianza "
             f"{ast['sharpe_corretto_tutti']:.2f}; t dello Sharpe {ast['t_sharpe']:.2f}) | — |"),
            f"| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | {sr(go['costi doppi']):.2f} | — |",
            (f"| **4.** Trimestri in guadagno oltre i contanti (60%) | {sum(x > 0 for x in e['q'])} su {len(e['q'])} ({e['quota']:.0%}) "
             "| — |"),
            (f"| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i "
             f"contanti a zero | {sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f}; {sr(c['zero']['costi']):.2f} | "
             f"{sr(sp):.2f} |"),
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def riga_miscela(mi: dict) -> str:
    return (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), "
            f"tutto oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con "
            f"la miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
            f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte "
            f"{mi['t_parte']:.2f}, senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel "
            f"{mi['vinte']:.0%} dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: "
            f"{'entra (prima il revisore)' if mi['entra'] else 'non entra'}**")


def testo_risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    gc = c["g"]["costi"]
    return [
        "# Prova 65 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p065` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P065_fondi_esteri_reagiscono_troppo.md` (committate prima). Dal {gc.index.min()} al {gc.index.max()}. Il calendario e i prezzi "
         f"di Alpaca (barre al giorno e di 30 minuti, rettificate), le quotazioni di Alpaca per lo scarto, {c['fonte_tassi']} (i contanti "
         "del conto al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella "
         f"sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie "
         "salvate prima del lancio più le 2 della prova)."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## L'esame da sola", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "", riga_miscela(mi), "",
        "## Da leggere accanto (non cambiano l'esito)", "", *righe_letture(c), *righe_costi(c), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        f"* **Per entrare nella miscela: {'entra (prima il revisore)' if mi['entra'] else 'non entra'}.**", "",
        ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la "
         "famiglia «fondi esteri» non l'ha mai usato. Nel conto: 2 prove (la strategia e la miscela).")]


def main(finta: bool = False):
    if not finta:
        _INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    tassi, gc = c["tassi"], c["g"]["costi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P065_")}
    miscela = prima["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    nuove = {NOME: gc, NOME_MISCELA: 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]}
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    e, mi = esami(c, tutte, tassi)
    lt = c["letture"]
    corto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%} → {'entra' if mi['entra'] else 'non entra'}"),
        f"la posizione prima dei costi: {media_pb(v for _, _, v in lt['operazioni'])}",
        f"nei giorni non grandi: {media_pb(v for _, _, v in lt['normali'])}",
        "fondi tolti (più di 20 giorni di borsa di fila senza barre): " + (", ".join(f"{s} ({b})" for s, b in c["tolti"].items())
                                                                              or "nessuno")]
    if finta:
        reg = c["out"]["costi"]["registro"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print(f"candidati {len(c['grandi'])}, operazioni {len(c['out']['costi']['operazioni'])}; "
              + ", ".join(f"{k} {reg.conta[k]}" for k in CONTATORI))
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, e, mi, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
