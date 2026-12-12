# Prova 28: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Le regole (`REGOLE.md`) e la griglia (`griglia.py`: 102 varianti, 102 nomi distinti, 10 famiglie, i conti per famiglia tornano con il testo) non
si toccano. Qui le ambiguità trovate e come le chiudo (sempre la lettura alla lettera o, se non c'è, la più prudente). Nessuna fa fermare la prova:
non posso sapere prima se cambi l'esito di una variante (eseguire una lettura alternativa sarebbe una variante non prevista); le più
importanti (punti 1, 9, 14 e 18) sono riportate come domande aperte nei risultati.

**Dati**
1. **Quando si opera ogni mese.** Il testo dice «segnale con i dati fino alla chiusura del giorno t, ordine alla chiusura del giorno t+1» e,
   in `griglia.py`, «ribilancio il primo giorno di borsa del mese, segnale con la chiusura del giorno prima». Lettura: il giorno dell'ordine è il
   primo giorno di borsa del mese (chiusura); il segnale usa la chiusura dell'ultimo giorno di borsa del mese prima; la posizione nuova guadagna
   dal giorno dopo. (L'altra lettura, segnale nel primo giorno e ordine il secondo, aggiunge un giorno di ritardo: non la eseguo.)
2. **File già scaricati.** `dati/yahoo_*.csv` partono dal 1999 e non hanno i fondi per paese: scarico con `prova_028/scarica.py` in
   `dati/p28_yahoo_<simbolo>.csv` (Yahoo, `auto_adjust=False`, dal 1996-01-01, tagliati con `vault.taglia`). Controllato: i 17 fondi hanno 7.247 giorni
   dal 1996-03-18 al 2024-12-31, TLT e IEF dal 2002-07-30, GLD dal 2004-11-18, SPY dal 1996-01-02 (i prezzi di SPY prima del 18 marzo 1996 non si usano:
   il primo giorno è il 18 marzo 1996 per tutti). Nessun buco rispetto ai giorni di SPY dopo la nascita di ogni fondo.
3. **Prezzi aggiustati.** Tutti i segnali e i rendimenti usano la chiusura aggiustata (dividendi dentro); l'apertura aggiustata è Open × AdjClose / Close
   (come `dati_comuni`). I rapporti fra prezzi aggiustati non dipendono dai dividendi futuri (stesso fattore per tutta la finestra): nessuno sguardo avanti.
4. **Giorni senza scambi.** Yahoo ha il prezzo anche se il fondo non ha scambiato (volume 0): lo tengo (prezzo dell'ultimo scambio valido)
   e conto i giorni a volume 0 e quelli sotto 1.000 azioni per ogni fondo (limite dichiarato; la regola «un giorno senza prezzo = rendimento 0» non scatta
   perché nessun giorno manca).
5. **Spread dei fondi poco scambiati** (per esempio EWK, EWO, EWD con centinaia di giorni a volume 0): 0,05% per lato come dicono le regole; è probabile che
   sia ottimista per loro (limite, riportato).

**Segnali**
6. **Rendimento su K giorni saltando S**: prezzo(t−S) / prezzo(t−K) − 1 (K giorni di borsa; per (252,21) il prezzo di 21 giorni fa su quello di 252 giorni fa).
7. **Medie, deviazioni, massimi**: finestre rigide di K giorni compreso t; deviazione standard con ddof = 1 sui rendimenti giornalieri aggiustati; la media
   di 126 o 210 giorni è sui prezzi aggiustati, compreso t; il massimo su 252 giorni è compreso t. Le parità si risolvono con l'ordine dei simboli.
8. **«Pari» nella famiglia B**: ogni fondo del cesto pesa 1/17, in lungo se il segnale è positivo, in corto se non lo è (segnale esattamente 0 = non positivo);
   «lungo»: 1/17 se positivo, contanti altrimenti. Su SPY il peso è +100% o −100% («pari») o +100% o 0 («lungo»). La famiglia B è dunque spesso fuori mercato
   o a lato unico: per l'esame vale il confronto con lo SPY, non il beta (come scritto nelle regole).
9. **Stagione (E), a quale mese si riferisce**: alla lettera «mese di calendario degli anni prima». Lettura: il mese di calendario **che si sta per tenere**
   (il mese del giorno dell'ordine), con la media dei rendimenti mensili completi dello stesso mese negli anni precedenti, almeno 5 anni. (Nella prova 18,
   su dati giornalieri, si era letto «il mese del giorno del segnale»; qui con ribilancio mensile avrebbe poco senso perché il mese del segnale è quello appena finito.)
   Il rendimento mensile è da ultimo giorno del mese prima a ultimo giorno del mese; marzo 1996 (incompleto) non conta. «novembre-aprile»: dentro dal primo giorno
   di borsa di novembre (ordine alla chiusura) fino al primo giorno di borsa di maggio (ordine alla chiusura), SPY o cesto dei 17 fondi a pesi uguali.
10. **Cesto paesi** = i 17 fondi a pesi uguali, ribilanciati ogni mese (nei costi pesano i 17 fondi uno per uno, con lo scarto 0,05%). Come «prezzo» del cesto (per
    i segnali di G) uso l'indice dei rendimenti medi giornalieri dei 17 fondi.
11. **Pesi fra un ribilancio e l'altro**: si lasciano andare (le quantità restano fisse); al ribilancio si paga lo scarto sul valore cambiato (differenza fra pesi
    nuovi e pesi andati alla deriva). Tassa SEC 0,00206% sul valore venduto (comprese le vendite allo scoperto per aprire un corto); prestito 3% l'anno / 365 sul valore
    del lato venduto per ogni giorno di calendario (i fine settimana contano).
12. **Famiglia C**: ribilancio ogni H giorni di borsa a partire dal primo giorno con il segnale, segnale con la chiusura del giorno prima dell'ordine (come il punto 1).
13. **Famiglia F**: segnale del giorno t (SPY: chiusura(t)/chiusura(t−1) − 1; «meno il fondo»: rendimento di SPY meno quello del fondo, stesso giorno);
    entrata alla chiusura di t, uscita all'apertura di t+1 (apertura aggiustata su chiusura aggiustata); il guadagno è assegnato alla data t+1. Pesi: ogni fondo
    dell'universo 1/n (EWJ 1, asia4 1/4, europa10 1/10); «lungo» = 1/n se il segnale > soglia, altrimenti fuori; «pari» = +1/n se > soglia, −1/n se < −soglia, altrimenti fuori
    (con il segnale di SPY uguale per tutti i fondi la «pari» è quindi tutta lunga o tutta corta). Soglia 1% = 0,01 di rendimento. Costi: scarto all'entrata e all'uscita, tassa sulle
    vendite, prestito per le notti reali (il fine settimana 3 notti). Limite dichiarato nelle regole: il segnale si legge prima della chiusura, differenza ignorata.
    Il controllo su volume basso si fa su Yahoo; il confronto con l'apertura di Alpaca dal 2016 si prova con `barre_alpaca` (se non risponde, lo scrivo).
14. **Famiglia G**: parte dal 2004-11-19 più la finestra (richiedo che GLD abbia l'intera finestra) per **tutte** le varianti G, anche quelle che non usano GLD
    (doppio slancio usa SPY, cesto e IEF: la lettura alternativa le farebbe partire dal 2003; non la eseguo). «Faber 5 classi»: 20% a ognuna delle 5 classi sopra la
    sua media di L giorni, il resto in contanti. «Migliori K su 5»: per rendimento a 252 giorni; con filtro «si» solo le classi con rendimento positivo (K posti, il resto in contanti),
    con filtro «no» sempre K classi (peso 1/K). «Doppio slancio»: il migliore fra SPY e cesto per rendimento a L giorni; se il suo rendimento è negativo, IEF; 100% sul prescelto.
    «Inverso della volatilità»: pesi 1/deviazione standard a L giorni, normalizzati a 100%, sempre investiti.
15. **Famiglia K**: esposizione a SPY = min(1, max(0, 0,10 / (deviazione standard dei rendimenti giornalieri su K giorni × radice di 252))), ribilancio mensile (la regola dice «mensile salvo C e F»), contanti a zero.
16. **Famiglia H**: finestre 756 e 1260 giorni di borsa; inizio dopo la finestra.

**Esame**
17. **`esame.py` non modificato**: serie giornaliera netta (costi compresi) contro SPY aggiustato sugli stessi giorni. Giorni fuori mercato valgono 0 e restano nella serie. Un anno è
    «negativo» se la media giornaliera × 252 non è positiva (anche gli anni parziali).
18. **Lo sconto**: sconto di Bailey e López de Prado (stessa funzione di `prova_018/conto.py`, riusata senza modifiche) con N = 102 e la dispersione V degli Sharpe. Le regole dicono
    «dispersione V simmetrica» e «10 famiglie»: lettura ufficiale = N = 102 e V calcolata sulle sole varianti con |t semplice| ≤ 3 (quelle con |t| sopra 3 escono da V, ma
    restano in N). Accanto, non ufficiali: (a) V di tutte le 102 (come nella prova 18); (b) le famiglie per correlazione (`gruppi`, taglio 0,5) con il loro N e la loro V; (c) N = 10 famiglie dichiarate.
    Scrivo il numero di candidate secondo ognuna. Se differiscono lo riporto (la variante è «candidata» per l'esito ufficiale; segno se non lo è con (a)).
19. **Condizioni di candidata** (le regole): probabilità con sconto ≥ 0,80; ogni anno positivo; t robusto (20 ritardi) ≥ 3; probabilità di battere lo SPY ≥ 0,80 e Sharpe più alto di SPY
    sullo stesso periodo (è già la funzione di `esame.py`); per le varianti con lato «pari» **fuori dalla famiglia B** anche beta fra −0,3 e +0,3. Per «lungo», B, E novembre-aprile, G, K
    il beta non decide (vale il confronto per unità di rischio, che è già lo Sharpe contro lo SPY). Il rendimento in eccesso sullo SPY e il beta si riportano per tutte.
20. **Sottoperiodi e tabella dei 9 anni**: Sharpe in 1996-2007 e 2008-2024 (giorni di ogni serie nel sottoperiodo; vuoto se la variante non c'è). Tabella 2016-2024: stesse misure sui giorni dal 2016-01-01,
    sconto con N = 102 e V simmetrica calcolata sugli Sharpe di quegli stessi 9 anni; non decide niente.
21. **Il codice del motore**: motore mio (la prova 18 è per titoli singoli e tenute sovrapposte, non per pesi mensili con deriva), in `prova_028/motore.py`, con test piccoli (`test_motore.py`: costi a mano, nessuno
    sguardo nel futuro, deriva, tassa e prestito, date). Riuso `esame.py` e `conto.py` senza modificarli.
22. **Registro**: `varianti.csv` qui (come chiesto dal brief e come la prova 18), in sola aggiunta, una riga per variante anche fallita; il lancio intero si rifiuta se il file esiste già.
    Il codice non è committato al momento del calcolo (nessun commit chiesto): il campo «commit» scrive il commit di partenza e «codice non committato».
