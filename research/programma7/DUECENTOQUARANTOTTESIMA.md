# Prova 248 — SW: la stagionalità a ritardi periodici di ogni moneta, a settimana come F5

Bozza di strategy-scout del 17 dicembre 2026 (libreria di fonti del proprietario, parte fattori), **scritta prima di ogni calcolo**: nessun rendimento guardato. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Studio**: Heston e Sadka, «Seasonality in the cross-section of stock returns», Journal of Financial Economics 87, 2008 (il rendimento di un'azione nello stesso mese degli anni scorsi predice quello di oggi; i mesi **diversi** dal suo mese predicono al contrario), righe LIB-0311 e LIB-0315-0319
  della libreria; Keloharju, Linnainmaa e Nyberg, «Return seasonalities», Journal of Finance 71, 2016 (non verificato). Numeri non verificati sui testi.
* **Ragionamento**: se una moneta ha un suo ritmo (sblocchi mensili di token, scadenze mensili, stipendi dei programmi di incentivi, cicli di 28 giorni delle ricompense di rete) il rendimento si ripete a intervalli fissi; chi non guarda il ritmo compra al momento sbagliato.
  Ragionamento debole per le monete (pochi ritmi veri e non uguali per tutte): per questo la probabilità è bassa e la prova costa poco.
* **Controllato nel registro (`--cerca stagional`, `Heston`, `Sadka`, `ritardo`)**: la 202 (OS) divide il rendimento per fascia **oraria** (Heston-Korajczyk-Sadka sull'ora), la 25 è il giorno della settimana uguale per tutte, la 191 e 187 sono Bitcoin ed Ether per ora, le prove sul momento (49, 207)
  usano le ultime settimane. **Nessuna** mette in classifica la media dei rendimenti di **ogni moneta** a ritardi multipli di 4 settimane.
* **Stima onesta (1.000 USDT l'anno)**: +10 punti se riesce, probabilità 0,03; **atteso circa 3 USDT l'anno**. Prova a basso costo (nessun dato nuovo); se non regge chiude le stagionalità per moneta.

## 2. Dati e motore (già nel repository, nessun dato nuovo)
Pannello `vault.pannello_sviluppo()` (colonne `close`, `high`, `low`, `quote_volume`, `taker_buy_quote_volume`, `funding`; fino al 31 dicembre 2024, `research/VAULT.md`), contesto, universo di 100 monete del lunedì (`ps["U"]`),
volatilità a 30 giorni `sigma_30`, pesi e quota in comune dal codice delle prove 189 e 196 (`centonovantaseiesima.contesto`, `centottantanovesima.pesi`, `pesi_g1`, `quota_comune`), importati e non modificati. Nessuna lettura di file `vault_` né di `research/vault/aperture.json`.

## 3. Il segnale (fissato)
Rendimento della settimana di ritardo j (j = 1 è la settimana appena finita): `R_j = ln(close[domenica 7(j−1) giorni prima] / close[domenica 7j giorni prima])`, con le giornate fino alla domenica prima del lunedì.
* **A — stagionale**: media di `R_j` per j in {4, 8, 12, 16, 20, 24}, minimo 5 su 6 settimane valide. Il segno viene dallo studio: **long l'alto, short il basso**.
* **B — fuori stagione**: media di `R_j` per j in {2, 3, 5, 6, 7, 9, 10, 11, 13, 14, 15, 17, 18, 19, 21, 22, 23}, minimo 14 su 17. Il segno viene dallo studio (fuori stagione al contrario): **short l'alto, long il basso**.
**Nota di esecuzione**: in questa prova «short il quinto più alto, long il più basso» della sezione 4 vale per B; per A il verso è l'opposto (long il quinto più alto, short il più basso). Il solo verso che cambia fra le due varianti è questo, fissato qui.
Primo lunedì: **28 giugno 2021** (giorno 18806, 175 giorni dopo il 4 gennaio 2021; si controlla come in VV). Nessun altro insieme di ritardi (6, 13, 26 settimane), nessuna finestra di 12 mesi (la storia non basta).

## 4. Esecuzione (come F5, fissa)
Ogni lunedì 00:00 UTC, con le sole giornate fino alla domenica prima. Una moneta senza il minimo di giorni validi resta fuori quel lunedì. **Short il 20% con il segnale più alto, long il 20% con il più basso** (il verso è scritto qui prima di ogni
calcolo; il verso opposto non si prova e, se esce molto negativo, non si ribalta: sarebbe una prova nuova). Entrata nel 20%, uscita oltre il 40%, pesi come F5 (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200% come nelle prove 189-202
per confrontare, quantità ferme dal lunedì al lunedì), ordini a limite come la prova 56, funding vero, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre). Sul conto: 300% come F5 solo se supera tutto (non si prova ora).

## 5. Cancello 0 (descrittivo, prima di ogni rendimento; il codice stampa i conti e si ferma, i rendimenti si calcolano in un secondo passo)
1. Monete con il segnale per lunedì, dentro l'universo: almeno 40 su 100, altrimenti la settimana salta e si scrive quante.
2. **Contro F5 e G1** (lezione 189-196, 12 dicembre): la quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e di G1, e la correlazione per rango del segnale con il segnale di F5 (funding a 7 giorni, `se.funding_7`), lunedì per lunedì, media.
   **Si ferma** se la quota sullo stesso lato è sopra 40% o il rango è sopra +0,5 in valore assoluto; se il rango è sotto −0,3 si scrive che è il contrario di F5 (come la 193). La quota su qualunque lato non conta (con liste di metà universo vale già circa 50%).
3. **Contro il momento semplice**: correlazione per rango di ogni segnale con il rendimento totale a 24 settimane e con la somma di `R_1..R_4` (le 4 ultime settimane), lunedì per lunedì, media.
   **Si ferma** quella variante se il valore assoluto è sopra 0,8 con il totale a 24 settimane (B ne contiene 17 su 24: se si ferma, resta A; se si ferma anche A la prova è «ferma al cancello» e non si calcola nulla). Si riporta anche quanto vale A dentro il totale.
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
Si consegna `research/programma7/quarantasettesima_sw.py`, `RISULTATI_QUARANTASETTESIMA_SW.md`, `risultati_quarantasettesima_sw/` (`settimane_A.csv.gz`, `settimane_B.csv.gz` con colonna `netto`, il cancello in `cancello.json`), righe in `research/trials/`. A schermo al massimo 20 righe.

## 10. Conto delle prove
Famiglia nuova («stagionalità per moneta»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## 11. Riga del registro proposta
`SW: la stagionalità a ritardi periodici di ogni moneta, a settimana come F5 (Heston e Sadka, JFE 2008): A media dei rendimenti settimanali ai ritardi 4, 8, ..., 24 (long l'alto), B media dei ritardi fuori stagione (short l'alto); quinti, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0311 e LIB-0313-0319, Heston e Sadka 2008; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_stagionalita_per_moneta_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
