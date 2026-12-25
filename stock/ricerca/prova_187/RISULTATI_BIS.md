# Prova 187 bis: risultati (25/12/2026). Sviluppo fino al 31/12/2024; il 2025-2026 non è stato letto

**Esito secondo la lettura scritta prima: la V0 NON passa** (non valgono le condizioni 2, 3 e 4). Con le 4 colonne dei gemelli la notte rende
**meno** della 176 V2: 25,4% contro 30,4% l'anno. Nessuna mensile supera lo SPY.

## La prova come è scritta, e scala di tempo
`REGOLE_BIS.md` sopra `REGOLE.md`; letture in `AMBIGUITA.md` e `AMBIGUITA_BIS.md` (scritte prima dei calcoli). V0: notte (decisione 15:45, aste),
2018-2024. V1, V2, V3: mensili, 50% SPY + 50% in 100 titoli (V1 e V3 dall'aprile 2016, V2 dal febbraio 2017). La 187 di prima (`RISULTATI.md`)
si era fermata ai controlli senza calcolare rendimenti.

## Controlli: passano tutti e quattro
**1. Copertura** (% delle righe; soglie: voce 1 70, segnale 60). Passa in tutti gli anni delle due tavole.

| Anno | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| partenza: voce 1 | 83,5 | 77,3 | 77,8 | 77,4 | 77,5 | 75,0 | 77,7 | 79,5 | 79,7 |
| partenza: segnale | 77,2 | 77,3 | 77,8 | 77,4 | 77,5 | 75,0 | 77,7 | 79,5 | 79,7 |
| completo: voce 1 = segnale | - | - | 78,0 | 77,6 | 77,8 | 74,8 | 77,5 | 79,3 | 79,4 |
| universo mensile (si riporta, non ferma) | **67,8** | 75,4 | 76,1 | 75,7 | 75,4 | 71,9 | 75,6 | 78,0 | 77,8 |

**2. Estrazione** (seme 1872): 50 testi su 50 con le stesse parole salvate; letti a mano **50 giusti su 50** (48 se si contano come sbagliate le
due voci unite «1 e 2, attività e proprietà»). Voci 1 non trovate: 0,8-1,0% per anno. File `risultati_bis/campione_voce1.csv`, `voci_mancanti.csv`.

**3. Buon senso a fine 2019: 17 liste sensate su 20** (soglia 15), lettura mia. Non sensate: Intel (nessun testo: dal 10-K 2018 la voce 1 non si
trova), Netflix, Exxon. Due al limite contate sensate (Apple, Home Depot): senza di loro sono 15. File `controllo_liste_2019.csv`.

**4. Settore:** gemelli con lo stesso codice a due cifre 49,1% (partenza) e 50,5% (completo) contro 5,0% e 5,2% a caso: 9,9 e 9,7 volte.

**Primo passo della V0:** V2 rifatta, previsioni identiche a quelle salvate (differenza 0, 7 anni, due tavole); conto uguale a quello della 176.

## V0 (rendimento composto % l'anno / discesa %; elenco completo, prezzo peggiore, leva 1, interessi compresi)
| | 0% | **0,01%** | 0,02% |
|---|---|---|---|
| V2 (176, base) | 36,4 / -8,3 | **30,4 / -8,6** | 24,7 / -9,0 |
| **V0** | 31,1 / -5,9 | **25,4 / -7,3** | 20,0 / -8,8 |
| Misura accanto: 4 colonne sul settore | 32,8 / -5,8 | **27,1 / -6,1** | 21,6 / -6,4 |
| SPY | 13,6 / -33,8 | 13,6 / -33,8 | 13,6 / -33,8 |

Elenco di partenza (accanto, 0,01%): V2 34,4 / -8,7; V0 28,4 / -7,6; settore 32,7 / -6,2.

| 0,01%, completo | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| V0 | 5,7 | 14,4 | 99,4 | 42,9 | 5,6 | 16,6 | 14,5 |
| V2 | 0,7 | 10,3 | 98,5 | 56,4 | 19,8 | 22,4 | 26,5 |
| settore (accanto) | 3,4 | 11,0 | 87,9 | 42,5 | 20,4 | 20,7 | 19,5 |
| SPY | -5,6 | 32,3 | 15,7 | 31,2 | -19,0 | 26,0 | 25,6 |

### Condizioni (V0, 0,01%, elenco completo)
1. Più dello SPY con discesa non peggiore: **sì** (25,4 contro 13,6; -7,3 contro -33,8).
2. Almeno 2 punti sopra la V2, 5 anni su 7, anche senza il 2020: **no**: -5,0 composto, -4,0 media; 3 anni su 7; senza 2020 -5,5 e -4,7.
3. t robusto della differenza almeno 2: **no, -1,28**.
4. Probabilità di battere la V2, i due numeri: **no**: Sharpe sopra quello della V2 **0,26**; serie differenza con lo sconto **0,01**.
5. Discesa non oltre V2 più 1 punto: **sì** (-7,3 contro -8,6).

Esame contro lo SPY: passa (t robusto 4,53; probabilità di battere lo SPY 1,00; con lo sconto 1,00), come già fa la famiglia della V2.
Contro la V2: non passa. Partenza: stesse risposte (-6,0 punti, t -1,37, probabilità 0,28 e 0,01).

## Rimescolati (seme del modello 1)
* V0 vera contro V2: -2,93 punti composto, -2,37 media, t -0,70. 20 rimescolati: mediana -4,94 / -4,02 / -1,89; 95° percentile -3,22 / -2,64 / -1,31.
* **Passano le condizioni 2, 3 e 5: 0 su 20**; la vera supera il 95° percentile (19 su 20 sotto), ma la vera stessa non passa.
* Lettura dei numeri: quattro colonne a caso tolgono alla notte circa 5 punti; quelle vere ne tolgono circa 3. Aggiungere colonne a questo modello
  ha un costo proprio (ogni albero ne vede la metà).

## Mensili (spese delle regole)
| | annuo / discesa | SPY stessi giorni | base settore | punti su base, anni sopra | anni positivi | t robusto | t differenza | battere la base: Sharpe / differenza | battere lo SPY: Sharpe / differenza |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 13,2 / -33,1 | 14,6 / -33,8 | 12,4 / -39,9 | +0,75; 5 su 9 | 7 su 9 | 2,06 | 0,36 | 0,56 / 0,15 | 0,35 / 0,14 |
| V2 | 14,5 / -32,7 | 14,6 / -33,8 | 13,8 / -37,4 | +0,68; 4 su 8 | 6 su 8 | 1,95 | 0,34 | 0,52 / 0,16 | 0,42 / 0,30 |
| V3 | 13,2 / -38,7 | 14,6 / -33,8 | 11,8 / -38,9 | +1,45; 7 su 9 | 7 su 9 | 1,80 | 1,71 | 0,57 / 0,58 | 0,30 / 0,21 |

| Anni % | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 13,8 | 14,7 | -10,2 | 30,5 | 24,3 | 28,4 | -13,6 | 20,1 | 16,4 |
| base V1 | 16,1 | 17,0 | -10,8 | 27,5 | 11,6 | 25,1 | -16,8 | 29,5 | 19,7 |
| V2 | - | 14,2 | -5,9 | 31,7 | 41,1 | 18,6 | -5,2 | 15,3 | 12,8 |
| base V2 | - | 11,9 | -8,4 | 32,7 | 21,2 | 24,6 | -8,4 | 23,1 | 20,2 |
| V3 | 16,0 | 19,5 | -9,0 | 35,5 | 33,0 | 24,4 | -26,8 | 26,2 | 13,7 |
| base V3 | 17,5 | 19,9 | -9,2 | 35,0 | 28,5 | 24,1 | -31,0 | 23,8 | 12,6 |
| SPY | 10,5 | 21,8 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

(2016 da aprile; 2017 della V2 da febbraio, SPY stessi giorni 19,6.) Nessuna supera lo SPY, quindi non serve una prova nuova per le regole.
Finestra comune 2017-2024: V1 12,7 (base 11,6), V2 14,5 (13,8), V3 12,5 (10,7). Scambio medio al mese sul capitale: V1 e V3 circa 0,87, V2 0,35.

## Correlazione per rango del segnale
| | col titolo stesso | col suo settore |
|---|---|---|
| V0, movimento di oggi dei gemelli | 0,41 | 0,58 |
| V0 e V1, 21 sedute | 0,40 / 0,38 | 0,56 / 0,56 |
| V2 | 0,38 | 0,55 |
| V3 | -0,83 | 0,02 (col segnale della base di settore 0,86) |

Misura accanto: V0 meno «settore» = -1,7 punti composto, t -0,83 (non distinguibili). Non è una versione.

## Variante migliore e sensibilità
Fra le 4 nessuna passa. La più vicina alla base è la V3 (+1,45 sul momento di settore, sotto lo SPY). Della V0 non ci sono varianti vicine ammesse.

## Anomalie, difetti e limiti
* Il contenitore si è riavviato a metà dei rimescolati: la catena è ripresa dalle previsioni salvate; tutti i file riletti senza errori, stessi semi.
* Primo giro della lettura fermato da un mio errore (lo SPY della notte ha 1.760 giorni contro 1.761, come nella 184): corretto in `bis_prova.py`
  (una riga), nessun numero era stato scritto. La modifica a `bis_prova.py` è successiva all'ultimo salvataggio nel repository.
* Aste: nel controllo dati le mensili rifatte con le sole barre cambiano di meno di 0,01 punti l'anno (`controllo_barre.csv`).
* Mensili: un titolo uscito dalla borsa resta fermo all'ultimo prezzo fino al ribilancio (ottimistico). Dove manca il prezzo non aggiustato si usa la barra.
* La tavola di partenza nel 2016 ha solo i 500 grandi: lì i gemelli col dato sono in media 9 su 20.
* Legame simbolo - società della 184 (mancano rinominate e Alphabet A); codice di settore di oggi; Intel senza testo dal 2018.
* Controllo 3: giudizio a mano di chi ha eseguito la prova, con margine stretto nella lettura severa.

## Implementazione
`bis_gemelli.py`, `bis_controlli.py`, `bis_prova.py` (modello e conto della 184 importati senza modificarli), `bis_controllo_barre.py`,
`bis_registro.py`, `bis_test.py`. Test eseguiti: 7 passati (con quelli della 187). Intermedi in `dati/p187/` (1,3 GB). Commit: non letto, nessun
commit fatto. Registro: `risultati_bis/varianti.csv` (45 righe). Altri file: `lettura.csv`, `versioni.csv`, `rimescolati.csv`, `serie_notte.csv.gz`,
`serie_mensili.csv.gz`, `correlazioni_v0.csv`, `correlazioni_mensili.csv`, `copertura.csv`.

## Varianti non previste che proporrei
Nessuna: la notte peggiora con colonne in più e le mensili stanno sotto lo SPY. Il periodo chiuso non si apre.

## Domande aperte
* La 184 ha aggiunto colonne allo stesso modello guadagnando, qui 4 colonne a caso costano circa 5 punti: vale la pena un controllo, nella
  famiglia della notte, di quanto il risultato dipende dal solo numero di colonne (prova nuova, con regole prima)?
