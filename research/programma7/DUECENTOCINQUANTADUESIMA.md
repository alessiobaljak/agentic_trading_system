# Prova 252 — AL: le formule di Kakushadze («101 Formulaic Alphas») come una famiglia sola, scelte in avanti, deciso ogni giorno come G1

Bozza di strategy-scout del 17 dicembre 2026 (libreria del proprietario, parte generale, LIB-0507), **scritta prima di ogni calcolo**: nessun rendimento, nessuna media, nessun grafico
visto. La esegue strategy-researcher (prima in modalità verifica: le ambiguità si chiudono e si ricommittano prima del calcolo); giudizio di backtest-auditor se promettente.
**Variante di G1 nel motore, non G1**: il segnale cambia, il resto del motore è quello di G1. Il cancello 0 è in sezione 6.

## 1. Il perché
* **Un dato di fatto del registro**: le 244 prove hanno provato i fattori **uno alla volta** (momento, inversione, MAX, volatilità propria, asimmetria, Amihud) e un modello ad
  alberi su circa 70 ingredienti (M1-M8, 213, 215). **Mai un catalogo intero di formule fatte da altri e usate davvero**, con la regola «scegli in avanti quelle che hanno funzionato
  nei 180 giorni prima». Il catalogo è `Zura Kakushadze, «101 Formulaic Alphas», Wilmott 2016 (arXiv 1601.00991)`: 101 formule reali di un fondo, quasi tutte su prezzo e volume
  del giorno, con correlazioni e ranghi fra titoli. Ricerche `--cerca` del 17 dicembre: Kakushadze, 101, Alpha#, formula, vwap: zero risultati.
* **Controllo contro l'errore classico** (Bajgrowicz e Scaillet, «Technical Trading Revisited: False Discoveries», JFE 2012, LIB-0088; White 2000): con 82 formule e due versi, le
  migliori sul passato sono quasi sempre fortuna. Per questo qui **nessuna formula è scelta guardando il 2021-2024 intero**: la scelta si rifà ogni mese sui soli 180 giorni prima (la parte
  nascosta è il futuro di ogni mese) e c'è il **controllo con scelta a caso** (sezione 5): il risultato vale solo se batte la scelta a caso.
* **Chi perde dall'altra parte**: le formule sono per la maggior parte inversioni di breve e legami prezzo-volume (chi insegue il prezzo su volume anomalo, chi vende per forza);
  sulle crypto il flusso di chi insegue e di chi liquida con la leva è grande e continuo. Non c'è un solo motivo: **è un cercatore automatico con il motivo dichiarato solo dalla
  procedura**. Il rischio dichiarato prima: i prezzi-volume semplici sono i primi a essere arbitraggiati (lezione del registro: gli indicatori sul prezzo da soli perdono dopo i costi:
  prove 1, 3, 10, 46, 66, 150, 192).
* **Stima onesta su 1.000 USDT**: probabilità **0,04** che una delle due varianti passi l'esame; se passa, a rischio di G1 circa +30% l'anno = +300 USDT, ma in coppia con F5 e G1
  tolti i doppioni circa +100 USDT. **Atteso circa 8 USDT l'anno** (4% × 200). Costo del lavoro: nessun dato nuovo da scaricare.

## 2. Dati e definizioni (nessuna interpretazione libera)
Solo `vault.pannello_sviluppo()` (mai oltre il **31 dicembre 2024**; nessun file `vault_`, nessun `aperture.json`). Campi del pannello: `open`, `high`, `low`, `close`, `quote_volume`
(giorni × monete). Derivati, fissi:
* `returns[t] = close[t]/close[t−1] − 1`; `vwap[t] = (high+low+close)/3` (il pannello non ha il volume in monete: **proxy dichiarato**); `volume[t] = quote_volume[t]/vwap[t]`;
  `adv{d}[t]` = media di `quote_volume` sui d giorni fino a t compreso (volume in dollari); `cap` non esiste.
* **Formule**: le **82** dell'appendice A.1 dell'articolo **senza** `IndNeutralize` e senza `cap`, cioè i numeri 1-101 **tranne** 48, 56, 58, 59, 63, 67, 69, 70, 76, 79, 80, 82, 87, 89, 90,
  91, 93, 97, 100 (19 escluse: servono i settori o la capitalizzazione, che non abbiamo per le monete). Testo preso così com'è dall'articolo (versione arXiv 1601.00991, pdf), senza correggere.
* **Operatori** come in A.1 dell'articolo, con queste scelte fisse: finestra non intera → parte intera inferiore (lo dice l'articolo); `rank(x)` = rango percentile (0-1, i pari a media)
  fra le monete dell'universo del giorno con valore valido; `ts_rank(x,d)` = rango percentile dell'ultimo valore fra gli ultimi d (pari a media); `scale(x)` = x/Σ|x| fra le monete
  del giorno; `decay_linear` pesi d, d−1, …, 1 divisi per la somma; `correlation`/`covariance`/`stddev` campionarie sugli ultimi d giorni (varianza zero → vuoto); `signedpower(x,a)` =
  segno(x)·|x|^a; `^` come potenza; `?:` come condizione; divisione per zero → vuoto; un vuoto in ingresso dà vuoto in uscita; `delay`, `delta`, `sum`, `product`, `min`, `max`,
  `ts_argmax`, `ts_argmin` come in A.1. Una formula è **disponibile** per una moneta e un giorno solo se tutte le sue finestre hanno dati pieni.
* **Tempo**: il segnale del giorno t usa i dati fino alla chiusura del giorno **t−1** (il «oggi» della formula è t−1) e la posizione si prende all'apertura delle 00:00 del giorno t,
  come G1 (`PRIMA.md`).
* **Universo**: le stesse 100 monete per giorno di G1 (`PRIMA.md`, universo `terza.pannello_settimane`/`seconda.universo`); le finestre guardano la storia della moneta anche prima
  del suo ingresso nell'universo; i ranghi fra le monete solo dentro l'universo del giorno.

## 3. La procedura (fissa)
**Ogni primo giorno del mese M, dal 1° luglio 2021** (prima: 180 giorni di formule disponibili dal 3 gennaio 2021; niente trading prima), per ogni formula a (82):
1. **Punteggio di addestramento** sui 180 giorni **prima** del giorno 1 di M: ogni giorno d, rendimento «lungo-corto» = media dei rendimenti del giorno (quelli che usa il motore di G1) del quinto
   alto del segnale della formula a **meno** quella del quinto basso, pesi uguali, senza costi, fra le monete dell'universo con segnale disponibile (almeno 20); punteggio `z = media/deviazione standard × √180`.
2. **Segno**: se `z < 0` la formula entra capovolta (segnale = −formula). L'ordine è per `|z|`.
3. **Varianti (le sole due)**: **A** le 10 formule con `|z|` più alto; **B** tutte le formule con `|z| ≥ 2`, ma almeno 3 (se sono meno di 3, in quel mese nessuna posizione: contanti).
4. **Segnale composto** del giorno = media dei ranghi cross-section delle formule scelte (col segno), sulle monete con almeno la metà delle formule disponibili. Poi **il motore di G1**: quintili con
   la banda 20% entrata / 40% uscita, pesi inverso della volatilità a 30 giorni, ogni lato al 100% (200%), ordine limite all'apertura per un'ora poi a mercato (come la prova 56),
   funding vero, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre). Le formule scelte restano ferme tutto il mese; la banda tiene le posizioni
   da un mese all'altro se la moneta resta sotto la soglia di uscita nel nuovo segnale.
5. **Periodo**: dal 1° luglio 2021 al 31 dicembre 2024 (circa 1.280 giorni, circa 183 settimane). Anni: 2021 è mezzo anno e si dice.
Conto delle prove: **+2** (A e B), nuova famiglia «catalogo di formule». Nessuna altra variante dopo i risultati; numeri di soglia (180 giorni, 10 formule, |z| 2, 20 monete) scritti ora e mai cambiati.

## 4. Cosa si misura
Per A e B e per **F5 e G1 sugli stessi giorni** (F5 dal suo motore o da `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai dal file della ventiquattresima, voce P44; G1 dalla serie
«57 G1» di `asticella.serie_nuove()`): composto, Sharpe, volatilità, discesa a fine giorno e a fine settimana, ogni anno, spese e funding l'anno, giro medio, correlazione con F5 e con G1,
**quali formule sono state scelte più spesso** (elenco, e quante volte il segno è stato capovolto), mesi senza posizione. Esame in vigore: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`
(Sharpe corretto 0,80, ogni anno positivo, t robusto da 3, settimane efficaci, V simmetrica).

## 5. Controllo contro il caso (parte nascosta)
100 giri (semi = numero della prova + i): ogni mese le formule sono estratte **a caso** (10 per A; per B tante quante ne ha scelte la procedura vera quel mese), con segno a caso, stesso motore. Percentile
dello Sharpe di A e di B fra i 100 giri. Il risultato vale solo se sopra il **95° percentile**; altrimenti «la scelta in avanti non aggiunge niente al catalogo» (si scrive anche se l'esame passa).

## 6. Cancello 0 contro F5 e G1 (prima di ogni rendimento)
Lezione delle prove 189-196: **non** la quota di monete in comune su qualunque lato (con liste di metà universo viene 50% per costruzione).
1. **Quota sullo stesso lato**: media dei giorni (G1: giornaliera) e dei lunedì (F5) del rapporto fra monete lunghe (corte) in comune e lunghe (corte) della variante; a caso circa 25%.
   **Si ferma («è G1 o F5 con un altro nome») se ≥ 45%** per A o per B contro G1 o F5.
2. **Correlazione per rango** (Spearman, media dei giorni) del segnale composto con il segnale di G1 (−funding dei 7 giorni, `sesta.funding_7`) e con quello di F5 sui lunedì: **si ferma se ≥ 0,40**;
   se **≤ −0,40** si scrive «è il contrario di F5/G1» (prova 193: −0,4) e **non si ferma**, ma conta la regola delle compagne in sezione 7.
3. **Parentela con le inversioni già bocciate** (prove 24, 67, 85, 192): correlazione per rango del segnale composto con il rendimento di 1 giorno e di 7 giorni: **si ferma se |ρ| ≥ 0,80**
   («è l'inversione/il momento con un altro nome»). Descrittivo: giro medio giornaliero (se oltre il 40% del capitale al giorno si dice «costi da inversione»).
Se si ferma, nessun rendimento: si scrive e basta (come le prove 190 e 196).

## 7. «Promettente» e regola delle compagne
**Promettente** (A o B; tutte): cancello 0 passato; esame in vigore passato **oppure** (regola del 15 dicembre, `DUECENTOVENTIQUATTRESIMA.md`) accanto a F5 e a G1 con **80% base + 20% candidata** (ribilancio
settimanale senza costo aggiuntivo; candidata portata a settimane): Sharpe della miscela ≥ 0,10 sopra la base, discesa non più profonda, anni negativi non di più, Sharpe sopra quello della base + 20% Bitcoin, e
sopra il 95° percentile della miscela con le settimane della candidata mescolate (200 giri); sopra il 95° percentile del controllo contro il caso (sezione 5). La conferma su un periodo diverso **non si apre**: il
2025-2026 resta chiuso (`research/VAULT.md`); si scrive «passa la scelta, conferma da fare» e decide la sessione principale dopo la revisione.

## 8. Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, serie giornaliere e settimanali di A e B (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare), elenco mensile delle formule scelte,
numeri del cancello 0; A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto o stampato.

## Riga del registro proposta
`AL: le 82 formule senza settori di «101 Formulaic Alphas» (Kakushadze 2016) scelte ogni mese sui 180 giorni prima (A le 10 migliori, B quelle con |z| ≥ 2), segnale a ranghi nel motore di G1; controllo con scelta a caso; sviluppo dal 1 luglio 2021 al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0507, Kakushadze 2016, «101 Formulaic Alphas»; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_alpha101_famiglia_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).

## Chiuso prima del calcolo (17 dicembre 2026, sessione principale, dopo la verifica e prima di ogni rendimento)
* **Il testo delle formule**: l'articolo pubblico arXiv 1601.00991 (pdf scaricato dalla sessione principale il 17 dicembre, sha256 che
  comincia per `1f9c21afe32dcb3e`), appendice A, trascritto in testo con `pdftotext -layout` **fuori dal repository**. L'articolo dice che
  le formule dell'appendice A restano di WorldQuant LLC, con i diritti: per questo né il testo né il codice che le traduce entrano nel
  repository pubblico. Il codice delle formule sta in `research/data/alpha101/` (fuori da git); il programma della prova lo importa se c'è e
  scrive l'impronta del file; nel repository restano solo i risultati e il resto del programma.
* **Nessuna formula usa i dati del giorno stesso**: tutte si calcolano con i dati chiusi fino al giorno prima e si eseguono il giorno dopo
  (le quattro dell'articolo «delay-0», 42, 48, 53 e 54, diventano «delay-1» come le altre; la 48 è comunque esclusa).
* Il volume in dollari medio `adv{d}` è il volume in dollari del pannello; `vwap` = (alto + basso + chiusura) / 3, come già scritto.
