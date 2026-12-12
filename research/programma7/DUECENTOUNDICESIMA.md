# Prova 211 (CR) — il funding incassato su Bitcoin ed Ether, coperto a pronti, accanto a F5

Regole scritte il 12 dicembre 2026 dalla sessione principale, **prima di ogni calcolo nuovo**, su richiesta del proprietario («devi per
forza trovare qualcosa per fare bene quando il mercato sale, in pratica altre strategie»). Riapre l'idea 40 della coda («il carry»), chiusa
senza dati il 23 ottobre (decisione del proprietario del 7 dicembre: nessuna idea si scarta senza dati). La esegue strategy-researcher
(prima in modalità verifica); se promettente, backtest-auditor.

## Il perché (motivo proprio, non il rialzo del mercato)
* Comprare Bitcoin (o Ether) a pronti e vendere lo stesso valore sul perpetuo annulla il prezzo: resta **il funding incassato, meno i
  costi, più il cambio della base**. Chi paga è la folla che vuole stare lunga a leva: **paga di più proprio quando il mercato sale** (nella
  prova 97, sul lato venduto di F5, il funding incassato per nozionale è stato 2021 +48%, 2022 +4%, 2023 +11%, 2024 +16%). È un guadagno che
  viene dai rialzi senza scommettere sul prezzo: a mercato fermo il prezzo non pesa per costruzione.
* La prova 97 perdeva quasi tutto nelle spese del giro settimanale (8-9 punti l'anno su monete piccole, 0,15% a pronti per lato). Qui:
  solo Bitcoin ed Ether (le spese più basse, i perpetui più liquidi), posizione tenuta, giro solo all'entrata e all'uscita.
* Contro (scritto prima): Borri, Liu, Tsyvinski e Wu (2025) trovano il carry senza rendimento nel 2025; il funding di base di Binance
  (0,01% ogni 8 ore, circa 11% l'anno sul nozionale) diviso per il capitale (1,5 volte il nozionale) dà circa 7% l'anno prima dei costi.
  Probabilità detta onestamente che la miscela con F5 migliori: circa 20%.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai lunedì con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025 **periodo
  chiuso** (`research/VAULT.md`); non si leggono i file `vault_` né `research/vault/aperture.json`.

## Dati e conto (come la prova 97, `research/programma7/TRENTACINQUESIMA.md` e `trentacinquesima.py`)
* Prezzi a pronti BTCUSDT ed ETHUSDT già scaricati per la 97; perpetui, funding vero e costi del pannello (`seconda.costi_moneta`).
* Conto della settimana per unità di nozionale: rendimento a pronti − rendimento del perpetuo + funding incassato (regolamenti veri).
  Costi: a pronti **0,15% per lato** (0,10% di commissione più 0,05% di scarto), perpetuo come le altre prove (0,05% a mercato, scarto
  0,01%), solo quando si entra o si esce. **Capitale = 1,5 volte il nozionale** (pronti + margine del perpetuo a leva 2), come la 97.
* Metà del nozionale su Bitcoin, metà su Ether.

## Le 2 varianti (fisse)
* **A — sempre**: la coppia coperta è tenuta per tutto il periodo.
* **B — solo con il funding alto**: si entra il lunedì se la media del funding a 8 ore dei 7 giorni prima (media di Bitcoin ed Ether) è
  sopra lo 0,01% (il livello di base di Binance), si esce il lunedì in cui scende sotto; altrimenti in contanti.

## Cosa si misura e come si giudica
Da sola e in miscela con F5 (75% F5, 25% carry, ribilanciata ogni lunedì come la prova 205; F5 dalla serie usata dalla 205), contro F5 da
sola sulle stesse settimane: rendimento composto l'anno; Sharpe su 52 settimane; discesa più grande; ogni anno; il guadagno medio nelle
settimane in cui Bitcoin sale di più del 5% e in quelle in cui scende di più del 5%; la correlazione del carry con Bitcoin (deve essere
vicina a zero); il funding incassato e le spese l'anno; l'esame in vigore (`asticella.esame`) sul carry da solo e sulla miscela.
**Condizione per dirla promettente** (tutte): (1) il carry da solo ha guadagno netto positivo con t robusto almeno 2; (2) la sua
correlazione settimanale con Bitcoin è fra −0,2 e +0,2 (non è una scommessa sul prezzo); (3) nelle settimane di rialzo di Bitcoin oltre
il 5% la miscela guadagna più di F5 da sola; (4) lo Sharpe della miscela è almeno quello di F5 da sola e la discesa non è più profonda.

## Conto delle prove
Famiglia nuova («carry a pronti su Bitcoin ed Ether»; la 97 era il lato venduto di F5), 2 varianti: conto +2, N +1 (la sessione principale
conferma).

## Cosa si consegna
`research/programma7/duecentoundicesima.py`, `RISULTATI_DUECENTOUNDICESIMA.md`, `risultati_duecentoundicesima/settimane_A.csv.gz` e `_B`
(il carry da solo, colonna `netto`, indice in giorni dall'epoca) e `settimane_miscela_A.csv.gz`, `_B`; ogni variante in `research/trials/`.
A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`211: CR: il funding incassato su Bitcoin ed Ether coperto a pronti (idea 40 riaperta; richiesta del proprietario del 12 dicembre:
guadagnare quando il mercato sale): A sempre, B solo con il funding a 7 giorni sopra lo 0,01%; da solo e in miscela 75/25 con F5;
sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
