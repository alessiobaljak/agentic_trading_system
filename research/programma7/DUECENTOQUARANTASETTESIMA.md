# Prova 247 — RR: l'inversione del residuo dal mercato (arbitraggio statistico), a settimana come F5

Bozza di strategy-scout del 17 dicembre 2026 (libreria di fonti del proprietario, parte fattori), **scritta prima di ogni calcolo**: nessun rendimento guardato. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor se promettente.

## 1. Il perché
* **Studi**: Avellaneda e Lee, «Statistical Arbitrage in the U.S. Equities Market», Quantitative Finance 10, 2010 (libreria LIB-0250; chi si è mosso **più del suo gruppo** nei giorni scorsi ritorna; Sharpe lordo circa 1,1 sulle azioni americane 1997-2007, molto sceso dopo il 2002);
  Blitz, Huij e Martens (2011) mostrano il lato opposto per i residui a 12 mesi (già prova 190); Gatev, Goetzmann e Rouwenhorst, RFS 2006 (LIB-0253; le coppie, già la prova 40). Numeri non verificati sui testi.
* **Ragionamento (chi perde dall'altra parte)**: quando una moneta sale **più del mercato** senza che il mercato salga, di solito è stato un compratore con fretta (o una storia) che ha spostato il prezzo in un libro sottile; chi arriva dopo paga lo spostamento, il prezzo ritorna.
  Togliere il mercato è il punto nuovo: l'inversione grezza (prove 67, 85, 192) mescola il rimbalzo dell'intero mercato, che non è un segnale fra monete.
* **Controllato nel registro (`--cerca inversione`, `residu`, `Avellaneda`, `una settimana`)**: sono provate l'inversione a 1 giorno grezza (24, 67, 85), l'inversione a una settimana **condizionata al volume** (192, perdente: −10% e −25% l'anno), il momento **residuo** a 12 mesi (190), la volatilità residua (196) e le coppie (40).
  **Non trovata**: l'inversione del residuo dal mercato a 3 e 7 giorni come segnale unico. Dubbio scritto: la 192 perde con il verso dell'inversione; se la causa è che nel 2021-24 il rimbalzo non c'era, anche RR perderà (il cancello e l'esame lo diranno).
* **Stima onesta (1.000 USDT l'anno)**: se riesce +15 punti l'anno (+150 USDT), probabilità 0,04; **atteso circa 6 USDT l'anno**.

## 2. Dati e motore (già nel repository, nessun dato nuovo)
Pannello `vault.pannello_sviluppo()` (colonne `close`, `high`, `low`, `quote_volume`, `taker_buy_quote_volume`, `funding`; fino al 31 dicembre 2024, `research/VAULT.md`), contesto, universo di 100 monete del lunedì (`ps["U"]`),
volatilità a 30 giorni `sigma_30`, pesi e quota in comune dal codice delle prove 189 e 196 (`centonovantaseiesima.contesto`, `centottantanovesima.pesi`, `pesi_g1`, `quota_comune`), importati e non modificati. Nessuna lettura di file `vault_` né di `research/vault/aperture.json`.

## 3. Il segnale (fissato)
Rendimento giornaliero semplice `r` di ogni moneta e media `m` delle monete dell'universo del giorno (come nella 196). Per ogni lunedì L (indice i):
* **Stima**: regressione di `r` su `m` con intercetta sui 90 giorni da `i−97` a `i−8` (almeno 70 validi), cioè **prima** degli ultimi 7 giorni (la stima non vede la finestra del segnale).
* **Residuo del giorno** `e = (r − media_r_stima) − beta · (m − media_m_stima)` per i giorni da `i−7` a `i−1`.
* **A** — somma dei residui degli ultimi **7** giorni (minimo 6 validi). **B** — somma dei residui degli ultimi **3** giorni (minimo 3 validi).
Verso: **short il quinto con il residuo più alto, long il più basso** (inversione), come scritto in sezione 4.
Primo lunedì: **12 aprile 2021** (giorno 18729, 98 giorni dopo il 4 gennaio 2021). Nessuna regressione su più fattori, nessuna soglia di velocità di ritorno (kappa), nessuna altra finestra.

## 4. Esecuzione (come F5, fissa)
Ogni lunedì 00:00 UTC, con le sole giornate fino alla domenica prima. Una moneta senza il minimo di giorni validi resta fuori quel lunedì. **Short il 20% con il segnale più alto, long il 20% con il più basso** (il verso è scritto qui prima di ogni
calcolo; il verso opposto non si prova e, se esce molto negativo, non si ribalta: sarebbe una prova nuova). Entrata nel 20%, uscita oltre il 40%, pesi come F5 (inverso della volatilità a 30 giorni, ogni lato 100% del conto, esposizione 200% come nelle prove 189-202
per confrontare, quantità ferme dal lunedì al lunedì), ordini a limite come la prova 56, funding vero, costi confermati (0,05% a mercato, 0,02% a limite, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre). Sul conto: 300% come F5 solo se supera tutto (non si prova ora).

## 5. Cancello 0 (descrittivo, prima di ogni rendimento; il codice stampa i conti e si ferma, i rendimenti si calcolano in un secondo passo)
1. Monete con il segnale per lunedì, dentro l'universo: almeno 40 su 100, altrimenti la settimana salta e si scrive quante.
2. **Contro F5 e G1** (lezione 189-196, 12 dicembre): la quota di monete **sullo stesso lato** di F5 (a caso circa 25%) e di G1, e la correlazione per rango del segnale con il segnale di F5 (funding a 7 giorni, `se.funding_7`), lunedì per lunedì, media.
   **Si ferma** se la quota sullo stesso lato è sopra 40% o il rango è sopra +0,5 in valore assoluto; se il rango è sotto −0,3 si scrive che è il contrario di F5 (come la 193). La quota su qualunque lato non conta (con liste di metà universo vale già circa 50%).
3. **Contro l'inversione grezza**: correlazione per rango del segnale con il rendimento grezzo degli stessi 7 e 3 giorni (il segno cambia: l'inversione grezza è meno il rendimento), lunedì per lunedì, media; **si ferma** sopra 0,9 in valore assoluto (sarebbe lo stesso segnale con un altro nome). Si riporta anche la correlazione con la 196 A.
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
Si consegna `research/programma7/quarantottesima_rr.py`, `RISULTATI_QUARANTOTTESIMA_RR.md`, `risultati_quarantottesima_rr/` (`settimane_A.csv.gz`, `settimane_B.csv.gz` con colonna `netto`, il cancello in `cancello.json`), righe in `research/trials/`. A schermo al massimo 20 righe.

## 10. Conto delle prove
Famiglia nuova («inversione del residuo dal mercato»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## 11. Riga del registro proposta
`RR: l'inversione del residuo dal mercato fra le monete, a settimana come F5 (Avellaneda e Lee, Quantitative Finance 2010): A residuo di 7 giorni, B residuo di 3 giorni, beta stimata sui 90 giorni prima; short il quinto più alto, long il più basso, pesi di F5; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, LIB-0250, Avellaneda e Lee 2010; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_inversione_residuo_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
