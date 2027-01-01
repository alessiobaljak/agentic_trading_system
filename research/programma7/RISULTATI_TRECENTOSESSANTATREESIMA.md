# Prova 363: ordine d'acquisto sotto il numero tondo. Risultati sul 2021-2024

## Riepilogo
Nessuna delle tre versioni passa l'esame: il 2022 è in perdita e il t robusto resta sotto 3. Il controllo scritto prima non distingue il numero tondo dai livelli finti alla stessa distanza (A e C), con un vantaggio non netto in B.

| Versione | Sconto | Netto composto | Discesa | Sharpe 365 giorni | Sharpe 52 settimane | t robusto | Probabilità | Operazioni | Esito |
|---|---|---|---|---|---|---|---|---|---|
| A | 2,0% | +286,1% | -79,3% | 0,84 | 0,84 | 1,56 | 0,94 | 6858 | non passa |
| B | 1,0% | +181,6% | -78,0% | 0,73 | 0,72 | 1,32 | 0,90 | 8177 | non passa |
| C | 4,0% | +508,4% | -64,9% | 1,05 | 1,04 | 2,06 | 0,98 | 4671 | non passa |

## L'esame, condizione per condizione
| Condizione | A | B | C |
|---|---|---|---|
| netto positivo (somma annua delle settimane) | +58,1% sì | +53,5% sì | +64,6% sì |
| ogni anno positivo (2022, somma) | no, -103,2% | no, -86,2% | no, -65,6% |
| t robusto almeno 3 | no, 1,56 | no, 1,32 | no, 2,06 |
| probabilità almeno 0,80 | sì, 0,94 | sì, 0,90 | sì, 0,98 |

## La prova come è scritta
File `research/programma7/TRECENTOSESSANTATREESIMA.md`, con i dieci punti di «Chiuso prima del calcolo»; scelte fisse da `METODO_PROVE.md`.

## Implementazione
* Programma: `research/programma7/trecentosessantatreesima.py` (commit di partenza c43bfd7d; programma e risultati non ancora salvati in git). Seme 363.
* Uso: `python3 -m research.programma7.trecentosessantatreesima`.
* Dati: `lettori.giornaliere()`, `lettori.ore`, `lettori.funding`. Monete senza candele a 1 ora: 0; senza funding: 0. Nessun dato scaricato.
* File in `research/programma7/risultati_trecentosessantatreesima/`: `settimane_A/B/C.csv`, `giorni_*.csv`, `operazioni_*.csv`, `risultati.json`, `conteggi.json`, `finte.csv`, `controllo_numero_tondo.json`.

## Versioni provate
Tre (A principale x = 2%, B x = 1%, C x = 4%). Registro: `research/trials/trecentosessantatreesima.csv`.

## Conteggi rifatti (minimo del giorno, prima di posizioni e posti)
| Versione | Scritti nelle regole (2021, 2022, 2023, 2024) | Rifatti | Giorni con più di 10 riempimenti |
|---|---|---|---|
| A | 3523, 2658, 2078, 2847 | 3526, 2659, 2082, 2848 | 411 |
| B | 4193, 3407, 2765, 3581 | 4197, 3407, 2766, 3584 | 546 |
| C | 2485, 1674, 1124, 1718 | 2488, 1674, 1126, 1718 | 249 |

Differenze entro l'1% (punto 51). Ordini al giorno, mediana 27. Monete nell'universo il 1° gennaio 2021: 76.

## Risultati per versione e per anno
Lordo, spese, funding e «netto somma» sono somme dei contributi giornalieri sul conto del giorno prima. Funding positivo = pagato. Vincite e perdite sono in percentuale del valore dell'operazione.

### Versione A

| Anno | Netto composto | Netto somma | Lordo | Spese | Funding pagato | Op. | Ore medie | Vinte | Vincita media | Perdita media | Uscite tempo / stop / stop in entrata / fine | Tre perdite peggiori | Discesa | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +371,1% | +201,7% | +240,0% | +18,8% | +19,5% | 2091 | 20,6 | 51,0% | +8,1% | -6,4% | 1607 / 453 / 31 / 0 | -11,2%, -10,9%, -10,6% | -37,8% | 2,10 |
| 2022 | -70,5% | -100,3% | -90,8% | +14,2% | -4,7% | 1590 | 21,7 | 46,9% | +4,7% | -5,4% | 1314 / 270 / 6 / 0 | -10,1%, -10,1%, -10,1% | -72,5% | -1,56 |
| 2023 | +143,3% | +98,3% | +111,1% | +12,5% | +0,3% | 1382 | 22,7 | 56,4% | +4,4% | -4,1% | 1268 / 88 / 26 / 0 | -10,2%, -10,2%, -10,2% | -25,1% | 2,29 |
| 2024 | +14,1% | +32,7% | +56,0% | +16,2% | +7,1% | 1795 | 22,0 | 50,6% | +5,5% | -5,2% | 1509 / 264 / 16 / 6 | -10,4%, -10,4%, -10,3% | -53,1% | 0,53 |
| tutto | +286,1% | +232,4% | +316,3% | +61,7% | +22,3% | 6858 | 21,6 | 51,0% | +5,9% | -5,4% | 5698 / 1075 / 79 / 6 | -11,2%, -10,9%, -10,6% | -79,3% | 0,84 |

### Versione B

| Anno | Netto composto | Netto somma | Lordo | Spese | Funding pagato | Op. | Ore medie | Vinte | Vincita media | Perdita media | Uscite tempo / stop / stop in entrata / fine | Tre perdite peggiori | Discesa | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +360,5% | +201,0% | +245,7% | +21,3% | +23,3% | 2377 | 20,9 | 50,7% | +7,7% | -6,2% | 1874 / 471 / 32 / 0 | -11,2%, -10,7%, -10,7% | -41,9% | 2,06 |
| 2022 | -67,3% | -85,6% | -73,1% | +17,5% | -5,1% | 1955 | 22,0 | 48,4% | +4,6% | -5,2% | 1651 / 297 / 6 / 1 | -10,1%, -10,1%, -10,1% | -70,1% | -1,20 |
| 2023 | +109,1% | +85,5% | +101,7% | +15,5% | +0,7% | 1718 | 22,8 | 52,6% | +4,4% | -3,8% | 1581 / 113 / 24 / 0 | -10,2%, -10,2%, -10,2% | -33,0% | 1,78 |
| 2024 | -10,5% | +10,1% | +37,6% | +19,1% | +8,4% | 2127 | 22,4 | 48,9% | +5,2% | -4,9% | 1826 / 279 / 12 / 10 | -10,4%, -10,4%, -10,4% | -57,7% | 0,16 |
| tutto | +181,6% | +211,0% | +311,9% | +73,5% | +27,3% | 8177 | 22,0 | 50,1% | +5,6% | -5,1% | 6932 / 1160 / 74 / 11 | -11,2%, -10,7%, -10,7% | -78,0% | 0,73 |

### Versione C

| Anno | Netto composto | Netto somma | Lordo | Spese | Funding pagato | Op. | Ore medie | Vinte | Vincita media | Perdita media | Uscite tempo / stop / stop in entrata / fine | Tre perdite peggiori | Discesa | Sharpe |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +313,0% | +180,3% | +207,3% | +14,0% | +13,0% | 1558 | 20,1 | 50,1% | +8,9% | -6,5% | 1174 / 346 / 38 / 0 | -10,9%, -10,8%, -10,8% | -37,3% | 2,08 |
| 2022 | -53,0% | -59,8% | -53,9% | +9,8% | -3,8% | 1089 | 21,5 | 46,9% | +5,0% | -5,5% | 889 / 191 / 9 / 0 | -10,1%, -10,1%, -10,1% | -59,7% | -1,08 |
| 2023 | +91,6% | +70,9% | +77,5% | +7,4% | -0,8% | 821 | 22,1 | 57,7% | +4,9% | -4,6% | 724 / 70 / 27 / 0 | -10,3%, -10,2%, -10,2% | -16,0% | 2,09 |
| 2024 | +63,6% | +66,4% | +81,7% | +10,9% | +4,5% | 1203 | 21,2 | 53,4% | +6,4% | -6,0% | 966 / 196 / 39 / 2 | -10,4%, -10,4%, -10,4% | -41,7% | 1,15 |
| tutto | +508,4% | +257,7% | +312,7% | +42,1% | +12,8% | 4671 | 21,1 | 51,6% | +6,6% | -5,9% | 3753 / 803 / 113 / 2 | -10,9%, -10,8%, -10,8% | -64,9% | 1,05 |

## Controlli scritti prima (informano, non bloccano)
### Il numero tondo conta? (200 estrazioni, seme 363)
| Versione | Misura | Vero | Finti sotto il vero (su 200) | Mediana dei finti | Dal 5° al 95° centile dei finti |
|---|---|---|---|---|---|
| A | netto composto | +286,1% | 95 | +290,9% | +120,5% / +575,7% |
| A | Sharpe settimanale | 0,84 | 107 | 0,83 | 0,64 / 1,01 |
| A | netto medio per operazione | 0,342% | 97 | 0,345% | 0,267% / 0,429% |
| B | netto composto | +181,6% | 149 | +122,3% | +25,0% / +288,4% |
| B | Sharpe settimanale | 0,72 | 160 | 0,63 | 0,43 / 0,81 |
| B | netto medio per operazione | 0,262% | 148 | 0,234% | 0,160% / 0,305% |
| C | netto composto | +508,4% | 95 | +522,2% | +272,7% / +953,5% |
| C | Sharpe settimanale | 1,04 | 112 | 1,03 | 0,82 / 1,23 |
| C | netto medio per operazione | 0,559% | 97 | 0,562% | 0,452% / 0,676% |

### Conto severo
| Versione | Netto composto severo | Somma settimane | Sharpe settimane | Discesa | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| A | +47,8% | +133,7% | 0,49 | -84,0% | +208,8% | -76,2% | +117,1% | -7,3% |
| B | -14,7% | +93,5% | 0,32 | -85,3% | +202,5% | -74,8% | +67,1% | -33,0% |
| C | +185,7% | +181,0% | 0,74 | -72,0% | +193,1% | -58,4% | +72,6% | +35,8% |

### Altri
| Controllo | A | B | C |
|---|---|---|---|
| senza i cinque giorni migliori (composto) | +80,1% | +27,4% | +201,4% |
| senza la settimana migliore (composto) | +191,1% | +102,3% | +342,5% |
| conto ai prezzi peggiori, discesa massima | -80,0% | -79,5% | -65,9% |
| esposizione massima | 108,8% | 108,8% | 112,1% |
| spese per lato, media | 0,045% | 0,045% | 0,045% |
| netto medio per operazione | 0,342% | 0,262% | 0,559% |
| ordini persi al ritorno | 1779 | 2443 | 989 |
| ordini sotto il minimo | 0 | 0 | 0 |
| 1-3 gennaio 2021 (fuori esame) | -1,5% | +0,0% | +0,6% |
| 30-31 dicembre 2024 (fuori esame) | +3,4% | +5,0% | -1,0% |

I dieci giorni peggiori al minuto non sono stati riletti: nessuna versione passa l'esame. Gli anni 2018-2020 non si fanno (ordini limite).

## Sensibilità alle versioni vicine
Lo sconto più grande (C) ha meno operazioni, discesa più piccola e t più alto; quello più piccolo (B) il contrario. Il 2022 è in perdita in tutte e tre.

## Anomalie e possibili errori
* Nessun errore trovato nei motori o nei dati.
* Controllo a parte su 300 operazioni di A estratte a caso, rilette dalle candele (riempimento, uscita a tempo a 24 ore, stop): 0 errori. `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 superati.
* Durante l'esame compaiono avvisi di numpy (campioni vuoti); non vengono dal calcolo delle operazioni.
* La prova dello sguardo nel futuro col pannello tagliato non è stata eseguita: gli ordini usano per costruzione solo i giorni fino a d−1.
* La scelta di chi entra quando i posti non bastano usa la chiusura dell'ora (punto 3, a sfavore).
* L'esposizione supera il 100% quando il conto scende nella giornata (punto 8).

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte da me
* «Netto medio per operazione»: media del netto di ogni operazione diviso il suo valore d'entrata.
* Nelle estrazioni finte ogni estrazione ha il proprio generatore (seme 363 e numero dell'estrazione); la stessa serve alle tre versioni.
* Funding assegnato all'ora del regolamento; chi entra nella candela non paga il regolamento della sua apertura.
* «Conto ai prezzi peggiori»: ora per ora, posizioni al minimo della candela, rispetto al massimo precedente del conto a mezzanotte.
* Conto severo: il prezzo deve passare il limite di almeno 0,10% (uguale basta); scarto 0,10% sugli ordini a mercato.

## Fatti per la scheda
Nessuno.
