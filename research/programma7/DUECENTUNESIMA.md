# Prova 201 — FW: incassare il funding solo nelle 2 ore del regolamento

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (notte), **scritte prima di ogni calcolo**; la sessione principale le numera e le committa. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Schmeling, Schrimpf e Todorov, BIS Working Paper 1087 (2023-2025): il funding dei perpetui è un premio che chi tiene la posizione affollata paga; He, Manela, Ross e von Wachter,
  «Fundamentals of Perpetual Futures», arXiv 2212.06888: il funding tiene il perpetuo vicino al pronti ed è molto persistente. F5 e G1 incassano il funding tenendo la posizione giorni o settimane (rischio di prezzo di 7 giorni).
* **Ragionamento (chi perde dall'altra parte)**: chi tiene un long affollato paga il funding a ogni regolamento. Il funding appena pagato è un buon indovino del successivo (persistenza). Stare corti
  solo dall'ora prima all'ora dopo il regolamento incassa il funding con un rischio di prezzo di 2 ore invece di 8 o di 168. Si può fare su molte monete insieme (3 regolamenti al giorno), quindi è un portafoglio di tante posizioni piccole.
* **Cosa è già stato provato (controllato)**: `--cerca regolament`, `settlement`, `funding`: la prova I-006 del programma 5 ha misurato solo il **prezzo** intorno al regolamento con funding estremo (nessun effetto oltre il caso, 12 monete, minuti):
  qui il prezzo non è la tesi, la tesi è il funding incassato; G2/G3 (58-60) entravano per il prezzo del giorno; idea 76 decide G1 a ogni regolamento (altra cosa); FE (198, bozza) allunga E4 a giorni. Nessuna incassa solo la finestra.
* **Rischio detto**: due ordini costano 0,08-0,14% contro un funding di 0,10-0,30% sulle sole monete estreme; in 2 ore una moneta piccola si muove di 1-2%: il risultato è dominato dal prezzo e va letto con tanti eventi (t); i prezzi pompati con funding alto possono continuare a salire (perdita sul corto).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +15-20 punti l'anno (+150-200 USDT, 5% del conto a evento, 2021-2022 molti eventi, 2023-2024 pochi); probabilità **0,06**; **atteso circa 11 USDT dopo le spese di due ordini**.
  Esce a zero se il funding preso è sotto gli 8-14 punti base di spese (cancello 0 qui sotto).

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
Sviluppo: dal 1° gennaio 2021 al 31 dicembre 2024. Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`, `research/src/vault.py`): nessun uso. Per passare lì: netto positivo e Sharpe almeno la metà, stesso codice.
Nota: quasi tutti i regolamenti estremi sono del 2021-2022: si dice, e si riporta l'esame 2023-2024 da solo (non condiziona il verdetto, informa il revisore).

## Dati (già nel repository, nessuno nuovo)
* Candele a 1 ora: `vault.ore_sviluppo(simbolo)` (open, high, low, close; indice = ora dall'epoca). Pannello giornaliero `vault.pannello_sviluppo()` per il volume in dollari (`quote_volume`) e le monete.
* Regolamenti veri (orario in millisecondi e tasso): `seconda._regolamenti(simbolo, api=False)`, tagliati a mano a `ts < vault.ORA_FINE * 3 600 000` e controllati con `vault.controlla_serie`. L'intervallo di ogni moneta (8, 4, 1 ora) si ricava dalla distanza fra due regolamenti.
* Universo: le 150 monete con più volume in dollari medio dei 30 giorni fino al giorno prima (non il giorno stesso).

## Il segnale (fissato)
* Orari di entrata: i regolamenti delle **00:00, 08:00 e 16:00 UTC** (tutte le monete li hanno, anche quelle a 4 ore e a 1 ora).
* Per ogni moneta dell'universo, x_prec = tasso del regolamento **precedente** di quella moneta × (8 / intervallo in ore) (cioè il funding equivalente a 8 ore). Solo dati noti prima dell'ordine; il tasso del regolamento da incassare non si usa per scegliere.
* **A**: short se x_prec ≥ +0,10% . **B**: long se x_prec ≤ −0,10% (il lato opposto di A, altra fonte di eventi, stessa soglia in valore assoluto). Nessun'altra soglia, nessuna finestra diversa.
* **Esecuzione**: ordine all'apertura della candela di 1 ora che comincia 1 ora **prima** del regolamento (23:00, 07:00, 15:00); chiusura all'apertura della candela 1 ora **dopo** (01:00, 09:00, 17:00). Due ore.
  Ordini limite come la 56 (`cinquantaseiesima.costo_limite`, usata dalla 191): limite 0,02% se il prezzo lo attraversa, altrimenti mercato 0,05% più scarto (0,01% su BTC, ETH, SOL; 0,02% sulle altre).
* **Funding**: il tasso vero dei regolamenti con orario **strettamente dentro** l'intervallo (entrata < orario < uscita): per le monete a 8 ore uno solo; per quelle a 4 e a 1 ora anche quelli dell'ora seguente, tutti contati con il segno giusto (il corto incassa il tasso positivo e paga il negativo).
* **Peso**: 5% del conto per evento; esposizione totale al massimo 150% nello stesso istante (con più di 30 eventi si tengono i 30 con |x_prec| più alto, a parità il volume più alto). Nessun'altra regola, nessuna copertura con il Bitcoin (si riporta il beta).
* **Serie**: rendimento netto per giorno di uscita, sommato per settimana (lunedì-domenica) per l'esame.

## Le 2 varianti (fisse)
A (corto con funding precedente alto) e B (lungo con funding precedente molto negativo). Nessun'altra soglia (0,05%, 0,20%), nessun'altra finestra (1 o 4 ore), niente copertura.

## Cancello 0 (descrittivo, sul funding e sui conteggi, **senza guardare i prezzi**)
1. Eventi per anno e per variante e monete diverse. **Si ferma** se gli eventi di sviluppo sono sotto 1.500 (A) o sotto 500 (B): la variante con pochi eventi non si giudica e si scrive.
2. Persistenza: il funding medio **realmente incassato** (tasso del regolamento in finestra, segno del lato) per anno e variante. **Si ferma** se la media è sotto 0,08 punti percentuali (le spese minime di due ordini): il vantaggio non può esistere.
3. Correlazione dei rendimenti netti giornalieri con F5 e G1 sugli stessi giorni: si scrive; **si ferma** sopra 0,5 (sarebbe F5 con un altro orario). La quota di monete sullo stesso lato di F5 è per costruzione alta (stessa informazione sul funding): non è un criterio di stop, ma il rango del segnale e il tempo in posizione (2 ore contro 7 giorni) sono diversi e si dicono.

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette di A e B.
In più: per anno eventi, funding incassato, prezzo lordo (corto: meno il rendimento del prezzo), spese, netto; il conto senza i 20 eventi migliori e senza il 2021; correlazione con F5 e G1; beta verso il Bitcoin; ritardo di un'ora nell'entrata (non fa parte dell'esame: dice se il vantaggio sta nella finestra esatta).
**Promettente solo se** supera l'esame, ha netto positivo nel 2023-2024 da solo, correlazione con F5 sotto 0,3 e regge senza i 20 eventi migliori.

## Conto delle prove
Famiglia nuova («incasso del funding in finestra»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentounesima.py` (il numero lo conferma la sessione principale), `RISULTATI_DUECENTOUNESIMA.md`, `risultati_duecentounesima/` (settimane_A, settimane_B; eventi per anno), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`201: FW: incassare il funding solo nelle 2 ore intorno al regolamento (Schmeling-Schrimpf-Todorov 2023; He-Manela-Ross-von Wachter 2022): A corto se il funding precedente (equivalente a 8 ore) è almeno +0,10%, B lungo se è al più −0,10%; regolamenti 00, 08, 16 UTC, 150 monete, 5% del conto a evento, ordini limite; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Chiarimenti del 12 dicembre 2026 (dopo la verifica, prima di ogni calcolo dei prezzi)
La verifica di strategy-researcher (`risultati_duecentunesima/VERIFICA.md`) ha contato solo eventi e funding, senza prezzi. La sessione
principale chiude così le ambiguità, prima del calcolo:
* **Cancello 0, punto 2**: la soglia di 0,08 punti percentuali vale sulla **media di tutti gli eventi della variante** («la media», al
  singolare); i valori per anno si riportano sempre accanto (oggi: A 0,143% su 7.847 eventi, con il 2022-2024 sotto 0,08; B 0,214% su
  6.079).
* **«Regge senza i 20 eventi migliori»**: la somma dei netti resta positiva togliendo i 20 eventi con il netto più alto.
* Le altre letture della verifica valgono come scritte in `VERIFICA.md`.
