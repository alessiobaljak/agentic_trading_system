# Prova 286 (numero provvisorio) — SQ: F5 con la tendenza solo dove serve, il filtro sul lato venduto e quello sul lato comprato separati

Bozza di strategy-scout del 20 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**.

## 1. Il perché
* **Fatto**: la revisione della 282 dice che l'82% del vantaggio di F5 con la tendenza sta in 5 settimane. Se il vantaggio viene da poche settimane in cui il filtro ha tolto vendite di monete che salivano forte (schiacciate al rialzo), il resto del filtro (il lato comprato, e le monete tolte in tutte le altre settimane) è rumore che costa spese (F5T cambia più monete).
* **Ragione economica**: i due lati non hanno la stessa storia. Sul lato **venduto** pesa il rischio di rialzo senza limite (chi vende a funding alto è la folla da cui i compratori forzati prendono il prezzo; Brunnermeier e Pedersen 2009). Sul lato **comprato** una moneta sotto la sua media, con funding negativo, è proprio quella che F5 compra perché le vendite sono affollate: la tendenza giù è parte della ragione per cui si compra, quindi il filtro può togliere i casi buoni. Con le prove 275, 278 e 282 si sa solo l'effetto dei due lati insieme.
* **Registro** (`--cerca tendenza`, `lato`, `F5T`): 45, 184, 204, 275-282 provano il filtro su due lati, mai separati. Non è nuova la tendenza, è nuova la **scomposizione**; serve a decidere cosa mettere in demo (meno regole = meno modi di sbagliare).
* **Stima**: non cerca più rendimento, ma una regola più semplice e meno concentrata. **Atteso circa 5 USDT l'anno** (probabilità 0,3 che il solo lato venduto basti × circa 15 USDT dalle spese in meno).

## 2. Base e motore
La 282-C (F5 al 300%, tendenza T1_s, tetto 30% per moneta, stop al minuto sul prezzo mark nei giorni a rischio) e F5 com'è; stesso motore, stessi costi, regola dei 5 monete per lato della 275 (sotto 5 il filtro di quel lato non si applica).

## 3. Varianti (3, fissate)
**A** filtro T1_s solo sul lato venduto (il lato comprato resta com'è); **B** filtro solo sul lato comprato; **C** filtro sul lato venduto con il solo taglio forte: tolta dal lato venduto la moneta il cui prezzo sta sopra la media dei 20 giorni **di almeno 2 volte la volatilità giornaliera dei 30 giorni** (soglia fissata, non cercata), il lato comprato non cambia.

## 4. Esame
Sul 2021-2024 (scelta e prova non separate: tre varianti, nessuna scelta, tutte giudicate): contro **F5** e contro la **282-C** sugli stessi lunedì. Si scrivono per ogni variante: rendimento di ogni anno, quota del guadagno nelle 5 settimane migliori, numero di monete tolte per lato e per settimana, spese l'anno. Una variante passa se: (1) fa almeno il 70% del vantaggio della 282-C su F5 in rendimento composto; (2) Sharpe e discesa non peggiori di 0,1 e 3 punti; (3) quota nelle 5 settimane migliori **più bassa** di quella della 282-C; (4) ogni anno positivo; (5) esame in vigore con le 3 varianti nel conto. Se passa A o C il risultato è «il filtro serve solo sul lato venduto»: regola più semplice per il demo.

## 5. Periodo e consegna
Fino al 31 dicembre 2024; il chiuso è già stato aperto per la 278 e la 282: nessuna terza apertura senza il proprietario. `research/programma7/duecentottantaseiesima.py`, `RISULTATI_...`, `research/trials/...csv`. Una famiglia: «parti del filtro della tendenza», 3 varianti.
