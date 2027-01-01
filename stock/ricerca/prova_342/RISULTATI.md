# Prova 342: il consigliere che se ne va all'improvviso a metà mandato. Risultati (1 gennaio 2027)

## Riepilogo
**Lettura scritta prima: no. Esame intero: no.** Solo dati 2016-2024 (2.264 sedute). Il 2025-2026 non è stato guardato.

Versione fissata (1):
* criterio del proprietario: **no**. Rende 0,05% l'anno contro 14,41% dello SPY, discesa 23,5% contro 33,7%;
* probabilità di battere lo SPY: **0,003** (Sharpe) e **0,007** (serie differenza), contro 0,80;
* segnale rimescolato: **0 giri su 100** passano il criterio (al massimo 5): condizione rispettata, ma non serve;
* anni in perdita oltre gli interessi: **2017, 2018, 2020, 2022, 2023**;
* t robusto **-0,52** (serve 3); probabilità con lo sconto per 3 versioni **0,06** (serve 0,80).

Nessuna lettura di sola informazione cambia l'esito della versione fissata. Una cambia il solo criterio nella versione 3: col debito compensato dal ricavato dei venduti rende 14,51% contro 14,41% con discesa 31,3% contro 33,7% (l'esame intero resta no).

## La prova come è scritta
`REGOLE.md`. Si vende allo scoperto il titolo di una società dopo il comunicato 8-K (voce 5.02) con l'uscita immediata di un consigliere, 4% del conto, al massimo 25 posti, 126 sedute, contro IWM per lo stesso valore. Versione 2: anche i direttori finanziari. Versione 3: SPY al 100% e la versione 1 a metà peso.

## Implementazione
`stock/ricerca/prova_342/`: `comune.py`, `scarica.py` (SEC), `filtro.py`, `prezzi.py` (Alpaca), `conto.py`. Dati in `stock/ricerca/dati/p342/` (circa 15 MB). Seme 342. Nessun salvataggio in git fatto da me: il codice non è ancora in un commit.

Passaggi: 5.260 depositi trovati; 2.924 con la voce 5.02 senza le voci escluse; 900 dopo la cernita larga sui prezzi (testo scaricato); 458 consiglieri e 49 direttori finanziari dopo le parole; 442 con prezzo almeno 5 dollari e 5 milioni al giorno (402 consiglieri, 40 soli finanziari). Titoli non facili oggi: 11 consiglieri e 1 finanziario. Casi dei consiglieri per anno: da 36 a 63.

Lettura a mano di 40 comunicati prima dei rendimenti: **36 su 40** sono uscite di consiglieri non dirigenti (soglia 27). Elenco in `letti_a_mano.csv`.

## Versioni provate
Tre, tutte in `varianti.csv` (con le letture di sola informazione e il rimescolato). Nessuna interrotta.

## Risultati per versione

| | 1 (fissata) | 2 | 3 | SPY |
|---|---|---|---|---|
| Operazioni | 339 | 358 | 340 | 1 |
| Rendimento l'anno | 0,05% | 3,07% | 12,04% | 14,41% |
| Discesa più grande | 23,5% | 17,5% | 31,6% | 33,7% |
| Sharpe (252 giorni) | 0,05 | 0,38 | 0,72 | 0,84 |
| Sharpe oltre i contanti | -0,17 | 0,16 | 0,61 | 0,73 |
| Spese totali, dollari | 1.924 | 2.350 | 5.148 | - |
| di cui prestito | 1.788 | 2.185 | 1.546 | - |
| di cui debito | 0 | 0 | 3.484 | - |
| t robusto | -0,52 | 0,50 | 2,17 | - |
| t coi giorni veri | -0,52 | 0,49 | 1,82 | - |
| Probabilità dell'esame (giorni veri) | 0,064 (0,064) | 0,304 (0,304) | 0,792 (0,792) | - |
| Sharpe sopra lo SPY (giorni veri) | 0,003 (0,003) | 0,041 (0,044) | 0,328 (0,354) | - |
| Serie differenza (giorni veri) | 0,007 (0,007) | 0,021 (0,021) | 0,043 (0,043) | - |
| Criterio del proprietario | no | no | no | - |

L'esame conta più giorni efficaci dei giorni veri (2.273, 2.325, 3.206 contro 2.264): coi giorni veri nessun esito cambia.

## Per anno (conto / oltre gli interessi composto / SPY)
| Anno | 1 | 2 | 3 | SPY |
|---|---|---|---|---|
| 2016 | 9,1 / 8,7 | 12,0 / 11,7 | 16,6 / 16,3 | 12,0 |
| 2017 | -6,3 / -7,2 | -1,7 / -2,6 | 15,7 / 14,7 | 21,7 |
| 2018 | -7,7 / -9,7 | -5,0 / -6,9 | -10,3 / -12,2 | -4,6 |
| 2019 | 8,1 / 6,0 | 7,9 / 5,8 | 32,6 / 30,6 | 31,2 |
| 2020 | -11,8 / -12,2 | -4,4 / -4,8 | 9,4 / 9,0 | 18,3 |
| 2021 | 13,8 / 13,7 | 12,5 / 12,5 | 34,6 / 34,5 | 28,7 |
| 2022 | -10,5 / -12,5 | -6,2 / -8,2 | -24,7 / -26,8 | -18,2 |
| 2023 | 1,8 / -3,4 | 1,6 / -3,5 | 24,4 / 19,2 | 26,2 |
| 2024 | 7,8 / 2,7 | 13,3 / 8,2 | 25,4 / 20,4 | 24,9 |

Gli anni in perdita sono gli stessi col guadagno composto e con la somma: versioni 1 e 2 cinque anni, versione 3 due (2018 e 2022).

## Da dove viene il risultato (versione 1)
Nelle 339 posizioni, senza spese, il titolo fa in media 3,37% dall'entrata all'uscita contro 3,84% di IWM: il vantaggio lordo è **0,47% per posizione** (mediana 0,26%; 52% dei titoli fa peggio di IWM). Il prestito al 3% costa circa 1,5% per posizione di sei mesi. Per anno di entrata il titolo meno IWM va da -9% (2019, a favore) a +14% (2020, contro).

## Il conto com'è andato davvero (versione 1)
* Non aperte: 20 società già in posizione, 21 posti pieni, 7 quota intera (più di una quota di 4%), 4 per la regola 201. Tetto 200%: una posizione ridotta.
* Gamba venduta media 67,5% del conto (massimo 103,7%), 18 posizioni in media. Esposizione massima all'apertura 199,8%; alla chiusura, per il movimento dei prezzi fra un mese e l'altro, fino a 207%.
* Nessuna chiusura per margine. 5 posizioni su titoli spariti. Prezzi d'asta usati 663 volte, barra 10 volte.
* Al primo del mese 25 aggiunte di venduto saltate per la regola 201.

## Sensibilità (sola informazione), rendimento l'anno / discesa
| | 1 | 2 | 3 |
|---|---|---|---|
| Deciso | 0,05 / 23,5 | 3,07 / 17,5 | 12,04 / 31,6 |
| Prestito zero | 2,14 / 22,0 | 5,37 / 16,1 | 13,14 / 31,6 |
| Prestito 15% | -7,51 / 55,7 | -5,07 / 47,6 | 7,85 / 33,2 |
| Debito compensato | 0,05 / 23,4 | 3,07 / 17,5 | 14,51 / 31,3 |
| Senza il filtro sui non facili | 0,60 / 22,8 | 4,43 / 16,1 | 12,25 / 31,8 |
| Spariti -30% | 0,78 / 23,7 | 3,67 / 17,8 | 12,31 / 31,3 |
| Spariti +30% | -0,33 / 23,9 | 2,51 / 17,1 | 11,63 / 31,6 |
| Senza aste (barre) | 0,05 / 23,4 | 3,07 / 17,4 | 12,03 / 31,6 |

Rimescolato (versione 1, 100 giri): 0 passano; rendimento mediano -2,4% l'anno (dal -5,0% al +1,1% fra il 5° e il 95° centesimo); la versione 1 fa meglio di 90 giri su 100.

## Anomalie e possibili errori
* I simboli di oggi a volte sono di un'altra società (P, B): 6 aste lontane oltre il 5% e 5 barre del giorno prima che non tornano; si usa la serie giornaliera.
* Un solo salto grande fra i titoli tenuti: ARDX -74% il 20 luglio 2021, uguale nei prezzi grezzi.
* L'esame conta più giorni efficaci dei giorni veri (noto): non cambia niente qui.
* Le parole escluse non tolgono tutte le uscite non a sorpresa: fra i 40 letti ci sono sostituzioni di consiglieri nominati da un socio, uscite legate all'assemblea e tre dirigenti-consiglieri. Il filtro non è stato toccato.
* La «frase con resign» con «President» toglie anche i casi con un «Vice President» nella stessa frase (lettura alla lettera).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Cosa non è verificato
* Il numero dello studio (38 punti base al mese): non riletto nella tabella.
* Quali titoli erano facili da prestare allora: si ha solo il segno di oggi.
* La regola 201 scattata prima dell'apertura; l'esecuzione vera in asta.
* Gli interessi sui contanti: presi dai buoni del Tesoro come nelle altre prove, non controllati sul listino di Alpaca.
* Nessuno ha ancora rifatto i conti in modo indipendente.

## Letture delle regole
Tutte in `AMBIGUITA.md` (punti 1-24). Una nota aggiunta dopo il calcolo (scelte già nel codice) non è entrata nel file: il controllo `prove_indipendenti` ha bloccato il comando e non l'ho rifatto in altro modo. Dice: dove il minimo scaricato manca o non torna, la regola 201 si guarda sulla chiusura (nei rimescolati quasi sempre); aste usabili 872 su 884, barre del giorno prima che tornano 437 su 442, IWM di Alpaca contro Yahoo al massimo 0,2 punti l'anno di differenza.

Quelle che pesano di più: «non facili» vale solo per i titoli ancora attivi (altrimenti uscirebbero tutte le società sparite); una frase con «resign» assente lascia passare il caso (13 casi); il tetto del 200% si controlla all'apertura.
