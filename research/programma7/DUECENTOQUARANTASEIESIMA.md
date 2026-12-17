# Prova 246 — VV: la variabilità del volume scambiato fra le monete, a settimana come F5

Bozza di strategy-scout del 17 dicembre 2026 (libreria di fonti del proprietario, parte fattori), **scritta prima di ogni calcolo**: nessun rendimento, media o grafico del segnale guardato. La esegue strategy-researcher (prima in modalità verifica);
giudizio di backtest-auditor se promettente. La sessione principale numera, mette la riga nel registro e committa.

## 1. Il perché
* **Studio**: Chordia, Subrahmanyam e Anshuman, «Trading activity and expected stock returns», Journal of Financial Economics 59, 2001 (le azioni con la variabilità più alta del volume e del giro d'affari rendono **meno** in seguito); riga LIB-0392 e LIB-0393 della libreria
  (Chen e Zimmermann, anomalie `std_turn` e `VolSD`). Numeri non verificati sui testi; i fattori su dati vecchi spesso non reggono.
* **Ragionamento (chi perde dall'altra parte)**: le monete con il volume che salta da un giorno all'altro sono quelle dove arriva e sparisce la folla delle storie (annunci, moda, lotteria): chi compra nei picchi paga l'attenzione, poi il volume torna e il prezzo con lui.
  Le monete con volume stabile hanno chi le negozia sempre, quindi il prezzo è più giusto. È la stessa famiglia della «lotteria» ma misurata sul volume, non sul prezzo.
* **Controllato nel registro (`--cerca volume`, `variabilità`, `turnover`, `Chordia`)**: nessuna prova mette in classifica la **variabilità** del volume. Sono provate: la dimensione media dello scambio (154), il volume del perpetuo su quello a pronti (20, 101), il volume come condizione dell'inversione (192),
  l'illiquidità (194), la volatilità propria (196), la dimensione e il momento (49). Il rischio: il livello del volume è la dimensione (194 si fermò così): per questo il cancello 0 ferma la variante che è solo il livello.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +12 punti l'anno (+120 USDT; le prove vicine, la 196, hanno dato +9-11 lordi con anni negativi); probabilità 0,05; **atteso circa 6 USDT l'anno**. Spese come F5 (6-7 punti l'anno, prova 192).

## 2. Dati e motore (già nel repository, nessun dato nuovo)
Pannello `vault.pannello_sviluppo()` (colonne `close`, `high`, `low`, `quote_volume`, `taker_buy_quote_volume`, `funding`; fino al 31 dicembre 2024, `research/VAULT.md`), contesto, universo di 100 monete del lunedì (`ps["U"]`),
volatilità a 30 giorni `sigma_30`, pesi e quota in comune dal codice delle prove 189 e 196 (`centonovantaseiesima.contesto`, `centottantanovesima.pesi`, `pesi_g1`, `quota_comune`), importati e non modificati. Nessuna lettura di file `vault_` né di `research/vault/aperture.json`.

## 3. Il segnale (fissato)
Con `quote_volume` (dollari scambiati al giorno sul perpetuo), giorni fino alla domenica prima, solo giorni con volume maggiore di zero.
* **A** — coefficiente di variazione a 90 giorni: deviazione standard (con n−1) di `quote_volume` diviso la media, minimo 70 giorni validi su 90.
* **B** — variabilità del logaritmo a 30 giorni: deviazione standard (n−1) di `ln(quote_volume)`, minimo 25 giorni validi su 30.
Primo lunedì: **5 aprile 2021** (giorno 18722, 90 giorni dopo il 4 gennaio 2021: si controlla con la lettura 1 del pannello; se parte altrove si scrive e si prende il primo lunedì con 90 giorni, senza cambiare altro). Le due varianti si confrontano sulle stesse settimane.
Nessun'altra finestra (14, 60, 180 giorni), nessuna versione con il giro d'affari su capitalizzazione (non abbiamo la capitalizzazione di ogni giorno).

## 4. Esecuzione (come F5, fissa)
Ogni lunedì 00:00 UTC, con le sole giornate fino alla domenica prima. Una moneta senza il minimo di giorni validi resta fuori quel lunedì. **Short il 20% con il segnale più alto, long il 20% con il più basso** (il verso è scritto qui prima di ogni
calcolo; il verso opposto non si prova e, se esce molto negativo, non si ribalta: sarebbe una prova nuova). Entrata nel 20%, uscita oltre il 40%, pesi come F5 (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200% come nelle prove 189-202
per confrontare, quantità ferme dal lunedì al lunedì), ordini a limite come la prova 56, funding vero, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre). Sul conto: 300% come F5 solo se supera tutto (non si prova ora).

## 5. Cancello 0 (descrittivo, prima di ogni rendimento; il codice stampa i conti e si ferma, i rendimenti si calcolano in un secondo passo)
1. Monete con il segnale per lunedì, dentro l'universo: almeno 40 su 100, altrimenti la settimana salta e si scrive quante.
2. **Contro F5 e G1** (lezione 189-196, 12 dicembre): la quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e di G1, e la correlazione per rango del segnale con il segnale di F5 (funding a 7 giorni, `se.funding_7`), lunedì per lunedì, media.
   **Si ferma** se la quota sullo stesso lato è sopra 40% o il rango è sopra +0,5 in valore assoluto; se il rango è sotto −0,3 si scrive che è il contrario di F5 (come la 193). La quota su qualunque lato non conta (con liste di metà universo vale già circa 50%).
3. **Contro il livello del volume** (sarebbe la dimensione con un altro nome, come la 194): correlazione per rango del segnale con la media di `ln(quote_volume)` a 30 giorni, e con `sigma_30` (volatilità, prova 196), lunedì per lunedì, media.
   **Si ferma** quella variante se il valore assoluto è sopra 0,7 con il livello o sopra 0,8 con la volatilità. Si riporta anche la correlazione con il segnale della 196 A.
4. I conti si scrivono nel rapporto **prima** del calcolo dei rendimenti.

## 6. Esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette di ogni variante.
In più, **contro il caso**: 200 giri in cui il segnale di ogni lunedì è rimescolato a caso fra le monete valide (semi fissi `SEME+i`, stesso motore, stessi costi); la variante conta solo se il suo Sharpe è sopra il 95° percentile dei giri.
**Promettente solo se** passa l'esame, sta sopra il 95° percentile del caso, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore. Un risultato con anni negativi o t robusto sotto 2 è «no».

## 7. Confronto con F5 sugli stessi giorni
F5 **solo** da `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (colonna `netto`, indice delle settimane del file) o dal motore, mai ricalcolata a mano. Sulle settimane in comune fino al 31 dicembre 2024: rendimento l'anno, Sharpe, discesa più profonda,
correlazione con F5 e con G1, Sharpe dopo F5 (alfa su F5 con t), beta verso il Bitcoin, spese e funding l'anno, il conto senza la settimana migliore e senza il 2021, perdite di F5 nelle sue 10 settimane peggiori e cosa fa la variante in quelle settimane.

## 8. Regola delle compagne (15 dicembre, prova 224), solo se l'esame o la correlazione bassa lo giustificano
Sulle settimane in comune: F5 da sola contro F5 + variante con quote fisse (variante 20% del conto, F5 l'80% al 300%; si riporta anche 10/90), rendimento, discesa e Sharpe; e F5 + 20% Bitcoin come seconda base. La compagna conta se batte **tutte e due** le basi
e non è peggiore in discesa. Niente ricerca di quote. Solo da mostrare al proprietario prima di ogni decisione.

## 9. Periodo chiuso e consegna
Sviluppo fino ai lunedì con settimana finita entro il 31 dicembre 2024; dal 1° gennaio 2025 chiuso (`research/VAULT.md`, `vault.controlla_serie`): si apre una sola volta, con lo stesso codice, per una variante che passa esame e revisione di backtest-auditor. Nessun dato dopo il 31 dicembre 2024 letto né stampato.
Si consegna `research/programma7/quarantaseiesima_vv.py`, `RISULTATI_QUARANTASEIESIMA_VV.md`, `risultati_quarantaseiesima_vv/` (`settimane_A.csv.gz`, `settimane_B.csv.gz` con colonna `netto`, il cancello in `cancello.json`), righe in `research/trials/`. A schermo al massimo 20 righe.

## 10. Conto delle prove
Famiglia nuova («variabilità del volume»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## 11. Riga del registro proposta
`VV: la variabilità del volume fra le monete, a settimana come F5 (Chordia, Subrahmanyam e Anshuman, JFE 2001): A coefficiente di variazione del volume in dollari a 90 giorni, B deviazione standard del logaritmo a 30 giorni; short il quinto più variabile, long il meno, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0392 e LIB-0393, Chordia, Subrahmanyam e Anshuman 2001; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_volatilita_volume_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
