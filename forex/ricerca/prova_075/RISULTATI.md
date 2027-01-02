# Prova 075: risultati (2016-2024, calcolati il 2 gennaio 2027)

## Riepilogo
**Esame intero: no** per la versione fissata A e per le altre due.

| Condizione sulla A | Richiesto | Risultato | Esito |
|---|---|---|---|
| Guadagno netto dopo tutte le spese | maggiore di zero | -0,93% l'anno (conto finale 9.194 $ da 10.000 $) | no |
| Nessun anno in perdita | 0 anni | 5 anni: 2016, 2018, 2019, 2022, 2024 | no |
| t robusto | almeno 3 | -0,25 | no |
| Probabilità che non sia fortuna (3 versioni) | almeno 0,80 | 0,17 | no |

Mesi in guadagno: A 43 su 100, B 42, C 43. Prima delle spese la A guadagna poco (+1,69% l'anno, Sharpe 0,26, in perdita nel 2016, 2019, 2022, 2024): il caso «perde già prima delle spese» non si è verificato, ma il guadagno lordo non copre differenza, scarto e margine.

## La prova come è scritta
`forex/ricerca/prova_075/REGOLE.md` (commit 3f7c1ffa, salvato prima di ogni calcolo, non modificato). Le letture scelte sono in `forex/ricerca/prova_075/AMBIGUITA.md` (11:01 UTC, prima dei rendimenti), che dice anche dove sta ogni spesa.

## Implementazione
Tutto in `forex/ricerca/prova_075/`, sopra il commit 3f7c1ffa, non ancora salvato in git: `prepara.py` (serie per coppia), `segnali.py`, `controlli.py`, `controllo_mano.py`, `motore.py`, `esegui.py`, `analisi.py`. Nessun seme nel calcolo; il seme 75 sceglie solo i casi del controllo a mano. Dati intermedi in `forex/ricerca/dati/p075/` (17 MB).

## Controlli sui dati, prima dei rendimenti
| Controllo | Soglia | Risultato | Esito |
|---|---|---|---|
| 1a. Settimane valide delle 470, peggiore delle 28 | 98% | 99,79% (GBPCAD) | passa |
| 1b. Lunedì con il prezzo delle 8:05 di Londra, peggiore delle 28 | 95% | 98,09% (media 98,34%) | passa |
| 2. Posizioni-settimana della A | 6.350-6.700 | 6.520 | passa |
| 3. Una coppia e una settimana a mano (EURJPY, 16 marzo 2018) | uguale | squilibrio -0,144953 in tutti e due i modi, 1.315 rendimenti; nessun blocco fra le 16 e le 18 di New York; soglia 0,0621 su 52 settimane; lato comprato; fine settimana del segnale 16 marzo 21:00, entrata 19 marzo 08:05 (ora di Greenwich) | passa |

Sulle altre 20 (solo controllo, le soglie non le riguardano) quattro stanno sotto: EURDKK (77% di settimane valide, 92% di lunedì), EURHUF (89%), EURTRY (91%), USDTRY (95%).

## Controllo a mano delle operazioni
Rifatte dai minuti senza il motore (`controllo_mano.csv`), tutte in frazione del valore della posizione. Le prime tre sono scelte a caso e fatte prima del calcolo intero. La quarta (USDCAD: dollaro davanti, notte tripla il giovedì) è stata aggiunta **dopo** il calcolo, perché il README chiede di controllare gli interessi anche su una coppia con il dollaro davanti.

| Coppia, lato | Segnale | Entrata / uscita (ora di Greenwich) | Notti | Differenza pagata | Lordo | Spese | Interessi e margine | Netto |
|---|---|---|---|---|---|---|---|---|
| EURJPY, comprata | 16/3/2018 | 19/3 08:05 / 26/3 07:05 | 7 | 0,0129% | +0,0155% | -0,0171% | -0,0205% | -0,0220% |
| NZDUSD, venduta | 14/4/2017 | 17/4 07:05 / 1/5 07:05 | 14 | 0,0225% | +2,2220% | -0,0260% | -0,0627% | +2,1332% |
| NZDCHF, venduta | 27/8/2021 | 30/8 07:05 / 13/9 07:05 | 14 | 0,0345% | -2,5688% | -0,0390% | -0,0689% | -2,6767% |
| USDCAD, venduta | 21/12/2018 | 24/12 08:05 / 31/12 08:05 | 6 (senza il 25) | 0,0149% | -0,3076% | -0,0189% | -0,0229% | -0,3495% |

Scarto di ogni ordine 0,002%. Il motore dà gli stessi lati, le stesse uscite e gli stessi numeri (distanza al massimo 0,00001%). Protezioni: la prova non ne ha.

## Versioni provate
Tre, quelle dichiarate: A, B, C. Registro `varianti.csv`, 59 righe: 4 calcoli principali (A, B, C, A sulle altre 20), 4 con differenza doppia, 1 con la lira, 48 coppie da sole, 2 coppie con la lira da sole. Nessun calcolo interrotto.

## Risultati per versione (28 coppie; ultima colonna: controllo sulle altre 20)
| Voce | A (fissata) | B (valute) | C (a giorni) | A sulle altre 20 |
|---|---|---|---|---|
| Rendimento l'anno, netto | -0,93% | -10,22% | -4,11% | -5,61% |
| Rendimento l'anno, lordo | +1,69% | -4,62% | +2,24% | +0,44% |
| Sharpe netto / lordo | -0,08 / 0,26 | -0,38 / -0,11 | -0,64 / 0,38 | -0,67 / 0,09 |
| t robusto | -0,25 | -1,15 | -1,91 | -2,00 |
| Probabilità che non sia fortuna | 0,17 | 0,03 | 0,00 | 0,02 (contata da sola) |
| Discesa più grande (alle 17:00) | -20,5% | -69,1% | -41,6% | -43,1% |
| Giorno peggiore | -3,7% | -9,9% | -3,2% | -3,3% |
| Perdita peggiore dentro il giorno | -5,1% (19/3/2020) | -15,2% (19/3/2020) | -4,3% (9/3/2020) | non calcolata |
| Leva massima (apertura / sera) | 2,68 / 2,70 | 3,16 / 3,49 | 2,89 / 2,88 | 2,75 / 2,75 |
| Operazioni (l'anno) | 4.988 (554) | 1.741 (193) | 18.371 (2.041) | 3.394 (377) |
| Operazioni in guadagno netto | 52,6% | 48,2% | 50,1% | 44,7% |
| Mesi in guadagno su 100 | 43 | 42 | 43 | 36 |

### Guadagno medio per operazione (frazione del valore della posizione)
| Voce | A | B | C | Altre 20 |
|---|---|---|---|---|
| Prima delle spese | +0,0323% | -0,0162% | +0,0110% | +0,0139% |
| Differenza e scarto | -0,0260% | -0,0261% | -0,0259% | -0,0579% |
| Differenza dei tassi | +0,0012% | +0,0001% | +0,0001% | -0,0096% |
| Margine | -0,0190% | -0,0156% | -0,0034% | -0,0418% |
| Dopo tutto | -0,0115% | -0,0578% | -0,0183% | -0,0954% |

A: lordo medio delle comprate +0,0173%, delle vendute +0,0466%.

### Spese e interessi l'anno, in % del conto (somma dei giorni diviso 9)
| Voce | A | B | C | Altre 20 |
|---|---|---|---|---|
| Lordo | +1,97 | -2,33 | +2,41 | +0,77 |
| Differenza fra i prezzi (commissione compresa) | -1,31 | -3,21 | -4,79 | -2,34 |
| Scarto | -0,24 | -0,58 | -0,87 | -0,94 |
| Differenza dei tassi | +0,07 | +0,03 | +0,02 | -0,55 |
| Margine dell'intermediario | -1,13 | -2,28 | -0,75 | -2,37 |
| Netto | -0,64 | -8,37 | -3,99 | -5,43 |
| Interessi della notte incassati (per operazione, margine compreso) | +0,55 | +1,03 | +0,35 | +1,30 |
| Interessi della notte pagati | -1,61 | -3,27 | -1,08 | -4,21 |

Nessun ordine è caduto entro 5 minuti da una notizia forte (le 8:05 di Londra non toccano quelle finestre).

## Risultati per anno (netto, conto composto)
| Anno | A | B | C | Altre 20 | A lordo (somma) | A differenza e scarto | A tassi | A margine |
|---|---|---|---|---|---|---|---|---|
| 2016 | -11,00% | -34,68% | -12,39% | +0,35% | -8,92% | -1,32% | +0,10% | -1,06% |
| 2017 | +2,87% | +5,79% | -0,72% | -5,29% | +5,82% | -1,63% | +0,12% | -1,24% |
| 2018 | -1,96% | -12,00% | -4,40% | -1,90% | +0,60% | -1,38% | +0,01% | -1,01% |
| 2019 | -5,91% | -18,82% | -9,59% | -7,20% | -3,15% | -1,53% | 0,00% | -1,21% |
| 2020 | +13,35% | +9,62% | +2,65% | +3,81% | +15,13% | -1,36% | +0,02% | -0,90% |
| 2021 | +0,54% | -4,47% | -8,52% | -10,62% | +3,51% | -1,53% | 0,00% | -1,19% |
| 2022 | -2,72% | -13,95% | -14,16% | -8,81% | +0,43% | -1,94% | +0,37% | -1,16% |
| 2023 | +2,26% | +12,78% | +6,96% | -2,77% | +5,54% | -1,69% | -0,14% | -1,22% |
| 2024 | -3,98% | -24,36% | +5,82% | -16,37% | -1,26% | -1,51% | +0,14% | -1,17% |

## Per coppia e per valuta
Contributo di ogni coppia a ogni versione: `contributi_coppie.csv`. Ogni coppia da sola (1 volta il conto, regole della A): `per_coppia.csv` e `serie_coppie_A.csv.gz`.

**Per valuta**, somma in punti di conto nei nove anni delle coppie che la contengono (ogni coppia conta in due valute):

| Versione | AUD | CAD | CHF | EUR | GBP | JPY | NZD | USD | Totale |
|---|---|---|---|---|---|---|---|---|---|
| A | +6,0 | +3,8 | -1,4 | -1,1 | -23,1 | -11,3 | +8,5 | +7,3 | -5,7 |
| B | -12,3 | +25,2 | -14,2 | -37,3 | -52,2 | -48,7 | -3,6 | -7,5 | -75,3 |
| C | -3,6 | -8,1 | -11,9 | -12,8 | -5,9 | -11,7 | -5,1 | -12,7 | -35,9 |

La quota di guadagno da una sola valuta non si può calcolare: il totale non è un guadagno.

**Coppie da sole** (rendimento l'anno, netto): 16 su 48 in guadagno (12 delle 28, 4 delle 20); nessuna passa l'esame (probabilità al massimo 0,54 contando 48, t al massimo 2,82).
* Prime cinque: NZDCAD +5,68%, NZDUSD +3,61%, AUDUSD +3,53%, USDCHF +3,29%, AUDCAD +2,68%.
* Ultime cinque: EURTRY -9,56%, USDTRY -8,49%, GBPJPY -7,10%, GBPCHF -6,29%, EURPLN -4,20%.
* Lira venduta con 20 punti in più di interesse: EURTRY -13,91%, USDTRY -13,12%.

## Accanto, senza decidere
| Giorno | A | B | C |
|---|---|---|---|
| 7 ottobre 2016 (sterlina) | +1,12% | +2,99% | +0,34% |
| 3 gennaio 2019 (yen) | -0,38% | -1,16% | +0,11% |
| 5 agosto 2024 (yen) | -1,23% | -6,01% | +0,50% |

Il 15 gennaio 2015 è fuori periodo.

## Sensibilità alle versioni vicine
* B e C vanno peggio della A dopo le spese. La B perde anche prima delle spese; la C ha un lordo simile alla A ma paga circa quattro volte la differenza e lo scarto di A in un anno (5,7 punti contro 1,5).
* Differenza doppia (conto a parte): A -2,22% l'anno (t -0,76; anni in perdita 2016, 2018, 2019, 2021, 2022, 2024), B -13,07%, C -8,61%, altre 20 -7,80%.
* Lira con 20 punti in più sulle altre 20: -7,02% l'anno invece di -5,61%; l'esito non cambia.

## Anomalie e possibili errori
* Nessun errore trovato nei motori comuni o nei dati.
* Il blocco delle prove ha fermato un mio comando che scriveva `contributi_coppie.csv`: usava percorsi spezzati in due pezzi. Riguardava solo i miei file; riscritto con i percorsi interi, eseguito.
* Nella cartella esiste anche `__pycache__` (non da salvare).

## Cosa non è verificato
* Nessuna revisione indipendente.
* La perdita dentro il giorno usa le chiusure dei minuti (non i minimi e massimi) e il cambio in dollari della sera prima.
* Il costo della differenza nelle posizioni aperte si riporta in dollari al cambio del momento in cui si conta, non a quello del giorno di entrata (effetto di secondo ordine).
* Interessi incassati e pagati: divisi per segno di ogni operazione (non notte per notte) e riportati al conto con la quota nominale, senza l'andamento del conto.
* Nel controllo a mano non c'è un'operazione con la seconda valuta emergente.
* Il 2025-2026 non è stato letto.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Alle 8:05 di Londra del lunedì il prezzo c'è (entro 5 minuti) almeno 98 volte su 100 su ognuna delle 28 coppie principali e incroci, 2016-2024.
2. Con almeno 800 coppie di blocchi di 5 minuti attaccati a settimana (fuori dalle 16-18 di New York), EURDKK ha valide solo 77 settimane su 100, EURHUF 89, EURTRY 91, USDTRY 95; le 28 principali e incroci almeno 99,8.

## Letture delle regole scelte
Tutte in `forex/ricerca/prova_075/AMBIGUITA.md`. Quelle che toccano i numeri: le 470 settimane sono quelle scambiate nel 2016-2024; quota fissata all'apertura senza ribilanciare; 3/20 per le altre 20; chiusura con le sue spese delle posizioni aperte a fine 2024; in C la decisione persa per prezzo mancante non si recupera.
