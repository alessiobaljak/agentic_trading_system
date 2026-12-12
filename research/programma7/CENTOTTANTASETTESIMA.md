# Prova 187 (TM) — il tetto per moneta di F5 al 300%

Regole scritte il 12 dicembre 2026 dalla sessione principale, **prima di ogni calcolo nuovo**, su richiesta del proprietario («si lancia
una prova sul passato al 40%»). La esegue strategy-researcher (prima in modalità verifica); se promettente, backtest-auditor. Il tetto è
un limite di sicurezza del conto vero: anche con un esito buono lo decide il proprietario.

## Il perché
* La revisione dell'8 dicembre (`audits/reports/2026-12-08-F5_300_CONTO_VERO.md`, problema 4, Alto): al 300% una moneta sola pesa fino
  al 65,6% del conto il lunedì (BLZ venduta, 5 febbraio 2024: 43,7% × 1,5) e al 72,7% dentro la settimana; 4 settimane sopra il 60%. Un
  rialzo del 55% di quella moneta da sola porta allo stop del conto. Il limite di oggi nel bot è 90% per moneta.
* Un tetto al 40% toglie questo rischio, ma cambia i pesi di F5 proprio nelle settimane in cui F5 è più sicura della scelta: può costare
  guadagno. Probabilità detta onestamente che il tetto tolga rischio senza togliere più di un decimo del guadagno: circa 40%.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo
  chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la sessione principale se
  la prova è promettente e passa la revisione. **Per passare lì**: le stesse condizioni di «promettente» qui sotto, stesso codice,
  nessuna ritaratura.

## Base: F5 al 300% con lo stop del conto, come la prova 174 (riferimento, ricalcolato nello stesso giro)
Motore, dati, universo, pesi di F5 moltiplicati per 1,5, spese a limite, funding vero, conto ora per ora dentro la settimana, liquidazione
(1% e 2,5% come sensibilità), stop a −35% dal massimo e pavimento al 65% del capitale della fase: tutto come la variante A della 174
(`research/programma7/CENTOSETTANTAQUATTRESIMA.md` e `centosettantaquattresima.py`, usati come sono), tagliati al periodo di sviluppo.
Costi confermati: 0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Dati: nessuno nuovo.

**Ripartenza dopo lo stop: la regola scelta dal proprietario il 12 dicembre** («va bene il lunedì dopo»): fuori fino alla mezzanotte del
**primo lunedì con data dopo il giorno dello stop**, poi si riparte con i pesi di quel lunedì, pagando l'apertura. Come sensibilità, la
regola della 174 (primo lunedì con data ≥ giorno dello stop + 3). Le due regole valgono per il riferimento e per le varianti.

## Le 2 varianti (fisse)
Il tetto si applica **il lunedì**, quando si fissano i pesi (le quantità restano ferme fino al lunedì dopo, come oggi): nessun peso, già
moltiplicato per 1,5, supera in valore assoluto il **40% del conto**.
* **A — tetto e basta**: ogni peso oltre il 40% si porta al 40%; il resto non si ridistribuisce (quella settimana si usa meno del 300%).
* **B — tetto e ridistribuzione**: ogni peso oltre il 40% si porta al 40% e l'eccesso si ridistribuisce sulle altre monete **dello
  stesso lato** in proporzione ai loro pesi, ripetendo finché nessuna supera il 40% (se tutte quelle del lato sono al 40%, l'eccesso
  rimasto si perde). Ogni lato resta al 150% quando si può.
Dentro la settimana i pesi possono salire oltre il 40% per i movimenti dei prezzi: non si ritagliano (il bot non lo fa); si misura quanto
salgono.

## Cosa si misura e come si giudica
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, `asticella.esame`: Sharpe corretto da 0,80 con le famiglie, **ogni anno
2021-2024 positivo**, t da 3, t robusto, settimane efficaci, V simmetrica) sulle serie settimanali nette di A e di B.
**In più**, contro il riferimento, sugli stessi giorni e con le due regole di ripartenza:
* rendimento composto l'anno; discesa più grande a fine settimana e dentro la settimana (chiusure orarie e caso peggiore, come la 174);
  quante volte scatta lo stop e quando; liquidazioni all'1% e al 2,5%; garanzia massima e ore oltre il 100%;
* il peso più grande di una moneta il lunedì e dentro la settimana; le settimane con una moneta sopra il 40% e sopra il 60%;
* quante settimane il tetto cambia i pesi, e quanto guadagno o perdita viene da quelle settimane;
* la differenza con il riferimento settimana per settimana (t robusto) e il conto senza l'episodio che pesa di più;
* **la stima del rischio di stop**: partendo da ogni lunedì del periodo di sviluppo, in quante partenze lo stop scatta entro 52 settimane
  (la revisione dell'8 dicembre la fa sul 2021-2026: qui solo sullo sviluppo).
* **Condizione per dirla promettente**: zero liquidazioni all'1% e al 2,5%; lo stop non scatta più volte del riferimento; la discesa più
  grande (caso peggiore dentro la settimana) non è più profonda; il rendimento composto l'anno è almeno il 90% di quello del riferimento
  (con la regola del proprietario); supera l'esame.

## Conto delle prove
Famiglia di F5 al 300% (la famiglia della 174), 2 varianti, nessuna famiglia nuova: conto +2, N invariato (la sessione principale
conferma).

## Cosa si consegna
`research/programma7/centottantasettesima.py`, `RISULTATI_CENTOTTANTASETTESIMA.md` (tabella riferimento, A, B con le due ripartenze; gli
episodi di stop uno per uno; le settimane con il tetto attivo), `risultati_centottantasettesima/` con `settimane_A.csv.gz` e
`settimane_B.csv.gz` (colonna `netto`, indice in giorni come le altre prove); ogni variante in `research/trials/`. A schermo al massimo 20
righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato (`research/src/vault.py`).

## Riga del registro proposta
`187: TM: il tetto per moneta di F5 al 300% (richiesta del proprietario del 12 dicembre; revisione dell'8 dicembre, problema 4): A tetto
al 40% senza ridistribuire, B tetto al 40% con ridistribuzione sullo stesso lato; ripartenza il lunedì dopo lo stop (regola del
proprietario) e quella della 174 accanto; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
