# Prova 359 — vendere la moneta che Binance rende vendibile allo scoperto a pronti (idea 383)

Scritta il 1° gennaio 2027 da strategy-scout, prima di ogni calcolo di rendimento. Vale `METODO_PROVE.md`; qui solo quello che cambia.

## Fonte e perché
Miller, E. M., «Risk, Uncertainty, and Divergence of Opinion», Journal of Finance, 1977: se chi è pessimista non può vendere, il prezzo lo fanno gli ottimisti ed è troppo alto; quando si può vendere, scende.
Quando Binance rende una moneta prendibile in prestito sul margine, chi ne è pessimista e usa solo il mercato a pronti può venderla per la prima volta. Paga chi l'ha comprata al prezzo degli ottimisti.
Limiti dichiarati: le monete di questa prova hanno già il perpetuo, quindi vendere si poteva già (il perché è più debole che in Miller); l'arrivo sul margine permette anche di comprare a leva e può essere letto come una buona notizia.

## Parenti (solo nomi) e domanda diversa
Prova 180, prova 234, prova 103, idea 406, idea 229. Domanda nuova: il **primo** arrivo di una moneta fra quelle a margine è seguito da un calo rispetto al Bitcoin?

## Dati e disponibilità
`lettori.testi_annunci()`, `lettori.giornaliere()`, `lettori.ore()`, `lettori.funding()`: tutto in casa. L'annuncio è noto alla sua ora di pubblicazione. Gli annunci in casa sono scelti per parole del titolo: il «primo» arrivo è il primo fra quelli in casa, e può non essere il primo vero. Anni 2018-2020: la prova si dichiara senza (entrata a ore).

## Universo
Tutte le monete con un evento valido, anche tolte dopo dal listino (non le 100: la richiesta riguarda la moneta dell'annuncio). Bitcoin escluso.

## Segnale
Gli annunci si scorrono in ordine di tempo, dall'inizio (anche prima del 2021), di tutte le sezioni.
1. **Annuncio**: il titolo contiene `margin`; non contiene `remov|delist|tier|leverage|collateral|futures|portfolio`; contiene `\badds?\b|list` (senza distinzione fra maiuscole e minuscole).
2. **Monete nominate**: la parte prima della barra nelle coppie `X/(USDT|BTC|BUSD|BNB|USDC|FDUSD)` del testo; le parole `\b[A-Z0-9]{2,10}\b` del titolo fra «Add» o «Adds» e «on», «to» o «as»; le parole `\b[A-Z][A-Z0-9]{1,9}\b` entro 200 caratteri dopo «borrowable asset(s)», fino a «Margin».
3. **Evento**: la moneta compare per la prima volta (una moneta già nominata in un annuncio precedente non dà eventi, anche se allora non aveva il perpetuo) e ha un perpetuo in USDT (anche con `1000` o `1000000` davanti) con scambi il giorno prima dell'annuncio e 7 giorni prima di quel giorno: così non si misura la settimana di lancio del contratto.

## Ordini: entrata, uscita, tipo di ordine, spese
* **Entrata**: vendita allo scoperto a mercato del perpetuo all'apertura della prima candela di 1 ora che comincia almeno 60 minuti dopo la pubblicazione (si lascia passare la reazione alla notizia).
* **Uscita**: a mercato, a tempo, secondo la versione. Niente stop e niente obiettivo.
* Spese e funding come da metodo (chi è venduto incassa il funding positivo e paga quello negativo).

## Quote, posti, copertura
Ogni evento vale il 10% del conto del momento, al massimo 5 posizioni insieme (50%); più eventi nella stessa ora: prima il volume mediano più alto. Finiti i posti, l'evento si salta e si conta.
Copertura: perpetuo di Bitcoin comprato per la somma delle posizioni (totale al massimo 100% all'apertura); passo e residuo come da metodo.

## Versioni (tre, fisse)
* **A (principale)**: uscita dopo 7 giorni (il tempo perché il prestito si apra e chi è pessimista venda).
* **B**: uscita dopo 3 giorni (l'effetto è subito).
* **C**: uscita dopo 30 giorni (l'effetto è lento).

## Casi contati (solo conteggi, 2021-2024)
Coppie moneta-annuncio con la regola sopra; provvisori, contati con ricerche di parole e non riletti a mano. I posti occupati possono ridurli, soprattutto in C (da contare in verifica).

| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| eventi | 29 | 29 | 24 | 29 |
| istanti distinti | 12 | 16 | 17 | 17 |

Tutti gli anni sono sotto 30: **pochi casi**, scritto accanto al verdetto. La prova si fa lo stesso. Più monete nello stesso annuncio non sono prove indipendenti.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
1. **A caso**: stessi istanti, quote e durate, monete pescate fra quelle con il perpetuo da almeno 7 giorni e non nominate nell'annuncio; 200 estrazioni, seme 359.
2. Ritardo di un'ora (metodo, punto 46).
3. Senza copertura in Bitcoin.
4. Perdite peggiori, per operazione e per conto ai prezzi peggiori (la vendita è senza stop).
5. Solo le monete con il perpetuo da meno di 90 giorni contro le altre (descrittivo).
6. Venti annunci (5 per anno) riletti a mano: le monete estratte sono davvero quelle rese prendibili in prestito. Più di due sbagliati: si scrive accanto al verdetto.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (parte 1, punto 12).

## Che cosa la farebbe fallire
Le monete non scendono più di quelle a caso (il perpetuo aveva già tolto il vincolo); la buona notizia le fa salire; poche salite violente cancellano i guadagni; il funding pagato da chi è venduto se li mangia.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Solo le monete rese davvero prendibili in prestito** danno un evento: (a) nel titolo fra Add/Adds e on/to/as, (b) nella stessa frase prima di «borrowable» o di «as (a) new … asset», senza le coppie `X/Y`, (c) nella tabella «New Borrowable Assets». Le coppie nuove servono solo a segnare la moneta come già vista. Motivo: in 11 annunci su 20 riletti la regola scritta prendeva monete che ricevevano solo una coppia.
2. **Memoria delle monete già viste**: tutti gli annunci con `margin` e add/list, di tutte le sezioni, tolti solo `remov|delist`. Il filtro degli eventi resta quello scritto.
3. **Casi con queste due letture**: 18, 21, 17, 4 (60 in tutto), istanti 9, 13, 14, 4. **Pochi casi in tutti gli anni, pochissimi nel 2024.** Prima dei rendimenti le 60 monete si rileggono una per una sul testo; quelle sbagliate si tolgono e si scrive quali.
4. **Testo**: parole senza distinzione fra maiuscole e minuscole, sigle solo maiuscole, entità HTML sciolte.
5. **Contratto**: `X`, `1000X` o `1000000X` (non `1M`) con scambi a d−1 e d−8; BNX e TLM con la colonna viva in quei giorni; il nome resta «già visto» anche se dopo cambia contratto.
6. **Copertura**: a ogni ora con un'entrata o un'uscita il Bitcoin va alla somma del valore corrente delle posizioni aperte, in giù a 0,001. Se la somma è sotto un passo la posizione nuova si salta e si conta.
7. **Posti**: prima le uscite della stessa ora, poi le aperture; volume mediano sui 30 giorni fino a d−1, parità per nome; quota 10% del conto all'apertura della candela d'entrata.
8. **Bordi**: conta l'ora d'entrata, dal 1° gennaio 2021 al 31 dicembre 2024; quello che resta aperto si chiude all'ultima chiusura del 2024.
9. **Controllo a caso**: monete con scambi a d−1 e d−8, senza Bitcoin, senza quelle dell'annuncio e quelle già in posizione, stessi posti.
10. **Età del perpetuo**: dal primo giorno con scambi a d−1. La rilettura a mano del controllo 6 è sostituita dal punto 3.
