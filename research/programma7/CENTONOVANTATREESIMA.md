# Prova 193 (BM) — il basis momentum fra i perpetui: il cambio del premio

Regole di strategy-scout del 12 dicembre 2026, scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, **scritte prima di ogni calcolo**. Idea 189 della coda. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studio**: Boons e Prado, «Basis-Momentum», Journal of Finance 74(1), 2019: la differenza fra il momento del future vicino e quello del future lontano prevede i rendimenti futuri meglio del livello del basis
  (il livello è il carry), e cattura il rischio di scarsità di offerta. Per le crypto: Chi, Hao, Hu e Ran su future crypto (2017-2021; pagina non completa, da riverificare). Numeri da riverificare sui testi.
* **Adattamento (limite detto)**: i perpetui non hanno scadenze, quindi non c'è un future lontano. Il «basis» della moneta è l'indice del premio orario (perpetuo contro spot) e il funding; il **momento del basis è il suo
  cambio** su 4 settimane, non il livello. È un'analogia, non lo stesso segnale dello studio: **si dice nella consegna**.
* **Ragionamento (chi perde dall'altra parte)**: se il premio di una moneta sale in fretta, la domanda di leva lunga cresce più dell'offerta di chi la vende; il segno dello studio (basis momentum alto = rende di più) sta nella scarsità
  di offerta del perpetuo. Il segno è **fissato dallo studio**; l'opposto non si prova.
* **Non è già provata**: `--cerca basis momentum`, `Boons`, `salto` (scout 12 dicembre): la 19 (premio, livello medio a 7 giorni), la 46 (il salto) e F5/F5C (livello del funding) sono altro. **Rischio detto**: cambio e livello sono correlati;
  la correlazione con F5 può essere alta (in valore assoluto), come nelle prove 185-186.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +10 punti su F5 (sostituisce) o +20 se in più; probabilità 0,06; **atteso circa 6 USDT**.

## Periodo di sviluppo e periodo chiuso
Sviluppo: dal primo lunedì con 5 settimane di premio ai lunedì con settimana finita entro il 31 dicembre 2024. Dal 1° gennaio 2025 chiuso (`research/VAULT.md`): nessun uso. Per passare lì: netto positivo, Sharpe almeno la metà, stesso codice.

## Dati
* Funding: `se.funding_7(pan, lun)` (già usato da F5/186) con `pan = vault.pannello_sviluppo()`.
* Premio orario: `diciannovesima.premio_orario(pan)` e `diciannovesima.premio_7(P, lun_idx)` (media delle 168 ore prima del lunedì, NaN con meno di 120 ore), file mensili in `research/data/p6g/<SIMBOLO>/premio_mesi/`. **Il premio orario va tagliato al periodo di sviluppo** (le ore dopo il 31 dicembre 2024 non
  si leggono: `premio_orario` legge i file interi; chi esegue ne tiene solo le ore con indice sotto `vault.ORA_FINE`, e lo scrive). Se i file del premio non ci sono (`research/data` in ricostruzione, `docs/SESSION_STATE.md`), la variante A si ferma al cancello 0; la B (solo funding) si fa lo stesso.
* Pesi e motore: `ot.sigma_30`, `vq.pesi_banda`, motore della 174.

## Il segnale (fissato), ogni lunedì 00:00 UTC con dati fino alla domenica prima
* **A (cambio del premio)**: Δ = premio_7(questa settimana) − media di premio_7 delle 4 settimane prima (calcolata ogni lunedì sulle stesse 168 ore). Long il 20% con Δ più **alto**, short il 20% con Δ più basso.
* **B (cambio del funding)**: Δ = funding_7(questa settimana) − media del funding_7 delle 4 settimane prima. Stesso verso (long il 20% più alto).
* Entrata nel 20%, uscita sotto il 40%; pesi, esposizione 200%, quantità ferme, ordini limite come la 56, funding vero, costi: come F5/prova 189 (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre).

## Le 2 varianti (fisse): A e B. Nessun'altra finestra (2, 8 settimane), nessun segno opposto, nessuna mescola con il livello.

## Cancello 0 (descrittivo, senza rendimenti)
Monete con segnale per lunedì; correlazione per rango media fra Δ e −S7 (il segnale di F5) e quota di monete in comune con le liste di F5 e G1. **Se la quota in comune con F5 è sopra 60%, o il valore assoluto della correlazione per rango
sopra 0,6, la prova è F5 (o il suo contrario) con un altro nome: si ferma e si scrive.** Controllo anche della copertura del premio per moneta e per anno.

## Esame
`asticella.esame` su A e B (Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate). In più: correlazione con F5 e G1, Sharpe dopo F5, beta verso Bitcoin, spese e funding l'anno,
differenza con F5 settimana per settimana, senza la settimana migliore. **Promettente solo se** supera l'esame, la correlazione con F5 è sotto 0,3 (o regge dopo F5) e regge senza la settimana migliore.

## Conto delle prove
Famiglia: probabilmente quella di F5 (funding), conto +2, N invariato; la sessione principale conferma con `asticella.gruppi`.

## Cosa si consegna
`research/programma7/centonovantatreesima.py`, `RISULTATI_CENTONOVANTATREESIMA.md`, `risultati_centonovantatreesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`193: BM: il basis momentum fra i perpetui (idea 189; Boons e Prado, JF 2019): A cambio del premio a 7 giorni contro la media delle 4 settimane prima, B cambio del funding; quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
