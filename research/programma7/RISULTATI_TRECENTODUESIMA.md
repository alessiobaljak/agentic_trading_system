# Prova 302 (SQ): risultati — il filtro della tendenza di F5 su un lato solo (26 dicembre 2026)

Solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024). Il periodo chiuso non è stato letto.

### Riepilogo
* **Secondo l'esame scritto prima: SQ-C (filtro solo sul lato comprato) è promettente** e passa tutti i 6 punti. SQ-V e SQ-F non passano.
* SQ-F supera l'esame in vigore (punto 6) e i punti 3, 4, 5, ma non i punti 1 e 2.
* Il risultato è il contrario dell'ipotesi delle regole (motivo chiaro sul lato venduto, dubbio sul comprato): il filtro solo sul venduto rende meno di F5.
* 3 varianti calcolate, nessun ritocco. La credibilità la valuta il revisore.

### La prova come è scritta, e scala di tempo
Regole `TRECENTODUESIMA.md` (39e9294; sezione «Chiuso prima del calcolo» b25e8e8). Citazione: «Il filtro è quello di F5TB (`filtro_tendenza`, modo «s»), con la sua regola quando in un lato restano meno di 5 monete, applicato a un lato solo; il tetto del 50% per moneta si applica dopo, a tutte.» SQ-F: «esce la moneta il cui rendimento dei 20 giorni, diviso per la volatilità dei 30 giorni riportata a 20 giorni, è almeno **+1**.» Scala: settimanale con candele a 1 ora, stop di conto orario.

### Implementazione
`research/programma7/trecentoduesima.py` (non committato; commit di partenza b25e8e8). Motore, pesi, tetto, stop, spese e funding importati dalle prove 296, 282, 275, 278. Uso: `python3 -m research.programma7.trecentoduesima` (seme 0, nessun caso). File in `risultati_trecentoduesima/`.

### Controlli
* **Parità dei pesi** (contro `filtro_tendenza` e `tetto_per_moneta` del bot): scarto massimo 8.3e-17.
* **Cancello 0**:

| variante | lunedì diversi da F5TB | monete-settimana tolte | settimane con tolte |
|---|---|---|---|
| SQ-V | 135 | 1121 | 122 |
| SQ-C | 122 | 1395 | 135 |
| SQ-F | 180 | 656 | 114 |

* **Basi salvate (backlog P60).** Il primo avvio si è fermato: F5 differiva da `base_F5_278` fino al 5,2% in un giorno e F5TB dalle serie della 297 fino a 3,5 punti in un giorno. Causa: i file orari completati il 24 dicembre. Controllo fatto prima di calcolare le varianti: leggendo (solo in memoria, caricatore non modificato) i soli file precedenti al 24 dicembre 07:00 UTC, F5 e F5TB tornano identici alle serie salvate (scarto 4e-16 e 1e-16). Il filtro per data ha escluso 837 file di 16 monete (il backlog parla di 272 file e 17 monete: il mio filtro prende ogni file scritto dopo quell'ora, anche fuori periodo). Monete-settimana di F5 senza candele: prima 77, oggi 0. Con i file di oggi la differenza finale di F5 è 0,08%. **Ho cambiato il mio controllo** (da identità con i file di oggi a identità senza i file nuovi più differenza finale sotto 0,2%), come nella prova 300. Tutte le serie di questa prova usano i dati completi di oggi.

### Varianti provate
3: SQ-V, SQ-C, SQ-F. Registro `research/trials/trecentoduesima.csv` (10 righe: 3 varianti, 3 serie di riferimento, 4 controlli, compreso quello non passato del primo avvio).

### Risultati
| strategia | composto 2021-2024 | 2021 | 2022 | 2023 | 2024 | Sharpe (365 giorni) | discesa oraria | quota 5 settimane | giri l'anno | spese l'anno (punti di conto) | stop | costo medio al giorno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F5 | +2819% | +415% | +58% | +50% | +139% | 2,140 | -43,0% | 28,6% | 109,6 | 4,9 | 2 | 0,014% |
| F5 con la tendenza e il tetto | +8619% | +260% | +142% | +191% | +245% | 2,300 | -37,8% | 28,8% | 170,9 | 7,3 | 3 | 0,020% |
| SQ-V (solo venduto) | +2327% | +273% | +68% | +46% | +165% | 1,956 | -37,5% | 29,4% | 133,5 | 5,9 | 2 | 0,016% |
| SQ-C (solo comprato) | +11060% | +417% | +128% | +200% | +215% | 2,495 | -37,5% | 27,1% | 146,1 | 6,3 | 1 | 0,017% |
| SQ-F (venduto, salita forte) | +3898% | +418% | +60% | +37% | +252% | 2,217 | -39,9% | 28,7% | 119,9 | 5,5 | 2 | 0,015% |
| F5 col solo tetto (servizio) | +2774% | +415% | +58% | +50% | +135% | 2,131 | -43,8% | 28,7% | 109,7 | 4,9 | 2 | 0,014% |

#### I 6 punti dell'esame
| punto | SQ-V | SQ-C | SQ-F |
|---|---|---|---|
| 1. composto più alto di F5TB, o almeno il 90% con meno giri | **no** | sì | **no** |
| 2. Sharpe almeno F5TB − 0,05 e sopra F5 | **no** | sì | **no** |
| 3. discesa entro 3 punti da F5TB | sì | sì | sì |
| 4. batte F5 in almeno 3 anni, nessun anno negativo | **no** | sì | sì |
| 5. quota delle 5 settimane più bassa di F5TB | **no** | sì | sì |
| 6. esame in vigore | **no** | sì | sì |
| **passa** | **no** | sì | **no** |

| variante | probabilità che non sia fortuna | t | settimane efficaci | regola di prima (non ufficiale) | 13 ritardi (non ufficiale) | anni in cui batte F5 |
|---|---|---|---|---|---|---|
| SQ-V | 0,708 | 3,26 | 145 | 0,481 | 0,711 | 2 |
| SQ-C | 0,893 | 4,00 | 159 | 0,747 | 0,898 | 4 |
| SQ-F | 0,804 | 3,52 | 142 | 0,626 | 0,809 | 3 |

Mazzo dell'esame: 751 serie, 251 famiglie, 196 in V. Le tre varianti stanno nella stessa famiglia di F5 e G1.

#### Scomposizione
Somme aritmetiche delle differenze di rendimento settimanale (non sono composti). Interazione = F5TB − SQ-V − SQ-C (sempre in differenza dal riferimento). Interazione settimanale più grande in valore assoluto: +3,1%.

| riferimento | periodo (somma delle differenze settimanali) | SQ-V | SQ-C | F5TB | interazione |
|---|---|---|---|---|---|
| contro F5 col solo tetto | 2021 | -32,6% | +5,4% | -30,1% | -3,0% |
| contro F5 col solo tetto | 2022 | +6,0% | +43,1% | +49,1% | +0,0% |
| contro F5 col solo tetto | 2023 | -3,4% | +76,9% | +73,5% | +0,0% |
| contro F5 col solo tetto | 2024 | +11,7% | +35,9% | +45,1% | -2,4% |
| contro F5 col solo tetto | 2021-2024 | -18,4% | +161,3% | +137,6% | -5,4% |
| contro F5 | 2021 | -32,6% | +5,4% | -30,1% | -3,0% |
| contro F5 | 2022 | +6,0% | +43,1% | +49,1% | +0,0% |
| contro F5 | 2023 | -3,4% | +76,9% | +73,5% | +0,0% |
| contro F5 | 2024 | +10,1% | +34,2% | +43,5% | -0,8% |
| contro F5 | 2021-2024 | -20,0% | +159,7% | +135,9% | -3,7% |

#### Settimane secondo il Bitcoin (lunedì-domenica)
I due lati vengono dal conto a tavolino senza stop e con spese a mercato, in punti di conto (300%).

| classe | strategia | settimane | media | mediana | quota in guadagno | lato comprato (media) | lato venduto (media) |
|---|---|---|---|---|---|---|---|
| BTC oltre +5% | F5 | 52 | +1,33% | +1,31% | 63% | +19,35% | -18,03% |
| BTC oltre +5% | F5TB | 52 | +0,65% | +0,37% | 54% | +18,93% | -18,23% |
| BTC oltre +5% | SQ-V | 52 | +1,13% | +0,43% | 60% | +19,35% | -18,23% |
| BTC oltre +5% | SQ-C | 52 | +0,89% | +1,31% | 56% | +18,93% | -18,05% |
| BTC oltre +5% | SQ-F | 52 | +1,89% | +1,38% | 63% | +19,35% | -17,52% |
| BTC da 0 a +5% | F5 | 55 | +1,47% | +1,22% | 55% | +6,64% | -5,19% |
| BTC da 0 a +5% | F5TB | 55 | +2,42% | +1,77% | 55% | +7,47% | -5,08% |
| BTC da 0 a +5% | SQ-V | 55 | +1,59% | +1,49% | 60% | +6,64% | -5,08% |
| BTC da 0 a +5% | SQ-C | 55 | +2,29% | +1,77% | 55% | +7,47% | -5,20% |
| BTC da 0 a +5% | SQ-F | 55 | +1,51% | +0,75% | 53% | +6,64% | -5,18% |
| BTC da -5% a 0 | F5 | 61 | +0,98% | +0,65% | 56% | -3,32% | +4,36% |
| BTC da -5% a 0 | F5TB | 61 | +2,25% | +0,43% | 52% | -1,98% | +4,29% |
| BTC da -5% a 0 | SQ-V | 61 | +0,90% | +0,11% | 52% | -3,32% | +4,29% |
| BTC da -5% a 0 | SQ-C | 61 | +2,37% | +0,27% | 56% | -1,98% | +4,36% |
| BTC da -5% a 0 | SQ-F | 61 | +1,04% | +0,65% | 57% | -3,32% | +4,33% |
| BTC sotto -5% | F5 | 40 | +4,35% | +3,53% | 80% | -18,57% | +22,92% |
| BTC sotto -5% | F5TB | 40 | +5,39% | +4,19% | 68% | -17,28% | +22,64% |
| BTC sotto -5% | SQ-V | 40 | +4,08% | +4,19% | 72% | -18,57% | +22,64% |
| BTC sotto -5% | SQ-C | 40 | +5,66% | +3,94% | 75% | -17,28% | +22,92% |
| BTC sotto -5% | SQ-F | 40 | +4,35% | +3,33% | 72% | -18,57% | +22,92% |

#### Monete, giorni brutti, stop
| strategia | monete comprate | monete vendute | giorni sotto −4,5% | giorno peggiore | settimane ferme | date e ora degli stop |
|---|---|---|---|---|---|---|
| F5 | 24,6 | 24,6 | 25 | -16,2% | 1 | 2021-02-13 (3), 2024-01-12 (14) |
| F5 con la tendenza e il tetto | 17,9 | 19,2 | 51 | -16,2% | 1 | 2021-02-13 (3), 2021-09-02 (21), 2024-05-29 (16) |
| SQ-V (solo venduto) | 24,6 | 19,2 | 33 | -16,2% | 1 | 2021-02-13 (3), 2024-05-29 (17) |
| SQ-C (solo comprato) | 17,9 | 24,6 | 41 | -16,2% | 1 | 2021-02-13 (3) |
| SQ-F (venduto, salita forte) | 24,6 | 21,4 | 29 | -14,9% | 2 | 2021-02-13 (2), 2023-12-24 (4) |
| F5 col solo tetto (servizio) | 24,6 | 24,6 | 25 | -16,2% | 1 | 2021-02-13 (3), 2024-01-12 (14) |

#### Le 10 settimane con la differenza più grande fra SQ-V e F5TB
| lunedì | Bitcoin | SQ-V | F5TB | F5 | SQ-V − F5TB |
|---|---|---|---|---|---|
| 2022-06-06 | -11,2% | +5,5% | +33,5% | +3,2% | -28,0% |
| 2023-08-28 | -0,5% | +4,0% | +30,9% | +4,2% | -26,9% |
| 2023-09-04 | -0,5% | -2,4% | +21,4% | -2,8% | -23,8% |
| 2021-01-04 | +15,6% | +19,6% | -3,4% | +19,6% | +23,1% |
| 2021-03-15 | -2,7% | +7,3% | +28,0% | +7,3% | -20,7% |
| 2024-10-07 | +0,1% | +3,7% | +15,8% | +4,1% | -12,1% |
| 2022-03-07 | -1,7% | +4,4% | +16,5% | +4,4% | -12,0% |
| 2024-10-14 | +9,8% | +0,4% | -11,4% | -1,7% | +11,8% |
| 2024-04-08 | -5,4% | +12,3% | +23,5% | +12,4% | -11,2% |
| 2023-05-15 | -0,6% | +4,8% | +14,8% | +4,8% | -10,0% |

### Variante migliore e sensibilità alle vicine
SQ-C. Non ci sono varianti vicine nel senso dei parametri: sono tre scomposizioni, senza soglie da muovere. Il suo vantaggio su F5TB (composto +11060% contro +8619%) Le due hanno percorsi di stop diversi (1 stop contro 3); quanta parte del vantaggio venga da lì non è misurata.

### Anomalie, cose che non tornano, possibili errori
* Le basi salvate non si riproducono più con i file di oggi (sopra; P60 resta da fare). Non è un errore del motore.
* Nessuna variante è una scoperta indipendente (dichiarato nelle regole): il filtro intero era già stato scelto sugli stessi anni, e SQ-C esce da una scomposizione.
* SQ-C batte F5 nel 2021 di poco (+417% contro +415%).
* Punto 5: le quote stanno tutte fra 27,1% e 29,4%: la misura sulla serie da sola distingue poco.
* Con la regola di prima del 27 novembre (non ufficiale) nessuna delle tre passa.
* Il conto composto a 300% amplifica le differenze: i composti a 4 anni si leggono insieme a Sharpe e anni.
* Il dubbio «quando il mercato sale perde»: nelle settimane con il Bitcoin oltre +5% le medie sono in guadagno per tutte e cinque le serie (tabella sopra; descrittivo).

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
* Il revisore dovrebbe accettare o no il cambio del controllo sulle basi salvate.
* La 278 e la 282 hanno già aperto il periodo chiuso: per SQ-C l'apertura sarebbe un'altra lettura degli stessi mesi; decide la sessione principale o il proprietario.

### Letture delle regole scelte
Le 17 di `verifica_trecentoduesima.md`, accettate. In più, nel calcolo: giri alla chiusura da stop = somma dei pesi di inizio settimana; la settimana di riapertura vale l'intera somma dei pesi; il controllo sulle basi salvate cambiato come detto sopra.
