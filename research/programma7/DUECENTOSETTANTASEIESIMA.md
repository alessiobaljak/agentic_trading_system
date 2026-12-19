# Prova 276 (OR): G1 deciso a un'altra ora del giorno

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (19 dicembre 2026): «parli di mezzanotte (ora svizzera immagino), hai mai provato in tutte le altre ore se cambia
qualcosa?». G1 decide alle 00:05 UTC (`bot/portafoglio/__init__.py`), cioè alle 01:05 in Svizzera d'inverno e alle 02:05 d'estate. Tutte le
prove di G1 hanno usato le 00:00 UTC, l'ora delle candele giornaliere: **nessuna ha provato un'altra ora**. La voce 6 di
`MIGLIORARE_G1.md` («l'ora della decisione») parlava del funding più fresco (G11), non dell'ora. Il perché per cui un'ora potrebbe essere
meglio: alle 00:00 UTC si chiudono le candele giornaliere e molti ribilanciano (spese e scarti più alti, movimenti di chi copre); i
regolamenti del funding sono alle 00, 08 e 16 UTC; e un ribilancio a un'ora sola dipende dalla fortuna di quell'ora («rebalance timing
luck», Hoffstein, Faber e Braun, Newfound Research 2020): dividere il conto in parti che ribilanciano a ore diverse toglie quel caso.

## Le varianti
* **H0 … H23**: G1 deciso e ribilanciato all'ora `h` UTC (`h` = 0 … 23), giornata da `h` a `h` del giorno dopo. **H0 è G1 di oggi** e fa
  da base;
* **T3**: il conto in tre terzi, che ribilanciano alle 00, 08 e 16 UTC (ognuno è la serie H0, H8 o H16 con un terzo del capitale e il suo
  stop; il conto è la somma);
* **T6**: il conto in sei parti, alle 00, 04, 08, 12, 16 e 20 UTC.
26 varianti.

## Il motore e i dati (per ogni ora `h`)
Copia del motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, punti 1-15 della sua sezione «Chiuso prima del
calcolo»), al 300%, con lo stop del conto vero, senza le regole di uscita della 257; il motore della 257 non si tocca. Per il giorno `d` (dal
4 gennaio 2021 al 29 dicembre 2024, gli stessi 1.456 giorni di `base_G1`) il periodo va dall'ora `d·24 + h` all'ora `d·24 + h + 24`:
* **funding dei 7 giorni** (il segnale di G1): la somma dei tassi dei regolamenti veri (`research/programma6/seconda.py`, `_regolamenti`:
  archivio mensile e interfaccia pubblica) con l'ora di tenuta (`(ts_minuti − 1) // 60`, come `_per_giorno`) nelle 168 ore prima
  dell'inizio del periodo; arrotondata a 12 decimali come `funding_7`;
* **volatilità dei 30 giorni**: dai prezzi alla chiusura dell'ora prima dell'inizio, a passi di 24 ore (30 rendimenti di 24 ore, almeno
  20 validi), come `sigma_30` sulle chiusure giornaliere;
* **universo**: quello del giorno `d` di G1 (`universo_del_giorno`), che si conosce dal lunedì alle 00:00;
* **pesi**: `ventiquattresima.pesi_banda` come G1, ×1,5;
* **prezzi dentro il periodo**: le candele a 1 ora (`vault.ore_sviluppo`), chiusure orarie sull'apertura dell'ora d'inizio, come
  `rapporti_giorno`; una moneta senza candele nel periodo vale 0 per quel periodo e si conta (a H0 resta il ripiego della 257 sul rendimento
  del pannello);
* **funding pagato e incassato**: i regolamenti veri con l'ora di tenuta nel periodo, sui pesi del periodo;
* **spese**: come `cinquantaseiesima.spese_a_limite` con l'ordine limite sull'ora d'inizio del periodo (`d·24 + h`) invece delle 00:00.
**Il periodo chiuso**: dai regolamenti si tengono solo quelli con l'ora prima di `vault.ORA_FINE`; il programma controlla che nessun dato
dopo il 31 dicembre 2024 entri nel calcolo (`vault.controlla_serie` sulle serie consegnate).

**Il controllo del motore**: H0 con i regolamenti veri deve stare entro il 2% del capitale finale di `base_G1` (il pannello stima il
funding di qualche giorno senza dato: la differenza si spiega e si scrive), con gli stop negli stessi giorni.

## Quando passa (sul 2021-2024, contro H0, stesso motore e stessi costi)
Per un'ora sola (H1 … H23):
1. rendimento composto più alto di H0 sul 2021-2024, e più alto in almeno 3 dei 4 anni;
2. la differenza settimana per settimana contro H0 (settimane dei periodi raggruppate per il lunedì del giorno d'inizio) con il t (settimane
   efficaci) **almeno 3** (23 ore provate contro la base: con un t più basso il caso basta);
3. almeno una delle due ore vicine (`h−1`, `h+1`, senza contare H0) fa meglio di H0 con il t almeno 2 (un'ora buona da sola, con le vicine
   peggiori, è fortuna);
4. l'esame in vigore (`research/programma6/asticella.py`, `esame`) con le 26 varianti nel conto, nessun anno negativo.
Per T3 e T6: Sharpe dei giorni più alto di H0, discesa più grande (chiusure orarie) non più profonda, rendimento composto almeno il 95% di
quello di H0, esame e nessun anno negativo.

Si scrive per tutte le 26: rendimento composto, Sharpe, discesa, rendimento di ogni anno, spese annue, funding incassato all'anno e la
differenza contro H0 (media e t); e la curva delle 24 ore (rendimento composto per ora) da mostrare al proprietario.

## Il periodo chiuso
Solo il periodo di sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Una variante che passa va dal revisore; il periodo chiuso si
apre una volta sola, con lo stesso codice.

## Cosa si consegna
`research/programma7/duecentosettantaseiesima.py`, `RISULTATI_DUECENTOSETTANTASEIESIMA.md`, `risultati_duecentosettantaseiesima/` con le serie
dei giorni (`giorni_<variante>.csv.gz`, colonne `rendimento` e `capitale_fine_giorno`; per H1-H23 il giorno è quello d'inizio del periodo) e
`research/trials/duecentosettantaseiesima.csv` (una riga per variante). A schermo al massimo 20 righe.

## Conto delle prove
26 varianti, una famiglia: «l'ora del ribilancio di ogni giorno».

## Chiuso prima del calcolo (verifica di strategy-researcher, 19 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 21 proposte** di `verifica_duecentosettantaseiesima.md`, così come sono scritte lì (quel file fa parte delle
regole), con una correzione e le risposte alle tre domande aperte:
1. **Le monete senza nessuna candela a 1 ora** (99 colonne, 0,3-1,3% del peso di G1) **si tolgono dall'universo a tutte le ore, H0
   compreso**: a un'ora diversa da mezzanotte non si possono prezzare, e un rendimento 0 solo per le altre ore falserebbe il confronto. Il
   controllo del motore si fa su **«H0 con il ripiego»** (le monete dentro, il ripiego della 257 sul pannello): entro il 2% di `base_G1`
   (×17,096) e lo stop lo stesso giorno (19738); se non passa ci si ferma. **La base dei confronti è H0 senza quelle monete**, calcolata come
   tutte le altre ore; si scrivono tutte e due.
2. Il rendimento del periodo si prende dalle candele a 1 ora (chiusura dell'ultima ora sull'apertura dell'ora d'inizio) per tutte le ore,
   H0 compreso.
3. T3 e T6: il valore del conto alle 00:00 UTC è la somma delle parti, con spese e funding vero cumulati fino a quell'ora (proposta
   accettata).
4. Funding dei giorni stimati dal pannello: il valore del pannello diviso 24 su ogni ora di quel giorno; lo stop si valuta senza funding e,
   se scatta, si paga il funding vero fino a quell'ora.
5. Periodo chiuso: matrice oraria dei regolamenti con le sole ore dei giorni di `pannello_sviluppo`, controllo sull'ultima ora usata,
   `vault.controlla_serie` su ogni serie consegnata; candele solo da `ore_sviluppo`.
6. Esame: le 26 serie con i nomi «276 …», H0 compreso; si scrive quante famiglie conta `asticella`.

## Correzione dopo il controllo del motore (19 dicembre 2026, prima di calcolare le varianti)
Il controllo di «H0 con il ripiego» non è passato (17,599 contro 17,096, 2,94% sopra la soglia del 2%; stop lo stesso giorno) per il punto 2
qui sopra: la chiusura dell'ultima ora sull'apertura dell'ora d'inizio non conta il salto fra la chiusura delle 23 e l'apertura dopo, che il
pannello conta (apertura su apertura). Nessuna variante era stata calcolata. **Il punto 2 diventa: il rendimento del periodo è l'apertura
dell'ora `s + 24` sull'apertura dell'ora `s`, per tutte le ore** (come il pannello); dentro il periodo, per lo stop e la discesa, restano le
chiusure orarie, con l'ultima ora (`C[23]`) all'apertura dell'ora `s + 24`. Il controllo resta lo stesso (entro il 2% e stop lo stesso giorno).
