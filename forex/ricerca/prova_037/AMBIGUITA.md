# Prova 037: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 15:31 UTC. Nessun rendimento calcolato prima.

## Segnale
1. Prezzo alle 16:00 di New York: chiusura dell'ultimo minuto che finisce entro le 16:00 del giorno; se manca si usa l'ultimo noto (nessun futuro). Di mezzo = prezzo per (1 + differenza/2), con la tabella comune (prima del 2016 vale gennaio 2016), come permesso da forex/README.md.
2. Giorni di scambio: lunedì-venerdì senza 25 dicembre e 1° gennaio, anche per il 2014-2015.
3. Rendimento della valuta: prezzo in dollari di oggi diviso quello di prima meno 1 (coppie col dollaro davanti: prezzo rovesciato), più (tasso della valuta meno tasso americano)/360 per i giorni di calendario, con i tassi noti quel giorno.
4. Rendimento di un fattore su un periodo: composto dei rendimenti giornalieri del fattore (pesi fermi per il periodo della lista). Si conta nel rapporto quante volte il segno cambierebbe con la somma semplice.
5. Memoria di B: mese, 3 mesi, 12 mesi di calendario fino al giorno della decisione. Memoria di C: 21 giorni di scambio fino al giorno della decisione; il fattore passato si ricostruisce con la lista di ogni settimana (quella decisa il venerdì prima).
6. Parità di tasso: lista ordinata per tasso dal più alto, a parità in ordine alfabetico del codice; le prime 5 sono +0,1 e le ultime 5 sono -0,1.
7. Tassi prima del 28 dicembre 2015: stesse fonti e stesso trattamento di prepara_tabelle.py (yen mancante = 0,05; Singapore = americano meno 0,75 con minimo 0,1), in dati/p037/. Controllo: sui giorni in comune devono coincidere con la tabella comune.
8. C: la decisione è l'ultimo giorno di scambio della settimana (il giovedì se venerdì è festa); l'entrata il primo giorno di scambio della settimana dopo.

## Entrata e conto
9. Entrata: apertura del primo minuto dalle 3:10 di New York; oltre 5 minuti si prende comunque il primo prezzo dopo (regola della prova) e si conta quanti sono.
10. Quantità: peso per il conto al momento dell'entrata (posizioni vecchie valutate al prezzo di entrata); si scambia la differenza fra la quantità voluta e quella che c'è, compreso lo scostamento creato dai prezzi.
11. Coppie col dollaro davanti: la quantità è in dollari; guadagno convertito con il cambio della chiusura del giorno prima (scelta fissa di forex/README.md). Accanto, come controllo contabile e non come versione, il conto di A con il cambio del momento.
12. Valutazione alle 17:00 di New York all'ultimo prezzo noto. Il 31 dicembre 2024 si contano le spese per chiudere tutto (senza toccare i prezzi).
13. Perdita peggiore dentro il giorno: ultimo prezzo noto minuto per minuto.
14. Letture informative, non versioni (non entrano nella probabilità): con la lira (16 valute, +/-0,1 sulle 5 estreme); la stessa con 20 punti in più pagati da chi è venduto in lire (solo nel conto, non nel segnale); A con differenza doppia; i due fattori separati (ognuno col suo conto e le sue spese, stessa leva 2); controllo contabile del punto 11.
15. Il 15 gennaio 2015 è fuori dal periodo: si riportano 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024.

## Dove sta ogni spesa di forex/README.md (programma motore.py)
- Differenza fra acquisto e vendita: spese.differenza all'ora dello scambio, solo sugli acquisti della coppia (un giro intero per quantità).
- Ricarico dell'intermediario 0,01%: già dentro spese.differenza.
- Allargamento 16:55-17:00: già dentro spese.differenza (conta solo per la chiusura finale, messa alle 16:00).
- Scarto di ogni ordine a mercato: spese.scarto su ogni ordine, acquisti e vendite.
- Notizie forti e riunioni di banca centrale: differenza e scarto per 3 entro 5 minuti (orari fissi di forex/README.md e banche_centrali.csv), per tutte le coppie.
- Interessi della notte con margine 0,75% / 2% / 4% e notte tripla: spese.notte, ogni notte alle 17:00, sulle posizioni aperte.
- Lira oltre il tasso ufficiale: lettura con 20 punti in più (punto 14).
- Ordini in attesa e protezioni: non ce ne sono.
