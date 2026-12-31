# Prova 298: la rottura dopo la pausa. Risultati (31/12/2026, solo dati fino al 31/12/2024)

## Riepilogo
**Esame intero: no** (anni in perdita 2021, 2022, 2024; col guadagno composto anche 2023). Versione 1 (fissata): 10.000 $ diventano 18.771 $, lo SPY negli stessi giorni circa 33.010 $. Discesa peggiore -55,7% contro -33,7%. Il secondo periodo non si apre.

| Condizione (versione 1) | Serve | Trovato | Esito |
|---|---|---|---|
| 1. Guadagno totale sopra lo SPY | > 230,1% | 87,7% | no |
| 1. Discesa non peggiore | non oltre -33,7% | -55,7% | no |
| 2a. Probabilità di battere lo SPY (Sharpe) | 0,80 | 0,128 | no |
| 2b. Probabilità sulla differenza, con sconto per 3 versioni | 0,80 | 0,153 | no |
| 3. Probabilità dell'esame con sconto | 0,80 | 0,718 (senza sconto 0,854) | no |
| 3. t robusto | 3 | 1,06 (con 65 ritardi 0,95) | no |
| 4. Nessun anno in perdita oltre gli interessi | 0 anni | 3 (somma), 4 (composto) | no |
| 5. Segnale rimescolato: criterio 1 passa al massimo 5 volte su 100 | 5 | 0 | passa (ma vedi anomalie) |

Con i giorni efficaci mai sopra i giorni veri (2.204) l'esito non cambia: nella versione 1 sono 2.199.

## La prova come è scritta
`REGOLE.md`, con la nota della sessione. Letture in `AMBIGUITA.md`.

## Implementazione
`prova.py` in questa cartella (non ancora salvata in git; conto fatto sopra il commit d9945266). Seme 298. Prezzi `dati/barre_complete.parquet` con `correggi()` (60 giorni resi neutri), società da `attacca_serie()`, QQQ e SPY da Yahoo già in casa, contanti da `contanti.py`. Nessun dato nuovo scaricato, nessuna richiesta a SEC o Alpaca.
Universo medio 1.870 titoli al giorno; 23.396 segnali dal 31/3/2016. Comandi: `python3 -m stock.ricerca.prova_298.prova versioni`, poi `... caso`.

## Versioni provate
Tre, quelle dichiarate. Registro `varianti.csv`: 6 righe, perché il primo calcolo aveva un mio errore (nello spazio occupato mancavano le posizioni la cui serie finiva il giorno dopo, cosa non ancora nota all'ora dell'ordine). Valgono le ultime tre righe; l'esito di nessuna versione cambia.

## Risultati per versione (31/3/2016 - 31/12/2024)
| | Versione 1 (fissata) | Versione 2 (media 20, senza metà) | Versione 3 (fino al 200%) | SPY |
|---|---|---|---|---|
| Operazioni (entrate) | 2.423 | 1.460 | 4.097 | |
| Guadagno totale | 87,7% | 25,0% | -31,5% | 230,1% |
| Rendimento l'anno | 7,5% | 2,6% | -4,2% | 14,6% |
| Discesa più grande | -55,7% | -63,4% | -82,1% | -33,7% |
| Sharpe su 252 giorni | 0,46 | 0,23 | 0,04 | 0,86 |
| Sharpe oltre gli interessi | 0,36 | 0,13 | -0,02 | 0,74 |
| Spese | 4.893 $ | 2.083 $ | 6.950 $ (più 3.715 $ di interessi sul debito) | 0 |
| Probabilità 2a / 2b / esame | 0,13 / 0,15 / 0,72 | 0,03 / 0,06 / 0,47 | 0,01 / 0,06 / 0,30 | |
| t robusto | 1,06 | 0,42 | -0,06 | |
| Anni in perdita (somma) | 2021, 2022, 2024 | 2016, 2018, 2021, 2022, 2023 | 2017, 2018, 2021, 2022, 2023, 2024 | |
| Operazioni in guadagno | 44% | 32% | 43% | |
| Quota media investita | 60% | 68% | 117% | 100% |

## Per anno, versione 1 (in percento)
| Anno | Conto | SPY | Interessi | Oltre gli interessi (somma) | (composto) |
|---|---|---|---|---|---|
| 2016 (da aprile) | 4,0 | 10,3 | 0,2 | 5,8 | 3,7 |
| 2017 | 10,2 | 21,7 | 0,9 | 10,4 | 9,3 |
| 2018 | 5,6 | -4,6 | 1,9 | 5,3 | 3,7 |
| 2019 | 9,0 | 31,2 | 2,1 | 7,8 | 6,9 |
| 2020 | 116,8 | 18,3 | 0,4 | 80,6 | 116,4 |
| 2021 | -13,2 | 28,7 | 0,0 | -11,0 | -13,2 |
| 2022 | -25,9 | -18,2 | 2,0 | -30,4 | -27,9 |
| 2023 | 4,4 | 26,2 | 5,2 | 0,6 | -0,7 |
| 2024 | -2,3 | 24,9 | 5,1 | -4,6 | -7,4 |

## Sensibilità alle versioni vicine
Le due vicine dichiarate vanno peggio: tenere più a lungo e non vendere metà peggiora, raddoppiare la somma dei pesi porta il conto in perdita. Nessun'altra variante provata.

## Segnale rimescolato
100 giri: il criterio 1 passa 0 volte. Guadagno totale mediano -2,5% (massimo 79,9%), Sharpe mediano 0,03, novantacinquesimo su cento 0,37 (strategia vera 0,46). Entrate medie 2.382, quota investita 37,5% contro 60%.

## Anomalie e limiti
* **Il confronto rimescolato è debole**: un titolo a caso ha la chiusura spesso vicina o sotto lo stop C(t-1), esce subito e resta investito meno (37,5% contro 60%). Passare questa condizione dice poco; inoltre lo SPY è così avanti che la passerebbe quasi chiunque.
* **La regola «non sotto C(t-1)» all'apertura** non si scrive in un ordine d'asta limite: con soldi veri andrebbe approssimata.
* **Molti segnali restano fuori**: 19.646 senza spazio. Il risultato dipende anche dall'ordine per salita a 60 sedute.
* Con 10.000 $: 68 entrate su 2.423 sotto 1 azione intera.
* Guadagno concentrato: 2020 da solo; le 10 operazioni migliori fanno il 55% della somma dei guadagni netti sul conto.
* 28 uscite perché la serie di prezzi finisce, all'ultimo prezzo: per le società fallite può essere ottimista, per cambi di simbolo è neutro.
* Il filtro dei fondi per nome, scritto nelle regole, toglie anche società vere con «Trust» nel nome.
* Margine: nessuna chiusura forzata, il conto non va mai sotto zero.

## Cosa non è verificato
* Controllo a parte su 300 operazioni prese a caso della versione 1: 297 rispettano segnale, apertura e uscita, 3 non controllate (simboli con rettifiche). Non ricontrolla pesi, spese né filtro del mercato, ed è scritto da me.
* Nessuna revisione indipendente. Prezzi delle aste presi dalle barre giornaliere, non dalle aste. Dati 2025 in poi mai aperti.

## Versioni non previste che proporrei (non eseguite)
* L'entrata dentro la giornata alla rottura, come nel metodo originale (servono barre al minuto): sarebbe una prova nuova, con regole scritte prima.
* Un confronto rimescolato con titoli a caso presi fra quelli che quel giorno sono saliti, per renderlo paragonabile.

## Domande aperte
Nessuna.

## Letture scelte
Tutte in `AMBIGUITA.md` (17 punti). Le più pesanti: posti liberi (l'ultimo segnale si riduce allo spazio rimasto); apertura fuori limiti (il posto resta vuoto); rimescolato con gli stessi pesi delle entrate vere.
