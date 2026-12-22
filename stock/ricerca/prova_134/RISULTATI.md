# Prova 134: tendenza azione per azione (nuovo massimo, stop che sale), 2017-2024, 2.012 giorni, non committato

**Esito: non passa l'esame e non passa il criterio del proprietario. Il periodo chiuso non è stato aperto** (la versione fissata V5 non
passa il criterio). Non giudico la credibilità: spetta al revisore.

## Cosa può sbagliare
1. **Completezza delle società uscite non provata**: l'elenco di Alpaca non le ha; l'elenco è ricostruito da più fonti (`AMBIGUITA.md`, punto 4).
   Una mancanza alzerebbe i risultati, non li abbasserebbe (di solito).
2. **Pesi ricalcolati a ogni chiusura** (come nello studio del 2025): le regole non lo dicono. Il peso fissato all'ingresso non è calcolato e
   può cambiare il rendimento, soprattutto perché taglia le posizioni che salgono di più.
3. **I posti sono sempre pieni**: 86.328 segnali in V1 (contati ogni giorno), 364 ingressi. Il risultato è quello dei segnali con più
   controvalore nel giorno in cui si libera un posto, non della regola su tutte le azioni come negli studi.
4. Massimo dal 2016, non di sempre; si parte in contanti nel 2017 e il primo giorno entrano 40 titoli grandi: conta molto il punto di partenza.
5. La pulizia degli scorpori (giorno a 0) e le liste a mano sono scelte mie; nessuna tocca una posizione tenuta.
6. Il caso -30% colpisce anche acquisizioni vere con prezzo non fermo (8 in V1): è pessimista.
7. Il moltiplicatore 10 è **confermato** sull'articolo del 2005; la finestra di 42 giorni dell'ampiezza media viene dal lavoro del 2025.
8. ETF: qualche fondo può essere rimasto nell'universo per i nomi misti (SPTS); non compare fra le operazioni.

## La prova come è scritta, e scala di tempo
Regole in `REGOLE.md`, letture in `AMBIGUITA.md`. Dalle regole: «Entrata: chiusura aggiustata maggiore o uguale alla più alta chiusura dal
4/1/2016 [...] Si compra all'apertura dopo», «Stop: il più alto fra lo stop di ieri e (chiusura - k x ATR a 42 giorni)», «Al massimo 40
posizioni; peso inverso alla volatilità a 42 giorni, tetto 5%», «Versione fissata ora per il periodo chiuso: V5». Giorni di borsa, segnale
alla chiusura, ordine all'apertura dopo; conto su 252 giorni.

## Implementazione
`scarica.py`, `completa.py` (elenco dei titoli), `pulizia.py`, `copertura.py`, `prova.py`, `accanto.py`, `verifiche_prova134.py`; dati in `dati/`
(1,8 GB, ignorata da git). Regole committate dalla sessione principale; il codice non è committato. Seme 134.

## Varianti (6, più 6 casi -30% e il controllo a caso: 13 righe in `varianti.csv`, nessun errore)
| V | Regola | Annuo conto | Discesa | Sharpe oltre contanti | t robusto | Prob. batte SPY | Anni non positivi | Criterio | Esame | Ingressi | Costi l'anno | Con -30% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | k=10, 100% | 10,2% | -25,8% | 0,57 | 1,74 | 0,33 | 2018, 2022, 2023 | no | no | 364 | 0,32% | 9,2% |
| V2 | k=10, 150% | 11,5% | -33,2% | 0,50 | 1,50 | 0,25 | 2018, 2022, 2023 | no | no | 364 | 0,42% + debito 3,4% | 10,1% |
| V3 | k=5, 100% | 10,5% | -25,6% | 0,62 | 1,73 | 0,40 | 2022, 2023 | no | no | 1.090 | 0,56% | 9,2% |
| V4 | massimo di 252 giorni | 11,4% | -23,3% | 0,65 | 2,03 | 0,41 | 2022 | no | no | 363 | 0,32% | 11,0% |
| **V5 (fissata)** | V1 + resto in SPY | **10,7%** | -26,6% | 0,59 | 1,83 | 0,35 | 2018, 2022, 2023 | **no** | no | 364 | 0,32% | 9,6% |
| V6 | SPY 100% + V1 al 50% | 15,3% | **-43,7%** | 0,61 | 1,93 | 0,37 | 2018, 2022 | no (discesa) | no | 364 | 0,19% + debito 3,4% | 14,8% |
| SPY (stessi giorni) | | 14,7% | -33,7% | 0,72 | | | | | | | | |

### Anni (%)
| V | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V1 | 18,1 | 0,3 | 21,3 | 15,6 | 10,9 | -9,5 | 4,0 | 25,4 |
| V3 | 21,4 | 1,3 | 19,7 | 9,2 | 22,2 | -11,0 | 0,5 | 26,5 |
| V4 | 18,1 | 0,8 | 21,9 | 19,2 | 12,8 | -7,8 | 12,5 | 17,4 |
| V5 | 18,1 | 0,3 | 21,3 | 19,5 | 10,9 | -9,5 | 4,0 | 25,4 |
| V6 | 26,5 | -8,6 | 39,3 | 20,4 | 30,3 | -25,9 | 23,9 | 34,5 |
| SPY | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |

(L'esame giudica il rendimento oltre i contanti: per questo 2018 e 2023, di poco positivi sul conto, risultano negativi.)

### Accanto
* Beta / correlazione con SPY: V1 0,66 / 0,80; V3 0,54 / 0,71; V5 0,68 / 0,81; V6 1,33 / 0,98.
* 77 giorni con SPY sotto -2% (media -3,15%): V1 -2,14%, V3 -1,98%, V5 -2,18%, V6 -4,23%.
* Correlazione di V1 con le promosse: 13 0,10; 20 0,39; 50 0,50; 56 0,67; 88 0,01; 96 0,57; 116 0,71 (V5 quasi identiche).
* V1, 324 operazioni chiuse: 49% in guadagno, media +8,1%, mediana -0,5%, durata media 313 giorni di calendario; il 7% migliore vale il 115%
  della somma delle rese (le altre, insieme, perdono), come negli studi.
* 25 uscite per titolo sparito (acquisizioni). V2 e V6: margine minimo 65%, nessuna chiusura forzata.

## Controllo contro la fortuna (200 giri di entrate a caso, stesso numero al giorno e stesso stop)
| | 5° | mediana | 95° | V1 | percentile di V1 |
|---|---|---|---|---|---|
| Annuo conto | 8,5% | 11,6% | 14,7% | 10,2% | 22° |
| Sharpe oltre contanti | 0,42 | 0,59 | 0,73 | 0,57 | 43° |
| Discesa | -38% | -34% | -31% | -26% | migliore di tutte |

**Il nuovo massimo non aggiunge rendimento alla scelta a caso**; riduce la discesa.

## Variante migliore e vicine
Per Sharpe V4 (0,65), per rendimento V6 (15,3%, solo per la leva sopra lo SPY). V1, V3, V4, V5 stanno fra 10,2% e 11,4%: stop a 5 o 10 volte
e massimo di sempre o di un anno cambiano poco. Nessuna si avvicina allo Sharpe dello SPY (0,72).

## Anomalie e possibili errori di dati
* **L'elenco dei titoli di Alpaca non contiene le società uscite** (TWTR, FRC, SIVB, ATVI, ABMD, MON...), anche se le barre ci sono. Le prove che
  hanno costruito l'universo con `dati_comuni.elenco_titoli` (per esempio `universo_mensile`, `mensili_tutti`) hanno probabilmente una
  distorsione da sopravvivenza. Non ho toccato il caricatore.
* Alpaca applica a rovescio il fattore di molti scorpori (lista in `correzioni.csv`); UHAL 2022 non rettificato.
* I simboli di collaudo (ZVZZT...) hanno barre con controvalori da titolo vero.
* Lo stesso simbolo restituisce società diverse a seconda del parametro «asof».

## Varianti non previste che proporrei (non eseguite)
1. Peso fissato all'ingresso e mai ritoccato (l'altra lettura dei pesi): è quella che lascia correre le code.
2. Nessun tetto di 40 posizioni, pesi piccoli su tutti i segnali: è la forma dello studio.
Non ho motivo di credere che colmino 4 punti l'anno dallo SPY, visto il controllo a caso.

## Domande aperte
1. Le prove già fatte sull'universo dell'elenco di Alpaca vanno ricontrollate per le società uscite mancanti?
2. Le correzioni degli scorpori vanno portate nel caricatore comune (lo decide la sessione principale)?

## Letture scelte
Tutte in `AMBIGUITA.md`.
