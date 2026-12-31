# Prova 233: ambiguità sui dati, chiuse prima dello scarico

Scritte il 30 dicembre 2026, ore 22:50 UTC, prima di scaricare gli scambi e prima di ogni rendimento.

## Scambi
1. **Fuori borsa**: codice della borsa `x == "D"`.
2. **Frazione di centesimo**: z = resto di (prezzo x 100), arrotondato a 4 decimali (1,0000 vale 0). Acquisto se 0,6 < z < 1; vendita se 0 < z < 0,4; tutto il resto (0, da 0,4 a 0,6 compresi) si scarta.
3. **Orario**: apertura compresa, chiusura esclusa, ora di New York, con il calendario di borsa (nelle mezze giornate la seduta finisce alle 13:00).
4. **Annullati e corretti** (campo `u`): fuori `canceled` e `incorrect`; dentro `corrected` (è la versione giusta).
5. **Condizioni escluse** dal riconoscimento (prezzo non di mercato in quel momento, oppure stampa non ordinaria): B, G, W (medie o raggruppati), 4 (prezzo derivato), 7 e V (contingenti), P (prezzo di riferimento passato),
   C, N, R (regolamento non ordinario), H (variazione di prezzo), A, D (acquisizione, distribuzione), T e U (fuori orario), M, Q, 9 (prezzi ufficiali). Restano i lotti piccoli (I), le segnalazioni in ritardo (L, Z) e tutte le altre.
   Il lavoro citato non dà un elenco di condizioni: è una scelta di questa prova. Di ogni giorno si salva anche quanti scambi D sono stati scartati per questo.
6. **Totali di controllo**: tutti gli scambi in orario di seduta (tolti solo annullati e sbagliati), e quelli con codice D.
7. **Nome del titolo**: richiesta con `asof=2026-12-30` (il nome di oggi porta tutta la storia, come nelle barre in casa).

## Universo
8. **Dollari scambiati**: mediana di chiusura grezza x volume grezzo nei 63 giorni di borsa prima del primo giorno del trimestre; giorni a volume zero buttati; servono almeno 40 giorni.
9. **Prezzo almeno 5 $**: chiusura grezza dell'ultimo giorno di borsa prima del trimestre (il titolo deve avere quel giorno).
10. **Solo società**: serie con una società SEC (`attacca()`) a quella data e nome che non sia di un fondo (elenco proprio, comprese ARCA e BATS), di un warrant, di un diritto, di un'unità o di una privilegiata.
    Conseguenza: le società estere che non depositano i moduli degli amministratori restano fuori.
11. **Nome vecchio e nuovo** (FB e META): due serie con chiusura e volume identici in almeno il 90% dei giorni in comune sono la stessa e contano una volta. Classi diverse della stessa società (GOOG e GOOGL) restano due azioni.
12. **Posti 501-700**: contati dopo i filtri 8-11.
13. **Primo trimestre**: il secondo del 2016 (Alpaca parte da gennaio 2016: prima non ci sono 63 giorni).
14. **Settimane a cavallo di due trimestri**: si scaricano sia l'universo del trimestre del giorno sia quello del primo giorno della settimana seguente. Per il calcolo vale l'universo in vigore il giorno di entrata.

## Segnale (per il calcolo, scritte ora)
15. I 100 scambi minimi sono acquisti più vendite riconosciuti, sommati nella settimana; vale anche per la versione a numero di scambi.
