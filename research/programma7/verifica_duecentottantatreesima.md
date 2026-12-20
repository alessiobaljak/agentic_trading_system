# Verifica della prova 283 (G1, F5 e le versioni con la tendenza con 1.000 e 10.000 USDT) — 20 dicembre 2026

Regole lette: `DUECENTOTTANTATREESIMA.md` (commit 214050a, committato). Codice letto: `ottantaseiesima.py` (`conto_vero`, `carica_filtri`),
`duecentosettantacinquesima.py` e `_chiuso.py`, `duecentosettantottesima.py` e `_chiuso.py` (`prepara`), `cinquantaseiesima.py` (`spese_a_limite`,
`costo_limite`), `terza.conto`, `bot/portafoglio/demo_binance.py` (`ordini_del_giorno`, `ordine_saltato`). Il file delle regole non è toccato.
Per ogni punto: l'ambiguità, la proposta di chiusura e **cosa ho adottato** (la lettura più vicina al bot di oggi).

1. **Le chiusure sotto il valore minimo.** Le regole dicono «si salta se sotto il valore minimo o sotto la quantità minima (come il bot oggi, anche le chiusure)».
   Il bot di oggi (`ordine_saltato`, dal 28 novembre 2026) NON salta la chiusura intera (obiettivo zero): parte con «solo riduzione», anche sotto il valore minimo;
   salta invece le riduzioni parziali sotto il valore minimo e ogni ordine sotto la quantità minima. La prova 148 (variante A) saltava anche le chiusure.
   Cambia i numeri (a 1.000 USDT molte posizioni piccole restano aperte con A).
   *Adottato*: la lettura del bot di oggi: la chiusura intera (obiettivo zero) è esente dal valore minimo, non dalla quantità minima; riduzioni parziali e aperture
   sotto il minimo si saltano. Il controllo a 280 USDT contro la variante A della 148 usa invece la regola di A (chiusure saltate), perché è il confronto chiesto.
2. **«Il valore del conto in quel momento».** *Adottato*: il capitale a fine del giorno prima (posizioni ai prezzi di apertura, già al netto di spese e funding),
   come l'equity che legge il bot; si ricalcola a ogni giorno anche per F5, ma F5 lo usa solo il lunedì. Con capitale che cresce il rendimento del giorno è
   (lordo − spese − funding) in USDT diviso il capitale all'inizio del giorno; i pesi derivano come in `terza.conto` (posizione / nuovo capitale).
3. **F5 nei giorni che non sono lunedì.** Il motore è giornaliero; F5 ha pesi settimanali. *Adottato*: la matrice dei pesi ripete il peso del lunedì sui 7 giorni, ordini
   solo il lunedì alle 00:00, negli altri giorni le posizioni seguono i prezzi (rendimento giornaliero da apertura ad apertura, funding del giorno). Pesi di F5 e
   F5 T1_s da `duecentosettantottesima_chiuso.prepara` (`base`, `T1_s`), tutte le 260 righe filtrate come nella 278; G1 e T1_s e T1_m da `pesi_varianti` della 275.
4. **Controllo «senza minimi contro il conto giornaliero» per F5.** Il conto delle prove di F5 è settimanale (`terza.conto` con rendimenti e funding della settimana,
   spese `cs.spese_a_limite` sui lunedì). Il motore giornaliero ha il funding sulle posizioni che derivano coi prezzi durante la settimana: differenza di secondo
   ordine, attesa ben sotto lo 0,1%. *Adottato*: confronto del capitale finale entro 0,1% per tutte e cinque (G1 e le due tendenze sul conto giornaliero, F5 e F5 T1_s
   sul conto settimanale); se F5 sfora, lo scrivo come anomalia senza correggere.
5. **«Stessi giorni» della variante A della 148.** La 148 gira dal 4 gennaio 2021 al 4 ottobre 2026 con i pesi al 200% (`fisso=(1,1)`). *Adottato*: pesi di G1 senza il
   fattore 1,5, capitale fisso 280, giorni dal 4 gennaio 2021 al 29 dicembre 2024; i giorni di A si prendono da `risultati_ottantaseiesima/giorni.csv.gz` (colonna
   «A, 280 USDT») **tagliati subito al 29 dicembre 2024** (il resto del file non si usa); Sharpe settimanale con le stesse funzioni (`analisi.sintesi`), confronto entro 0,02.
6. **Inizio dei conti.** *Adottato*: ogni conto parte vuoto il primo giorno del periodo (4 gennaio 2021 per lo sviluppo, lunedì 30 dicembre 2024 per il chiuso) con
   1.000 o 10.000 USDT e compra tutto in quel giorno; i pesi (stato della banda) corrono invece continui dal 4 gennaio 2021, come le prove 275 e 278.
7. **Ultimo giorno del chiuso.** *Adottato*: come le prove 275 e 278: il più piccolo fra l'ultimo giorno del pannello e l'ultimo lunedì delle settimane intere + 6.
8. **Senza stop.** Le regole lo dicono. Nessuna regola di uscita, nessun limite di 90% per moneta né tetto dei pesi del bot (le regole non li citano): non applicati.
9. **«Anni».** Guadagno per anno di calendario sui giorni del periodo; nel chiuso i due giorni del 2024 (30-31 dicembre) sono una voce a parte («2024, 2 giorni»), come nella 275.
10. **Spese a limite.** Calcolate nel ciclo giorno per giorno (servono al capitale): costo per unità di ogni (giorno, moneta, lato) come `cs.costo_limite` (limite riempito
    se il minimo/massimo dell'ora 00 supera l'apertura, altrimenti mercato con il movimento fino all'apertura delle 01; senza candele il costo a mercato); solo sugli ordini
    eseguiti. Il confronto senza minimi con `cs.spese_a_limite` controlla che sia lo stesso conto.
11. **«Quota del capitale rimasta fuori dai pesi voluti».** Non definita. *Adottato*: nei giorni di decisione (ogni giorno per G1, il lunedì per F5), dopo gli ordini,
    somma sulle monete di |posizione/capitale − peso voluto|, media sui giorni di decisione. Il «costo medio» è la spesa media al giorno in punti di capitale (e l'anno).
12. **Saldo senza minimi.** È il riferimento (indipendente dal capitale perché il conto è proporzionale): il saldo da 1.000 e da 10.000 è lo stesso numero × 1 e × 10.
13. **Capitale che arriva a zero o meno.** Il conto si ferma (posizioni chiuse a zero) e lo scrivo; non attesa.
14. **Registro delle varianti.** Le 15 serie del periodo (e dopo, le 15 del chiuso) in `trials/duecentottantatreesima.csv`; i controlli come righe «controllo»; nessuna serie con nome `giorni_*`.

Nessuna ambiguità che impedisca la prova: tutte chiuse con la proposta sopra. Il punto 1 è il solo che cambia i numeri in modo grande: lo segnalo alla sessione principale.
