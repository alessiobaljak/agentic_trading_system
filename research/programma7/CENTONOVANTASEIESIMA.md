# Prova 196 (VI) — la volatilità propria delle monete (quella non spiegata dal mercato), a settimana come F5

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Bozza di strategy-scout, 12 dicembre 2026 (pomeriggio), **scritta prima di ogni calcolo**; il numero 194-197 è provvisorio (lo assegna la sessione principale, che committa e mette la riga nel registro).
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Ang, Hodrick, Xing e Zhang, «The cross-section of volatility and expected returns», Journal of Finance 61(1), 2006: i titoli con più volatilità propria (non spiegata dal mercato) rendono molto meno nel mese dopo. Per le crypto: Liu, Tsyvinski e Wu,
  «Common risk factors in cryptocurrency», Journal of Finance 2022 (la volatilità fra i fattori provati), e la parte «lotteria» di Bali, Cakici e Whitelaw, JFE 2011. Parkinson, «The extreme value method for estimating the variance of the rate of change», Journal of Business 1980 (misura dal massimo e dal minimo).
  Numeri e anni da riverificare sui testi.
* **Ragionamento (chi perde dall'altra parte)**: chi gioca alle monete che si muovono come biglietti della lotteria le paga troppo (preferenza per il rischio di vincita enorme); chi le vende allo scoperto è pagato, ma in azioni lo short è costoso. Qui lo short è un perpetuo (costo
  basso) e **spesso chi compra la lotteria paga anche il funding**: due fonti per lo stesso lato. Il lato long (monete tranquille) è un premio per chi accetta noia.
* **Non è già provata**: `--cerca` su `idiosincr`, `Parkinson`, `Ang`, `Hodrick`: 0 prove. Vicine diverse: B1/52 (beta contro il mercato, Frazzini-Pedersen: Sharpe corretto 0,01, correlazione con F5 −0,06), MAX (66, il giorno migliore dei 30: lotteria sulla coda, no), G2 (short in giornata del funding più alto),
  F6 (esposizione secondo la volatilità del conto, non la scelta delle monete), 189 (beta nei giorni di mercato in calo). **Rischio detto**: MAX e B1 sono fallite, la correlazione con la coda alta (MAX) può essere alta; la prova è utile anche se fallisce (chiude la famiglia «rischio proprio»).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +25 punti (+250 USDT); probabilità 0,035 (MAX e B1 fallite nello stesso mondo). **Atteso circa 9 USDT**.

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 30 giorni di storia (si dice la data vera) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la
  sessione principale se la prova passa esame e revisione; per passare lì: netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura. Il 2021 conta solo dal primo lunedì ammesso (si dice).

## Dati (già disponibili; nessuno nuovo)
* Pannello giornaliero `vault.pannello_sviluppo()`: `close`, `high`, `low`, universo `ps["U"]`. Nessun dato nuovo. Pesi e motore come la 189.

## Il segnale (fissato), ogni lunedì 00:00 UTC con i soli dati fino alla domenica prima
Finestra: gli ultimi 30 giorni chiusi; la moneta entra con almeno 25 giorni validi. Mercato m(t) = media semplice dei rendimenti giornalieri dell'universo di quel giorno.
* **A — volatilità propria**: scarto tipico (deviazione standard campionaria) dei residui della regressione r(t) = a + b·m(t) + e sui giorni della finestra. **Short** il 20% con valore **più alto**, long il 20% con valore più basso.
* **B — Parkinson**: radice di ( media sulla finestra di (ln(H/L))² / (4·ln 2) ), dal massimo e dal minimo del giorno (volatilità totale, non tolta dal mercato). Stesso verso (short l'alta).
Il segno (short la volatilità alta) è fissato dagli studi; **il segno opposto non si prova**.
Pesi e costruzione: **come F5** (inverso della volatilità a 30 giorni `ot.sigma_30`, banda 20/40 con `vq.pesi_banda`, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, motore della 174,
funding vero, costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Nessuna regola di ripartenza (come la 189; se la 174 ne ha una, si usa la stessa e si scrive).

## Le varianti (fisse, al massimo 2)
A e B come sopra. Nessun'altra finestra (7, 90 giorni), nessuna volatilità implicita, nessun segno opposto, nessun beta aggiuntivo.

## Cancello 0 (prima di ogni giudizio, descrittivo, senza guardare i rendimenti)
Monete con il segnale per lunedì; correlazione per rango media con il segnale di F5 (funding a 7 giorni) e con il beta a 90 giorni sul Bitcoin; quota di monete in comune con le liste di F5 e G1 (**sopra 60% si ferma**, è F5 con un altro nome);
quota dello short fatta da monete già nel lato venduto di F5 (descrittivo: se la quota è alta, la prova può ripetere il funding).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette delle varianti. In più: correlazione con F5 e con G1 sugli stessi
lunedì, Sharpe dopo F5 (come la 180), beta verso il Bitcoin del netto, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 (o l'Sharpe regge dopo F5)
e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («volatilità propria»), 2 varianti: conto +2, N +1 (conferma con `asticella.gruppi`; se cade nel gruppo di B1/52 o di MAX, nessun N in più).

## Cosa si consegna
`research/programma7/centonovantaseiesima.py`, `RISULTATI_CENTONOVANTASEIESIMA.md`, `risultati_centonovantaseiesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.
Se `research/data` non c'è (ricostruzione, `docs/SESSION_STATE.md`), si ferma al cancello 0 e lo si scrive.

## Riga del registro proposta
`196: VI: la volatilità propria delle monete, a settimana come F5 (Ang, Hodrick, Xing e Zhang, JF 2006; Parkinson 1980): A residuo dal mercato a 30 giorni, B massimo e minimo; short il quinto più alto, long il più basso, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
