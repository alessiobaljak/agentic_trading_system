# Prova 366: comprare il crollo della mattina in un'azione appena salita molto

Calcolata il 2 gennaio 2027, solo sul 2016-2024 (2264 sedute). Conto 10.000 $.

## Riepilogo
**La versione A non passa. esame intero: no** (anni in perdita 2016, 2018, 2021, 2022, 2024). B e C non passano nemmeno loro. Il 2025-2026 non è stato guardato.

| Condizione della lettura (versione A) | Richiesto | Misurato | Esito |
|---|---|---|---|
| 1. Rende più dello SPY | più di 14,41% l'anno | 8,41% l'anno | no |
| 1. Discesa non peggiore | non oltre -33,7% | -36,1% | no |
| 2. Sharpe sopra quello dello SPY (probabilità) | almeno 0,80 | 0,19 | no |
| 2. Serie differenza, sconto per 3 versioni | almeno 0,80 | 0,06 | no |
| 3. Segnale rimescolato (200 giri) | criterio 1 al massimo 5 su 100 | 0 su 200 | sì |
| 4. Anni in perdita oltre gli interessi | 0 | 5 | no |
| 4. t robusto | almeno 3 | 1,20 (con 65 ritardi 1,25) | no |
| 4. Probabilità che non sia fortuna, con sconto | almeno 0,80 | 0,49 | no |
| Minimo di casi | 150 esecuzioni | 202 | sì |

I giorni efficaci (2161) sono meno dei giorni veri (2264): il t e le probabilità con il tetto sono gli stessi. Gli anni in perdita contati col guadagno composto sono gli stessi cinque.

## La prova come è scritta
Vedi `REGOLE.md`. Azione salita di almeno il 50% in cinque sedute; ordine di acquisto al 70% della chiusura precedente fra le 9:30 e le 11:00; uscita in giornata (A: obiettivo +15% o chiusura; B: sempre chiusura; C: come A con 80%); 25% del conto per titolo, al massimo 4.

## Implementazione
File in `stock/ricerca/prova_366/`: `candidati.py`, `scarica.py`, `casi.py`, `calcolo.py`, `controlli.py` (copie; si eseguono dalla cartella `stock/ricerca/dati/p366/tmp/`, dove ci sono anche i dati scaricati, 121 MB in tutto). Letture in `AMBIGUITA.md`, operazioni in `operazioni_A.csv`, `_B`, `_C`, numeri completi in `risultati.json`. Nessun salvataggio in git (non è compito mio). Seme 366.

Dati: candidati da `barre_tutte.parquet`; giornaliere, aste di chiusura e barre da 1 minuto da Alpaca in sola lettura (circa 2.400 richieste, nessuna attesa per troppe richieste).
Casi confermati 12.158 titolo-giorno. Scartati: 209 senza controllo possibile su Alpaca, 10 perché la chiusura è di un'altra società, 8 con salita sotto il 45%, 7 senza barra nel giorno dell'acquisto, 0 per le rettifiche.

## Versioni provate
Tre, tutte dichiarate: A, B, C. In `varianti.csv` ci sono anche le nove righe "solo informazione" e il segnale rimescolato. Nessuna interrotta.

## Risultati per versione
| | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe oltre i contanti | Spese $ (scarto compreso) | Conto finale $ | Mesi in guadagno su 100 | Mesi oltre gli interessi |
|---|---|---|---|---|---|---|---|---|
| A | 202 | 8,41% | -36,1% | 0,41 | 1.205 | 20.652 | 74 | 35 |
| B | 202 | -11,27% | -74,6% | -0,49 | 516 | 3.414 | 66 | 27 |
| C | 682 | 7,14% | -69,6% | 0,32 | 3.119 | 18.576 | 61 | 47 |
| SPY stessi giorni | | 14,41% | -33,7% | 0,73 | | | 71 | 70 |

I "mesi in guadagno" del conto sono alti perché nei mesi senza operazioni i contanti rendono interessi: la colonna accanto li toglie.

| | t robusto | Probabilità non fortuna (sconto) | Sopra lo SPY | Differenza | Esame |
|---|---|---|---|---|---|
| A | 1,20 | 0,49 | 0,19 | 0,06 | no: 5 anni in perdita |
| B | -1,37 | 0,00 | 0,00 | 0,00 | no: 6 anni in perdita (2016, 2018, 2019, 2021, 2022, 2024), netto negativo |
| C | 0,95 | 0,38 | 0,11 | 0,11 | no: 3 anni in perdita (2016, 2018, 2021) |

### Per anno (conto intero, interessi compresi; fra parentesi il numero di operazioni)
| Anno | A | B | C | SPY | Contanti |
|---|---|---|---|---|---|
| 2016 | -6,3% (3) | -6,3% (3) | -20,4% (15) | 12,0% | 0,3% |
| 2017 | 22,3% (9) | 5,0% (9) | 32,5% (25) | 21,7% | 0,9% |
| 2018 | -2,2% (11) | -21,2% (11) | -33,6% (26) | -4,6% | 1,9% |
| 2019 | 10,4% (5) | 0,9% (5) | 12,4% (18) | 31,2% | 2,1% |
| 2020 | 76,4% (38) | 54,4% (38) | 140,0% (139) | 18,3% | 0,4% |
| 2021 | -3,4% (41) | -46,4% (41) | -49,5% (152) | 28,7% | 0,0% |
| 2022 | -6,2% (22) | -12,5% (22) | 15,1% (80) | -18,2% | 2,0% |
| 2023 | 33,2% (20) | 12,6% (20) | 59,0% (66) | 26,2% | 5,2% |
| 2024 | -21,6% (53) | -46,5% (53) | 6,3% (161) | 24,9% | 5,1% |

### La versione A per operazione
Media netta +1,2%, mediana +7,4%, vinte 59%; 98 uscite all'obiettivo e 104 in chiusura; investito in media il 23% del conto per operazione, in 169 giorni. Le 10 migliori fanno +9.919 $ su un totale di +7.360 $; le 10 peggiori -26.791 $. Le quattro peggiori (TWG -93%, ORIS -76%, SWIN -75%, LUNR -64%) sono crolli veri: i giorni dopo il prezzo resta basso.
Media netta per anno: 2016 -9,1%, 2017 +8,3%, 2018 -1,3%, 2019 +6,9%, 2020 +6,8%, 2021 -0,2%, 2022 -2,9%, 2023 +5,9%, 2024 -2,4%.

### Segnale rimescolato
Rendimento l'anno mediano 0,4%, 95 giri su 100 sotto 4,9%, discesa mediana -31%; 2 giri su 200 rendono più della vera A, nessuno supera il criterio 1. In 8 operazioni il sostituto è stato preso dal mese.

## Sensibilità
| | Rendimento l'anno | Discesa | Sharpe |
|---|---|---|---|
| A come scritta | 8,41% | -36,1% | 0,41 |
| A scarto 0,50% per lato | 2,13% | -47,0% | 0,11 |
| A solo se il prezzo passa L dell'1% (184 operazioni) | 3,66% | -47,7% | 0,19 |
| A senza le 10 migliori | 3,22% | -45,0% | 0,16 |
| B scarto 0,50% / passa 1% / senza 10 | -15,8% / -15,8% / -19,5% | -82% / -85% / -87% | -0,72 / -0,74 / -1,04 |
| C scarto 0,50% / passa 1% / senza 10 | -9,2% / 1,6% / 0,7% | -80% / -75% / -73% | -0,17 / 0,15 / 0,13 |

Nessuna di queste cambia l'esito.

## Anomalie e possibili errori
* Barre da 1 minuto contro giornaliere di Alpaca: su 12.158 casi il minimo differisce di oltre l'1% in 21, il massimo in 25; in 1 caso su 424 la giornaliera scende sotto il 70% e i minuti no. Nessun prezzo di acquisto di A, B, C è fuori dall'intervallo del giorno.
* Tre vendite (contate sulle tre versioni insieme) senza asta di chiusura, fatte alla chiusura del giorno; una con asta oltre il 10% dall'ultimo minuto. Nessun titolo rimasto sospeso fino a sera.
* Giorni in cui la lettura sui 4 posti fa differenza: A 0, B 0, C 3. Ordini mandati da A: 222, non eseguiti 17.
* Conteggi dello scout e miei tornano: tocchi fra 9:30 e 11:00 nel 2019 5 e 5, nel 2021 51 e 50, nel 2022 27 e 26.
* Fra i 12.158 casi non risulta nessun frazionamento con effetto nel giorno dell'acquisto: il controllo usa il rapporto fra prezzi grezzi e corretti di Alpaca, senza un elenco esterno (non verificato altrimenti).
* **Limite del trader giornaliero**: con 10.000 $ la vecchia regola americana (sotto 25.000 $ al massimo 3 operazioni in giornata in 5 sedute) sarebbe stata superata in 29 sedute. Non è nella scheda del mercato e non è nel calcolo; se e come oggi vale non l'ho verificato.
* In `dati/p366/tmp/` ci sono anche file dello scout che riguardano la prova 367: non li ho aperti né toccati.
* `barre_tutte` non ha le fiammate di un giorno di titoli mai scambiati (scritto nelle regole).
* Tassa SEC di oggi applicata a tutti gli anni (come la scheda).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
* La regola sul limite del trader giornaliero va scritta nella scheda del mercato (controllata alla fonte)? Vale per ogni strategia in giornata con 10.000 $.

## Cosa non è verificato
Nessuna revisione indipendente del codice; esecuzione dell'ordine limite solo sulle barre da 1 minuto (non c'è il libro degli ordini); le barre di Alpaca non sono state confrontate con un'altra fonte.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (chiuse alle 10:40, prima di ogni rendimento). Le due che si potevano leggere in un altro modo: i 4 posti si occupano quando l'ordine parte; 14 società prese dal filtro dei nomi da fondo restano nell'universo.

## Fatti per la scheda
* Le barre da 1 minuto e giornaliere di Alpaca non sempre coincidono sugli estremi: su 12.158 titoli-giorno molto mossi il minimo differisce di oltre l'1% in 21 e il massimo in 25 (2 gennaio 2027).
* Le aste di chiusura di Alpaca si scaricano in fretta a blocchi di un mese per 100 simboli (2016-2024: 126 richieste per circa 12.000 titoli-giorno).
