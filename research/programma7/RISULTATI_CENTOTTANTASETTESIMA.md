# Risultati prova 187 — il tetto per moneta di F5 al 300%

Periodo di sviluppo: 208 settimane, dal 4 gennaio 2021 al 23 dicembre 2024 (+6 giorni). Nessun dato del 2025 letto o stampato (`vault.pannello_sviluppo`, `vault.ore_sviluppo`; test `tests/test_vault.py` passano). Numeri da `risultati_centottantasettesima/risultati.json`.

## Riepilogo
* **Promettente: no, né A né B.** Il solo punto che manca è l'esame: probabilità che non sia fortuna 0,47 (A) e 0,47 (B), soglia 0,80 (il riferimento senza tetto fa 0,48: la mancanza viene dalla base, non dal tetto). Tutte le altre condizioni scritte sono soddisfatte da A; B non le rispetta solo per la discesa (vedi sotto).
* Sullo sviluppo il tetto al 40% cambia i pesi del lunedì in **sole 3 settimane su 208** (peso massimo 65,6% → 40%). Guadagno annuo composto: riferimento +128,3%, A +127,2% (99,2% del riferimento), B +126,6% (98,7%). Stop identici (2, stesse date), liquidazioni zero in tutte.
* Varianti provate: 2 (A, B) più il riferimento; ripartenze: lunedì dopo (regola del proprietario) e regola della 174 accanto.

## La prova come è scritta e scala di tempo
Regole `research/programma7/CENTOTTANTASETTESIMA.md` (commit 388b19e): F5 ×1,5 (esposizione lorda 300%), stop −35% dal massimo con pavimento al 65% del capitale della fase, motore della 174; tetto del 40% del conto sul peso (già ×1,5) fissato il lunedì: A = ritaglio senza ridistribuire, B = ritaglio con ridistribuzione sullo stesso lato. Ripartenza: primo lunedì con data dopo il giorno dello stop (sensibilità: regola della 174, ≥ stop + 3 giorni). Scala: settimanale con conto ora per ora (candele a 1 ora) dentro la settimana. Condizione di «promettente» (testo delle regole): zero liquidazioni a 1% e 2,5%; stop non più volte del riferimento; discesa più grande (caso peggiore dentro la settimana) non più profonda; rendimento composto l'anno ≥ 90% del riferimento; supera l'esame.

## Implementazione
`research/programma7/centottantasettesima.py` (motore `centosettantaquattresima.py` importato com'è: `conta`, `rapporti_orari`, `simula`, `metriche`; commit di partenza 9a903c7, file nuovi non ancora committati). Seme 187. Verifica: `risultati_centottantasettesima/VERIFICA.md`. Controllo dati: i giorni mancanti (3 monete) sono dal settembre 2026, fuori dallo sviluppo.

## Varianti provate
3 righe in `research/trials/centottantasettesima.csv` (riferimento, A, B; ogni riga contiene le due ripartenze, la serie senza stop e la stima del rischio). Nessuna variante fallita. Nessun'altra.

## Risultati
Regola del proprietario (ripartenza il lunedì dopo; con la regola della 174 fra parentesi dove cambia). Spese a limite.

| | Riferimento | A (tetto) | B (tetto + ridistr.) |
|---|---|---|---|
| Rendimento composto sul periodo | +2585% (+2821%) | +2537% (+2769%) | +2507% (+2737%) |
| Annuo composto | +128,3% (+133,2%) | +127,2% (+132,1%) | +126,6% (+131,4%) |
| 2021 / 2022 / 2023 / 2024 | +374 / +57 / +51 / +139% (2021: +416%) | +374 / +57 / +51 / +135% | +374 / +57 / +51 / +132% |
| Senza stop, composto | +2972% | +2917% | +2883% |
| Discesa a fine settimana | −40,5% | −41,5% | −42,2% |
| Discesa a fine giorno | −42,0% | −43,1% | −43,7% |
| Discesa dentro, chiusure orarie | −43,0% | −44,0% | −44,6% |
| Discesa dentro, caso peggiore | −51,8% | −51,8% | −52,1% |
| Sharpe su 52 settimane | 1,99 (2,04) | 1,98 (2,03) | 1,97 (2,03) |
| Spese annue / funding annuo (punti) | 4,9 / −30,4 | 4,9 / −30,4 | 4,9 / −30,4 |
| Costo medio per unità di giro | 0,044% | 0,044% | 0,044% |
| Stop (n, date, ora della settimana) | 2: 8 feb 2021 (ora 123), 8 gen 2024 (ora 110) | uguali | uguali |
| Settimane fuori | 0 (174: 1) | 0 (1) | 0 (1) |
| Liquidazioni 1% / 2,5% (con stop; senza stop) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) | 0 / 0 (0 / 0) |
| Garanzia massima; ore sopra il 100% | 135%; 9 (prima: 8 feb 2021 ora 115) | uguali | uguali |
| Peso massimo per moneta, lunedì / dentro la settimana | 65,6% / 72,7% | 40% / 63,3% | 40% / 63,3% |
| Settimane con una moneta sopra 40% / 60%, lunedì | 3 / 1 | 0 / 0 | 0 / 0 |
| Settimane con una moneta sopra 40% / 60%, dentro la settimana | 9 / 4 | 9 / 1 | 9 / 1 |
| Somma media dei pesi del lunedì | 3,000 | 2,997 | 3,000 |
| Esame in vigore: probabilità, t robusto, settimane efficaci, ogni anno positivo | 0,48; 3,27; 141; sì (solo informazione) | 0,47; 3,26; 141; sì → NON PROMETTENTE | 0,47; 3,25; 141; sì → NON PROMETTENTE |

Nota: i due stop e le liquidazioni sono gli stessi nelle tre serie perché cadono in settimane dove il tetto non cambia nulla (il tetto agisce in 3 altre settimane). La garanzia massima e le ore sopra il 100% vengono dalla settimana di febbraio 2021, non toccata dal tetto.

### Il tetto, settimana per settimana
* Settimane attive: 3 (una con un peso del lunedì oltre il 60%). Nelle sole 3 settimane (serie senza stop): differenza A − riferimento −1,87 punti sommati, B − riferimento −3,02 punti; composto delle 3 settimane: riferimento +10,9%, A +8,9%, B +7,8%. Nelle altre 205 settimane le serie differiscono di quasi nulla (+0,005 e −0,06 punti sommati: effetto della deriva delle quantità e del giro).
* B perde il lato al 150% in nessuna settimana (la ridistribuzione basta sempre).
* Differenza settimanale con il riferimento, t robusto: A −1,02, B −1,14 (nessuna differenza distinguibile da zero). Settimana con la differenza più grande: A 22 gennaio 2024 (−1,64 punti), B 5 febbraio 2024 (−1,63 punti).
* Conto senza l'episodio che pesa di più (due letture): senza la settimana migliore di ogni serie: riferimento +1998%, A +1960%, B +1937%; senza la settimana di maggior differenza (tolta a entrambi): riferimento +2460%, A +2454% (22 gen 2024), riferimento +2417%, B +2382% (5 feb 2024). Il margine del riferimento sul tetto resta di pochi punti in tutte le letture.

### Gli stop uno per uno (uguali in riferimento, A, B)
| Data (lunedì della settimana) | Ora | Conto allo stop sul capitale del lunedì | Ripartenza lunedì dopo | Ripartenza 174 |
|---|---|---|---|---|
| 8 febbraio 2021 | 123 (13 feb) | 0,712 | 15 feb 2021 (0 settimane fuori) | 22 feb 2021 (1 fuori) |
| 8 gennaio 2024 | 110 (12 gen) | 0,945 (il massimo di fase era più alto) | 15 gen 2024 (0 fuori) | 15 gen 2024 (0 fuori) |
Pavimento superato: no, in nessuno dei due. Differenza fra le due ripartenze: solo il 2021 (composto 2021: +374% contro +416% per il riferimento; sul periodo +2585% contro +2821%).

### Rischio di stop entro 52 settimane, per partenza (solo sviluppo)
Partendo da ogni lunedì con conto 1, fase nuova e apertura dal vuoto: partenze con 52 settimane complete nel periodo = 157. Lo stop scatta entro 52 settimane in **53 partenze su 157 (33,8%)** per riferimento e A, **54 su 157 (34,4%)** per B. Con tutte le 208 partenze (finestra accorciata alla fine dei dati): 53/208 (25,5%) e 54/208 (26,0%). Mediana della settimana del primo stop dalla partenza: 25 (riferimento, A), 24,5 (B). Il numero è indipendente dalla regola di ripartenza (conta solo il primo stop). Le partenze con stop sono quasi tutte quelle che includono febbraio 2021 o gennaio 2024; il tetto non le cambia.

## Variante migliore e sensibilità alle varianti vicine
Fra A e B, A: più vicina al riferimento in tutto (annuo −1,1 punti contro −1,7; discesa caso peggiore invariata contro −0,3 punti per B). Nessuna è promettente per l'esame. A e B differiscono fra loro di poco; la ripartenza (lunedì dopo contro regola della 174) sposta l'annuo composto di circa +4,9 punti per tutte e tre in modo simile (solo per il 2021).

## Condizioni di «promettente» una per una (regola del proprietario; con la regola della 174 identico)
| | A | B |
|---|---|---|
| Zero liquidazioni 1% e 2,5% | sì | sì |
| Stop non più del riferimento (2 contro 2) | sì | sì |
| Discesa caso peggiore non più profonda (−51,8% contro −51,8%; B −52,1%) | sì (pari) | **no** (0,3 punti più profonda) |
| Annuo ≥ 90% del riferimento (99,2%; 98,7%) | sì | sì |
| Esame in vigore (probabilità 0,47; 0,47 contro 0,80) | **no** | **no** |
| **Promettente** | **no** | **no** |

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato. Quota di monete-settimana senza candele a 1 ora: 77 su 10.236 (0,54% del peso), uguale in tutte le serie; ordini a limite 12.960 variazioni, 12.635 eseguite col limite, 125 senza candele (B: 12.636).
* La discesa a fine settimana è più profonda con il tetto (A −41,5%, B −42,2% contro −40,5%) anche se il caso peggiore dentro la settimana è uguale o quasi: nelle 3 settimane attive il tetto toglie guadagno; non l'ho verificato oltre, lo segnalo come osservazione.
* Dentro la settimana il peso di una moneta sale comunque fino al 63,3% con il tetto (partendo da 40%): il tetto del lunedì non limita il peso in settimana (previsto dalle regole).
* L'esame per il riferimento e per A e B è sotto 0,80 con il mazzo tagliato al 23 dicembre 2024 (settimane efficaci 141, t robusto 3,25-3,27).
* La garanzia massima è 135% e per 9 ore supera il 100%, in tutte e tre le serie, senza liquidazione al margine 1% e 2,5% (caso peggiore dell'ora).

## Varianti non previste che proporrei (non eseguite)
* Un tetto più alto (50% o 60%) tocca meno settimane ma non toglie il peso massimo oltre il 60% (63,3% dentro la settimana anche con il tetto al 40%): se il rischio che interessa è la moneta dentro la settimana, servirebbe un ribilancio a metà settimana (cambia F5, non è questa prova).
* Un tetto sul peso dentro la settimana (ritaglio a mezzo) per misurare quanto costa.

## Domande aperte
1. Il periodo di sviluppo contiene solo 3 settimane con peso oltre il 40%, il caso del problema 4 (BLZ, 5 febbraio 2024) è fra queste: con così pochi episodi la prova dice poco sul costo del tetto in generale. È la lettura voluta?
2. L'esame in vigore dà 0,47 anche al riferimento: la condizione «supera l'esame» è quindi non raggiungibile per qualunque tetto su questo periodo; vale lo stesso come condizione di «promettente», o va letto come confronto con il riferimento? (Eseguito come scritto: non promettente.)
3. Letture scelte, confermare o correggere: (1) lunedì dopo = la settimana successiva sempre; (2) tetto applicato ai pesi già ×1,5 con m = 1 nel motore; (3) ridistribuzione sulle monete sotto il tetto in proporzione ai pesi, ripetuta; (4) rischio di stop: apertura dal vuoto nella prima settimana, 157 partenze complete come numero principale; (5) liquidazioni della condizione = serie con lo stop; (6) due letture di «episodio che pesa di più»; (7) mazzo dell'esame tagliato al 23 dicembre 2024; (8) pesi dentro la settimana con le spese normali del giro.
