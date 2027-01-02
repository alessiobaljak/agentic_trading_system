# Prova 80: il giudizio sul 2021-2024

Calcolato da un ricercatore che non ha fatto la ricerca. Nessuna ricetta cambiata.

## 1. Controllo prima del lancio

Scritto il 2 gennaio 2027, alle 13:51 UTC (ora di `date -u`), **prima di ogni conto sul 2021-2024**.

### Il programma
* Impronta di `ricette.py`: `50112882eba09866`, uguale a quella di `giudizi.json`; salvato in `107155c5`; nessuna modifica dopo.
* Strumenti comuni (`dati`, `spese`, `esame`, `anni_di_ricerca`, `coppie`) senza modifiche non salvate.
* Guardati del 2021-2024 solo date e conteggi (borsa americana, riunioni, presenza dei file): nessun prezzo, nessun rendimento.

### Guarda avanti? Letto nel codice
| Pezzo | Esito |
|---|---|
| Movimento 15:30-16:00 e ordine delle 16:01 | no: aperture dei minuti 15:30 e 16:00 (vecchie al massimo 3 minuti), ordine all'apertura del primo minuto dalle 16:01 |
| Pendenza aggiornata ogni 1° gennaio | no: solo anni prima. L'ultima notte dell'anno finisce alle 9:00 del primo giorno nuovo, comunque prima del primo uso alle 16:01 |
| Ampiezze | no: 60 giorni spostati di uno. Servono solo a imparare la pendenza |
| Covarianze | no: solo notti finite. Alle 9:00 l'ultima notte finisce al prezzo dello stesso istante dell'ordine (un dato su 120, trascurabile) |
| Borsa americana del mese | no: chiusura del giorno prima contro la chiusura del mese prima |
| Ultimo giorno del mese | no: calendario noto prima |
| Calendario delle riunioni | no: riunioni programmate, date note prima |
| Scelta delle quote | **in parte sì**: vedi il punto 1 qui sotto. Per il resto usa solo attesa, covarianza passata, interessi del giorno prima |
| Costanti (pendenza di partenza, attese del fine mese e della banca centrale, limiti) | scelte guardando il 2016-2020: dichiarato; sul 2021-2024 non sono viste |

### Le spese di `forex/README.md`
Ci sono: differenza e commissione (una volta per giro, quando si compra), scarto a ogni ordine, per 3 nelle ore dei dati e attorno alle riunioni, interessi di ogni notte con i margini e la notte tripla, guadagno riportato in dollari, prezzo mancante, leva fino a 5. La lira turca è fuori.
**Non ci sono i minimi dell'intermediario** (ordine più piccolo): le quote sono frazioni libere del conto. Si misura nella parte 2.

### Problemi trovati (segnalati, non corretti)
1. **La quota usa la tabella delle differenze** per stimare la spesa del giro (anche quella della mattina dopo). La tabella è fatta con mesi campione dell'anno e con un minimo preso su tutti gli anni 2016-2024: contiene quindi dati successivi alla decisione. `forex/README.md` dice che un segnale o un filtro non la usa. Tocca la grandezza delle posizioni, non il verso; la spesa cambia poco nel tempo e chi scambia vede quella del momento. Non rende falso il conto, ma va saputo.
2. **Banca centrale americana**: nelle settimane in cui l'ora legale di Londra e New York non coincide l'annuncio esce alle 18:00 di Londra e la posizione si chiude alle 18:45, **dopo** l'annuncio, non «un quarto d'ora prima» come dice il testo in testa al programma. Sono 14 riunioni nel 2016-2024 (7 nel 2016-2019, 7 nel 2021-2024). L'ordine è eseguibile: la differenza è fra il perché scritto e quello che il programma fa. Il loro guadagno si conta a parte.
3. `REGOLE.md` dice 42 coppie, il programma ne usa 43 (48 meno 3 legate meno 2 in lire turche). Vale il programma, che è la ricetta congelata.
4. «Ogni attesa dura meno di un giorno» (`AMBIGUITA.md`) non vale il venerdì: la posizione del cambio di Londra resta aperta fino alle 9:00 del lunedì, con il salto del fine settimana (è quello che il programma conta).

Nessuno di questi rende falso il conto: si lancia.

## 2. Il lancio
* Una volta sola ciascuna, 2 gennaio 2027 dalle 13:51 alle 13:56 UTC, `FOREX_GIUDIZIO=80 ... ricette N`. I file `serie_`, `dettaglio_` e `operazioni_ricetta_N` ora contengono il 2016-2024 (quelli di ricerca restano in git).
* **2016-2020 identico, tranne il 31 dicembre 2020** (12, 6 e 4 righe di ordini diverse). Nella ricerca quello era l'ultimo giorno e la spesa dell'uscita era stimata su quella mattina invece che sulla successiva (punto 1 di sopra). Con i dati tagliati al 2020 il programma ridà i file di prima cifra per cifra. Guadagno di quel giorno, prima e ora: ricetta 1 da -0,73% a -0,70%, ricetta 2 da -0,38% a -0,36%, ricetta 3 da -0,39% a -0,38%.
* Per spese doppie, coppie e valute ho richiamato `calcola` in memoria: la serie è identica a quella lanciata. Nessuna scelta è stata fatta da quei conti.

## 3. L'esame e il giudizio (versioni contate: 3)

| Ricetta | Esame 2016-2024, riga esatta | Giudizio 2021-2024, `passa` e `motivi` |
|---|---|---|
| 1 (A + B + C) | esame intero: no (anni in perdita 2021, 2022, 2023) | no: `['anni in perdita 2021, 2022, 2023', 'probabilità 0,23 sotto 0,95']` |
| 2 (solo A) | esame intero: no (anni in perdita 2023; t robusto 2.38 sotto 3) | no: `['anni in perdita 2023', 'probabilità 0,39 sotto 0,95']` |
| 3 (solo B) | esame intero: no (anni in perdita 2021, 2022, 2023; t robusto 2.08 sotto 3) | no: `['anni in perdita 2021, 2022, 2023', 'probabilità 0,15 sotto 0,95']` |

| Ricetta | Guadagno 2016-2024 | L'anno | Sharpe | t robusto | Probabilità | Discesa | Mesi in guadagno su 100 | Sharpe 2021-2024 | L'anno 2021-2024 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | +430,5% | +20,4% | 1,20 | 3,47 | 0,997 | -46,9% | 65 | -0,40 | -7,0% |
| 2 | +146,8% | +10,6% | 0,86 | 2,38 | 0,951 | -32,7% | 61 | -0,16 | -2,4% |
| 3 | +93,5% | +7,6% | 0,74 | 2,08 | 0,909 | -36,7% | 56 | -0,57 | -6,3% |

**Nessuna ricetta passa.** I numeri dell'esame intero sono tenuti su dal 2016-2020, che sono gli anni su cui le ricette sono state scelte. Tutte e tre superano anche il limite di discesa del 30% che le regole davano alla ricerca (46,9%, 32,7%, 36,7%). Il 2025-2026 non si apre.

## 4. Gli anni e i pezzi (percentuali del conto, composte)
### Guadagno
| Periodo | Dopo le spese | Prima delle spese | Discesa | Mesi in guadagno su 100 | Sharpe | Spese doppie | Doppie, stesse posizioni |
|---|---|---|---|---|---|---|---|
| **Ricetta 1** | | | | | | | |
| 2016 | 50,6 | 63,0 | -7,6 | 67 | 1,95 | 36,9 | 40,5 |
| 2017 | 50,2 | 65,4 | -6,8 | 83 | 2,90 | 38,9 | 37,3 |
| 2018 | 28,9 | 42,9 | -8,9 | 83 | 1,76 | 10,1 | 16,6 |
| 2019 | 28,9 | 40,7 | -5,2 | 58 | 1,96 | 8,4 | 17,9 |
| 2020 | 89,0 | 112,9 | -8,2 | 92 | 3,24 | 47,3 | 69,5 |
| 2021 | -2,0 | 8,6 | -16,1 | 50 | -0,12 | -9,7 | -10,7 |
| 2022 | -29,2 | -20,5 | -33,8 | 42 | -1,51 | -36,1 | -37,2 |
| 2023 | -13,9 | -8,0 | -15,8 | 25 | -1,07 | 0,5 | -20,9 |
| 2024 | 25,0 | 30,4 | -7,7 | 83 | 1,76 | 13,7 | 18,6 |
| 2016-2020 | 610,0 | 1054,7 | -8,9 | 77 | 2,34 | 234,3 | 349,6 |
| 2021-2022 | -30,6 | -13,7 | -37,0 | 46 | -0,97 | -42,3 | -43,9 |
| 2023-2024 | 7,7 | 20,0 | -15,8 | 54 | 0,35 | 14,3 | -6,1 |
| 2021-2024 | -25,3 | 3,5 | -46,9 | 50 | -0,40 | -34,0 | -47,4 |
| 2016-2024 | 430,5 | 1095,5 | -46,9 | 65 | 1,20 | 120,6 | 136,7 |
| **Ricetta 2** | | | | | | | |
| 2016 | 11,0 | 18,0 | -10,5 | 50 | 0,71 | 2,5 | 5,0 |
| 2017 | 16,2 | 25,7 | -10,5 | 75 | 1,37 | 1,8 | 7,7 |
| 2018 | 13,2 | 23,7 | -6,5 | 58 | 1,20 | 0,8 | 3,3 |
| 2019 | 21,1 | 30,0 | -4,1 | 75 | 1,98 | 9,1 | 11,7 |
| 2020 | 53,8 | 71,8 | -8,2 | 83 | 2,53 | 22,6 | 38,8 |
| 2021 | 5,3 | 15,3 | -11,2 | 50 | 0,66 | 0,2 | -3,2 |
| 2022 | 1,2 | 11,6 | -16,0 | 67 | 0,15 | -11,6 | -9,0 |
| 2023 | -15,2 | -11,4 | -16,6 | 33 | -1,64 | -2,6 | -21,3 |
| 2024 | 0,5 | 2,2 | -12,1 | 58 | 0,10 | -2,3 | -3,4 |
| 2016-2020 | 172,1 | 310,0 | -13,2 | 68 | 1,53 | 40,6 | 81,2 |
| 2021-2022 | 6,5 | 28,6 | -16,0 | 58 | 0,31 | -11,5 | -11,8 |
| 2023-2024 | -14,8 | -9,4 | -23,5 | 46 | -0,84 | -4,8 | -23,9 |
| 2021-2024 | -9,3 | 16,5 | -32,7 | 52 | -0,16 | -15,8 | -33,0 |
| 2016-2024 | 146,8 | 377,8 | -32,7 | 61 | 0,86 | 18,5 | 21,5 |
| **Ricetta 3** | | | | | | | |
| 2016 | 40,8 | 43,5 | -4,9 | 67 | 2,35 | 36,9 | 38,7 |
| 2017 | 29,8 | 32,4 | -2,2 | 83 | 2,89 | 27,2 | 27,7 |
| 2018 | 4,5 | 6,5 | -8,0 | 58 | 0,55 | 2,6 | 2,7 |
| 2019 | 15,1 | 17,9 | -2,9 | 75 | 2,29 | 12,8 | 13,0 |
| 2020 | 14,0 | 16,6 | -5,5 | 58 | 1,14 | 11,2 | 11,8 |
| 2021 | -6,6 | -4,6 | -7,8 | 42 | -0,80 | -9,7 | -8,2 |
| 2022 | -23,5 | -21,9 | -29,3 | 42 | -1,74 | -28,9 | -25,2 |
| 2023 | -5,4 | -3,9 | -9,5 | 33 | -0,56 | -6,2 | -7,2 |
| 2024 | 14,2 | 16,6 | -3,1 | 50 | 1,65 | 12,2 | 12,2 |
| 2016-2020 | 150,7 | 178,4 | -8,5 | 68 | 1,77 | 124,1 | 129,9 |
| 2021-2022 | -28,6 | -25,4 | -29,3 | 42 | -1,35 | -35,8 | -31,3 |
| 2023-2024 | 8,1 | 12,1 | -9,5 | 42 | 0,49 | 5,3 | 4,1 |
| 2021-2024 | -22,8 | -16,4 | -35,9 | 42 | -0,57 | -32,4 | -28,5 |
| 2016-2024 | 93,5 | 132,6 | -36,7 | 56 | 0,74 | 51,4 | 64,3 |

«Prima delle spese» è il solo movimento dei prezzi, senza differenza, scarto e interessi. «Spese doppie» è `calcola(mult=2)`: raddoppia differenza, commissione e scarto **e cambia anche le quote**, perché la quota guarda la spesa; l'ultima colonna tiene le quote e toglie la spesa una seconda volta.

### Ordini e giri
| Periodo | Ordini | Giri (volte il conto) | Per giro prima (punti base) | Per giro dopo | Leva media | Leva massima |
|---|---|---|---|---|---|---|
| **Ricetta 1** | | | | | | |
| 2016 | 1137 | 343 | 15,0 | 12,6 | 1,98 | 5,00 |
| 2017 | 1064 | 407 | 12,6 | 10,3 | 2,27 | 5,00 |
| 2018 | 1001 | 478 | 7,7 | 5,5 | 2,60 | 5,00 |
| 2019 | 879 | 445 | 7,9 | 5,9 | 2,68 | 5,00 |
| 2020 | 1100 | 469 | 16,6 | 14,0 | 2,56 | 5,00 |
| 2021 | 828 | 435 | 2,0 | -0,3 | 2,50 | 5,00 |
| 2022 | 1134 | 485 | -4,3 | -6,6 | 2,56 | 5,00 |
| 2023 | 979 | 376 | -2,0 | -3,7 | 2,20 | 5,00 |
| 2024 | 614 | 269 | 10,2 | 8,6 | 2,12 | 5,00 |
| 2016-2020 | 5181 | 2142 | 11,8 | 9,5 | 2,41 | 5,00 |
| 2021-2022 | 1962 | 920 | -1,3 | -3,6 | 2,54 | 5,00 |
| 2023-2024 | 1593 | 645 | 3,1 | 1,4 | 2,16 | 5,00 |
| 2021-2024 | 3555 | 1565 | 0,5 | -1,6 | 2,36 | 5,00 |
| 2016-2024 | 8736 | 3707 | 7,0 | 4,8 | 2,39 | 5,00 |
| **Ricetta 2** | | | | | | |
| 2016 | 966 | 247 | 7,3 | 4,8 | 1,23 | 4,52 |
| 2017 | 924 | 330 | 7,1 | 4,8 | 1,66 | 5,00 |
| 2018 | 903 | 412 | 5,3 | 3,2 | 2,04 | 5,00 |
| 2019 | 808 | 378 | 7,1 | 5,2 | 1,97 | 5,00 |
| 2020 | 990 | 398 | 14,0 | 11,2 | 1,95 | 5,00 |
| 2021 | 756 | 366 | 4,0 | 1,5 | 1,89 | 5,00 |
| 2022 | 1025 | 402 | 3,1 | 0,6 | 1,87 | 5,00 |
| 2023 | 888 | 305 | -3,8 | -5,2 | 1,57 | 5,00 |
| 2024 | 506 | 185 | 1,4 | 0,4 | 1,21 | 5,00 |
| 2016-2020 | 4591 | 1764 | 8,3 | 5,9 | 1,77 | 5,00 |
| 2021-2022 | 1781 | 767 | 3,5 | 1,0 | 1,88 | 5,00 |
| 2023-2024 | 1394 | 490 | -1,8 | -3,1 | 1,41 | 5,00 |
| 2021-2024 | 3175 | 1257 | 1,4 | -0,6 | 1,67 | 5,00 |
| 2016-2024 | 7766 | 3022 | 5,4 | 3,2 | 1,72 | 5,00 |
| **Ricetta 3** | | | | | | |
| 2016 | 217 | 94 | 39,5 | 37,4 | 3,95 | 5,00 |
| 2017 | 192 | 98 | 29,1 | 27,0 | 4,28 | 5,00 |
| 2018 | 165 | 107 | 6,3 | 4,5 | 4,43 | 5,00 |
| 2019 | 174 | 118 | 14,1 | 12,1 | 4,83 | 5,00 |
| 2020 | 182 | 119 | 13,6 | 11,6 | 4,63 | 5,00 |
| 2021 | 142 | 110 | -4,0 | -5,9 | 4,97 | 5,00 |
| 2022 | 206 | 121 | -19,6 | -21,3 | 4,84 | 5,00 |
| 2023 | 203 | 113 | -3,1 | -4,6 | 4,45 | 5,00 |
| 2024 | 157 | 109 | 14,4 | 12,5 | 4,81 | 5,00 |
| 2016-2020 | 930 | 537 | 19,6 | 17,7 | 4,44 | 5,00 |
| 2021-2022 | 348 | 231 | -12,1 | -14,0 | 4,90 | 5,00 |
| 2023-2024 | 360 | 222 | 5,5 | 3,8 | 4,62 | 5,00 |
| 2021-2024 | 708 | 452 | -3,5 | -5,2 | 4,76 | 5,00 |
| 2016-2024 | 1638 | 989 | 9,0 | 7,2 | 4,58 | 5,00 |

Un giro è una posizione aperta e chiusa; la leva media è quella dei giorni con posizioni.

### Spese (somma dei giorni, % del conto)
| Periodo | Differenza e commissione | Scarto | Interessi pagati | Interessi incassati |
|---|---|---|---|---|
| **Ricetta 1** | | | | |
| 2016-2020 | 36,2 | 9,6 | -6,7 | 3,7 |
| 2021-2024 | 27,4 | 7,6 | -4,4 | 6,8 |
| 2016-2024 | 63,6 | 17,1 | -11,1 | 10,5 |
| **Ricetta 2** | | | | |
| 2016-2020 | 32,8 | 7,9 | -3,9 | 3,5 |
| 2021-2024 | 24,2 | 6,0 | -2,3 | 7,5 |
| 2016-2024 | 57,0 | 13,9 | -6,3 | 11,0 |
| **Ricetta 3** | | | | |
| 2016-2020 | 6,6 | 2,2 | -2,8 | 1,0 |
| 2021-2024 | 5,8 | 1,9 | -2,0 | 1,7 |
| 2016-2024 | 12,3 | 4,0 | -4,7 | 2,7 |

### La notte e il giorno peggiori
| Periodo | Giorno peggiore | Quando | Punto peggiore dentro il giorno | Quando |
|---|---|---|---|---|
| **Ricetta 1** | | | | |
| 2016-2020 | -4,84 | 2016-06-27 | -5,97 | 2020-03-18 |
| 2021-2024 | -5,98 | 2022-09-28 | -13,28 | 2022-09-26 |
| 2016-2024 | -5,98 | 2022-09-28 | -13,28 | 2022-09-26 |
| 2023-2024 | -3,45 | 2023-09-28 | -6,86 | 2024-08-05 |
| **Ricetta 2** | | | | |
| 2016-2020 | -4,84 | 2016-06-27 | -5,97 | 2020-03-18 |
| 2021-2024 | -5,21 | 2022-09-26 | -13,28 | 2022-09-26 |
| 2016-2024 | -5,21 | 2022-09-26 | -13,28 | 2022-09-26 |
| 2023-2024 | -3,67 | 2023-12-28 | -6,86 | 2024-08-05 |
| **Ricetta 3** | | | | |
| 2016-2020 | -3,95 | 2020-02-27 | -4,63 | 2020-04-01 |
| 2021-2024 | -5,44 | 2022-12-01 | -6,29 | 2022-11-30 |
| 2016-2024 | -5,44 | 2022-12-01 | -6,29 | 2022-11-30 |
| 2023-2024 | -2,78 | 2023-10-02 | -3,69 | 2024-04-29 |

## 5. Dove nasce il guadagno (somma dei giorni, % del conto; tutte le righe in `giudizio_coppie.csv`)
La valuta di una riga somma tutte le coppie che la contengono: le righe si sovrappongono.

| Ricetta, periodo | Totale | Coppie col dollaro | Sterlina | Euro | Yen | Australiano | Franco | Peso | Coppie peggiori | Coppie migliori |
|---|---|---|---|---|---|---|---|---|---|---|
| 1, 2016-2024 | 179,2 | 131,3 | 67,4 | 64,9 | 2,0 | 33,6 | 43,6 | -13,4 | dollaro-yen -16,9, dollaro-peso -13,4 | sterlina-dollaro 50,0, euro-dollaro 42,5 |
| 1, 2021-2024 | -24,4 | -28,1 | -7,5 | 12,1 | -10,2 | 3,9 | -1,4 | -11,1 | dollaro-yen -18,1, dollaro-peso -11,1 | euro-dollaro 6,6, australiano-dollaro 5,4 |
| 2, 2016-2024 | 97,4 | 38,5 | 39,5 | 34,3 | 16,0 | 27,1 | 21,3 | -7,3 | dollaro-yen -14,6, dollaro-corona norvegese -8,8 | sterlina-dollaro 20,4, australiano-dollaro 16,8 |
| 2, 2021-2024 | -7,3 | -5,9 | -9,6 | 13,9 | -5,4 | 1,5 | -3,8 | -5,7 | dollaro-yen -15,7, sterlina-australiano -6,0 | euro-dollaro 11,6, franco-yen 6,5 |
| 3, 2016-2024 | 71,1 | 71,2 | 22,1 | 28,1 | 6,0 | 1,1 | 4,6 | 0,4 | (9 coppie usate) | euro-dollaro 28,1, sterlina-dollaro 22,1 |
| 3, 2021-2024 | -23,7 | -23,6 | -0,7 | -16,2 | -3,1 | -0,1 | -0,9 | 0,2 | euro-dollaro -16,2 | nessuna sopra 0,2 |

* Quota da una sola valuta, 2016-2024: ricetta 1 dollaro 73%, poi sterlina 38%; ricetta 2 sterlina 41%, dollaro 40%; ricetta 3 dollaro 100% (per costruzione).
* Coppie in guadagno 2021-2024: ricetta 1 20 su 41 usate, ricetta 2 18 su 40, ricetta 3 2 su 8.

### I 10 giorni migliori
| Ricetta | 2016-2024: somma dei 10 / totale | Conto composto senza | 2021-2024: somma dei 10 / totale | Conto composto senza |
|---|---|---|---|---|
| 1 | 65,4 / 179,2 | +182,0% (invece di +430,5%) | 37,1 / -24,4 | -48,1% |
| 2 | 54,1 / 97,4 | +46,1% (invece di +146,8%) | 25,4 / -7,3 | -29,4% |
| 3 | 50,7 / 71,1 | +18,1% (invece di +93,5%) | 33,6 / -23,7 | -44,5% |

Il giorno migliore di tutti, per le ricette 1 e 2, è il 24 giugno 2016 (+11,7%).

## 6. Uscite slittate (al primo prezzo dopo)
«Guadagno» è il solo salto fra l'ultimo prezzo prima dell'ora prevista e il prezzo a cui si è usciti: la parte che può essere finta.

| Quando (ora di Londra) | Ritardo massimo (ore) | Ricetta 1 | Ricetta 2 | Ricetta 3 |
|---|---|---|---|---|
| 26 dicembre 2016, 9:00 | 14 | 2 posizioni, +0,06% | 2, +0,06% | - |
| 27 maggio 2019, 9:00 | 2 | 1, -0,02% | 1, -0,02% | - |
| 30 novembre 2020, 16:01 | 8 | 4, -1,38% | - | 3, -1,53% |
| 31 maggio 2021, 9:00 | 16 | 1, -0,13% | 2, -0,25% | - |
| 31 maggio 2021, 16:01 | 9 | 3, +0,21% | - | - |
| 2 gennaio 2023, 9:00 | 0,3 | - | 1, -0,01% | - |
| 3 luglio 2023, 14:50 | 0,2 | 2, -0,15% | - | 2, -0,30% |
| 31 ottobre 2024, 16:01 | 8 | 1, +0,03% | - | - |
| **Totale** | | 14 posizioni, -1,37% | 6, -0,22% | 5, -1,82% |

Le uscite slittate non regalano guadagno: nel totale lo tolgono.

## 7. La pendenza imparata (uguale nelle tre ricette; la 3 non la usa)
| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| -0,156 | -0,190 | -0,194 | -0,200 | -0,201 | -0,219 | -0,207 | -0,187 | -0,158 |

È rimasta negativa e di grandezza simile: il programma ha continuato a scommettere sul ritorno anche quando prima delle spese rendeva poco o niente (guadagno per giro prima delle spese della ricetta 2: 5,3-14,0 punti base nel 2016-2020; 4,0, 3,1, -3,8 e 1,4 nel 2021-2024).

## 8. Giorni particolari
| Giorno | Ricette 1 e 2: giorno, punto peggiore dentro il giorno | Ricetta 3 |
|---|---|---|
| 15 gennaio 2015 | fuori dal periodo | fuori dal periodo |
| 7 ottobre 2016 (sterlina) | +0,20%, -0,13% | ferma |
| 3 gennaio 2019 (yen) | -0,94%, -3,88% | ferma |
| 2 agosto 2024 | -1,03%, -1,34% | ferma |
| **5 agosto 2024** (yen) | -0,53%, **-6,86%** | ferma |
| 6 agosto 2024 | +0,89%, -0,57% | ferma |

* Il 5 agosto 2024 il conto è sceso fino a -6,86% dentro il giorno e ha chiuso a -0,53%. La perdita finale viene soprattutto da sterlina-franco (-1,72%). La sera il programma era venduto di yen per 2,8 volte il conto.
* Il punto peggiore in assoluto delle ricette 1 e 2 è **-13,28% il 26 settembre 2022** (caduta della sterlina nella notte di Tokyo; il venerdì sera il conto era comprato di sterline per 3,0 volte, al limite, e la posizione è rimasta aperta nel fine settimana). Il giorno ha chiuso a -5,21%, il 23 settembre a -2,70%.
* Il punto dentro il giorno è ricostruito minuto per minuto dagli ordini e dai prezzi di chiusura di ogni minuto, senza spese; contro il conto del programma torna (correlazione per mese 0,997-0,998).

### 2023 e le ore mancanti
| Ricetta | 20 febbraio - 28 luglio | Resto del 2023 | Coppie senza la seconda fonte: finestra, anno |
|---|---|---|---|
| 1 | -3,37 | -10,70 | -0,14, -4,73 |
| 2 | -5,66 | -10,35 | -0,08, +1,45 |
| 3 | -1,28 | -3,88 | 0,00, -0,14 |

* La perdita del 2023 sta per la maggior parte fuori dai mesi con i buchi. La seconda fonte riempie 28 delle 43 coppie; le altre 15 hanno ancora i buchi.
* 10 marzo 2023: nessuna uscita slittata (ricetta 1 e 2: 9 marzo +0,03%, 10 marzo +0,11%, 13 marzo -0,74%, 14 marzo +0,32%).

## 9. La vigilia della banca centrale americana nelle settimane d'ora diversa
Guadagno dell'intero giorno della riunione (non si separa dal resto): ricetta 1, 2016-2020 +13,69% su 7 giorni, 2021-2024 +6,35% su 7 giorni (17 marzo 2021 +1,86; 3 novembre 2021 -0,01; 16 marzo 2022 +0,88; 2 novembre 2022 +1,28; 22 marzo 2023 +1,59; 1 novembre 2023 -0,06; 20 marzo 2024 +0,81). La ricetta 2, che non scambia per la banca centrale, negli stessi giorni fa -3,29% e +0,95%.
In quelle 14 riunioni il programma tiene quindi la posizione **durante** l'annuncio. Non ho separato quanto di quel guadagno venga dai minuti dell'annuncio. È un'esecuzione possibile, ma è un rischio diverso da quello descritto.

## 10. Gli ordini più piccoli
Il programma non ha un ordine minimo. Con 1.000 dollari di minimo (circa 1.000 unità): ordini sotto il minimo 6 su 100 (ricetta 1), 8 (ricetta 2), 14 (ricetta 3), ma valgono lo 0,07%, 0,23% e 0,11% di tutto lo scambiato. Ordine mediano 18.900, 9.800 e 14.700 dollari. Non cambia l'esito.

## 11. Che cosa non è verificato
* Le spese misurate sono quelle di un mese a campione per anno; lo scarto è una stima.
* I prezzi delle 15 coppie senza seconda fonte nel 2023, e la borsa americana, non sono confrontati con una seconda fonte.
* I programmi della ricerca, il conto dei tentativi e la prova sui segnali mescolati non sono stati controllati: ho giudicato solo le tre ricette.
* Le date delle riunioni e i tassi non sono ricontrollati.
* Margine richiesto dall'intermediario coppia per coppia non controllato (solo il limite di leva 5).
* I programmi dei conti accanto (`giudizio_conti_*.py`) sono girati dalla cartella temporanea e copiati qui; dalla nuova posizione non sono stati rilanciati.
