# Prova 45: verifica delle regole (scritta prima di calcolare qualunque rendimento, 13 dicembre 2026)

Regole: `REGOLE.md` (commit 96a0c2f; lo stato di git per quel file è pulito, cioè uguale al commit; `git log` sul file è stato bloccato dal controllo
dell'area, quindi la data del commit non l'ho letta io). Prima di scrivere queste righe ho guardato solo i dati (date, buchi, uguaglianza dei file), nessun rendimento di strategia.
Nessuna ambiguità fa fermare la prova; ogni lettura qui sotto è la lettera del testo o, dove il testo tace, la più prudente.

1. **File dello SPY.** Le regole dicono `dati/SPY.csv`; le prove 28 e 40 usano `p28_yahoo_SPY.csv`. Controllato: stesse date dal 2003, prezzi aggiustati uguali
   entro 1e-6. Uso `SPY.csv` (come scritto) e `p28_yahoo_IEF.csv`; copie tagliate al 31/12/2024 in `dati/p45_SPY.csv` e `dati/p45_IEF.csv`. Il rendimento totale è `Adj Close` (dividendi dentro).
2. **Giorno 0 e giorni −k.** Giorno 0 = ultimo giorno di borsa (ultima data presente nei dati dello SPY) del mese di calendario o, per il trimestre, di marzo, giugno, settembre, dicembre. Giorno −k = k giorni di borsa prima.
3. **Finestra A** = dalla chiusura del giorno −3 alla chiusura del giorno 0 (rendimenti dei giorni −2, −1, 0). **Finestra B** = dalla chiusura del giorno 0 alla chiusura del giorno +2 (rendimenti dei giorni +1, +2).
   Il segnale è lo stesso `D` per entrambe le finestre (dati fino alla chiusura del giorno −4), anche per la B che entra al giorno 0: non lo aggiorno con dati più recenti.
4. **Deriva D** = (AdjClose SPY al giorno −4 / AdjClose SPY al giorno 0 del periodo precedente − 1) − (lo stesso per IEF). Periodo precedente = mese precedente (calendario mensile) o trimestre precedente (calendario trimestrale).
5. **Primo evento.** Il periodo comincia il 3 gennaio 2003 (operazioni), ma la base del primo `D` è la chiusura del 31 dicembre 2002 (dati già disponibili, IEF parte da luglio 2002): letto alla lettera, 264 mesi e 88 trimestri come scritto.
6. **Ultimo evento.** Il 31 dicembre 2024 è giorno 0 dell'ultimo mese e trimestre. La finestra B di quell'evento cade nel periodo chiuso: **non si calcola** (niente dati dal 2025). La B ha quindi 263 mesi e 87 trimestri; la A ne ha 264 e 88. Scritto nei risultati.
7. **D = 0 esatto**: niente (non succede con dati reali, ma il codice lo gestisce).
8. **Forma 2**: mezzo capitale per gamba (peso 0,5 SPY e 0,5 IEF), gamba opposta; lordo 1,0. Forma 1: peso 1,0 su SPY. Capitale 1, nessuna leva, rendimento aritmetico giornaliero; i giorni fuori posizione valgono 0.
9. **Costi.** 0,02% per lato sul valore di ogni gamba scambiata (entrata e uscita, il valore è il peso della gamba sul capitale 1); SEC 20,60 $ per milione = 0,00206% del valore **venduto** (entrata di una gamba corta, uscita di una gamba lunga); prestito 0,3% l'anno sul valore
   corto di SPY, per i giorni di calendario di tenuta. Il testo nomina il prestito solo per SPY: per la gamba corta di IEF (forma 2, SPY comprato e IEF venduto) applico **lo stesso 0,3%** (lettura più prudente; l'effetto è di frazioni di punto base). Nessun scarto di prezzo oltre allo 0,02% (non scritto).
   I costi di entrata sono messi sul giorno dell'entrata (giorno −3 per A, giorno 0 per B), quelli di uscita sul giorno dell'uscita; il prestito sui giorni di tenuta (calendario) accreditato al giorno di uscita.
10. **«Cambi di posizione all'anno»**: 24 mensile = 12 eventi × (entrata + uscita); 8 trimestrale = 4 × 2. Il programma controlla che non si superi mai 24 in nessun anno. Le varianti A e B non si sommano (sono otto varianti separate).
11. **Esame.** `prova_001/esame.py` sulla serie giornaliera netta (tutti i giorni di borsa 2003-2024, giorni fuori posizione = 0) contro lo SPY tenuto sugli stessi giorni (rendimento totale). Anni solari positivi = media giornaliera > 0 in ogni anno 2003-2024 (come `esame.py`: un anno senza posizioni non è positivo).
    Sconto: `prova_018/conto.py`, N = 8, V = Sharpe delle 8 varianti, **V simmetrica** (fuori quelle con |t semplice| > 3, ma restano in N, come `v_simmetrica`/prova 28); accanto, non ufficiale, V di tutte le 8. Candidata = nessun motivo di `esame.py`, probabilità con sconto ≥ 0,80,
    Sharpe sopra lo SPY e probabilità di battere lo SPY ≥ 0,80 (come la prova 28). Il test del beta della prova 28 non è scritto qui: il beta si riporta accanto, non decide.
12. **«In pari: anche Sharpe accanto»**: letto come «lo Sharpe accanto, per le varianti in pari (forma 2)». Lo Sharpe si riporta per tutte.
13. **Conti accanto.** Per ogni variante: gli eventi con `D > 0` (solo corto SPY, o SPY corto + IEF lungo nella forma 2) e quelli con `D < 0` (solo lungo), rendimento medio **per evento** in punti base (lordo e netto dei costi), numero di eventi, quota di eventi positivi (netti). Sono letture della stessa variante, non varianti nuove.
14. **Correlazione con la prova 20.** Il file `prova_020/risultati/serie_nette.csv.gz` ha i giorni 2016-2024 della famiglia «ultimo giorno del trimestre» con SPY e le finestre (−5,0), (−2,0), (−1,0), (−1,+1), (0,+1), (0,+5), (+1,+5), (−5,+5), lunga e corta (controllato sulle sole intestazioni): né la (−3,0) né la (0,+2) esistono nella prova 20. Uso per la A la (−2,0) e per la B la (0,+1), le più vicine, e lo scrivo; le correlazioni esatte sono quelle con la mia ricostruzione. Calcolo la correlazione giornaliera della mia variante con quella serie (periodo 2016-2024, giorni in cui almeno una delle due è in posizione e su tutti i giorni).
    Per il calendario mensile la prova 20 non ha l'equivalente sui fondi: lì, e per tutte le varianti sull'intero periodo 2003-2024, la correlazione è con la **mia ricostruzione** «SPY lungo, stessa finestra, stesso calendario» (stesso motore, direzione fissa), dichiarata come ricostruzione.
15. **Seme**: il calcolo non ha casualità; il seme scritto nel registro (45) è solo l'etichetta. Il codice della prova non è committato (come richiesto): il registro riporta il commit di partenza e la nota.
16. **Dati sporchi.** Controllati: nessun salto giornaliero > 15% nello SPY, > 5% in IEF dal 2003; nessun valore mancante; le date di IEF contengono tutte quelle dello SPY dal 2003.

## Domande aperte della verifica (non chiuse, riportate nei risultati)
* Il prestito 0,3% sulla gamba corta di IEF (punto 9): applicato per prudenza.
* La finestra B dell'ultimo evento (31/12/2024) esclusa per il periodo chiuso (punto 6).
* La correlazione con la prova 20 per la finestra B usa (−2,0) al posto di (−3,0) e (0,+1) al posto di (0,+2) (punto 14).
