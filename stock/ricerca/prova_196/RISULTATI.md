# Prova 196: risultati (calcolo del 26/12/2026, solo fino al 31/12/2024)

## Riepilogo
La V0 non passa: nessuna delle 5 condizioni è soddisfatta. Rende 10,6% l'anno contro 14,5% dello SPY e 11,9% della base, con discesa peggiore (-35,4% contro -33,8%). Nessuna delle 4 versioni batte lo SPY o la base. Il periodo chiuso non è stato toccato.

## La prova come è scritta
`REGOLE.md` (con le «Precisazioni», che prevalgono): «un modello ad alberi che ordina i 1.500 titoli per il mese dopo», 4 versioni (V0: 50% SPY + 50% in 100 titoli, entrata dai primi, uscita oltre il 200°; V1: 50 titoli; V2: senza SPY; V3: soli prezzi), decisione a fine mese, «Giudizio 2020-2024 (60 mesi)». Scala di tempo: un mese (rendimenti giornalieri). Letture scelte: `AMBIGUITA.md`.

## Implementazione
`scarica.py` (amministratori), `dati.py`, `modello.py`, `prova.py`, `controlli.py`, `controllo_valore.py`, `test_prova196.py` (3 test, passati). Dati intermedi, modelli e punteggi in `stock/ricerca/dati/p196/` (452 MB). Nessun salvataggio in git: i file sono ancora fuori dal deposito.

## Controlli prima dei rendimenti (tutti passati)
1. 50 righe a caso (37 con società), 27 dati per riga, ricalcolati riga per riga da un secondo codice sulle fonti tagliate a g−1: 0 differenze; tutte le date precedono la decisione (`controllo_50_righe.csv`). Limiti: il ricalcolo usa lo stesso lettore delle barre e le stesse correzioni dei prezzi, e prende dalla tavola il codice SEC, il fattore di frazionamento e il segno di «valore assurdo».
2. Valore di borsa a fine 2019 contro le azioni in copertina (companyconcept) per la chiusura grezza: 30 su 30 entro il 10% (scarto più grande 7,6%, DIS). Le società sono le prime per scambi; per averne 30 con un valore se ne sono guardate 34: BA, XOM, BMY e MRK sono vuote per mancanza delle azioni nel bilancio (`controllo_valore.csv`).
3. Copertura dei conti (utili, patrimonio e attività insieme): 2017 75,7%, 2018 77,5%, 2019 78,2%, 2020 78,8%, 2021 76,8%, 2022 79,9%, 2023 81,8%, 2024 82,8%. Sopra il 70% in ogni anno. Nessuna riga dal 2025. utili/valore di borsa è pieno solo per il 60-67% (mancano le azioni o il valore è assurdo); amministratori 81-85%; scoperto da agosto 2018 (`copertura.csv`).

Controllo di identità (`AMBIGUITA.md` punto 17): 2.636 coppie simbolo-società, 92 sbagliate, 109 non verificabili, 32.270 righe senza conti e amministratori. Valore di borsa assurdo: 15.717 righe, 160 titoli (spesso azioni scritte in migliaia o milioni, per esempio KO, MCD, COP): svuotati, non corretti.

## Varianti provate: 4
Registro `varianti.csv` (V0-V3 e la riga dei 200 rimescolati; i 200 giri in `rimescolati.csv`).

## Risultati 2020-2024
| | V0 | V1 | V2 | V3 | SPY | base |
|---|---|---|---|---|---|---|
| rendimento annuo | 10,6% | 10,9% | 6,5% | 8,8% | 14,5% | 11,9% |
| discesa peggiore | -35,4% | -35,6% | -47,4% | -36,0% | -33,8% | |
| con 0,15% per lato | 10,2% | 10,4% | 5,8% | 8,2% | | |
| Sharpe oltre i contanti | 0,44 | 0,44 | 0,28 | 0,37 | 0,64 | 0,50 |
| beta | 1,12 | 1,13 | 1,23 | 1,11 | 1 | |
| batte lo SPY con lo sconto (Sharpe) | 0,25 | 0,25 | 0,14 | 0,20 | | |
| batte lo SPY con lo sconto (differenza) | 0,11 | 0,15 | 0,12 | 0,03 | | |
| batte la base (Sharpe, senza sconto) | 0,44 | 0,44 | 0,29 | 0,38 | | |
| differenza con la base, con lo sconto | 0,26 | 0,30 | 0,16 | 0,06 | | |
| nomi nuovi al mese | 27,5 | 16,5 | 27,5 | 39,3 | | |
| 10.000 $ diventano | 16.567 | 16.732 | 13.701 | 15.228 | | |

L'esame intero (contro lo SPY e contro la base) non passa per nessuna versione: 2022 negativo, t robusto fra 0,67 e 1,09, probabilità con lo sconto per 4 versioni 0,67-0,79 (questa riguarda il guadagno sopra i contanti, non il confronto con lo SPY).
La base con le stesse spese rende 11,8% (quella usata è senza spese).

| anno | V0 | V1 | V2 | V3 | SPY | base |
|---|---|---|---|---|---|---|
| 2020 | 27,5% | 24,3% | 36,8% | 21,8% | 18,5% | 21,6% |
| 2021 | 17,4% | 19,1% | 6,1% | 11,5% | 28,6% | 22,2% |
| 2022 | -24,7% | -24,7% | -31,1% | -25,3% | -18,2% | -19,2% |
| 2023 | 24,0% | 25,4% | 21,8% | 22,1% | 26,2% | 23,2% |
| 2024 | 18,5% | 19,6% | 12,4% | 22,9% | 24,9% | 18,2% |

### Le condizioni della V0
1. Più dello SPY con discesa non peggiore: **no** (10,6% contro 14,5%; -35,4% contro -33,8%).
2. Sopra lo SPY in almeno 4 anni su 5 e in più anche senza il 2020: **no** (1 anno su 5, il 2020; senza 2020 -6,7 punti l'anno).
3. Probabilità con lo sconto almeno 0,80, due numeri: **no** (0,25 e 0,11).
4. Almeno 2 punti l'anno sopra la base: **no** (-1,2 punti composti, -0,7 sulla media).
5. Con 0,15% batte ancora lo SPY: **no** (10,2%).

### Segnale rimescolato (200 giri, seme 196)
La lettura 1-5 passa 0 volte su 200. La V0 **non** supera il 95° centile: rendimento 10,6% contro 12,8% (media dei giri 11,2%), Sharpe 0,44 contro 0,54 (media 0,47). 135 giri su 200 rendono più della V0.

### Si riportano
Correlazione per rango fra punteggio e rendimento del mese dopo (media dei 12 mesi):

| | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|
| tutti i dati | 0,022 | -0,031 | -0,014 | 0,004 | 0,047 |
| soli prezzi | -0,007 | 0,011 | -0,029 | -0,002 | 0,056 |

Peso dei dati (quota del guadagno delle divisioni negli alberi, media dei 5 anni, `pesi_dei_dati.csv`): persone che hanno comprato 20%, beta 8%, oscillazione a un anno 7%, patrimonio/valore 6%, distanza dal massimo 5%, persone che hanno venduto 5%, scoperto a 21 sedute 4%; tutti gli altri sotto il 4%.
Parte del guadagno dei titoli dai 500 grandi: V0 59%, V1 40%, V2 59%, V3 96%.
Cambi di titoli al mese: V0 27,5. Usciti dalla borsa mentre erano in mano (V0): 5.

## Variante migliore e sensibilità
V1 (10,9%), vicina alla V0 (10,6%) e sotto SPY e base. Senza SPY (V2) va peggio; con i soli prezzi (V3) 1,8 punti l'anno meno della V0.

## Anomalie e possibili errori nei dati
Nessun problema bloccante trovato.
* **Alto**: Alpaca mette la storia sotto il simbolo di oggi, i moduli degli amministratori sotto il simbolo di allora. Chi ha poi cambiato nome resta senza società negli anni prima (META prima del 2022, GOOGL sempre): il vuoto dipende da un fatto futuro. Il caso opposto (società sbagliata, COR = Cencora legata a CoreSite) è tolto dal controllo di identità, che usa tutto il periodo e non vede le 109 coppie non verificabili. Il «comprato» degli amministratori, il dato che pesa di più, è fra quelli toccati. Effetto sul risultato non misurato.
* **Medio**: nelle barre ci sono 363 rendimenti di un giorno oltre il 100% dal 2020, fino a 52.000% (GPOR, LINE, CBL); i più grandi sembrano falsi, da ristrutturazioni o simboli riusati, ma non sono stati verificati uno per uno. Fra i titoli in mano nelle 4 versioni nessuno: gli unici salti oltre il 60% in mano sono mosse vere (MNTA, BHVN, KOD, PTGX). Possono però sporcare i dati d'ingresso di chi li ha nella storia.
* **Medio**: bilanci con le azioni in unità sbagliate (svuotati).
* **Medio**: le righe delle tavole della 176 chiedono che il titolo abbia scambiato il giorno g fino alle 15:45.
* Il 2020 è giudicato con un modello allenato su 226.349 esempi (2016-2019, il 2016 con i soli 500 grandi).

## Varianti non previste che proporrei (non eseguite)
Legare il simbolo alla società seguendo i cambi di nome (FB, GOOGL) e rifare la stessa V0, solo per sapere quanto pesa il punto «Alto». È una correzione dei dati, non un nuovo parametro.

## Domande aperte
* «Il legame simbolo-società della 184 lascia senza società chi ha poi cambiato simbolo: si accetta il limite o si fa un legame che segue i cambi di nome prima di usarlo in altre prove?»

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (27 punti e i conteggi), scritte prima dei rendimenti.
