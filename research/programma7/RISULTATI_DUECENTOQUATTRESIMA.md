# Risultati prova 204: F5 più la tendenza solo in acquisto (sviluppo 2021-2024)

### Riepilogo
**PROMETTENTE solo la variante A (80/20)** secondo la condizione scritta prima; la B (65/35) no (rendimento composto l'anno al 69% di F5, serve l'80%). Esame in vigore: NON PROMETTENTE per tutte e tre, F5 da sola compresa (probabilità che non sia fortuna sotto 0,80). Nessun dato dopo il 31 dicembre 2024 letto.

### La prova come è scritta e scala di tempo
Regole `research/programma7/DUECENTOQUATTRESIMA.md` (commit 569576f): «la miscela si ribilancia ogni lunedì ai pesi fissi»; A 80% F5 + 20% tendenza, B 65% + 35%. «Condizione per dirla promettente: lo Sharpe della miscela è più alto di quello di F5 da sola di almeno 0,10, la discesa più grande non è più profonda, il guadagno nelle settimane di rialzo sopra il 5% sale, il rendimento composto l'anno è almeno l'80% di quello di F5 da sola.» Scala: settimanale (lunedì-domenica), 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024.

### Implementazione
`research/programma7/duecentoquattresima.py` (non committato; base HEAD fb648f0). Serie: F5 = `risultati_centottantaseiesima/settimane_riferimento.csv.gz` colonna `netto`; tendenza = `risultati_centottantaquattresima/settimane_A.csv.gz`. Miscela = w·F5 + (1−w)·tendenza, settimana per settimana (ribilancio senza costo: limite dichiarato). Bitcoin: chiusura di domenica d+6 su chiusura di domenica d−1 dal pannello di sviluppo. Verifica: `risultati_duecentoquattresima/VERIFICA.md`.

### Varianti provate
2 (A, B) più il riferimento F5; 3 righe in `research/trials/duecentoquattresima.csv`.

### Risultati (208 settimane, tutte le serie nette; costi dentro le due serie)
| | F5 | A 80/20 | B 65/35 |
|---|---|---|---|
| composto sui 4 anni | +982% | +679% | +492% |
| composto l'anno | +81,4% | +67,1% | +56,0% |
| Sharpe su 52 settimane | 2,10 | 2,24 | 2,20 |
| discesa più grande | -26,7% | -17,9% | -12,5% |
| 2021 / 2022 / 2023 / 2024 (composto) | +217 / +37 / +34 / +88% | +180 / +23 / +33 / +71% | +151 / +14 / +32 / +58% |
| guadagno medio settimana, Bitcoin sopra +5% (52 sett.) | +0,89% (63% positive) | +1,48% (67%) | +1,92% (77%) |
| guadagno medio settimana, Bitcoin sotto -5% (40 sett.) | +2,90% (80%) | +1,53% (72%) | +0,50% (60%) |
| altre settimane (116) | +0,83% | +0,69% | +0,58% |
| esame in vigore: probabilità / t robusto | 0,56 / 3,42 | 0,65 / 3,44 | 0,63 / 3,33 |
| esito esame | NON PROMETTENTE | NON PROMETTENTE | NON PROMETTENTE |
Ogni anno positivo: sì per tutte e tre. Condizioni: A le rispetta tutte (Sharpe +0,14, discesa meno profonda, rialzi 0,89→1,48%, composto l'anno 82% di F5); B: Sharpe +0,10 (0,10 appena), discesa, rialzi sì, composto l'anno 69% (no). Costo medio: non misurato qui (le spese sono già nelle due serie).

### Variante migliore e sensibilità
A. Passando da 80/20 a 65/35 lo Sharpe resta quasi uguale (2,24 → 2,20), la discesa scende ancora, ma il rendimento cala e il guadagno nei ribassi di Bitcoin crolla (2,90% → 1,53% → 0,50%): la tendenza toglie ai ribassi quanto dà ai rialzi. Il risultato cambia in modo regolare, nessun salto.

### Anomalie e possibili errori
1. La serie `settimane_A` della 184 composta settimana per settimana dà +38,3%, mentre il rapporto della 184 scrive +62,2% (Sharpe uguale, 0,41). Non ho cercato la causa (forse il rendimento composto della 184 è sul conto giornaliero). Non cambia l'Sharpe, ma cambia il composto della tendenza da sola e quindi un po' i numeri della miscela.
2. F5 da sola ha probabilità 0,56 (sotto 0,80) sul mazzo tagliato al 2024: l'esame in vigore la boccia in sviluppo; la miscela non lo cambia.
3. F5 e tendenza sono nette con ordini limite (186) e le spese della 184; la serie F5 di riferimento (186) ha 81% l'anno, più alta di quanto ricordato dal perché delle regole (261 settimane, 2020 compreso).

### Varianti non previste (non eseguite)
Pesi 90/10; tendenza A con spese a mercato (`settimane_A_limite`); miscela a esposizione F5 300%.

### Domande aperte
1. La tendenza ha esposizione massima 100% contro il 200% di F5: «a pari esposizione» va letto come ho fatto (pesi sul conto, senza riscalare)? Se si riscala la tendenza a 200% i numeri cambiano.
2. Quale composto della tendenza è giusto (38% settimanale o 62% del rapporto 184)?
3. Il conto delle prove (famiglie) conferma 2 varianti, nessuna famiglia nuova?

### Letture scelte
Vedi VERIFICA.md: colonna `netto` (non `netto_mercato`); settimana di Bitcoin d−1 → d+6; composto l'anno su 208 settimane; anni = composto per anno solare; esame con `asticella.esame` e mazzo tagliato come la 186.
