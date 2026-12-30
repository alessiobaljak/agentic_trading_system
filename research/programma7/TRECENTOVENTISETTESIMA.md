# Prova 327 (idea 361): il letargo che si rompe

Scritta il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Strategia cercata come compagna di F5.

## Perché
Dopo giorni di movimento stretto gli stop e le vendite allo scoperto si ammassano appena fuori dall'intervallo, e i movimenti larghi nascono spesso da lì. Si compra solo se il prezzo esce verso l'alto: è un modo poco costoso di tenere la coda destra di tante monete. Perde dall'altra parte chi vende la rottura contando sul ritorno nell'intervallo.
Fonti: Toby Crabel, «Day Trading with Short Term Price Patterns and Opening Range Breakout», 1990 (contrazione e poi espansione, «NR7»); John Bollinger, «Bollinger on Bollinger Bands», 2001 (la «strettoia»); video visto solo per titolo, senza regole usabili: «Bollinger Band Squeeze Breakout Strategy! [Backtested]», https://www.youtube.com/watch?v=G6MVccESQqM.
Parenti (solo nomi): 46 (gli indicatori pronti di TradingView), 34, 180, 182, 341, e le prove 306, 310. Domanda diversa: la rottura **solo dopo un periodo insolitamente fermo** per quella moneta, su molte monete insieme.

## Dati e universo
* `research/src/vault.py`: `pannello_sviluppo()` e `ore_sviluppo(simbolo)`. Calcolo 2021-2024 (2020 solo per le finestre). 2025-2026 chiuso.
* Universo del giorno d: fuori `non_monete` e BTCUSDT; le 100 con la media di `quote_volume` più alta nei giorni d−30..d−1, fra quelle con almeno 188 chiusure fino a d−1.

## Segnale ed esecuzione
* Ampiezza di una finestra di 7 giorni = massimo più alto diviso minimo più basso, meno 1.
* **In letargo** al giorno d: l'ampiezza dei giorni d−7..d−1 è più piccola di almeno l'80% delle ampiezze delle 180 finestre che finiscono nei giorni da d−181 a d−2 (almeno 90 finestre valide).
* Alle 00:00 UTC del giorno d, per ogni moneta in letargo non in portafoglio e non uscita negli ultimi 7 giorni: ordine d'acquisto a scatto al massimo più alto dei giorni d−n..d−1. Vale solo il giorno d.
* Scatta nella prima ora in cui il massimo **supera** il livello; prezzo = il più alto fra livello e apertura dell'ora, a mercato.
* **Stop**: M − 2 × A (A = media delle escursioni vere dei 14 giorni fino a d−1, fissa; M = il più alto fra entrata e chiusure giornaliere successive; cambia solo alle 00:00), a mercato sui minimi orari; se l'ora apre sotto, al prezzo d'apertura; se nella candela d'entrata il minimo è sotto lo stop, si esce allo stop.
* **Uscita a tempo**: apertura delle 00:00 del giorno d+14.
* Misura: 10% del conto per posizione, al massimo 10; nella stessa ora entra prima chi ha il volume medio di 30 giorni più alto; piene le 10, gli altri ordini si annullano.
* Perché questi numeri: 7 giorni come la settimana (e l'«NR7»); il quinto più fermo dei sei mesi è la «strettoia»; 14 giorni perché un'uscita dal letargo ha bisogno di più tempo di un giorno di foga; 2 escursioni medie è lo stop classico delle rotture.

## Varianti (tre, tutte riportate)
* **A**: livello a 7 giorni.
* **B**: livello a 20 giorni.
* **C**: come A, con una vendita di BTCUSDT di pari valore per ogni posizione.

## Costi, conto, casi limite
* 0,05% a mercato; scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero (con la quota di `funding_stimato`).
* Conto 1.000 USDT; minimi di Binance (se manca il minimo per moneta: 100 su BTC, 20 su ETH, 5 sulle altre): ordine saltato e contato; copertura sotto il minimo arrotondata al minimo e riportata.
* Tutti insieme: al massimo 100% comprato (più 100% di BTC venduto in C). Crollo: stop al prezzo d'apertura se c'è un salto; si riportano la settimana peggiore e la perdita con il 2% di scarto sugli stop.
* Candele mancanti (26-28 febbraio e 1-2 aprile 2022): niente entrate, e la finestra che le contiene non è valida; posizioni all'ultimo prezzo, uscita al primo disponibile. Moneta che finisce: ultima chiusura.

## Controlli scritti prima
1. **Ritardo di un'ora**: entrata all'apertura dell'ora dopo lo scatto.
2. **Il motivo**: stesse regole A sulle monete **non** ferme (ampiezza più grande di almeno l'80% delle proprie finestre). Se rendono quanto o più, il letargo non c'entra.
3. **Contro F5**: media settimanale nelle settimane in cui F5 perde più del 5%, meno del 5%, e nelle altre; correlazione con F5. Senza media positiva nelle settimane brutte il motivo non regge.
4. **Casi**: prima dei rendimenti, contare per anno e variante entrate e settimane con entrate e scriverli in fondo a questo file (non ancora contati). Sotto 30 entrate in un anno: «materia prima scarsa».

## Esame
* **Come compagna**: 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`, criteri senza modifiche.
* **Da sola**: `asticella.esame(...)["candidate"][nome]["in_vigore"]`, riportato comunque.
* **Periodo chiuso** (solo dopo esame e revisione, stesso codice): stessa funzione `compagna` sul 2025-2026 e media positiva nelle settimane in cui F5 perde più del 5%. Poi il paper.

## Si consegna
Per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite per tipo, perdite peggiori, conto ai prezzi peggiori, controlli 1-4, esame da sola e come compagna.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **Il periodo chiuso** si legge così: miscela 80/20 con netto positivo, Sharpe sopra la base da sola e sopra la base + 20% Bitcoin, discesa non peggiore della base, e strategia da sola in guadagno in media nelle settimane in cui F5 perde più del 5%. Se passano più varianti o basi, quella con il guadagno di Sharpe più alto nello sviluppo.
* **I tre gruppi**: F5 sotto −5%, fra −5% e 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Senza guadagno medio nel primo gruppo è un no.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Universo**: `non_monete` tolte per nome; prima il filtro delle 188 chiusure finite, poi le 100 (nel 2021 in media 73); volume medio sui giorni presenti; parità per nome; rilanciate come monete distinte; serve la candela del giorno d.
2. **Letargo**: finestra valida con 7 giorni presenti; confronto con le 180 finestre come scritto; in letargo se almeno l'80% delle valide è strettamente più ampio, non ferme se almeno l'80% è strettamente meno ampio.
3. **Livello, stop, uscite, ordine nell'ora, posti, capitale, minimi, copertura della C, funding, buchi, ritardo e scarto del 2%**: come i punti 3-11 di «Chiuso prima del calcolo» della prova 325, con uscita all'apertura di d+14 e priorità al volume medio di 30 giorni più alto.
4. **Serie**: conto dal 1° gennaio 2021, 208 settimane; gruppi con la base F5 come nella 325; media con le settimane a zero.
5. **Riferimento** pari o sopra la A nel netto composto: si scrive «il motivo non regge» e la prova non va verso il periodo chiuso senza chiedere al proprietario; i criteri si riportano come sono.
6. **Buco del 2022 e ore mancanti** (backlog P60 e P72): si calcola con quello che c'è; se una variante passa, o manca un solo criterio con una base, si rifà con i dati pieni prima della revisione.
7. **Cancello** (entrate 2021 / 2022 / 2023 / 2024): A e C 208 / 243 / 222 / 204; B 140 / 145 / 162 / 132; riferimento 229 / 168 / 283 / 289.
