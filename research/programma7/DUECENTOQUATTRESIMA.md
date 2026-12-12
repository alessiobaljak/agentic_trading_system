# Prova 204 (FT) — F5 più una strategia che guadagna quando il mercato sale: la tendenza solo in acquisto

Regole scritte il 12 dicembre 2026 dalla sessione principale, **prima di ogni calcolo nuovo**, su richiesta del proprietario («ho capito
che la migliore è F5 ma voglio trovare altre perché quando il mercato sale questa strategia non performa come quando scende»). La esegue
strategy-researcher (prima in modalità verifica); se promettente, backtest-auditor; la miscela in produzione la propone
portfolio-allocator e la decide il proprietario.

## Il perché (con i numeri di oggi, prima delle regole)
* F5 (serie settimanale della ricerca, `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`, 261 settimane 2020-2024):
  nelle 45 settimane in cui Bitcoin scende di più del 5% guadagna in media +2,75% a settimana (73% positive); nelle 75 in cui sale di più
  del 5% solo +0,51% (51% positive); correlazione settimanale con Bitcoin −0,18. Nel 2020 (Bitcoin +349%) F5 −1%. Il proprietario ha
  visto giusto: F5 guadagna soprattutto quando il mercato scende.
* Serve accanto una strategia che guadagni **quando il mercato sale**. La tendenza solo in acquisto della prova 184 (variante A, canali di
  Donchian a 9 orizzonti, 20 monete, Zarattini, Pagani e Barbon 2025) sullo sviluppo fa +62,2% in 4 anni da sola, Sharpe 0,41, e ha
  correlazione −0,19 con F5: da sola non passa l'esame, ma la domanda qui è un'altra: **la miscela F5 + tendenza fa meglio di F5 da sola?**
* Probabilità detta onestamente che la miscela migliori lo Sharpe di F5 senza togliere troppo guadagno: circa 25%.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: le settimane comuni alle due serie, fino a quelle finite entro il 31 dicembre 2024** (la 184 parte dal 4 gennaio 2021).
  Dal 1° gennaio 2025 **periodo chiuso** (`research/VAULT.md`): nessun uso. Lo apre una sola volta la sessione principale se la miscela è
  promettente e passa la revisione; per passare lì valgono le stesse condizioni, stesso codice, nessuna ritaratura.

## Le serie (nessun calcolo nuovo delle strategie)
* **F5**: la serie settimanale netta della prova 186 (riferimento F5 ricalcolato sul periodo di sviluppo,
  `research/programma7/risultati_centottantaseiesima/`; se lì non c'è il riferimento, `settimane_F5.csv.gz` di
  `research/programma6/risultati_controllo_parita/` tagliata al 2024). Esposizione 200% come nella serie; la miscela si confronta a pari
  esposizione di F5.
* **Tendenza**: la serie settimanale netta della variante A della prova 184 (`research/programma7/risultati_centottantaquattresima/
  settimane_A.csv.gz`, colonna `netto`), così com'è.

## Le 2 varianti (fisse)
La miscela si ribilancia ogni lunedì ai pesi fissi (il conto si divide fra le due strategie, ognuna con le sue spese già nella sua serie;
il ribilanciamento fra le due parti non costa, è uno spostamento di capitale sullo stesso conto: si dice come limite).
* **A — 80% F5, 20% tendenza.**
* **B — 65% F5, 35% tendenza.**

## Cosa si misura e come si giudica
Contro F5 da sola sulle stesse settimane: rendimento composto l'anno; Sharpe su 52 settimane; discesa più grande; ogni anno; il guadagno
medio nelle settimane in cui Bitcoin sale di più del 5% e in quelle in cui scende di più del 5% (stessa misura del perché qui sopra);
esame in vigore (`asticella.esame`) sulla serie della miscela, con la probabilità di F5 da sola accanto.
**Condizione per dirla promettente**: lo Sharpe della miscela è più alto di quello di F5 da sola di almeno 0,10, la discesa più grande non è
più profonda, il guadagno nelle settimane di rialzo sopra il 5% sale, il rendimento composto l'anno è almeno l'80% di quello di F5 da sola.

## Conto delle prove
Miscela di due serie già nel conto (famiglia di F5 e famiglia della 184): 2 varianti, nessuna famiglia nuova (la sessione principale conferma).

## Cosa si consegna
`research/programma7/duecentoquattresima.py`, `RISULTATI_DUECENTOQUATTRESIMA.md` (tabella F5, A, B; la tabella delle settimane per
movimento di Bitcoin), `risultati_duecentoquattresima/settimane_A.csv.gz` e `_B` (colonna `netto`, indice in giorni come le altre prove);
ogni variante in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`204: FT: F5 più la tendenza solo in acquisto della 184 (richiesta del proprietario del 12 dicembre: una strategia che guadagni quando il
mercato sale): A 80/20, B 65/35, ribilanciate ogni lunedì; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
