# Prova 20: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Ambiguità trovate e come le chiudo (sempre la scelta più prudente, o la lettura alla lettera quando non c'è una scelta più prudente).
La griglia (`griglia.py`) dà 556 varianti in 10 famiglie, come scritto nelle regole: il conto torna, nessun problema bloccante.
Le regole sono nel commit fe1282b (data dal brief: il comando `git log` sulla storia dell'area stock è bloccato all'agente).

**Dati e pulizia**
1. **Salti oltre +100% in un giorno**: le regole (Limiti dichiarati) dicono che **restano**, e che il rapporto scrive la sensibilità che li azzera. Quindi: serie
   ufficiale = con i salti; accanto, per ogni variante, lo Sharpe «senza salti» (il guadagno di un titolo in un giorno con |rendimento| > 100% vale zero, costi
   invariati: `netta_senza_salti` di `fabbrica.simula`). Se una candidata dipende da quei salti (Sharpe senza salti non sopra lo SPY) il rapporto lo scrive.
2. **Giorni di borsa** = le 2.264 date delle barre di SPY (Alpaca, aggiustate «all»); il pannello delle azioni viene riportato su queste date (righe in più o in meno
   nel conto: scritte nel rapporto). SPY, QQQ, IWM da `barre_alpaca`; azioni da `giornalieri_universo(500)`/`Pannello.da_dati()` (prova 18, non modificata).
3. **Frazionamenti**: scaricate le barre giornaliere «raw» e «split» degli stessi 1.472 simboli (`prova_020/scarica.py`, file `dati/p20_raw_universo.csv.gz` e
   `p20_split_universo.csv.gz`, gruppi da 50, 2016-2024). Frazionamento diretto al giorno D = rapporto (raw/split) del giorno prima diviso quello di D entro l'1% di uno
   dei fattori elencati, titolo ammesso (universo del mese di D e 63 giorni di storia) a D. Gli inversi (rapporto < 1) si ignorano. L'endpoint delle «azioni societarie» di Alpaca
   (controllo facoltativo, «da verificare» nelle regole) **non lo uso**: scritto qui; il numero degli eventi si legge nel rapporto.
4. Per la famiglia 4 l'appartenenza al mese (500 e 100) viene da `universo_mensile(500)` senza la condizione dei 63 giorni; per entrare serve la chiusura del giorno E e almeno
   63 chiusure valide prima. Le uscite dall'universo sono comprabili/vendibili solo se la chiusura di E esiste (un titolo uscito perché tolto dalla borsa non ha prezzo: salta; limite dichiarato, favorisce il corto: lo scrivo).

**Eventi**
5. **«Nei 3 mesi prima» per le uscite (famiglia 4)**: lettura scelta = **in tutti e 3 i mesi prima di M e non in M** (un solo evento per ogni uscita, titolo stabile). La lettura
   «in almeno uno dei 3» ripeterebbe lo stesso titolo per 3 mesi; **non la eseguo**, la propongo. Questa è l'ambiguità che può cambiare i numeri delle 24 varianti di uscita; non cambia la griglia.
   «Ingresso_500: in M e in nessuno dei 6 mesi prima» richiede i 6 mesi prima: il primo mese valido è agosto 2016 (l'appartenenza parte da febbraio 2016); tutta la famiglia 4 parte dal 1° agosto 2016.
6. **Evento mentre la posizione è aperta**: si guarda il giorno D dell'evento (o del segnale): se D è prima dell'uscita della posizione aperta dello stesso titolo, l'evento non si apre;
   se D è il giorno di uscita o dopo, si apre. Per le finestre sui fondi e la vetrina: la finestra si salta se la sua entrata è prima dell'uscita della precedente (entrata uguale all'uscita: si apre).
7. **Giorno di notizia**: media di V e deviazione standard (ddof 1) di n sui 63 giorni D−63...D−1, finestre rigide (servono tutti); media zero o deviazione zero: niente evento;
   r(D) = 0: niente evento. n(D) usa apertura e chiusura aggiustate «all» (come tutta la prova 18). Entrata alla chiusura di D+1.
8. **Salto grande**: |n| ≥ soglia, alla lettera (≥); «riempie» = segno di g opposto e |g| ≥ metà di |n|; g = 0 non è né conferma né riempie.
9. **Frazionamento**: D = primo giorno con il prezzo grezzo sceso; entrata alla chiusura di D+a (a = −5, −1, 0) se la chiusura esiste.
10. **Vetrina**: E = ultimo giorno di borsa del trimestre o del mese (dai dati); entrata alla chiusura di E+a; classifica con il rendimento da chiusura(e−1−orizzonte) a chiusura(e−1) sulle azioni ammesse
    con chiusura valida a e; k = parte intera del 10% degli ammessi (almeno 1), solo se gli ammessi sono almeno 50 (come la prova 18); parità con ordine casuale a seme fisso 20; peso 0,5/k per titolo.
    Non c'è copertura (neutra per costruzione). Con «con»: lunghe le migliori e corte le peggiori.
11. **Calendari**: terzo venerdì = il terzo venerdì del mese di calendario, se non è di borsa (Venerdì Santo) il giorno di borsa prima. Vigilia di festa: ogni giorno feriale tra il 4/1/2016 e il 31/12/2024
    senza barra dello SPY (comprese le chiusure fuori programma, per esempio il 5/12/2018), E = ultimo giorno di borsa prima; E uguali contano una volta; le feste dopo il 31/12/2024 (1/1/2025) non si vedono
    nei dati e non entrano. Fed: solo le 71 programmate; se il giorno non è di borsa, quello prima. Finestre con E+a prima del primo giorno o E+b dopo l'ultimo: saltate.
    L'«IWM−SPY» lungo = +0,5 IWM −0,5 SPY, corto = il contrario; ogni gamba paga costi 0,02% sul proprio valore e il prestito 3% sul corto.

**Come si opera**
12. **Peso**: 1/20 di capitale per evento in valore alla chiusura di entrata (azioni = peso / prezzo di entrata, quote fisse). Se gli eventi aperti dopo la chiusura di un giorno sono più di 20, tutte le quote
    di quel giorno si moltiplicano per 20/(numero): il ridimensionamento è giornaliero e i suoi scambi pagano i costi (più prudente che bloccarlo all'ingresso). Fondi e vetrina: lordo 1, nessun ridimensionamento.
13. **Copertura «spy»**: beta = pendenza di r titolo su r SPY nei 252 giorni **che finiscono il giorno prima dell'entrata**, almeno 126 validi, limitata fra 0 e 3; se non ci sono 126 validi l'evento **non si apre**
    (nella variante «spy»; nella «pura» sì). La gamba sullo SPY vale −(segno) × beta × il peso del titolo, quote fisse dall'entrata, costo 0,02%, prestito se corta.
14. **Costi**: l'aliquota del titolo (0,02% se fra i primi 100 del mese di entrata, 0,05% altrimenti) vale per tutta la tenuta, comprese le uscite (come scritto «mese di entrata»); fondi e gamba SPY 0,02%.
    Tassa SEC sul venduto e prestito 3% sul valore dei corti di ieri (giorni di calendario/365), come `fabbrica.simula` (non modificata, usata con H = 1 sulle quote già costruite).
15. **Uscita oltre la fine dei dati**: se la tenuta supera il 31/12/2024 l'uscita è alla chiusura dell'ultimo giorno (con i suoi costi).
16. **Inizio della serie** (giorni fuori mercato = 0): famiglie 1, 2, 3, 6: primo giorno con almeno 50 azioni ammesse (4 aprile 2016, riga 63); famiglia 4: 1° agosto 2016; calendari: 4 gennaio 2016.
    Tutte finiscono il 31 dicembre 2024. Un anno solare senza guadagno (zero) non è positivo, come dice `esame.py` (la media zero non è > 0).

**Esame e conto**
17. `esame.py` non modificato, con SPY (aggiustato) tenuto sugli stessi giorni. «Candidata» alla lettera delle regole: passa `esame.py` (netto positivo, ogni anno positivo, t robusto ≥ 3,
    probabilità ≥ 0,80), Sharpe sopra lo SPY **e** probabilità di battere lo SPY ≥ 0,80 (la parte `passa_esame_e_confronto` dell'esame.py di oggi), probabilità con sconto ≥ 0,80, beta in [−0,3; +0,3] (pendenza dei rendimenti netti sullo SPY),
    eventi ≥ 30 (famiglie 1, 2, 4: ≥ 100), tre controlli.
18. **Sconto**: N = 556, V = dispersione degli Sharpe di tutte le varianti eseguite (nessuna esclusa, anche le «non misurabili»), giorni efficaci dell'esame (`conto.sharpe_corretto` della prova 18, non modificato).
    Accanto, non ufficiali: N = 10 famiglie con la stessa V, e il conto a famiglie per correlazione (`conto.gruppi`, V simmetrica).
19. **Controlli**: (a) costi doppi = lordo meno il doppio di (commissioni + tassa SEC + prestito), media giornaliera > 0. (b) Eventi: si tolgono i 5 eventi con il rendimento lordo più alto (a peso unitario, con la gamba di copertura) e si rifà la simulazione;
    calendari sui fondi: i 5 giorni migliori della serie netta valgono zero; la vetrina conta come famiglia a eventi (le sue finestre). (c) Stessa selezione, entrata e uscita un giorno dopo (quote ricalcolate sul prezzo del giorno dopo).
20. **Misure per evento**: rendimento netto per evento in punti base = somma della serie netta / numero di eventi / peso unitario; costo per evento = somma di commissioni, tassa e prestito con la stessa divisione; percentuale di eventi positivi = eventi con rendimento lordo > 0.
21. **Eventi in comune con la prova 3** (famiglie 1 e 2): le regole della prova 3 usano un'altra serie di titoli (S&P 500 giorno per giorno) e un'altra definizione (volume ≥ 3 volte la mediana dei 60 giorni prima, distanza di 55 giorni dall'evento precedente, esclusioni dei terzi venerdì); i risultati della prova 3 non li leggo.
    Per non ricostruire l'esame lì calcolo un'approssimazione: la quota di eventi della prova 20 il cui giorno D ha volume ≥ 3 volte la mediana dei 60 giorni prima. È un numero indicativo, scritto come tale.
22. **Periodo comune 2018-2024** (solo informativo): le stesse serie tagliate dal 1° gennaio 2018, con lo stesso esame e lo stesso sconto.
23. Il registro delle varianti (`varianti.csv`) si scrive in sola aggiunta a calcolo finito per tutte (lo sconto dipende da tutte le Sharpe); una variante che dà errore si registra come FALLITA. Prima del lancio vero provo il codice su una variante per famiglia, senza registrare e senza cambiare niente
    alla griglia o alle regole (solo correzioni di errori di programma).
24. Periodo chiuso: tutto da `dati_comuni` (tagliato al 31/12/2024); `vault.controlla_serie` sulle serie prima di salvare.

**Esito della verifica**: nessuna ambiguità blocca; il punto 5 (uscite dall'universo) è l'unica lettura che cambia le varianti, e la lettura scelta è sul rapporto.
