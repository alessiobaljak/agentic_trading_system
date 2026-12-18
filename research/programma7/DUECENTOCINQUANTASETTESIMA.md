# Prova 257 (CG): chiudere tutto quando il guadagno del giorno arriva a una soglia

Regole della sessione principale del 18 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario (18 dicembre 2026): «ieri verso le 7 ho aperto la dashboard ed ho visto che G1 era quasi al 7% [...] questa mattina la
giornata si è chiusa al 2, stessa cosa per G11 e F5 [...] non c'è un modo in cui si riesca a vendere non a fine giornata ma al picco...
riesci ad analizzare nel dettaglio giorno per giorno e capire se è possibile, oppure una regola che se raggiunge il 5% si chiude».
Nessuna prova del registro ha chiuso il conto intero dentro la giornata a un guadagno: la prova 58 aveva un obiettivo per operazione (G2,
short in giornata), le prove 158 e 174 solo lo stop sulla perdita del conto vero. Il picco si conosce solo dopo: la regola deve decidere
con le sole ore già chiuse.

## Le strategie e il motore
G1, G11 e F5 **al 300%** (pesi ×1,5, come nel paper dal 7 dicembre), con lo stop del conto vero (−35% dal massimo), dai motori orari già
scritti: G1 da `research/programma7/novantaseiesima.py` (prova 158, variante A), F5 da `research/programma7/centosettantaquattresima.py`
(prova 174, variante A). G11 sono le scelte di ogni giorno di `research/programma7/tredicesima.py` nel motore orario della 158; se questo
non si può fare senza cambiare il motore, G11 si salta e si scrive perché. Il conto di ogni strategia si segue **ora per ora** con le
chiusure delle candele a 1 ora. Senza la regola, ogni motore deve ridare i numeri delle prove 158 e 174 (variante A) sugli stessi giorni:
è il controllo che il motore è quello giusto.

## La giornata
Dalle 00:00 UTC alle 00:00 del giorno dopo. Il guadagno del giorno all'ora h è il valore del conto alla chiusura dell'ora h diviso il
valore alle 00:00, **dopo** il ribilancio delle 00:00 (G1 e G11 ogni giorno, F5 il lunedì), meno 1.

## Le varianti (fisse)
* **A, +5%** (il numero del proprietario): alla prima ora chiusa con il guadagno del giorno ≥ +5%, si chiude tutto a quella chiusura;
* **B, +3%**; **C, +7%**: come A con un'altra soglia;
* **D, «al picco»**: quando il guadagno del giorno ha toccato almeno +3% a una chiusura oraria, si chiude tutto alla prima chiusura oraria
  che sta 2 punti sotto la più alta chiusura del giorno (per esempio: massimo +7%, si chiude appena scende a +5%).

Dopo la chiusura il conto resta fermo fino alle 00:00 del giorno dopo, poi riapre i pesi che la strategia avrebbe in quel momento (G1 e
G11 i pesi nuovi del giorno, F5 quelli della sua settimana). Lo stop del conto vero resta come nei motori. Le soglie non si cambiano dopo
aver visto i risultati.

## Costi
Commissione 0,05% a mercato e 0,02% con ordine limite, scarto di prezzo 0,01% su BTC, ETH e SOL e 0,02% sulle altre (`METODO.md`). La
chiusura alla soglia è **a mercato**, su tutto il valore delle posizioni; la riapertura alle 00:00 paga i costi che il motore della
strategia usa per le sue entrate, sul valore intero riaperto (non solo sul ribilancio). Il funding che cade mentre il conto è fermo (00:00,
08:00, 16:00, o le ore delle monete a 4 e 1 ora) non si paga e non si incassa.

## L'analisi giorno per giorno (chiesta dal proprietario, si consegna comunque)
Per ogni strategia e ogni giorno: guadagno alle 00:00, **la più alta e la più bassa chiusura oraria del giorno**, l'ora della più alta, il
guadagno di fine giorno. Riassunto:
* quanti giorni toccano +3%, +5%, +7% a una chiusura oraria, e per quelli il guadagno medio a fine giorno e la quota che finisce sotto la
  soglia (dove chiudere avrebbe aiutato) e sopra (dove avrebbe tolto guadagno);
* **il tetto impossibile**: chiudere ogni giorno esattamente alla chiusura oraria più alta, che si sa solo dopo, con gli stessi costi;
  si scrive accanto per misurare quanto guadagno «si vede» dentro la giornata, **non è una variante e non si giudica**.

## Quando passa (sul 2021-2024, contro la stessa strategia senza la regola, con lo stesso motore e gli stessi costi)
1. Sharpe dei giorni (annualizzato) almeno **0,10 sopra** la strategia senza la regola, e guadagno composto più alto;
2. discesa più grande (con le chiusure orarie) non più profonda;
3. nessun anno negativo;
4. l'esame in vigore (`research/programma6/asticella.py`, `esame`) con le 12 varianti nel conto.
Si scrive anche la differenza settimana per settimana contro la strategia senza la regola (media, t con le settimane efficaci), da
mostrare.

## Il periodo chiuso
Solo il periodo di sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Una variante che passa i punti 1-4 va dal revisore; il
periodo chiuso si apre una volta sola, con lo stesso codice, come scritto in `research/VAULT.md`.

## Cosa si consegna
`research/programma7/duecentocinquantasettesima.py`, `RISULTATI_DUECENTOCINQUANTASETTESIMA.md`, `risultati_duecentocinquantasettesima/`
con le serie dei giorni delle 12 varianti (`giorni_<strategia>_<variante>.csv.gz`; il nome comincia con `giorni_`, come le serie di giorni
nel conto delle prove) e la tabella giorno per giorno (`analisi_giorno_per_giorno_<strategia>.csv.gz`). A schermo al massimo 20 righe.

## Conto delle prove
12 varianti (4 regole × 3 strategie), una famiglia nuova: «chiudere il conto dentro la giornata a un guadagno».

## Chiuso prima del calcolo (verifica di strategy-researcher, 18 dicembre 2026; letture della sessione principale)
1. **Periodo**: i motori delle prove 158 e 174 arrivano al 5 ottobre 2026; qui si tagliano al 31 dicembre 2024 con
   `vault.pannello_sviluppo` e le ore dello sviluppo (F5: ultima settimana quella del lunedì 23 dicembre 2024), con `controlla_serie` prima
   di salvare. Il controllo che il motore è quello giusto si rifà sullo stesso taglio (G1: dal file già salvato della 158, ×18,46 fino al
   31 dicembre 2024 secondo la verifica; F5: la 174 variante A tagliata).
2. **Il valore per la soglia** è quello che il motore usa per lo stop (spese comprese, funding escluso): `Vc[h] / Vc[00:00] − 1`.
3. **Il funding** si conta con il pro rata lineare dei motori (G1 e G11 `(h+1)/24` del giorno, F5 1/168 della settimana per ora tenuta),
   non agli orari veri dei pagamenti: è un'approssimazione, si scrive nei risultati.
4. La soglia si guarda alle chiusure delle **ore 0-22**; l'ora 23 coincide con le 00:00 e resta il ribilancio normale.
5. **Soglia e stop nello stesso giorno**: vince il primo in ordine di ora; dopo lo stop si resta fuori fino al lunedì come nei motori, dopo
   la soglia fino alle 00:00 del giorno dopo. Il massimo dello stop continua con il valore del conto.
6. Il giorno di F5 parte dal valore alle 00:00 (il lunedì dopo il ribilancio e le sue spese, gli altri giorni senza spese).
7. **F5 riaperta a metà settimana**: pesi `W5` della settimana × leva sul capitale del giorno, spese di apertura piene con ordine limite
   (0,02% più lo scarto); il lunedì dopo il ribilancio normale.
8. Riapertura di G1 e G11 con le spese di apertura del motore (limite) sul valore intero; chiusura alla soglia a mercato.
9. Vedi punto 3.
10. **D «al picco»**: massimo corrente delle chiusure orarie del giorno; si chiude alla prima chiusura oraria con guadagno ≤ massimo − 2
    punti, purché il massimo già visto sia almeno +3%; l'ora che fa il massimo non chiude.
11. La strategia senza la regola si ricalcola con lo stesso motore sugli stessi giorni tagliati (anche G11, che nel motore orario non ha un
    riferimento salvato).
12. **Esame**: le settimane vengono dalle serie dei giorni composte da lunedì a lunedì, come nella prova 158; 12 varianti, famiglia nuova.
13. **La ripartenza dopo lo stop di G1 e G11** (seconda verifica, 18 dicembre): il motore della prova 158 calcola il «primo lunedì ≥ stop +
    3» sull'indice del giorno invece che sul giorno dall'epoca (`novantaseiesima.py`, `lun_ok(k + 3)`): lo stop del 16 gennaio 2024
    riparte venerdì 19 invece che lunedì 22. Qui si usa la **ripartenza giusta** (sul giorno dall'epoca, come la 174). Il controllo del
    motore si fa due volte: con la ripartenza della 158 deve ridare ×18,46 (fino al 29 dicembre 2024), poi si passa a quella giusta e G1
    senza la regola è il riferimento nuovo. L'errore della 158 va nel backlog e dal revisore, non si corregge qui.
14. **Fine dei giorni**: domenica 29 dicembre 2024 per tutte e tre (1456 giorni, 208 settimane intere): il 30 e il 31 sono di una
    settimana che il pannello tagliato non ha.
15. **Il controllo del motore con tolleranza** (terza verifica, 18 dicembre): sul taglio al 29 dicembre 2024 G1 con la ripartenza della 158
    dà ×18,09 contro ×18,25 del file della 158 (differenza massima 1,2%), F5 ×29,21 contro ×29,19 (0,16%). La differenza di G1 parte dal
    lunedì 27 febbraio 2023 (51 monete nell'universo contro 50): è la stessa data delle differenze del pannello di F5 già scritte nella voce
    P45 del backlog (tabelle prima delle correzioni del pannello del 27 novembre). Non si legge il pannello intero (periodo chiuso). Il
    controllo **passa** se il finale differisce meno del 2% (G1, G11) e dello 0,5% (F5) e gli stop cadono negli stessi giorni; il riferimento
    di ogni strategia senza la regola è il motore con i dati di oggi, e la differenza con le prove 158 e 174 si scrive nei risultati. Il
    giudizio confronta sempre la strategia con e senza la regola nello stesso motore, quindi la differenza non lo tocca.
