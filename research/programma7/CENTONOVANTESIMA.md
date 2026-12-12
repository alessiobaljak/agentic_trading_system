# Prova 190 (MR) — il momento residuo a settimana

Regole di strategy-scout del 12 dicembre 2026, scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, **scritte prima di ogni calcolo**; la sessione principale conferma il numero e le committa. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro. Idea 186 della coda.

## Il perché
* **Studio**: Blitz, Huij e Martens, «Residual momentum», Journal of Empirical Finance 18(3), 2011 (numeri da riverificare sul testo): il momento calcolato sul rendimento **tolto il mercato** (residuo), diviso la sua
  volatilità, rende più del momento grezzo e crolla meno nei rimbalzi; il rendimento grezzo mescola la scommessa sul mercato con quella sulla moneta.
* **Ragionamento (chi perde dall'altra parte)**: chi compra una moneta solo perché sale con tutto il mercato non sa se vede notizie sulla moneta o solo il mercato; la parte propria della moneta
  è assorbita più lentamente (attenzione scarsa, gestori che reagiscono tardi). Il premio è per chi sa separarle.
* **Non è già provata**: `--cerca residuo`, `Blitz`, `momento` (scout 12 dicembre): le prove M e X1 usano il rendimento grezzo; 184 (tendenza a più orizzonti) usa il prezzo. Nessuna toglie il mercato.
  **Rischio detto**: il momento grezzo è già bocciato; il residuo può dare le stesse liste (cancello 0).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +25 punti (+250 USDT); probabilità 0,04; **atteso circa 10 USDT**.

## Periodo di sviluppo e periodo chiuso
Sviluppo: dal primo lunedì con 180 giorni di storia ai lunedì con settimana finita entro il 31 dicembre 2024. Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare.
Lo apre una sola volta la sessione principale se la prova passa esame e revisione (netto positivo, Sharpe almeno la metà, stesso codice).

## Dati (nessuno nuovo)
`vault.pannello_sviluppo()` (rendimenti giornalieri `close`, universo di 100 monete del lunedì `ps["U"]` da `te.pannello_settimane(pan, log=..., indicatori_si=False)`), volatilità a 30 giorni `ot.sigma_30(pan, lun)`,
`vq.pesi_banda` e il motore della 174 come nella 186/189. Se `research/data` non c'è (ricostruzione, `docs/SESSION_STATE.md`) si ferma al cancello 0 e lo si scrive.

## Il segnale (fissato), ogni lunedì 00:00 UTC con dati fino alla domenica prima
* Mercato m = media semplice dei rendimenti giornalieri delle monete dell'universo di quel giorno. Finestra della regressione = ultimi 180 giorni, almeno 150 validi.
* Per ogni moneta: β = cov(r, m)/var(m) nella finestra; residuo del giorno e_d = r_d − β·m_d (l'intercetta non si toglie).
* **A**: S = somma dei residui dei giorni da t−90 a t−8 (si salta l'ultima settimana, come lo studio salta l'ultimo mese) diviso la deviazione standard dei residui della finestra.
* **B**: stessa cosa con la somma da t−30 a t−8 (momento corto).
* Long il 20% più alto, short il 20% più basso (entra nel 20%, esce sotto il 40%). Pesi, esposizione 200%, ordini limite, funding vero, costi **come F5/prova 189**: inverso della volatilità a 30 giorni, ogni lato 100%,
  quantità ferme dal lunedì al lunedì; 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre.

## Le 2 varianti (fisse): A e B. Nessun'altra finestra, nessun segno opposto, nessuna regressione con altri fattori.

## Cancello 0 (descrittivo, senza guardare i rendimenti)
Monete con segnale per lunedì; quota di monete in comune fra la lista long/short di A e quella del momento grezzo a 90 giorni (stessa finestra) e con quella di F5 e G1: **se sopra 60% con il momento grezzo, è il momento già
bocciato con un altro nome: si ferma e si scrive.**

## Esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` sulle serie settimanali nette (Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate).
In più: correlazione con F5 e G1, Sharpe dopo F5, beta verso Bitcoin del netto, spese e funding l'anno, conto senza la settimana migliore e senza il 2021 (conta da luglio). **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore.

## Conto delle prove
Famiglia: **probabilmente non nuova** (momento: gruppo di M, X1, 184): conto +2, N invariato; la sessione principale conferma con `asticella.gruppi`.

## Cosa si consegna
`research/programma7/centonovantesima.py`, `RISULTATI_CENTONOVANTESIMA.md`, `risultati_centonovantesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.

## Riga del registro proposta
`190: MR: il momento residuo a settimana (idea 186; Blitz, Huij e Martens, JEF 2011): A somma dei residui rispetto al mercato da 90 a 8 giorni diviso la loro volatilità, B da 30 a 8 giorni; finestra beta 180 giorni, quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
