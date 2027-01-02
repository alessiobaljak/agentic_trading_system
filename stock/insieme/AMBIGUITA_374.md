# Prova 374: letture scritte 2027-01-02T16:13:23Z, prima di ogni rendimento di un conto insieme

1. Ordine del giorno: notte con le posizioni della chiusura prima (interessi, debito, prestito), ordini d'apertura, seduta, ordini di chiusura. Bersaglio d'apertura = `wd[t]`, di chiusura = `wn[t+1]`.
2. Precedenza: ogni strategia prende quota x posizione finché c'è posto (1,9 meno la somma già data). Le sette di B (e le undici a parti uguali) entrano come un blocco solo, ridotto per lo spazio diviso la somma dei suoi valori assoluti (prudente se dentro si compensano).
3. «Bersaglio cambiato» = il bersaglio di quel fondo è diverso da quello del momento prima. Altrimenti si ordina solo se la posizione vera dista oltre 0,05 dal bersaglio; se la somma vera supera 1,95 tutti i fondi tornano al bersaglio. Un ordine sotto 1 $ non si manda (si conta).
4. Margine minimo 30% sui fondi, lunghi e corti. Corti a quote intere sul prezzo non aggiustato del giorno prima.
5. Singole da sole: stesso motore, senza tetto (la loro leva). Le 330 scelte: precedenza a chi ha meno giorni in mercato nel 2016-2024 (a parità, ordine dell'elenco).
6. Segnali fatti scorrere: un solo numero per giro, uguale per le quattro (come nella 224), in tondo dentro il 2016-2024.
7. 2000-2015: posizioni di 35, 88 e VIX già lunghe in `posizioni.py`; si rifà solo la 20, con il calendario dal 3/1/2000. Controllo: la stessa funzione con il calendario dal 2016 deve ridare identica la 20 di `posizioni.py`.
8. Anni in perdita dell'esame: media del rendimento oltre i contanti nell'anno (`esame.py`). Accanto il netto composto.
9. Un «ritorno nello stesso giorno» = ordini di segno opposto sullo stesso fondo all'apertura e alla chiusura.
