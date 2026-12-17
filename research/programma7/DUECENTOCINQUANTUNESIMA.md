# Prova 251 (VR): la persistenza propria di ogni moneta (rapporto di varianza di Lo e MacKinlay) decide se seguire o contrariare l'ultima settimana, a settimana come F5

Bozza dello scout del 17 dicembre 2026 (libreria del proprietario, righe LIB-0155, LIB-0153, LIB-0150, LIB-0216), **scritta prima di ogni calcolo**; nessun rendimento guardato. La esegue strategy-researcher
(prima in modalità verifica); giudizio di backtest-auditor se promettente. Numero e commit li dà la sessione principale.

## Il perché
* **Fonti**: Lo e MacKinlay, «Stock market prices do not follow random walks», Review of Financial Studies 1988 (il rapporto di varianza a q giorni dice se i rendimenti sono positivamente o negativamente
  autocorrelati); Urquhart, «The Inefficiency of Bitcoin», Economics Letters 2016 (libreria LIB-0155: il Bitcoin è inefficiente e meno col tempo: l'inefficienza **cambia da moneta a moneta e da periodo a periodo**);
  Hudson e Urquhart, «Technical trading and cryptocurrencies», Annals of Operations Research 2021 (LIB-0024/0153: le regole a tendenza funzionano su alcune monete e non su altre). Il fatto del registro: le prove sul
  momento e sull'inversione **uguali per tutte le monete** hanno dato segni opposti per anni (prove 3, 49, 185, 192, 67, 85); nessuna lascia che **ogni moneta dica il proprio verso** con una misura statistica della sua
  autocorrelazione (le prove 182, 213, 215 imparano per moneta una combinazione di indicatori: cosa diversa, con centinaia di parametri; qui **un solo numero per moneta**, scritto prima).
* **Chi perde dall'altra parte**: nelle monete dove i compratori seguono le notizie a rate (rendimenti che si ripetono, VR > 1) chi vende dopo una salita perde; nelle monete dove i fornitori di liquidità
  compensano gli squilibri (VR < 1) chi insegue la salita perde. La regola prende il lato di chi offre il verso giusto per quella moneta.
* **Non già provato** (registro controllato il 17 dicembre: `Hurst`, `autocorrel`, `persisten`, `varianza`, `Lo` : nessuna prova con il rapporto di varianza; vicine 49 X1 momento a 3 settimane, 192 inversione con volume, 182/213/215).
* **Dubbi scritti prima**: (1) se il rapporto di varianza è stimato con rumore (180 giorni, q = 7: circa 25 settimane non sovrapposte), il rango delle monete è quasi a caso → controllo contro il caso decisivo;
  (2) se in media tutte le monete hanno VR < 1 (inversione), la regola diventa quasi l'inversione a 7 giorni (già no): il cancello 0 lo ferma; (3) in 2021-2024 il mercato ha cambiato regime più volte.
* **Stima onesta su 1.000 USDT**: se funziona come un fattore da +10% l'anno a 200%: +100 USDT; probabilità **0,04** (famiglia di segnali sul solo prezzo, tutte bocciate dal 2021); **atteso circa 4 USDT l'anno**. È
  l'idea più debole delle tre, tenuta perché è l'unica della libreria che cambia il *modo* di usare il prezzo e non solo la finestra.

## Dati
Solo il pannello di sviluppo (`pannello_sviluppo()`: chiusure giornaliere, funding, volume), mai oltre il **31 dicembre 2024**. Nessun dato da scaricare, nessun file `vault_`, nessuna lettura dopo il 31 dicembre 2024.

## Base: F5 com'è (riferimento)
Come nella bozza `regole_f5_rischio_comune_2026-12-16.md`: stessi lunedì, universo `ps["U"]` di 100 monete, banda 20%/40%, pesi inverso della volatilità a 30 giorni, ogni lato 100% (200%), quantità ferme dal lunedì
al lunedì, ordini limite come la 56, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre), funding vero. Serie di F5 dal suo motore con controllo di parità su
`research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`. **Cambia solo il segnale `ct`.**

## Il segnale (fisso)
Per ogni lunedì k e moneta i, con i rendimenti logaritmici giornalieri `r(t) = ln(chiusura(t)/chiusura(t−1))` dei giorni **k−N … k−1** (tutti chiusi):
1. `n` = giorni validi (meno dell'85% di N: la moneta esce per quella settimana); `μ` = media di r; `σ1 = Σ (r(t) − μ)² / (n − 1)`.
2. Rendimenti sovrapposti a q giorni `R(t) = r(t) + … + r(t−q+1)` per ogni t con q giorni validi consecutivi; `m = q·(n − q + 1)·(1 − q/n)`; `σq = Σ (R(t) − q·μ)² / m`.
3. **VR = σq / σ1** (Lo e MacKinlay 1988, forma non distorta). VR > 1: rendimenti che si ripetono; VR < 1: rendimenti che si annullano.
4. `z7` = rendimento dei q giorni prima del lunedì (`R` dell'ultimo giorno k−1) diviso `√q · √σ1` (rendimento standardizzato della settimana appena finita).
5. **Segnale** `ct(i) = (VR − 1) · z7`: positivo se la moneta persiste e ha appena salito, o se è «elastica» e ha appena perso (in entrambi i casi il verso atteso è su); negativo nei casi opposti.
   **Long il quinto con ct più alto, short il quinto con ct più basso** (verso deciso qui). Quinti, banda 20/40, pesi inverso σ30, almeno 20 monete per lato, altrimenti la settimana si salta e si scrive.

## Le 2 varianti (fisse, nessun'altra dopo i risultati)
**A**: N = 180, q = 7; **B**: N = 270, q = 14 (stesso `z7` sui q giorni). Famiglia nuova: conto delle prove **+2**.

## Periodo
Dal lunedì 4 gennaio 2021 (se mancano N giorni di storia, si scrive il primo lunedì buono: le monete entrano man mano; con 270 giorni B parte più tardi, **si confronta con F5 solo sulle stesse settimane di B**)
all'ultimo lunedì la cui settimana finisce entro il **31 dicembre 2024**. Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`), si apre una volta sola per una prova che ha passato esame e revisione, con lo stesso codice.

## Cancello 0 contro F5 e G1 (prima di ogni rendimento, media sui lunedì)
1. **Quota sullo stesso lato** con F5 e con la lista di G1 del lunedì (a caso circa 25%): **si ferma** se sopra 35% su un lato.
2. **Correlazione per rango** di `ct` con il punteggio di F5 (−funding a 7 giorni) e con quello di G1: **si ferma** se in valore assoluto sopra 0,30; sotto −0,30 si scrive «è il contrario di F5».
3. **Già provata**: correlazione per rango di `ct` con `z7` da solo (momento a 7 giorni): sopra +0,60 «è il momento a una settimana», sotto −0,60 «è l'inversione a una settimana (prove 67, 85, 192)»: **si ferma**. Stessa cosa
   con il rendimento a 30 giorni, ln(volume dollari a 30 giorni) e la volatilità a 30 giorni (sopra 0,60: già provata o è la dimensione).
4. **La misura ha contenuto**: correlazione per rango del VR della stessa moneta fra due lunedì consecutivi sopra 0,50 (stabile, altrimenti «solo rumore»: si ferma e si scrive) e correlazione per rango fra VR di
   180 giorni e VR dei 180 giorni **precedenti** (k−360 … k−181) sopra 0,15 (altrimenti la persistenza di una moneta non dura: si ferma).
5. Descrittivi: VR medio del mercato per anno, quota di monete con VR > 1.

## Cosa si misura e come si giudica
Per F5 ricalcolata, A e B **sugli stessi lunedì**: composto l'anno, Sharpe a 52 settimane, volatilità, discesa, ogni anno 2021-2024, spese e funding, giro, correlazione con F5, con G1 (composta a settimane) e con il Bitcoin,
quota del guadagno da lato long e short, conto senza le 5 monete che pesano di più, differenza con F5 (media e t robusto di Newey e West). Esame in vigore:
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (`research/programma6/ASTICELLA.md` sezione 7).
**Controllo contro il caso**: 100 giri (semi = numero della prova + i) con `VR` **mescolato fra le monete dentro la stessa settimana** (si tiene `z7`): lo Sharpe di A e B deve stare sopra il 95° percentile (se il guadagno
vien tutto da `z7`, il mescolato lo ripete). **Controllo del verso**: `ct` con il segno cambiato (descrittivo).
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo): 1. cancello 0 passato; 2. ogni anno 2021-2024 positivo, t robusto da 3, Sharpe corretto da 0,80 (esame in vigore) **oppure regola delle compagne**
(15 dicembre, prova 224: accanto a F5 con quote fisse 90/10, 80/20, 70/30 batte in Sharpe e non peggiora la discesa di più di 5 punti sia F5 sia F5 + 20% Bitcoin, in tutte e tre); 3. sopra il 95° percentile del caso;
4. il verso inverso non migliore; 5. guadagno anche senza la settimana migliore.
«Promettente» non è «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`; serie di F5, A, B sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare); le 2 varianti in `research/trials/`.
A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`VR: la persistenza propria di ogni moneta (rapporto di varianza di Lo-MacKinlay a 7 o 14 giorni su 180 o 270 giorni) per decidere se seguire o contrariare l'ultima settimana, a settimana come F5 (Lo-MacKinlay 1988, Urquhart 2016, librerie LIB-0155, 0153, 0150); sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0150, 0153 e 0155, rapporto di varianza di Lo e MacKinlay; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_persistenza_per_moneta_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
