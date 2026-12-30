# Prova 324: in un conto solo le strategie con la tendenza, una per famiglia

Regole scritte il 30 dicembre 2026 da strategy-combiner, **prima di calcolare qualunque conto insieme di questa prova**. Da salvare e mettere nel registro prima del calcolo.

## La domanda
Le strategie del paper con la tendenza, una per famiglia (F5 e G1), messe insieme, arrivano al guadagno della migliore da sola con una discesa più piccola?

## Cosa si sapeva quando sono state scritte (la prova non è vergine)
* **La scelta di quali strategie usare nasce da numeri già visti sul 2021-2024**: le misure da sole (`misure_323.json`) e i risultati della 323 (le versioni senza tendenza tirano giù il conto).
* Da sole, 2021-2024 (l'anno / discesa / Sharpe): F5 tendenza solo sulle comprate (F5TL) 226% / -34% / 2,50; F5 con la tendenza (F5T) 209% / -35% / 2,32; G1 con la tendenza (G1T) 182% / -35% / 2,24. Somiglianza settimanale con G1T circa 0,70.
* **La prova 284 aveva già visto una cosa molto vicina**: miscele a quote fisse di F5, G1 e G11 con la tendenza abbassavano la discesa di 5-10 punti a guadagno quasi pari. Quindi sulla discesa c'è già un indizio forte, e questa prova lo conferma meno di quanto sembri.
  Cosa cambia: solo strategie nel paper (G11 con la tendenza non c'è), dentro c'è anche F5TL (nata dopo), un conto solo con posizioni unite, spese, 1.000 USDT con gli ordini minimi, e i controlli contro il caso.
* Il regista, scrivendo, ha visto per caso anche righe del registro (prova 283) con risultati 2025-2026 di G1 e F5 con la tendenza da sole, e in `docs/state.md` alcune righe del paper di oggi. Nessuna quota né versione ne dipende: quote uguali, G1T in tutte e due.
* Versioni già provate su strategie insieme negli stessi anni: 168 (2), 228 (3), 239 (1), 256 (2), 284 (4), 323 (3) = **15**. Con queste due sono **17**. Più versioni si provano, più la migliore può essere fortuna.

## Le versioni (due, e nessun'altra)
| Versione | Quote | Perché |
|---|---|---|
| **A** | F5TL 50% + G1T 50% | una per famiglia; quote uguali perché non c'è motivo di preferirne una (scegliere dal passato recente e le quote secondo il rischio: prove 228 e 256, no). F5TL è la F5 con la tendenza che ha reso di più |
| **B** | F5T 50% + G1T 50% | la stessa regola del filtro in tutte e due le famiglie (comprate e vendute), e una F5 non scelta perché ha reso di più: dice se la risposta dipende da quella scelta |

* **Nessuna terza versione.** Per «quando usare quale» non c'è un perché forte con dati noti in quel momento: inventarne uno adesso vorrebbe dire cercarlo.
* **Con o senza posizioni unite**: non è una versione. Fra G1T e le due F5 si annulla meno dell'1% delle posizioni. Si usa il conto unico, l'unico che a 1.000 USDT non spezza gli ordini in due.
* **Eventi fuori**: la domanda è sulle strategie con la tendenza.

## Il conto (il motore di `prova_323.py`, senza cambiarlo)
* Un conto da 1.000 USDT, 300%; posizioni sommate moneta per moneta, `0,5 x 1,5 x pesi F5 + 0,5 x 1,5 x pesi G1T`. F5 tiene i pesi del lunedì per la settimana, G1T usa quelli del giorno.
* Uno stop solo a -35% dal massimo, tetto 50% per moneta, ordini limite del motore, funding vero. La somma dei pesi voluti non supera 300%; quello che si annulla non si reinveste.
* **La leva non si può alzare**: 300% è già il limite del conto vero. Se la discesa è più piccola, si dice di quanto, senza scalare.
* **Ordini sotto il minimo** (`filtri_conto_vero.json`), diverso dalla 323 dove partivano tutti: una variazione che a 1.000 USDT vale meno del minimo della moneta **non parte** e la posizione resta quella del giorno prima, mossa dal prezzo. Le chiusure complete partono sempre
  (sono ordini che riducono). Una posizione nuova sotto il minimo non si apre. È una trasformazione giorno per giorno della matrice delle posizioni, con la sola informazione di quel giorno, prima di passarla al motore. La versione con tutti gli ordini eseguiti (come la 323) si riporta soltanto.
  Passi di quantità non simulati.

## I confronti (stessi giorni, stesse spese e funding)
1. **La migliore da sola, F5TL**, in due modi, e i criteri devono valere **contro tutti e due**: (a) la sua serie salvata, come nella 323; (b) F5TL sola passata per lo stesso conto unico, con gli stessi ordini minimi e 1.000 USDT.
2. **Tutte a parti uguali**: le undici del paper a un undicesimo, calcolate come nella 323 (già note: 153% / -25,1% / 2,57).
3. **F5TL portata alla stessa discesa** della versione (leva ridotta, mai oltre 300%). Se la versione scende di più, si scrive.
4. Di servizio, non un criterio: le due versioni con conti separati a 500 e 500 non servono (vedi sopra) e non si calcolano.

## Controlli, prima dei rendimenti
* **Parità**: F5TL, F5T e G1T rifatte da sole col motore con cui sono nate: capitale finale entro l'1% della serie salvata (se serve, come nella 323: stop al minuto, o senza i file orari arrivati dopo). Se non torna, ci si ferma.
* La trasformazione dei minimi, con minimo zero, ridà esattamente le posizioni di partenza (scarto sotto 0,000001).
* Si riporta di quanto F5TL cambia passando dal conto unico (effetto del motore, non della miscela).
* Nessun giorno oltre il 29 dicembre 2024; nessun dato nuovo. Se mancano candele, ci si ferma e si chiede.

## Criteri (tutti, sul 2021-2024; gli stessi della 323)
1. Guadagno annuo **più alto** di F5TL con discesa non peggiore, **oppure** almeno uguale con discesa più piccola di almeno 5 punti (discesa a fine giornata; quella oraria si riporta). **Questa riga è la risposta alla domanda**, qualunque sia l'esito degli altri criteri.
2. Batte le undici a parti uguali: Sharpe più alto e guadagno annuo non più basso.
3. Ogni anno positivo; il criterio 1 resta vero togliendo le 4 settimane di fila in cui il vantaggio su F5TL è più grande.
4. Regge con **un'ora di ritardo** e, separatamente, con **spese doppie** (anche ai confronti): restano veri i criteri 1 e 2 e gli anni positivi. Un giorno di ritardo si riporta soltanto.
5. **Batte il caso**, 200 ripetizioni, seme 0, Sharpe almeno al 95° percentile: stessa regola con il segnale di tendenza mescolato. Per ogni data (lunedì per F5, ogni giorno per G1) e ogni lato, i segni di tendenza si rimescolano fra le monete del paniere di partenza, poi si usano le stesse funzioni
   (`pesi_sm`, e il tetto; in A sulla F5 solo le comprate). Chi estrae a caso paga le stesse spese della versione vera, giorno per giorno.
6. L'esame in vigore (`asticella.esame`: ogni anno positivo, t robusto da 3, probabilità da 0,80).

Passa chi ha tutti i sì. Se passano tutte e due si propone **B** (non è stata scelta guardando chi ha reso di più). Se passa solo A, si scrive che la risposta dipende da quale F5 si prende. Se nessuna passa lo si scrive e si propone la cosa più semplice fra quelle viste, senza ritocchi.
Se passa: backtest-auditor, poi l'apertura.

## Criterio per il 2025-2026 (scritto ora; una versione sola, una volta sola)
Stesso codice, dal 30 dicembre 2024 al 27 dicembre 2026. Passa se: guadagno netto positivo; Sharpe almeno la metà di quello 2021-2024; discesa non oltre 1,5 volte; Sharpe non più basso di quello delle undici a parti uguali **e** di quello di F5TL negli stessi giorni. Si riporta anche se regge il criterio 1.
Le singole strategie quel periodo l'hanno già visto (e in parte il regista, vedi sopra): l'apertura conferma poco. La conferma vera è il conto «insieme» nel paper, accanto alle altre.

## Con 1.000 USDT
La prova riporta per ogni versione: monete al giorno (media e massimo), posizioni sotto il minimo, ordini al giorno voluti e partiti, valore degli ordini non partiti, somma massima dei pesi (voluta e dentro la giornata), moneta più grande.

## Il giorno in cui crolla tutto
* Comprate e vendute per circa 150% ciascuna: se tutto scende uguale l'effetto si annulla quasi; il rischio è la differenza fra le due parti (ogni 10 punti contro valgono circa il 15% del conto; lo stop a -35% arriva a circa 23 punti, e un salto può passare oltre).
* Già visto, da sole: il 30 gennaio 2021 F5 con la tendenza -7% e G1T -11% lo stesso giorno; il 13 febbraio 2021 F5 con la tendenza -16% e G1T -1%.
* La prova riporta i 10 giorni peggiori, il netto massimo, i due colpi istantanei (comprate -30% e vendute -10%, e al contrario comprate -10% e vendute -30%) e i giorni di stop.

## Cosa mi aspetto, detto prima
Una discesa più piccola di almeno 5 punti è probabile. Arrivare al 226% l'anno di F5TL è incerto: G1T da sola rende 44 punti meno. Battere lo Sharpe delle undici a parti uguali (2,57) con due sole strategie è difficile: la risposta alla domanda potrebbe essere «sì» e la prova «non passata».

## Consegna del calcolo
`research/insieme/prova_324.py` (importa da `prova_323.py`), `RISULTATI_324.md`, serie in `research/insieme/risultati_324/`, `research/trials/trecentoventiquattresima.csv` (solo righe aggiunte, mai cancellate).
