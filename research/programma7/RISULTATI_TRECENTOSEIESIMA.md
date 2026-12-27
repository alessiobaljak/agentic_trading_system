# Prova 306: ordini d'acquisto a scatto nelle impennate (27 dicembre 2026)

## Riepilogo
**Nessuna delle tre varianti è promettente.** Il cancello 0 è passato; i cinque controlli falliscono tutti, per tutte e tre; l'esame da sola non passa; come compagna di F5 non passa. Perdono tutte: l'impennata comprata sul fatto in media torna indietro o rende meno dei costi. Solo sviluppo (4 gennaio 2021 - 29 dicembre 2024); il periodo chiuso non è stato toccato.

## La prova come è scritta, e scala di tempo
Scala: ordine eseguito sulle candele a 1 minuto, segnale orario, tenuta 4 o 24 ore, conto alle chiusure orarie.

> ## 3. Segnale ed esecuzione (la severa è quella ufficiale)
> * sigma(t-1) = scarto tipo dei rendimenti logaritmici orari nelle 720 ore fino a t-1 compresa (almeno 500), come nella 305.
> * Per ogni ora t e moneta senza posizione: `L = chiusura(t-1) * exp(k * sigma(t-1))`.
> * L'ordine (d'acquisto a mercato che scatta a L) è attivo **dal minuto 1 al minuto 59** dell'ora (il minuto 0 serve a metterlo). Se l'apertura del minuto 1 è già a L o sopra, per quell'ora l'ordine non c'è.
> * **Scatta** al primo minuto m con `massimo >= L` (basta toccare: così restano dentro le false rotture). Prezzo pagato: `max(L, chiusura del minuto m)`, più lo scarto.
> * **Uscita** a mercato alla chiusura del minuto `m + 60*H`, meno lo scarto. Nessuno stop, nessun obiettivo. Nuovo ordine sulla stessa moneta dalla prima ora intera dopo l'uscita. Se le candele finiscono prima, si esce all'ultima chiusura. Ordine solo se l'uscita sta entro il 29 dicembre 2024.
> * **Senza minuti** per quel giorno: scatta se il massimo orario è >= L e l'apertura dell'ora è < L; prezzo `max(L, chiusura dell'ora t)`; uscita alla chiusura dell'ora t+H.
> * **Taglia**: ogni ordine vale il **5% del conto** (valore alla chiusura dell'ora t-1); al massimo **40 posizioni insieme** (200%). Priorità a chi scatta prima (minuto), a parità in ordine alfabetico; chi arriva a conto pieno si salta e si conta. Conto composto, valutato alle chiusure orarie.
> 
> ## 4. Costi
> Entrata e uscita a mercato: 0,05% per lato, scarto 0,01% su ETH e SOL e 0,02% sulle altre. Funding di ogni pagamento fra l'entrata e l'uscita.
> 
> ## 5. Varianti (3, nessuna scelta dopo)
> | nome | k | H |
> |---|---|---|
> | AS-A | 5 | 4 ore |
> | AS-B | 8 | 4 ore |
> | AS-C | 5 | 24 ore |
> 
> ## 6. Cancello 0 e controlli
> * **Cancello 0** (si legge una volta, sugli scatti veri prima di guardare rendimenti): almeno 40 giorni UTC diversi con uno scatto e almeno 5 in tre anni su quattro; e i minuti coprono almeno il 95% degli scatti. Altrimenti «inconcludente».
>   Contati dallo scout solo sul massimo orario (senza la regola del minuto 1, nessun rendimento): AS-A 10.019 scatti in 1.290 giorni (1.716 / 2.742 / 3.219 / 2.342 per anno), AS-B 2.361 in 810 (374 / 684 / 851 / 452), AS-C 7.887 in 1.261 (1.357 / 2.140 / 2.525 / 1.865).
> * Cinque controlli, tutti sulla **media netta per operazione** tranne il quarto:
>   1. **Ore a caso**: per ogni ora con almeno uno scatto si estrae un'ora dello stesso anno, la stessa per tutte le monete di quell'ora; acquisto a mercato all'apertura, uscita alla chiusura dopo H ore (a t'+H), stessi costi; moneta senza candela saltata. 1.000 estrazioni, seme 306. Il vero deve superare il 95° percentile.
>   2. **Contro Bitcoin**: la media di (netto dell'operazione − (chiusura di BTCUSDT all'ora t+H / chiusura all'ora t − 1)) deve essere sopra zero, con t l'ora dello scatto.
>   3. **Scarto largo**: scarto 0,30% in entrata e in uscita: media ancora sopra zero.
>   4. **Stop del conto**: stop a −35% dal massimo, letto alle chiusure orarie, chiude tutto e riparte il lunedì dopo: il composto in quattro anni resta sopra zero.
>   5. **Senza i 5 giorni migliori** (per somma dei netti del giorno di scatto): media ancora sopra zero.
> 
> ## 7. Esame e lettura (settimane lunedì-domenica)
> 1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, 3 varianti nel conto, ogni anno positivo, t robusto da 3.
> 2. **Come compagna** (regola del 15 dicembre): 80% F5 + 20% variante, quota fissa, riportata ogni lunedì; base `risultati_duecentocinquantasettesima/base_F5.csv.gz`. Tutte: (a) Sharpe a 52 settimane almeno 0,10 sopra F5 da sola; (b) discesa più grande non più profonda; (c) anni negativi non più di F5; (d) Sharpe sopra F5 + 20% Bitcoin e discesa non più profonda; (e) guadagno di Sharpe sopra il 95° percentile di quello con le settimane della variante mescolate (10.000 giri, seme 306).
> 3. **Promettente** = cancello 0, i cinque controlli, e poi il punto 1 o il punto 2. Dal revisore.
> 
> ## Chiuso prima del calcolo (27 dicembre 2026; verifica in `verifica_trecentoseiesima.md`, nessun rendimento guardato)
> * **Cancello 0 passato**, minuti presenti al 100%: AS-A 10.013 scatti in 1.288 giorni (508 saltati a conto pieno), AS-B 2.341 in 801 (70), AS-C 8.088 in 1.259 (744); almeno 164 giorni in ogni anno.
> * **Ore a caso, corretto**: uscita alla chiusura dell'ora t'+H-1, cioè **H ore esatte**, come l'operazione vera (il testo di sopra ne dava una in più).
> * **Contro Bitcoin, corretto**: il rendimento di BTCUSDT si misura **sugli stessi minuti** dell'operazione (chiusura del minuto dello scatto → chiusura del minuto d'uscita), non sulle ore t e t+H; si scaricano i minuti di BTCUSDT per i giorni che servono.
> * Ordine solo se c'è la chiusura dell'ora prima; tolto Bitcoin restano 99 monete; se manca il minuto 1 vale il primo minuto che c'è. Moneta libera dall'ora t+H+1; il posto fra i 40 resta occupato fino al minuto d'uscita compreso.
> * Funding pagato nelle ore da t+1 a t+H; conto valutato come nella 305; uscita senza minuto: l'ultima chiusura disponibile (1 caso).
> * Stop del conto: chiude a quella chiusura oraria con i costi a mercato, riparte il lunedì dopo e il massimo riparte da lì. Compagna: i cinque criteri, 10.000 giri, seme 306, stesse date della base F5.

## Implementazione
`research/programma7/trecentoseiesima.py` (riusa senza modificarli i dati e la compagna di `trecentocinquesima.py`). Regole al commit 5ddad09; il codice non è committato. Seme 306. Minuti dall'archivio pubblico di Binance in una cartella temporanea fuori dal repository (17.216 file, nessuno assente).

    python3 -I research/programma7/trecentoseiesima.py CARTELLA_MINUTI

Risultati in `research/programma7/risultati_trecentoseiesima/`: `risultati.json` (tutto), `esame.json`, `elenco_scatti_<variante>.csv.gz`, `giorni_<variante>.csv.gz`, `settimane_<variante>.csv.gz`.

## Varianti provate
3 varianti (AS-A: 5 scarti, 4 ore; AS-B: 8 scarti, 4 ore; AS-C: 5 scarti, 24 ore), più 9 righe descrittive senza verdetto (dal minuto 5, con Bitcoin, scarto 0,50%). Registro: `research/trials/trecentoseiesima.csv` (12 righe). Nessun errore di esecuzione.

## Risultati

### Operazioni, rendimento, discesa
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| scatti | 10.013 | 2.341 | 8.088 |
| saltati a conto pieno | 508 | 70 | 744 |
| operazioni prese | 9.505 | 2.271 | 7.344 |
| giorni con scatto | 1.288 | 801 | 1.259 |
| media netta | -0,32% | -0,59% | -0,00% |
| mediana netta | -1,04% | -1,85% | -1,28% |
| media lorda | -0,20% | -0,49% | +0,11% |
| quota in guadagno | 38,9% | 36,2% | 41,7% |
| costo medio (commissioni e scarto) | 0,14% | 0,14% | 0,14% |
| funding medio pagato | -0,02% | -0,04% | -0,03% |
| composto in 4 anni | -84,4% | -53,1% | -53,8% |
| composto 2021 / 2022 / 2023 / 2024 | +17,8% / -68,1% / -51,7% / -14,2% | +2,8% / -34,4% / -25,0% / -7,4% | +105,5% / -81,8% / -31,3% / +79,5% |
| discesa alle chiusure orarie | -91,0% | -61,2% | -91,9% |
| discesa al minuto (chiusure) | -91,3% | -65,6% | -92,4% |
| discesa sui minimi dei minuti | -91,4% | -65,6% | -92,6% |
| Sharpe a 52 settimane | -0,98 | -0,75 | -0,11 |
| esposizione media (sul tempo) | 6,8% | 1,6% | 26,3% |
| esposizione media quando dentro | 13,7% | 8,3% | 30,0% |
| pagato sopra il livello, media (mediana 0) | 0,29% | 0,49% | 0,29% |

L'esposizione massima vera è 200% (40 posizioni insieme al minuto, controllato sugli elenchi). I campi `esposizione.massima` e `valore_sul_conto_massimo` del file contano per ora intera sia chi esce sia chi entra nella stessa ora (fino a 255%): sono sovrastimati, non usarli.

### Per anno
| variante | anno | scatti | saltati | prese | giorni | media netta | mediana netta | in guadagno | composto | discesa oraria |
|---|---|---|---|---|---|---|---|---|---|---|
| AS-A | 2021 | 1.699 | 24 | 1.675 | 292 | +0,29% | -0,98% | 42,1% | +17,8% | -20,8% |
| AS-A | 2022 | 2.747 | 202 | 2.545 | 330 | -0,76% | -1,34% | 36,9% | -68,1% | -68,0% |
| AS-A | 2023 | 3.213 | 149 | 3.064 | 350 | -0,46% | -1,05% | 36,1% | -51,7% | -56,4% |
| AS-A | 2024 | 2.354 | 133 | 2.221 | 316 | -0,10% | -0,71% | 42,8% | -14,2% | -30,3% |
| AS-B | 2021 | 367 | 0 | 367 | 164 | +0,24% | -1,73% | 40,3% | +2,8% | -10,9% |
| AS-B | 2022 | 683 | 54 | 629 | 202 | -1,12% | -2,84% | 30,7% | -34,4% | -43,0% |
| AS-B | 2023 | 840 | 16 | 824 | 268 | -0,69% | -1,45% | 37,4% | -25,0% | -28,6% |
| AS-B | 2024 | 451 | 0 | 451 | 167 | -0,32% | -1,27% | 38,6% | -7,4% | -8,9% |
| AS-C | 2021 | 1.347 | 33 | 1.314 | 280 | +1,36% | -1,11% | 44,4% | +105,5% | -38,1% |
| AS-C | 2022 | 2.260 | 348 | 1.912 | 326 | -1,35% | -2,00% | 38,1% | -81,8% | -84,0% |
| AS-C | 2023 | 2.566 | 212 | 2.354 | 343 | -0,25% | -1,31% | 39,5% | -31,3% | -52,8% |
| AS-C | 2024 | 1.915 | 151 | 1.764 | 310 | +0,77% | -0,59% | 46,5% | +79,5% | -35,6% |

### I 5 giorni migliori e peggiori (somma dei rendimenti netti delle operazioni del giorno; fra parentesi quante)
* AS-A migliori: 2022-06-07 +8,48 (7); 2021-05-19 +8,04 (41); 2023-07-13 +2,25 (34); 2022-11-10 +1,57 (76); 2024-05-20 +1,54 (44)
* AS-A peggiori: 2022-11-08 -6,87 (51); 2022-05-11 -2,43 (78); 2022-05-09 -1,80 (18); 2023-10-16 -1,59 (53); 2022-09-21 -1,55 (20)
* AS-B migliori: 2022-06-07 +6,37 (5); 2021-05-19 +3,47 (26); 2023-07-13 +1,32 (6); 2024-08-05 +0,71 (21); 2021-10-13 +0,61 (2)
* AS-B peggiori: 2022-11-08 -3,48 (20); 2022-05-12 -0,79 (8); 2024-11-11 -0,64 (12); 2023-01-09 -0,60 (19); 2022-07-18 -0,54 (5)
* AS-C migliori: 2021-05-19 +9,02 (39); 2022-05-12 +4,67 (40); 2022-07-27 +4,12 (40); 2024-08-05 +4,08 (40); 2023-07-13 +2,87 (32)
* AS-C peggiori: 2022-11-08 -9,41 (37); 2022-05-11 -7,42 (38); 2022-06-12 -3,07 (18); 2021-12-03 -2,19 (10); 2022-11-07 -1,51 (15)


### I cinque controlli
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| 1. media vera | -0,32% | -0,59% | -0,00% |
| 1. ore a caso: media / 95° percentile | -0,11% / -0,02% | -0,11% / +0,02% | +0,03% / +0,25% |
| 1. percentile del vero (serve sopra 95) | 0,0 - NO | 0,0 - NO | 42,1 - NO |
| 2. netto meno Bitcoin sugli stessi minuti, media | -0,40% - NO | -0,72% - NO | -0,33% - NO |
| 2. per anno | -0,2% / -0,5% / -0,5% / -0,3% | -0,6% / -0,8% / -0,8% / -0,5% | +0,5% / -0,9% / -0,6% / +0,1% |
| 3. media con scarto 0,30% | -0,88% - NO | -1,14% - NO | -0,56% - NO |
| 4. composto con stop a -35% | -84,1% - NO | -51,3% - NO | -78,9% - NO |
| 4. numero di stop | 5 | 2 | 9 |
| 5. senza i 5 giorni migliori: media | -0,56% - NO | -1,17% - NO | -0,35% - NO |
| 5. senza i 5 giorni migliori: composto (conto rifatto) | -94,0% | -73,4% | -84,0% |
| 5. senza: anni | -16,0% / -79,2% / -56,6% / -20,3% | -15,0% / -50,2% / -29,7% / -10,5% | +42,7% / -87,5% / -39,9% / +49,2% |

Date degli stop: AS-A: 2022-02-23, 2022-11-02, 2022-11-09, 2023-05-29, 2023-11-13; AS-B: 2022-11-08, 2024-02-29; AS-C: 2021-05-20, 2022-01-22, 2022-05-11, 2022-06-13, 2022-10-31, 2022-11-08, 2023-06-10, 2023-10-19, 2024-08-05.

### Esame da sola (in vigore)
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| esito | non promettente | non promettente | non promettente |
| t robusto (serve 3) | -1,85 | -1,59 | -0,20 |
| probabilità che non sia fortuna (serve 0,80) | 0,0000 | 0,0000 | 0,0004 |
| settimane efficaci | 185 | 235 | 191 |
| anni (somma dei rendimenti settimanali) 2021-2024 | +23,9% / -95,1% / -69,7% / -14,0% | +4,2% / -35,0% / -28,2% / -7,4% | +84,1% / -142,8% / -31,6% / +68,8% |
| ogni anno positivo | no | no | no |

### Compagna di F5 (80% F5 + 20% variante)
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| base da sola: Sharpe, discesa, composto | 2,040; discesa -40,5%; composto +2821% | 2,040; discesa -40,5%; composto +2821% | 2,040; discesa -40,5%; composto +2821% |
| base + 20% Bitcoin | 2,200; discesa -26,1%; composto +1939% | 2,200; discesa -26,1%; composto +1939% | 2,200; discesa -26,1%; composto +1939% |
| miscela | 1,806; discesa -33,9%; composto +1069% | 1,952; discesa -33,8%; composto +1304% | 1,961; discesa -28,5%; composto +1420% |
| miscela: anni 2021-2024 | +302,7% / +19,1% / +22,5% / +99,0% | +289,3% / +34,5% / +32,9% / +101,8% | +351,9% / +8,4% / +32,0% / +135,0% |
| (a) guadagno di Sharpe almeno 0,10 | -0,235 - NO | -0,088 - NO | -0,079 - NO |
| (b) discesa non più profonda della base | sì | sì | sì |
| (c) anni negativi non di più | sì | sì | sì |
| (d) meglio di base + 20% Bitcoin | NO | NO | NO |
| (e) sopra il 95° percentile mescolato | -0,235 contro -0,202 - NO | -0,088 contro -0,076 - NO | -0,079 contro -0,041 - NO |
| esito | non passa | non passa | non passa |

### Descrittivo: compagna di F5 con la tendenza
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| base da sola: Sharpe, discesa, composto | 2,186; discesa -33,7%; composto +9056% | 2,186; discesa -33,7%; composto +9056% | 2,186; discesa -33,7%; composto +9056% |
| base + 20% Bitcoin | 2,321; discesa -21,8%; composto +5182% | 2,321; discesa -21,8%; composto +5182% | 2,321; discesa -21,8%; composto +5182% |
| miscela | 1,974; discesa -28,3%; composto +2904% | 2,091; discesa -27,6%; composto +3513% | 2,127; discesa -28,2%; composto +3826% |
| miscela: anni 2021-2024 | +206,5% / +66,5% / +109,9% / +180,4% | +195,3% / +88,8% / +127,7% / +184,5% | +244,5% / +53,8% / +126,7% / +227,0% |
| (a) guadagno di Sharpe almeno 0,10 | -0,212 - NO | -0,095 - NO | -0,059 - NO |
| (b) discesa non più profonda della base | sì | sì | sì |
| (c) anni negativi non di più | sì | sì | sì |
| (d) meglio di base + 20% Bitcoin | NO | NO | NO |
| (e) sopra il 95° percentile mescolato | -0,212 contro -0,151 - NO | -0,095 contro -0,057 - NO | -0,059 contro -0,018 - NO |
| esito | non passa | non passa | non passa |

Le discese di queste tabelle sono alle chiusure settimanali. La discesa della miscela si riduce perché il 20% tolto a F5 rende poco o niente, non per un aiuto della variante: lo Sharpe scende sempre.

### Settimane del Bitcoin (media settimanale)
| variante | settimane | variante | F5 | miscela | Bitcoin |
|---|---|---|---|---|---|
| AS-A, Bitcoin sopra +5% | 52 | -0,58% | +1,33% | +0,95% | +11,57% |
| AS-B, Bitcoin sopra +5% | 52 | -0,31% | +1,33% | +1,00% | +11,57% |
| AS-C, Bitcoin sopra +5% | 52 | +2,29% | +1,33% | +1,52% | +11,57% |
| AS-A, Bitcoin sotto -5% | 40 | -0,48% | +4,35% | +3,39% | -10,85% |
| AS-B, Bitcoin sotto -5% | 40 | -0,12% | +4,35% | +3,46% | -10,85% |
| AS-C, Bitcoin sotto -5% | 40 | -2,65% | +4,35% | +2,95% | -10,85% |

### Correlazioni settimanali
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| F5 | -0,03 | -0,06 | -0,04 |
| F5T | 0,08 | 0,09 | -0,02 |
| Bitcoin | -0,04 | -0,00 | 0,30 |
| 305 OA-B | 0,08 | 0,01 | 0,19 |
| 305 OA-C | 0,21 | 0,14 | 0,40 |

### Descrittivo (da non adottare): scarto 0,50%
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| operazioni | 9.505 | 2.271 | 7.344 |
| media netta | -1,28% | -1,54% | -0,96% |
| mediana netta | -2,00% | -2,80% | -2,23% |
| composto | -99,8% | -84,2% | -98,6% |
| discesa oraria | -99,9% | -84,8% | -99,6% |
| anni | -47,1% / -90,7% / -88,9% / -70,5% | -13,7% / -51,5% / -49,5% / -25,4% | +9,7% / -92,8% / -77,7% / -22,7% |

### Descrittivo (da non adottare): ordine nel libro dal minuto 5
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| operazioni | 9.389 | 2.224 | 7.262 |
| media netta | -0,29% | -0,57% | +0,02% |
| mediana netta | -1,04% | -1,83% | -1,26% |
| composto | -81,0% | -51,7% | -49,4% |
| discesa oraria | -88,8% | -58,4% | -91,6% |
| anni | +18,0% / -61,9% / -51,5% / -12,8% | -1,6% / -31,6% / -24,1% / -5,4% | +113,4% / -80,8% / -34,1% / +87,4% |

### Descrittivo (da non adottare): con Bitcoin dentro
| misura | AS-A | AS-B | AS-C |
|---|---|---|---|
| operazioni | 9.620 | 2.299 | 7.436 |
| media netta | -0,32% | -0,59% | +0,00% |
| mediana netta | -1,03% | -1,82% | -1,26% |
| composto | -84,7% | -53,6% | -52,7% |
| discesa oraria | -91,2% | -61,5% | -91,7% |
| anni | +17,6% / -68,3% / -51,7% / -14,9% | +2,5% / -35,1% / -24,9% / -7,2% | +104,2% / -81,7% / -29,8% / +79,9% |

## Variante migliore e sensibilità alle vicine
AS-C è la meno peggio per operazione (media netta zero al netto dei costi, 2021 e 2024 positivi), ma ha composto -54%, discesa -92% e non batte le ore a caso. Non c'è una variante che funzioni: le vicine (soglia 5 o 8, tenuta 4 o 24 ore) danno tutte lo stesso esito, e anche entrando dal minuto 5 o con Bitcoin dentro.

## Anomalie e possibili errori di dati
1. **Buco nelle candele orarie (da guardare in `vault.ore_sviluppo` / archivio orario).** Mancano 3.744 ore-moneta dell'universo, tutte in quattro giorni: 26-27 febbraio 2022 e 1-2 aprile 2022. I file a 1 minuto di quelle ore esistono. Non l'ho corretto. Effetti qui: (a) in quelle ore non nasce nessun ordine (quanti scatti mancano non è contato; le ore mancanti sono lo 0,1% del totale); (b) nelle uscite che cadono in un'ora mancante il codice usa l'ultima chiusura oraria invece del minuto: 1 operazione in AS-A, 0 in AS-B, 10 in AS-C (9 nei quattro giorni del buco, 1 è LUNA il 13 maggio 2022). La chiusura al punto «uscita senza minuto» parlava di 1 solo caso: avevo contato i file a minuto, il programma richiede anche la candela oraria.
2. Verifica a parte, **non ufficiale**, usando il minuto per le uscite nel buco: media netta AS-A -0,3226% → -0,3224%, AS-C -0,0024% → -0,0018%, composto AS-C -53,8% → -53,7%, AS-B invariata. L'esito non cambia. I numeri di questo rapporto restano quelli del programma come è stato eseguito.
3. Altre prove che usano le candele orarie degli stessi giorni (per esempio la 305) potrebbero avere lo stesso buco: non controllato.
4. Controlli fatti: sulle 11.955 ore candidate di AS-A massimo e chiusura dai minuti coincidono con le candele orarie (nessuna differenza oltre 0,1%); su 150 operazioni a caso per variante livello, minuto, prezzo d'entrata e d'uscita rifatti a parte dai file coincidono; mai due posizioni insieme sulla stessa moneta; mai più di 40.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna sulla prova. Da decidere, per la sessione principale: chi controlla il buco delle candele orarie (punto 1).

## Letture delle regole che ho dovuto scegliere
* Tutte quelle di `verifica_trecentoseiesima.md` (accettate) e di «Chiuso prima del calcolo».
* Ore a caso di H ore esatte: funding dei pagamenti dopo l'apertura di t' fino a t'+H compreso (H ore, come l'operazione vera). Ore ammesse: stesso anno, con t fra l'inizio del periodo e l'ultima ora utile.
* «Scatto» nel cancello 0 comprende gli ordini saltati a conto pieno; nelle medie e nei controlli contano solo le operazioni prese.
* «Senza i 5 giorni migliori»: la media è sulle operazioni rimaste; il composto è a parte, rifatto senza quelle.
* Minuti usati solo dove c'è anche la candela oraria (serve a tagliare i contratti rilanciati; ha l'effetto del punto 1).
* Un pagamento di funding entra nel valore del conto alla chiusura dell'ora in cui avviene.
* Discesa al minuto: tutte le posizioni aperte, sulle chiusure dei minuti, contro il massimo delle chiusure precedenti; il minimo di ogni minuto è riportato accanto.
