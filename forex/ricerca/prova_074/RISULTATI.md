# Prova 074: la mattina di Tokyo dopo un crollo delle coppie con lo yen. Risultati

Calcolo del 2 gennaio 2027, solo 2016-2024. Rendimenti sul conto di 10.000 $, quota 0,5 per coppia, dopo tutte le spese.

## Riepilogo
**Esame intero: no.** Versione fissata A: netto non positivo (-0,61% l'anno), anni in perdita 2016, 2017, 2018, 2022, 2023 e 2024, t robusto -0,58 (serve 3), probabilità 0,14 (serve 0,80). Anche B e C non passano.
Il rimbalzo prima delle spese c'è ma è piccolo: in media 0,045% a operazione (le regole ipotizzavano 0,15-0,30%), contro una differenza fra i prezzi media di 0,058% e uno scarto di 0,006%.

## La prova come è scritta
Vedi il file delle regole (commit 188c3d24). Letture in `AMBIGUITA.md` (scritto prima di ogni rendimento).

## Controlli sui dati, prima dei rendimenti
1. Prezzo delle 8:00 di Tokyo nei giorni lun-ven (soglia 94%): AUDJPY 99,15%, NZDJPY 99,11%, ZARJPY 95,32%, USDJPY 99,06%, GBPJPY 99,19%, CADJPY 99,36%. **Passa.**
2. Segnali della versione A sul gruppo (fra 520 e 550): **535. Passa.** Operazioni eseguite 531 (4 segnali senza prezzo entro 5 minuti: ZARJPY 31/10/2019, 30/3/2020, 7/7/2023; CADJPY 1/11/2024). Il conteggio coincide con le regole anche per anno (46, 58, 69, 72, 75, 46, 44, 43, 82), lunedì (134), mattine (275) e versione C (1.083 segnali, 507 mattine). Nessun riferimento più vecchio di 5 giorni.
3. Tre operazioni a caso (seme 74, la prima di lunedì), rifatte con un programma a parte (`mano.py`): riferimento, sigma, movimento e ora di entrata coincidono; guadagni identici a quelli del calcolo. **Passa.**

| | Operazione 1 | Operazione 2 | Operazione 3 |
|---|---|---|---|
| Coppia, mattina di Tokyo | USDJPY lunedì 20/11/2017 | ZARJPY mercoledì 5/6/2024 | GBPJPY martedì 14/5/2019 |
| Riferimento (ultimo minuto, New York) | giovedì 16/11 16:54 | lunedì 3/6 16:54 | venerdì 10/5 16:54 |
| Sigma | 0,3455% | 0,7155% | 0,4128% |
| Minuto del segnale (Tokyo / New York) | 07:59 / 19/11 17:59 | 07:59 / 4/6 18:59 | 07:59 / 13/5 18:59 |
| Movimento | -0,7326% = -2,12 sigma | -1,9072% = -2,67 sigma | -1,0533% = -2,55 sigma |
| Differenza al segnale | 0,0432% | 0,3286% | 0,0236% |
| Entrata, New York | 19/11 18:00 | 4/6 19:00 | 13/5 19:00 |
| Differenza pagata / scarto per ordine | 0,0165% / 0,002% | 0,1661% / 0,010% | 0,0202% / 0,002% |
| Uscita, New York (10:00 di Tokyo) | 19/11 20:00 | 4/6 21:00 | 13/5 21:00 |
| Cambio dello yen uscita/entrata | 1,00056 | 0,99760 | 0,99825 |
| Notti | 0 | 0 | 0 |
| Prima delle spese (sulla posizione) | -0,0562% | +0,4715% | +0,3013% |
| Netto (sulla posizione) | -0,0767% | +0,2852% | +0,2771% |

## Implementazione
`forex/ricerca/prova_074/`: `comune.py`, `passo1.py` (segnali e controlli 1-2), `mano.py` (controllo 3), `calcolo.py` (operazioni e cambio in dollari), `tabelle.py` (serie, esame, tabelle, registro), `vista.py`, `fatti.py`. Regole al commit 188c3d24; i programmi non sono ancora salvati in git. Prezzi intermedi in `forex/ricerca/dati/p074/` (18 MB, fuori dal repository). Nessun numero a caso oltre alla scelta delle tre operazioni (seme 74).

## Versioni provate
Tre, le sole dichiarate: A (2 sigma, 10:00), B (2 sigma, 15:00), C (1,5 sigma, 10:00). Registro `varianti.csv`. Il primo avvio di `calcolo.py` si è fermato prima di calcolare qualsiasi cosa (maiuscole dei nomi delle banche centrali): nessuna versione eseguita, nessuna riga.

## Risultati per versione (gruppo di sei coppie)
| | A (fissata) | B | C |
|---|---|---|---|
| Operazioni / mattine | 531 / 272 | 531 / 272 | 1.077 / 504 |
| Rendimento l'anno | -0,61% | -1,48% | -2,06% |
| Discesa più grande (a fine giorno) | -9,36% | -15,99% | -19,00% |
| Perdita peggiore dentro la mattina | -2,89% (5/8/2024) | -9,83% (5/8/2024) | -2,89% (5/8/2024) |
| Sharpe (260 giorni) | -0,22 | -0,27 | -0,66 |
| t robusto | -0,58 | -0,81 | -1,81 |
| Probabilità che non sia fortuna | 0,14 | 0,06 | 0,02 |
| Mesi in guadagno su 100 | 41,7 | 43,5 | 38,0 |
| Operazioni vinte su 100 | 46,0 | 48,4 | 44,3 |
| Media a operazione prima delle spese | +0,045% | +0,020% | +0,036% |
| Media sul prezzo di mezzo | +0,036% | +0,007% | +0,025% |
| Media netta | -0,020% | -0,046% | -0,034% |
| Differenza fra i prezzi (somma sul conto, 9 anni) | 15,50% | 15,50% | 34,01% |
| Scarto (somma) | 1,64% | 2,10% | 3,50% |
| Interessi della notte pagati / incassati | 0 / 0 | 0 / 0,006% | 0 / 0 |
| Uscite slittate | 0 | 1 (netto -0,72% sul conto) | 0 |
| Uscite in ora forte (scarto per 3) | 0 | 157 (2 di banca centrale) | 0 |
| Esame | no | no | no |

Posizioni insieme: al massimo 6 (3 volte il conto).

## Per anno (conto composto)
| Anno | A | operazioni A | B | C | operazioni C |
|---|---|---|---|---|---|
| 2016 | -0,31% | 46 | -3,07% | -3,71% | 100 |
| 2017 | -3,02% | 58 | -2,50% | -4,33% | 122 |
| 2018 | -2,78% | 69 | -2,14% | -5,23% | 142 |
| 2019 | +3,43% | 71 | +3,20% | +1,38% | 134 |
| 2020 | +3,39% | 74 | +7,01% | +2,79% | 142 |
| 2021 | +1,11% | 46 | -1,83% | +1,29% | 99 |
| 2022 | -3,10% | 44 | -1,40% | -5,05% | 109 |
| 2023 | -1,06% | 42 | -0,61% | -2,48% | 88 |
| 2024 | -2,88% | 81 | -10,95% | -2,81% | 141 |

## Per coppia (nel gruppo) e per valuta
Nel gruppo ogni coppia è una valuta contro lo yen: questa tabella è anche il risultato per valuta; lo yen è in tutte (totale A -5,22% in somma sul conto).

| Coppia | Operazioni A | A: somma sul conto | A: media lorda | A: media netta | A: differenza media | B: somma | C: somma |
|---|---|---|---|---|---|---|---|
| AUDJPY | 99 | +0,69% | +0,039% | +0,014% | 0,021% | +1,25% | -0,82% |
| NZDJPY | 96 | +0,59% | +0,044% | +0,012% | 0,028% | -1,45% | -2,04% |
| ZARJPY | 72 | -2,43% | +0,240% | -0,068% | 0,288% | -3,93% | -7,89% |
| USDJPY | 82 | -1,32% | -0,014% | -0,032% | 0,014% | -1,97% | -3,14% |
| GBPJPY | 92 | -3,56% | -0,050% | -0,077% | 0,023% | -5,50% | -4,85% |
| CADJPY | 90 | +0,80% | +0,047% | +0,018% | 0,025% | -0,58% | +0,44% |

Il totale è negativo: non c'è un «guadagno che viene da una sola valuta». Le tre coppie positive in A valgono +2,08%, le tre negative -7,31%.

## Coppie di controllo (versione A, medie a operazione)
| | Coppie | Operazioni | Prima delle spese | Sul prezzo di mezzo | Netto | Coppie in guadagno |
|---|---|---|---|---|---|---|
| Gruppo | 6 | 531 | +0,045% | +0,036% | -0,020% | 3 |
| Altre con lo yen (EURJPY, CHFJPY, SGDJPY) | 3 | 238 | +0,035% | +0,031% | -0,006% | 1 |
| Senza yen | 39 | 2.541 | +0,006% | +0,001% | -0,054% | 0 |

## Le 48 coppie da sole (quota 1 volta il conto, probabilità contando 48)
| Versione | In guadagno | Passano l'esame |
|---|---|---|
| A | 4 su 48 | 0 |
| B | 10 su 48 | 0 |
| C | 1 su 48 | 0 |

A, prime cinque (rendimento l'anno): CADJPY +0,18%, AUDJPY +0,15%, NZDJPY +0,13%, EURJPY +0,01%, EURCHF -0,05%. Ultime cinque: GBPNZD -0,81%, EURCZK -0,91%, GBPCAD -0,92%, GBPUSD -0,94%, GBPAUD -1,00%.
B, prime: AUDJPY +0,25%, AUDUSD +0,10%, EURCHF +0,10%, EURNOK +0,06%, NZDUSD +0,06%. Ultime: EURCZK -0,84%, GBPCAD -0,85%, ZARJPY -0,91%, GBPAUD -1,13%, GBPJPY -1,23%.
C, prime: CADJPY +0,09%, CHFJPY -0,08%, EURCHF -0,17%, AUDJPY -0,19%, EURGBP -0,20%. Ultime: USDHUF -1,59%, EURCZK -1,69%, USDPLN -1,74%, ZARJPY -1,76%, USDCZK -1,99%.
Tutte in `per_coppia.csv`.

## Da riportare accanto (non decide)
**Quanto pesano le 5 mattine migliori (A)**: 3/1/2019 +4,28%, 9/3/2020 +1,99%, 10/3/2020 +1,94%, 6/8/2024 +1,06%, 17/6/2016 +1,05%; insieme +10,33% sul conto, contro un totale di -5,22% (senza di loro -15,55%). In C il 3/1/2019 è lo stesso +4,28% su un totale di -18,29%.
**Cinque mattine peggiori (A)**: 5/8/2024 -2,13%, 8/12/2023 -2,01%, 26/9/2022 -1,96%, 27/6/2016 -1,33%, 2/8/2019 -1,23%.

**Giorni da ricordare** (netto del gruppo sul conto; fra parentesi il punto più basso dentro la mattina):
| Giorno | A | B | C |
|---|---|---|---|
| 15/1/2015 | fuori dai dati | | |
| 24/6/2016 | nessun segnale alle 8:00 | nessuno | nessuno |
| 7/10/2016 | nessun segnale | nessuno | nessuno |
| 3/1/2019 | +4,28% (-0,91%), 6 coppie | +2,49% (-0,91%) | +4,28% (-0,91%) |
| 9/3/2020 | +1,99% (-0,33%), 5 coppie | -3,73% (-9,10%) | +2,11% (-0,37%), 6 coppie |
| 5/8/2024 | -2,13% (-2,89%), 6 coppie | -9,68% (-9,83%) | -2,13% (-2,89%) |

**Lunedì e giorni dopo una festa giapponese** (media netta a operazione; feste scritte a mano, non verificate):
| | A: operazioni, lorda, netta | B: netta | C: netta |
|---|---|---|---|
| Lunedì o dopo festa | 146; +0,052%; -0,017% | -0,206% | -0,022% |
| Altri giorni | 385; +0,042%; -0,020% | +0,015% | -0,039% |
| Solo lunedì | 133; +0,045%; -0,027% | -0,242% | -0,039% |
| Solo dopo festa | 20; -0,027%; -0,090% | -0,011% | +0,025% |
| La mattina della festa stessa | 39; +0,172%; +0,119% | +0,040% | -0,008% |

La riga «festa stessa» contiene il 3/1/2019.

**Differenza più larga** (rendimento l'anno; t; media netta a operazione):
| | A | B | C |
|---|---|---|---|
| Normale | -0,61%; -0,58; -0,020% | -1,48%; -0,81; -0,046% | -2,06%; -1,81; -0,034% |
| Differenza doppia | -2,31%; -2,31; -0,078% | -3,15%; -1,82; -0,104% | -5,68%; -5,04; -0,097% |
| Per 3 solo sull'entrata | -3,74%; -3,68; -0,128% | -4,58%; -2,66; -0,154% | -8,75%; -7,34; -0,152% |

**Lira turca**: nessuna notte in lire, il conto con 20 punti in più non cambia niente.

**Poche presenze**: nell'ora prima delle 8:00 di Tokyo c'erano meno di 30 minuti in 318 mattine-coppia su 13.881 con prezzo (gruppo); fra le operazioni, 8 su 531 in A e B, 15 su 1.077 in C.

## Sensibilità alle versioni vicine
Uscire alle 15:00 (B) peggiora il lordo (da +0,045% a +0,020%) e allarga la perdita dentro la mattina (fino a -9,8%). La soglia a 1,5 sigma (C) raddoppia le operazioni con un lordo un poco più basso (+0,036%) e perde di più. Nessuna delle tre è vicina all'esame.

## Anomalie e possibili errori
* **La differenza al momento del segnale è più larga di quella pagata all'entrata.** La tabella è per ora di New York e l'entrata apre l'ora successiva. Mediana su tutte le mattine, minuto del segnale contro minuto d'entrata: AUDJPY 0,026% e 0,020%; NZDJPY 0,038% e 0,027%; ZARJPY 0,39% e 0,26%; USDJPY 0,015% e 0,013%; GBPJPY 0,028% e 0,022%; CADJPY 0,029% e 0,024%. Se nei primi minuti della nuova ora il mercato è ancora largo, la spesa vera è più alta di quella calcolata (il risultato peggiorerebbe).
* Il «prima delle spese» sui prezzi di vendita contiene anche il restringersi della differenza fra le 8:00 e le 10:00: sul prezzo di mezzo il lordo è più basso (+0,036%).
* Nei crolli veri la differenza può essere molto più larga della tabella, soprattutto per il rand.
* Nessun comando è stato fermato dai blocchi.

## Versioni non previste che proporrei
Nessuna. Il lordo medio è circa il 70% della spesa di un giro: un ritocco di soglia o di ora non ha un motivo scritto prima.

## Domande aperte
Nessuna.

## Fatti per la scheda
1. Per le sei coppie con lo yen (AUD, NZD, ZAR, USD, GBP, CAD) la differenza della tabella alle 7:59 di Tokyo supera in mediana quella delle 8:00 (ZARJPY 0,39% contro 0,26%, AUDJPY 0,026% contro 0,020%, 2016-2024): un segnale col prezzo di mezzo e un ordine a cavallo dell'ora vedono due larghezze diverse.
2. Fra le 7:00 e le 8:00 di Tokyo le stesse coppie hanno meno di 30 minuti presenti in 318 mattine-coppia su 13.881 (2016-2024).

## Cosa non è verificato
* Il calendario delle feste giapponesi (scritto a mano).
* La differenza vera nei minuti dei crolli e lo scarto (stima).
* I prezzi di ZARJPY non hanno seconda fonte (il 2023 non è riempito per questa coppia).
* La fonte della Banca del Giappone non è stata riletta.
* Nessuna revisione indipendente del codice; il 2025-2026 non è stato guardato.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (15 voci). Le più rilevanti: il numero del controllo 2 conta i segnali; per B lo scarto dell'uscita va per 3 alle 7:00 di Londra dal 2020, la differenza si paga solo all'entrata; le coppie da sole hanno quota 1.
