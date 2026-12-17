# Prova 249 (CP): le coppie di monete cointegrate dentro lo stesso settore, scelte ogni lunedì e tenute una settimana

Bozza dello scout del 17 dicembre 2026 (libreria del proprietario, righe LIB-0204, LIB-0211, LIB-0666), **scritta prima di ogni calcolo**; nessun rendimento guardato. La esegue strategy-researcher
(prima in modalità verifica); giudizio di backtest-auditor se promettente. Numero e commit li dà la sessione principale. **Entra accanto a F5 come compagna (neutra al mercato per costruzione), mai al suo posto.**

## Il perché
* **Fonti**: Engle e Granger, Econometrica 1987 (due prezzi che si muovono insieme in lungo periodo: il residuo della regressione ritorna alla media); Vidyamurthy, «Pairs Trading», Wiley 2004;
  tre studi nella libreria su monete: «Copula-Based Trading of Cointegrated Cryptocurrency Pairs» (arXiv 2305.06961), «Designing Efficient Pair-Trading Strategies Using Cointegration» (arXiv 2211.07080,
  prezzi azionari indiani: coppie dello stesso settore guadagnano di più), «Constructing Cointegrated Cryptocurrency Portfolios for Statistical Arbitrage» (scheda paperswithbacktest). I rendimenti dichiarati dagli studi non contano:
  si prova sui nostri dati con le nostre spese.
* **Che cosa c'è di nuovo rispetto alla prova 40** (le coppie «che si allontanano», z del rapporto a 1 giorno, entrata a 2, uscita a 0,5, 874 operazioni, media +0,58% ma in calo ogni anno, Sharpe corretto 0,00): là la coppia
  era scelta **senza** un controllo di cointegrazione (qualunque coppia), il segnale era a 1 giorno, le uscite a regola. Qui la coppia si sceglie **solo** se il residuo dei 90 giorni passa il controllo di Dickey e Fuller e ha
  una mezza vita corta, si mette dentro **lo stesso settore** (stessa storia economica: stesso tipo di compratori) e si tiene una settimana intera (meno giro, meno spese). Altre prove vicine: 142 e 143 (G1 e momento dei settori:
  rango dentro il settore, non coppie), 52 B1 (beta). **Nessuna prova ha usato un test di cointegrazione** (`--cerca cointegr`, `pairs`, `coppie`, `Engle`: solo la 40).
* **Chi perde dall'altra parte**: chi compra in fretta la moneta del settore che sta già salendo da sola (i compratori inseguono la moneta più visibile) e lascia indietro la sorella; la coppia
  vende il rialzo isolato e compra il ritardo (Gatev, Goetzmann e Rouwenhorst, RFS 2006: le coppie azionarie guadagnavano per la liquidità offerta; poi l'effetto è sceso).
* **Dubbi scritti prima**: (1) con 100 monete e un controllo al 5% su circa 500 coppie dello stesso settore, **25 coppie passano per caso**: per questo il controllo contro il caso qui sotto è la parte più importante;
  (2) le monete cambiano storia (la mezza vita può restare «corta» per caso e poi saltare); (3) due gambe sono quattro operazioni a settimana per coppia, spese 2×0,07% a giro; (4) nelle crisi tutte le coppie perdono
  insieme (correlazione 1).
* **Stima onesta su 1.000 USDT**: se riesce con un rendimento lordo di +0,5% a settimana per coppia con 10 coppie (esposizione 100% per lato) e spese 0,3% a coppia a settimana: circa +10% l'anno netto a 200% = +100 USDT;
  probabilità **0,08** (la 40 è finita a zero). **Atteso circa 8 USDT l'anno**; valore vero come compagna (correlazione con F5 attesa vicino a zero).

## Dati
Solo il pannello di sviluppo (`pannello_sviluppo()`: chiusure giornaliere, funding), mai oltre il **31 dicembre 2024**; settori: `research/programma7/ottantesima.py` (`settore_di`, file `coingecko_settori.json`,
settori meme, intelligenza artificiale, giochi, finanza decentralizzata, reti, ecc. della prova 142; la voce «altro» **non** forma coppie; settore con meno di 5 monete nell'universo della settimana: saltato). Nessun dato
da scaricare, nessun file `vault_`, nessuna lettura dopo il 31 dicembre 2024.

## Base: F5 com'è (riferimento)
Come nella bozza `regole_f5_rischio_comune_2026-12-16.md` (`duecentododicesima.prepara()`: stessi lunedì, universo `ps["U"]` di 100 monete, F5 al 200%, ordini limite come la 56, costi confermati, funding vero); serie con
controllo di parità su `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`.

## La regola (fissa)
Ogni lunedì k alle 00:00 UTC, con le **90 chiusure giornaliere dei giorni k−90 … k−1** (note) delle monete `ps["U"]`:
1. **Candidate**: ogni coppia (i, j) di monete dello stesso settore (**A**) o di tutto l'universo senza «altro» (**B**), entrambe con 90 chiusure valide.
2. **Regressione**: `ln P_i(t) = a + b·ln P_j(t) + e(t)` per minimi quadrati; **b** tra 0,5 e 2 (altrimenti la coppia non è ammessa: il cambio di taglia non è un'equivalenza).
3. **Controllo**: sul residuo `e(t) = φ·e(t−1) + u(t)` (senza intercetta): t di Dickey e Fuller = (φ − 1)/errore standard di φ; la coppia passa se **t ≤ −3,34** (valore critico di Engle e Granger al 5% per 2 serie e circa 90
   punti) e **0 < φ < 1** e mezza vita `−ln 2 / ln φ` **fra 1 e 10 giorni**, e la correlazione dei rendimenti giornalieri dei 90 giorni **almeno 0,6**.
4. **Scelta**: le coppie che passano in ordine di t (più negativo prima); si prendono **fino a 10 coppie**, ogni moneta in una sola coppia (si salta una coppia se una delle due monete è già presa).
5. **Segnale**: `z = (e(k−1) − media dei 90 e) / deviazione standard dei 90 e` (la chiusura di domenica). Si entra se `|z| ≥ 2,0`; altrimenti la coppia non lavora quella settimana.
   z ≤ −2: i è sotto la linea → **long i, short j**; z ≥ +2: **short i, long j**.
6. **Taglia**: ogni coppia attiva pesa 10% del capitale per gamba lunga e `10% · b` per gamba corta (b della regressione, quindi neutra rispetto al cambio di rapporto); con 10 coppie attive ogni lato è circa 100%
   (200%). Meno coppie = meno esposizione (si scrive la media).
7. **Esecuzione**: all'apertura del lunedì (entrata) fino all'apertura del lunedì dopo (uscita di tutto; se la coppia è ancora scelta con |z| ≥ 2 si riapre: ogni giro si paga per intero). Ordini limite come la 56
   (un'ora, poi a mercato), costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre), funding vero su ogni gamba.
8. Nessun stop in settimana, nessun'altra uscita.

## Le 2 varianti (fisse, nessun'altra dopo i risultati)
**A** coppie dentro lo stesso settore; **B** coppie da tutto l'universo senza «altro». Famiglia nuova «coppie cointegrate»: conto delle prove **+2**. Fissi: 90 giorni, t ≤ −3,34, mezza vita 1-10 giorni, |z| ≥ 2, 10 coppie.

## Periodo
Dal lunedì 4 gennaio 2021 (se mancano 90 giorni di storia, si scrive il primo lunedì buono) all'ultimo lunedì la cui settimana finisce entro il **31 dicembre 2024** (circa 208 settimane). Dal 1° gennaio 2025: **periodo
chiuso** (`research/VAULT.md`), si apre una volta sola per una prova che ha passato esame e revisione, con lo stesso codice.

## Cancello 0 contro F5 e G1 (prima di ogni rendimento, media sui lunedì)
1. **Quota sullo stesso lato** (monete long di CP che sono long in F5 e short che sono short; a caso circa 25%): **si ferma** se sopra 35% su un lato; lo stesso con la lista di G1 del lunedì.
2. **Correlazione per rango**, sulle monete scambiate, fra il segno della posizione di CP (+1 long, −1 short) e il punteggio di F5 (−funding a 7 giorni) e di G1 (stesso segno): **si ferma** se in valore assoluto sopra 0,30;
   sotto −0,30 si scrive «è il contrario di F5».
3. **Già provata**: correlazione per rango del segno della posizione con il rendimento dei 7 giorni prima: sopra 0,6 in valore assoluto = «è l'inversione a una settimana» (prove 192 e 67/85): si ferma. Quota di coppie in
   comune con la 40 non si calcola (la 40 usa un'altra regola).
4. **Numero di coppie**: se in media sotto 3 coppie attive a settimana, si ferma e si scrive «troppo poche» (inconcludente).
5. Descrittivi: coppie che passano il controllo per settimana (media), quante attive, beta medio del paniere verso il Bitcoin, quota del settore più frequente.

## Cosa si misura e come si giudica
Per F5 ricalcolata, A e B **sulle stesse settimane**: composto l'anno, Sharpe a 52 settimane, volatilità, discesa, ogni anno 2021-2024, spese e funding, giro, correlazione con F5 e con G1 (composta a settimane
lunedì-domenica dal suo motore) e con il Bitcoin, quota di coppie che a fine settimana sono tornate verso la linea (descrittivo), operazioni in totale, differenza con F5 e t robusto di Newey e West. Esame in vigore:
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/ASTICELLA.md` sezione 7).
**Controllo contro il caso (la parte decisiva)**: 100 giri (semi = numero della prova + i) in cui il controllo di cointegrazione si salta e le **coppie sono scelte a caso** fra le coppie dello stesso settore (A) o
dell'universo (B), con lo stesso numero di coppie attive e la stessa regola di z; lo Sharpe di A e B deve stare sopra il 95° percentile. **Controllo del tempo**: le coppie scelte con la finestra spostata indietro di 90 giorni
(k−180 … k−91) ma con z di oggi (la cointegrazione deve «durare»): solo descrittivo.
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo): 1. cancello 0 passato; 2. dopo i costi rendimento positivo, **ogni anno positivo** 2021-2024, t robusto da 3, Sharpe corretto da 0,80; **oppure**
**regola delle compagne** (15 dicembre, prova 224): serie CP settimanale accanto a F5 con quote fisse 90/10, 80/20, 70/30 ribilanciate ogni lunedì, batte in Sharpe e non peggiora la discesa di più di 5 punti sia F5 da sola sia F5 + 20%
Bitcoin, in tutte e tre le quote; 3. Sharpe sopra il 95° percentile dei giri a caso; 4. correlazione con F5 sotto 0,5; 5. il guadagno resta senza le 3 migliori settimane e senza il settore più frequente.
«Promettente» non è «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`; serie di F5, A, B sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare); le 2 varianti in `research/trials/`; elenco delle
coppie scelte per settimana (file a parte, non a schermo). A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`CP: coppie di monete cointegrate (Dickey-Fuller sul residuo a 90 giorni, mezza vita 1-10 giorni, z ≥ 2) dentro lo stesso settore (A) o in tutto l'universo (B), tenute una settimana, neutre per taglia (Engle-Granger 1987; librerie LIB-0204, 0211, 0666); sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0204, 0211 e 0666; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_coppie_cointegrate_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).

## Chiuso prima del calcolo (17 dicembre 2026, sessione principale, dopo la verifica e prima di ogni rendimento)
* **Il verso della coppia**: nella regressione `ln P_i = a + b·ln P_j` la moneta **j è quella con il volume in dollari più alto nei 90
  giorni** della stima (la più liquida fa da riferimento); una sola regressione per coppia (non si prova il verso più favorevole).
* **La taglia delle gambe**: neutra rispetto al rapporto: la moneta i pesa sempre il 10% e la moneta j sempre il 10% × b, qualunque sia il
  lato (long i e short j se z ≤ −2; short i e long j se z ≥ +2).
* Errore standard di φ con n−1 gradi di libertà; scarto tipo di z sui 90 punti della regressione (ddof 0); il giro pagato per intero con
  righe di pesi alternate nel motore ufficiale; il caso con coppie scelte a caso fra quelle con b ammesso e |z| almeno 2, senza monete
  ripetute, nello stesso numero delle coppie vere della settimana; le miscele con F5 ribilanciate ogni lunedì senza spese; il controllo
  della finestra spostata solo descrittivo.
