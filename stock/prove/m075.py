"""Misura 75 — i giorni nuovi dal 1° ottobre 2026, a tavolino: le sei parti della miscela del demo e la miscela contro tutte le finestre
della stessa lunghezza del 2016-2024; e il demo contro le sue regole, sera per sera (idea I75; regole: `M075_giorni_nuovi.md`, scritte e
committate prima del calcolo).

    python -m stock.prove.m075            # servono le chiavi di Alpaca e l'archivio della ricerca: gira su GitHub (azioni-ricerca)
    python -m stock.prove.m075 --finta    # prova del programma in locale, senza rete, con prezzi finti (non è il risultato; non scrive
                                          # niente nel repository)

È una misura, non una prova: nessun esame, nessuna serie nel conto dell'asticella (niente in `serie/`), nessuna decisione. **Il periodo
chiuso resta chiuso**: nessun rendimento di una strategia prima del 1° ottobre 2026 si calcola, si salva o si stampa (`solo_giorni_nuovi`,
`controlla_partenza`, `solo_passato_di_ricerca`); i prezzi di prima servono solo per gli indicatori (le 22 chiusure della calma, le 200
sedute dell'ampiezza). I prezzi dei giorni nuovi stanno in tipi d'archivio nuovi (`TIPO_GIORNO`, `TIPO_AZIONI`, `TIPO_MINUTI`), fuori dal
repository. Nei risultati solo numeri nostri (rendimenti, quote, percentili, beta, conteggi), mai un prezzo.
"""
from __future__ import annotations

import bisect
import json
import math
import os
import re
import sys
import tempfile
import zlib
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view

from stock.dati import alpaca, archivio, controlli, fomc
from stock.dati.integrazioni import azioni_complete
from stock.prove.p001 import (CAPITALE, IB_FISSO, MEZZO_SCARTO, NY, PB, QUI, carica_serie, comprare_e_tenere,
                              rendimenti_giornalieri)
from stock.prove.p003 import prepara_titolo, rendimenti
from stock.prove.p025 import PARTI
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine, simula
from stock.simulatore.portafoglio import simula_conto
from stock.strategie import ampiezza as amp
from stock.strategie import calendario as calen
from stock.strategie import notte
from stock.strategie import ultima_mezzora as um
from stock.strategie.tendenza import strategia_calma

RISULTATI = QUI / "M075_risultati.md"
AVANTI = QUI.parent / "avanti"
DIARIO_ARCHIVIO = AVANTI / "archivio" / "2026-12-04" / "miscela_diario.csv"
DIARIO_NUOVO = AVANTI / "miscela_diario.csv"
MEMBRI_DEMO = AVANTI / "sp500_membri.csv"
FONTE_MEMBRI_DEMO = AVANTI / "sp500_membri_fonte.json"
COMPOSIZIONE_RICERCA = Path.home() / "stock_dati" / "sp500_storico.csv"        # quella di `p011.membri_dell_indice`

PRIMO = date(2026, 10, 1)              # il primo giorno con un rendimento
CHIUSO_DAL = date(2025, 1, 1)          # il periodo chiuso: dal 2 gennaio 2025 al 30 settembre 2026
FINE_RICERCA = date(2024, 12, 31)      # le serie salvate del passato finiscono qui
INIZIO_INDICI = date(2026, 8, 1)       # SPY e QQQ: le 22 chiusure della calma prima della prima decisione (solo indicatori)
INIZIO_MEMBRI = date(2025, 11, 1)      # i membri: le 200 sedute dell'ampiezza prima del 30 settembre (solo indicatori)
# tipi d'archivio nuovi per i giorni nuovi (non quelli della ricerca 2016-2024, non quelli `_chiuso`)
TIPO_GIORNO, TIPO_AZIONI, TIPO_MINUTI = "1Day_raw_nuovi", "azioni_nuovi", "1Min_raw_nuovi"
TIPI_VIETATI = {"1Day_raw", "1Day_split", "1Day_all", "1Min_raw", "azioni", "1Day_raw_chiuso", "azioni_chiuso"}
assert not {TIPO_GIORNO, TIPO_AZIONI, TIPO_MINUTI} & TIPI_VIETATI

INDICI = ("SPY", "QQQ")
MISCELA = "P025_miscela"
SERIE = [*PARTI, MISCELA]
COMUNICATI = sorted(set(fomc.COMUNICATI + fomc.COMUNICATI_CHIUSO + fomc.COMUNICATI_AVANTI))
# le regole delle prove 15 e 16 (i valori predefiniti di `tendenza.strategia_calma` e `ampiezza.strategia`)
SEDUTE_CALMA, OBIETTIVO_CALMA, MASSIMO_CALMA = 21, 0.16, 1.5
SOGLIA_AMPIEZZA, ALTA, BASSA = 0.5, 0.98, 0.49
QUOTA = 0.98
SOGLIA = 0.10                          # la soglia dei piccoli ordini: il 10% del conto (della parte)
INTERESSE_P015, LEVA_P015 = 0.06, 1.5
# gli ordini del passato, dai risultati committati: prova 7 «Eventi tenuti 71» per titolo (un ingresso e un'uscita per evento),
# prove 15 e 16 «Ordini eseguiti» (`P007_risultati.md`, `P015_risultati.md`, `P016_risultati.md`)
ORDINI_PASSATO = {"P007_SPY": 2 * 71, "P007_QQQ": 2 * 71, "P015_SPY": 126, "P015_QQQ": 164, "P016_SPY": 15, "P016_QQQ": 15}
CODA = 0.05                            # la segnalazione: sotto il 5° percentile, fuori dal 5°-95°
TOLLERANZA_CALMA = 0.02
TOLLERANZA_AMPIEZZA = 2.0              # punti percentuali
LEVA_DEMO = 1.5                        # il demo dal 7 dicembre 2026 (solo «da leggere» accanto al diario nuovo)
MARGINE_CHIUSURA = pd.Timedelta(minutes=16)
FINE_DOPO_BORSA = "20:00"
ARROTONDAMENTO_CALMA = 0.00005         # il demo salva la quota della calma con 4 decimali
VARIANZA_MINIMA = 1e-12                # sotto, lo SPY è fermo: niente beta
COPERTURA_MINIMA = 0.90                # il controllo dei dati del demo: almeno il 90% dei membri
TITOLO = "# Misura 75 — i giorni nuovi dal 1° ottobre 2026, e il demo contro le sue regole: risultati"

AMBIGUITA = [
    ("* **Il confronto della calma con il demo** (la scelta che pesa di più). Nel diario la calma è la quota *tenuta* dal demo, che "
     "cambia solo se la quota nuova si sposta di più del 10% del conto (|nuova − tenuta| × 0,98 > 0,10, `avanti/miscela.py`); quando non "
     "la cambia, il diario non scrive la quota calcolata. Si confronta quindi **sera per sera, partendo dalla quota tenuta dal demo la "
     "sera prima** («le regole della ricerca sugli stessi giorni»: una quota sbagliata si vede in un giorno solo): le sere in cui il demo "
     "cambia la quota, la quota del demo contro quella della ricerca dello stesso giorno, entro 0,02 (e il cambio deve superare la "
     "soglia); le sere di decisione in cui il demo non la cambia, va bene se una quota entro 0,02 da quella della ricerca resta dentro la "
     "soglia (|ricerca − tenuta| − 0,02 ≤ 0,10 / 0,98); le altre sere la quota non deve cambiare. Non si confronta con il percorso a "
     "tavolino dal 1° ottobre: il demo è partito l'11 novembre con le sue quote (deviazione scritta in `MISCELA.md`), e le differenze "
     "sarebbero tutte della partenza, non del codice."),
    ("* **L'arrotondamento della calma** (dopo la revisione): il demo salva la quota con 4 decimali, quindi nei controlli della soglia "
     "sulla quota del diario si dà il margine di mezzo decimo di millesimo: un cambio è «sotto la soglia» solo se (|tenuta − prima| + "
     "0,00005) × 0,98 ≤ 0,10, e nelle sere senza cambio il margine si toglie anche dalla distanza dalla soglia."),
    ("* **La prima sera di ogni diario** (dopo la revisione) è la partenza del demo: alla prima sera il demo decide subito la calma e "
     "l'ampiezza (`MISCELA.md`, «La partenza»; deviazione scritta). Va in una sezione sua, con i confronti delle quote e il loro esito, "
     "ma **fuori dalle differenze oltre la tolleranza e fuori dal conto degli errori possibili**; a schermo si dice se una quota di quella "
     "sera è oltre la tolleranza."),
    ("* **Le sere di decisione.** Del demo: una sera con «calma {…}» nelle note ha ricalcolato la calma, una con «ampiezza …%» "
     "l'ampiezza. Della ricerca: l'ultimo giorno di borsa della settimana (la seduta dopo è in un'altra settimana) e del mese. Con più "
     "righe «sera» nello stesso giorno (una sera rifatta a mano) le decisioni si contano una volta per giorno; le quote su ogni riga. La "
     "sera di decisione della ricerca senza la nota del demo si confronta anche nelle quote, come una sera di decisione."),
    ("* **Le sere mancanti** (dopo la revisione): il confronto va su tutte le sedute del calendario di Alpaca fra la prima e l'ultima sera "
     "del diario. Una seduta senza riga «sera» si scrive «sera mancante»; se era una sera di decisione della ricerca conta come "
     "differenza, salvo che la prima sera dopo nel diario riprenda quella decisione con la nota «calma decisa in ritardo» (o «ampiezza "
     "decisa in ritardo»). La sera che riprende in ritardo resta una differenza sulle sere di decisione, con la sua causa."),
    ("* **Le cause** (dopo la revisione): si scrive una causa solo se spiega davvero la differenza: la decisione in ritardo (nota del "
     "diario), l'ingresso della banca centrale saltato (riga «SALTATA»), l'ampiezza della ricerca a meno di 2 punti dal 50%, l'elenco "
     "dei membri del demo letto dopo quella sera (con quanti titoli sono entrati e usciti all'ultima lettura). Altrimenti «causa non "
     "trovata dal programma»."),
    ("* **La banca centrale nel confronto**: la sera della vigilia di un comunicato la regola è dentro (si compra alle 14:00 e si tiene "
     "la notte), le altre sere fuori. **L'ampiezza nel confronto**: la quota del demo deve essere uguale a quella della ricerca (0,98 dal "
     "50% in su, 0,49 sotto) anche quando l'ampiezza è a meno di 2 punti dal 50% (la causa lo dice); la quota dei membri sopra la media "
     "si confronta dove il diario la scrive, con il numero del diario (arrotondato a un decimale), entro 2 punti. «Entro» vuol dire ≤."),
    ("* **I titoli che contano nell'ampiezza** (dopo la revisione): per ogni sera si scrive quanti membri hanno 200 chiusure valide su "
     "quanti membri ha l'elenco; sotto il 90% (il controllo dei dati del demo) la sera è «non confrontabile». Nei giorni di decisione a "
     "tavolino sotto il 90% si scrive un avviso e si va avanti (la regola della prova 16 non ha quel controllo)."),
    ("* **I diari**: sempre l'archivio fino al 4 dicembre; dopo la ripartenza anche il diario nuovo (`avanti/miscela_diario.csv`) quando "
     "ha righe «sera», con le stesse tolleranze (la sua prima sera è la partenza del demo nuovo). Le regole dicono «invece "
     "dell'archivio»: l'archivio non cambia e rifarlo non costa niente, quindi resta (un controllo in più, non in meno)."),
    ("* **L'elenco dei membri**: quello della ricerca (`p011.membri_dell_indice`) copre un giorno se il file della composizione ha una "
     "data uguale o successiva; altrimenti l'elenco del demo di oggi (`avanti/sp500_membri.csv`, con la sua data di lettura), che per i "
     "giorni prima della lettura può avere qualche titolo entrato dopo (pochi su 503). I titoli senza prezzi su Alpaca, o senza 200 "
     "chiusure, non contano (come `ampiezza.serie_ampiezza`); si scrive quanti sono."),
    ("* **L'ultima seduta chiusa**: la più recente del calendario di Alpaca finita, dopo borsa compreso (le 20:00 di New York), almeno "
     "16 minuti prima del calcolo (il limite del piano gratuito di Alpaca sui dati recenti): la barra del giorno non cambia più. Se le "
     "barre al giorno di SPY o QQQ, o quelle al minuto della seduta usate dalla prova 7, non arrivano a quella seduta, il calcolo si "
     "ferma (dopo la revisione)."),
    ("* **La partenza.** La calma: la quota decisa l'ultimo giorno di borsa della settimana prima del 1° ottobre, con le 21 sedute fino a "
     "quel giorno; le azioni si contano con la chiusura dell'ultimo giorno di borsa prima del 1° ottobre e il capitale di 100'000 (quota × "
     "98% del conto, come `strategia_calma`) e si comprano all'apertura del 1° ottobre con i costi. L'ampiezza: la decisione dell'ultimo "
     "giorno di borsa di settembre, la stessa che la regola prende quella sera. Gli ordini della partenza contano fra gli ordini."),
    ("* **Il primo giorno**: le parti entrano all'apertura del 1° ottobre, quindi il loro rendimento del 1° ottobre va dall'apertura (con "
     "i costi) alla chiusura; quello dello SPY e del QQQ da chiusura a chiusura, come lo SPY delle prove. Guadagno e differenza contano "
     "dal 1° ottobre; **il beta dei giorni nuovi si calcola dal giorno di borsa dopo** (il giorno d'ingresso resta fuori, dopo la "
     "revisione), e allo stesso modo il beta di ogni finestra del passato lascia fuori il suo primo giorno (finestre di N sedute, beta "
     "sulle ultime N − 1)."),
    ("* **La banca centrale a tavolino**: contano i comunicati dopo il 1° ottobre fino all'ultima seduta chiusa; un comunicato dopo "
     "l'ultima seduta non entra, anche se la vigilia è dentro («solo se il calcolo arriva fin lì»). Un giorno con meno del 95% dei minuti "
     "salta l'evento, come la prova 7."),
    ("* **Giorni investiti ed esposizione**: un giorno è investito se la parte ha azioni alla chiusura del giorno prima o in un momento "
     "del giorno (per la prova 7, a una barra al minuto); l'esposizione è il valore delle azioni diviso il valore della parte alla "
     "chiusura, in media sui giorni. Per la miscela: la media delle esposizioni delle sei parti; un giorno è investito se almeno una parte "
     "lo è; gli ordini sono la somma delle sei."),
    ("* **Il percentile**: la quota delle finestre del passato con un valore più basso (metà per i pari), in percento. Il 5° percentile "
     "della differenza e l'intervallo del beta dal 5° al 95° sono quantili delle finestre del passato con l'interpolazione lineare "
     "(`numpy.quantile`); «sotto» e «fuori» sono stretti; nei risultati accanto al percentile ci sono il valore della serie e quello della "
     "soglia. Il beta è cov(serie, SPY) / var(SPY) sui rendimenti di ogni giorno; con la varianza dello SPY fino a 1e-12 (lo SPY fermo, "
     "anche con gli errori di arrotondamento) non c'è beta: la finestra non conta, e sui giorni nuovi è solo un **avviso** che non rende "
     "la serie «da guardare» (valgono solo le due condizioni delle regole)."),
    ("* **Le finestre del passato**: sui giorni che hanno sia la serie salvata sia il rendimento dello SPY del passato "
     "(`p001.comprare_e_tenere`, l'archivio della ricerca 2016-2024 con i dividendi aggiunti a mano): un giorno senza il rendimento dello "
     "SPY (il primo dell'archivio) resta fuori; il primo e l'ultimo giorno di partenza sono nella tabella. N è il numero delle sedute "
     "nuove di ciascuna serie (le stesse per tutte, se nessun giorno manca). Lo SPY e il QQQ «da leggere»: tutte le finestre di N sedute "
     "del loro 2016-2024."),
    ("* **Gli ordini del passato per N sedute**: gli ordini dei risultati committati (prova 7: due per evento, 71 eventi per titolo; prove "
     "15 e 16: «Ordini eseguiti») diviso i giorni della serie salvata, per N. La miscela: la somma delle sei."),
    ("* **La miscela sui giorni nuovi**: la media di ogni giorno delle sei serie con i costi (come `p025.py`), sui giorni che le hanno "
     "tutte e sei; senza leva, contanti a zero come nelle prove 7, 15 e 16."),
    ("* **I dividendi** (dopo la revisione): le prove e il simulatore li contano il giorno di stacco. Se nella finestra un dividendo di "
     "SPY o QQQ ha la data di stacco ma non è pagato entro il giorno del calcolo (data di pagamento di Alpaca, `alpaca.dividendi_pagati`), "
     "o la data di pagamento manca, si scrive un avviso; non cambia il calcolo."),
    ("* **Il valore del demo contro la miscela a tavolino** (da leggere): dal valore della prima sera del diario (l'ultima riga di ogni "
     "giorno); i giorni a tavolino fra due sere del diario si compongono. Per il diario nuovo anche 1,5 volte la miscela (la leva "
     "moltiplica e basta, misura 85). **I prezzi a cui il demo ha comprato e venduto** non ci sono: il diario non li scrive e il conto "
     "demo vecchio non si legge più (`avanti/archivio/2026-12-04/LEGGIMI.md`)."),
]


class PeriodoChiuso(RuntimeError):
    """Un rendimento di una strategia prima del 1° ottobre 2026, o una serie del passato oltre il 2024: il calcolo si ferma."""


# --- senza rete: il periodo chiuso resta chiuso -------------------------------------------------------------------------------------
def _data(x) -> date:
    return x.date() if isinstance(x, datetime) else x


def solo_giorni_nuovi(serie: pd.Series, nome: str) -> pd.Series:
    """La serie dei rendimenti di una strategia sui giorni nuovi; se ha anche un solo giorno prima del 1° ottobre 2026, si ferma tutto."""
    prima = sorted(_data(d) for d in serie.index if _data(d) < PRIMO)
    if prima:
        raise PeriodoChiuso(f"{nome}: {len(prima)} rendimenti prima del {PRIMO} (il primo {prima[0]}): il periodo chiuso resta chiuso")
    return serie


def solo_passato_di_ricerca(serie: pd.Series, nome: str) -> pd.Series:
    """Una serie salvata del passato: solo giorni fino al 31 dicembre 2024 (mai il periodo chiuso)."""
    dopo = sorted(_data(d) for d in serie.index if _data(d) > FINE_RICERCA)
    if dopo:
        raise PeriodoChiuso(f"{nome}: {len(dopo)} giorni dopo il {FINE_RICERCA} (il primo {dopo[0]}) in una serie del passato")
    return serie


def controlla_partenza(nome: str, valore: pd.Series, giorni_esecuzioni) -> None:
    """Prima del 1° ottobre la parte è tutta in contanti (il valore è il capitale) e non esegue ordini: nessun rendimento prima."""
    prima = valore[np.array([_data(d) < PRIMO for d in valore.index], dtype=bool)]
    if len(prima) and (np.abs(prima.to_numpy(float) - CAPITALE) > 1e-6).any():
        raise PeriodoChiuso(f"{nome}: il valore prima del {PRIMO} non è il capitale (una posizione prima della partenza)")
    presto = sorted(_data(d) for d in giorni_esecuzioni if _data(d) < PRIMO)
    if presto:
        raise PeriodoChiuso(f"{nome}: ordini eseguiti prima del {PRIMO} (il primo {presto[0]})")


# --- senza rete: il calendario e la partenza ---------------------------------------------------------------------------------------
def dopo_di(giorno: date, calendario: list[date]) -> date:
    """Il giorno di borsa dopo `giorno` (che può non essere di borsa)."""
    k = bisect.bisect_right(calendario, giorno)
    if k >= len(calendario):
        raise ValueError(f"il calendario finisce prima del giorno di borsa dopo il {giorno}")
    return calendario[k]


def primo_di_borsa(calendario: list[date], dal: date) -> date:
    return calendario[bisect.bisect_left(calendario, dal)]


def giorno_partenza(calendario: list[date], primo: date = PRIMO) -> date:
    """L'ultimo giorno di borsa prima di `primo`: la sera in cui si decidono gli ordini della partenza."""
    prima = [d for d in calendario if d < primo]
    if not prima:
        raise ValueError(f"il calendario non ha giorni prima del {primo}")
    return max(prima)


def giorno_calma_partenza(calendario: list[date], primo: date = PRIMO) -> date:
    """L'ultimo giorno di borsa della settimana prima di quella di `primo`."""
    return giorno_partenza(calendario, primo - timedelta(days=primo.weekday()))


def giorno_ampiezza_partenza(calendario: list[date], primo: date = PRIMO) -> date:
    """L'ultimo giorno di borsa del mese prima di quello di `primo`."""
    return giorno_partenza(calendario, primo.replace(day=1))


def fed_alla_partenza(calendario: list[date], comunicati, primo: date = PRIMO) -> str:
    """La regola della banca centrale alla partenza: «fuori» se il primo giorno non è la vigilia né il giorno di un comunicato. Negli
    altri casi le regole non dicono come entrare: ci si ferma."""
    p = primo_di_borsa(calendario, primo)
    if p in comunicati or dopo_di(p, calendario) in comunicati:
        raise ValueError(f"il {p} è la vigilia o il giorno di un comunicato: le regole della misura 75 non dicono come partire")
    return "fuori"


def decisioni_ricerca(giorno: date, calendario: list[date]) -> dict[str, bool]:
    """Le sere di decisione delle regole: la calma l'ultimo giorno di borsa della settimana, l'ampiezza l'ultimo del mese."""
    d = dopo_di(giorno, calendario)
    return {"calma": d.isocalendar()[:2] != giorno.isocalendar()[:2], "ampiezza": (d.year, d.month) != (giorno.year, giorno.month)}


def fine_mese_fra(calendario: list[date], dal: date, al: date) -> list[date]:
    return [d for d in calendario if dal <= d <= al and decisioni_ricerca(d, calendario)["ampiezza"]]


def fed_ricerca(giorno: date, calendario: list[date], comunicati) -> float:
    """La regola della prova 7 alla sera: dentro (1) la sera della vigilia di un comunicato, fuori (0) le altre."""
    return 1.0 if dopo_di(giorno, calendario) in comunicati else 0.0


def ultima_seduta_chiusa(cal: pd.DataFrame, adesso: pd.Timestamp) -> date:
    """L'ultima seduta finita: chiusa, e finito anche il dopo borsa (le 20:00 di New York), da almeno 16 minuti."""
    chiuse = [d for d in cal.index
              if max(cal.loc[d, "chiusura"], pd.Timestamp(f"{d} {FINE_DOPO_BORSA}", tz=NY)) + MARGINE_CHIUSURA <= adesso]
    if not chiuse:
        raise ValueError("nessuna seduta chiusa nel calendario")
    return max(chiuse)


# --- senza rete: le regole ------------------------------------------------------------------------------------------------------------
def quota_calma(rett: pd.Series, giorno: date) -> float:
    """Prova 15, come `strategia_calma`: 16% / volatilità annua delle ultime 21 sedute fino a `giorno` compreso, al massimo 1,5. Senza la
    chiusura di quel giorno o senza 22 chiusure: non calcolabile (nan)."""
    passato = rett.loc[:giorno]
    if passato.empty or passato.index[-1] != giorno or len(passato) < SEDUTE_CALMA + 1:
        return float("nan")
    agitazione = float(passato.iloc[-SEDUTE_CALMA - 1:].pct_change().dropna().std(ddof=1) * np.sqrt(252))
    return min(MASSIMO_CALMA, OBIETTIVO_CALMA / agitazione) if agitazione > 0 else MASSIMO_CALMA


def quota_ampiezza(a: float) -> float:
    """Prova 16: investita al 98% dal 50% dei membri sopra la media in su, al 49% sotto."""
    return ALTA if a >= SOGLIA_AMPIEZZA else BASSA


def con_partenza(decidi, simbolo: str, partenza: date, esposizione: float):
    """La strategia di una parte con la partenza della misura: prima della sera `partenza` niente; quella sera le azioni per
    `esposizione` × il valore della parte alla chiusura (eseguite all'apertura dopo, cioè il 1° ottobre); dopo, le regole di sempre."""
    def strategia(giorno, storia, stato):
        if giorno < partenza:
            return []
        if giorno == partenza:
            h = storia(simbolo)
            if h is None or h.empty or h.index[-1] != giorno:
                raise RuntimeError(f"{simbolo}: manca la chiusura del {partenza}, la sera della partenza")
            q = math.floor(esposizione * stato.valore() / float(h["close"].iloc[-1]))
            return [(simbolo, Ordine(q, "mercato", etichetta="partenza"))] if q > 0 else []
        return decidi(giorno, storia, stato)
    return strategia


# --- senza rete: le posizioni e i numeri di una serie --------------------------------------------------------------------------------
def posizioni_giornaliere(esecuzioni: pd.DataFrame, giorni: list[date], frazionamenti: pd.Series | None = None) -> pd.Series:
    """Le azioni in mano alla chiusura di ogni giorno, dalle esecuzioni di `simula_conto` (i frazionamenti come il simulatore)."""
    q = esecuzioni.groupby("giorno")["quantita"].sum() if len(esecuzioni) else pd.Series(dtype=float)
    pos, out = 0.0, {}
    for d in giorni:
        f = float(frazionamenti.get(d, 1.0)) if frazionamenti is not None else 1.0
        if pos and f not in (0.0, 1.0) and not np.isnan(f):
            pos = float(np.trunc(round(pos * f, 9)))
        pos += float(q.get(d, 0.0))
        out[d] = pos
    return pd.Series(out, dtype=float)


def esposizione_e_investiti(posizioni: pd.Series, chiusure: pd.Series, valore: pd.Series) -> tuple[pd.Series, pd.Series]:
    """L'esposizione alla chiusura (azioni × chiusura / valore della parte) e i giorni investiti (azioni ieri sera o stasera)."""
    espo = posizioni * chiusure.reindex(posizioni.index) / valore.reindex(posizioni.index)
    investito = (posizioni != 0) | (posizioni.shift(1).fillna(0.0) != 0)
    return espo, investito


def esposizione_minuti(seduta: pd.DataFrame, esecuzioni: pd.DataFrame, valore: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Come `esposizione_e_investiti` per la prova 7 (barre al minuto): investito se ha azioni a una barra del giorno o ieri sera."""
    if len(esecuzioni):
        q = esecuzioni.groupby("t")["quantita"].sum().reindex(seduta.index, fill_value=0.0)
    else:
        q = pd.Series(0.0, index=seduta.index)
    pos = q.cumsum()
    giorni = pd.Index(seduta.index.tz_convert(NY).date)
    ultima = pos.groupby(giorni).last()
    qualche = (pos != 0).groupby(giorni).any()
    investito = qualche | (ultima.shift(1).fillna(0.0) != 0)
    espo = ultima * seduta["close"].groupby(giorni).last() / valore.groupby(giorni).last()
    return espo, investito


def beta(y, x) -> float:
    """La pendenza della regressione dei rendimenti `y` su quelli dello SPY `x`: cov(x, y) / var(x). Con la varianza dello SPY fino a
    `VARIANZA_MINIMA` (lo SPY fermo, anche con gli errori di arrotondamento) non c'è beta."""
    y, x = np.asarray(y, float), np.asarray(x, float)
    if len(x) < 2 or len(x) != len(y):
        return float("nan")
    xm, ym = x - x.mean(), y - y.mean()
    v = float((xm ** 2).sum())
    return float((xm * ym).sum() / v) if v / (len(x) - 1) > VARIANZA_MINIMA else float("nan")


def numeri(g: pd.Series, spy: pd.Series, espo: pd.Series, investito: pd.Series, ordini: int) -> dict:
    """I numeri della finestra di una serie sui giorni nuovi, sui giorni in comune con lo SPY. Guadagno e differenza da tutti i giorni;
    il beta senza il primo (il giorno d'ingresso: la parte dall'apertura, lo SPY da chiusura a chiusura)."""
    d = pd.concat({"g": g, "spy": spy}, axis=1, join="inner").dropna().sort_index()
    gu, su = float((1 + d["g"]).prod() - 1), float((1 + d["spy"]).prod() - 1)
    return {"giorni": len(d), "dal": d.index.min(), "al": d.index.max(), "guadagno": gu, "spy": su, "differenza": gu - su,
            "investiti": float(investito.reindex(d.index, fill_value=False).astype(bool).mean()),
            "esposizione": float(espo.reindex(d.index).mean()), "ordini": int(ordini),
            "beta": beta(d["g"].iloc[1:], d["spy"].iloc[1:]), "beta_dal": d.index[1] if len(d) > 1 else None}


# --- senza rete: il confronto con il passato ------------------------------------------------------------------------------------------
def finestre(serie: pd.Series, spy: pd.Series, n: int) -> pd.DataFrame:
    """Tutte le finestre di `n` sedute consecutive (una per giorno di partenza) sui giorni in comune: il guadagno della serie, quello
    dello SPY sugli stessi giorni, la differenza e il beta. Il beta lascia fuori il primo giorno della finestra, come sui giorni nuovi."""
    d = pd.concat({"r": serie, "spy": spy}, axis=1, join="inner").dropna().sort_index()
    if n < 3 or len(d) < n:
        raise ValueError(f"finestre di {n} sedute su {len(d)} giorni")
    y, x = sliding_window_view(d["r"].to_numpy(float), n), sliding_window_view(d["spy"].to_numpy(float), n)
    gy, gx = np.prod(1 + y, axis=1) - 1, np.prod(1 + x, axis=1) - 1
    yb, xb = y[:, 1:], x[:, 1:]
    xm, ym = xb - xb.mean(axis=1, keepdims=True), yb - yb.mean(axis=1, keepdims=True)
    v, c = (xm ** 2).sum(axis=1), (xm * ym).sum(axis=1)
    ok = v / (n - 2) > VARIANZA_MINIMA
    b = np.full(len(v), np.nan)
    b[ok] = c[ok] / v[ok]
    return pd.DataFrame({"guadagno": gy, "spy": gx, "differenza": gy - gx, "beta": b},
                        index=pd.Index(list(d.index[: len(d) - n + 1]), name="dal"))


def guadagni_finestre(serie: pd.Series, n: int) -> np.ndarray:
    r = serie.dropna().sort_index().to_numpy(float)
    if n < 1 or len(r) < n:
        raise ValueError(f"finestre di {n} sedute su {len(r)} giorni")
    return np.prod(1 + sliding_window_view(r, n), axis=1) - 1


def percentile(valore: float, passato) -> float:
    """La quota delle finestre del passato con un valore più basso (metà per i pari), in percento."""
    p = np.asarray(passato, float)
    p = p[~np.isnan(p)]
    if not len(p) or valore is None or np.isnan(valore):
        return float("nan")
    return float(100 * ((p < valore).sum() + 0.5 * (p == valore).sum()) / len(p))


def segnalazione(differenza: float, beta_nuovo: float, fin: pd.DataFrame) -> dict:
    """«Da guardare» se (1) la differenza con lo SPY è sotto il 5° percentile delle finestre del passato o (2) il beta è fuori
    dall'intervallo dal 5° al 95° percentile del passato (regole, «La segnalazione»). Un beta non calcolabile è solo un avviso: non
    rende la serie «da guardare»."""
    p5 = float(np.quantile(fin["differenza"].dropna().to_numpy(float), CODA))
    b = fin["beta"].dropna().to_numpy(float)
    b5, b95 = (float(x) for x in np.quantile(b, [CODA, 1 - CODA])) if len(b) else (float("nan"), float("nan"))
    motivi, avvisi = [], []
    if differenza < p5:
        motivi.append("differenza sotto il 5° percentile")
    if np.isnan(beta_nuovo) or np.isnan(b5):
        avvisi.append("beta non calcolabile")
    elif beta_nuovo < b5 or beta_nuovo > b95:
        motivi.append("beta fuori dal 5°-95°")
    return {"da_guardare": bool(motivi), "motivi": motivi, "avvisi": avvisi, "p5_differenza": p5, "beta_5": b5, "beta_95": b95}


# --- senza rete: il demo contro le sue regole -----------------------------------------------------------------------------------------
def leggi_diario(percorso: Path) -> pd.DataFrame:
    """Il diario della miscela con le decisioni lette dalle note: «calma {…}» (calma ricalcolata), «ampiezza 66.5%» (ampiezza
    ricalcolata, con la quota dei membri sopra la media), «calma decisa in ritardo», «ampiezza decisa in ritardo»."""
    d = pd.read_csv(percorso, dtype={"comando": str, "ordini": str, "note": str})
    d["giorno"] = pd.to_datetime(d["giorno"]).dt.date
    d["note"] = d["note"].fillna("")
    d["calma_decisa"] = d["note"].str.contains(r"calma \{", regex=True)
    d["ampiezza_pct"] = d["note"].str.extract(r"ampiezza (\d+(?:\.\d+)?)%", expand=False).astype(float)
    d["ampiezza_decisa"] = d["ampiezza_pct"].notna()
    d["calma_in_ritardo"] = d["note"].str.contains("calma decisa in ritardo")
    d["ampiezza_in_ritardo"] = d["note"].str.contains("ampiezza decisa in ritardo")
    return d


def esito_calma(prima: float | None, h: float, q: float, decisa: bool, prima_sera: bool) -> tuple[str, str]:
    """(esito, spiegazione) della calma di una sera: «uguale», «oltre» la tolleranza o «non confrontabile». `prima` è la quota tenuta
    dal demo la sera prima, `h` quella di stasera, `q` quella della ricerca di stasera. Nei controlli della soglia si dà il margine
    dell'arrotondamento a 4 decimali del demo."""
    if prima_sera or decisa:
        if np.isnan(q):
            return "non confrontabile", "manca la quota della ricerca (prezzi)"
        if prima_sera:
            return ("uguale" if abs(h - q) <= TOLLERANZA_CALMA else "oltre"), f"partenza: demo {h:.4f}, ricerca {q:.4f}"
        if h != prima:                                      # il demo ha cambiato la quota
            if abs(h - q) > TOLLERANZA_CALMA:
                return "oltre", f"cambiata a {h:.4f}, ricerca {q:.4f} (differenza {h - q:+.4f})"
            if (abs(h - prima) + ARROTONDAMENTO_CALMA) * QUOTA <= SOGLIA:
                return "oltre", f"cambiata da {prima:.4f} a {h:.4f} sotto la soglia del 10%"
            return "uguale", f"cambiata a {h:.4f}, ricerca {q:.4f}"
        fuori = max(0.0, abs(q - prima) - TOLLERANZA_CALMA - ARROTONDAMENTO_CALMA) * QUOTA
        if fuori <= SOGLIA:
            return "uguale", f"tenuta {h:.4f}, ricerca {q:.4f}: dentro la soglia"
        return "oltre", f"tenuta {h:.4f}, ricerca {q:.4f}: la regola l'avrebbe cambiata"
    if h != prima:
        return "oltre", f"cambiata da {prima:.4f} a {h:.4f} in una sera senza decisione"
    return "uguale", ""


def esito_ampiezza(prima: float | None, h: float, a: float, pct_demo: float, decisa: bool, prima_sera: bool,
                   conteggio: tuple[int, int] | None = None) -> tuple[str, str]:
    """(esito, spiegazione) dell'ampiezza di una sera: la quota (0,98 o 0,49) uguale; la quota dei membri sopra la media entro 2 punti.
    `conteggio` = (titoli con 200 chiusure valide, membri dell'elenco): sotto il 90% la sera non si confronta."""
    if prima_sera or decisa:
        if a is None or np.isnan(a):
            return "non confrontabile", "manca l'ampiezza della ricerca (prezzi)"
        conta = f"; {conteggio[0]} titoli validi su {conteggio[1]} membri" if conteggio else ""
        if conteggio and conteggio[0] < COPERTURA_MINIMA * conteggio[1]:
            return "non confrontabile", f"solo {conteggio[0]} titoli con 200 chiusure valide su {conteggio[1]} membri (sotto il 90%)"
        attesa = quota_ampiezza(a)
        problemi = []
        if abs(h - attesa) > 1e-9:
            problemi.append(f"quota demo {h:.2f}, ricerca {attesa:.2f}")
        if not np.isnan(pct_demo) and abs(pct_demo - 100 * a) > TOLLERANZA_AMPIEZZA:
            problemi.append(f"membri sopra la media: demo {pct_demo:.1f}%, ricerca {100 * a:.1f}%")
        testo = (f"demo {h:.2f}" + (f" ({pct_demo:.1f}%)" if not np.isnan(pct_demo) else "")
                 + f", ricerca {attesa:.2f} ({100 * a:.1f}%)")
        return ("oltre", "; ".join(problemi) + conta) if problemi else ("uguale", testo + conta)
    if h != prima:
        return "oltre", f"cambiata da {prima:.2f} a {h:.2f} in una sera senza decisione"
    return "uguale", ""


NON_TROVATA = "causa non trovata dal programma: da guardare"


def _causa(voce: str, giorno: date, r, a: float | None, saltate: set, elenco: dict | None) -> str:
    """Una causa solo se spiega davvero la differenza; altrimenti «causa non trovata»."""
    cause = []
    for x in ("calma", "ampiezza"):
        if voce == f"decisione ({x})" and r is not None and r[f"{x}_decisa"] and r[f"{x}_in_ritardo"]:
            cause.append(f"{x} decisa in ritardo: la sera di fine {'settimana' if x == 'calma' else 'mese'} era saltata (nota del "
                         "diario; deviazione del 27 novembre 2026)")
    if voce == "banca centrale" and giorno in saltate:
        cause.append("ingresso saltato perché il giro era in ritardo (riga «fed vigilia SALTATA» del diario)")
    if voce == "ampiezza":
        if a is not None and not np.isnan(a) and abs(a - SOGLIA_AMPIEZZA) <= TOLLERANZA_AMPIEZZA / 100:
            cause.append("l'ampiezza della ricerca è a meno di 2 punti dal 50%: una piccola differenza di dati cambia la quota")
        if elenco and elenco.get("fonte") == "demo" and elenco.get("letto") and giorno < elenco["letto"]:
            cause.append(f"elenco dei membri letto dopo quella sera (il {elenco['letto']}; all'ultima lettura entrati "
                         f"{elenco.get('entrati', '?')}, usciti {elenco.get('usciti', '?')} titoli)")
    return "; ".join(cause) or NON_TROVATA


def confronta_diario(diario: pd.DataFrame, calma: dict, ampiezza: dict, calendario: list[date], comunicati,
                     conteggi: dict | None = None, elenchi: dict | None = None) -> dict:
    """Ogni seduta fra la prima e l'ultima sera del diario contro le regole della ricerca sugli stessi giorni. `calma[(giorno,
    simbolo)]` è la quota della ricerca di quella sera, `ampiezza[giorno]` la quota dei membri sopra la media (0-1), `conteggi[giorno]`
    (titoli validi, membri), `elenchi[giorno]` da dove viene l'elenco dei membri. La prima sera (la partenza del demo) va a parte; le
    sedute senza riga «sera» sono «sere mancanti». Restituisce le righe della tabella, le differenze oltre la tolleranza (con la causa,
    se il programma la trova), i confronti della partenza e quelli non confrontabili."""
    sere = diario[diario["comando"] == "sera"].reset_index(drop=True)
    out = {"sere": len(sere), "altre": diario.loc[diario["comando"] != "sera", "comando"].value_counts().to_dict(),
           "righe": [], "differenze": [], "non_confrontabili": [], "partenza": [], "mancanti": []}
    if sere.empty:
        return out
    saltate = set(diario.loc[diario["comando"].astype(str).str.contains("SALTATA"), "giorno"])
    decise = {x: set(sere.loc[sere[f"{x}_decisa"], "giorno"]) for x in ("calma", "ampiezza")}
    primo, ultimo = sere["giorno"].iloc[0], sere["giorno"].iloc[-1]
    giorni = sorted({d for d in calendario if primo <= d <= ultimo} | set(sere["giorno"]))
    prec = None
    for g in giorni:
        dr = decisioni_ricerca(g, calendario)
        righe_g = sere[sere["giorno"] == g]
        if righe_g.empty:                                  # una sera mancante
            riga = {"giorno": g, "mancante": True, "esiti": [], "decisioni": None}
            out["mancanti"].append(g)
            dopo = sere[sere["giorno"] > g]
            for x in ("calma", "ampiezza"):
                if not dr[x]:
                    continue
                r1 = dopo.iloc[0] if len(dopo) else None
                if r1 is not None and r1[f"{x}_decisa"] and r1[f"{x}_in_ritardo"]:
                    riga["esiti"].append((f"decisione ({x})", "ripresa", f"ripresa in ritardo la sera del {r1['giorno']}"))
                else:
                    spiega = f"sera mancante in una sera di decisione della ricerca ({x})"
                    riga["esiti"].append((f"decisione ({x})", "oltre", spiega))
                    out["differenze"].append({"giorno": g, "voce": f"decisione ({x})", "spiega": spiega, "causa": NON_TROVATA})
            out["righe"].append(riga)
            continue
        for k, r in righe_g.iterrows():
            prima_sera, prima_del_giorno = k == 0, k == righe_g.index[0]
            dd = {x: g in decise[x] for x in ("calma", "ampiezza")}
            riga = {"giorno": g, "mancante": False, "partenza": prima_sera, "esiti": []}

            def nota(voce, esito, spiega, a=None):
                riga["esiti"].append((voce, esito, spiega))
                if prima_sera:
                    out["partenza"].append({"giorno": g, "voce": voce, "esito": esito, "spiega": spiega})
                elif esito == "oltre":
                    out["differenze"].append({"giorno": g, "voce": voce, "spiega": spiega,
                                              "causa": _causa(voce, g, r, a, saltate, (elenchi or {}).get(g))})
                elif esito == "non confrontabile":
                    out["non_confrontabili"].append({"giorno": g, "voce": voce, "spiega": spiega})
            f_r = fed_ricerca(g, calendario, comunicati)
            riga["fed"] = (float(r["fed"]), f_r)
            nota("banca centrale", "uguale" if float(r["fed"]) == f_r else "oltre", f"demo {float(r['fed']):g}, ricerca {f_r:g}")
            decisa_calma = bool(r["calma_decisa"]) or (dr["calma"] and prima_del_giorno)
            for s in INDICI:
                h = float(r[f"calma_{s}"])
                q = calma.get((g, s), float("nan")) if (decisa_calma or prima_sera) else float("nan")
                riga[f"calma_{s}"] = (h, q)
                esito, spiega = esito_calma(None if prec is None else float(prec[f"calma_{s}"]), h, q, decisa_calma, prima_sera)
                nota(f"calma {s}", esito, spiega)
            decisa_amp = bool(r["ampiezza_decisa"]) or (dr["ampiezza"] and prima_del_giorno)
            a = ampiezza.get(g, float("nan")) if (decisa_amp or prima_sera) else float("nan")
            conteggio = (conteggi or {}).get(g) if (decisa_amp or prima_sera) else None
            riga["ampiezza"] = (float(r["ampiezza"]), a, float(r["ampiezza_pct"]), conteggio)
            esito, spiega = esito_ampiezza(None if prec is None else float(prec["ampiezza"]), float(r["ampiezza"]), a,
                                           float(r["ampiezza_pct"]), decisa_amp, prima_sera, conteggio)
            nota("ampiezza", esito, spiega, a)
            riga["decisioni"] = (dd, dr) if prima_del_giorno else None
            if prima_del_giorno:
                for x in ("calma", "ampiezza"):
                    if dd[x] != dr[x]:
                        nota(f"decisione ({x})", "oltre", f"demo {'sì' if dd[x] else 'no'}, regola {'sì' if dr[x] else 'no'}")
            out["righe"].append(riga)
            prec = r
    return out


def valori_a_confronto(diario: pd.DataFrame, m: pd.Series) -> list[dict]:
    """Da leggere: il valore della miscela nel diario (l'ultima riga «sera» di ogni giorno) contro la miscela a tavolino, dalla prima
    sera del diario. I giorni a tavolino fra due sere si compongono."""
    v = diario[diario["comando"] == "sera"].groupby("giorno")["valore"].last().dropna().sort_index()
    if len(v) < 2:
        return []
    out, g0, v0 = [], v.index[0], float(v.iloc[0])
    for prima, giorno in zip(v.index[:-1], v.index[1:]):
        tratto = m[(m.index > prima) & (m.index <= giorno)]
        da_inizio = m[(m.index > g0) & (m.index <= giorno)]
        out.append({"giorno": giorno, "demo": float(v[giorno] / v[prima] - 1), "tavolino": float((1 + tratto).prod() - 1),
                    "giorni_tavolino": len(tratto), "demo_dall_inizio": float(v[giorno] / v0 - 1),
                    "tavolino_dall_inizio": float((1 + da_inizio).prod() - 1)})
    return out


# --- senza rete: l'elenco dei membri, i risultati in cima ------------------------------------------------------------------------------
def elenchi_dei_membri(giorni, composizione, demo) -> dict:
    """Per ogni giorno l'elenco dei membri e da dove viene. `composizione`: (funzione giorno → simboli, ultima data del file) della
    ricerca, o None; `demo`: (simboli, data di lettura) di `avanti/sp500_membri.csv`."""
    out = {}
    for g in giorni:
        if composizione is not None and g <= composizione[1]:
            out[g] = (list(composizione[0](g)), f"ricerca (composizione fino al {composizione[1]})")
        else:
            out[g] = (list(demo[0]), f"demo (`avanti/sp500_membri.csv`, letto il {demo[1]})")
    return out


def info_elenchi(giorni, composizione, letto_demo: str, cambi: tuple) -> dict:
    """Per ogni giorno da dove viene l'elenco dei membri (la stessa regola di `elenchi_dei_membri`), con la data di lettura
    dell'elenco del demo e quanti titoli sono entrati e usciti all'ultima lettura: servono alla causa «elenco letto dopo quella sera»."""
    letto = date.fromisoformat(letto_demo) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(letto_demo)) else None
    return {g: {"fonte": "ricerca" if composizione is not None and g <= composizione[1] else "demo", "letto": letto,
                "entrati": cambi[0], "usciti": cambi[1]} for g in giorni}


def conteggi_ampiezza(rettificati: dict, membri, giorni) -> dict:
    """Per ogni giorno (titoli con 200 chiusure valide fino a quel giorno, membri dell'elenco), con la stessa regola di
    `ampiezza.serie_ampiezza`: un titolo senza prezzi o senza 200 chiusure non conta."""
    tab = pd.DataFrame(rettificati).sort_index()
    valida = tab.rolling(amp.SEDUTE, min_periods=amp.SEDUTE).mean().notna() if len(tab.columns) else None
    out = {}
    for g in giorni:
        elenco = list(membri(g))
        if valida is None or g not in tab.index:
            out[g] = (0, len(elenco))
            continue
        out[g] = (int(valida.loc[g, [s for s in elenco if s in tab.columns]].sum()), len(elenco))
    return out


def avvisi_dividendi(azioni: dict, pagati: pd.DataFrame | None, ultima: date, oggi: date) -> list[str]:
    """Gli avvisi sui dividendi di SPY e QQQ staccati nella finestra ma non pagati entro `oggi` (o senza data di pagamento): le prove
    li contano il giorno di stacco."""
    out = []
    for s, az in azioni.items():
        if az is None or az.empty:
            continue
        stacchi = sorted(d for d, tipo in zip(az["data"], az["tipo"]) if tipo == "dividendo" and PRIMO <= d <= ultima)
        for d in stacchi:
            if pagati is None:
                out.append(f"{s}: dividendo staccato il {d}, data di pagamento non letta")
                continue
            pag = pagati[(pagati["simbolo"] == s) & (pagati["stacco"] == d)]["pagamento"]
            if pag.empty:
                out.append(f"{s}: dividendo staccato il {d} senza data di pagamento su Alpaca")
            elif max(pag) > oggi:
                out.append(f"{s}: dividendo staccato il {d} e pagato il {max(pag)}, dopo il {oggi}: le prove lo contano il giorno di "
                           "stacco, il conto lo riceve dopo")
    return out


INTRO = [TITOLO, "",
         "Regole: `M075_giorni_nuovi.md` (scritte e committate prima del calcolo). Ogni rifatta si aggiunge in cima, con la sua data. Le "
         "rifatte non decidono niente da sole: valgono la segnalazione e le tolleranze delle regole. Una serie segnalata non si spegne e "
         "non si cambia: va in `STATO.md` e, per le parti sul demo, al proprietario nel messaggio del lunedì.", ""]


def in_cima(nuova: list[str], vecchio: str | None) -> str:
    """Il file dei risultati con la rifatta nuova sopra quelle di prima (l'introduzione una volta sola)."""
    resto = ""
    if vecchio:
        if vecchio.startswith(TITOLO):
            k = vecchio.find("\n## ")
            resto = vecchio[k + 1:] if k >= 0 else ""
        else:
            resto = vecchio
    testo = "\n".join(INTRO + nuova).rstrip("\n") + "\n"
    return testo + ("\n" + resto if resto else "")


def segnalate_prima(vecchio: str | None) -> tuple[str, list[str]] | None:
    """La data e le serie segnalate della rifatta più recente già nel file (la prima dall'alto)."""
    if not vecchio:
        return None
    m = re.search(r"^## Rifatta del (\S+ \S+) UTC.*?^Serie da guardare: (.*?)\.$", vecchio, re.S | re.M)
    if not m:
        return None
    return m.group(1), [] if m.group(2).strip() == "nessuna" else [x.strip() for x in m.group(2).split(",")]


# --- i dati: Alpaca o finti -----------------------------------------------------------------------------------------------------------
def _utc(d: date, fine: bool = False) -> datetime:
    """La mezzanotte di New York di `d` (del giorno dopo se `fine`), in UTC (come `dati.scarica._utc`)."""
    return (pd.Timestamp(d.isoformat(), tz=NY) + pd.Timedelta(days=1 if fine else 0)).tz_convert("UTC").to_pydatetime()


def _vuote() -> pd.DataFrame:
    return alpaca.barre_da_righe([])


def _azioni_vuote() -> pd.DataFrame:
    return pd.DataFrame(columns=["data", "tipo", "rapporto", "importo", "nuovo"])


class FonteAlpaca:
    nome = "Alpaca (feed sip, prezzi non rettificati, rettificati da noi)"

    def adesso(self) -> pd.Timestamp:
        return pd.Timestamp.now(tz="UTC")

    def calendario(self, dal: date, al: date) -> pd.DataFrame:
        return alpaca.calendario(dal.isoformat(), al.isoformat())

    def giorno(self, simboli: list[str], dal: date, al: date) -> tuple[dict, list[str]]:
        """Le barre al giorno a gruppi di 100; se un gruppo fallisce, un titolo alla volta (come `avanti.barre_a_gruppi`)."""
        out, falliti = {}, []
        i, f = _utc(dal), _utc(al, fine=True)
        for k in range(0, len(simboli), 100):
            gruppo = simboli[k:k + 100]
            try:
                out.update(alpaca.barre_di_piu(gruppo, "1Day", i, f, rettifica="raw"))
            except alpaca.ErroreAlpaca:
                for s in gruppo:
                    try:
                        out[s] = alpaca.barre(s, "1Day", i, f, rettifica="raw")
                    except alpaca.ErroreAlpaca as e:
                        falliti.append(f"{s} ({str(e)[:40]})")
        return out, falliti

    def azioni(self, simboli: list[str], dal: date, al: date) -> tuple[dict, list[str]]:
        i, f = _utc(dal), _utc(al, fine=True)
        try:
            return alpaca.azioni_societarie_di_piu(simboli, i, f), []
        except alpaca.ErroreAlpaca:
            out, falliti = {}, []
            for s in simboli:
                try:
                    out[s] = alpaca.azioni_societarie(s, i, f)
                except alpaca.ErroreAlpaca as e:
                    falliti.append(f"{s} ({str(e)[:40]})")
            return out, falliti

    def minuti(self, simbolo: str, dal: date, al: date) -> pd.DataFrame:
        return alpaca.barre(simbolo, "1Min", _utc(dal), _utc(al, fine=True), rettifica="raw")

    def passato(self, simbolo: str, giorni) -> pd.Series:
        """Lo SPY (o il QQQ) rettificato del passato, come le prove: l'archivio della ricerca 2016-2024."""
        return comprare_e_tenere(simbolo, date(2015, 12, 1), FINE_RICERCA)

    def composizione_ricerca(self):
        if not COMPOSIZIONE_RICERCA.exists():
            return None
        from stock.prove.p011 import membri_dell_indice
        from stock.universo.costruisci import carica_composizione
        membri, _ = membri_dell_indice()
        return membri, carica_composizione(COMPOSIZIONE_RICERCA)[-1][0]

    def membri_demo(self) -> tuple[list[str], str]:
        letto = json.loads(FONTE_MEMBRI_DEMO.read_text()).get("letto_il", "?")[:10] if FONTE_MEMBRI_DEMO.exists() else "?"
        return pd.read_csv(MEMBRI_DEMO)["simbolo"].tolist(), letto

    def cambi_membri_demo(self) -> tuple:
        """Quanti titoli sono entrati e usciti all'ultima lettura dell'elenco del demo (`sp500_membri_fonte.json`)."""
        if not FONTE_MEMBRI_DEMO.exists():
            return "?", "?"
        j = json.loads(FONTE_MEMBRI_DEMO.read_text())
        return len(j.get("entrati", [])), len(j.get("usciti", []))

    def dividendi(self, simboli: list[str], dal: date, al: date) -> pd.DataFrame:
        return alpaca.dividendi_pagati(simboli, dal, al)


FESTE_FINTE = {date(2025, 11, 27), date(2025, 12, 25), date(2026, 1, 1), date(2026, 1, 19), date(2026, 2, 16), date(2026, 4, 3),
               date(2026, 5, 25), date(2026, 6, 19), date(2026, 7, 3), date(2026, 9, 7), date(2026, 11, 26), date(2026, 12, 25),
               date(2027, 1, 1), date(2027, 1, 18)}
CORTE_FINTE = {date(2026, 11, 27), date(2026, 12, 24)}


class FonteFinta:
    """Prezzi finti, senza rete, per provare il programma (non è il risultato)."""
    nome = "prezzi FINTI (prova locale, non è il risultato)"

    def __init__(self, adesso: pd.Timestamp | None = None, membri: int = 40):
        self._adesso = adesso if adesso is not None else pd.Timestamp.now(tz="UTC")
        self._membri = [f"F{i:02d}" for i in range(membri)]
        self._cal = None
        self._giorno: dict[str, pd.DataFrame] = {}

    def adesso(self) -> pd.Timestamp:
        return self._adesso

    def calendario(self, dal: date, al: date) -> pd.DataFrame:
        giorni = [x.date() for x in pd.date_range(dal, al, freq="B") if x.date() not in FESTE_FINTE]
        cal = pd.DataFrame({"apertura": [pd.Timestamp(f"{d} 09:30", tz=NY) for d in giorni],
                            "chiusura": [pd.Timestamp(f"{d} {'13:00' if d in CORTE_FINTE else '16:00'}", tz=NY) for d in giorni]},
                           index=pd.Index(giorni, name="data"))
        self._cal = cal if self._cal is None or len(cal) > len(self._cal) else self._cal
        return cal

    def _tutto(self, s: str) -> pd.DataFrame:
        if s not in self._giorno:
            cal = self._cal if self._cal is not None else self.calendario(INIZIO_MEMBRI - timedelta(days=10), date(2027, 1, 31))
            giorni = [d for d in cal.index if cal.loc[d, "chiusura"] + MARGINE_CHIUSURA <= self._adesso]
            rng = np.random.default_rng(zlib.crc32(s.encode()))
            vol = {"SPY": 0.009, "QQQ": 0.012}.get(s, 0.018)
            chiusa = 100 * np.cumprod(1 + rng.normal(0.0004, vol, len(giorni)))
            aperta = chiusa * (1 + rng.normal(0, vol / 3, len(giorni)))
            idx = pd.DatetimeIndex([pd.Timestamp(d.isoformat(), tz=NY) for d in giorni]).tz_convert("UTC").rename("t")
            self._giorno[s] = pd.DataFrame({"open": aperta, "high": np.maximum(aperta, chiusa) * 1.003,
                                            "low": np.minimum(aperta, chiusa) * 0.997, "close": chiusa, "volume": 1e6, "n": 1000,
                                            "vwap": (aperta + chiusa) / 2}, index=idx)
        return self._giorno[s]

    def giorno(self, simboli: list[str], dal: date, al: date) -> tuple[dict, list[str]]:
        out = {}
        for s in simboli:
            df = self._tutto(s)
            g = pd.Index(controlli.date_ny(df.index))
            out[s] = df[np.asarray((g >= dal) & (g <= al))]
        return out, []

    def azioni(self, simboli: list[str], dal: date, al: date) -> tuple[dict, list[str]]:
        return {s: _azioni_vuote() for s in simboli}, []

    def minuti(self, simbolo: str, dal: date, al: date) -> pd.DataFrame:
        df = self._tutto(simbolo)
        rng = np.random.default_rng(zlib.crc32((simbolo + "minuti").encode()))
        pezzi = []
        for t, ap in zip(df.index, df["open"]):
            d = t.tz_convert(NY).date()
            if not dal <= d <= al:
                continue
            n = int((self._cal.loc[d, "chiusura"] - self._cal.loc[d, "apertura"]).total_seconds() // 60)
            c = ap * np.cumprod(1 + rng.normal(0, 0.0005, n))
            o = np.r_[ap, c[:-1]]
            idx = (self._cal.loc[d, "apertura"] + pd.to_timedelta(np.arange(n), unit="min")).tz_convert("UTC")
            pezzi.append(pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.0001, "low": np.minimum(o, c) * 0.9999, "close": c,
                                       "volume": 1000.0, "n": 10, "vwap": (o + c) / 2}, index=pd.DatetimeIndex(idx, name="t")))
        return pd.concat(pezzi) if pezzi else _vuote()

    def passato(self, simbolo: str, giorni) -> pd.Series:
        rng = np.random.default_rng(zlib.crc32((simbolo + "passato").encode()))
        giorni = sorted(giorni)
        return pd.Series(rng.normal(0.0004, 0.011, len(giorni)), index=giorni)

    def composizione_ricerca(self):
        return None

    def membri_demo(self) -> tuple[list[str], str]:
        return list(self._membri), "finto"

    def cambi_membri_demo(self) -> tuple:
        return 0, 0

    def dividendi(self, simboli: list[str], dal: date, al: date) -> pd.DataFrame:
        return pd.DataFrame(columns=["simbolo", "stacco", "pagamento", "importo"])


# --- con l'archivio: scaricare e caricare --------------------------------------------------------------------------------------------
def scarica(fonte, simboli: list[str], dal: date, al: date, minuti: bool = False) -> list[str]:
    """Scarica le barre al giorno (e al minuto) e le azioni societarie nei tipi d'archivio nuovi, sempre da capo (la finestra cresce);
    anche i titoli nuovi delle scissioni, per non far scaricare a `p003._apertura` gli anni della ricerca nel tipo nuovo. Restituisce i
    titoli falliti."""
    barre, falliti = fonte.giorno(simboli, dal, al)
    for s in simboli:
        archivio.salva(barre.get(s, _vuote()), s, TIPO_GIORNO)
    azioni, falliti_az = fonte.azioni(simboli, dal, al)
    for s in simboli:
        archivio.salva(azioni.get(s, _azioni_vuote()), s, TIPO_AZIONI)
    nuovi = sorted({x for a in azioni.values() if a is not None and not a.empty and "nuovo" in a
                    for x in a.loc[a["tipo"] == "scissione", "nuovo"] if isinstance(x, str) and x} - set(simboli))
    if nuovi:
        b2, f2 = fonte.giorno(nuovi, dal, al)
        falliti += f2
        for s in nuovi:
            archivio.salva(b2.get(s, _vuote()), s, TIPO_GIORNO)
    if minuti:
        for s in simboli:
            archivio.salva(fonte.minuti(s, PRIMO, al), s, TIPO_MINUTI)
    return falliti + [f"{x} (azioni societarie)" for x in falliti_az]


def controlla_fine_dei_dati(indici: dict, minuti: dict, ultima: date) -> None:
    """Le barre al giorno di SPY e QQQ e quelle al minuto della seduta (prova 7) devono arrivare all'ultima seduta chiusa: se no ci si
    ferma, invece di scrivere «al {ultima}» con un giorno in meno."""
    for s in INDICI:
        fine_g = indici[s][1].index[-1] if len(indici[s][1]) else None
        if fine_g != ultima:
            raise RuntimeError(f"misura 75 fermata: le barre al giorno di {s} arrivano al {fine_g}, non all'ultima seduta chiusa "
                               f"({ultima}); si rifà più tardi")
        seduta = minuti[s][0]
        fine_m = seduta.index.tz_convert(NY)[-1].date() if len(seduta) else None
        if fine_m != ultima:
            raise RuntimeError(f"misura 75 fermata: le barre al minuto della seduta di {s} arrivano al {fine_m}, non all'ultima "
                               f"seduta chiusa ({ultima}); si rifà più tardi")


def carica_indice(simbolo: str, ultima: date) -> tuple[pd.DataFrame, pd.Series]:
    """SPY o QQQ dai tipi d'archivio nuovi, con `p003.prepara_titolo` (barre con dividendi e frazionamenti, chiusura rettificata)."""
    raw = archivio.carica(simbolo, TIPO_GIORNO)
    if raw is None or raw.empty:
        raise RuntimeError(f"{simbolo}: nessuna barra al giorno nel tipo {TIPO_GIORNO}")
    df, rett, _ = prepara_titolo(simbolo, ultima, tipo_raw=TIPO_GIORNO, tipo_az=TIPO_AZIONI)
    return df, rett


def dividendi_nella_finestra(simbolo: str, ultima: date) -> int:
    """Quanti dividendi di Alpaca ha il titolo dal 1° ottobre all'ultima seduta (da leggere: i dividendi di Alpaca non sono completi,
    `METODO.md` sezione 3)."""
    az = archivio.carica(simbolo, TIPO_AZIONI)
    if az is None or az.empty:
        return 0
    return int(((az["tipo"] == "dividendo") & np.array([PRIMO <= d <= ultima for d in az["data"]], dtype=bool)).sum())


def carica_membri(simboli: list[str], ultima: date) -> tuple[dict, list[str]]:
    """Come `p011.carica_tutti`, con i tipi d'archivio nuovi: le chiusure rettificate dei membri; i titoli senza prezzi si contano."""
    rett, senza = {}, []
    for s in simboli:
        raw = archivio.carica(s, TIPO_GIORNO)
        if raw is None or raw.empty:
            senza.append(f"{s} (senza barre)")
            continue
        try:
            _, rett[s], _ = prepara_titolo(s, ultima, tipo_raw=TIPO_GIORNO, tipo_az=TIPO_AZIONI)
        except Exception as e:  # noqa: BLE001  (titolo senza prezzi o azioni utilizzabili: lo si conta, come p011)
            senza.append(f"{s} ({type(e).__name__})")
    return rett, senza


def prepara_minuti(simbolo: str, cal_fin: pd.DataFrame) -> tuple[pd.DataFrame, set, list]:
    """Le barre al minuto della seduta con il dividendo sulla prima barra del giorno di stacco (come `p007.py`), i giorni con meno
    del 95% dei minuti (esclusi) e i giorni senza barre."""
    minuti = archivio.carica(simbolo, TIPO_MINUTI)
    if minuti is None or minuti.empty:
        raise RuntimeError(f"{simbolo}: nessuna barra al minuto nel tipo {TIPO_MINUTI}")
    g = pd.Index(controlli.date_ny(minuti.index))
    minuti = minuti[np.asarray((g >= cal_fin.index.min()) & (g <= cal_fin.index.max()))]
    problemi, _ = controlli.controlla_minuti(minuti, cal_fin)
    esclusi = {date.fromisoformat(p["quando"]) for p in problemi if p["controllo"] == "minuti mancanti"}
    buchi = [p["quando"] for p in problemi if p["controllo"] == "buco"]
    seduta = notte.con_dividendi(um.solo_seduta(minuti, cal_fin), azioni_complete(simbolo, archivio.carica(simbolo, TIPO_AZIONI)))
    return seduta, esclusi, buchi


# --- a tavolino: le sei parti ----------------------------------------------------------------------------------------------------------
def simula_p007(simbolo: str, seduta: pd.DataFrame, esclusi: set, cal_fin: pd.DataFrame, comunicati) -> dict:
    """Prova 7 sui giorni nuovi (`p007.py`): fuori alla partenza, poi i comunicati della finestra."""
    nome = f"P007_{simbolo}"
    if seduta.empty or _data(seduta.index.tz_convert(NY)[0].date()) < PRIMO:
        raise PeriodoChiuso(f"{nome}: barre al minuto prima del {PRIMO}")
    seg = calen.prepara_prima_della_fed(seduta, cal_fin, comunicati, esclusi)
    costi = Costi(mezzo_scarto=MEZZO_SCARTO[simbolo], slittamento=0.5 * PB, **IB_FISSO)
    r = simula(seduta, calen.strategia_finestre(seg), costi, capitale=CAPITALE)
    controlla_partenza(nome, pd.Series(dtype=float), [t.tz_convert(NY).date() for t in r.esecuzioni["t"]])
    g = solo_giorni_nuovi(rendimenti_giornalieri(r.valore, CAPITALE), nome)
    espo, inv = esposizione_minuti(seduta, r.esecuzioni, r.valore)
    return {"g": g, "espo": espo, "investito": inv, "ordini": len(r.esecuzioni), "rifiutati": r.rifiutati,
            "eventi": [d for d in comunicati], "saltati": list(seg["saltati"])}


def simula_giornaliera(nome: str, simbolo: str, df: pd.DataFrame, strategia, costi: Costi, leva: float, partenza: date) -> dict:
    """Una parte sulle barre al giorno dalla sera della partenza, con `simula_conto` (come `p005.esegui`)."""
    giorni = pd.Index(controlli.date_ny(df.index))
    barre = df[np.asarray(giorni >= partenza)]
    if barre.empty or controlli.date_ny(barre.index)[0] != partenza:
        raise RuntimeError(f"{nome}: manca la barra del {partenza}, la sera della partenza")
    r = simula_conto({simbolo: barre}, strategia, costi, capitale=CAPITALE, leva_massima=leva)
    controlla_partenza(nome, r.valore, list(r.esecuzioni["giorno"]))
    nuovi = np.array([d >= PRIMO for d in r.valore.index], dtype=bool)
    g = solo_giorni_nuovi(rendimenti(r.valore[nuovi]), nome)
    gb = pd.Index(controlli.date_ny(barre.index))
    chiusure = pd.Series(barre["close"].to_numpy(float), index=gb)
    fr = pd.Series(barre["frazionamento"].to_numpy(float), index=gb) if "frazionamento" in barre else None
    pos = posizioni_giornaliere(r.esecuzioni, list(r.valore.index), fr)
    espo, inv = esposizione_e_investiti(pos, chiusure, r.valore)
    return {"g": g, "espo": espo[nuovi], "investito": inv[nuovi], "ordini": len(r.esecuzioni), "rifiutati": r.rifiutati}


def simula_parti(indici: dict, minuti: dict, cal_fin: pd.DataFrame, calendario: list[date], amp_serie: pd.Series, comunicati) -> dict:
    """Le sei parti sui giorni nuovi. `indici[s]` = (barre al giorno, chiusura rettificata), `minuti[s]` = (seduta, esclusi);
    `calendario` è la lista dei giorni di borsa (anche dopo la finestra), `amp_serie` l'ampiezza dei giorni di decisione."""
    partenza, g_calma, g_amp = giorno_partenza(calendario), giorno_calma_partenza(calendario), giorno_ampiezza_partenza(calendario)
    fed_alla_partenza(calendario, COMUNICATI)
    if g_amp not in amp_serie.index:
        raise RuntimeError(f"manca l'ampiezza del {g_amp}, la decisione della partenza")
    parti = {}
    for s in INDICI:
        seduta, esclusi = minuti[s]
        parti[f"P007_{s}"] = simula_p007(s, seduta, esclusi, cal_fin, comunicati)
    for s in INDICI:
        df, rett = indici[s]
        q0 = quota_calma(rett, g_calma)
        if np.isnan(q0):
            raise RuntimeError(f"{s}: la calma del {g_calma} non è calcolabile (servono 22 chiusure fino a quel giorno)")
        costi = Costi(mezzo_scarto=MEZZO_SCARTO[s], slittamento=0.5 * PB, interesse_debito_annuo=INTERESSE_P015, **IB_FISSO)
        strat = con_partenza(strategia_calma(s, calendario, rett), s, partenza, q0 * QUOTA)
        parti[f"P015_{s}"] = simula_giornaliera(f"P015_{s}", s, df, strat, costi, LEVA_P015, partenza)
        parti[f"P015_{s}"]["partenza"] = (g_calma, q0)
    for s in INDICI:
        df, _ = indici[s]
        costi = Costi(mezzo_scarto=MEZZO_SCARTO[s], slittamento=0.5 * PB, **IB_FISSO)
        q0 = quota_ampiezza(float(amp_serie[g_amp]))
        strat = con_partenza(amp.strategia(s, calendario, amp_serie), s, partenza, q0)
        parti[f"P016_{s}"] = simula_giornaliera(f"P016_{s}", s, df, strat, costi, 1.0, partenza)
        parti[f"P016_{s}"]["partenza"] = (g_amp, float(amp_serie[g_amp]))
    return parti


def la_miscela(parti: dict) -> dict:
    """La miscela sui giorni nuovi: la media di ogni giorno delle sei serie con i costi (come `p025.py`)."""
    tab = pd.DataFrame({p: parti[p]["g"] for p in PARTI}).sort_index()
    completi = tab.dropna()
    m = solo_giorni_nuovi(completi.mean(axis=1), MISCELA)
    espo = pd.DataFrame({p: parti[p]["espo"] for p in PARTI}).reindex(m.index).mean(axis=1)
    inv = pd.DataFrame({p: parti[p]["investito"].reindex(m.index, fill_value=False).astype(bool) for p in PARTI}).any(axis=1)
    return {"g": m, "espo": espo, "investito": inv, "ordini": sum(parti[p]["ordini"] for p in PARTI),
            "giorni_senza_tutte": sorted(set(tab.index) - set(completi.index))}


# --- il conto intero --------------------------------------------------------------------------------------------------------------
def leggi_diari() -> list[tuple[str, str, pd.DataFrame]]:
    diari = [("archivio", "archivio fino al 4 dicembre 2026 (`avanti/archivio/2026-12-04/miscela_diario.csv`)",
              leggi_diario(DIARIO_ARCHIVIO))]
    if DIARIO_NUOVO.exists():
        d = leggi_diario(DIARIO_NUOVO)
        if (d["comando"] == "sera").any():
            diari.append(("diario nuovo", "diario nuovo dopo la ripartenza (`avanti/miscela_diario.csv`)", d))
    return diari


def calcola(fonte) -> dict:
    adesso = fonte.adesso()
    oggi_ny = adesso.tz_convert(NY).date()
    cal_df = fonte.calendario(INIZIO_MEMBRI - timedelta(days=10), oggi_ny + timedelta(days=20))
    calendario = sorted(cal_df.index)
    ultima = ultima_seduta_chiusa(cal_df, adesso)
    if ultima < PRIMO:
        raise SystemExit(f"misura 75 fermata: l'ultima seduta chiusa ({ultima}) è prima del {PRIMO}")
    partenza = giorno_partenza(calendario)
    cal_fin = cal_df.loc[[d for d in calendario if PRIMO <= d <= ultima]]
    comunicati = [d for d in COMUNICATI if PRIMO < d <= ultima]

    # SPY e QQQ (barre al giorno dal 1° agosto per la calma, al minuto dal 1° ottobre per la banca centrale)
    falliti = scarica(fonte, list(INDICI), INIZIO_INDICI, ultima, minuti=True)
    if falliti:                         # senza i prezzi o i dividendi di SPY e QQQ la misura non vale: ci si ferma
        raise RuntimeError(f"misura 75 fermata: download falliti per SPY o QQQ: {falliti}")
    indici = {s: carica_indice(s, ultima) for s in INDICI}
    dividendi = {s: dividendi_nella_finestra(s, ultima) for s in INDICI}
    minuti, buchi = {}, {}
    for s in INDICI:
        seduta, esclusi, buchi[s] = prepara_minuti(s, cal_fin)
        minuti[s] = (seduta, esclusi)
    controlla_fine_dei_dati(indici, minuti, ultima)
    errore_pagati = None
    try:
        pagati = fonte.dividendi(list(INDICI), PRIMO - timedelta(days=30), oggi_ny)
    except Exception as e:  # noqa: BLE001  (senza le date di pagamento si scrive l'avviso, il calcolo non cambia)
        pagati, errore_pagati = None, f"date di pagamento dei dividendi non lette da Alpaca ({type(e).__name__})"
    avvisi_div = avvisi_dividendi({s: archivio.carica(s, TIPO_AZIONI) for s in INDICI}, pagati, ultima, oggi_ny)
    avvisi_div += [errore_pagati] if errore_pagati else []

    # i diari del demo, e i giorni in cui serve l'ampiezza
    diari = [(breve, nome, d[d["giorno"] <= ultima], int((d["giorno"] > ultima).sum())) for breve, nome, d in leggi_diari()]
    giorni_amp = {giorno_ampiezza_partenza(calendario), *fine_mese_fra(calendario, PRIMO, ultima)}
    for _, _, d, _ in diari:
        sere = d[d["comando"] == "sera"]
        if len(sere):
            giorni_amp |= set(sere.loc[sere["ampiezza_decisa"], "giorno"]) | {sere["giorno"].iloc[0]}
            giorni_amp |= {g for g in sere["giorno"] if decisioni_ricerca(g, calendario)["ampiezza"]}
    giorni_amp = sorted(giorni_amp)
    composizione, demo_membri = fonte.composizione_ricerca(), fonte.membri_demo()
    elenchi = elenchi_dei_membri(giorni_amp, composizione, demo_membri)
    info = info_elenchi(giorni_amp, composizione, demo_membri[1], fonte.cambi_membri_demo())
    simboli = sorted(set().union(*[set(x[0]) for x in elenchi.values()]))
    falliti += scarica(fonte, simboli, INIZIO_MEMBRI, ultima)
    rett_membri, senza = carica_membri(simboli, ultima)
    amp_serie = amp.serie_ampiezza(rett_membri, lambda g: elenchi[g][0], giorni_amp)
    conteggi = conteggi_ampiezza(rett_membri, lambda g: elenchi[g][0], giorni_amp)
    mancano = [g for g in giorni_amp if g not in amp_serie.index]
    servono = [g for g in [giorno_ampiezza_partenza(calendario), *fine_mese_fra(calendario, PRIMO, ultima)] if g in mancano]
    if servono:          # senza, la regola a tavolino salterebbe la decisione di fine mese senza dirlo
        raise RuntimeError(f"manca l'ampiezza dei giorni di decisione {servono} (servono 200 sedute dei membri)")

    # a tavolino
    parti = simula_parti(indici, minuti, cal_fin, calendario, amp_serie, comunicati)
    misc = la_miscela(parti)
    tutte_nuove = {**parti, MISCELA: misc}
    indice_nuovo = {s: solo_giorni_nuovi(indici[s][1].loc[partenza:ultima].pct_change().dropna(), s) for s in INDICI}
    nuovi = {k: numeri(v["g"], indice_nuovo["SPY"], v["espo"], v["investito"], v["ordini"]) for k, v in tutte_nuove.items()}

    # il passato
    salvate = carica_serie()
    passato = {k: solo_passato_di_ricerca(salvate[k], k) for k in SERIE}
    giorni_passato = sorted(set().union(*[set(x.index) for x in passato.values()]))
    indice_passato = {s: solo_passato_di_ricerca(fonte.passato(s, giorni_passato), s) for s in INDICI}
    confronto = {}
    for k in SERIE:
        x = nuovi[k]
        fin = finestre(passato[k], indice_passato["SPY"], x["giorni"])
        ordini_n = (sum(ORDINI_PASSATO[p] / len(passato[p]) for p in PARTI) if k == MISCELA
                    else ORDINI_PASSATO[k] / len(passato[k])) * x["giorni"]
        confronto[k] = {"finestre": len(fin), "n": x["giorni"], "dal": fin.index.min(), "al": fin.index.max(),
                        "perc_guadagno": percentile(x["guadagno"], fin["guadagno"]),
                        "perc_differenza": percentile(x["differenza"], fin["differenza"]), "ordini_passato": ordini_n,
                        **segnalazione(x["differenza"], x["beta"], fin)}
    accanto = {s: {"guadagno": float((1 + indice_nuovo[s]).prod() - 1), "n": len(indice_nuovo[s]),
                   "percentile": percentile(float((1 + indice_nuovo[s]).prod() - 1),
                                            guadagni_finestre(indice_passato[s], len(indice_nuovo[s])))}
               for s in INDICI}

    # il demo contro le sue regole
    demo = []
    for breve, nome, d, oltre in diari:
        sere = d[d["comando"] == "sera"]
        giorni_sere = sorted(set(sere["giorno"]))
        calma = {(g, s): quota_calma(indici[s][1], g) for g in giorni_sere for s in INDICI}
        ampiezza = {g: float(amp_serie[g]) for g in giorni_sere if g in amp_serie.index}
        demo.append({"breve": breve, "nome": nome, "oltre_ultima": oltre, "nuovo": breve == "diario nuovo",
                     **confronta_diario(d, calma, ampiezza, calendario, COMUNICATI, conteggi, info),
                     "valori": valori_a_confronto(d, misc["g"])})
    tavolino = [giorno_ampiezza_partenza(calendario), *fine_mese_fra(calendario, PRIMO, ultima)]

    return {"quando": datetime.now(UTC), "fonte": fonte.nome, "dal": misc["g"].index.min(), "al": ultima, "n": len(misc["g"]),
            "partenza": partenza, "parti": parti, "miscela": misc, "nuovi": nuovi, "confronto": confronto, "accanto": accanto,
            "demo": demo, "elenchi": {g: elenchi[g][1] for g in giorni_amp}, "ampiezza": amp_serie, "senza": senza,
            "falliti": falliti, "mancano_ampiezza": mancano, "buchi": buchi, "comunicati": comunicati,
            "esclusi": {s: sorted(minuti[s][1]) for s in INDICI}, "membri": len(simboli), "dividendi": dividendi,
            "avvisi_dividendi": avvisi_div, "conteggi": conteggi, "conteggi_tavolino": {g: conteggi[g] for g in tavolino}}


# --- il testo ---------------------------------------------------------------------------------------------------------------------
def _p(x: float) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:+.2%}"


def _n(x: float, cifre: int = 2) -> str:
    return "—" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{cifre}f}"


def _da_guardare(c: dict) -> list[str]:
    return [k for k in SERIE if c["confronto"][k]["da_guardare"]]


def testo(c: dict, vecchio: str | None = None) -> list[str]:
    n, nv, cf = c["n"], c["nuovi"], c["confronto"]
    p = c["parti"]
    righe = [f"## Rifatta del {c['quando']:%Y-%m-%d %H:%M} UTC: dal {c['dal']} al {c['al']} ({n} sedute)", "",
             f"Calcolato da `python -m stock.prove.m075` con le regole di `M075_giorni_nuovi.md` (committate prima). È una misura: nessun "
             f"esame, nessuna serie salvata, nessuna decisione. Prezzi: {c['fonte']}, nei tipi d'archivio `{TIPO_GIORNO}`, `{TIPO_AZIONI}`, "
             f"`{TIPO_MINUTI}` (fuori dal repository). Nessun rendimento di una strategia prima del {PRIMO}: i prezzi di prima servono solo "
             "per gli indicatori. Con così poche sedute si vedono solo le differenze grosse (lo Sharpe di 45 giorni ha un errore di circa "
             "2,4): non si conferma né si boccia un vantaggio.", "",
             "### 1. Le sei parti e la miscela sui giorni nuovi", "",
             f"* **La partenza** (ordini la sera del {c['partenza']}, eseguiti all'apertura del {c['dal']}): calma decisa il "
             f"{p['P015_SPY']['partenza'][0]} (quota SPY {p['P015_SPY']['partenza'][1]:.4f}, QQQ {p['P015_QQQ']['partenza'][1]:.4f}); "
             f"ampiezza decisa il {p['P016_SPY']['partenza'][0]} ({p['P016_SPY']['partenza'][1]:.1%} dei membri sopra la media → quota "
             f"{quota_ampiezza(p['P016_SPY']['partenza'][1]):.2f}); banca centrale fuori.",
             f"* **La banca centrale**: comunicati nella finestra {', '.join(str(x) for x in c['comunicati']) or 'nessuno'}; saltati SPY "
             f"{', '.join(str(x) for x in p['P007_SPY']['saltati']) or 'nessuno'}, QQQ {', '.join(str(x) for x in p['P007_QQQ']['saltati']) or 'nessuno'}; "
             f"giorni con minuti mancanti SPY {', '.join(str(x) for x in c['esclusi']['SPY']) or 'nessuno'}, QQQ "
             f"{', '.join(str(x) for x in c['esclusi']['QQQ']) or 'nessuno'}; giorni senza barre al minuto "
             f"{', '.join(c['buchi']['SPY'] + c['buchi']['QQQ']) or 'nessuno'}.",
             f"* **I dividendi di Alpaca** nella finestra (da leggere: l'elenco di Alpaca non è completo, `METODO.md` sezione 3): SPY "
             f"{c['dividendi']['SPY']}, QQQ {c['dividendi']['QQQ']}."
             + (" **Avviso**: " + "; ".join(c["avvisi_dividendi"]) + "." if c["avvisi_dividendi"] else ""),
             "* **I titoli che contano nell'ampiezza a tavolino** (con 200 chiusure valide, sui membri dell'elenco): "
             + "; ".join(f"{g} {k} su {m}" + (" (**avviso**: sotto il 90%)" if k < COPERTURA_MINIMA * m else "")
                         for g, (k, m) in c["conteggi_tavolino"].items()) + ".",
             "* **L'elenco dei membri** per l'ampiezza: " + "; ".join(f"{g} {f}" for g, f in c["elenchi"].items()) + f". Titoli: "
             f"{c['membri']}; senza prezzi utilizzabili {len(c['senza'])}" + (f" ({', '.join(c['senza'][:15])}"
                                                                              + (", …" if len(c["senza"]) > 15 else "") + ")" if c["senza"] else "")
             + f"; download falliti {len(c['falliti'])}" + (f" ({', '.join(c['falliti'][:10])})" if c["falliti"] else "")
             + (f"; ampiezza non calcolabile il {', '.join(str(x) for x in c['mancano_ampiezza'])}" if c["mancano_ampiezza"] else "") + ".",
             f"* Giorni della miscela senza tutte e sei le parti: {', '.join(str(x) for x in c['miscela']['giorni_senza_tutte']) or 'nessuno'}. "
             f"Ordini rifiutati dal simulatore: {sum(p[k]['rifiutati'] for k in PARTI)}.", "",
             "| Serie | Sedute | Guadagno con i costi | SPY stessi giorni | Differenza | Giorni investiti | Esposizione media | Ordini "
             f"(passato per le stesse sedute) | Beta (dal {nv[MISCELA]['beta_dal']}) |", "|---|---|---|---|---|---|---|---|---|"]
    for k in SERIE:
        x = nv[k]
        righe.append(f"| {k} | {x['giorni']} | {_p(x['guadagno'])} | {_p(x['spy'])} | {_p(x['differenza'])} | {x['investiti']:.0%} | "
                     f"{x['esposizione']:.0%} | {x['ordini']} ({cf[k]['ordini_passato']:.1f}) | {_n(x['beta'])} |")
    segnalate = _da_guardare(c)
    prima = segnalate_prima(vecchio)
    ripetute = sorted(set(segnalate) & set(prima[1])) if prima else []
    righe += ["", "### Il confronto con il passato (tutte le finestre di N sedute delle serie salvate 2016-2024, N le sedute nuove)", "",
              "| Serie | Finestre di N sedute (N; primo giorno della prima → dell'ultima) | Percentile del guadagno | **1.** Differenza "
              "(percentile; soglia: il 5° percentile) | **2.** Beta senza il primo giorno (intervallo del passato, 5°–95°) | Da guardare |",
              "|---|---|---|---|---|---|"]
    for k in SERIE:
        x, y = nv[k], cf[k]
        guardare = ("**sì**: " + "; ".join(y["motivi"])) if y["da_guardare"] else "no"
        guardare += "".join(f" (avviso: {a}, non conta)" for a in y["avvisi"])
        righe.append(f"| {k} | {y['finestre']} ({y['n']}; {y['dal']} → {y['al']}) | {_n(y['perc_guadagno'], 1)} | "
                     f"{_p(x['differenza'])} (percentile {_n(y['perc_differenza'], 1)}; soglia {_p(y['p5_differenza'])}) | "
                     f"{_n(x['beta'])} ({_n(y['beta_5'])} – {_n(y['beta_95'])}) | {guardare} |")
    righe += ["", f"Serie da guardare: {', '.join(segnalate) or 'nessuna'}.", "",
              f"* **Il caso, scritto prima**: una serie che si comporta come il passato viene segnalata per caso circa una volta su sette; "
              f"su sette serie se ne aspetta circa una. Una sola è attesa; sono un segnale due serie segnalate ({len(segnalate)} oggi), "
              "oppure una segnalazione che si ripete nelle rifatte dei lunedì dopo"
              + (f" (segnalate anche nella rifatta del {prima[0]}: {', '.join(ripetute) or 'nessuna'})" if prima else "") + ".",
              "* Da leggere accanto, senza contare per la segnalazione: "
              + "; ".join(f"{s} {_p(c['accanto'][s]['guadagno'])} (percentile {_n(c['accanto'][s]['percentile'], 1)} fra le finestre di "
                          f"{c['accanto'][s]['n']} sedute del 2016-2024)" for s in INDICI) + ".", "",
              "### 2. Il demo contro le sue regole", ""]
    for d in c["demo"]:
        righe += _testo_demo(d)
    righe += ["### Le scelte dove le regole lasciano spazio (scritte prima di vedere il risultato)", "", *AMBIGUITA, ""]
    return righe


def _testo_demo(d: dict) -> list[str]:
    righe = [f"#### {d['nome']}", "",
             f"Sere «sera» confrontate: {d['sere']}; sere mancanti (sedute senza riga «sera»): {len(d['mancanti'])}"
             + (f" ({', '.join(str(x) for x in d['mancanti'])})" if d["mancanti"] else "") + "; altre righe del diario (non confrontate): "
             + (", ".join(f"{k} {v}" for k, v in d["altre"].items()) or "nessuna")
             + (f"; sere dopo l'ultima seduta chiusa (fuori): {d['oltre_ultima']}" if d["oltre_ultima"] else "") + ".", ""]
    if not d["righe"]:
        return righe + ["Nessuna sera da confrontare.", ""]
    righe += ["| Sera | Banca centrale (demo / regola) | Calma SPY (demo / regola) | Calma QQQ (demo / regola) | Ampiezza (demo / regola; "
              "titoli validi su membri) | Decisioni (demo / regola) | Esito |", "|---|---|---|---|---|---|---|"]
    parole = lambda x: " e ".join(k for k in ("calma", "ampiezza") if x[k]) or "nessuna"  # noqa: E731
    for r in d["righe"]:
        oltre = [v for v, e, _ in r["esiti"] if e == "oltre"]
        if r["mancante"]:
            riprese = [f"{v} {s}" for v, e, s in r["esiti"] if e == "ripresa"]
            esito = ("**oltre**: " + ", ".join(oltre)) if oltre else ("; ".join(riprese) if riprese else "nessuna decisione della regola")
            righe.append(f"| {r['giorno']} | **sera mancante** | — | — | — | — | {esito} |")
            continue
        (fd, fr), a = r["fed"], r["ampiezza"]

        def calma(s):
            h, q = r[f"calma_{s}"]
            return f"{h:.4f} / {_n(q, 4)}"
        amp_ = f"{a[0]:.2f}" + (f" ({a[2]:.1f}%)" if not np.isnan(a[2]) else "") + " / " + (
            f"{quota_ampiezza(a[1]):.2f} ({100 * a[1]:.1f}%)" if not np.isnan(a[1]) else "—") + (
            f"; {a[3][0]} su {a[3][1]}" if a[3] else "")
        if r["decisioni"] is None:
            dec = "(stesso giorno)"
        else:
            dd, dr = r["decisioni"]
            dec = f"{parole(dd)} / {parole(dr)}"
        nc = [v for v, e, _ in r["esiti"] if e == "non confrontabile"]
        if r["partenza"]:
            esito = "partenza del demo (sezione a parte)" + (f": oltre la tolleranza {', '.join(oltre)}" if oltre else "")
        else:
            esito = ("**oltre**: " + ", ".join(oltre)) if oltre else ("non confrontabile: " + ", ".join(nc)) if nc else "uguale"
        righe.append(f"| {r['giorno']} | {fd:g} / {fr:g} | {calma('SPY')} | {calma('QQQ')} | {amp_} | {dec} | {esito} |")
    if d["partenza"]:
        righe += ["", f"**La partenza del demo (deviazione scritta)**: la prima sera del diario, il {d['partenza'][0]['giorno']}. Alla "
                  "partenza il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»): questa sera sta fuori dalle "
                  "differenze oltre la tolleranza e dal conto degli errori possibili. I confronti, da leggere:", ""]
        righe += [f"* {x['voce']}: {x['esito']} ({x['spiega']})." for x in d["partenza"]]
    righe += ["", f"**Differenze oltre la tolleranza: {len(d['differenze'])}**"
              + (f" (con la causa trovata: {sum(1 for x in d['differenze'] if x['causa'] != NON_TROVATA)})" if d["differenze"] else "")
              + ".", ""]
    righe += [f"* {x['giorno']}, {x['voce']}: {x['spiega']}. Causa: {x['causa']}." for x in d["differenze"]]
    righe += [f"* {x['giorno']}, {x['voce']}: non confrontabile ({x['spiega']})." for x in d["non_confrontabili"]]
    if d["differenze"] or d["non_confrontabili"]:
        righe.append("")
    righe.append("Ogni differenza oltre la tolleranza è un errore possibile del demo: la correzione passa dal revisore del percorso degli "
                 "ordini e dall'ok del proprietario, come ogni cambio al demo.")
    if d["valori"]:
        leva = d["nuovo"]
        righe += ["", "Da leggere accanto: il valore della miscela nel diario contro la miscela a tavolino (senza leva, con i costi)"
                  + (", e 1,5 volte la miscela (la leva del demo nuovo)" if leva else "") + ".", "",
                  "| Sera | Demo, il giorno | A tavolino, gli stessi giorni | Demo dalla prima sera | A tavolino dalla prima sera |"
                  + (" 1,5 × a tavolino dalla prima sera |" if leva else ""), "|---|---|---|---|---|" + ("---|" if leva else "")]
        for v in d["valori"]:
            righe.append(f"| {v['giorno']} | {_p(v['demo'])} | {_p(v['tavolino'])} ({v['giorni_tavolino']} g) | {_p(v['demo_dall_inizio'])} | "
                         f"{_p(v['tavolino_dall_inizio'])} |" + (f" {_p(LEVA_DEMO * v['tavolino_dall_inizio'])} |" if leva else ""))
    righe += ["", "I prezzi a cui il demo ha comprato e venduto: non disponibili (il diario non li scrive; il conto demo vecchio non si "
              "legge più).", ""]
    return righe


def schermo(c: dict) -> list[str]:
    """Al massimo 20 righe a schermo."""
    righe = [f"Misura 75: dal {c['dal']} al {c['al']} ({c['n']} sedute); {c['fonte']}"]
    for k in SERIE:
        x, y = c["nuovi"][k], c["confronto"][k]
        righe.append(f"{k}: {_p(x['guadagno'])}, differenza con lo SPY {_p(x['differenza'])} (percentile {_n(y['perc_differenza'], 0)}, "
                     f"soglia {_p(y['p5_differenza'])}), beta {_n(x['beta'])} [{_n(y['beta_5'])}, {_n(y['beta_95'])}]"
                     + (" DA GUARDARE" if y["da_guardare"] else "") + "".join(f" (avviso: {a})" for a in y["avvisi"]))
    righe.append(f"Serie da guardare: {', '.join(_da_guardare(c)) or 'nessuna'}")
    for d in c["demo"]:
        trovate = sum(1 for x in d["differenze"] if x["causa"] != NON_TROVATA)
        partenza = sum(1 for x in d["partenza"] if x["esito"] == "oltre" and not x["voce"].startswith("decisione"))
        righe.append(f"Demo ({d['breve']}): {d['sere']} sere, {len(d['mancanti'])} mancanti; oltre la tolleranza {len(d['differenze'])} "
                     f"(con la causa {trovate}); non confrontabili {len(d['non_confrontabili'])}; partenza: quote oltre la tolleranza "
                     f"{partenza} (fuori dal conto)")
    return righe[:19]


# --- con la rete ------------------------------------------------------------------------------------------------------------------
def main(finta: bool = False) -> None:
    if finta:
        prima = os.environ.get("STOCK_DATI_DIR")
        with tempfile.TemporaryDirectory(prefix="m075_finta_") as cartella:
            os.environ["STOCK_DATI_DIR"] = cartella
            try:
                c = calcola(FonteFinta())
            finally:
                if prima is None:
                    os.environ.pop("STOCK_DATI_DIR", None)
                else:
                    os.environ["STOCK_DATI_DIR"] = prima
        print("PROVA LOCALE con prezzi finti (non è il risultato; nessun file scritto nel repository)")
        print("\n".join(schermo(c)[:19]))
        return
    c = calcola(FonteAlpaca())
    vecchio = RISULTATI.read_text() if RISULTATI.exists() else None
    RISULTATI.write_text(in_cima(testo(c, vecchio), vecchio))
    print("\n".join(schermo(c)))
    print(f"Scritto {RISULTATI.relative_to(QUI.parent.parent)}")


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
