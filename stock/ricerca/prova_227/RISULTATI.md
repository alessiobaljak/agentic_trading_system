# Prova 227: risultati (solo 2016-2024)

## Riepilogo
La lettura scritta prima **non passa** e l'**esame intero: no**. La versione fissata rende il 2,08% l'anno contro il 14,41% dello SPY; il 2025-2026 non si apre. Nessun dato del 2025-2026 nei rendimenti.

## La prova come è scritta, e scala di tempo
Regole: `REGOLE.md` (non modificate). «Lunghe le 30 con la variazione più alta, vendute le 30 con la più bassa, pesi uguali. Entrata: asta di chiusura cinque sedute prima del terzo venerdì; uscita: asta di
chiusura del terzo venerdì.» «V2: V1 più il rovescio: nelle cinque sedute dopo, posizioni invertite.» Scala giornaliera, 36 ribilanci, conto da 10.000 $.

## Implementazione
Nella cartella della prova: `membri.py`, `comune.py`, `scarica_sec.py`, `scarica_prezzi.py`, `controlli.py`, `prova.py`, `verifiche.py`; dati in `stock/ricerca/dati/p227/` (37 MB). Niente salvato in git. Letture in `AMBIGUITA.md`.
Rifare: `python3 -m stock.ricerca.prova_227.prova` (seme 227 per il segnale rimescolato).

## Versioni provate
2 (V1 fissata, V2), registrate in `varianti.csv`. In più il controllo dei 100 giri rimescolati.

## Risultati
| | annuo composto | discesa più grande | Sharpe (252 giorni, non oltre interessi) | 10.000 $ diventano |
|---|---|---|---|---|
| V1 | 2,08% | -4,3% | 0,60 | 12.034 $ |
| V2 | 0,79% | -12,3% | 0,19 | 10.734 $ |
| SPY stessi giorni | 14,41% | -33,7% | 0,84 | |

Sharpe oltre gli interessi (quello dell'esame): V1 0,05, V2 -0,23, SPY 0,73.

| Lettura scritta prima (V1) | numero | esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 2,08% contro 14,41%; -4,3% contro -33,7% | **no** |
| 2a. Probabilità di battere lo SPY (Sharpe oltre interessi) | 0,011 | **no** |
| 2b. Serie differenza con lo sconto per 2 versioni | 0,011 | **no** |
| 3. Segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | 0 su 100 | sì (ma non discrimina: con un rendimento così basso nessun giro può battere lo SPY) |
| 4a. Al massimo un anno in perdita oltre gli interessi | 5 (2018, 2020, 2021, 2022, 2024) | **no** |
| 4b. t robusto da 3 | 0,15 | **no** |
| 4c. Probabilità da 0,80 con lo sconto | 0,43 | **no** |

V2: netto oltre gli interessi non positivo, t -0,77, probabilità 0,16, 5 anni in perdita (2018, 2019, 2020, 2022, 2024), batte lo SPY 0,001, differenza 0,006.
Anni in perdita col guadagno composto oltre gli interessi: gli stessi dell'esame, per tutte e due le versioni.

V1 oltre gli interessi, per anno (composto): 2016 +4,3%, 2017 +1,1%, 2018 -2,0%, 2019 +3,9%, 2020 -1,7%, 2021 -1,0%, 2022 -2,6%, 2023 +6,4%, 2024 -6,9%.

Costi e quote (V1, somma sui nove anni in quota del conto): prestito 1,74%, scambi 1,14%, debito 0,02%. Corti non aperti con 333 $ a titolo: 52 su 1.080 (V2: 179 su 2.159); lato corto investito in media all'83% (V2: 80%).
Nessuna chiusura forzata per il margine. Una uscita senza asta (ultima chiusura nota).
Per ribilancio (lordo, rifatto a parte): differenza lunghi meno corti +0,22% in media, in guadagno 20 volte su 36, deviazione 1,6%; il conto netto fa in media +0,09%.

Segnale: candidati per ribilancio fra 396 e 451 (mediana 424). Scarti medi su 504 membri: senza numero di azioni valido 38, fusioni o cessioni 24, più classi 9, oltre il 5% 6, senza prezzo 1,5.

## Variante migliore e sensibilità
V1. L'unica vicina ammessa (V2) è peggiore: il rovescio toglie rendimento e raddoppia i costi. Altre soglie o altri numeri di titoli non sono stati provati.
92 giri rimescolati su 100 rendono meno di V1 (mediana 1,18% l'anno, 95° percentile 2,28%, contro 2,08% di V1): il segnale non si distingue con sicurezza dal caso.

## Anomalie e possibili errori nei dati
* Asta di chiusura presente per il 99,2% dei membri-ribilancio; asta e barra differiscono oltre il 5% nello 0,006% dei giorni. Mosse oltre il 15% in un giorno fra i tenuti: 32, le più grandi il 12/3/2020.
* Wikipedia ha risposto 429 una volta (ripetuta dopo 75 secondi); la metodologia di S&P 403 (non ritentata): soglie annotate a memoria.
* Il controllo delle aree ha bloccato due comandi che creavano script con percorso relativo (nella cartella temporanea e nella cartella della prova), giudicandoli «area crypto». Il secondo è stato poi scritto con percorso
  assoluto, dentro `stock/ricerca/prova_227/`; nella cartella temporanea non è stato scritto nulla.
* SEC: una richiesta ogni 2,2 secondi, nessun errore.

## Non verificato
Prestabilità storica dei titoli venduti; frazioni con gli ordini «cls» (probabilmente non ammesse: anche i lunghi andrebbero a quote intere); soglie della metodologia; che nessuna società a più classi dichiari una sola classe
senza etichetta; simboli di chi è uscito dall'indice (letti con «asof», non controllati uno a uno); numeri SEC scritti a mano (controllati solo dal nome). La copia dei numeri di azioni in `dati/p22_sec` è riusata per 533 società.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture scelte
Elenco intero in `AMBIGUITA.md` (punti 1-15 e tabella dei costi).
