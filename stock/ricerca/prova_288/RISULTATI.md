# Prova 288: chi spende di più per farsi ascoltare a Washington. Risultati

## Riepilogo
**Prova chiusa come non misurabile, prima di ogni rendimento.** Il controllo dei legami fra nomi dei clienti e società non passa, neanche dopo l'unica correzione ammessa. Non si sa se la strategia guadagna: nessun rendimento è stato calcolato.
Esame intero: non eseguito. Le quattro condizioni della lettura: non eseguite. Confronto con lo SPY e mesi in guadagno: non calcolati.

## La prova come è scritta
`REGOLE.md`, con le due note della sessione in fondo. Controllo richiesto: fra le 50 spese più grandi delle società quotate di ogni anno almeno 45 legate in automatico; 30 legami nuovi letti a mano, al massimo 2 sbagliati.

## I due conti (legami automatici sulle prime 50 quotate)
| Anno della spesa | Prima | Dopo le due regole | Conto alla lettera dopo (prime 50 clienti, tutti) |
|---|---|---|---|
| 2015 | 46 su 50 | 46 su 49 | 24 |
| 2016 | 43 su 50 | 45 su 50 | 25 |
| 2017 | 44 su 50 | **43 su 48** | 23 |
| 2018 | 43 su 50 | 45 su 50 | 23 |
| 2019 | 46 su 50 | 47 su 50 | 26 |
| 2020 | 43 su 50 | 45 su 50 | 27 |
| 2021 | 44 su 50 | **44 su 50** | 26 |
| 2022 | 46 su 50 | 46 su 50 | 28 |
| 2023 | 47 su 50 | 47 su 50 | 29 |

Soglia 45 ogni anno. Legami nuovi diversi: 48 (31 dal simbolo, 17 da una parola tolta).

## I 30 legami nuovi letti a mano (seme 288)
Almeno 9 sbagliati (soglia 2), tutti dalla regola «nome di una parola uguale al simbolo di borsa»:

| Nome del cliente | Legato a | Chi è in realtà (descrizione sul modulo) |
|---|---|---|
| INSP | Inspire Medical Systems | rete televisiva |
| WTW, Inc. | WW International | ruote per auto di lusso |
| CSL Group | Carlisle | armatore canadese |
| CMG | Chipotle | consorzio di ricerca per la difesa |
| PATH | UiPath | ente senza scopo di lucro per la salute |
| ESS Inc. | Essex Property Trust | accumulo di energia |
| Wing | Wingstop | società di ricerca di Alphabet |
| CHS, Inc | Chico's FAS | cooperativa agricola |
| FHN | First Horizon | sistema sanitario dell'Illinois |

Dubbio: ADM (descritto come ristorazione e ospitalità). Controllati e giusti ADP, FIS, PBF. Gli altri sono stati letti solo dal nome.

## Implementazione
Nessun salvataggio in git da parte del ricercatore. In `stock/ricerca/prova_288/`: `scarica.py` (moduli 2015-2023, completo), `universo.py`, `legami.py` (con le due regole nuove), `conta_auto.py` (conto e 30 legami), `controlli.py`,
`tabelle/quotate.csv`, `tabelle/legami_a_mano.csv` (cinque righe, non usate nel conto), `conto.py` e `prova_motore.py` (motore), `prova.py` (mai girato su dati veri). Dati in `stock/ricerca/dati/p288/` (circa 103 MB).

## Versioni provate
Zero eseguite. V1, V2 e V3 sono in `varianti.csv` come «non eseguita».

## Risultati per versione e per anno, sensibilità
Nessuno.

## Anomalie e possibili errori
* **Difetto del conto (del ricercatore, non corretto):** quando più nomi finiscono nella stessa società, un nome dell'elenco che non è il primo del gruppo esce dall'elenco anche se è legato (49 e 48 nomi invece di 50). Può cambiare il conto di 2017 e 2021. Non cambia l'esito: i legami sbagliati bastano da soli.
* La regola del simbolo lega per caso associazioni e società non quotate la cui sigla è il simbolo di un'altra.
* La vecchia Dow Chemical manca dal file comune dei prezzi (segnalato, non corretto).
* L'elenco delle quotate è fatto a mano dal ricercatore, nessuno lo ha ricontrollato.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
`AMBIGUITA.md`, punti 1-27.

## Fatti per la scheda
* Nei moduli di `lda.gov` il cliente è spesso scritto con una sigla, che può coincidere con il simbolo di borsa di una società diversa: la sigla da sola non identifica la società.
* Lo stesso modulo riporta la descrizione dell'attività del cliente (`client.general_description`), utile per controllare un legame.
