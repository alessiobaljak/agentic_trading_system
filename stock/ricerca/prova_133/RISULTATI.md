# Prova 133: fondo a 12 scadenze contro fondo a una scadenza (gas e petrolio). Risultati, 22 dicembre 2026

## Riepilogo
* **La versione fissata (V2, gas secondo la pendenza) non passa**: rende il 9,2% l'anno contro il 14,6% dello SPY, discesa -36,3% contro -33,7%, t 1,51 (serve 3), probabilità di battere lo SPY 0,17 (serve 0,80), 2018 e 2022 negativi. Inoltre è **non eseguibile** con 25.000 $: 18 ordini su UNL su 108 superano il 5% del controvalore medio (il più grande è 2,2 volte il controvalore di un giorno).
* **Nessuna variante passa l'esame.** Il criterio del proprietario lo passa solo **V1** (sempre lungo UNL e corto UNG): 15,5% contro 14,6%, discesa -31,4% contro -33,7%. Il margine è di 0,9 punti e si perde con il prestito di UNG al 10% (13,1%).
* **Il segno della pendenza non aggiunge nulla**: al contrario rende di più sul gas (11,0% contro 9,2%), e spostato a caso di mesi fa meglio nella maggior parte delle estrazioni (V2 al 26° percentile).
* **Periodo chiuso 2025-2026: non aperto** (V2 non passa il criterio).

## La prova come è scritta, e scala di tempo
`REGOLE.md` (non modificata). Pendenza = «rendimento a 63 giorni del fondo a 12 mesi meno quello del fondo vicino. Decisione a fine mese, ordine alla chiusura del primo giorno dopo». Sviluppo 1/1/2016-31/12/2024; la serie ha 2.263 giorni (5/1/2016-31/12/2024), 108 decisioni. Pendenza positiva in 69 mesi su 108 per il gas e 60 per il petrolio.

## Implementazione
`scarica.py`, `prova.py`, `verifiche_prova133.py` (non committati). Letture delle regole: `AMBIGUITA.md`, scritta prima del calcolo. Dati in `dati/` (Yahoo dal 2015, Alpaca dal 2016 aggiustati e grezzi). Contanti e esame dai file comuni.

## Varianti provate
6 varianti, 18 controlli (coppia al contrario, costo 0,60% su UNL e USL, prestito 10% su UNG), 4 controlli col segno spostato (1.000 estrazioni ciascuno): 28 righe in `varianti.csv`, tutte riuscite. Il primo lancio si è fermato **dopo** la registrazione, nel calcolo delle correlazioni (nome di colonna sbagliato per la prova 20); corretto il nome e rilanciato senza registrare di nuovo; le verifiche confermano che le serie salvate coincidono con il registro.

## Risultati (`risultati/riepilogo.csv`)
Annuo composto sul conto; t, probabilità e Sharpe sono oltre i contanti. SPY tenuto negli stessi giorni: 14,6% l'anno, discesa -33,7%, Sharpe 0,74.

| Variante | Annuo | Discesa | Sharpe | t robusto | Prob. di battere lo SPY | Anni negativi | Criterio | Esame | Non eseguibile |
|---|---|---|---|---|---|---|---|---|---|
| V1 gas sempre | 15,5% | -31,4% | 0,75 | 2,55 | 0,51 | 2018, 2022 | **sì** | no | no |
| **V2 gas pendenza (fissata)** | 9,2% | -36,3% | 0,45 | 1,51 | 0,17 | 2018, 2022 | no | no | **sì** |
| V3 petrolio pendenza | 10,5% | -30,4% | 0,54 | 1,81 | 0,25 | 2018, 2022 | no | no | senza UNL |
| V4 gas e petrolio | 8,4% | -33,3% | 0,43 | 1,41 | 0,15 | 2018, 2022 | no | no | sì |
| V5 V4 senza SPY | -11,6% | -72,2% | -0,89 | -2,83 | 0,00 | 8 su 9 | no | no | sì |
| V6 petrolio sempre | 13,0% | -30,4% | 0,67 | 2,20 | 0,40 | 2018, 2022 | no | no | senza UNL |

### Costi l'anno (parte del conto)
| Variante | Ordini | Debito | Prestito |
|---|---|---|---|
| V1 | 0,1% | 2,1% | 0,9% |
| V2 | 0,8% | 2,1% | 0,9% |
| V3 | 1,0% | 2,1% | 0,9% |
| V4 | 1,2% | 2,8% | 1,2% |
| V5 | 3,2% | 0,2% | 3,0% |
| V6 | 0,1% | 2,1% | 0,9% |

### Anni (sul conto, %)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 13,6 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| V1 | 12,0 | 25,4 | -8,0 | 32,9 | 31,7 | 27,9 | -18,2 | 28,4 | 20,5 |
| V2 | 8,0 | 25,4 | -9,9 | 28,7 | 22,9 | 23,2 | -29,3 | 20,8 | 8,7 |
| V3 | 8,2 | 13,5 | -9,4 | 23,5 | 32,2 | 22,3 | -21,3 | 22,5 | 14,9 |
| V4 | 6,4 | 18,6 | -11,2 | 24,4 | 30,7 | 20,9 | -27,7 | 20,3 | 7,9 |
| V5 | -10,0 | 0,2 | -9,9 | -6,4 | 2,2 | -8,8 | -22,4 | -5,6 | -36,4 |
| V6 | 13,1 | 18,1 | -6,0 | 25,7 | 32,8 | 24,0 | -21,5 | 23,6 | 19,2 |

Gli «anni non positivi» dell'esame sono oltre i contanti (per questo V5 nel 2017 conta come negativo).

### Beta e giorni brutti
82 giorni con lo SPY sotto -2% (SPY in media -3,12%): V1 -2,97%, V2 -3,03%, V3 -3,04%, V4 -3,01%, V5 +0,19%, V6 -3,01%. Beta sullo SPY: V1 0,96, V2 0,97, V3 0,98, V4 0,96, V5 -0,09, V6 0,97.

### Correlazione con le promosse (`risultati/correlazioni_promosse.csv`)
| | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1 | 0,01 | 0,44 | 0,57 | 0,73 | 0,02 | 0,57 | 0,82 |
| V2 | 0,00 | 0,44 | 0,57 | 0,73 | 0,03 | 0,58 | 0,83 |
| V3 | -0,01 | 0,50 | 0,63 | 0,80 | 0,02 | 0,64 | 0,90 |
| V4 | -0,01 | 0,48 | 0,60 | 0,77 | 0,03 | 0,62 | 0,87 |
| V5 | 0,01 | -0,04 | -0,05 | -0,06 | 0,02 | -0,03 | -0,09 |
| V6 | -0,02 | 0,51 | 0,63 | 0,80 | 0,02 | 0,64 | 0,90 |

Le correlazioni alte vengono dallo SPY: tolto lo SPY a entrambe le serie, per V1-V4 e V6 stanno fra 0,03 e 0,18.

## Controlli
| Variante | Base | Coppia al contrario | Costo 0,60% | Prestito 10% su UNG |
|---|---|---|---|---|
| V1 | 15,5% | 6,3% | 15,4% | 13,1% |
| V2 | 9,2% | 11,0% | 8,5% | 7,8% |
| V3 | 10,5% | 9,5% | 9,6% | 10,5% |
| V4 | 8,4% | 8,9% | 7,3% | 7,4% |
| V5 | -11,6% | -6,4% | -14,0% | -13,6% |
| V6 | 13,0% | 9,1% | 13,0% | 13,0% |

Segno spostato a caso (`risultati/controllo_a_caso.csv`):

| Variante | Annuo vero | Mediana delle estrazioni | 95° percentile | Percentile del vero |
|---|---|---|---|---|
| V2 | 9,2% | 11,7% | 16,2% | 26° |
| V3 | 10,5% | 10,4% | 13,1% | 60° |
| V4 | 8,4% | 9,7% | 14,1% | 28° |
| V5 | -11,6% | -6,8% | 0,8% | 16° |

## Variante migliore e varianti vicine
V1: lungo il fondo a 12 mesi del gas e corto il vicino, sempre. Al contrario rende 6,3%: la differenza fra i due fondi del gas c'è. La stessa regola sul petrolio (V6) rende 13,0%, sotto lo SPY. V1 non passa l'esame (t 2,55, 2018 e 2022 negativi), non era la versione fissata, ed è quasi tutta SPY (beta 0,96): l'aggiunta della coppia vale circa 1 punto l'anno dopo debito e prestito.

## Periodo chiuso
Non aperto: V2 non passa il criterio del proprietario. `vault.segna_apertura(133)` non è stato chiamato; in `dati/` non c'è nulla dopo il 31/12/2024.

## Cosa può sbagliare
* **Debito**: ho contato il 6,75% su tutti i lunghi oltre il 100%, senza usare il ricavato dei corti. Con la lettura opposta le varianti sopra SPY guadagnerebbero circa 2 punti l'anno (V4 circa 2,8). È una somma a mente, non calcolata: V2 (circa 11%) resterebbe sotto lo SPY; **V6 (circa 15%) potrebbe passare il criterio**.
* UNL è sottilissimo: 30 giorni senza scambi (prezzo fermo), 35 giorni in cui Yahoo e Alpaca differiscono di oltre l'1%. Il costo 0,30% per lato è una stima; si assume anche di poter eseguire in chiusura.
* Corti: prestabilità di UNG e USO nel passato non verificata; il margine all'ordine (quello iniziale del broker) non è modellato, solo quello minimo a fine giornata.
* V5 ha due chiusure forzate (2/4/2020 con USO a 5,11 $ e 12/1/2024 con UNG a 6,82 $): il minimo di 5 $ a quota sui corti pesa quasi quanto il valore.
* Nove anni e 108 decisioni: per un segno mensile sono pochi.
* USO ha cambiato il modo di tenere i contratti nell'aprile 2020: da allora non è più un fondo a una sola scadenza, quindi la «pendenza» del petrolio dopo il 2020 misura meno bene la curva (fatto noto, non verificato sui dati di questa prova).

## Anomalie e possibili errori di motore o dati
Nessun errore nei caricatori o nei dati comuni. Solo le particolarità di UNL qui sopra.

## Varianti non previste che proporrei (non eseguite)
Nessuna: il segno non ha contenuto e la coppia fissa sul gas è piccola. Cercare altri parametri sarebbe adattamento.

## Domande aperte
1. Il ricavato dei corti riduce il debito sul conto Alpaca? Va deciso una volta per tutte le prove lunghe e corte: qui può cambiare l'esito del criterio di V6.
2. Le regole dicono che il periodo chiuso si apre con esame o criterio **e revisione**; il mandato diceva solo criterio. Qui non è servito scegliere.

## Letture delle regole scelte
Elenco intero in `AMBIGUITA.md` (12 punti: debito, liquido libero, costo dello SPY, ribilancio mensile, pendenza, primo giorno della serie, quote intere, chiusura forzata, non eseguibile, segno a caso, prestito, periodo chiuso).
