# Prova 043: risultati sul 2001-2015

## Riepilogo
**Non confermata.** Passa una condizione su quattro.

| Condizione scritta prima | Numero | Esito |
|---|---|---|
| 1. Guadagno netto positivo | +86,9% in 15 anni, 4,3% l'anno (10.000 $ diventano 18.691 $) | sì |
| 2. Al massimo 3 anni in perdita | 6: 2003, 2005, 2008, 2011, 2013, 2015 | no |
| 3. t robusto da 2,0 | 1,63 | no |
| 4. Discesa non oltre 19% | 23,6% (fondo 11 dicembre 2015) | no |

Secondo le regole l'idea si chiude, senza ritocchi.

## La prova come è scritta
Vedi `REGOLE.md`; letture in `AMBIGUITA.md`. Ogni mese comprate le 4 valute col tasso più alto e vendute le 4 col più basso, 0,375 del conto ciascuna, contro dollaro; freno settimanale; cambio europeo delle 14:15 di Francoforte.

## Implementazione
`scarica.py` (dati tagliati al 31 dicembre 2015 in memoria), `motore.py`, `controllo_mano.py`, `corri.py`. Testa del repository al lancio: `aab7bda6`; i programmi non sono ancora salvati in git. Nessuna casualità nel calcolo; seme 43 per i controlli a campione. Uscite: `serie_A.csv`, `operazioni_A.csv.gz`, `per_valuta.csv`, `per_anno_A.csv`.

## Controlli sui dati (prima dei rendimenti)
* Buchi dei cambi: al massimo 2 giorni lavorativi per ogni valuta.
* Tutte le valute dal 2 gennaio 2001; peso messicano dal 2 gennaio 2008. Il freno ha 250 valori di storia già il primo giorno.
* Tassi contro le banche centrali, 9 su 9 uguali: 8 gennaio 2007 rand, sterlina, dollaro; 13 ottobre 2010 corona ceca, corona svedese, dollaro (punto di mezzo 0-0,25%); 29 luglio 2008 corona ceca, zloty, sterlina.
* Saltate perché la pagina non si legge da qui: peso messicano (serve un modulo), dollaro neozelandese (accesso negato), fiorino (pagina senza i valori).
* Tre operazioni rifatte a mano (yen venduto luglio 2008, rand comprato gennaio 2007, euro venduto ottobre 2009): cambio, differenza, scarto, interessi incassati e pagati uguali al programma. Il dettaglio con i prezzi è in `forex/ricerca/dati/p043/controllo_mano.txt`, fuori dal repository.

## Versioni provate
Una versione (A) e quattro conti accanto, tutti in `varianti.csv` (10 righe: il primo lancio si è fermato sul conto «dieci valute», vedi lettura 19; il secondo ha riscritto identiche le quattro righe già calcolate).

## Risultato della A
Operazioni 299, ordini 1.530. Settimane chiuse dal freno 208 su 783. Mesi in guadagno 48 su 100. Sharpe 0,42. Probabilità che non sia fortuna 0,95 (una sola versione; non è una delle condizioni). Leva 3,00 quando si apre, massimo a fine giornata 3,36.

Somma sui 15 anni, in percentuale del conto del giorno:

| Cambi | Interessi incassati | Interessi pagati | Differenza e commissione | Scarto |
|---|---|---|---|---|
| +26,9 | +63,7 | -8,3 | -8,2 | -1,7 |

### Anno per anno
| Anno | Netto % | Cambi | Interessi | Spese | Giorni chiusi |
|---|---|---|---|---|---|
| 2001 | +5,6 | -2,7 | +9,1 | -0,4 | 9 |
| 2002 | +34,9 | +24,5 | +6,5 | -0,7 | 58 |
| 2003 | -0,6 | -1,7 | +3,6 | -2,2 | 116 |
| 2004 | +12,7 | +8,2 | +4,8 | -0,6 | 80 |
| 2005 | -0,1 | -3,2 | +4,3 | -0,8 | 29 |
| 2006 | +2,8 | +0,5 | +3,1 | -0,5 | 80 |
| 2007 | +6,4 | +4,0 | +2,8 | -0,2 | 105 |
| 2008 | -6,9 | -8,3 | +2,7 | -1,1 | 155 |
| 2009 | +33,2 | +26,6 | +4,4 | -0,6 | 47 |
| 2010 | +3,4 | +1,2 | +3,5 | -0,5 | 40 |
| 2011 | -15,8 | -18,6 | +2,8 | -0,6 | 80 |
| 2012 | +14,9 | +11,2 | +3,9 | -0,2 | 0 |
| 2013 | -2,3 | -2,2 | +1,3 | -0,7 | 60 |
| 2014 | +2,2 | +1,9 | +1,3 | -0,5 | 47 |
| 2015 | -13,4 | -14,5 | +1,3 | -0,3 | 126 |

### Le due metà
| Periodo | L'anno | Sharpe | t | Discesa | Anni in perdita |
|---|---|---|---|---|---|
| 2001-2007 | +8,3% | 0,94 | 2,44 | 14,0% | 2 |
| 2008-2015 | +0,9% | 0,13 | 0,37 | 23,6% | 4 |

### Il 2008 mese per mese (%)
gen -3,3; feb -3,2; mar -2,5; apr -1,4; mag +3,3; giu -0,1; lug +5,4; ago -4,0; set -1,0; ott, nov, dic 0 (chiuso dal freno).

### Giorni
* 15 gennaio 2015: 0,0% (chiuso dal freno; a gennaio 2015 il franco era fra le vendute).
* Giorno peggiore: 24 agosto 2015, -6,0%. Poi 27 marzo 2009 -3,2%, 22 settembre 2011 -3,2%.
* 2016, 2019 e 2024: fuori dal periodo.

## Per valuta (ogni valuta è la sua coppia col dollaro; numeri = somma sui 15 anni in percentuale del conto del giorno)
| Valuta | Netto % | Quota del guadagno | Cambi | Incassati | Pagati | Differenza | Scarto |
|---|---|---|---|---|---|---|---|
| HUF | +39,7 | 55% | +27,3 | +14,7 | -0,1 | -1,8 | -0,4 |
| PLN | +30,3 | 42% | +23,4 | +7,8 | 0 | -0,7 | -0,2 |
| NOK | +10,5 | 14% | +8,8 | +2,4 | -0,3 | -0,4 | 0 |
| MXN | +7,6 | 10% | +3,5 | +4,8 | 0 | -0,5 | -0,2 |
| ZAR | +6,9 | 10% | -8,3 | +17,3 | 0 | -1,7 | -0,4 |
| AUD | +4,7 | 6% | +1,1 | +3,9 | 0 | -0,4 | 0 |
| JPY | +4,4 | 6% | +1,6 | +4,6 | -1,4 | -0,3 | -0,1 |
| GBP, EUR | +0,8, +0,7 | 1%, 1% | +0,9, +2,4 | 0 | 0, -1,6 | 0, -0,1 | 0 |
| NZD, SEK | +0,4, 0,0 | 1%, 0% | -3,8, -0,6 | +4,7, +1,1 | 0, -0,2 | -0,5, -0,3 | 0 |
| CZK | -5,5 | -8% | -2,8 | +0,4 | -1,9 | -1,0 | -0,2 |
| CAD | -7,4 | -10% | -6,0 | 0 | -1,3 | -0,1 | 0 |
| CHF | -20,6 | -28% | -20,5 | +2,1 | -1,6 | -0,5 | -0,1 |

Fiorino e zloty insieme fanno il 97% del guadagno.

## Conti accanto (informano, non decidono)
| Conto | L'anno | t | Discesa | Anni in perdita | Conto finale |
|---|---|---|---|---|---|
| A | +4,3% | 1,63 | 23,6% | 6 | 18.691 $ |
| Senza freno | +1,7% | 0,72 | 47,2% | 5 | 12.893 $ |
| Margini doppi | +1,5% | 0,73 | 33,2% | 7 | 12.509 $ |
| Spese non raddoppiate | +4,5% | 1,71 | 23,0% | 4 | 19.391 $ |
| Sole dieci valute | +3,6% | 1,66 | 18,7% | 6 | 17.062 $ |

Nessuno dei conti accanto passerebbe tutte le condizioni.

## Sensibilità
I margini sugli interessi pesano molto: raddoppiandoli il rendimento passa da 4,3% a 1,5% l'anno. La differenza fra i prezzi pesa poco a questa frequenza.

## Anomalie e possibili errori
* Le spese di allora sono sottostimate anche raddoppiate: la scheda dell'area riporta differenze col dollaro di circa 4 punti base nel 2000-2012, qui per le valute principali se ne addebita circa 1. La correzione andrebbe contro il risultato.
* I tassi ufficiali possono essere lontani da quelli pagati davvero, soprattutto su fiorino, zloty, rand e peso, che sono quasi tutto il guadagno e gli interessi. Non verificato.
* Nessun errore trovato negli strumenti comuni.

## Versioni non previste che proporrei
Nessuna: la regola dice che l'idea si chiude.

## Domande aperte
Nessuna.

## Non verificato
Nessun revisore; tassi veri di mercato; differenze fra i prezzi prima del 2016; perdita dentro il giorno (un prezzo al giorno); tassi di peso messicano, dollaro neozelandese e fiorino contro le banche centrali.

## Fatti per la scheda
* Nel cambio giornaliero della Banca centrale europea 1999-2015 le 14 valute (dollaro, sterlina, yen, franco, australiano, neozelandese, canadese, corone norvegese, svedese e ceca, rand, zloty, fiorino, peso) non hanno buchi oltre 2 giorni lavorativi; il peso comincia il 2 gennaio 2008.
* Da qui si leggono i tassi storici dalle pagine o dai servizi delle banche centrali ceca, polacca, svedese, sudafricana (`custom.resbank.co.za`, serie `MMRD002A`), americana e inglese; non quelli neozelandesi (accesso negato) né, dalle pagine provate, ungheresi e messicani.

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-19). Quelle che contano: raddoppiata solo la differenza del mercato; spesa media dell'ora 8 di New York; euro al tasso principale fino al 31 ottobre 2008; yen a 0% nei buchi lunghi della fonte.
