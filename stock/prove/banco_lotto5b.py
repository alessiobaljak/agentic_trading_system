"""Il banco di prova, lotto 5b: i segnali di sei idee della coda che usano solo dati gratuiti senza la SEC, con le schede
`banco/SCHEDA_Ixxx.md` committate prima di qualsiasi calcolo (`BANCO.md`). Importato, il file registra le idee in `banco.SEGNALI`;
`python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I93 --finta     # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I93             # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I93)

**Registrate** (forma D, rotazione fra fondi): I93 (la pressione degli speculatori nei future, dai rapporti della CFTC: i 7 fondi con la
media di 52 settimane più alta, standardizzata dentro la sua classe), I106 (i flussi dei fondi a leva di ProShares, indice per indice:
i 2 indici su cui gli scommettitori sono più pessimisti), I107 (gli stessi flussi su 34 sottostanti di tutte le classi, i 23 dell'elenco
della scheda, i 9 della sua precisazione dell'8 dicembre 2026 e i 2 chiusi dopo il 2016 della decisione del 10 dicembre: i 6 più
pessimisti; con il primo allargamento della forma D, `k`
«variabile», per la regola della scheda «un sottostante entra solo nei mesi in cui tutti e due i suoi fondi hanno i dati»).

**Non registrate** (`NON_REGISTRATE`, con l'allargamento del banco che serve): I98 (la forma D con il passo settimanale), I130 (la forma
D con i fondi senza il segnale fuori dalla scelta e un fondo fermato che vale zero), I137 (un fondo venduto allo scoperto per un'ora e
mezza dentro la seduta). Per la I98 il segnale c'è già (`q_di_chi_si_copre`, `rapporto_della_settimana`, con i test); per la I130 la
variazione dell'indicatore nell'ultima edizione (`variazione_del_cli`) e per la I137 la finestra intorno al dato (`finestra_del_dato`),
con i test: manca la forma (e, per queste due, i punti sui dati scritti in `NON_REGISTRATE`).

I dati in più, con la data in cui sono pubblici nell'indice e **senza niente dopo il 31 dicembre 2024** (tolto appena letto, poi di nuovo
dal banco): i rapporti della CFTC (`stock/dati/cftc.py`, caricatore nuovo) e i file storici di ProShares (`stock/dati/proshares_storico.py`,
caricatore nuovo accanto a `proshares.py`), con la cache fuori dal repository. Con `--finta` tutto è finto e non chiede niente alla rete.
I punti che le schede lasciano aperti, chiusi prima di qualsiasi calcolo: `AMBIGUITA`; quello che il calcolo conta (`CONTATI`) si scrive
nei risultati, accanto alle ambiguità. Le fonti controllate l'8 dicembre 2026 (con richieste leggere, niente salvato nel repository):
`VERIFICHE`.
"""
from __future__ import annotations

import math
import zlib
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from typing import Any

import numpy as np
import pandas as pd

from stock.dati import cftc, proshares_storico
from stock.prove import banco
from stock.prove.banco import Vista, registra

FINO = banco.FINO

# --- I93: i fondi, i mercati della CFTC e le classi (scheda, sezione 3) ------------------------------------------------------------------
INDICI_I93 = (("SPY", ("13874A",)), ("QQQ", ("209742",)), ("DIA", ("124603",)), ("IWM", ("23977A", "239742")), ("EWJ", ("240741",)),
              ("EFA", ("244041",)), ("EEM", ("244042",)))
MATERIE_I93 = (("GLD", ("088691",)), ("SLV", ("084691",)), ("USO", ("067651",)), ("UNG", ("023651",)), ("CORN", ("002602",)),
               ("WEAT", ("001602",)), ("SOYB", ("005602",)), ("CPER", ("085692",)))
VALUTE_I93 = (("FXE", ("099741",)), ("FXY", ("097741",)), ("FXB", ("096742",)), ("FXF", ("092741",)), ("FXA", ("232741",)),
              ("FXC", ("090741",)))
CLASSI_I93 = (("indici", INDICI_I93), ("materie prime", MATERIE_I93), ("valute", VALUTE_I93))
FONDI_I93 = tuple(f for _, membri in CLASSI_I93 for f, _ in membri)
CODICI_I93 = tuple(c for _, membri in CLASSI_I93 for _, codici in membri for c in codici)
RAPPORTI_I93, K_I93 = 52, 7
CFTC_DAL = date(2014, 1, 1)              # le posizioni chieste dal 2014 (la storia dei 52 rapporti; le decisioni dal gennaio 2016)

# --- I98 (non registrata): i 12 fondi su una materia prima e i loro mercati ---------------------------------------------------------------
MERCATI_I98 = (("GLD", "088691"), ("SLV", "084691"), ("PPLT", "076651"), ("PALL", "075651"), ("USO", "067651"), ("UNG", "023651"),
               ("UGA", "111659"), ("CPER", "085692"), ("CORN", "002602"), ("WEAT", "001602"), ("SOYB", "005602"), ("CANE", "080732"))
K_I98 = 2
ORA_USCITA_CFTC = time(15, 30)           # I98: il rapporto esce alle 15:30 di New York

# --- I106 e I107: i sottostanti e le coppie di ProShares a 2 volte (al rialzo, al ribasso) ---------------------------------------------
COPPIE_I106 = (("SPY", "SSO", "SDS"), ("QQQ", "QLD", "QID"), ("DIA", "DDM", "DXD"), ("IWM", "UWM", "TWM"))
COPPIE_I107 = (*COPPIE_I106, ("MDY", "MVV", "MZZ"), ("IJR", "SAA", "SDD"),
               ("EFA", "EFO", "EFU"), ("EEM", "EET", "EEV"), ("EWJ", "EZJ", "EWV"), ("FXI", "XPP", "FXP"),
               ("XLF", "UYG", "SKF"), ("XLE", "DIG", "DUG"), ("XLK", "ROM", "REW"), ("XLB", "UYM", "SMN"), ("XLU", "UPW", "SDP"),
               ("XLV", "RXL", "RXD"), ("IYR", "URE", "SRS"),
               ("TLT", "UBT", "TBT"), ("GLD", "UGL", "GLL"), ("SLV", "AGQ", "ZSL"), ("USO", "UCO", "SCO"),
               ("FXE", "ULE", "EUO"), ("FXY", "YCL", "YCS"),
               # la precisazione della scheda dell'8 dicembre 2026 (vince la regola scritta): le nove coppie che l'elenco lasciava fuori,
               # con le due metà quotate il 1° gennaio 2016 (controllato quel giorno sui file di ProShares)
               ("IEF", "UST", "PST"), ("EWZ", "UBR", "BZQ"), ("VGK", "UPV", "EPV"), ("IBB", "BIB", "BIS"),
               ("UNG", "BOIL", "KOLD"), ("XLI", "UXI", "SIJ"), ("XLP", "UGE", "SZK"), ("XLY", "UCC", "SCC"), ("SOXX", "USD", "SSG"),
               # la decisione del 10 dicembre 2026 (scheda, sezione 7): le due coppie chiuse dopo il 2016 entrano fino alla chiusura
               ("EWW", "UMX", "SMK"), ("EPP", "UXJ", "JPX"))
K_I106, K_I107 = 2, 6                    # I107: k = 6 dal 10 dicembre 2026 (scheda, sezione 7: «vince la regola», un quinto)
MINIMO_AR = 12                           # le coppie di mesi (netto del mese prima, netto del mese) che servono ai minimi quadrati

NON_REGISTRATE: dict[str, str] = {
    "I98": (
        "la scheda chiede la forma D con il **passo settimanale** (decisione alla chiusura dell'ultimo giorno di borsa di ogni settimana, "
        "ordini all'apertura del primo giorno di borsa della settimana dopo, tenuti una settimana), e il banco ha la forma D solo con il "
        "passo «mese» (`banco.PASSI_AMMESSI`; `BANCO.md` dà il passo settimanale solo alla forma A). **Allargamento che serve**, da "
        "scrivere in `BANCO.md` prima del calcolo: (1) la forma D con il passo «settimana»: i giorni della decisione del passo «settimana» "
        "del banco (l'ultimo giorno di borsa di ogni settimana ISO), il resto come la forma D (i k fondi migliori a pesi uguali per il 98% "
        "del conto, azioni intere, ordini all'apertura dopo); (2) «**nessun cambio**» nelle settimane senza un rapporto nuovo (feste, "
        "chiusura del governo, l'incidente di ION del 2023): il segnale deve poter dire «tieni quello che hai» e il banco non deve "
        "scambiare (oggi la forma D rifà i pesi uguali a ogni decisione, e con gli stessi 2 fondi scambierebbe lo stesso per tornare a "
        "metà e metà); (3) il giorno vero dell'uscita del rapporto nelle settimane con una festa federale (la CFTC lo sposta al lunedì: "
        "«Federal holidays may delay release by one or two days»; il calendario degli anni 2016-2024 non è pubblicato, la pagina dà solo "
        "l'anno in corso: la regola va scritta prima, per esempio «una festa federale fra il mercoledì e il venerdì dopo le posizioni: "
        "uscita il lunedì dopo», come mostra il calendario 2026 della CFTC). **I dati ci sono e sono gratis**: i 12 mercati della scheda "
        "nella banca dati della CFTC, controllati l'8 dicembre 2026 (`VERIFICHE`); il segnale è già scritto e provato "
        "(`q_di_chi_si_copre`, `rapporto_della_settimana`), manca solo la forma."),
    "I130": (
        "la scheda chiede due cose che la forma D del banco non ha. (1) **Un paese senza il segnale non si compra, gli altri sì**: nel "
        "banco un fondo dell'elenco senza il segnale (o senza la chiusura del giorno) mette tutto il mese in contanti (`banco.piano_d`, e "
        "anche con `k` «variabile» se manca una chiusura). Con i dati veri sarebbe così quasi sempre dal 2020: **nelle edizioni del 2023 e "
        "2024 l'OCSE non pubblica più l'indicatore di 14 dei 31 paesi** (Austria, Belgio, Cile, Danimarca, Finlandia, Irlanda, Israele, "
        "Paesi Bassi, Norvegia, Polonia, Svezia, Svizzera fino all'edizione di dicembre 2022; la Nuova Zelanda solo fino all'edizione di "
        "febbraio 2020; la Russia fino a dicembre 2022, ma dall'edizione di marzo 2022 con l'ultimo mese fermo a gennaio 2022: controllato "
        "l'8 dicembre 2026), e ERUS non ha più scambi dal marzo 2022. Da decidere prima anche se un indicatore con l'ultimo mese fermo (la "
        "Russia nel 2022) dà ancora il segnale. (2) **ERUS in mano quando gli scambi si fermano "
        "vale zero** dal primo giorno senza scambi (la lettura prudente della scheda): il simulatore del banco chiude invece un titolo "
        "senza barre all'ultima chiusura dopo 5 giorni (`liquida_dopo`). **Allargamento che serve**, da scrivere in `BANCO.md` prima del "
        "calcolo: la forma D con «i fondi senza il segnale o senza la chiusura del giorno fuori dalla scelta» (i k migliori fra quelli che "
        "li hanno; sotto un minimo scritto prima, contanti) e «un fondo fermato vale zero dal primo giorno senza scambi». **I dati ci sono e "
        "sono gratis**: le versioni dell'epoca dell'indicatore anticipatore nella banca dati delle revisioni dell'OCSE (SDMX, "
        "`OECD.SDD.STES,DSD_STES_REVISIONS@DF_STES_REVISIONS`, misura `LI_AA`, un'edizione al mese `AAAAMM`: dal 2015 al 2024 ci sono tutte "
        "tranne luglio e agosto 2016, marzo 2020 e agosto 2024, mesi in cui vale l'edizione prima; l'edizione di febbraio 2016 ha i 31 "
        "paesi fino a dicembre 2015). ALFRED, l'altra fonte della scheda, vuole una "
        "chiave (una registrazione: la decide il proprietario) e non serve. Da fissare prima del calcolo anche **il giorno in cui ogni "
        "edizione è pubblica** (i dati non lo dicono: le date dei comunicati dell'OCSE sull'indicatore, o la lettura prudente «l'edizione "
        "del mese M è pubblica dal primo giorno del mese dopo»). La parte del segnale che non dipende dalla forma è scritta e provata "
        "(`variazione_del_cli`, `PAESI_I130`)."),
    "I137": (
        "la scheda dice da sola che nessuna delle forme va bene così: chiede **UNG venduto allo scoperto per il 98% del conto per un'ora e "
        "mezza dentro la seduta** (dalle 9:30, o da 90 minuti prima del dato, fino a 30 minuti dopo il dato, di norma dalle 9:30 alle 11:00 "
        "del giovedì), con l'ingresso all'asta d'apertura o alla chiusura della barra da 1 minuto e l'uscita alla chiusura della barra da 1 "
        "minuto, e i contanti fuori dalla finestra. Il banco ha la forma B solo comprata, con gli ordini all'apertura o alle aste di "
        "chiusura e apertura (passo «notte»), mai dentro la seduta. **Allargamento che serve**, da scrivere in `BANCO.md` prima del calcolo: "
        "la forma B «in giornata»: un fondo, comprato o venduto (il verso della scheda), per il 98% del conto, in una finestra di minuti "
        "data dalla scheda giorno per giorno (con la data e l'ora di New York), con le barre da 1 minuto di Alpaca (l'ingresso all'asta "
        "d'apertura se la finestra parte alle 9:30, altrimenti alla chiusura della barra che finisce all'inizio; l'uscita alla chiusura "
        "della barra che finisce alla fine; una barra che manca: la regola scritta prima), i costi del banco su due ordini a mercato, nessun "
        "prestito di notte (il venduto non passa la notte: il costo del prestito in giornata si scrive), i contanti al tasso dei buoni fuori "
        "dalla finestra. **I dati**: le barre da 1 minuto di UNG di Alpaca ci sono (il caricatore è nel repository). Il calendario dei "
        "rapporti dell'EIA 2016-2024 è gratis ma non si legge da qui: la pagina dell'EIA (ir.eia.gov/ngs/schedule.html, letta l'8 dicembre "
        "2026) dà la regola (il giovedì alle 10:30) e le eccezioni solo del 2025-2027; quelle del 2016-2024 sono nelle copie archiviate "
        "della stessa pagina (l'archivio di Internet ha le copie del 1° febbraio 2017, del 28 gennaio 2020 e dell'8 dicembre 2023), che "
        "da questa macchina non si aprono (web.archive.org è bloccato dalle regole di rete): vanno copiate in un file prima del calcolo, "
        "come dice la scheda. La finestra intorno al dato è scritta e provata (`finestra_del_dato`)."),
}

# Le fonti controllate prima del calcolo, con la data (per i risultati e per il revisore).
VERIFICHE: dict[str, str] = {
    "cftc": (
        "8 dicembre 2026: la banca dati pubblica della CFTC (publicreporting.cftc.gov, insieme 6dca-aqww, «Legacy - Futures Only») "
        "risponde senza chiave; i 26 codici delle schede I93 e I98 ci sono tutti dal 7 gennaio 2014 al 31 dicembre 2024 con i nomi attesi "
        "(14.333 righe, nessuna doppia); il Russell 2000 di ICE (23977A) finisce il 5 giugno 2018, quello del CME (239742) comincia il 15 "
        "agosto 2017; il Nikkei (240741) manca in 60 settimane dal marzo 2020. I file annuali deacotAAAA.zip della CFTC rispondono 403 a "
        "un programma (una pagina di controllo): non si usano."),
    "proshares": (
        "8 dicembre 2026: i file storici di ProShares dei 46 fondi delle schede I106 e I107 (l'elenco di 23 sottostanti) ci sono tutti, "
        "dal 2006-2010 al 31 dicembre 2024, con la stessa intestazione; valore netto e quote già rettificati per i frazionamenti "
        "(patrimonio = valore netto × quote in ogni riga, nessun salto da frazionamento). Lo stesso giorno, per i 18 fondi delle nove "
        "coppie della precisazione della scheda I107: la prima riga di ogni file è prima del 1° gennaio 2016 (dal 29 gennaio 2007 al 4 "
        "ottobre 2011) e la più recente del 7 dicembre 2026, i nomi «ProShares Ultra …» e «ProShares UltraShort …» (lette solo le date e "
        "i nomi delle righe più vecchie e la data della più recente; i file interi li legge il caricatore al calcolo, che si ferma su un "
        "frazionamento non rettificato o su un nome che non è quello del lato)."),
    "ocse": (
        "8 dicembre 2026 (I130, non registrata): la banca dati delle revisioni dell'OCSE (sdmx.oecd.org, DF_STES_REVISIONS, LI_AA) ha "
        "le edizioni mensili dal 2015 al 2024 tranne luglio e agosto 2016, marzo 2020 e agosto 2024; i 31 paesi della scheda nel 2016, 30 "
        "dal marzo 2020 (senza la Nuova Zelanda), 17 dal 2023; la Russia ferma a gennaio 2022 nelle edizioni dal marzo 2022."),
    "eia": (
        "8 dicembre 2026 (I137, non registrata): la pagina del calendario dell'EIA dà la regola (il giovedì alle 10:30) e le eccezioni del "
        "2025-2027; gli anni 2016-2024 solo nelle copie archiviate della pagina, che da questa macchina non si aprono."),
}

REGISTRATE = ("I93", "I106", "I107")

# Quello che il calcolo conta (idea → chiave → l'insieme dei casi, così rifare il conto non li conta due volte): va nei risultati con le
# ambiguità (`ambiguita_di`).
CONTATI: dict[str, dict[str, set]] = {}
NOMI_CONTATI = {
    "pochi_rapporti": "fondi senza 52 rapporti pubblici alla decisione, contati per decisione (quel mese in contanti)",
    "classe_corta": "classi con meno di 2 fondi con la media, o con la deviazione standard zero, contate per decisione",
    "settimane_vuote": "settimane di un fondo con lunghe più corte zero, tolte dai 52 rapporti",
    "tolte_speciali": "rapporti della chiusura del governo o di ION senza la data vera dell'uscita, tolti",
    "russell_cme": "settimane in cui il Russell 2000 del CME (239742) ha più contratti aperti di quello di ICE (23977A)",
    "senza_netto": "sottostanti senza il flusso netto del mese della decisione o del mese prima, contati per decisione",
    "pochi_mesi": "sottostanti con meno di 12 coppie di mesi per i minimi quadrati, contati per decisione",
    "senza_riga": "fondi senza la riga del penultimo giorno di borsa di un mese (dalla prima decisione in poi), contati per fondo e mese",
    "meno_di_k": "decisioni con meno di 5 sottostanti con il segnale (in contanti)",
    "incoerenti": "righe dei file di ProShares con le quote prese dalla colonna del file (senza il patrimonio o fuori arrotondamento)",
}

# (le idee a cui vale, il testo); «tutte»: le idee registrate di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("tutte", "* **Le date** (lotto 5b): le decisioni sono quelle della forma D del banco (l'ultimo giorno di borsa di ogni mese, da fine "
     "gennaio 2016 a fine novembre 2024); le storie che servono ai segnali (i rapporti della CFTC dal 2014, i file di ProShares dal "
     "2006) si leggono prima. Tutti i dati in più si tagliano al 31 dicembre 2024 appena letti, per il giorno a cui si riferiscono e per "
     "quello in cui escono (il rapporto della CFTC delle posizioni del 31 dicembre 2024, uscito nel 2025, non c'è), e il banco li taglia e "
     "li controlla di nuovo. Fonti controllate l'8 dicembre 2026 con richieste leggere, niente salvato nel repository."),
    ("I93", "* **La fonte** (I93): il rapporto «Legacy, futures only» della CFTC, lo stesso dei file annuali `deacotAAAA.zip` della scheda, "
     "letto dalla banca dati pubblica della CFTC (publicreporting.cftc.gov, insieme 6dca-aqww; caricatore nuovo `stock/dati/cftc.py`), "
     "perché il sito dei file annuali risponde 403 a un programma (8 dicembre 2026). Sono i dati di oggi della CFTC, con le correzioni "
     "fatte dopo l'uscita (per esempio le posizioni del 28 marzo 2017 ripubblicate il 4 aprile 2017), non le prime uscite: un limite. "
     "L = `noncomm_positions_long_all`, S = `noncomm_positions_short_all` (i «non commercial», tutte le scadenze; le posizioni «spread» "
     "fuori, come la formula dello studio). I codici della scheda sono stati controllati sul nome del mercato (`cftc.NOMI`): sono tutti "
     "quelli attesi; dal febbraio 2022 alcuni nomi sono più corti, i codici sono gli stessi; MSCI EAFE e MSCI Emergenti passano da NYSE "
     "Liffe a ICE nel luglio 2014 con gli stessi codici."),
    ("I93", "* **Quando un rapporto è pubblico** (I93, la scheda): dal primo giorno di borsa dopo il venerdì della settimana delle "
     "posizioni. Nell'indice dei dati il rapporto entra con il giorno dopo l'uscita (il sabato), così alla chiusura del primo giorno di "
     "borsa dopo il venerdì si vede e il venerdì no. **La chiusura del governo** (le posizioni dal 24 dicembre 2018 al 26 febbraio 2019): "
     "dal giorno dopo l'uscita vera dei recuperi, con le date ricavate dal comunicato 7864-19 della CFTC (il 1° febbraio 2019, poi un "
     "martedì e un venerdì, in ordine, fino al 5 marzo; `cftc.USCITE_SPECIALI`): il comunicato dà la regola, non una tabella; se un "
     "recupero fosse uscito più tardi della regola, alla decisione del 28 febbraio 2019 sarebbe visto qualche giorno prima (un limite). "
     "**L'incidente di ION del 2023** (non nella scheda, la stessa regola della data vera): le sette uscite in ritardo dal 24 febbraio al "
     "21 marzo 2023, con le date degli avvisi della CFTC. Le uscite spostate al lunedì dalle feste federali cadono già nella regola della "
     "scheda; un'uscita spostata oltre il lunedì negli anni 2016-2024 non è nota (la CFTC non pubblica i calendari passati): un limite."),
    ("I93", "* **Gli ultimi 52 rapporti** (I93): per ogni fondo, i 52 rapporti con il giorno delle posizioni più recente fra quelli pubblici "
     "alla chiusura della decisione; una settimana in cui il mercato non ha il rapporto (il Nikkei: 60 settimane dal marzo 2020) si salta "
     "e i 52 vanno più indietro; una settimana con lunghe più corte zero si toglie (contata). Meno di 52: il fondo non ha il segnale e il "
     "mese sta in contanti (la regola della forma D), contato. Le posizioni si chiedono dal 2014 (la scheda dice dal 2015: il 2014 serve "
     "solo perché i 52 ci siano sempre). **IWM**: in ogni settimana il codice con più contratti aperti (`open_interest_all`) fra 23977A "
     "(ICE) e 239742 (CME); a pari, 23977A, il primo della scheda; quelli dei due che hanno il rapporto quella settimana."),
    ("I93", "* **Lo standard dentro la classe** (I93): per ogni classe (7 indici, 8 materie prime, 6 valute), con i fondi della classe che "
     "hanno la media: (media del fondo − media della classe) / deviazione standard della classe, quella campionaria (divisa per n − 1). Una "
     "classe con meno di 2 fondi con la media, o con la deviazione standard zero, non dà il segnale (e il mese sta in contanti). Si "
     "comprano i 7 con il valore più alto fra i 21, a pari valore in ordine alfabetico (la forma D), pesi uguali per il 98% del conto."),
    ("I106 I107", "* **Le quote in circolazione** (I106, I107): i file storici di ProShares (caricatore nuovo "
     "`stock/dati/proshares_storico.py`), le quote lette come patrimonio / valore netto (le stesse quote del file senza il suo "
     "arrotondamento a due decimali di migliaia, grande nei primi anni dopo i raggruppamenti: QID il 13 luglio 2006 vale 0,02 nel file e "
     "0,0234 dal patrimonio; in tutte le righe dei 46 file la differenza sta nell'arrotondamento). **I frazionamenti**: il file è già "
     "rettificato all'indietro (patrimonio = valore netto × quote in ogni riga, nessun salto da frazionamento: controllato l'8 dicembre "
     "2026 su tutti i 46 file dell'elenco di 23 sottostanti; i 18 fondi della precisazione della I107 li controlla il caricatore al "
     "calcolo), quindi le quote sono già «corrette per i frazionamenti» come vuole la scheda; le azioni societarie di Alpaca non si usano "
     "(correggerebbero due volte). Un giorno con la firma di un frazionamento non rettificato ferma il programma."),
    ("I106 I107", "* **Il penultimo giorno di borsa** (I106, I107): il giorno di borsa prima dell'ultimo del mese, nel calendario del banco "
     "(Alpaca) dal 2 novembre 2015 e, prima, nell'insieme dei giorni dei file di ProShares della scheda (i giorni in cui ProShares calcola "
     "il valore netto). Le quote di un fondo in un mese sono quelle della riga di quel giorno, esatta; senza quella riga (o con una quota "
     "zero) il fondo non ha le quote del mese (contato). La riga dell'ultimo giorno, che si vede alla chiusura della decisione, non si usa "
     "(la scheda: il dato di un giorno esce la sera o la mattina dopo)."),
    ("I106 I107", "* **Il segnale** (I106, I107): Δ = quote del mese / quote del mese di calendario prima − 1, per i due fondi; netto = Δ "
     "rialzo − Δ ribasso; i minimi quadrati con l'intercetta di netto(t) su netto(t − 1), per ogni sottostante da solo, su tutti i mesi "
     "t dal primo dei file fino al mese della decisione compreso (mai dopo) in cui ci sono netto(t) e netto(t − 1), con almeno 12 coppie "
     "(dal 2016 ogni sottostante ne ha più di 60: il minimo non morde, serve solo a non dividere per niente); segnale = netto(M) − (a + γ · "
     "netto(M − 1)). Senza netto(M) o netto(M − 1) il sottostante non ha il segnale (contato). Il segnale grezzo, non standardizzato fra "
     "sottostanti (la scheda)."),
    ("I106", "* **La scelta** (I106): si comprano i **2 indici con il segnale più basso** (verso −1 della forma D), a pari valore in ordine "
     "alfabetico, pesi uguali per il 98% del conto; i fondi comprati sono SPY, QQQ, DIA o IWM (mai i fondi a leva, che servono solo al "
     "segnale). Un indice senza il segnale mette il mese in contanti (la regola della forma D; la scheda non dice altro)."),
    ("I107", "* **La forma e la scelta** (I107): la scheda vuole che **un sottostante entri solo nei mesi in cui tutti e due i suoi fondi "
     "hanno i dati**; la forma D con k fisso metterebbe invece in contanti tutto il mese. Per questo la I107 usa il primo allargamento "
     "della forma D (`k` «variabile», `BANCO.md`, 8 dicembre 2026) solo per questa regola: il segnale dà sempre i **6 sottostanti con il "
     "valore più basso fra quelli che lo hanno** (k = 6 dal 10 dicembre 2026, scheda sezione 7; a pari valore in ordine alfabetico), pesi "
     "uguali per il 98% del conto; con meno di 6 sottostanti con il segnale il mese sta in contanti (contato). Come nel resto della forma D, un fondo dei 23 senza "
     "la chiusura del giorno mette il mese in contanti. I 64 fondi delle 32 coppie quotate per tutto il periodo hanno il file fino al "
     "2024; le due coppie chiuse (UMX/SMK il 13 settembre 2017, UXJ/JPX il 31 agosto 2016: decisione del 10 dicembre 2026) entrano fino alla "
     "chiusura e poi il loro sottostante (EWW, EPP) esce dalla scelta. I fondi di settore di ProShares seguono gli indici Dow Jones dei settori, quelli "
     "SPDR gli indici S&P (la scheda)."),
    ("I107", "* **I 32 sottostanti** (I107, precisazione della scheda dell'8 dicembre 2026, prima del calcolo): vince la regola scritta "
     "(«ogni coppia ProShares a 2 volte del 2016 con un fondo non a leva sullo stesso sottostante», con il metro «vicino» della scheda), "
     "non l'elenco di 23: entrano anche IEF (UST, PST), EWZ (UBR, BZQ), VGK (UPV, EPV), IBB (BIB, BIS), UNG (BOIL, KOLD), XLI (UXI, SIJ), "
     "XLP (UGE, SZK), XLY (UCC, SCC) e SOXX (USD, SSG), con le due metà quotate il 1° gennaio 2016 (controllato quel giorno sulla prima "
     "riga dei file di ProShares). Decisione del 10 dicembre 2026 (scheda, sezione 7): **k = 6** e le due coppie chiuse dopo il 2016, "
     "EWW (UMX, SMK) fino al 13 settembre 2017 ed EPP (UXJ, JPX) fino al 31 agosto 2016, entrano fino alla chiusura; UCD/CMD e "
     "LTL/TLL restano fuori. **Il lato di ogni fondo** si controlla sul file: il nome deve cominciare con «ProShares Ultra » per il fondo al rialzo e "
     "con «ProShares UltraShort » per quello al ribasso, se no il programma si ferma (`proshares_storico.storico`, revisione del lotto "
     "5b)."),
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
    """Le chiusure dei punti aperti che valgono per un'idea di questo lotto; dopo un calcolo, anche i suoi conteggi (`CONTATI`)."""
    if codice not in REGISTRATE:
        return []
    return [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()] + righe_contati(codice)


# --- attrezzi -------------------------------------------------------------------------------------------------------------------------
def fino_al_2024(x: pd.Series | pd.DataFrame) -> pd.Series | pd.DataFrame:
    """Le righe con la data (o il giorno di New York) fino al 31 dicembre 2024: il periodo chiuso si toglie appena letto."""
    if isinstance(x.index, pd.DatetimeIndex):
        giorni = x.index.tz_convert(banco.NY).date if x.index.tz is not None else x.index.date
    else:
        giorni = [g.date() if isinstance(g, datetime) else g for g in x.index]
    return x[np.array([g <= FINO for g in giorni], dtype=bool)]


def mese_prima(m: tuple[int, int], n: int = 1) -> tuple[int, int]:
    k = m[0] * 12 + (m[1] - 1) - n
    return k // 12, k % 12 + 1


# --- I93: la pressione degli speculatori (forma D, k = 7) -----------------------------------------------------------------------------
def tabella_cot(righe: pd.DataFrame) -> pd.DataFrame:
    """I93: le righe della CFTC con nell'indice il giorno dopo l'uscita (il rapporto si vede alla chiusura del primo giorno di borsa dopo
    il venerdì della sua settimana, o dopo l'uscita vera delle eccezioni)."""
    t = righe.copy()
    t.index = pd.Index([u + timedelta(days=1) for u in t["uscita"]], dtype=object)
    return t.sort_index(kind="stable")


def settimane_del_fondo(cot: pd.DataFrame, codici: Sequence[str]) -> pd.DataFrame:
    """Una riga per settimana (giorno delle posizioni) dei `codici` di un fondo: dove ce n'è più di uno (IWM), quello con più contratti
    aperti, a pari il primo dell'elenco della scheda."""
    x = cot[cot["codice"].isin(list(codici))]
    if x.empty or len(codici) == 1:
        return x.sort_values("data", kind="stable")
    ordine = {c: i for i, c in enumerate(codici)}
    x = x.assign(_ordine=x["codice"].map(ordine)).sort_values(["data", "aperti", "_ordine"], ascending=[True, False, True], kind="stable")
    return x.drop_duplicates("data", keep="first").drop(columns="_ordine")


def media_della_pressione(cot: pd.DataFrame, codici: Sequence[str], n: int) -> tuple[float | None, pd.DataFrame, set]:
    """I93: la media di (L − S) / (L + S) degli speculatori negli ultimi `n` rapporti del fondo (None con meno di `n`), le settimane
    usate e quelle tolte perché L + S è zero."""
    x = settimane_del_fondo(cot, codici)
    somma = (x["spec_lunghe"] + x["spec_corte"]).to_numpy(float)
    vuote = set(x.loc[~(somma > 0), "data"])
    x = x[somma > 0]
    if len(x) < n:
        return None, x, vuote
    ultimi = x.iloc[-n:]
    l, s = ultimi["spec_lunghe"].to_numpy(float), ultimi["spec_corte"].to_numpy(float)
    return float(np.mean((l - s) / (l + s))), ultimi, vuote


def standard_della_classe(valori: Mapping[str, float]) -> dict[str, float] | None:
    """(valore − media) / deviazione standard campionaria (n − 1) dei valori di una classe; None con meno di 2 valori o deviazione zero."""
    if len(valori) < 2:
        return None
    v = np.array(list(valori.values()), dtype=float)
    m, s = float(v.mean()), float(v.std(ddof=1))
    if not (math.isfinite(s) and s > 0):
        return None
    return {f: (float(x) - m) / s for f, x in valori.items()}


def pressione_degli_speculatori(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I93: per ogni fondo la media degli ultimi 52 rapporti pubblici di (L − S) / (L + S) dei «non commercial», standardizzata
    dentro la sua classe; i fondi senza 52 rapporti (o la cui classe non si standardizza) non hanno il segnale."""
    cot = vista.extra("cot")
    out: dict[str, float] = {}
    for _, membri in p["classi"]:
        valori = {}
        for fondo, codici in membri:
            v, usate, vuote = media_della_pressione(cot, codici, p["rapporti"])
            _segna("I93", "settimane_vuote", {(fondo, g) for g in vuote})
            if len(codici) > 1 and v is not None:
                _segna("I93", "russell_cme", set(usate.loc[usate["codice"] == codici[-1], "data"]))
            if v is None:
                _segna("I93", "pochi_rapporti", {(giorno, fondo)})
            else:
                valori[fondo] = v
        z = standard_della_classe(valori)
        if z is None:
            _segna("I93", "classe_corta", {(giorno, membri[0][0])})
            continue
        out.update(z)
    return {f: v for f, v in out.items() if f in set(fondi)}


def _cot_finto(codici: Sequence[str], seme: int = 93) -> pd.DataFrame:
    """Righe finte della CFTC per i `codici`, ogni martedì dal 7 gennaio 2014 al 25 marzo 2025 (i mesi dal 2025 si devono togliere; nelle
    cinque settimane con il rapporto del lunedì, il lunedì come i dati veri), con le uscite del caricatore vero (`cftc.uscita`, comprese
    le eccezioni); il Russell di ICE fino al 5 giugno 2018 e quello del CME dal 15 agosto 2017 (i contratti aperti si incrociano), il
    Nikkei senza una settimana su cinque dal marzo 2020."""
    spostati = {date(2017, 7, 4): date(2017, 7, 3), date(2018, 12, 25): date(2018, 12, 24), date(2019, 1, 1): date(2018, 12, 31),
                date(2020, 12, 22): date(2020, 12, 21), date(2023, 7, 4): date(2023, 7, 3)}     # i lunedì dei rapporti veri
    martedi = [spostati.get(d.date(), d.date()) for d in pd.date_range("2014-01-07", "2025-03-25", freq="W-TUE")]
    righe = []
    for c in codici:
        r = np.random.default_rng(zlib.crc32(f"{seme}{c}".encode()))
        quota = np.clip(0.5 + np.cumsum(r.normal(0, 0.03, len(martedi))) * 0.3, 0.05, 0.95)
        for i, g in enumerate(martedi):
            if c == "23977A" and g > date(2018, 6, 5) or c == "239742" and g < date(2017, 8, 15):
                continue
            if c == "240741" and g >= date(2020, 3, 17) and i % 5 == 0:
                continue
            aperti = float(r.integers(50_000, 400_000)) * (1.0 + (i / len(martedi) if c == "239742" else 0.0))
            tot = aperti * 0.4
            l = round(tot * quota[i])
            cl = round(aperti * float(r.uniform(0.2, 0.6)))
            righe.append({"data": g, "codice": c, "nome": cftc.NOMI.get(c, ("FINTO",))[0], "aperti": round(aperti),
                          "spec_lunghe": l, "spec_corte": round(tot - l), "cop_lunghe": cl,
                          "cop_corte": round(aperti * float(r.uniform(0.2, 0.6))), "uscita": cftc.uscita(g)})
    return pd.DataFrame(righe)


def righe_cftc(codici: Sequence[str], finta: bool = False) -> pd.DataFrame:
    """Le righe della CFTC dei `codici` (finte con `finta`), senza niente con le posizioni o l'uscita dopo il 31 dicembre 2024."""
    if finta:
        d = _cot_finto(codici)
        return d[[g <= FINO and u <= FINO for g, u in zip(d["data"], d["uscita"])]].reset_index(drop=True)
    try:
        return cftc.rapporti(codici, CFTC_DAL)
    except SystemExit:
        raise
    except Exception as e:                              # noqa: BLE001 — senza i rapporti della CFTC la prova non si fa
        raise SystemExit(f"banco fermato: i rapporti della CFTC non sono disponibili ({type(e).__name__}: {str(e)[:150]}). Rilanciare il "
                         "lavoro quando la banca dati della CFTC risponde.") from e


def carica_cot(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I93: i rapporti della CFTC dei 22 codici della scheda, con il giorno dopo l'uscita nell'indice (`tabella_cot`)."""
    righe = righe_cftc(CODICI_I93, finta)
    tolte = int(righe.attrs.get("tolte_speciali", 0))
    if tolte:
        _segna("I93", "tolte_speciali", set(range(tolte)))
    return {"cot": fino_al_2024(tabella_cot(righe))}


# --- I98 (non registrata: la forma D settimanale non c'è) -------------------------------------------------------------------------------
def tabella_cot_all_uscita(righe: pd.DataFrame) -> pd.DataFrame:
    """I98: le righe della CFTC con nell'indice il giorno dell'uscita alle 15:30 di New York (si vedono alla chiusura di quel giorno)."""
    t = righe.copy()
    t.index = pd.DatetimeIndex([datetime.combine(u, ORA_USCITA_CFTC) for u in t["uscita"]])
    return t.sort_index(kind="stable")


def q_di_chi_si_copre(cot: pd.DataFrame, codice: str) -> float | None:
    """Scheda I98: Q = (posizione netta lunga dei «commercial» dell'ultimo rapporto − quella del rapporto prima) / contratti aperti del
    rapporto prima; il rapporto prima è il precedente che il mercato ha (None con meno di due rapporti o senza contratti aperti)."""
    x = cot[cot["codice"] == codice].sort_values("data", kind="stable")
    if len(x) < 2:
        return None
    a, b = x.iloc[-2], x.iloc[-1]
    if not float(a["aperti"]) > 0:
        return None
    return float(((b["cop_lunghe"] - b["cop_corte"]) - (a["cop_lunghe"] - a["cop_corte"])) / a["aperti"])


def rapporto_della_settimana(vista: Vista, giorno: date, nome: str = "cot") -> bool:
    """Scheda I98: alla chiusura di `giorno` si vede un rapporto uscito nella sua settimana (ISO)? Senza: «nessun cambio»."""
    cot = vista.extra(nome)
    if cot.empty:
        return False
    settimana = tuple(giorno.isocalendar())[:2]
    return any(tuple(u.isocalendar())[:2] == settimana for u in cot["uscita"])


def chi_si_copre(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> dict[str, float] | None:
    """Scheda I98 (non registrata): {fondo: Q}; None nelle settimane senza un rapporto nuovo («nessun cambio», che la forma D del banco
    non sa fare)."""
    if not rapporto_della_settimana(vista, giorno):
        return None
    cot = vista.extra("cot")
    out = {}
    for fondo, codice in p["mercati"]:
        q = q_di_chi_si_copre(cot, codice)
        if q is not None and fondo in set(fondi):
            out[fondo] = q
    return out


# --- I106 e I107: i flussi dei fondi a leva (forma D) -------------------------------------------------------------------------------
def penultimi_giorni(giorni: Iterable[date]) -> dict[tuple[int, int], date]:
    """Il penultimo giorno di ogni mese fra `giorni` (i mesi con almeno due giorni)."""
    per: dict[tuple[int, int], list[date]] = {}
    for g in sorted(set(giorni)):
        per.setdefault((g.year, g.month), []).append(g)
    return {m: v[-2] for m, v in per.items() if len(v) >= 2}


def calendario_dei_flussi(vista: Vista, tab: pd.DataFrame) -> list[date]:
    """I giorni di borsa per i penultimi: quelli del banco (dal 2 novembre 2015), e prima i giorni dei file di ProShares."""
    giorni = vista.giorni
    primo = giorni[0] if giorni else FINO
    return sorted({g for g in tab.index if g < primo} | set(giorni))


def flussi_netti(tab: pd.DataFrame, coppie: Sequence[tuple[str, str, str]], penultimi: Mapping[tuple[int, int], date],
                 codice: str | None = None, dal: date | None = None) -> dict[str, dict[tuple[int, int], float]]:
    """Per ogni sottostante: {mese: Δ rialzo − Δ ribasso}, con le quote della riga del penultimo giorno di ogni mese e del mese di
    calendario prima (una quota che manca, o zero, toglie i mesi che la usano; contate dal mese di `dal` in poi)."""
    mesi = sorted(penultimi)
    righe = tab.reindex(pd.Index([penultimi[m] for m in mesi], dtype=object))
    out = {}
    for sott, su, giu in coppie:
        q = {}
        for fondo in (su, giu):
            v = righe[fondo].to_numpy(float) if fondo in righe.columns else np.full(len(mesi), np.nan)
            q[fondo] = dict(zip(mesi, v))
            if codice is not None and dal is not None:
                _segna(codice, "senza_riga", {(fondo, m) for m, x in q[fondo].items() if m >= (dal.year, dal.month)
                                              and not (math.isfinite(x) and x > 0)})
        netti = {}
        for m in mesi:
            pm = mese_prima(m)
            if pm not in q[su]:
                continue
            a1, b1, a2, b2 = q[su][pm], q[su][m], q[giu][pm], q[giu][m]
            if all(math.isfinite(x) for x in (a1, b1, a2, b2)) and a1 > 0 and a2 > 0 and b1 > 0 and b2 > 0:
                netti[m] = (b1 / a1 - 1) - (b2 / a2 - 1)
        out[sott] = netti
    return out


def sorpresa(netti: Mapping[tuple[int, int], float], m: tuple[int, int], minimo: int = MINIMO_AR) -> tuple[float | None, str]:
    """Il segnale di Davies: netto(M) − (a + γ · netto(M − 1)), con a e γ dei minimi quadrati di netto(t) su netto(t − 1) per tutti i
    mesi t fino a M compreso che hanno i due netti; (None, motivo) senza i due netti di M o con meno di `minimo` coppie."""
    pm = mese_prima(m)
    if m not in netti or pm not in netti:
        return None, "senza_netto"
    coppie = [(netti[mese_prima(t)], netti[t]) for t in sorted(netti) if t <= m and mese_prima(t) in netti]
    if len(coppie) < minimo:
        return None, "pochi_mesi"
    x, y = np.array(coppie, dtype=float).T
    vx = float(np.mean((x - x.mean()) ** 2))
    if not vx > 0:
        return None, "pochi_mesi"
    gamma = float(np.mean((x - x.mean()) * (y - y.mean()))) / vx
    a = float(y.mean()) - gamma * float(x.mean())
    return float(netti[m] - (a + gamma * netti[pm])), ""


def segnali_dei_flussi(vista: Vista, giorno: date, p: Mapping[str, Any], codice: str) -> dict[str, float]:
    """I106 e I107: {sottostante: segnale} per quelli che lo hanno alla chiusura di `giorno` (le righe dei file fino a quel giorno)."""
    tab = vista.extra("quote_leva")
    pen = penultimi_giorni(calendario_dei_flussi(vista, tab))
    m = (giorno.year, giorno.month)
    pen = {k: v for k, v in pen.items() if k <= m}
    netti = flussi_netti(tab, p["coppie"], pen, codice, giorno)
    out = {}
    for sott, *_ in p["coppie"]:
        v, motivo = sorpresa(netti[sott], m, p["minimo_coppie"])
        if v is None:
            _segna(codice, motivo, {(giorno, sott)})
        else:
            out[sott] = v
    return out


def flussi_degli_indici(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I106: il segnale dei 4 indici (la forma D compra i 2 con il valore più basso: verso −1)."""
    return {s: v for s, v in segnali_dei_flussi(vista, giorno, p, "I106").items() if s in set(fondi)}


def flussi_di_tutte_le_classi(vista: Vista, giorno: date, fondi: Sequence[str], p: Mapping[str, Any]) -> list[str] | None:
    """Scheda I107: i k (6 dal 10 dicembre 2026) sottostanti con il segnale più basso fra quelli che lo hanno (a pari valore in ordine
    alfabetico); None con meno di k (il mese in contanti)."""
    v = {s: x for s, x in segnali_dei_flussi(vista, giorno, p, "I107").items() if s in set(fondi)}
    if len(v) < p["scelti"]:
        _segna("I107", "meno_di_k", {giorno})
        return None
    return sorted(sorted(v, key=lambda s: (v[s], s))[: p["scelti"]])


FALLITO_FINTO = ("EZJ", date(2019, 5, 30))   # nelle quote finte manca la riga di EZJ del penultimo giorno di borsa del maggio 2019


def _quote_finte(fondi: Sequence[str], seme: int = 106) -> pd.DataFrame:
    """Quote finte (in migliaia) per giorno feriale dal 19 giugno 2006 al 31 marzo 2025 (i mesi dal 2025 si devono togliere), ogni fondo
    con un suo seme; la prima riga di ogni fondo vale zero (come i file veri); manca la riga di `FALLITO_FINTO`."""
    giorni = [d.date() for d in pd.bdate_range("2006-06-19", "2025-03-31")]
    tab = {}
    for s in fondi:
        r = np.random.default_rng(zlib.crc32(f"{seme}{s}".encode()))
        q = 1000 * np.exp(np.cumsum(r.normal(0, 0.01, len(giorni))))
        q[0] = 0.0
        tab[s] = q
    out = pd.DataFrame(tab, index=pd.Index(giorni, dtype=object))
    if FALLITO_FINTO[0] in out.columns:
        out.loc[FALLITO_FINTO[1], FALLITO_FINTO[0]] = np.nan
    return out


def lati_dei_fondi(coppie: Sequence[tuple[str, str, str]]) -> dict[str, str]:
    """Il lato di ogni fondo a leva delle coppie («rialzo» il secondo, «ribasso» il terzo), per il controllo del nome nel file di ProShares;
    un fondo in due lati diversi è un errore dell'elenco e ferma il programma."""
    out: dict[str, str] = {}
    for _, su, giu in coppie:
        for fondo, lato in ((su, proshares_storico.RIALZO), (giu, proshares_storico.RIBASSO)):
            if out.setdefault(fondo, lato) != lato:
                raise SystemExit(f"banco fermato: il fondo {fondo} è nelle coppie una volta al rialzo e una al ribasso")
    return out


def _quote_vere(fondi: Sequence[str], codice: str, lati: Mapping[str, str]) -> pd.DataFrame:
    out = {}
    for s in fondi:
        try:
            tab, incoerenti = proshares_storico.storico(s, lato=lati[s])
        except SystemExit:
            raise
        except Exception as e:                          # noqa: BLE001
            raise SystemExit(f"banco fermato: il file di ProShares di {s} non è disponibile ({type(e).__name__}: {str(e)[:150]}). "
                             "Rilanciare il lavoro quando ProShares risponde.") from e
        if incoerenti:
            _segna(codice, "incoerenti", {(s, i) for i in range(incoerenti)})
        out[s] = tab["quote"]
    return pd.DataFrame(out)


def quote_dei_fondi_a_leva(coppie: Sequence[tuple[str, str, str]], codice: str, finta: bool = False) -> dict[str, Any]:
    """I106 e I107: le quote in circolazione (in migliaia) dei fondi a leva delle coppie per giorno (giorni × fondi; vuoto dove un fondo
    non ha la riga), con la data del giorno nell'indice."""
    lati = lati_dei_fondi(coppie)
    fondi = sorted(lati)
    tab = _quote_finte(fondi) if finta else _quote_vere(fondi, codice, lati)
    tab.index = pd.Index(list(tab.index), dtype=object)
    return {"quote_leva": fino_al_2024(tab.sort_index())}


def carica_i106(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return quote_dei_fondi_a_leva(COPPIE_I106, "I106", finta)


def carica_i107(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    return quote_dei_fondi_a_leva(COPPIE_I107, "I107", finta)


# --- I130 e I137 (non registrate: le forme non ci sono): le parti del segnale che non dipendono dalla forma -------------------------------
# I130: i 31 fondi della scheda e il paese dell'indicatore dell'OCSE (codici della banca dati delle revisioni, `REF_AREA`)
PAESI_I130 = (("EWA", "AUS"), ("EWO", "AUT"), ("EWK", "BEL"), ("EWZ", "BRA"), ("EWC", "CAN"), ("ECH", "CHL"), ("MCHI", "CHN"),
              ("EDEN", "DNK"), ("EFNL", "FIN"), ("EWQ", "FRA"), ("EWG", "DEU"), ("INDA", "IND"), ("EIDO", "IDN"), ("EIRL", "IRL"),
              ("EIS", "ISR"), ("EWI", "ITA"), ("EWJ", "JPN"), ("EWY", "KOR"), ("EWW", "MEX"), ("EWN", "NLD"), ("ENZL", "NZL"),
              ("ENOR", "NOR"), ("EPOL", "POL"), ("ERUS", "RUS"), ("EZA", "ZAF"), ("EWP", "ESP"), ("EWD", "SWE"), ("EWL", "CHE"),
              ("TUR", "TUR"), ("EWU", "GBR"), ("SPY", "USA"))
K_I130 = 6
INIZIO_SEDUTA, FINE_DATI_I137 = time(9, 30), time(15, 30)


def variazione_del_cli(versioni: pd.DataFrame, paesi: Sequence[tuple[str, str]]) -> dict[str, float]:
    """Scheda I130: per ogni fondo, nell'**ultima edizione** dell'indicatore fra quelle pubbliche (`versioni`: colonne `edizione`,
    `paese`, `mese` (anno, mese), `valore`), l'ultimo valore del paese meno quello del mese prima, nella stessa edizione. Un paese che
    nell'ultima edizione non c'è (o non ha i due mesi di fila) non ha il segnale, anche se c'era in un'edizione più vecchia."""
    if versioni.empty:
        return {}
    v = versioni[versioni["edizione"] == versioni["edizione"].max()]
    out = {}
    for fondo, paese in paesi:
        x = v[v["paese"] == paese].sort_values("mese")
        if len(x) < 2:
            continue
        (m0, a), (m1, b) = x[["mese", "valore"]].iloc[-2], x[["mese", "valore"]].iloc[-1]
        if mese_prima(tuple(m1)) == tuple(m0) and math.isfinite(float(a)) and math.isfinite(float(b)):
            out[fondo] = float(b) - float(a)
    return out


def finestra_del_dato(quando: datetime) -> tuple[datetime, datetime] | None:
    """Scheda I137: la finestra intorno al dato dell'EIA (data e ora di New York): dalla più tarda fra le 9:30 e il dato meno 90 minuti,
    al dato più 30 minuti; None se il dato è prima delle 9:30 o dopo le 15:30 (la settimana si salta)."""
    if quando.time() < INIZIO_SEDUTA or quando.time() > FINE_DATI_I137:
        return None
    return max(datetime.combine(quando.date(), INIZIO_SEDUTA), quando - timedelta(minutes=90)), quando + timedelta(minutes=30)


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I93", "D", pressione_degli_speculatori, {"verso": 1, "k": K_I93, "fondi": FONDI_I93, "classi": CLASSI_I93,
                                                   "rapporti": RAPPORTI_I93, "famiglia": "posizioni nei future (CFTC)",
                                                   "scheda": _scheda("I93")}, carica=carica_cot)
registra("I106", "D", flussi_degli_indici, {"verso": -1, "k": K_I106, "fondi": tuple(s for s, *_ in COPPIE_I106), "coppie": COPPIE_I106,
                                            "minimo_coppie": MINIMO_AR, "famiglia": "flussi dei fondi a leva", "scheda": _scheda("I106")},
         carica=carica_i106)
registra("I107", "D", flussi_di_tutte_le_classi, {"k": banco.VARIABILE, "scelti": K_I107, "fondi": tuple(s for s, *_ in COPPIE_I107),
                                                  "coppie": COPPIE_I107, "minimo_coppie": MINIMO_AR,
                                                  "famiglia": "flussi dei fondi a leva", "scheda": _scheda("I107")}, carica=carica_i107)
