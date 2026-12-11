"""Il banco di prova, lotto 6: i segnali di sei idee della coda con dati gratuiti senza la SEC (le schede `banco/SCHEDA_Ixxx.md`,
committate prima di qualsiasi calcolo; le regole comuni di `BANCO.md`). Importato, il file registra le idee in `banco.SEGNALI`;
`python -m stock.prove.banco` lo carica da solo (`banco.carica_lotti`).

    python -m stock.prove.banco --idea I145 --finta    # prova locale con dati finti, senza rete (non è il risultato: non scrive niente)
    python -m stock.prove.banco --idea I145            # il calcolo vero: gira su GitHub (azioni-ricerca, prova=banco-I145)

Registrate: **I90** (le società staccate dalle aziende dell'S&P 500 che restano fuori dall'indice, forma C, comprate, N = 756), **I122**
(i riacquisti di azioni annunciati poco prima dei conti, forma C, comprati, N evento per evento fino al 15° giorno di borsa dopo la data
prevista del comunicato), **I145** (le visite alle pagine di Wikipedia, forma A, passo settimanale), **I108** (la rete neurale a tre
strati sulle 20 caratteristiche che vengono dai prezzi e dagli scambi, forma A, passo mensile). Non registrate (`NON_REGISTRATE`, con
l'allargamento del banco che serve): **I92** e **I51**.

I dati: le azioni societarie e le barre di Alpaca (scissioni: `stock/dati/scissioni.py`; volumi: `stock/dati/volumi.py`), l'archivio
delle notizie di Alpaca (`stock/dati/riacquisti.py`), i file della SEC **già nel repository** (`prove/dati/P030_comunicati.csv.gz`,
`P039_codici.csv.gz`, `P039_azioni.csv.gz`, `P031_redditivita.csv.gz`, `P034_comunicati.csv.gz`: nessuna richiesta alla SEC, quindi
nessun bisogno di `SEC_CONTATTO`), Wikidata e le visite di Wikimedia (`stock/dati/wikipedia.py`), il DTB3 di FRED (come il lotto 1). Tutto
fuori dal repository, e quello che viene dal 1° gennaio 2025 tolto appena letto; con `--finta` i dati sono finti e la rete non si chiede.
I punti che le schede lasciano aperti, chiusi prima di qualsiasi calcolo con la lettura più prudente: `AMBIGUITA`; quello che i
caricatori leggono e il calcolo conta (`INFO`, `CONTATI`) si scrive nei risultati accanto alle ambiguità. La rete della I108 è scritta qui
con numpy (nessuna libreria nuova): la scheda nomina PyTorch solo come attrezzo; la rete, la perdita, l'ottimizzatore e i parametri sono
quelli della scheda.
"""
from __future__ import annotations

import bisect
import math
import re
import zlib
from collections.abc import Iterable, Mapping, Sequence
from datetime import date, datetime, time, timedelta
from typing import Any
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from stock.dati import riacquisti, scissioni, volumi, wikipedia
from stock.dati.azioni_circolazione import codice_al
from stock.prove import banco
from stock.prove import banco_lotto1 as lotto1
from stock.prove.banco import SPY, Evento, Vista, registra
from stock.prove.p054 import contanti

NY = ZoneInfo("America/New_York")
FINO = banco.FINO

# --- le idee non registrate: l'allargamento che serve ---------------------------------------------------------------------------------
NON_REGISTRATE: dict[str, str] = {
    "I92": (
        "la scheda dice da sola «nessuna delle cinque senza cambiarla»: chiede di **entrare nella seduta della sera, alle 16:15** (al prezzo "
        "di chiusura della barra da 1 minuto delle 16:14, con i costi della sera della scheda: 20 punti base per lato, 40 con i costi "
        "doppi; l'esecuzione supposta al prezzo della barra) e di **uscire all'asta d'apertura del giorno di borsa dopo** (una notte), "
        "titolo per titolo, con lo SPY dall'altra parte. Il banco ha la forma C con l'ingresso all'apertura o all'asta di chiusura e "
        "l'uscita allo stesso momento N giorni dopo (`banco.programma_eventi`, `ASTA`): nessuna entra alle 16:15 ed esce all'apertura. "
        "**Allargamento che serve**, da scrivere in `BANCO.md` prima del calcolo: (1) la forma C «sera e notte»: l'ingresso alle 16:15 del "
        "giorno dell'evento al prezzo della barra da 1 minuto delle 16:14 (senza quella barra il titolo quel giorno non entra) con i costi "
        "della sera della scheda, l'uscita all'asta d'apertura del giorno di borsa dopo con i costi del banco, lo SPY venduto o comprato per "
        "lo stesso valore in un solo ordine alle 16:15 (sulla barra dello SPY delle 16:14) e in un solo ordine all'apertura dopo; il verso "
        "evento per evento (scarto positivo: venduto; negativo: comprato), la taglia del 2% del conto come la forma C; (2) **il massimo di "
        "40 eventi in un giorno scelti per il valore assoluto dello scarto** (i più grandi), non nell'ordine del banco; (3) il caricatore "
        "nuovo, gratuito, delle stampe d'asta (`alpaca.scambi` fra le 16:00:00 e le 16:01:00 con la condizione d'asta) e delle barre da 1 "
        "minuto delle 15:59 e delle 16:14 dei membri dell'S&P 500 e dello SPY, dal 4 gennaio 2016 al 31 dicembre 2024 (circa 500 titoli "
        "per 2.260 giorni: pochi minuti per giorno, ma molte richieste: va provato il tempo sul lavoro di GitHub). I dati ci sono e sono "
        "gratis; manca la forma."),
    "I51": (
        "la scheda dice da sola «nessuna delle cinque senza cambiarla»: chiede di **entrare all'asta di chiusura del giorno e uscire "
        "all'asta d'apertura del giorno di borsa dopo** (una notte), titolo per titolo, con lo SPY dall'altra parte. La forma C all'asta "
        "del banco (allargamento dell'8 dicembre 2026) esce solo all'asta di chiusura N giorni dopo: con N = 1 tiene anche la seduta del "
        "giorno dopo, che la scheda non vuole; il passo «notte» della forma B fa la notte solo su un fondo, non su un titolo per evento "
        "coperto con lo SPY. **Allargamento che serve**, da scrivere in `BANCO.md` prima del calcolo: la forma C all'asta di chiusura con "
        "l'uscita all'asta d'apertura del giorno di borsa dopo: l'evento pubblico prima delle 15:50 (la scheda guarda il prezzo delle 15:45, "
        "la chiusura della barra da 1 minuto delle 15:44), l'ingresso all'asta di chiusura di quel giorno con il verso dell'evento "
        "(movimento dalla chiusura di ieri positivo: venduto; negativo: comprato; zero: niente), l'uscita all'asta d'apertura dopo, lo SPY "
        "in un solo ordine per ogni asta, i costi del banco a ogni ordine (due ordini a mercato, come il passo «notte»). **E l'elenco dei "
        "fondi** a leva (o al contrario) su una sola azione americana, con l'azione, la leva, il primo e l'ultimo giorno di scambi, da "
        "costruire a mano e scrivere in un file **prima di guardare i prezzi**: la scheda lo vuole dalle pagine degli emittenti **e dai "
        "depositi alla SEC (EDGAR)**; per EDGAR serve il contatto della SEC (`SEC_CONTATTO`, oggi vuoto sul lavoro di GitHub), le pagine "
        "degli emittenti sono gratuite ma non danno sempre i fondi chiusi. Il resto (le barre da 1 minuto delle 15:44 di Alpaca) è gratis."),
}

# Le fonti controllate con una richiesta leggera (niente dati nel repository), con la data.
VERIFICHE: dict[str, str] = {
    "I90": ("8 dicembre 2026: la documentazione di Alpaca delle azioni societarie (docs.alpaca.markets/us/reference/corporateactions-1) "
            "ha `spin_offs` con `source_symbol`, `new_symbol`, `source_rate`, `new_rate` ed `ex_date`, i campi che legge "
            "`alpaca.azioni_societarie_di_piu`; le richieste vere vogliono le chiavi (solo sul lavoro di GitHub)."),
    "I122": ("8 dicembre 2026: `prove/dati/P030_comunicati.csv.gz` (22.929 righe, simbolo_allora e deposito, dal 4 gennaio 2016), "
             "`P039_codici.csv.gz` (50.730 righe: simbolo, cik, giorno) e `P039_azioni.csv.gz` (34.545 righe: cik, fine, deposito, "
             "numero, azioni) letti nel repository; i file dell'archivio delle notizie hanno le colonne id, creata, simboli, titolo, "
             "riassunto (`notizie.scarica`)."),
    "I145": ("8 dicembre 2026: Wikidata risponde (4.150 righe, 3.935 simboli su NYSE e Nasdaq, meno di 2 secondi); l'interfaccia delle "
             "visite di Wikimedia ha risposto **429** dalla macchina della sessione con il User-Agent generico (le regole del 2026: 10 "
             "richieste al minuto senza un contatto); la forma della risposta letta sul codice del servizio (GitLab di Wikimedia, "
             "`aqs/pageviews`, `entities/per_article.go`). Se il lavoro di GitHub è rifiutato anche al passo di 10 al minuto, serve un "
             "contatto per il User-Agent da chiedere al proprietario (la scheda)."),
    "I108": ("8 dicembre 2026: il codice pubblico delle caratteristiche (github.com/feng-cityuhk/EquityCharacteristics, ultimo commit "
             "del 21 dicembre 2023; `char60/accounting_60_hxz.py`, `beta.py`, `bid_ask_spread.py`, `ill.py`, `maxret_d.py`, "
             "`std_dolvol.py`, `std_turn.py`, `zerotrade.py`, `rvar_capm.py`, `rvar_mean.py`, `functions.py`) letto; lo studio "
             "(dachxiu.chicagobooth.edu/download/ML.pdf) risponde; i codici SIC nel repository coprono i membri con il codice SEC "
             "(`stock/dati/volumi.py`)."),
}

# --- quello che il calcolo conta (idea → chiave → l'insieme dei casi) e quello che i caricatori leggono --------------------------------
CONTATI: dict[str, dict[str, set]] = {}
INFO: dict[str, list[str]] = {}
NOMI_CONTATI = {
    "fuori_periodo": "scissioni con lo stacco prima del 4 gennaio 2016 o dopo il 31 dicembre 2024, saltate",
    "stacco_fuori_calendario": "scissioni con lo stacco in un giorno che non è di borsa nel calendario del banco, saltate",
    "origine_fuori": "scissioni con il titolo d'origine fuori dall'S&P 500 alla data dello stacco (o prima della prima composizione), "
                     "saltate",
    "nuovo_nell_indice": "scissioni con il titolo nuovo nell'S&P 500 alla fine del mese dello stacco, saltate",
    "senza_primo_giorno": "scissioni senza la barra del titolo nuovo nel giorno dello stacco, saltate",
    "sotto_5": "scissioni con la chiusura del primo giorno sotto i 5 dollari, saltate",
    "doppie": "scissioni con lo stesso titolo nuovo e lo stesso giorno di un'altra (un evento solo)",
    "scissioni": "scissioni che diventano eventi (prima dei salti del banco)",
    "nessun_membro": "notizie sui riacquisti senza un membro dell'S&P 500 fra i simboli",
    "piu_membri": "notizie sui riacquisti con due o più membri dell'S&P 500 fra i simboli, saltate",
    "ripetizioni": "notizie sui riacquisti entro 30 giorni dalla prima dello stesso titolo, saltate",
    "senza_importo": "prime notizie senza un importo in dollari né un numero di azioni leggibile, saltate",
    "senza_capitalizzazione": "prime notizie senza la capitalizzazione (codice SEC, azioni in circolazione o chiusura del giorno prima), "
                              "saltate",
    "sotto_soglia": "prime notizie con il riacquisto sotto il 5% della capitalizzazione, saltate",
    "senza_data_prevista": "riacquisti grandi senza una data prevista dei conti da 6 a 30 giorni dopo, saltati",
    "ingresso_fuori": "riacquisti senza un giorno di borsa d'ingresso nel calendario del banco, saltati",
    "riacquisti": "riacquisti che diventano eventi (prima dei salti del banco)",
    "con_azioni": "di questi, con la taglia dal numero di azioni («million shares») e non dai dollari",
}

TRENTA = 30                      # I122: le ripetizioni entro 30 giorni di calendario dalla prima notizia
SOGLIA_I122 = 0.05               # I122: il riacquisto almeno il 5% della capitalizzazione
ANTICIPO = 364                   # I122: la data prevista = il deposito dell'8-K 2.02 dell'anno prima + 364 giorni (prova 30)
FINESTRA_I122 = (6, 30)          # I122: l'annuncio da 6 a 30 giorni di calendario prima della data prevista
DOPO_LA_DATA = 16                # I122: l'uscita all'apertura del 16° giorno di borsa dopo la data prevista (tenuto fino al +15)
TRE_ANNI = 756                   # I90: N, tre anni di giorni di borsa
PREZZO_MINIMO = 5.0              # I90: la chiusura del primo giorno almeno 5 dollari
SCISSIONI_DAL = date(2016, 1, 4)
GIORNI_SETTIMANA = 7             # I145: V1 e V0, sette giorni ciascuno

# (le idee a cui vale, il testo); «tutte»: le idee registrate di questo file
AMBIGUITA: list[tuple[str, str]] = [
    ("tutte", "* **I dati in più** (lotto 6): gratuiti e tenuti fuori dal repository; quello che viene dal 1° gennaio 2025 si toglie "
     "appena letto. I file della SEC che servono sono **già nel repository** (prove 30, 31, 34 e 39): nessuna richiesta alla SEC. Se un "
     "caricatore non trova i dati, il calcolo vero si ferma (nessun risultato con dati mancanti); con `--finta` i dati sono finti."),
    # I90
    ("I90", "* **Le scissioni** (I90): le righe «scissione» delle azioni societarie di Alpaca dei membri dell'S&P 500 dal 2016 "
     "(`stock/dati/scissioni.py`), con il titolo nuovo (`new_symbol`) e la data di stacco (`ex_date`), presa come il **primo giorno di "
     "scambi regolari** del titolo nuovo (la scheda). Una riga uguale conta una volta; lo stesso titolo nuovo lo stesso giorno da due "
     "titoli d'origine (per esempio due classi di azioni) fa un evento solo (il primo in ordine alfabetico) e si conta. Gli stacchi dal "
     "4 gennaio 2016 al 31 dicembre 2024 che sono giorni di borsa del calendario del banco."),
    ("I90", "* **Il titolo d'origine nell'S&P 500 alla data dello stacco** (I90): la composizione dell'ultimo fine mese uguale o prima "
     "(`vista.membri`, come il banco); prima del primo fine mese del file (29 gennaio 2016) la composizione non c'è e la scissione si "
     "salta e si conta."),
    ("I90", "* **Il titolo nuovo fuori dall'S&P 500 alla chiusura del primo giorno** (I90): il file della composizione ha solo i fine mese, e "
     "l'ultimo fine mese prima dello stacco non ha mai il titolo nuovo (non esisteva). Si usa **la composizione della fine del mese dello "
     "stacco** (il primo fine mese uguale o dopo): un titolo nuovo che c'è è entrato nell'indice nel mese dello stacco, di solito il "
     "giorno stesso (S&P annuncia prima l'entrata delle società staccate grandi), e si salta e si conta. È un dato che arriva fino a un "
     "mese dopo la decisione: la lettura che toglie (un titolo entrato nell'indice più avanti nel mese, di solito salito, esce dalla prova) "
     "e non aggiunge; il conto è scritto sotto."),
    ("I90", "* **Il prezzo del primo giorno** (I90): la chiusura **non rettificata** della barra di Alpaca del titolo nuovo (simbolo di "
     "allora) nel giorno dello stacco; senza quella barra la scissione si salta e si conta; sotto i 5 dollari si salta e si conta. "
     "All'evento del banco si dà **la sola data dello stacco**: il banco la tratta come pubblica dopo la chiusura e compra **all'apertura "
     "del giorno di borsa dopo** (la scheda), con N = 756 (l'uscita all'apertura del 756° giorno di borsa dopo l'ingresso, o la chiusura "
     "del 31 dicembre 2024, o prima se il titolo sparisce: il banco). `universo` None: l'indice lo guarda la funzione della scheda."),
    # I122
    ("I122", "* **La notizia** (I122): fra le notizie dell'archivio di Alpaca quelle con nel **titolo** (in minuscole) «buyback» o "
     "«repurchase» e una fra «authoriz», «approv» e «announc», come **parti di parola** (la scheda scrive le radici: «buybacks», "
     "«authorizes», «announcement» contano). Fra i simboli della notizia **un solo** membro dell'S&P 500 del giorno della notizia (data di "
     "New York; `vista.membri`); con due o più si salta e si conta; senza nessuno non è un evento (si conta)."),
    ("I122", "* **Le ripetizioni** (I122): per ogni titolo vale la prima notizia così; quelle che arrivano **fino a 30 giorni di calendario "
     "dopo** (date di New York, il trentesimo compreso) sono ripetizioni e si saltano, anche se la prima è stata poi saltata per la taglia "
     "o per la data; la finestra si conta dalla prima, non si allunga con le ripetizioni. Due notizie alla stessa ora: in ordine di "
     "archivio."),
    ("I122", "* **La taglia** (I122): prima il primo importo in dollari del **titolo** («$» con il numero, anche con le virgole delle "
     "migliaia e i decimali, seguito da «billion», «B», «million» o «M», senza badare a maiuscole e minuscole; «B» e «M» come parola "
     "a sé: «$5 May» non conta); se il titolo non ce l'ha, il primo del **riassunto**; poi, senza dollari, il primo «N million shares» del "
     "titolo e poi del riassunto, diviso le azioni in circolazione. **La capitalizzazione**: le azioni in circolazione (prova 39: "
     "l'ultimo deposito con il codice SEC di allora, `codice_al`, **depositato prima del giorno della notizia**, portato ai frazionamenti "
     "con lo stacco dopo il deposito fino al giorno di borsa prima) per la chiusura **non rettificata** dell'ultimo giorno di borsa **prima "
     "del giorno della notizia**. Conta se il rapporto è almeno 0,05."),
    ("I122", "* **La data prevista** (I122): fra i depositi degli 8-K con la voce 2.02 del simbolo di allora (`P030_comunicati`) fatti "
     "prima del giorno della notizia, il deposito più 364 giorni (se non è un giorno di borsa del calendario, il giorno di borsa dopo; "
     "oltre il calendario del banco, la data com'è): conta se cade **da 6 a 30 giorni di calendario dopo** il giorno della notizia; con più "
     "di una, la più vicina. Senza, il riacquisto si salta e si conta."),
    ("I122", "* **L'ingresso e l'uscita** (I122): l'ingresso del banco (all'apertura del primo giorno di borsa dopo la notizia; prima "
     "delle 9:30 di New York, la stessa mattina); **l'uscita all'apertura del 16° giorno di borsa dopo la data prevista** (tenuto fino al "
     "+15): ogni evento porta il suo N (i giorni di borsa dall'ingresso all'uscita); il «giorni» 16 dei parametri non si usa. Una data "
     "prevista oltre il calendario del banco (gennaio 2025) lascia l'evento aperto fino alla chiusura del 31 dicembre 2024."),
    # I145
    ("I145", "* **Le pagine** (I145): da Wikidata, gli elementi con il simbolo (P249) sulla borsa (P414) NYSE o Nasdaq, sia come "
     "qualificatore della borsa sia come proprietà diretta, e il loro sitelink della Wikipedia inglese; il simbolo deve essere **uguale** "
     "(«BRK.B» con il punto come Alpaca). Un simbolo con una sola pagina ha il segnale; senza pagina o con più di una (per esempio GOOG e "
     "GOOGL, legati a «Google» e ad «Alphabet_Inc.») no, e si conta. Due simboli con la stessa pagina (due classi della stessa azienda) "
     "hanno lo stesso segnale. La tabella è quella del giorno del lancio (la scheda: «di oggi»), con la data scritta sotto; **non si scrive "
     "nel repository** (nessun dato scaricato nel repository), si tiene nella cartella dei dati."),
    ("I145", "* **Le visite** (I145): Wikipedia inglese, tutti gli accessi, solo persone (`user`), giorno per giorno dal 1° luglio 2015 "
     "al 31 dicembre 2024 (`stock/dati/wikipedia.py`); un giorno senza riga vale zero (il servizio dà solo i giorni con una riga); una "
     "pagina rinominata ha le visite solo dal suo titolo di oggi (i rimandi non si sommano: la scheda), e la settimana del cambio di nome "
     "sembra un aumento: non si corregge. Nella vista ogni giorno entra **alla mezzanotte in tempo universale del giorno dopo** (le 19 o le "
     "20 di New York)."),
    ("I145", "* **Il segnale** (I145): per la decisione D (l'ultimo giorno di borsa della settimana, il passo «settimana» del banco), il "
     "giovedì T è **l'ultimo giovedì prima di D** (D − 1 se D è venerdì; se il venerdì la borsa è chiusa e D è giovedì, il giovedì della "
     "settimana prima: la lettura stretta di «il giovedì prima di D»); V1 = la somma delle visite dei 7 giorni da T − 6 a T, V0 = quella dei "
     "7 giorni prima; il segnale ln(V1 + 1) − ln(V0 + 1). Senza il giorno T nella vista, niente segnale. Il verso +1: comprato il 20% con "
     "l'aumento più forte."),
    # I108
    ("I108", "* **Le definizioni delle 20 caratteristiche** (I108): quelle del codice pubblico (feng-cityuhk/EquityCharacteristics, letto "
     "l'8 dicembre 2026), con i dati di Alpaca al posto di CRSP, alla fine del mese t con i dati fino a t: **mom1m** il rendimento del mese "
     "t; **mom6m**, **mom12m**, **mom36m** il prodotto dei rendimenti mensili da t − 5, t − 11, t − 35 a t − 1 (come `mom(1, 6)`, `mom(1, "
     "12)`, `mom(1, 36)`; un mese senza rendimento: mancante); **dolvol** il logaritmo del volume del mese t − 2 per la chiusura di fine "
     "t − 2; **turn** la media dei volumi dei mesi t − 1, t − 2, t − 3 diviso le azioni in circolazione di fine t; nella finestra dei 3 mesi "
     "t − 2, t − 1, t (almeno 21 giorni con il dato, come il codice): **beta** e la varianza dei residui (**idiovol**, la radice: stesso "
     "ordine di `rvar_capm`) dai rendimenti giornalieri oltre i contanti sul mercato oltre i contanti, **maxret** il rendimento giornaliero "
     "più alto, **retvol** la deviazione dei rendimenti giornalieri (la radice di `rvar_mean`), **std_dolvol** la deviazione del "
     "logaritmo del volume in dollari, **std_turn** la deviazione del volume diviso le azioni, **zerotrade** (giorni senza scambi + (1 / "
     "la somma dei volumi divisi per le azioni) / 480.000) × 21 / i giorni; **betasq** il quadrato di beta."),
    ("I108", "* **Tre errori del codice pubblico non si copiano** (I108): in `bid_ask_spread.py`, `ill.py` e `zerotrade.py` la precedenza "
     "degli operatori dà il valore dell'**ultimo giorno** (l'escursione dell'ultimo giorno divisa la media dei punti medi; |r| / prezzo × "
     "volume; i giorni senza scambi dell'ultimo giorno) invece della media della finestra. Si usa la formula dello studio (tabella A.6) con "
     "la finestra di 3 mesi del codice: **baspread** la media di (massimo − minimo) / ((massimo + minimo) / 2); **ill** la media di |r| / "
     "(prezzo × volume) nei giorni con scambi; **zerotrade** con i giorni senza scambi e la somma dei volumi divisi per le azioni di tutta "
     "la finestra."),
    ("I108", "* **Le caratteristiche che il codice pubblico non ha** (I108), con la definizione dello studio (tabella A.6, da Green, Hand e "
     "Zhang): **chmom** = (prodotto dei mesi da t − 6 a t − 1 − 1) − (prodotto dei mesi da t − 12 a t − 7 − 1); **indmom** = la media di "
     "mom12m dei membri dello stesso settore a due cifre del codice SIC (lo stesso titolo compreso); **mvel1** = il logaritmo della "
     "capitalizzazione alla fine del mese t (la «me» del codice: chiusura non rettificata per le azioni in circolazione); **pricedelay** = "
     "1 − R² della regressione dei rendimenti settimanali (settimane ISO, rendimenti giornalieri composti, una settimana con un giorno "
     "mancante è mancante) sul mercato della stessa settimana / R² con anche il mercato delle 4 settimane prima, nei 36 mesi fino a t, almeno "
     "52 settimane."),
    ("I108", "* **Il mercato e i contanti** (I108): il mercato è lo SPY (chiusure rettificate di Alpaca) al posto del fattore di mercato di "
     "French (che esce con un mese o due di ritardo e non era pubblico alla decisione); i contanti di ogni giorno sono il DTB3 composto come "
     "il banco (`p054.contanti`), **con il DTB3 pubblicato alla data della decisione** (il giorno lavorativo dopo l'osservazione, alle "
     "16:15 di New York, come il lotto 1)."),
    ("I108", "* **I dati di Alpaca al posto di CRSP** (I108): i rendimenti dalle chiusure rettificate (dividendi, frazionamenti e "
     "scissioni); i prezzi, i massimi e i minimi non rettificati; il volume giornaliero non rettificato dell'archivio (`stock/dati/"
     "volumi.py`); dove una somma attraversa un frazionamento, i volumi si portano alla base dell'ultimo giorno della somma (i "
     "frazionamenti delle barre del banco). **Le azioni in circolazione**: l'ultimo deposito con il codice SEC di allora alla fine del "
     "mese t (`codice_al`), **depositato prima del giorno**, portato ai frazionamenti dopo il deposito (prima del 2 novembre 2015 i "
     "frazionamenti non ci sono). **Il settore**: il codice SIC della SEC già nel repository (prove 31 e 34; `stock/dati/sedi.py` lo "
     "scaricherebbe dalla SEC, con il contatto). Senza un dato la caratteristica è mancante."),
    ("I108", "* **La preparazione e il bersaglio** (I108): ogni fine mese, fra i membri dell'S&P 500 con la chiusura del giorno, ogni "
     "caratteristica ordinata come il codice pubblico (`functions.standardize`: il rango «denso», (rango − 1) / (valori diversi − 1) × 2 − "
     "1) e i mancanti a 0. Il bersaglio di una riga t è il rendimento dalla chiusura rettificata di fine t a quella di fine t + 1 (se il "
     "titolo sparisce nel mese, l'ultima chiusura del mese; senza, la riga non entra) meno i contanti degli stessi giorni."),
    ("I108", "* **Le finestre** (I108): la prima rete alla decisione di fine dicembre 2018, con le righe da fine novembre 2016 a fine "
     "novembre 2017 (i bersagli da dicembre 2016 a dicembre 2017) e la convalida sulle righe da fine dicembre 2017 a fine novembre 2018 (i "
     "bersagli del 2018); previsioni per le decisioni da fine dicembre 2018 a fine novembre 2019. Ogni dicembre fino al 2023 l'addestramento "
     "si allunga di un anno e la convalida passa ai 12 mesi dopo; l'ultima rete prevede le decisioni da fine dicembre 2023 a fine novembre "
     "2024. Le decisioni prima di fine dicembre 2018: nessun segnale (contanti, fuori dall'esame)."),
    ("I108", "* **La rete** (I108): 20 ingressi, tre strati da 32, 16 e 8 neuroni, ognuno lineare → normalizzazione del lotto → ReLU, "
     "un'uscita lineare; i conti in float32 e i pesi iniziali come PyTorch (uniformi fra ±1/√ingressi); perdita quadratica più la penalità L1 su tutti i pesi "
     "(non sugli scarti né sui parametri della normalizzazione); Adam (0,9, 0,999, 1e-8); lotti da 10.000 righe mescolate a ogni epoca (un "
     "ultimo lotto con meno di 2 righe si lascia); al massimo 100 epoche; dopo ogni epoca l'errore quadratico sulla convalida e "
     "l'**arresto dopo 5 epoche senza un errore più basso**, tenendo i pesi dell'epoca migliore. **Per prevedere** (la convalida e le "
     "decisioni) la normalizzazione usa la media e la varianza di ogni strato su **tutte le righe dell'addestramento** con i pesi di quel "
     "momento (Ioffe e Szegedy 2015, algoritmo 2), non le medie mobili di PyTorch: con 4 lotti per epoca (36.000 righe al massimo, contro "
     "i milioni dello studio) le medie mobili restano lontane dai valori veri per molte epoche e la convalida sceglieva un'epoca a caso "
     "(visto sui dati finti l'8 dicembre 2026, prima di qualsiasi calcolo vero). **La media di 10 reti** con semi diversi (fissi: l'anno, la combinazione, la rete). **La scelta** fra le 6 "
     "combinazioni (L1 1e-5, 1e-4, 1e-3; passo 0,001 e 0,01) con l'errore quadratico **della media delle 10 reti** sulla convalida (a pari, "
     "la prima nell'ordine); la rete scelta non si riaddestra sulla convalida (come lo studio). Scritta con numpy, controllata nei test "
     "con le derivate fatte a mano."),
]

REGISTRATE = ("I90", "I122", "I145", "I108")


def _segna(codice: str, chiave: str, casi: Iterable) -> None:
    CONTATI.setdefault(codice, {}).setdefault(chiave, set()).update(casi)


def righe_contati(codice: str) -> list[str]:
    """Le righe dei caricatori e dei conteggi di un'idea (vuote se il calcolo non ne ha fatti)."""
    out = [f"* **Letto dai caricatori** ({codice}): " + "; ".join(INFO[codice]) + "."] if INFO.get(codice) else []
    c = CONTATI.get(codice)
    if c:
        out.append("* **Contati prima del banco** (quanto pesano le regole scritte prima): "
                   + "; ".join(f"{NOMI_CONTATI.get(k, k)}: {len(c[k])}" for k in NOMI_CONTATI if k in c) + ".")
    return out


def ambiguita_di(codice: str) -> list[str]:
    """Le chiusure dei punti aperti che valgono per un'idea registrata di questo lotto, la verifica delle fonti e, dopo un calcolo, quello
    che i caricatori hanno letto e quello che il calcolo ha contato."""
    if codice not in REGISTRATE:
        return []
    testi = [t for idee, t in AMBIGUITA if idee == "tutte" or codice in idee.split()]
    return testi + [f"* **La verifica delle fonti** ({codice}): {VERIFICHE[codice]}"] + righe_contati(codice)


# --- attrezzi comuni -----------------------------------------------------------------------------------------------------------------
def _data_ny(t: pd.Timestamp) -> date:
    return t.tz_convert(NY).date() if t.tzinfo is not None else t.date()


def fine_dei_mesi(giorni: Sequence[date]) -> list[date]:
    """L'ultimo dei `giorni` (in ordine) di ogni mese."""
    return [g for i, g in enumerate(giorni) if i + 1 == len(giorni) or (giorni[i + 1].year, giorni[i + 1].month) != (g.year, g.month)]


def _con_indice(tab: pd.DataFrame, giorni: Iterable[date], ora: time = time(0)) -> pd.DataFrame:
    """La tabella con nell'indice l'ora (di New York, senza fuso) in cui le righe diventano pubbliche."""
    tab = tab.copy()
    tab.index = pd.DatetimeIndex([datetime.combine(g, ora) for g in giorni], name="pubblico")
    return tab


def tabella_codici(finta: bool, simboli: Iterable[str]) -> pd.DataFrame:
    """Simbolo → codice SEC di allora (`P039_codici`: l'ultimo modulo dei dirigenti con quel simbolo), con il giorno dopo il modulo
    nell'indice; finta con `finta` (un codice per simbolo, un modulo al mese)."""
    simboli = set(simboli) - {SPY}
    if finta:
        righe = [(s, 100000 + zlib.crc32(s.encode()) % 900000, g) for s in sorted(simboli)
                 for g in pd.date_range("2015-10-15", "2024-12-15", freq="MS").date]
        c = pd.DataFrame(righe, columns=["simbolo", "cik", "giorno"])
    else:
        c = pd.read_csv(banco.QUI / "dati" / "P039_codici.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        c = c[c["simbolo"].isin(simboli)]
        c = pd.DataFrame({"simbolo": c["simbolo"], "cik": c["cik"].astype(int), "giorno": [date.fromisoformat(x) for x in c["giorno"]]})
    c = c[[g <= FINO for g in c["giorno"]]].sort_values(["giorno", "simbolo"], kind="stable")
    return _con_indice(c, [g + timedelta(days=1) for g in c["giorno"]])


def tabella_azioni(finta: bool, ciks: Iterable[int]) -> pd.DataFrame:
    """Le azioni in circolazione dei depositi alla SEC (`P039_azioni`: cik, deposito, azioni), con il giorno dopo il deposito nell'indice;
    finte con `finta` (un deposito a trimestre)."""
    ciks = set(ciks)
    if finta:
        righe = []
        for k in sorted(ciks):
            rng = np.random.default_rng(k)
            base = float(rng.uniform(5e7, 2e9))
            for g in pd.date_range("2015-08-10", "2024-11-10", freq="QS-FEB").date:
                base *= float(rng.uniform(0.98, 1.01))
                righe.append((k, g, round(base)))
        a = pd.DataFrame(righe, columns=["cik", "deposito", "azioni"])
    else:
        a = pd.read_csv(banco.QUI / "dati" / "P039_azioni.csv.gz")
        a = a[a["cik"].isin(ciks) & (a["azioni"] > 0)]
        a = pd.DataFrame({"cik": a["cik"].astype(int), "deposito": [date.fromisoformat(x) for x in a["deposito"]],
                          "azioni": a["azioni"].astype(float)})
    a = a[[g <= FINO for g in a["deposito"]]].sort_values(["deposito", "cik"], kind="stable")
    return _con_indice(a, [g + timedelta(days=1) for g in a["deposito"]])


def _per_simbolo_codici(c: pd.DataFrame) -> dict[str, list[tuple[date, int]]]:
    out: dict[str, list[tuple[date, int]]] = {}
    for s, k, g in zip(c["simbolo"], c["cik"], c["giorno"]):
        out.setdefault(s, []).append((g, int(k)))
    return {s: sorted(v) for s, v in out.items()}


def _per_cik_azioni(a: pd.DataFrame) -> dict[int, tuple[np.ndarray, np.ndarray]]:
    """cik → (giorni di deposito in datetime64[D], azioni), in ordine; per lo stesso giorno l'ultimo."""
    out: dict[int, dict[date, float]] = {}
    for k, g, x in zip(a["cik"], a["deposito"], a["azioni"]):
        out.setdefault(int(k), {})[g] = float(x)
    return {k: (np.array(sorted(v), dtype="datetime64[D]"), np.array([v[g] for g in sorted(v)], dtype=float)) for k, v in out.items()}


def frazionamenti(barre: pd.DataFrame | None) -> tuple[np.ndarray, np.ndarray]:
    """I frazionamenti di un titolo dalle barre del banco: (giorni in datetime64[D], prodotto cumulato dei rapporti fino a quel giorno)."""
    if barre is None or barre.empty or "frazionamento" not in barre:
        return np.array([], dtype="datetime64[D]"), np.array([], dtype=float)
    f = barre["frazionamento"].to_numpy(float)
    dove = np.flatnonzero(np.isfinite(f) & (f != 1.0) & (f > 0))
    giorni = np.array([barre.index[i] for i in dove], dtype="datetime64[D]")
    return giorni, np.cumprod(f[dove])


def cumulato(fraz: tuple[np.ndarray, np.ndarray], giorni: np.ndarray) -> np.ndarray:
    """Il prodotto dei rapporti dei frazionamenti con lo stacco fino a ognuno dei `giorni` compreso (1 prima del primo)."""
    g, c = fraz
    if not len(g):
        return np.ones(len(giorni))
    k = np.searchsorted(g, giorni, side="right") - 1
    return np.where(k >= 0, c[np.maximum(k, 0)], 1.0)


def azioni_al(depositi: tuple[np.ndarray, np.ndarray] | None, fraz: tuple[np.ndarray, np.ndarray], giorni: np.ndarray) -> np.ndarray:
    """Le azioni in circolazione note in ognuno dei `giorni`: l'ultimo deposito **prima** del giorno, per i frazionamenti con lo stacco
    dopo il deposito fino al giorno compreso; NaN senza deposito."""
    if depositi is None or not len(depositi[0]):
        return np.full(len(giorni), np.nan)
    d, x = depositi
    k = np.searchsorted(d, giorni, side="left") - 1
    ok = k >= 0
    kk = np.maximum(k, 0)
    fattore = cumulato(fraz, giorni) / cumulato(fraz, d[kk])
    return np.where(ok, x[kk] * fattore, np.nan)


# --- I90: le società staccate che restano fuori dall'indice (forma C, comprato, N = 756) ---------------------------------------------
def scissioni_fuori_indice(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I90: per ogni scissione con il titolo d'origine nell'S&P 500 alla data dello stacco, il titolo nuovo fuori dall'indice alla
    fine del mese dello stacco e la chiusura del primo giorno di almeno 5 dollari, l'evento con la sola data dello stacco (il banco compra
    all'apertura del giorno di borsa dopo e tiene N = 756 giorni di borsa)."""
    tab = vista.extra("scissioni")
    cal = vista.giorni
    pos = {d: i for i, d in enumerate(cal)}
    fine_mese = {(g.year, g.month): g for g in fine_dei_mesi(cal)}
    minimo = float(p.get("prezzo_minimo", PREZZO_MINIMO))
    visti, out = set(), []
    for origine, nuovo, g, ch in sorted(zip(tab["origine"], tab["nuovo"], tab["stacco"], tab["chiusura"]), key=lambda r: (r[2], r[1], r[0])):
        caso = (nuovo, g)
        if g < SCISSIONI_DAL or g > FINO:
            _segna("I90", "fuori_periodo", [caso])
            continue
        if g not in pos:
            _segna("I90", "stacco_fuori_calendario", [caso])
            continue
        if origine not in set(vista.membri(g)):
            _segna("I90", "origine_fuori", [caso])
            continue
        fm = fine_mese.get((g.year, g.month))
        if fm is not None and nuovo in set(vista.membri(fm)):
            _segna("I90", "nuovo_nell_indice", [caso])
            continue
        if not (isinstance(ch, (int, float)) and math.isfinite(ch)):
            _segna("I90", "senza_primo_giorno", [caso])
            continue
        if ch < minimo:
            _segna("I90", "sotto_5", [caso])
            continue
        if caso in visti:
            _segna("I90", "doppie", [caso])
            continue
        visti.add(caso)
        _segna("I90", "scissioni", [caso])
        out.append(Evento(nuovo, g))
    return out


def _scissioni_finte(simboli: Sequence[str]) -> pd.DataFrame:
    """Scissioni finte (senza rete): ogni anno dal 2016 al 2024, sei scissioni da un titolo finto dell'indice a un titolo finto **fuori
    dall'indice a fine mese** (nei dati finti del banco, a ogni fine mese k sono fuori i titoli i con (i + k) % 20 == 0), più un titolo
    nuovo che resta nell'indice, uno sotto i 5 dollari, uno senza il primo giorno e due nel 2025 (da togliere)."""
    f = banco.fonti_finte()
    cal = [g for g in f.giorni() if g <= FINO]
    fini = [g for g in f.fini if g <= FINO]
    nomi = sorted(s for s in simboli if re.fullmatch(r"T\d{3}", s))
    if len(nomi) < 40:
        return scissioni.tabella([], scarica=False, leggi_azioni=lambda s: None)
    barre, _, _ = f.prezzi(nomi)
    rng = np.random.default_rng(90)
    righe = []
    for a in range(2016, 2026):
        for j in range(6):
            mese = int(rng.integers(1, 13))
            giorni = [g for g in calendario_finto_esteso() if (g.year, g.month) == (a, mese)]
            if len(giorni) < 4:
                continue
            g = giorni[int(rng.integers(0, max(1, len(giorni) - 3)))]
            k = bisect.bisect_left(fini, g) if g <= FINO else len(fini) - 1
            k = min(k, len(fini) - 1)
            fuori = [s for i, s in enumerate(nomi) if (i + k) % 20 == 0]
            nuovo = fuori[j % len(fuori)] if j < 5 else nomi[(j * 7 + a) % len(nomi)]       # la sesta: un titolo che resta nell'indice
            origine = nomi[(j * 13 + a) % len(nomi)]
            righe.append((origine, nuovo, g, 0.5))
    t = pd.DataFrame(righe, columns=list(scissioni.COLONNE)).drop_duplicates()
    t = t[[g <= FINO for g in t["stacco"]]]
    t["chiusura"] = [scissioni.chiusura_del_giorno(barre.get(n), g) if g in set(cal) else float("nan")
                     for n, g in zip(t["nuovo"], t["stacco"])]
    if len(t) > 3:                                    # un titolo sotto i 5 dollari e uno senza il primo giorno
        t.iloc[0, t.columns.get_loc("chiusura")] = 4.5
        t.iloc[1, t.columns.get_loc("chiusura")] = float("nan")
    t = t.sort_values(["stacco", "nuovo", "origine"], kind="stable").reset_index(drop=True)
    t.index = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in t["stacco"]], name="pubblico").tz_convert("UTC")
    return t


def calendario_finto_esteso() -> list[date]:
    return banco.calendario_finto()


def carica_scissioni(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I90: la tabella delle scissioni dei membri dell'S&P 500 dal 2016 (finta con `finta`). I conteggi ripartono da zero."""
    CONTATI.pop("I90", None)
    INFO.pop("I90", None)
    for k in ("fuori_periodo", "stacco_fuori_calendario", "origine_fuori", "nuovo_nell_indice", "senza_primo_giorno", "sotto_5",
              "doppie", "scissioni"):
        _segna("I90", k, [])
    voluti = sorted(set(simboli) - {SPY})
    t = _scissioni_finte(voluti) if finta else scissioni.tabella(voluti)
    t = t[[g <= FINO for g in t["stacco"]]]
    INFO["I90"] = [f"scissioni nelle azioni societarie dei {len(voluti)} simboli chiesti: {len(t)}" + (" (finte)" if finta else ""),
                   f"titoli nuovi diversi {t['nuovo'].nunique() if len(t) else 0}",
                   f"con la barra del primo giorno {int(np.isfinite(t['chiusura'].to_numpy(float)).sum()) if len(t) else 0}"]
    return {"scissioni": t}


# --- I122: i riacquisti annunciati poco prima dei conti (forma C, comprato, N fino al +15 dopo la data prevista) --------------------------
IMPORTO = re.compile(r"\$\s?(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?\s?(billion|million|b|m)\b", re.IGNORECASE)
AZIONI = re.compile(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.(\d+))?\s?million\s+shares\b", re.IGNORECASE)
MOLTIPLICA = {"billion": 1e9, "b": 1e9, "million": 1e6, "m": 1e6}


def _numero(intero: str, decimali: str | None) -> float:
    return float(intero.replace(",", "") + ("." + decimali if decimali else ""))


def primo_importo(testo: str) -> float | None:
    """Il primo importo in dollari del testo («$» con il numero e «billion», «B», «million» o «M»), in dollari; None se non c'è."""
    m = IMPORTO.search(str(testo or ""))
    return _numero(m.group(1), m.group(2)) * MOLTIPLICA[m.group(3).lower()] if m else None


def prime_azioni(testo: str) -> float | None:
    """Il primo «N million shares» del testo, in azioni; None se non c'è."""
    m = AZIONI.search(str(testo or ""))
    return _numero(m.group(1), m.group(2)) * 1e6 if m else None


def taglia_del_riacquisto(titolo: str, riassunto: str) -> tuple[str, float] | None:
    """(«dollari» o «azioni», il valore): prima i dollari del titolo, poi quelli del riassunto, poi le azioni del titolo e del riassunto."""
    for testo in (titolo, riassunto):
        x = primo_importo(testo)
        if x is not None:
            return "dollari", x
    for testo in (titolo, riassunto):
        x = prime_azioni(testo)
        if x is not None:
            return "azioni", x
    return None


def data_prevista(depositi: Sequence[date], giorno: date, cal: Sequence[date], finestra: tuple[int, int] = FINESTRA_I122,
                  anticipo: int = ANTICIPO) -> date | None:
    """La data prevista del comunicato: fra i depositi prima del `giorno`, deposito + 364 giorni (il giorno di borsa dopo, se non lo è;
    oltre il calendario com'è) da 6 a 30 giorni di calendario dopo il `giorno`; la più vicina. None se non c'è."""
    trovate = []
    for d in depositi:
        if d >= giorno:
            break
        x = d + timedelta(days=anticipo)
        k = bisect.bisect_left(cal, x)
        if k < len(cal):
            x = cal[k]
        elif cal and x <= cal[-1]:
            continue
        if finestra[0] <= (x - giorno).days <= finestra[1]:
            trovate.append(x)
    return min(trovate) if trovate else None


def riacquisti_prima_dei_conti(vista: Vista, p: Mapping[str, Any]) -> list[Evento]:
    """Scheda I122: le prime notizie (in 30 giorni) di un riacquisto di almeno il 5% della capitalizzazione di un solo membro dell'S&P 500,
    da 6 a 30 giorni prima della data prevista dei conti: l'evento all'ora della notizia, con N fino all'apertura del 16° giorno di borsa
    dopo la data prevista."""
    nt = vista.extra("notizie_riacquisti")
    com = vista.extra("comunicati")
    codici = _per_simbolo_codici(vista.extra("codici"))
    azioni = _per_cik_azioni(vista.extra("azioni"))
    depositi: dict[str, list[date]] = {}
    for s, g in zip(com["simbolo"], com["deposito"]):
        depositi.setdefault(s, []).append(g)
    depositi = {s: sorted(v) for s, v in depositi.items()}
    cal = vista.giorni
    pos = {d: i for i, d in enumerate(cal)}
    soglia, trenta = float(p.get("soglia", SOGLIA_I122)), int(p.get("ripetizioni", TRENTA))
    dopo = int(p.get("dopo_la_data", DOPO_LA_DATA))
    membri: dict[date, set[str]] = {}
    prima: dict[str, date] = {}
    out = []
    for t, simboli, titolo, riassunto in zip(nt.index, nt["simboli"], nt["titolo"], nt["riassunto"]):
        if not riacquisti.titolo_di_riacquisto(titolo):
            continue
        giorno = _data_ny(t)
        if giorno > FINO:
            continue
        if giorno not in membri:
            membri[giorno] = set(vista.membri(giorno))
        dentro = sorted(set(simboli) & membri[giorno])
        caso = (dentro[0] if dentro else "", t)
        if not dentro:
            _segna("I122", "nessun_membro", [caso])
            continue
        if len(dentro) > 1:
            _segna("I122", "piu_membri", [caso])
            continue
        s = dentro[0]
        if s in prima and 0 <= (giorno - prima[s]).days <= trenta:
            _segna("I122", "ripetizioni", [caso])
            continue
        prima[s] = giorno
        taglia = taglia_del_riacquisto(titolo, riassunto)
        if taglia is None:
            _segna("I122", "senza_importo", [caso])
            continue
        k = bisect.bisect_left(cal, giorno) - 1
        quota = None
        if k >= 0:
            ieri = cal[k]
            cik = codice_al(codici.get(s, []), giorno)
            b = vista.barre(s)
            if cik is not None and b is not None and ieri in b.index:
                fr = frazionamenti(b[[g <= ieri for g in b.index]])          # i frazionamenti fino al giorno di borsa prima
                n = float(azioni_al(azioni.get(cik), fr, np.array([giorno], dtype="datetime64[D]"))[0])
                chiusura = float(b.loc[ieri, "close"])
                if math.isfinite(n) and n > 0 and math.isfinite(chiusura) and chiusura > 0:
                    quota = taglia[1] / (n * chiusura) if taglia[0] == "dollari" else taglia[1] / n
        if quota is None:
            _segna("I122", "senza_capitalizzazione", [caso])
            continue
        if quota < soglia:
            _segna("I122", "sotto_soglia", [caso])
            continue
        prevista = data_prevista(depositi.get(s, []), giorno, cal)
        if prevista is None:
            _segna("I122", "senza_data_prevista", [caso])
            continue
        e = banco.giorno_d_ingresso(t.to_pydatetime(), cal)
        if e is None:
            _segna("I122", "ingresso_fuori", [caso])
            continue
        n_giorni = (pos[prevista] + dopo - pos[e]) if prevista in pos else (len(cal) - pos[e])
        if n_giorni < 1:
            _segna("I122", "ingresso_fuori", [caso])
            continue
        _segna("I122", "riacquisti", [caso])
        if taglia[0] == "azioni":
            _segna("I122", "con_azioni", [caso])
        out.append(Evento(s, t.to_pydatetime(), None, int(n_giorni)))
    return out


def tabella_comunicati(finta: bool, simboli: Iterable[str]) -> pd.DataFrame:
    """Le date di deposito degli 8-K 2.02 per simbolo di allora (`P030_comunicati`), con il giorno dopo il deposito nell'indice; finte con
    `finta` (a fine gennaio, aprile, luglio e ottobre)."""
    simboli = set(simboli) - {SPY}
    if finta:
        righe = []
        for s in sorted(simboli):
            rng = np.random.default_rng(zlib.crc32(s.encode()))
            for a in range(2016, 2025):
                for m in (1, 4, 7, 10):
                    righe.append((s, date(a, m, int(rng.integers(20, 29)))))
        d = pd.DataFrame(righe, columns=["simbolo", "deposito"])
    else:
        x = pd.read_csv(banco.QUI / "dati" / "P030_comunicati.csv.gz", dtype={"simbolo_allora": str}, keep_default_na=False)
        d = pd.DataFrame({"simbolo": x["simbolo_allora"], "deposito": [date.fromisoformat(g) for g in x["deposito"]]})
        d = d[d["simbolo"].isin(simboli)]
    d = d[[g <= FINO for g in d["deposito"]]].sort_values(["deposito", "simbolo"], kind="stable")
    return _con_indice(d, [g + timedelta(days=1) for g in d["deposito"]])


def _notizie_finte(simboli: Sequence[str], comunicati: pd.DataFrame) -> pd.DataFrame:
    """Notizie finte sui riacquisti (senza rete): per ogni titolo finto, ogni anno, un annuncio grande dai 6 ai 30 giorni prima della data
    prevista in metà dei casi (con l'importo in dollari o in azioni), uno piccolo, una ripetizione due giorni dopo, una notizia con due
    titoli e una senza importo."""
    righe = []
    dep = {s: sorted(g["deposito"]) for s, g in comunicati.groupby("simbolo")}
    for s in sorted(set(simboli) - {SPY, "MANCA"}):
        rng = np.random.default_rng(zlib.crc32(s.encode()) + 122)
        for d in dep.get(s, []):
            prevista = d + timedelta(days=ANTICIPO)
            if prevista.year < 2017 or prevista > date(2025, 2, 1) or rng.random() > 0.5:
                continue
            g = prevista - timedelta(days=int(rng.integers(5, 40)))
            ora = datetime.combine(g, time(int(rng.integers(6, 20)), int(rng.integers(0, 60))))
            u = rng.random()
            if u < 0.5:
                titolo, riassunto = f"{s} Board Authorizes ${int(rng.integers(1, 30))} Billion Share Buyback", ""
            elif u < 0.7:
                titolo, riassunto = f"{s} announces share repurchase program", f"up to {int(rng.integers(10, 400))} million shares"
            elif u < 0.85:
                titolo, riassunto = f"{s} approves $50 million buyback", ""
            else:
                titolo, riassunto = f"{s} announces buyback", "no amount disclosed"
            righe.append((pd.Timestamp(ora, tz=NY), (s,), titolo, riassunto))
            righe.append((pd.Timestamp(ora + timedelta(days=2), tz=NY), (s,), f"{s} repurchase announced earlier: $9 Billion", ""))
            if rng.random() < 0.1:
                righe.append((pd.Timestamp(ora + timedelta(hours=1), tz=NY), (s, "T001", "T002"), "Three firms approve buybacks", ""))
    t = pd.DataFrame({"simboli": [r[1] for r in righe], "titolo": [r[2] for r in righe], "riassunto": [r[3] for r in righe]},
                     index=pd.DatetimeIndex([r[0] for r in righe], name="creata").tz_convert("UTC"))
    t = t[t.index < pd.Timestamp(FINO + timedelta(days=1), tz=NY)]
    return t.sort_index(kind="stable")


def carica_riacquisti(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I122: le notizie sui riacquisti, i depositi degli 8-K 2.02, i codici SEC e le azioni in circolazione (finti con `finta`). I
    conteggi ripartono da zero."""
    CONTATI.pop("I122", None)
    INFO.pop("I122", None)
    for k in ("nessun_membro", "piu_membri", "ripetizioni", "senza_importo", "senza_capitalizzazione", "sotto_soglia",
              "senza_data_prevista", "ingresso_fuori", "riacquisti", "con_azioni"):
        _segna("I122", k, [])
    voluti = sorted(set(simboli) - {SPY})
    com = tabella_comunicati(finta, voluti)
    cod = tabella_codici(finta, voluti)
    az = tabella_azioni(finta, set(cod["cik"]))
    nt = _notizie_finte(voluti, com.reset_index(drop=True)) if finta else riacquisti.notizie(voluti)
    INFO["I122"] = [f"notizie con un riacquisto nel titolo {len(nt)}" + (" (finte)" if finta else ""),
                    f"depositi degli 8-K 2.02 {len(com)}", f"codici SEC {len(cod)}", f"depositi con le azioni in circolazione {len(az)}"]
    return {"notizie_riacquisti": nt, "comunicati": com, "codici": cod, "azioni": az}


# --- I145: le visite a Wikipedia (forma A, settimana) ---------------------------------------------------------------------------------
def giovedi_prima(d: date) -> date:
    """L'ultimo giovedì prima di `d` (strettamente)."""
    k = (d.weekday() - 3) % 7
    return d - timedelta(days=k or 7)


def visite_della_settimana(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I145: ln(V1 + 1) − ln(V0 + 1), con V1 le visite dei 7 giorni che finiscono l'ultimo giovedì prima della decisione e V0 quelle
    dei 7 giorni prima, per i titoli con una pagina sola."""
    v = vista.extra("visite")
    if v.empty:
        return {}
    n = int(p.get("giorni_finestra", GIORNI_SETTIMANA))
    t = giovedi_prima(giorno)
    giorni = (v.index - pd.Timedelta(days=1)).tz_convert("UTC").date
    if not len(giorni) or giorni[-1] < t:
        return {}
    k = int(np.searchsorted(giorni, t, side="right")) - 1
    if k < 2 * n - 1 or giorni[k] != t or (giorni[k] - giorni[k - 2 * n + 1]).days != 2 * n - 1:
        return {}
    colonne = [s for s in titoli if s in v.columns]
    x = v[colonne].to_numpy(float)
    v1 = x[k - n + 1: k + 1].sum(axis=0)
    v0 = x[k - 2 * n + 1: k - n + 1].sum(axis=0)
    segnale = np.log(v1 + 1.0) - np.log(v0 + 1.0)
    return {s: float(z) for s, z in zip(colonne, segnale) if math.isfinite(z)}


def _visite_finte(simboli: Sequence[str]) -> tuple[pd.DataFrame, dict]:
    """Visite finte (senza rete): per ogni titolo finto una pagina (uno su 15 senza), visite giornaliere attorno a un livello suo, con
    picchi a caso e qualche giorno a zero."""
    voluti = sorted(s for s in set(simboli) - {SPY, "MANCA"} if zlib.crc32(s.encode()) % 15 != 0)
    giorni = [wikipedia.DAL + timedelta(days=k) for k in range((wikipedia.AL - wikipedia.DAL).days + 1)]
    colonne = {}
    for s in voluti:
        rng = np.random.default_rng(zlib.crc32(s.encode()) + 145)
        livello = float(rng.uniform(200, 20000))
        x = livello * np.exp(np.cumsum(rng.normal(0, 0.03, len(giorni)))) * (1 + 3 * (rng.random(len(giorni)) < 0.01))
        x[rng.random(len(giorni)) < 0.005] = 0
        colonne[s] = np.round(x).astype("int64")
    v = pd.DataFrame(colonne, index=pd.DatetimeIndex([pd.Timestamp(g) + pd.Timedelta(days=1) for g in giorni], tz="UTC", name="pubblico"))
    return v, {"letto": "finto", "una pagina": len(voluti), "senza pagina": len(set(simboli) - {SPY}) - len(voluti)}


def carica_visite(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I145: le visite giornaliere dei membri dell'S&P 500 dal 2016 con una pagina sola (finte con `finta`)."""
    INFO.pop("I145", None)
    voluti = sorted(set(simboli) - {SPY})
    v, info = _visite_finte(voluti) if finta else wikipedia.tabella_visite(voluti)
    INFO["I145"] = [f"tabella delle pagine di Wikidata letta il {info.get('letto', '—')}"] + [
        f"{k} {x}" for k, x in info.items() if k != "letto"] + [f"giorni di visite {len(v)}, simboli con le visite {v.shape[1]}"]
    return {"visite": v}


# --- I108: la rete neurale sulle 20 caratteristiche dei prezzi e degli scambi (forma A, mese) -------------------------------------------
CARATTERISTICHE = ("baspread", "beta", "betasq", "chmom", "dolvol", "idiovol", "ill", "indmom", "maxret", "mom1m", "mom6m", "mom12m",
                   "mom36m", "mvel1", "pricedelay", "retvol", "std_dolvol", "std_turn", "turn", "zerotrade")
MINIMO_GIORNI = 21               # I108: almeno 21 giorni nella finestra dei 3 mesi (il codice pubblico)
MINIMO_SETTIMANE = 52            # I108: pricedelay con almeno 52 settimane
RITARDI = 4                      # I108: pricedelay, il mercato delle 4 settimane prima
MEMORIA = "memoria_i108"         # I108: le caratteristiche già calcolate e le reti (un dizionario dei dati in più, senza date)


def _prodotto(r: np.ndarray) -> np.ndarray:
    """Il prodotto di (1 + r) − 1 per colonna (righe = mesi); NaN se manca un mese."""
    return np.prod(1.0 + r, axis=0) - 1.0 if len(r) else np.full(r.shape[1], np.nan)


def _media_std(x: np.ndarray, ok: np.ndarray, minimo: int = MINIMO_GIORNI) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Per colonna, sui soli valori `ok`: il numero, la media e la deviazione (ddof 1); NaN con meno di `minimo` valori."""
    n = ok.sum(axis=0)
    xs = np.where(ok, x, 0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        m = xs.sum(axis=0) / n
        v = (np.where(ok, (x - m) ** 2, 0.0)).sum(axis=0) / (n - 1)
    pochi = n < minimo
    return n, np.where(pochi, np.nan, m), np.where(pochi, np.nan, np.sqrt(v))


def pricedelay(rs: np.ndarray, rm: np.ndarray, settimane: np.ndarray, ritardi: int = RITARDI, minimo: int = MINIMO_SETTIMANE) -> np.ndarray:
    """1 − R²(r su [1, m]) / R²(r su [1, m, m−1, …, m−4]) con i rendimenti settimanali (settimane = chiave per giorno), per colonna."""
    chiavi = list(dict.fromkeys(settimane.tolist()))
    pos = {c: i for i, c in enumerate(chiavi)}
    gruppo = np.array([pos[c] for c in settimane.tolist()])
    w = len(chiavi)
    sett_s = np.full((w, rs.shape[1]), np.nan)
    sett_m = np.full(w, np.nan)
    for i in range(w):
        dentro = gruppo == i
        sett_s[i] = np.prod(1.0 + rs[dentro], axis=0) - 1.0
        sett_m[i] = np.prod(1.0 + rm[dentro]) - 1.0
    out = np.full(rs.shape[1], np.nan)
    if w <= ritardi:
        return out
    m = sett_m
    X = np.column_stack([np.ones(w - ritardi), *[m[ritardi - j: w - j] for j in range(ritardi + 1)]])
    Y = sett_s[ritardi:]
    righe_ok = np.isfinite(X).all(axis=1)
    for c in range(rs.shape[1]):
        ok = righe_ok & np.isfinite(Y[:, c])
        if ok.sum() < minimo:
            continue
        y, xu = Y[ok, c], X[ok]
        r2 = []
        for xx in (xu[:, :2], xu):
            beta, *_ = np.linalg.lstsq(xx, y, rcond=None)
            res = y - xx @ beta
            tot = ((y - y.mean()) ** 2).sum()
            r2.append(1.0 - (res ** 2).sum() / tot if tot > 0 else np.nan)
        if r2[1] and np.isfinite(r2[1]) and r2[1] > 0:
            out[c] = 1.0 - r2[0] / r2[1]
    return out


def caratteristiche(vista: Vista, t: date, membri: Sequence[str]) -> pd.DataFrame:
    """Le 20 caratteristiche (grezze, prima dell'ordinamento) alla fine del mese t, con i soli dati fino a t, per i `membri` con la
    chiusura rettificata di t (righe) — vedi `AMBIGUITA` per le definizioni."""
    if t != vista.giorno:
        vista = vista.al(t)
    giorni = vista.giorni
    fini = fine_dei_mesi(giorni)
    if not fini or fini[-1] != t:
        raise ValueError(f"I108: {t} non è l'ultimo giorno di borsa di un mese nel calendario")
    k = len(fini) - 1
    ch_t = vista.chiusure.iloc[-1]
    nomi = [s for s in sorted(set(membri)) if s in vista.chiusure.columns and np.isfinite(ch_t[s])]
    if not nomi:
        return pd.DataFrame(columns=list(CARATTERISTICHE), dtype=float)
    inizio = fini[k - 37] if k >= 37 else date.min
    i0 = bisect.bisect_right(giorni, inizio)
    g = giorni[i0:]
    gd = np.array(g, dtype="datetime64[D]")
    mesi = np.array([d.year * 12 + d.month for d in g])
    mt = t.year * 12 + t.month
    C = vista.chiusure.iloc[i0:].reindex(columns=[*nomi, SPY]).to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        R = C[1:] / C[:-1] - 1.0
    R = np.vstack([np.full((1, C.shape[1]), np.nan), R])
    rs, rspy = R[:, :-1], R[:, -1]
    # le barre non rettificate e i frazionamenti
    n = len(nomi)
    P, H, L = (np.full((len(g), n), np.nan) for _ in range(3))
    fraz = []
    idx = pd.Index(g, dtype=object)
    for j, s in enumerate(nomi):
        b = vista.barre(s)
        if b is None or b.empty:
            fraz.append((np.array([], dtype="datetime64[D]"), np.array([])))
            continue
        fraz.append(frazionamenti(b))
        bb = b.iloc[int(b.index.searchsorted(inizio, side="right")):].reindex(idx)
        P[:, j], H[:, j], L[:, j] = bb["close"].to_numpy(float), bb["high"].to_numpy(float), bb["low"].to_numpy(float)
    vol = vista.extra("volumi")
    giorni_v = vol.index.tz_convert(NY).date if len(vol) else np.array([], dtype=object)
    V = pd.DataFrame(vol.to_numpy(float), index=pd.Index(giorni_v, dtype=object), columns=vol.columns).reindex(
        index=idx, columns=nomi).to_numpy(float)
    codici = _per_simbolo_codici(vista.extra("codici"))
    azioni = _per_cik_azioni(vista.extra("azioni"))
    sic = vista.extra("settori")
    S = np.full((len(g), n), np.nan)
    cik_di = {}
    for j, s in enumerate(nomi):
        cik = codice_al(codici.get(s, []), t + timedelta(days=1))
        cik_di[s] = cik
        if cik is not None:
            S[:, j] = azioni_al(azioni.get(cik), fraz[j], gd)
    # i rendimenti mensili (chiusure rettificate di fine mese)
    fm = fini[max(0, k - 36): k + 1]
    Cm = vista.chiusure.reindex(index=pd.Index(fm, dtype=object), columns=nomi).to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        Rm = Cm[1:] / Cm[:-1] - 1.0                    # Rm[-1] è il mese t, Rm[-1 - i] il mese t − i
    nm = len(Rm)

    def mesi_fra(a: int, b: int) -> np.ndarray:          # i rendimenti dei mesi da t − b a t − a (a ≤ b), o NaN se mancano
        if b > nm - 1:
            return np.full(n, np.nan)
        return _prodotto(Rm[nm - 1 - b: nm - a])
    out = {"mom1m": Rm[-1] if nm else np.full(n, np.nan), "mom6m": mesi_fra(1, 5), "mom12m": mesi_fra(1, 11),
           "mom36m": mesi_fra(1, 35)}
    out["chmom"] = mesi_fra(1, 6) - mesi_fra(7, 12)
    # la finestra dei 3 mesi
    tre = mesi >= mt - 2
    r3 = rs[tre]
    ok = np.isfinite(r3)
    _, _, out["retvol"] = _media_std(r3, ok)
    with np.errstate(invalid="ignore"):
        out["maxret"] = np.where(ok.sum(axis=0) >= MINIMO_GIORNI, np.nanmax(np.where(ok, r3, -np.inf), axis=0), np.nan)
    dtb3 = l1_dtb3(vista)
    giorni3 = [d for d, x in zip(g, tre) if x]
    i_prima = bisect.bisect_left(g, giorni3[0]) - 1 if giorni3 else -1
    base = ([g[i_prima]] if i_prima >= 0 else []) + giorni3
    try:
        rf = contanti(base, dtb3).reindex(pd.Index(giorni3, dtype=object)).to_numpy(float) if len(base) > 1 else np.full(len(giorni3), np.nan)
    except ValueError:
        rf = np.full(len(giorni3), np.nan)
    x = rspy[tre] - rf
    y = r3 - rf[:, None]
    okb = np.isfinite(y) & np.isfinite(x)[:, None]
    nb = okb.sum(axis=0)
    with np.errstate(invalid="ignore", divide="ignore"):
        xm = np.where(okb, x[:, None], 0).sum(axis=0) / nb
        ym = np.where(okb, y, 0).sum(axis=0) / nb
        dx, dy = np.where(okb, x[:, None] - xm, 0), np.where(okb, y - ym, 0)
        beta = (dx * dy).sum(axis=0) / (dx * dx).sum(axis=0)
        res = np.where(okb, dy - beta * dx, 0)
        rvar = (res ** 2).sum(axis=0) / (nb - 1)
    pochi = nb < MINIMO_GIORNI
    out["beta"] = np.where(pochi, np.nan, beta)
    out["betasq"] = out["beta"] ** 2
    out["idiovol"] = np.where(pochi, np.nan, np.sqrt(rvar))
    P3, H3, L3, V3, S3 = P[tre], H[tre], L[tre], V[tre], S[tre]
    with np.errstate(invalid="ignore", divide="ignore"):
        spread = (H3 - L3) / ((H3 + L3) / 2.0)
        _, out["baspread"], _ = _media_std(spread, np.isfinite(spread))
        illiq = np.abs(r3) / (P3 * V3)
        _, out["ill"], _ = _media_std(illiq, np.isfinite(illiq) & (V3 > 0))
        dolv = np.log(V3 * P3)
        _, _, out["std_dolvol"] = _media_std(dolv, np.isfinite(dolv))
        turn_g = V3 / S3
        okt = np.isfinite(turn_g)
        _, _, out["std_turn"] = _media_std(turn_g, okt)
        nv = okt.sum(axis=0)
        zeri = np.where(okt, V3 == 0, False).sum(axis=0)
        somma = np.where(okt, turn_g, 0).sum(axis=0)
        termine = np.where(somma > 0, (1.0 / np.where(somma > 0, somma, 1.0)) / 480000.0, 0.0)
        out["zerotrade"] = np.where(nv >= MINIMO_GIORNI, (zeri + termine) * 21.0 / nv, np.nan)
    # i volumi dei mesi (alla base di un giorno), turn, dolvol, mvel1
    cum = np.column_stack([cumulato(fraz[j], gd) for j in range(n)]) if n else np.ones((len(g), 0))

    def volume_del_mese(m: int, alla: int) -> np.ndarray:   # la somma dei volumi del mese m alla base del giorno di indice `alla`
        dentro = mesi == m
        if not dentro.any():
            return np.full(n, np.nan)
        x = V[dentro] * cum[alla] / cum[dentro]
        return np.where(np.isfinite(x).any(axis=0), np.nansum(x, axis=0), np.nan)
    it = len(g) - 1
    with np.errstate(invalid="ignore", divide="ignore"):
        tre_mesi = np.vstack([volume_del_mese(mt - j, it) for j in (1, 2, 3)])
        out["turn"] = np.where(np.isfinite(tre_mesi).all(axis=0), tre_mesi.mean(axis=0), np.nan) / S[it]
        fine2 = np.flatnonzero(mesi == mt - 2)
        if len(fine2):
            j2 = int(fine2[-1])
            dv = volume_del_mese(mt - 2, j2) * P[j2]
            out["dolvol"] = np.where(dv > 0, np.log(np.where(dv > 0, dv, 1.0)), np.nan)
        else:
            out["dolvol"] = np.full(n, np.nan)
        me = P[it] * S[it]
        out["mvel1"] = np.where(me > 0, np.log(np.where(me > 0, me, 1.0)), np.nan)
    # pricedelay: le settimane dei 36 mesi fino a t
    dentro36 = mesi >= mt - 35
    settimane = np.array([tuple(d.isocalendar())[:2] for d in g], dtype=object)
    chiavi = np.array([a * 100 + w for a, w in settimane[dentro36]]) if dentro36.any() else np.array([])
    out["pricedelay"] = pricedelay(rs[dentro36], rspy[dentro36], chiavi) if len(chiavi) else np.full(n, np.nan)
    # indmom: la media di mom12m dei membri dello stesso settore a due cifre
    s2 = np.array([(sic.get(cik_di[s]) // 100) if cik_di[s] is not None and sic.get(cik_di[s]) is not None else -1 for s in nomi])
    m12 = out["mom12m"]
    ind = np.full(n, np.nan)
    for c in set(s2.tolist()) - {-1}:
        dentro = (s2 == c) & np.isfinite(m12)
        if dentro.any():
            ind[s2 == c] = m12[dentro].mean()
    out["indmom"] = ind
    return pd.DataFrame({c: np.asarray(out[c], dtype=float) for c in CARATTERISTICHE}, index=pd.Index(nomi, name="simbolo"))


def l1_dtb3(vista: Vista) -> pd.Series:
    """Il DTB3 pubblicato alla chiusura della vista: il giorno dell'osservazione → il tasso (punti percentuali)."""
    t = vista.extra("dtb3")
    x = pd.Series(t["dtb3"].to_numpy(float), index=pd.Index(list(t["osservato"]), dtype=object))
    return x[~x.index.duplicated(keep="last")].dropna().sort_index()


def in_rango(df: pd.DataFrame) -> pd.DataFrame:
    """Ogni colonna ordinata come il codice pubblico (`functions.standardize`): il rango denso, (rango − 1) / (valori diversi − 1) × 2 − 1;
    i mancanti (e una colonna con un solo valore) a 0."""
    out = {}
    for c in df.columns:
        x = df[c].replace([np.inf, -np.inf], np.nan)
        diversi = x.dropna().nunique()
        if diversi > 1:
            out[c] = ((x.rank(method="dense") - 1.0) / (diversi - 1.0) * 2.0 - 1.0).fillna(0.0)
        else:
            out[c] = pd.Series(0.0, index=df.index)
    return pd.DataFrame(out, index=df.index)


# --- la rete (numpy) -------------------------------------------------------------------------------------------------------------------
EPS_BN = 1e-5
BETA1, BETA2, EPS_ADAM = 0.9, 0.999, 1e-8


def nuova_rete(rng: np.random.Generator, ingressi: int, strati: Sequence[int], tipo=np.float32) -> dict:
    """I parametri iniziali: pesi e scarti uniformi fra ±1/√ingressi (come PyTorch), la normalizzazione a 1 e 0, le medie mobili a 0 e 1;
    in `tipo` (float32 come PyTorch; float64 per il controllo delle derivate nei test)."""
    dims = [ingressi, *strati, 1]
    W, b = [], []
    for a, c in zip(dims[:-1], dims[1:]):
        lim = 1.0 / math.sqrt(a)
        W.append(rng.uniform(-lim, lim, (a, c)).astype(tipo))
        b.append(rng.uniform(-lim, lim, c).astype(tipo))
    return {"W": W, "b": b, "g": [np.ones(c, tipo) for c in strati], "be": [np.zeros(c, tipo) for c in strati],
            "rm": [np.zeros(c, tipo) for c in strati], "rv": [np.ones(c, tipo) for c in strati]}


def popolazione(rete: dict, X: np.ndarray) -> None:
    """Le statistiche della normalizzazione per prevedere: la media e la varianza (corretta, n − 1) di ogni strato su **tutte** le righe
    dell'addestramento con i pesi di adesso (Ioffe e Szegedy 2015, algoritmo 2, con un lotto solo), scritte in `rm` e `rv`."""
    h = X
    for i in range(len(rete["g"])):
        z = h @ rete["W"][i] + rete["b"][i]
        mu, var = z.mean(axis=0), z.var(axis=0, ddof=1) if len(z) > 1 else z.var(axis=0)
        rete["rm"][i], rete["rv"][i] = mu, var
        h = np.maximum(rete["g"][i] * (z - mu) / np.sqrt(var + EPS_BN) + rete["be"][i], 0.0)


def avanti(rete: dict, X: np.ndarray, allena: bool) -> tuple[np.ndarray, list]:
    """La previsione (n,) e quello che serve all'indietro; con `allena` le statistiche del lotto, altrimenti quelle della popolazione
    (`popolazione`)."""
    h, memo = X, []
    for i in range(len(rete["g"])):
        z = h @ rete["W"][i] + rete["b"][i]
        if allena:
            mu, var = z.mean(axis=0), z.var(axis=0)
        else:
            mu, var = rete["rm"][i], rete["rv"][i]
        inv = 1.0 / np.sqrt(var + EPS_BN)
        zh = (z - mu) * inv
        a = rete["g"][i] * zh + rete["be"][i]
        memo.append((h, zh, inv, a))
        h = np.maximum(a, 0.0)
    y = (h @ rete["W"][-1] + rete["b"][-1])[:, 0]
    memo.append((h,))
    return y, memo


def perdita(rete: dict, X: np.ndarray, y: np.ndarray, l1: float) -> float:
    """La perdita dell'addestramento sul lotto: l'errore quadratico medio (statistiche del lotto) più l1 × la somma dei |pesi|."""
    p, _ = avanti(_copia(rete), X, True)
    return float(((p - y) ** 2).mean() + l1 * sum(np.abs(w).sum() for w in rete["W"]))


def indietro(rete: dict, memo: list, p: np.ndarray, y: np.ndarray, l1: float) -> dict:
    """Le derivate della perdita (errore quadratico medio + l1 × Σ|pesi|) rispetto a tutti i parametri, con la normalizzazione del lotto."""
    n = len(y)
    d = (2.0 * (p - y) / n)[:, None]
    (h,) = memo[-1]
    gW = [None] * len(rete["W"])
    gb = [None] * len(rete["b"])
    gg = [None] * len(rete["g"])
    gbe = [None] * len(rete["be"])
    gW[-1] = h.T @ d + l1 * np.sign(rete["W"][-1])
    gb[-1] = d.sum(axis=0)
    dh = d @ rete["W"][-1].T
    for i in reversed(range(len(rete["g"]))):
        hp, zh, inv, a = memo[i]
        da = dh * (a > 0)
        gg[i] = (da * zh).sum(axis=0)
        gbe[i] = da.sum(axis=0)
        dzh = da * rete["g"][i]
        dz = (inv / n) * (n * dzh - dzh.sum(axis=0) - zh * (dzh * zh).sum(axis=0))
        gW[i] = hp.T @ dz + l1 * np.sign(rete["W"][i])
        gb[i] = dz.sum(axis=0)
        dh = dz @ rete["W"][i].T
    return {"W": gW, "b": gb, "g": gg, "be": gbe}


def _copia(rete: dict) -> dict:
    return {k: [x.copy() for x in v] for k, v in rete.items()}


def allena_rete(Xa: np.ndarray, ya: np.ndarray, Xv: np.ndarray, yv: np.ndarray, l1: float, passo: float, rng: np.random.Generator,
                strati: Sequence[int] = (32, 16, 8), epoche: int = 100, pazienza: int = 5, lotto: int = 10000) -> tuple[dict, float, int]:
    """Una rete: Adam sui lotti mescolati, la convalida dopo ogni epoca, l'arresto dopo `pazienza` epoche senza un errore più basso; i
    parametri dell'epoca migliore. (rete, errore di convalida, epoche fatte). Con un filo solo per le matrici (strette e lunghe: con un filo
    numpy è dieci volte più veloce, e i conti si ripetono uguali)."""
    with threadpool_limits(limits=1, user_api="blas"):
        return _allena(Xa, ya, Xv, yv, l1, passo, rng, strati, epoche, pazienza, lotto)


def _allena(Xa, ya, Xv, yv, l1, passo, rng, strati, epoche, pazienza, lotto) -> tuple[dict, float, int]:
    rete = nuova_rete(rng, Xa.shape[1], strati)
    tipo = rete["W"][0].dtype
    Xa, ya, Xv, yv = (np.asarray(x, dtype=tipo) for x in (Xa, ya, Xv, yv))
    chiavi = ("W", "b", "g", "be")
    m1 = {k: [np.zeros_like(x) for x in rete[k]] for k in chiavi}
    m2 = {k: [np.zeros_like(x) for x in rete[k]] for k in chiavi}
    passi, migliore, tenuta, senza, fatte = 0, math.inf, _copia(rete), 0, 0
    for _ in range(epoche):
        fatte += 1
        ordine = rng.permutation(len(Xa))
        for a in range(0, len(ordine), lotto):
            j = ordine[a: a + lotto]
            if len(j) < 2:
                continue
            p, memo = avanti(rete, Xa[j], True)
            gr = indietro(rete, memo, p, ya[j], l1)
            passi += 1
            for k in chiavi:
                for i in range(len(rete[k])):
                    m1[k][i] = BETA1 * m1[k][i] + (1 - BETA1) * gr[k][i]
                    m2[k][i] = BETA2 * m2[k][i] + (1 - BETA2) * gr[k][i] ** 2
                    mh = m1[k][i] / (1 - BETA1 ** passi)
                    vh = m2[k][i] / (1 - BETA2 ** passi)
                    rete[k][i] = rete[k][i] - passo * mh / (np.sqrt(vh) + EPS_ADAM)
        popolazione(rete, Xa)
        pv, _ = avanti(rete, Xv, False)
        e = float(((pv - yv) ** 2).mean())
        if e < migliore:
            migliore, tenuta, senza = e, _copia(rete), 0
        else:
            senza += 1
            if senza >= pazienza:
                break
    return tenuta, migliore, fatte


def prevedi(reti: Sequence[dict], X: np.ndarray) -> np.ndarray:
    """La media delle previsioni delle reti (con le medie mobili della normalizzazione), in float64."""
    return np.mean([avanti(r, np.asarray(X, dtype=r["W"][0].dtype), False)[0].astype(float) for r in reti], axis=0)


def scegli_e_allena(Xa, ya, Xv, yv, anno: int, p: Mapping[str, Any]) -> dict:
    """Le 6 combinazioni (L1 × passo), ognuna con la media di `reti` reti (semi: l'anno, la combinazione, la rete); la combinazione con
    l'errore quadratico più basso della media sulla convalida (a pari, la prima)."""
    migliore = None
    for c, (penale, passo) in enumerate([(a, b) for a in p["l1"] for b in p["passi"]]):
        reti, epoche = [], []
        for k in range(int(p["reti"])):
            r, _, e = allena_rete(Xa, ya, Xv, yv, float(penale), float(passo), np.random.default_rng([anno, c, k]), tuple(p["strati"]),
                                  int(p["epoche"]), int(p["pazienza"]), int(p["lotto"]))
            reti.append(r)
            epoche.append(e)
        mse = float(((prevedi(reti, Xv) - yv) ** 2).mean())
        if migliore is None or mse < migliore["mse"]:
            migliore = {"reti": reti, "l1": float(penale), "passo": float(passo), "mse": mse, "epoche": epoche}
    return migliore


def _memoria(vista: Vista) -> dict:
    m = vista.extra(MEMORIA)
    m.setdefault("caratteristiche", {})
    m.setdefault("reti", {})
    return m


def x_di(vista: Vista, t: date) -> pd.DataFrame:
    """Le caratteristiche ordinate alla fine del mese t (dalla memoria, o calcolate con la vista di t e i membri di t)."""
    mem = _memoria(vista)["caratteristiche"]
    if t not in mem:
        v = vista.al(t)
        mem[t] = in_rango(caratteristiche(v, t, v.membri(t)))
    return mem[t]


def bersagli(vista: Vista, t: date, t1: date, nomi: Sequence[str], dtb3: pd.Series) -> pd.Series:
    """Il rendimento dalla chiusura rettificata di t a quella di t1 (o all'ultima prima, se il titolo sparisce nel mese) meno i contanti
    degli stessi giorni, per i `nomi`; NaN senza."""
    ch = vista.chiusure
    i0, i1 = ch.index.get_loc(t), ch.index.get_loc(t1)
    blocco = ch.iloc[i0: i1 + 1].reindex(columns=list(nomi))
    giorni = list(ch.index[i0: i1 + 1])
    try:
        cassa = float(np.prod(1.0 + contanti(giorni, dtb3).to_numpy(float)) - 1.0)
    except ValueError:
        return pd.Series(np.nan, index=list(nomi))
    primo = blocco.iloc[0]
    ultimo = blocco.iloc[1:].ffill().iloc[-1] if len(blocco) > 1 else primo * np.nan
    return ultimo / primo - 1.0 - cassa


def rete_dell_anno(vista: Vista, anno: int, p: Mapping[str, Any]) -> dict | None:
    """La rete addestrata alla decisione di fine dicembre dell'`anno` (dalla memoria, o addestrata con la vista di quel giorno)."""
    mem = _memoria(vista)["reti"]
    if anno in mem:
        return mem[anno]
    fini = fine_dei_mesi(vista.giorni)
    dicembre = [g for g in fini if (g.year, g.month) == (anno, 12)]
    if not dicembre:
        return None
    v = vista.al(dicembre[0])
    fini = fine_dei_mesi(v.giorni)
    primo = p["primo_bersaglio"]                     # il mese del primo bersaglio (dicembre 2016): le righe da fine novembre 2016
    righe = [(a, b) for a, b in zip(fini, fini[1:]) if (b.year, b.month) >= (primo.year, primo.month)]
    allena = [(a, b) for a, b in righe if b.year <= anno - 1]
    convalida = [(a, b) for a, b in righe if b.year == anno]
    if not allena or not convalida:
        return None
    dtb3 = l1_dtb3(v)

    def blocco(coppie):
        xs, ys = [], []
        for a, b in coppie:
            X = x_di(v, a)
            y = bersagli(v, a, b, list(X.index), dtb3)
            ok = np.isfinite(y.to_numpy(float))
            xs.append(X.to_numpy(float)[ok])
            ys.append(y.to_numpy(float)[ok])
        return np.vstack(xs), np.concatenate(ys)
    Xa, ya = blocco(allena)
    Xv, yv = blocco(convalida)
    scelta = scegli_e_allena(Xa, ya, Xv, yv, anno, p)
    scelta.update(righe_allena=len(ya), righe_convalida=len(yv), dal=allena[0][0], al=convalida[-1][0])
    mem[anno] = scelta
    INFO.setdefault("I108", [])
    INFO["I108"].append(f"rete di fine dicembre {anno}: L1 {scelta['l1']:g}, passo {scelta['passo']:g}, errore di convalida "
                        f"{scelta['mse']:.6f}, righe {len(ya)} + {len(yv)} di convalida, epoche {min(scelta['epoche'])}-"
                        f"{max(scelta['epoche'])}")
    return scelta


def rete_neurale(vista: Vista, giorno: date, titoli: Sequence[str], p: Mapping[str, Any]) -> dict[str, float]:
    """Scheda I108: a ogni fine mese le caratteristiche dei membri (tenute per gli addestramenti dopo) e, dalla decisione di fine dicembre
    2018, la previsione della media delle 10 reti dell'ultimo dicembre (2018-2023)."""
    X = x_di(vista, giorno)
    anno = giorno.year if giorno.month == 12 else giorno.year - 1
    if anno < int(p["primo_anno"]) or anno > int(p["ultimo_anno"]):
        return {}
    scelta = rete_dell_anno(vista, anno, p)
    if scelta is None:
        return {}
    dentro = [s for s in X.index if s in set(titoli)]
    if not dentro:
        return {}
    pr = prevedi(scelta["reti"], X.loc[dentro].to_numpy(float))
    return {s: float(x) for s, x in zip(dentro, pr) if math.isfinite(x)}


def _volumi_finti(simboli: Sequence[str]) -> pd.DataFrame:
    """Volumi finti (senza rete): per ogni titolo dei dati finti del banco, azioni scambiate attorno a un livello suo, qualche giorno a zero,
    raddoppiate dopo il frazionamento del titolo finto T005."""
    f = banco.fonti_finte()
    cal = f.giorni()
    colonne = {}
    for s in sorted(set(simboli)):
        rng = np.random.default_rng(zlib.crc32(s.encode()) + 108)
        v = float(rng.uniform(5e5, 2e7)) * np.exp(rng.normal(0, 0.4, len(cal)))
        v[rng.random(len(cal)) < 0.003] = 0
        if s == "T005":
            v = v * np.where(np.array(cal) >= banco.FRAZIONA_FINTO, 2.0, 1.0)
        colonne[s] = np.round(v)
    d = pd.DataFrame(colonne, index=pd.Index(cal, dtype=object), dtype=float)
    return d[[g <= FINO for g in d.index]]


def carica_rete(finta: bool = False, simboli: Sequence[str] = ()) -> dict[str, Any]:
    """I108: i volumi giornalieri, i codici SEC, le azioni in circolazione, i settori e il DTB3 pubblicato (finti con `finta`), e la
    memoria vuota delle caratteristiche e delle reti."""
    INFO.pop("I108", None)
    voluti = sorted(set(simboli) - {SPY})
    vol = _volumi_finti(voluti) if finta else volumi.volumi(voluti)
    vol.index = pd.DatetimeIndex([pd.Timestamp(datetime.combine(g, time(16)), tz=NY) for g in vol.index], name="pubblico")
    cod = tabella_codici(finta, voluti)
    az = tabella_azioni(finta, set(cod["cik"]))
    sic = ({k: 1000 + 100 * (k % 12) + k % 7 for k in set(cod["cik"])} if finta else volumi.settori())
    INFO["I108"] = [f"volumi di {vol.shape[1]} simboli su {len(vol)} giorni" + (" (finti)" if finta else ""),
                    f"codici SEC {len(cod)}", f"depositi con le azioni in circolazione {len(az)}", f"codici SIC {len(sic)}"]
    return {"volumi": vol, "codici": cod, "azioni": az, "settori": sic, **lotto1.carica_dtb3(finta), MEMORIA: {}}


# --- la registrazione -----------------------------------------------------------------------------------------------------------------
def _scheda(codice: str) -> str:
    return f"banco/SCHEDA_{codice}.md"


registra("I90", "C", scissioni_fuori_indice, {"verso": 1, "giorni": TRE_ANNI, "universo": None, "prezzo_minimo": PREZZO_MINIMO,
                                              "famiglia": "entrate e uscite dagli indici", "scheda": _scheda("I90")},
         carica=carica_scissioni)
registra("I122", "C", riacquisti_prima_dei_conti, {"verso": 1, "giorni": DOPO_LA_DATA, "universo": "sp500", "soglia": SOGLIA_I122,
                                                   "ripetizioni": TRENTA, "anticipo": ANTICIPO, "finestra": FINESTRA_I122,
                                                   "dopo_la_data": DOPO_LA_DATA, "famiglia": "comunicato", "scheda": _scheda("I122")},
         carica=carica_riacquisti)
registra("I145", "A", visite_della_settimana, {"verso": 1, "passo": "settimana", "giorni_finestra": GIORNI_SETTIMANA,
                                               "famiglia": "volume insolito", "scheda": _scheda("I145")}, carica=carica_visite)
registra("I108", "A", rete_neurale, {"verso": 1, "passo": "mese", "caratteristiche": len(CARATTERISTICHE), "strati": (32, 16, 8),
                                     "l1": (1e-5, 1e-4, 1e-3), "passi": (0.001, 0.01), "reti": 10, "epoche": 100, "pazienza": 5,
                                     "lotto": 10000, "primo_bersaglio": date(2016, 12, 1), "primo_anno": 2018, "ultimo_anno": 2023,
                                     "famiglia": "apprendimento automatico (nuova)", "scheda": _scheda("I108")}, carica=carica_rete)
