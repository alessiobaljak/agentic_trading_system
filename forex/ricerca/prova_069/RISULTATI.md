# Prova 69: le valute con l'interesse più alto comprate solo di giorno. Risultati 2016-2024

Calcolo del 2 gennaio 2027. Solo prezzi fino al 31 dicembre 2024.

## Riepilogo
* **Versione fissata A: esame intero: no** (netto non positivo; anni in perdita 2016, 2018, 2019, 2020, 2021, 2022, 2024; t robusto -3,03 sotto 3; probabilità che non sia fortuna 0,00 sotto 0,80).
* B e C: esame intero: no. Delle 48 coppie da sole nessuna chiude in guadagno e nessuna passa.
* Prima delle spese il guadagno medio di A è 0,39 punti base a posizione, contro 2,70 di spese.

## La prova come è scritta
`forex/ricerca/prova_069/REGOLE.md` (non toccata). Nove valute contro il dollaro, ordinate ogni giorno per tasso ufficiale noto il giorno prima. Si compra alle 8:00 e si chiude alle 15:55 di New York, senza protezioni. A: le tre col tasso più alto, 1 volta il conto ciascuna. B: solo quelle col tasso sopra il dollaro, leva totale 3, al massimo 1 per valuta. C: le tre più alte comprate e le tre più basse vendute, 0,8 ciascuna. Lettura in più: ognuna delle 48 coppie.

## Implementazione
File in `forex/ricerca/prova_069/`: `prepara.py` (istanti e prezzi, una coppia alla volta), `controlli.py`, `a_mano.py`, `comune.py`, `calcola.py`. Letture chiuse prima di ogni rendimento in `AMBIGUITA.md` (10:42 UTC), con il posto di ogni spesa. Nessun salvataggio fatto da chi calcola. Comando: `python3 -m forex.ricerca.prova_069.prepara`, poi `controlli`, `a_mano`, `calcola` allo stesso modo. Seme 69 (il calcolo non ha niente di casuale; il seme sceglie solo le operazioni del controllo a mano).

## Controlli sui dati (tutti prima dei rendimenti)
**1. Coppie-giorno saltate sul gruppo della A: passa.**

| Anno | Coppie-giorno | Senza entrata | Senza uscita entro le 17 | Quota | Soglia |
|---|---|---|---|---|---|
| 2016 | 783 | 6 | 0 | 0,77% | 8% |
| 2017 | 780 | 3 | 0 | 0,38% | 8% |
| 2018 | 783 | 6 | 0 | 0,77% | 8% |
| 2019 | 783 | 6 | 0 | 0,77% | 8% |
| 2020 | 786 | 9 | 0 | 1,15% | 8% |
| 2021 | 783 | 6 | 0 | 0,77% | 8% |
| 2022 | 780 | 1 | 0 | 0,13% | 8% |
| 2023 | 780 | 9 | 1 | 1,28% | 35% |
| 2024 | 786 | 6 | 3 | 1,15% | 8% |

**2. Spesa di un giro su EURUSD alle 8:00: passa**, 1,44 punti base (soglia 1,0-2,0). AUDUSD 2,49, NZDUSD 2,81, USDCAD 1,97. Con le ore per 3: 1,54, 2,73, 3,09, 2,14.

**3. Controllo a mano: passa.** Tre operazioni scelte a caso (seme 69), rifatte leggendo di nuovo i minuti e scrivendo il conto per esteso; uguali al programma. I prezzi eseguiti stanno solo in `forex/ricerca/dati/p069/a_mano.txt`.

| Operazione | Segnale | Entrata e uscita (New York) | Differenza, scarti | Prima delle spese | Notte | Netto |
|---|---|---|---|---|---|---|
| AUDUSD comprata | australiano fra le tre più alte | 19 apr 2016 8:00 - 15:55 | 1,97; 0,20 e 0,20 | +34,91 | 0 | +32,54 |
| USDCAD venduta | canadese fra le tre più alte | 20 gen 2021 8:00 - 15:55 | 1,54; 0,20 e 0,20 | +52,04 | 0 | +50,10 |
| NZDUSD comprata | neozelandese fra le tre più alte | 8 nov 2024 8:00 - 10 nov 17:00 | 2,29; 0,20 e 0,20 | -51,72 | -0,24 | -54,63 |

Valori in punti base; nessuna cadeva in un'ora per 3. Composizione del 29 settembre 2020 da `tassi.csv`: australiano, canadese e neozelandese 0,25%, sterlina 0,10%, corone 0,00%, yen -0,10%, euro -0,50%, franco -0,75%; le tre comprate sono le stesse del programma.

**Altro controllo**: la somma minuto per minuto a fine giornata coincide con la serie giornaliera di A in tutti i giorni, tranne 4 (scarto massimo 0,27% del conto) tutti successivi a un'uscita slittata.

## Versioni provate
Tre (A fissata, B, C), più la lettura sulle 48 coppie. Registro: `varianti.csv`. La prima esecuzione è stata interrotta a mano alle 10:55 durante la lettura sulle 48 coppie perché troppo lenta (il cambio in dollari veniva riletto ogni volta). Rilanciato tutto: le righe di A, B e C compaiono due volte e le tre serie sono identiche byte per byte.

## Risultati per versione (2016-2024, spese dentro)
| | A (fissata) | B | C |
|---|---|---|---|
| Operazioni | 6.992 | 4.307 | 13.957 |
| Rendimento all'anno | -17,81% | -11,54% | -28,49% |
| Discesa più grande | -86,9% | -73,7% | -95,2% |
| Sharpe (260 giorni) | -1,01 | -0,93 | -3,18 |
| t robusto (serve 3) | -3,03 | -2,78 | -9,52 |
| Probabilità che non sia fortuna (serve 0,80) | 0,00005 | 0,0001 | 0,000 |
| Anni in perdita | 7 su 9 | 7 su 9 | 9 su 9 |
| Mesi in guadagno su 100 | 33,3 | 31,5 | 13,0 |
| Prima delle spese, punti base a posizione | +0,39 | +0,26 | -0,22 |
| Differenza e scarto, punti base a posizione | 2,70 | 2,98 | 2,44 |
| Dopo le spese, punti base a posizione | -2,32 | -2,72 | -2,65 |
| Prima delle spese, % del conto all'anno | +3,0 | +0,8 | -2,7 |
| Differenza e scarto, % del conto all'anno | 21,0 | 12,3 | 30,3 |
| Interessi pagati, totale sui 9 anni | 0,012% | 0,005% | 0,010% |
| Interessi incassati, totale | 0 | 0 | 0,029% |
| Uscite dopo le 16:00 / con notte | 6 / 4 | 2 / 1 | 17 / 10 |
| Netto delle uscite slittate (somma) | -1,11% | +0,13% | -2,89% |
| Coppie-giorno saltate | 52 | 26 | 131 |
| Leva massima all'apertura | 3,0 | 3,0 | 4,8 |
| Rendimento all'anno con la differenza doppia | -31,18% | -20,37% | -44,31% |

B sta ferma in 456 giorni su 2.348.

## Risultati per anno
| Anno | A | B | C | A lordo, pb | B lordo, pb | C lordo, pb | A differenza doppia |
|---|---|---|---|---|---|---|---|
| 2016 | -10,18% | -19,06% | -27,34% | +1,51 | +0,99 | -0,05 | -24,3% |
| 2017 | +4,66% | +5,46% | -36,88% | +3,17 | +3,82 | -1,31 | -10,6% |
| 2018 | -30,71% | -6,97% | -29,23% | -2,12 | -1,09 | -0,39 | -40,8% |
| 2019 | -13,46% | +0,22% | -26,17% | +0,92 | +2,47 | +0,07 | -27,4% |
| 2020 | -24,00% | -14,71% | -23,98% | -0,00 | +0,72 | +0,40 | -39,0% |
| 2021 | -18,05% | -14,27% | -29,00% | +0,22 | +0,31 | -0,55 | -30,8% |
| 2022 | -30,53% | -33,14% | -33,59% | -0,91 | -3,86 | -0,49 | -44,8% |
| 2023 | +0,01% | -2,29% | -19,47% | +2,58 | +2,16 | +0,58 | -13,9% |
| 2024 | -29,66% | -12,58% | -28,93% | -1,82 | -2,23 | -0,21 | -40,4% |

## Per coppia e per valuta (somma dei giorni, % del conto, 9 anni)
Ogni coppia è una valuta contro il dollaro.

| Valuta | A | B | C |
|---|---|---|---|
| Australiano | -27,5 | -3,0 | -22,0 |
| Canadese | -25,0 | -9,1 | -20,0 |
| Sterlina | -6,5 | -13,1 | -5,2 |
| Corona norvegese | -43,8 | -37,6 | -36,2 |
| Neozelandese | -59,1 | -40,4 | -47,3 |
| Franco | mai | mai | -68,5 |
| Euro | mai | mai | -44,1 |
| Yen | mai | mai | -6,1 |
| Corona svedese | mai | mai | -46,8 |

Nessuna valuta guadagna: la quota di guadagno da una sola valuta non si applica.

## Giorni da ricordare e perdita dentro il giorno
| | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 (chiusura / minimo) | +0,14% / -1,11% | -0,13% / -1,26% | -0,70% / -0,92% |
| 3 gennaio 2019 | +2,07% / -0,14% | ferma | +0,51% / -0,38% |
| 5 agosto 2024 | +0,07% / -0,39% | -0,08% / -0,28% | +1,50% / -0,63% |
| Perdita peggiore dentro il giorno (18 marzo 2020) | -13,75% | -11,80% | -8,04% |
| Peggior giorno alla chiusura (18 marzo 2020) | -9,65% | -8,70% | -6,04% |

15 gennaio 2015: non calcolato, i tassi cominciano il 28 dicembre 2015.

## Le 48 coppie da sole (1 volta il conto)
108.411 operazioni; media prima delle spese +0,27 punti base, spese 4,59, dopo -4,30. Coppie con guadagno medio positivo prima delle spese: 25 su 48; **in guadagno dopo le spese: 0 su 48**; passano l'esame: 0. La probabilità conta 48 coppie e 3 versioni.

| Prime cinque | All'anno | Ultime cinque | All'anno |
|---|---|---|---|
| GBPJPY | -3,28% | EURCZK | -19,27% |
| USDJPY | -3,56% | EURNOK | -19,52% |
| AUDUSD | -3,66% | USDZAR | -20,35% |
| CADJPY | -3,70% | EURTRY | -22,36% |
| USDCAD | -4,77% | ZARJPY | -25,31% |

Lira turca: USDTRY ed EURTRY non sono mai comprate (lira mai venduta): il conto con 20 punti in più non si applica. Coppie-giorno saltate: 2.023 (al massimo 6,7%, EURDKK); uscite dopo le 16:00: 871. Dettaglio in `per_coppia.csv`, serie in `serie_coppie_A.csv.gz`.

## Sensibilità alle versioni vicine
Le tre versioni dichiarate vanno nello stesso verso. Nessun'altra variante eseguita.

## Anomalie e possibili errori
* Nessun errore trovato nei dati o negli strumenti comuni.
* Le coppie-giorno saltate comprendono i giorni di festa quasi senza prezzi.
* Nella perdita dentro il giorno il resto di un'uscita slittata al giorno dopo non è compreso (pochi casi).
* Il blocco delle prove indipendenti ha fermato due comandi. Il primo nominava i miei file con un percorso abbreviato: riscritto col percorso intero. Il secondo conteneva un `git log` con l'opzione che mostra i titoli, messa per sbaglio per vedere solo il codice del salvataggio delle regole: tolta, e il resto rieseguito senza quella riga. Nessun file o titolo di altre prove è stato letto.

## Che cosa non è verificato
* Nessuna revisione indipendente.
* Il cambio in dollari degli incroci (lettura sulle 48 coppie) non è stato rifatto a mano: le tre operazioni a mano sono su coppie col dollaro.
* La differenza fra i prezzi è misurata su un mese a campione per anno; lo scarto è una stima.
* La perdita dentro il giorno usa la chiusura di ogni minuto, non ogni scambio.
* Le ore di alcune banche centrali in `banche_centrali.csv` non sono controllate.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Quando l'ora legale di Londra e di New York non coincide, le 8:00 di New York sono le 12:00 di Londra: lì la spesa va per 3 (circa 6 giorni su 100 nel 2016-2024).
2. Un giro aperto alle 8:00 di New York costa in media nel 2016-2024 (differenza più due scarti, senza il per 3): EURUSD 1,4 punti base, USDCAD 2,0, AUDUSD 2,5, NZDUSD 2,8.

## Letture delle regole
Le quattordici di `AMBIGUITA.md`. Nessuna aggiunta dopo aver visto i rendimenti.
