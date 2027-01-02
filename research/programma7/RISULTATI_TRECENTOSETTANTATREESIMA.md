# Prova 373: le rimaste indietro dopo una giornata di salita larga, contro il Bitcoin (2021-2024)

## Riepilogo
**Nessuna delle tre versioni passa l'esame.** Perdono tutte, al lordo e al netto. Il periodo chiuso (2025-2026) non è stato visto.

| Versione | Conto composto | Somma settimane | Discesa | Sharpe (52 sett.) | t robusto | Probabilità | Esito |
|---|---|---|---|---|---|---|---|
| A (100 monete, 1 giorno, principale) | -57,3% | -80,8% | -61,1% | -1,44 | -2,64 | 0,001 | non promettente |
| B (50 meno scambiate, 1 giorno) | -40,9% | -48,7% | -49,2% | -0,89 | -1,67 | 0,036 | non promettente |
| C (100 monete, 3 giorni) | -21,5% | -23,0% | -31,1% | -0,74 | -1,44 | 0,066 | non promettente |

Condizioni dell'esame, mancate da tutte le versioni: netto positivo (no), ogni anno positivo (no), t robusto da 3 (no), probabilità da 0,80 (no).

## La prova come è scritta
Regole in `research/programma7/TRECENTOSETTANTATREESIMA.md`, con le undici chiusure in fondo (salvataggio `6a5d2fa7`, prima di ogni rendimento).
Giornata larga: almeno l'85% dell'universo in salita e mediana da +3%. Si comprano all'apertura dopo le 10 monete rimaste più indietro e si vende Bitcoin per lo stesso valore.

Giornate con segnale: 73 / 58 / 38 / 61 (2021-2024), uguali a quelle scritte nelle regole.

## Implementazione
`research/programma7/trecentosettantatreesima.py`, dati con `research/src/lettori.py`, non salvato in git (lo fa la sessione principale).
Rifacimento: `python3 -m research.programma7.trecentosettantatreesima` (circa 2 minuti, seme 373).
Controlli sul programma:
* somma delle operazioni uguale al guadagno del conto (scarto sotto 0,000001 USDT, controllato dal programma);
* con i dati tagliati al 30 giugno 2022 i giorni e le aperture prima del taglio sono identici (nessuno sguardo nel futuro);
* `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 95 superati.

## Versioni provate
Tre (A, B, C), tutte dichiarate. Registro `research/trials/373.csv`: **sei righe**. Le prime tre sono del primo calcolo, con un difetto del programma (vedi Anomalie); valgono le ultime tre.

## Risultati per versione e per anno
Lordo, spese e funding: somma dei contributi di ogni giorno sul conto di quel giorno (non composti). Funding positivo = pagato.
Vinte, vincita, perdita e costo: in percentuale del valore comprato dell'operazione.

| | Anno | Netto composto | Lordo | Spese | Funding | Operazioni | Durata (giorni) | Vinte | Vincita media | Perdita media |
|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | -4,3% | +7,0% | 8,0% | 1,8% | 685 | 1,0 | 40% | +6,3% | -4,3% |
| A | 2022 | -31,0% | -30,7% | 6,5% | -1,5% | 545 | 1,0 | 33% | +3,9% | -3,9% |
| A | 2023 | -18,1% | -15,6% | 4,3% | -0,2% | 366 | 1,0 | 31% | +3,5% | -3,2% |
| A | 2024 | -20,9% | -15,8% | 6,8% | 0,3% | 589 | 1,0 | 37% | +3,8% | -3,5% |
| B | 2021 | +4,7% | +16,4% | 8,3% | 1,8% | 699 | 1,0 | 45% | +5,7% | -4,3% |
| B | 2022 | -26,4% | -24,0% | 6,7% | -0,9% | 556 | 1,0 | 34% | +3,3% | -3,3% |
| B | 2023 | -11,0% | -7,0% | 4,4% | 0,0% | 368 | 1,0 | 39% | +2,9% | -2,9% |
| B | 2024 | -13,8% | -7,0% | 7,2% | 0,1% | 602 | 1,0 | 38% | +4,2% | -3,3% |
| C | 2021 | +8,1% | +12,5% | 2,4% | 1,8% | 605 | 3,2 | 45% | +10,6% | -7,1% |
| C | 2022 | -7,9% | -7,3% | 1,9% | -1,2% | 481 | 3,2 | 37% | +7,2% | -5,9% |
| C | 2023 | -9,6% | -9,1% | 1,3% | -0,4% | 330 | 3,2 | 39% | +5,3% | -5,5% |
| C | 2024 | -12,7% | -11,1% | 2,0% | 0,3% | 522 | 3,2 | 37% | +7,5% | -6,7% |

Costo medio per operazione, copertura compresa: circa 0,2% del valore. I giorni 1-3 gennaio 2021 e 30-31 dicembre 2024 non muovono il conto.

**Lati separati, 2021-2024** (controllo scritto prima):

| | Lordo comprate | Lordo Bitcoin venduto | Spese (comprate / Bitcoin) | Funding (comprate / Bitcoin) |
|---|---|---|---|---|
| A | -82,9% | +27,8% | 14,8% / 10,7% | 5,3% / -4,7% |
| B | -50,0% | +28,4% | 15,3% / 11,2% | 5,9% / -4,9% |
| C | -14,9% | -0,1% | 4,6% / 3,1% | 4,5% / -4,0% |

**Uscite**: A 2.185 a tempo; B 2.225 a tempo; C 1.935 a tempo e 3 per moneta sparita.
**Perdite peggiori**: A: LUNA 12 maggio 2022 -93%, FTM stesso giorno -37%, TRB 31 agosto 2022 -35%. B: C98 12 maggio 2022 -32%, BEL 20 maggio 2021 -30%, LIT stesso giorno -30%. C: LUNA 13 maggio 2022 -99%, ANC 14 maggio 2022 -82%, LUNA 24 maggio 2021 -50%.

## Controlli scritti prima (informano)
**Controllo a caso** (200 estrazioni): il vero sta **sotto tutte le 200 estrazioni**, in tutte e tre le versioni, sia per conto composto sia per Sharpe.

| | Vero: composto / Sharpe | Mediana a caso: composto / Sharpe |
|---|---|---|
| A | -57,3% / -1,44 | -17,1% / -0,27 |
| B | -40,9% / -0,89 | -9,9% / -0,09 |
| C | -21,5% / -0,74 | +13,0% / +0,44 |

La mediana positiva di C a caso è un controllo, non una versione, e non va letta come idea.

Verifica a parte, senza il motore (media dei giorni di segnale, da apertura a apertura del giorno dopo): le 10 rimaste indietro -0,79%, tutto l'universo -0,19%, Bitcoin -0,31%. Per B: -0,49% contro -0,09% delle 50.

**Ritardo di un'ora**: A -53,7% (Sharpe -1,21), B -38,5% (-0,74), C -20,1% (-0,69). Stesso segno in ogni anno.

**Altri**:

| | A | B | C |
|---|---|---|---|
| Discesa ai prezzi peggiori del giorno | -62,1% | -51,7% | -31,6% |
| Senza i 5 giorni migliori | -65,7% | -52,5% | -29,0% |
| Senza la settimana migliore | -59,7% | -44,8% | -24,4% |
| Monete in media nei giorni a posizione | 9,5 | 9,7 | 10,1 |
| Peso massimo di una moneta | 7,2% | 7,5% | 5,0% |
| Scoperto (comprate meno Bitcoin) medio / massimo | 3,2% / 21,1% | 2,9% / 18,0% | 2,0% / 11,8% |
| Lotti aperti / saltati per i minimi | 2.185 / 51 | 2.225 / 0 | 2.106 / 193 |
| Coperture sotto il minimo saltate | 3 | 2 | 19 |

C: 45 ritocchi saltati. Nessun taglio per il limite del 100%. Un'apertura saltata per versione per mancanza di prezzo.

Minuti per i dieci giorni peggiori: non scaricati, nessuna versione passa.

**Prima del 2021** (a pronti, informa; conto da 1.000 USDT dal 6 novembre 2017, il primo lunedì con 20 monete, al 27 dicembre 2020; 0,15% per lato, senza funding; il lato venduto a pronti non si poteva fare):

| | Totale | 2017 | 2018 | 2019 | 2020 | Discesa |
|---|---|---|---|---|---|---|
| A | -44,8% | +12,9% | -35,0% | -16,0% | -10,4% | -59,4% |
| B | -36,7% | +12,2% | -33,4% | -9,5% | -6,4% | -51,8% |
| C | -9,2% | +10,0% | -14,0% | -0,5% | -3,5% | -25,5% |

Giornate con segnale 2018 / 2019 / 2020: 78 / 39 / 52.

## Sensibilità alle versioni vicine
Le tre versioni hanno lo stesso segno. B perde meno di A; C, con un terzo della quota e tre giorni di tenuta, perde meno di tutte. Le tre non sono indipendenti: stesse giornate.

## Anomalie e possibili errori
1. **Difetto nel mio programma, corretto**: per le monete senza passo di quantità un residuo di calcolo portava la copertura a -0,001 Bitcoin (comprato) senza posizioni. Primo calcolo: A -57,0%, B -37,6%, C -21,6% (tre righe nel registro). Gli esiti non cambiano. È il punto 20 di `CHI_CALCOLA.md`.
2. **Blocco della regola di pietra, due volte**: ha fermato il primo comando di scrittura per il nome di una variabile inutile del mio programma, simile a un nome vietato, e la prima stesura di questo rapporto per un comando di stato che nominava l'intera cartella dei registri. Ho letto il programma del blocco, tolto le due cose e rifatto con lo stesso strumento. Nessun risultato di altre prove è stato aperto.
3. La funzione dell'esame stampa avvisi di calcolo (gradi di libertà) nelle parti non ufficiali; i numeri in vigore escono regolari.
4. Un giorno-moneta in C ha il funding segnato come stimato: non ho aggiunto lo 0,05% del punto 40 (effetto sotto 0,1 USDT).
5. In git risultano modificati alcuni file dei programmi 5 e 6 che il mio programma non scrive. Non li ho aperti né toccati.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte da me
* La chiusura di un lotto si esegue anche sotto il minimo (non è mai successo).
* Un ritocco della sola copertura sotto i 50 USDT si salta.
* La copertura è ripartita fra le operazioni in proporzione al valore; le sue spese in proporzione agli ordini di quel momento.
* Ritardo di un'ora: l'uscita senza candela delle 01:00 va alla prima ora dopo; il funding delle 00:00 resta alla posizione vecchia.
* Prima del 2021 si parte da novembre 2017, perché il metodo dice «dal primo lunedì con almeno 20 monete».
* «Ai prezzi peggiori»: discesa dal picco delle chiusure, con le comprate al minimo e il Bitcoin al massimo dello stesso giorno.

## Fatti per la scheda
* Strumenti: arrotondando in giù al passo la somma delle posizioni, un residuo negativo minuscolo (monete senza passo) diventa un passo intero negativo; le quantità vanno prima arrotondate a 9 decimali.
