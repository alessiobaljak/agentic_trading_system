# Prova 237 (FC): F5 con gli stessi acquisti e le stesse vendite, ma con i pesi che tolgono il rischio in comune (varianza minima del paniere intero)

Bozza dello scout del 16 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**; nessun rendimento guardato. La esegue strategy-researcher (prima in modalità
verifica: i nomi dei campi del pannello si chiudono lì e si ricommittano prima del calcolo); giudizio di backtest-auditor se promettente. **Variante di F5: entra accanto, mai al suo
posto.** 

## Il perché
* **Il problema vero di F5 al 300% sono i tre stop e la discesa, e vengono «da tutto il paniere, non da una moneta»** (prova 187, `MIGLIORARE_F5.md` voce 3). Quindi dal rischio in
  comune: le 20-28 monete corte (e le lunghe) si muovono insieme, soprattutto nelle giornate di panico e di rialzo violento. I pesi di F5 (inverso della volatilità a 30 giorni,
  prova 8) trattano ogni moneta da sola e **ignorano la correlazione**: due monete che si muovono uguale pesano come due indipendenti.
* **Non già provato** (registro controllato il 16 dicembre con `--cerca`: pesi, correlazion, varianza minima, HRP, risk parity, Avellaneda, inversa, downside: nessuna prova usa la correlazione fra
  le monete per i pesi). Le prove vicine cambiano altro: 8 (volatilità), 61 e 187 (tetto per moneta), 86 e 223 (neutra al mercato: **una sola** misura, il beta verso Bitcoin), 142 (rango dentro il
  settore: cambia le monete, e peggiora: 1,49 contro 1,98), 186 (segnale diviso per il rischio: cambia le monete), 212 e 213 (pesi con la forza del segnale). **Qui le monete restano quelle di F5
  (stessi acquisti e stesse vendite, stesso segnale, stessa banda): cambia solo quanto pesa ciascuna.** Il segnale che dà il guadagno (la folla che paga) non si tocca.
* **Fonti**: Clarke, de Silva e Thorley, «Minimum-Variance Portfolios in the U.S. Equity Market», Journal of Portfolio Management 2006 (a pari rendimento atteso il rischio scende molto);
  Avellaneda e Lee, «Statistical arbitrage in the U.S. equities market», Quantitative Finance 2010 (le coppie e i panieri long-short guadagnano di più se il rischio dei fattori comuni è tolto);
  Ledoit e Wolf, «Honey, I shrunk the sample covariance matrix», Journal of Portfolio Management 2004 (la matrice va ridotta verso la diagonale); **contro**: DeMiguel, Garlappi e Uppal,
  «Optimal versus naive diversification», Review of Financial Studies 2009 (con poche osservazioni il peso uguale batte i pesi ottimizzati: la ragione per i limiti stretti qui sotto).
  Fatto nostro: la revisione della prova 185 ha visto che **metà del suo vantaggio veniva dal pesare di più le monete meno volatili**: i pesi contano, e questa variante li sceglie con una regola
  scritta prima e senza guardare quel numero (nessun parametro è stato messo dopo averlo visto).
* **Chi perde dall'altra parte**: invariato (la folla con la leva sulle monete con funding alto). Cambia solo che il portafoglio prende lo stesso premio con meno rischio in comune.
* **Dubbi scritti prima**: (1) la correlazione stimata sul passato cambia nelle crisi (va a 1): il vantaggio può sparire proprio quando serve; (2) i pesi ottimizzati si concentrano su poche
  monete: per questo i limiti per moneta (da metà al doppio, e un secondo caso più largo); (3) se il paniere ha poca correlazione fra le sue due metà, il guadagno è piccolo.
* **Stima onesta su 1.000 USDT**: se riduce la volatilità del 10% a pari rendimento, a pari rischio sono circa +10% di rendimento: circa +10 punti l'anno su F5 al 300% (+100 USDT; +60% è la stima
  centrale di `MIGLIORARE_F5.md`, quindi +6 punti = +60 USDT). Probabilità **0,12** (DeMiguel e la correlazione che cambia). **Atteso circa 8 USDT l'anno.**

## Dati
Solo il pannello di sviluppo del repository (`research/src/vault.py`, `pannello_sviluppo()`), mai oltre il **31 dicembre 2024**: chiusure giornaliere (le stesse da cui `ottava.sigma_30` calcola la
volatilità), funding, volume, universo (`terza.pannello_settimane`). Nessun dato nuovo da scaricare, nessun file `vault_`, nessuna lettura dopo il 31 dicembre 2024. Conferma da fare prima del
calcolo: quante giornate di prezzo ci sono prima del primo lunedì (4 gennaio 2021).

## Base: F5 com'è (riferimento, ricalcolato dal suo motore)
Come nelle prove 186, 206, 212, 213 (`duecentododicesima.prepara()`): `pan = vault.pannello_sviluppo()`, `ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)`,
`lun = ps["lunedi"] - pan["t0"]`, `sig = ot.sigma_30(pan, lun)`, `S7 = se.funding_7(pan, lun)`, `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata
nel 20%, uscita sotto il 40%, pesi inverso della volatilità, ogni lato 100% (200%), quantità ferme dal lunedì al lunedì, ordini limite come la 56, funding vero, costi confermati (0,05% a mercato,
0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% le altre). La serie di F5 usata per il confronto è quella del suo motore; **controllo di parità** con
`research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (non il file vecchio di `risultati_ventiquattresima`: voce P44 del backlog): si scrive lo scarto settimana per settimana.

## Il peso nuovo (fisso, nessun parametro scelto dopo)
Per ogni lunedì k, con le monete già scelte da F5 (insieme L dei lunghi, insieme S dei corti, quelle con peso diverso da zero in `W5[k]`) e i loro pesi di F5 `w5_i` (ogni lato somma 1):
1. **Rendimenti**: logaritmo di (chiusura di ieri su chiusura del giorno prima) per le **90 giornate piene prima del lunedì k** (giorni k−90 … k−1, tutte chiuse). Una moneta con meno di 60
   rendimenti validi nel periodo: tutta la settimana k tiene i pesi di F5 (si conta e si scrive quante; se sopra il 10% delle settimane si scrive e si guarda se il risultato cambia senza quelle settimane).
2. **Matrice**: `S` = covarianza campionaria delle monete di L e S (a coppie con almeno 60 giornate in comune); `C = 0,5·S + 0,5·diag(S)` (ridotta verso la diagonale, intensità fissa 0,5).
3. **Pesi**: variabili `w_i ≥ 0`; il portafoglio ha posizione `x_i = +w_i` per i lunghi e `x_i = −w_i` per i corti; si minimizza `x' C x` con `Σ w (lunghi) = 1`, `Σ w (corti) = 1` e
   `a · w5_i ≤ w_i ≤ b · w5_i`. **A: (a, b) = (0,5; 2). B: (a, b) = (0,25; 4).** Soluzione con `scipy.optimize.minimize(method="SLSQP")`, partenza `w5`, `ftol = 1e-12`, `maxiter = 500`; se non
   converge (o dà un peso fuori dai limiti oltre 1e-6) la settimana tiene i pesi di F5 (si conta).
4. Il resto è F5: stessi lunedì, stesse monete e stesso lato, ogni lato 100%, quantità ferme una settimana, il cambio dei pesi si paga (ordini limite come la 56). Le monete che F5 tiene dalla
   settimana prima con il suo stato di banda restano (la banda decide **le monete**, i pesi nuovi decidono **quanto**).

## Le 2 varianti (fisse, nessun'altra dopo i risultati)
**A** limiti da 0,5 a 2 volte il peso di F5; **B** limiti da 0,25 a 4 volte. Stessa finestra (90 giorni), stessa riduzione (0,5), stessa famiglia di F5: conto delle prove **+2**.

## Periodo
Dal lunedì 4 gennaio 2021 all'ultimo lunedì la cui settimana finisce entro il **31 dicembre 2024** (lunedì 23 dicembre 2024, settimana fino al 29 dicembre; 208 settimane circa). Dal 1° gennaio
2025: **periodo chiuso** (`research/VAULT.md`), si apre una volta sola per una prova che ha passato esame e revisione, con lo stesso codice.

## Cancello 0 contro F5 (prima di ogni rendimento)
Le monete sono quelle di F5 per costruzione (quota sullo stesso lato 100%: **non** è un motivo di stop, a differenza delle regole che scelgono monete nuove). Il cancello guarda i **pesi**:
1. **Distanza**: media sulle settimane di ½·Σ|peso variante − peso F5| (somma sui due lati, in frazione del capitale per lato). **Si ferma e si scrive «quasi F5» se sotto 5%** per A e per B.
2. **Correlazione per rango dei pesi** con quelli di F5 dentro il lato (media delle settimane e dei due lati): **si ferma se sopra 0,95** (stessa classifica = F5 con un altro nome).
3. **Quota dei pesi sul limite** (monete a `a·w5` o `b·w5`): si riporta; se oltre il 70% in media si scrive «ottimizzazione di bordo» (il risultato è deciso dai limiti, non dalla matrice).
4. Descrittivi: peso massimo per moneta, numero efficace di monete `1/Σw²` per lato, beta settimanale dell'intero paniere verso Bitcoin (F5, A, B), settimane tornate ai pesi di F5.

## Cosa si misura e come si giudica
Per F5 ricalcolata, A e B **sulle stesse settimane**: composto l'anno, Sharpe a 52 settimane, volatilità, discesa a fine settimana, ogni anno 2021-2024, spese e funding l'anno, giro medio,
differenza settimana per settimana con F5 (media e t robusto di Newey e West), correlazione con F5, esame in vigore `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con F5
da sola accanto, conto senza la settimana migliore. **Al 300% con lo stop del conto e la ripartenza il lunedì dopo, come nella 187** (stesso motore): numero di stop e discesa peggiore di F5, A e B.
Descrittivo (non entra nell'esame): rendimento di F5 e delle varianti riportate alla stessa volatilità.
**Controllo contro il caso**: 100 giri (semi = numero della prova + i) in cui, ogni lunedì, la matrice `C` è quella di **un altro lunedì estratto a caso** (le stesse monete); percentile dello Sharpe di A e B.
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo):
1. Sharpe almeno **0,10 sopra quello di F5** sulle stesse settimane; 2. discesa a fine settimana **non più profonda** di quella di F5;
3. differenza con F5 positiva nel composto, in almeno 3 anni su 4 e anche senza la settimana migliore; 4. Sharpe sopra il **95° percentile** dei 100 giri con la matrice a caso;
5. cancello 0 passato; 6. al 300% con lo stop: stop non più numerosi di quelli di F5; 7. esame in vigore: ogni anno positivo, t robusto da 3, Sharpe corretto da 0,80 (come F5 da sola; se F5 da sola non lo
   passa, vale la regola delle compagne del 15 dicembre: la variante non deve peggiorare la base su nessun criterio).
Una variante promettente è «promettente», non «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`; le serie di F5, A e B sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare); le 2 varianti in
`research/trials/`; le settimane tornate ai pesi di F5 e perché. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto o stampato.

## Riga del registro proposta
`FC: F5 con gli stessi acquisti e vendite e i pesi che tolgono il rischio in comune (varianza minima del paniere intero con matrice ridotta, 90 giorni; Clarke-de Silva-Thorley 2006, Avellaneda-Lee 2010, Ledoit-Wolf 2004): A limiti 0,5-2 volte il peso di F5, B 0,25-4 volte; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (16 dicembre 2026)
Regole di strategy-scout del giro delle 20:17, committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_f5_rischio_comune_2026-12-16.md`).
F5 di confronto: dal suo motore sugli stessi lunedì, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
