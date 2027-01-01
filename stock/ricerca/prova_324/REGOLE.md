# Prova 324: vendere allo scoperto quando le azioni dei grandi sottoscrittori diventano vendibili
Regole scritte il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Chi compra azioni in un collocamento privato (o le riceve in una fusione) le paga con uno sconto ma non può rivenderle in borsa finché la società non le registra presso la SEC. Il giorno in cui la registrazione diventa efficace (avviso «EFFECT»)
possono vendere, e molti vogliono farlo: lo sconto è il loro guadagno. Arriva molta offerta su titoli poco scambiati, a una data pubblica che quasi nessuno guarda. Chi perde: chi compra il titolo in quei giorni senza sapere che l'offerta è appena aumentata.
* Fonte: Lim, Schwert e Weisbach, «The Economics of PIPEs», NBER working paper 23967 (versione pubblicata 2021): prezzo in calo e scambi in aumento dopo la registrazione; calo anomalo medio di circa il 3,2% (t circa 6,6).
  La finestra esatta di quel numero **non è verificata** (il testo del PDF non è stato letto): il ricercatore non la usa per scegliere nulla.
* Parenti (solo il nome, domanda diversa): 138 (scadenza del blocco dopo la quotazione), 285 (società veicolo dopo la fusione, un anno), 308 (annuncio del collocamento privato), 312 (salti d'apertura in giornata con moduli S-3 e 424B5).
  Qui l'evento è il giorno in cui la rivendita diventa possibile.

## Dati (gratuiti; controllati il 1° gennaio 2027 con una richiesta ciascuno)
* Ricerca a testo intero della SEC (`efts.sec.gov/LATEST/search-index`), con `forms=S-1` e `forms=S-3` e la frase «will not receive any proceeds», per trimestre: risponde e dà numero di fascicolo (`file_num`), società (`ciks`), data, modulo.
* Avviso «EFFECT» (provato uno): contiene numero di fascicolo, modulo di partenza, data di efficacia e ora di pubblicazione (`ACCEPTANCE-DATETIME`). Si trovano con gli indici trimestrali `full-index/AAAA/QTRn/form.idx` o con `submissions` della società.
* Prezzi: `ricerca/dati/barre_tutte.parquet`, `legame_tutte.parquet`, `serie_complete.py`, `rettifiche.py`. Azioni in circolazione: `ricerca/dati/azioni_frontespizio.parquet`, solo depositi precedenti l'evento. Fondo di copertura: IWM.
* Solo dati fino al 31 dicembre 2024. SEC: al massimo 1 richiesta ogni 2 secondi.

## Quale registrazione conta
1. Modulo S-1 o S-3 (e correzioni) di una società con azioni ordinarie americane.
2. La copertina del prospetto (primi 8.000 caratteri del documento principale) contiene sia un'espressione di «selling stockholders / shareholders / securityholders» sia «not receive any (of the) proceeds», e non contiene «we are offering».
3. Dalla copertina si legge il numero di azioni offerte («up to N shares»). Se non si legge, l'evento si scarta e si conta quanti sono.
4. Il titolo scambiava già da almeno 126 sedute prima del primo deposito (fuori le quotazioni nuove). Fuori le società veicolo prima della fusione (codice di settore 6770) e i fondi.
5. Conta solo il primo «EFFECT» di ogni fascicolo, e un solo evento per società ogni 63 sedute. Le S-3 automatiche senza «EFFECT» restano fuori.
6. Il giorno prima dell'entrata: chiusura almeno 3 $, mediana a 20 sedute degli scambi almeno 1 milione di dollari.

## Segnale, entrata, uscita
* Noto: all'ora di pubblicazione dell'avviso (di solito poco dopo mezzanotte del giorno dopo l'efficacia).
* Entrata: vendita allo scoperto all'asta d'apertura della prima seduta che comincia almeno 30 minuti dopo la pubblicazione. Se la seduta prima il titolo era sceso del 10% (regola SEC 201), la vendita si salta.
* Uscita: ricompra all'asta di chiusura dopo il numero di sedute della versione. Se il titolo smette di scambiare, ultimo prezzo; se è un'acquisizione, il prezzo dell'operazione. Nessuno stop.
* Quote: 4,5% del conto per evento, al massimo 20 posizioni insieme (oltre si salta, in ordine di data e poi di scambi più alti). Copertura: IWM comprato per la stessa somma venduta, aggiornata a ogni entrata e uscita.
  Ogni fine settimana le posizioni vendute tornano a 4,5% e l'IWM alla somma dei corti. Totale massimo 180%.
* Quote intere per i corti: si riporta quante posizioni non si aprono con 10.000 $ e quanto è venduta davvero la gamba.

## Spese (`stock/README.md`)
Commissioni zero; scarto 0,05% per lato sui titoli (0,02% sulle 100 più scambiate e sull'IWM), 0 nelle aste; qui per prudenza si applica lo 0,05% per lato ai titoli anche in asta. Tasse SEC e FINRA sulle vendite, 0,0043 $ per azione per lato nelle aste.
Prestito 3% l'anno sul valore vero (decide); accanto, solo come informazione: prestito zero, prestito cinque volte più caro, e senza i titoli oggi non facili da prestare. Dividendi, interessi sui contanti e margine come nel README.

## Versioni (tre, la prima è quella fissata)
* V1 (fissata): azioni offerte almeno il 10% delle azioni in circolazione; tenuta 20 sedute.
* V2: nessuna soglia di grandezza; tenuta 20 sedute.
* V3: soglia 10%; tenuta 63 sedute.
Tutte in `varianti.csv`.

## Il conto a mente
Posti: 20 per circa 12 giri l'anno, cioè fino a circa 250 operazioni. Se gli eventi buoni sono circa 150 l'anno (**non contati**): 150 per (3,2 meno circa 0,4 di spese e prestito) per 4,5% = circa 19 punti l'anno, più gli interessi sui contanti.
Con metà degli eventi o metà dell'effetto: circa 9-10 punti più gli interessi. Arriva sopra lo SPY solo se lo studio regge sui titoli che si possono davvero vendere.

## Come può guadagnare un anno di borsa in forte calo
Non tiene la borsa: ogni vendita è coperta con IWM. Conta solo se i titoli con offerta nuova vanno peggio delle piccole società.

## Lettura (scritta prima)
1. Criterio del proprietario: più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, solo queste versioni).
3. Segnale rimescolato, 100 giri: stesso numero di eventi per mese, dati a titoli presi a caso dall'universo dello stesso terzo per prezzo e per scambi, stesse quote e copertura. Il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

## Periodo chiuso
Solo se passa tutto e il revisore dà PASS: stesso codice, dal 1° gennaio 2025. Deve rendere più dello SPY degli stessi giorni con una discesa non peggiore.

## Cosa la farebbe fallire
Titoli non prestabili o ricompre forzate; ondate di ricoperture (2020-2021); il calo già avvenuto prima dell'efficacia; il calo tutto nel primo prezzo d'apertura; pochi eventi leggibili negli anni 2016-2019.

## Prima di ogni rendimento
Contare per anno: fascicoli trovati, avvisi «EFFECT» collegati, eventi dopo i filtri, quota con il numero di azioni leggibile, posizioni non apribili. Controllare a mano 30 copertine scelte a caso: se più di 6 non sono vere rivendite, fermarsi.
