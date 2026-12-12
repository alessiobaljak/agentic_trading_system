# Prova 191 (SO) — la stagionalità oraria di Bitcoin ed Ether

Regole di strategy-scout del 12 dicembre 2026, scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, **scritte prima di ogni calcolo**. Idea 187 della coda. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studio (verificato oggi)**: Padyšák e Vojtko, «Seasonality, Trend-following, and Mean Reversion in Bitcoin», aprile 2022 (SSRN; Quantpedia riassume: «Are There Seasonal Intraday or Overnight Anomalies in Bitcoin?»,
  https://quantpedia.com/are-there-seasonal-intraday-or-overnight-anomalies-in-bitcoin/ ). Dati Gemini, 26 novembre 2015 - 3 febbraio 2022: il rendimento di Bitcoin si concentra in poche ore; la regola semplice è
  tenerlo solo **dalle 21:00 alle 23:00 UTC** (riassunto Quantpedia: circa 33% l'anno lordo, da riverificare sul testo). Tolta l'ora legale/solare americana: le ore vicino alla chiusura delle borse americane.
* **Ragionamento**: nelle ore dopo la chiusura delle borse americane i grandi fondi hanno finito di ribilanciare e restano compratori retail e di Asia; è un flusso di orario, non un indicatore sul prezzo. Chi perde: chi vende in
  quelle ore a prezzo basso (liquidità sottile). **Rischio detto**: il lordo (circa 0,09% al giorno) è vicino ai costi di due ordini; il premio può essere sparito dopo la pubblicazione (2022).
* **Non è già provata**: `--cerca ora`, `orari`, `notte`, `Padyšák`: solo l'idea 140 (ora del giorno, non provata); 72 e 130 sono altro (scout 12 dicembre). Da ricontrollare a mano prima del calcolo.
* **Stima onesta (1.000 USDT)**: se riesce +20 punti (a 300% di esposizione, con costi); probabilità 0,04; **atteso circa 8 USDT**.

## Periodo di sviluppo e periodo chiuso
Sviluppo: dal 1° gennaio 2021 al 31 dicembre 2024 (il 2021 è intero per BTC ed ETH). Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`): nessun uso. Per passare lì: netto positivo e Sharpe almeno la metà, stesso codice.
Nota: il 2021-2022 sono in parte nel campione dello studio (fino a febbraio 2022): **si dice**; l'esame sul 2023-2024 da solo si riporta in più (non condiziona il verdetto, ma ne informa il revisore).

## Dati
`vault.ore_sviluppo("BTCUSDT")` e `vault.ore_sviluppo("ETHUSDT")` (candele a 1 ora, `esecuzione.ore_di`; indice = ora dall'epoca); nessun dato nuovo. Se mancano ore, il giorno si salta e si conta.

## Il segnale (fissato) e la costruzione
* **Posizione**: ogni giorno, long al 100% del conto del perpetuo dall'**apertura della candela delle 21:00 UTC** all'**apertura della candela delle 23:00 UTC** (due ore); niente altro, mai short. Il segnale è un'ora fissa: nessun dato da guardare.
  Le ore sono UTC tutto l'anno (le crypto non hanno ora legale; lo studio usa le ore di New York: la differenza di una ora nei mesi legali americani **non** si corregge, si scrive).
* **Funding**: le 21:00-23:00 non attraversano i regolamenti (00:00, 08:00, 16:00 UTC): funding zero; si verifica nel codice contando i regolamenti nell'intervallo.
* **Costi**: ordini limite in entrata e in uscita come la 56 (0,02% ciascuno) con ritorno a mercato (0,05%) se non eseguito entro la candela; scarto 0,01% su BTC e ETH. Costo totale a giro fra circa 0,06% e 0,12%; il conto lo dice per anno.
* **Serie**: rendimento netto giornaliero, sommato per settimana (lunedì-domenica) per l'esame.

## Le 2 varianti (fisse)
**A** Bitcoin. **B** Ether (stessa ora, stessa regola). Nessuna altra ora, nessuna coppia di ore, nessun filtro di tendenza; le ore migliori di un'altra finestra non si cercano.

## Cancello 0 (solo descrittivo)
Giorni con le due candele presenti; regolamenti nell'intervallo (atteso zero); spesa media per giro per anno. Niente rendimenti.

## Esame
`asticella.esame` su A e B (settimane nette): Sharpe corretto da 0,80 con le famiglie, ogni anno 2021-2024 positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate.
In più: il netto per anno con le spese per anno, il conto senza il 2021-2022, correlazione con F5 e G1, beta verso Bitcoin (A: attesa alta, si scrive), il conto con un ritardo di un'ora nell'entrata (non fa parte dell'esame: dice solo se il vantaggio sta in una sola ora).
**Promettente solo se** supera l'esame, ha netto positivo anche nel 2023-2024 da solo e il ritardo di un'ora non lo annulla del tutto.

## Conto delle prove
Famiglia nuova («orario del giorno»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/centonovantunesima.py`, `RISULTATI_CENTONOVANTUNESIMA.md`, `risultati_centonovantunesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`191: SO: la stagionalità oraria di Bitcoin ed Ether (idea 187; Padyšák e Vojtko 2022): A BTC, B ETH, long dalle 21:00 alle 23:00 UTC ogni giorno, limite con ritorno a mercato; sviluppo 2021-2024, periodo chiuso dal 2025.`
