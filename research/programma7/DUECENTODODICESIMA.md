# Prova 212 (CF) — F5 con più peso sulle monete dove il segnale è più forte (variante strutturale di F5)

Regole della sessione principale del 13 dicembre 2026, **scritte prima di ogni calcolo**, su domanda del proprietario: «la leva non può
essere gestita in maniera dinamica per le singole crypto [...] massimizzare quelle dove la nostra confidenza è elevata e diminuire il
rischio su quelle dove è il contrario?». La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se
promettente. **È una variante strutturale di F5**: entrerebbe nel paper accanto a F5, mai al suo posto.

## Il perché
* Su Binance la «leva» impostata per moneta, con il margine incrociato, cambia solo il margine bloccato: quello che decide guadagni e
  perdite è **quanto si compra o si vende di ogni moneta** (il peso). Dare più leva a una moneta vuol dire dare più peso.
* Oggi F5, dentro ogni lato, pesa le monete **solo secondo la calma** (inverso della volatilità a 30 giorni): una moneta appena entrata
  nel 20% e una nel 2% più estremo pesano uguale se hanno la stessa volatilità. La forza del segnale non conta.
* **Il ragionamento**: se il vantaggio di F5 viene dal funding estremo (la folla con leva dall'altra parte), le monete più estreme
  dovrebbero rendere di più; pesarle di più porta più guadagno a parità di esposizione. È la pratica normale di chi pesa per
  convinzione (Grinold e Kahn, «Active Portfolio Management», 2000: il peso proporzionale al rendimento atteso diviso il rischio).
* **Non è già provata** (`--cerca` su peso, convinzione, rango, esposizione): la 89 (F5C) cambia l'**esposizione totale** secondo il
  carry atteso (no); la 178 cambia la **leva totale** fra 200, 300 e 400% (no: non meglio del caso); la 186 **sceglie** le monete con il
  funding diviso il rischio (no). Nessuna cambia il **peso di ogni moneta dentro il lato** secondo la forza del segnale, con le stesse
  monete di F5.
* **La riserva scritta prima**: la 186 ha mostrato che mettere il funding al posto del rango peggiora F5; può darsi che il vantaggio non
  cresca con l'estremità (le monete più estreme sono anche le più rischiose, già pesate meno dalla volatilità). Per questo c'è il
  controllo con i moltiplicatori mescolati.
* **Stima onesta (1.000 USDT, F5 al 300%)**: se riesce, qualche punto l'anno in più a parità di esposizione; probabilità 0,15.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo
  chiuso** (`research/VAULT.md`): nessun uso. Lo apre una sola volta la sessione principale se passa condizione e revisione; per passare
  lì: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura.

## Base: F5 com'è (riferimento, ricalcolato nello stesso giro)
Motore della 174 come nella 186 e nella 206: `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)`,
`sig = ot.sigma_30(pan, lun)`, `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata nel 20%,
uscita sotto il 40%, pesi inverso della volatilità, esposizione 200% (ogni lato 100%), quantità ferme dal lunedì al lunedì, ordini limite
come la 56, funding vero. Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## La forza del segnale (fissata)
Ogni lunedì, per ogni moneta dell'universo con il segnale di F5 (ct = −S7, con la volatilità nota), **p** = il rango percentuale di ct
fra le monete dell'universo di quel lunedì, lo stesso di `vq.pesi_banda` (`rank(pct=True)`). La forza di una moneta del lato lungo è
**p − 0,5**, del lato venduto **0,5 − p** (sempre positiva per le monete in portafoglio, perché restano solo sopra il 60° o sotto il 40°
percentile). Le monete scelte e i lati sono **esattamente quelli di F5**: cambia solo il peso dentro il lato.

## Le 2 varianti (fisse)
* **A (tre livelli)**: dentro ogni lato si dividono le monete in terzi secondo la forza (con `np.array_split` sull'ordine crescente
  della forza, a parità l'ordine dei simboli); il peso di F5 di ogni moneta si moltiplica per **0,5** nel terzo più debole, **1** in
  quello di mezzo, **1,5** nel più forte; poi il lato si riporta a somma 1 (lungo +1, venduto −1). Con meno di 3 monete nel lato,
  pesi di F5.
* **B (continua)**: peso ∝ **forza / volatilità a 30 giorni**, riportato a somma 1 in ogni lato.
L'esposizione resta il 200% come F5 (ogni lato 100%); le quantità cambiano solo al lunedì; il costo del cambio dei pesi si paga. Entrambe
nel conto; nessuna scelta dal risultato.

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
Quanto i pesi si allontanano da F5: la media sulle settimane di ½·Σ|peso variante − peso F5| (se sotto il 5% del capitale, la variante è
quasi F5: si ferma e si scrive); il numero medio di monete per lato; il giro medio a settimana contro quello di F5.

## Cosa si misura e come si giudica
Sulle stesse settimane del periodo di sviluppo, per F5 ricalcolata, A e B: composto l'anno, Sharpe su 52 settimane, discesa più grande,
ogni anno 2021-2024, spese e funding l'anno, giro medio, differenza settimana per settimana con F5 (media e t robusto), esame in vigore
(`asticella.esame`) con la probabilità di F5 da sola accanto, conto senza la settimana migliore.
**Controllo contro il caso**: 200 rimescolamenti, con seme fisso 212: ogni lunedì, dentro ogni lato, la forza si mescola fra le monete
del lato (stesse monete, stessi moltiplicatori in A, stessa distribuzione della forza in B), poi si rifà il conto con i costi. Si riporta
il percentile dello Sharpe della variante fra i 200.
**Condizione per dire la variante promettente** (tutte, scritta prima): (1) Sharpe di almeno 0,10 sopra quello di F5; (2) discesa più
grande non più profonda di 3 punti rispetto a F5; (3) differenza con F5 positiva in almeno 3 anni su 4 e anche senza la settimana
migliore; (4) Sharpe sopra il 95° percentile dei 200 rimescolamenti.

## Conto delle prove
Famiglia di F5, 2 varianti: conto +2, N invariato (la sessione principale conferma).

## Cosa si consegna
`research/programma7/duecentododicesima.py`, `RISULTATI_DUECENTODODICESIMA.md`, `risultati_duecentododicesima/` (settimane_riferimento,
settimane_A, settimane_B con l'indice dei giorni come le altre prove dalla 184; colonna `netto`), varianti in `research/trials/`. A
schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`212: CF: F5 con più peso sulle monete dove il segnale è più forte (idea 207; domanda del proprietario del 13 dicembre sulla leva per
moneta secondo la fiducia): stesse monete di F5, A pesi ×0,5/×1/×1,5 per terzi di forza, B peso forza diviso volatilità; sviluppo fino al
31 dicembre 2024, periodo chiuso dal 2025.`
