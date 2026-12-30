# Prova 328 — La rete sopra le vendute (idea 369): comprare a scatto le monete che F5 vende

Scritta il 30 dicembre 2026, prima di ogni calcolo di rendimento. Metodo e costi: `programma7/METODO_PROVE.md`.

## Perché
Chi è venduto su una moneta che strappa verso l'alto deve ricomprare (stop e chiusure forzate): quegli acquisti obbligati allungano lo strappo. F5 vende proprio le monete con il funding più alto. La settimana brutta tipica (dato della base, 2021-2024) è quella in cui poche di queste esplodono. Un ordine di acquisto a scatto messo sopra di loro entra solo quando l'esplosione è cominciata e nelle altre settimane in gran parte non fa niente.
Parenti: prove 306 e 319 (ordini a scatto), 156 (uscita dal lato venduto dopo una fiammata). Domanda diversa: ordini solo sulla lista venduta di F5, conto a sé, durata la settimana di F5.

## Dati
Pannello di sviluppo giornaliero (`research/src/vault.py`, `pannello_sviluppo`) e candele di un'ora (`ore_sviluppo`), funding vero. Nessuno scarico nuovo. Periodo: 1° gennaio 2021 - 31 dicembre 2024.

## Universo e liste
Ogni lunedì alle 00:00 UTC, le stesse due liste (comprate e vendute) che F5 decide quel lunedì, prese dal codice di F5 usato come base (stesso universo, stesse esclusioni). F5 è qui una regola, non un risultato.

## Segnale e ordini
Per ogni moneta, `k` = mediana di (massimo / minimo − 1) dei 30 giorni chiusi prima del lunedì. `P` = apertura del lunedì.
* **Acquisto a scatto** su ogni moneta della lista venduta: livello `P × (1 + m × k)`, valido dal lunedì 01:00 (l'ora 00:00 serve a mettere gli ordini) fino alle 23:00 di domenica. Una sola entrata per moneta e settimana.
* **Stop**: `livello × (1 − k)`. Perché `k`: se restituisce un'intera giornata normale, lo strappo è finito.
* **Uscita a tempo**: apertura delle 00:00 del lunedì dopo.

## Varianti (tre)
| | m | ordini |
|---|---|---|
| A | 3 | solo acquisto sulle vendute di F5 |
| B | 2 | solo acquisto sulle vendute di F5 |
| C | 3 | A, più la vendita a scatto speculare sulle comprate di F5 (livello `P × (1 − 3k)`, stop `livello × (1 + k)`) |

Perché: 3 giornate normali in salita sono una cosa fuori dal comune; 2 entra prima e costa più falsi allarmi; C guarda l'altro tipo di settimana brutta (crollo, le comprate perdono). I numeri non sono stati scelti su rendimenti.

## Esecuzione
Candele di un'ora. Entrata: se il massimo dell'ora supera il livello, riempimento al peggiore fra livello e apertura dell'ora, a mercato (0,05% + scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Stop a mercato con gli stessi costi, al peggiore fra stop e apertura. Nell'ora di entrata, se il minimo tocca anche lo stop, lo stop si considera preso (caso peggiore). Vendite speculari allo stesso modo.
Ora mancante: non si riempie niente; una posizione aperta esce alla prima apertura disponibile. Moneta rimossa: ultimo prezzo.

## Conto
1.000 USDT, 50 USDT di valore per entrata, al massimo 20 posizioni aperte insieme (1.000 in tutto, leva 1). Minimo di Binance rispettato (se il minimo della moneta supera la taglia, si salta e si conta). Se scattano in tanti: in ordine di ora; nella stessa ora prima il funding più alto in valore assoluto; gli altri si saltano e si contano. In un crollo A e B non aprono quasi niente e gli aperti escono allo stop; un salto sotto lo stop si paga all'apertura dell'ora.

## Controlli scritti prima (non sono varianti)
1. **Riferimento**: la A con gli stessi ordini sulla lista **comprata** di F5. Se rende quanto o più della A, il motivo (chi è venduto è costretto a ricomprare sulle monete affollate) non regge.
2. **Ritardo**: la A con entrata all'apertura dell'ora dopo lo sfondamento.
3. Rendimento medio settimanale della strategia in tre gruppi di settimane: F5 sotto −5%; F5 fra −5% e 0; F5 da 0 in su. Se nel primo gruppo non guadagna, il motivo dichiarato non regge.

## Casi (contati con liste approssimate: 50 e 50 per funding dei 7 giorni fra le 100 più scambiate)
Sfondamenti al rialzo per anno (2021, 2022, 2023, 2024): con m=3: 390, 220, 429, 360; con m=2: 751, 542, 777, 703. Al ribasso sulle comprate con m=3: 211, 291, 216, 344. Il tetto di 20 posizioni ne salterà una parte nelle settimane affollate.

## Esame e consegna
Esame da sola: `asticella.esame(...)["in_vigore"]`, per variante. **Esame come compagna** (15 dicembre): 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `programma7/trecentocinquesima.py`, basi lette come in `programma7/trecentodiciottesima.py`. Consegna: tutto il punto 4 di `METODO_PROVE.md`, per variante e per anno, i tre controlli, gli ordini saltati.

## Limite dichiarato
L'idea è disegnata sapendo quando F5 perde nel 2021-2024: su quegli anni l'esame come compagna è generoso per costruzione. La prova pulita è il 2025-2026.

## Il periodo chiuso (scritto ora dalla sessione principale, prima di ogni calcolo)
Si apre solo se una variante passa come compagna di almeno una base (o da sola) e il revisore dà PASS, con lo stesso codice, una volta sola. Variante e base: se più di una passa, quella con il guadagno di Sharpe più alto nello sviluppo, scritta prima di aprire. Sul 2025-2026 passa se la miscela 80/20 ha netto positivo, batte in Sharpe sia la base da
sola sia la base + 20% Bitcoin, ha una discesa non peggiore della base **e** la strategia da sola guadagna in media nelle settimane in cui F5 perde più del 5%. Solo allora il paper.

## Come si leggono i tre gruppi di settimane
F5 sotto −5%; fra −5% e 0; da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Se nel primo gruppo la strategia non guadagna in media, è un no anche se i cinque criteri passassero.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Liste**: segno di `W5` di `contesto()` del motore della prova 257 (positivo comprate, negativo vendute), con le bande di F5; note alle 00:00 del lunedì. 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024; in mediana 26 monete per lato, non 50.
2. `k`: mediana sui giorni disponibili dei 30, almeno 20. `P`: apertura giornaliera del lunedì. Ordini dalla candela delle 01:00 a quella delle 23:00 di domenica compresa; superamento stretto.
3. **Ordine nell'ora**: uscite del lunedì, poi entrate per valore assoluto del funding dei 7 giorni di F5 (parità: nome). Un posto liberato da uno stop si riusa dall'ora dopo. Nella C i 20 posti sono comuni.
4. **Stop** nell'ora d'entrata: al livello dello stop. Nelle ore dopo: al peggiore fra stop e apertura. Uscite del lunedì e per ore mancanti: a mercato.
5. **Capitale** fisso 1.000, taglia 50; rendimento della settimana = guadagno netto delle sue entrate / 1.000, zero se non scatta niente. Prezzi peggiori: ora per ora, minimo per le comprate e massimo per le vendite.
6. **Minimi**: `risultati_ottantaseiesima/filtri_binance_2026-11-06.json`, parte «vero», quantità arrotondata in giù al passo; per le 64 monete che non ci sono, 5 USDT senza arrotondamento.
7. **Funding**: regolamenti dopo l'ora d'entrata fino a quello dell'uscita compreso, sul valore a quell'ora, tagliati al 2024.
8. **Ore mancanti**: si esce alla prima apertura disponibile; se non c'è, ultima chiusura. Buco del 2022 (backlog P72): pannello com'è; se una variante passa, o manca un solo criterio con una base, si rifà con i giorni pieni prima della revisione.
9. **Ritardo**: entrata all'apertura dell'ora dopo (nessuna se lo sfondamento è alle 23 di domenica); se l'apertura è già sotto lo stop, si entra e si esce lì con i costi.
10. **Riferimento** pari o sopra la A nel netto totale dei quattro anni: si scrive «il motivo non regge» e la prova non va avanti verso il periodo chiuso senza chiedere al proprietario; i cinque criteri si riportano come sono.
11. **Compagna e gruppi**: `compagna` con F5, F5 con la tendenza e G1; base F5 sotto −5% stretto, da −5% a sotto 0, da 0 in su; settimane senza entrate comprese.
12. **Da sola**: solo `in_vigore`. Se passa solo da sola, per il 2025-2026 la base è quella con il guadagno di Sharpe più alto.
13. **Cancello sui conteggi veri** (prima del tetto, 2021 / 2022 / 2023 / 2024, devono tornare uguali): vendute al rialzo A 140 / 121 / 231 / 187, B 303 / 313 / 402 / 356; comprate al ribasso (C) 104 / 162 / 107 / 166; comprate al rialzo (riferimento) 176 / 141 / 243 / 196. Sostituiscono quelli scritti sopra, che erano approssimati.
