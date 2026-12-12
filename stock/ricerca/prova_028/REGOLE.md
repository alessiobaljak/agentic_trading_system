# Prova 28: la griglia fra paesi e classi, con storie lunghe (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il controllo `stock/ricerca/CONTROLLO_ESAME.md`: con 9 anni di dati anche una strategia vera con Sharpe 1,0 passa l'esame una volta su
cinque. Qui la storia è di **28 anni** (marzo 1996 - dicembre 2024) e tocca più cicli (1998, 2000-2002, 2008, 2020, 2022). Le strategie
classiche fra paesi si provano su una storia più lunga di quella corta delle prove precedenti. Nel registro delle azioni nessuna prova ha
usato i fondi per paese (cercato: paesi, EWJ, Faber, Asness, Moskowitz, rotazione); la prova 10 usava 12 fondi americani (settori e indici),
non paesi. Chi perde dall'altra parte: gli investitori che ribilanciano per regole fisse e quelli che reagiscono con ritardo a notizie di
un altro fuso orario. Le fonti sono scritte **a memoria** e vanno ricontrollate dal revisore: Asness, Moskowitz e Pedersen 2013 (JF, «Value
and Momentum Everywhere»); Faber 2007 (JWM, «A Quantitative Approach to Tactical Asset Allocation»); Moskowitz, Ooi e Pedersen 2012 (JFE,
tendenza nel tempo); Richards 1997 (JF, perdenti e vincenti fra indici nazionali); George e Hwang 2004 (JF); Ang e altri 2006 (JF) e
Frazzini e Pedersen 2014 (JFE) per la bassa volatilità; Heston e Sadka 2008 (JFE) e Bouman e Jacobsen 2002 (AER) per la stagione; Hamao,
Masulis e Ng 1990 (RFS) e Becker, Finnerty e Friedman 1995 (JFE) per i legami fra la notte americana e Asia ed Europa; Antonacci 2014
(libro «Dual Momentum Investing»); Moreira e Muir 2017 (JF, volatilità gestita).

## Dati e universo (scelto ora per regola, non per risultato)
* **Fondi per paese nati il 18 marzo 1996** (controllati su Yahoo il 12 dicembre 2026: tutti con prezzi dal 1996-03-18 al 2024-12-31,
  7.247 giorni): EWA, EWC, EWD, EWG, EWH, EWI, EWJ, EWK, EWL, EWM, EWN, EWO, EWP, EWQ, EWS, EWU, EWW (17). Più SPY (dal 1993), TLT e IEF
  (dal 2002-07-30), GLD (dal 2004-11-18; controllati). Non si aggiungono fondi nati dopo (EWY, EWT, EWZ ecc.): la regola è «nati nel 1996».
* Prezzi giornalieri Yahoo con `dati_comuni.giornalieri_yahoo(simboli, inizio="1996-01-01")`: non aggiustati e aggiustati (AdjClose,
  AdjOpen = Open × AdjClose / Close: i **dividendi** entrano nei rendimenti). **Attenzione alla copia già scaricata**: i file
  `dati/yahoo_*.csv` esistenti partono dal 1999; lo script della prova deve controllare che la prima data di ogni serie sia ≤ 1996-03-18
  (2002-07-30 per TLT e IEF, 2004-11-18 per GLD) e altrimenti riscaricare con un altro nome di file (`p28_yahoo_*.csv`). Tutto passa da
  `vault.taglia`.
* **Periodo di sviluppo**: dal primo giorno comune (1996-03-18) al **31 dicembre 2024** (`stock/VAULT.md`). Ogni variante comincia al primo
  giorno in cui ha tutti i dati che le servono (finestra compresa): famiglie A-E, I e K dal 1997 circa; H dal 2001 (756 giorni) o 2003
  (1260); G dal 2004-11-19 più la finestra. L'inizio di ogni variante è scritto in `varianti.csv`; il confronto con SPY è sullo stesso periodo.
* **Calendario**: i giorni di SPY. Tutti i fondi sono quotati a New York, quindi le **festività** dei paesi non li fermano; in quei giorni
  il prezzo del fondo si muove con stime e volumi bassi (limite dichiarato, non corretto). Un giorno senza prezzo di un fondo = rendimento 0
  e conteggio in `varianti.csv`; se per un fondo i giorni mancanti sono più del 2% si dice nei risultati. **Date di nascita diverse**: tutti
  i fondi per paese nascono lo stesso giorno, quindi nessuno entra a metà; TLT, IEF e GLD entrano solo nelle varianti G.
  **Sopravvivenza**: sono fondi vivi nel 2024; limite dichiarato, effetto atteso piccolo (fondi per paese di un grande emittente).
* I prezzi di apertura dei vecchi fondi su Yahoo possono venire da pochi scambi: la famiglia F (che usa l'apertura) si accompagna a un
  controllo: quota di giorni con volume basso, e confronto con l'apertura di Alpaca dal 2016.

## Come si opera (uguale per tutti, salvo F)
* Segnale con i dati fino alla chiusura del giorno t. **Ordine alla chiusura del giorno t+1** (un giorno di ritardo). Ribilancio **mensile**
  (primo giorno di borsa del mese) salvo C (ogni H giorni) e F (ogni giorno). Pesi uguali. «pari» = Q migliori comprati, Q peggiori venduti
  (metà capitale per lato, lordo 100%); «lungo» = Q migliori, tutto il capitale, nessun lato corto; «cesto paesi» = i 17 fondi a pesi uguali.
* **Famiglia F** (notte americana): entrata alla chiusura di t (si dichiara, come nella prova 18, che il segnale va letto prima delle 16:00;
  differenza ignorata e scritta come limite), uscita all'**apertura** di t+1. Perché ha un senso: i mercati asiatici chiudono prima che apra
  New York, quindi la giornata americana arriva nel loro prezzo solo la notte; ma il **prezzo del fondo a New York** si muove già durante la
  giornata di New York (il «prezzo vecchio» è il valore netto del fondo, non il prezzo di mercato): la prova misura quanto ne resta dopo la
  chiusura. È l'idea con la probabilità più bassa della griglia e i costi (2 × 0,05% al giorno) la tengono in salita: si prova lo stesso
  (regola del 7 dicembre: i dati dicono, non lo scetticismo).
* **Costi**: scarto 0,05% per lato sui fondi per paese e 0,01% su SPY, TLT, IEF, GLD, sul valore cambiato; **tassa SEC 0,00206%** sulle
  vendite; **prestito 3% l'anno** sul valore del lato venduto, per giorno di calendario. **Contanti a zero** (non c'è un tasso senza rischio
  nei dati; limite dichiarato che penalizza le varianti spesso fuori mercato: per questo si riporta anche il rendimento in eccesso sullo
  SPY per ogni variante).
* **Griglia**: 102 varianti in 10 famiglie, elencate da `stock/ricerca/prova_028/griglia.py` (non legge dati; la riga «TOTALE» di
  `python3 griglia.py` fa fede): A tendenza fra paesi 16 (rendimento su 63, 126, 252 e 252 saltando 21 giorni; Q = 3 o 5; pari o lungo),
  B tendenza nel tempo 16 (sopra la media di 126 o 210 giorni; rendimento di 126 o 252 giorni positivo; lungo o pari; cesto paesi o SPY),
  C rimbalzo fra paesi 8, D bassa volatilità 12, E stagione 6 (mese di calendario degli anni prima, almeno 5 anni; novembre-aprile su SPY
  e cesto), F notte americana 24 (EWJ, 4 fondi asiatici, 10 europei; rendimento di SPY o SPY meno il fondo; soglia 0 o 1%; lungo o pari),
  G miscele con obbligazioni e oro 10, H perdenti a 3 e 5 anni 4, I vicino al massimo a 252 giorni 4, K volatilità gestita 2. La griglia
  **non si allarga dopo aver visto i risultati**; un'aggiunta è una prova nuova.
* Tutte le varianti si registrano in `varianti.csv`, anche quelle che falliscono. Nessuna scelta di parametri sui dati.

## L'esame (come la prova 18, `prova_018/REGOLE.md`)
`ricerca/prova_001/esame.py` più lo **sconto per il numero di prove**: N = 102 varianti, 10 famiglie (metodo `research/programma6/asticella.py`,
dispersione V simmetrica; le famiglie si ricontano anche per correlazione con `gruppi` e si scrive la differenza). Una variante è
**candidata** solo se, con lo sconto: probabilità di non essere fortuna ≥ 0,80, **ogni anno positivo** (si riporta anche il numero di anni
negativi), t robusto ≥ 3, e batte lo SPY con probabilità ≥ 0,80 sullo stesso periodo. Differenza dalla prova 18: la condizione beta fra
−0,3 e +0,3 vale per le varianti «pari»; per le varianti «lungo», B, E novembre-aprile, G e K (beta alto per costruzione) vale il confronto
con lo SPY a parità di rischio (guadagno per unità di rischio), perché stanno spesso fuori mercato; il beta si riporta lo stesso.
Accanto: Sharpe senza costi, costo medio al giorno, correlazione fra candidate e con SPY, Sharpe per sottoperiodo (1996-2007, 2008-2024),
quota di giorni investiti.
Controllo sulla lunghezza: la stessa tabella con i soli ultimi 9 anni (2016-2024), per vedere quante varianti passerebbero con la storia
corta (conferma o smentita di `CONTROLLO_ESAME.md`); non decide niente.

## Cosa si consegna
`RISULTATI.md`: tabella delle 102 varianti ordinate per Sharpe netto (Sharpe, rendimento, t robusto, anni negativi, beta, costo al giorno,
inizio), le candidate, la distribuzione degli Sharpe, la tabella dei 9 anni, le prime 10, i giorni mancanti per fondo. Le candidate vanno a
backtest-auditor; poi il periodo chiuso (`stock/VAULT.md`), una volta sola ciascuna. Il codice (`prova.py`) si scrive dopo queste regole e non
le cambia; le ambiguità si chiudono in modalità verifica e si ricommittano prima del calcolo.
