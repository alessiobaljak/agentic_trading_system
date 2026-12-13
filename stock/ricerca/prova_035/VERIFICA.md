# Prova 35: verifica delle regole (scritta prima del calcolo, 13 dicembre 2026)

Per ogni punto: l'ambiguità e come la chiudo (la scelta più prudente, o la lettura alla lettera se non c'è una scelta più prudente).
Non c'è nessuna ambiguità che impedisca di partire. Per i punti che potrebbero cambiare l'esito (6, 8, 13) calcolo **anche** la lettura
alternativa come numero accanto (non ufficiale, non è una variante nuova) e, se cambiasse l'esito, lo scrivo in cima al rapporto.

**Controlli fatti prima**
0. Il commit delle regole (2911fa4) non si può aprire da git per il blocco dell'area (la storia di prima non si apre); le regole in cartella sono quelle lette.
   Dati controllati con lo script: SPY dal 4/1/1999, QQQ dal 10/3/1999, **IWM dal 26/5/2000** (non da gennaio 2000), nessun buco, nessun valore mancante, massimo mai sotto il minimo,
   nessun giorno con massimo = minimo, un solo salto di calendario (settembre 2001, la chiusura per l'11 settembre). IWM c'è già in `dati/yahoo_IWM.csv`: nessuna chiamata, `scarica.py` non serve.
   `prova_030/risultati/costi_per_fascia.csv` non esiste: niente seconda lettura dei costi misurati.

**Sconto e esame**
1. **Sconto N = 20 contro «niente sconto per il numero delle prove» (decisione dell'11 dicembre).** Le regole di questa prova scrivono N = 20 in 3 famiglie; `esame.py` ha N = 1. Chiusura: vale
   **tutto insieme** (più severo): candidata = `esame.py` senza motivi **e** Sharpe più alto dello SPY **e** probabilità di battere lo SPY ≥ 0,80 **e** probabilità con sconto N = 20
   (`prova_018/conto.sharpe_corretto`, V = dispersione dei 20 Sharpe netti, giorni efficaci dell'esame) ≥ 0,80 **e** (A, B) almeno 200 operazioni **e** (C) beta fra −0,3 e +0,3.
   Accanto, non ufficiale: il conto a famiglie per correlazione (`conto.gruppi`, `v_simmetrica`).
2. **Anni positivi**: come `esame.py`: media giornaliera × 252 positiva, anche l'anno parziale (il 2000 per IWM parte a fine maggio). Nessuna modifica a `esame.py`.
3. **Sharpe su 252 giorni** (come `esame.py`; non 365). Il confronto è con lo SPY comprato e tenuto sugli stessi giorni, chiusura su chiusura aggiustata.

**Serie giornaliera (A e B)**
4. **Serie su tutti i giorni**: un rendimento per ogni giorno di borsa dal primo giorno del fondo (max(3/1/2000, primo giorno disponibile); per B dal primo giorno con la media di 200 giorni, non prima
   del 3/1/2000) al 31/12/2024; **zero quando non si è in posizione** (niente interesse sulla liquidità, capitale intero sempre a disposizione). Più severo che contare solo i giorni in posizione.
   Anche «giorni in posizione» e «operazioni» sono accanto.
5. **Rendimento del giorno in posizione**: entrata all'apertura di t+1 con AdjOpen: giorno t+1 = AdjClose(t+1)/AdjOpen(t+1) − 1; i giorni seguenti AdjClose/AdjClose ieri − 1; l'ultimo giorno
   chiude alla chiusura. Dividendi compresi (aggiustato). Prezzi grezzi (Open, High, Low, Close) solo per l'IBS (il rapporto non cambia con il fattore).
6. **Uscita di B «alla chiusura del primo giorno in cui la chiusura supera la media di 5 giorni»**: la decisione usa la chiusura del giorno stesso e si esegue sulla stessa chiusura (ordine sulla chiusura,
   decisione con i prezzi poco prima: limite dichiarato). Lo dicono le regole alla lettera, quindi è la lettura ufficiale. **Lettura alternativa senza sguardo nel futuro**, calcolata accanto non ufficiale:
   decisione alla chiusura di u, uscita all'**apertura** di u+1 (stesso limite dei 10 giorni, con uscita all'apertura del giorno 11 se non è uscito prima).
   La media di 5 giorni comprende il giorno stesso (t−4..t). Si controlla dal primo giorno t+1 (compreso) fino a t+10; al decimo giorno si esce comunque alla chiusura.
7. **Nessuna nuova entrata mentre si è in posizione**: le regole lo scrivono per B; lo applico anche ad A (capitale intero, un fondo alla volta). Per A con U = 1 non cambia nulla; con U = 2 un segnale
   del giorno t+1 (che entrerebbe all'apertura di t+2, quando si è ancora dentro) è ignorato. Il giorno dopo l'uscita si può rientrare (segnale del giorno u di uscita, entrata all'apertura di u+1).
   Un segnale nel giorno t+1 di B è ignorato allo stesso modo; un segnale del giorno u di uscita (alla chiusura) può entrare all'apertura di u+1.
8. **IBS**: (Close − Low)/(High − Low) con i prezzi grezzi del giorno t; High = Low: nessun segnale (non capita nei tre fondi). Confronto stretto «< soglia».
9. **RSI a 2 giorni di Wilder**: sulle chiusure aggiustate; variazione d = C(t) − C(t−1); rialzo = max(d,0), ribasso = max(−d,0); le due medie hanno alfa = 1/2 (media = media·0,5 + nuovo·0,5);
   partenza: media semplice dei primi 10 rialzi e dei primi 10 ribassi (le prime 10 variazioni), poi si ricorre ricorsivamente; RSI = 100 − 100/(1 + medio rialzo/medio ribasso); medio ribasso = 0: RSI = 100.
   Il peso della partenza è 0,5^k: dopo 10 giorni la scelta non conta più. Confronto stretto «< soglia». Media di 200 giorni: media semplice di 200 chiusure aggiustate compreso t; serve la finestra intera.
   Chiusura aggiustata contro media aggiustata (stessa scala): coerente.
10. **Entrata**: segnale con le barre fino alla chiusura di t, ordine all'apertura di t+1 (la riga successiva dei dati). Ogni calcolo usa solo righe ≤ t (test `test_prova035_*.py`: tagliando i dati dopo t i segnali fino a t non cambiano).

**Costi (A e B)**
11. **«0,01% per lato più lo scarto dell'asta d'apertura 0,01% per lato»**: letto alla lettera, 0,02% per lato su **entrambi** i lati (anche l'uscita alla chiusura): 0,04% per operazione intera. Più severo
    che mettere lo scarto dell'apertura solo sull'entrata. Accanto, non ufficiale, la lettura con lo scarto d'apertura solo sull'entrata (0,03% a operazione) e quella senza costi (Sharpe senza costi).
    Costi sul valore del capitale intero ogni volta che si entra o si esce.

**Famiglia C**
12. **Universo e ammessi**: come la prova 18 (`fabbrica.Pannello.da_dati`: 500 dell'universo del mese precedente per dollari scambiati, prezzo di chiusura del mese prima ≥ 5 $, almeno 63 chiusure prima di t).
    Il «prezzo non aggiustato almeno 5 $» è quello dell'universo mensile già scritto da `dati_comuni.universo_mensile` (barre mensili di Alpaca: il controllo è sulla stessa serie delle prove 18-31);
    non lo rifaccio con altri prezzi.
13. **Filtro «sopra la media di 200 giorni»**: si applica **prima** della classifica (restano solo i titoli con chiusura(t) sopra la media semplice delle ultime 200 chiusure compreso t, finestra intera);
    il 10% più basso per IBS è preso sui titoli rimasti (parte intera del 10%, almeno 1; si opera solo se i rimasti sono almeno 50). Lettura alternativa (classifica sul 10% di tutti, poi filtro) non eseguita:
    la propongo. Conseguenza dichiarata: i dati partono dal 4/1/2016, quindi la variante con filtro ha la media di 200 giorni piena solo da fine ottobre 2016: la serie parte dal primo giorno
    con almeno 50 titoli (circa novembre 2016); la variante senza filtro parte dal 2/5/2016 come scritto (con 63 giorni di storia). Gli SPY di confronto sono sugli stessi giorni.
14. **IBS dei titoli**: da massimo, minimo e chiusura delle barre giornaliere di Alpaca (`giornalieri_universo_500`, già aggiustate per le operazioni sul capitale); High = Low: nessun segnale per il titolo.
    Parità (molti IBS = 0) spezzate con l'ordine casuale a seme fisso 35 (come `fabbrica.classifica`, che usa il seme).
15. **Operazione di C**: comprato all'apertura di t+1 (pesi uguali, 0,5 del capitale), venduto alla chiusura di t+1; **SPY venduto per lo stesso importo (0,5)** all'apertura di t+1, ricomprato alla chiusura di t+1
    (stessa durata, così il rischio di mercato è coperto): il guadagno del giorno = 0,5·media(Close/Open − 1 dei titoli) − 0,5·(Close/Open − 1 dello SPY, barre Alpaca). Un titolo senza apertura o chiusura il
    giorno t+1 non guadagna nulla ma i costi si pagano (non si sa in anticipo: niente sguardo nel futuro). Rendimenti sopra +100% in un giorno: restano nel conto ufficiale; accanto un numero con quelli azzerati (come la prova 18).
16. **Costi di C**: titoli per lato 0,02% (fra i primi 100 per dollari scambiati) o 0,05%, **più** 0,05% di scarto d'apertura per lato (anche sul lato della chiusura, lettera della regola); SPY: 0,01% + 0,01% per lato
    (costi dei fondi); tassa SEC 0,00206% sul valore venduto (titoli venduti alla chiusura e SPY venduto all'apertura); prestito 3% l'anno × (giorni di calendario dal giorno di borsa prima)/365 sul valore dello SPY
    venduto (alla lettera: la prova 18 lo conta così; il lunedì costa tre giorni anche se la posizione è solo di giornata: più severo).
17. **Beta di C**: pendenza della regressione dei rendimenti giornalieri netti della variante su quelli dello SPY (chiusura su chiusura), stessi giorni (`prova_018.prova.beta_su_spy`).
18. **Il numero delle operazioni di C**: giorni con posizione × titoli; per C non si chiede il minimo di 200 operazioni (lo chiedono le regole solo per A e B).

**Altro**
19. **Registro delle varianti**: `varianti.csv` in sola aggiunta, una riga per variante, anche fallita; campi come la prova 18 più le operazioni. Commit scritto con «codice non ancora committato» se non lo è.
20. **Rendimento 2013-2024** (vantaggio dopo la pubblicazione): rendimento medio annuo (media giornaliera × 252) e composto sui soli giorni dal 1/1/2013 (per C: tutta la serie, parte dal 2016).
21. **Costo medio**: in punti base per giorno (media su tutti i giorni della serie) e per operazione (somma dei costi / numero di operazioni).
22. **Varianti ammesse**: le 20 della griglia; nessuna aggiunta. Proposte (non eseguite): lettura 13 alternativa; lettura B con uscita all'apertura come variante vera; U = 3.
