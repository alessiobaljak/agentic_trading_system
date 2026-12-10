"""Prova 73 — i perdenti dell'anno venduti allo scoperto nei giorni prima della fine del mese, contro lo SPY (idea I116; Nathan,
Suominen e Tasa, «The Intramonth Momentum Cycle», 2026; Etula, Rinne, Suominen e Vaittinen, 2020).

    python -m stock.prove.p073            # chiavi di Alpaca e DTB3 di FRED: gira su GitHub (azioni-ricerca, prova=p073)
    python -m stock.prove.p073 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)

Regole: `P073_perdenti_a_fine_mese.md` (scritte e committate prima del calcolo). Ogni mese, all'asta di chiusura di τ−10 (τ l'ultimo
giorno di borsa del mese), venduti allo scoperto per il 95% del conto i titoli dell'S&P 500 con il momento 12-2 più basso (il 10%), a
pesi per capitalizzazione, e comprato lo SPY per il 95%; tutto chiuso all'asta di chiusura di τ−4. La forma è quella della prova 70
(`p070.py`: il simulatore, i costi con il prestito, le tre varianti di costo, i titoli che spariscono chiusi dopo 5 giorni senza barra,
la chiusura del 31 dicembre, i contanti al tasso, l'esame oltre i contanti con le funzioni delle prove 59-70); le azioni in circolazione
della SEC sono quelle della prova 39 (`dati/P039_azioni.csv.gz`, `dati/P039_codici.csv.gz`); la composizione dell'indice
`dati/P028_membri.csv.gz`; il momento si calcola per azienda (i cambi di simbolo, `storie_per_azienda`; precisazioni dell'8
dicembre). **Il periodo chiuso resta chiuso**: tutto quello che viene dal 1° gennaio 2025 in poi si toglie appena letto
e si controlla. Nel repository vanno solo i risultati e le serie dei rendimenti, mai un prezzo. Nel conto: 2 prove (la strategia e la
miscela).
"""
from __future__ import annotations

import bisect
import math
import sys
from collections import Counter
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from itertools import pairwise

import numpy as np
import pandas as pd

from stock.dati import alpaca, archivio, controlli
from stock.dati.azioni_circolazione import codice_al
from stock.dati.integrazioni import azioni_complete, valuta_scissioni
from stock.prove import p003
from stock.prove.p001 import CAPITALE, QUI, carica_serie, salva_serie
from stock.prove.p003 import prepara_titolo, rendimenti, scarti_misurati
from stock.prove.p011 import costi_per
from stock.prove.p027 import scarica
from stock.prove.p028 import decisioni as fine_mese
from stock.prove.p030 import membri_al
from stock.prove.p031 import LEVA_PER_IL_CAMBIO, LIQUIDA_DOPO, PRESTITO
from stock.prove.p032 import t_di
from stock.prove.p035 import dd, sr, tot
from stock.prove.p039 import carica_dati as azioni_sec
from stock.prove.p054 import dtb3
from stock.prove.p058 import con_i_contanti
from stock.prove.p059 import esito, per_anno
from stock.prove.p060 import tabella
from stock.prove.p070 import (
    chiudi_alla_fine,
    con_la_fine,
    esami,
    nome_sic,
    senza_il_periodo_chiuso,
    settori_veri,
)
from stock.prove.riesame_contanti import con_la_cassa, oltre_i_contanti
from stock.simulatore import confronti
from stock.simulatore.costi import Costi
from stock.simulatore.motore import Ordine
from stock.simulatore.portafoglio import simula_conto
from stock.universo import costruisci

FINO = date(2024, 12, 31)                # l'ultimo giorno che si usa: dal 1° gennaio 2025 è il periodo chiuso
CHIUSO_DAL = date(2025, 1, 1)
CONTO_DAL = date(2016, 1, 1)             # il conto parte alla chiusura del 31 dicembre 2015: la serie dal primo giorno di borsa del 2016
PRIMO_MESE, ULTIMO_MESE = (2016, 1), (2024, 12)
PRIMA_FINESTRA = (2017, 2)               # la prima finestra con le posizioni (precisazioni dell'8 dicembre): i mesi prima in contanti
CALENDARIO_DAL = date(2015, 11, 2)       # il calendario di Alpaca si chiede da qui (come la prova 70), per il confronto con lo SPY
BUCO_MOMENTO = timedelta(days=7)         # un buco più lungo fra due barre da m−13 a m−2: il titolo resta «senza il momento»
ETA_MASSIMA = timedelta(days=400)        # la data di riferimento delle azioni della SEC al massimo 400 giorni prima di τ−11
AZIONI_MINIME, CAPITALIZZAZIONE_MINIMA = 1e6, 1e8   # sotto: «senza il numero di azioni»
# I cambi di simbolo che il file della composizione mostra (il simbolo vecchio esce e il nuovo entra nello stesso mese, o il nuovo entra
# al posto di un simbolo passato ad altri) e che `universo/cambi_di_nome.csv` non ha: la stessa azienda con un simbolo nuovo. Il giorno è
# il primo del mese del cambio; il giorno vero lo trova la regola della giunta (`storie_per_azienda`).
CAMBI_IN_PIU = (
    ("PX", "LIN", date(2018, 10, 1)), ("HCP", "PEAK", date(2019, 11, 1)), ("SYMC", "NLOK", date(2019, 11, 1)),
    ("BBT", "TFC", date(2019, 12, 1)), ("CBS", "VIAC", date(2019, 12, 1)), ("IR", "TT", date(2020, 3, 1)),
    ("ARNC", "HWM", date(2020, 4, 1)), ("MYL", "VTRS", date(2020, 11, 1)), ("LB", "BBWI", date(2021, 8, 1)),
    ("COG", "CTRA", date(2021, 10, 1)), ("VIAC", "PARA", date(2022, 2, 1)), ("DISCA", "WBD", date(2022, 4, 1)),
    ("FISV", "FI", date(2023, 6, 1)), ("CDAY", "DAY", date(2024, 2, 1)),
)
# I simboli dell'indice passati a un'altra azienda (il giorno: il primo della società nuova). Una finestra con la fine del mese m−13
# prima di quel giorno e τ−4 da quel giorno in poi mescolerebbe due aziende: il titolo resta «senza il momento» (cambio di simbolo).
TAGLI = {
    "UA": date(2016, 4, 8),              # Under Armour: le azioni A fino al 7 aprile 2016, poi le azioni C
    "JCI": date(2016, 9, 6),             # Johnson Controls Inc. fino alla fusione con Tyco, poi Johnson Controls International (ex Tyco)
    "FOXA": date(2019, 3, 20), "FOX": date(2019, 3, 20),     # 21st Century Fox (comprata da Disney), poi Fox Corporation
    "DOW": date(2019, 4, 1),             # Dow Chemical fino all'agosto 2017, poi Dow Inc. (dal 2019)
    "IR": date(2020, 3, 2),              # Ingersoll-Rand plc (diventata Trane, TT), poi Ingersoll Rand Inc. (ex Gardner Denver)
    "ARNC": date(2020, 4, 1),            # Arconic Inc. (diventata Howmet, HWM), poi la nuova Arconic Corp.
    # due simboli vecchi dei cambi «all'indietro» (INDIETRO), letti al posto di quelli della composizione prima del cambio: dopo, il
    # simbolo passa a un'altra azienda (secondo controllo dell'8 dicembre; una finestra a cavallo del cambio non mescola due aziende)
    "AA": date(2016, 11, 1),             # Alcoa Inc. (diventata Arconic, ARNC), poi la nuova Alcoa Corp.
    "DLPH": date(2017, 12, 5),           # Delphi Automotive (diventata Aptiv, APTV), poi Delphi Technologies
}
# I cambi «all'indietro» della composizione (secondo controllo dell'8 dicembre): il file della composizione scrive l'azienda con il
# simbolo di oggi anche negli anni prima del cambio, e con i prezzi «di allora» quel simbolo non ha barre prima. Il giorno è il primo di
# borsa con il simbolo nuovo (fatti pubblici: comunicati delle società, avvisi delle borse); la regola della giunta trova quello vero
# nelle barre. Nelle finestre con τ−11 prima della prima barra del nuovo il simbolo della composizione si legge con il vecchio
# (`simbolo_letto`); dopo, il momento usa la storia dell'azienda come per gli altri cambi.
INDIETRO = (
    ("MHFI", "SPGI", date(2016, 4, 28)),     # McGraw Hill Financial → S&P Global
    ("UA", "UAA", date(2016, 4, 8)),         # Under Armour, azioni A (il simbolo UA passa alle azioni C: TAGLI)
    ("AA", "ARNC", date(2016, 11, 1)),       # Alcoa Inc. → Arconic (AA passa alla nuova Alcoa Corp.: TAGLI)
    ("YHOO", "AABA", date(2017, 6, 19)),     # Yahoo → Altaba
    ("BHI", "BHGE", date(2017, 7, 5)),       # Baker Hughes → Baker Hughes, a GE company (17,50 dollari per azione quel giorno)
    ("TSO", "ANDV", date(2017, 8, 1)),       # Tesoro → Andeavor
    ("COH", "TPR", date(2017, 10, 31)),      # Coach → Tapestry
    ("Q", "IQV", date(2017, 11, 15)),        # Quintiles IMS → IQVIA (il nome dal 6 novembre, il simbolo dal 15)
    ("DLPH", "APTV", date(2017, 12, 5)),     # Delphi Automotive → Aptiv (DLPH passa a Delphi Technologies: TAGLI)
    ("PCLN", "BKNG", date(2018, 2, 27)),     # Priceline → Booking Holdings
    ("HCN", "WELL", date(2018, 2, 28)),      # Welltower (il simbolo HCN veniva da Health Care REIT)
    ("CBG", "CBRE", date(2018, 3, 20)),      # CBRE Group
    ("LUK", "JEF", date(2018, 5, 24)),       # Leucadia → Jefferies Financial Group
    ("WYN", "WYND", date(2018, 6, 1)),       # Wyndham Worldwide → Wyndham Destinations (dopo la scissione di Wyndham Hotels)
    ("DPS", "KDP", date(2018, 7, 10)),       # Dr Pepper Snapple → Keurig Dr Pepper (103,75 dollari per azione quel giorno)
    ("KORS", "CPRI", date(2019, 1, 2)),      # Michael Kors → Capri Holdings
)
# Il guadagno del giorno del cambio (da L a J) che si scosta da quello dello SPY negli stessi giorni di più di questo, in valore assoluto:
# la storia comincia in J, come senza il vecchio (uno stacco che Alpaca non ha farebbe un crollo finto; secondo controllo dell'8 dicembre)
SCARTO_GIUNTA = 0.15
ENTRATA, USCITA = 10, 4                  # all'asta di chiusura di τ−10 si entra, a quella di τ−4 si esce
SEGNALE = ENTRATA + 1                    # τ−11: la chiusura che serve al momento e alla capitalizzazione, il deposito entro quel giorno
GIORNI_B = (4, 8)                        # la condizione 6: dalla chiusura del 4° giorno di borsa del mese a quella dell'8°
DECIMO, MINIMO = 10, 300                 # il 10% (n/10 per difetto); con meno di 300 titoli con il momento, quel mese fuori
CHIUSURE_MINIME = 200                    # almeno 200 chiusure fra le due chiusure del momento
QUOTA = 0.95                             # venduti i perdenti per il 95% del conto, comprato lo SPY per il 95%
QUOTA_INTERA = 0.475                     # da leggere: la forma intera dello studio, 47,5% per lato
SOGLIA_SENZA_AZIONI = 0.20               # oltre il 20% dei perdenti senza il numero di azioni: il mese si fa lo stesso, e si scrive
BUCO_MASSIMO = timedelta(days=5)         # un buco più lungo nei giorni dello SPY sposterebbe τ−k: il programma si ferma
INIZIO_ENTRO = date(2015, 12, 31)        # i giorni dello SPY devono avere la chiusura del 31 dicembre 2015 (il conto e lo SPY dell'esame)
SPY = "SPY"
ANNI_A_PARTE = (2020, 2022)
PB = 1e4                                 # da proporzione a punti base
TIPI = {"raw": "1Day_allora", "az": "azioni_allora", "asof": "-"}
ESITO_SCARTI = QUI.parent / "dati" / "ESITO_CONTROLLI_UNIVERSO.md"
ESITO_SCARTI_ALTRI = QUI.parent / "dati" / "ESITO_CONTROLLI.md"     # lo SPY (e QQQ, BRK.B): valgono dove la prima tabella non li ha
RISULTATI = QUI / "P073_risultati.md"
NOME, NOME_MISCELA = "P073_perdenti_fine_mese", "P073_miscela"
VARIANTI = (("costi", lambda x: x), ("costi doppi", lambda x: x.raddoppiati()), ("senza costi", lambda x: Costi()))
FUORI_TITOLI = ("senza prezzi", "senza la chiusura di τ−11", "senza il momento")
MOMENTO_CAMBIO, MOMENTO_BUCO = "senza il momento per cambio di simbolo", "senza il momento per un buco"
PRIMA, SENZA_COMPOSIZIONE, CORTO, POCHI, NESSUNO = FUORI_MESI = (
    "prima della prima finestra (febbraio 2017)", "senza la composizione", "τ−11 fuori dal mese",
    f"meno di {MINIMO} titoli con il momento", "nessun perdente con il numero di azioni")
MOTIVI_AZIONI = ("nessuna dichiarazione", "dichiarazione di più di 400 giorni", "sotto il minimo", "senza la chiusura")
AMBIGUITA = [
    ("* **I titoli e i giorni**: la composizione dell'S&P 500 è quella di `dati/P028_membri.csv.gz` (fja05680/sp500, cambi di simbolo, "
     "come le prove 31 e 70), che ha solo la fine di ogni mese: **la composizione di τ−10 è quella dell'ultimo fine mese uguale o prima "
     "di τ−10** (`p030.membri_al`, come le prove 30 e 58), cioè la fine del mese prima (i mesi prima di febbraio 2017 restano "
     "comunque in contanti). I prezzi al giorno sono quelli di Alpaca con il simbolo di allora (come le prove 31 e 70); lo SPY è "
     "quello di Alpaca scaricato come i titoli (dal novembre 2015, se Alpaca ha quei giorni), che fa anche il calendario: **i giorni di "
     "borsa sono quelli con la chiusura dello SPY** fino al 31 "
     "dicembre 2024. **I giorni dello SPY si confrontano con il calendario di Alpaca** (`alpaca.calendario` dal 2 novembre 2015 al 31 "
     "dicembre 2024, come la prova 70; precisazioni dell'8 dicembre): dal primo giorno dello SPY devono essere gli stessi, uno a uno, "
     "e se differiscono anche di un giorno il programma si ferma (τ−k si sposterebbe senza dirlo). Si ferma anche con un buco di più "
     "di 5 giorni di calendario fra due giorni dello SPY, o con uno SPY che non ha la chiusura del 31 dicembre 2015 (il conto parte da "
     "lì e lo SPY dell'esame ne ha bisogno) o non finisce il 31 dicembre 2024. Le barre di un titolo in un giorno "
     "senza la chiusura dello SPY (un errore dei dati) si tolgono e si contano. **Il periodo chiuso**: barre, "
     "chiusure rettificate, giorni (anche quelli del calendario di Alpaca), composizione, DTB3 della prova, SPY e stacchi con la data "
     "dal 1° gennaio 2025 in poi si tolgono appena letti, e un controllo ferma la prova se ne resta uno."),
    ("* **τ e τ−k**: τ è l'ultimo giorno del mese nel calendario dello SPY, τ−k il k-esimo giorno del calendario prima di τ. Un mese in "
     "cui τ−11 non cade nel mese stesso resta fuori (non succede con mesi di almeno 19 giorni di borsa). Il 4° e l'8° giorno di borsa del "
     "mese sono il 4° e l'8° giorno del mese nel calendario dello SPY."),
    ("* **Il momento 12-2**: la chiusura rettificata (dividendi, frazionamenti e scissioni, `p003.prepara_titolo`, come le prove 13 e "
     "70) dell'ultimo giorno di borsa del mese m−2 divisa per quella dell'ultimo giorno di borsa del mese m−13, meno 1. Il titolo deve "
     "avere la barra **proprio in quei due giorni** e nel giorno τ−11; «almeno 200 chiusure fra le due» si conta **escludendo i due "
     "giorni** (la lettura più stretta). **Un buco di più di 7 giorni di calendario fra due barre consecutive, dall'ultimo giorno di "
     "m−13 all'ultimo di m−2, lascia il titolo «senza il momento»** (precisazioni dell'8 dicembre; nessun controllo sui salti di "
     "prezzo). **La prima finestra con le posizioni è febbraio 2017, fissata nel programma** (`PRIMA_FINESTRA`, precisazioni dell'8 "
     "dicembre): i mesi da gennaio 2016 a gennaio 2017 restano in contanti anche se i prezzi di Alpaca cominciano a novembre 2015 (così "
     "l'universo non lo decide l'archivio); le finestre con le posizioni sono al massimo 95. **La serie del conto comincia comunque dal "
     "primo giorno di borsa del 2016** (il conto parte alla chiusura del 31 dicembre 2015, come scritto: la lettura più severa, perché "
     "i mesi in contanti non guadagnano oltre i contanti), non dal primo ordine come nella prova 70; il primo giorno della serie non "
     "ha una chiusura prima nella serie, quindi né interessi né contanti da togliere: il suo guadagno oltre i contanti è zero."),
    ("* **Il momento per azienda, non per simbolo** (precisazioni dell'8 dicembre). Con i prezzi «di allora» un simbolo nuovo comincia "
     "il giorno del cambio. Per ogni cambio di `universo/cambi_di_nome.csv` e per quelli che il file della composizione mostra e il file "
     "non ha (`CAMBI_IN_PIU`: PX→LIN, HCP→PEAK, SYMC→NLOK, BBT→TFC, CBS→VIAC, IR→TT, ARNC→HWM, MYL→VTRS, LB→BBWI, COG→CTRA, "
     "VIAC→PARA, DISCA→WBD, FISV→FI, CDAY→DAY) la storia dell'azienda è: le chiusure rettificate «di allora» del simbolo vecchio fino "
     "alla sua ultima barra prima del cambio, poi quelle del nuovo. **La giunta**: J0 è la prima barra del nuovo dal giorno del file in "
     "poi; L l'ultima barra del vecchio prima di J0; J la prima barra del nuovo dopo L (così un giorno del file in anticipo o in ritardo "
     "non lascia buchi, e le barre del simbolo nuovo prima del cambio, di un'altra azienda come DOC fino al 1° marzo 2024, non entrano). "
     "Il guadagno da L a J è la chiusura non rettificata del nuovo in J per il suo frazionamento di quel giorno, divisa per la chiusura "
     "non rettificata del vecchio in L meno i dividendi del giorno (le scissioni valutate come dividendi, come `prepara_titolo`); gli "
     "stacchi si prendono dalle barre del nuovo in J e, per il tipo che lì manca, da quelli del vecchio con la data dopo L e fino a J "
     "(Alpaca può scriverli sotto il simbolo vecchio). La parte vecchia si riporta alla scala della nuova con quel guadagno. **La regola "
     "del 15%** (secondo controllo dell'8 dicembre): se il guadagno da L a J si scosta da quello dello SPY rettificato da L a J di più "
     "del 15% in valore assoluto (|guadagno − SPY| > 0,15), la storia comincia in J, come senza il vecchio: uno stacco di quel giorno che "
     "Alpaca non ha (una scissione, i contanti di una fusione) farebbe un crollo finto che per un anno spingerebbe l'azienda fra i "
     "perdenti; il caso si conta e si elenca nei risultati. La storia "
     "dell'azienda vale per il momento (e per la chiusura di τ−11 che gli serve) nelle finestre con τ−11 da J in poi; prima, e per tutto "
     "il resto (la chiusura di τ−11 per entrare, la capitalizzazione, gli ordini, la condizione 6), il simbolo con le sue barre. Senza "
     "la chiusura del vecchio in L la storia comincia in J e si conta. Un simbolo vecchio che è ancora nella composizione dopo l'ultima "
     "sua barra resta «senza la chiusura di τ−11», come prima. **I cambi «all'indietro» della composizione** (`INDIETRO`, secondo "
     "controllo dell'8 dicembre): il file della composizione scrive alcune aziende con il simbolo di oggi anche negli anni prima del "
     "cambio (MHFI→SPGI, UA→UAA, AA→ARNC, YHOO→AABA, BHI→BHGE, TSO→ANDV, COH→TPR, Q→IQV, DLPH→APTV, PCLN→BKNG, HCN→WELL, CBG→CBRE, "
     "LUK→JEF, WYN→WYND, DPS→KDP, KORS→CPRI, con il primo giorno di borsa del simbolo nuovo dai fatti pubblici). Sono cambi come gli "
     "altri (la giunta, la regola del 15%, la storia dopo il cambio); in più, **nelle finestre con τ−11 prima di J** (la prima barra del "
     "nuovo; senza la giunta, il giorno scritto: a τ−11 si sa già se il nuovo ha cominciato) **il simbolo della composizione si legge con "
     "quello vecchio per tutto**: barre, chiusura di τ−11, momento, numero di azioni, ordini, condizione 6 e settore. I simboli vecchi si "
     "chiedono ai prezzi anche se la composizione non li scrive mai. Il codice SEC è quello del simbolo (entro 365 giorni) e, se manca "
     "(i simboli vecchi non sono nei codici della prova 39), quello del primo deposito del simbolo nuovo fino al 31 dicembre 2024, che è "
     "la stessa azienda; lo stesso per il simbolo nuovo nei giorni fra il cambio e il suo primo deposito. Un'azienda scritta due volte "
     "nello stesso mese (KORS e CPRI nel 2016-2018) conta una volta. Il settore che manca a uno dei due simboli si prende dall'altro. "
     "BHI ha un codice SEC diverso da BHGE (che ha le dichiarazioni solo dal 2023): prima del cambio resta «senza il numero di azioni», "
     "come BHGE dopo, e si conta. Una posizione nel simbolo vecchio quando il cambio cade fra τ−11 e τ−4 si chiude con la regola dei 5 "
     "giorni senza barre, come per gli altri cambi. **I simboli passati a un'altra azienda** senza buco nelle barre "
     "(`TAGLI`: UA nell'aprile 2016, JCI nel settembre 2016, FOXA e FOX nel marzo 2019, DOW nel 2019, IR nel marzo 2020, ARNC "
     "nell'aprile 2020; e i simboli vecchi AA nel novembre 2016 e DLPH nel dicembre 2017): una finestra con la fine di m−13 prima del "
     "giorno del cambio e τ−4 da quel giorno in poi lascia il titolo «senza "
     "il momento», finché non ha 12 mesi di storia sua; con un buco basta la regola dei 7 giorni. Solo per FOXA e FOX nella finestra di "
     "marzo 2019 il cambio cade fra τ−11 e τ−4: togliere il titolo da quel mese usa un giorno che a τ−11 non era passato (l'operazione "
     "era annunciata); si accetta, perché se no il conto terrebbe una posizione che a metà finestra cambia azienda. **Nei risultati** i "
     "«senza il momento» "
     "per cambio di simbolo e per un buco, ogni giunta con il suo guadagno del giorno del cambio e quello dello SPY, le giunte scartate "
     "dalla regola del 15%, i titoli-mese letti con il simbolo vecchio coppia per coppia, e, simbolo per simbolo con i mesi, i membri "
     "senza la barra di τ−11 che hanno barre più avanti («simbolo di oggi nella composizione»)."),
    ("* **I perdenti**: fra i membri di τ−10 con il momento, n = il loro numero diviso 10 per difetto; i perdenti sono gli n con il "
     "momento più basso, a pari valore in ordine alfabetico. Con meno di 300 titoli con il momento il mese resta in contanti. Un perdente "
     "senza il numero di azioni resta fuori e **non viene sostituito** (il 10% si sceglie prima); se in un mese nessun perdente ha il "
     "numero di azioni, il mese resta in contanti (niente SPY da solo)."),
    ("* **Le azioni in circolazione**: il codice SEC del simbolo è quello dell'ultimo modulo dei dirigenti depositato prima di τ−11, "
     "entro 365 giorni (`azioni_circolazione.codice_al`, come la prova 39); fra le dichiarazioni di quel codice si prende quella con la "
     "**data di deposito uguale o prima di τ−11** («entro τ−11»: un deposito della SEC con la data di τ−11 è pubblico prima dell'asta di "
     "chiusura di τ−10) e con il numero sopra zero; se più d'una, quella depositata per ultima e, a pari giorno, con la data di "
     "riferimento più recente. Il numero si moltiplica per i frazionamenti del titolo (le azioni societarie di Alpaca, come la prova 39) "
     "con lo stacco **dopo la data di riferimento e fino a τ−11 compreso**. **La dichiarazione scelta deve avere la data di riferimento "
     "al massimo 400 giorni prima di τ−11** (precisazioni dell'8 dicembre): una più vecchia lascia il titolo «senza il numero di azioni» "
     "(si conta), e con lei i frazionamenti fra la data di riferimento e l'inizio delle barre, che le barre non vedono. **Un numero "
     "sotto 1 milione di azioni, o una capitalizzazione (il numero per la chiusura non rettificata di τ−11) sotto 100 milioni di "
     "dollari, conta come «senza il numero di azioni»** (per un membro dell'S&P 500 non è plausibile). I «senza il numero di azioni» si "
     "contano per motivo."),
    ("* **La capitalizzazione** è il numero di azioni per la chiusura **non rettificata** di τ−11. Il numero della SEC "
     "(`dei:EntityCommonStockSharesOutstanding`) è quello che l'azienda scrive in copertina: per un'azienda con più classi può essere la "
     "somma o il numero di una classe sola, e nei dati della prova 39 spesso manca del tutto (GOOGL, UA, NWS, META) o è quello vecchio di "
     "una classe (revisione separata dell'8 dicembre). La regola resta: **un'azienda con più simboli fra i membri di τ−10** (lo stesso "
     "codice SEC, per esempio GOOG e GOOGL, UA e UAA, DISCA e DISCK) pesa una volta sola, perché la capitalizzazione di ogni simbolo si "
     "divide per il numero dei simboli dell'azienda fra i membri; così il peso di un'azienda con più classi può essere sbagliato (più "
     "basso se il numero è di una classe sola): si accetta e si dice. I pesi sono le capitalizzazioni divise per la loro somma."),
    ("* **L'esecuzione all'asta di chiusura**: il simulatore delle prove 31-70 (`simula_conto`) esegue gli ordini a mercato "
     "all'apertura della barra dopo la decisione; qui gli si danno barre con apertura, massimo e minimo uguali alla chiusura, così "
     "l'ordine deciso dopo la chiusura di τ−11 si esegue **alla chiusura di τ−10**, pagando metà scarto e slittamento come un ordine a "
     "mercato (come scritto). Le quantità si calcolano con il valore del conto a τ−10 (contanti più le posizioni ancora aperte alle "
     "chiusure di τ−10) e con le chiusure di τ−10 (solo la misura degli ordini, come la prova 66), in azioni intere troncate verso lo "
     "zero; un frazionamento con lo stacco proprio a τ−10 si tiene in conto (le quantità sono in azioni di prima, il simulatore le "
     "riporta). Un perdente senza la barra di τ−10 non si vende (si conta). Prima le vendite, poi gli acquisti; il limite di un conto "
     "con margine, 2 volte il valore. Dopo la chiusura di τ−5 si manda la chiusura di tutto, eseguita alla chiusura di τ−4; un titolo "
     "senza la barra quel giorno si chiude alla prima barra (il simulatore), e uno che resta 5 giorni di borsa senza barre si chiude "
     "all'ultima chiusura, senza costi (`liquida_dopo` 5, come la prova 70). I dividendi si incassano (o si pagano, allo scoperto) se il "
     "titolo è in mano alla chiusura prima dello stacco."),
    ("* **I costi**, i **contanti al tasso** e **la chiusura del 31 dicembre 2024** come la prova 70: `p011.costi_per` per ogni titolo e "
     "per lo SPY, con gli scarti misurati di `dati/ESITO_CONTROLLI_UNIVERSO.md` e, **per i simboli che quella tabella non ha, di "
     "`dati/ESITO_CONTROLLI.md`** (precisazioni dell'8 dicembre, «scarto misurato dove c'è»: i costi veri, non una soglia più bassa): "
     "**lo SPY**, misurato a 0,37 punti base di mediana, **paga metà della mediana (0,185 punti base) più 0,5 di slittamento** per "
     "ordine, come le prove 15, 16 e 25, e non i 5 + 2 punti base dei titoli non misurati (lo stesso vale per BRK.B se è fra i titoli); "
     "Interactive Brokers «fisso», il prestito dei venduti 0,5% l'anno ogni notte sul valore venduto alla chiusura (1% con i "
     "costi doppi, che raddoppiano tutto); ogni giorno la parte del conto in contanti alla chiusura prima (compresi i soldi delle vendite "
     "allo scoperto) per il DTB3 del giorno prima /360 per i giorni di calendario; le posizioni ancora aperte alla chiusura del 31 "
     "dicembre 2024 (di solito nessuna: la finestra di dicembre si chiude prima) si chiudono pagando i costi d'uscita."),
    ("* **L'esame** con le funzioni delle prove 59-70 (`p070.esami`): ogni Sharpe, il t, l'asticella e i trimestri oltre i contanti, "
     "l'asticella con tutte le serie del conto passate oltre i contanti con il DTB3 intero; **tenere lo SPY** è lo SPY rettificato di "
     "Alpaca (la rettifica di `p070.spy_vero`, le barre dal 2025 tolte prima della rettifica) dall'archivio dei titoli, quello del "
     "calendario (dal novembre 2015), **dalla chiusura del giorno di borsa prima del primo giorno della serie** (il 31 dicembre 2015) "
     "all'ultimo (precisazioni dell'8 dicembre): così il primo rendimento dello SPY è quello del primo giorno della serie, e i giorni "
     "sono gli stessi; se non lo sono il programma si ferma. La miscela è 3/4 la miscela della prova 25 e 1/4 la strategia, sui giorni "
     "in comune."),
    ("* **La condizione 6**: ogni mese con le posizioni, il guadagno dei perdenti (gli stessi titoli del conto) da chiusura a chiusura, "
     "con la chiusura rettificata (`p028.ritorno`: un titolo che sparisce si ferma all'ultimo prezzo prima del buco), come media pesata "
     "sui titoli che hanno i prezzi, meno lo SPY rettificato negli stessi giorni, diviso il numero dei giorni di borsa del tratto (6 e 4), "
     "in punti base al giorno, prima dei costi. (a) dalla chiusura di τ−10 a quella di τ−4 con i pesi del conto; (b) dalla chiusura del "
     "4° giorno di borsa del mese a quella dell'8°. **I pesi di (b)**: quelli del conto vengono dalle capitalizzazioni di τ−11, che "
     "contengono già il guadagno dei giorni 5-8; con quei pesi (b) peserebbe di più chi è salito proprio nei giorni che si misurano, e "
     "(b) verrebbe spinta in su (di circa la varianza dei guadagni di 4 giorni fra i titoli), cioè la condizione diventerebbe più facile. "
     "**La lettura più prudente**: in (b) i pesi sono le stesse capitalizzazioni riportate alla chiusura del 4° giorno (il peso del conto "
     "diviso il guadagno di ogni titolo dal 4° giorno a τ−11, poi rinormalizzato), cioè senza niente di quello che si misura; quella con "
     "i pesi del conto tali e quali si scrive accanto. Decide la media di (a) più bassa della media di (b), sui mesi con tutte e due. Il "
     "resto del mese (da leggere): dalla chiusura di τ del mese prima a quella di τ−10, e da τ−4 a τ, con i pesi riportati all'inizio di "
     "ogni tratto nello stesso modo."),
    ("* **Le letture accanto**: **a pesi uguali** gli stessi perdenti di ogni mese, **tutti** (anche quelli senza il numero di azioni, "
     "che servono solo ai pesi per capitalizzazione), il 95% venduto e lo SPY al 95%, con i costi; **la forma intera** i vincenti (il 10% "
     "con il momento più alto, a pari valore in ordine alfabetico) con il numero di azioni comprati e i perdenti venduti, pesi per "
     "capitalizzazione, 47,5% per lato, niente SPY, con i costi (un mese senza vincenti con il numero di azioni resta in contanti); **le "
     "frazioni di azione**: il conto dell'esame con le quantità frazionarie, con i costi e con i costi doppi, e l'esame da sola rifatto "
     "su quello (non cambia l'esito). **I settori**: la composizione storica non li ha; al loro posto il gruppo a due cifre del codice "
     "SIC della SEC, come la prova 70."),
]


# --- il periodo chiuso ----------------------------------------------------------------------------------------------------------------
def controlla_fino(giorni: Iterable[date], cosa: str) -> None:
    """Il controllo esplicito: nessun giorno dal 1° gennaio 2025 in poi (il periodo chiuso) in `giorni`; se ce n'è uno, la prova si
    ferma."""
    dopo = [d for d in giorni if d > FINO]
    if dopo:
        raise SystemExit(f"prova 73 fermata: {cosa} ha {len(dopo)} giorni del periodo chiuso (dal {min(dopo)}): non si usano")


def controlla_calendario(cal: Sequence[date]) -> None:
    """I giorni dello SPY devono avere la chiusura del 31 dicembre 2015 (il conto parte da lì, e lo SPY dell'esame comincia da lì) e
    arrivare al 31 dicembre 2024, senza buchi di più di 5 giorni di calendario: altrimenti τ−k si sposterebbe senza dirlo, e ci si
    ferma."""
    if not cal or cal[0] > INIZIO_ENTRO or cal[-1] != FINO:
        raise SystemExit(f"prova 73 fermata: i giorni dello SPY di Alpaca non vanno dal 31 dicembre 2015 (o prima) al 31 dicembre 2024 "
                         f"({cal[0] if cal else '—'} → {cal[-1] if cal else '—'}): senza la chiusura del 31 dicembre 2015 lo SPY "
                         "dell'esame non avrebbe il primo giorno della serie")
    buchi = [(a, b) for a, b in pairwise(cal) if b - a > BUCO_MASSIMO]
    if buchi:
        raise SystemExit(f"prova 73 fermata: nei giorni dello SPY ci sono {len(buchi)} buchi di più di {BUCO_MASSIMO.days} giorni (il "
                         f"primo dal {buchi[0][0]} al {buchi[0][1]}): τ−k si sposterebbe. Controllare i dati e rilanciare.")


def confronta_calendario(cal: Sequence[date], alpaca_: Sequence[date]) -> None:
    """I giorni dello SPY `cal` devono essere, dal primo in poi, proprio i giorni di borsa del calendario di Alpaca `alpaca_` (come la
    prova 70): un giorno in più o in meno sposterebbe τ−k di quel mese senza dirlo, e ci si ferma."""
    cal = list(cal)
    if not alpaca_ or min(alpaca_) > cal[0]:
        raise SystemExit(f"prova 73 fermata: il calendario di Alpaca non copre i giorni dello SPY (comincia il "
                         f"{min(alpaca_) if alpaca_ else '—'}, lo SPY il {cal[0]})")
    atteso = sorted(d for d in set(alpaca_) if d >= cal[0])
    if atteso != cal:
        manca, in_piu = sorted(set(atteso) - set(cal)), sorted(set(cal) - set(atteso))
        raise SystemExit(f"prova 73 fermata: i giorni dello SPY non sono quelli del calendario di Alpaca: {len(manca)} giorni di borsa "
                         f"senza la chiusura dello SPY ({', '.join(map(str, manca[:5])) or 'nessuno'}), {len(in_piu)} giorni dello SPY "
                         f"che il calendario non ha ({', '.join(map(str, in_piu[:5])) or 'nessuno'}). τ−k si sposterebbe: controllare i "
                         "dati e rilanciare.")


# --- il calendario (solo le date, nessun prezzo) ---------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Finestra:
    mese: tuple[int, int]
    tau: date
    segnale: date                        # τ−11
    entrata: date                        # τ−10
    decisione_uscita: date               # τ−5
    uscita: date                         # τ−4
    inizio_b: date | None                # il 4° giorno di borsa del mese
    fine_b: date | None                  # l'8°
    tau_prima: date | None               # τ del mese prima (per il resto del mese)
    fine_m13: date | None                # l'ultimo giorno di borsa del mese m−13
    fine_m2: date | None                 # l'ultimo giorno di borsa del mese m−2


def mese_spostato(mese: tuple[int, int], k: int) -> tuple[int, int]:
    n = mese[0] * 12 + mese[1] - 1 + k
    return n // 12, n % 12 + 1


def finestre_dei_mesi(cal: Sequence[date]) -> tuple[list[Finestra], list[tuple[int, int]]]:
    """Per ogni mese da gennaio 2016 a dicembre 2024 nel calendario: τ (l'ultimo giorno del mese), τ−11, τ−10, τ−5, τ−4 (il k-esimo
    giorno del calendario prima di τ), il 4° e l'8° giorno del mese, τ del mese prima e gli ultimi giorni dei mesi m−13 e m−2 (None se
    il calendario non li ha). Solo le date, nessun prezzo. Secondo valore: i mesi con τ−11 fuori dal mese."""
    cal = sorted(set(cal))
    pos = {d: k for k, d in enumerate(cal)}
    per_mese: dict[tuple[int, int], list[date]] = {}
    for d in cal:
        per_mese.setdefault((d.year, d.month), []).append(d)
    ultimo = {m: g[-1] for m, g in per_mese.items()}
    out, corti = [], []
    for m in sorted(per_mese):
        if not PRIMO_MESE <= m <= ULTIMO_MESE:
            continue
        tau = ultimo[m]
        k = pos[tau]
        if k < SEGNALE or (cal[k - SEGNALE].year, cal[k - SEGNALE].month) != m:
            corti.append(m)
            continue
        giorni = per_mese[m]
        a, b = GIORNI_B
        out.append(Finestra(m, tau, cal[k - SEGNALE], cal[k - ENTRATA], cal[k - USCITA - 1], cal[k - USCITA],
                            giorni[a - 1] if len(giorni) >= b else None, giorni[b - 1] if len(giorni) >= b else None,
                            ultimo.get(mese_spostato(m, -1)), ultimo.get(mese_spostato(m, -13)), ultimo.get(mese_spostato(m, -2))))
    return out, corti


# --- il segnale, la scelta e i pesi (senza rete) --------------------------------------------------------------------------------------
@dataclass
class Chiusure:
    """Le chiusure di un titolo: i giorni in ordine e il valore di ogni giorno (per contare e cercare in fretta); `buchi` sono le
    posizioni k con più di 7 giorni di calendario fra la barra k e la k+1."""
    giorni: list[date]
    valori: dict[date, float]
    buchi: list[int] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        o = np.array([d.toordinal() for d in self.giorni], dtype=np.int64)
        self.buchi = np.flatnonzero(np.diff(o) > BUCO_MOMENTO.days).tolist() if len(o) > 1 else []

    def con_un_buco(self, i0: int, i1: int) -> bool:
        """Un buco di più di 7 giorni di calendario fra due barre consecutive dalla barra `i0` alla barra `i1` (posizioni in `giorni`)."""
        k = bisect.bisect_left(self.buchi, i0)
        return k < len(self.buchi) and self.buchi[k] < i1

    @classmethod
    def da(cls, x: pd.Series) -> Chiusure:
        x = x[~x.index.duplicated(keep="last")].sort_index()
        x = x[np.isfinite(x.to_numpy(float))]
        return cls(list(x.index), dict(zip(x.index, x.to_numpy(float))))

    def al(self, g: date) -> float | None:
        """L'ultima chiusura uguale o prima di `g`."""
        i = bisect.bisect_right(self.giorni, g)
        return self.valori[self.giorni[i - 1]] if i else None

    def ritorno(self, g0: date, g1: date) -> float | None:
        """Da chiusura a chiusura fra `g0` e `g1`, con la regola di `p028.ritorno` (le chiusure del tratto dalla prima uguale o dopo `g0`
        all'ultima uguale o prima di `g1`; se il titolo sparisce per più di 7 giorni ci si ferma all'ultimo prezzo prima del buco), ma sulle
        liste già ordinate (cento volte più in fretta: i tratti sono decine di migliaia). None se non ci sono chiusure nel tratto."""
        i0, i1 = bisect.bisect_left(self.giorni, g0), bisect.bisect_right(self.giorni, g1)
        if i1 <= i0:
            return None
        fine = i1 - 1
        for k in range(i0, i1 - 1):
            if (self.giorni[k + 1] - self.giorni[k]).days > 7:
                fine = k
                break
        return self.valori[self.giorni[fine]] / self.valori[self.giorni[i0]] - 1


def momento_e_motivo(c: Chiusure, da: date | None, a: date | None, segnale: date, minimo: int = CHIUSURE_MINIME
                     ) -> tuple[float | None, str | None]:
    """Il momento 12-2: la chiusura rettificata di `a` (l'ultimo giorno di borsa del mese m−2) divisa per quella di `da` (l'ultimo di m−13),
    meno 1. Servono le chiusure proprio in quei due giorni e in `segnale` (τ−11), nessun buco di più di 7 giorni di calendario fra due
    barre consecutive da `da` ad `a`, e almeno `minimo` chiusure fra le due (esclusi i due giorni); se no, None con il motivo («senza le
    chiusure», «buco», «poche chiusure»)."""
    if da is None or a is None or not (da in c.valori and a in c.valori and segnale in c.valori):
        return None, "senza le chiusure"
    i0, i1 = bisect.bisect_left(c.giorni, da), bisect.bisect_left(c.giorni, a)
    if c.con_un_buco(i0, i1):
        return None, "buco"
    if i1 - i0 - 1 < minimo:
        return None, "poche chiusure"
    return c.valori[a] / c.valori[da] - 1, None


def momento(c: Chiusure, da: date | None, a: date | None, segnale: date, minimo: int = CHIUSURE_MINIME) -> float | None:
    """Il momento 12-2 di `momento_e_motivo`, senza il motivo."""
    return momento_e_motivo(c, da, a, segnale, minimo)[0]


# --- il momento per azienda: i cambi di simbolo -----------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Giunta:
    """Un cambio di simbolo usato: `ultima` è L (l'ultima barra del vecchio nella storia dell'azienda), `prima` è J (la prima barra del
    nuovo); `ritorno` il guadagno da L a J con gli stacchi del giorno del cambio (None: la storia comincia in `prima`, senza il vecchio);
    `spy` il guadagno dello SPY da L a J (non entra nel confronto fra giunte); `fuori` vero se la regola del 15% ha scartato la parte del
    vecchio (la storia comincia in `prima`)."""
    vecchio: str
    nuovo: str
    giorno: date
    ultima: date | None
    prima: date
    ritorno: float | None
    spy: float | None = field(default=None, compare=False)
    fuori: bool = False

    @property
    def unita(self) -> bool:
        """La storia dell'azienda ha la parte del simbolo vecchio."""
        return self.ritorno is not None and not self.fuori


def ritorno_del_cambio(p0: float | None, p1: float | None, rapporto_nuovo: float, dividendo_nuovo: float,
                       stacchi_vecchio: Iterable[tuple[date, float, float]], ultima: date, prima: date) -> float | None:
    """Il guadagno da chiusura a chiusura dalla barra `ultima` (L) del simbolo vecchio, chiusura non rettificata `p0`, alla barra `prima`
    (J) del nuovo, chiusura non rettificata `p1`, con la convenzione di `controlli.rettifica`: p1 × frazionamento / (p0 − dividendi) − 1.
    Gli stacchi sono quelli delle barre del nuovo in J (`rapporto_nuovo`, `dividendo_nuovo`, le scissioni già valutate come dividendi);
    per il tipo che lì manca, quelli del vecchio con la data dopo L e fino a J (`stacchi_vecchio`: giorno, frazionamento, dividendo).
    None senza le due chiusure o con un denominatore non positivo."""
    if not p0 or not p1 or not np.isfinite(p0) or not np.isfinite(p1) or p0 <= 0 or p1 <= 0:
        return None
    dopo = [(r, x) for d, r, x in stacchi_vecchio if ultima < d <= prima]
    rapporto = rapporto_nuovo if rapporto_nuovo != 1.0 else math.prod(r for r, _ in dopo if r != 1.0)
    dividendo = dividendo_nuovo if dividendo_nuovo > 0 else sum(x for _, x in dopo if x > 0)
    if p0 - dividendo <= 0:
        return None
    return p1 * rapporto / (p0 - dividendo) - 1


def storie_per_azienda(chiusure: Mapping[str, Chiusure], raw: Mapping[str, Mapping[date, float]],
                       frazionamenti: Mapping[str, Mapping[date, float]], dividendi: Mapping[str, Mapping[date, float]],
                       cambi: Iterable[tuple[str, str, date]], stacchi: Mapping[str, Sequence[tuple[date, float, float]]],
                       spy: Chiusure, scarto: float = SCARTO_GIUNTA) -> tuple[dict[str, Chiusure], list[Giunta]]:
    """La storia dell'azienda di ogni simbolo nuovo dei `cambi` (vecchio, nuovo, giorno del file), in ordine di giorno (così un'azienda
    che cambia due volte usa la storia già unita). J0 = la prima barra del nuovo dal giorno del file; L = l'ultima barra del vecchio
    prima di J0; J = la prima barra del nuovo dopo L. La storia: le chiusure rettificate del vecchio fino a L, riportate alla scala del
    nuovo con il guadagno da L a J (`ritorno_del_cambio`), poi quelle del nuovo da J. Senza il vecchio prima di J0, o senza il guadagno
    da L a J, la storia è il nuovo da J0 (o da J) in poi: le barre del simbolo nuovo prima del cambio (un'altra azienda) non entrano.
    La regola del 15%: se il guadagno da L a J si scosta da quello dello SPY rettificato `spy` da L a J di più di `scarto` in valore
    assoluto (o lo SPY non ha quei giorni), la storia è il nuovo da J (la giunta con `fuori` vero)."""
    storie: dict[str, Chiusure] = {}
    giunte: list[Giunta] = []
    for v, n, giorno in sorted(cambi, key=lambda x: (x[2], x[0], x[1])):
        cn = chiusure.get(n)
        if cn is None or not cn.giorni or cn.giorni[-1] < giorno:
            continue
        i0 = bisect.bisect_left(cn.giorni, giorno)
        j0 = cn.giorni[i0]
        cv = storie.get(v) or chiusure.get(v)
        kv = bisect.bisect_left(cv.giorni, j0) if cv is not None else 0
        if not kv:
            storie[n] = Chiusure(cn.giorni[i0:], {d: cn.valori[d] for d in cn.giorni[i0:]})
            giunte.append(Giunta(v, n, giorno, None, j0, None))
            continue
        ultima = cv.giorni[kv - 1]
        i = bisect.bisect_right(cn.giorni, ultima)
        prima = cn.giorni[i]
        r = ritorno_del_cambio(raw.get(v, {}).get(ultima), raw.get(n, {}).get(prima), frazionamenti.get(n, {}).get(prima, 1.0),
                               dividendi.get(n, {}).get(prima, 0.0), stacchi.get(v, ()), ultima, prima)
        nuovi = cn.giorni[i:]
        if r is None or not np.isfinite(r) or r <= -1:
            storie[n] = Chiusure(nuovi, {d: cn.valori[d] for d in nuovi})
            giunte.append(Giunta(v, n, giorno, ultima, prima, None))
            continue
        s0, s1 = spy.al(ultima), spy.al(prima)
        rs = s1 / s0 - 1 if s0 and s1 and s0 > 0 else None
        if rs is None or not np.isfinite(rs) or abs(r - rs) > scarto:     # uno stacco che manca: la storia comincia in J
            storie[n] = Chiusure(nuovi, {d: cn.valori[d] for d in nuovi})
            giunte.append(Giunta(v, n, giorno, ultima, prima, float(r), rs, True))
            continue
        k = cn.valori[prima] / ((1 + r) * cv.valori[ultima])
        vecchi = cv.giorni[:kv]
        storie[n] = Chiusure(vecchi + nuovi, {**{d: cv.valori[d] * k for d in vecchi}, **{d: cn.valori[d] for d in nuovi}})
        giunte.append(Giunta(v, n, giorno, ultima, prima, float(r), float(rs)))
    return storie, giunte


def simbolo_letto(s: str, segnale: date, indietro: Mapping[str, tuple[str, date]]) -> str:
    """Il simbolo con cui si legge il membro `s` della composizione nella finestra con τ−11 = `segnale`. `indietro`: simbolo nuovo di un
    cambio all'indietro → (simbolo vecchio, la prima barra del nuovo J; senza la giunta il giorno scritto). Con τ−11 prima di J il
    vecchio (e così via, se anche il vecchio è il nuovo di un cambio all'indietro); se no `s`."""
    visti = set()
    while s in indietro and s not in visti and segnale < indietro[s][1]:
        visti.add(s)
        s = indietro[s][0]
    return s


def stessa_azienda(indietro: Iterable[tuple[str, str, date]], codici: Mapping[str, list[tuple[date, int]]]) -> dict[str, int]:
    """Per i cambi all'indietro (vecchio, nuovo, giorno), il codice SEC dell'azienda: quello del primo deposito del simbolo nuovo fino al
    31 dicembre 2024 (i simboli vecchi non sono nei codici della prova 39). Vale per il vecchio e per il nuovo, solo quando il loro codice
    (`codice_al`) manca."""
    out: dict[str, int] = {}
    for v, n, _ in indietro:
        righe = [x for x in codici.get(n, []) if x[0] <= FINO]
        if righe:
            out.setdefault(v, righe[0][1])
            out.setdefault(n, righe[0][1])
    return out


def simboli_vecchi(simboli: Iterable[str], cambi: Iterable[tuple[str, str, date]]) -> list[str]:
    """I simboli vecchi che servono alle storie dei `simboli` (anche quelli di un'azienda che cambia due volte)."""
    del_nuovo: dict[str, list[str]] = {}
    for v, n, _ in cambi:
        del_nuovo.setdefault(n, []).append(v)
    da_fare, visti = list(simboli), set(simboli)
    out = set()
    while da_fare:
        for v in del_nuovo.get(da_fare.pop(), []):
            if v not in visti:
                visti.add(v)
                out.add(v)
                da_fare.append(v)
    return sorted(out)


def decili(valori: Mapping[str, float], minimo: int = MINIMO) -> tuple[list[str], list[str]]:
    """(perdenti, vincenti): il 10% con il momento più basso e il 10% con il più alto (il numero dei titoli diviso 10, per difetto), a
    pari valore in ordine alfabetico; con meno di `minimo` titoli con il momento, niente."""
    if len(valori) < minimo:
        return [], []
    n = len(valori) // DECIMO
    perdenti = sorted(valori, key=lambda s: (valori[s], s))[:n]
    vincenti = sorted(valori, key=lambda s: (-valori[s], s))[:n]
    return sorted(perdenti), sorted(vincenti)


def dichiarazione_al(dichiarazioni: Sequence[tuple[date, date, float]], giorno: date) -> tuple[date, date, float] | None:
    """Fra le dichiarazioni (deposito, data di riferimento, azioni) depositate fino al `giorno` compreso e con il numero sopra zero,
    l'ultima depositata (a pari giorno la data di riferimento più recente). None se non ce n'è."""
    noti = [x for x in dichiarazioni if x[0] <= giorno and x[2] > 0]
    return max(noti, key=lambda x: (x[0], x[1])) if noti else None


def azioni_al(dichiarazioni: Sequence[tuple[date, date, float]], giorno: date, frazionamenti: Mapping[date, float],
              eta: timedelta = ETA_MASSIMA) -> float | None:
    """Le azioni in circolazione al `giorno` (τ−11): la dichiarazione di `dichiarazione_al`, se la sua data di riferimento è al massimo
    `eta` (400 giorni) prima del `giorno`, moltiplicata per i frazionamenti con lo stacco dopo la data di riferimento e fino al `giorno`
    compreso. None se non ce n'è o se è più vecchia."""
    x = dichiarazione_al(dichiarazioni, giorno)
    if x is None or giorno - x[1] > eta:
        return None
    _, fine, n = x
    return n * math.prod(r for d, r in frazionamenti.items() if fine < d <= giorno)


def capitalizzazioni(titoli: Iterable[str], giorno: date, membri: Iterable[str], chiusure_raw: Mapping[str, Mapping[date, float]],
                     codici: Mapping[str, list[tuple[date, int]]], dichiarazioni: Mapping[int, list[tuple[date, date, float]]],
                     frazionamenti: Mapping[str, Mapping[date, float]], motivi: dict[str, str] | None = None,
                     stessa: Mapping[str, int] | None = None) -> tuple[dict[str, float], list[str]]:
    """(capitalizzazioni, senza il numero di azioni) dei `titoli` al `giorno` (τ−11): le azioni (`azioni_al`) per la chiusura non
    rettificata del `giorno`, divise per il numero dei simboli dei `membri` con lo stesso codice SEC (un'azienda pesa una volta). Sotto 1
    milione di azioni o 100 milioni di dollari (prima della divisione fra i simboli) il titolo è «senza il numero di azioni». In `motivi`
    (se c'è) il motivo di ogni titolo senza (`MOTIVI_AZIONI`). Il codice SEC è quello di `codice_al` e, se manca, quello di `stessa` (i
    simboli dei cambi all'indietro, `stessa_azienda`)."""
    titoli = sorted(set(titoli))
    stessa = stessa or {}
    cik = {}
    for s in sorted(set(membri) | set(titoli)):
        k = codice_al(codici.get(s, []), giorno)
        cik[s] = k if k is not None else stessa.get(s)
    classi = Counter(k for k in cik.values() if k is not None)
    cap, senza = {}, []
    for s in titoli:
        k, p = cik[s], chiusure_raw.get(s, {}).get(giorno)
        x = dichiarazione_al(dichiarazioni.get(k, []), giorno) if k is not None else None
        n = azioni_al(dichiarazioni.get(k, []), giorno, frazionamenti.get(s, {})) if x is not None else None
        if p is None or not np.isfinite(p) or p <= 0:
            motivo = MOTIVI_AZIONI[3]
        elif x is None:
            motivo = MOTIVI_AZIONI[0]
        elif n is None:
            motivo = MOTIVI_AZIONI[1]
        elif n < AZIONI_MINIME or n * float(p) < CAPITALIZZAZIONE_MINIMA:
            motivo = MOTIVI_AZIONI[2]
        else:
            cap[s] = n * float(p) / max(classi[k], 1)
            continue
        senza.append(s)
        if motivi is not None:
            motivi[s] = motivo
    return cap, senza


def pesi_di(valori: Mapping[str, float]) -> dict[str, float]:
    """I pesi proporzionali ai valori (le capitalizzazioni), con somma 1."""
    somma = float(sum(valori.values()))
    return {s: float(v) / somma for s, v in valori.items()} if somma > 0 else {}


# --- la condizione 6 e le letture dei tratti (prima dei costi) -----------------------------------------------------------------------
def media_pesata(pesi: Mapping[str, float], chiusure: Mapping[str, Chiusure], g0: date, g1: date) -> float:
    """Il guadagno da chiusura a chiusura di un portafoglio fermo con i `pesi` dalla chiusura di `g0` a quella di `g1` (le chiusure
    rettificate, `Chiusure.ritorno`): la media pesata dei guadagni dei titoli che hanno i prezzi (i pesi rinormalizzati su di loro); NaN
    se nessuno."""
    num = den = 0.0
    for s, w in pesi.items():
        c = chiusure.get(s)
        r = c.ritorno(g0, g1) if c is not None else None
        if r is None or not np.isfinite(r):
            continue
        num += w * r
        den += w
    return num / den if den > 0 else float("nan")


def riportati(pesi: Mapping[str, float], chiusure: Mapping[str, Chiusure], g0: date, riferimento: date) -> dict[str, float]:
    """I pesi per capitalizzazione del `riferimento` (τ−11) riportati alla chiusura di `g0`: il peso diviso il guadagno di ogni titolo da
    `g0` al `riferimento` (le chiusure rettificate, l'ultima uguale o prima di ogni giorno), rinormalizzati. Così i pesi di un tratto che
    finisce prima di τ−11 non contengono il guadagno che si misura."""
    out = {}
    for s, w in pesi.items():
        c = chiusure.get(s)
        a, b = (c.al(g0), c.al(riferimento)) if c is not None else (None, None)
        if a and b and a > 0 and b > 0:
            out[s] = w * a / b
    return pesi_di(out)


def giorni_fra(cal_pos: Mapping[date, int], g0: date, g1: date) -> int:
    return cal_pos[g1] - cal_pos[g0]


def differenza_bp(pesi: Mapping[str, float], chiusure: Mapping[str, Chiusure], spy: Chiusure, g0: date, g1: date,
                  giorni: int) -> float:
    """Il guadagno dei titoli con i `pesi` meno lo SPY dalla chiusura di `g0` a quella di `g1`, in punti base al giorno (diviso `giorni`,
    i giorni di borsa del tratto), prima dei costi."""
    a = media_pesata(pesi, chiusure, g0, g1)
    s = spy.ritorno(g0, g1)
    if s is None or not np.isfinite(a) or giorni <= 0:
        return float("nan")
    return (a - s) / giorni * PB


def tratti_del_mese(f: Finestra, pesi: Mapping[str, float], chiusure: Mapping[str, Chiusure], spy: Chiusure,
                    cal_pos: Mapping[date, int]) -> dict[str, float]:
    """La condizione 6 di un mese, in punti base al giorno, prima dei costi: (a) la finestra da τ−10 a τ−4 con i pesi del conto; (b) dal
    4° all'8° giorno di borsa del mese con i pesi riportati al 4° giorno (`riportati`: decide) e con i pesi del conto tali e quali
    (`b_lettera`, da leggere); il resto del mese (da τ del mese prima a τ−10 e da τ−4 a τ, i pesi riportati all'inizio di ogni tratto)."""
    nan = float("nan")
    a = differenza_bp(pesi, chiusure, spy, f.entrata, f.uscita, giorni_fra(cal_pos, f.entrata, f.uscita))
    b = b_lettera = nan
    if f.inizio_b is not None and f.fine_b is not None:
        n = giorni_fra(cal_pos, f.inizio_b, f.fine_b)
        b = differenza_bp(riportati(pesi, chiusure, f.inizio_b, f.segnale), chiusure, spy, f.inizio_b, f.fine_b, n)
        b_lettera = differenza_bp(pesi, chiusure, spy, f.inizio_b, f.fine_b, n)
    pezzi = [(f.uscita, f.tau)] + ([(f.tau_prima, f.entrata)] if f.tau_prima is not None else [])
    somma, giorni = 0.0, 0
    for g0, g1 in pezzi:
        n = giorni_fra(cal_pos, g0, g1)
        p = pesi if g0 == f.segnale else riportati(pesi, chiusure, g0, f.segnale)
        x = differenza_bp(p, chiusure, spy, g0, g1, n)
        if not np.isfinite(x):
            somma, giorni = nan, 1
            break
        somma += x * n
        giorni += n
    return {"a": a, "b": b, "b_lettera": b_lettera, "resto": somma / giorni if giorni else nan}


def condizione_6(mesi: Sequence[Mapping]) -> dict:
    """La condizione 6 sui mesi con le posizioni: la media di (a) deve essere più bassa della media di (b), sui mesi con tutte e due."""
    dentro = [m for m in mesi if m.get("esito") == "dentro"]
    arr = {k: np.array([m.get(k, np.nan) for m in dentro], dtype=float) for k in ("a", "b", "b_lettera", "resto", "a_uguali",
                                                                                   "intera")}
    ok = np.isfinite(arr["a"]) & np.isfinite(arr["b"])
    a, b = arr["a"][ok], arr["b"][ok]
    lettera = arr["b_lettera"][ok & np.isfinite(arr["b_lettera"])]
    return {"a": a, "b": b, "b_lettera": lettera, "resto": arr["resto"][np.isfinite(arr["resto"])],
            "a_uguali": arr["a_uguali"][np.isfinite(arr["a_uguali"])], "intera": arr["intera"][np.isfinite(arr["intera"])],
            "n": int(ok.sum()), "passa": bool(ok.any()) and float(a.mean()) < float(b.mean()),
            "passa_lettera": bool(len(lettera)) and float(arr["a"][ok & np.isfinite(arr["b_lettera"])].mean()) < float(lettera.mean())}


# --- l'esecuzione all'asta di chiusura ------------------------------------------------------------------------------------------------
def all_asta(df: pd.DataFrame) -> pd.DataFrame:
    """Le barre per il simulatore con apertura, massimo e minimo uguali alla chiusura: l'ordine a mercato deciso alla chiusura di un
    giorno si esegue alla chiusura del giorno di borsa dopo (l'asta di chiusura), con metà scarto e slittamento come un ordine a
    mercato. Dividendi e frazionamenti restano dove sono."""
    return df.assign(open=df["close"], high=df["close"], low=df["close"])


def strategia_all_asta(piani: Mapping[date, Mapping[str, float]], prezzi: Mapping[date, Mapping[str, float]], uscite: Iterable[date],
                       frazionarie: bool = False):
    """La strategia per il simulatore con le barre `all_asta`. Dopo la chiusura di ogni giorno dei `piani` (τ−11) gli ordini che portano
    il conto ai pesi del piano (parte del valore del conto, negativi i venduti) alla chiusura del giorno dopo (τ−10): il valore è quello
    del conto a τ−10 (contanti più le posizioni alle chiusure di τ−10), le quantità con le chiusure di τ−10 in azioni di prima di un
    frazionamento di quel giorno (`prezzi`), troncate verso lo zero (frazionarie se `frazionarie`); i titoli in mano fuori dal piano si
    chiudono, un titolo del piano senza la chiusura di τ−10 si salta. Dopo la chiusura di ogni giorno di `uscite` (τ−5) la chiusura di
    tutto (eseguita a τ−4)."""
    uscite = set(uscite)

    def decidi(giorno: date, storia, stato) -> list:
        if giorno in piani:
            pesi, p = piani[giorno], prezzi.get(giorno, {})
            v = stato.contanti + sum(q * (p.get(s) or stato.ultimo_prezzo.get(s, 0.0)) for s, q in stato.azioni.items())
            out = []
            for s in sorted(set(pesi) | set(stato.azioni)):
                w, prezzo = pesi.get(s, 0.0), p.get(s)
                if w and not prezzo:
                    continue
                voluto = v * w / prezzo if w else 0.0
                if not frazionarie:
                    voluto = float(math.trunc(voluto))
                d = voluto - stato.azioni.get(s, 0.0)
                if d:
                    out.append((s, Ordine(d, "mercato", etichetta="asta di chiusura")))
            return out
        if giorno in uscite:
            return [(s, Ordine(-q, "mercato", etichetta="asta di chiusura")) for s, q in sorted(stato.azioni.items()) if q]
        return []
    return decidi


def arrotondamento(piani: Mapping[date, Mapping[str, float]], prezzi: Mapping[date, Mapping[str, float]], valore: pd.Series
                   ) -> np.ndarray:
    """Da leggere: per ogni mese con le posizioni, con le azioni intere, quanti perdenti restano a zero azioni e il peso vero dei venduti
    (voluto 95%), rifatti con il valore del conto alla chiusura di τ−11 e le chiusure di τ−10."""
    righe = []
    for g, pesi in piani.items():
        if g not in valore.index:
            continue
        v, p = float(valore.loc[g]), prezzi.get(g, {})
        n = [(math.trunc(v * -w / p[s]), p[s]) for s, w in pesi.items() if w < 0 and p.get(s)]
        righe.append([sum(q == 0 for q, _ in n), sum(q * x for q, x in n) / v])
    return np.array(righe, dtype=float) if righe else np.full((1, 2), np.nan)


# --- le fonti dei dati -----------------------------------------------------------------------------------------------------------------
def nessuno_stacco(simboli: list[str]) -> dict[str, list[tuple[date, float, float]]]:
    return {}


@dataclass
class Fonti:
    fini: list[date]
    membri: dict[date, set[str]]
    prezzi: Callable[[list[str]], tuple[dict, dict, list[str]]]
    spy_barre: Callable[[], tuple[pd.DataFrame, pd.Series]]
    azioni: Callable[[], tuple[dict, dict]]
    settori: Callable[[list[str]], dict[str, int | None]]
    giorni: Callable[[], list[date]]                                     # il calendario di Alpaca
    cambi: Sequence[tuple[str, str, date]] = ()                          # (vecchio, nuovo, giorno): la stessa azienda, simbolo nuovo
    tagli: Mapping[str, date] = field(default_factory=dict)              # simbolo passato a un'altra azienda → il giorno
    stacchi: Callable[[list[str]], dict[str, list[tuple[date, float, float]]]] = nessuno_stacco   # dei simboli vecchi
    indietro: Sequence[tuple[str, str, date]] = ()                       # i cambi all'indietro della composizione (anche fra i cambi)


def prezzi_veri(simboli: list[str]) -> tuple[dict, dict, list[str]]:
    """Le barre (con dividendi e frazionamenti) e le chiusure rettificate di Alpaca con il simbolo di allora, come la prova 70; un errore
    passeggero di Alpaca ferma la prova prima di scrivere (la prova si lancia una volta sola)."""
    rimandati = scarica(simboli, TIPI["raw"], TIPI["az"], TIPI["asof"])
    barre, rett, senza = {}, {}, []
    for s in simboli:
        try:
            barre[s], rett[s], _ = prepara_titolo(s, FINO, TIPI["raw"], TIPI["az"])
        except Exception as e:  # noqa: BLE001 — titolo senza prezzi: si conta
            senza.append(f"{s} ({'errore passeggero di Alpaca' if s in rimandati else type(e).__name__})")
    passeggeri = [x for x in senza if "errore passeggero" in x]
    if passeggeri:
        raise SystemExit(f"prova 73 fermata prima di scrivere: {len(passeggeri)} titoli senza prezzi per un errore passeggero di "
                         f"Alpaca ({', '.join(passeggeri[:10])}). Rilanciare il lavoro.")
    return barre, rett, senza


def spy_barre_vere() -> tuple[pd.DataFrame, pd.Series]:
    """Le barre dello SPY di Alpaca (con dividendi) e la chiusura rettificata, tagliate al 31 dicembre 2024 appena lette
    (`prepara_titolo`). Dall'archivio scaricato come i titoli (dal novembre 2015, `p027.DAL`), non da quello `1Day_raw` (che può
    cominciare nel 2016): così il calendario ha gli stessi giorni dei titoli e la chiusura del 31 dicembre 2015. Anche lo SPY
    dell'esame viene da qui (`spy_dell_esame`, con la stessa rettifica di `p070.spy_vero`): `1Day_raw` si scarica lo stesso, per le
    prove che lo usano."""
    rimandati = scarica([SPY]) + scarica([SPY], TIPI["raw"], TIPI["az"], TIPI["asof"])
    try:
        b, r, _ = prepara_titolo(SPY, FINO, TIPI["raw"], TIPI["az"])
    except Exception as e:                              # senza lo SPY non c'è il calendario
        raise SystemExit(f"prova 73 fermata: mancano le barre dello SPY di Alpaca ({type(e).__name__}"
                         f"{', errore passeggero' if rimandati else ''}). Rilanciare il lavoro.") from e
    return b, r


def giorni_veri() -> list[date]:
    """I giorni di borsa americani del calendario di Alpaca dal 2 novembre 2015 al 31 dicembre 2024, chiesti solo fino a lì (come la
    prova 70): servono al confronto con i giorni dello SPY."""
    try:
        cal = alpaca.calendario(CALENDARIO_DAL.isoformat(), FINO.isoformat())
    except Exception as e:                              # senza il calendario non si controllano i giorni dello SPY
        raise SystemExit(f"prova 73 fermata: il calendario di Alpaca non è disponibile ({type(e).__name__}: {str(e)[:150]}). "
                         "Rilanciare il lavoro.") from e
    return sorted(cal.index)


def cambi_del_file() -> list[tuple[str, str, date]]:
    """I cambi di simbolo di `universo/cambi_di_nome.csv` (vecchio, nuovo, giorno) più quelli di `CAMBI_IN_PIU` e di `INDIETRO`."""
    df = pd.read_csv(costruisci.QUI / "cambi_di_nome.csv")
    dal_file = [(str(v), str(n), date.fromisoformat(str(g))) for v, n, g in zip(df["vecchio"], df["nuovo"], df["giorno"])]
    gia = {(v, n) for v, n, _ in dal_file}
    return sorted(dal_file + [x for x in CAMBI_IN_PIU + INDIETRO if (x[0], x[1]) not in gia], key=lambda x: (x[2], x[0]))


def stacchi_veri(simboli: list[str]) -> dict[str, list[tuple[date, float, float]]]:
    """Gli stacchi dei simboli vecchi dei cambi dall'archivio (le azioni societarie di Alpaca, con le scissioni valutate come dividendi,
    come `prepara_titolo`): (giorno, frazionamento, dividendo), fino al 31 dicembre 2024. Servono solo al giorno del cambio, quando
    Alpaca li scrive sotto il simbolo vecchio dopo la sua ultima barra."""
    out: dict[str, list[tuple[date, float, float]]] = {}
    for s in simboli:
        az0 = archivio.carica(s, TIPI["az"])
        if az0 is None or az0.empty:
            out[s] = []
            continue
        az, _ = valuta_scissioni(azioni_complete(s, az0), lambda x, d: p003._apertura(x, d, TIPI["raw"]))
        righe = []
        for d, tipo, r, x in zip(az["data"], az["tipo"], az["rapporto"], az["importo"]):
            if d > FINO:
                continue
            if tipo == "frazionamento" and pd.notna(r) and float(r) > 0:
                righe.append((d, float(r), 0.0))
            elif tipo == "dividendo" and pd.notna(x) and float(x) > 0:
                righe.append((d, 1.0, float(x)))
        out[s] = sorted(righe)
    return out


def fonti_vere() -> Fonti:
    fini, membri = fine_mese()
    return Fonti(fini, membri, prezzi_veri, spy_barre_vere, azioni_sec, settori_veri, giorni_veri, cambi=cambi_del_file(), tagli=TAGLI,
                 stacchi=stacchi_veri, indietro=INDIETRO)


SPARISCE_FINTO = date(2020, 6, 19)       # l'ultima barra del titolo finto che sparisce (dentro la finestra di giugno 2020)
FRAZIONA_FINTO = date(2019, 6, 14)       # il frazionamento 2:1 del titolo finto T005
CAMBIA_FINTO = date(2020, 4, 3)          # T010 diventa T010N, con un frazionamento 2:1 quel giorno (prima T010N era un'altra azienda)
RIASSEGNA_FINTO = date(2019, 3, 20)      # T011 passa a un'altra azienda quel giorno, senza buco nelle barre
INDIETRO_FINTO = date(2018, 2, 27)       # T012 diventa T012N; la composizione scrive T012N anche prima (come BKNG per PCLN)
CODICI_INDIETRO_FINTO = date(2018, 4, 1)  # il primo codice SEC di T012N (T012 non ha codici, come PCLN nella prova 39)
FESTE_FINTE = {(1, 1), (7, 4), (12, 25)}


def calendario_finto(dal: str = "2015-11-02") -> list[date]:
    return [d.date() for d in pd.bdate_range(dal, "2025-03-31") if (d.month, d.day) not in FESTE_FINTE]


def fonti_finte(seme: int = 73, titoli: int = 320, effetto: float = 0.002, dal: str = "2015-11-02") -> Fonti:
    """Solo per la prova locale e i test, senza rete: giorni feriali senza tre feste da `dal` (il 2 novembre 2015, come le barre di Alpaca
    scaricate dal novembre 2015) al marzo 2025 (i mesi dal 2025 ci sono apposta: si devono togliere), che fanno anche il calendario di
    Alpaca; `titoli` aziende finte (ogni mese 1 su 40 fuori dall'indice, a giro) con una tendenza loro (che fa il momento) e, nei giorni
    da τ−9 a τ−4, `effetto` al giorno per deviazione standard di tendenza (i perdenti scendono di più a fine mese); più MANCA (senza
    prezzi), SENZA_AZIONI (sempre fra i perdenti, senza il numero di azioni) e SPARISCE (fra i perdenti, nell'indice fino a maggio 2020,
    le barre finiscono il 19 giugno 2020). T000 e T001 sono due classi della stessa azienda; T005 fa un frazionamento 2:1 il 14 giugno
    2019; T010 cambia simbolo in T010N il 3 aprile 2020 (con un frazionamento 2:1 quel giorno, scritto nelle barre del nuovo; prima
    T010N era un'altra azienda, come DOC); T011 passa a un'altra azienda il 20 marzo 2019, senza buco (come FOXA); T012 diventa T012N il
    27 febbraio 2018 ma la composizione scrive sempre T012N (un cambio all'indietro, come PCLN→BKNG: T012 non è mai nella composizione e
    non ha codici SEC, T012N li ha dal 2 aprile 2018; T012 scende come i perdenti). Le dichiarazioni delle azioni sono trimestrali."""
    rng = np.random.default_rng(seme)
    cal = calendario_finto(dal)
    fin, _ = finestre_dei_mesi(cal)
    dentro = np.zeros(len(cal))
    pos = {d: k for k, d in enumerate(cal)}
    for f in fin:
        dentro[pos[f.entrata] + 1:pos[f.uscita] + 1] = 1.0
    ultimi: dict[tuple[int, int], date] = {}
    for d in cal:
        ultimi[(d.year, d.month)] = d
    fini = [ultimi[m] for m in sorted(ultimi) if (2016, 1) <= m <= (2024, 12)]
    nomi = [f"T{i:03d}" for i in range(titoli)]
    membri = {}
    for k, g in enumerate(fini):
        m = {s for i, s in enumerate(nomi) if (i + k) % 40 != 0} | {"MANCA", "SENZA_AZIONI"}
        if g >= CAMBIA_FINTO and "T010" in m:
            m = (m - {"T010"}) | {"T010N"}
        if "T012" in m:                                         # il cambio all'indietro: sempre il simbolo di dopo
            m = (m - {"T012"}) | {"T012N"}
        membri[g] = m | ({"SPARISCE"} if g < SPARISCE_FINTO else set())
    tutti = nomi + ["SENZA_AZIONI", "SPARISCE"]
    tendenza = rng.normal(0.0, 0.3, len(tutti))
    tendenza[tutti.index("SENZA_AZIONI")], tendenza[tutti.index("SPARISCE")] = -0.6, -0.8
    if "T012" in tutti:
        tendenza[tutti.index("T012")] = -0.5                    # spesso fra i perdenti: si vede il numero di azioni prima e dopo
    z = (tendenza - tendenza.mean()) / tendenza.std()
    mercato = rng.normal(0.0004, 0.01, len(cal))
    t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in cal]).tz_localize("UTC")
    giorni = pd.Index(cal, dtype=object)

    def barre_finte(close: np.ndarray, fraz: np.ndarray) -> pd.DataFrame:
        apertura = np.concatenate([[close[0]], close[:-1]]) * (1 + rng.normal(0, 0.002, len(close)))
        return pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003, "low": np.minimum(apertura, close) * 0.997,
                             "close": close, "dividendo": 0.0, "frazionamento": fraz}, index=t)
    barre, rett = {}, {}
    for i, s in enumerate(tutti):
        r = (0.8 + 0.4 * rng.random()) * mercato + tendenza[i] / 252 + rng.normal(0, 0.012, len(cal)) + effetto * z[i] * dentro
        adj = (20 + 80 * rng.random()) * np.exp(np.cumsum(r))
        fraz = np.ones(len(cal))
        close = adj.copy()
        if s == "T005":
            k = pos[FRAZIONA_FINTO]
            fraz[k] = 2.0
            close[:k] = close[:k] * 2.0                         # prima del frazionamento il prezzo scambiato è il doppio
        df = barre_finte(close, fraz)
        x = pd.Series(adj, index=giorni)
        tieni = np.array([d <= SPARISCE_FINTO for d in cal]) if s == "SPARISCE" else np.ones(len(cal), dtype=bool)
        barre[s], rett[s] = df[tieni], x[tieni]
    if "T011" in barre:                                         # dal 20 marzo 2019 un'altra azienda, tre volte più cara, che scende
        k = pos[RIASSEGNA_FINTO]
        altra = 3 * float(rett["T011"].iloc[k - 1]) * np.exp(np.cumsum(mercato[k:] - 0.4 / 252 + rng.normal(0, 0.012, len(cal) - k)))
        adj = np.concatenate([rett["T011"].to_numpy()[:k], altra])
        barre["T011"], rett["T011"] = barre_finte(adj, np.ones(len(cal))), pd.Series(adj, index=giorni)
    if "T010" in barre:                                         # T010 fino al 2 aprile 2020, poi T010N (2:1); prima T010N era un'altra
        k = pos[CAMBIA_FINTO]
        a = rett["T010"].to_numpy()
        altra = 30 * np.exp(np.cumsum(mercato[:k] + rng.normal(0, 0.012, k)))
        close_n = np.concatenate([altra, a[k:] / 2])
        fraz_n = np.ones(len(cal))
        fraz_n[k] = 2.0
        barre["T010N"] = barre_finte(close_n, fraz_n)
        rett["T010N"] = pd.Series(np.concatenate([altra / 2, a[k:] / 2]), index=giorni)   # rettificate come `prepara_titolo`
        barre["T010"], rett["T010"] = barre["T010"].iloc[:k], rett["T010"].iloc[:k]
    if "T012" in barre:                                         # T012 fino al 26 febbraio 2018, poi la stessa azienda come T012N
        k = pos[INDIETRO_FINTO]
        barre["T012N"], rett["T012N"] = barre["T012"].iloc[k:], rett["T012"].iloc[k:]
        barre["T012"], rett["T012"] = barre["T012"].iloc[:k], rett["T012"].iloc[:k]
    spy_ch = 200 * np.exp(np.cumsum(mercato))
    spy_df = pd.DataFrame({"open": spy_ch, "high": spy_ch * 1.002, "low": spy_ch * 0.998, "close": spy_ch, "dividendo": 0.0,
                           "frazionamento": 1.0}, index=t)
    spy_rett = pd.Series(spy_ch, index=giorni)
    primi = [d for k, d in enumerate(cal) if k == 0 or cal[k - 1].month != d.month]
    codici, dichiarazioni = {}, {}
    for i, s in enumerate(nomi + ["SPARISCE"]):
        cik = 1000 if s == "T001" else 1000 + i
        codici[s] = sorted({(d, cik) for d in [date(2015, m, 2) for m in range(1, 13)] + primi if d <= FINO})
        if cik in dichiarazioni:
            continue
        base = 1e12 * (1 + 9 * rng.random())                  # tante: i prezzi finti dei perdenti scendono a pochi millesimi,
        righe = []                                              # e sotto 100 milioni di dollari un titolo sarebbe «senza»
        for q in pd.date_range("2015-03-31", "2024-12-31", freq="QE"):
            fine = q.date() + timedelta(days=30)
            n = base * (2.0 if (s == "T005" and fine >= FRAZIONA_FINTO) or (s == "T010" and fine >= CAMBIA_FINTO) else 1.0)
            righe.append((fine + timedelta(days=10), fine, n))
        righe.append((date(2025, 2, 10), date(2025, 1, 30), base * 50))        # dopo il 2024: non si usa mai
        dichiarazioni[cik] = sorted(righe)
    if "T010" in codici:
        codici["T010N"] = [(d, codici["T010"][0][1]) for d in primi if CAMBIA_FINTO <= d <= FINO]
    if "T012" in codici:                                        # T012 senza codici; T012N dal 2 aprile 2018 (dopo il cambio)
        codici["T012N"] = [x for x in codici.pop("T012") if x[0] >= CODICI_INDIETRO_FINTO]
    codici_sic = [2834, 3674, 7372, 6022, 4911, 3711]

    def prezzi(simboli: list[str]) -> tuple[dict, dict, list[str]]:
        dentro_ = [s for s in simboli if s in barre]
        return ({s: barre[s] for s in dentro_}, {s: rett[s] for s in dentro_},
                [f"{s} (FileNotFoundError)" for s in simboli if s not in barre])

    def settori(simboli: list[str]) -> dict[str, int | None]:
        return {s: codici_sic[int(s[1:]) % len(codici_sic)] if s in nomi else None for s in simboli}
    indietro = [("T012", "T012N", INDIETRO_FINTO)] if "T012" in barre else []
    return Fonti(fini, membri, prezzi, lambda: (spy_df, spy_rett), lambda: (codici, dichiarazioni), settori, lambda: list(cal),
                 cambi=[("T010", "T010N", CAMBIA_FINTO), *indietro], tagli={"T011": RIASSEGNA_FINTO}, indietro=indietro)


def tassi_dei_buoni(finta: bool = False) -> tuple[pd.Series, str]:
    """Il DTB3 di FRED (`dtb3` della prova 54) e la fonte; senza FRED, o se non copre il 2015-2024, ci si ferma: l'esame non si fa con i
    contanti a zero. Nella prova locale (`finta`) un DTB3 finto al 2% fisso, senza chiedere niente a FRED."""
    if finta:
        return (pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")]),
                "DTB3 finto al 2% fisso (FRED non interrogato)")
    try:
        t = dtb3()
        if t.empty or t.index.min() > date(2015, 10, 1) or t.index.max() < FINO - timedelta(days=10):
            raise ValueError(f"il DTB3 non copre il 2015-2024 (dal {t.index.min() if not t.empty else '—'} al "
                             f"{t.index.max() if not t.empty else '—'})")
    except Exception as e:                              # qualsiasi errore della rete o del file: ci si ferma
        raise SystemExit(f"prova 73 fermata: il tasso dei buoni del Tesoro (DTB3 di FRED) non è disponibile ({type(e).__name__}: "
                         f"{str(e)[:150]}). L'esame vuole i contanti al tasso e lo Sharpe oltre i contanti (METODO.md, sezione 4): non "
                         "si fa senza. Rilanciare il lavoro quando FRED risponde.") from e
    return t, f"DTB3 di FRED dal {t.index.min()} al {t.index.max()}"


# --- le decisioni ----------------------------------------------------------------------------------------------------------------------
def nei_giorni(barre: Mapping[str, pd.DataFrame], rett: Mapping[str, pd.Series], cal: Sequence[date]) -> tuple[dict, dict, int]:
    """Le barre e le chiusure rettificate solo nei giorni di borsa del calendario dello SPY `cal`: un giorno di un titolo che lo SPY
    non ha è un errore dei dati, e nel simulatore sposterebbe l'asta di τ−10. Con il numero delle righe tolte dal primo giorno dello SPY
    in poi (quelle di prima non servono a niente e non si contano)."""
    giorni, primo = set(cal), min(cal)
    tolte, b2, r2 = 0, {}, {}
    for s, df in barre.items():
        gg = controlli.date_ny(df.index) if len(df) else []
        dentro = np.array([d in giorni for d in gg], dtype=bool)
        tolte += sum(1 for d, x in zip(gg, dentro) if not x and d >= primo)
        b2[s] = df[dentro] if len(df) else df
    for s, x in rett.items():
        dentro = np.array([d in giorni for d in x.index], dtype=bool)
        tolte += sum(1 for d, y in zip(x.index, dentro) if not y and d >= primo)
        r2[s] = x[dentro]
    return b2, r2, tolte


def frazionamenti_di(df: pd.DataFrame) -> dict[date, float]:
    """Giorno di stacco → rapporto dei frazionamenti nelle barre (le colonne di `prepara_titolo`); i valori vuoti o 1 non contano."""
    if "frazionamento" not in df or not len(df):
        return {}
    return {d: float(r) for d, r in zip(controlli.date_ny(df.index), df["frazionamento"].to_numpy(float))
            if np.isfinite(r) and r > 0 and r != 1.0}


def dividendi_di(df: pd.DataFrame) -> dict[date, float]:
    """Giorno di stacco → dividendi nelle barre (le scissioni comprese, valutate da `prepara_titolo`); i valori vuoti o zero non contano."""
    if "dividendo" not in df or not len(df):
        return {}
    return {d: float(x) for d, x in zip(controlli.date_ny(df.index), df["dividendo"].to_numpy(float)) if np.isfinite(x) and x > 0}


def le_decisioni(f: Fonti) -> dict:
    """I piani di ogni mese con le fonti `f` (senza il simulatore), solo con i dati fino a τ−11 (la misura degli ordini con le chiusure
    di τ−10), e le letture che vengono da loro."""
    spy_b, spy_r = f.spy_barre()
    sb, sr_, tolte = senza_il_periodo_chiuso({SPY: spy_b}, {SPY: spy_r})
    spy_b, spy_rett = sb[SPY], sr_[SPY]
    cal = sorted(set(controlli.date_ny(spy_b.index)))
    controlla_fino(cal, "il calendario dello SPY")
    controlla_calendario(cal)
    letti = list(f.giorni())
    alp = sorted(d for d in letti if d <= FINO)
    tolte += len(letti) - len(alp)
    controlla_fino(alp, "il calendario di Alpaca")
    confronta_calendario(cal, alp)
    cal_pos = {d: k for k, d in enumerate(cal)}
    fin, corti = finestre_dei_mesi(cal)
    fini = [g for g in f.fini if g <= FINO]
    controlla_fino(fini, "la composizione dell'indice")
    membri_di = {x.mese: membri_al(x.entrata, fini, f.membri) for x in fin if x.mese >= PRIMA_FINESTRA}
    simboli = sorted(set().union(set(), *membri_di.values()) - {SPY})
    cambi = [(v, n, g) for v, n, g in f.cambi if g <= FINO]
    indietro = [(v, n, g) for v, n, g in f.indietro if g <= FINO]
    cambi += [x for x in indietro if (x[0], x[1]) not in {(v, n) for v, n, _ in cambi}]     # i cambi all'indietro sono cambi
    vecchi = [v for v in simboli_vecchi(simboli, cambi) if v not in set(simboli)]  # chiesti anche se mai nella composizione
    barre, rett, senza_tutti = f.prezzi(simboli + vecchi)
    nomi = set(simboli)
    senza = [x for x in senza_tutti if x.split(" (")[0] in nomi]
    vecchi_senza = [x for x in senza_tutti if x.split(" (")[0] not in nomi]
    barre, rett, t2 = senza_il_periodo_chiuso(barre, rett)
    tolte += t2
    barre, rett, fuori_calendario = nei_giorni(barre, rett, cal)
    codici, dichiarazioni = f.azioni()
    chiusure = {s: Chiusure.da(x) for s, x in rett.items()}
    spy_c = Chiusure.da(spy_rett)
    raw = {s: dict(zip(controlli.date_ny(df.index), df["close"].to_numpy(float))) for s, df in barre.items()}
    fraz = {s: frazionamenti_di(df) for s, df in barre.items()}
    divid = {s: dividendi_di(df) for s, df in barre.items()}
    stacchi = f.stacchi(sorted(v for v, _, _ in cambi if v in barre))
    controlla_fino([d for x in stacchi.values() for d, _, _ in x], "gli stacchi dei simboli vecchi")
    storie, giunte = storie_per_azienda(chiusure, raw, fraz, divid, cambi, stacchi, spy_c)
    dal_storia = {x.nuovo: x.prima for x in giunte}                 # la storia dell'azienda vale con τ−11 da J in poi
    tagliate = {x.nuovo for x in giunte if not x.unita}             # storie senza la parte del vecchio (anche per la regola del 15%)
    letto = {n: (v, dal_storia.get(n, g)) for v, n, g in indietro}  # con τ−11 prima di J il simbolo della composizione è il vecchio
    stessa = stessa_azienda(indietro, codici)
    raw[SPY] = dict(zip(controlli.date_ny(spy_b.index), spy_b["close"].to_numpy(float)))
    fraz[SPY] = frazionamenti_di(spy_b)
    settore = f.settori(sorted(set(simboli) | {v for v, _, _ in indietro}))
    for v, n, _ in indietro:                                        # il settore che manca a uno dei due simboli: quello dell'altro
        settore[v], settore[n] = settore.get(v) or settore.get(n), settore.get(n) or settore.get(v)
    piani: dict[str, dict] = {"conto": {}, "uguali": {}, "intera": {}}
    prezzi: dict[date, dict[str, float]] = {}
    mesi, posizioni = [], Counter()
    senza_barra_entrata = 0

    def prezzo_entrata(s: str, x: Finestra) -> float | None:
        p = raw.get(s, {}).get(x.entrata)
        return p * fraz.get(s, {}).get(x.entrata, 1.0) if p and np.isfinite(p) and p > 0 else None

    for x in fin:
        rec = {"mese": x.mese, "segnale": x.segnale, "entrata": x.entrata, "membri": 0, **dict.fromkeys(FUORI_TITOLI, 0),
               MOMENTO_CAMBIO: 0, MOMENTO_BUCO: 0, "con_momento": 0, "momenti": {}, "perdenti": [], "senza_azioni": [],
               "motivi_azioni": Counter(), "vincenti": 0, "vincenti_senza_azioni": 0, "letti": [], "di_oggi": [], "esito": "dentro"}
        mesi.append(rec)
        if x.mese < PRIMA_FINESTRA:
            rec["esito"] = PRIMA
            continue
        come = {s: simbolo_letto(s, x.segnale, letto) for s in membri_di[x.mese]}
        m = set(come.values())                                      # un'azienda scritta due volte (KORS e CPRI) conta una volta
        rec["letti"] = sorted((s, v) for s, v in come.items() if v != s)
        rec["membri"] = len(m)
        if not m:
            rec["esito"] = SENZA_COMPOSIZIONE
            continue
        mom = {}
        for s in sorted(m):
            c = chiusure.get(s)
            if c is None or not c.giorni:
                rec["senza prezzi"] += 1
                continue
            if x.segnale not in c.valori:
                rec["senza la chiusura di τ−11"] += 1
                if c.giorni[0] > x.segnale:                          # ha barre solo più avanti: il simbolo di oggi nella composizione
                    rec["di_oggi"].append(s)
                continue
            taglio = f.tagli.get(s)
            if taglio is not None and x.fine_m13 is not None and x.fine_m13 < taglio <= x.uscita:
                rec["senza il momento"] += 1                     # la finestra mescolerebbe due aziende
                rec[MOMENTO_CAMBIO] += 1
                continue
            cs = storie[s] if s in storie and x.segnale >= dal_storia[s] else c
            v, motivo = momento_e_motivo(cs, x.fine_m13, x.fine_m2, x.segnale)
            if v is not None:
                mom[s] = v
                continue
            rec["senza il momento"] += 1
            if cs is not c and s in tagliate and (x.fine_m13 is None or x.fine_m13 < cs.giorni[0]):
                rec[MOMENTO_CAMBIO] += 1
            elif motivo == "buco":
                rec[MOMENTO_BUCO] += 1
        rec["con_momento"], rec["momenti"] = len(mom), mom
        perdenti, vincenti = decili(mom)
        if not perdenti:
            rec["esito"] = POCHI
            continue
        motivi: dict[str, str] = {}
        cap, senza_az = capitalizzazioni(perdenti, x.segnale, m, raw, codici, dichiarazioni, fraz, motivi, stessa)
        cap_v, senza_v = capitalizzazioni(vincenti, x.segnale, m, raw, codici, dichiarazioni, fraz, stessa=stessa)
        rec.update(perdenti=perdenti, senza_azioni=senza_az, motivi_azioni=Counter(motivi.values()), vincenti=len(vincenti),
                   vincenti_senza_azioni=len(senza_v))
        if not cap:
            rec["esito"] = NESSUNO
            continue
        w = pesi_di(cap)
        piani["conto"][x.segnale] = {**{s: -QUOTA * v for s, v in w.items()}, SPY: QUOTA}
        piani["uguali"][x.segnale] = {**{s: -QUOTA / len(perdenti) for s in perdenti}, SPY: QUOTA}
        wv = pesi_di(cap_v)
        if wv:
            piani["intera"][x.segnale] = {**{s: QUOTA_INTERA * v for s, v in wv.items()}, **{s: -QUOTA_INTERA * v for s, v in w.items()}}
        voluti = set(piani["conto"][x.segnale]) | set(piani["uguali"][x.segnale]) | set(piani["intera"].get(x.segnale, {}))
        prezzi[x.segnale] = {s: p for s in sorted(voluti) if (p := prezzo_entrata(s, x)) is not None}
        senza_barra_entrata += sum(1 for s in w if s not in prezzi[x.segnale])
        rec.update(tratti_del_mese(x, w, chiusure, spy_c, cal_pos), pesi=w)
        n = giorni_fra(cal_pos, x.entrata, x.uscita)
        rec["a_uguali"] = differenza_bp(dict.fromkeys(perdenti, 1.0 / len(perdenti)), chiusure, spy_c, x.entrata, x.uscita, n)
        if wv:
            rec["intera"] = (media_pesata(wv, chiusure, x.entrata, x.uscita) - media_pesata(w, chiusure, x.entrata, x.uscita)) / n * PB
        posizioni.update(settore.get(s) // 100 if settore.get(s) else None for s in w)
    return {"cal": cal, "finestre": fin, "corti": corti, "simboli": len(simboli), "senza": senza, "tolte": tolte, "giorni": len(cal),
            "fuori_calendario": fuori_calendario, "giunte": giunte, "vecchi": vecchi, "vecchi_senza": vecchi_senza,
            "tagli": dict(f.tagli), "indietro": indietro, "mesi": mesi, "piani": piani, "prezzi": prezzi, "uscite": {x.decisione_uscita for x in fin},
            "posizioni": posizioni, "senza_barra_entrata": senza_barra_entrata, "barre": {**barre, SPY: spy_b}, "rett": rett,
            "spy_rett": spy_rett}


# --- il conto ---------------------------------------------------------------------------------------------------------------------------
def dal_conto(v: pd.Series) -> pd.Series:
    """Il valore del conto dal primo giorno di borsa del 2016 (il conto parte alla chiusura del 31 dicembre 2015)."""
    return v[[d >= CONTO_DAL for d in v.index]]


def cassa_dal_conto(cassa: Mapping[date, float]) -> dict[date, float]:
    """La parte in contanti dei giorni dal primo del 2016: il primo giorno della serie non ha una chiusura prima nella serie, quindi
    niente interessi (e `oltre_i_contanti` non toglie niente): il suo guadagno oltre i contanti è zero anche se il simulatore comincia
    nel novembre 2015."""
    return {d: x for d, x in cassa.items() if d >= CONTO_DAL}


def spy_dell_esame(spy_rett: pd.Series, cal: Sequence[date], giorni: Sequence[date]) -> pd.Series:
    """I rendimenti dello SPY rettificato (`spy_rett`, l'archivio del calendario) dalla chiusura del giorno di borsa del calendario `cal`
    prima del primo dei `giorni` (la serie della strategia) fino all'ultimo: gli stessi giorni della serie, il primo compreso. Se il
    calendario non ha un giorno prima, o i giorni non sono gli stessi, ci si ferma."""
    giorni = list(giorni)
    k = bisect.bisect_left(list(cal), giorni[0])
    if k == 0:
        raise SystemExit(f"prova 73 fermata: lo SPY non ha la chiusura prima del {giorni[0]}, il primo giorno della serie")
    x = spy_rett[(spy_rett.index >= cal[k - 1]) & (spy_rett.index <= giorni[-1])]
    r = (x / x.shift(1) - 1).iloc[1:]
    if list(r.index) != giorni or not np.isfinite(r.to_numpy(float)).all():
        raise SystemExit(f"prova 73 fermata: i giorni dello SPY dell'esame ({len(r)}) non sono quelli della serie ({len(giorni)})")
    return r


def scarti_del_conto() -> dict[str, float]:
    """Gli scarti misurati (mediane, in proporzione): quelli di `dati/ESITO_CONTROLLI_UNIVERSO.md` e, per i simboli che quella tabella
    non ha, quelli di `dati/ESITO_CONTROLLI.md` (lo SPY, 0,37 punti base; precisazioni dell'8 dicembre: «scarto misurato dove c'è»). Così
    lo SPY paga metà della sua mediana più 0,5 di slittamento (`p011.costi_per`), come le prove 15, 16 e 25, non i 5 + 2 punti base dei
    titoli non misurati."""
    return {**scarti_misurati(ESITO_SCARTI_ALTRI), **scarti_misurati(ESITO_SCARTI)}


def conto(d: dict, piano: str, varianti: Sequence[tuple[str, Callable]], tassi: pd.Series, frazionarie: bool = False) -> dict:
    """Il conto di un `piano` di `le_decisioni` con le `varianti` di costo: il simulatore con le barre `all_asta`, il prestito e
    l'ultima sera (`p070.con_la_fine`), la parte in contanti (`con_la_cassa`), la chiusura del 31 dicembre con i costi d'uscita; le serie
    dal primo giorno del 2016 con i contanti a zero (`zero`) e al tasso dei buoni (`g`, i contanti dal primo giorno del 2016:
    `cassa_dal_conto`)."""
    piani = d["piani"][piano]
    usati = sorted(set().union(*[set(p) for p in piani.values()]))
    b = {s: all_asta(d["barre"][s]) for s in usati if s in d["barre"]}
    base = costi_per(sorted(b), scarti_del_conto(), 1)
    base = {s: replace(cc, prestito_annuo=PRESTITO) for s, cc in base.items()}
    simula = con_la_cassa(con_la_fine(simula_conto))
    out, uscita = {}, {}
    for nome, fn in varianti:
        costi = {s: fn(base[s]) for s in b}
        out[nome] = simula(b, strategia_all_asta(piani, d["prezzi"], d["uscite"], frazionarie), costi, capitale=CAPITALE,
                           liquida_dopo=LIQUIDA_DOPO, leva_massima=LEVA_PER_IL_CAMBIO, frazionarie=frazionarie)
        uscita[nome] = chiudi_alla_fine(out[nome], costi)
        controlla_fino(out[nome].valore.index, f"il conto «{piano}»")
    zero = {k: rendimenti(dal_conto(v.valore)) for k, v in out.items()}
    g = {k: con_i_contanti(zero[k], cassa_dal_conto(out[k].cassa), tassi) for k in zero}
    return {"out": out, "uscita": uscita, "zero": zero, "g": g,
            "prestito": {k: float(sum(v.prestito.values())) for k, v in out.items()}}


def calcola(finta: bool = False) -> dict:
    tassi, fonte_tassi = tassi_dei_buoni(finta)          # prima dei prezzi: senza FRED ci si ferma subito
    tassi_prova = tassi[[x < CHIUSO_DAL for x in tassi.index]]
    controlla_fino(tassi_prova.index, "il DTB3 della prova")
    f = fonti_finte() if finta else fonti_vere()
    return {**calcola_con(f, tassi_prova), "tassi": tassi, "tassi_prova": tassi_prova, "fonte_tassi": fonte_tassi}


def calcola_con(f: Fonti, tassi: pd.Series) -> dict:
    """Il conto con le fonti `f` e il DTB3 `tassi` (già senza il periodo chiuso): l'esame, le letture accanto, le frazioni."""
    controlla_fino(tassi.index, "il DTB3")
    d = le_decisioni(f)
    if not d["piani"]["conto"]:
        return {**d, "g": None}
    c = conto(d, "conto", VARIANTI, tassi)
    g = c["g"]
    spy_g = spy_dell_esame(d["spy_rett"], d["cal"], g["costi"].index)
    controlla_fino(spy_g.index, "lo SPY")
    letture = {"uguali": conto(d, "uguali", VARIANTI[:1], tassi)}
    if d["piani"]["intera"]:
        letture["intera"] = conto(d, "intera", VARIANTI[:1], tassi)
    fr = conto(d, "conto", VARIANTI[:2], tassi, frazionarie=True)
    return {**d, **c, "spy": spy_g, "fine": c["out"]["costi"].valore.index[-1], "letture": letture, "frazioni": fr,
            "arrotondamento": arrotondamento(d["piani"]["conto"], d["prezzi"], c["out"]["costi"].valore),
            "cond6": condizione_6(d["mesi"])}


# --- i risultati ---------------------------------------------------------------------------------------------------------------------
def bp_t(x: np.ndarray) -> str:
    x = np.asarray(x, dtype=float)
    if not len(x):
        return "nessun mese"
    return f"{x.mean():+.2f} punti base al giorno (t {t_di(x):.2f}, {len(x)} mesi)"


def nome_mese(m: tuple[int, int]) -> str:
    return f"{m[0]}-{m[1]:02d}"


def righe_dei_cambi(c: dict) -> list[str]:
    """I cambi di simbolo (il momento per azienda): le giunte con il loro guadagno del giorno del cambio, i simboli passati a un'altra
    azienda, e i «senza il momento» per cambio di simbolo e per un buco."""
    giunte = c.get("giunte", [])
    usate = [x for x in giunte if x.unita]
    tagliate = [x for x in giunte if x.ritorno is None]
    scartate = [x for x in giunte if x.fuori]
    mesi = [m for m in c["mesi"] if m["esito"] != PRIMA]
    n_cambio, n_buco = sum(m[MOMENTO_CAMBIO] for m in mesi), sum(m[MOMENTO_BUCO] for m in mesi)
    spy = lambda x: f"{x.spy:+.1%}" if x.spy is not None else "—"
    letti: dict[tuple[str, str], list[tuple[int, int]]] = {}
    for m in mesi:
        for s, v in m.get("letti", []):
            letti.setdefault((v, s), []).append(m["mese"])
    di_oggi: dict[str, list[tuple[int, int]]] = {}
    for m in mesi:
        for s in m.get("di_oggi", []):
            di_oggi.setdefault(s, []).append(m["mese"])
    return [
        (f"* **Il momento per azienda**: {len(giunte)} cambi di simbolo con il simbolo nuovo nei prezzi; uniti al vecchio {len(usate)}, "
         "con il guadagno da chiusura a chiusura del giorno del cambio e, fra parentesi, quello dello SPY negli stessi giorni (da leggere: "
         "oltre il 15% di differenza la regola scarta la parte del vecchio): "
         + (", ".join(f"{x.vecchio}→{x.nuovo} {x.ultima}→{x.prima} {x.ritorno:+.1%} ({spy(x)})" for x in usate) or "nessuno")
         + f". Senza la parte del vecchio (la storia comincia con il nuovo) {len(tagliate)}"
         + (" (" + ", ".join(f"{x.vecchio}→{x.nuovo} dal {x.prima}" for x in tagliate) + ")" if tagliate else "")
         + f". Simboli vecchi chiesti per le storie {len(c.get('vecchi', []))}, senza prezzi {len(c.get('vecchi_senza', []))}"
         + (f" ({', '.join(c['vecchi_senza'][:10])})" if c.get("vecchi_senza") else "") + "."),
        (f"* **Giunte scartate dalla regola del 15%** (il guadagno del giorno del cambio lontano da quello dello SPY più del 15%: la storia "
         f"comincia con il nuovo) {len(scartate)}"
         + (": " + ", ".join(f"{x.vecchio}→{x.nuovo} {x.ultima}→{x.prima} {x.ritorno:+.1%} contro lo SPY {spy(x)}" for x in scartate)
            if scartate else "") + "."),
        (f"* **I cambi all'indietro della composizione** (il simbolo della composizione letto con quello vecchio nelle finestre con τ−11 "
         f"prima del cambio): {len(c.get('indietro', []))} coppie; titoli-mese letti con il vecchio {sum(map(len, letti.values()))}"
         + (": " + ", ".join(f"{v} per {s} {len(g)} (dal {nome_mese(min(g))} al {nome_mese(max(g))})" for (v, s), g in sorted(letti.items()))
            if letti else "") + "."),
        (f"* **Simbolo di oggi nella composizione** (membri senza la barra di τ−11 che hanno barre solo più avanti, contati fra i «senza la "
         f"chiusura di τ−11»): {sum(map(len, di_oggi.values()))} titoli-mese"
         + (": " + ", ".join(f"{s} {len(g)} (dal {nome_mese(min(g))} al {nome_mese(max(g))})" for s, g in sorted(di_oggi.items()))
            if di_oggi else "") + "."),
        ("* **I simboli passati a un'altra azienda** (le finestre che mescolerebbero due aziende restano senza il momento): "
         + (", ".join(f"{s} dal {g}" for s, g in sorted(c.get("tagli", {}).items())) or "nessuno") + "."),
        (f"* **Senza il momento per cambio di simbolo** {n_cambio} titoli-mese in tutto; **per un buco di più di 7 giorni** fra due barre "
         f"da m−13 a m−2 {n_buco} titoli-mese."),
    ]


def righe_dei_dati(c: dict) -> list[str]:
    """Le righe sui dati, che si scrivono anche se nessun mese ha le posizioni."""
    mesi = c["mesi"]
    esiti = Counter(m["esito"] for m in mesi)
    esiti[CORTO] = len(c["corti"])
    dentro = [m for m in mesi if m["esito"] == "dentro"]
    fuori = [m["mese"] for m in mesi if m["esito"] not in ("dentro", PRIMA)] + list(c["corti"])
    contati = [m for m in mesi if m["esito"] != PRIMA]
    cont = pd.DataFrame([(m["mese"][0], m["membri"], *(m[k] for k in FUORI_TITOLI), m[MOMENTO_CAMBIO], m[MOMENTO_BUCO],
                          m["con_momento"]) for m in contati],
                        columns=["anno", "membri", *FUORI_TITOLI, "cambio", "buco", "con"])
    per = cont.groupby("anno").mean()
    molti = [m for m in dentro if m["perdenti"] and len(m["senza_azioni"]) > SOGLIA_SENZA_AZIONI * len(m["perdenti"])]
    np_ = np.array([len(m["perdenti"]) for m in dentro], dtype=float)
    ns = np.array([len(m["senza_azioni"]) for m in dentro], dtype=float)
    chi = Counter(s for m in dentro for s in m["senza_azioni"]).most_common(8)
    motivi = sum((m["motivi_azioni"] for m in dentro), Counter())
    elenco = ", ".join(nome_mese(m) for m in sorted(fuori)[:16]) + ("…" if len(fuori) > 16 else "")
    return [
        (f"* Mesi da gennaio 2016 a dicembre 2024 nel calendario dello SPY: {len(mesi) + len(c['corti'])}; **con le posizioni "
         f"{len(dentro)}**" + (f" (dal {nome_mese(dentro[0]['mese'])} al {nome_mese(dentro[-1]['mese'])})" if dentro else "")
         + "; fuori, per motivo: " + "; ".join(f"{k} {esiti.get(k, 0)}" for k in FUORI_MESI)
         + (f"; gli altri mesi fuori: {elenco}" if fuori else "") + "."),
        (f"* Giorni di borsa (con la chiusura dello SPY, gli stessi del calendario di Alpaca) {c['giorni']}, dal {c['cal'][0]}; membri "
         f"dell'indice nei mesi dal febbraio 2017 {c['simboli']}, senza prezzi {len(c['senza'])}"
         + (f" ({', '.join(c['senza'][:10])}{'…' if len(c['senza']) > 10 else ''})" if c["senza"] else "")
         + f". **Righe del periodo chiuso tolte appena lette** (barre, chiusure e giorni dal 1° gennaio 2025): {c['tolte']}. Righe dei "
         f"titoli in giorni senza la chiusura dello SPY (tolte): {c['fuori_calendario']}."),
        "* **I membri, per anno** (media per mese, dal febbraio 2017): " + "; ".join(
            f"{y}: membri {x.membri:.0f}, senza prezzi {x['senza prezzi']:.1f}, senza la chiusura di τ−11 "
            f"{x['senza la chiusura di τ−11']:.1f}, senza il momento {x['senza il momento']:.1f} (per cambio di simbolo {x.cambio:.1f}, "
            f"per un buco {x.buco:.1f}), con il momento {x.con:.0f}"
            for y, x in per.iterrows()) + ".",
        *righe_dei_cambi(c),
        (f"* **I perdenti per mese**: {np_.mean():.1f} in media (da {np_.min():.0f} a {np_.max():.0f}); **senza il numero di azioni** "
         f"{ns.sum():.0f} in tutto, {ns.mean():.1f} al mese (al massimo {ns.max():.0f}); per motivo: "
         + "; ".join(f"{k} {motivi.get(k, 0)}" for k in MOTIVI_AZIONI)
         + " (dichiarazione: data di riferimento entro 400 giorni da τ−11; minimo: 1 milione di azioni e 100 milioni di dollari); i più "
         "frequenti: " + (", ".join(f"{s} {n}" for s, n in chi) or "nessuno") + f". Mesi con più del {SOGLIA_SENZA_AZIONI:.0%} dei "
         f"perdenti senza il numero di azioni (fatti lo stesso con gli altri, come scritto): {len(molti)}"
         + (" (" + ", ".join(nome_mese(m["mese"]) for m in molti[:20]) + ")" if molti else "") + "."
         if dentro else "* **I perdenti per mese**: nessun mese."),
        (f"* Perdenti con il numero di azioni ma senza la barra di τ−10 (non venduti): {c['senza_barra_entrata']}."),
    ]


def righe_condizione_6(c: dict) -> list[str]:
    k = c["cond6"]
    a, b = k["a"], k["b"]
    diff = a - b if len(a) else np.array([])
    return [
        (f"* **Condizione 6** (i perdenti meno lo SPY, prima dei costi): (a) nella finestra da τ−10 a τ−4 **{bp_t(a)}**; (b) dal 4° "
         f"all'8° giorno di borsa del mese, pesi riportati al 4° giorno, **{bp_t(b)}**; (a) meno (b) {bp_t(diff)}. **(a) "
         f"{'più bassa' if k['passa'] else 'non più bassa'} di (b): {'vera' if k['passa'] else 'falsa'}**."),
        (f"* Da leggere: (b) con i pesi del conto tali e quali (quelli di τ−11, che contengono il guadagno dei giorni 5-8) "
         f"{bp_t(k['b_lettera'])}; con quella (a) {'più bassa' if k['passa_lettera'] else 'non più bassa'}. Il resto del mese (da τ del "
         f"mese prima a τ−10 e da τ−4 a τ) {bp_t(k['resto'])}."),
    ]


def righe_letture(c: dict, e: dict) -> list[str]:
    """La stessa regola a pesi uguali e la forma intera dello studio, con i costi, accanto al conto dell'esame."""
    k, tassi, spo = c["cond6"], c["tassi_prova"], e["spy_o"]
    out = []
    for nome, titolo, finestra in (("uguali", "**A pesi uguali** (gli stessi perdenti, tutti; 95% venduto, SPY al 95%)",
                                    f"i perdenti meno lo SPY nella finestra, a pesi uguali, prima dei costi, {bp_t(k['a_uguali'])}"),
                                   ("intera", ("**La forma intera dello studio** (vincenti comprati e perdenti venduti, 47,5% per "
                                               "lato, per capitalizzazione)"),
                                    f"i vincenti meno i perdenti nella finestra, prima dei costi, {bp_t(k['intera'])}")):
        x = c["letture"].get(nome)
        if x is None:
            out.append(f"* {titolo}: nessun mese.")
            continue
        g = x["g"]["costi"]
        go = oltre_i_contanti(g, tassi)
        ab = confronti.alfa_beta(go, spo)
        out.append(f"* {titolo}, con i costi: Sharpe oltre i contanti **{sr(go):.2f}** (il conto dell'esame {sr(e['go']['costi']):.2f}); "
                   f"guadagno totale {tot(g):+.1%}, perdita massima {dd(g):.1%}; alfa {ab['alfa_anno']:+.2%} l'anno (t "
                   f"{ab['t_alfa']:.2f}), beta {ab['beta']:.2f}; {finestra}.")
    return out


def righe_degli_anni(c: dict, e: dict) -> list[str]:
    gc, sp, go, spo = c["g"]["costi"], c["spy"], e["go"]["costi"], e["spy_o"]
    anni, anni_spy = per_anno(gc), per_anno(sp)
    a = pd.Series({m["mese"]: m.get("a", np.nan) for m in c["mesi"] if m["esito"] == "dentro"}, dtype=float)
    a_anno = a.groupby([m[0] for m in a.index]).mean() if len(a) else pd.Series(dtype=float)
    out = [("| Anno | La strategia (costi, contanti al tasso) | Tenere lo SPY | I perdenti meno lo SPY nella finestra (punti base al "
            "giorno, prima dei costi) |"), "|---|---|---|---|"]
    for y in anni.index:
        x = a_anno.get(y, float("nan"))
        out.append(f"| {y} | {anni[y]:+.1%} | {anni_spy.get(y, float('nan')):+.1%} | {f'{x:+.1f}' if np.isfinite(x) else '—'} |")
    out.append("")
    nell = lambda x, y: x[[d.year == y for d in x.index]]
    for y in ANNI_A_PARTE:
        x, s, xo, so = nell(gc, y), nell(sp, y), nell(go, y), nell(spo, y)
        if not len(x):
            continue
        out.append(f"* **Il {y} a parte**: la strategia {tot(x):+.1%} (Sharpe oltre i contanti {sr(xo):.2f}, perdita massima "
                   f"{dd(x):.1%}); lo SPY {tot(s):+.1%} ({sr(so):.2f}, {dd(s):.1%}).")
    fuori = lambda x: x[[d.year not in ANNI_A_PARTE for d in x.index]]
    out.append(f"* **Senza il 2020 e il 2022**: Sharpe oltre i contanti con i costi {sr(fuori(go)):.2f}, lo SPY {sr(fuori(spo)):.2f}.")
    return out


def righe_settori(c: dict) -> str:
    n = sum(c["posizioni"].values())
    if not n:
        return "* **I settori più presenti fra i perdenti**: nessuno."
    piu = c["posizioni"].most_common(6)
    return ("* **I settori più presenti fra i perdenti** (gruppo SIC a due cifre, quota delle posizioni di tutti i mesi; la composizione "
            "storica non ha i settori): " + ", ".join(f"{nome_sic(k)} {v / n:.0%}" for k, v in piu) + ".")


def righe_frazioni(c: dict, e: dict) -> list[str]:
    arr, ef = c["arrotondamento"], e.get("frazioni")
    out = [(f"* **Le azioni intere**: ogni mese restano a zero azioni in mediana {np.nanmedian(arr[:, 0]):.0f} perdenti (al massimo "
            f"{np.nanmax(arr[:, 0]):.0f}); il peso vero mediano dei venduti è {np.nanmedian(arr[:, 1]):.1%} (voluto {QUOTA:.0%}).")]
    if ef is None:
        return out
    go, gf, spo = e["go"], ef["go"], e["spy_o"]
    fr = c["frazioni"]["out"]["costi"]
    out.append(
        f"* **L'esame con le frazioni di azione** (sola lettura, non cambia l'esito; {len(fr.esecuzioni)} ordini, rifiutati "
        f"{fr.rifiutati}): Sharpe oltre i contanti con i costi {sr(gf['costi']):.2f} (con le azioni intere {sr(go['costi']):.2f}, lo SPY "
        f"{sr(spo):.2f}); corretto {ef['ast']['sharpe_corretto']:.2f} ({e['ast']['sharpe_corretto']:.2f}); costi doppi "
        f"{sr(gf['costi doppi']):.2f} ({sr(go['costi doppi']):.2f}); trimestri {ef['quota']:.0%} ({e['quota']:.0%}); guadagno totale "
        f"con i costi {tot(c['frazioni']['g']['costi']):+.1%} ({tot(c['g']['costi']):+.1%}) → **{esito(ef['passa'])}**.")
    return out


def righe_costi_spy(r) -> str:
    """Lo scarto dello SPY nel conto: quello misurato (`scarti_del_conto`) e quanto ha pagato lo SPY di scarto e slittamento."""
    s = scarti_del_conto().get(SPY)
    e = r.esecuzioni[r.esecuzioni["simbolo"] == SPY] if len(r.esecuzioni) else r.esecuzioni
    pagato = float(e["scarto"].sum()) if len(e) else 0.0
    if s is None:
        return "**Lo SPY senza lo scarto misurato** (5 + 2 punti base per ordine): da controllare le tabelle degli scarti."
    return (f"**Lo SPY con lo scarto misurato** ({s * PB:.2f} punti base di mediana, `dati/ESITO_CONTROLLI.md`): metà, "
            f"{s / 2 * PB:.3f} punti base, più 0,5 di slittamento per ordine; scarto e slittamento pagati sullo SPY {pagato:,.0f} dollari "
            f"in {len(e)} ordini.")


def esito_miscela(mi: dict, c: dict) -> bool:
    """La miscela entra solo se sono vere le cinque condizioni di `esame_miscela` e la condizione 6."""
    return bool(mi["entra"]) and bool(c["cond6"]["passa"])


def risultati(c: dict, e: dict, mi: dict, tutte: Mapping[str, pd.Series]) -> list[str]:
    g, r = c["g"], c["out"]["costi"]
    gc = g["costi"]
    a, b = gc.index.min(), gc.index.max()
    cassa = pd.Series(r.cassa, dtype=float).reindex(gc.index)
    costo_tutto = float(c["out"]["senza costi"].valore.iloc[-1] - r.valore.iloc[-1])
    entra = esito_miscela(mi, c)
    dentro = sum(1 for m in c["mesi"] if m["esito"] == "dentro")
    return [
        "# Prova 73 — risultati", "",
        (f"Calcolato da `python -m stock.prove.p073` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
         f"`P073_perdenti_a_fine_mese.md` (committate prima). Il conto dal {a} al {b}, con le posizioni in {dentro} finestre. La "
         f"composizione dell'S&P 500, i prezzi di Alpaca con il simbolo di allora, le azioni in circolazione della SEC, {c['fonte_tassi']} "
         f"(i contanti del conto al tasso; per questa prova solo fino al 31 dicembre 2024). **Ogni Sharpe, il t, i trimestri e "
         f"l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: {len(tutte)} serie, tutte oltre i "
         "contanti."), "",
        "**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):", "", *AMBIGUITA, "",
        "## I dati", "", *righe_dei_dati(c),
        (f"* Ordini eseguiti {len(r.esecuzioni)}; senza barra {r.senza_barra}; rifiutati per il limite di margine {r.rifiutati}; chiusi "
         f"all'ultimo prezzo perché spariti dal listino {len(r.liquidati)}"
         + (f" ({', '.join(sorted(set(r.liquidati))[:10])})" if r.liquidati else "")
         + f"; uscite rimandate {r.uscite_rimandate}; rimasti in mano {', '.join(r.bloccati) or 'nessuno'}. Chiusura di tutto il "
         f"{c['fine']}."), "",
        "## L'esame da sola", "", *tabella(c, e), "", *confronti.righe(e["go"]["costi"], e["spy_o"]), "",
        "## Per entrare nella miscela", "",
        (f"Giorni in comune con la miscela della prova 25 dal {mi['comuni'].min()} al {mi['comuni'].max()} ({len(mi['comuni'])}), tutto "
         f"oltre i contanti: Sharpe della parte {mi['sr_parte']:.2f}, con i costi doppi {mi['sr_parte2']:.2f}; correlazione con la "
         f"miscela **{mi['corr']:.2f}** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **{mi['sr_nuova']:.2f}** contro "
         f"{mi['sr_miscela']:.2f} della miscela e {mi['sr_spy']:.2f} del tenere lo SPY; **t dello Sharpe della parte {mi['t_parte']:.2f}, "
         f"senza marzo 2020 {mi['t_senza']:.2f}** (soglia 1,3 tutti e due); **miscela nuova più alta nel {mi['vinte']:.0%} dei "
         f"campionamenti** (2000 a blocchi di 20 giorni, soglia 80%); le prime cinque condizioni "
         f"{'tutte vere' if mi['entra'] else 'non tutte vere'}."), "",
        *righe_condizione_6(c), "",
        f"**Esito della miscela: {'entra (prima il revisore)' if entra else 'non entra'}**", "",
        "## Da leggere accanto (non cambiano l'esito)", "",
        *righe_letture(c, e), "",
        *righe_degli_anni(c, e),
        righe_settori(c),
        (f"* **I costi pagati**: commissioni {r.commissioni:,.0f} dollari, scarto e slittamento {r.costo_scarto:,.0f}, prestito dei venduti "
         f"{c['prestito']['costi']:,.0f} (con i costi doppi {c['prestito']['costi doppi']:,.0f}), chiusura del {c['fine']} "
         f"{c['uscita']['costi']:,.0f}; in tutto il conto con i costi finisce {costo_tutto:,.0f} dollari sotto quello senza costi "
         f"(capitale {CAPITALE:,.0f}; cifre con i contanti a zero, come nel simulatore). " + righe_costi_spy(r)),
        (f"* **I contanti al tasso dei buoni del Tesoro**: contanti in media il {cassa.mean():.0%} del conto (nella finestra la vendita "
         f"allo scoperto paga lo SPY); guadagno totale con i costi {tot(gc):+.1%} contro {tot(c['zero']['costi']):+.1%} con i contanti a "
         "zero."),
        *righe_frazioni(c, e), "",
        "## Esito", "",
        f"* **Da sola: {esito(e['passa'])}.**",
        (f"* **Per entrare nella miscela: {'entra (prima il revisore)' if entra else 'non entra'}** (le cinque condizioni "
         f"{'vere' if mi['entra'] else 'non tutte vere'}; la condizione 6 {'vera' if c['cond6']['passa'] else 'falsa'})."),
        *([f"* Con le frazioni di azione (sola lettura, non cambia l'esito): {esito(e['frazioni']['passa'])}."] if e.get("frazioni")
          else []), "",
        ("Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: è la "
         "prima apertura della famiglia «il momento dei titoli» (la prova 13 non l'ha aperto). Nel conto: 2 prove (la strategia e la "
         "miscela)."),
    ]


def main(finta: bool = False):
    c = calcola(finta)
    if c["g"] is None:
        testo = ["# Prova 73 — risultati", "",
                 (f"Calcolato da `python -m stock.prove.p073` il {datetime.now(UTC):%Y-%m-%d %H:%M} UTC con le regole di "
                  f"`P073_perdenti_a_fine_mese.md` (committate prima). **Nessun mese con le posizioni: niente da esaminare** (da "
                  "controllare i prezzi, la composizione e le azioni in circolazione)."), "",
                 "**Le ambiguità chiuse così**:", "", *AMBIGUITA, "", *righe_dei_dati(c)]
        if not finta:
            RISULTATI.write_text("\n".join(testo) + "\n")
        print("\n".join(x[:300] for x in testo[2:3]))
        return
    g, tassi_tutti, tassi = c["g"], c["tassi"], c["tassi_prova"]
    gc = g["costi"]
    tutte = carica_serie()
    miscela = tutte["P025_miscela"]
    comuni = miscela.index.intersection(gc.index)
    if finta:                                                  # nella prova locale niente si scrive: le due serie in memoria
        tutte[NOME], tutte[NOME_MISCELA] = gc, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni]
    else:
        salva_serie(NOME, gc)
        salva_serie(NOME_MISCELA, 0.75 * miscela.loc[comuni] + 0.25 * gc.loc[comuni])
        tutte = carica_serie()
    e, mi, _ = esami(c, tutte, tassi_tutti, tassi)
    testo = risultati(c, e, mi, tutte)                         # anche nella prova locale: così si prova tutto il testo
    k = c["cond6"]
    riassunto = [
        (f"Sharpe oltre i contanti con i costi {sr(e['go']['costi']):.2f} contro {sr(e['spy_o']):.2f} dello SPY; corretto "
         f"{e['ast']['sharpe_corretto']:.2f}; costi doppi {sr(e['go']['costi doppi']):.2f}; trimestri {e['quota']:.0%} → "
         f"{esito(e['passa'])}"),
        (f"miscela: corr {mi['corr']:.2f}, nuova {mi['sr_nuova']:.2f} contro {mi['sr_miscela']:.2f}, t {mi['t_parte']:.2f}/"
         f"{mi['t_senza']:.2f}, campionamenti {mi['vinte']:.0%}; condizione 6: (a) {k['a'].mean() if len(k['a']) else float('nan'):+.2f} "
         f"contro (b) {k['b'].mean() if len(k['b']) else float('nan'):+.2f} punti base al giorno → "
         f"{'entra' if esito_miscela(mi, c) else 'non entra'}"),
        f"con le frazioni (sola lettura): Sharpe {sr(e['frazioni']['go']['costi']):.2f} → {esito(e['frazioni']['passa'])}"]
    if finta:
        r = c["out"]["costi"]
        print(f"PROVA LOCALE con dati finti, senza rete (FRED e Alpaca non interrogati; {c['fonte_tassi']}): non è il risultato, nessun "
              "file scritto.")
        print(f"mesi con le posizioni {sum(1 for m in c['mesi'] if m['esito'] == 'dentro')} su {len(c['mesi'])}; senza prezzi "
              f"{len(c['senza'])}; righe del periodo chiuso tolte {c['tolte']}; dal {gc.index.min()} al {gc.index.max()}")
        print("\n".join(riassunto))
        print(f"ordini {len(r.esecuzioni)}, rifiutati {r.rifiutati}, liquidati {len(r.liquidati)}, commissioni {r.commissioni:,.0f}, "
              f"prestito {c['prestito']['costi']:,.0f}, chiusura finale {c['uscita']['costi']:,.0f}; testo dei risultati {len(testo)} "
              "righe (non scritto)")
        return
    RISULTATI.write_text("\n".join(testo) + "\n")
    print("\n".join([*riassunto, f"risultati in {RISULTATI.name}"]))


if __name__ == "__main__":
    main(finta="--finta" in sys.argv)
