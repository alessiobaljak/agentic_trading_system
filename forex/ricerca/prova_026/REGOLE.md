# Prova 026: la candela estrema senza notizie che torna indietro (in giornata, candele da 1 e 4 ore)

Scritta il 1° gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato: i prezzi sono serviti solo a contare le candele (2016-2024).

## Perché dovrebbe funzionare
Una candela molto più grande del solito, in un'ora senza notizie, viene spesso da qualcuno che deve comprare o vendere subito (ordine grosso, chiusura forzata, protezioni che scattano). Chi gli sta di fronte vuole un premio: il prezzo va oltre il giusto e poi rientra in parte. Paga chi ha fretta.
Fonti: S. Nagel, «Evaporating liquidity», Review of Financial Studies, 2012 (sulle azioni: il ritorno a breve è il compenso di chi offre liquidità e cresce quando c'è tensione); C. Osler, «Stop-loss orders and price cascades in currency markets», Journal of International Money and Finance, 2005 (sulle valute: le protezioni scattano a catena). Nessuno dei due ha provato questa regola: i numeri di guadagno sotto sono un'ipotesi nostra.
Parenti nel registro: 13 (ritorno dopo il cambio di riferimento di Londra) e 19 (rientro dentro le bande). La domanda qui è diversa: qualunque ora senza notizie, solo candele rare per quell'ora.

## Dati
Prezzi a un minuto 2016-2024 (`dati.py`, già scaricati); `banche_centrali.csv`; tassi e spese dei file comuni. Nessun dato nuovo.

## Gruppo di coppie, deciso prima
Le **28 coppie fra dollaro, euro, sterlina, yen, franco, dollaro canadese, australiano e neozelandese**. Le altre 20 si calcolano e si riportano a parte, e tutte le 48 anche una per una (posizione 1 volta il conto).

## Segnale
* Candele di ore con le scelte fisse (dalle 17:00 di New York, almeno 15 minuti per ora), note solo alla fine, sul prezzo di vendita. Corpo = chiusura / apertura − 1.
* Misura normale: mediana del valore assoluto del corpo delle candele della stessa coppia e della stessa ora nei 60 giorni di scambio **precedenti** (almeno 40). L'ora è quella di Londra per le candele di 1 ora, di New York per quelle di 4 ore.
* Estrema: valore assoluto del corpo ≥ K volte la misura normale.
* Si scarta: (solo 1 ora) la candela che comincia alle 8, 10, 14 di New York, alle 7, 9, 12 di Londra, alle 13 o 14 di Francoforte (ore dei dati e delle banche centrali); (tutte le versioni) la candela che contiene una decisione di banca centrale del file per una delle due valute, e la candela dopo.
* La candela deve finire fra le 19:00 del giorno prima e le 12:59 di New York.

## Entrata e uscita
* Si entra **contro** la candela al primo prezzo dopo la sua fine (entro 30 minuti, altrimenti niente). Candela in su: si vende; in giù: si compra.
* Obiettivo: il punto di mezzo fra apertura e chiusura della candela (ordine a limite). Se all'entrata il prezzo è già oltre, niente operazione.
* Protezione: oltre la chiusura, nel verso della candela, di un altro corpo intero (chi compra: 2×chiusura − apertura).
* Di chi ha comprato si guardano sul prezzo di vendita; di chi ha venduto sul prezzo d'acquisto (`vendita × (1 + differenza)`). Nello stesso minuto vale la protezione. Apertura oltre la protezione: si esce all'apertura.
* Uscita a tempo: 4 ore dopo l'entrata (versione C: 12 ore), comunque entro le 15:55 di New York. Se manca il prezzo si esce al primo dopo; se passano le 17:00 si conta la notte.
* Una sola posizione per coppia alla volta. Settimana del venerdì: vale il limite delle 15:55.

## Quote e leva
Ogni operazione 0,2 volte il conto. Somma aperta al massimo 5 volte (25 posizioni): le nuove oltre il limite si saltano, in ordine di tempo; allo stesso istante prima il multiplo più alto. Si scrive l'esposizione massima raggiunta su ogni valuta (uno scossone dello yen può mettere tutto sullo yen).

## Spese
`spese.differenza` all'ora in cui si compra, `spese.scarto` su ogni ordine, per 3 entro 5 minuti nelle ore e nelle riunioni elencate in `forex/README.md`, `spese.notte` se si passa le 17:00. Se si vende lira turca: anche il conto con l'interesse più alto di 20 punti (gruppo delle altre 20).

## Versioni
| | candela | K | tenuta |
|---|---|---|---|
| **A (fissata)** | 1 ora | 5 | 4 ore |
| B | 1 ora | 8 | 4 ore |
| C | 4 ore | 4 | 12 ore |

## Casi contati (media l'anno per coppia, senza l'esclusione delle decisioni di banca centrale)
A: 67 nel gruppo (circa 1.870 operazioni l'anno), 117 nelle altre. B: 18 (circa 500), 41. C: 37 (circa 1.040), 46.
Corpo mediano nel gruppo: 0,29% (A), 0,46% (B), 0,53% (C). Spesa media di un giro nel gruppo: 0,032% (differenza più due scarti).

## Conto a mente (ipotesi: non c'è uno studio su questa regola)
A: 1.870 × 0,2 = 374 volte il conto scambiate l'anno; spese 374 × 0,032% = **12%** l'anno. Se il guadagno prima delle spese è il 15% del corpo (0,044% a operazione) restano circa **+4,5%** l'anno; se è il 10% si perde circa 1%; se è il 20% si fa circa +10%.
Ogni anno in guadagno è possibile perché le operazioni sono migliaia e sparse su 28 coppie, se il rientro medio supera la spesa con margine. Probabilità stimata di passare l'esame: **6 su 100**.

## Esame (2016-2024)
Serie giornaliera del gruppo su `dati.calendario()`, posizioni aperte valutate ogni giorno, `esame.esame` con i tre Sharpe delle versioni. Passa solo con: guadagno netto positivo dopo tutte le spese, **nessun anno in perdita**, t robusto almeno 3, probabilità che non sia fortuna almeno 0,80. Una coppia da sola passa solo contando tutte le 48. Accanto: mesi in guadagno su 100, 15 gennaio 2015 (non calcolabile: spese non misurate, si dice), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, peggiore perdita dentro il giorno, differenza doppia, quota di guadagno per valuta, guadagno medio per operazione prima e dopo le spese, giorni saltati del 2023.

## 2025-2026 (solo se passa esame e revisione)
Stesso codice, versione A. Passa con guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Guadagno prima delle spese sotto 0,03% a operazione; un anno in perdita (anni con grandi tendenze e crisi: 2016, 2020, 2022); guadagno che viene quasi tutto dalle ore con differenza larga e sparisce con la differenza doppia; guadagno che viene da una sola valuta.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. Accanto all'esame, `mesi_in_guadagno`. I rendimenti delle coppie da sole si scrivono **all'anno**, non sui nove anni.
* **Coppia da sola**: versione A, `sharpe_versioni` = gli Sharpe di tutte le coppie calcolate nelle tre versioni; `per_coppia.csv`.
* Letture: (1) le 28 con le tre versioni **decidono**; (2) le altre 20 insieme, versione A, esame loro; (3) ognuna delle 48 da sola.
* La tabella delle differenze non entra nel segnale: la condizione «all'entrata il prezzo è già oltre l'obiettivo» si guarda sul prezzo del lato che chiude.
