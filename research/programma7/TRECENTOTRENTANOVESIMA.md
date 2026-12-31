# Prova 339 (PR): vendere le monete di tendenza contro le altre monete, con uno stop per moneta (idea 389)

Regole della sessione principale, 31 dicembre 2026, dopo la revisione della prova 255 (`audits/reports/2026-12-31-PROVA_255.md`) e **prima di guardare qualunque prezzo** delle entrate usate qui. È la stessa idea della 255 (chi compra
una moneta perché la vede nella lista di tendenza di CoinGecko arriva tardi), con i tre difetti trovati dal revisore corretti: il paragone, lo stop, la soglia. La 255 continua accanto, senza ritocchi.

## Cosa sapevo quando le ho scritte
I 38 casi della 255 (entrate dal 18 al 27 dicembre 2026) li ho visti: chi vende guadagna quasi sempre e una volta perde nove volte la posizione. Per questo **quei casi e tutte le entrate dal 18 al 31 dicembre non entrano nel giudizio**. Un solo verso (vendere), una sola regola, nessuna variante.

## I dati
* `research/notizie/archivio/tendenze.csv` (giri ogni 4 ore circa dal 31 ottobre 2026; l'ora vera è il più tardi fra l'ora scritta e il commit). Prezzi mark e volumi a un'ora e funding di Binance. La lista prima del 31 ottobre non esiste: i passi 2021-2024 e 2025-2026 della regola di pietra qui non si possono fare, quindi **il paper lo decide solo il proprietario**.
* **Primo gruppo (mai guardato)**: le prime entrate dal 7 novembre (sette giorni di storia per dire «prima») al 17 dicembre 2026, ore 23:59 UTC: 258 entrate, 176 con un perpetuo. **Si apre solo con il sì del proprietario** (`tendenza-vecchie-entrate` in `domande/crypto.json`), una volta sola, dopo la revisione del programma. Le finestre che finiscono dopo il 18 dicembre valgono, i loro prezzi non sono stati guardati per queste monete.
* **Secondo gruppo (in avanti)**: le entrate dal 1° gennaio 2027.

## Le regole
1. **Evento, abbinamento, filtro**: come la 255, punti 1, 2 e 3 (assente nei sette giorni prima; sigla e nome uguali a un perpetuo in USDT; rango non oltre 1.000; almeno 5 milioni di USDT nelle 24 ore prima). Stesso codice.
2. **Ingresso**: come la 255 (prima ora intera dopo l'ora vera, più un'ora), al prezzo mark d'apertura.
3. **Uscita**: dopo 72 ore, oppure prima per lo **stop: +25% sul prezzo d'ingresso**, controllato su ogni candela a un'ora del mark; si esce al prezzo dello stop, o all'apertura dell'ora se è già oltre, **più 1% di scarto**. Lo stop vale solo per la moneta venduta.
4. **Il paragone**: accanto alla moneta venduta si compra, per lo stesso valore, il **paniere delle altre monete**: tutti i perpetui in USDT su monete (non azioni, materie prime, indici o fondi; Bitcoin ed Ether compresi) con almeno 5 milioni nelle 24 ore prima e mai in lista nei sette giorni prima né all'ora dell'evento, a parti uguali; dalla stessa ora alla stessa uscita.
   Se la moneta esce per lo stop, il paniere esce alla fine di quell'ora. Una moneta del paniere tolta dal listino vale l'ultimo prezzo.
5. **Rendimento del caso**: guadagno della venduta più guadagno del paniere, meno 0,14% sulla venduta e 0,10% sul paniere, con il funding vero (stimato dal premio solo se il file del mese manca, e contato) sulle due gambe. In parte a sé: la sola venduta, e la sola venduta senza stop.
6. **Conto da 1.000 USDT** (descrittivo): 50 USDT di valore per lato e per caso, al massimo 12 casi insieme; un caso in più si salta. Guadagno, discesa peggiore, caso peggiore.

## Il giudizio, scritto prima
Il gruppo **passa** se tutti e cinque i punti sono sì:
1. almeno **40 casi** completi, contati tutti: se anche un solo caso già finito non ha i prezzi, il giudizio si rimanda;
2. rendimento medio di almeno **+1% a caso** (punto 5 delle regole);
3. direzione giusta in almeno il **55%** dei casi;
4. **contro il caso**: la media batte il **97,7%** di 2.000 estrazioni in cui, alle stesse ore e con lo stesso filtro sul volume, al posto della moneta entrata in lista se ne vende un'altra a caso (stesso stop, stesso paniere, stesse spese; le estrazioni tengono insieme gli eventi dello stesso giorno);
5. la media resta sopra zero **senza i tre casi migliori** e con spese doppie.
* Il primo gruppo si giudica una volta sola. Se passa: revisione, poi il paper con il sì del proprietario. Se non passa: l'idea si chiude, e il secondo gruppo resta solo informazione.
* Se il proprietario non apre il primo gruppo, si giudica il secondo, una volta sola, quando ha 100 casi completi.
* Si riportano, senza decidere: per settimana, rango sotto e sopra 300, già salita oltre il 15% o no, quanti stop, quanto costerebbe uno scarto del 5% allo stop, la perdita peggiore.

## Il cancello prima del calcolo
Prima di leggere un solo prezzo d'uscita: numero dei casi ammessi per settimana, quante monete ha il paniere a ogni evento (almeno 30), quanti giorni diversi. Se i casi ammessi sono meno di 40 il primo gruppo non si apre.

## Chi fa cosa
Programma: strategy-researcher, in `research/programma7/trecentotrentanovesima.py`, provato a secco sui casi della 255 già visti (senza giudicarli). Revisione del programma: backtest-auditor. Apertura e registro: sessione principale.

## Chiuso prima del calcolo (sessione principale, 31 dicembre 2026, 06:45 UTC; dopo la verifica di strategy-researcher)
1. Il primo gruppo comincia dalle **16:23 UTC del 7 novembre**, quando la lista ha sette giorni pieni di storia (258 entrate, 37 giorni diversi; circa 148 ammesse).
2. Paniere: tutte le monete, compresi i contratti pre-mercato su monete; fuori le monete stabili, quelle avvolte e l'oro (PAXG, XAUT). Bitcoin ed Ether escono se sono in lista in quel momento. Mediana 100 monete a evento, minimo 68.
3. «Mai in lista»: basta la sigla uguale nei sette giorni prima o nel giro dell'evento.
4. Lo stop si controlla fino all'apertura della 72ª ora; il prezzo d'uscita è quello dello stop (o dell'apertura) per 1,01. Il funding di ogni gamba si conta fino alla sua uscita.
5. Moneta tolta dal listino: ultimo prezzo, anche per la venduta.
6. «Direzione giusta»: venduta più paniere, sui soli prezzi, sopra zero.
7. Estrazioni: nello stesso giorno monete diverse fra loro, prese dal paniere dell'evento, senza Bitcoin ed Ether.
8. Punto 5 del giudizio: due controlli separati, tutti e due sopra zero (senza i tre migliori; con le spese doppie).
9. Un caso è completo quando le sue 72 ore sono pubblicate, anche se fermato prima dallo stop. Secondo gruppo: i primi 100 finiti, in ordine d'ingresso.
10. Il conto da 1.000 USDT è solo descrittivo: con 50 USDT il paniere intero starebbe sotto i minimi di Binance.
11. **Si apre quando è uscito il file del funding di dicembre** (primi giorni di gennaio), dopo il sì del proprietario e la revisione del programma: la stima dal premio può sbagliare sulle monete che pagano ogni una o quattro ore.
12. **Il sì del proprietario** è arrivato dalla dashboard il 31 dicembre 2026 alle 07:00 UTC circa (`domande/risposte.json`, `tendenza-vecchie-entrate`): «Sì, usa le vecchie entrate con le regole nuove scritte prima». Mancano la revisione del programma e il file del funding di dicembre.

## Dopo la revisione del programma (31 dicembre 2026, prima di aprire; `audits/reports/2026-12-31-PROVA_339_PROGRAMMA.md`)
13. **Moneta tolta dal listino** (Bloccante, corretto): Binance pubblica ancora per settimane un prezzo mark che si muove, ma nessuno scambia più. «Ultimo prezzo» vuol dire l'ultimo prezzo **con scambi**: dall'ultima ora con volume, se poi resta a zero per almeno tre ore fino alla fine dei giorni letti (due in più di quelli della finestra), prezzi e funding si fermano lì. Vale per la venduta e per il paniere.
14. **Funding di dicembre** (cambia il punto 11, prima di aprire): non si aspetta il file del mese. Dove l'archivio non c'è ancora si leggono i pagamenti veri dal registro pubblico di Binance (`www.binance.com/fapi/v1/fundingRate`, lo stesso già usato dalla ricerca di G1). Se anche per una sola moneta manca il funding vero, il programma si ferma prima di calcolare: nessun giudizio con un funding stimato. Quando esce il file del mese si controlla che sia uguale.
15. **Volumi**: una candela mancante di una moneta che si scambiava già non è «volume basso»: il programma si ferma e la nomina.
16. **Otto entrate perse** per l'elenco dei nomi del mese, più vecchio della quotazione (EVAA, FIGHT, PIPPIN, PREDICT, PORTAL, BILL, KERNEL, SAPIEN): restano fuori dal giudizio, come nella prova 255, e si nominano nel risultato.
17. **Forza del giudizio, scritta prima di aprire** (revisore, prezzi 2021-2024): «passa» nell'1-5% dei casi se il vantaggio è zero, circa 30% se è di +1 punto a caso, 60-82% se è di +1,9.

## Esito del primo gruppo (aperto una volta sola il 31 dicembre 2026 alle 09:02 UTC, programma `254e4611`)
**Passa i cinque punti**: 148 casi completi su 148; media +1,70% a caso; direzione giusta 58,1%; meglio del 99,1% delle 2.000 estrazioni (la media a caso è −0,55%); +0,64% senza i tre migliori e +1,46% a spese doppie. Funding tutto vero. Fuori dal giudizio, per nome, le otto entrate del punto 16: EVAA, FIGHT, PIPPIN, PREDICT, PORTAL, BILL, KERNEL, SAPIEN.
Accanto: 18 stop su 148; con uno scarto del 5% allo stop +1,09%; caso peggiore −29,2%; sei settimane su sette in guadagno (la peggiore −0,48%); rango oltre 300 +3,3%, sotto +0,9%; già salite oltre il 15% +4,4%, le altre +0,6%. In revisione prima di ogni altro passo.
