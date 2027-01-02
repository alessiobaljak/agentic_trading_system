# Prova 376: letture chiuse prima dei rendimenti

Ora in UTC, 2 gennaio 2027. Ogni sezione è scritta prima di calcolare la prova di cui parla.

## 16:53, per tutte le prove
1. **Regole e risultati delle prove d'origine non aperti.** Un blocco (`prove_indipendenti.py`) ha fermato la lettura del `REGOLE.md` della prova 89 e dei risultati della 375, e vieta i `varianti.csv` delle altre prove. Non ho cercato un'altra strada, nemmeno con un programma. Quindi: versioni, costi e versione fissata li prendo dal codice `.py`, che è ammesso.
2. **Parità.** Senza i `varianti.csv` non posso confrontare io i numeri salvati. Per ogni versione calcolo anche la riga «spese di allora» (codice, prezzi e costi di allora) e la scrivo in `varianti.csv` con il livello `origine`. Il confronto lo fa la sessione principale. Dentro la mia cartella controllo solo che il mio calcolo ridia la serie fatta dal codice d'origine importato così com'è.
3. **Versione fissata.** È quella che il codice d'origine tratta da principale (quella su cui fa i controlli e che decide l'esito). Se il codice ne sceglie una guardando i risultati, vale quella con lo Sharpe oltre i contanti più alto nel 2016-2020 con le spese vere, salvo che il codice abbia un criterio suo: allora vale quel criterio, solo su quegli anni.
4. **Livelli di spesa.** `vere`: i costi delle regole. `0,01%` e `0,02%`: cambia solo lo scarto per lato, restano il doppio nei primi cinque minuti, lo scivolamento degli stop, le tasse e il debito. `zero`: niente scarto, niente scivolamento, niente tasse e niente costo d'asta; restano interessi sui contanti e debito, che non sono spese di scambio.
5. **Tasse sulle vendite.** SEC 0,0000206 del valore venduto più FINRA 0,000166 $ per azione (frazione del prezzo), una vendita per ogni giro completo. Si applicano anche dove il codice d'origine non le aveva.
6. **Stop.** Le regole dicono «il minuto dopo, mai il prezzo esatto dello stop». Dove il codice d'origine esce al prezzo dello stop, qui si esce all'apertura del minuto dopo quello in cui lo stop è toccato, e si paga lo scarto più 0,01%. Accanto riporto lo stesso conto con il prezzo d'origine.
7. **Ordini con limite.** Lo scarto delle regole è per gli ordini a mercato. Un ordine con limite tiene il costo che aveva nella prova d'origine (zero nel livello `zero`).
8. **Condizione 1.** Guadagno composto l'anno del conto intero, interessi compresi, contro lo SPY con i dividendi negli stessi giorni; discesa più grande del conto non peggiore di quella dello SPY.
9. **Condizione 2.** `esame()` con `contanti=`, `sharpe_versioni=` (gli Sharpe di tutte le versioni della prova su questi fondi, allo stesso livello di spesa) e `n_versioni=`, poi `giudizio()`.
10. **Condizione 3.** Due numeri, tutti e due da 0,80: la probabilità che lo Sharpe stia sopra quello dello SPY, e la probabilità, con lo sconto per le versioni della prova, che la serie differenza (strategia meno SPY) sia positiva.
11. **Giorni efficaci.** Accanto all'esame riporto t e probabilità con i giorni efficaci mai sopra i giorni veri.
12. **Mesi in guadagno.** Mesi con almeno 10 sedute, guadagno composto del conto intero.
13. **Ordine dei costi del README.** Commissione zero; SEC e FINRA al punto 5; scarto al punto 4; debito 6,75% su 360 giorni solo per ciò che resta aperto di notte oltre il conto; dividendi nei prezzi corretti; prestito dei venduti allo scoperto 3% l'anno, solo per chi resta venduto di notte (in giornata il prestito non si paga); aste 0,0043 $ per azione per lato.

## Prova 89 (ricopiata qui alle 16:57, dopo il calcolo: le scelte erano già nel programma `p089.py`, salvato alle 16:54:40, 27 secondi prima dei risultati)
* Versione fissata V1: è l'unica che il codice confronta col controllo a caso. Versioni contate 6 (5 più il controllo a caso, come nel registro della prova).
* Gli stop si decidono sulla chiusura di un minuto e si eseguono all'apertura di quello dopo: è già «il minuto dopo».
* Il codice tiene solo i giorni «validi» (al massimo 10 minuti mancanti): non cambiato, lo SPY è quello degli stessi giorni.

## 16:57, prova 68
* Versione fissata V1: le altre cinque cambiano una cosa sola della V1. Versioni contate 6; i controlli col segno opposto non si rifanno, non sono versioni.
* Si chiude tutto prima della sera: niente interesse sulla leva (V5, quota 2) e niente prestito, che il codice d'origine contava per un giorno.
* Il codice d'origine non aggiungeva gli interessi sui contanti e confrontava con «lo stesso fondo tenuto lungo in quella mezz'ora»: qui vale l'esame di oggi, conto con gli interessi contro lo SPY. Il livello `origine` tiene i costi di allora, con gli interessi aggiunti come negli altri.

## 16:57, prova 8
* Versioni 1, 2 e 3, ciascuna con l'uscita alle 15:59 («regole») e con quella alla chiusura ufficiale: 6 in tutto. La chiusura ufficiale è un'asta: zero scarto e 0,0043 $ per azione.
* Il codice non ne fissa una: passa la migliore del 2016-2020 (Sharpe oltre i contanti, spese vere) fra le tre con l'uscita delle regole, 15:59.

## 16:57, prova 14
* Tutte le versioni del codice sono su azioni singole (le 500 più scambiate, 50 lunghe e 50 corte): le regole le escludono. Non si rifà.

## 16:57, prova 164
* 480 versioni: 8 segnali, 6 prese, 5 stop, 2 fondi. Il codice non ne fissa una; ha un criterio suo di scelta (media positiva e t da 1, poi la più alta quota di giorni buoni, poi il t). Passa quella che il criterio sceglie usando solo il 2016-2020 con le spese vere.
* La spesa più bassa del codice d'origine era già 0,005% per lato: qui cambiano le tasse, lo scivolamento e il prezzo dello stop (apertura del minuto dopo invece del prezzo esatto).
* La presa di profitto è un ordine con limite: paga lo scarto per lato come nel codice d'origine.
* La «scelta anno per anno» del codice (dal 2018) è una procedura intera: si riporta accanto, come informazione.

## 16:59, prova 343
* Le tre versioni comprano e vendono USO, UCO e SCO (fondi del petrolio); la terza li mette sopra uno SPY tenuto fermo. Nessuna opera su SPY, QQQ, IWM o TQQQ: non si rifà, e per quei fondi non c'è uno scarto misurato.

## 16:59, prova 19 (la fabbrica)
* «Solo le versioni su SPY, QQQ, IWM» si legge in due modi. **Lettura stretta**: le 3 versioni che il codice fa solo sui tre fondi (prezzo medio del giorno, sempre dentro, decisione ogni 5, 15 o 30 minuti). **Lettura larga**: la parte sui tre fondi di ogni versione che opera titolo per titolo, che il codice d'origine già misurava a parte («gruppo fondi»). Le calcolo tutte e due, ognuna con la sua scelta sul 2016-2020 e con il suo numero di versioni nello sconto. Se danno esiti diversi lo scrivo in cima.
* Nella lettura larga restano fuori le versioni a classifica (almeno 20 azioni) e la ricerca automatica (addestrata sulle azioni). Il peso è quello del codice, uno diviso gli strumenti del giorno: qui un terzo del conto per fondo.
* Scelta: Sharpe oltre i contanti più alto nel 2016-2020, spese vere.
* Stop: il codice usciva al prezzo dello stop o all'apertura dello stesso minuto se peggiore; qui all'apertura del minuto dopo. L'obiettivo è un ordine con limite che nel codice pagava lo scarto intero: resta così.
* Entrate con limite: 0,005% come nel codice, in tutti i livelli tranne `zero`.

## 16:59, prova 126
* Versioni 6: V1-V6 (QQQ, SPY, TQQQ). Il codice non ne fissa una prima: sceglie quella col guadagno l'anno più alto fra chi sta nel limite di discesa, alla leva più alta fra 4, 2 e 1 che ci sta. Passa quella che questo criterio sceglie sul solo 2016-2020 con le spese vere; poi si giudica a leva 1, come dicono le regole.
* Stop: il codice usciva allo stop (o all'apertura del minuto, se peggiore) meno metà dell'ampiezza di quel minuto; qui all'apertura del minuto dopo, con lo scarto e lo 0,01% in più. La lettura del minuto d'entrata è la «media», quella ufficiale del codice.
* Conto di partenza 10.000 $ e quote intere (il codice d'origine usava 40.000 $; la riga `origine` li tiene).
* La tabella degli scarti di allora la ricalcolo dai minuti con la formula del codice, senza aprire la cartella dei risultati.

## 17:03, prove di notte o di pochi giorni: letture comuni
* **Aste.** Dove il codice usa l'apertura o la chiusura ufficiale del giorno (1, 57, 135, 222, 239, 279, 317, 361) l'ordine è in asta: zero scarto e 0,0043 $ per azione per lato, sul prezzo vero di quel giorno. Nei livelli 0,01% e 0,02% quello scarto si aggiunge anche alle aste, se no il confronto non direbbe niente.
* **Interessi sui contanti**: nei giorni senza posizione di notte. Nelle notti investite no.
* **Spese nulle a parità di codice.** Dove il codice d'origine contava già l'asta a 0,0043 $ e niente scarto (279, 317, 361) le spese vere sono le stesse di allora: il riconto serve solo per l'esame di oggi, con gli anni dal 2021.

## 17:03, una per una
* **1** (notte su SPY e QQQ): 3 versioni (SPY, QQQ, metà e metà), solo 2016-2024 (il codice partiva dagli anni Novanta). Nessuna fissata: passa la migliore del 2016-2020.
* **17** (prima della Fed): 6 versioni (3 finestre, ognuna a peso 2 con debito e a peso 1). Ordini a mercato fra le 13:59 e le 15:59: scarto normale. Debito 6,75% su 360 giorni al posto del 5% su 365. Nessuna fissata: la migliore del 2016-2020.
* **57** (contrario di Bitcoin alla riapertura): 4 versioni, dall'asta d'apertura a quella di chiusura, in giornata. Nessuna fissata: la migliore del 2016-2020.
* **84** (notti scelte): 6 versioni su SPY, QQQ e IWM. Entrata nell'ultimo minuto (scarto normale), uscita alla prima barra delle 9:30 (il doppio). Venduti allo scoperto: 3% l'anno sui giorni di calendario, al posto dell'1%. La V3 per il codice è un controllo del segno: non si può scegliere. Fra le altre, la migliore del 2016-2020. Lo SPY si misura sul calendario della prova, che salta le sedute corte tenendo la posizione.
* **135** (leva sullo SPY nei giorni degli annunci): 6 versioni, compresa quella con la parte in più in IWM. La V6 compra e vende nella stessa giornata: niente debito. Nessuna fissata: la migliore del 2016-2020.
* **222** (terzo venerdì): versioni A, B, C; fissata A, l'unica su cui il codice fa il controllo col segnale rimescolato. Vendita a mercato alle 9:31: il doppio dello scarto.
* **239** (doppio 7): versioni V1, V2, V3; fissata V1 («quella che decide», scritto nel motore). Ordini all'apertura del giorno dopo, in asta: il codice contava insieme lo 0,02% e l'asta, qui resta solo l'asta.
* **279** (notizie di 14 paesi): versioni A, B, C; fissata B. Le spese d'origine sono già quelle vere.
* **314**: compra e vende VIXY, fondo sulla volatilità: fuori dai fondi di questa prova, non si rifà.
* **317** (incassi del Tesoro): versioni A, B, C su SPY e QQQ; fissata A. Le spese d'origine sono già quelle vere.
* **361** (regola sul VIX, variabilità misurata in giornata): versioni V0, V1, V2; fissata V0. Conto con i contanti che rendono, come nell'esame del codice. Le spese d'origine sono già quelle vere. La regola `originale` dello stesso codice è «la regola sul VIX» per la somiglianza dei mattoni.
