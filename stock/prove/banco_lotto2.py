"""Il banco di prova, lotto 2: i segnali delle idee sui conti e sui depositi della SEC (`BANCO.md`, `banco/SCHEDA_Ixxx.md`, committate prima
di qualsiasi calcolo), più la I148 del lotto 1, che aspettava il caricatore dei conti. Importato, il file registra le idee in
`banco.SEGNALI`; `python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I117 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I117            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I117)

Registrate: I117 (la stagionalità degli utili), I125 (la stagionalità delle vendite), I124 (la redditività lorda ogni mese), I66 (le tre
parti dei conti insieme), I129 (la volatilità dei conti), I140 (i tempi degli incassi), I150 (il punteggio di manipolazione), I121 (le
anomalie nei giorni del comunicato), I13 (la deriva dopo i comunicati), I80 (il mese del dividendo con pochi titoli), I143 (la puntualità
nei depositi), I153 (il ritardo fra le aziende della stessa città), I148 (il prezzo nominale). **Non registrata: I154** (`NON_REGISTRATE`).

I fatti delle aziende vengono dal caricatore comune `stock/dati/fatti_sec.py` (il primo valore depositato per ogni periodo, con la data
di deposito); nella vista entrano dal giorno dopo il deposito, quindi una decisione vede solo i valori depositati prima del suo giorno.
Anche la redditività lorda di I124, I66 e I121 (precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo: non più
il file della prova 31). Le altre fonti: i file della SEC già nel repository (prove 30, 39 e 41), l'archivio delle azioni societarie di
Alpaca (i dividendi), i frazionamenti di Yahoo prima del novembre 2015 (I117), gli elenchi dei depositi della SEC (settore, sede, 10-Q) e le
tabelle del Census Bureau e di French (`stock/dati/sedi.py`). Con `--finta` tutto è finto e non chiede niente alla rete. I punti che le
schede lasciano aperti, chiusi con la lettura più prudente prima di qualsiasi calcolo: `AMBIGUITA`; quello che il calcolo conta per sapere
quanto pesano (`CONTATI`) si scrive nei risultati, accanto alle ambiguità.
"""
from __future__ import annotations

import bisect
import calendar
import json
import math
import time as orologio
import zlib
from collections.abc import Callable, Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from functools import lru_cache
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from stock.dati import fatti_sec as fs
from stock.dati.azioni_circolazione import codice_al
from stock.prove import banco
from stock.prove import banco_lotto1 as l1
from stock.prove.banco import SPY, Evento, Vista, registra
from stock.prove.banco_lotto1 import chiusura_quotata, frazionamenti, ultimi_dei_mesi
from stock.prove.p031 import RITARDO, finanziaria
from stock.prove.p039 import emissione
from stock.prove.p041 import in_classifica, segnale

NON_REGISTRATE = {
    "I154": ("la scheda chiede i rendimenti mensili dei settori paese per paese (lo studio: 19 supersettori in 59 aree, da Datastream), "
             "un dato a pagamento che non abbiamo; le versioni gratuite scritte nella scheda cambiano l'idea. Non si registra."),
}

# I limiti d'età dei conti (precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo)
ETA_TRIMESTRE = 200          # giorni: il trimestre t − 1 (I117, I125, I129) finisce non più di tanto prima di D
ETA_ESERCIZIO = 495          # giorni: l'esercizio (I124, I66, I121, I150) finisce non più di tanto prima di D (la variante B della revisione
                             # della prova 31)
DIVIDENDI_DAL = date(2015, 11, 1)            # l'inizio dell'archivio delle azioni societarie di Alpaca (`rinnova_azioni.RICERCA`)
YAHOO_DAL = "2009-01-01"                     # i frazionamenti di Yahoo (I117): dal 2009, prima delle barre di Alpaca
VOCI_REDDITIVITA = ("utile_lordo", "ricavi", "costo_del_venduto", "beni")

# Quello che il calcolo conta (idea → chiave → l'insieme dei casi, così rifare il conto non li conta due volte): va nei risultati con le
# ambiguità (`ambiguita_di`). «quarti»: (codice, fine dell'esercizio); «vecchi» e «senza_yahoo»: (simbolo, giorno della decisione);
# «yahoo_senza»: i simboli.
CONTATI: dict[str, dict[str, set]] = {}
NOMI_CONTATI = {
    "quarti": "quarti trimestri non calcolati perché l'anno e i primi tre vengono da elementi diversi",
    "vecchi": "titoli fuori perché il trimestre t − 1 finisce più di 200 giorni prima di D",
    "yahoo_senza": "simboli senza i frazionamenti di Yahoo (Yahoo non li dà, o un errore della rete)",
    "senza_yahoo": "titoli fuori perché senza Yahoo la fila ha valori depositati prima del 2 novembre 2015",
}


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def righe_contati(codice: str) -> list[str]:
    """La riga dei conteggi di un'idea (vuota se il calcolo non ne ha fatti)."""
    c = CONTATI.get(codice)
    if not c:
        return []
    pezzi = []
    for k, nome in NOMI_CONTATI.items():
        if k not in c:
            continue
        x = c[k]
        if k == "quarti":
            pezzi.append(f"{nome}: {len(x)} esercizi di {len({a for a, _ in x})} aziende")
        elif k == "yahoo_senza":
            pezzi.append(f"{nome}: {len(x)}")
        else:
            pezzi.append(f"{nome}: {len(x)} volte (titolo per decisione), {len({a for a, _ in x})} titoli")
    return ["* **Contati nel calcolo** (quanto pesano le regole scritte prima): " + "; ".join(pezzi) + "."]


# (le idee a cui vale, il testo); «tutte»: le idee di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("I117 I125 I129 I140 I150 I148 I124 I66 I121", "* **I fatti della SEC** (`stock/dati/fatti_sec.py`): per ogni voce e periodo il **primo valore "
     "depositato** fra gli elementi della voce, a pari giorno il primo elemento dell'ordine (i ricavi e il costo del venduto nell'ordine "
     "della prova 31); un valore corretto dopo non entra mai, nemmeno dopo il suo deposito. Solo le forme dei bilanci (10-K, 10-Q, le "
     "correzioni «/A» e i periodi di transizione) e solo i depositi fino al 31 dicembre 2024. **«Depositato prima di D»**: un valore "
     "depositato il giorno D (forse dopo la chiusura) entra nelle decisioni dal giorno dopo. I periodi: un trimestre dura da 70 a 110 "
     "giorni, un esercizio da 340 a 390 (52 o 53 settimane); i valori «da inizio anno» di 6 e 9 mesi non si usano."),
    ("I117 I125 I129 I140 I150 I143 I153 I148 I124 I66 I121", "* **Il codice SEC del simbolo** è quello di allora, come le prove 39 e 41 e il lotto 1 "
     "(`codice_al`: l'ultimo modulo dei dirigenti con quel simbolo depositato prima del giorno, entro 365 giorni; `dati/P039_codici.csv.gz`). "
     "I codici cominciano il 4 gennaio 2016: nelle prime decisioni del 2016 molti titoli non hanno il codice (sotto i 100 titoli, contanti)."),
    ("I117 I125 I129", "* **I trimestri** (`fatti_sec.trimestri`): gli esercizi cominciano dove comincia un valore annuo o il giorno dopo "
     "la fine di uno; il primo trimestre comincia con l'esercizio, il secondo e il terzo il giorno dopo la fine del precedente (± 3 giorni); "
     "**il quarto = l'anno meno i primi tre** (la scheda), noto con il deposito più tardi dei quattro; un valore di tre mesi che finisce con "
     "l'esercizio (le tabelle trimestrali dei 10-K) non si usa. Un trimestre che manca interrompe la fila (nessun valore inventato). "
     "**Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo:** (1) **il quarto trimestre** si calcola solo se "
     "l'anno e i primi tre vengono dallo stesso elemento XBRL (un elemento diverso può avere un altro perimetro: per esempio il 10-K con "
     "`Revenues`, che comprende gli altri ricavi, e i 10-Q solo con `SalesRevenueNet`, o i primi trimestri ancora con le attività poi "
     "cedute); altrimenti niente quarto (la fila si interrompe lì) e i casi si contano nei risultati; se l'anno senza il quarto è "
     "depositato dopo l'ultimo trimestre, per la I125 il trimestre che viene è il primo dell'esercizio dopo e t − 1 finisce con l'anno, "
     "per la I117 la fila finisce con un trimestre senza valore e il titolo resta fuori; (2) **il limite d'età**: il trimestre "
     "t − 1 (l'ultimo con il valore depositato prima di D; per la I129 l'ultimo con il rendimento dei beni) deve finire **non più di 200 "
     "giorni prima di D**, altrimenti il titolo resta fuori (contato nei risultati): una fila ferma da anni, per esempio di un'azienda "
     "passata a un elemento che non è fra quelli della voce, non dà più il segnale."),
    ("I125 I140 I150 I153", "* **Il settore** è il codice SIC dell'elenco dei depositi della SEC di oggi (come la prova 31); un'azienda "
     "senza il codice resta fuori (non si sa se va esclusa)."),
    ("I117", "* **Gli 8-K 2.02 del 2015** non sono nel file della prova 30 (comincia il 4 gennaio 2016): come dice la scheda, si parte da "
     "fine dicembre 2016 (prima decisione con gli 8-K del gennaio 2016). «Comunica nel mese che viene»: un 8-K 2.02 del simbolo di allora "
     "con la data di deposito nel mese di calendario che viene, un anno prima (`dati/P030_comunicati.csv.gz`)."),
    ("I117", "* **L'utile per azione** (I117): `EarningsPerShareDiluted`, poi `EarningsPerShareBasicAndDiluted`. **I frazionamenti**: ogni "
     "valore si porta alla base del giorno della decisione dividendolo per i frazionamenti con la data **dopo il suo deposito** (un bilancio "
     "depositato dopo un frazionamento è già nella base nuova, come quello di Walmart del marzo 2024); il quarto trimestre si fa con i "
     "valori già portati alla stessa base. **Precisazione del 7 dicembre 2026, dopo la revisione e prima di qualsiasi calcolo:** le barre "
     "di Alpaca partono dal 2 novembre 2015, ma la fila delle decisioni fino a circa metà 2021 comincia prima. I frazionamenti **prima del "
     "2 novembre 2015** vengono da **Yahoo** (eventi «split» dal 1° gennaio 2009, `stock/dati/yahoo.py`, `frazionamenti`, scaricati una "
     "volta e tenuti fuori dal repository), quelli dal 2 novembre 2015 dalle barre. Yahoo vale per un simbolo solo se i suoi "
     "frazionamenti dal 2 novembre 2015 al giorno della decisione sono quelli delle barre (stesso giorno ± 3, rapporto entro l'1%; "
     "altrimenti forse è un'altra azienda con lo stesso simbolo). **Se Yahoo non dà il simbolo** (o non vale), l'azienda resta fuori "
     "quando la sua fila (gli esercizi dei 23 trimestri, compresi i primi tre trimestri dell'esercizio di un quarto) contiene valori "
     "depositati prima del 2 novembre 2015; con la fila tutta dopo bastano le barre. I simboli senza Yahoo e i titoli lasciati fuori per "
     "questo si contano nei risultati. **La fila**: t − 1 è l'ultimo trimestre con l'utile depositato prima di D; "
     "servono i 23 trimestri da t − 23 a t − 1 uno dopo l'altro (per sapere dove stanno t − 4, ..., t − 20); i ranghi dei 20 da t − 23 a "
     "t − 4 con la media a pari valore."),
    ("I125", "* **I due esercizi** (I125): i due più recenti con tutti e quattro i trimestri depositati prima di D, anche se non sono uno "
     "dopo l'altro; la quota = le vendite del trimestre con il numero del trimestre che viene / la somma dei quattro (= l'anno). Il "
     "trimestre che viene: quello dopo l'ultimo trimestre con le vendite depositate (dopo il quarto, il primo)."),
    ("I124 I66 I121", "* **La redditività lorda** (I124, e la prima parte della I66 e della I121). **Precisazione del 7 dicembre 2026, "
     "dopo la revisione e prima di qualsiasi calcolo** (due revisori separati: il file della prova 31 dava un solo codice SEC per simbolo, "
     "così FTI nel 2016 usava i conti di TechnipFMC depositati nel 2017-2018; esercizi fino a 9 anni prima, come AT&T con il 2014 a fine "
     "2024; gli ultimi valori depositati, anche nel 2025-2026): non più il file della prova 31, ma i fatti della SEC (`fatti_sec`, sopra), "
     "con il **primo valore depositato** e la sua data e il **codice SEC di allora** (`codice_al`, come le altre due parti). **L'utile "
     "lordo**: `GrossProfit`; senza, i ricavi meno il costo del venduto dello stesso esercizio (le voci e l'ordine della prova 31); se ci "
     "sono tutti e due, vale il primo depositato (a pari giorno `GrossProfit`). Diviso **i beni** (`Assets`) alla fine dell'esercizio (lo "
     "stesso giorno o il più vicino entro 3 giorni), se positivi. **L'esercizio**: fra quelli chiusi almeno 120 giorni prima di D (la "
     "scheda) e **non più di 495 giorni prima** (la variante B della revisione della prova 31), con il valore annuo depositato in un 10-K "
     "prima di D, il più recente con la redditività (come la prova 31, che prende l'ultimo con la redditività); senza un esercizio così il "
     "titolo resta fuori. **Le finanziarie** (SIC da 6000 a 6999) dal SIC di oggi dell'elenco "
     "della SEC (la stessa fonte della prova 31); un SIC mancante non esclude, come nella prova 31. Il confronto con la prova 31 non è più "
     "alla pari: è il prezzo di un dato senza sguardo nel futuro."),
    ("I66 I121", "* **Le tre parti come nelle loro prove** (I66, I121): solo i membri con la chiusura del giorno (come le tre prove); la "
     "redditività dai fatti della SEC (sopra, precisazione del 7 dicembre); l'emissione netta come la prova 39 (`p039.emissione`, codice di allora, frazionamenti delle "
     "barre); la somiglianza come la prova 41 (`p041.segnale`: l'ultimo bilancio depositato prima del giorno e non più di 122 giorni prima), "
     "classificata dentro il tipo di bilancio **fra tutti i membri con la terza parte** (`p041.in_classifica`, come la prova 41)."),
    ("I66", "* **Il punteggio** (I66): fra i membri con tutte e tre le parti, per ogni parte il rango (medio a pari valore) portato fra 0 e "
     "1 con (rango − 1) / (n − 1) (con un titolo solo, 0,5), nel verso della sua prova (redditività alta, emissione bassa, somiglianza "
     "alta = 1); il punteggio è la media dei tre. Decisioni da fine gennaio 2017."),
    ("I129", "* **Il rendimento dei beni** (I129): l'utile netto della capogruppo (`NetIncomeLoss`) del trimestre diviso la media dei beni "
     "(`Assets`) al giorno prima dell'inizio del trimestre e alla fine (lo stesso giorno o il più vicino entro 3 giorni); senza uno dei "
     "due, quel trimestre non c'è. **Gli ultimi 16 trimestri**: quelli con il rendimento e la fine negli ultimi 1.415 giorni (15,5 "
     "trimestri) fino alla fine del più recente con il rendimento; ne servono almeno 8; deviazione standard campionaria (diviso n − 1)."),
    ("I140", "* **Le date** (I140): le fini degli esercizi sono le date dei valori dell'attivo corrente depositati per primi in un 10-K; la "
     "fine del secondo trimestre è la data di un valore dell'attivo corrente depositato per primo in un 10-Q fra 170 e 200 giorni dopo la "
     "fine dell'esercizio prima (la più vicina a 182); i valori si prendono alla data esatta. «Chiuso almeno 6 mesi prima»: la fine più 6 "
     "mesi di calendario non dopo D. Se l'esercizio scelto non ha tutti i valori, il titolo resta fuori (nessun ritorno a un esercizio "
     "più vecchio)."),
    ("I140", "* **Le voci del capitale circolante** (I140): la cassa è `CashCashEquivalentsAndShortTermInvestments`; senza, la cassa "
     "(`CashAndCashEquivalentsAtCarryingValue`, poi `Cash`) più gli investimenti a breve (`ShortTermInvestments`, zero se mancano); senza "
     "cassa, fuori. Il debito a breve è `DebtCurrent`; senza, i prestiti a breve (`ShortTermBorrowings`, o `CommercialPaper` se mancano) "
     "più la parte corrente del debito a lungo (`LongTermDebtCurrent`), zero quelli che mancano. Le tasse da pagare "
     "`AccruedIncomeTaxesCurrent`, poi `TaxesPayableCurrent`, zero se mancano."),
    ("I150", "* **Le voci** (I150): crediti `AccountsReceivableNetCurrent` (poi `ReceivablesNetCurrent`); ricavi e costo del venduto come la "
     "prova 31; spese generali, amministrative e di vendita `SellingGeneralAndAdministrativeExpense` (senza, la somma delle due parti che ci "
     "sono, `GeneralAndAdministrativeExpense` e `SellingAndMarketingExpense` o `SellingExpense`); ammortamenti `DepreciationDepletionAndAmortization` (poi "
     "`DepreciationAndAmortization`, `DepreciationAmortizationAndAccretionNet`, `Depreciation`); immobilizzazioni `PropertyPlantAndEquipmentNet` (poi con i diritti d'uso); debito a "
     "lungo `LongTermDebtNoncurrent` (poi `LongTermDebtAndCapitalLeaseObligations`; senza, `LongTermDebt` meno la parte corrente "
     "`LongTermDebtCurrent`, zero se manca); flusso operativo "
     "`NetCashProvidedByUsedInOperatingActivities`. **L'utile delle attività continuative**: `IncomeLossFromContinuingOperations`; senza, "
     "l'utile con la parte dei soci di minoranza (`ProfitLoss`, poi `NetIncomeLoss`) **solo se** per quell'esercizio l'azienda non ha "
     "depositato un utile delle attività cessate (allora i due coincidono); altrimenti fuori."),
    ("I150", "* **Gli esercizi** (I150): t è l'esercizio dei ricavi annui più recente con la fine più 4 mesi di calendario non dopo D (come "
     "lo studio entra il primo giorno del quinto mese); t − 1 quello con la fine fra 340 e 390 giorni prima; i valori a una data allo "
     "stesso giorno della fine o entro 3 giorni. Divisioni per zero o valori non finiti: fuori. **Precisazione del 7 dicembre 2026, dopo "
     "la revisione e prima di qualsiasi calcolo:** l'esercizio t deve finire **non più di 495 giorni prima di D**, altrimenti il titolo "
     "resta fuori (nessun ritorno a un esercizio più vecchio: un'azienda i cui ricavi passano a un elemento che non è fra quelli della voce "
     "non dà più il segnale con un esercizio vecchio). **Il taglio all'1% e al 99%**: a ogni "
     "decisione, fra i membri con tutte le otto variabili, ogni variabile ai suoi percentili 1 e 99 (interpolazione lineare di numpy); poi "
     "M. Finanziarie: SIC da 6000 a 6899 (la scheda)."),
    ("I121", "* **Il punteggio Net** (I121): all'ultima chiusura di mese prima dell'ingresso, fra i membri dell'S&P 500 di quel giorno con "
     "la chiusura; per ogni parte (come la I66, sopra) il lato comprato è il 20% migliore e quello venduto il 20% peggiore dei membri con "
     "la parte (n = quanti / 5, per difetto; a pari valore in ordine alfabetico, come `p031.scegli`, e un titolo che per i pari valori "
     "finisce nei due lati conta zero; senza il tetto dei 50 e la soglia dei 100, che sono della forma A, non dell'anomalia). Le "
     "finanziarie non hanno la prima parte."),
    ("I121", "* **L'evento** (I121): per ogni 8-K 2.02 del file della prova 30 (tutti, anche quelli a meno di 20 giorni dal precedente: un "
     "secondo evento su un titolo già aperto il banco lo salta e lo conta), la data prevista = deposito + 364 giorni, il giorno di borsa "
     "dopo se non lo è; l'ingresso all'apertura del giorno di borsa prima della data prevista, la decisione alla chiusura del giorno prima "
     "dell'ingresso; il verso dell'evento dal suo Net (`Evento.verso`), N = 3; ingressi dal 1° febbraio 2017 (le prove 39 e 41 partono a "
     "gennaio 2017)."),
    ("I13", "* **Il comunicato e la reazione** (I13): fra gli 8-K 2.02 del file della prova 30 con D − d ≤ 92 giorni e il giorno di borsa "
     "dopo d non oltre D, il più recente; la reazione con le chiusure rettificate del giorno di borsa prima di d e di quello dopo d, del "
     "titolo e dello SPY; se ne manca una, nessun segnale (non si torna a un 8-K più vecchio)."),
    ("I80", "* **I dividendi** (I80): quelli in contanti dell'archivio delle azioni societarie di Alpaca (`azioni_complete`, la data dello "
     "stacco nell'indice); due righe uguali (stesso giorno e importo) contano una volta; un simbolo senza archivio non ha dividendi (non è "
     "fra i candidati). «I 12 mesi prima di D»: lo stacco dopo lo stesso giorno di un anno prima e fino a D. Ogni importo si porta alla base "
     "di D dividendolo per i frazionamenti delle barre con la data dopo lo stacco. La chiusura non rettificata della barra di D (senza "
     "barra: fuori)."),
    ("I80", "* **Il mese** (I80): ogni evento ha il suo N, i giorni di borsa del mese che viene (l'ingresso all'apertura del primo, l'uscita "
     "all'apertura del primo del mese dopo, `Evento.giorni`); la decisione di fine novembre 2024 resta aperta fino alla chiusura del 31 "
     "dicembre 2024. Decisioni da fine dicembre 2016 a fine novembre 2024. **Un titolo scelto due mesi di fila** (chi paga ogni mese, come "
     "Realty Income): **deviazione dalla scheda dichiarata prima del calcolo** (precisazione del 7 dicembre 2026, dopo la revisione). La "
     "scheda dice di comprare tutti i 40 e di chiudere al mese dopo; nel banco il titolo esce all'apertura del primo giorno di borsa del "
     "mese e dovrebbe rientrare alla stessa apertura, ma il banco (forma C, un titolo per volta) lo salta e lo conta («titolo già aperto», "
     "nei risultati): il secondo mese quel titolo resta fuori, e così un mese sì e uno no. Non si cambia il banco (la regola è comune a "
     "tutte le idee della forma C) e non si prolunga l'evento nella decisione del mese prima (sarebbe uno sguardo nel futuro)."),
    ("I143", "* **Il ritardo** (I143): dagli elenchi dei depositi della SEC (le pagine più vecchie dal 2015 comprese), solo la forma «10-Q» "
     "esatta; «depositato prima di D»: la data di deposito prima di D; «non più di 12 mesi prima»: D − deposito ≤ 365 giorni; il ritardo = "
     "deposito − `reportDate` in giorni di calendario; se l'ultimo 10-Q non ha la data di fine periodo, nessun segnale."),
    ("I153", "* **La città** (I153): il codice postale (5 cifre) dell'indirizzo «business» di oggi; l'area del censimento 2010 dello stesso "
     "numero (i codici delle caselle postali o di una sola azienda non ci sono: senza città); la contea con più abitanti del codice; l'area "
     "metropolitana della contea nelle delimitazioni del 2018 (il file del Census con la popolazione del 2010); le 20 aree con più abitanti "
     "al censimento 2010. Il settore: il SIC di oggi nei 12 settori di French (fuori dagli intervalli: 12, «Other»)."),
    ("I153", "* **Il segnale** (I153): il rendimento del mese di ogni membro = chiusura rettificata di D / quella dell'ultimo giorno di borsa "
     "del mese prima − 1, tutte e due; i colleghi sono gli altri membri di D con la stessa area, un altro settore e il rendimento (due "
     "classi della stessa azienda hanno lo stesso settore: mai colleghe); almeno 3, media semplice."),
    ("I148", "* **Le azioni** (I148): `CommonStockSharesOutstanding` alla fine dell'esercizio (± 3 giorni), portate alla base della fine "
     "dell'esercizio dividendo per i frazionamenti con la data dopo la fine e fino al deposito (il bilancio le dà già nella base nuova); "
     "senza, fuori (nessun ripiego sul numero di copertina). **L'esercizio**: i ricavi annui con la fine nell'anno Y (il più recente se sono "
     "due); tutti i valori depositati prima del giorno della regressione. EPS = (ricavi − costo del venduto − spese generali) / azioni, con "
     "il costo del venduto nell'ordine della prova 31 e le spese generali come la I150 (`SellingGeneralAndAdministrativeExpense`, o la "
     "somma delle sue due parti)."),
    ("I148", "* **Il prezzo e i dividendi** (I148): la chiusura non rettificata della barra dell'ultimo giorno di borsa non dopo la fine "
     "dell'esercizio (senza barra: fuori); DPS = la somma dei dividendi in contanti di Alpaca con lo stacco dentro l'esercizio (dall'inizio "
     "dei ricavi annui alla fine), ognuno portato alla base della fine dell'esercizio (diviso i frazionamenti dopo lo stacco e fino alla "
     "fine); un simbolo senza l'archivio: fuori; nessuno stacco: zero. **Precisazione del 7 dicembre 2026, dopo la revisione e prima di "
     "qualsiasi calcolo:** l'archivio dei dividendi comincia il 1° novembre 2015 (`rinnova_azioni.RICERCA`); un esercizio che comincia "
     "prima (nella regressione di giugno 2017 quelli finiti fra gennaio e ottobre 2016) perderebbe gli stacchi dei primi mesi e il DPS "
     "uscirebbe più basso senza avviso: **quel titolo resta fuori dalla regressione**."),
    ("I148", "* **La regressione** (I148): all'ultimo giorno di borsa di giugno, con i membri di quel giorno e i soli dati noti quel giorno; "
     "le quattro variabili (non il prezzo, già fra 1 e 1.000) tagliate ai percentili 1 e 99 fra i titoli della regressione; minimi quadrati "
     "con la costante (`numpy.linalg.lstsq`), almeno 6 titoli; Price* = log del valore stimato con le variabili tagliate. Ogni decisione "
     "usa la regressione dell'ultimo giugno non dopo il suo giorno; prima di fine giugno 2017, nessun segnale."),
]

REGISTRATE = ("I117", "I125", "I124", "I66", "I129", "I140", "I150", "I121", "I13", "I80", "I143", "I153", "I148")


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea di questo lotto; dopo un calcolo, anche i suoi conteggi (`CONTATI`)."""
    return [t for idee, t in AMBIGUITA if (idee == "tutte" and codice in REGISTRATE) or codice in idee.split()] + righe_contati(codice)


# --- attrezzi comuni -----------------------------------------------------------------------------------------------------------------
def aggiungi_mesi(d: date, n: int) -> date:
    """Lo stesso giorno n mesi di calendario dopo (l'ultimo del mese se quel giorno non c'è)."""
    m = d.month - 1 + n
    a, m = d.year + m // 12, m % 12 + 1
    return date(a, m, min(d.day, calendar.monthrange(a, m)[1]))


def mese_dopo(d: date) -> tuple[int, int]:
    return (d.year + 1, 1) if d.month == 12 else (d.year, d.month + 1)


def rango01(valori: Sequence[float]) -> np.ndarray:
    """Il rango (medio a pari valore) portato fra 0 e 1: (rango − 1) / (n − 1); con un valore solo, 0,5."""
    x = np.asarray(valori, dtype=float)
    if len(x) == 1:
        return np.array([0.5])
    return (rankdata(x, method="average") - 1) / (len(x) - 1)


def taglia(x: np.ndarray, basso: float = 1.0, alto: float = 99.0) -> np.ndarray:
    """Ogni colonna ai suoi percentili `basso` e `alto` (interpolazione lineare di numpy)."""
    x = np.asarray(x, dtype=float)
    if not len(x):
        return x
    return np.clip(x, np.percentile(x, basso, axis=0), np.percentile(x, alto, axis=0))


def base_di_oggi(fr: Mapping[date, float]) -> Callable[[date], float]:
    """Per un valore per azione di un certo giorno: 1 / i frazionamenti con la data dopo quel giorno (fino al giorno della vista)."""
    voci = sorted(fr.items())

    def fattore(giorno: date) -> float:
        x = 1.0
        for d, r in voci:
            if d > giorno:
                x *= r
        return 1.0 / x
    return fattore


def frazionamenti_fra(fr: Mapping[date, float], dopo: date, fino: date) -> float:
    """Il prodotto dei frazionamenti con la data dopo `dopo` e fino a `fino` compreso."""
    return math.prod(r for d, r in fr.items() if dopo < d <= fino)


def cik_di(vista: Vista, simboli: Iterable[str]) -> dict[str, int]:
    """Il codice SEC di allora di ogni simbolo (`codice_al`: l'ultimo modulo depositato prima del giorno, entro 365 giorni)."""
    c = vista.extra("codici")
    if not len(c):
        return {}
    voluti = set(simboli)
    c = c[c["simbolo"].isin(voluti)]
    out = {}
    for s, g in c.groupby("simbolo", sort=False):
        righe = sorted(zip(g.index, g["cik"].astype(int)))
        k = codice_al(righe, vista.giorno)
        if k is not None:
            out[s] = int(k)
    return out


def settori_di(vista: Vista) -> dict[int, int | None]:
    s = vista.extra("settori")
    return {int(k): (None if v is None or (isinstance(v, float) and math.isnan(v)) else int(v)) for k, v in zip(s["cik"], s["sic"])}


def fatti_dei_titoli(vista: Vista, titoli: Iterable[str]) -> tuple[dict[str, int], dict[int, dict[str, list[fs.Valore]]]]:
    """(simbolo → codice di allora, codice → voce → i valori depositati prima del giorno della vista)."""
    ciks = cik_di(vista, [s for s in titoli if s != SPY])
    tab = vista.extra("fatti")
    giorno = pd.Timestamp(vista.giorno)
    tab = tab[tab["deposito"] < giorno]                     # già fatto dalla vista (il giorno dopo il deposito): qui per sicurezza
    return ciks, fs.per_azienda(tab, set(ciks.values()))


# --- i caricatori dei dati in più ---------------------------------------------------------------------------------------------------
def _codici(finta: bool, simboli: Iterable[str]) -> pd.DataFrame:
    """I codici SEC dei simboli con il giorno del modulo dei dirigenti nell'indice (la prova 39); finti con `finta`."""
    simboli = sorted(set(simboli) - {SPY})
    if finta:
        return l1._circolazione_finta(simboli)["codici"]
    from stock.prove.p039 import carica_dati
    codici, _ = carica_dati()
    righe = [(g, s, k) for s in simboli for g, k in codici.get(s, [])]
    return pd.DataFrame(righe, columns=["giorno", "simbolo", "cik"]).sort_values(["giorno", "cik"], kind="stable").set_index("giorno")


def _ciks(codici: pd.DataFrame) -> list[int]:
    return sorted({int(x) for x in codici["cik"]})


@lru_cache(maxsize=8)
def _fatti_finti(ciks: tuple[int, ...], voci: tuple[str, ...]) -> pd.DataFrame:
    return fs.tabella(ciks, voci, finta=True)


def _fatti(finta: bool, ciks: Sequence[int], voci: Sequence[str]) -> pd.DataFrame:
    if finta:
        return _fatti_finti(tuple(sorted(ciks)), tuple(voci)).copy()
    return fs.tabella(ciks, voci, avanzamento=True)


def _sic_finto(cik: int) -> int:
    return {0: 6021, 1: 4911}.get(cik % 20, (2834, 3571, 5311, 7372, 1311, 3711, 2000, 3812)[cik % 8])


def _settori(finta: bool, ciks: Sequence[int]) -> pd.DataFrame:
    """Il codice SIC di oggi di ogni azienda dall'elenco dei depositi della SEC (finto con `finta`)."""
    if finta:
        righe = [(k, _sic_finto(k)) for k in ciks]
    else:
        h = fs.contatto()
        righe = [(k, fs.settore(fs.elenco(k, h))) for k in ciks]
    return pd.DataFrame(righe, columns=["cik", "sic"], dtype=object)


def carica_fatti(voci: Sequence[str], con_settori: bool = False) -> Callable[..., dict[str, Any]]:
    """Il caricatore di una scheda con i fatti della SEC: i codici di allora, i fatti delle `voci` (giorno dopo il deposito nell'indice)
    e, se servono, i settori. Senza `SEC_CONTATTO` il calcolo vero si ferma subito con un messaggio chiaro."""
    def carica(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
        if not finta:
            fs.contatto()
        codici = _codici(finta, simboli)
        ciks = _ciks(codici)
        out = {"codici": codici, "fatti": _fatti(finta, ciks, voci)}
        if con_settori:
            out["settori"] = _settori(finta, ciks)
        return out
    return carica


def _comunicati(finta: bool, simboli: Iterable[str]) -> pd.DataFrame:
    """Le date di deposito degli 8-K 2.02 per simbolo di allora (`dati/P030_comunicati.csv.gz`), la data nell'indice; finte con `finta`
    (a fine gennaio, aprile, luglio e ottobre)."""
    simboli = set(simboli) - {SPY}
    if finta:
        righe = []
        for s in sorted(simboli):
            rng = np.random.default_rng(zlib.crc32(s.encode()))
            for a in range(2016, 2025):
                for m in (1, 4, 7, 10):
                    righe.append((date(a, m, int(rng.integers(20, 29))), s))
        d = pd.DataFrame(righe, columns=["deposito", "simbolo"])
    else:
        d = pd.read_csv(banco.QUI / "dati" / "P030_comunicati.csv.gz", dtype={"simbolo_allora": str}, keep_default_na=False)
        d = pd.DataFrame({"deposito": pd.to_datetime(d["deposito"]).dt.date, "simbolo": d["simbolo_allora"]})
        d = d[d["simbolo"].isin(simboli)]
    return d.sort_values(["deposito", "simbolo"], kind="stable").set_index("deposito")


def carica_comunicati(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return {"comunicati": _comunicati(finta, simboli)}


def _frazionamenti_yahoo(finta: bool, simboli: Iterable[str]) -> dict[str, Any]:
    """I frazionamenti di Yahoo dal 2009 (I117): il giorno dello stacco nell'indice, il simbolo, il rapporto (quote nuove per ogni quota
    vecchia), e i simboli che Yahoo non dà. Scaricati una volta (`stock/dati/yahoo.py`, `frazionamenti`) e tenuti fuori dal repository
    (`archivio.cartella_dati()/yahoo/frazionamenti`); un errore della rete non si tiene nella cache (si riprova al lancio dopo) e il
    simbolo, per quel calcolo, è senza Yahoo. Finti con `finta`: nessun frazionamento prima del 2015, quello del titolo finto T005, un
    simbolo su dieci senza Yahoo."""
    simboli = sorted(set(simboli) - {SPY})
    righe, senza = [], []
    if finta:
        for s in simboli:
            if zlib.crc32(s.encode()) % 10 == 0:
                senza.append(s)
            elif s == "T005":
                righe.append((banco.FRAZIONA_FINTO, s, 2.0))
    else:
        import requests

        from stock.dati import archivio, yahoo
        cartella = archivio.cartella_dati() / "yahoo" / "frazionamenti"
        cartella.mkdir(parents=True, exist_ok=True)
        errori = 0
        for s in simboli:
            f = cartella / f"{s}.json"
            if f.exists():
                x = json.loads(f.read_text())
            else:
                try:
                    fr = yahoo.frazionamenti(s, YAHOO_DAL, banco.FINO.isoformat())
                except (requests.RequestException, ValueError, KeyError, TypeError, ZeroDivisionError):
                    errori += 1
                    senza.append(s)
                    continue
                x = {"assente": fr is None, "frazionamenti": {d.isoformat(): r for d, r in sorted((fr or {}).items())}}
                f.write_text(json.dumps(x))
                orologio.sleep(1)
            if x["assente"]:
                senza.append(s)
                continue
            righe += [(date.fromisoformat(d), s, float(r)) for d, r in x["frazionamenti"].items() if float(r) > 0]
        print(f"frazionamenti di Yahoo: {len(simboli)} simboli, senza {len(senza)} (per un errore della rete {errori})", flush=True)
    _segna("I117", "yahoo_senza", senza)
    t = pd.DataFrame(righe, columns=["data", "simbolo", "rapporto"])
    t = t[[d <= banco.FINO for d in t["data"]]].sort_values(["data", "simbolo"], kind="stable")
    return {"frazionamenti_yahoo": t.set_index(pd.Index(list(t["data"]), dtype=object, name="data"))[["simbolo", "rapporto"]],
            "yahoo_senza": tuple(senza)}


def _azioni_finte(codici: pd.DataFrame) -> pd.DataFrame:
    righe = []
    for k in _ciks(codici):
        rng = np.random.default_rng(k + 1)
        n = 1e8 * (1 + k % 9)
        for a in range(2015, 2025):
            for m in (2, 5, 8, 11):
                n *= math.exp(float(rng.normal(0, 0.02)))
                d = date(a, m, 10)
                righe.append((d, k, d - timedelta(days=20), n))
    return pd.DataFrame(righe, columns=["deposito", "cik", "fine", "azioni"]).set_index("deposito")


def _somiglianze_finte(codici: pd.DataFrame) -> pd.DataFrame:
    righe = []
    for k in _ciks(codici):
        rng = np.random.default_rng(k + 2)
        for a in range(2015, 2025):
            for m, tipo in ((2, "10-K"), (5, "10-Q"), (8, "10-Q"), (11, "10-Q")):
                righe.append((date(a, m, 15), k, float(rng.uniform(0.8, 1.0)), tipo))
    return pd.DataFrame(righe, columns=["deposito", "cik", "somiglianza", "tipo"]).set_index("deposito")


carica_redditivita = carica_fatti(VOCI_REDDITIVITA, con_settori=True)


def carica_tre_parti(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """Le tre parti delle prove 31, 39 e 41: la redditività dai fatti della SEC con i codici di allora e i settori (`carica_redditivita`),
    le azioni in circolazione della prova 39 (giorno del modulo e giorno del deposito nell'indice), le somiglianze della prova 41 (giorno
    del deposito nell'indice). Senza `SEC_CONTATTO` il calcolo vero si ferma subito."""
    out = carica_redditivita(finta, simboli)
    codici = out["codici"]
    if finta:
        azioni, somi = _azioni_finte(codici), _somiglianze_finte(codici)
    else:
        a = l1._circolazione_vera()
        azioni = a["azioni"]
        s = pd.read_csv(banco.QUI / "dati" / "P041_somiglianze.csv.gz").dropna(subset=["somiglianza"])
        somi = pd.DataFrame({"cik": s["cik"].astype(int).to_numpy(), "somiglianza": s["somiglianza"].astype(float).to_numpy(),
                             "tipo": s["tipo"].to_numpy()}, index=pd.Index(pd.to_datetime(s["deposito"]).dt.date, name="deposito"))
    return {**out, "codici": codici, "azioni": azioni, "somiglianze": somi.sort_index(kind="stable")}


# --- le tre parti dei conti (I124, I66, I121) ---------------------------------------------------------------------------------------
def _con_la_chiusura(vista: Vista, giorno: date, titoli: Iterable[str]) -> list[str]:
    ch = vista.chiusure
    if giorno not in ch.index:
        return []
    riga = ch.loc[giorno]
    return [s for s in titoli if s != SPY and s in ch.columns and np.isfinite(riga[s])]


def redditivita_lorda(f: Mapping[str, list[fs.Valore]], giorno: date) -> float | None:
    """La redditività lorda (utile lordo / beni) dai fatti della SEC: l'esercizio più recente con il valore annuo depositato in un 10-K
    prima del giorno, chiuso almeno 120 giorni prima (la scheda, come la prova 31) e non più di 495 giorni prima (`ETA_ESERCIZIO`). L'utile
    lordo è `GrossProfit`, altrimenti i ricavi meno il costo del venduto (l'ordine della prova 31); con tutti e due, il primo depositato (a
    pari giorno `GrossProfit`). I beni alla fine dell'esercizio (entro 3 giorni), positivi. None senza un esercizio così."""
    vis = {k: [v for v in x if v.deposito < giorno] for k, x in f.items()}
    lordo = {e: v for e, v in fs.annui(vis.get("utile_lordo", [])).items() if v.forma.startswith("10-K")}
    ricavi = {e: v for e, v in fs.annui(vis.get("ricavi", [])).items() if v.forma.startswith("10-K")}
    costo = fs.annui(vis.get("costo_del_venduto", []))
    for e in sorted(set(lordo) | set(ricavi), reverse=True):
        eta = (giorno - e).days
        if eta < RITARDO.days or eta > ETA_ESERCIZIO:
            continue
        scelte = []                                                   # (deposito, ordine, utile lordo)
        if e in lordo:
            scelte.append((lordo[e].deposito, 0, lordo[e].valore))
        if e in ricavi and e in costo:
            scelte.append((max(ricavi[e].deposito, costo[e].deposito), 1, ricavi[e].valore - costo[e].valore))
        b = fs.a_data(vis.get("beni", []), e)
        if not scelte or b is None or not b.valore > 0:
            continue
        u = min(scelte)[2]
        if math.isfinite(u):
            return u / b.valore
    return None


def redditivita_dei_titoli(vista: Vista, giorno: date, titoli: Iterable[str]) -> dict[str, float]:
    """La redditività lorda (`redditivita_lorda`) di ogni titolo, con il codice SEC di allora; senza le finanziarie (SIC da 6000 a 6999,
    un SIC mancante non esclude, come la prova 31)."""
    ciks, fatti = fatti_dei_titoli(vista, [s for s in titoli if s != SPY])
    sic = settori_di(vista)
    out = {}
    for s, k in ciks.items():
        if finanziaria(sic.get(k)):
            continue
        v = redditivita_lorda(fatti.get(k, {}), giorno)
        if v is not None and math.isfinite(v):
            out[s] = float(v)
    return out


def parti_dei_conti(vista: Vista, giorno: date, titoli: Iterable[str]) -> tuple[dict[str, float], dict[str, float], dict[str, float]]:
    """Le tre parti come nelle loro prove, per i titoli con la chiusura del giorno: (redditività, emissione netta, somiglianza classificata
    dentro il tipo)."""
    nomi = _con_la_chiusura(vista, giorno, titoli)
    red = redditivita_dei_titoli(vista, giorno, nomi)
    ciks = cik_di(vista, nomi)
    az: dict[int, list[tuple[date, date, float]]] = {}
    a = vista.extra("azioni")
    for d, k, f, n in zip(a.index, a["cik"], a["fine"], a["azioni"]):
        az.setdefault(int(k), []).append((d, f, float(n)))
    emi = {}
    for s in nomi:
        k = ciks.get(s)
        if k is None:
            continue
        e = emissione(sorted(az.get(k, [])), giorno, frazionamenti(vista, s))
        if e is not None and math.isfinite(e):
            emi[s] = float(e)
    so: dict[int, list[tuple[date, float, str]]] = {}
    x = vista.extra("somiglianze")
    for d, k, v, t in zip(x.index, x["cik"], x["somiglianza"], x["tipo"]):
        so.setdefault(int(k), []).append((d, float(v), str(t)))
    grezzi = {}
    for s in nomi:
        k = ciks.get(s)
        if k is None:
            continue
        y = segnale(sorted(so.get(k, [])), giorno)
        if y is not None:
            grezzi[s] = y
    return red, emi, in_classifica(grezzi)


# --- I124: la redditività lorda ogni mese (forma A, mese, verso +1) -------------------------------------------------------------------
def redditivita_mensile(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I124: la redditività lorda (utile lordo / beni) dell'esercizio chiuso almeno 120 giorni prima di D e non più di 495, dai fatti
    della SEC (precisazione del 7 dicembre 2026)."""
    return redditivita_dei_titoli(vista, giorno, [s for s in titoli if s != SPY])


# --- I66: le tre parti insieme (forma A, mese, verso +1) ----------------------------------------------------------------------------
def tre_parti(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I66: la media dei ranghi (fra 0 e 1) delle tre parti fra i membri con tutte e tre, nel verso delle loro prove."""
    if giorno < p["dal"]:
        return {}
    red, emi, som = parti_dei_conti(vista, giorno, titoli)
    chi = sorted(s for s in red if s in emi and s in som)
    if not chi:
        return {}
    r1 = rango01([red[s] for s in chi])
    r2 = rango01([-emi[s] for s in chi])
    r3 = rango01([som[s] for s in chi])
    return {s: float((a + b + c) / 3) for s, a, b, c in zip(chi, r1, r2, r3)}


# --- I121: le anomalie nei giorni del comunicato (forma C, N = 3, verso dal punteggio) --------------------------------------------------
def lati(valori: Mapping[str, float]) -> dict[str, int]:
    """+1 il 20% con il valore più alto, −1 il 20% con il più basso (n = quanti / 5 per difetto; a pari valore in ordine alfabetico, come
    `p031.scegli`); un titolo che per i pari valori finisce in tutti e due i lati conta zero."""
    n = len(valori) // 5
    if n == 0:
        return {}
    out: dict[str, int] = {}
    for s in sorted(valori, key=lambda s: (-valori[s], s))[:n]:
        out[s] = out.get(s, 0) + 1
    for s in sorted(valori, key=lambda s: (valori[s], s))[:n]:
        out[s] = out.get(s, 0) - 1
    return {s: v for s, v in out.items() if v}


def punteggio_net(vista: Vista, giorno: date) -> dict[str, int]:
    """Il Net di ogni membro del giorno: lati comprati meno lati venduti nelle tre parti."""
    red, emi, som = parti_dei_conti(vista, giorno, vista.membri(giorno))
    net: dict[str, int] = {}
    for parte in (lati(red), lati({s: -e for s, e in emi.items()}), lati(som)):
        for s, v in parte.items():
            net[s] = net.get(s, 0) + v
    return net


def anomalie_nei_comunicati(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I121: il giorno di borsa prima della data prevista del comunicato (8-K 2.02 + 364 giorni) si compra il titolo con Net ≥ +2
    (venduto lo SPY) o si vende quello con Net ≤ −2 (comprato lo SPY), per 3 giorni; Net all'ultima chiusura di mese prima dell'ingresso,
    con i soli dati di quel giorno."""
    cal = vista.giorni
    fini = [g for g in ultimi_dei_mesi(cal) if g >= p["net_dal"]]
    nets: dict[date, dict[str, int]] = {}
    out = []
    com = vista.extra("comunicati")
    for d, s in zip(com.index, com["simbolo"]):
        x = d + timedelta(days=int(p["anticipo"]))
        i = bisect.bisect_left(cal, x)                                 # la data prevista, o il giorno di borsa dopo
        if i >= len(cal) or i < 2:                                     # (una data prevista dopo il calendario: nessun ingresso)
            continue
        e = cal[i - 1]                                                 # l'ingresso: il giorno di borsa prima
        if e < p["dal"] or e > banco.FINO:
            continue
        k = bisect.bisect_left(fini, e) - 1                            # l'ultima chiusura di mese prima dell'ingresso
        if k < 0:
            continue
        me = fini[k]
        if me not in nets:
            nets[me] = punteggio_net(vista.al(me), me)
        n = nets[me].get(s, 0)
        if abs(n) >= p["soglia"]:                                      # nota da un anno: pubblica prima dell'apertura dell'ingresso,
            out.append(Evento(s, datetime.combine(e, time(9, 0)), 1 if n > 0 else -1))   # così l'S&P 500 è quello dell'ingresso
    return out


# --- I13: la deriva dopo i comunicati (forma A, mese, verso +1) ------------------------------------------------------------------------
def deriva_dopo_i_comunicati(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I13: la reazione al comunicato più recente nei 92 giorni prima di D (8-K 2.02 con il giorno di borsa dopo non oltre D):
    chiusura del giorno di borsa dopo / chiusura del giorno di borsa prima, meno lo stesso per lo SPY."""
    cal = vista.giorni
    ch = vista.chiusure
    com = vista.extra("comunicati")
    dal = giorno - timedelta(days=int(p["giorni"]))
    voluti = set(titoli) - {SPY}
    ultimo: dict[str, date] = {}
    for d, s in zip(com.index, com["simbolo"]):
        if s not in voluti or d < dal:
            continue
        j = bisect.bisect_right(cal, d)                                # il giorno di borsa dopo d
        if j >= len(cal) or cal[j] > giorno:
            continue
        if s not in ultimo or d > ultimo[s]:
            ultimo[s] = d
    if SPY not in ch.columns:
        return {}
    out = {}
    for s, d in ultimo.items():
        j, i = bisect.bisect_right(cal, d), bisect.bisect_left(cal, d) - 1
        if i < 0 or s not in ch.columns:
            continue
        a, b, sa, sb = ch.at[cal[i], s], ch.at[cal[j], s], ch.at[cal[i], SPY], ch.at[cal[j], SPY]
        if all(np.isfinite(v) and v > 0 for v in (a, b, sa, sb)):
            out[s] = float(b / a - sb / sa)
    return out


# --- I117: la stagionalità degli utili (forma A, mese, verso +1) -----------------------------------------------------------------------
def comunicano_nel_mese(vista: Vista, giorno: date) -> set[str]:
    """I simboli con un 8-K 2.02 depositato nel mese di calendario che viene, un anno prima."""
    a, m = mese_dopo(giorno)
    com = vista.extra("comunicati")
    return {s for d, s in zip(com.index, com["simbolo"]) if (d.year, d.month) == (a - 1, m)}


def earn_rank(t: Sequence[fs.Trimestre]) -> float | None:
    """EarnRank dei trimestri in fila che finiscono con t − 1: la media dei ranghi di t − 4, t − 8, t − 12, t − 16 e t − 20 fra i 20 da
    t − 23 a t − 4 (servono i 23 trimestri uno dopo l'altro)."""
    if len(t) < 23:
        return None
    catena = list(t[-23:])
    if not fs.consecutivi(catena):
        return None
    venti = [x.valore for x in catena[:20]]                          # da t − 23 a t − 4
    if not all(math.isfinite(v) for v in venti):
        return None
    r = rankdata(venti, method="average")
    return float(np.mean([r[19], r[15], r[11], r[7], r[3]]))       # t − 4, t − 8, t − 12, t − 16, t − 20


def stessi_frazionamenti(a: Mapping[date, float], b: Mapping[date, float]) -> bool:
    """Gli stessi frazionamenti: in fila, lo stesso giorno (± 3) e lo stesso rapporto (entro l'1%)."""
    x, y = sorted(a.items()), sorted(b.items())
    return len(x) == len(y) and all(abs((d1 - d2).days) <= fs.TOLLERANZA and abs(r1 / r2 - 1) <= 0.01 for (d1, r1), (d2, r2) in zip(x, y))


def frazionamenti_dal_2009(vista: Vista, s: str, senza: Iterable[str] | None = None) -> dict[date, float] | None:
    """I frazionamenti del simbolo fino al giorno della vista: quelli di Yahoo prima del 2 novembre 2015 (dove le barre di Alpaca non
    arrivano) e quelli delle barre dal 2 novembre 2015. None se Yahoo non dà il simbolo, o se i suoi frazionamenti dal 2 novembre 2015 al
    giorno non sono quelli delle barre (forse un'altra azienda con lo stesso simbolo)."""
    if s in set(vista.extra("yahoo_senza") if senza is None else senza):
        return None
    y = vista.extra("frazionamenti_yahoo")
    y = y[y["simbolo"] == s]
    fy = {d: float(r) for d, r in zip(y.index, y["rapporto"])}
    fb = {d: r for d, r in frazionamenti(vista, s).items() if d >= banco.CALENDARIO_DAL}
    if not stessi_frazionamenti({d: r for d, r in fy.items() if d >= banco.CALENDARIO_DAL}, fb):
        return None
    return {**{d: r for d, r in fy.items() if d < banco.CALENDARIO_DAL}, **fb}


def stagionalita_utili(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I117: EarnRank dell'utile per azione diluito (portato alla base di oggi, con i frazionamenti di Yahoo prima del novembre
    2015), fra i membri che si aspetta comunichino nel mese che viene; t − 1 non più di 200 giorni prima di D."""
    if giorno < p["dal"]:
        return {}
    chi = comunicano_nel_mese(vista, giorno)
    nomi = [s for s in titoli if s in chi and s != SPY]
    ciks, fatti = fatti_dei_titoli(vista, nomi)
    senza = set(vista.extra("yahoo_senza"))
    out = {}
    for s in nomi:
        k = ciks.get(s)
        if k is None:
            continue
        valori = fatti.get(k, {}).get("utile_per_azione_diluito", [])
        fr = frazionamenti_dal_2009(vista, s, senza)
        persi: list[fs.Valore] = []
        t = [x for x in fs.trimestri(valori, base_di_oggi(frazionamenti(vista, s) if fr is None else fr), persi) if x.deposito < giorno]
        _segna("I117", "quarti", {(k, a.fine) for a in persi})
        if not t or any(a.fine > t[-1].fine for a in persi):           # dopo t − 1 un quarto senza valore (elementi diversi): fuori
            continue
        if (giorno - t[-1].fine).days > ETA_TRIMESTRE:
            _segna("I117", "vecchi", {(s, giorno)})
            continue
        if fr is None:                                                # senza Yahoo: la fila tutta dopo il 2 novembre 2015
            esercizi = {x.esercizio for x in t[-23:]}
            if any(x.deposito < banco.CALENDARIO_DAL for x in t if x.esercizio in esercizi):
                _segna("I117", "senza_yahoo", {(s, giorno)})
                continue
        v = earn_rank(t)
        if v is not None:
            out[s] = v
    return out


# --- I125: la stagionalità delle vendite (forma A, mese, verso −1) ---------------------------------------------------------------------
def quota_stagionale(t: Sequence[fs.Trimestre], prossimo: int | None = None) -> float | None:
    """La media delle due quote (vendite del trimestre che viene / vendite dell'esercizio) dei due esercizi più recenti con tutti e
    quattro i trimestri; None se un trimestre di quei due ha vendite zero o negative. Il trimestre che viene: `prossimo`, o quello dopo
    l'ultimo di `t`."""
    if not t:
        return None
    prossimo = prossimo or t[-1].numero % 4 + 1
    per_es: dict[date, dict[int, float]] = {}
    for x in t:
        per_es.setdefault(x.esercizio, {})[x.numero] = x.valore
    pieni = [e for e in sorted(per_es) if set(per_es[e]) == {1, 2, 3, 4}][-2:]
    if len(pieni) < 2:
        return None
    quote = []
    for e in pieni:
        q = per_es[e]
        if any(not math.isfinite(v) or v <= 0 for v in q.values()):
            return None
        quote.append(q[prossimo] / sum(q.values()))
    return float(np.mean(quote))


def stagionalita_vendite(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I125: la quota delle vendite del trimestre che viene negli ultimi due esercizi; senza le finanziarie; t − 1 non più di 200
    giorni prima di D."""
    ciks, fatti = fatti_dei_titoli(vista, titoli)
    sic = settori_di(vista)
    out = {}
    for s, k in ciks.items():
        c = sic.get(k)
        if c is None or 6000 <= c <= 6999:
            continue
        persi: list[fs.Valore] = []
        t = [x for x in fs.trimestri(fatti.get(k, {}).get("ricavi", []), persi=persi) if x.deposito < giorno]
        _segna("I125", "quarti", {(k, a.fine) for a in persi})
        if not t:
            continue
        ultimo, prossimo = t[-1].fine, t[-1].numero % 4 + 1
        anni_dopo = [a.fine for a in persi if a.fine > ultimo]        # il 10-K dopo t − 1 senza il quarto (elementi diversi): le vendite
        if anni_dopo:                                                 # del quarto sono depositate, il trimestre che viene è il primo
            ultimo, prossimo = max(anni_dopo), 1
        if (giorno - ultimo).days > ETA_TRIMESTRE:
            _segna("I125", "vecchi", {(s, giorno)})
            continue
        v = quota_stagionale(t, prossimo)
        if v is not None:
            out[s] = v
    return out


# --- I129: la volatilità dei conti (forma A, mese, verso −1) -------------------------------------------------------------------------
def rendimenti_dei_beni(utile: Sequence[fs.Valore], beni: Sequence[fs.Valore], giorno: date,
                        persi: list[fs.Valore] | None = None) -> list[tuple[date, float]]:
    """(fine, utile del trimestre / media dei beni all'inizio e alla fine) dei trimestri depositati prima del giorno; in `persi` gli anni
    senza il quarto trimestre (elementi diversi)."""
    out = []
    for q in fs.trimestri(utile, persi=persi):
        if q.deposito >= giorno:
            continue
        a1 = fs.a_data(beni, q.fine)
        a0 = fs.a_data(beni, q.inizio - timedelta(days=1))
        if a0 is None or a1 is None or a0.deposito >= giorno or a1.deposito >= giorno:
            continue
        m = (a0.valore + a1.valore) / 2
        if m > 0 and math.isfinite(q.valore):
            out.append((q.fine, q.valore / m))
    return out


def volatilita_dei_conti(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I129: la deviazione standard del rendimento dei beni degli ultimi 16 trimestri (almeno 8); il più recente non più di 200
    giorni prima di D."""
    ciks, fatti = fatti_dei_titoli(vista, titoli)
    out = {}
    for s, k in ciks.items():
        f = fatti.get(k, {})
        persi: list[fs.Valore] = []
        r = rendimenti_dei_beni(f.get("utile_netto", []), f.get("beni", []), giorno, persi)
        _segna("I129", "quarti", {(k, a.fine) for a in persi if a.deposito < giorno})
        if not r:
            continue
        ultimo = r[-1][0]
        if (giorno - ultimo).days > ETA_TRIMESTRE:
            _segna("I129", "vecchi", {(s, giorno)})
            continue
        finestra = [v for fine, v in r if (ultimo - fine).days < int(p["finestra_giorni"])]
        if len(finestra) >= p["minimo"]:
            out[s] = float(np.std(finestra, ddof=1))
    return out


# --- I140: i tempi degli incassi (forma A, mese, verso +1) -------------------------------------------------------------------------
def _somma_o_zero(f: Mapping[str, list[fs.Valore]], voci: Sequence[str], d: date) -> float:
    return sum(v.valore for v in (fs.a_data(f.get(x, []), d, 0) for x in voci) if v is not None)


def circolante(f: Mapping[str, list[fs.Valore]], d: date) -> float | None:
    """Il capitale circolante non in cassa alla data esatta d: (attivo corrente − cassa e investimenti a breve) − (passivo corrente −
    debito a breve − tasse da pagare); None senza attivo corrente, cassa o passivo corrente."""
    ac = fs.a_data(f.get("attivo_corrente", []), d, 0)
    pc = fs.a_data(f.get("passivo_corrente", []), d, 0)
    cb = fs.a_data(f.get("cassa_e_breve", []), d, 0)
    if cb is not None:
        cassa = cb.valore
    else:
        c = fs.a_data(f.get("cassa", []), d, 0)
        if c is None:
            return None
        cassa = c.valore + _somma_o_zero(f, ("investimenti_a_breve",), d)
    if ac is None or pc is None:
        return None
    dc = fs.a_data(f.get("debito_a_breve", []), d, 0)
    if dc is not None:
        debito = dc.valore
    else:
        prestiti = fs.a_data(f.get("prestiti_a_breve", []), d, 0) or fs.a_data(f.get("carta_commerciale", []), d, 0)
        debito = (prestiti.valore if prestiti is not None else 0.0) + _somma_o_zero(f, ("debito_lungo_corrente",), d)
    tasse = fs.a_data(f.get("tasse_da_pagare", []), d, 0)
    return (ac.valore - cassa) - (pc.valore - debito - (tasse.valore if tasse is not None else 0.0))


def ycc(f: Mapping[str, list[fs.Valore]], giorno: date, mesi: int = 6) -> float | None:
    """YCC dell'esercizio più recente chiuso almeno `mesi` mesi prima del giorno e depositato prima: (NWC alla fine del secondo trimestre
    − NWC alla fine dell'esercizio) / beni alla fine dell'esercizio prima."""
    ac = [v for v in f.get("attivo_corrente", []) if v.inizio is None and v.deposito < giorno]
    fini_es = sorted({v.fine for v in ac if v.forma.startswith("10-K")})
    scelte = [e for e in fini_es if aggiungi_mesi(e, mesi) <= giorno]
    if not scelte:
        return None
    e = scelte[-1]
    prima = [x for x in fini_es if fs.ESERCIZIO[0] <= (e - x).days <= fs.ESERCIZIO[1]]
    if not prima:
        return None
    e0 = prima[-1]
    q2 = [v.fine for v in ac if v.forma.startswith("10-Q") and 170 <= (v.fine - e0).days <= 200]
    if not q2:
        return None
    d2 = min(q2, key=lambda d: (abs((d - e0).days - 182), d))
    a, b = circolante(f, d2), circolante(f, e)
    beni = fs.a_data(f.get("beni", []), e0, 0)
    if a is None or b is None or beni is None or beni.valore <= 0:
        return None
    return (a - b) / beni.valore


def tempi_degli_incassi(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I140: YCC dell'esercizio chiuso almeno 6 mesi prima; senza servizi di pubblica utilità e finanziarie."""
    ciks, fatti = fatti_dei_titoli(vista, titoli)
    sic = settori_di(vista)
    out = {}
    for s, k in ciks.items():
        c = sic.get(k)
        if c is None or 4900 <= c <= 4999 or 6000 <= c <= 6999:
            continue
        v = ycc(fatti.get(k, {}), giorno, int(p["mesi"]))
        if v is not None and math.isfinite(v):
            out[s] = float(v)
    return out


# --- I150: il punteggio di manipolazione (forma A, mese, verso −1) ---------------------------------------------------------------------
def spese_generali(f: Mapping[str, list[fs.Valore]], e: date) -> float | None:
    """Le spese generali, amministrative e di vendita dell'esercizio che finisce il giorno e: `SellingGeneralAndAdministrativeExpense`;
    senza, la somma delle due parti che ci sono (`GeneralAndAdministrativeExpense`, `SellingAndMarketingExpense` o `SellingExpense`);
    None senza nessuna delle due."""
    v = fs.annui(f.get("spese_generali", [])).get(e)
    if v is not None:
        return v.valore
    parti = [fs.annui(f.get(x, [])).get(e) for x in ("spese_amministrative", "spese_di_vendita")]
    return sum(x.valore for x in parti if x is not None) if any(x is not None for x in parti) else None


def debito_lungo(f: Mapping[str, list[fs.Valore]], e: date) -> float | None:
    """Il debito a lungo termine senza la parte corrente al giorno e: `LongTermDebtNoncurrent` (poi
    `LongTermDebtAndCapitalLeaseObligations`); senza, `LongTermDebt` meno `LongTermDebtCurrent` (zero se manca); None senza nessuno."""
    v = fs.a_data(f.get("debito_lungo", []), e)
    if v is not None:
        return v.valore
    tot = fs.a_data(f.get("debito_lungo_totale", []), e)
    if tot is None:
        return None
    corr = fs.a_data(f.get("debito_lungo_corrente", []), e)
    return tot.valore - (corr.valore if corr is not None else 0.0)


M_COSTANTE = -4.84
M_PESI = {"DSRI": 0.920, "GMI": 0.528, "AQI": 0.404, "SGI": 0.892, "DEPI": 0.115, "SGAI": -0.172, "TATA": 4.679, "LVGI": -0.327}


def voci_dell_esercizio(f: Mapping[str, list[fs.Valore]], e: date, con_utile: bool) -> dict[str, float] | None:
    """Le voci di Beneish dell'esercizio che finisce il giorno e (annue alla fine e, a una data entro 3 giorni); None se ne manca una."""
    annue = {}
    for nome, voce in (("vendite", "ricavi"), ("costo", "costo_del_venduto"), ("ammortamenti", "ammortamenti")):
        v = fs.annui(f.get(voce, [])).get(e)
        if v is None:
            return None
        annue[nome] = v.valore
    for nome, voce in (("crediti", "crediti"), ("attivo", "attivo_corrente"), ("immobilizzazioni", "immobilizzazioni"), ("beni", "beni"),
                       ("passivo", "passivo_corrente")):
        v = fs.a_data(f.get(voce, []), e)
        if v is None:
            return None
        annue[nome] = v.valore
    annue["spese"], annue["debito"] = spese_generali(f, e), debito_lungo(f, e)
    if annue["spese"] is None or annue["debito"] is None:
        return None
    if con_utile:
        flusso = fs.annui(f.get("flusso_operativo", [])).get(e)
        cont = fs.annui(f.get("utile_continuative", [])).get(e)
        if cont is None and fs.annui(f.get("utile_cessate", [])).get(e) is None:
            cont = fs.annui(f.get("utile_complessivo", [])).get(e)
        if flusso is None or cont is None:
            return None
        annue["flusso"], annue["continuative"] = flusso.valore, cont.valore
    return annue


def rapporti_di_beneish(t: Mapping[str, float], t1: Mapping[str, float]) -> dict[str, float] | None:
    """Gli otto rapporti dalle voci dell'esercizio t e di t − 1; None con una divisione per zero o un valore non finito."""
    try:
        with np.errstate(all="raise"):
            marg = lambda x: (x["vendite"] - x["costo"]) / x["vendite"]                       # noqa: E731
            aq = lambda x: 1 - (x["attivo"] + x["immobilizzazioni"]) / x["beni"]              # noqa: E731
            dep = lambda x: x["ammortamenti"] / (x["ammortamenti"] + x["immobilizzazioni"])  # noqa: E731
            lev = lambda x: (x["passivo"] + x["debito"]) / x["beni"]                           # noqa: E731
            r = {"DSRI": (t["crediti"] / t["vendite"]) / (t1["crediti"] / t1["vendite"]),
                 "GMI": marg(t1) / marg(t),
                 "AQI": aq(t) / aq(t1),
                 "SGI": t["vendite"] / t1["vendite"],
                 "DEPI": dep(t1) / dep(t),
                 "SGAI": (t["spese"] / t["vendite"]) / (t1["spese"] / t1["vendite"]),
                 "LVGI": lev(t) / lev(t1),
                 "TATA": (t["continuative"] - t["flusso"]) / t["beni"]}
    except (ZeroDivisionError, FloatingPointError):
        return None
    return r if all(math.isfinite(v) for v in r.values()) else None


def beneish_di(f: Mapping[str, list[fs.Valore]], giorno: date, mesi: int = 4) -> dict[str, float] | None:
    """Gli otto rapporti dell'esercizio più recente chiuso almeno `mesi` mesi prima del giorno (ricavi annui depositati prima); None se
    quell'esercizio finisce più di 495 giorni prima (`ETA_ESERCIZIO`: nessun ritorno a uno più vecchio)."""
    ric = fs.annui(v for v in f.get("ricavi", []) if v.deposito < giorno)
    fini = sorted(e for e in ric if aggiungi_mesi(e, mesi) <= giorno)
    if not fini or (giorno - fini[-1]).days > ETA_ESERCIZIO:
        return None
    e = fini[-1]
    prima = [x for x in ric if fs.ESERCIZIO[0] <= (e - x).days <= fs.ESERCIZIO[1]]
    if not prima:
        return None
    vis = {k: [v for v in x if v.deposito < giorno] for k, x in f.items()}
    t, t1 = voci_dell_esercizio(vis, e, True), voci_dell_esercizio(vis, max(prima), False)
    if t is None or t1 is None:
        return None
    return rapporti_di_beneish(t, t1)


def m_score(righe: Mapping[str, Mapping[str, float]]) -> dict[str, float]:
    """M = −4,84 + 0,920 DSRI + 0,528 GMI + 0,404 AQI + 0,892 SGI + 0,115 DEPI − 0,172 SGAI + 4,679 TATA − 0,327 LVGI, con ogni variabile
    tagliata all'1% e al 99% fra i titoli."""
    if not righe:
        return {}
    nomi = sorted(righe)
    chiavi = list(M_PESI)
    x = taglia(np.array([[righe[s][c] for c in chiavi] for s in nomi]))
    m = M_COSTANTE + x @ np.array([M_PESI[c] for c in chiavi])
    return {s: float(v) for s, v in zip(nomi, m)}


def manipolazione(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I150: il punteggio M di Beneish dell'esercizio chiuso almeno 4 mesi prima; senza le finanziarie (SIC 6000-6899)."""
    ciks, fatti = fatti_dei_titoli(vista, titoli)
    sic = settori_di(vista)
    righe = {}
    for s, k in ciks.items():
        c = sic.get(k)
        if c is None or 6000 <= c <= 6899:
            continue
        r = beneish_di(fatti.get(k, {}), giorno, int(p["mesi"]))
        if r is not None:
            righe[s] = r
    return m_score(righe)


# --- I80: il mese del dividendo con pochi titoli (forma C, N = il mese, verso +1) -----------------------------------------------------
def _dividendi(finta: bool, simboli: Iterable[str]) -> dict[str, Any]:
    """I dividendi in contanti dell'archivio delle azioni societarie di Alpaca (la data dello stacco nell'indice) e i simboli senza
    archivio; finti con `finta` (metà dei titoli, ogni trimestre; T005 con gli importi di prima del frazionamento)."""
    simboli = sorted(set(simboli) - {SPY})
    righe, senza = [], []
    if finta:
        for s in simboli:
            rng = np.random.default_rng(zlib.crc32(s.encode()) + 3)
            if s == "MANCA" or rng.random() < 0.4:
                continue
            mesi = (2, 5, 8, 11) if rng.random() < 0.5 else (3, 6, 9, 12)
            base = float(rng.uniform(0.2, 1.5))
            for a in range(2015, 2025):
                for m in mesi:
                    d = date(a, m, int(rng.integers(5, 25)))
                    righe.append((d, s, round(base * 1.03 ** (a - 2015) * (2.0 if s == "T005" and d < banco.FRAZIONA_FINTO else 1.0), 4)))
    else:
        from stock.dati import archivio
        from stock.dati.integrazioni import azioni_complete
        for s in simboli:
            az = archivio.carica(s, banco.TIPI["az"])
            if az is None:
                senza.append(s)
                continue
            az = azioni_complete(s, az)
            if az.empty:
                continue
            d = az[az["tipo"] == "dividendo"]
            righe += [(x, s, float(v)) for x, v in zip(d["data"], d["importo"]) if x <= banco.FINO and np.isfinite(v) and v > 0]
    div = pd.DataFrame(righe, columns=["data", "simbolo", "importo"]).drop_duplicates()
    return {"dividendi": div.sort_values(["data", "simbolo"], kind="stable").set_index("data"), "senza_azioni": tuple(senza)}


def carica_dividendi(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return _dividendi(finta, simboli)


def rendimento_atteso(vista: Vista, giorno: date, simboli: Iterable[str]) -> dict[str, float]:
    """Il dividendo atteso (la mediana degli importi staccati nei 12 mesi prima di D, alla base di D) / la chiusura non rettificata di D,
    per i simboli che hanno staccato un dividendo nel mese che viene, un anno prima."""
    a, m = mese_dopo(giorno)
    un_anno = aggiungi_mesi(giorno, -12)
    div = vista.extra("dividendi")
    voluti = set(simboli) - {SPY}
    per: dict[str, list[tuple[date, float]]] = {}
    for d, s, x in zip(div.index, div["simbolo"], div["importo"]):
        if s in voluti:
            per.setdefault(s, []).append((d, float(x)))
    out = {}
    for s, righe in per.items():
        if not any((d.year, d.month) == (a - 1, m) for d, _ in righe):
            continue
        fr = frazionamenti(vista, s)
        importi = [x / frazionamenti_fra(fr, d, giorno) for d, x in righe if un_anno < d <= giorno]
        c = chiusura_quotata(vista, s, giorno)
        if importi and c is not None:
            out[s] = float(np.median(importi)) / c
    return out


def mese_del_dividendo(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I80: a ogni fine mese i 40 membri con il rendimento atteso più alto fra chi ha staccato un dividendo nello stesso mese
    dell'anno prima; comprati all'apertura del primo giorno di borsa del mese che viene, coperti con lo SPY, chiusi all'apertura del primo
    giorno di borsa del mese dopo."""
    cal = vista.giorni
    pos = {d: i for i, d in enumerate(cal)}
    out = []
    for g in ultimi_dei_mesi(cal):
        if g < p["dal"] or g > p["al"] or pos[g] + 1 >= len(cal):
            continue
        v = vista.al(g)
        r = rendimento_atteso(v, g, v.membri(g))
        scelti = sorted(r, key=lambda s: (-r[s], s))[:int(p["quanti"])]
        a, m = mese_dopo(g)
        n = sum(1 for d in cal if (d.year, d.month) == (a, m))
        out += [Evento(s, g, None, n) for s in scelti]
    return out


# --- I143: la puntualità nei depositi (forma A, mese, verso −1) ------------------------------------------------------------------------
def _depositi_10q(finta: bool, ciks: Sequence[int]) -> pd.DataFrame:
    """I 10-Q di ogni azienda (forma esatta «10-Q») con la data di deposito e di fine periodo, il giorno dopo il deposito nell'indice."""
    righe = []
    if finta:
        for k in ciks:
            rng = np.random.default_rng(k + 4)
            for a in range(2015, 2025):
                for m in (3, 6, 9):
                    fine = date(a, m, calendar.monthrange(a, m)[1])
                    righe.append((k, fine + timedelta(days=int(rng.integers(20, 46))), fine))
    else:
        h = fs.contatto()
        for k in ciks:
            d = fs.depositi(fs.elenco(k, h, dal=date(2015, 1, 1)))
            d = d[d["forma"] == "10-Q"]
            righe += [(k, x, y) for x, y in zip(d["deposito"], d["fine_periodo"])]
    t = pd.DataFrame(righe, columns=["cik", "deposito", "fine_periodo"])
    t = t[[x <= banco.FINO for x in t["deposito"]]]
    return t.set_axis(pd.Index([x + timedelta(days=1) for x in t["deposito"]], dtype=object, name="pubblico")).sort_index(kind="stable")


def carica_depositi(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    if not finta:
        fs.contatto()
    codici = _codici(finta, simboli)
    return {"codici": codici, "depositi_10q": _depositi_10q(finta, _ciks(codici))}


def puntualita(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I143: i giorni fra la fine del trimestre e il deposito dell'ultimo 10-Q depositato prima di D e non più di 12 mesi prima."""
    ciks = cik_di(vista, [s for s in titoli if s != SPY])
    dep = vista.extra("depositi_10q")
    dal = giorno - timedelta(days=int(p["giorni"]))
    ultimo: dict[int, tuple[date, date | None]] = {}
    voluti = set(ciks.values())
    for k, d, f in zip(dep["cik"], dep["deposito"], dep["fine_periodo"]):
        k = int(k)
        if k in voluti and dal <= d < giorno and (k not in ultimo or d >= ultimo[k][0]):
            ultimo[k] = (d, f if isinstance(f, date) else None)
    out = {}
    for s, k in ciks.items():
        x = ultimo.get(k)
        if x is not None and x[1] is not None:
            out[s] = float((x[0] - x[1]).days)
    return out


# --- I153: il ritardo fra le aziende della stessa città (forma A, mese, verso +1) -----------------------------------------------------
def _aziende(finta: bool, ciks: Sequence[int]) -> pd.DataFrame:
    """L'area metropolitana (fra le 20 più popolose, o None) e il settore di French (da 1 a 12, o None) di ogni azienda; finti con `finta`
    (cinque città e i 12 settori)."""
    if finta:
        righe = [(k, (None, "A1", "A2", "A3", "A4", "A5")[k % 6], 1 + (k // 7) % 12) for k in ciks]
    else:
        from stock.dati import sedi
        h = fs.contatto()
        codici, contea, grandi, intervalli = sedi.tabelle()
        righe = []
        for k in ciks:
            j = fs.elenco(k, h)
            righe.append((k, sedi.area_di(fs.sede(j), codici, contea, grandi), sedi.settore_12(fs.settore(j), intervalli)))
    return pd.DataFrame(righe, columns=["cik", "area", "settore"], dtype=object)


def carica_sedi(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    if not finta:
        fs.contatto()
    codici = _codici(finta, simboli)
    return {"codici": codici, "aziende": _aziende(finta, _ciks(codici))}


def ritardo_della_citta(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I153: la media dei rendimenti del mese degli altri membri della stessa area metropolitana e di un altro settore (almeno 3)."""
    cal = vista.giorni
    i0 = bisect.bisect_left(cal, date(giorno.year, giorno.month, 1))
    if i0 == 0 or not cal or cal[-1] != giorno:
        return {}
    prima = cal[i0 - 1]
    ch = vista.chiusure
    az = vista.extra("aziende")
    dove = {int(k): (a, c) for k, a, c in zip(az["cik"], az["area"], az["settore"]) if a is not None and c is not None}
    ciks = cik_di(vista, [s for s in titoli if s != SPY])
    info, rend = {}, {}
    for s, k in ciks.items():
        if k not in dove:
            continue
        info[s] = dove[k]
        if s in ch.columns:
            a, b = ch.at[prima, s], ch.at[giorno, s]
            if np.isfinite(a) and np.isfinite(b) and a > 0 and b > 0:
                rend[s] = float(b / a - 1)
    out = {}
    for s, (area, settore) in info.items():
        colleghi = [rend[j] for j, (a2, c2) in info.items() if j != s and a2 == area and c2 != settore and j in rend]
        if len(colleghi) >= p["colleghi"]:
            out[s] = float(np.mean(colleghi))
    return out


# --- I148: il prezzo nominale (forma A, mese, verso +1) --------------------------------------------------------------------------------
def variabili_per_azione(vista: Vista, s: str, f: Mapping[str, list[fs.Valore]], anno: int, giorno: date,
                         div: Mapping[str, list[tuple[date, float]]], senza: set[str]) -> tuple[float, ...] | None:
    """(prezzo, BPS, EPS, APS, DPS) dell'esercizio chiuso nell'anno `anno`, con i soli valori depositati prima del giorno; None se manca
    una voce, se BPS non è positivo, se il prezzo è fuori da 1-1.000 dollari o se l'esercizio comincia prima dell'archivio dei dividendi
    (`DIVIDENDI_DAL`, il 1° novembre 2015: il DPS perderebbe gli stacchi dei primi mesi)."""
    if s in senza:
        return None
    vis = {k: [v for v in x if v.deposito < giorno] for k, x in f.items()}
    ric = [v for e, v in fs.annui(vis.get("ricavi", [])).items() if e.year == anno]
    if not ric:
        return None
    r = max(ric, key=lambda v: v.fine)
    e = r.fine
    if r.inizio is None or r.inizio < DIVIDENDI_DAL:
        return None
    costo = fs.annui(vis.get("costo_del_venduto", [])).get(e)
    spese = spese_generali(vis, e)
    patr, beni, az = (fs.a_data(vis.get(x, []), e) for x in ("patrimonio", "beni", "azioni_fine"))
    if costo is None or spese is None or patr is None or beni is None or az is None:
        return None
    fr = frazionamenti(vista, s)
    n = az.valore / frazionamenti_fra(fr, e, az.deposito)
    giorni = vista.giorni
    k = bisect.bisect_right(giorni, e) - 1
    if k < 0 or n <= 0:
        return None
    prezzo = chiusura_quotata(vista.al(giorni[k]), s, giorni[k])
    if prezzo is None or not 1.0 <= prezzo <= 1000.0:
        return None
    dps = sum(x / frazionamenti_fra(fr, d, e) for d, x in div.get(s, []) if r.inizio <= d <= e)
    bps = patr.valore / n
    if bps <= 0:
        return None
    return prezzo, bps, (r.valore - costo.valore - spese) / n, beni.valore / n, dps


def regressione_di_giugno(vista: Vista, giugno: date) -> dict[str, float]:
    """Price* = log del prezzo stimato dalla regressione (con la costante) del prezzo su BPS, EPS, APS e DPS fra i membri di fine giugno
    con l'esercizio chiuso nell'anno prima, con i soli dati noti quel giorno; le variabili tagliate all'1% e al 99%."""
    membri = [s for s in vista.membri(giugno) if s != SPY]
    ciks, fatti = fatti_dei_titoli(vista, membri)
    dv = vista.extra("dividendi")
    div: dict[str, list[tuple[date, float]]] = {}
    for d, s, x in zip(dv.index, dv["simbolo"], dv["importo"]):
        div.setdefault(s, []).append((d, float(x)))
    senza = set(vista.extra("senza_azioni"))
    righe = {}
    for s, k in ciks.items():
        x = variabili_per_azione(vista, s, fatti.get(k, {}), giugno.year - 1, giugno, div, senza)
        if x is not None and all(math.isfinite(v) for v in x):
            righe[s] = x
    if len(righe) < 6:
        return {}
    nomi = sorted(righe)
    a = np.array([righe[s] for s in nomi])
    y, x = a[:, 0], taglia(a[:, 1:])
    xx = np.column_stack([np.ones(len(nomi)), x])
    beta = np.linalg.lstsq(xx, y, rcond=None)[0]
    stima = xx @ beta
    return {s: float(math.log(v)) for s, v in zip(nomi, stima) if v > 0}


def prezzo_nominale(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I148: il Price* della regressione dell'ultimo fine giugno non dopo D."""
    if giorno < p["dal"]:
        return {}
    anno = giorno.year if giorno.month >= 6 else giorno.year - 1
    giugni = [d for d in vista.giorni if (d.year, d.month) == (anno, 6)]
    if not giugni or giugni[-1] > giorno or giugni[-1] < p["dal"]:
        return {}
    stimati = regressione_di_giugno(vista.al(giugni[-1]), giugni[-1])
    voluti = set(titoli)
    return {s: v for s, v in stimati.items() if s in voluti}


def carica_prezzo_nominale(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return {**carica_fatti(("ricavi", "costo_del_venduto", "spese_generali", "spese_amministrative", "spese_di_vendita", "patrimonio", "beni",
                            "azioni_fine"))(finta, simboli),
            **_dividendi(finta, simboli)}


def carica_utili(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return {**carica_fatti(("utile_per_azione_diluito",))(finta, simboli), **carica_comunicati(finta, simboli),
            **_frazionamenti_yahoo(finta, simboli)}


def carica_tre_parti_e_comunicati(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return {**carica_tre_parti(finta, simboli), **carica_comunicati(finta, simboli)}


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


VOCI_I140 = ("attivo_corrente", "passivo_corrente", "cassa_e_breve", "cassa", "investimenti_a_breve", "debito_a_breve", "prestiti_a_breve",
             "carta_commerciale", "debito_lungo_corrente", "tasse_da_pagare", "beni")
VOCI_I150 = ("ricavi", "costo_del_venduto", "spese_generali", "spese_amministrative", "spese_di_vendita", "ammortamenti", "crediti",
             "attivo_corrente", "immobilizzazioni", "beni", "passivo_corrente", "debito_lungo", "debito_lungo_totale", "debito_lungo_corrente",
             "flusso_operativo", "utile_continuative", "utile_cessate", "utile_complessivo")
CALENDARIO = "calendario dell'azienda"
CONTI = "conti delle aziende"

registra("I117", "A", stagionalita_utili, {"verso": 1, "passo": "mese", "dal": date(2016, 12, 1), "famiglia": CALENDARIO,
                                           "scheda": _scheda("I117")}, carica=carica_utili)
registra("I125", "A", stagionalita_vendite, {"verso": -1, "passo": "mese", "famiglia": CALENDARIO, "scheda": _scheda("I125")},
         carica=carica_fatti(("ricavi",), con_settori=True))
registra("I124", "A", redditivita_mensile, {"verso": 1, "passo": "mese", "famiglia": CONTI, "scheda": _scheda("I124")},
         carica=carica_redditivita)
registra("I66", "A", tre_parti, {"verso": 1, "passo": "mese", "dal": date(2017, 1, 1), "famiglia": CONTI, "scheda": _scheda("I66")},
         carica=carica_tre_parti)
registra("I129", "A", volatilita_dei_conti, {"verso": -1, "passo": "mese", "finestra_giorni": 1415, "minimo": 8, "famiglia": CONTI,
                                             "scheda": _scheda("I129")}, carica=carica_fatti(("utile_netto", "beni")))
registra("I140", "A", tempi_degli_incassi, {"verso": 1, "passo": "mese", "mesi": 6, "famiglia": CONTI, "scheda": _scheda("I140")},
         carica=carica_fatti(VOCI_I140, con_settori=True))
registra("I150", "A", manipolazione, {"verso": -1, "passo": "mese", "mesi": 4, "famiglia": CONTI, "scheda": _scheda("I150")},
         carica=carica_fatti(VOCI_I150, con_settori=True))
registra("I121", "C", anomalie_nei_comunicati, {"verso": 1, "giorni": 3, "universo": "sp500", "anticipo": 364, "soglia": 2,
                                                "dal": date(2017, 2, 1), "net_dal": date(2017, 1, 1), "famiglia": "comunicato",
                                                "scheda": _scheda("I121")}, carica=carica_tre_parti_e_comunicati)
registra("I13", "A", deriva_dopo_i_comunicati, {"verso": 1, "passo": "mese", "giorni": 92, "famiglia": "comunicato",
                                                "scheda": _scheda("I13")}, carica=carica_comunicati)
registra("I80", "C", mese_del_dividendo, {"verso": 1, "giorni": 21, "universo": "sp500", "quanti": 40, "dal": date(2016, 12, 1),
                                          "al": date(2024, 11, 30), "famiglia": "dividendi", "scheda": _scheda("I80")},
         carica=carica_dividendi)
registra("I143", "A", puntualita, {"verso": -1, "passo": "mese", "giorni": 365, "famiglia": "comunicato", "scheda": _scheda("I143")},
         carica=carica_depositi)
registra("I153", "A", ritardo_della_citta, {"verso": 1, "passo": "mese", "colleghi": 3, "famiglia": "notizie", "scheda": _scheda("I153")},
         carica=carica_sedi)
registra("I148", "A", prezzo_nominale, {"verso": 1, "passo": "mese", "dal": date(2017, 6, 1), "famiglia": "il prezzo nominale (nuova)",
                                        "scheda": _scheda("I148")}, carica=carica_prezzo_nominale)
