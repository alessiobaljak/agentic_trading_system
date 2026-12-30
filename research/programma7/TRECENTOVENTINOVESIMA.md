# Prova 329 — L'accensione della marea (idea 370): riconoscere a metà settimana che le piccole salgono tutte

Scritta il 30 dicembre 2026, prima di ogni calcolo di rendimento. Metodo e costi: `programma7/METODO_PROVE.md`.

## Perché
La settimana brutta di F5 (dato della base, 2021-2024) è quella in cui le monete piccole salgono quasi tutte insieme e più del Bitcoin. È una cosa che si vede mentre succede: quante salgono e di quanto battono il Bitcoin. Se la corsa continua per il resto della settimana (chi è venduto ricopre, chi è rimasto fuori rincorre), comprare le piccole contro il Bitcoin solo in quei casi guadagna quando F5 perde.
Parenti: prove 127 (rotazione fra altcoin e Bitcoin), idea 101, idea 305 (spinta di ampiezza). Domanda diversa: segnale dentro la settimana di F5, posizione solo fino al lunedì dopo.

## Dati
Pannello di sviluppo giornaliero (`research/src/vault.py`, `pannello_sviluppo`), funding vero. Nessuno scarico nuovo. Periodo 2021-2024.

## Universo
Ogni lunedì, le 100 monete più scambiate (media del volume in USDT dei 30 giorni chiusi), con 30 giorni di storia, senza le non monete e senza il Bitcoin. Fisso per la settimana.

## Segnale
Alla chiusura di martedì, mercoledì, giovedì e venerdì (chiusure dei giorni martedì-venerdì): 
* almeno il **75%** delle monete ha la chiusura sopra l'apertura di lunedì, **e**
* il rendimento mediano dall'apertura di lunedì supera quello del Bitcoin di almeno **2 punti**.

Perché: tre su quattro è «quasi tutte»; 2 punti è uno scarto visibile oltre il rumore fra mediana e Bitcoin. Vale solo il primo giorno della settimana che soddisfa le due condizioni.

## Posizione e varianti (tre)
Entrata all'apertura del giorno dopo il segnale (00:00 UTC), uscita all'apertura del lunedì dopo. Comprate in parti uguali, venduto il Bitcoin per lo stesso valore.
* **A**: le 20 monete con la somma del funding degli ultimi 7 giorni chiusi più alta (dove stanno gli affollati).
* **B**: le 20 salite di più dall'apertura di lunedì alla chiusura del segnale (chi guida).
* **C**: tutte le 100 (dice se serve scegliere).

## Esecuzione e conto
Ordini a mercato (0,05% + scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Conto 1.000 USDT: 1.000 comprati e 1.000 di Bitcoin venduto (A e B 50 USDT a moneta; C 10 USDT). Minimi di Binance rispettati (moneta sotto il minimo: si salta, si conta, e la vendita di Bitcoin si riduce uguale). Nessuno stop di prezzo: la posizione è coperta e dura al massimo 5 giorni; si riporta la perdita peggiore dentro la settimana con i massimi e minimi (caso in cui le piccole crollano e il Bitcoin no). Candela mancante all'uscita: prima apertura disponibile.

## Controlli scritti prima
1. **Riferimento**: la A aperta ogni settimana il giovedì alle 00:00 senza condizione. Se rende quanto la A a settimana, il riconoscimento non serve.
2. **Ritardo**: la A con entrata un giorno dopo (venerdì-sabato al più tardi).
3. Rendimento medio settimanale in tre gruppi: F5 sotto −5%; fra −5% e 0; da 0 in su.

## Casi (settimane con segnale)
2021: 19; 2022: 10; 2023: 10; 2024: 13 (con soglia 85%: 13, 8, 7, 11; la soglia resta 75%).

## Esame e consegna
Come la prova 328: esame da sola in vigore e **come compagna** (80/20, basi F5, F5 con la tendenza e G1, `compagna` di `trecentocinquesima.py`, basi come in `trecentodiciottesima.py`); punto 4 di `METODO_PROVE.md` per variante e per anno; i tre controlli.

## Limite dichiarato
La condizione è disegnata sapendo quando F5 perde nel 2021-2024; la prova pulita è il 2025-2026. Con 10-19 casi l'anno il t da 3 è difficile.

## Il periodo chiuso (scritto ora dalla sessione principale, prima di ogni calcolo)
Si apre solo se una variante passa come compagna di almeno una base (o da sola) e il revisore dà PASS, con lo stesso codice, una volta sola. Variante e base: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo, scritta prima di aprire. Sul 2025-2026 passa se la miscela 80/20 ha netto positivo, batte in Sharpe sia la base da
sola sia la base + 20% Bitcoin, ha una discesa non peggiore della base **e** la strategia da sola guadagna in media nelle settimane in cui F5 perde più del 5%. Solo allora il paper.

## Come si leggono i tre gruppi di settimane
F5 sotto −5%; fra −5% e 0; da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, è un no anche se i cinque criteri passassero.

## Chiuso prima del calcolo
(da compilare dopo la verifica di strategy-researcher)
