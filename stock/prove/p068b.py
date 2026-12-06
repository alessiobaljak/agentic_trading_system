"""Prova 68b — la strategia del video (la media esponenziale a 9 contro il VWAP sulle candele da 3 minuti) su Morgan Stanley (MS), con
tutto il conto: il 2016-2024 decide; il periodo del video (2 gennaio 2025 - 27 febbraio 2026, aperto solo per MS per decisione del
proprietario del 6 dicembre 2026) e i giorni nuovi dal 1° ottobre 2026 si leggono e basta (`P068b_video_su_ms.md`, regole scritte e
committate prima del calcolo).

    python -m stock.prove.p068b            # DTB3 di FRED, calendario, barre e quotazioni di Alpaca: gira su GitHub (azioni-ricerca, prova=p068b)
    python -m stock.prove.p068b --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Il calcolo è quello della prova 68, con le sue funzioni importate (`p068.py`): le candele, la EMA, il VWAP, le operazioni delle varianti
A e B, il conto, i costi, lo scarto misurato, i contanti al tasso, l'esame da sola e quello della miscela, le letture. Qui in più: i
**tagli dei periodi** con i loro controlli (il periodo chiuso fuori dal periodo del video non si guarda), il conto operazione per
operazione con i 10'000 dollari del video, i numeri del video alla maniera di TradingView, il VWAP su (massimo + minimo + chiusura)/3 e la
leva che servirebbe per il +200,1% del video. Tutti i prezzi restano fuori dal repository: per il 2016-2024 gli archivi della prova 68,
per il 2025-2026 archivi nuovi (`<cartella dati>/MS/p068b_*`, `<cartella dati>/SPY/p068b_*`).
"""
from __future__ import annotations

import math
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, fields, replace
from datetime import UTC, date, datetime, time, timedelta

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli
from stock.prove import p068
from stock.prove.p001 import IB_FISSO, PB, QUI, carica_serie, salva_serie
from stock.prove.p003 import scarti_misurati
from stock.prove.p027 import aspetta_fuori_dagli_ordini, scarica
from stock.prove.p035 import sr, tot
from stock.prove.p059 import esito, sui_giorni
from stock.prove.p063 import riga_miscela
from stock.prove.riesame_contanti import oltre_i_contanti
from stock.simulatore import confronti
from stock.simulatore.costi import Costi

NY = p068.NY
SIMBOLO = "MS"
SIMBOLI = ("SPY", SIMBOLO)
VARIANTI = p068.VARIANTI
VWAP = {"ohlc4": "(apertura + massimo + minimo + chiusura)/4", "hlc3": "(massimo + minimo + chiusura)/3"}
PREFISSO = "P068b_"
CAPITALE_VIDEO = 10_000.0                     # il conto del video (+20'010 dollari netti per +200,1%)
DATI_DAL, FINO = p068.DATI_DAL, p068.FINO      # il 2016-2024: decide
DECIDE_DAL = date(2016, 2, 1)
CHIUSO_DAL, CHIUSO_AL = date(2025, 1, 1), date(2026, 9, 30)          # il periodo chiuso (`METODO.md`, sezione 4)
VIDEO_DAL, VIDEO_AL = date(2025, 1, 2), date(2026, 2, 27)            # la sola parte del periodo chiuso che si apre, solo per MS
TRATTO_DAL, TRATTO_AL = date(2025, 5, 28), date(2025, 10, 15)        # le due date leggibili sull'asse del video
RISCALDAMENTO_DAL = date(2024, 12, 1)         # vedi AMBIGUITA: la EMA del periodo del video parte dalle candele di dicembre 2024
NUOVI_DAL = date(2026, 10, 1)
MARGINE = timedelta(hours=1)                  # vedi AMBIGUITA: una seduta è chiusa un'ora dopo la chiusura del calendario
TASSO_TRADINGVIEW = 0.02                      # il tasso senza rischio di TradingView di serie (2% l'anno)
OBIETTIVO_LEVA = 2.001                        # il +200,1% del video
VIDEO = {"guadagno": 2.001, "netto": 20_010.0, "operazioni": 174, "vincenti": 0.558, "sharpe": 1.80, "perdita": -0.222, "pf": 2.17,
         "vincita_media": 382.0, "perdita_media": 221.0, "commissioni": 522.0}
TIPI_GIORNO = {"video": "p068b_1Day_video", "nuovi": "p068b_1Day_nuovi_{fine}"}
TIPI_AZIONI = {"video": "azioni_p068b_video", "nuovi": "azioni_p068b_nuovi_{fine}"}     # «azioni…»: l'archivio le legge come tali
TIPI_MINUTI = {"video": "p068b_1Min_video_{anno}", "nuovi": "p068b_1Min_nuovi_{fine}"}
TIPI_VIETATI = {"1Day_raw", "1Day_split", "1Day_all", "1Min_raw", "azioni", "1Day_raw_chiuso", "azioni_chiuso", "1Min_raw_chiuso",
                "1Day_raw_nuovi", "azioni_nuovi", "1Min_raw_nuovi"}    # gli archivi di altre prove, anche del periodo chiuso (`m075.py`)
assert not {*TIPI_GIORNO.values(), *TIPI_AZIONI.values(), *TIPI_MINUTI.values()} & TIPI_VIETATI
COLONNE_MINUTI = ["open", "high", "low", "close", "volume"]
FINE_FINTA = date(2026, 12, 4)
ADESSO_FINTO = datetime(2026, 12, 5, 12, 0, tzinfo=UTC)
RISULTATI = QUI / "P068b_risultati.md"
COLONNE_CONTO = ["giorno", "verso", "p_in", "p_out", "prima", "azioni", "lordo", "commissioni", "scarto", "netto", "r", "dopo"]
TOLLERANZA_GIORNI = 2                         # vedi AMBIGUITA: i giorni del calendario senza dati che un periodo tollera
DIVIDENDI_ATTESI = {"MS": 5, "SPY": 4}        # vedi AMBIGUITA: gli stacchi del periodo del video, almeno questi

AMBIGUITA = [
    ("* **Valgono tutte le scelte della prova 68** (`p068.AMBIGUITA`, ristampate più sotto), con un titolo solo: MS è **una parte sola** "
     "(`p068.conto` con una parte), ogni ingresso compra o vende allo scoperto il **98% del conto del momento**, in azioni frazionarie; "
     "100'000 dollari nel 2016-2024, **10'000 dollari** nel periodo del video e nei giorni nuovi. Per il conto da 10'000 dollari (le "
     "commissioni minime di 1 dollaro pesano di più) il conto si rifà operazione per operazione con gli stessi passi e gli stessi costi "
     "di `p068.conto` (`conto_operazioni`, uguale a `p068.conto` con 100'000 dollari: lo controllano i test)."),
    ("* **Lo scarto di MS**: le misure della prova 23 non lo hanno (`ESITO_CONTROLLI_UNIVERSO.md`; se lo avessero, si userebbe quello); "
     "si misura come IWM e DIA nella prova 68 (`p068.scarti_veri`: il primo giorno di borsa di ogni trimestre dal 2016 al 2024, finestre "
     "di 5 minuti alle 10:00, 12:30 e 15:30, la mediana, metà per lato; sotto 20 fotografie 1 punto base). Lo stesso scarto vale nel "
     "periodo del video e nei giorni nuovi (non si misura di nuovo: le quotazioni del 2025-2026 non si chiedono)."),
    ("* **Dove parte la EMA**: nel 2016-2024 dalla prima candela del 2016, decisioni dal 1° febbraio 2016 (come la prova 68). Nel periodo "
     "del video la EMA continua dalle candele di **dicembre 2024** (dati del 2016-2024, che si possono guardare), come su un grafico con "
     "la storia; le decisioni dal 2 gennaio 2025. Nei giorni nuovi i giorni prima del 1° ottobre 2026 sono nel periodo chiuso che non "
     "si guarda: la EMA parte dalla **prima candela del 1° ottobre** e le decisioni dal 1° ottobre (la regola dice «dal 1° ottobre»); il "
     "peso della prima chiusura scende sotto l'1% dopo 21 candele, circa un'ora del primo giorno."),
    ("* **I tagli** (controllati nel codice, `taglia_*` e `controlla_date`): il 2016-2024 usa solo dati dal 1° gennaio 2016 al 31 "
     "dicembre 2024 e si calcola prima di chiedere qualsiasi dato del 2025-2026; il periodo del video solo dati dal 1° dicembre 2024 al 27 "
     "febbraio 2026 (il calendario, le barre al giorno e al minuto e le azioni societarie si chiedono solo per il 2 gennaio 2025 - 27 "
     "febbraio 2026; dicembre 2024 viene dall'archivio della ricerca); i giorni nuovi solo dati dal 1° ottobre 2026. Ogni pezzo letto si "
     "taglia appena arriva; poi si controllano i giorni delle candele, delle operazioni e dei rendimenti di ogni periodo, e che **nessun "
     "giorno dal 28 febbraio al 30 settembre 2026** (né il 1° gennaio 2025) entri: se uno entrasse, ci si ferma senza scrivere niente. "
     "**Le azioni societarie del periodo del video si chiedono solo fino al 27 febbraio 2026**, senza i 120 giorni dopo la fine che "
     "`alpaca.azioni_societarie_di_piu` aggiunge di serie (arriverebbero al 28 giugno 2026, nel periodo chiuso: la richiesta stessa "
     "non si fa). Alpaca le filtra sulla data di pagamento; i dividendi staccati nel periodo del video si pagano entro metà febbraio "
     "2026 (lo SPY stacca a dicembre 2025 e paga a fine gennaio, MS stacca a fine gennaio 2026 e paga a metà febbraio): il programma "
     "controlla che ci siano almeno **5 stacchi di MS** (fine gennaio, aprile, luglio e ottobre 2025, fine gennaio 2026) e **4 dello "
     "SPY** (marzo, giugno, settembre e dicembre 2025); se ne manca uno ci si ferma senza scrivere niente. Nei giorni nuovi si chiedono "
     "come di serie (fino a 120 giorni dopo la fine, non oltre il giorno del calcolo: niente del periodo chiuso). La funzione tiene solo "
     "le date di stacco fino alla fine e il programma lo ricontrolla."),
    ("* **I numeri del video, alla maniera di TradingView** (il conto da 10'000 dollari, **senza i contanti al tasso**: TradingView non li "
     "paga): guadagno e netto dal conto finale; un'operazione è **vincente se chiude sopra zero dopo tutti i costi**; guadagni diviso "
     "perdite è la somma dei netti positivi diviso quella dei negativi; vincita e perdita media in dollari sulle vincenti e sulle perdenti; "
     "le **commissioni** sono quelle di Interactive Brokers «fisso» (il video non dice le sue); scarto e slittamento si scrivono a parte. "
     "Accanto, la versione con i contanti al tasso, come la prova 68."),
    ("* **Lo Sharpe del video** (il video non dice come lo conta): due letture. **Annuo sui rendimenti di ogni giorno** (come le prove, "
     "`p035.sr`) e **alla TradingView**: (media dei rendimenti mensili − 2%/12) / deviazione standard dei rendimenti mensili (campione), "
     "non annualizzato; i mesi dal conto alla fine di ogni mese di calendario, il primo dal capitale iniziale. La formula viene dalla "
     "descrizione dell'aiuto di TradingView (MR, RFR del 2% l'anno, SD dei mesi), non da un controllo sul suo codice."),
    ("* **La perdita massima**: sul conto alla chiusura di **ogni candela da 3 minuti con la posizione aperta** (il guadagno non ancora "
     "incassato, l'ingresso già pagato) e dopo ogni operazione, dal capitale iniziale: la lettura meno favorevole, vicina a quella di "
     "TradingView sulle candele del grafico. Accanto, solo sulle operazioni chiuse."),
    ("* **Il tratto dal 28 maggio al 15 ottobre 2025**: un conto nuovo da 10'000 dollari in contanti alla chiusura del giorno di borsa "
     "prima, con le stesse operazioni del periodo del video in quei giorni (la EMA continua)."),
    ("* **Tenere MS e lo SPY**: le chiusure della barra al giorno con i dividendi (MS: `controlli.rettifica` con le azioni societarie di "
     "Alpaca; lo SPY: `p068.spy_rettificato`) su 10'000 dollari, dalla chiusura del giorno di borsa prima (nel periodo del video il 31 "
     "dicembre 2024). **Nei giorni nuovi dall'apertura del 1° ottobre** (il primo giorno chiusura diviso apertura della barra al giorno): "
     "la chiusura del 30 settembre è nel periodo chiuso. La perdita massima del tenere è sulle chiusure dei giorni."),
    ("* **I contanti al tasso** nel periodo del video come la prova 68 (il DTB3 del giorno prima; si usano solo i valori fino al 27 "
     "febbraio 2026). **Nei giorni nuovi** si usa solo il DTB3 dal 1° ottobre 2026: il primo giorno non rende i contanti (il DTB3 del 30 "
     "settembre è nel periodo chiuso: la lettura meno favorevole); il conto parte il 30 settembre solo come data, per contare i giorni. "
     "Nell'esame del 2016-2024, come la prova 68, tutto il DTB3 di FRED (le serie `_chiuso` di altre prove già salvate nel conto "
     "dell'asticella usano i loro giorni)."),
    ("* **L'ultima seduta chiusa** dei giorni nuovi: l'ultima del calendario di Alpaca con la chiusura almeno un'ora prima del calcolo "
     "(la barra al giorno con l'asta e i 16 minuti di ritardo del piano gratuito)."),
    ("* **La leva che servirebbe** (solo un conto): con le operazioni del periodo del video (senza i contanti), il rendimento di ogni "
     "operazione sul conto moltiplicato per una leva L (anche i costi: in realtà il minimo di 1 dollaro delle commissioni non cresce); la "
     "L più piccola con il prodotto di (1 + L × rendimento) − 1 ≥ +200,1%. Se nessuna L ci arriva, la L che dà il massimo e quel massimo "
     "(oltre, le perdite mangiano il conto). La leva è in volte la posizione senza leva (che è il 98% del conto); accanto il conto "
     "semplice 200,1% diviso il guadagno senza leva."),
    ("* **Il VWAP su (massimo + minimo + chiusura)/3**: le stesse candele e la stessa EMA, cambia solo il VWAP (`p068.vwap_della_seduta` "
     "con l'apertura sostituita da (H+L+C)/3: (H+L+C)/3 + H + L + C, diviso 4, è (H+L+C)/3). Si legge nei tre periodi; non entra "
     "nell'esame, nell'asticella e nelle serie salvate."),
    ("* **L'esame del 2016-2024** è quello della prova 68 (`p068.esami`): le serie `P068b_MS_A` e `P068b_MS_B` (con i costi e i "
     "contanti al tasso) e le loro miscele (3/4 la miscela della prova 25, 1/4 la parte); l'asticella usa le serie salvate prima del "
     "lancio (senza le `P068b_` di un lancio di prima) più le 4 della prova. Le serie del periodo del video e dei giorni nuovi non si "
     "salvano."),
    ("* **Il conto che arriva a zero o sotto** (con i costi, soprattutto doppi: le commissioni sulle azioni arrotondate per eccesso e lo "
     "scarto su un conto che scende) **si chiude**: quel giorno rendimento −100% (anche con i contanti al tasso), poi 0 ogni giorno, "
     "senza operazioni né contanti; il valore resta zero. Senza la chiusura (`p068.conto` com'è, e la prova 68, i cui risultati non "
     "cambiano) il conto negativo andava avanti: le azioni diventavano negative, `p068.costo` dava zero e il verso si girava due volte, "
     "così **dal giorno dopo i rendimenti erano esattamente quelli senza costi**, e il giorno dell'azzeramento sotto il −100%. La "
     "chiusura vale per le serie salvate, l'esame, l'asticella, le letture e il conto da 10'000 dollari (lì l'operazione che azzera il "
     "conto perde tutto il conto e non di più, la curva della perdita massima non scende sotto zero e le operazioni dopo non si fanno; "
     "lo Sharpe alla TradingView conta 0 i mesi dopo). **Con i costi doppi a zero la condizione 3 dell'esame da sola e quella dei costi "
     "doppi della miscela non passano** (il conto con i costi doppi non è sopra zero) e i risultati lo dicono."),
    ("* **I dati completi** (prima di salvare le serie e di scrivere i risultati, in tutti e tre i periodi): ci si ferma senza scrivere "
     "niente se la barra al giorno di MS, quella dello SPY o le candele di MS mancano in **più di 2 giorni** del calendario del periodo "
     "(ciascuna). Fino a 2 valgono le regole della prova 68 (senza la barra al giorno l'asta è la chiusura dell'ultimo minuto, e si "
     "conta; un giorno senza candele resta in contanti): sono i buchi di un giorno che una fonte può avere; di più è un errore della "
     "fonte (per esempio una risposta senza errori ma vuota). Nella prova 68 i titoli grandi avevano le candele in tutti i 2264 giorni. "
     "Il calendario del periodo del video deve andare dal 2 gennaio 2025 al 27 febbraio 2026 e quello dei giorni nuovi cominciare il 1° "
     "ottobre 2026. Un archivio di minuti appena scaricato senza barre, o con più di 2 giorni del calendario senza barre, non si salva: "
     "ci si ferma e il lavoro dopo lo richiede."),
]


# --- i periodi e i tagli (senza rete) ----------------------------------------------------------------------------------------------------
def vietato(d: date) -> bool:
    """Un giorno del periodo chiuso fuori dal periodo del video: non si guarda."""
    return CHIUSO_DAL <= d <= CHIUSO_AL and not VIDEO_DAL <= d <= VIDEO_AL


def _giorni_d(indice) -> np.ndarray:
    """I giorni di New York (datetime64[D]) di un indice di tempi con il fuso."""
    return pd.DatetimeIndex(indice).tz_convert(NY).tz_localize(None).to_numpy().astype("datetime64[D]")


def taglia_ny(df: pd.DataFrame | None, dal: date, al: date) -> pd.DataFrame | None:
    """Le barre (al giorno o al minuto) con il giorno di New York dal `dal` all'`al` compresi."""
    if df is None or df.empty:
        return df
    d = _giorni_d(df.index)
    return df[(d >= np.datetime64(dal, "D")) & (d <= np.datetime64(al, "D"))]


def taglia_azioni(az: pd.DataFrame | None, dal: date, al: date) -> pd.DataFrame | None:
    if az is None or az.empty:
        return az
    return az[[dal <= pd.Timestamp(d).date() <= al for d in az["data"]]]


def taglia_calendario(cal_df: pd.DataFrame, dal: date, al: date) -> pd.DataFrame:
    return cal_df[[dal <= g <= al for g in cal_df.index]].sort_index()


def giorni_ny(df: pd.DataFrame | None) -> list[date]:
    if df is None or df.empty:
        return []
    return list(np.unique(_giorni_d(df.index)).astype(object))


def _come_data(g) -> date:
    return g if isinstance(g, date) and not isinstance(g, datetime) else pd.Timestamp(g).date()


def controlla_date(giorni: Iterable, dal: date, al: date, cosa: str) -> None:
    """Il controllo dei tagli: ogni giorno dal `dal` all'`al` e nessuno nel periodo chiuso che non si guarda; se no ci si ferma."""
    fuori = sorted({g for g in map(_come_data, giorni) if not dal <= g <= al or vietato(g)})
    if fuori:
        raise SystemExit(f"prova 68b fermata: {cosa}: {len(fuori)} giorni fuori dal {dal} - {al} o nel periodo chiuso che non si "
                         f"guarda (il primo {fuori[0]}). Un taglio non ha funzionato: niente si scrive.")


def controlla_completi(cal: Iterable, barre: Mapping[str, pd.DataFrame | None], giorni_candele: Iterable, cosa: str) -> None:
    """I dati di un periodo completi (vedi AMBIGUITA): la barra al giorno di MS e dello SPY e le candele di MS in ogni giorno del
    calendario `cal`, salvo al più `TOLLERANZA_GIORNI` giorni ciascuna; se no ci si ferma senza scrivere niente."""
    cal = {_come_data(g) for g in cal}
    mancano = {f"la barra al giorno di {s}": cal - set(giorni_ny(barre.get(s))) for s in SIMBOLI}
    mancano[f"le candele di {SIMBOLO}"] = cal - {_come_data(g) for g in giorni_candele}
    troppi = {k: sorted(v) for k, v in mancano.items() if len(v) > TOLLERANZA_GIORNI}
    if troppi:
        raise SystemExit(f"prova 68b fermata: dati incompleti {cosa}: " + "; ".join(
            f"senza {k} {len(v)} dei {len(cal)} giorni del calendario (il primo {v[0]})" for k, v in troppi.items())
            + f" (se ne tollerano {TOLLERANZA_GIORNI}). La fonte non ha dato tutto: niente si scrive.")


def sezione(cd: p068.Candele, dal: date, al: date) -> p068.Candele:
    """Le candele dei giorni dal `dal` all'`al` compresi."""
    m = (cd.giorno >= np.datetime64(dal, "D")) & (cd.giorno <= np.datetime64(al, "D"))
    return p068.Candele(**{f.name: (None if getattr(cd, f.name) is None else getattr(cd, f.name)[m]) for f in fields(p068.Candele)})


# --- il secondo VWAP (senza rete) --------------------------------------------------------------------------------------------------------
def vwap_hlc3(cd: p068.Candele) -> np.ndarray:
    """Il VWAP della seduta con (massimo + minimo + chiusura)/3: `p068.vwap_della_seduta` con l'apertura sostituita da (H+L+C)/3."""
    tipico = (cd.h + cd.l + cd.c) / 3
    return p068.vwap_della_seduta(cd.giorno, tipico, cd.h, cd.l, cd.c, cd.v)


def con_vwap(cd: p068.Candele, quale: str) -> p068.Candele:
    return cd if quale == "ohlc4" else replace(cd, vwap=vwap_hlc3(cd))


def operazioni_di(cd: p068.Candele, asta: Mapping[date, float], dal: date) -> dict[tuple[str, str], tuple[pd.DataFrame, pd.DataFrame]]:
    """Le operazioni e gli eventi delle due varianti con i due VWAP (`p068.operazioni`), dal giorno `dal`."""
    out = {}
    for w in VWAP:
        x = con_vwap(cd, w)
        for v in VARIANTI:
            out[(w, v)] = p068.operazioni(x, asta, v, dal)
    return out


# --- lo scarto di MS ---------------------------------------------------------------------------------------------------------------------
def mezzo_scarto_ms(foto: Sequence[float], misurati: Mapping[str, float]) -> tuple[float, str]:
    """Metà dello scarto di MS: la misura della prova 23 se c'è, se no la mediana delle fotografie (come IWM e DIA nella prova 68), 1
    punto base sotto 20 fotografie."""
    if SIMBOLO in misurati:
        return misurati[SIMBOLO] / 2, f"la misura della prova 23 ({misurati[SIMBOLO] / PB:.2f} punti base di scarto intero)"
    v = np.array([x for x in foto if x is not None and np.isfinite(x)], dtype=float)
    if len(v) >= p068.MINIMO_FOTOGRAFIE:
        return float(np.median(v)) / 2, (f"misurato come IWM e DIA nella prova 68: mediana dello scarto intero {np.median(v) / PB:.2f} "
                                          f"punti base su {len(v)} fotografie")
    return p068.MEZZO_SCARTO_NON_MISURATO, f"sotto 20 fotografie ({len(v)}): 1 punto base"


# --- il conto che arriva a zero (senza rete) ---------------------------------------------------------------------------------------------
def chiudi(r: pd.Series, giorno: date | None) -> pd.Series:
    """I rendimenti di un conto chiuso il `giorno` (vedi AMBIGUITA): quel giorno −100%, poi 0."""
    if giorno is None or not len(r):
        return r
    r = r.copy()
    r.loc[np.array([g == giorno for g in r.index])] = -1.0
    r.loc[np.array([g > giorno for g in r.index])] = 0.0
    return r


def chiudi_a_zero(x: dict) -> dict:
    """Un conto di `p068.conto` chiuso il primo giorno con il valore a zero o sotto (vedi AMBIGUITA): `p068.conto` non si ferma (con il
    conto negativo le azioni sono negative, `p068.costo` dà zero e dal giorno dopo i rendimenti sono quelli senza costi). Da quel giorno
    il valore è zero, i rendimenti −100% e poi 0, la parte senza posizione 1; `chiuso` è il giorno (None se il conto resta sopra zero)."""
    val = x["valori"]
    v = val.to_numpy(float)
    if not (v <= 0).any():
        return {**x, "chiuso": None}
    giorno = val.index[int(np.argmax(v <= 0))]
    return {**x, "valori": val.where(np.array([g < giorno for g in val.index]), 0.0), "rendimenti": chiudi(x["rendimenti"], giorno),
            "fuori": {g: (1.0 if g > giorno else f) for g, f in x["fuori"].items()}, "chiuso": giorno}


# --- il conto operazione per operazione, i numeri del video (senza rete) -----------------------------------------------------------------
def conto_operazioni(ops: pd.DataFrame, giorni: Sequence[date], prima: date, c: Costi, capitale: float,
                     cd: p068.Candele | None = None) -> dict:
    """Il conto di MS solo, con gli stessi passi di `p068.conto` con una parte (ogni ingresso il 98% del conto del momento, i costi di
    ogni ordine con `p068.costo`), dal `capitale` in contanti alla chiusura di `prima`; in più ogni operazione con il suo netto e, con le
    candele `cd`, il conto alla chiusura di ogni candela con la posizione aperta (`curva`, per la perdita massima). Un'operazione che
    porta il conto a zero o sotto lo chiude (vedi AMBIGUITA): perde tutto il conto, e dopo non si fa più niente (`chiuso`, il giorno)."""
    per: dict[date, list] = {}
    if len(ops):
        for r in ops.itertuples(index=False):
            per.setdefault(r.giorno, []).append(r)
    tc = cd.apertura + (cd.k + 1) * p068.MINUTI * 60 * 10**9 if cd is not None and len(cd) else None    # la fine di ogni candela
    v, valori, fuori, curva, righe = capitale, {prima: capitale}, {}, [capitale], []
    soldi = {"commissioni": 0.0, "scarto e slittamento": 0.0, "scambiato": 0.0}
    giorno_prima, chiuso = prima, None
    for d in giorni:
        minuti = 0.0
        for r in (per.get(d, ()) if chiuso is None else ()):
            q = p068.QUOTA * v / r.p_in
            s_in, s_out = dict.fromkeys(soldi, 0.0), dict.fromkeys(soldi, 0.0)
            ci, co = p068.costo(q, r.p_in, c, s_in), p068.costo(q, r.p_out, c, s_out)
            lordo = r.verso * q * (r.p_out - r.p_in)
            if tc is not None:
                i0, i1 = np.searchsorted(tc, r.t_in, "right"), np.searchsorted(tc, r.t_out, "right")
                curva.extend((v - ci + r.verso * q * (cd.c[i0:i1] - r.p_in)).tolist())
            netto = lordo - ci - co
            if v + netto <= 0:                          # il conto si chiude: l'operazione perde tutto il conto, non di più
                netto, chiuso = -v, d
            righe.append((d, int(r.verso), float(r.p_in), float(r.p_out), v, q, lordo, s_in["commissioni"] + s_out["commissioni"],
                          s_in["scarto e slittamento"] + s_out["scarto e slittamento"], netto, netto / v, v + netto))
            for k in soldi:
                soldi[k] += s_in[k] + s_out[k]
            v += netto
            curva.append(v)
            minuti += float(r.minuti)
            if chiuso is not None:
                break
        fuori[d] = 1.0 - minuti / (1440.0 * (d - giorno_prima).days)
        valori[d] = v
        giorno_prima = d
    val = pd.Series(valori, dtype=float)
    return {"operazioni": pd.DataFrame(righe, columns=COLONNE_CONTO), "valori": val,
            "rendimenti": chiudi((val / val.shift(1) - 1).iloc[1:], chiuso), "fuori": fuori, "soldi": soldi,
            "curva": np.maximum(np.asarray(curva, dtype=float), 0.0), "chiuso": chiuso}


def perdita_massima(valori: Iterable[float]) -> float:
    """La perdita massima dal picco (negativa) di una sequenza di valori del conto, dal primo."""
    v = np.asarray(list(valori), dtype=float)
    if not len(v):
        return float("nan")
    return float((v / np.maximum.accumulate(v) - 1).min())


def sharpe_tradingview(valori: pd.Series, tasso: float = TASSO_TRADINGVIEW) -> float:
    """(Media dei rendimenti mensili − tasso/12) / deviazione standard (campione) dei rendimenti mensili, non annualizzato: i mesi dal
    conto alla fine di ogni mese di calendario, il primo dal primo valore (il capitale alla chiusura di `prima`)."""
    if len(valori) < 3:
        return float("nan")
    v = valori.iloc[1:]
    fine_mese = v.groupby([d.year * 100 + d.month for d in v.index]).last().to_numpy(float)
    m = np.r_[float(valori.iloc[0]), fine_mese]
    r = np.divide(m[1:], m[:-1], out=np.ones(len(m) - 1), where=m[:-1] > 0) - 1     # dopo un conto chiuso a zero: 0 (vedi AMBIGUITA)
    if len(r) < 2:
        return float("nan")
    s = float(np.std(r, ddof=1))
    return float((r.mean() - tasso / 12) / s) if s > 0 else float("nan")


def statistiche(k: dict, capitale: float) -> dict:
    """I numeri del video dal conto operazione per operazione (`conto_operazioni`), senza i contanti al tasso."""
    op, val, r = k["operazioni"], k["valori"], k["rendimenti"]
    netti = op["netto"].to_numpy(float)
    vinc, perd = netti > 0, netti < 0
    gp, gl = float(netti[vinc].sum()), float(-netti[perd].sum())
    nan = float("nan")
    return {"guadagno": float(val.iloc[-1]) / capitale - 1, "netto": float(val.iloc[-1]) - capitale, "operazioni": len(op),
            "vincenti": float(vinc.mean()) if len(op) else nan, "sharpe": sr(r) if len(r) > 1 else nan,
            "sharpe_tv": sharpe_tradingview(val), "perdita": perdita_massima(k["curva"]),
            "perdita_chiuse": perdita_massima(np.r_[capitale, op["dopo"].to_numpy(float)]),
            "pf": gp / gl if gl > 0 else (math.inf if gp > 0 else nan),
            "vincita_media": float(netti[vinc].mean()) if vinc.any() else nan,
            "perdita_media": float(-netti[perd].mean()) if perd.any() else nan,
            "commissioni": float(op["commissioni"].sum()), "scarto": float(op["scarto"].sum()), "giorni": len(r)}


def leva_necessaria(r: Iterable[float], obiettivo: float = OBIETTIVO_LEVA) -> dict:
    """La leva L più piccola con Π(1 + L·r) − 1 ≥ `obiettivo` sui rendimenti `r` delle operazioni sul conto; se nessuna ci arriva, la L
    del massimo e il massimo. `lineare`: l'obiettivo diviso il guadagno senza leva."""
    r = np.asarray(list(r), dtype=float)
    r = r[np.isfinite(r)]
    nan = float("nan")
    senza = float(np.prod(1 + r) - 1) if len(r) else nan
    out = {"senza": senza, "lineare": obiettivo / senza if len(r) and senza > 0 else nan, "leva": nan, "massimo": nan,
           "leva_massimo": nan}
    if not len(r):
        return out

    def f(lv: float) -> float:
        x = 1 + lv * r
        return float(np.log(x).sum()) if (x > 0).all() else -math.inf

    def df(lv: float) -> float:
        return float((r / (1 + lv * r)).sum())
    neg = r[r < 0]
    rovina = float(np.min(-1 / neg)) if len(neg) else math.inf
    if df(0.0) <= 0:
        top = 0.0
    elif math.isinf(rovina):
        top = math.inf                                   # nessuna perdita: il guadagno cresce senza fine con la leva
    else:
        a, b = 0.0, rovina * (1 - 1e-12)
        for _ in range(200):                             # la derivata scende (il logaritmo è concavo): dove vale zero c'è il massimo
            m = (a + b) / 2
            a, b = (m, b) if df(m) > 0 else (a, m)
        top = a
    out["leva_massimo"] = top
    out["massimo"] = math.inf if math.isinf(top) else math.exp(f(top)) - 1
    meta = math.log1p(obiettivo)
    if not math.isinf(top) and f(top) < meta:
        return out
    lo, hi = 0.0, (top if not math.isinf(top) else 1.0)
    while math.isinf(top) and f(hi) < meta:
        hi *= 2
    for _ in range(200):
        m = (lo + hi) / 2
        lo, hi = (lo, m) if f(m) >= meta else (m, hi)
    out["leva"] = hi
    return out


def tassi_del_periodo(tassi: pd.Series, periodo: str) -> pd.Series:
    """Il DTB3 che un periodo può usare: nel video fino al 27 febbraio 2026, nei giorni nuovi dal 1° ottobre 2026."""
    if periodo == "video":
        return tassi[tassi.index <= VIDEO_AL]
    if periodo == "nuovi":
        return tassi[tassi.index >= NUOVI_DAL]
    return tassi


def contanti_del_periodo(r: pd.Series, fuori: Mapping[date, float], prima: date, tassi: pd.Series, periodo: str,
                         chiuso: date | None = None) -> tuple[pd.Series, pd.Series, str]:
    """I rendimenti con i contanti al tasso (`p068.con_i_contanti`) e oltre i contanti, con il DTB3 del periodo; nei giorni nuovi il primo
    giorno senza contanti; un conto `chiuso` a zero non rende i contanti (vedi AMBIGUITA). Restituisce anche una nota."""
    t = tassi_del_periodo(tassi, periodo)
    if not len(r):
        return r, r, "nessun giorno"
    if periodo != "nuovi":
        g = chiudi(p068.con_i_contanti(r, fuori, prima, t), chiuso)
        return g, oltre_i_contanti(g, t), ""
    if len(r) < 2 or t.empty or t.index.min() >= r.index[1]:
        return r.copy(), r.copy(), "senza contanti: nessun DTB3 dal 1° ottobre prima del secondo giorno"
    g = chiudi(pd.concat([r.iloc[:1], p068.con_i_contanti(r.iloc[1:], fuori, r.index[0], t)]), chiuso)
    return g, oltre_i_contanti(g, t), "il primo giorno senza contanti (il DTB3 del 30 settembre è nel periodo chiuso)"


# --- tenere MS e lo SPY (senza rete) -----------------------------------------------------------------------------------------------------
def chiusure_rettificate(barre: pd.DataFrame | None, azioni: pd.DataFrame | None) -> pd.Series:
    """Le chiusure con i dividendi e i frazionamenti (`controlli.rettifica`), per giorno di New York."""
    if barre is None or barre.empty:
        return pd.Series(dtype=float)
    barre = barre.sort_index()
    az = azioni if azioni is not None else pd.DataFrame(columns=["data", "tipo", "rapporto", "importo"])
    rett = barre["close"] * controlli.rettifica(barre, az)
    return pd.Series(rett.to_numpy(float), index=pd.Index(controlli.date_ny(barre.index))).sort_index()


def tenere_dall_apertura(barre: pd.DataFrame | None, rett: pd.Series, giorni: Sequence[date]) -> pd.Series:
    """Tenere dall'apertura del primo giorno: il primo rendimento è chiusura diviso apertura della barra al giorno, poi le chiusure
    rettificate."""
    r = sui_giorni(rett, list(giorni))[0]
    if barre is None or barre.empty or not len(giorni):
        return r
    b = barre[np.array(controlli.date_ny(barre.index)) == giorni[0]]
    if not len(b):
        return r
    primo = float(b["close"].iloc[-1]) / float(b["open"].iloc[-1]) - 1
    return pd.concat([pd.Series([primo], index=[giorni[0]]), r])


def stat_tenere(r: pd.Series, prima: date, capitale: float = CAPITALE_VIDEO) -> dict:
    v = pd.Series([capitale, *(capitale * (1 + r).cumprod()).tolist()], index=[prima, *r.index], dtype=float)
    nan = float("nan")
    return {"guadagno": tot(r) if len(r) else nan, "netto": capitale * tot(r) if len(r) else nan, "sharpe": sr(r) if len(r) > 1 else nan,
            "sharpe_tv": sharpe_tradingview(v), "perdita": perdita_massima(v), "giorni": len(r), "r": r}


# --- le fonti dei dati -------------------------------------------------------------------------------------------------------------------
@dataclass
class Fonti:
    calendario: Callable[[date, date], pd.DataFrame]                                     # i giorni di borsa dal … al …
    giorno: Callable[[str, list[str], date, date], dict[str, pd.DataFrame | None]]      # periodo, simboli → barre al giorno
    azioni: Callable[[str, list[str], date, date], dict[str, pd.DataFrame | None]]      # periodo, simboli → azioni societarie
    minuti: Callable[[str, str, pd.DataFrame, list[date], date, date], tuple[pd.DataFrame | None, dict]]   # i minuti e la fonte
    scarti: Callable[[list[str], list[date], pd.DataFrame], dict[str, list[float]]]    # le fotografie dello scarto


def fermata(cosa: str, e: Exception) -> SystemExit:
    return SystemExit(f"prova 68b fermata: {cosa} non è disponibile ({type(e).__name__}: {str(e)[:150]}). Il calcolo non si fa senza: "
                      "rilanciare il lavoro quando la fonte risponde (i dati già scaricati restano).")


def calendario_vero(dal: date, al: date) -> pd.DataFrame:
    try:
        return alpaca.calendario(dal, al)
    except Exception as e:                              # qualsiasi errore della rete o della forma: ci si ferma
        raise fermata(f"il calendario dei giorni di borsa di Alpaca (dal {dal} al {al})", e) from e


def _tipo(tipi: Mapping[str, str], periodo: str, al: date, **k) -> str:
    return tipi[periodo].format(fine=f"{al:%Y%m%d}", **k)


def giorno_vero(periodo: str, simboli: list[str], dal: date, al: date) -> dict[str, pd.DataFrame | None]:
    """Le barre al giorno come scambiate e le azioni societarie: nel 2016-2024 quelle della prova 68 (`p068.giorno_vero`), nel periodo del
    video e nei giorni nuovi in archivi a parte, chieste solo dal `dal` all'`al`."""
    if periodo == "ricerca":
        return p068.giorno_vero(simboli)
    tg, ta = _tipo(TIPI_GIORNO, periodo, al), _tipo(TIPI_AZIONI, periodo, al)
    if any(archivio.carica(s, tg) is None or archivio.carica(s, ta) is None for s in simboli):
        p068.controlla_tempo()
        fine = p068.mezzanotte_ny(al + timedelta(days=1))
        oltre = alpaca.OLTRE_LA_FINE
        if periodo == "video":                          # vedi AMBIGUITA: le azioni societarie chieste solo fino all'`al` (27 febbraio)
            alpaca.OLTRE_LA_FINE = al - fine.date()
        try:
            rimandati = scarica(simboli, tg, ta, None, dal=p068.mezzanotte_ny(dal), al=fine)
        except Exception as e:                          # qualsiasi errore della rete: ci si ferma
            raise fermata(f"Alpaca (le barre al giorno e le azioni societarie dal {dal} al {al})", e) from e
        finally:
            alpaca.OLTRE_LA_FINE = oltre
        if rimandati:
            raise SystemExit(f"prova 68b fermata: errori passeggeri di Alpaca per {', '.join(rimandati)}; i file già scaricati restano: "
                             "rilanciare il lavoro.")
    return {s: archivio.carica(s, tg) for s in simboli}


def controlla_dividendi(az: Mapping[str, pd.DataFrame | None]) -> None:
    """Gli stacchi dei dividendi del periodo del video, chiesti solo fino al 27 febbraio 2026 (vedi AMBIGUITA): almeno quelli di
    `DIVIDENDI_ATTESI`; se ne manca uno ci si ferma senza scrivere niente."""
    pochi = {}
    for s, n in DIVIDENDI_ATTESI.items():
        x = taglia_azioni(az.get(s), VIDEO_DAL, VIDEO_AL)
        k = 0 if x is None or x.empty else int(x.loc[x["tipo"] == "dividendo", "data"].nunique())
        if k < n:
            pochi[s] = k
    if pochi:
        raise SystemExit("prova 68b fermata: nel periodo del video Alpaca dà meno stacchi di dividendi di quelli attesi ("
                         + ", ".join(f"{s} {k} su {DIVIDENDI_ATTESI[s]}" for s, k in pochi.items()) + "): le azioni societarie si "
                         "chiedono solo fino al 27 febbraio 2026 e un dividendo pagato dopo non arriva. Niente si scrive.")


def azioni_vere(periodo: str, simboli: list[str], dal: date, al: date) -> dict[str, pd.DataFrame | None]:
    if periodo == "ricerca":
        return p068.azioni_vere(simboli)
    az = {s: archivio.carica(s, _tipo(TIPI_AZIONI, periodo, al)) for s in simboli}
    if periodo == "video":
        controlla_dividendi(az)
    return az


def scarica_minuti(simbolo: str, cal: pd.DataFrame, dal: date, al: date, tipo: str) -> pd.DataFrame | None:
    """I minuti di un pezzo di periodo, chiesti solo dal `dal` all'`al` (feed «sip», come scambiati), tagliati e tenuti solo nella seduta
    del calendario, in un archivio a parte che resta per il lavoro dopo. Senza barre, o con più di `TOLLERANZA_GIORNI` giorni del
    calendario senza barre, l'archivio non si salva e ci si ferma: il lavoro dopo lo richiede (vedi AMBIGUITA)."""
    df = archivio.carica(simbolo, tipo)
    if df is None:
        p068.controlla_tempo()
        aspetta_fuori_dagli_ordini()
        p068.controlla_tempo()
        try:
            x = alpaca.barre(simbolo, "1Min", p068.mezzanotte_ny(dal), p068.mezzanotte_ny(al + timedelta(days=1)), rettifica="raw")
        except Exception as e:                          # qualsiasi errore della rete: ci si ferma (i file già scaricati restano)
            raise fermata(f"Alpaca (le barre al minuto di {simbolo} dal {dal} al {al})", e) from e
        x = p068.solo_seduta(taglia_ny(x[COLONNE_MINUTI] if len(x) else x, dal, al), cal)
        attesi = {g for g in cal.index if dal <= g <= al}
        mancano = sorted(attesi - set(giorni_ny(x)))
        if attesi and (x is None or not len(x) or len(mancano) > TOLLERANZA_GIORNI):
            raise SystemExit(f"prova 68b fermata: Alpaca ha risposto senza le barre al minuto di {simbolo} in {len(mancano)} dei "
                             f"{len(attesi)} giorni del calendario dal {dal} al {al} (il primo {mancano[0] if mancano else '—'}; se ne "
                             f"tollerano {TOLLERANZA_GIORNI}): l'archivio non si salva; rilanciare il lavoro, che lo richiede.")
        archivio.salva(x, simbolo, tipo)
        df = archivio.carica(simbolo, tipo)
    return df


def minuti_veri(periodo: str, simbolo: str, cal: pd.DataFrame, giorni: list[date], dal: date, al: date
                ) -> tuple[pd.DataFrame | None, dict]:
    """I minuti: nel 2016-2024 quelli della prova 68 (`p068.minuti_veri`, gli stessi archivi); nel periodo del video un archivio per anno;
    nei giorni nuovi un archivio con la data della fine."""
    if periodo == "ricerca":
        return p068.minuti_veri(simbolo, cal, giorni)
    pezzi, fonte = [], {}
    if periodo == "video":
        for anno in range(dal.year, al.year + 1):
            a, b = max(dal, date(anno, 1, 1)), min(al, date(anno, 12, 31))
            pezzi.append(scarica_minuti(simbolo, cal, a, b, TIPI_MINUTI["video"].format(anno=anno)))
            fonte[anno] = "scaricate"
    else:
        pezzi.append(scarica_minuti(simbolo, cal, dal, al, _tipo(TIPI_MINUTI, "nuovi", al)))
        fonte[al.year] = "scaricate"
    pezzi = [p for p in pezzi if p is not None and len(p)]
    return (pd.concat(pezzi).sort_index() if pezzi else None), fonte


def fonti_vere() -> Fonti:
    return Fonti(calendario_vero, giorno_vero, azioni_vere, minuti_veri, p068.scarti_veri)


def fonti_finte(seme: int = 68, fine: date = FINE_FINTA, effetto: float = 0.08) -> Fonti:
    """Solo per la prova locale e i test, senza rete (nessun prezzo vero: i dati inventati di `p068.fonti_finte`, dal 4 gennaio 2016 a
    `fine`). Le fonti finte **danno più del chiesto** (il calendario 7 giorni in più dalle due parti, le barre e i minuti di tutti gli
    anni, anche del periodo chiuso): i tagli del programma devono toglierlo."""
    base = p068.fonti_finte(seme, fine, effetto)
    cal_df = base.calendario()
    oltre = timedelta(days=7)

    def calendario(dal: date, al: date) -> pd.DataFrame:
        return cal_df[(cal_df.index >= dal - oltre) & (cal_df.index <= al + oltre)]

    def minuti(periodo, simbolo, cal, giorni, dal, al):
        return base.minuti(simbolo, cal, giorni)[0], {a: "finte" for a in range(dal.year, al.year + 1)}
    return Fonti(calendario, lambda periodo, simboli, dal, al: base.giorno(simboli),
                 lambda periodo, simboli, dal, al: base.azioni(simboli), minuti, base.scarti)


# --- il calcolo --------------------------------------------------------------------------------------------------------------------------
def nome_serie(variante: str) -> str:
    return f"{PREFISSO}{SIMBOLO}_{variante}"


def _tagliati(x: Mapping[str, pd.DataFrame | None], dal: date, al: date, azioni: bool = False) -> dict:
    return {s: (taglia_azioni(v, dal, al) if azioni else taglia_ny(v, dal, al)) for s, v in x.items()}


def _unisci(*pezzi: pd.DataFrame | None) -> pd.DataFrame | None:
    pezzi = [p for p in pezzi if p is not None and len(p)]
    return pd.concat(pezzi).sort_index() if pezzi else None


def _unisci_azioni(*pezzi: pd.DataFrame | None) -> pd.DataFrame:
    pezzi = [p for p in pezzi if p is not None and len(p)]
    if not pezzi:
        return pd.DataFrame(columns=["data", "tipo", "rapporto", "importo", "nuovo"])
    return pd.concat(pezzi, ignore_index=True).drop_duplicates().sort_values(["data", "tipo"]).reset_index(drop=True)


def conto_tre(ops: pd.DataFrame, giorni: list[date], prima: date, costi: Costi, tassi: pd.Series) -> dict:
    """Il conto della prova 68 (`p068.conto`, una parte) con i costi, i costi doppi e senza costi, e i contanti al tasso; un conto che
    arriva a zero o sotto si chiude (`chiudi_a_zero`, vedi AMBIGUITA)."""
    def elenco_di(d: date) -> tuple[str, ...]:
        return (SIMBOLO,)
    per = {SIMBOLO: p068.per_giorno(ops)}
    out = {nome: chiudi_a_zero(p068.conto(giorni, prima, elenco_di, 1, per, {SIMBOLO: cc}))
           for nome, cc in (("costi", costi), ("costi doppi", costi.raddoppiati()), ("senza costi", Costi()))}
    zero = {k: x["rendimenti"] for k, x in out.items()}
    g = {k: chiudi(p068.con_i_contanti(zero[k], out[k]["fuori"], prima, tassi), out[k]["chiuso"]) for k in zero}
    return {"out": out, "zero": zero, "g": g, "elenco_di": elenco_di}


def azzerati(out: Mapping[str, dict]) -> dict[str, date]:
    """Il primo giorno in cui il conto di una versione dei costi arriva a zero o sotto: lì il conto si chiude (vedi AMBIGUITA; senza la
    chiusura dal giorno dopo i rendimenti sarebbero quelli senza costi). Si scrive nei risultati."""
    out_ = {}
    for k, x in out.items():
        v = x["valori"].to_numpy(float)
        if (v <= 0).any():
            out_[k] = x["valori"].index[int(np.argmax(v <= 0))]
    return out_


def chiusi_nell_esame(parti: Mapping[str, dict]) -> None:
    """Dopo l'esame (`p068.esami`): con i costi doppi il conto chiuso a zero non è sopra zero (vedi AMBIGUITA), quindi la condizione 3
    dell'esame da sola (lo Sharpe con i costi doppi sopra zero) e quella dei costi doppi della miscela non passano."""
    for p in parti.values():
        if "costi doppi" in azzerati(p["out"]):
            p["e"]["condizioni"][2] = False
            p["e"]["passa"] = False
            p["mi"]["condizioni"][1] = False
            p["mi"]["entra"] = False


def calcola_ricerca(f: Fonti, tassi: pd.Series) -> dict:
    """Il 2016-2024, con l'esame: solo dati dal 1° gennaio 2016 al 31 dicembre 2024."""
    cal_df = taglia_calendario(f.calendario(DATI_DAL, FINO), DATI_DAL, FINO)
    cal = p068.controlla_calendario(cal_df)
    cal_df = cal_df.loc[cal]
    controlla_date(cal, DATI_DAL, FINO, "il calendario del 2016-2024")
    barre = _tagliati(f.giorno("ricerca", list(SIMBOLI), DATI_DAL, FINO), DATI_DAL, FINO)
    az = _tagliati(f.azioni("ricerca", list(SIMBOLI), DATI_DAL, FINO), DATI_DAL, FINO, azioni=True)
    spy = p068.spy_rettificato(barre.get("SPY"), az.get("SPY"))
    minuti, fonte = f.minuti("ricerca", SIMBOLO, cal_df, p068.giorni_di(barre.get(SIMBOLO)), DATI_DAL, FINO)
    minuti = taglia_ny(minuti, DATI_DAL, FINO)
    controlla_date(giorni_ny(minuti), DATI_DAL, FINO, "i minuti di MS del 2016-2024")
    cd = p068.candele_da_minuti(minuti[COLONNE_MINUTI] if minuti is not None and len(minuti) else minuti, cal_df)
    if not len(cd):
        raise SystemExit("prova 68b fermata: nessuna barra al minuto di MS nel 2016-2024: l'esame non si può fare.")
    fraz = p068.frazionamenti(az.get(SIMBOLO))
    p068.con_indicatori(cd, fraz)
    controlla_date(np.unique(cd.giorno).astype(object), DATI_DAL, FINO, "le candele di MS del 2016-2024")
    controlla_completi(cal, barre, np.unique(cd.giorno).astype(object), "nel 2016-2024")
    riscaldamento =taglia_ny(minuti, RISCALDAMENTO_DAL, FINO)
    riscaldamento = riscaldamento[COLONNE_MINUTI] if riscaldamento is not None and len(riscaldamento) else None
    del minuti
    ops = operazioni_di(cd, p068.chiusure(barre.get(SIMBOLO)), DECIDE_DAL)
    info = p068.info_candele(cd)
    misurati = scarti_misurati(p068.ESITO_SCARTI)
    campione = p068.primi_del_trimestre(cal)
    foto = {} if SIMBOLO in misurati else f.scarti([SIMBOLO], campione, cal_df)
    mezzo, fonte_scarto = mezzo_scarto_ms(foto.get(SIMBOLO, []), misurati)
    costi = Costi(mezzo_scarto=mezzo, slittamento=p068.SLITTAMENTO, **IB_FISSO)
    giorni = [g for g in cal if g >= DECIDE_DAL]
    prima = cal[cal.index(giorni[0]) - 1]
    titoli = {SIMBOLO: {"giorni": info["giorni"], **{k: x for v in VARIANTI for k, x in ((v, ops[("ohlc4", v)][0]),
                                                                                         ("eventi " + v, ops[("ohlc4", v)][1]))}}}
    parti, hlc3 = {}, {}
    for v in VARIANTI:
        for w in VWAP:
            k3 = conto_tre(ops[(w, v)][0], giorni, prima, costi, tassi)
            if w == "ohlc4":
                parti[nome_serie(v)] = {"gruppo": SIMBOLO, "variante": v, "giorni": giorni, "prima": prima, "out": k3["out"],
                                        "zero": k3["zero"], "g": k3["g"], "spy": sui_giorni(spy, [prima, *giorni])[0],
                                        **p068.letture_del_gruppo(titoli, [SIMBOLO], v, set(giorni), k3["elenco_di"])}
            else:
                o = ops[(w, v)][0].assign(simbolo=SIMBOLO)
                o["lordo"] = o["verso"].astype(float) * (o["p_out"].astype(float) / o["p_in"].astype(float) - 1)
                hlc3[v] = {"g": k3["g"], "ops": o, "azzerati": azzerati(k3["out"])}
    for p in parti.values():
        controlla_date(p["g"]["costi"].index, DECIDE_DAL, FINO, "i rendimenti del 2016-2024")
        controlla_date(p["ops"]["giorno"], DECIDE_DAL, FINO, "le operazioni del 2016-2024")
    return {"cal": cal, "cal_df": cal_df, "barre": barre, "azioni": az, "candele": cd, "info": info, "fonte": fonte, "fraz": fraz,
            "ops": ops, "costi": costi, "mezzo": mezzo, "fonte_scarto": fonte_scarto, "campione": campione, "parti": parti,
            "hlc3": hlc3, "riscaldamento": riscaldamento}


def leggi_periodo(ops: pd.DataFrame, giorni: list[date], prima: date, costi: Costi, cd: p068.Candele, tassi: pd.Series,
                  periodo: str) -> dict:
    """I numeri del video per un periodo da leggere (un conto da 10'000 dollari) e la versione con i contanti al tasso."""
    dentro = set(giorni)
    o = ops[[g in dentro for g in ops["giorno"]]] if len(ops) else ops
    k = conto_operazioni(o, giorni, prima, costi, CAPITALE_VIDEO, cd)
    st = statistiche(k, CAPITALE_VIDEO)
    kd = conto_operazioni(o, giorni, prima, costi.raddoppiati(), CAPITALE_VIDEO)
    ks = conto_operazioni(o, giorni, prima, Costi(), CAPITALE_VIDEO)
    doppi, senza = kd["valori"], ks["valori"]
    g, g_o, nota = contanti_del_periodo(k["rendimenti"], k["fuori"], prima, tassi, periodo, k["chiuso"])
    lordo = (o["verso"].astype(float) * (o["p_out"].astype(float) / o["p_in"].astype(float) - 1)).to_numpy() if len(o) else np.array([])
    st.update({"chiusi": {n: x["chiuso"] for n, x in (("costi", k), ("costi doppi", kd), ("senza costi", ks)) if x["chiuso"] is not None},
               "guadagno_doppi": float(doppi.iloc[-1]) / CAPITALE_VIDEO - 1, "guadagno_senza": float(senza.iloc[-1]) / CAPITALE_VIDEO - 1,
               "guadagno_contanti": tot(g) if len(g) else float("nan"), "sharpe_oltre": sr(g_o) if len(g_o) > 1 else float("nan"),
               "nota_contanti": nota, "lordo": lordo, "comprate": float((o["verso"] > 0).mean()) if len(o) else float("nan"),
               "motivi": Counter(o["motivo"]) if len(o) else Counter(), "al_giorno": len(o) / max(len(giorni), 1),
               "leva": leva_necessaria(k["operazioni"]["r"]), "conto": k, "ops": o, "rendimenti": k["rendimenti"]})
    return st


def calcola_video(f: Fonti, ric: dict, tassi: pd.Series) -> dict:
    """Il periodo del video, da leggere: solo dati dal 2 gennaio 2025 al 27 febbraio 2026 (più dicembre 2024 dalla ricerca per la EMA)."""
    cal_v = taglia_calendario(f.calendario(VIDEO_DAL, VIDEO_AL), VIDEO_DAL, VIDEO_AL)
    if cal_v.empty or cal_v.index[0] != VIDEO_DAL or cal_v.index[-1] != VIDEO_AL:
        raise SystemExit(f"prova 68b fermata: il calendario del periodo del video va dal {cal_v.index[0] if len(cal_v) else '—'} al "
                         f"{cal_v.index[-1] if len(cal_v) else '—'}; deve andare dal {VIDEO_DAL} al {VIDEO_AL} (vedi AMBIGUITA).")
    controlla_date(cal_v.index, VIDEO_DAL, VIDEO_AL, "il calendario del periodo del video")
    barre = _tagliati(f.giorno("video", list(SIMBOLI), VIDEO_DAL, VIDEO_AL), VIDEO_DAL, VIDEO_AL)
    az = _tagliati(f.azioni("video", list(SIMBOLI), VIDEO_DAL, VIDEO_AL), VIDEO_DAL, VIDEO_AL, azioni=True)
    minuti, fonte = f.minuti("video", SIMBOLO, cal_v, giorni_ny(barre.get(SIMBOLO)), VIDEO_DAL, VIDEO_AL)
    minuti = taglia_ny(minuti, VIDEO_DAL, VIDEO_AL)
    controlla_date(giorni_ny(minuti), VIDEO_DAL, VIDEO_AL, "i minuti di MS del periodo del video")
    if minuti is None or not len(minuti):
        raise SystemExit("prova 68b fermata: nessuna barra al minuto di MS nel periodo del video.")
    cal_risc = taglia_calendario(ric["cal_df"], RISCALDAMENTO_DAL, FINO)
    cal_tutto = pd.concat([cal_risc, cal_v]).sort_index()
    cd = p068.candele_da_minuti(_unisci(ric["riscaldamento"], minuti[COLONNE_MINUTI]), cal_tutto)
    del minuti
    az_ms = _unisci_azioni(taglia_azioni(ric["azioni"].get(SIMBOLO), RISCALDAMENTO_DAL, FINO), az.get(SIMBOLO))
    fraz = p068.frazionamenti(az_ms)
    p068.con_indicatori(cd, fraz)
    controlla_date(np.unique(cd.giorno).astype(object), RISCALDAMENTO_DAL, VIDEO_AL, "le candele del periodo del video")
    controlla_completi(cal_v.index, barre, np.unique(sezione(cd, VIDEO_DAL, VIDEO_AL).giorno).astype(object), "nel periodo del video")
    ops = operazioni_di(cd, p068.chiusure(barre.get(SIMBOLO)), VIDEO_DAL)
    giorni = list(cal_v.index)
    prima = ric["cal"][-1]
    tratto = [g for g in giorni if TRATTO_DAL <= g <= TRATTO_AL]
    prima_t = giorni[giorni.index(tratto[0]) - 1] if tratto and giorni.index(tratto[0]) > 0 else prima
    letture = {k: leggi_periodo(o, giorni, prima, ric["costi"], cd, tassi, "video") for k, (o, _) in ops.items()}
    letture_t = {k: leggi_periodo(o, tratto, prima_t, ric["costi"], cd, tassi, "video") for k, (o, _) in ops.items()}
    for x in [*letture.values(), *letture_t.values()]:
        controlla_date(x["rendimenti"].index, VIDEO_DAL, VIDEO_AL, "i rendimenti del periodo del video")
        controlla_date(x["ops"]["giorno"], VIDEO_DAL, VIDEO_AL, "le operazioni del periodo del video")
    b_risc = _tagliati(ric["barre"], RISCALDAMENTO_DAL, FINO)
    ms = chiusure_rettificate(_unisci(b_risc.get(SIMBOLO), barre.get(SIMBOLO)), az_ms)
    az_spy = _unisci_azioni(taglia_azioni(ric["azioni"].get("SPY"), RISCALDAMENTO_DAL, FINO), az.get("SPY"))
    spy = p068.spy_rettificato(_unisci(b_risc.get("SPY"), barre.get("SPY")), az_spy)
    tenere = {"MS": stat_tenere(sui_giorni(ms, [prima, *giorni])[0], prima),
              "SPY": stat_tenere(sui_giorni(spy, [prima, *giorni])[0], prima)}
    tenere_t = {"MS": stat_tenere(sui_giorni(ms, [prima_t, *tratto])[0], prima_t),
                "SPY": stat_tenere(sui_giorni(spy, [prima_t, *tratto])[0], prima_t)}
    for x in [*tenere.values(), *tenere_t.values()]:
        controlla_date(x["r"].index, VIDEO_DAL, VIDEO_AL, "il tenere nel periodo del video")
    return {"cal": giorni, "prima": prima, "tratto": tratto, "prima_t": prima_t, "candele": cd,
            "info": p068.info_candele(sezione(cd, VIDEO_DAL, VIDEO_AL)), "fonte": fonte, "fraz": fraz, "ops": ops,
            "letture": letture, "letture_t": letture_t, "tenere": tenere, "tenere_t": tenere_t}


def sedute_chiuse(cal_df: pd.DataFrame, adesso: datetime) -> list[date]:
    """Le sedute del calendario con la chiusura almeno un'ora prima del calcolo."""
    limite = pd.Timestamp(adesso).tz_convert("UTC") - MARGINE
    return [g for g in cal_df.sort_index().index if pd.Timestamp(cal_df.loc[g, "chiusura"]).tz_convert("UTC") <= limite]


def calcola_nuovi(f: Fonti, ric: dict, tassi: pd.Series, adesso: datetime) -> dict:
    """I giorni nuovi, da leggere: solo dati dal 1° ottobre 2026 all'ultima seduta chiusa."""
    oggi = pd.Timestamp(adesso).tz_convert(NY).date()
    if oggi < NUOVI_DAL:
        return {"cal": []}
    cal_n = taglia_calendario(f.calendario(NUOVI_DAL, oggi), NUOVI_DAL, oggi)
    giorni = sedute_chiuse(cal_n, adesso)
    if not giorni:
        return {"cal": []}
    if giorni[0] != NUOVI_DAL:
        raise SystemExit(f"prova 68b fermata: il calendario dei giorni nuovi comincia il {giorni[0]}; deve cominciare il {NUOVI_DAL} "
                         "(vedi AMBIGUITA).")
    fine = giorni[-1]
    cal_n = cal_n.loc[giorni]
    controlla_date(giorni, NUOVI_DAL, fine, "il calendario dei giorni nuovi")
    barre = _tagliati(f.giorno("nuovi", list(SIMBOLI), NUOVI_DAL, fine), NUOVI_DAL, fine)
    az = _tagliati(f.azioni("nuovi", list(SIMBOLI), NUOVI_DAL, fine), NUOVI_DAL, fine, azioni=True)
    minuti, fonte = f.minuti("nuovi", SIMBOLO, cal_n, giorni_ny(barre.get(SIMBOLO)), NUOVI_DAL, fine)
    minuti = taglia_ny(minuti, NUOVI_DAL, fine)
    controlla_date(giorni_ny(minuti), NUOVI_DAL, fine, "i minuti di MS dei giorni nuovi")
    if minuti is None or not len(minuti):
        raise SystemExit("prova 68b fermata: nessuna barra al minuto di MS nei giorni nuovi.")
    cd = p068.candele_da_minuti(minuti[COLONNE_MINUTI], cal_n)
    del minuti
    fraz = p068.frazionamenti(az.get(SIMBOLO))
    p068.con_indicatori(cd, fraz)
    controlla_date(np.unique(cd.giorno).astype(object), NUOVI_DAL, fine, "le candele dei giorni nuovi")
    controlla_completi(giorni, barre, np.unique(cd.giorno).astype(object), "nei giorni nuovi")
    ops = operazioni_di(cd, p068.chiusure(barre.get(SIMBOLO)), NUOVI_DAL)
    prima = NUOVI_DAL - timedelta(days=1)               # solo una data, per contare i giorni (vedi AMBIGUITA)
    letture = {k: leggi_periodo(o, giorni, prima, ric["costi"], cd, tassi, "nuovi") for k, (o, _) in ops.items()}
    for x in letture.values():
        controlla_date(x["rendimenti"].index, NUOVI_DAL, fine, "i rendimenti dei giorni nuovi")
        controlla_date(x["ops"]["giorno"], NUOVI_DAL, fine, "le operazioni dei giorni nuovi")
    ms = chiusure_rettificate(barre.get(SIMBOLO), az.get(SIMBOLO))
    spy = p068.spy_rettificato(barre.get("SPY"), az.get("SPY"))
    tenere = {"MS": stat_tenere(tenere_dall_apertura(barre.get(SIMBOLO), ms, giorni), prima),
              "SPY": stat_tenere(tenere_dall_apertura(barre.get("SPY"), spy, giorni), prima)}
    for x in tenere.values():
        controlla_date(x["r"].index, NUOVI_DAL, fine, "il tenere nei giorni nuovi")
    return {"cal": giorni, "fine": fine, "adesso": adesso, "candele": cd, "info": p068.info_candele(cd), "fonte": fonte, "fraz": fraz,
            "ops": ops, "letture": letture, "tenere": tenere}


def calcola_con(f: Fonti, tassi: pd.Series, adesso: datetime) -> dict:
    """Prima il 2016-2024 (che non vede niente del 2025-2026), poi il periodo del video, poi i giorni nuovi."""
    ric = calcola_ricerca(f, tassi)
    video = calcola_video(f, ric, tassi)
    nuovi = calcola_nuovi(f, ric, tassi, adesso)
    return {"ric": ric, "parti": ric["parti"], "video": video, "nuovi": nuovi}


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = p068.tassi_dei_buoni(finta)     # prima di Alpaca: senza FRED ci si ferma subito
    f = fonti_finte() if finta else fonti_vere()
    adesso = ADESSO_FINTO if finta else datetime.now(UTC)
    return {**calcola_con(f, tassi, adesso), "tassi": tassi, "fonte_tassi": fonte_tassi, "adesso": adesso}


# --- i testi -----------------------------------------------------------------------------------------------------------------------------
def _pc(x: float, segno: bool = True) -> str:
    if x is None or not np.isfinite(x):
        return "—"
    return f"{x:+.1%}" if segno else f"{x:.1%}"


def _n(x: float, fmt: str = ".2f") -> str:
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "—"
    if isinstance(x, float) and math.isinf(x):
        return "∞"
    return format(x, fmt)


def _intestazione(con_video: bool) -> list[str]:
    col = ["Il video"] if con_video else []
    col += [f"{v}{'' if w == 'ohlc4' else ', VWAP (H+L+C)/3'}" for w in VWAP for v in VARIANTI] + ["Tenere MS", "Tenere lo SPY"]
    return ["| | " + " | ".join(col) + " |", "|---|" + "---|" * len(col)]


def tabella_video(letture: Mapping[tuple[str, str], dict], tenere: Mapping[str, dict], con_video: bool) -> list[str]:
    """La tabella dei numeri del video: le due varianti con i due VWAP, il tenere MS e lo SPY (e i numeri del video)."""
    chiavi = [(w, v) for w in VWAP for v in VARIANTI]
    vid = VIDEO

    def riga(nome: str, video: str, fn: Callable[[dict], str], tn: Callable[[dict], str] | None = None) -> str:
        celle = ([video] if con_video else []) + [fn(letture[k]) for k in chiavi]
        celle += [tn(tenere[s]) if tn else "—" for s in ("MS", "SPY")]
        return f"| {nome} | " + " | ".join(celle) + " |"

    def motivi(x: dict) -> str:
        return " / ".join(str(x["motivi"].get(m, 0)) for m in p068.MOTIVI)
    return [*_intestazione(con_video),
            riga("Guadagno (senza i contanti al tasso)", _pc(vid["guadagno"]), lambda x: _pc(x["guadagno"]), lambda x: _pc(x["guadagno"])),
            riga("Netto (dollari, conto di 10'000)", f"{vid['netto']:+,.0f}", lambda x: _n(x["netto"], "+,.0f"),
                 lambda x: _n(x["netto"], "+,.0f")),
            riga("Operazioni", str(vid["operazioni"]), lambda x: str(x["operazioni"])),
            riga("Vincenti (netto sopra zero)", _pc(vid["vincenti"], False), lambda x: _pc(x["vincenti"], False)),
            riga("Sharpe annuo sui rendimenti di ogni giorno (come le prove)", f"{vid['sharpe']:.2f} (non dice come)",
                 lambda x: _n(x["sharpe"]), lambda x: _n(x["sharpe"])),
            riga("Sharpe alla TradingView (mesi, tasso 2%, non annuo)", f"{vid['sharpe']:.2f} (non dice come)",
                 lambda x: _n(x["sharpe_tv"]), lambda x: _n(x["sharpe_tv"])),
            riga("Perdita massima (anche dentro le operazioni; il tenere sulle chiusure)", _pc(vid["perdita"]),
                 lambda x: _pc(x["perdita"]), lambda x: _pc(x["perdita"])),
            riga("Perdita massima sulle operazioni chiuse", "—", lambda x: _pc(x["perdita_chiuse"])),
            riga("Guadagni / perdite", f"{vid['pf']:.2f}", lambda x: _n(x["pf"])),
            riga("Vincita media / perdita media (dollari)", f"{vid['vincita_media']:.0f} / {vid['perdita_media']:.0f}",
                 lambda x: f"{_n(x['vincita_media'], '.0f')} / {_n(x['perdita_media'], '.0f')}"),
            riga("Commissioni (dollari)", f"{vid['commissioni']:.0f}", lambda x: _n(x["commissioni"], ",.0f")),
            riga("Scarto e slittamento (dollari)", "—", lambda x: _n(x["scarto"], ",.0f")),
            riga("Guadagno senza costi / con i costi doppi", "—", lambda x: f"{_pc(x['guadagno_senza'])} / {_pc(x['guadagno_doppi'])}"),
            riga("Con i contanti al tasso: guadagno; Sharpe annuo oltre i contanti", "—",
                 lambda x: f"{_pc(x['guadagno_contanti'])}; {_n(x['sharpe_oltre'])}"),
            riga("Operazioni al giorno; comprate; prima dei costi (punti base per operazione)", "—",
                 lambda x: (f"{x['al_giorno']:.1f}; {_pc(x['comprate'], False)}; "
                            f"{_n(float(np.mean(x['lordo'])) / PB if len(x['lordo']) else float('nan'), '+.2f')}")),
            riga("Uscite: sulla media / all'incrocio contrario / alla chiusura del giorno", "—", motivi)]


def righe_leva(letture: Mapping[tuple[str, str], dict]) -> list[str]:
    out = []
    for v in VARIANTI:
        lv = letture[("ohlc4", v)]["leva"]
        testa = f"* **Variante {v}** (senza leva {_pc(lv['senza'])} sulle operazioni del periodo del video, senza i contanti): "
        if np.isfinite(lv["leva"]):
            out.append(testa + f"servirebbe una leva di **{lv['leva']:.2f}** volte la posizione senza leva (posizioni di "
                       f"{lv['leva'] * p068.QUOTA:.2f} volte il conto); il conto semplice 200,1% / {_pc(lv['senza'])} darebbe "
                       f"{_n(lv['lineare'])}.")
        elif np.isfinite(lv["senza"]) and lv["senza"] <= 0:
            out.append(testa + "nessuna leva arriva al +200,1%: senza leva non si guadagna, e la leva fa perdere di più.")
        else:
            out.append(testa + f"nessuna leva arriva al +200,1%: il massimo è {_pc(lv['massimo'])} con una leva di "
                       f"{_n(lv['leva_massimo'])} (oltre, le perdite mangiano il conto).")
    return out


def righe_hlc3(ric: dict, tassi: pd.Series) -> list[str]:
    out = []
    for v in VARIANTI:
        p, h = ric["parti"][nome_serie(v)], ric["hlc3"][v]
        go = {k: oltre_i_contanti(x, tassi) for k, x in h["g"].items()}
        a = p["ops"][["giorno", "t_in", "verso"]].apply(tuple, axis=1)
        b = h["ops"][["giorno", "t_in", "verso"]].apply(tuple, axis=1)
        uguali = len(set(a) & set(b))
        out.append(f"* **Variante {v}, VWAP (H+L+C)/3**: Sharpe oltre i contanti con i costi **{sr(go['costi']):.2f}** (con (O+H+L+C)/4 "
                   f"{sr(p['e']['go']['costi']):.2f}), senza costi {sr(go['senza costi']):.2f}, costi doppi {sr(go['costi doppi']):.2f}; "
                   f"guadagno totale con i costi {tot(h['g']['costi']):+.1%}; {len(h['ops'])} operazioni (con (O+H+L+C)/4 "
                   f"{len(p['ops'])}, con lo stesso ingresso {uguali}); prima dei costi {p068.media_pb(h['ops']['lordo'])}"
                   f"{p068.t_per_giorno(h['ops'])}.")
    return out


def righe_dei_dati(c: dict) -> list[str]:
    ric, vid, nuo = c["ric"], c["video"], c["nuovi"]
    cal = ric["cal"]
    anticipate = sum(1 for g in cal if pd.Timestamp(ric["cal_df"].loc[g, "chiusura"]).tz_convert(NY).time() != time(16, 0))

    def fonte(f: Mapping) -> str:
        return "/".join(f"{k} {n} anni" for k, n in Counter(f.values()).items()) or "nessun minuto"

    def fraz(x: Sequence) -> str:
        return ", ".join(f"{d} ({r:g})" for d, r in x) or "nessuno"
    zero = [f"{n} {k} il {d}" + (" (la condizione 3 non passa)" if k == "costi doppi" else "")
            for n, p in ric["parti"].items() for k, d in azzerati(p["out"]).items()]
    zero += [f"{nome_serie(v)} con il VWAP (H+L+C)/3 {k} il {d}" for v, h in ric["hlc3"].items() for k, d in h["azzerati"].items()]
    for nome, x in (("il periodo del video", vid["letture"]), ("il tratto", vid["letture_t"]),
                    ("i giorni nuovi", nuo["letture"] if nuo["cal"] else {})):
        zero += [f"{nome}, {v}{'' if w == 'ohlc4' else ' con il VWAP (H+L+C)/3'}, {k} il {d}" for (w, v), y in x.items()
                 for k, d in y["chiusi"].items()]
    righe = [
        (f"* **Il 2016-2024**: {len(cal)} giorni di borsa dal {cal[0]} al {cal[-1]} ({anticipate} chiusure anticipate); MS con candele in "
         f"{len(ric['info']['giorni'])} giorni ({ric['info']['incompleti']} con blocchi senza minuti), {ric['info']['candele']} candele; "
         f"i minuti: {fonte(ric['fonte'])}; frazionamenti {fraz(ric['fraz'])}."),
        (f"* **Il periodo del video**: {len(vid['cal'])} giorni di borsa dal {vid['cal'][0]} al {vid['cal'][-1]} (in contanti alla "
         f"chiusura del {vid['prima']}); MS con candele in {len(vid['info']['giorni'])} giorni ({vid['info']['incompleti']} con blocchi "
         f"senza minuti); la EMA continua dalle candele dal {RISCALDAMENTO_DAL}; frazionamenti {fraz(vid['fraz'])}. Il tratto: "
         f"{len(vid['tratto'])} giorni dal {vid['tratto'][0] if vid['tratto'] else '—'} al {vid['tratto'][-1] if vid['tratto'] else '—'} "
         f"(in contanti alla chiusura del {vid['prima_t']})."),
    ]
    if nuo["cal"]:
        righe.append(f"* **I giorni nuovi**: {len(nuo['cal'])} giorni di borsa dal {nuo['cal'][0]} al {nuo['cal'][-1]} (l'ultima seduta "
                     f"chiusa prima del calcolo, {pd.Timestamp(nuo['adesso']).tz_convert('UTC'):%Y-%m-%d %H:%M} UTC); MS con candele in "
                     f"{len(nuo['info']['giorni'])} giorni ({nuo['info']['incompleti']} con blocchi senza minuti); frazionamenti "
                     f"{fraz(nuo['fraz'])}.")
    else:
        righe.append("* **I giorni nuovi**: nessuna seduta chiusa dal 1° ottobre 2026 prima del calcolo.")
    righe += [
        (f"* **Lo scarto di MS** (metà per lato): **{ric['mezzo'] / PB:.3f} punti base**, {ric['fonte_scarto']} "
         f"({len(ric['campione'])} primi giorni dei trimestri del 2016-2024); lo stesso nei periodi da leggere."),
        ("* **Il conto arriva a zero o sotto e si chiude** (le commissioni sulle azioni arrotondate per eccesso e lo scarto su un conto "
         "che scende): quel giorno −100%, poi 0; senza la chiusura, come nella prova 68, dal giorno dopo i rendimenti di quella versione "
         "sarebbero stati esattamente quelli senza costi; con i costi doppi a zero la condizione 3 dell'esame non passa: "
         + ("; ".join(zero) if zero else "in nessuna versione") + "."),
        ("* **I tagli controllati**: il 2016-2024 dal 1° gennaio 2016 al 31 dicembre 2024; il periodo del video dal 1° dicembre 2024 (solo "
         "la EMA) al 27 febbraio 2026; i giorni nuovi dal 1° ottobre 2026; nessun giorno dal 28 febbraio al 30 settembre 2026."),
    ]
    return righe


def titolo_parte(p: dict) -> str:
    return f"MS, variante {p['variante']} ({VARIANTI[p['variante']]})"


def testo_risultati(c: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    parti, tassi, vid, nuo = c["parti"], c["tassi"], c["video"], c["nuovi"]
    blocchi, letture = [], []
    for nome, p in parti.items():
        blocchi += [f"### {nome} — {titolo_parte(p)}", "", *p068.tabella(p), "", *confronti.righe(p["e"]["go"]["costi"], p["e"]["spy_o"]),
                    "", riga_miscela(p["mi"]), ""]
        letture += [f"### {nome} — {titolo_parte(p)}", "", *p068.righe_letture(p, tassi), ""]
    passa = [n for n, p in parti.items() if p["e"]["passa"] or p["mi"]["entra"]]
    nuovi = (["## I giorni nuovi, da leggere (non decidono)", "",
              (f"Dal {nuo['cal'][0]} al {nuo['cal'][-1]}, un conto da 10'000 dollari senza leva; la EMA dalla prima candela del 1° "
               "ottobre. Gli stessi numeri del periodo del video."), "", *tabella_video(nuo["letture"], nuo["tenere"], False), ""]
             if nuo["cal"] else ["## I giorni nuovi, da leggere (non decidono)", "", "Nessuna seduta chiusa dal 1° ottobre 2026.", ""])
    return [
        "# Prova 68b — risultati", "",
        (f"Calcolato da `python -m stock.prove.p068b` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         "`P068b_video_su_ms.md` (committate prima) e il calcolo della prova 68 (`p068.py`). Il calendario, le barre al minuto e al giorno "
         "(come scambiate, feed «sip»), le azioni societarie e le quotazioni per lo scarto di MS da Alpaca; "
         f"{c['fonte_tassi']}. **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). "
         f"Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i contanti (le serie salvate prima del lancio più le 4 della prova). "
         "**Il periodo del video è l'apertura del periodo chiuso solo per MS, decisa dal proprietario il 6 dicembre 2026: si legge e non "
         "decide niente.**"), "",
        "**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):", "",
        *AMBIGUITA, "",
        "Quelle della prova 68, che valgono anche qui (per un titolo solo):", "", *p068.AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c), "",
        "## In breve (il 2016-2024, decide)", "",
        ("| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / "
         "campionamenti | Miscela |"), "|---|---|---|---|---|---|---|---|---|",
        *(p068.riga_sintesi(n, p) for n, p in parti.items()), "",
        "## L'esame da sola e quello della miscela (il 2016-2024)", "", *blocchi,
        "## Il periodo del video, da leggere (non decide)", "",
        (f"Dal {vid['cal'][0]} al {vid['cal'][-1]}, un conto da **10'000 dollari senza leva** (ogni posizione il 98% del conto), i costi "
         "della prova; i numeri del video dalla sua seconda immagine. Il tenere MS e lo SPY sugli stessi giorni, con i dividendi."), "",
        *tabella_video(vid["letture"], vid["tenere"], True), "",
        f"### Il tratto dal {TRATTO_DAL} al {TRATTO_AL} (le due date leggibili del video)", "",
        "Un conto nuovo da 10'000 dollari (i numeri del video sono di tutto il suo periodo: qui non si mettono accanto).", "",
        *tabella_video(vid["letture_t"], vid["tenere_t"], False), "",
        "### La leva che servirebbe per il +200,1% del video (solo un conto)", "", *righe_leva(vid["letture"]), "",
        *nuovi,
        "## Da leggere accanto (il 2016-2024, non cambiano l'esito)", "", *letture,
        "### Il VWAP su (massimo + minimo + chiusura)/3", "", *righe_hlc3(c["ric"], tassi), "",
        "## Esito", "",
        *(f"* **{n}** ({titolo_parte(p)}): da sola {esito(p['e']['passa'])}; miscela "
          f"{'entra (prima il revisore)' if p['mi']['entra'] else 'non entra'}." for n, p in parti.items()), "",
        (f"Passano un esame: {', '.join(passa)}. Prima il revisore separato; il periodo chiuso è già usato qui per il controllo del video: "
         "la conferma verrebbe solo dai giorni in avanti." if passa else "Nessuna delle due serie passa un esame."),
        "Il periodo del video e i giorni nuovi si leggono e non decidono.", "",
        ("Nel conto: 5 prove (2 varianti, ciascuna da sola e per la miscela, più l'apertura del periodo chiuso solo per MS); il VWAP su "
         "(H+L+C)/3 è una lettura e non conta.")]


def righe_corte(c: dict) -> list[str]:
    out = []
    for n, p in c["parti"].items():
        out.append(f"{n}: Sharpe {sr(p['e']['go']['costi']):.2f} (SPY {sr(p['e']['spy_o']):.2f}), corretto "
                   f"{p['e']['ast']['sharpe_corretto']:.2f}, doppi {sr(p['e']['go']['costi doppi']):.2f}, trimestri {p['e']['quota']:.0%} → "
                   f"{esito(p['e']['passa'])}; miscela → {esito(p['mi']['entra'])}; {len(p['ops'])} operazioni, prima dei costi "
                   f"{p['ops']['lordo'].mean() / PB:+.2f} pb")
    for nome, chiave, ten in (("video", "letture", "tenere"), ("tratto", "letture_t", "tenere_t")):
        for v in VARIANTI:
            x = c["video"][chiave][("ohlc4", v)]
            out.append(f"{nome} {v}: {_pc(x['guadagno'])} ({_n(x['netto'], '+,.0f')} $), {x['operazioni']} operazioni, vincenti "
                       f"{_pc(x['vincenti'], False)}, Sharpe {_n(x['sharpe'])} / TV {_n(x['sharpe_tv'])}, perdita {_pc(x['perdita'])}, "
                       f"G/P {_n(x['pf'])}; tenere MS {_pc(c['video'][ten]['MS']['guadagno'])}"
                       + (" (video: +200.1%, 174, 55.8%)" if nome == "video" else ""))
    lv = [c["video"]["letture"][("ohlc4", v)]["leva"] for v in VARIANTI]
    out.append("leva per il +200,1%: " + "; ".join(f"{v} {_n(x['leva'])} (massimo {_pc(x['massimo'])})" for v, x in zip(VARIANTI, lv)))
    if c["nuovi"]["cal"]:
        for v in VARIANTI:
            x = c["nuovi"]["letture"][("ohlc4", v)]
            out.append(f"nuovi {v} ({len(c['nuovi']['cal'])} giorni): {_pc(x['guadagno'])}, {x['operazioni']} operazioni, vincenti "
                       f"{_pc(x['vincenti'], False)}; tenere MS {_pc(c['nuovi']['tenere']['MS']['guadagno'])}")
    else:
        out.append("giorni nuovi: nessuna seduta chiusa")
    h = c["ric"]["hlc3"]
    out.append("VWAP (H+L+C)/3 nel 2016-2024: " + "; ".join(
        f"{v} Sharpe {sr(oltre_i_contanti(h[v]['g']['costi'], c['tassi'])):.2f}" for v in VARIANTI))
    return out


def _main(finta: bool = False) -> None:
    if not finta:
        p068._INIZIO[:] = [datetime.now(UTC)]
    c = calcola(finta)
    tassi = c["tassi"]
    prima = {k: v for k, v in carica_serie().items() if not k.startswith(PREFISSO)}
    nuove = p068.serie_nuove(c["parti"], prima["P025_miscela"])
    for k, v in nuove.items():
        controlla_date(v.index, DECIDE_DAL, FINO, f"la serie {k}")
    if finta:                                                  # nella prova locale niente si scrive: le 4 serie in memoria
        tutte = {**prima, **nuove}
    else:
        for k, v in nuove.items():
            salva_serie(k, v)
        salvate = carica_serie()
        tutte = {k: salvate[k] for k in [*prima, *nuove]}
    p068.esami(c, tutte, tassi)
    chiusi_nell_esame(c["parti"])
    corto = righe_corte(c)
    if finta:
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print("\n".join(corto))
        return
    RISULTATI.write_text("\n".join(testo_risultati(c, tutte)) + "\n")
    print("\n".join(corto + [f"risultati in {RISULTATI.name}"]))


def main(finta: bool = False) -> None:
    """Come `_main`; le fermate delle funzioni della prova 68 si dicono della prova 68b."""
    try:
        _main(finta)
    except SystemExit as e:
        if isinstance(e.code, str) and e.code.startswith("prova 68 fermata"):
            raise SystemExit("prova 68b fermata" + e.code[len("prova 68 fermata"):]) from None
        raise


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
