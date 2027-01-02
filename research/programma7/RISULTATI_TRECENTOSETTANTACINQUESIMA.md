# Prova 375: risultati (vicinanza al massimo di 52 settimane fra le monete)

## Riepilogo
**Nessuna delle tre versioni passa l'esame**, né con 1.000 né con 10.000 USDT. Solo 2021-2024; il periodo chiuso non è stato aperto. Le discese al minuto non sono state rilette (si fa solo per chi passa); niente scaricato.

| Versione | netto composto | netto (somma settimane) | 2021 | 2022 | 2023 | 2024 | t robusto (soglia 3) | probabilità che non sia fortuna (soglia 0,80) | discesa più grande | Sharpe 52 sett. / 365 g |
|---|---|---|---|---|---|---|---|---|---|---|
| A (principale) | -2,1% | +13,6 | +22,9 | +1,2 | +5,3 | -15,8 | 0,26 | 0,60 | -39,7% | 0,12 / 0,12 |
| B | -12,7% | -0,9 | +10,2 | +3,4 | +1,4 | -15,8 | -0,02 | 0,49 | -37,3% | -0,01 / -0,04 |
| C | +102,0% | +85,5 | +114,1 | -19,4 | +13,1 | -22,3 | 1,40 | 0,92 | -39,7% | 0,77 / 0,80 |

Gli anni in questa tabella sono la somma delle settimane, come li legge l'esame.

Condizioni dell'esame, versione per versione:
* A: netto positivo sì (+13,6); ogni anno positivo NO (negativi 2024); t robusto NO (0,26); probabilità da 0,80 NO (0,60).
* B: netto positivo NO (-0,9); ogni anno positivo NO (negativi 2024); t robusto NO (-0,02); probabilità da 0,80 NO (0,49).
* C: netto positivo sì (+85,5); ogni anno positivo NO (negativi 2022, 2024); t robusto NO (1,40); probabilità da 0,80 sì (0,92).

## La prova come è scritta
Regole: `research/programma7/TRECENTOSETTANTACINQUESIMA.md` (comprese le voci chiuse prima del calcolo) e metodo. Ogni lunedì: le 100 monete più scambiate, tolte quelle con meno di 180 giorni; vicinanza = chiusura di domenica / chiusura più alta degli ultimi 364 giorni. Quinto vicino comprato; A vende il quinto lontano; B tiene quattro gruppi per 4 settimane; C vende Bitcoin. Ordini a mercato, lordo 100%, nessuna leva.

## Implementazione
`research/programma7/trecentosettantacinquesima.py` (non salvato in git; commit di partenza 47de3dd9). Comando: `python3 -m research.programma7.trecentosettantacinquesima`. Seme 375. Risultati in `research/programma7/risultati_trecentosettantacinquesima/`.

Controlli sul programma:
* conteggi delle monete ammesse (minimo / mediana / massimo): 2021 31 / 75,0 / 91; 2022 87 / 91,0 / 96; 2023 78 / 86,5 / 96; 2024 75 / 80,0 / 85; per lato almeno 6. Tornano con le regole.
* 208 lunedì; classifica identica cancellando i dati dalla decisione in poi (un lunedì ogni 13);
* la somma delle operazioni torna con il conto, e la somma dei due lati con il netto;
* un rifacimento indipendente e semplice (senza minimi né passi, funding del pannello) dà A +7,3% e C +104,9%, contro +6,5% e +105,5% del programma con 10.000 USDT;
* nessuna ora o funding mancante; `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 passati.

## Versioni provate
Tre (A, B, C), più un controllo (A senza il filtro dei 180 giorni). Registro: `research/trials/trecentosettantacinquesima.csv` (4 righe).

## Risultati per versione e per anno
Conto da 1.000 USDT. Valori in punti percentuali del conto (somma dei giorni), salvo «composto». Funding: **+ vuol dire incassato**.

### Versione A
| Anno | composto | netto | lordo | spese | funding | lato comprato | lato venduto | operazioni (entrate) | durata media (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +18,0% | +23,6 | +21,6 | 2,6 | +4,5 | +125,5 | -101,9 | 366 (400) | 20 | 40,7% | +34,4% | -26,2% |
| 2022 | -0,4% | +1,7 | +1,1 | 1,1 | +1,6 | -54,2 | +55,9 | 205 (206) | 49 | 42,9% | +31,3% | -22,8% |
| 2023 | +2,4% | +4,2 | -5,8 | 1,2 | +11,2 | +55,6 | -51,4 | 256 (251) | 57 | 45,3% | +29,9% | -18,5% |
| 2024 | -18,6% | -16,9 | -18,1 | 2,1 | +3,3 | +15,5 | -32,4 | 424 (394) | 30 | 40,8% | +24,4% | -19,7% |

* Totale: lordo -1,1, spese 6,9, funding +20,7, netto +12,6; lato comprato +142,4, lato venduto -129,8; conto finale 979 USDT. Lordo composto -14,6%.
* 1251 operazioni (668 comprate, 583 vendute); costo medio per scambio 0,070%.
* Uscite: ribilancio 1212, moneta sparita 6, uscita rimandata 1, fine periodo 32.
* Ordini eseguiti 4243; saltati per il minimo 3056, per il passo 187, per moneta ferma 1; monete sparite 6; giorni con funding stimato 0.
* Discesa ai prezzi peggiori del giorno -42,5%; giorno peggiore -24,6%. Sbilancio fra comprato e venduto dopo gli ordini: medio -3,9%, massimo +13,2% del conto. Posizione più grande 17,6% del conto. Operazioni in perdita per più del loro valore massimo: 11.
* Cinque perdite peggiori: 1000PEPEUSDT venduta -142 USDT; SXPUSDT venduta -84 USDT; XRPUSDT venduta -70 USDT; ETCUSDT venduta -67 USDT; ONTUSDT venduta -64 USDT.

### Versione B
| Anno | composto | netto | lordo | spese | funding | lato comprato | lato venduto | operazioni (entrate) | durata media (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +7,3% | +10,9 | +8,4 | 1,1 | +3,6 | +89,6 | -78,7 | 186 (227) | 54 | 37,6% | +42,3% | -36,6% |
| 2022 | +1,7% | +3,4 | +2,7 | 0,6 | +1,4 | -57,1 | +60,5 | 139 (137) | 99 | 39,6% | +39,5% | -32,4% |
| 2023 | -1,6% | +0,0 | -5,2 | 0,6 | +5,9 | +48,4 | -48,4 | 145 (157) | 111 | 46,2% | +26,7% | -23,5% |
| 2024 | -18,7% | -17,6 | -19,8 | 1,0 | +3,2 | +12,4 | -30,0 | 299 (248) | 75 | 42,5% | +31,1% | -28,9% |

* Totale: lordo -14,0, spese 3,4, funding +14,1, netto -3,3; lato comprato +93,4, lato venduto -96,6; conto finale 873 USDT. Lordo composto -21,6%.
* 769 operazioni (415 comprate, 354 vendute); costo medio per scambio 0,070%.
* Uscite: ribilancio 712, moneta sparita 10, uscita rimandata 1, fine periodo 46.
* Ordini eseguiti 5004; saltati per il minimo 4279, per il passo 388, per moneta ferma 28; monete sparite 10; giorni con funding stimato 1.
* Discesa ai prezzi peggiori del giorno -41,5%; giorno peggiore -22,6%. Sbilancio fra comprato e venduto dopo gli ordini: medio -5,1%, massimo +12,3% del conto. Posizione più grande 16,2% del conto. Operazioni in perdita per più del loro valore massimo: 13.
* Cinque perdite peggiori: 1000PEPEUSDT venduta -119 USDT; XRPUSDT venduta -89 USDT; DOGEUSDT venduta -83 USDT; SXPUSDT venduta -82 USDT; OMGUSDT venduta -57 USDT.

### Versione C
| Anno | composto | netto | lordo | spese | funding | lato comprato | lato venduto | operazioni (entrate) | durata media (giorni) | vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +180,7% | +111,5 | +115,9 | 1,5 | -2,9 | +127,5 | -15,9 | 201 (217) | 18 | 39,8% | +45,7% | -17,0% |
| 2022 | -17,4% | -17,3 | -22,7 | 0,6 | +6,0 | -56,5 | +39,2 | 101 (102) | 45 | 26,7% | +32,9% | -14,6% |
| 2023 | +12,1% | +13,0 | +2,7 | 0,7 | +11,0 | +58,1 | -45,1 | 131 (129) | 57 | 35,9% | +33,0% | -14,2% |
| 2024 | -22,3% | -22,9 | -22,5 | 1,2 | +0,7 | +13,6 | -36,5 | 239 (224) | 26 | 30,5% | +24,9% | -13,4% |

* Totale: lordo +73,4, spese 3,9, funding +14,9, netto +84,3; lato comprato +142,7, lato venduto -58,4; conto finale 2020 USDT. Lordo composto +80,9%.
* 672 operazioni (672 comprate, 0 vendute); costo medio per scambio 0,069%.
* Uscite: ribilancio 654, moneta sparita 2, fine periodo 16.
* Ordini eseguiti 2585; saltati per il minimo 1145, per il passo 33, per moneta ferma 0; monete sparite 2; giorni con funding stimato 0.
* Discesa ai prezzi peggiori del giorno -42,2%; giorno peggiore -27,0%. Sbilancio fra comprato e venduto dopo gli ordini: medio +1,0%, massimo +7,0% del conto. Posizione più grande 62,1% del conto. Operazioni in perdita per più del loro valore massimo: 0.
* Cinque perdite peggiori: CELRUSDT comprata -42 USDT; SRMUSDT comprata -40 USDT; ALGOUSDT comprata -40 USDT; ATOMUSDT comprata -40 USDT; DOTUSDT comprata -38 USDT.

## Anche con 10.000 USDT
| Versione | netto composto | netto (somma sett.) | 2021 | 2022 | 2023 | 2024 | t robusto | probabilità | discesa | saltati per il minimo |
|---|---|---|---|---|---|---|---|---|---|---|
| A | +6,5% | +21,4 | +27,8 | -3,8 | +9,1 | -11,7 | 0,42 | 0,66 | -34,6% | 545 |
| B | +2,7% | +14,5 | +21,3 | -2,6 | +10,5 | -14,7 | 0,32 | 0,62 | -33,8% | 869 |
| C | +105,5% | +87,8 | +118,1 | -19,6 | +12,4 | -23,0 | 1,41 | 0,93 | -40,6% | 202 |

Nessuna passa nemmeno con 10.000. In A e B il 2022 diventa negativo.

## Controlli scritti prima (informano)
| Versione | netto | ritardo di un'ora | conto severo | senza i 5 giorni migliori | senza la settimana migliore |
|---|---|---|---|---|---|
| A | -2,1% | -6,2% | -11,8% | -29,8% | -15,4% |
| B | -12,7% | -14,6% | -17,0% | -31,5% | -23,1% |
| C | +102,0% | +97,3% | +95,5% | +36,3% | +71,5% |

Controllo a caso, 200 estrazioni (quante estrazioni fanno almeno quanto la strategia):

| Versione | sul netto composto | sullo Sharpe | sul lordo | mediana netto a caso | mediana lordo a caso | spese medie a caso |
|---|---|---|---|---|---|---|
| A | 44 su 200 | 32 su 200 | 115 su 200 | -27,2% | -8,3% | 22,7 |
| B | 116 su 200 | 74 su 200 | 176 su 200 | -7,6% | -3,2% | 5,3 |
| C | 0 su 200 | 0 su 200 | 11 su 200 | +10,6% | +22,5% | 12,0 |

Le estrazioni nuove ogni lunedì scambiano più della strategia e pagano più spese: sul netto il confronto la favorisce, per questo c'è il lordo.

### Monete appena quotate (solo A)
| Lato venduto | 2021 | 2022 | 2023 | 2024 | totale |
|---|---|---|---|---|---|
| con il filtro dei 180 giorni | -101,9 | +55,9 | -51,4 | -32,4 | -129,8 |
| senza filtro | -98,2 | +54,4 | -53,6 | -24,1 | -121,5 |

Il filtro toglie a ogni lunedì da 4 a 45 monete (media 16,7).

### Anni 2018-2020 a pronti (informa; il lato venduto a pronti non si poteva fare)
Dal 2018-04-02; lunedì in contanti: 1. Spese 0,15% per lato, nessun funding.

| Versione | conto | netto composto | 2018 | 2019 | 2020 | discesa | Sharpe | lato comprato | lato venduto |
|---|---|---|---|---|---|---|---|---|---|
| A | 1000 | +71,5% | +5,2% | -0,5% | +63,8% | -25,7% | 0,90 | +70,4 | -7,2 |
| A | 10000 | +68,5% | +1,0% | -1,1% | +68,7% | -25,6% | 0,88 | +69,6 | -8,3 |
| B | 1000 | +73,1% | +13,1% | -1,5% | +55,4% | -22,7% | 0,97 | +43,1 | +19,4 |
| B | 10000 | +68,6% | +12,4% | -5,9% | +59,4% | -25,2% | 0,93 | +40,0 | +19,6 |
| C | 1000 | -27,3% | -17,0% | -33,3% | +31,4% | -57,2% | -0,28 | +72,9 | -95,0 |
| C | 10000 | -32,4% | -16,1% | -38,2% | +30,5% | -59,4% | -0,37 | +64,4 | -93,7 |

## Sensibilità alle versioni vicine
Solo il confronto fra le tre versioni: A -2,1%, B -12,7%, C +102,0%. Tutte perdono nel 2024 (A -18,6%, B -18,7%, C -22,3%, composto). La differenza di C sta nel lato venduto (Bitcoin al posto delle monete lontane).

## Anomalie e possibili errori
* In A e B il lordo è negativo (-1,1 e -14,0): ciò che resta di positivo in A viene dal funding incassato (+20,7).
* Il controllo senza filtro dei 180 giorni dà netto composto +51,3% contro -2,1% di A. La differenza non viene dal lato venduto (tabella sopra) ma soprattutto dal lato comprato (+177,8 contro +142,4). È un controllo, non una versione dichiarata: non va usato per scegliere.
* Con 1.000 USDT i minimi saltano una parte grande degli ordini in A e B (conteggi sopra).
* La perdita singola più grande di A è 1000PEPE venduta, chiusa il 4 marzo 2024: circa 142 USDT. La liquidazione non è simulata; il conto non va mai vicino a zero.
* In C la posizione più grande (62% del conto) è probabilmente la copertura in Bitcoin; non l'ho verificato.
* Nessun errore trovato in motori, strumenti o dati.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte nel calcolo
* Operazione: l'anno è quello dell'uscita (le entrate si contano per anno d'entrata); la percentuale vinta o persa è sul valore massimo raggiunto dalla posizione.
* C: prezzo, spese e funding della copertura ripartiti fra le operazioni in proporzione al valore di fine giorno (per quelle chiuse nel giorno, al valore massimo). Il Bitcoin comprato e coperto non è un'operazione a sé.
* Lati: il salto dalla chiusura all'apertura va al lato di prima; la chiusura di un lato e l'apertura dell'altro pagano ognuna le proprie spese.
* Ritardo: ordini all'apertura delle 01:00, quote calcolate sul conto a quell'ora.
* Funding stimato: tre regolamenti da 0,05% a sfavore (un solo giorno, in B).
* Prezzi peggiori: minimo per le comprate e massimo per le vendute dello stesso giorno, tutte insieme.
* 2018-2020: si chiude all'apertura del 28 dicembre 2020.
* Controllo a caso: il generatore riparte dal seme 375 per ogni versione.

## Fatti per la scheda
* Con posizioni di circa 30 USDT, gran parte dei ritocchi settimanali di peso sta sotto il minimo di 5 USDT.
* Fra la fine di febbraio e il 4 marzo 2024 1000PEPEUSDT salì di diverse volte: una vendita anche piccola poteva costare oltre il 10% di un conto.
