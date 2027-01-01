# Risultati della prova 364: i dollari digitali che entrano nei portafogli di Binance, e Bitcoin ed Ether

Calcolo del 1° gennaio 2027. Solo 2021-2024 (più il 2019-2020 a pronti, che informa). Regole: `TRECENTOSESSANTAQUATTRESIMA.md` (salvataggio `c27e057e`).

## Riepilogo
**Nessuna delle tre versioni passa l'esame.** Tutte perdono nel 2022 e hanno il t robusto sotto 3. Il periodo chiuso non va aperto.

| | A (7 giorni, principale) | B (28 giorni) | C (terzo più alto) | Riferimento |
|---|---|---|---|---|
| Netto composto | +103,6% | +99,7% | +106,7% | +154,5% |
| Somma delle settimane (esame) | +107,6% | +100,6% | +96,9% | +153,6% |
| Netto positivo (serve) | sì | sì | sì | |
| Ogni anno positivo (serve) | **no (2022)** | **no (2022)** | **no (2022)** | |
| t robusto (serve 3) | **1,19** | **1,16** | **1,34** | |
| Probabilità che non sia fortuna (serve 0,80) | 0,883 | 0,879 | 0,911 | |
| Sharpe su 52 settimane / 365 giorni | 0,63 / 0,62 | 0,63 / 0,61 | 0,69 / 0,67 | 0,61 / 0,68 |
| Discesa più grande (chiusure) | -60,2% | -63,1% | -57,0% | -76,0% |
| Discesa ai prezzi peggiori | -62,2% | -66,0% | -58,2% | -78,1% |
| Fa meglio del riferimento (composto e Sharpe settimanale) | no | no | no | |

Per anno, come li conta l'esame (media delle settimane per 52): A +72,5 / -47,7 / +49,7 / +33,1%; B +64,8 / -44,1 / +63,0 / +16,9%; C +60,0 / -30,9 / +39,7 / +28,1%.

Pochi casi (meno di 30 operazioni in un anno): A nel 2021 e 2023; B e C in tutti gli anni.

## La prova come è scritta
Flusso = variazione di un giorno dei saldi USDT più USDC di Binance su Ethereum (salti oltre 1 miliardo a zero). Il lunedì, con le righe fino alla domenica: A acceso se la somma di 7 giorni è sopra zero; B se quella di 28 giorni è sopra zero; C se il flusso di 7 giorni diviso il saldo di 7 giorni prima sta sopra il quantile 2/3 dei 52 lunedì precedenti. Acceso: 50% Bitcoin e 50% Ether, riportati alle quote ogni lunedì; spento: contanti. Ordini a mercato all'apertura, 0,05% più 0,01% per lato, funding vero. Conto da 1.000 USDT.

## Implementazione
* `research/programma7/trecentosessantaquattresima.py` (non ancora salvato in git).
* Risultati in `research/programma7/risultati_trecentosessantaquattresima/`: `risultati.json` (tutto il dettaglio), `settimane_A|B|C.csv`, `giorni_*.csv`, `operazioni_*.csv`, `riferimento_settimanale.csv`, `controllo_senza_azzerare.csv`.
* Dati: `lettori.saldi_ethereum`, `giornaliere`, `ore` (prezzo al regolamento), `funding`, `pronti_2018_2020`. Niente scaricato.

## Versioni provate
Tre (A, B, C), registrate in `research/trials/trecentosessantaquattresima.csv`, seme 364. Nel registro il commit è `018dff6a`, quello in cima al momento del calcolo: il programma non era ancora salvato. In più il controllo scritto «A senza azzerare i salti», che non è una versione.

## Risultati per anno (giorni veri, conto composto)
Lordo, spese e funding sono somme dei valori di ogni giorno in percentuale del conto (funding positivo = pagato).

| Ver. | Anno | Netto | Somma dei giorni | Lordo | Spese | Funding | Discesa | Ingressi | Operazioni | Durata (giorni) | Vinte | Vincita media | Perdita media | Costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | +88,5% | +77,2% | +95,2% | 1,6% | 16,3% | -21,6% | 13 | 26 | 10,8 | 62% | +12,9% | -6,5% | 1,5% |
| A | 2022 | -45,2% | -46,8% | -43,5% | 2,0% | 1,3% | -60,2% | 16 | 32 | 10,1 | 41% | +9,1% | -10,7% | 0,2% |
| A | 2023 | +55,2% | +49,2% | +55,9% | 1,2% | 5,5% | -17,9% | 10 | 20 | 15,4 | 35% | +11,6% | -3,6% | 0,4% |
| A | 2024 | +26,9% | +32,0% | +41,6% | 1,7% | 7,9% | -26,4% | 15 | 30 | 18,7 | 57% | +12,8% | -6,3% | 1,0% |
| B | 2021 | +78,8% | +67,9% | +83,9% | 0,8% | 15,1% | -32,3% | 7 | 14 | 12,0 | 71% | +15,8% | -6,3% | 2,6% |
| B | 2022 | -41,7% | -42,3% | -40,6% | 0,5% | 1,2% | -63,1% | 4 | 8 | 35,0 | 25% | +17,3% | -19,6% | 0,5% |
| B | 2023 | +77,6% | +63,3% | +69,5% | 0,5% | 5,7% | -14,6% | 4 | 8 | 26,2 | 75% | +9,1% | -3,5% | 0,7% |
| B | 2024 | +7,9% | +18,2% | +28,1% | 0,7% | 9,1% | -40,7% | 6 | 12 | 66,5 | 50% | +29,3% | -9,3% | 2,7% |
| C | 2021 | +70,3% | +64,0% | +77,5% | 1,4% | 12,0% | -17,5% | 12 | 24 | 9,3 | 67% | +11,3% | -7,7% | 1,2% |
| C | 2022 | -32,6% | -30,1% | -27,2% | 1,5% | 1,4% | -57,0% | 12 | 24 | 9,3 | 50% | +6,7% | -11,1% | 0,2% |
| C | 2023 | +41,4% | +38,4% | +42,2% | 1,0% | 2,8% | -17,9% | 9 | 18 | 15,6 | 50% | +11,6% | -3,3% | 0,5% |
| C | 2024 | +27,4% | +28,9% | +35,1% | 1,2% | 5,1% | -14,0% | 10 | 20 | 11,9 | 60% | +8,6% | -5,8% | 0,7% |
| Rif. | 2021 | +118,4% | +117,6% | +152,2% | 0,2% | 34,5% | -51,9% | | | | | | | |
| Rif. | 2022 | -64,5% | -77,7% | -75,2% | 0,0% | 2,5% | -67,5% | | | | | | | |
| Rif. | 2023 | +103,4% | +80,2% | +88,2% | 0,0% | 8,0% | -23,3% | | | | | | | |
| Rif. | 2024 | +61,6% | +63,0% | +75,4% | 0,1% | 12,3% | -38,2% | | | | | | | |

* Su quattro anni (somme): spese A 6,5%, B 2,6%, C 5,1%; funding A 31,1%, B 31,1%, C 21,2%, riferimento 57,2%.
* Uscite: tutte per «segnale spento».
* Peggiori operazioni (sul valore d'entrata): A -38,6 / -31,5 / -25,0%; B -47,7 / -30,9 / -25,0%; C -38,6 / -30,1 / -21,1%.
* Ordini saltati per i minimi (ritocchi settimanali): A 41, B 74, C 26. Un conto rifatto a mano, senza passi né minimi, dà somme di +109,4, +102,4 e +98,4% (scarto massimo di una settimana 0,7 punti).
* Conto mai a zero. Funding mancante o stimato: nessuno.
* Casi: uguali ai conteggi corretti delle regole (A 20, 24, 31, 30 settimane e 13, 17, 10, 14 ingressi; B 12, 20, 34, 38 e 7, 4, 5, 5; C 16, 17, 19, 17 e 12, 13, 8, 10).

## Controlli scritti prima (informano)
**Riferimento**: tutte le versioni hanno Sharpe settimanale un poco più alto e discesa più bassa, ma composto più basso. Non fanno meglio.

**Segnale spostato a caso** (200 estrazioni, seme 364):

| | A | B | C |
|---|---|---|---|
| Composto mediano spostato | +36,0% | +45,2% | +42,6% |
| Composto al 95° posto su 100 | +313% | +246% | +235% |
| Estrazioni uguali o meglio del vero (composto e Sharpe) | 24,5% | 29,5% e 27,5% | 26,0% |

Il segnale vero sta sopra la mediana, ma circa una rotazione su quattro fa altrettanto o meglio.

**A senza azzerare i salti**: netto composto +112,4% (contro +103,6%), somma +115,5%, discesa -66,8%, per anno +105,0 / -46,8 / +54,6 / +25,9%; 10 lunedì diversi. Il guadagno non dipende dai salti azzerati.

**Che cosa la farebbe fallire**, rendimento medio settimanale del riferimento nelle settimane accese e spente:

| | A | B | C |
|---|---|---|---|
| Accese / spente | +1,11% / +0,36% | +1,00% / +0,48% | +1,51% / +0,35% |
| Accese in discesa | 48 su 105 | 49 su 104 | 29 su 69 |

In tutto il periodo le settimane in discesa sono 102 su 208. Senza la settimana migliore il composto scende a +66,0% (A), +63,4% (B), +71,2% (C).

**2019-2020 a pronti** (spese 0,15% per lato, senza funding, fine il 27 dicembre 2020):

| | Primo lunedì | 2019 | 2020 | Totale | Discesa | Operazioni |
|---|---|---|---|---|---|---|
| A | 15 luglio 2019 | +5,1% | +35,5% | +42,4% | -54,3% | 32 |
| B | 5 agosto 2019 | -14,7% | +59,7% | +36,2% | -61,2% | 16 |
| C | 13 luglio 2020 | non c'è | +7,3% | +7,3% | -12,2% | 6 |
| Rif. | 15 luglio 2019 | -35,3% | +359,0% | +197,0% | -56,3% | |

## Sensibilità alle versioni vicine
Le tre versioni danno risultati simili: composto fra +100 e +107%, t fra 1,16 e 1,34, tutte negative solo nel 2022.

## Dieci giorni peggiori al minuto
Non fatto: si fa solo se una versione passa. Nessun minuto scaricato.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o nei dati.
* `asticella.esame` con `base` vuota stampa avvisi di numpy sui numeri non ufficiali, che non si usano. Il voto in vigore non ne è toccato.
* Difetti del dato (dalle regole): l'elenco dei portafogli di Binance è quello di oggi, nel 2021 nessuno lo aveva; alcuni salti di Tether sono cambi di rete; nel 2022 la conversione degli USDC ha toccato il saldo. Il risultato quindi non dice che il segnale fosse conoscibile così nel 2021.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
* Le scelte chiuse prima del calcolo, punti 1-8, applicate come scritte.
* Prezzo del funding: apertura dell'ora del regolamento.
* Rendimento di un'operazione: guadagno netto (ritocchi, spese e funding compresi) diviso il valore d'apertura.
* Nello spostamento a caso la decisione del 1° gennaio resta quella vera e il 30 dicembre si chiude; il confronto è sulle 208 settimane.
* 2019-2020: il riferimento parte dal primo lunedì di A; a pronti non ci sono i minimi del giorno, quindi non c'è la discesa ai prezzi peggiori.
* Controllo contro lo sguardo nel futuro: ogni lunedì rifatto con i saldi tagliati alla domenica dà lo stesso segnale.

## Fatti per la scheda
* Il funding pagato da chi tiene sempre metà Bitcoin e metà Ether nel 2021-2024 fu, sommando le percentuali giornaliere, circa il 57% del conto (34% nel solo 2021).
