# Prova 185 (FF) — F5 con la folla che paga: il funding contro i dollari in gioco (interesse aperto)

Regole scritte l'11 dicembre 2026 da strategy-scout, **prima di ogni calcolo**. Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor.

## Il perché
* **Studio**: Schmeling, Schrimpf e Todorov, «Crypto carry», BIS Working Paper 1087 (aprile 2023, rivisto ottobre 2025; versione Management Science): il carry (differenza
  futures-pronti) è grande (oltre il 10% l'anno) perché piccoli investitori che inseguono il rialzo chiedono leva e il capitale degli arbitraggisti è scarso; le oscillazioni del carry
  seguono la domanda di leva. Koijen, Moskowitz, Pedersen e Vrugt, «Carry», Journal of Financial Economics 2018: il carry prevede i rendimenti fra attività.
* **Chi paga**: F5 vende le monete con il funding alto (folla che compra con leva) e compra quelle col funding più basso (folla che vende). Il funding dice **quanto** paga la
  folla per dollaro; non dice **quanti** dollari sono in gioco. L'interesse aperto in dollari rispetto ai dollari scambiati in un giorno misura quanto è grande la folla rispetto
  alla liquidità: dove è alta, il funding ha più probabilità di durare (la folla non esce) e l'eventuale chiusura forzata è più forte nel verso che aiuta F5 (gli sbagliati
  sono costretti a chiudere). È un'ipotesi: si misura.
* **Non è già provata**: `--cerca "interesse aperto"`: la prova 11 (P2: livello da solo), 63 (G6 dentro un modello), 80 (P9B: cali di interesse aperto col Bitcoin in calo), 112
  (liquidazioni). Mai: l'interesse aperto **come incrocio con il funding dentro F5** (scelta e pesi). `--cerca affollat`: solo prove sulle fiammate e sulle monete nuove.
* **Stima onesta (1.000 USDT l'anno, F5 al 300%)**: se riesce +10-15 punti l'anno su 79,5 = +100-150 USDT; probabilità 0,06 (le varianti di F5 provate dopo F5: G1, G11 sì,
  quasi tutte le altre no). **Atteso circa 9 USDT.** Sostituirebbe F5 se batte il riferimento, non si somma.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal primo lunedì con i dati dell'interesse aperto (cancello 0 sotto) al 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso**, nessun uso, nemmeno guardare; lo apre
  una volta sola la sessione principale se la prova passa esame e revisione. **Per passare lì**: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, nessuna ritaratura.
* **Cancello 0 (prima di ogni rendimento)**: i file gratuiti `data.binance.vision/data/futures/um/daily/metrics/<SIMBOLO>/` (colonna `sum_open_interest_value`, passo 5 minuti, valore al
  momento 00:00 UTC) vanno scaricati (dati senza chiave, aggiunti dalla prova). Si conta per ogni lunedì quante monete dell'universo di F5 hanno il dato. Il periodo parte dal primo lunedì
  con almeno 80 monete su 100 e da lì in poi non scende sotto 70. **Se il periodo risulta più corto di 3 anni (cioè parte dopo il 1° gennaio 2022) la prova si ferma al conteggio** («pochi dati»),
  il conto sale di 1 e l'idea resta in avanti.

## Base: F5 com'è (riferimento, ricalcolato nello stesso giro)
Motore della prova 174 (`CENTOSETTANTAQUATTRESIMA.md`, righe «Il motore»): `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)`, `sig = ot.sigma_30(pan, lun)`,
`W5 = vq.pesi_banda(-S7, ps["U"], sig)` (100 monete, entrata nel 20%, uscita sotto il 40%, inverso della volatilità), esposizione 200% (m = 1), quantità ferme dal lunedì al lunedì, ordini
limite come la 56, funding vero. Il 300% è m = 1,5 sulla stessa serie: si riporta anche, ma l'esame è a m = 1.

## Misura della folla (fissata qui)
c_i = (media dei 7 giorni fino alle 00:00 del lunedì dell'interesse aperto in dollari) / (media dei 7 giorni dei dollari scambiati nelle candele giornaliere del perpetuo). Rango fra le monete
dell'universo del lunedì, da 0 (meno folla) a 1 (più folla). Monete senza dato: rango 0,5 (neutro).

## Le 2 varianti (fisse)
* **A — filtro**: ogni lunedì entrano nella scelta di F5 (entrata nel 20%, uscita sotto il 40%) **solo le monete con rango di folla ≥ 0,5**; per il resto pesi e banda come F5 sul sottoinsieme.
* **B — peso**: scelta di F5 invariata; il peso di ogni moneta è moltiplicato per (0,5 + rango di folla), poi ogni lato è riportato alla stessa somma di F5 (stessa esposizione).
Nessun'altra soglia da cercare; entrambe nel conto.

## Esame
Uguale alle altre: `asticella.esame` (in vigore) sulla serie settimanale netta di A e di B, **ogni anno del periodo di sviluppo positivo**, più, contro il riferimento sugli stessi lunedì:
rendimento composto, discesa a fine settimana, spese e funding l'anno, differenza settimana per settimana (t robusto), e quanta parte del vantaggio viene dalla settimana migliore. **Promettente
solo se** batte il riferimento in composto, regge senza la settimana migliore e supera l'esame in vigore.

## Conto delle prove
Famiglia di F5 (già contata), 2 varianti: conto +2, N invariato (la sessione principale conferma). Probabilità 0,06.

## Cosa si consegna
`research/programma7/centottantacinquesima.py`, `RISULTATI_CENTOTTANTACINQUESIMA.md`, `risultati_centottantacinquesima/` (settimane_riferimento, A, B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`185: FF: F5 con la folla che paga (funding contro interesse aperto in dollari su dollari scambiati; Schmeling, Schrimpf e Todorov 2023-2025): A solo monete con folla sopra la mediana, B pesi
secondo la folla; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025; si ferma al cancello 0 se l'interesse aperto parte dopo il 2022.`

## Chiuso prima del calcolo (16 dicembre 2026, sessione principale, dopo il conteggio del cancello 0 e prima di ogni rendimento)
* «Almeno 80 monete su 100 [...] non scende sotto 70» si legge come **quota dell'universo di F5 del lunedì**: almeno l'80% delle monete
  dell'universo con il dato, e mai sotto il 70%. Era il senso della regola (che ci siano i dati per quasi tutte le monete); l'universo di F5
  non ha sempre 100 monete (il 28 febbraio 2022 ne ha 70, di cui 69 con il dato). Con questa lettura il periodo parte il 6 dicembre 2021
  (3,07 anni): il cancello passa.
* Il lunedì con 70 monete nell'universo (28 febbraio 2022) si tiene com'è nel pannello; il perché va nel backlog, non cambia questa prova.

## Il periodo chiuso per B (16 dicembre 2026, sessione principale, prima dell'apertura; revisione `audits/reports/2026-12-16-PROVA_185_FOLLA.md`)
Decisione del proprietario: «Prova B sul 2025-2026». Scritto qui prima di aprire, dopo la revisione (PASS tecnico dei numeri):
* **Periodo**: dal primo lunedì del 2025 all'ultimo lunedì **23 novembre 2026** (settimana fino al 29 novembre; l'ultimo mese ha il funding
  stimato), come per la prova 223.
* **La domanda vera**: B regge se **batte F5 sugli stessi lunedì**: rendimento composto più alto **e** discesa più grande non più profonda
  di quella di F5; accanto, il criterio scritto prima (netto positivo, Sharpe almeno la metà di quello dello sviluppo), che da solo
  misurerebbe F5 (correlazione 0,96).
* **I dati**: l'interesse aperto si scarica per tutte le monete dell'universo di F5 del periodo chiuso (l'elenco si fa dopo l'apertura, dal
  pannello aperto, e i file mancanti si scaricano prima del calcolo, senza mostrare risultati). **Copertura**: quota del peso di F5 con il
  dato; almeno l'80% al primo lunedì e mai sotto il 70%; se no, «pochi dati»: si scrivono i numeri ma non si giudica.
* Il valore delle 00:00 si legge come nello sviluppo (la prima riga del file), per avere lo stesso codice.
