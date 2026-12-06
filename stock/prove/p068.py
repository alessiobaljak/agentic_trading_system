"""Prova 68 — la media esponenziale a 9 contro il VWAP sulle candele da 3 minuti (la strategia del video del proprietario), sui fondi di
quattro indici (SPY, QQQ, IWM, DIA) e sulle 10 azioni più scambiate di allora (`P068_ema9_vwap_3_minuti.md`, regole scritte e committate
prima del calcolo).

    python -m stock.prove.p068            # DTB3 di FRED, calendario, barre e quotazioni di Alpaca: gira su GitHub (azioni-ricerca, prova=p068)
    python -m stock.prove.p068 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

La forma è quella delle prove 61-67: due gruppi × due varianti, ciascuna da sola e per la miscela (8 prove nel conto); i contanti al tasso
dei buoni del Tesoro (`p054.contanti`, nelle ore senza posizione), ogni Sharpe, il t, i trimestri e l'asticella oltre i contanti
(`p059.esame_da_sola` ed `esame_miscela`), le tre letture accanto (`simulatore/confronti.py`). Le barre al minuto sono quelle dell'archivio
delle prove 1, 2, 17 e 23 (`1Min_raw`) quando coprono il titolo; gli anni che mancano si scaricano (solo la seduta). Lo scarto di IWM e DIA
si misura come quello di SPY e QQQ (`stock/dati/scarica.py`, `misura_scarto`). Un **conto semplice in dollari** per gruppo, con le parti
rimesse uguali ogni giorno. Tutti i prezzi restano fuori dal repository (`<cartella dati>/<SIMBOLO>/p068_*`, `<cartella dati>/p068/`): il
lavoro si riprende da dove si è fermato (i titoli già calcolati restano in `<cartella dati>/p068/calcoli/`).
"""
from __future__ import annotations

import math
import pickle
import sys
import zlib
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli
from stock.dati.integrazioni import azioni_complete
from stock.dati.scarto import fotografie_al_minuto, scarto_relativo
from stock.prove.p001 import (
    CAPITALE,
    IB_FISSO,
    MEZZO_SCARTO,
    PB,
    QUI,
    carica_serie,
    salva_serie,
)
from stock.prove.p003 import scarti_misurati
from stock.prove.p027 import aspetta_fuori_dagli_ordini, passeggero, scarica
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p054 import contanti, dtb3
from stock.prove.p059 import (
    esame_da_sola,
    esame_miscela,
    esito,
    oltre,
    per_anno,
    sui_giorni,
)
from stock.prove.p063 import correlazione, negli_anni, riga_miscela
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import asticella, confronti
from stock.simulatore.costi import Costi
from stock.universo.costruisci import RINOMINATI

NY = "America/New_York"
INDICI = ("SPY", "QQQ", "IWM", "DIA")
MISURARE = ("IWM", "DIA")                    # lo scarto di SPY e QQQ è quello delle prove 1 e 2 (`p001.MEZZO_SCARTO`)
GRUPPI = {"indici": "i fondi dei quattro indici", "azioni": "le 10 azioni più scambiate di allora"}
PARTI = {"indici": 4, "azioni": 10}          # un quarto, un decimo
VARIANTI = {"A": "all'incrocio", "B": "al primo ritorno dopo l'incrocio"}
MINUTI = 3                                   # le candele da 3 minuti, a blocchi fissi dalle 9:30
ALFA = 2 / 10                                # la EMA a 9
QUOTA = 0.98                                 # ogni posizione il 98% della sua parte
DATI_DAL, FINO = date(2016, 1, 1), date(2024, 12, 31)
CALENDARIO_ENTRO = date(2016, 1, 4)
DECISIONI_DAL = {"indici": date(2016, 2, 1), "azioni": date(2016, 5, 1)}   # vedi AMBIGUITA: l'elenco delle 10 parte dal maggio 2016
TRIMESTRI_DAL, CHIUSO_DAL = date(2016, 1, 1), date(2025, 1, 1)
SLITTAMENTO = 0.5 * PB
MEZZO_SCARTO_NON_MISURATO = 1 * PB           # IWM e DIA sotto 20 misure (le regole)
MINIMO_FOTOGRAFIE = 20
ORARI_SCARTO, DURATA_SCARTO = ("10:00", "12:30", "15:30"), timedelta(minutes=5)   # come `scarica.misura_scarto`
AZIONI_PER_ECCESSO = True                    # vedi AMBIGUITA: le azioni delle commissioni arrotondate per eccesso
UN_ORA = timedelta(minutes=60)               # la prima e l'ultima ora della seduta (le letture)
COPERTURA = 0.90                             # vedi AMBIGUITA: l'archivio copre un anno se ha i minuti di almeno il 90% dei giorni
TEMPO_MASSIMO = timedelta(minutes=280)       # lo scarico si ferma prima dei 340 minuti del lavoro di GitHub (i file restano)
TIPO_GIORNO, TIPO_AZIONI = "p068_1Day_raw", "azioni_p068"
TIPO_ARCHIVIO, TIPO_MINUTI = "1Min_raw", "p068_1Min_{anno}"
ANNI = range(DATI_DAL.year, FINO.year + 1)
DAL_UTC, AL_UTC = datetime(2016, 1, 1, 5, tzinfo=UTC), datetime(2025, 1, 1, 5, tzinfo=UTC)     # le mezzanotti di New York
VERSIONE = 2                                 # dei calcoli per titolo tenuti fuori dal repository: va alzata a ogni correzione delle
                                             # candele, degli indicatori o delle operazioni, se no un lancio ripreso mescola calcoli vecchi e nuovi
UNIVERSO = QUI.parent / "universo" / "dieci_di_allora.csv"
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
RISULTATI = QUI / "P068_risultati.md"
MOTIVI = ("sulla media", "all'incrocio contrario", "alla chiusura del giorno")
EVENTI = ("ingresso saltato: l'ultima candela del giorno", "ingresso saltato: senza il minuto dopo nella seduta",
          "segnale nella direzione già tenuta", "uscita all'asta: senza il minuto dopo nella seduta",
          "asta senza la barra al giorno (la chiusura dell'ultimo minuto)")
FASCE = ("prima ora", "metà giornata", "ultima ora")
_INIZIO: list[datetime] = []                 # l'ora d'inizio del lancio vero (per il tempo massimo dello scarico)

AMBIGUITA = [
    ("* **Il conto** (le regole dicono le parti, non come si tiene il conto): il simulatore delle prove 1 e 2 chiama la strategia a ogni "
     "barra e non ha l'asta di chiusura, quindi un **conto semplice in dollari** per gruppo. Alla chiusura di ogni giorno di borsa il valore "
     "del gruppo si divide in parti uguali (un quarto per gli indici, un decimo per le azioni; un titolo dell'elenco senza candele quel "
     "giorno tiene la sua parte in contanti); ogni parte è un conto a sé: a ogni ingresso compra (o vende allo scoperto) per il **98% del suo "
     "valore in quel momento** (i soldi della parte dopo le operazioni già chiuse nel giorno), in azioni frazionarie (dollari diviso il "
     "prezzo come scambiato), ed esce con tutte le azioni; alla chiusura le parti si sommano."),
    ("* **I costi di ogni ordine**: metà dello scarto del titolo e lo slittamento di 0,5 punti base sul valore dell'ordine, più le "
     "commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni "
     "**arrotondate per eccesso**; l'uscita le paga sulle stesse azioni dell'ingresso, al prezzo d'uscita. **Un'uscita e un ingresso nello "
     "stesso minuto** (la variante A all'incrocio contrario, la B al ritorno che chiude oltre la media) sono **due ordini**, ognuno con i "
     "suoi costi (la lettura più prudente: le regole dicono «prima si esce»). I costi doppi raddoppiano tutto (`Costi.raddoppiati`)."),
    ("* **Lo scarto di IWM e DIA** è misurato «allo stesso modo» di SPY e QQQ (`stock/dati/scarica.py`, `misura_scarto`, le misure di "
     "`ESITO_CONTROLLI.md`): il primo giorno di borsa di ogni trimestre dal 2016 al 2024, tre finestre di 5 minuti alle 10:00, alle 12:30 e "
     "alle 15:30, una fotografia per minuto (l'ultima quotazione valida del minuto, `stock/dati/scarto.py`), la **mediana** di tutte le "
     "fotografie e **metà per lato**; con meno di 20 fotografie 1 punto base di metà scarto (le regole). Le azioni: le misure della prova 23 "
     "(META, se mancasse, quella di FB; un titolo senza misura avrebbe la più alta delle misure, e si direbbe)."),
    ("* **Le candele da 3 minuti**: i minuti della seduta del calendario di Alpaca (apertura ≤ t < chiusura) a blocchi fissi dalle 9:30 "
     "(9:30-9:32, 9:33-9:35, …; 130 candele nei giorni interi, 70 nelle chiusure alle 13:00); un blocco senza minuti non c'è; nessun giorno "
     "si toglie per i minuti mancanti (la regola dice solo che il blocco vuoto non c'è). I minuti doppi tengono l'ultimo; quelli con un "
     "prezzo mancante o non positivo non contano."),
    ("* **La EMA a 9 e i frazionamenti**: la EMA è sulle chiusure delle candele, continua da un giorno all'altro; un frazionamento "
     "(dalle azioni societarie di Alpaca) **riscala la EMA** del rapporto il giorno dello stacco: è lo stesso che calcolarla sui prezzi "
     "corretti per i frazionamenti, come fa un grafico. I dividendi e le scissioni non si correggono (i grafici di solito non lo fanno). "
     "Parte dalla prima candela del 2016 del titolo (per un titolo quotato dopo, dalla sua prima candela); i giorni senza candele si "
     "saltano (la EMA riprende dall'ultima candela vista, come un grafico della sola seduta)."),
    ("* **Il VWAP**: quello delle candele da 3 minuti del giorno fino a quella compresa, con (apertura + massimo + minimo + chiusura)/4; se "
     "il volume del giorno fino lì è zero il VWAP non c'è e quella candela non fa incroci. **L'incrocio** è stretto (EMA > VWAP per "
     "«sopra», EMA < VWAP per «sotto») e si confronta con la candela prima **dello stesso giorno** (dalla seconda candela del giorno)."),
    ("* **Il minuto dopo**: ogni decisione alla chiusura di una candela si esegue all'apertura del primo minuto della seduta dopo la fine "
     "del suo blocco (se il minuto subito dopo manca, il primo che c'è). Se nella seduta non c'è più un minuto: un ingresso non si fa "
     "(si conta); un'uscita va all'asta di chiusura (si conta)."),
    ("* **L'asta di chiusura**: la chiusura della barra al giorno di Alpaca (come scambiata), con i costi di ogni ordine; se la barra al "
     "giorno manca, la chiusura dell'ultimo minuto della seduta (si conta). L'ora dell'asta è la chiusura del calendario."),
    ("* **L'uscita sulla media**: la chiusura è **strettamente** dall'altra parte della EMA della stessa candela (la EMA che comprende "
     "quella chiusura, come sul grafico), dalla candela dopo quella del segnale d'ingresso. Nella variante A, se alla candela "
     "dell'incrocio contrario la chiusura non ha già passato la media, l'uscita si conta come «all'incrocio contrario»; un nuovo incrocio "
     "nella stessa direzione della posizione (possibile solo con EMA e VWAP uguali) non fa niente, salvo che la posizione esca nella "
     "stessa candela: allora si rientra."),
    ("* **La variante B**: il ritorno si cerca dalla candela **dopo** quella dell'incrocio, nello **stesso giorno** (il regime è quello "
     "del VWAP della seduta: l'attesa finisce con la giornata); il minimo (o il massimo) si confronta con la EMA della stessa candela; un "
     "incrocio in una candela (contrario o no) chiude l'attesa di prima e ne apre una nuova da quell'incrocio, e quella candela non è un "
     "ritorno. Se al ritorno si è già nella stessa direzione la posizione resta com'è e l'ingresso dell'incrocio è consumato; un ritorno "
     "all'ultima candela o senza il minuto dopo consuma l'ingresso senza farlo."),
    ("* **Da quando**: gli indici decidono dal 1° febbraio 2016; **le azioni dal 2 maggio 2016**, il primo giorno di borsa del primo mese "
     "dell'elenco delle 10 di allora (`dieci_di_allora.csv` comincia dal maggio 2016). Ogni conto è in contanti (100'000 dollari) alla "
     "chiusura del giorno di borsa prima. Le chiusure anticipate entrano (70 candele)."),
    ("* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-67): ogni giorno il DTB3 del giorno prima /360 per i giorni di "
     "calendario dalla chiusura prima, sulla **parte del periodo senza posizione**: per ogni parte 1 − (minuti con una posizione aperta, "
     "dall'esecuzione dell'ingresso a quella dell'uscita) / (1440 × giorni di calendario), la media delle parti; una parte con una "
     "posizione aperta non rende niente in quei minuti (anche il 2% che resta e i soldi della vendita allo scoperto: la lettura più "
     "prudente). Si somma ai rendimenti come `p058.con_i_contanti`."),
    ("* **Oltre i contanti** (come le prove 59-67, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti "
     "meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. **L'asticella** usa le serie salvate prima del lancio "
     "(senza le `P068_` di un lancio di prima) più le 8 della prova. **Tenere lo SPY**: le chiusure della barra al giorno di Alpaca con i "
     "dividendi (`integrazioni.azioni_complete`, come la prova 1), sugli stessi giorni. **I trimestri**: le finestre di `METODO.md` dal 2016 "
     "(`p054.trimestri`). La soglia dello Sharpe corretto è 0,80."),
    ("* **Le barre al minuto**: per ogni titolo e anno l'archivio delle prove 1, 2, 17 e 23 (`1Min_raw`, feed «sip», come scambiate) se ha "
     "i minuti di almeno il 90% dei giorni con la barra al giorno del titolo in quell'anno; altrimenti l'anno si scarica da Alpaca (feed "
     "«sip», come scambiato, si tiene solo la seduta) in un archivio a parte. Si chiedono fino al 31 dicembre 2024: il periodo chiuso non "
     "si scarica."),
    ("* **Le letture**: il guadagno di un'operazione prima dei costi è verso × (prezzo d'uscita / prezzo d'ingresso − 1); il t è sulla "
     "media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti); la fascia oraria è quella dell'esecuzione "
     "dell'ingresso (prima ora: entro 60 minuti dall'apertura; ultima ora: negli ultimi 60 minuti prima della chiusura del calendario, "
     "anche nelle chiusure alle 13:00; metà giornata: il resto); le operazioni di un titolo contano nel gruppo solo nei giorni in cui il "
     "titolo è nel gruppo."),
]


# --- le candele e gli indicatori (senza rete) --------------------------------------------------------------------------------------------
def _ns(x) -> np.ndarray:
    """I tempi in nanosecondi (int64), qualunque sia la risoluzione di pandas (in UTC se hanno il fuso)."""
    return pd.DatetimeIndex(x).as_unit("ns").asi8


@dataclass
class Candele:
    """Le candele da 3 minuti di un titolo, in ordine di tempo, con gli indicatori."""
    giorno: np.ndarray          # datetime64[D] (il giorno di New York)
    k: np.ndarray               # il blocco dalla 9:30 (0: 9:30-9:32)
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    t_esec: np.ndarray          # l'apertura del minuto dopo, in nanosecondi UTC (−1: nella seduta non c'è)
    p_esec: np.ndarray          # il prezzo d'apertura di quel minuto (nan se non c'è)
    apertura: np.ndarray        # l'apertura e la chiusura della seduta del giorno, in nanosecondi UTC
    chiusura: np.ndarray
    ema: np.ndarray | None = None
    vwap: np.ndarray | None = None

    def __len__(self) -> int:
        return len(self.c)


def _vuote() -> Candele:
    f, i = np.array([], dtype=float), np.array([], dtype=np.int64)
    return Candele(np.array([], dtype="datetime64[D]"), i, f, f, f, f, f, i, f, i, i, f, f)


def orari(cal: pd.DataFrame) -> tuple[np.ndarray, ...]:
    """I giorni del calendario (datetime64[D]) e, per ognuno, l'apertura e la chiusura: all'ora di New York senza fuso e in UTC (ns)."""
    cal = cal.sort_index()
    g = np.array(list(cal.index), dtype="datetime64[D]")
    ap, ch = cal["apertura"].dt.tz_convert(NY), cal["chiusura"].dt.tz_convert(NY)
    return g, _ns(ap.dt.tz_localize(None)), _ns(ch.dt.tz_localize(None)), _ns(ap), _ns(ch)


def candele_da_minuti(minuti: pd.DataFrame | None, cal: pd.DataFrame) -> Candele:
    """Le candele da 3 minuti a blocchi fissi dalla 9:30 dei minuti della seduta (apertura ≤ t < chiusura del calendario): apertura del
    primo minuto, massimo, minimo, chiusura dell'ultimo, volume sommato; un blocco senza minuti non c'è. Per ogni candela il minuto dopo
    (il primo minuto della seduta dopo il blocco) con il suo prezzo d'apertura."""
    if minuti is None or minuti.empty:
        return _vuote()
    m = minuti[~minuti.index.duplicated(keep="last")].sort_index()
    g64, ap_l, ch_l, ap_u, ch_u = orari(cal)
    idx = pd.DatetimeIndex(m.index)
    t_u = _ns(idx.tz_convert("UTC"))
    loc = idx.tz_convert(NY).tz_localize(None)
    t_l = _ns(loc)
    d64 = loc.to_numpy().astype("datetime64[D]")
    pos = np.clip(np.searchsorted(g64, d64), 0, len(g64) - 1)
    o, h, lo, c = (m[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    v = m["volume"].to_numpy(float)
    buoni = np.isfinite(o) & np.isfinite(c) & np.isfinite(h) & np.isfinite(lo) & (o > 0) & (c > 0) & (h > 0) & (lo > 0)
    dentro = (g64[pos] == d64) & (t_l >= ap_l[pos]) & (t_l < ch_l[pos]) & buoni
    if not dentro.any():
        return _vuote()
    pos, t_u, t_l = pos[dentro], t_u[dentro], t_l[dentro]
    o, h, lo, c, v = o[dentro], h[dentro], lo[dentro], c[dentro], np.nan_to_num(v[dentro])
    k = (t_l - ap_l[pos]) // (60 * 10**9) // MINUTI
    chiave = pos.astype(np.int64) * 100_000 + k
    inizi = np.r_[0, np.flatnonzero(np.diff(chiave)) + 1]
    fini = np.r_[inizi[1:] - 1, len(chiave) - 1]
    dopo = np.minimum(fini + 1, len(chiave) - 1)
    ok = (fini + 1 < len(chiave)) & (pos[dopo] == pos[fini])
    return Candele(g64[pos[inizi]], k[inizi], o[inizi], np.maximum.reduceat(h, inizi), np.minimum.reduceat(lo, inizi), c[fini],
                   np.add.reduceat(v, inizi), np.where(ok, t_u[dopo], -1), np.where(ok, o[dopo], np.nan), ap_u[pos[inizi]],
                   ch_u[pos[inizi]])


def frazionamenti(azioni: pd.DataFrame | None) -> list[tuple[date, float]]:
    """I frazionamenti (anche inversi) delle azioni societarie: (giorno dello stacco, azioni nuove per azione vecchia)."""
    if azioni is None or azioni.empty:
        return []
    fr = azioni[azioni["tipo"] == "frazionamento"]
    return sorted((pd.Timestamp(d).date(), float(r)) for d, r in zip(fr["data"], fr["rapporto"])
                  if np.isfinite(float(r)) and float(r) > 0 and float(r) != 1.0)


def fattori(giorni: np.ndarray, fraz: Iterable[tuple[date, float]]) -> np.ndarray:
    """Per ogni candela il prodotto dei rapporti dei frazionamenti con lo stacco dopo il suo giorno: il prezzo diviso il fattore è nelle
    azioni di oggi (come un grafico corretto per i frazionamenti)."""
    f = np.ones(len(giorni))
    for d, r in fraz:
        f[giorni < np.datetime64(d, "D")] *= r
    return f


def ema_continua(c: np.ndarray, f: np.ndarray) -> np.ndarray:
    """La EMA con α = 2/10 sulle chiusure, continua fra i giorni, dalla prima chiusura; calcolata sui prezzi corretti per i
    frazionamenti e riportata alle azioni di ogni giorno (riscalata del rapporto il giorno dello stacco)."""
    if not len(c):
        return np.array([], dtype=float)
    return pd.Series(c / f).ewm(alpha=ALFA, adjust=False).mean().to_numpy() * f


def vwap_della_seduta(giorni: np.ndarray, o, h, lo, c, v) -> np.ndarray:
    """Σ (O+H+L+C)/4 × volume / Σ volume delle candele del giorno fino a quella compresa (nan se il volume fino lì è zero)."""
    if not len(c):
        return np.array([], dtype=float)
    gruppo = np.cumsum(np.r_[True, giorni[1:] != giorni[:-1]])
    tip = (o + h + lo + c) / 4
    spv = pd.Series(tip * v).groupby(gruppo).cumsum().to_numpy()
    sv = pd.Series(np.asarray(v, float)).groupby(gruppo).cumsum().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(sv > 0, spv / np.where(sv > 0, sv, 1.0), np.nan)


def con_indicatori(cd: Candele, fraz: Iterable[tuple[date, float]] = ()) -> Candele:
    cd.ema = ema_continua(cd.c, fattori(cd.giorno, fraz))
    cd.vwap = vwap_della_seduta(cd.giorno, cd.o, cd.h, cd.l, cd.c, cd.v)
    return cd


# --- i segnali e le operazioni di un titolo (senza rete) ---------------------------------------------------------------------------------
COLONNE_OP = ["giorno", "verso", "t_in", "p_in", "t_out", "p_out", "motivo", "asta", "fascia", "minuti"]


def fascia(t: int, ap: int, ch: int) -> str:
    u = int(UN_ORA.total_seconds() * 1e9)
    return FASCE[0] if t < ap + u else FASCE[2] if t >= ch - u else FASCE[1]


def _riga(g: date, verso: int, t_in: int, p_in: float, t_out: int, p_out: float, motivo: str, all_asta: bool, ap: int, ch: int) -> tuple:
    return (g, verso, t_in, p_in, t_out, p_out, motivo, all_asta, fascia(t_in, ap, ch), (t_out - t_in) / 6e10)


def operazioni(cd: Candele, asta: Mapping[date, float], variante: str, dal: date) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Le operazioni del titolo nei giorni dal `dal`, con la variante A (all'incrocio) o B (al primo ritorno dopo l'incrocio): ogni
    decisione alla chiusura della candela, eseguita all'apertura del minuto dopo; l'uscita alla chiusura della prima candela dopo quella
    del segnale che chiude dall'altra parte della EMA; tutto chiuso all'asta. Restituisce le operazioni e gli eventi contati."""
    n = len(cd)
    righe: list[tuple] = []
    eventi: list[tuple] = []
    if not n:
        return pd.DataFrame(columns=COLONNE_OP), pd.DataFrame(columns=["giorno", "evento"])
    e, w = cd.ema, cd.vwap
    stesso = np.r_[False, cd.giorno[1:] == cd.giorno[:-1]]
    with np.errstate(invalid="ignore"):
        su = stesso & (e > w) & np.r_[False, e[:-1] <= w[:-1]]
        giu = stesso & (e < w) & np.r_[False, e[:-1] >= w[:-1]]
    sotto, sopra = cd.c < e, cd.c > e
    torna_su, torna_giu = (cd.l <= e) & sopra, (cd.h >= e) & sotto
    su_, giu_, sotto_, sopra_, ts_, tg_ = (x.tolist() for x in (su, giu, sotto, sopra, torna_su, torna_giu))
    ok_ = (cd.t_esec >= 0).tolist()
    te_, pe_, c_ = cd.t_esec.tolist(), cd.p_esec.tolist(), cd.c.tolist()
    inizi = np.flatnonzero(~stesso)
    fini = np.r_[inizi[1:] - 1, n - 1]
    dal64 = np.datetime64(dal, "D")
    for a, b in zip(inizi.tolist(), fini.tolist()):
        if cd.giorno[a] < dal64:
            continue
        g = cd.giorno[a].astype(object)
        ap, ch = int(cd.apertura[a]), int(cd.chiusura[a])
        p_asta = asta.get(g)
        dalla_barra = p_asta is None or not np.isfinite(p_asta) or p_asta <= 0
        if dalla_barra:
            p_asta = c_[b]
        pos, k_in, t_in, p_in, attesa = 0, -1, 0, 0.0, 0
        for k in range(a, b + 1):
            uscita = None
            if pos and k > k_in and (sotto_[k] if pos > 0 else sopra_[k]):
                uscita = MOTIVI[0]
            segnale = 0
            if variante == "A":
                segnale = 1 if su_[k] else -1 if giu_[k] else 0
                if segnale and pos == -segnale and uscita is None:
                    uscita = MOTIVI[1]
            elif su_[k] or giu_[k]:
                attesa = 1 if su_[k] else -1
            elif attesa and (ts_[k] if attesa > 0 else tg_[k]):
                segnale, attesa = attesa, 0
            if uscita:
                if ok_[k]:
                    righe.append(_riga(g, pos, t_in, p_in, te_[k], pe_[k], uscita, False, ap, ch))
                else:
                    eventi += [(g, EVENTI[3])] + ([(g, EVENTI[4])] if dalla_barra else [])
                    righe.append(_riga(g, pos, t_in, p_in, ch, p_asta, uscita, True, ap, ch))
                pos = 0
            if segnale:
                if pos == segnale:
                    eventi.append((g, EVENTI[2]))
                elif k == b:
                    eventi.append((g, EVENTI[0]))
                elif not ok_[k]:
                    eventi.append((g, EVENTI[1]))
                else:
                    pos, k_in, t_in, p_in = segnale, k, te_[k], pe_[k]
        if pos:
            eventi += [(g, EVENTI[4])] if dalla_barra else []
            righe.append(_riga(g, pos, t_in, p_in, ch, p_asta, MOTIVI[2], True, ap, ch))
    return pd.DataFrame(righe, columns=COLONNE_OP), pd.DataFrame(eventi, columns=["giorno", "evento"])


def per_giorno(op: pd.DataFrame) -> dict[date, list[tuple[int, float, float, float]]]:
    """Le operazioni di un titolo per giorno: (verso, prezzo d'ingresso, prezzo d'uscita, minuti con la posizione)."""
    out: dict[date, list] = {}
    for g, v, a, b, m in zip(op["giorno"], op["verso"], op["p_in"], op["p_out"], op["minuti"]):
        out.setdefault(g, []).append((int(v), float(a), float(b), float(m)))
    return out


# --- il conto (senza rete) ---------------------------------------------------------------------------------------------------------------
def costo(azioni: float, prezzo: float, c: Costi, soldi: dict) -> float:
    """Scarto, slittamento e commissioni di un ordine di `azioni` (frazionarie) al `prezzo`: le commissioni sulle azioni per eccesso."""
    if azioni <= 0:
        return 0.0
    n = math.ceil(azioni - 1e-9) if AZIONI_PER_ECCESSO else int(azioni)
    dollari = azioni * prezzo
    comm, sc = c.commissione(n, prezzo), dollari * (c.mezzo_scarto + c.slittamento)
    soldi["commissioni"] += comm
    soldi["scarto e slittamento"] += sc
    soldi["scambiato"] += dollari
    return comm + sc


def conto(giorni: Sequence[date], prima: date, elenco_di: Callable[[date], Sequence[str]], parti: int,
          ops: Mapping[str, Mapping[date, Sequence[tuple[int, float, float, float]]]], costi: Mapping[str, Costi]) -> dict:
    """Il conto del gruppo dalla chiusura di `prima` (100'000 dollari in contanti): ogni giorno il valore della chiusura prima in `parti`
    parti uguali; ogni parte di un titolo dell'elenco fa le sue operazioni per il 98% del suo valore del momento, le altre restano in
    contanti. Restituisce i rendimenti con i contanti a zero, la parte del periodo senza posizione di ogni giorno (`fuori`), i valori e i
    soldi dei costi."""
    v, valori, fuori = CAPITALE, {prima: CAPITALE}, {}
    soldi = {"commissioni": 0.0, "scarto e slittamento": 0.0, "scambiato": 0.0}
    giorno_prima = prima
    for d in giorni:
        elenco = list(elenco_di(d))
        if len(elenco) > parti:
            raise ValueError(f"{d}: {len(elenco)} titoli per {parti} parti")
        p = v / parti
        totale, minuti = p * (parti - len(elenco)), 0.0
        for s in elenco:
            w = p
            for verso, p_in, p_out, m in ops.get(s, {}).get(d, ()):
                q = QUOTA * w / p_in
                c = costi[s]
                w += verso * q * (p_out - p_in) - costo(q, p_in, c, soldi) - costo(q, p_out, c, soldi)
                minuti += m
            totale += w
        fuori[d] = 1.0 - minuti / (parti * 1440.0 * (d - giorno_prima).days)
        v = totale
        valori[d] = v
        giorno_prima = d
    val = pd.Series(valori, dtype=float)
    return {"rendimenti": (val / val.shift(1) - 1).iloc[1:], "valori": val, "fuori": fuori, "soldi": soldi}


def con_i_contanti(r: pd.Series, fuori: Mapping[date, float], prima: date, tassi: pd.Series) -> pd.Series:
    """I rendimenti con i contanti al tasso dei buoni del Tesoro sulla parte del periodo senza posizione (`p054.contanti`)."""
    cal = [prima, *r.index]
    return r + pd.Series(fuori, dtype=float).reindex(r.index).fillna(1.0) * contanti(cal, tassi).reindex(r.index).fillna(0.0)


# --- lo scarto di IWM e DIA ---------------------------------------------------------------------------------------------------------------
def primi_del_trimestre(giorni: Iterable[date]) -> list[date]:
    """Il primo giorno di borsa di ogni trimestre (come `scarica.misura_scarto`)."""
    visti, out = set(), []
    for g in sorted(giorni):
        q = (g.year, (g.month - 1) // 3)
        if q not in visti:
            visti.add(q)
            out.append(g)
    return out


def mezzi_scarti(foto: Mapping[str, Sequence[float]], scarti_azioni: Mapping[str, float], azioni: Iterable[str]) -> tuple[dict, dict, list]:
    """Metà dello scarto di ogni titolo: SPY e QQQ dalle prove 1 e 2, IWM e DIA dalla mediana delle fotografie (1 punto base sotto 20),
    le azioni dalla prova 23 (la più alta se un titolo non ha la misura, e si dice). Il secondo valore: (fotografie, mediana) di IWM e DIA;
    il terzo: le azioni senza misura."""
    mezzi, info = {s: MEZZO_SCARTO[s] for s in ("SPY", "QQQ")}, {}
    for s in MISURARE:
        v = np.array([x for x in foto.get(s, []) if x is not None and np.isfinite(x)], dtype=float)
        med = float(np.median(v)) if len(v) else float("nan")
        mezzi[s] = med / 2 if len(v) >= MINIMO_FOTOGRAFIE else MEZZO_SCARTO_NON_MISURATO
        info[s] = (len(v), med)
    sa = dict(scarti_azioni)
    if "META" not in sa and "FB" in sa:
        sa["META"] = sa["FB"]
    massimo = max(sa.values()) if sa else 10 * PB
    senza = [s for s in azioni if s not in sa]
    for s in azioni:
        mezzi[s] = sa.get(s, massimo) / 2
    return mezzi, info, senza


def costi_di(mezzi: Mapping[str, float]) -> dict[str, Costi]:
    return {s: Costi(mezzo_scarto=m, slittamento=SLITTAMENTO, **IB_FISSO) for s, m in mezzi.items()}


# --- le fonti dei dati e le fermate -----------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    calendario: Callable[[], pd.DataFrame]                                      # data → apertura, chiusura (ora di New York)
    universo: Callable[[], pd.DataFrame]                                        # mese, posizione, simbolo (il simbolo di oggi)
    giorno: Callable[[list[str]], dict[str, pd.DataFrame | None]]               # barre al giorno come scambiate
    azioni: Callable[[list[str]], dict[str, pd.DataFrame | None]]               # azioni societarie (i frazionamenti; i dividendi dello SPY)
    minuti: Callable[[str, pd.DataFrame, list[date]], tuple[pd.DataFrame | None, dict[int, str]]]   # i minuti di un titolo, la fonte per anno
    scarti: Callable[[list[str], list[date], pd.DataFrame], dict[str, list[float]]]                # fotografie dello scarto di IWM e DIA


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 68 fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). L'esame non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def controlla_tempo() -> None:
    """Lo scarico si ferma prima del tempo massimo del lavoro di GitHub: i file già scaricati e i titoli già calcolati restano."""
    if _INIZIO and datetime.now(UTC) - _INIZIO[0] > TEMPO_MASSIMO:
        raise SystemExit(f"prova 68 fermata: lo scarico dura da più di {TEMPO_MASSIMO.seconds // 60} minuti. I dati già scaricati restano: "
                         "rilanciare il lavoro, riprende da dove si è fermato.")


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2016-2024, ci si ferma. Nella prova locale
    (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 12, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2016-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise fermata("il tasso dei buoni del Tesoro (DTB3 di FRED)", e) from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


def mezzanotte_ny(d: date) -> datetime:
    return pd.Timestamp(d, tz=NY).tz_convert("UTC").to_pydatetime()


def giorni_di(df: pd.DataFrame | None) -> list[date]:
    """I giorni di New York con almeno una barra (dal 2016 al 2024)."""
    if df is None or df.empty:
        return []
    d = np.unique(pd.DatetimeIndex(df.index).tz_convert(NY).tz_localize(None).to_numpy().astype("datetime64[D]"))
    return [x for x in d.astype(object) if DATI_DAL <= x <= FINO]


def calendario_vero() -> pd.DataFrame:
    try:
        return alpaca.calendario(DATI_DAL, FINO)
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata("il calendario dei giorni di borsa di Alpaca", e) from e


def universo_vero() -> pd.DataFrame:
    u = pd.read_csv(UNIVERSO)
    u["simbolo"] = u["simbolo"].replace(RINOMINATI)
    return u


def giorno_vero(simboli: list[str]) -> dict[str, pd.DataFrame | None]:
    """Le barre al giorno come scambiate e le azioni societarie dal 2016 al 2024 (`p027.scarica`, in un archivio a parte fuori dal
    repository); un errore passeggero ferma la prova (i file già scaricati restano)."""
    if any(archivio.carica(s, TIPO_GIORNO) is None or archivio.carica(s, TIPO_AZIONI) is None for s in simboli):
        controlla_tempo()
        try:
            rimandati = scarica(simboli, TIPO_GIORNO, TIPO_AZIONI, None, dal=DAL_UTC, al=AL_UTC)
        except Exception as e:                          # qualsiasi errore della rete: ci si ferma
            raise fermata("Alpaca (le barre al giorno e le azioni societarie)", e) from e
        if rimandati:
            raise SystemExit(f"prova 68 fermata: errori passeggeri di Alpaca per {', '.join(rimandati)}; i file già scaricati restano: "
                             "rilanciare il lavoro.")
    return {s: archivio.carica(s, TIPO_GIORNO) for s in simboli}


def azioni_vere(simboli: list[str]) -> dict[str, pd.DataFrame | None]:
    return {s: archivio.carica(s, TIPO_AZIONI) for s in simboli}


def minuti_veri(simbolo: str, cal: pd.DataFrame, giorni_barre: list[date]) -> tuple[pd.DataFrame | None, dict[int, str]]:
    """I minuti di un titolo: per ogni anno l'archivio delle prove 1, 2, 17 e 23 se ha almeno il 90% dei giorni con la barra al giorno;
    altrimenti l'anno si scarica (solo la seduta) in un file a parte, che resta per il lavoro dopo."""
    base = archivio.carica(simbolo, TIPO_ARCHIVIO)
    anni_base = None
    if base is not None and len(base):
        base = base[~base.index.duplicated(keep="last")].sort_index()
        anni_base = pd.DatetimeIndex(base.index).tz_convert(NY).year
        nella_base = set(giorni_di(base))
    pezzi, fonte = [], {}
    for anno in ANNI:
        voluti = [g for g in giorni_barre if g.year == anno]
        if not voluti:
            continue
        if anni_base is not None and len(nella_base.intersection(voluti)) >= COPERTURA * len(voluti):
            pezzi.append(base[anni_base == anno])
            fonte[anno] = "archivio delle prove 1-23"
            continue
        tipo = TIPO_MINUTI.format(anno=anno)
        df = archivio.carica(simbolo, tipo)
        if df is None:
            controlla_tempo()
            aspetta_fuori_dagli_ordini()
            controlla_tempo()                           # l'attesa può durare fino a 65 minuti (revisione del programma)
            try:
                x = alpaca.barre(simbolo, "1Min", mezzanotte_ny(date(anno, 1, 1)), mezzanotte_ny(date(anno + 1, 1, 1)), rettifica="raw")
            except Exception as e:                      # qualsiasi errore della rete: ci si ferma (i file già scaricati restano)
                raise fermata(f"Alpaca (le barre al minuto di {simbolo}, {anno})", e) from e
            x = x[["open", "high", "low", "close", "volume"]] if len(x) else x
            archivio.salva(solo_seduta(x, cal), simbolo, tipo)
            df = archivio.carica(simbolo, tipo)
        pezzi.append(df)
        fonte[anno] = "scaricate"
    pezzi = [p for p in pezzi if p is not None and len(p)]
    if not pezzi:
        return None, fonte
    return pd.concat(pezzi).sort_index(), fonte


def solo_seduta(minuti: pd.DataFrame, cal: pd.DataFrame) -> pd.DataFrame:
    """I minuti dentro la seduta del calendario (apertura ≤ t < chiusura)."""
    if minuti is None or minuti.empty:
        return minuti
    g64, ap_l, ch_l, _, _ = orari(cal)
    loc = pd.DatetimeIndex(minuti.index).tz_convert(NY).tz_localize(None)
    t_l, d64 = _ns(loc), loc.to_numpy().astype("datetime64[D]")
    pos = np.clip(np.searchsorted(g64, d64), 0, len(g64) - 1)
    return minuti[(g64[pos] == d64) & (t_l >= ap_l[pos]) & (t_l < ch_l[pos])]


def cartella() -> Path:
    p = archivio.cartella_dati() / "p068"
    p.mkdir(parents=True, exist_ok=True)
    return p


def scarti_veri(simboli: list[str], giorni: list[date], cal: pd.DataFrame) -> dict[str, list[float]]:
    """Le fotografie dello scarto (come `scarica.misura_scarto`), con l'archivio fuori dal repository (una riga per fotografia, o una
    vuota per una finestra senza): si misura solo quello che manca. Un errore passeggero di Alpaca ferma la prova (le misure fatte restano)."""
    f = cartella() / "scarti_indici.csv"
    colonne = ["simbolo", "giorno", "orario", "scarto"]
    fatte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    visti = set(zip(fatte["simbolo"], fatte["giorno"].astype(str), fatte["orario"].astype(str)))
    nuove: list[dict] = []

    def salva():
        if nuove:
            x = pd.DataFrame(nuove, columns=colonne)
            (pd.concat([fatte, x]) if len(fatte) else x).to_csv(f, index=False)
    try:
        for s in simboli:
            for g in giorni:
                for o in ORARI_SCARTO:
                    if (s, g.isoformat(), o) in visti:
                        continue
                    t0 = pd.Timestamp(f"{g} {o}", tz=NY)
                    valori: list[float] = []
                    if t0 < pd.Timestamp(cal.loc[g, "chiusura"]):
                        controlla_tempo()
                        aspetta_fuori_dagli_ordini()
                        controlla_tempo()
                        try:
                            q = alpaca.quotazioni(s, t0.tz_convert("UTC").to_pydatetime(),
                                                  (t0 + DURATA_SCARTO).tz_convert("UTC").to_pydatetime())
                            fot = fotografie_al_minuto(q)
                            valori = [float(x) for x in scarto_relativo(fot)] if len(fot) else []
                        except alpaca.ErroreAlpaca as e:
                            if passeggero(e):
                                raise
                    for x in valori or [np.nan]:                # una finestra senza fotografie: una riga vuota (fatta)
                        nuove.append({"simbolo": s, "giorno": g.isoformat(), "orario": o, "scarto": x})
            salva()
    except alpaca.ErroreAlpaca as e:
        salva()
        raise fermata("Alpaca (le quotazioni per lo scarto)", e) from e
    except BaseException:
        salva()
        raise
    tutte = pd.read_csv(f) if f.exists() else pd.DataFrame(columns=colonne)
    voluti = {g.isoformat() for g in giorni}
    out: dict[str, list[float]] = {}
    for s, g, x in zip(tutte["simbolo"], tutte["giorno"].astype(str), tutte["scarto"]):
        if s in simboli and g in voluti and pd.notna(x):
            out.setdefault(s, []).append(float(x))
    return out


def fonti_vere() -> Fonti:
    return Fonti(calendario_vero, universo_vero, giorno_vero, azioni_vere, minuti_veri, scarti_veri)


FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}
FRAZIONAMENTO_FINTO = ("AAPL", date(2016, 6, 6), 4.0)    # un frazionamento 4:1 finto
SENZA_MINUTI_FINTO = ("QQQ", date(2016, 3, 9))           # un giorno senza barre al minuto
SENZA_GIORNO_FINTO = ("SPY", date(2016, 3, 10))          # un giorno senza la barra al giorno (l'asta dall'ultimo minuto)
BUCO_FINTO = ("SPY", date(2016, 3, 11), 10)              # un blocco senza minuti (il blocco 10: 10:00-10:02)


def fonti_finte(seme: int = 68, fine: date = date(2017, 6, 30), effetto: float = 0.08) -> Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero: tutti i valori sono inventati): giorni feriali senza tre feste
    dal 4 gennaio 2016 a `fine`, chiusure alle 13:00 il venerdì dopo il Ringraziamento e il 24 dicembre; minuti con un po' di inerzia
    (`effetto`), qualche minuto fuori seduta, l'1% dei minuti mancanti, un blocco vuoto, un giorno senza minuti, un giorno senza la barra al
    giorno, un frazionamento 4:1; l'elenco vero delle 10 di allora fino a `fine`; DIA con meno di 20 fotografie dello scarto."""
    from scipy.signal import lfilter
    cal = [d.date() for d in pd.bdate_range("2016-01-04", fine) if (d.month, d.day) not in FESTE_FINTE]
    anticipate = {d for d in cal if (d.month == 11 and d.weekday() == 4 and 23 <= d.day <= 29) or (d.month, d.day) == (12, 24)}
    ap = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(9, 30))) for d in cal]).tz_localize(NY)
    ch = pd.DatetimeIndex([pd.Timestamp(datetime.combine(d, time(13, 0) if d in anticipate else time(16, 0))) for d in cal]).tz_localize(NY)
    cal_df = pd.DataFrame({"apertura": ap, "chiusura": ch}, index=pd.Index(cal))
    u = universo_vero()
    u = u[u["mese"] <= f"{fine:%Y-%m}"].reset_index(drop=True)
    fatti: dict[str, tuple] = {}

    def genera(s: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        if s in fatti:
            return fatti[s]
        rng = np.random.default_rng(seme * 100_003 + zlib.crc32(s.encode()) % 100_000)
        p = 50.0 + rng.uniform(0, 300)
        tt, oo, hh, ll, cc, vv, giorno = [], [], [], [], [], [], []
        for d, a in zip(cal, ap):
            n = 210 if d in anticipate else 390
            p *= math.exp(rng.normal(0, 0.006))
            r = lfilter([1.0], [1.0, -effetto], rng.normal(0, 0.0007, n))
            cl = p * np.exp(np.cumsum(r))
            op = np.r_[p, cl[:-1]]
            t = a + pd.to_timedelta(np.arange(n), unit="min")
            fuori = pd.DatetimeIndex([a - pd.Timedelta(minutes=3), a - pd.Timedelta(minutes=1), t[-1] + pd.Timedelta(minutes=2)])
            tt += [t, fuori]
            oo += [op, op[[0, 0, -1]]]
            cc += [cl, op[[0, 0, -1]]]
            hh += [np.maximum(op, cl) * (1 + np.abs(rng.normal(0, 0.0002, n))), op[[0, 0, -1]] * 1.001]
            ll += [np.minimum(op, cl) * (1 - np.abs(rng.normal(0, 0.0002, n))), op[[0, 0, -1]] * 0.999]
            vv += [rng.lognormal(8, 0.5, n), np.full(3, 100.0)]
            giorno.append((d, float(op[0]), float(np.max(hh[-2])), float(np.min(ll[-2])), float(cl[-1] * (1 + rng.normal(0, 3e-4))),
                           float(vv[-2].sum())))
            p = float(cl[-1])
        idx = pd.DatetimeIndex(np.concatenate([x.as_unit("ns").asi8 for x in tt])).tz_localize("UTC")
        m = pd.DataFrame({"open": np.concatenate(oo), "high": np.concatenate(hh), "low": np.concatenate(ll), "close": np.concatenate(cc),
                          "volume": np.concatenate(vv)}, index=idx.rename("t")).sort_index()
        giorni_m = pd.DatetimeIndex(m.index).tz_convert(NY).tz_localize(None)
        togli = rng.random(len(m)) < 0.01
        if s == SENZA_MINUTI_FINTO[0]:
            togli |= giorni_m.normalize() == pd.Timestamp(SENZA_MINUTI_FINTO[1])
        if s == BUCO_FINTO[0]:
            minuti_da_ap = (giorni_m - giorni_m.normalize() - pd.Timedelta(hours=9, minutes=30)) // pd.Timedelta(minutes=1)
            togli |= (giorni_m.normalize() == pd.Timestamp(BUCO_FINTO[1])) & (minuti_da_ap // 3 == BUCO_FINTO[2])
        m = m[~togli]
        gd = pd.DataFrame(giorno, columns=["d", "open", "high", "low", "close", "volume"])
        if s == SENZA_GIORNO_FINTO[0]:
            gd = gd[gd["d"] != SENZA_GIORNO_FINTO[1]]
        az = pd.DataFrame(columns=["data", "tipo", "rapporto", "importo", "nuovo"])
        if s == FRAZIONAMENTO_FINTO[0]:
            _, quando, r = FRAZIONAMENTO_FINTO
            prima_m = pd.DatetimeIndex(m.index).tz_convert(NY).tz_localize(None) < pd.Timestamp(quando)
            for col in ("open", "high", "low", "close"):
                m.loc[prima_m, col] *= r
                gd.loc[gd["d"] < quando, col] *= r
            m.loc[prima_m, "volume"] /= r
            az = pd.DataFrame([{"data": quando, "tipo": "frazionamento", "rapporto": r, "importo": 0.0, "nuovo": ""}])
        gi = pd.DatetimeIndex([mezzanotte_ny(d) for d in gd["d"]]).rename("t")
        gd = gd.drop(columns="d").set_index(gi)
        fatti[s] = (m, gd, az)
        return fatti[s]

    def scarti(simboli: list[str], giorni: list[date], cal: pd.DataFrame) -> dict[str, list[float]]:
        r2 = np.random.default_rng(seme + 1)
        n = {"IWM": 15 * len(giorni) * len(ORARI_SCARTO) // 3, "DIA": 10}
        return {s: list(np.exp(r2.normal(np.log(1.0 * PB if s == "IWM" else 1.5 * PB), 0.3, n.get(s, 30)))) for s in simboli}
    return Fonti(lambda: cal_df, lambda: u, lambda simboli: {s: genera(s)[1] for s in simboli},
                 lambda simboli: {s: genera(s)[2] for s in simboli},
                 lambda s, cal, giorni: (genera(s)[0], {a: "finte" for a in sorted({g.year for g in giorni})}), scarti)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def controlla_calendario(cal_df: pd.DataFrame) -> list[date]:
    cal = sorted(g for g in cal_df.index if DATI_DAL <= g <= FINO)
    if not cal or cal[0] > CALENDARIO_ENTRO:
        raise SystemExit(f"prova 68 fermata: il calendario dei giorni di borsa comincia il {cal[0] if cal else '—'}; deve cominciare "
                         f"entro il {CALENDARIO_ENTRO}.")
    return cal


def chiusure(barre: pd.DataFrame | None) -> dict[date, float]:
    """La chiusura della barra al giorno (l'asta) per giorno di New York."""
    if barre is None or barre.empty:
        return {}
    return {g: float(c) for g, c in zip(controlli.date_ny(barre.index), barre["close"].to_numpy(float)) if np.isfinite(c) and c > 0}


def spy_rettificato(barre: pd.DataFrame | None, azioni: pd.DataFrame | None) -> pd.Series:
    """Le chiusure dello SPY con i dividendi (come `p001.comprare_e_tenere`: le azioni societarie con quelli aggiunti a mano)."""
    if barre is None or barre.empty:
        raise SystemExit("prova 68 fermata: mancano le barre al giorno dello SPY (l'asticella e l'asta di chiusura).")
    az = azioni_complete("SPY", azioni if azioni is not None else pd.DataFrame(columns=["data", "tipo", "rapporto", "importo"]))
    rett = barre["close"] * controlli.rettifica(barre, az)
    return pd.Series(rett.to_numpy(float), index=pd.Index(controlli.date_ny(barre.index))).sort_index()


def info_candele(cd: Candele) -> dict:
    """I giorni con candele, quanti con meno candele di quelle della seduta (blocchi senza minuti), le candele."""
    if not len(cd):
        return {"giorni": set(), "incompleti": 0, "candele": 0}
    gg, primo, quante = np.unique(cd.giorno, return_index=True, return_counts=True)
    attese = np.ceil((cd.chiusura[primo] - cd.apertura[primo]) / (MINUTI * 6e10))
    return {"giorni": set(gg.astype(object)), "incompleti": int((quante < attese).sum()), "candele": len(cd)}


def calcola_titolo(s: str, f: Fonti, cal_df: pd.DataFrame, barre: pd.DataFrame | None, azioni: pd.DataFrame | None,
                   dove: Path | None = None) -> dict:
    """Le candele, gli indicatori e le operazioni delle due varianti di un titolo (dal 1° febbraio 2016). Nel lancio vero il risultato
    resta fuori dal repository (`dove`): un lavoro interrotto riparte dai titoli che mancano."""
    file = dove / f"{s}.pkl" if dove else None
    if file is not None and file.exists():
        try:
            with open(file, "rb") as fh:
                x = pickle.load(fh)
            if x.get("versione") == VERSIONE:
                return x
        except Exception:  # noqa: BLE001 — un file rotto si rifà
            pass
    minuti, fonte = f.minuti(s, cal_df, giorni_di(barre))
    cd = candele_da_minuti(minuti, cal_df)
    del minuti
    fraz = frazionamenti(azioni)
    con_indicatori(cd, fraz)
    asta = chiusure(barre)
    out = {"versione": VERSIONE, "fonte": fonte, "frazionamenti": fraz, **info_candele(cd)}
    for v in VARIANTI:
        out[v], out["eventi " + v] = operazioni(cd, asta, v, min(DECISIONI_DAL.values()))
    if file is not None:
        tmp = file.with_suffix(".tmp")
        with open(tmp, "wb") as fh:
            pickle.dump(out, fh)
        tmp.replace(file)
    return out


def elenchi_del_mese(u: pd.DataFrame) -> dict[str, list[str]]:
    return {m: list(x.sort_values("posizione")["simbolo"]) for m, x in u.groupby("mese")}


def nome_serie(gruppo: str, variante: str, miscela: bool = False) -> str:
    return f"P068_{gruppo}_{variante}" + ("_miscela" if miscela else "")


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi, None if finta else cartella() / "calcoli"), "tassi": tassi, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series, dove: Path | None = None) -> dict:
    cal_df = f.calendario().sort_index()                # il calendario prima dei prezzi
    cal = controlla_calendario(cal_df)
    cal_df = cal_df.loc[cal]
    u = f.universo()
    elenchi = elenchi_del_mese(u)
    simboli_az = sorted(set(u["simbolo"]))
    simboli = [*INDICI, *[s for s in simboli_az if s not in INDICI]]
    barre = f.giorno(simboli)
    az = f.azioni(simboli)
    spy = spy_rettificato(barre.get("SPY"), az.get("SPY"))
    if dove is not None:
        dove.mkdir(parents=True, exist_ok=True)
    titoli = {}
    for i, s in enumerate(simboli, 1):
        titoli[s] = calcola_titolo(s, f, cal_df, barre.get(s), az.get(s), dove)
        if dove is not None and (i % 10 == 0 or i == len(simboli)):     # nel lancio vero: a che punto è (il log di GitHub)
            print(f"titoli calcolati: {i} su {len(simboli)} ({datetime.now(UTC):%H:%M} UTC)", flush=True)
    senza =[s for s in INDICI if not titoli[s]["candele"]]
    if senza:
        raise SystemExit(f"prova 68 fermata: nessuna barra al minuto di {', '.join(senza)}: il gruppo degli indici non si può calcolare.")
    campione = primi_del_trimestre(cal)
    foto = f.scarti(list(MISURARE), campione, cal_df)
    mezzi, info_scarti, senza_misura = mezzi_scarti(foto, scarti_misurati(ESITO_SCARTI), simboli_az)
    costi = costi_di(mezzi)
    parti = {}
    for gruppo in GRUPPI:
        primo_mese = min(elenchi) if gruppo == "azioni" else "0000-00"
        giorni = [g for g in cal if g >= DECISIONI_DAL[gruppo] and f"{g:%Y-%m}" >= primo_mese]
        if not giorni:
            raise SystemExit(f"prova 68 fermata: nessun giorno di decisione per il gruppo «{gruppo}».")
        prima = cal[cal.index(giorni[0]) - 1]
        if gruppo == "indici":
            def elenco_di(d: date) -> tuple[str, ...]:
                return INDICI
        else:
            def elenco_di(d: date, _e=elenchi) -> list[str]:
                return _e.get(f"{d:%Y-%m}", [])
        nel_gruppo = INDICI if gruppo == "indici" else tuple(simboli_az)
        for v in VARIANTI:
            ops = {s: per_giorno(titoli[s][v]) for s in nel_gruppo}
            out = {nome: conto(giorni, prima, elenco_di, PARTI[gruppo], ops, cc)
                   for nome, cc in (("costi", costi), ("costi doppi", {s: x.raddoppiati() for s, x in costi.items()}),
                                    ("senza costi", {s: Costi() for s in costi}))}
            zero = {k: x["rendimenti"] for k, x in out.items()}
            g = {k: con_i_contanti(zero[k], out[k]["fuori"], prima, tassi) for k in zero}
            parti[nome_serie(gruppo, v)] = {
                "gruppo": gruppo, "variante": v, "giorni": giorni, "prima": prima, "out": out, "zero": zero, "g": g,
                "spy": sui_giorni(spy, [prima, *giorni])[0],
                **letture_del_gruppo(titoli, nel_gruppo, v, set(giorni), elenco_di)}
    return {"cal": cal, "cal_df": cal_df, "titoli": titoli, "simboli": simboli, "simboli_az": simboli_az, "elenchi": elenchi,
            "parti": parti, "mezzi": mezzi, "info_scarti": info_scarti, "senza_misura": senza_misura, "campione": campione}


def letture_del_gruppo(titoli: Mapping[str, dict], simboli: Iterable[str], v: str, giorni: set[date],
                       elenco_di: Callable[[date], Sequence[str]]) -> dict:
    """Le operazioni e gli eventi dei titoli nei giorni in cui sono nel gruppo, e i titolo-giorni dell'elenco senza candele."""
    pezzi, ev = [], []
    for s in simboli:
        for chiave, dove in ((v, pezzi), ("eventi " + v, ev)):
            x = titoli[s][chiave]
            if len(x):
                m = [g in giorni and s in elenco_di(g) for g in x["giorno"]]
                if any(m):
                    dove.append(x[m].assign(simbolo=s))
    ops = pd.concat(pezzi, ignore_index=True) if pezzi else pd.DataFrame(columns=[*COLONNE_OP, "simbolo"])
    ops["lordo"] = ops["verso"].astype(float) * (ops["p_out"].astype(float) / ops["p_in"].astype(float) - 1)
    eventi = pd.concat(ev, ignore_index=True) if ev else pd.DataFrame(columns=["giorno", "evento", "simbolo"])
    dentro = [(g, s) for g in sorted(giorni) for s in elenco_di(g)]
    vuoti = Counter(s for g, s in dentro if g not in titoli[s]["giorni"])
    return {"ops": ops, "eventi": Counter(eventi["evento"]), "titolo_giorni": len(dentro), "senza_candele": vuoti}


def esami(c: dict, tutte: Mapping[str, pd.Series], tassi: pd.Series) -> None:
    """L'esame da sola e quello della miscela di ogni parte, tutto oltre i contanti (le funzioni della prova 59)."""
    tutte_o = oltre(tutte, tassi)
    miscela = tutte["P025_miscela"]
    for p in c["parti"].values():
        p["e"] = esame_da_sola(p["g"], p["spy"], tutte_o, tassi, TRIMESTRI_DAL, CHIUSO_DAL)
        p["mi"] = esame_miscela(p["g"]["costi"], p["g"]["costi doppi"], miscela, p["spy"], tassi)


def serie_nuove(parti: Mapping[str, dict], miscela: pd.Series) -> dict[str, pd.Series]:
    """Le 8 serie della prova: le quattro parti (con i costi e i contanti al tasso) e le quattro miscele nuove (3/4 la miscela della
    prova 25, 1/4 la parte, sui giorni in comune)."""
    out = {}
    for nome, p in parti.items():
        gc = p["g"]["costi"]
        comuni = miscela.index.intersection(gc.index)
        out[nome] = gc
        out[nome + "_miscela"] = 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    return out


# --- i risultati -------------------------------------------------------------------------------------------------------------------------
def media_pb(v: Iterable[float]) -> str:
    v = np.asarray(list(v), dtype=float)
    if not len(v):
        return "nessuna"
    t = t_di(v)
    testo = f"{v.mean() / PB:+.2f} punti base"
    return testo + (f" (t per operazione {t:.2f})" if np.isfinite(t) else "") + f", vincenti {(v > 0).mean():.0%} su {len(v)}"


def t_per_giorno(ops: pd.DataFrame) -> str:
    """Il t sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti)."""
    if not len(ops):
        return ""
    m = ops.groupby("giorno")["lordo"].mean().to_numpy(float)
    t = t_di(m)
    return f"; t sulla media di ogni giorno **{t:.2f}** su {len(m)} giorni" if np.isfinite(t) else f"; su {len(m)} giorni"


def parti_di(ops: pd.DataFrame, chiave: str, ordine: Sequence | None = None) -> str:
    if not len(ops):
        return "—"
    x = ops.groupby(chiave)["lordo"].agg(["mean", "size"])
    chiavi = [k for k in ordine if k in x.index] if ordine is not None else list(x.index)
    return ", ".join(f"{k} {x.loc[k, 'mean'] / PB:+.2f} ({int(x.loc[k, 'size'])})" for k in chiavi)


def tabella(p: dict) -> list[str]:
    e, g, sp = p["e"], p["g"], p["spy"]
    go, ast, gc = e["go"], e["ast"], g["costi"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    return ["| | La strategia | Tenere lo SPY |", "|---|---|---|",
            f"| Giorni | {len(gc)} ({gc.index.min()} → {gc.index.max()}; in contanti alla chiusura del {p['prima']}) | {len(sp)} |",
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
             f"contanti a zero | {sr(gc):.2f} / {sr(g['senza costi']):.2f} / {sr(g['costi doppi']):.2f}; {sr(p['zero']['costi']):.2f} | "
             f"{sr(sp):.2f} |"),
            f"| Volatilità annua | {gc.std(ddof=1) * np.sqrt(252):.1%} | {sp.std(ddof=1) * np.sqrt(252):.1%} |",
            f"| Perdita massima dal picco | {dd(gc):.1%} | {dd(sp):.1%} |",
            f"| Correlazione con lo SPY (rendimenti con i costi) | {correlazione(gc, sp):.2f} | — |",
            (f"| Anno per anno | {' '.join(f'{y}: {x:+.1%}' for y, x in anni.items())} | "
             f"{' '.join(f'{y}: {x:+.1%}' for y, x in anni_spy.items())} |"),
            f"| **Esito da sola** | **{esito(e['passa'])}** | |"]


def righe_letture(p: dict, tassi: pd.Series) -> list[str]:
    ops, gc, sp = p["ops"], p["g"]["costi"], p["spy"]
    nd = len(p["giorni"])
    soldi = p["out"]["costi"]["soldi"]
    costi_tot = soldi["commissioni"] + soldi["scarto e slittamento"]
    sotto = float(p["out"]["senza costi"]["valori"].iloc[-1] - p["out"]["costi"]["valori"].iloc[-1])
    motivi = Counter(ops["motivo"])
    all_asta = int((ops["asta"].astype(bool) & (ops["motivo"] != MOTIVI[2])).sum()) if len(ops) else 0
    fuori = pd.Series(p["out"]["costi"]["fuori"], dtype=float)
    anni = parti_di(ops.assign(anno=[g.year for g in ops["giorno"]]), "anno") if len(ops) else "—"
    righe = [
        (f"* **Le operazioni**: {len(ops)} in {nd} giorni di borsa ({len(ops) / max(nd, 1):.1f} al giorno nel gruppo, "
         f"{len(ops) / max(p['titolo_giorni'], 1):.2f} per titolo e giorno); durata media {ops['minuti'].astype(float).mean():.0f} minuti."
         if len(ops) else "* **Le operazioni**: nessuna."),
        (f"* **Il guadagno di un'operazione prima dei costi**: **{media_pb(ops['lordo'])}**{t_per_giorno(ops)}; mediana "
         f"{np.median(ops['lordo'].to_numpy(float)) / PB:+.2f} punti base." if len(ops) else "* **Il guadagno prima dei costi**: —."),
        (f"* **Comprate contro vendute** (prima dei costi): comprate {media_pb(ops.loc[ops['verso'] > 0, 'lordo'])}"
         f"{t_per_giorno(ops.loc[ops['verso'] > 0])}; vendute {media_pb(ops.loc[ops['verso'] < 0, 'lordo'])}"
         f"{t_per_giorno(ops.loc[ops['verso'] < 0])}."),
        f"* **Ogni titolo a sé** (punti base prima dei costi, operazioni): {parti_di(ops, 'simbolo')}.",
        f"* **Per anno** (punti base prima dei costi, operazioni): {anni}.",
        f"* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): {parti_di(ops, 'fascia', FASCE)}.",
        ("* **Le uscite**: " + ", ".join(f"{m} {motivi.get(m, 0)}" for m in MOTIVI)
         + f" (delle uscite sulla media o all'incrocio, {all_asta} eseguite all'asta perché nella seduta non c'era il minuto dopo)."),
        ("* **Gli eventi contati**: " + (", ".join(f"{k} {p['eventi'].get(k, 0)}" for k in EVENTI)) + "."),
    ]
    if p["gruppo"] == "azioni":
        vuoti = p["senza_candele"]
        righe.append(f"* **Titolo-giorni dell'elenco senza candele** (la parte resta in contanti): {sum(vuoti.values())} su "
                     f"{p['titolo_giorni']}" + (": " + ", ".join(f"{s} {n}" for s, n in vuoti.most_common()) if vuoti else "") + ".")
    righe += [
        (f"* **I costi pagati** (con i costi): commissioni {soldi['commissioni']:,.0f} dollari, scarto e slittamento "
         f"{soldi['scarto e slittamento']:,.0f}, su {soldi['scambiato']:,.0f} dollari scambiati (**{costi_tot / max(soldi['scambiato'], 1) / PB:.2f} "
         f"punti base per lato** in media); il conto finisce {sotto:,.0f} dollari sotto quello senza costi."),
        (f"* **I contanti al tasso**: la parte del periodo senza posizione in media il {fuori.mean():.1%}; guadagno totale con i costi "
         f"{tot(gc):+.1%} contro {tot(p['zero']['costi']):+.1%} con i contanti a zero."),
    ]
    so = oltre_i_contanti(sp, tassi)
    for nome, anno in (("Il 2020", 2020), ("Il 2022", 2022)):
        x, s = negli_anni(gc, {anno}), negli_anni(sp, {anno})
        if len(x) > 2:
            righe.append(f"* **{nome}**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(oltre_i_contanti(x, tassi)):.2f}, perdita "
                         f"massima {dd(x):.1%}), lo SPY {tot(s):+.1%} ({sr(negli_anni(so, {anno})):.2f}).")
        else:
            righe.append(f"* **{nome}**: non c'è nel periodo.")
    return righe


def righe_dei_dati(c: dict) -> list[str]:
    cal, cal_df, titoli = c["cal"], c["cal_df"], c["titoli"]
    anticipate = sum(1 for g in cal if pd.Timestamp(cal_df.loc[g, "chiusura"]).tz_convert(NY).time() != time(16, 0))
    info = c["info_scarti"]

    def fonte(s: str) -> str:
        f = titoli[s]["fonte"]
        if not f:
            return "nessun minuto"
        gruppi = Counter(f.values())
        return "/".join(f"{k} {n} anni" for k, n in gruppi.items())
    fraz = [f"{s} {d} ({r:g})" for s in c["simboli"] for d, r in titoli[s]["frazionamenti"]]
    return [
        (f"* **Il calendario di Alpaca**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]}, di cui {anticipate} chiusure anticipate "
         "(70 candele)."),
        ("* **Le barre al minuto** (giorni con candele; giorni con meno candele della seduta per blocchi senza minuti; la fonte): "
         + "; ".join(f"{s} {len(titoli[s]['giorni'])}, {titoli[s]['incompleti']}, {fonte(s)}" for s in c["simboli"]) + "."),
        "* **I frazionamenti** (la EMA riscalata): " + (", ".join(fraz) or "nessuno") + ".",
        (f"* **Lo scarto** (metà per lato, punti base): SPY {c['mezzi']['SPY'] / PB:.3f} e QQQ {c['mezzi']['QQQ'] / PB:.3f} (le prove 1 e "
         "2); " + ", ".join(f"{s} {c['mezzi'][s] / PB:.3f} (mediana dello scarto intero {info[s][1] / PB:.2f} su {info[s][0]} fotografie"
                             + (", sotto 20: 1 punto base" if info[s][0] < MINIMO_FOTOGRAFIE else "") + ")" for s in MISURARE)
         + f" ({len(c['campione'])} primi giorni dei trimestri); le azioni: "
         + ", ".join(f"{s} {c['mezzi'][s] / PB:.2f}" for s in c["simboli_az"])
         + (f". **Senza misura** (la più alta): {', '.join(c['senza_misura'])}." if c["senza_misura"] else ".")),
        (f"* **Le 10 di allora**: {len(c['elenchi'])} mesi dal {min(c['elenchi'])} al {max(c['elenchi'])}, {len(c['simboli_az'])} titoli "
         "diversi."),
    ]


def riga_sintesi(nome: str, p: dict) -> str:
    e, mi = p["e"], p["mi"]
    return (f"| {nome} | {sr(e['go']['costi']):.2f} | {sr(e['spy_o']):.2f} | {e['ast']['sharpe_corretto']:.2f} | "
            f"{sr(e['go']['costi doppi']):.2f} | {e['quota']:.0%} | **{esito(e['passa'])}** | "
            f"{mi['corr']:.2f} / {mi['t_parte']:.2f} / {mi['vinte']:.0%} | **{esito(mi['entra'])}** |")


def titolo_parte(p: dict) -> str:
    return f"{GRUPPI[p['gruppo']]}, variante {p['variante']} ({VARIANTI[p['variante']]})"


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    parti, tassi = c["parti"], c["tassi"]
    blocchi, letture = [], []
    for nome, p in parti.items():
        blocchi += [f"### {nome} — {titolo_parte(p)}", "", *tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"]), "",
                    riga_miscela(p["mi"]), ""]
        letture += [f"### {nome} — {titolo_parte(p)}", "", *righe_letture(p, tassi), ""]
    passa = [n for n, p in parti.items() if p["e"]["passa"] or p["mi"]["entra"]]
    return [
        "# Prova 68 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p068` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         "`P068_ema9_vwap_3_minuti.md` (committate prima). Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip»), le "
         f"azioni societarie e le quotazioni per lo scarto di IWM e DIA da Alpaca; {c['fonte_tassi']} (i contanti al tasso nelle ore senza "
         "posizione, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i "
         f"contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate "
         "prima del lancio più le 8 della prova)."), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## In breve", "",
        ("| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / "
         "campionamenti | Miscela |"), "|---|---|---|---|---|---|---|---|---|",
        *(riga_sintesi(n, p) for n, p in parti.items()), "",
        "## L'esame da sola e quello della miscela", "", *blocchi,
        "## Da leggere accanto (non cambiano l'esito)", "", *letture,
        "## Esito", "",
        *(f"* **{n}** ({titolo_parte(p)}): da sola {esito(p['e']['passa'])}; miscela "
          f"{'entra (prima il revisore)' if p['mi']['entra'] else 'non entra'}." for n, p in parti.items()), "",
        (f"Passano un esame: {', '.join(passa)}. Prima il revisore separato; il periodo chiuso non c'è (le regole: la famiglia della prova "
         "2 l'ha già usato): la conferma verrebbe solo dai giorni in avanti e dalle opzioni vere dal 2024." if passa else
         "Nessuna delle quattro serie passa un esame."), "",
        "Nel conto: 8 prove (2 gruppi × 2 varianti, ciascuna da sola e per la miscela)."]


def main(finta: bool = False):
    if not finta:
        _INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith("P068_")}
    nuove = serie_nuove(c["parti"], prima["P025_miscela"])
    if finta:                                                  # nella prova locale niente si scrive: le 8 serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    esami(c, tutte, tassi)
    corto = [f"{n}: Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}), corretto "
             f"{p['e']['ast']['sharpe_corretto']:.2f}, doppi {sr(p['e']['go']['costi doppi']):.2f}, trimestri {p['e']['quota']:.0%} → "
             f"{esito(p['e']['passa'])}; miscela corr {p['mi']['corr']:.2f}, t {p['mi']['t_parte']:.2f}, {p['mi']['vinte']:.0%} → "
             f"{esito(p['mi']['entra'])}; {len(p['ops'])} operazioni, prima dei costi {p['ops']['lordo'].mean() / PB:+.2f} pb"
             for n, p in c["parti"].items()]
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
