# Prova 194 (LQ) — l'illiquidità fra le monete, a settimana come F5

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Bozza di strategy-scout, 12 dicembre 2026 (pomeriggio), **scritta prima di ogni calcolo**; il numero 194-197 è provvisorio (lo assegna la sessione principale, che committa e mette la riga nel registro).
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Amihud, «Illiquidity and stock returns», Journal of Financial Markets 5(1), 2002: i titoli meno liquidi (movimento di prezzo per dollaro scambiato) rendono di più. Corwin e Schultz, «A simple way to estimate bid-ask spreads from daily high and low prices»,
  Journal of Finance 67(2), 2012 (la forbice stimata da massimo e minimo del giorno). Per le crypto: Brauneis, Mestel, Riordan e Theissen, «How to measure the liquidity of cryptocurrency markets?», Journal of Banking & Finance 124, 2021 (quali misure da dati
  giornalieri seguono la forbice vera); Liu, Tsyvinski e Wu, «Common risk factors in cryptocurrency», Journal of Finance 77(2), 2022 (il volume come fattore, la dimensione e il momento). Autori, titoli e anni da riverificare sui testi (li conosco da riassunti).
* **Ragionamento (chi perde dall'altra parte)**: chi vende subito una moneta poco scambiata paga un prezzo peggiore a chi gli fornisce la liquidità; il premio è il pagamento per portare l'inventario difficile da vendere. Fonte di guadagno diversa dal funding
  (il funding è l'affitto della leva, questo è l'affitto della liquidità). Il lato venduto sono le monete più liquide (Bitcoin, Ether e simili): short facile e poco costoso.
* **Non è già provata**: `--cerca` su `Amihud`, `illiquid`, `liquidit`, `Corwin`, `Brauneis`: 0 prove. Vicine ma diverse: la dimensione per volume (idea 19, prova 49 X2), F5 su 101-150 (50), VS (101, volume del perpetuo su quello a pronti). La misura qui è il prezzo dell'impatto,
  non il livello del volume. **Rischio detto**: nell'universo delle 100 grandi le differenze di liquidità sono modeste, e la misura può ripetere la dimensione (il cancello 0 lo misura).
* **Perché lo provo**: non c'è nel registro nessun premio per la liquidità, e le monete a bassa liquidità sono dove le crypto hanno più spazio (ma più costi: lo dice il netto).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +25 punti l'anno (+250 USDT, ragionando sul premio di liquidità delle azioni piccole); probabilità 0,04 (fattore pubblicato su dati vecchi, universo già selezionato per volume, costi alti sulle piccole). **Atteso circa 10 USDT**. Si somma a F5 se la correlazione è bassa (il premio è slegato dal funding).

## Periodo di sviluppo e periodo chiuso (regola dell'11 dicembre)
* **Sviluppo: dal primo lunedì con 30 giorni di storia (circa febbraio 2020 se il pannello parte da lì; si dice la data vera) ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la
  sessione principale se la prova passa esame e revisione; per passare lì: netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso codice, nessuna ritaratura. Il 2021 conta solo dal primo lunedì ammesso (si dice).

## Dati (già disponibili; nessuno nuovo)
* Pannello giornaliero `vault.pannello_sviluppo()` (`research/src/vault.py`, dal modulo `programma6.seconda`): `close`, `high`, `low`, `quote_volume` (dollari scambiati), universo di 100 monete del lunedì `ps["U"]`. Nessun dato nuovo.
* Pesi e motore come la 189 e la 193: `ot.sigma_30`, `vq.pesi_banda`, motore della 174.

## Il segnale (fissato), ogni lunedì 00:00 UTC con i soli dati fino alla domenica prima
Finestra: gli ultimi 30 giorni chiusi; la moneta entra con almeno 25 giorni validi (volume in dollari sopra zero), altrimenti resta fuori.
* **A — Amihud**: media sui giorni validi di |rendimento del giorno| / dollari scambiati del giorno (rendimento da chiusura a chiusura). Long il 20% con valore **più alto** (più illiquido), short il 20% con valore più basso.
* **B — Corwin-Schultz**: per ogni coppia di giorni consecutivi β = (ln(H1/L1))² + (ln(H2/L2))²; γ = (ln(max(H1,H2)/min(L1,L2)))²; α = (√(2β) − √β)/(3 − 2√2) − √(γ/(3 − 2√2)); S = 2(e^α − 1)/(1 + e^α), con S = 0 se negativa (come nello studio).
  Media di S sulle coppie della finestra (almeno 20 coppie valide). Stesso verso di A.
Il segno (long l'illiquido) è fissato dagli studi; **il segno opposto non si prova**, e se esce molto negativo non si ribalta (sarebbe una prova nuova).
Pesi e costruzione: **come F5** (inverso della volatilità a 30 giorni `ot.sigma_30`, banda 20/40 con `vq.pesi_banda`, ogni lato 100% del conto, esposizione 200%, quantità ferme dal lunedì al lunedì, ordini limite come la 56, motore della 174,
funding vero, costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre). Nessuna regola di ripartenza (come la 189; se la 174 ne ha una, si usa la stessa e si scrive).

## Le varianti (fisse, al massimo 2)
A e B come sopra. Nessun'altra finestra (7, 90 giorni), nessun'altra misura (Roll, Kyle), nessun segno opposto.

## Cancello 0 (prima di ogni giudizio, descrittivo, senza guardare i rendimenti)
Monete con il segnale per lunedì; correlazione per rango media fra il segnale e il logaritmo del volume mediano a 30 giorni (la dimensione): **se in valore assoluto è sopra 0,8 la prova è la dimensione (X2) con un altro nome: si ferma e si scrive**;
quota di monete in comune con le liste di F5 e G1 (**sopra 60% si ferma**); quanti slot di short sono Bitcoin o Ether (descrittivo).

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette delle varianti. In più: correlazione con F5 e con G1 sugli stessi
lunedì, Sharpe dopo F5 (come la 180), beta verso il Bitcoin del netto, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 (o l'Sharpe regge dopo F5)
e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («liquidità»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.gruppi`).

## Cosa si consegna
`research/programma7/centonovantaquattresima.py`, `RISULTATI_CENTONOVANTAQUATTRESIMA.md`, `risultati_centonovantaquattresima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.
Se `research/data` non c'è (ricostruzione, `docs/SESSION_STATE.md`), si ferma al cancello 0 e lo si scrive.

## Riga del registro proposta
`194: LQ: l'illiquidità fra le monete, a settimana come F5 (Amihud 2002, Corwin-Schultz 2012): A impatto di prezzo per dollaro, B forbice stimata da massimo e minimo, 30 giorni, quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
