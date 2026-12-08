# Prova 182 — la combinazione di indicatori migliore di ogni moneta, scelta di nuovo ogni mese: risultati

Eseguita l'8 dicembre 2026 da strategy-researcher. Codice: `research/programma7/centottantaduesima.py` (preparazione) e `centottantaduesima_conto.py` (scelta, conto, esame). Risultati: `research/programma7/risultati_centottantaduesima/`. Registro delle varianti: `research/trials/centottantaduesima.csv`.

## Riepilogo
* **Esito secondo l'esame in vigore (`asticella.esame`): NON PROMETTENTE, sia A sia B.** Il netto non è positivo, il t robusto è sotto 3 (A −1,43; B −1,04), la probabilità che non sia fortuna è 0,00 (soglia 0,80), ogni anno positivo no (A: 2022, 2025, 2026 negativi; B: 2022, 2023, 2025, 2026).
* **Controllo C (combinazione a caso): A non lo supera, B non lo supera.** A fa −10,7% l'anno contro −10,1% di C; B fa −9,6% contro −11,2% di C (meglio di C di 1,6 punti, ma la regola chiede almeno la metà del rendimento della variante e la variante deve essere positiva).
* Il periodo operato va da ottobre 2021 a novembre 2026 (269 settimane). Scegliere ogni mese la migliore dei mesi prima non aggiunge niente al caso: costa circa 6-9% l'anno di spese.
* Varianti provate: 2 (A, B) più il controllo C (20 estrazioni per A e 20 per B, non contano). Il conto delle prove sarebbe 346 → 348, 1 famiglia nuova.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Da `CENTOTTANTADUESIMA.md`: «ogni mese, per ogni moneta, si sceglie di nuovo la combinazione che ha reso di più nei mesi prima e la si usa solo nel mese dopo». Universo: le 30 monete con il volume medio in USDT più alto nei 90 giorni prima del primo del mese (come la prova 171), con almeno 60 giorni di candele. Catalogo: indicatori a 1 ora, 4 ore, 1 giorno (medie, canali, Supertrend, MACD, momento, RSI, Bollinger, tendenza con richiamo o conferma, rottura con il volume; anche solo lunghe). Punteggio: Sharpe dei rendimenti giornalieri netti della finestra; se è 0 o meno la moneta resta ferma. A: finestra di 12 mesi; B: 6 mesi. Peso 1/30 del capitale per moneta, ricalcolato ogni giorno alle 00:00 UTC. Costi: 0,05% a mercato per lato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero. Controllo C: combinazione a caso, 20 estrazioni, seme 18200+n.
Scala di tempo: segnali alla chiusura di candele da 1 ora, 4 ore e 1 giorno; conto giornaliero; serie settimanale (lunedì 00:00 UTC) per l'esame.

## Implementazione (file, commit)
* `research/programma7/centottantaduesima.py`: candele a 1 ora con volume (stessa unione di `esecuzione.ore_di`), segnali (numba per Supertrend e per le regole «fino a»), posizione ora per ora, serie giornaliera netta di ogni combinazione per ogni moneta (calcolata una volta sola, 214 monete × 84 combinazioni × 2.526 giorni), punteggi mensili per le finestre di 12 e 6 mesi.
* `research/programma7/centottantaduesima_conto.py`: idoneità, scelta mese per mese, conto (cambio di combinazione, chiusura, ribilanciamento), controllo C, esame, registro.
* Dati intermedi: `research/data/p7_182/cache.npz` (fuori da git).
* Commit del repository al momento del calcolo: 70c00f9 (regole), codice non committato (lo fa la sessione principale).
* Periodo: primo mese operato **ottobre 2021** (primo mese con 12 mesi di candele per almeno 20 monete dell'universo: 21); ultimo mese **novembre 2026** (l'ultimo intero con le candele dell'archivio per tutti i giorni).

## Varianti provate
Totale: **2 varianti (A, B)** + controllo (C_A e C_B, 20 estrazioni ciascuno). Registro: `research/trials/centottantaduesima.csv` (84 righe: A, B, 2 × 20 estrazioni, 2 righe riassunto, più 40 righe di estrazioni di una prima esecuzione interrotta da un errore del mio codice nel calcolo finale, dopo le estrazioni e prima di A e B: stessi semi e stessi risultati, sono doppioni, non cancellate perché il registro è in sola aggiunta).
Le combinazioni: **84 per moneta** (14 per intervallo × 2 × 3 intervalli), non 72 (lettura 10 sotto).

## Risultati
| | Settimane | Rendimento l'anno (composto) | Discesa più grande | Sharpe (52 sett.) | Spese l'anno | Anni positivi | t robusto | Probabilità non fortuna |
|---|---|---|---|---|---|---|---|---|
| A (12 mesi) | 269 | −10,7% | −54,4% | −0,64 | 6,2% | 2021, 2023, 2024 (su 6) | −1,43 | 0,00 |
| B (6 mesi) | 269 | −9,6% | −49,9% | −0,46 | 9,4% | 2021, 2024 (su 6) | −1,04 | 0,00 |
| C per A (media di 20) | 269 | −10,1% | −47,8% (media) | −0,53 (mediana; min −1,04, max +0,09) | — | — | — | — |
| C per B (media di 20) | 269 | −11,2% | −54,9% (media) | −0,56 (mediana; min −0,82, max +0,13) | — | — | — | — |

Per anno (composto, anno 2021 da ottobre; 2026 fino a novembre):
| | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|
| A | +1,7% | −35,5% | +3,9% | +0,2% | −6,3% | −13,2% |
| C per A | −6,6% | −17,8% | +5,6% | −6,1% | −15,3% | −8,3% |
| B | +7,1% | −26,0% | −0,6% | +9,6% | −21,7% | −12,4% |
| C per B | −1,6% | −15,9% | +0,2% | −8,3% | −20,3% | −8,9% |

Controllo C: A è sopra C solo in 5 estrazioni su 20 (per lo Sharpe), B in 13 su 20. Variante meno C: A −0,7 punti, B +1,6 punti; la metà del rendimento della variante sarebbe −5,4 e −4,8 punti, ma la variante non è positiva, quindi il controllo non è superato in entrambi.

Lati e costi (rendimento l'anno, somma semplice delle settimane, prima delle spese): A lungo −4,5%, corto +0,7%, funding −0,7%, spese −6,2%. B lungo −0,7%, corto +2,0%, funding +0,7%, spese −9,4%.
Confronto 2021-2023 contro 2024-2026 (composto l'anno): A −15,6% (Sharpe −0,94) contro −6,8% (−0,39); B −10,1% (−0,50) contro −9,3% (−0,44); C per A −9,3% contro −10,5%; C per B −8,3% contro −13,3%.
Correlazione con G1 (stesse settimane): A −0,01, B −0,09. Sharpe dopo G1: A −0,64 (t −1,5), B −0,32 (t −0,7). Dopo F5: A −0,66 (t −1,5), B −0,25 (t −0,6). Miscela 50/50 con G1: Sharpe 1,04 (A) e 1,09 (B), contro G1 sola 1,65: la miscela peggiora G1 (rendimento l'anno 15% e 16% contro 46%).
Dell'esame in vigore a mazzo: A e B sono nello stesso gruppo di famiglia (una famiglia nuova).

## Scelte (A; B tra parentesi)
* Mesi-moneta idonei 1.412 (1.612); fermi **0** (0): con 84 combinazioni c'è sempre almeno una con Sharpe sopra 0 nella finestra, quindi la regola «ferma se il punteggio è 0 o meno» non è mai scattata.
* Cambi della combinazione da un mese al successivo: 574 su 1.218 confronti (47%) per A; 856 su 1.385 (62%) per B. Moneta con più cambi: A ETH 32, SOL 30, BNB 28; B SOL 48, ETH 43, DOGE 38.
* Intervalli scelti: A 4 ore 584, 1 giorno 457, 1 ora 371; B 4 ore 614, 1 giorno 533, 1 ora 465.
* Famiglie scelte più spesso: A tendenza con richiamo 419, RSI 181, medie 178, tendenza con conferma 133; B tendenza con richiamo 403, RSI 239, medie 171, MACD 168. Solo lunghe: 650 su 1.412 (A), 657 su 1.612 (B).
* Combinazioni più frequenti: A 4 ore tendenza con richiamo (119), 1 ora tendenza con richiamo solo lunga (95), 1 ora tendenza con richiamo (87); B 4 ore tendenza con richiamo (112), 1 ora tendenza con richiamo (99), 1 ora tendenza con richiamo solo lunga (82).
* Le scelte mese per mese: `risultati_centottantaduesima/scelte_A.csv.gz` e `scelte_B.csv.gz`.

## Variante migliore e sua sensibilità alle varianti vicine
Fra le due, B ha il rendimento un po' meno negativo (−9,6% contro −10,7%) e lo Sharpe meno negativo (−0,46 contro −0,64), ma spende di più (9,4% contro 6,2%) e ha più anni negativi. Entrambe sono sotto zero e dentro la variazione del controllo (Sharpe di C da −1,0 a +0,1 per A, da −0,8 a +0,1 per B): A è sopra 5 estrazioni su 20, B su 13 su 20. Non c'è una variante migliore nel senso della soglia: la differenza fra 12 e 6 mesi è dentro il rumore.

## Anomalie e possibili errori di motore o dati
1. **Il catalogo ha 14 indicatori per intervallo, non 12** (3 medie + 2 canali + Supertrend + MACD + 2 momenti + RSI + Bollinger + richiamo + conferma + volume = 14). Le regole dicono «12 + 12 = 24 per intervallo, 72 per moneta». Ho eseguito **tutti i 14 elencati**, quindi 28 per intervallo e 84 per moneta (domanda aperta 1).
2. **32 monete dell'universo non hanno nessuna candela a 1 ora** nei dati ricostruiti (58 mesi-moneta su 1.860 dopo ottobre 2021): 1MBABYDOGE, AI16Z, AIA (parte vecchia), ALLO, AVNT, BSB, BTW, CHIP, COAI, ENSO, FTT, FUN, GIGGLE, GOAT, LAYER, LIGHT, LOOM, M, NEIROETH, NXPC, PERP, POWER, RARE, RAVE, RE, RIVER, SOMI, SPK, USUAL, UXLINK, VINE, WCT. In quei mesi la moneta pesa 1/30 e resta ferma (contanti). Molte sono quotazioni recenti (non avrebbero comunque i 12 mesi di candele); FTT, LOOM e RARE sono contratti vecchi (e forse altre) e mancano nei dati: non l'ho verificato moneta per moneta.
3. **Buchi nelle candele a 1 ora dentro la vita di 43 monete** (fino a 672 ore per TLM parte vecchia, 626 ore ICP, 120 ore per FIL, FTM, GRT, HBAR, HOT, IOTA…). Le ore mancanti sono riempite con l'ultima chiusura (volume 0): lettura 11. Mesi-moneta operati con almeno un'ora riempita: A 21, B 23 su circa 1.400-1.600.
4. `buchi_archivio` (controllo dei dati) dice che 3 monete hanno giorni mancanti dal 2026-09 nel pannello, non riempiti; non toccano il periodo operato (fino a novembre 2026) in modo che io sappia.
5. Con 84 combinazioni nessuna moneta è mai rimasta ferma per punteggio (0 mesi-moneta fermi): la regola «ferma» non funziona come freno.
6. Nessun errore del motore ufficiale rilevato; il conto è mio (codice nuovo, controllato: con una sola combinazione fissa su BTC il conto di `opera` coincide con la serie giornaliera di partenza a meno del costo del primo ingresso, 0,06%).

## Varianti non previste che proporrei (non eseguite)
* Nessuna con un perché forte: A e B non battono il caso.

## Domande aperte
1. Il catalogo: le regole dicono 24 combinazioni per intervallo (12 + 12 solo lunghe) ma la lista ne elenca 14 (14 + 14). Ho usato tutte e 14 (84 per moneta). Se ne volevi 12, quali due vanno tolte? (Non cambia l'esito: sia A sia B sono molto sotto la soglia, ma cambia il numero di combinazioni da dichiarare.)
2. Le 32 monete senza candele a 1 ora nei dati (soprattutto FTT, LOOM, RARE, che sono antiche): vanno scaricate per completare la prova o va bene che restino ferme?
3. Il registro `research/trials/centottantaduesima.csv` ha 40 righe doppie di controllo C (esecuzione interrotta): va bene lasciarle (in sola aggiunta) o la sessione principale vuole segnarle?

## Letture delle regole scelte (oltre alle nove già chiuse nel commit 70c00f9)
* Lettura 10 (nuova): il catalogo ha 84 combinazioni per moneta, non 72, perché la lista ne elenca 14 per intervallo (vedi sopra); l'ordine di catalogo per lo spareggio è: 1 giorno, 4 ore, 1 ora; dentro ogni intervallo l'ordine della lista (medie 9/21, 20/50, 50/200; canali 20, 55; Supertrend; MACD; momento 20, 60; RSI; Bollinger; richiamo; conferma; rottura con il volume) e poi le stesse in versione solo lunga.
* Lettura 11 (nuova): le ore mancanti dentro la vita di una moneta si riempiono con l'ultima chiusura; la moneta è idonea se ha la prima candela non dopo l'inizio della finestra e candele dopo l'inizio del mese; dopo l'ultima candela la posizione è 0.
* Lettura 12 (nuova): dettagli degli indicatori: medie esponenziali ad avvio libero con posizione 0 fino a quando la media lenta ha le candele; canale sui massimi e minimi delle N candele prima (chiusura sopra/sotto); Supertrend con ATR di Wilder e bande finali standard; MACD standard (12, 26, 9, avvio a 34 candele); momento = segno di chiusura/chiusura N candele prima; RSI di Wilder (14); Bollinger con deviazione standard della popolazione; uscita di Bollinger quando la chiusura torna alla media (≥ per le lunghe, ≤ per le corte); rottura con il volume: la rottura opposta senza volume chiude (posizione 0), con volume gira; il volume è quello della candela contro la media dei 20 volumi prima; tendenza a 200 candele attiva dopo 200 candele.
* Lettura 13 (nuova): il controllo C usa le stesse monete idonee della variante (C per A con l'idoneità a 12 mesi; C per B con quella a 6 mesi); estrazioni in ordine mese, poi colonna del pannello; seme 18200+n.
* Lettura 14 (nuova): il «rendimento l'anno» è il composto annualizzato della serie settimanale; il t robusto, la probabilità e la V simmetrica vengono da `asticella.esame` con A e B nel mazzo come una famiglia nuova.

## Riga 182 proposta
`182: WF: la combinazione di indicatori migliore di ogni moneta scelta di nuovo ogni mese (idea del proprietario dell'8 dicembre): 84 combinazioni (14 indicatori per intervallo a 1 ora, 4 ore e 1 giorno, anche solo lunghe), le 30 monete più scambiate, ogni mese la migliore dei 12 (A) o 6 (B) mesi prima dopo i costi, operata nel mese dopo; ottobre 2021 - novembre 2026. A: −10,7% l'anno, Sharpe −0,64, t robusto −1,43, prob. 0,00, discesa −54%; B: −9,6%, −0,46, −1,04, 0,00, −50%; controllo a caso −10,1% (A) e −11,2% (B), non superato. NON PROMETTENTE. 2 varianti, 1 famiglia nuova: 346 → 348.`
