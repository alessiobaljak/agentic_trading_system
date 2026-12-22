# Prova 292 — MI: quanto costano i minuti fra la mezzanotte e l'acquisto (F5 e F5 con la tendenza)

Regole della sessione principale, 22 dicembre 2026, 08:25 UTC, **scritte prima di ogni calcolo sui minuti**. Idea 298. Misura dell'esecuzione, non una strategia nuova.

## Il fatto visto
* `research/miglioramenti/misure_f5/settimana_g1_controllo.py` (22 dicembre): dall'8 al 20 dicembre G1 nel paper sta 1,7 punti sotto la ricerca misurando alle stesse ore, e quasi tutto viene dai
  giorni in cui cambia molte monete (8, 9 e 14 dicembre: −0,46, −1,02, −1,20); negli altri le differenze sono piccole e si compensano. È il problema A26 di gate2.
* Il bot compra tardi: F5 alle 00:09-00:10 UTC, G1 alle 00:09 (il lunedì 00:14), F5 con la tendenza e il secondo demo alle 00:15, G11 00:14-00:20, G1 neutra 00:18-00:24 (`ops/results/0831`-`0867`),
  perché scarica i dati dopo le 00:05, una strategia alla volta. La ricerca compra al prezzo delle 00:00.
* Prova 277, parte B: entrare un'ora dopo toglie molto alla versione con la tendenza (G1 con la tendenza da ×36,2 a ×21,7 sul 2021-2024) e poco a G1 (da ×14,8 a ×13,9). Nessuna prova ha guardato i minuti.

## Le due domande
1. Quanto della spesa dell'ora di ritardo si è già pagato al minuto 10 e al minuto 15, cioè quanto rende decidere più in fretta?
2. Quanto vale davvero F5 con la tendenza e il tetto al 50% comprando al minuto del bot e non alle 00:00? (Serve per la scelta del 4 gennaio.)

## Dati e conto (fissati qui)
* Lunedì dal 4 gennaio 2021 al 30 dicembre 2024. Strategie al 300%: **F5** e **F5 con la tendenza e il tetto al 50%** (pesi delle prove 278 e 282 B). Le stesse candele da 1 minuto della prova 290.
* Le monete già tenute non risentono del ritardo: conta solo la **variazione** D di ogni moneta il lunedì (con segno). Costo del ritardo al minuto k = somma su tutte le monete di
  D × (P_k / P_0 − 1), con P_0 l'apertura delle 00:00 e P_k l'apertura del minuto k; positivo = ritardare costa. In frazione del conto.
* k = 1, 2, 3, 5, 10, 15, 20, 30, 45, 60. Nessuna spesa in più (le commissioni sono uguali a ogni minuto).
* Dopo uno stop il conto è fermo: i lunedì fermi della prova 282 non contano.

## Che cosa si scrive
Per ogni strategia e ogni k: costo medio per lunedì, l'anno, per anno, t, i 5 lunedì peggiori tolti, comprate e vendute separate, e il fattore sul saldo finale (prodotto di 1 − costo).

## Regola di decisione (scritta prima)
**Vale la pena accelerare il bot** (dati scaricati prima della mezzanotte, decisione entro 2 minuti) se, per F5 con la tendenza e il tetto al 50%, la differenza fra il minuto 15 e il minuto 2 è almeno 2 punti di
conto l'anno, positiva in almeno 3 anni su 4 e con t almeno 1,5; oppure lo stesso per F5 fra il minuto 10 e il minuto 2. Se passa: si scrive la modifica al bot, live-path-reviewer, ok del
proprietario per il riavvio. Se no, il ritardo si lascia com'è e si scrive quanto toglie.
In ogni caso il saldo di F5 con la tendenza corretto per il minuto 15 va nell'allocazione e nel riepilogo per il 4 gennaio.
Il rischio di un errore di lettura: lo stesso prezzo delle 00:00 serve al segnale (ultima chiusura) e all'acquisto nelle prove; se il costo si concentra nel minuto 1 può essere rimbalzo fra domanda e
offerta, non guadagno prendibile: si scrive il costo dal minuto 1 in poi accanto a quello dal minuto 0.

## Dopo
Se il costo c'è, stessa misura su G1, G11 e G1 con la tendenza (ogni notte, molti più dati). Il periodo 2025-2026 si apre solo con lo stesso codice (`research/VAULT.md`). Conta 0 varianti nel mazzo.

## Consegna
`research/programma7/duecentonovantaduesima.py`, `RISULTATI_DUECENTONOVANTADUESIMA.md`, `risultati_duecentonovantaduesima/`, `research/trials/duecentonovantaduesima.csv`.

## Chiuso prima del calcolo (sessione principale, 22 dicembre 2026, 08:32 UTC)
Le ambiguità già chiuse dalla verifica della prova 290 valgono anche qui (stessi ordini, stessi pesi, stessi file). In più:
1. P_k è l'apertura della candela del minuto k; se il minuto manca, l'ultima chiusura prima; se manca il file, l'ordine non conta in nessun k (contato a parte).
2. D è la variazione di peso del lunedì al 300% di ogni strategia, senza stop; si tolgono i lunedì in cui la serie salvata della strategia (257 per F5, 282 B per F5 con la tendenza e il tetto) è ferma per lo stop.
3. L'anno = costo medio per lunedì × 52; il t è semplice sui lunedì, il robusto (4 ritardi) accanto.
4. La regola di decisione guarda la differenza costo(15) − costo(2) per F5 con la tendenza e il tetto e costo(10) − costo(2) per F5; «positiva in almeno 3 anni su 4» sul 2021, 2022, 2023, 2024.
5. Il fattore sul saldo finale è il prodotto di (1 − costo del lunedì) dal 2021 al 2024, al minuto 15 e al minuto 10.
6. Accanto, senza peso: lo stesso conto con gli ordini a limite del bot messi al minuto k invece che alle 00:00 (limite a P_k per 60 minuti o fino al minuto 60, poi a mercato), solo per k = 0, 2, 10 e 15.
