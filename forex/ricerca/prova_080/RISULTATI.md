# Prova 80: risultati della ricerca nei dati, dentro la giornata

Ricerca fatta il 2 gennaio 2027 dalle 12:17 alle 13:50 UTC, solo sugli anni 2016-2020 (il 2013-2015 dà storia ai segnali). Il 2021-2024 non è stato letto. Tutti i numeri sono dopo le spese di `forex/README.md`, se non è scritto altro. Non è un giudizio: il giudizio lo calcola un altro.

## Riepilogo
* **Trovate tre ricette**, congelate in `ricette.py`. Provate 59 famiglie e circa 189.000 versioni (`varianti.csv`).
* Quello che muove i soldi dentro la giornata, e che resta dopo le spese, è **una cosa sola: chi è obbligato a scambiare a un'ora precisa**. Ogni giorno al cambio di Londra delle 16:00, e a fine mese chi ha azioni americane coperte dal cambio.
* Ore fisse, tendenze, rotture dell'intervallo, notizie, borsa e petrolio come segnale, emergenti, notte, Tokyo, modelli che imparano: il movimento spesso c'è, ma vale quanto la spesa o meno.

| Ricetta | Punti l'anno | 2016 | 2017 | 2018 | 2019 | 2020 | Discesa | t robusto | Sharpe | Mesi in guadagno su 100 | Ordini |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **1** cambio di Londra + fine mese + vigilia della banca centrale americana | 48,1 | 50,6 | 50,2 | 28,9 | 28,9 | 88,9 | 8,9 | 5,2 | 2,34 | 77 | 5.181 |
| **2** solo cambio di Londra | 22,2 | 11,0 | 16,2 | 13,2 | 21,1 | 53,7 | 13,2 | 3,4 | 1,53 | 68 | 4.591 |
| **3** solo fine mese | 20,2 | 40,8 | 29,8 | 4,5 | 15,1 | 13,9 | 8,5 | 3,9 | 1,77 | 68 | 928 |

Questi sono gli anni in cui le regole sono state scelte: da soli non provano niente, e il 2021-2024 va atteso più basso.

## La prova come è scritta
Terreno in `REGOLE.md`: dove si muovono i soldi dentro la giornata, tutte le 48 coppie, tenute da un minuto a un giorno, conto 10.000 $, leva fino a 5 volte, discesa fino al 30%. Da consegnare da una a tre ricette congelate.

## Le ricette per intero, in parole semplici
Ora di Londra. Solo ordini a mercato. 42 coppie: tutte tranne i tre cambi legati, dollaro-lira ed euro-lira.

**A. Il cambio di Londra (ricette 1 e 2).** Ogni giorno alle 16:01 si guarda quanto si è mossa ogni coppia dalle 15:30 alle 16:00 e si scambia **contro** quel movimento: ci si aspetta che ne torni indietro circa un quinto. La parte esatta si aggiorna ogni 1° gennaio con tutti i giorni dal 16 febbraio 2015 in poi (parte da 0,20, che pesa come 250 giorni). Si chiude tutto alle 9:00 della mattina dopo.

**B. La fine del mese (ricette 1 e 3).** Si guarda se la borsa americana è salita o scesa dalla fine del mese prima. Se è salita: alle 16:01 del terzultimo e del penultimo giorno di scambio si vendono dollari contro tutte le valute; alle 16:01 dell'ultimo giorno si gira e si comprano dollari, e si chiude alle 14:50 del primo giorno del mese nuovo. Se è scesa, tutto al contrario. L'attesa cresce con la borsa del mese: piena al 2%, una volta e mezza dal 3% in su.

**C. La vigilia della banca centrale americana (solo ricetta 1).** Alle 16:01 del giorno prima della riunione si vendono dollari, e si chiude alle 18:45 del giorno della riunione, un quarto d'ora prima dell'annuncio.

**Quanto.** Le quote sono quelle che rendono massimo: guadagno atteso, meno 1,25 volte la spesa di un giro, meno il rischio (covarianza delle ultime 120 notti, avversione 10). Le gambe opposte si annullano e non si pagano. Somma delle posizioni al massimo 5 volte il conto, nessuna valuta (dollaro escluso) oltre 3 volte. Se l'attesa non supera la spesa non si scambia.

**Ordine**: 1, poi 2, poi 3. La 2 e la 3 sono i due pezzi della 1 da soli: dicono quale dei due motivi regge.

## Implementazione
* Ricette: `ricette.py` (un file solo, legge i dati solo con `anni_di_ricerca`). `PYTHONPATH=. python3 -m forex.ricerca.prova_080.ricette N` impiega circa 70 secondi e scrive `serie_ricetta_N.csv`, `dettaglio_ricetta_N.csv.gz`, `operazioni_ricetta_N.csv.gz` (senza prezzi).
* Ricerca: un programma per famiglia, `f1_...py` - `f65_...py`; pezzi comuni `comune.py`, `motore.py`, `pannelli.py`, `minuto.py`, `ottimo.py`, `prove.py`. `motore_prove.py` e `motore_lotti.py` sono copie di lavoro, non ricette.
* Controllo indipendente: `controllo.py` rifà il conto ordine per ordine dai minuti.
* Salvataggio di partenza: `0466106e`. I file di questa ricerca non sono ancora salvati: nessun salvataggio fatto da me. Semi fissi nei programmi che tirano a sorte.

## Versioni provate
59 famiglie, circa 189.000 versioni, elencate con il loro esito in `varianti.csv`, più le tre ricette. Dentro ci sono anche le ricerche su segnali mescolati e i vicini delle ricette.

## Risultati per ricetta e per anno
Punti del conto, somma dei giorni (la tabella in alto è composta).

| Ricetta | Voce | 2016 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|
| 1 | prima delle spese | 51,3 | 51,4 | 36,9 | 35,1 | 77,7 |
| 1 | spese | 7,0 | 9,0 | 10,0 | 8,9 | 10,9 |
| 1 | interessi della notte | -0,9 | -0,7 | -0,3 | +0,1 | -1,1 |
| 1 | dopo | 43,4 | 41,7 | 26,5 | 26,3 | 65,7 |
| 2 | prima delle spese | 17,9 | 23,6 | 21,9 | 26,8 | 55,7 |
| 2 | dopo | 11,8 | 15,7 | 13,0 | 19,6 | 44,6 |
| 3 | prima delle spese | 37,3 | 28,5 | 6,7 | 16,7 | 16,1 |
| 3 | dopo | 35,4 | 26,5 | 4,8 | 14,3 | 13,8 |

| Misura | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|
| Guadagno medio per giro, prima e dopo le spese (punti base) | 11,8 e 9,5 | 8,3 e 5,9 | 19,6 e 17,7 |
| Giorni con posizioni su 1.297 | 1.050 | 999 | 228 |
| Leva media e massima | 1,95 e 5 | 1,36 e 5 | 0,78 e 5 |
| Trimestri in perdita su 20 | 2 | 3 | 3 |
| Giorno peggiore | -4,8 | -4,8 | -4,0 |
| Notte peggiore, minuto per minuto dall'entrata | -6,6 (10 febbraio 2016) | -6,6 | -4,3 (28 novembre 2018) |
| Sharpe con spese doppie, e anni | 1,84 (36,9 38,9 10,1 8,4 47,3) | 0,92 (2,5 1,8 0,8 9,1 22,5) | 1,69 (36,9 27,2 2,6 12,8 11,2) |
| Sharpe se alle 16:01 la spesa fosse il triplo | 1,96 | 1,11 | 1,64 |
| Coppie in guadagno | 31 su 38 | 30 su 38 | 8 su 8 |
| Chiusure slittate per un buco | 7 | 3 | 3 |

Giorni famosi, ricetta 1: 24 giugno 2016 **+11,7** (fortuna: la posizione era dalla parte giusta; senza quel giorno il 2016 fa comunque 34,8), 7 ottobre 2016 +0,2, 3 gennaio 2019 -0,9, 18 marzo 2020 -4,3. Il 15 gennaio 2015 e il 5 agosto 2024 sono fuori dagli anni letti.

Da dove viene il guadagno della ricetta 1, mezza operazione per ogni gamba: dollaro 39 su 100, sterlina 18, euro 13, franco 11, australiano 7, il resto sotto 5. I 239 giorni di fine mese danno 18 punti l'anno, gli altri 22.

## La stessa ricerca su segnali mescolati
* **La scansione automatica** (ogni quarto d'ora, 5 lunghezze, 4 durate, pendenza imparata solo dagli anni prima: 1.505 versioni). Con i segnali veri la migliore è il cambio di Londra, Sharpe 1,34. Rifatta intera quattro volte con i segnali scambiati fra i giorni, la migliore con leva vera fa 0,62, 0,63, 0,12 e 0,51.
* **Il solo cambio di Londra**, segnale scambiato fra i giorni, 200 volte: Sharpe medio -1,03, massimo 0,07, contro 1,53 vero.
* **La fine del mese**: in 2.000 giri con il segno della borsa tirato a sorte, scegliendo ogni volta i tre giorni migliori del mese e il verso migliore, il t dell'insieme è 2,98 in media e 4,70 al massimo. Vero: 4,78, e i tre giorni scelti dai dati sono proprio gli ultimi tre di fila.
* Borsa, oro e petrolio come segnale: 44.730 versioni, 2,7 su 1.000 oltre t 3, cioè quante ne fa il caso. Serve da controllo: il metodo non trova cose dove non ci sono.

## Chi paga, e che cosa si è visto muoversi
1. **Il cambio di Londra.** Dalle 15:30 il prezzo va da una parte, accelera alle 15:52, si ferma alle 16:02 e mezza, quando finisce la finestra, e torna indietro: un sesto in due ore, un quarto entro la mattina. Succede nel 2016, 2017, 2018, 2019 e 2020 (da 16 a 30 centesimi del movimento), su 43 coppie su 45, uguale per chi compra e per chi vende, in proporzione all'ampiezza. Nel 2013-2014, con la finestra di un minuto, quasi non c'era. **Pagano** i fondi che devono scambiare a quel cambio qualunque sia il prezzo. Una prova in più: la parte del movimento che si spiega con borsa e oro non torna indietro, il resto sì.
2. **La fine del mese.** Quando la borsa americana è salita, il dollaro scende negli ultimi due giorni (12 e 13 punti base al giorno contro il paniere) fino alle 16:01 dell'ultimo, e poi risale di circa 20 punti base entro le 15:00 del giorno dopo, in tutti e cinque gli anni. Cresce con la borsa: niente sotto l'1%, circa 14 punti base fra 1% e 3%, da 18 a 24 oltre il 3%. I pochi casi del 2014-2015 (undici-tredici) dicono la stessa cosa per il penultimo e l'ultimo giorno, non per il terzultimo. **Pagano** i fondi che devono rifare la copertura. Lo stesso segno si vede, piccolissimo, anche negli altri giorni: dopo cinque giorni di borsa in salita il dollaro scende fra le 15:30 e le 16:01 (t 4,9).
3. **La vigilia della banca centrale americana.** Dollaro giù di 17 punti base dal pomeriggio prima, cinque anni su cinque, ma solo 39 riunioni (t 3,2). Chi paga: non si capisce bene; forse chi si libera dei dollari prima del rischio. È il pezzo più debole.
4. **Cose vere ma troppo piccole**: euro giù la mattina europea e su la sera; dollaro-yen su prima delle 9:55 di Tokyo nei giorni di pagamento e giù dopo; corona norvegese su fino alle 13:15 di Londra e giù dopo. Da 2 a 4 punti base, quanto costa un giro.

## Sensibilità alle versioni vicine
* **Minuto d'entrata** (ricetta 1, ricetta 2, ricetta 3). Alle 16:00: Sharpe 2,25, 1,47, 1,81. Alle 16:01: 2,34, 1,53, 1,77. Alle 16:02 con lo stesso segnale (un minuto di ritardo): 2,38, 1,58, 1,79. Alle 16:04: 1,83, 0,75, 1,67. Alle 16:16: 1,65, 0,57, 1,54. **La ricetta 2 va eseguita prima delle 16:02 e mezza**: dopo perde metà del guadagno.
* **Uscita** alle 8:00 o alle 10:00: 2,23 e 2,31; 1,44 e 1,44; 1,79 e 1,75.
* **Rischio**: avversione 7 o 15, tetto 3 o 4, covarianza su 60 o 250 notti, prudenza 1 o 1,5: ricetta 1 fra 2,19 e 2,37, ricetta 2 fra 1,39 e 1,56, ricetta 3 fra 1,69 e 1,81; nessun anno in perdita in nessuna.
* **Il tetto di 3 volte per valuta costa**: senza, la ricetta 1 fa 58,5 punti l'anno invece di 48,1. È stato tenuto perché con 5 volte su una moneta sola un salto del 10% costerebbe mezzo conto.
* **Pendenza imparata solo dagli anni prima**, senza il punto di partenza di 0,20: Sharpe 2,41 e 1,60. Quel punto di partenza non gonfia i risultati.
* **Protezioni e obiettivi** sulla notte (39 forme, ricetta 2): lo Sharpe va da 0,06 a 1,73 contro 1,56 di chi aspetta la mattina; le protezioni strette peggiorano. Non usati.
* **Lotti interi** da 1.000 unità su 10.000 $: nessuna differenza. **Il 10% dei prezzi tolto a caso**: 2,12, 1,19, 1,92.

## Anomalie e possibili errori
* **Il 2020 vale molto** (89 punti su 5 anni nella ricetta 1, 54 nella 2). Senza le otto settimane dal 20 febbraio al 15 aprile lo Sharpe della ricetta 1 resta 2,36.
* **La spesa alle 16:01 è quella media dell'ora**: la tabella non dice quanto è larga la differenza in quel minuto. Con il triplo la ricetta 1 regge, la 2 si indebolisce molto.
* Il 30 novembre 2020, ultimo giorno del mese, mancano i prezzi del pomeriggio: le posizioni si chiudono al primo prezzo dopo (4 delle 7 chiusure slittate) e la gamba dopo l'ultimo cambio non parte.
* Conto rifatto ordine per ordine: differenza di 0,2-0,5 punti su tutti i cinque anni insieme, perché il motore tiene le unità di valuta e il controllo riparte dal valore in dollari a ogni ordine.
* Dati tagliati al 17 agosto 2017 e al 28 novembre 2019: decisioni e guadagni identici fino a quel giorno, quindi niente futuro.
* Un primo motore chiudeva alle 14:50 anche le posizioni del penultimo e dell'ultimo giorno del mese, contro quanto volevo; corretto prima di congelare (da 2,07 a 2,21 senza la vigilia).
* Un comando che avrebbe letto l'intestazione del registro di un'altra prova è stato fermato dal blocco (`AMBIGUITA.md`).

## Versioni non previste che proporrei (non eseguite)
Nessuna da calcolare adesso. Nel paper si potrebbe misurare la differenza vera fra i prezzi alle 16:01 di Londra, che qui è solo stimata.

## Domande aperte
1. Quanto è larga davvero la differenza fra i prezzi fra le 16:00 e le 16:02 di Londra? Gli archivi con i due prezzi lo direbbero; qui non li ho aperti perché il modulo dei dati di ricerca non li dà.
2. Il mercato dal 2021 può essersi adattato: lo dirà il giudizio.

## Letture scelte
Tutte in `AMBIGUITA.md`, con l'ora e il posto di ogni spesa.

## Fatti per la scheda
* Il 30 novembre 2020 alle 16:01 di Londra mancano i prezzi di euro, sterlina, yen e dollaro canadese contro dollaro: l'ultimo giorno di quel mese non si può scambiare al cambio di Londra (2 gennaio 2027).
* La finestra del cambio di Londra delle 16:00 è di cinque minuti (15:57:30-16:02:30) dal 15 febbraio 2015; prima era di un minuto (2 gennaio 2027).
* `SPXUSD` al minuto comincia nel 2016 e `tassi.csv` il 28 dicembre 2015: un modello che li usa come segnali non ha storia per il 2016 (2 gennaio 2027).
