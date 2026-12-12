# Prova 19: verifica delle regole (scritta prima di calcolare le varianti, 12 dicembre 2026)

Stato delle regole: `REGOLE.md` e `griglia.py` sono committati e puliti (`git status` non li mostra modificati; il commit citato dal brief è fe1282b).
`python3 stock/ricerca/prova_019/griglia.py` dà **462 varianti, 462 nomi distinti, 11 famiglie**: i conti per famiglia scritti nelle regole tornano tutti
(316 a mercato + 146 limite). Nessuna incoerenza di conto (a differenza della prova 18).

Dati: scaricati prima di ogni calcolo con `prova_019/scarica.py` (giorno per giorno, barre al minuto 09:30-15:59 con l'intervallo chiesto direttamente,
quindi niente barre fuori seduta). **Peso misurato con un mese di prova** (febbraio 2016, 20 giorni, 37 simboli per giorno): 286.534 righe, 40 richieste,
3 secondi, 2,8 MB compressi. Il totale previsto è molto sotto le 8 ore (circa 20-25 minuti): **nessuna riduzione a 20 azioni**, restano le 30. I 429 di Alpaca
si aspettano e si ripetono.

Le ambiguità sono sotto, con la lettura scelta. Per ognuna: scelta più prudente quando c'è, altrimenti lettura alla lettera. **Nessuna cambia in
modo ovvio l'esito di tutta la prova** (sono dettagli di esecuzione di singole famiglie); le tre che spostano di più i numeri (A1, A2, A6) sono segnate.

## A. Segnali e scatti
* **A1. «Primo scatto del giorno» con filtri (volume, verso del salto, notizia)**. Lettura scelta, uguale per tutte le famiglie: lo scatto è definito solo dal
  movimento di prezzo; i filtri (filtro volume dell'impulso, «solo nel verso del salto» della rottura, classe notizia/senza notizia del salto di un minuto) sono un
  **veto sul primo scatto**: se il primo scatto non passa il filtro, quel giorno quello strumento non opera (non si aspetta uno scatto successivo). Più severa
  dell'altra lettura (primo scatto che passa anche il filtro), con meno operazioni. L'altra lettura è una variante non prevista: la propongo e non la eseguo.
* **A2. Rottura (famiglie 1 e 2) in entrambi i versi**: lo scatto è la prima barra j ≥ R con chiusura sopra il massimo o sotto il minimo dell'intervallo, uno dei due versi.
  Entrata all'apertura di j+1; **nessuna entrata dopo la barra 330, quindi j ≤ 329** (le regole scrivono «j ≤ 300» solo per la falsa rottura; per la famiglia 9 la regola
  scritta «j fino a 330» darebbe un'entrata alla 331, in conflitto con «nessuna entrata dopo la barra 330»: lo scatto va fino a 329).
* **A3. Falsa rottura**: «una chiusura torna dentro l'intervallo» = prima barra m in j+1...j+F con chiusura fra minimo e massimo dell'intervallo (estremi compresi). Una chiusura
  che attraversa fino al lato opposto non conta (è un'altra rottura, non si opera). Entrata all'apertura di m+1. Stop = estremo toccato dalla rottura = massimo (rottura
  in su) o minimo (rottura in giù) delle barre j...m. Obiettivo «centro» = (massimo+minimo)/2 dell'intervallo, «altro estremo» = l'estremo opposto a quello rotto. Vale il filtro
  di ampiezza 0,10% della famiglia 1.
* **A4. Massimo e minimo di ieri, chiusura di ieri**: «ieri» = giorno di seduta precedente valido dello strumento (stesso calendario di sedute complete); massimo e minimo su
  tutte le barre 0...389 di ieri, chiusura = chiusura della barra 389. Per «massimo_minimo»: attraversamento in su = chiusura j−1 ≤ massimo di ieri e chiusura j > massimo;
  in giù = chiusura j−1 ≥ minimo e chiusura j < minimo; il primo dei due. Per «chiusura»: si parte dal lato dell'apertura di oggi (apertura > chiusura di ieri: sopra); scatto =
  prima barra j (inizio ≤ j ≤ 329) con chiusura j−1 ancora sul lato dell'apertura e chiusura j dall'altra parte (stretto).
* **A5. Salto d'apertura in classifica**: si ordinano le sole azioni valide per g/U e si prendono i 5 valori più alti e i 5 più bassi **senza soglia e senza guardare il segno**
  (la regola non scrive una soglia per questa forma). Nei giorni con meno di 20 azioni valide non si opera. SPY, QQQ e IWM non entrano nelle classifiche (famiglie 3 e 8).
* **A6. «Riempimento» (obiettivo = chiusura di ieri)**: se la chiusura della barra e−1 ha già raggiunto o superato l'obiettivo (vendita: chiusura ≤ chiusura di ieri; acquisto: ≥),
  il salto è già riempito e **non si opera** (altrimenti l'obiettivo sarebbe dalla parte sbagliata dell'entrata). Per il corto l'obiettivo vale se il minimo è sotto l'obiettivo
  di almeno 1 centesimo (la regola scrive solo il caso lungo; simmetrico).
* **A7. Famiglia 5, uscite con il VWAP**: «rientro» (contro) e «incrocio contrario» (con) = prima barra m ≥ k con chiusura dall'altra parte del VWAP (VWAP calcolato fino alla barra m
  compresa; stretta); l'uscita si esegue **all'apertura di m+1** (mai la barra del segnale), al più la fine seduta. Il VWAP usa il prezzo medio della barra × volume; barre senza
  volume non pesano. «Fondi sempre dentro»: decisioni alle barre 30, 30+d, ...≤360 con il segno (chiusura k−1 − VWAP k−1); se la chiusura è uguale al VWAP si tiene la
  posizione di prima (se non c'è, niente); ogni cambio di segno chiude e riapre all'apertura di k (due ordini a mercato); alla fine seduta tutto chiuso alla chiusura della barra 388. Peso 1/3 per fondo.
* **A8. Famiglia 8, singolo**: finestre L = 15, 30, 60 con scatto k ∈ [max(30, L), 329]; includono QQQ e IWM e le azioni, non lo SPY. Classifica: solo azioni.
* **A9. Famiglia 11, caratteristiche**: finestre più lunghe dei minuti già passati (per esempio 60 barre a k = 30) si accorciano all'apertura. Il rendimento di ieri è
  chiusura(ieri)/chiusura(l'altro ieri) − 1 diviso U (serve la storia dei due giorni prima). Le righe con una caratteristica mancante si scartano. Obiettivo con uscita oltre la
  fine (k+h ≥ 389): chiusura della barra 388. «Penalità 1,0» = `l2_regularization=1.0`; «almeno 2.000 esempi per foglia» = `min_samples_leaf=2000`. Soglia = quantile q delle |previsioni|
  sull'addestramento (dentro il campione). Per ogni (anno, h, modello) si addestra una volta e si usa per entrambi i q. L'anno 2019 si addestra su 2016-2018 ecc., lasciando fuori
  gli ultimi 5 giorni di seduta prima del 1° gennaio dell'anno di prova.

## B. Esecuzione, costi, dati
* **B1. Controllo di stop e obiettivo (mercato)**: si controllano le barre dall'entrata **compresa** la barra e (l'entrata è alla sua apertura: il resto della barra è dopo l'entrata) fino
  all'ultima prima dell'uscita; più prudente di partire da e+1. Nelle copie con limite si parte dalla barra dopo l'esecuzione, come scritto. Stop e obiettivo nella stessa barra: stop.
  Stop: uscita all'apertura della barra se l'apertura è già oltre, altrimenti allo stop. Se l'entrata a mercato è già oltre lo stop (apertura di e) si esce subito all'apertura (costi pagati).
* **B2. «Dopo N minuti»**: uscita all'apertura della barra e+N; se e+N ≥ 389 uscita alla chiusura della barra 388. Fine seduta = chiusura della barra 388.
* **B3. Costi**: entrata 0,02% (0,04% se la barra d'entrata è fra 0 e 4, cioè solo salto d'apertura con entrata alla barra 1); uscita 0,02%; uscita a stop 0,04%; a obiettivo 0,02%; limite: entrata
  0,005%, uscita come sopra. Tasse sul venduto: SEC 0,00206% (= 0,0000206 del valore) e FINRA 0,000166 $ per azione diviso il prezzo di vendita (prezzo aggiustato di Alpaca: sui prezzi
  vecchi la tassa vera è un po' più piccola; effetto sotto 0,2 punti base). Per SPY, QQQ e IWM stessa regola. Per costi doppi: costi di spesa ×2, tasse invariate.
* **B4. Limite**: la barra del segnale è e−1 (la barra prima dell'entrata prevista); limite = sua chiusura; si controllano le barre e, e+1, e+2; si esegue alla prima con minimo strettamente sotto il limite (acquisto) o
  massimo strettamente sopra (vendita), al prezzo limite. Uscite «dopo N» dall'apertura di e+N (barra pianificata). Nelle classifiche ogni gamba ha il suo ordine limite; una gamba non eseguita lascia quel peso fermo (rendimento zero).
* **B5. Pesi**: singolo = 1/Nu con Nu = strumenti operativi del giorno (SPY, QQQ, IWM e le azioni delle prime 30 del mese, con U disponibile e almeno 380 barre), compresi quelli che non hanno scatto; classifica = 1/10;
  fondi sempre dentro = 1/3.
* **B6. Dati**: giorni con almeno 380 barre vere (su 390) di seduta sono «sedute complete»; mezze giornate escluse da tutto (anche dalle medie a 20 giorni). Calendario = giorni in cui SPY ha una seduta
  completa. Barra mancante: Open=High=Low=Close = chiusura precedente (se è la barra 0, la chiusura dell'ultima barra del giorno prima), volume 0, prezzo medio = chiusura. Se anche questa manca la
  riga non opera. «Almeno 15 giorni validi» per U e per i volumi normali: giorni validi dello stesso strumento fra le 20 sedute complete prima. Un'azione opera il giorno d solo se è fra le prime 30 per dollari del
  **mese prima** di d (`universo_mensile`), cioè la scelta del mese in cui cade d. Barre 'aggiustate tutte' (divisi e dividendi) scaricate mese per mese in blocchi: i fattori sono quelli di oggi, coerenti fra giorni; i prezzi vecchi sono più bassi del vero ma i rendimenti no.
* **B7. Serie giornaliera, SPY e confronto**: i giorni sono tutte le sedute complete da febbraio 2016 (dal 1° gennaio 2019 per la famiglia 11), giorni senza operazioni = 0. Lo SPY di confronto = chiusura giornaliera di
  Alpaca (`barre_alpaca(..., "1Day")`) come nella prova 18, rendimento da chiusura a chiusura sugli stessi giorni. Il beta si calcola su queste serie.
* **B8. Conto delle prove**: N = 462; V = dispersione degli Sharpe (annui, tutte le 462, comprese quelle con meno di 1.000 operazioni e quelle fallite = Sharpe 0 contate solo se calcolate; le fallite si dicono) con
  `prova_018/conto.sharpe_corretto`; i giorni efficaci vengono da `esame.py`. Accanto, non ufficiale: N = 11 e il conto a famiglie per correlazione (`conto.gruppi`, `v_simmetrica`).
* **B9. Controlli di tenuta**: (a) costi doppi come sopra; (b) un minuto di ritardo = l'entrata (e, ed ogni uscita legata all'entrata) si sposta di una barra, il segnale resta lo stesso; le uscite pianificate «dopo N» contano
  dall'entrata ritardata; i limiti hanno la finestra spostata di una barra e lo stesso prezzo limite; (c) senza i 10 giorni migliori (per rendimento giornaliero netto) la somma dei rendimenti resta positiva. I controlli (b) si calcolano solo per le varianti che passano il resto e per le prime 10; (a) e (c) per tutte.
* **B10. Operazioni minime**: «almeno 1.000 operazioni» = numero di operazioni eseguite sul periodo di sviluppo.

## C. Dove mi fermo
Nessuna ambiguità mi ha fermato: tutte hanno una lettura prudente o alla lettera, nessuna da sola può ribaltare la prova. Due punti che spostano molto i numeri e li dichiaro: **A1** (veto sul primo scatto)
e **A6** (salto già riempito, nessuna operazione). Le altre letture sono dettagli. Le letture alternative sono **varianti non previste** (proposte nel rapporto, non eseguite).

## D. Aggiunta prima del calcolo (stessa data)
* **A6b**. La regola di A6 (se la chiusura della barra prima dell'entrata ha già raggiunto l'obiettivo, non si opera) vale anche per l'obiettivo «centro» e «altro estremo» della falsa rottura (stessa ragione: obiettivo dalla parte sbagliata dell'entrata).
* **A10**. Per la variante «un minuto di ritardo» delle uscite legate al prezzo (VWAP rientro/incrocio) e della famiglia 11 l'uscita si sposta di una barra insieme all'entrata (per la famiglia 11 il controllo del ritardo non si calcola: il modello è addestrato con l'entrata alla barra k; si scrive nel rapporto).
* **B6bis (correzione di B6, fatta guardando i dati scaricati e PRIMA di ogni calcolo delle varianti)**. La soglia di 380 barre vere vale per il **calendario** (la seduta è completa se lo SPY ha almeno 380 barre: toglie le mezze giornate).
  Per i singoli strumenti la regola scritta dice che una barra senza scambi si riempie con la chiusura precedente (volume 0): applicare 380 anche alle azioni toglieva i titoli ad alto prezzo con minuti senza scambi
  (misurato: BKNG 316-372 barre al giorno, GOOG 370-389; sarebbero rimasti fuori da molti giorni e l'universo del mese avrebbe perso un titolo su dieci). Lettura scelta: un strumento opera il giorno se la seduta è completa e ha
  **almeno 195 barre vere (metà seduta)**, le altre si riempiono come scritto; la soglia 195 è una protezione contro buchi dei dati (non cambia nessuna regola di segnale). Se l'apertura (barra 0) manca, il salto d'apertura di quel giorno
  per quel titolo è 0 (apertura = chiusura di ieri) e l'entrata alla barra 1 avviene al prezzo riempito: limite dichiarato (si conta quanti giorni-titolo hanno la barra 0 riempita).
