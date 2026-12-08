# Risultati prova 183: lo stop del conto di F5 al 300% guardato a fine settimana

## Riepilogo
* Esito secondo la condizione scritta prima: **non promettente**, per tutte e due le varianti. Rendono più del riferimento in composto (+6993% contro +6337%), zero liquidazioni all'1% e al 2,5%, ma **il guadagno sparisce togliendo l'episodio più grande** (agosto 2026): senza, A +7841% contro riferimento +8673%.
* Esame in vigore (`asticella.esame`): A e B, probabilità che non sia fortuna 0,75 (soglia 0,80), t robusto 3,87, ogni anno positivo: «non promettente». (Il riferimento nella 174 stava a 0,67.)
* **B è identica ad A**: lo stop d'emergenza a −50% dal massimo dentro la settimana non scatta mai (la discesa più grande sulle chiusure orarie è −40,5%).
* La differenza settimanale con il riferimento ha t robusto 0,15: la differenza non è distinguibile da zero.
* Il ricalcolo del riferimento (la A della 174) non torna esattamente (+6337% contro +6298%): vedi Anomalie. Stessi 3 stop, stesse date, 0 liquidazioni: la sostanza non cambia.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole `research/programma7/CENTOTTANTATREESIMA.md`, commit a07dc9e. Citazione: «**A — solo a fine settimana**: lo stop (−35% dal massimo e pavimento al 65%) si guarda **solo alla chiusura della settimana** (domenica 24:00 UTC, prima del ribilanciamento del lunedì), sul valore del conto a quell'ora. Dentro la settimana nessuno stop: si guarda solo la liquidazione, ora per ora. **B — fine settimana più emergenza**: come A, più uno **stop d'emergenza dentro la settimana a −50% dal massimo**, guardato ora per ora come quello di oggi (stessa ripartenza). Il massimo del conto è quello di tutte le ore.» Scala di tempo: settimanale (300 settimane dal 4 gennaio 2021 al 4 ottobre 2026), conto per ora dentro la settimana con le candele a 1 ora.

## Implementazione (file, commit)
* `research/programma7/centottantatreesima.py` (usa dalla 174 `contesto`, `conta`, `rapporti_orari`, `metriche` e, per il riferimento, la `simula` della 174 senza modifiche; `simula183` è la stessa costruzione con lo stop guardato solo all'ora 167 e, per B, l'emergenza). Commit di partenza 386a145; i file nuovi non sono committati.
* Risultati: `research/programma7/risultati_centottantatreesima/` (`settimane_A.csv.gz`, `settimane_B.csv.gz` colonna `netto`, indice in giorni dall'epoca; `ore_A.csv.gz`, `ore_B.csv.gz`, `risultati.json`, `esame.json`, `confronto_riferimento.json`). Seme 183.

## Varianti provate
2 varianti (A, B) più il riferimento: 3 righe in `research/trials/centottantatreesima.csv` (riferimento, A, B). Nessuna fallita. Nessuna famiglia nuova (348 → 350 come scritto).

## Risultati (spese a limite, come il bot)
| | Riferimento (A della 174, stop ora per ora) | A (solo a fine settimana) | B (+ emergenza −50%) |
|---|---|---|---|
| Settimane | 300 | 300 | 300 |
| Composto sul periodo | +6337% | +6993% | +6993% |
| Annuo composto | +106,3% | +109,9% | +109,9% |
| Composto dal 3 gennaio 2022 / annuo | +1148% / +70,1% | +1485% / +78,8% | uguale ad A |
| Discesa a fine settimana / fine giorno | −40,5% / −42,0% | −37,9% / −39,6% | uguale |
| Discesa dentro: chiusure orarie / caso peggiore | −44,7% / −70,7% | −40,5% / −70,7% | uguale |
| Sharpe su 52 settimane (equity con stop) | 1,83 | 1,93 | 1,93 |
| t robusto / probabilità che non sia fortuna | (non calcolata qui) | 3,87 / 0,75 | 3,87 / 0,75 |
| Spese / funding annui (punti) | 5,1 / −36,6 (incassato) | 5,1 / −36,9 | uguale |
| Stop scattati | 3: 8 feb 2021, 8 gen 2024, 3 ago 2026 | 2: 15 feb 2021, 4 mar 2024 (entrambi alla chiusura della domenica) | uguale; emergenza mai |
| Liquidazioni 1% / 2,5% | 0 / 0 | 0 / 0 | 0 / 0 |
| Garanzia massima, ore oltre il 100% | 135%, 9 | 144%, 53 (dal 8 feb 2021) | uguale |
| Settimana peggiore / giorno peggiore | −27,4% (8 feb 2021) / −15,1% | −22,0% (26 feb 2024) / −15,1% | uguale |
Per anno (composto con stop), riferimento contro A: 2021 +416% / +348%; 2022 +57% / +57%; 2023 +51% / +51%; 2024 +142% / +152%; 2025 +102% / +102%; 2026 +7,6% / +31,0%. Ogni anno positivo.
Contro il riferimento: differenza media settimanale +0,013%, t robusto 0,15. Quattro gruppi di settimane diverse, contributo in log alla differenza: feb-mar 2021 −0,142 (A peggio), gen 2024 +0,033, mar 2024 +0,009, ago 2026 +0,197 (A meglio). Senza il gruppo di agosto 2026 (tolto da tutte e due le serie): A +7841%, riferimento +8673%; il guadagno non resta. Il guadagno viene quindi quasi tutto da un episodio (3 agosto 2026: stop del riferimento a metà settimana, rimbalzo dopo).
Somma dei rendimenti delle settimane in cui il conto è fuori (come sarebbero andate senza stop): riferimento −8,1% (lo stop ha evitato una perdita), A +15,6% (lo stop ha perso un guadagno).

## Variante migliore e sua sensibilità alle varianti vicine
Per composto A = B. Le due non si distinguono perché l'emergenza a −50% non scatta mai sul passato. Una soglia più vicina (per esempio −45%) non è una variante prevista e non è stata provata. Sensibilità alla variante «riferimento»: perdita in feb-mar 2021 (A aspetta la domenica e chiude a −9% dopo un'altra settimana di discesa) e guadagno in agosto 2026.

## Anomalie e possibili errori di motore o dati
1. **Il ricalcolo del riferimento non torna esattamente con la 174**: composto +6337% (oggi) contro +6298% (174); annuo 106,3% contro 106,1%; discesa a fine settimana −40,46% contro −40,46%; caso peggiore −70,7% contro −69,3%; differenza massima settimana per settimana 5,8e-3; stessi tre stop e stesse date; 0 liquidazioni; garanzia massima uguale (134,95%). Causa letta nei file: le candele a 1 ora ricostruite l'8 dicembre dai file mensili hanno più buchi: monete-settimana senza candele 433 su 15173 (174: 0), e variazioni a limite senza candele 573 (174: 25), quindi più spese a mercato e più monete con la sola chiusura settimanale. Non cambia la sostanza (stesse date di stop, stesse liquidazioni), quindi proseguito. `confronto_riferimento.json`.
2. Caso peggiore dell'ora: 10 ottobre 2025 ore 21 UTC, −70,7% in un'ora; è un limite alto (minimi e massimi di tutte le monete sommati nella stessa ora), non una perdita avvenuta.
3. A fine settimana con lo stop solo alla domenica la garanzia usata sopra il 100% arriva a 53 ore (9 nel riferimento): non è liquidazione per la regola scritta (1% e 2,5% sul caso peggiore), ma è più vicino al limite.
4. Non ho controllato in un confronto separato che `simula183` senza stop dentro la settimana coincida bit per bit con `simula` della 174 quando lo stop ha la stessa regola: le due condividono la costruzione (copiata) ma la regressione diretta non è stata eseguita.

## Varianti non previste che proporrei (non eseguite)
* Emergenza dentro la settimana più vicina (−40% o −45%), dato che a −50% non scatta mai.
* Stop guardato a metà e fine settimana (due controlli a settimana) invece che solo a fine settimana.

## Domande aperte
* Il candele a 1 ora ricostruite hanno più buchi della versione usata nella 174 (433 monete-settimana senza candele contro 0): va bene usare il ricalcolo di oggi come riferimento, o si preferisce confrontare con i numeri della 174 (+6298%)?
* Lo stop alla domenica fa stare fuori una settimana intera (lettura 2); se si voleva ripartire il lunedì subito dopo lo stop, la regola va scritta diversa (non eseguito).

## Letture delle regole che ho dovuto scegliere
1. «Valore del conto a quell'ora» a fine settimana = valore alla chiusura dell'ora 167 (domenica 23:00-24:00 UTC), `Vc[167]` con le spese del giro e senza funding, come la 174 per lo stop dentro la settimana; il livello è il più alto fra il 65% del massimo di tutte le ore (dall'inizio della fase, ore della settimana comprese) e il 65% del capitale della fase.
2. Ripartenza: giorno dello stop D = domenica (lunedì + 6); «primo lunedì con data ≥ D + 3» è il lunedì + 14 (il lunedì + 7 ha data D + 1, troppo presto). Quindi dopo uno stop alla domenica il conto sta fuori la settimana seguente intera e riparte il lunedì successivo con i pesi di quel lunedì, pagando l'apertura («settimane fuori 1»).
3. Stop dentro la settimana di B: solo −50% dal massimo (non il pavimento al 65% del capitale di fase, che vale a fine settimana); stessa chiusura a mercato con commissione e scarto come la 174, funding pro rata.
4. Se non scatta lo stop, il rendimento della settimana è come senza stop; se scatta alla domenica, si chiude tutto a mercato (costo di chiusura) e la settimana vale `Vc[167]−1−funding−chiusura`.
5. «Episodio più grande»: gruppi di settimane consecutive in cui la variante e il riferimento differiscono (soglia 1e-9); il più grande è quello con il contributo in log più alto in valore assoluto; si pongono a zero i rendimenti di quelle settimane in tutte e due le serie e si ricompone.
6. «Dal 3 gennaio 2022»: dalle settimane con lunedì ≥ 3 gennaio 2022; annualizzato su settimane × 7 / 365,25.
7. t robusto della differenza: Newey e West con 4 ritardi e pesi di Bartlett, scritto in questo file (non c'è una funzione pronta); l'esame ufficiale è `asticella.esame` con nomi «183 A», «183 B».
8. Liquidazione contata fino all'ora dello stop (A: sempre fino all'ora 167); il riferimento è la A della 174 ricalcolata con `centosettantaquattresima.simula` così com'è.

## Riga 183 proposta
| 183 | **SF: lo stop del conto di F5 al 300% guardato a fine settimana** (leva 2 della lista delle leve di profitto, 8 dicembre): A stop −35% e pavimento 65% solo a fine settimana, B con in più emergenza a −50% dentro la settimana (mai scattata: B = A); candele a 1 ora, liquidazione 1% e 2,5%; sul passato composto +6993% contro +6337% del riferimento, 0 liquidazioni, probabilità che non sia fortuna 0,75 e t robusto 3,87; **non promettente**: senza l'episodio di agosto 2026 il guadagno sparisce (A +7841% contro riferimento +8673%), t della differenza 0,15 (`programma7/RISULTATI_CENTOTTANTATREESIMA.md`) | 2 | fatta | non promettente |
