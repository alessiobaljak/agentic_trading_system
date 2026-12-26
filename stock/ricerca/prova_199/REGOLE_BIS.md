# Prova 199 bis: come la 199, con l'ordine già eseguibile trattato come fa la borsa (scritta il 26/12/2026, dopo i risultati della 199)

## Cosa è successo, detto apertamente
La 199 ha perso tutto: V0 −44,6% l'anno nel 2018-2024 e −60,7% nel 2025-2026. Prima di crederci ho guardato dove finiva il guadagno (`diagnosi.py`): in media il prezzo dopo l'apertura si muove contro di noi solo dello 0,005% alle 9:31 e dello 0,12% alle 10:30 (0,035% e 0,062% nel 2025-2026), mentre il conto perdeva lo 0,40-0,50% a posizione. La differenza viene da una **regola mia sbagliata**: «prezzo ricevuto: `L`, mai meglio». Se alle 9:31 il titolo vale già lo 0,6% più di `L`, un ordine di vendita con limite `L` non si esegue a `L`: si esegue subito al denaro, che è più alto. La borsa è obbligata a dare il prezzo migliore. La regola buttava via metà dei casi buoni e teneva tutti i cattivi.
**La correzione nasce dopo aver visto i risultati**: per questo è una prova a parte, con lo sconto per 16 versioni (le 12 di prima più 4), e una conferma può venire solo in avanti.

## Cosa cambia (tutto il resto di `REGOLE.md` vale alla lettera)
All'invio, il denaro si stima dall'ultimo prezzo scambiato (chiusura della barra al minuto precedente l'invio) meno la mezza forbice misurata un minuto dopo l'asta, **0,294%** (misura 198); la lettera allo stesso modo, più lo 0,294%.
* Chi vende: se il denaro stimato è ≥ `L`, l'ordine si esegue subito a quel denaro. Altrimenti resta in attesa a `L`, come nella 199.
* Chi ricompra: se la lettera stimata è ≤ `L`, si esegue subito a quella lettera. Altrimenti resta in attesa.
Se manca la barra precedente, l'ordine resta in attesa a `L`.

Stesse 4 versioni, stessa V0, stessa lettura in 7 condizioni; condizione 4 con 16 versioni; nella condizione 5 anche lo 0,294% si moltiplica per 1,5.

## Lettura
Se la V0 passa: revisore. Se non passa: **chiusa davvero**, nessun'altra correzione, e resta solo la strada del prezzo ufficiale d'apertura.

## Stima (non misura)
Dal movimento medio già visto mi aspetto circa 25% l'anno nel 2018-2024 e meno dello SPY nel 2025-2026: probabilità di passare tutte **0,10**.
