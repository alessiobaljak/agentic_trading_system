# Verifica della prova 284 (miscela di F5, G1 e G11 con la tendenza) — 20 dicembre 2026

Regole `DUECENTOTTANTAQUATTRESIMA.md` (commit 8900eb3, committato). Controllo fatto sulle serie: tutte e quattro hanno 1.456 giorni, dal giorno 18631 (lunedì 4 gennaio 2021) al 20086 (domenica 29 dicembre 2024), cioè 208 settimane lunedì-domenica piene; fine al 29 dicembre, quindi nessun giorno del periodo chiuso.
Capitale finale (partenza 1): F5T-C 86,00 (prova 282), G1 T1_s 62,97 (275), G11 T1_s 107,19 (278): le serie ci sono, non serve rifarle.

**Nessuna ambiguità cambia la scelta della serie, della base o del ribilancio: si calcola.** Le chiusure sotto sono di forma o di misura; dove le due letture possibili danno numeri diversi si scrivono tutte e due nel rapporto, ma decide la prima.

1. **Quale serie è «F5T»**: la 282 ha A, B, C. Le regole dicono «282 (F5 C)» e il brief «tetto, stop al minuto»: si usa `giorni_F5T_C.csv.gz` (tetto 30%, stop al minuto). Riferimento F5T sola = la stessa serie.
2. **G1T e G11T**: `giorni_T1_s.csv.gz` della 275 e `giorni_G11_T1_s.csv.gz` della 278. T1_m (citata nel brief) non è nelle regole: non entra, solo proposta.
3. **Riferimenti «solo da mostrare»** (F5 e G1 senza tendenza 50/50): F5 = `giorni_F5_R_minuto` della 282 (stesso motore di F5T-C), G1 = `base_G1_275`. Non sono varianti e non entrano nell'esame.
4. **Ribilancio**: ogni lunedì all'inizio del giorno (anche il primo, con le quote ai valori fissati); durante la settimana ogni conto cresce col suo rendimento giornaliero (`rendimento` della serie). Spesa del ribilancio = differenza assoluta tra peso derivato e quota, per il capitale totale, per 0,05% più lo scarto di prezzo; lo scarto dipende dalla moneta e qui non c'è: **si usa il valore più alto, 0,02%**, quindi 0,07% sulla parte scambiata (prudente). Si scrive anche l'effetto totale in punti l'anno: se è sotto 0,1 punti l'anno non cambia niente.
5. **Concentrazione**: nella revisione della 282 la misura era sulla differenza contro F5; le regole qui dicono «quota del logaritmo del guadagno totale» e danno il ripiego: somma dei log-rendimenti delle 5 migliori settimane diviso la somma di tutte. Si usa il ripiego, sulle 208 settimane 2021-2024 (periodo del punto 4 delle regole); si scrive anche sul 2022-2024. Se i due periodi danno esiti diversi al punto 2 lo si dice nel rapporto; decide il 2021-2024. «Più bassa di almeno 10 punti» = differenza di quote ≥ 0,10.
6. **Sharpe del punto 1**: sulle settimane lunedì-lunedì, media/dev. std. × √52, 2021-2024 (la stessa misura di `terza.numeri_settimana`). Si scrive anche lo Sharpe sui giorni (√365) e quello 2022-2024.
7. **Discesa e mesi**: discesa sui capitali di fine giorno della miscela (le serie non hanno altro); mese = mese solare composto dai rendimenti giornalieri. Per F5T sola stessa misura (la sua discesa al minuto di 282 si scrive accanto).
8. **Esame in vigore**: `asticella.esame(nuove, candidate)` con le 4 miscele come `nuove` e come `candidate` (misure da `terza.numeri_settimana`, `annuo` = composto, `per_anno`), come nella 282; 4 miscele = una famiglia.
9. **«Rendimento composto sotto metà di F5T»**: capitale finale meno 1 della miscela contro metà di quello di F5T; si scrive anche il rapporto dei logaritmi.
10. **Settimane per l'80% del guadagno**: si ordinano le settimane per log-rendimento decrescente e si contano quante servono per sommare l'80% del log totale.
11. **Costi nei conti**: nessun funding in più, come scritto. Un conto in stop resta fermo nella sua serie (rendimento 0).
