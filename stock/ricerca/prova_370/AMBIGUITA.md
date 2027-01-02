# Prova 370: scelte di lettura, tutte chiuse prima di ogni rendimento

Nessun rendimento è stato calcolato (i controlli del conto usano punteggi finti a caso e stampano solo differenze e conteggi).
Scritto il 2 gennaio 2027 alle 12:04 UTC; le scelte sono quelle dei programmi scritti fra le 11:45 e le 12:04 UTC.

## La scelta che la sessione deve guardare
1. **Il 2016.** Le barre partono dal 4 gennaio 2016. L'universo «come la 369» nel codice chiede 252 barre e non ha nessun titolo nel 2016; il testo della 370 usa però «azioni 2016 fino a Y-1» e giudica gli anni 2016-2024. Il file di regole della 369 non si può aprire (blocco delle prove indipendenti: non ho cercato altre vie).
   Lettura scelta: un anno di barre (252) oppure, finché i dati non hanno un anno, tutta la storia che c'è (al massimo 5 sedute mancanti, almeno le 39 barre che l'immagine chiede). Mediana degli scambi sui 60 giorni prima (almeno 38). Dal 2017 è identico al codice della 369. Prima decisione: 4 marzo 2016.
   Con la lettura opposta il 2016 non avrebbe operazioni, quindi non sarebbe mai «in guadagno» e l'esame intero non potrebbe passare.

## Dati e immagini
2. Caricamento delle barre: `prova_369/mattoni.azioni()` (buchi di `p176d` riempiti come `prova_272/completa.py`, senza volume zero, titoli di prova tolti, `correggi()` con lo stesso rapporto applicato dal giorno corretto in poi, arrotondato a 10 cifre: i prezzi di prima restano identici).
3. Fondi: nessun fondo nell'universo delle azioni (7 serie hanno oggi un nome da fondo per simbolo riusato: INFO, ULTI, SDC, BITA e altre, sono società). Fondi per addestrare: i 30 Yahoo, 127.912 giorni-fondo 1999-2015 (numero delle regole ritrovato), 127.268 immagini (le altre non hanno 39 sedute prima o l'etichetta si chiude nel 2016).
4. Immagine: 64x60 come nello studio; prezzi nelle 51 righe alte, una riga vuota, volumi nelle 12 basse; scala dal minimo al massimo dei 20 giorni compresa la media; la media è una linea che unisce le colonne di mezzo; massimo e minimo mancanti (righe riempite): nessuna barra verticale; volumi sul massimo dei 20 giorni. 20 giorni = le ultime 20 barre della serie.
5. Immagini calcolate una volta e tenute a un bit per punto (480 byte l'una) invece che ridisegnate al volo: stessi punti, meno calcolo.
6. Etichetta: chiusura corretta 5 sedute di borsa dopo, strettamente più alta; chi sparisce: ultimo prezzo. «Chiusa prima del 1/1/Y» = la quinta seduta è prima di quel giorno.
7. Decisione: ultima seduta di ogni settimana; l'ultimo giorno dei dati non decide. Il modello dell'anno Y dà i punteggi alle decisioni prese nell'anno Y.

## Rete
8. Figura 3 dello studio: primo strato passo (3,1), dilatazione (2,1), margine (12,1); poi margine (2,1); normalizzazione per gruppo dopo ogni strato; pendenza 0,01; 708.866 pesi (come nello studio).
9. Punti 0/1 portati a media zero e scarto uno con le due costanti dell'insieme di addestramento. Divisione 70/30 con seme [seme, anno]. Nessun tetto ai giri; si tiene il giro migliore sul 30%. Con un numero diverso di processori le ultime cifre possono cambiare: il numero è scritto nel registro di addestramento a ogni giro.

## Conto
10. Titolo tenuto finché è fra i primi 100 per punteggio; in C il corto finché è fra gli ultimi 100. Chi esce dall'universo si vende.
11. Quota 4% del conto al momento dell'ordine (la «quota di 400 $» è il 4%). Comprato mai oltre il conto con gli acquisti nuovi. Al primo giorno di operazioni di ogni mese tutte le posizioni tornano al 4%.
12. Copertura: SPY venduto a quote intere, pari al valore comprato, rifatto a ogni decisione; «sopra la media a 200» si guarda alla chiusura della decisione. Con la copertura il lordo tocca 2,0-2,1 volte il conto per movimento dei prezzi: si scrive il massimo.
13. Quote dei corti: calcolate sul prezzo grezzo della chiusura di decisione; chi costa più della quota si salta e si passa al successivo. Facili da prestare: elenco di oggi (`titoli_alpaca.csv`); chi non è più in elenco non si vende.
14. Regola SEC 201: vendita saltata se il minimo del giorno della decisione è a -10% o l'apertura del giorno dopo è a -10% (vale anche per lo SPY).
15. Senza barra all'uscita: si vende all'ultima chiusura (caso contato).

## Dove sta ogni costo di `stock/README.md` (`conto.py`)
* Commissione Alpaca 0. Tassa SEC 20,60 $ per milione e tassa FINRA sulle vendite, registro degli scambi 0,000003 $ per azione: funzione `paga`.
* Scarto: 0,02% SPY e prime 100 per scambi, 0,05% le altre: `sc()` e le chiamate `paga(..., 0.0002)`; chiusure forzate 0,05%.
* Prestito 3% sul valore vero (giorni di calendario su 360), ricavato dei corti senza interessi: inizio del giro giornaliero. Accanto, per informazione: `prestito=0` e `0.15`.
* Dividendi: dentro i prezzi corretti (chi è venduto li paga; SPY da Yahoo).
* Debito 6,75% sul comprato oltre il conto della sera prima: idem.
* Margine (25% comprato; corti il più alto fra 5 $ a quota e 30%, sotto 5 $ fra 2,50 $ e 100%) e chiusura forzata: fine giornata.
* Interessi sui soldi liberi: `stock/ricerca/contanti.py`.
* Tetto 200%: si riporta il massimo. Adesioni volontarie: nessuna. Aste: non usate.
