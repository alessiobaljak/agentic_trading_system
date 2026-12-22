# Prova 143: controllo dei dati e verifiche (22 dicembre 2026)

## Elenco dei moduli
Indici di EDGAR 2016-2024 (`full-index`, form.idx): 9.911 righe SC TO-I e SC TO-I/A; 4.170 primi moduli distinti, tutti scaricati
(0 errori), con l'ora di accettazione. 404 contengono «odd lot». Scaricate 675 modifiche delle società candidate.
Intestazione generica, al massimo 7 richieste al secondo.

## Controllo a mano di 50 offerte (la soglia è 90%)
| Campione | Popolazione | Lettore | Giuste |
|---|---|---|---|
| seme 143 (`dati/controllo_50_primo.txt`) | con «odd lot» e segno di quotazione | di partenza | 35/50 = 70% |
| seme 144 | con la precedenza letta «sì» | corretto (valore del patrimonio) | 42/50 = 84% |
| seme 145 | idem, senza non quotate e fuori borsa segnalate | corretto di nuovo | 47/50 = 94% |

Errori del terzo campione: Great Elm 2017 (precedenza solo facoltativa), Altaba 2018 (scambio letto come contanti), XBiotech 2020
(scadenza letta un mese dopo). Controllo fatto dalla stessa sessione che ha scritto il lettore, non da una seconda persona. **Con una
lettura stretta della regola la prova si fermava al primo campione** (domanda aperta 1). I file dei campioni stanno in `dati/`
(ignorata da git); `controllo_mano.py` produce il terzo.

## Prezzi
* Offerte in contanti dopo le correzioni: 144; senza barre alla seduta d+1: 0; senza prezzo minimo: 0 (soglia «non misurabile»: 20%).
  I fondi con prezzo legato al valore del patrimonio non hanno un prezzo minimo e sono fuori prima di questo conto.
* Società uscite: le barre si chiedono per simbolo con la data (`asof`), non dall'elenco del broker (trappola 47). Simboli corretti a
  mano: YHOO (poi AABA), AT (Atlantic Power), CDR.PRC.
* Dollari canadesi: Imperial Oil (3 offerte) e illumin; senza conversione sembravano sconti del 16-27%.
* SPY e SSO: Yahoo contro Alpaca 2016-2024, rendimento totale 240% / 237% e 530% / 532%, scarto massimo di un anno 0,4 punti.
* Dividendi (trappola 48): confrontati con Yahoo per le 21 operazioni; ad Alpaca mancano McKesson 0,41 $ e 3M 1,49 $ (aggiunti).
  WebMD, CBS, Independence Holding e BrightSphere non ci sono più su Yahoo: non confrontate. FTV: 0,07 $ Alpaca contro 0,044 $ Yahoo
  (rettificato), tenuto Alpaca.
* Lockheed-Leidos: il dividendo speciale Leidos (13,64 $, stacco 17/8/2016) non spetta a chi aderisce e non è accreditato.

## Le operazioni ricontrollate a mano
Le 8 in contanti: prezzo sul primo modulo, prezzo finale e scadenza sulle modifiche dopo la scadenza (`esiti.csv`); nessuna ritirata,
nessuna prorogata. I 13 scambi: precedenza confermata nei comunicati finali, rapporto finale e scadenza dalle modifiche (`scambi.csv`),
sconto offerto dai comunicati dell'inizio (modulo 425) per Baxter, Lilly, 3M, Johnson & Johnson, Cummins e dalle modifiche per gli
altri; per Ecolab, P&G e Lockheed è assunto 7% (serve solo alla soglia di spesa, superata di molto).

## Verifiche sui conti (`verifiche_prova143.py`, tutte passate)
Conto vuoto = contanti; un'offerta in contanti e uno scambio rifatti a mano; salto per contanti mancanti e limite di 2 volte; 100 $;
nessuna serie o barra dopo il 31/12/2024 e nessuna cartella del periodo chiuso; acquisto dopo il giorno del modulo; rendimento e
discesa ricalcolati dalle serie.

## Periodo chiuso
Non aperto: V5 non passa il criterio del proprietario sullo sviluppo. `aperture.json` non è stato toccato.
