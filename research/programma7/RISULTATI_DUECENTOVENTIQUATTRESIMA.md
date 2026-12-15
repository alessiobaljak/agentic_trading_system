# Risultati prova 224: le compagne di F5 e di G1 (15 dicembre 2026)

### Riepilogo
Il risultato è questo: **nessuna compagna passa scelta e conferma, per nessuna delle due basi**. Non promuove niente (la prova non promuove da sola).
* F5: 269 serie confrontabili, 67 tolte per correlazione sopra 0,5, 202 valutate. **Una** passa la scelta (149 BNBUSDT 1 giorno, rottura): in conferma 2025-2026 **non passa**.
* G1: 268 confrontabili, 68 tolte, 200 valutate. **Due** passano la scelta: 207 A (prova dalla 184: conferma da fare, periodo chiuso non aperto) e 149 BNBUSDT 1 giorno rottura (in conferma non passa).
* Quindi il portafoglio delle compagne (70% base + 30% in parti uguali) e lo scambio per trimestre **non si calcolano** (compagne che passano scelta e conferma = 0, come scritto nelle regole).
Non è un giudizio di credibilità (spetta a backtest-auditor).

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOVENTIQUATTRESIMA.md` (1b6f215). Scala: settimanale, da lunedì a domenica; scelta dal 4 gennaio 2021 al 23 dicembre 2024 (208 settimane); conferma dal 6 gennaio 2025 (F5 93 settimane, G1 91). Miscela 80% base + 20% candidata, ribilanciata ogni lunedì senza costo. Cinque criteri: Sharpe +0,10; discesa non più profonda; anni negativi non di più; meglio del riferimento con Bitcoin (Sharpe sopra, discesa non più profonda); sopra il 95° percentile di 200 mescolamenti (seme 224). Letture minori: `risultati_duecentoventiquattresima/VERIFICA.md`.

### Implementazione
`research/programma7/duecentoventiquattresima.py` (codice scritto sul commit 1b6f215, non committato). Serie lette con `asticella.serie_nuove()`; funzione `quota` della 205 per Bitcoin. Prove dalla 184 tagliate al 2024 subito dopo la lettura.

### Varianti provate
Una per coppia base-candidata: 269 (F5) + 268 (G1) = 537 righe, più la riga «avvio_2» e 13 righe di un primo avvio interrotto per un id non valido (errore corretto; le righe non si cancellano). Registro: `research/trials/duecentoventiquattresima.csv` (551 righe di dati). Nessuna variante nuova al conto (regole, sezione «Conto delle prove»).

### Risultati
Basi sulla scelta (208 settimane) e sulla conferma:
| | rendimento composto | discesa | Sharpe |
|---|---|---|---|
| F5 sola, scelta | +1011% | -31,0% | 2,09 |
| F5 + 20% Bitcoin (205 A), scelta | +775% | -16,4% | 2,25 |
| F5 sola, conferma (93 sett.) | +91,5% | -20,9% | 1,53 |
| F5 + 20% Bitcoin, conferma | +64,9% | -17,7% | 1,34 |
| G1 sola, scelta | +636% | -28,8% | 1,84 |
| G1 + 20% Bitcoin, scelta | +535% | -16,8% | 1,95 |
| G1 sola, conferma (91 sett.) | +144,0% | -17,9% | 2,42 |
| G1 + 20% Bitcoin, conferma | +101,6% | -17,4% | 2,10 |

Quante candidate valutate passano ogni criterio (F5 / G1): Sharpe +0,10: 24 / 26; discesa: 175 / 161; anni negativi: 193 / 150; meglio del riferimento con Bitcoin: **1 / 5**; contro il caso: 29 / 21. Il criterio che taglia di più è il quarto.
Tabelle intere (tutte le candidate, correlazione, cinque criteri, conferma): `risultati_duecentoventiquattresima/tabella_F5.csv` e `tabella_G1.csv`.

Quelle che passano la scelta (miscela 80/20):
| base | candidata | Sharpe miscela (base) | discesa miscela (base) | caso: vero / 95° | conferma |
|---|---|---|---|---|---|
| F5 | 149 BNBUSDT 1d B | 2,31 (2,09) | -15,5% (-31,0%) | 0,226 / 0,119 | **no**: composto +65,5% contro +91,5% della base; Sharpe 1,28 contro 1,34 del riferimento Bitcoin (discesa -18,7% contro -20,9%: meglio) |
| G1 | 207 A | 1,99 (1,84) | -15,4% (-28,8%) | 0,156 / 0,122 | conferma da fare (prova dalla 184, periodo chiuso non aperto) |
| G1 | 149 BNBUSDT 1d B | 1,99 (1,84) | -16,2% (-28,8%) | 0,156 / 0,134 | **no**: composto +103,8% contro +144,0%; Sharpe 2,00 contro 2,10 |

Portafoglio delle compagne e scambio per trimestre: non calcolati (zero compagne passano scelta e conferma). Il costo medio non c'è: sono miscele di serie già nette, senza costo di ribilancio (G1: il riferimento ha 0,05% sullo spostamento).
Le miscele che passano la scelta sono in `miscela_F5_149_BNBUSDT_1d_B.csv.gz`, `miscela_G1_207_A.csv.gz`, `miscela_G1_149_BNBUSDT_1d_B.csv.gz` (colonna `netto`, indice in giorni, solo fino al 23 dicembre 2024).

### Variante migliore e sensibilità
Per F5 sola la miglior per Sharpe di miscela è 149 BNBUSDT 1d A (2,49) ma non batte il riferimento Bitcoin (discesa/Sharpe: fallisce il criterio 4). Quasi-passanti (4 criteri su 5, manca solo il quarto): F5: 149 BNBUSDT 1d A, 207 B, 207 A, 149 BTCUSDT 1d A, 184 A, 181 A; G1: 114 KP e 181 A (il quarto) più 219 B, 123 RRB e 207 B (manca il quinto, il caso). La 70/30 non è stata calcolata: nessuna passa tutto. Le vicine (149 BNB 1d A e B) non sono indipendenti: stessa prova.

### Anomalie
* `serie_nuove()` restituisce la serie «217 A» (prova dalla 184) con righe oltre il 31 dicembre 2024: tagliata subito, non usata né stampata. Va segnalato alla sessione principale.
* La F5 della 24 non è la F5 della 186 usata nella 205 A (differenza massima 0,079 in una settimana): ricalcolando il riferimento con la F5 della 24 nessun esito del criterio 4 cambia (colonna `scelta_cambia_con_rif_ricalcolato`, tutta falsa).
* La conferma della 149 BNB 1d B per entrambe le basi è su 91-93 settimane, non su tutte quelle della base.
* Nessun errore di motore o di dati trovato. 22 serie fuori per meno di 150 settimane o senza varianza.

### Varianti non previste che proporrei (non eseguite)
* Un criterio di conferma più morbido (per esempio non richiedere il composto della base ma solo Sharpe e discesa) cambierebbe il responso della 149 BNB 1d B: è una scelta del proprietario, non la faccio.
* Il portafoglio delle compagne con le sole passanti della scelta (informativo, senza conferma) sulla scelta: F5 una sola, G1 due.

### Domande aperte
1. Per le candidate delle prove dalla 184 (qui 207 A per G1): si apre il periodo chiuso per la conferma? Lo decide la sessione principale dopo la revisione.
2. Lettura scelta sulla conferma: finestra fino all'ultima settimana comune a base e candidata (non zeri dopo la fine della candidata). Se si vuole «mancante = 0» anche in conferma, i numeri cambiano per le candidate che finiscono prima della base: la 149 BNB 1d B finisce prima? (la sua finestra è 93 e 91 settimane, uguale alla base per F5 e G1: nessun effetto qui).
3. Il riferimento di F5 nella conferma usa la F5 della 24 (non la 186, il cui dopo-2024 è nel file `vault_` che non si legge).
4. `serie_nuove()` con «217 A» oltre il 2024: è un errore di taglio del mazzo?

Percorsi: `/home/user/agentic_trading_system/research/programma7/RISULTATI_DUECENTOVENTIQUATTRESIMA.md`, `.../duecentoventiquattresima.py`, `.../risultati_duecentoventiquattresima/`, `/home/user/agentic_trading_system/research/trials/duecentoventiquattresima.csv`.
