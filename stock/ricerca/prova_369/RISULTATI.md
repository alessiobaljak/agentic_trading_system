# Prova 369: tutti gli indicatori tecnici fra di loro sulle singole azioni. Risultati

Calcolata il 2 gennaio 2027. Solo dati fino al 31/12/2024. Conto di partenza 10.000 $. Il 2025-2026 non è stato aperto.

## Riepilogo
**Esame intero: no**, per tutte e tre le versioni. La A (quella fissata) rende 2,31% l'anno contro 14,41% dello SPY, con discesa -44,1% contro -33,7%, e perde nel 2018, 2022 e 2023. I titoli presi a caso fanno lo stesso o meglio: 57 giri su 100 rendono almeno quanto la A.

| Lettura scritta prima (versione A) | Numero | Soglia | Esito |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | finale 12.274 $ contro 33.525 $; discesa -44,1% contro -33,7% | tutti e due | no |
| 2a. Probabilità che lo Sharpe batta quello dello SPY | 0,024 | 0,80 | no |
| 2b. Probabilità della differenza con lo SPY, con lo sconto per 3 versioni | 0,026 | 0,80 | no |
| 3. Segnale rimescolato, 100 giri | il criterio 1 passa 0 volte (ma non passa neanche la A) | al massimo 5 | sì, di per sé senza valore |
| 4a. Nessun anno 2016-2024 in perdita oltre gli interessi | 2018, 2022, 2023 (uguali col guadagno composto) | nessuno | no |
| 4b. t robusto | 0,37 (0,35 con i giorni efficaci non sopra i veri) | 3 | no |
| 4c. Probabilità che non sia fortuna, con lo sconto | 0,22 | 0,80 | no |
| Minimo di operazioni | 5.615 | 2.000 | sì |

La probabilità 4c ricalcolata con i giorni efficaci non sopra i veri e **senza** sconto è 0,64: non passa comunque.

## La prova come è scritta
`REGOLE.md`: 40 condizioni classiche unite a una, due e tre (10.700), quattro uscite; ogni 1° gennaio le 20 regole migliori sul passato (30 fondi 1999-2015 e azioni dal 2016); 20 posti da 5%; tre versioni.

## Implementazione
Nessun salvataggio in git (lo fa la sessione). File in `stock/ricerca/prova_369/`: `mattoni.py` (dati e condizioni), `prepara.py` (blocchi in un processo a parte), `regole.py` e `scelta.py` (scelta), `conto.py` (conto), `lancia.py` (versioni, esame, rimescolato), `tabelle.py`, `controllo_avanti.py`, `controllo_avanti_diagnosi.py`, `controllo_maschere.py`, `controllo_conto.py`. Uscite: `regole.json`, `regole_per_anno.csv`, `risultati.json`, `serie_giornaliere.csv`, `tabelle.txt`, `varianti.csv`, `controllo_*.txt`. Per rifare: `regole.py`, poi `lancia.py` (seme 369). I file di passaggio grandi sono cancellati: `regole.py` li ricrea in circa un minuto.

## Controlli prima dei risultati
1. **Nessuno sguardo in avanti**: guastati titoli, fondi e SPY da ognuno dei 9 primi gennaio e dal 1/7/2022, prima del taglio ci sono zero righe dell'universo diverse, zero giorni di candidati diversi, zero anni con regole diverse, differenza zero nel conto A e B (`controllo_avanti.txt`). Al primo giro era fallito (punto 23 di `AMBIGUITA.md`).
2. **Conto al centesimo**: 15/2/2022 (SPY venduto) e 17/1/2023 (SPY comprato) rifatti a parte dai prezzi dei file, differenza 0,000000 $ (`controllo_conto.txt`).
3. **Maschere**: 10 casi di regole scelte rifatti con cicli semplici dai prezzi del file; tutte le condizioni coincidono (`controllo_maschere.txt`).
Universo: 2.013.000 righe titolo-giorno; fondi: 127.912 giorni-fondo, come nelle regole.

## Versioni provate
Tre (A, B, C), nessun'altra. `varianti.csv`: 7 righe. Le prime tre sono il primo calcolo; poi una riga di errore di programma (KeyError, mentre aggiungevo l'interesse sul debito); le ultime tre sono il calcolo finale, che vale (cambia di circa 1 $). Nelle prime righe la descrizione ha virgole senza virgolette: le colonne si leggono male, le righe non sono state toccate.

## Risultati per versione
Sharpe su 252 giorni: semplice / oltre gli interessi. Mesi: quanti su cento in guadagno (108 mesi).

| | Operazioni | L'anno | Discesa | Sharpe | Finale | Mesi | Scarto | Tasse | Prestito | Debito | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 5.615 | 2,31% | -44,1% | 0,21 / 0,12 | 12.274 $ | 62,0 | 4.535 $ | 163 $ | 463 $ | 1 $ | no |
| B | 5.615 | -8,74% | -60,2% | -0,50 / -0,63 | 4.396 $ | 49,1 | 2.568 $ | 91 $ | 1.251 $ | 1 $ | no |
| C | 9.201 | 2,77% | -46,7% | 0,23 / 0,15 | 12.778 $ | 55,6 | 8.627 $ | 305 $ | 474 $ | 0 $ | no |
| SPY | - | 14,41% | -33,7% | 0,84 | 33.525 $ | 71,3 | | | | | |

| | P batte SPY | P differenza | t robusto | P con sconto | Anni in perdita (somma) | Anni in perdita (composto) |
|---|---|---|---|---|---|---|
| A | 0,024 | 0,026 | 0,37 | 0,22 | 2018, 2022, 2023 | gli stessi |
| B | 0,000 | 0,000 | -2,25 | 0,002 | 2018, 2019, 2021, 2022, 2023, 2024 | gli stessi |
| C | 0,045 | 0,052 | 0,42 | 0,26 | 2018, 2022, 2024 | **2018, 2019, 2022, 2023, 2024** |

### Per anno (conto, composto)
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| A | 11,1 | 21,7 | -17,9 | 9,4 | 9,6 | 18,9 | -22,6 | -6,4 | 6,9 |
| B | 0,3 | 0,9 | -16,9 | -6,0 | 0,6 | -10,0 | -11,7 | -17,5 | -15,8 |
| C | 11,1 | 6,6 | -11,9 | 0,7 | 82,5 | 0,2 | -24,8 | 4,9 | -15,6 |
| SPY | 12,0 | 21,7 | -4,6 | 31,2 | 18,3 | 28,7 | -18,2 | 26,2 | 24,9 |
| Interessi | 0,3 | 0,9 | 1,9 | 2,1 | 0,4 | 0,0 | 2,0 | 5,2 | 5,1 |

La A non fa meglio dello SPY in nessun anno (2017 uguale: non compra azioni). La C ha tutto il guadagno dal 2020: senza quell'anno chiuderebbe in perdita.

### Le operazioni
A: 51,6 su 100 in guadagno; guadagno medio netto per operazione 0,17%, ma titolo meno SPY negli stessi istanti -0,08% in media prima delle spese (mediana -0,12%). Senza le 20 operazioni migliori la media netta diventa -0,035%. Quota media del conto in azioni 63%; copertura venduta in media 100% del valore delle azioni (dal 98% al 102% nel 90% dei giorni), quando c'è. C: titolo meno SPY +0,03% prima delle spese.

### Le regole scelte, nell'anno dopo
Eccesso netto medio (titolo meno SPY meno 0,10%): media delle regole / media dei casi, in percentuale. Elenco per regola in `regole_per_anno.csv`.

| Anno | A e B: regole positive | A e B: media | C: regole positive | C: media |
|---|---|---|---|---|
| 2017 | nessuna regola | - | 4 su 20 | -0,16 / -0,09 |
| 2018 | 9 su 20 | 0,13 / 0,15 | 8 su 20 | -0,01 / -0,01 |
| 2019 | 3 su 20 | -0,35 / -0,32 | 0 su 20 | -0,29 / -0,23 |
| 2020 | 13 su 20 | 0,13 / 0,13 | 11 su 20 | -0,11 / 0,14 |
| 2021 | 1 su 8 | -1,16 / -0,94 | 15 su 20 | 0,17 / 0,06 |
| 2022 | 11 su 20 | 0,12 / 0,27 | 17 su 20 | 0,37 / 0,45 |
| 2023 | 9 su 20 | -0,07 / -0,81 | 4 su 20 | -0,26 / -0,12 |
| 2024 | 3 su 6 | 0,16 / -0,27 | 5 su 20 | -0,15 / -0,22 |

"Su 8" e "su 6": le altre regole scelte non sono mai state vere in quell'anno. La condizione più usata è "il titolo ha fatto peggio dello SPY di oltre 5 punti in 5 sedute"; uscite scelte: 3ª, 5ª e 10ª seduta, mai la 1ª.

## Sensibilità
Le versioni vicine sono B e C: nessuna passa. Informazioni accanto (fuori dall'esame), rendimento l'anno / discesa / numero di anni in perdita:

| | Prestito 0 | Prestito 15% |
|---|---|---|
| A | 2,72% / -43,5% / 3 | 0,72% / -47,5% / 3 |
| B | -7,00% / -53,9% / 6 | -15,51% / -79,4% / 7 |
| C | 3,12% / -46,3% / 3 | 1,27% / -49,5% / 4 |

Nessuna cambia l'esito. "Senza i titoli non facili da prestare" non si applica: l'unico titolo venduto è lo SPY.

Rimescolato (A): rendimento l'anno mediano 2,88%, dal -1,30% al 6,51% in 90 giri su 100; discesa mediana -41,4%.

## Anomalie e possibili errori
**Bloccanti**: nessuno trovato.

**Alti**
1. **Nel 2016 e nel 2017 la A e la B non comprano azioni.** I dati delle azioni cominciano nel 2016 e le regole chiedono 252 sedute: nel 2016 non c'è universo, quindi nel 2017 il blocco delle azioni è vuoto e nessuna regola passa. Le operazioni sono in 7 anni, non in 9; il 2017 della A è lo SPY da solo.
2. **Strumento comune `rettifiche.correggi()`**: riscala i prezzi prima del giorno corretto, quindi i pareggi esatti di prima (chiusura a 0,2 della giornata, giornata più stretta delle ultime 7) dipendono dall'arrotondamento di un fattore noto solo dopo. Ha fatto fallire il controllo 1. Lo strumento non è stato toccato, ma in `mattoni.py` la sua correzione è applicata nell'altro verso (stessi rapporti fra prezzi). È una scelta di chi calcola: la sessione dica se va bene. Con lo strumento alla lettera le 20 regole di ogni anno sono le stesse, in ordine diverso nel 2019, 2020 e 2022.
3. **Memoria.** Alle 11:08 due miei programmi insieme hanno usato 7,6 GB (limite 3) e il sistema ha chiuso il calcolo lungo di un'altra prova. Poi un programma alla volta, limite di 3 GB scritto nel codice, massimo misurato 2,08 GB.

**Medi**
4. Comprato più venduto arriva al 209% del conto (A, B; 204% la C): quando le azioni salgono sopra il conto, la copertura segue il loro valore. Il limite di Alpaca all'apertura è 200%. Il comprato oltre il 100% (al massimo circa 5 punti) paga il 6,75%.
5. Le 31 serie aggiunte da `p272` non hanno massimo e minimo: per loro le condizioni che li usano sono sempre false.
6. I prezzi corretti di Alpaca sono arrotondati e riferiti a oggi (dividendi futuri compresi): i pareggi esatti possono dipenderne. Il controllo 1 non lo vede.
7. 6 uscite della A senza barra nel giorno previsto (MON, OAK, PLAN, NLSN, CLR, KRTX): chiuse all'ultimo prezzo noto.

Le tre operazioni migliori e le tre peggiori (FRCB 2023, PE e W 2020, PCG 2019, FLNA e GME 2021) sono mosse vere, non salti dei dati.

**Non verificato**: come è stato costruito `p176d_barre.parquet` (se mancano società sparite); i prezzi d'apertura contro le aste; l'elenco dei fondi tolti è fatto sui nomi (5 titoli: SPCK, BST, KYN, ADX, TYG); nessuna revisione indipendente.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
1. Va bene la correzione di `correggi()` applicata nell'altro verso (punto Alto 2), e lo strumento comune va cambiato?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-25, con l'ora, più il 26 qui sotto). Il 26: l'interesse del 6,75% sul comprato oltre il 100% (scheda del mercato) è stato aggiunto alle 11:39, dopo il primo calcolo, perché mancava: cambia circa 1 $ per versione.

## Fatti per la scheda
- Le barre di Alpaca dal 2016 non bastano a una regola con un anno di storia per operare nel 2016: il primo universo è nel 2017.
- `correggi()` riscala i prezzi prima del giorno corretto: i confronti esatti fra prezzi di prima possono cambiare per arrotondamento.
- Leggere intero `dati/p176d_barre.parquet` con le colonne di testo costa diversi GB: una colonna alla volta si resta sotto 2,1.
