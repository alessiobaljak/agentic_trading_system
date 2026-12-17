# Prova 250 (TK): il valore «da teoria del prospetto» di ogni moneta, a settimana come F5 (long le monete col valore più basso, short le più alte)

Bozza dello scout del 17 dicembre 2026 (libreria del proprietario, riga LIB-0655), **scritta prima di ogni calcolo**; nessun rendimento guardato. La esegue strategy-researcher (prima in modalità
verifica: i nomi dei campi si chiudono lì e si ricommittano prima del calcolo); giudizio di backtest-auditor se promettente. Numero e commit li dà la sessione principale.

## Il perché
* **Fonte**: «A Prospect Theory Model for Predicting Cryptocurrency Returns» (autori non verificati da qui; ricodificato su paperswithbacktest.com, dati 2014-2020): le monete il cui passato a 30 giorni ha un «valore
  di prospettiva» alto (rendimenti molto positivi e rari, pesati con la probabilità distorta di Tversky e Kahneman 1992) rendono poco dopo; le basse rendono molto. Base teorica: Barberis,
  Mukherjee e Wang, Review of Financial Studies 2016 (azioni). Il motore dichiarato è il peso delle probabilità: chi compra le monete che sembrano biglietti della lotteria (poche
  giornate enormi) le paga troppo. **Dai test del paper**: vale anche dopo mercato, dimensione e momento.
* **Chi perde dall'altra parte**: i compratori al dettaglio con leva che comprano le monete che «possono fare +50%» dopo averne viste salire alcune (Auer e altri, BIS, LIB-0013:
  i piccoli entrano dopo i rialzi). Il guadagno è pagare di meno la lotteria.
* **Non già provato** (registro controllato il 17 dicembre con `--cerca`: prospect, Barberis, Tversky, lotteria, MAX, asimmetria, rischio al ribasso, volatilità propria): le prove vicine sono
  66 MAX (solo il giorno migliore, no), 150 asimmetria dai minuti (no), 189 rischio al ribasso (no), 196 volatilità propria (no), 9 «lotteria» (G2, acquisti aggressivi). **Nessuna** usa la somma
  pesata con probabilità distorte dell'intera distribuzione di 30 giorni; il paper dice che il peso della probabilità è il motore, che MAX e asimmetria vedono solo in parte.
* **Dubbi scritti prima**: (1) se il valore è quasi una funzione di MAX o dell'asimmetria (già no), la prova si ferma al cancello 0; (2) il paper è su 2014-2020 con le monete piccole non vendibili:
  qui solo 100 monete con perpetuo; (3) le famiglie vicine hanno tutte fallito dal 2021.
* **Stima onesta su 1.000 USDT**: se riesce come F5 per rendimento di un quinto (+25% l'anno a 200%) = +250 USDT; probabilità **0,05** (famiglia vicina quattro volte bocciata). **Atteso circa 6 USDT l'anno.**

## Dati
Solo il pannello di sviluppo (`research/src/vault.py`, `pannello_sviluppo()`; chiusure, apertura, volume in dollari giornalieri, funding), mai oltre il **31 dicembre 2024**. Nessun dato nuovo da
scaricare, nessun file `vault_`, nessuna lettura dopo il 31 dicembre 2024.

## Base: F5 com'è (riferimento, dal suo motore)
Come nella bozza `regole_f5_rischio_comune_2026-12-16.md`: `pan = vault.pannello_sviluppo()`, `ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)`, `lun = ps["lunedi"] - pan["t0"]`,
`sig = ot.sigma_30(pan, lun)`, `S7 = se.funding_7(pan, lun)`, `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`. Serie di F5 per il confronto: solo quella del suo motore, con controllo di
parità su `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (scarto settimana per settimana scritto). Stessi lunedì, stesso universo `ps["U"]` (100 monete), stessa banda 20%/40%, pesi
inverso della volatilità a 30 giorni, ogni lato 100% (200%), quantità ferme dal lunedì al lunedì, ordini limite come la 56, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL
e 0,02% sulle altre), funding vero. **Cambia solo il segnale `ct`** (la riga che F5 riempie con −funding a 7 giorni).

## Il segnale (fisso)
Per ogni lunedì k e moneta i dell'universo, con le **30 giornate piene prima del lunedì** (giorni k−30 … k−1, chiusure note):
1. Rendimento semplice giornaliero `r(i,t) = chiusura(t)/chiusura(t−1) − 1`. Rendimento del mercato `m(t)` = media dei `r(·,t)` delle monete dell'universo, **pesata** con il volume in dollari medio dei 30 giorni
   (il capitale di mercato non c'è nel pannello: il volume è la scelta scritta qui). Eccesso `x(i,t) = r(i,t) − m(t)`. Meno di 25 eccessi validi: moneta fuori per quella settimana.
2. Ogni eccesso ha probabilità 1/n (n = numero di giorni validi). Eccessi positivi in ordine decrescente `y(1) ≥ y(2) ≥ …` e negativi in ordine crescente `z(1) ≤ z(2) ≤ …` (gli zeri si ignorano).
3. Pesi di decisione: `π+(j) = w+(j/n) − w+((j−1)/n)` per i positivi, `π−(j) = w−(j/n) − w−((j−1)/n)` per i negativi, con `w(p) = p^g / (p^g + (1−p)^g)^(1/g)`; **A**: g = 0,61 per i positivi e 0,69 per
   i negativi (Tversky e Kahneman 1992); **B (controllo del motore)**: g = 1 (nessuna distorsione, quindi π = 1/n).
4. Utilità: `v(x) = x^0,88` se x ≥ 0, `v(x) = −2,25·(−x)^0,88` se x < 0. **Valore** `TK(i) = Σ π+(j)·v(y(j)) + Σ π−(j)·v(z(j))`.
5. **Verso (deciso qui, quello del paper)**: long il quinto con TK **più basso**, short il quinto con TK **più alto** (`ct = −TK`: più alto = più voglia di comprare, come per F5 con −funding).
Il resto come F5 (quinti con banda 20/40, pesi inverso σ30, 20 monete almeno per lato: sotto 20 monete con il segnale la settimana si salta e si scrive).

## Le 2 varianti (fisse, nessun'altra dopo i risultati)
**A** valore con probabilità distorte (g 0,61 e 0,69); **B** stesso calcolo con probabilità vere (g = 1; controllo, ma è una variante e conta). Famiglia nuova: conto delle prove **+2**.

## Periodo
Dal lunedì 4 gennaio 2021 (se mancano 30 giorni di storia si scrive il primo lunedì buono) all'ultimo lunedì la cui settimana finisce entro il **31 dicembre 2024** (circa 208 settimane). Dal 1° gennaio 2025:
**periodo chiuso** (`research/VAULT.md`), si apre una volta sola per una prova che ha passato esame e revisione, con lo stesso codice.

## Cancello 0 contro F5 e G1 (prima di ogni rendimento, media sui lunedì)
1. **Quota sullo stesso lato** con F5 (long di TK che sono long in F5; short che sono short; a caso circa 25%): **si ferma** se sopra 35% su un lato. Lo stesso con la lista di **G1 del lunedì** (stesso quinto e
   stesso lato di G1 il giorno del lunedì): si ferma se sopra 35%. (Non si usa la quota su qualunque lato: lezione delle prove 189-196.)
2. **Correlazione per rango** di `ct` con il punteggio di F5 (−funding a 7 giorni) e con quello di G1 (stesso segno): **si ferma** se in valore assoluto sopra 0,30; se sotto −0,30 si scrive «è il contrario di F5».
3. **Già provata**: correlazione per rango di `ct` con il rendimento a 30 giorni, con −MAX (giorno migliore dei 30 giorni, prova 66), con −asimmetria dei rendimenti a 30 giorni, con −volatilità a 30 giorni, con
   ln(volume dollari a 30 giorni): **si ferma** se una è sopra 0,70 in valore assoluto (scrivere quale: «è la 66», «è la dimensione», ecc.).
4. Descrittivi: numero medio di monete per lato; correlazione per rango fra A e B.

## Cosa si misura e come si giudica
Per F5 ricalcolata, A e B **sugli stessi lunedì**: composto l'anno, Sharpe a 52 settimane, volatilità, discesa a fine settimana, ogni anno 2021-2024, spese e funding l'anno, giro medio, correlazione con F5
e con G1 (G1 composta a settimane lunedì-domenica dal suo motore `cinquantaduesima.conto`), correlazione con Bitcoin, quota del guadagno dal lato long e dal lato short, conto senza le 5 monete che pesano di più.
Differenza settimana per settimana con F5 (media e t robusto di Newey e West). Esame in vigore: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto da 0,80, ogni anno positivo,
t da 3, V simmetrica e settimane efficaci; `research/programma6/ASTICELLA.md` sezione 7), con F5 da sola accanto.
**Controllo contro il caso**: 100 giri (semi = numero della prova + i) con `ct` mescolato fra le monete dentro la stessa settimana; lo Sharpe di A deve stare sopra il 95° percentile.
**Verso inverso** (long TK alto): solo descrittivo, non una variante.
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo): 1. cancello 0 passato; 2. esame in vigore passato (se perde un anno, vale la **regola delle compagne** del punto 3); 3. **regola delle compagne**
(15 dicembre, prova 224): la serie settimanale mescolata accanto a F5 con quote fisse **90/10, 80/20, 70/30**, ribilanciata ogni lunedì, batte in Sharpe e non peggiora la discesa di più di 5 punti sia F5 da sola sia
F5 + 20% Bitcoin, in tutte e tre le quote; 4. Sharpe sopra il 95° percentile del caso; 5. Sharpe almeno 0,10 sopra F5 sulle stesse settimane **oppure** correlazione con F5 sotto 0,5 e regola delle compagne superata;
6. differenza con F5 positiva anche senza la settimana migliore; 7. il verso inverso non migliore.
«Promettente» non è «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`; le serie di F5, A e B sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare); le 2 varianti in `research/trials/`;
le settimane saltate e perché. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`TK: il valore da teoria del prospetto (30 giorni di eccessi sul mercato, probabilità distorte di Tversky-Kahneman; paper della libreria LIB-0655, Barberis-Mukherjee-Wang 2016), a settimana come F5: long il quinto più basso, short il più alto; A probabilità distorte, B vere; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0655; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_teoria_prospetto_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
