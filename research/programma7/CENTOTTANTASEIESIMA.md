# Prova 186 (CV) — F5 ordinata per carry per unità di rischio (funding diviso volatilità)

Regole scritte l'11 dicembre 2026 da strategy-scout, **prima di ogni calcolo**. Non toccano il registro. La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor.

## Il perché
* **Studio**: Koijen, Moskowitz, Pedersen e Vrugt, «Carry», Journal of Financial Economics 127(2), 2018, pp. 197-225: il carry prevede i rendimenti in tutte le attività; Schmeling, Schrimpf e Todorov,
  «Crypto carry», BIS Working Paper 1087 (2023-2025): nelle crypto è grande e legato alla domanda di leva. Nei due studi il carry è il guadagno certo, il rischio è il prezzo che si muove.
* **Ragionamento**: F5 ordina le monete per funding grezzo, e solo dopo pesa per l'inverso della volatilità. Una moneta con funding alto **e** molto agitata finisce nel 20% e rischia di perdere in prezzo più
  di quanto incassa. L'ordinamento per funding diviso volatilità sceglie chi paga di più **per unità di rischio**; chi paga dall'altra parte è la stessa folla con leva.
* **Non è già provata**: `--cerca pesi` e `carry`: F3 (prova 8, pesi dalla volatilità dopo la scelta), F8 (53, z del funding sulla sua storia), F5C (89, esposizione dal carry atteso del conto): nessuna ordina per funding/volatilità.
* **Stima onesta (1.000 USDT l'anno, F5 al 300%)**: se riesce +10 punti l'anno (+100 USDT); probabilità 0,08 (la scelta di F5 è già vicina: la correlazione fra funding e volatilità è positiva, quindi
  le liste cambiano poco). **Atteso circa 8 USDT.** Sostituirebbe F5 se batte il riferimento, non si somma.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo chiuso**: nessun uso, nemmeno guardare. Lo apre una sola volta la sessione
  principale se la prova passa esame e revisione. **Per passare lì**: rendimento netto positivo e Sharpe almeno la metà di quello dello sviluppo, stesso conto, nessuna ritaratura.

## Base: F5 com'è (riferimento, ricalcolato nello stesso giro)
Motore della 174 (`CENTOSETTANTAQUATTRESIMA.md`, «Il motore»): `pan = sc.pannello()`, `ps = te.pannello_settimane(...)`, `S7 = se.funding_7(pan, lun)` (parità vere), `sig = ot.sigma_30(pan, lun)`,
`W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`: 100 monete, entrata nel 20%, uscita sotto il 40%, pesi inverso della volatilità, esposizione 200% (m = 1), quantità ferme
dal lunedì al lunedì, ordini limite come la 56, funding vero. Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Dati: nessuno nuovo.

## Le 2 varianti (fisse)
* **A**: segnale = −S7 / (sig + 0,001·mediana di sig dell'universo del lunedì) al posto di −S7; tutto il resto uguale (stessa banda, stessi pesi dall'inverso della volatilità). Il termine piccolo evita
  rapporti enormi con volatilità quasi nulla; fissato qui.
* **B**: segnale = media dei due ranghi fra le monete dell'universo (rango di −S7 e rango di −S7/sig): una via di mezzo fra F5 e A.
Entrambe nel conto. Nessun'altra variante.

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, **ogni anno 2021-2024 positivo**, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali
nette di A e B. Contro il riferimento, sugli stessi lunedì: rendimento composto, discesa, spese e funding l'anno, quante monete diverse dal riferimento sceglie (quota in comune delle liste), differenza
settimana per settimana (t robusto) e il conto senza la settimana migliore. **Promettente solo se** batte il riferimento in composto, regge senza la settimana migliore e supera l'esame.

## Conto delle prove
Famiglia di F5, 2 varianti: conto +2, N invariato (la sessione principale conferma). Probabilità 0,08.

## Cosa si consegna
`research/programma7/centottantaseiesima.py`, `RISULTATI_CENTOTTANTASEIESIMA.md`, `risultati_centottantaseiesima/` (settimane_riferimento, A, B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`186: CV: F5 per carry per unità di rischio (funding a 7 giorni diviso volatilità a 30; Koijen, Moskowitz, Pedersen e Vrugt 2018): A segnale diviso, B media dei ranghi; sviluppo fino al 31 dicembre 2024,
periodo chiuso dal 2025.`
