# Prova 002: le valute di economie gemelle che si allontanano e tornano (cinque incroci, ogni giorno)

Scritta il 1° gennaio 2027 (giro delle 10:35 UTC), prima di ogni calcolo. Nessun rendimento guardato, nessun segnale contato.

## Perché dovrebbe funzionare
Australia, Nuova Zelanda e Canada vendono materie prime agli stessi compratori; l'Europa dell'euro, il Regno Unito e la Svizzera sono legati dal commercio.
Il cambio fra due economie così si muove poco e le sue banche centrali seguono cicli vicini. Quando un flusso di un giorno o di poche settimane (un'acquisizione,
una copertura, fondi che inseguono un movimento, chiusure forzate) lo spinge lontano dalla sua media, importatori, esportatori e fondi che si coprono trovano il
prezzo conveniente e lo riportano indietro. Paga chi deve scambiare subito e chi insegue il movimento. Idea nostra con ragionamento economico; fonte di
contorno: Robot Wealth, «Mean Reversion and Cointegration» (https://robotwealth.com/exploring-mean-reversion-and-cointegration-part-2/, metodo su AUD, NZD,
CAD; autore e data non letti); è un metodo molto usato nei forum. Prove contrarie: il legame non è stabile nel tempo. Parenti: prova 40, prova 149, prova 249,
azioni 33; la domanda qui è diversa: incroci di valute scelti per parentela delle economie.

## Gruppo (deciso prima)
AUDNZD, AUDCAD, NZDCAD, EURGBP, EURCHF. Le prime tre sono un triangolo: non sono tre scommesse diverse. Si giudica il gruppo intero, nessuna coppia si toglie.

## Segnale, entrata, uscita (ora di New York, con la sua ora legale)
Ogni giorno di `dati.calendario()`, **p** = chiusura del minuto delle 10:59 (le 11:00, Londra e New York aperte, ora che costa poco). Media e deviazione
standard sono quelle dei p dei **20** giorni disponibili prima di oggi; z = (p − media) / deviazione.
* Entrata: se z ≤ −2 si compra, se z ≥ +2 si vende, all'apertura del minuto delle **11:01**. Una posizione sola per coppia.
* Uscita: alle 11:01 del primo giorno in cui z è tornato a 0 o oltre (per chi ha comprato z ≥ 0, per chi ha venduto z ≤ 0), oppure dopo **20** giorni di scambio.
  Dopo un'uscita per tempo non si rientra sulla coppia finché |z| non è sceso sotto 1. Nessuno stop.
* **A (fissata)**: 20 giorni, soglia 2, durata massima 20.
* **B**: 60 giorni, soglia 2, durata massima 40.
* **C**: 20 giorni, soglia 1,5, durata massima 20.

## Prezzo mancante
Se manca p (nessun minuto fra 10:50 e 10:59) quel giorno la coppia non ha segnale. Entrata: primo minuto fra 11:01 e 11:10, altrimenti non si entra. Uscita:
primo prezzo dalle 11:01 in poi. I giorni saltati si contano.

## Quote e leva
Ogni posizione vale 1 volta il conto (10.000 $) al momento dell'entrata: **al massimo 5 volte** in tutto. Esposizione su una valuta: può arrivare a 2 volte
(AUD, NZD, CAD, EUR); si scrive nei risultati quella davvero raggiunta. Il guadagno si converte in dollari con `dati.in_dollari`.

## Spese
`spese.differenza` per coppia e ora (ricarico di 0,01% per giro già dentro), `spese.scarto` per ogni ordine (0,002%), per 3 entro 5 minuti da un dato forte o da
una riunione. Interessi di ogni notte con `spese.notte`, tripli il mercoledì. La tabella ha tutte le coppie per il 2024: gli altri anni prima del calcolo.

## Conto a mente
Circa 7 entrate l'anno per coppia (stima, non contata), circa 35 in tutto. Spese per giro: ricarico 1 + differenza all'ingrosso circa 1,5 + scarti 0,4 = circa 3
punti base, più circa 10 notti di margine (0,75% l'anno: circa 2-3 punti) = **circa 6 punti base** (la differenza fra i tassi, a favore o contro, si aggiunge).
Se il ritorno rende in media 25 punti base lordi a operazione: 35 × 19 × 1 volta il conto = **circa 7% l'anno**. Nessuno studio dà questo numero: è un'ipotesi.
Come può chiudere in guadagno ogni anno: tante piccole correzioni in cinque cambi che si muovono poco, spese piccole rispetto al movimento cercato; il pericolo è
un anno in cui un cambio cammina in un verso solo. Probabilità di passare l'esame stimata: **0,08**.

## Esame (2016-2024)
Con `ricerca/esame.py`, serie del guadagno netto del conto per ogni giorno di `dati.calendario()`, posizioni aperte valutate ogni giorno: guadagno netto positivo
dopo tutte le spese; **nessun anno dal 2016 al 2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le tre versioni
di questa prova. Si giudica la versione A. Accanto, senza decidere: per coppia, per anno, operazione peggiore, discesa massima, differenza doppia, 15 gennaio
2015 (fuori periodo: EURCHF), 24 giugno e 7 ottobre 2016 (EURGBP), 3 gennaio 2019, 5 agosto 2024.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice, versione A. Passa se: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa massima non oltre 1,5 volte.

## Cosa la farebbe fallire
Movimenti lunghi in un verso (il referendum inglese del 2016, il franco che si rafforza, banche centrali che vanno in direzioni opposte): senza stop le perdite
sono poche ma grandi; guadagno concentrato in una sola coppia; meno di 20 operazioni l'anno.
