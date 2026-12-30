# Prova 329 — L'accensione della marea: risultati (solo sviluppo 2021-2024, 30 dicembre 2026)

### Riepilogo
Nessuna variante passa l'esame da sola e nessuna passa come compagna di F5, F5 con la tendenza o G1. Esito: **no**. Il periodo chiuso non si apre. Tutte e tre hanno netto positivo sui quattro anni e media positiva nelle settimane in cui F5 perde più del 5% (8 settimane con posizione su 21), ma non bastano né il t né i criteri di compagna.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Scala: candele giornaliere, decisione alla chiusura, posizione fino al lunedì. Testo del file di regole (commit debfc27):

> Scritta il 30 dicembre 2026, prima di ogni calcolo di rendimento. Metodo e costi: `programma7/METODO_PROVE.md`.
> 
> ## Perché
> La settimana brutta di F5 (dato della base, 2021-2024) è quella in cui le monete piccole salgono quasi tutte insieme e più del Bitcoin. È una cosa che si vede mentre succede: quante salgono e di quanto battono il Bitcoin. Se la corsa continua per il resto della settimana (chi è venduto ricopre, chi è rimasto fuori rincorre), comprare le piccole contro il Bitcoin solo in quei casi guadagna quando F5 perde.
> Parenti: prove 127 (rotazione fra altcoin e Bitcoin), idea 101, idea 305 (spinta di ampiezza). Domanda diversa: segnale dentro la settimana di F5, posizione solo fino al lunedì dopo.
> 
> ## Dati
> Pannello di sviluppo giornaliero (`research/src/vault.py`, `pannello_sviluppo`), funding vero. Nessuno scarico nuovo. Periodo 2021-2024.
> 
> ## Universo
> Ogni lunedì, le 100 monete più scambiate (media del volume in USDT dei 30 giorni chiusi), con 30 giorni di storia, senza le non monete e senza il Bitcoin. Fisso per la settimana.
> 
> ## Segnale
> Alla chiusura di martedì, mercoledì, giovedì e venerdì (chiusure dei giorni martedì-venerdì): 
> * almeno il **75%** delle monete ha la chiusura sopra l'apertura di lunedì, **e**
> * il rendimento mediano dall'apertura di lunedì supera quello del Bitcoin di almeno **2 punti**.
> 
> Perché: tre su quattro è «quasi tutte»; 2 punti è uno scarto visibile oltre il rumore fra mediana e Bitcoin. Vale solo il primo giorno della settimana che soddisfa le due condizioni.
> 
> ## Posizione e varianti (tre)
> Entrata all'apertura del giorno dopo il segnale (00:00 UTC), uscita all'apertura del lunedì dopo. Comprate in parti uguali, venduto il Bitcoin per lo stesso valore.
> * **A**: le 20 monete con la somma del funding degli ultimi 7 giorni chiusi più alta (dove stanno gli affollati).
> * **B**: le 20 salite di più dall'apertura di lunedì alla chiusura del segnale (chi guida).
> * **C**: tutte le 100 (dice se serve scegliere).
> 
> ## Esecuzione e conto
> Ordini a mercato (0,05% + scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Conto 1.000 USDT: 1.000 comprati e 1.000 di Bitcoin venduto (A e B 50 USDT a moneta; C 10 USDT). Minimi di Binance rispettati (moneta sotto il minimo: si salta, si conta, e la vendita di Bitcoin si riduce uguale). Nessuno stop di prezzo: la posizione è coperta e dura al massimo 5 giorni; si riporta la perdita peggiore dentro la settimana con i massimi e minimi (caso in cui le piccole crollano e il Bitcoin no). Candela mancante all'uscita: prima apertura disponibile.
> 
> ## Controlli scritti prima
> 1. **Riferimento**: la A aperta ogni settimana il giovedì alle 00:00 senza condizione. Se rende quanto la A a settimana, il riconoscimento non serve.
> 2. **Ritardo**: la A con entrata un giorno dopo (venerdì-sabato al più tardi).
> 3. Rendimento medio settimanale in tre gruppi: F5 sotto −5%; fra −5% e 0; da 0 in su.
> 
> ## Casi (settimane con segnale)
> 2021: 19; 2022: 10; 2023: 10; 2024: 13 (con soglia 85%: 13, 8, 7, 11; la soglia resta 75%).
> 
> ## Esame e consegna
> Come la prova 328: esame da sola in vigore e **come compagna** (80/20, basi F5, F5 con la tendenza e G1, `compagna` di `trecentocinquesima.py`, basi come in `trecentodiciottesima.py`); punto 4 di `METODO_PROVE.md` per variante e per anno; i tre controlli.
> 
> ## Limite dichiarato
> La condizione è disegnata sapendo quando F5 perde nel 2021-2024; la prova pulita è il 2025-2026. Con 10-19 casi l'anno il t da 3 è difficile.
> 
> ## Il periodo chiuso (scritto ora dalla sessione principale, prima di ogni calcolo)
> Si apre solo se una variante passa come compagna di almeno una base (o da sola) e il revisore dà PASS, con lo stesso codice, una volta sola. Variante e base: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo, scritta prima di aprire. Sul 2025-2026 passa se la miscela 80/20 ha netto positivo, batte in Sharpe sia la base da
> sola sia la base + 20% Bitcoin, ha una discesa non peggiore della base **e** la strategia da sola guadagna in media nelle settimane in cui F5 perde più del 5%. Solo allora il paper.
> 
> ## Come si leggono i tre gruppi di settimane
> F5 sotto −5%; fra −5% e 0; da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, è un no anche se i cinque criteri passassero.
> 
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Cancello: settimane con segnale 19 / 10 / 10 / 13 (tornano).
> 
> 1. **Volume**: media dei 30 giorni prima del lunedì, tutti con volume sopra zero. Il buco del 2022 resta (86-88 monete dal 28 febbraio al 2 maggio); a inizio 2021 si prendono quelle che ci sono (da 75). Se una variante passa, o manca un solo criterio con una base, si rifà con i giorni riempiti prima della revisione (backlog P72).
> 2. **Segnale**: 75% con chiusura strettamente sopra l'apertura di lunedì; percentuale e mediana sulle stesse monete con candela e volume quel giorno; scarto dal Bitcoin da 2 punti compresi in su. Tutto si decide alla chiusura del giorno `s`; funding di A = somma dei giorni da `s-6` a `s`.
> 3. **Parità** al 20° posto (in A in 9 settimane su 52): prima il volume medio più alto, anche in B. Si riporta.
> 4. **Minimi** di Binance del listino in casa (5 USDT dove manca), senza arrotondare al passo di quantità. In C Ethereum (minimo 20) si salta sempre: conseguenza della regola, si conta.
> 5. **Conto**: minimi sempre su 1.000 USDT; rendimento = guadagno / 1.000, composto settimana per settimana; settimane senza segnale a zero; 208 settimane, ultima uscita il 30 dicembre 2024.
> 6. **Uscita** all'apertura di lunedì; se manca, la prima dopo; moneta finita: ultima chiusura. Senza candela all'entrata si salta e il Bitcoin si riduce.
> 7. **Funding**: regolamenti dal giorno d'entrata alla domenica, compreso quello di lunedì 00:00 ed escluso quello d'entrata, su tutte e due le gambe.
> 8. **Perdita dentro la settimana**: ogni giorno, minimi delle monete e massimo del Bitcoin insieme (prudente), con spese e funding.
> 9. **Riferimento del giovedì**: 208 settimane, entrata giovedì 00:00, funding dei 7 giorni fino a mercoledì; confronto sulla media per settimana aperta: se il riferimento è pari o sopra, il riconoscimento non serve.
> 10. **Ritardo**: un giorno dopo per tutti; il segnale di venerdì entra domenica (il «venerdì-sabato al più tardi» del testo è superato).
> 11. **Tre gruppi**: F5 sotto −5% stretto; da −5% compreso a 0 escluso; da 0 in su. Media sulle settimane con segnale e, accanto, su tutte quelle del gruppo.

### Implementazione (file, commit)
`research/programma7/trecentoventinovesima.py` (non ancora committato; nel registro c'è il commit di partenza). Dati solo da `vault.pannello_sviluppo` (ultimo giorno d'uscita 30 dicembre 2024). Cancello superato: settimane con segnale 19 / 10 / 10 / 13. Una settimana di C per volta è stata ricalcolata a parte su tutte le 52: scarto nullo. `tests/test_vault.py` e `tests/test_prove_indipendenti.py`: 54 passati. Il caso nella funzione della compagna usa il suo seme fisso (305).

### Varianti provate (numero totale, elenco, percorso del registro)
Tre (A, B, C), in `research/trials/trecentoventinovesima.csv`. I due controlli (riferimento del giovedì, ritardo di un giorno) non sono varianti e stanno in `risultati_trecentoventinovesima/misure.json`.

### Risultati (per variante)
| variante | periodo | netto composto | lordo (somma) | spese | funding | settimane aperte | monete comprate | quota vinte | vincita media | perdita media | settimana peggiore | peggio dentro la settimana |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | +26.5% | +39.7% | 5.0% | -8.3% | 19 | 378 | 58% | +4.6% | -3.1% | -7.5% | -36.0% |
| A | 2022 | +0.6% | +3.9% | 2.6% | +0.1% | 10 | 200 | 60% | +2.6% | -3.6% | -6.2% | -13.8% |
| A | 2023 | -12.2% | -9.5% | 2.6% | -0.6% | 10 | 200 | 20% | +1.6% | -2.0% | -4.5% | -23.6% |
| A | 2024 | +16.1% | +21.1% | 3.4% | -1.6% | 13 | 260 | 62% | +3.9% | -3.0% | -6.4% | -12.9% |
| A | tutto | +29.7% | +55.1% | 13.6% | -10.5% | 52 | 1038 | 52% | +3.7% | -2.8% | -7.5% | -36.0% |
| B | 2021 | +70.5% | +66.4% | 4.9% | -3.5% | 19 | 373 | 79% | +5.5% | -6.0% | -9.4% | -31.2% |
| B | 2022 | -6.8% | -4.6% | 2.5% | +0.7% | 10 | 197 | 40% | +2.5% | -2.7% | -6.0% | -13.1% |
| B | 2023 | +2.8% | +5.3% | 2.6% | +1.3% | 10 | 200 | 40% | +6.1% | -3.4% | -6.4% | -23.6% |
| B | 2024 | +8.3% | +11.6% | 3.4% | +0.9% | 13 | 259 | 62% | +3.4% | -3.6% | -6.8% | -13.3% |
| B | tutto | +76.9% | +78.7% | 13.5% | -0.6% | 52 | 1029 | 60% | +4.6% | -3.8% | -9.4% | -31.2% |
| C | 2021 | +53.0% | +51.8% | 4.0% | -3.3% | 19 | 1527 | 68% | +4.6% | -2.6% | -5.8% | -23.3% |
| C | 2022 | +3.2% | +5.3% | 2.2% | +0.5% | 10 | 872 | 70% | +1.9% | -3.2% | -5.1% | -10.9% |
| C | 2023 | -4.5% | -2.1% | 2.4% | +0.4% | 10 | 931 | 30% | +3.5% | -2.1% | -4.4% | -21.1% |
| C | 2024 | +15.9% | +18.7% | 3.1% | -0.0% | 13 | 1199 | 54% | +3.7% | -1.7% | -4.5% | -11.7% |
| C | tutto | +74.9% | +73.7% | 11.9% | -2.4% | 52 | 4529 | 58% | +3.7% | -2.3% | -5.8% | -23.3% |

Lordo, spese e funding sono somme di frazioni del conto da 1.000 USDT. Durata media 3,9 giorni. Tutte le uscite a tempo (lunedì); nessuna «prima apertura dopo» né «ultima chiusura».

| variante | discesa (a settimane) | discesa ai prezzi peggiori | netto senza le 5 settimane migliori | Sharpe (52 settimane) | t robusto | probabilità che non sia fortuna | esame da sola |
|---|---|---|---|---|---|---|---|
| A | -18.6% | -37.8% | -19.2% | 0.48 | 1.01 | 0.862 | NON PROMETTENTE: anni non positivi 2023; t robusto 1.01 sotto 3 |
| B | -18.8% | -38.0% | +3.0% | 0.82 | 1.69 | 0.965 | NON PROMETTENTE: anni non positivi 2022; t robusto 1.69 sotto 3 |
| C | -13.8% | -32.0% | +25.1% | 1.11 | 2.38 | 0.995 | NON PROMETTENTE: anni non positivi 2023; t robusto 2.38 sotto 3 |

Perdite peggiori (cinque settimane):
- A: 2021-02-01 -7.5%, 2024-12-23 -6.4%, 2022-10-31 -6.2%, 2021-08-02 -4.8%, 2022-02-14 -4.8%
- B: 2021-12-06 -9.4%, 2021-08-02 -8.8%, 2024-12-23 -6.8%, 2023-04-03 -6.4%, 2022-10-31 -6.0%
- C: 2021-08-02 -5.8%, 2021-12-06 -5.6%, 2022-10-31 -5.1%, 2024-12-23 -4.5%, 2023-02-06 -4.4%

**Settimane di F5 in tre gruppi** (media per settimana con posizione; fra parentesi media su tutte le settimane del gruppo)

| serie | F5 sotto −5% (21) | F5 fra −5% e 0 (57) | F5 da 0 in su (130) |
|---|---|---|---|
| A | +4.54% (+1.73%; 8 settimane) | -0.15% (-0.04%; 14 settimane) | -0.10% (-0.02%; 30 settimane) |
| B | +3.58% (+1.36%; 8 settimane) | -1.76% (-0.43%; 14 settimane) | +2.02% (+0.47%; 30 settimane) |
| C | +3.31% (+1.26%; 8 settimane) | -0.28% (-0.07%; 14 settimane) | +1.23% (+0.28%; 30 settimane) |
| giovedì sempre | +5.05% (+5.05%; 21 settimane) | +0.01% (+0.01%; 57 settimane) | -0.52% (-0.52%; 130 settimane) |
| A in ritardo | +2.35% (+0.90%; 8 settimane) | +0.10% (+0.03%; 14 settimane) | +0.01% (+0.00%; 30 settimane) |

Primo gruppo per anno (settimane con posizione, media): A: 2021 3 +7.79%, 2022 1 -6.23%, 2023 1 -0.14%, 2024 3 +6.45%; B: 2021 3 +6.74%, 2022 1 -6.01%, 2023 1 +5.75%, 2024 3 +2.89%; C: 2021 3 +7.28%, 2022 1 -5.06%, 2023 1 +2.20%, 2024 3 +2.49%.

**Come compagna** (80/20; criteri: a Sharpe +0,10; b discesa non peggiore; c anni negativi non di più; d meglio di base + 20% Bitcoin; e contro il caso)

| variante | base | a | b | c | d | e | Sharpe base → miscela (base + Bitcoin) | discesa base → miscela (base + Bitcoin) | correlazione | esito |
|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | no | sì | sì | no | no | 2.04 → 2.09 (2.20) | -40.5% → -31.9% (-26.1%) | -0.09 | no |
| A | F5T | no | sì | sì | no | sì | 2.19 → 2.24 (2.32) | -33.7% → -25.1% (-21.8%) | -0.14 | no |
| A | G1 | no | sì | sì | no | no | 1.79 → 1.84 (1.93) | -43.8% → -35.4% (-28.3%) | -0.07 | no |
| B | F5 | no | sì | sì | no | no | 2.04 → 2.09 (2.20) | -40.5% → -31.5% (-26.1%) | +0.11 | no |
| B | F5T | no | sì | sì | no | no | 2.19 → 2.24 (2.32) | -33.7% → -27.8% (-21.8%) | +0.04 | no |
| B | G1 | no | sì | sì | no | no | 1.79 → 1.84 (1.93) | -43.8% → -35.0% (-28.3%) | +0.18 | no |
| C | F5 | no | sì | sì | no | no | 2.04 → 2.11 (2.20) | -40.5% → -32.0% (-26.1%) | +0.02 | no |
| C | F5T | no | sì | sì | no | no | 2.19 → 2.25 (2.32) | -33.7% → -26.4% (-21.8%) | -0.08 | no |
| C | G1 | no | sì | sì | no | no | 1.79 → 1.86 (1.93) | -43.8% → -35.5% (-28.3%) | +0.09 | no |

**Controlli scritti prima**
1. Riferimento del giovedì: media per settimana aperta +0.19% contro +0.60% della A. È sotto: per la regola il riconoscimento serve. Netto +7.9%, discesa -51.5%, per anno +51.4%, -21.4%, +9.9%, -17.5%.
2. Ritardo di un giorno: media per settimana aperta +0.40%, netto +19.1%, discesa -12.5%, per anno +11.5%, +2.2%, -6.2%, +11.4%.
3. Tre gruppi: tabella sopra.

### Variante migliore e sua sensibilità alle varianti vicine
C (tutte le 100) ha Sharpe, t e discesa migliori: scegliere le monete (A o B) non aggiunge. B ha il netto composto più alto ma quasi tutto nel 2021. A senza le 5 settimane migliori va in perdita. Nel 2021 tutte guadagnano molto; dal 2022 al 2024 i risultati sono piccoli o negativi.

### Anomalie e possibili errori di motore o dati
- A: monete saltate per i minimi 2, senza candela all'entrata 0, comprato medio 998 USDT, parità al 20° posto 9 settimane, settimane aperte con meno di 100 monete 10.
- B: monete saltate per i minimi 10, senza candela all'entrata 1, comprato medio 989 USDT, parità al 20° posto 0 settimane, settimane aperte con meno di 100 monete 10.
- C: monete saltate per i minimi 509, senza candela all'entrata 4, comprato medio 871 USDT, parità al 20° posto 0 settimane, settimane aperte con meno di 100 monete 10.
- In C comprato medio 871 USDT e non 1.000: oltre a Ethereum, LTC, LINK, BCH ed ETC (minimo 20 USDT) si saltano monete per la quantità minima di oggi applicata ai prezzi di allora (per esempio AVAX 50 volte). Conseguenza letterale della regola.
- Perdita dentro la settimana fino a −36% (A, settimana del 12 aprile 2021): è il crollo di domenica 18 aprile 2021, minimi medi delle monete comprate −40% contro Bitcoin al massimo di giornata a −4%; in chiusura la settimana finisce a −2,9%. La misura è prudente (minimi e massimo non contemporanei).
- Nessun errore di motore o dati trovato. Il buco del 2022 resta; nessuna variante passa e a nessuna manca un solo criterio, quindi non si rifà con i giorni riempiti.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna che cambi l'esito. Limite dichiarato nelle regole: la condizione è disegnata sapendo quando F5 perde nel 2021-2024.

### Letture delle regole scelte
Gli undici punti di «Chiuso prima del calcolo» (citati sopra). In più, non scritti lì: con meno di 100 monete C compra 10 USDT per moneta disponibile (il comprato scende); A e B non sostituiscono una moneta saltata; una candela a volume zero conta come mancante; il funding di un giorno è tasso × apertura / prezzo d'entrata; la perdita peggiore di una settimana non è mai migliore del risultato finale; la discesa è a settimane.
