# Prova 84: il giudizio (calcolato da chi non ha cercato)

## Controlli sul codice, scritti prima del lancio (2027-01-02 17:16, ora di Greenwich)

Programmi: impronte di `ricette.py`, `motore84.py`, `segnale84.py`, `base.py` uguali a quelle di `giudizi.json`; ultimo salvataggio di `ricette.py` c6d08bcc; nessun file della cartella modificato rispetto a git.
Copia del 2016-2020 messa da parte in `forex/ricerca/dati/p084/prima2020/` (9 file).

### Sguardo avanti (letto nel codice)
| Punto | Che cosa fa il codice | Esito |
|---|---|---|
| Ultimo minuto noto alle 19:00 | `base.prezzi`: chiusura dell'ultimo minuto che comincia prima delle 19:00, vecchio al più 60 minuti | a posto |
| Prezzo delle 19:01 | apertura del primo minuto fra le 19:01 e le 19:05 | a posto |
| Offerte nel passo | `base.riassunto`: il passo t raccoglie i minuti da t-5 a t | a posto |
| Voto di liquidità | media mobile di 6 passi e posto fra gli ultimi 20 giorni di passi, ora compresa | a posto |
| Voto medio a quell'ora | media dei 20 giorni di scambio spostata di uno | a posto |
| Pesi dei minuti | soglie fisse applicate al voto del passo stesso | a posto |
| Movimenti, medie e ampiezze | somme fino alle 19:00; grandezza tipica e movimento di un giorno spostati di un giorno | a posto |
| Cambio d'ora legale | tutto in ora di New York con fuso; il cambio cade a mercato chiuso | a posto |
| Giorno di scambio | ora di New York più 7 ore: l'ordine del giorno D parte alle 19:01 della sera di D-1 | a posto |
| Mancanza di offerte | meno di 144 passi con offerte negli ultimi 288: quote a zero | a posto |
| Strade fra le coppie | programma lineare sulle quote di oggi; usa la tabella delle differenze solo per scegliere la coppia | vedi nota 2 |
| Lotti e leva | arrotondamento a 1.000 unità; si riducono le quote finché la leva è al più 5 | a posto (vedi nota 5) |
| Valutazione delle 17:00 | ultimo prezzo al passo delle 16:55 | vedi nota 1 |

### Spese di `forex/README.md`
Differenza e commissione (da chi compra), scarto a ogni ordine, per 3 nelle ore fisse e alle riunioni, interessi con margine e notte tripla, guadagno in dollari al cambio del momento, leva al massimo 5, chiusura allargata (nessun ordine in quei minuti): ci sono tutte.

### Differenze piccole trovate (non corrette; nessuna rende falso il conto)
1. La valutazione di fine giorno usa il prezzo delle 16:55, non l'ultimo prima delle 17:00 come scritto in `AMBIGUITA.md`: sposta fra un giorno e l'altro, non cambia il totale.
2. La scelta della coppia usa la tabella delle differenze, che contiene anche mesi dopo (valore tipico). Entra solo nella strada, non nel segnale.
3. La perdita peggiore dentro il giorno parte dalle 19:00: i minuti fra le 17:00 e le 19:00 non sono guardati uno per uno.
4. Gli interessi si contano anche nei giorni 25 dicembre e 1° gennaio se cadono di settimana.
5. La grandezza dell'ordine in unità si calcola con il prezzo delle 19:01 (quello di esecuzione), non con quello delle 19:00: effetto sulla sola quantità.
6. Lo strumento comune `dati.pulisci` toglie i prezzi isolati guardando anche i 5 minuti dopo.

## Il lancio (2 gennaio 2027, fino alle 17:36 ora di Greenwich)
Ricetta 3 lanciata alle 17:16, ricette 1 e 2 alle 17:28, una volta sola ciascuna, con il comando scritto nelle regole. Per tutte e tre il 2016-2020 della serie nuova, gli ordini e le voci per anno sono **identici** a quelli messi da parte (differenza massima zero).
Le misure accanto richiamano le stesse funzioni congelate (`giudizio.py`; serie ricalcolata uguale a quella lanciata); il controllo a due coppie è in `differenza_vera.py`; tutti i numeri sono in `giudizio.csv`.

## Esito
Versioni contate: 3. Calendario intero 2016-2024.

| ricetta | esame intero 2016-2024 (riga di `scritta`) | t robusto | probabilità | Sharpe | punti l'anno | discesa | mesi in guadagno su 100 |
|---|---|---|---|---|---|---|---|
| 1 | esame intero: no (anni in perdita 2022, 2023, 2024) | 3,49 | 0,998 | 1,24 | 21,7 | −41,4% | 61 |
| 2 | esame intero: no (anni in perdita 2021, 2022, 2023, 2024; t robusto 2.86 sotto 3) | 2,86 | 0,986 | 0,97 | 17,1 | −46,7% | 52 |
| 3 | esame intero: no (anni in perdita 2022, 2023, 2024) | 3,22 | 0,994 | 1,11 | 21,5 | −46,0% | 65 |

| ricetta | giudizio 2021-2024 (righe di `motivi`) | probabilità | Sharpe | t robusto | punti l'anno |
|---|---|---|---|---|---|
| 1 | anni in perdita 2022, 2023, 2024 / probabilità 0,23 sotto 0,95 | 0,23 | −0,37 | −0,73 | −6,7 |
| 2 | anni in perdita 2021, 2022, 2023, 2024 / probabilità 0,07 sotto 0,95 | 0,07 | −0,74 | −1,49 | −12,0 |
| 3 | anni in perdita 2022, 2023, 2024 / probabilità 0,35 sotto 0,95 | 0,35 | −0,20 | −0,39 | −5,2 |

Nessuna delle tre passa. Il t e la probabilità sul 2016-2024 sono tenuti su dal 2016-2020, che sono gli anni in cui si è cercato. Nel 2022 e nel 2023 il guadagno è negativo già prima delle spese in tutte e tre: le spese non sono la causa principale.

## Che cosa dice il controllo della differenza vera
* **Sulle due coppie controllate il ritorno del prezzo non viene dalla differenza che si allarga e si restringe.** 2016-2020: segnale sul prezzo di vendita e ordini come nel motore 12,0 punti l'anno; segnale sul prezzo di mezzo e ordini ai due prezzi veri 13,3. Senza nessuna spesa, al prezzo di mezzo: 14,9 con il segnale di vendita, 16,3 con quello di mezzo.
* Lo stesso conto nel 2021-2024 dà poco in tutti i modi: 2,1 e 1,6 punti l'anno (t 0,50 e 0,40); senza spese 5,6 e 5,3. Il calo dopo il 2020 c'è anche con i prezzi veri.
* La differenza della tabella è giusta sull'euro-dollaro in media (0,43 contro 0,43 alle 19:01, 2021-2024). Sulla sterlina-dollaro era **bassa** nel 2016-2020 (0,93 contro 1,06 misurati), pari nel 2021-2024 (1,05 contro 1,06), bassa nel 2023 (1,00 contro 1,30). Nei giorni con i punti più grandi la misurata è un po' più alta che negli altri (sterlina 1,19 contro 1,06). Sono decimi di punto base su un giro: rifare gli ordini ai due prezzi veri cambia il conto delle due coppie di 0,3 punti l'anno o meno.
* Limite: due coppie su 28. Yen, franco, canadese, oceanici e incroci non hanno le offerte qui; nel segnale rifatto entrano ancora al prezzo di vendita (un ottavo ciascuno nella media).

## Robustezza, in breve
* Segnale vecchio di un giorno: nel 2016-2020 il rendimento si dimezza circa (25,3, 23,6, 21,6 punti l'anno); nel 2021-2024 −0,9, −6,6, +2,0.
* Ordini alle 19:31 invece che alle 19:01: quasi uguale (2016-2024: 21,8, 16,7, 22,0).
* Differenza doppia: 14,5, 11,1, 13,1 punti l'anno sul 2016-2024; −12,4, −16,8, −12,4 sul 2021-2024.

## Il 5 agosto 2024 e gli altri giorni
Il 5 agosto 2024 le ricette erano vendute di yen per circa 0,9-1,5 volte il conto (ricetta 1: 1,21) e lo yen è salito: −2,9%, −3,0%, −2,3% a fine giornata, con un minimo dentro il giorno di −9,3%, −8,4%, −8,3%; quasi tutta la perdita viene dallo yen. È la perdita peggiore dentro il giorno del 2024.
Il 24 giugno 2016 da solo fa +20,0%, +22,2%, +18,7%. Il 15 gennaio 2015 è fuori dai dati.

## Giorni senza offerte
Le ricette 1 e 2 chiudono tutto per mancanza di offerte in 1-2 giorni l'anno e in 11 giorni nel 2024 (dopo il 13 dicembre).

## Tabelle

### Ricetta 1, anno per anno

| voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno dopo le spese, % | 87,0 | 24,9 | 34,4 | 79,7 | 36,1 | 17,9 | −18,4 | −12,4 | −9,9 |
| prima delle spese (somma dei giorni), % | 72,8 | 32,5 | 40,2 | 69,5 | 42,0 | 28,4 | −7,8 | −3,0 | 1,9 |
| differenza e commissione, % | 4,2 | 5,6 | 6,1 | 6,6 | 6,4 | 6,5 | 6,7 | 5,8 | 6,2 |
| scarto, % | 0,9 | 1,2 | 1,3 | 1,5 | 1,2 | 1,5 | 1,1 | 1,2 | 1,3 |
| interessi pagati, % | 2,2 | 3,1 | 3,4 | 3,4 | 2,3 | 2,9 | 3,5 | 4,7 | 5,6 |
| interessi incassati, % | 0,3 | 0,5 | 1,2 | 1,9 | 0,3 | 0,0 | 0,6 | 2,3 | 1,6 |
| discesa nell'anno, % | −9,2 | −7,2 | −6,7 | −4,3 | −9,7 | −9,0 | −27,7 | −19,0 | −18,0 |
| mesi in guadagno su 100 | 83 | 67 | 83 | 83 | 67 | 75 | 33 | 33 | 25 |
| perdita peggiore dentro il giorno, % | −6,4 | −2,8 | −3,5 | −3,0 | −6,4 | −4,5 | −3,9 | −4,3 | −9,3 |
| ordini | 1764 | 2190 | 2325 | 2372 | 2403 | 2457 | 2345 | 2363 | 2303 |
| punti base per giro prima delle spese | 31,7 | 10,7 | 11,9 | 19,1 | 14,1 | 7,8 | −2,9 | −1,0 | 0,6 |
| punti base per giro dopo | 28,6 | 7,6 | 9,1 | 16,5 | 10,9 | 4,8 | −7,0 | −4,1 | −2,9 |
| leva media | 2,27 | 3,00 | 3,17 | 3,35 | 2,81 | 3,35 | 2,94 | 3,03 | 3,04 |
| leva massima | 4,96 | 5,00 | 5,00 | 5,00 | 5,19 | 5,00 | 5,00 | 5,00 | 5,00 |

Giorno della perdita peggiore dentro il giorno: 2016-11-09, 2017-06-12, 2018-01-25, 2019-08-07, 2020-02-28, 2021-11-26, 2022-02-28, 2023-10-31, 2024-08-05.

### Ricetta 2, anno per anno

| voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno dopo le spese, % | 86,6 | 23,4 | 24,7 | 73,0 | 38,5 | −0,6 | −17,4 | −14,2 | −14,8 |
| prima delle spese (somma dei giorni), % | 73,6 | 31,6 | 32,4 | 64,7 | 43,8 | 11,4 | −7,2 | −5,7 | −4,3 |
| differenza e commissione, % | 4,1 | 4,8 | 5,6 | 5,9 | 6,0 | 6,2 | 6,1 | 5,7 | 5,5 |
| scarto, % | 1,0 | 1,1 | 1,3 | 1,4 | 1,2 | 1,5 | 1,1 | 1,3 | 1,3 |
| interessi pagati, % | 2,2 | 3,6 | 3,7 | 3,5 | 2,6 | 3,2 | 3,5 | 4,3 | 5,9 |
| interessi incassati, % | 0,1 | 0,3 | 1,2 | 2,1 | 0,4 | 0,0 | 0,6 | 2,7 | 1,8 |
| discesa nell'anno, % | −10,5 | −8,7 | −5,8 | −4,8 | −9,6 | −13,1 | −19,1 | −21,3 | −20,1 |
| mesi in guadagno su 100 | 75 | 58 | 67 | 83 | 50 | 33 | 42 | 42 | 17 |
| perdita peggiore dentro il giorno, % | −13,8 | −3,1 | −2,3 | −3,6 | −5,2 | −6,2 | −4,5 | −4,6 | −8,4 |
| ordini | 1330 | 1533 | 1618 | 1605 | 1653 | 1628 | 1572 | 1599 | 1594 |
| punti base per giro prima delle spese | 30,6 | 11,0 | 9,8 | 18,4 | 14,2 | 3,0 | −2,7 | −1,8 | −1,4 |
| punti base per giro dopo | 27,6 | 7,7 | 6,9 | 15,9 | 11,2 | 0,1 | −6,5 | −4,5 | −4,8 |
| leva media | 2,48 | 3,08 | 3,24 | 3,26 | 3,00 | 3,58 | 2,96 | 3,05 | 3,04 |
| leva massima | 5,00 | 4,99 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 | 5,00 |

Giorno della perdita peggiore dentro il giorno: 2016-11-09, 2017-06-12, 2018-06-29, 2019-08-07, 2020-03-12, 2021-11-26, 2022-09-13, 2023-10-31, 2024-08-05.

### Ricetta 3, anno per anno

| voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| guadagno dopo le spese, % | 75,8 | 23,5 | 29,9 | 78,7 | 41,7 | 29,4 | −21,8 | −14,0 | −7,2 |
| prima delle spese (somma dei giorni), % | 67,8 | 33,5 | 39,1 | 71,7 | 48,5 | 39,6 | −7,9 | −2,1 | 7,8 |
| differenza e commissione, % | 5,1 | 7,3 | 7,5 | 8,3 | 7,8 | 7,8 | 8,9 | 6,9 | 7,9 |
| scarto, % | 1,1 | 1,5 | 1,6 | 1,7 | 1,4 | 1,7 | 1,3 | 1,3 | 1,6 |
| interessi pagati, % | 2,6 | 3,2 | 3,8 | 3,8 | 2,7 | 3,2 | 4,1 | 5,6 | 6,0 |
| interessi incassati, % | 0,5 | 0,7 | 1,5 | 1,9 | 0,3 | 0,0 | 0,7 | 2,1 | 1,6 |
| discesa nell'anno, % | −8,7 | −7,3 | −12,6 | −8,0 | −9,4 | −7,6 | −32,5 | −20,7 | −19,0 |
| mesi in guadagno su 100 | 67 | 67 | 67 | 92 | 83 | 92 | 42 | 17 | 58 |
| perdita peggiore dentro il giorno, % | −4,2 | −3,1 | −4,2 | −2,6 | −8,0 | −3,4 | −7,7 | −5,0 | −8,3 |
| ordini | 1866 | 2267 | 2345 | 2463 | 2479 | 2491 | 2411 | 2417 | 2451 |
| punti base per giro prima delle spese | 25,4 | 9,0 | 10,0 | 16,4 | 13,8 | 9,5 | −2,3 | −0,6 | 1,9 |
| punti base per giro dopo | 22,3 | 6,0 | 7,1 | 13,7 | 10,5 | 6,5 | −6,4 | −4,1 | −1,5 |
| leva media | 2,60 | 3,60 | 3,69 | 3,90 | 3,28 | 3,88 | 3,42 | 3,53 | 3,71 |
| leva massima | 5,00 | 5,00 | 5,00 | 5,00 | 5,23 | 5,00 | 5,00 | 5,00 | 5,00 |

Giorno della perdita peggiore dentro il giorno: 2016-03-10, 2017-05-09, 2018-05-30, 2019-03-21, 2020-03-19, 2021-07-19, 2022-06-16, 2023-03-15, 2024-08-05.

### Pezzi (punti l'anno / t robusto / discesa %)

| ricetta | 2016-2020 | 2021-2024 | 2021-2022 | 2023-2024 | 2016-2024 |
|---|---|---|---|---|---|
| 1 | 50,5 / 5,29 / −9,7 | −6,7 / −0,73 / −41,4 | −1,9 / −0,04 / −27,7 | −11,2 / −1,16 / −32,8 | 21,7 / 3,49 / −41,4 |
| 2 | 47,2 / 4,67 / −10,5 | −12,0 / −1,49 / −46,1 | −9,4 / −0,69 / −23,1 | −14,5 / −1,52 / −36,0 | 17,1 / 2,86 / −46,7 |
| 3 | 48,3 / 4,68 / −12,6 | −5,2 / −0,39 / −46,0 | 0,6 / 0,18 / −33,1 | −10,7 / −0,86 / −34,6 | 21,5 / 3,22 / −46,0 |

### Per valuta (guadagno prima delle spese, somma dei giorni in punti; fra parentesi la quota sul totale)

| ricetta | anni | EUR | GBP | AUD | NZD | JPY | CHF | CAD | totale |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 2016-2024 | 25,9 (9%) | 45,4 (16%) | 20,7 (7%) | 21,4 (8%) | 49,4 (18%) | 41,6 (15%) | 72,3 (26%) | 276,6 |
| 1 | 2021-2024 | 3,3 (17%) | −9,0 (−46%) | 1,9 (10%) | 7,5 (39%) | −8,1 (−42%) | −3,6 (−19%) | 27,4 (141%) | 19,4 |
| 2 | 2016-2024 | 14,5 (6%) | 37,8 (16%) | - | - | 60,5 (25%) | 45,2 (19%) | 82,3 (34%) | 240,3 |
| 2 | 2021-2024 | −9,3 (156%) | −26,3 (440%) | - | - | 4,3 (−72%) | −3,5 (58%) | 28,8 (−483%) | −6,0 |
| 3 | 2016-2024 | 36,6 (12%) | 57,6 (19%) | 35,5 (12%) | 34,1 (11%) | 40,0 (13%) | 35,2 (12%) | 59,0 (20%) | 298,0 |
| 3 | 2021-2024 | 18,5 (50%) | 7,8 (21%) | 2,5 (7%) | 8,3 (22%) | −16,0 (−43%) | −3,8 (−10%) | 19,9 (53%) | 37,2 |

Nel 2021-2024 il totale è piccolo, quindi le quote sopra 100% o negative dicono solo quali valute hanno dato e quali tolto.

### Per coppia (stessa misura, 2016-2024 / 2021-2024)

| coppia | ricetta 1 | ricetta 2 | ricetta 3 |
|---|---|---|---|
| AUDCAD | 5,2 / 0,9 | - / - | 3,6 / −2,4 |
| AUDCHF | 0,2 / 0,1 | - / - | 9,5 / 1,9 |
| AUDJPY | 17,3 / 2,7 | - / - | 24,2 / 4,7 |
| AUDNZD | 0,3 / −0,3 | - / - | 0,1 / −0,4 |
| AUDUSD | 6,5 / 4,4 | - / - | 17,7 / 7,6 |
| CADCHF | 2,8 / −1,7 | 4,6 / 1,8 | 5,7 / −1,1 |
| CADJPY | 24,5 / 0,7 | 56,6 / 12,1 | 10,3 / −5,1 |
| CHFJPY | 4,2 / 4,5 | 1,1 / 2,7 | 1,4 / 0,7 |
| EURAUD | 7,4 / 1,5 | - / - | 12,5 / 3,8 |
| EURCAD | 10,6 / 6,0 | 3,9 / 1,0 | 8,6 / 6,0 |
| EURCHF | 3,8 / 0,7 | 8,9 / 3,1 | 1,0 / −2,1 |
| EURGBP | 5,9 / 0,5 | 8,7 / −0,2 | −0,8 / −3,2 |
| EURJPY | 5,1 / −2,7 | 18,8 / −1,1 | −2,1 / −0,8 |
| EURNZD | 1,1 / −1,5 | - / - | 0,5 / 0,1 |
| EURUSD | 30,8 / 1,4 | 15,4 / −8,5 | 32,7 / 9,7 |
| GBPAUD | 7,7 / 1,1 | - / - | 12,8 / 3,5 |
| GBPCAD | −0,8 / −2,9 | 5,2 / 0,0 | −1,1 / −4,1 |
| GBPCHF | 0,6 / 0,7 | 7,9 / 0,5 | 16,7 / 6,0 |
| GBPJPY | 11,1 / 0,2 | 8,8 / 0,5 | 15,8 / 3,2 |
| GBPNZD | 2,6 / 3,0 | - / - | 3,2 / 2,0 |
| GBPUSD | 32,4 / −5,6 | 22,5 / −18,5 | 24,5 / 2,7 |
| NZDCAD | 4,6 / 0,5 | - / - | 1,8 / 0,3 |
| NZDCHF | 2,3 / 2,1 | - / - | 4,5 / 1,5 |
| NZDJPY | 10,8 / 1,7 | - / - | 13,5 / 4,3 |
| NZDUSD | 8,6 / 1,9 | - / - | 17,5 / 0,3 |
| USDCAD | 27,4 / 9,1 | 19,1 / 5,4 | 30,2 / 7,3 |
| USDCHF | 29,4 / −5,8 | 40,0 / −0,8 | 19,3 / −2,8 |
| USDJPY | 14,0 / −3,6 | 18,6 / −3,7 | 14,5 / −6,5 |

### I giorni più grandi

| ricetta | anni | somma di tutti i giorni | dei 5 migliori | dei 10 migliori | senza i 5: punti l'anno / t | senza i 10 |
|---|---|---|---|---|---|---|
| 1 | 2016-2024 | 188,9 | 42,3 | 63,7 | 16,4 / 3,02 | 13,7 / 2,66 |
| 1 | 2021-2024 | −22,9 | 18,3 | 33,5 | −10,8 / −1,30 | −14,1 / −1,89 |
| 2 | 2016-2024 | 155,9 | 45,8 | 68,1 | 11,6 / 2,33 | 9,0 / 1,90 |
| 2 | 2021-2024 | −46,2 | 18,9 | 32,0 | −16,0 / −2,18 | −18,7 / −2,68 |
| 3 | 2016-2024 | 191,7 | 41,9 | 67,5 | 16,3 / 2,77 | 13,1 / 2,38 |
| 3 | 2021-2024 | −14,5 | 24,5 | 43,3 | −10,7 / −1,10 | −14,7 / −1,68 |

* Ricetta 1, dieci migliori 2016-2024 (data: %): 2016-06-24:20.0 2020-03-19:6.0 2019-12-13:5.9 2019-01-04:5.6 2020-03-09:4.8 2020-03-17:4.8 2022-04-22:4.3 2019-01-03:4.2 2020-03-24:4.1 2019-10-10:4.1.
* Ricetta 1, dieci migliori 2021-2024 (data: %): 2022-04-22:4.3 2021-12-17:3.8 2022-03-09:3.4 2023-05-05:3.4 2022-03-01:3.3 2022-04-26:3.2 2021-11-10:3.2 2022-06-09:3.1 2022-05-05:2.9 2022-09-26:2.7.
* Ricetta 2, dieci migliori 2016-2024 (data: %): 2016-06-24:22.2 2020-03-19:6.6 2020-03-18:6.0 2020-03-17:5.9 2016-11-14:5.2 2016-03-17:4.7 2020-03-16:4.7 2022-06-16:4.4 2016-06-27:4.3 2022-04-26:4.2.
* Ricetta 2, dieci migliori 2021-2024 (data: %): 2022-06-16:4.4 2022-04-26:4.2 2021-11-10:4.0 2022-05-18:3.2 2022-03-01:3.1 2023-05-05:2.8 2024-11-07:2.7 2021-03-04:2.6 2021-12-17:2.5 2024-12-12:2.4.
* Ricetta 3, dieci migliori 2016-2024 (data: %): 2016-06-24:18.7 2019-12-13:6.1 2020-03-24:6.0 2022-04-22:5.7 2019-01-04:5.4 2022-11-04:5.4 2020-03-19:5.3 2022-05-05:5.0 2019-01-03:5.0 2020-03-09:4.8.
* Ricetta 3, dieci migliori 2021-2024 (data: %): 2022-04-22:5.7 2022-11-04:5.4 2022-05-05:5.0 2022-09-26:4.3 2023-05-05:4.0 2024-12-18:3.9 2022-06-09:3.8 2022-12-20:3.7 2021-08-23:3.7 2022-03-09:3.7.

### Giorni da guardare

| giorno | ricetta | fine giornata % | peggio dentro il giorno % | di cui yen % | quota in yen alla chiusura prima (volte il conto) |
|---|---|---|---|---|---|
| 2016-06-24 | 1 | 20,0 | −1,5 | 5,2 | 1,10 |
| 2016-06-24 | 2 | 22,2 | −0,6 | 6,0 | 1,56 |
| 2016-06-24 | 3 | 18,7 | −2,1 | 4,7 | 0,66 |
| 2016-10-07 | 1 | −0,9 | −0,9 | −0,6 | −0,19 |
| 2016-10-07 | 2 | −0,5 | −0,5 | −0,5 | −0,28 |
| 2016-10-07 | 3 | −1,3 | −1,3 | −0,8 | −0,18 |
| 2019-01-03 | 1 | 4,2 | −0,6 | 0,2 | 0,00 |
| 2019-01-03 | 2 | 3,7 | −0,9 | 0,2 | 0,00 |
| 2019-01-03 | 3 | 5,0 | 0,6 | 0,5 | 0,26 |
| 2024-08-02 | 1 | −1,0 | −1,3 | −2,3 | −1,10 |
| 2024-08-02 | 2 | −0,4 | −1,1 | −2,7 | −0,28 |
| 2024-08-02 | 3 | −1,4 | −1,4 | −1,7 | −1,09 |
| 2024-08-05 | 1 | −2,9 | −9,3 | −2,6 | −1,21 |
| 2024-08-05 | 2 | −3,0 | −8,4 | −2,9 | −1,50 |
| 2024-08-05 | 3 | −2,3 | −8,3 | −2,0 | −0,91 |
| 2024-08-06 | 1 | −0,6 | −1,2 | 0,6 | −1,38 |
| 2024-08-06 | 2 | −0,1 | −1,1 | 0,7 | −1,55 |
| 2024-08-06 | 3 | −0,5 | −0,7 | 0,7 | −1,06 |

### Robustezza (accanto, senza decidere)

| ricetta | caso | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2016-2024: punti l'anno / t | 2021-2024 | discesa % | mesi su 100 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | come congelata | 87,0 | 24,9 | 34,4 | 79,7 | 36,1 | 17,9 | −18,4 | −12,4 | −9,9 | 21,7 / 3,49 | −6,7 / −0,73 | −41,4 | 61 |
| 1 | differenza doppia | 78,2 | 18,2 | 26,4 | 68,6 | 27,9 | 10,8 | −23,9 | −17,7 | −15,2 | 14,5 / 2,49 | −12,4 / −1,53 | −50,8 | 58 |
| 1 | segnale vecchio di un giorno | 51,1 | −2,7 | −1,0 | 37,4 | 53,9 | 8,1 | −5,7 | −0,9 | −4,7 | 12,9 / 2,14 | −0,9 / 0,03 | −27,3 | 54 |
| 1 | ordini alle 19:31 | 86,7 | 24,1 | 32,0 | 78,3 | 39,3 | 16,2 | −20,6 | −10,6 | −6,4 | 21,8 / 3,48 | −6,3 / −0,66 | −41,7 | 63 |
| 2 | come congelata | 86,6 | 23,4 | 24,7 | 73,0 | 38,5 | −0,6 | −17,4 | −14,2 | −14,8 | 17,1 / 2,86 | −12,0 / −1,49 | −46,7 | 52 |
| 2 | differenza doppia | 79,7 | 17,5 | 18,9 | 64,2 | 30,7 | −6,2 | −22,2 | −19,0 | −19,0 | 11,1 / 2,00 | −16,8 / −2,21 | −57,5 | 50 |
| 2 | segnale vecchio di un giorno | 55,6 | −0,7 | 9,0 | 34,8 | 26,6 | −7,4 | −7,9 | −1,1 | −9,7 | 9,1 / 1,68 | −6,6 / −0,73 | −36,2 | 51 |
| 2 | ordini alle 19:31 | 85,4 | 21,0 | 22,3 | 70,5 | 40,4 | −1,6 | −21,2 | −12,0 | −10,8 | 16,7 / 2,79 | −11,7 / −1,45 | −47,1 | 53 |
| 3 | come congelata | 75,8 | 23,5 | 29,9 | 78,7 | 41,7 | 29,4 | −21,8 | −14,0 | −7,2 | 21,5 / 3,22 | −5,2 / −0,39 | −46,0 | 65 |
| 3 | differenza doppia | 67,6 | 15,4 | 21,0 | 65,7 | 31,8 | 19,7 | −28,8 | −19,4 | −14,1 | 13,1 / 2,13 | −12,4 / −1,23 | −56,0 | 58 |
| 3 | segnale vecchio di un giorno | 40,0 | −4,8 | −7,0 | 27,8 | 67,5 | 20,2 | −6,8 | −0,6 | −2,8 | 12,5 / 1,90 | 2,0 / 0,38 | −27,5 | 56 |
| 3 | ordini alle 19:31 | 76,1 | 22,8 | 29,6 | 76,9 | 45,3 | 27,6 | −23,4 | −12,0 | −3,7 | 22,0 / 3,26 | −4,6 / −0,32 | −46,4 | 68 |

### Giorni senza prezzo alle 19:01 (fino alle 19:05), 28 coppie

| voce | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| giorni | 260 | 259 | 259 | 259 | 260 | 260 | 260 | 259 | 260 |
| senza nessuna coppia | 0 | 1 | 0 | 2 | 1 | 2 | 1 | 0 | 1 |
| senza almeno metà | 0 | 1 | 0 | 2 | 1 | 2 | 1 | 3 | 1 |
| con almeno una coppia mancante | 0 | 1 | 1 | 4 | 1 | 2 | 4 | 6 | 13 |
| coppie-giorno mancanti su 100 | 0,00 | 0,39 | 0,01 | 0,81 | 0,38 | 0,77 | 0,47 | 1,10 | 0,69 |

## Controllo della differenza vera (euro-dollaro e sterlina-dollaro)

### Differenza misurata fra le offerte contro la tabella (punti base, senza commissione)

| coppia | giorni | anni | quanti | 19:00 media | 19:01 media | 19:01 mediana | tabella, media | giorni su 100 sopra la tabella |
|---|---|---|---|---|---|---|---|---|
| EURUSD | tutti i giorni | 2016-2020 | 1297 | 0,42 | 0,40 | 0,36 | 0,42 | 37 |
| EURUSD | tutti i giorni | 2021-2024 | 1028 | 0,44 | 0,43 | 0,37 | 0,43 | 39 |
| EURUSD | 10% con i punti più grandi | 2016-2020 | 123 | 0,50 | 0,51 | 0,36 | 0,44 | 37 |
| EURUSD | 10% con i punti più grandi | 2021-2024 | 103 | 0,44 | 0,43 | 0,41 | 0,44 | 42 |
| EURUSD | 5% con i punti più grandi | 2016-2020 | 64 | 0,60 | 0,61 | 0,41 | 0,47 | 42 |
| EURUSD | 5% con i punti più grandi | 2021-2024 | 46 | 0,41 | 0,40 | 0,36 | 0,44 | 39 |
| EURUSD | 10%: la ricetta compra | 2016-2020 | 44 | 0,39 | 0,37 | 0,36 | 0,44 | 30 |
| EURUSD | 10%: la ricetta compra | 2021-2024 | 42 | 0,46 | 0,45 | 0,44 | 0,46 | 45 |
| EURUSD | 10%: la ricetta vende | 2016-2020 | 79 | 0,57 | 0,59 | 0,42 | 0,45 | 42 |
| EURUSD | 10%: la ricetta vende | 2021-2024 | 61 | 0,42 | 0,41 | 0,37 | 0,43 | 39 |
| GBPUSD | tutti i giorni | 2016-2020 | 1297 | 1,11 | 1,06 | 0,99 | 0,93 | 63 |
| GBPUSD | tutti i giorni | 2021-2024 | 1027 | 1,09 | 1,06 | 0,95 | 1,05 | 46 |
| GBPUSD | 10% con i punti più grandi | 2016-2020 | 126 | 1,28 | 1,22 | 1,10 | 1,01 | 69 |
| GBPUSD | 10% con i punti più grandi | 2021-2024 | 104 | 1,22 | 1,16 | 0,96 | 1,04 | 48 |
| GBPUSD | 5% con i punti più grandi | 2016-2020 | 68 | 1,28 | 1,24 | 1,17 | 1,01 | 75 |
| GBPUSD | 5% con i punti più grandi | 2021-2024 | 48 | 1,40 | 1,35 | 0,95 | 1,07 | 48 |
| GBPUSD | 10%: la ricetta compra | 2016-2020 | 61 | 1,28 | 1,28 | 1,17 | 1,03 | 74 |
| GBPUSD | 10%: la ricetta compra | 2021-2024 | 33 | 1,22 | 1,15 | 1,01 | 1,00 | 61 |
| GBPUSD | 10%: la ricetta vende | 2016-2020 | 65 | 1,29 | 1,17 | 1,04 | 0,98 | 65 |
| GBPUSD | 10%: la ricetta vende | 2021-2024 | 71 | 1,23 | 1,17 | 0,93 | 1,05 | 42 |

Anno per anno, 19:01, tutti i giorni (misurata / tabella):

| coppia | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| EURUSD | 0,47 / 0,38 | 0,39 / 0,50 | 0,37 / 0,44 | 0,34 / 0,37 | 0,43 / 0,43 | 0,35 / 0,37 | 0,57 / 0,61 | 0,50 / 0,37 | 0,31 / 0,37 |
| GBPUSD | 1,30 / 0,88 | 0,89 / 0,90 | 0,89 / 0,88 | 1,01 / 0,87 | 1,19 / 1,13 | 0,83 / 0,87 | 1,31 / 1,43 | 1,30 / 1,00 | 0,81 / 0,87 |

### Le sole due coppie, stesse quote di euro e sterlina della ricetta 3 (fino al 13 dicembre 2024)

| segnale | ordini | 2016-2020: punti l'anno / t | 2021-2024 | 2016-2024 | anno per anno 2016-2024 |
|---|---|---|---|---|---|
| prezzo di vendita nostro (come la ricetta) | come nel motore | 12,0 / 2,15 | 2,1 / 0,50 | 7,5 / 2,07 | 25,0; 10,6; −6,2; 27,9; 6,4; 9,7; 8,0; −8,7; 0,4 |
| prezzo di vendita nostro (come la ricetta) | i due prezzi veri | 11,9 / 2,14 | 2,3 / 0,53 | 7,6 / 2,08 | 24,6; 10,9; −6,4; 27,8; 6,5; 9,8; 7,2; −9,4; 2,5 |
| prezzo di vendita delle offerte | i due prezzi veri | 13,5 / 2,40 | 2,1 / 0,50 | 8,3 / 2,26 | 28,6; 12,4; −5,0; 26,8; 8,4; 10,1; 6,9; −9,3; 1,6 |
| prezzo di mezzo delle offerte | come nel motore | 13,4 / 2,40 | 1,3 / 0,35 | 7,9 / 2,16 | 27,7; 13,3; −6,0; 26,9; 9,0; 8,9; 4,2; −8,4; 1,4 |
| prezzo di mezzo delle offerte | i due prezzi veri | 13,3 / 2,38 | 1,6 / 0,40 | 8,0 / 2,17 | 27,5; 13,6; −6,0; 26,2; 9,0; 9,5; 3,0; −9,1; 3,7 |
| prezzo di vendita nostro (come la ricetta) | nessuna spesa, al prezzo di mezzo | 14,9 / 2,60 | 5,6 / 1,16 | 10,7 / 2,85 | 27,6; 13,5; −3,4; 31,1; 9,7; 13,5; 10,5; −6,6; 6,2 |
| prezzo di vendita delle offerte | nessuna spesa, al prezzo di mezzo | 16,8 / 2,90 | 5,6 / 1,15 | 11,7 / 3,08 | 32,8; 15,2; −2,2; 30,6; 11,4; 14,2; 10,4; −6,1; 5,1 |
| prezzo di mezzo delle offerte | nessuna spesa, al prezzo di mezzo | 16,3 / 2,84 | 5,3 / 1,08 | 11,3 / 2,98 | 30,7; 16,3; −3,3; 29,8; 12,1; 13,7; 7,0; −5,8; 7,0 |

* EURUSD: legame fra i punti con il prezzo di vendita e con il prezzo di mezzo 0,983; verso diverso 3,2 giorni su 100.
* GBPUSD: legame fra i punti con il prezzo di vendita e con il prezzo di mezzo 0,955; verso diverso 4,6 giorni su 100.

## Che cosa non è verificato
* La differenza vera sulle altre 26 coppie e sugli incroci; l'esecuzione vera alle 19:01; il lotto di 1.000 unità sul listino.
* I prezzi 2021-2024 contro una seconda fonte (oltre a euro e sterlina usati qui sopra).
* Nessuna prova su segnali mescolati negli anni di giudizio (non chiesta).

## Comandi fermati dal blocco
Uno, all'inizio: un comando che leggeva solo file di questa prova ma chiedeva a `git log` anche la data del salvataggio (formato diverso da quello ammesso). L'ho riscritto con `git log -1 --format=%h` e percorsi interi.

## Fatti per la scheda
* Alle 19:01 di New York, 2021-2024, le offerte di Dukascopy danno in media una differenza di 0,43 punti base su euro-dollaro (tabella 0,43) e 1,06 su sterlina-dollaro (tabella 1,05); nel 2023 la tabella è più bassa del misurato (0,37 contro 0,50 e 1,00 contro 1,30), senza commissione.
* La copia pubblica delle offerte per il 2024 finisce al 13 dicembre.
