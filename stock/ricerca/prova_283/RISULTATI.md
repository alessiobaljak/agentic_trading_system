# Prova 283: risultati (31 dicembre 2026, solo dati fino al 31/12/2024)

## Riepilogo
**La prova non passa. Esame intero: no** per tutte e tre le versioni. La versione A (fissata) rende 7,27% l'anno contro 14,62% dello SPY, con discesa più bassa (-27,8% contro -33,7%).
Il 2025-2026 non si apre. Anche contando i giorni efficaci mai sopra i veri non passa (t 1,31).

## La prova come è scritta, e scala di tempo
`REGOLE.md` di questa cartella (nota in fondo compresa). Dato FINRA due volte al mese, conto giornaliero, ordini nell'asta d'apertura di SPY.

## Implementazione
`scarica.py`, `ritardo.py`, `universo.py`, `ispeziona.py`, `segnale.py`, `calcolo.py`, `sonda.py`; dati in `stock/ricerca/dati/p283/` (106 MB). Nessun salvataggio in git.
Scelte di lettura: `AMBIGUITA.md`. Codice preso in prestito: `serie_complete.py`, `contanti.py`, `giudizio.py`, `prova_001/esame.py`, `prova_018/conto.py`; dati di aste e frazionamenti già in casa (`dati/p234/aste_SPY.parquet`, `dati/p253/frazionamenti.parquet`).

## Varianti provate
Tre (A, B, C), più due righe di sola informazione (B e C con prestito zero) e un avvio fermato da un controllo prima di ogni rendimento. Registro: `varianti.csv`.

## Dati usati
169 date FINRA dal 29/12/2017 al 31/12/2024; primo segnale alla 36ª (14/6/2019), primo scambio 2/7/2019; 134 date con segnale, 89 con z>0.
Società per data: fra 1.336 e 1.412 (mediana 1.378), nessuna sotto 800. Uscite in media per data: non in FINRA 50,4; senza numero di azioni 34,6; 1% più alto 14; 1% più basso 14;
meno di 1 milione di azioni 3,5; frazionamento dopo il numero 3,2; rapporto sopra 1 1,5; segno di frazionamento 0,9. Il conteggio per data è in `dati/p283/per_data.csv`.
Numero di azioni: frontespizio nel 91% delle righe buone, il resto da `conti/`.
Controllo dei rapporti (`dati/p283/ispezione_283.txt`): 20 a caso, 1 errore (CFLT, azioni di prima della quotazione); 20 più alti, 1 errore (AMC, solo la classe B). Nessuna correzione.
Ritardo FINRA: 35 date verificabili (dal 2023), da 7 a 12 sedute, mediana 10; per le 4 a 12 sedute si usano 12, per il resto 11.
Retta: controllo a mano (z = 0,948683) passato; la z di una data non cambia aggiungendo date dopo.

## Risultati 2016-2024 (2.264 sedute, conto da 10.000 $)
| | rendimento l'anno | discesa | Sharpe oltre i contanti | cambi di peso | prob. batte SPY (giorni veri) | prob. differenza scontata | t (giorni veri) | prob. che non sia fortuna | anni in perdita |
|---|---|---|---|---|---|---|---|---|---|
| SPY | 14,62% | -33,7% | 0,745 | | | | | | |
| A | 7,27% | -27,8% | 0,436 | 7 | 0,130 (0,181) | 0,022 | 1,62 (1,31) | 0,788 | 2018, 2020, 2022, 2024 |
| B | 0,94% | -43,0% | 0,051 | 7 | 0,003 (0,019) | 0,016 | 0,20 (0,15) | 0,367 | 2018, 2020, 2022, 2023, 2024 |
| C | 4,89% | -44,7% | 0,242 | 53 | 0,038 (0,068) | 0,018 | 0,86 (0,73) | 0,591 | 2018, 2022, 2023, 2024 (composto: anche 2020) |

Per A e B gli anni in perdita col guadagno composto sono gli stessi della somma; per C ce n'è uno in più (2020). B con prestito zero: 1,69% l'anno; C: 5,18%.

### Per anno (%)
| anno | SPY | contanti | A | B | C |
|---|---|---|---|---|---|
| 2016 | 13,9 | 0,3 | 13,7 | 13,7 | 13,7 |
| 2017 | 21,7 | 0,9 | 21,5 | 21,5 | 21,5 |
| 2018 | -4,6 | 1,9 | -4,5 | -4,5 | -4,5 |
| 2019 | 31,2 | 2,1 | 20,2 | 13,5 | 17,5 |
| 2020 | 18,3 | 0,4 | -4,7 | -24,6 | -2,4 |
| 2021 | 28,7 | 0,0 | 28,3 | 40,5 | 40,4 |
| 2022 | -18,2 | 2,0 | -12,2 | -19,3 | -25,7 |
| 2023 | 26,2 | 5,2 | 5,2 | -8,1 | -3,7 |
| 2024 | 24,9 | 5,1 | 5,1 | -7,5 | 1,1 |

## La lettura della versione A
1. Rende più dello SPY con discesa non peggiore: **no** (7,27% contro 14,62%; -27,8% contro -33,7%).
2. Le due probabilità di almeno 0,80: **no** (0,130 e 0,022).
3. Segnale rimescolato: **sì** (0 giri su 100 passano il criterio). Nota: 74 giri su 100 rendono almeno quanto A (mediana 9,57%): il momento scelto è stato peggiore del caso.
4. Esame intero: **no** (t 1,62 sotto 3; probabilità 0,79 sotto 0,80; 4 anni in perdita: 2018, 2020, 2022, 2024).

Solo informazione, dal primo scambio (1.385 sedute): SPY 15,03% e -33,7%; A 3,31% e -27,8% (t 0,40; anni in perdita 2019, 2020, 2022, 2024); B -6,47% e -43,0%; C -0,41% e -44,7%. Nessuna passa; rimescolato 0 su 100.

Cambi di A: 2/7/2019 fuori; 4/3/2020 dentro; 31/3/2020 fuori; 17/4/2020 dentro; 18/5/2020 fuori; 1/9/2020 dentro; 17/5/2022 fuori (fino a fine 2024).

## Variante migliore e sensibilità
A è la migliore, ma non passa. B e C (stesso segnale, pesi diversi) vanno peggio: il segnale non aiuta in nessuna forma scritta.

## Anomalie e possibili errori dei dati
Nessun problema Bloccante o Alto trovato. Medi:
* In media 50 società per data restano fuori perché la serie di prezzi porta il simbolo di oggi e la FINRA quello di allora (per esempio MRSH, SGI, GAP).
* Il ripiego su `conti/` a volte dà un numero vecchio o di una sola classe (948 righe buone, 0,4%, con numero più vecchio di 400 giorni).
* Il ritardo di pubblicazione prima del luglio 2023 non è verificato; prima di giugno 2021 lo scoperto dei titoli quotati lo pubblicavano le borse, e il numero FINRA è un archivio caricato dopo (6.499 righe hanno il segno di revisione).
* Il file delle aste di SPY ha una riga in più (sabato 20/7/2024); l'apertura di Yahoo del 7/11/2016 è sbagliata (si usa l'asta).

## Non verificato
Che `REGOLE.md` fosse salvato in git (lettura vietata); il calcolo non è stato rifatto da un revisore (ricontrollo mio solo approssimato: A 6,9% contro 7,27%, senza il giorno dello scambio all'apertura).

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.
