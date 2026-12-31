# Prova 283: fuori dalla borsa quando le vendite allo scoperto di tutto il mercato sono alte

Scritta il 31 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato. È un'idea che può guadagnare (o non perdere)
quando la borsa scende.

## Perché dovrebbe funzionare
Chi vende allo scoperto paga per farlo e rischia senza limite: di solito è informato. Quando le posizioni allo scoperto di tutto il mercato salgono
insieme sopra la loro tendenza, la borsa dopo rende meno. Chi paga: chi compra indice senza guardare questo dato.
Fonte: Rapach, Ringgenberg e Zhou, «Short interest and aggregate stock returns», Journal of Financial Economics 121 (2016): l'indice aggregato
dell'interesse allo scoperto è presentato come il più forte previsore noto del rendimento del mercato (campione 1973-2014). Dopo la pubblicazione
può essersi indebolito.

Parenti (solo nome): azioni 51 (volume giornaliero delle vendite allo scoperto), 22 (dati FINRA sulle società), 46 (segnali degli studi fra azioni),
154 (flussi dei fondi quotati). Domanda diversa: posizioni aperte, sommate su tutto il mercato, per decidere quanto SPY tenere.

## Dati
* FINRA «consolidatedShortInterest», gratuito e senza registrazione
  (`https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest`, interrogazione di sola lettura, al massimo 5.000 righe a richiesta),
  due date al mese. Provato il 31/12: presente dal 29/12/2017 al 31/12/2024; vuoto per le date provate del 2016 e del 2017 prima di fine anno.
  **Il 2016-2017 non ha il dato** (per averlo servirebbero gli archivi a pagamento delle borse; prezzo non verificato): in quegli anni si tiene SPY.
* Azioni in circolazione: `ricerca/dati/azioni_frontespizio.parquet`, solo dopo la data `depositato` (dove manca, `ricerca/dati/conti/`).
* Prezzi e società: `ricerca/serie_complete.py`; SPY con dividendi da `ricerca/dati/SPY.csv`.
* Solo date fino al 31/12/2024.

## Universo dell'indice
Per ogni data FINRA: azioni ordinarie americane fra le 1.500 più scambiate nelle 20 sedute precedenti, prezzo almeno 5 $, fondi esclusi. Fuori, per
quella data, chi ha `stockSplitFlag` o un frazionamento dopo l'ultimo numero di azioni depositato. Si scrive quante società restano; se sono meno di
800 in più di un quinto delle date, fermarsi.

## Segnale
1. `x` = media semplice di (azioni allo scoperto / azioni in circolazione) sull'universo.
2. Si stima con i minimi quadrati una retta nel tempo su log(`x`) usando solo le date fino a quella in corso (finestra che si allarga, dal
   29/12/2017); `z` = scarto dell'ultima data dalla retta diviso la deviazione standard degli scarti della stessa stima.
3. Primo segnale alla 36ª data (circa metà 2019). Prima: SPY al 100%.
4. Il dato è noto 11 sedute dopo la data di regolamento (prudente rispetto al calendario di pubblicazione di FINRA; il ricercatore lo controlla e,
   se la pubblicazione è più tarda, usa quella). Si cambia all'apertura della seduta successiva.
5. A un soffio dalla soglia vale la regola com'è scritta, senza banda.

## Entrata, uscita, quote, spese
SPY in asta d'apertura; spese di `stock/README.md` (tasse sulle vendite; debito 6,75% oltre il 100%; corti: prestito 3% e dividendi pagati;
contanti fermi agli interessi come in `esame.py`). Conto 10.000 $, quote intere.

## Versioni (tre, scritte prima)
* **A (fissata)**: `z` > 0: contanti; `z` <= 0: SPY 100%.
* B: `z` > 0: SPY venduto al 50%; `z` <= 0: SPY 150%.
* C: peso di SPY = 1 - `z`, limitato fra -50% e 150%, cambiato solo se si muove di almeno 10 punti.

## Lettura, scritta prima
La versione A passa solo se tutte:
1. criterio del proprietario 2016-2024: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato: la serie dei pesi dal primo segnale in poi fatta scorrere in cerchio di uno spostamento a caso (almeno 6 mesi), 100 giri;
   il criterio del punto 1 passa al massimo in 5;
4. esame intero (`ricerca/giudizio.py`): al massimo un anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3,
   probabilità da 0,80.

Accanto, solo come informazione: la stessa lettura contata dal primo segnale.

2025-2026 (solo se passa tutto e il revisore dà PASS, stesso codice, stima che continua ad allargarsi): rende più dello SPY degli stessi giorni con
discesa peggiore non superiore.

## Cosa la fa fallire
Pochi cambi di segnale in cinque anni e mezzo (non distinguibile dalla fortuna); la retta stimata su pochi anni si muove troppo; l'effetto sparito
dopo la pubblicazione.

## Si consegna
Date usate e società per data, numero di cambi di segnale, tabella A/B/C contro SPY per anno, i quattro punti della lettura, `varianti.csv`,
`AMBIGUITA.md`.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Il numero di azioni dei bilanci è a volte vecchio o finto (vedi `stock/README.md`). Per ogni data restano fuori le società con meno di 1 milione di azioni o con un rapporto fra azioni allo scoperto e azioni in
circolazione sopra 1, e la media semplice si fa togliendo l'1% più alto e l'1% più basso. Si scrive quante società escono così. Nient'altro cambia.
