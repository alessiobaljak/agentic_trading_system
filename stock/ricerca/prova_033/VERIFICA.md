# Prova 33: verifica delle regole (scritta prima del calcolo, 13 dicembre 2026)

Ambiguità trovate e come le chiudo (scelta più prudente, o lettura alla lettera quando non c'è una scelta più prudente). Nessuna di queste cambia in modo
evidente l'esito prima del calcolo; le tre che potrebbero spostarlo (punti 2, 5, 8) sono segnate con **(!)**, si eseguono come scritto qui e si dichiarano nel rapporto.

**Conto e capitale**
1. **Il numero delle varianti torna**: la griglia ha 16 + 4 = 20 varianti (2 famiglie). Lo sconto N = 20, dispersione V degli Sharpe delle 20 (tutte, nessuna esclusa).
   «N = 20 in 2 famiglie» lo leggo come N = 20 ufficiale; accanto, non ufficiale, il conto a famiglie per correlazione (`prova_018/conto.py`, come nella 18).
2. **(!) Lordo del gruppo «al massimo 100%» contro «1/P per lato»**: le due frasi si contraddicono (1/P per lato per P coppie = 200% lordo). Scelgo il lordo
   massimo 100% del gruppo: ogni gamba pesa 1/(2P) del capitale del gruppo (metà lungo, metà corto con tutte le coppie aperte). Lo Sharpe e il t non cambiano con la scala
   (costi e prestito scalano uguale); cambia solo il rendimento in valore assoluto. Capitale di riferimento 1 senza reinvestire (come la 18), gruppo = 1/6.
3. **Pesi fissi**: i dollari di ogni gamba si fissano alla chiusura di entrata (quote fisse, nessun ribilanciamento); importi uguali sulle due gambe anche per la famiglia B
   (le regole non parlano di rapporto di copertura).
4. **Capitale a vuoto fermo**: zero interessi.

**Scelta delle coppie e dati**
5. **(!) Quando il gruppo parte e i gruppi prima del 2017**: tutte le varianti hanno il primo gruppo il primo giorno di borsa di gennaio 2017 e l'ultimo a dicembre 2024
   (96 gruppi), anche con F = 126 (le regole dicono «si giudicano dal 2 gennaio 2017 ... per confrontarle»): così hanno la stessa partenza e lo stesso periodo di rodaggio.
   Il periodo di formazione è F giorni di borsa che finiscono alla chiusura del giorno prima di t (t = primo giorno di borsa del mese).
   Il primo giorno di borsa del 2017 è il 3 gennaio (il 2 è festa); la serie parte da lì.
6. **Titoli ammessi**: ammessi dell'universo del mese di t (`Pannello.ammessi`, che vuole almeno 63 chiusure prima), tutte le F chiusure presenti nella formazione, chiusura
   del giorno t−1 almeno 5 $. Il «prezzo non aggiustato» non è nel file (le barre sono aggiustate); l'universo chiede già 5 $ sulla chiusura del mese prima: uso la chiusura
   aggiustata di t−1 ≥ 5 $ come sostituto (limite dichiarato: per titoli con molti dividendi il prezzo aggiustato è un po' più basso del vero, quindi si escludono qualche titolo in più).
7. **Settore**: prime due cifre del SIC di oggi (`dati/sec_sic.csv` via il file delle corrispondenze simbolo–CIK della prova 22, come la 29). Il settore di oggi usato sul passato è un limite
   dichiarato. Titoli senza SIC: fuori dal filtro «stesso settore», dentro «tutte».
8. **(!) Distanza: «somma dei quadrati delle differenze»** sui prezzi normalizzati alla chiusura del primo giorno della formazione (stessa base proseguita fuori dalla formazione);
   differenza = prezzo normalizzato del primo simbolo in ordine alfabetico meno quello del secondo. Coppie «doppioni» (due classi della stessa società, per esempio GOOG e GOOGL)
   restano: la regola non le toglie; le conto nel rapporto se compaiono.
9. **Residuo**: regressione di ln(A) su ln(B) con costante, A = primo simbolo in ordine alfabetico (una sola direzione, scelta senza guardare i dati). Il test di Dickey-Fuller aumentato
   sul residuo: non c'è la libreria statsmodels nell'ambiente e non si installa; lo scrivo a mano: differenza prima del residuo su residuo ritardato e su una differenza ritardata
   (1 ritardo fisso), senza costante (il residuo ha media zero). Il «p < 0,05» lo leggo come valore critico di Engle e Granger al 5% per due serie, −3,34
   (MacKinnon; più severo del −1,94 del Dickey-Fuller semplice senza costante, perché il residuo è stimato); le P coppie con «p minore» sono quelle con la statistica più negativa.
   Se passano meno di P coppie, il gruppo ne ha meno (nessun riempimento).
10. **σ** = deviazione standard (n−1) della differenza (A) o del residuo (B) nella formazione.

**Segnali e uscite**
11. **Giorno prima assente**: |differenza al giorno s−1| ≤ K·σ, con la differenza del giorno t−1 calcolata nella formazione (stessa normalizzazione e stessa regressione).
12. **Tempi**: segnale alla chiusura di s, ordine alla chiusura di s+1 (prezzo di s+1: chiusura aggiustata); la posizione guadagna dal giorno s+2. Servono le chiusure di s e s+1 di tutte e due le
    gambe per aprire; per chiudere si usa l'ultima chiusura disponibile (come la 18). Si segnala dal giorno t fino al penultimo giorno del gruppo.
13. **Chiusura per incrocio**: A: la differenza arriva a zero o cambia segno (segno di apertura per differenza ≤ 0); B: residuo entro 0,5σ dallo zero dal lato di apertura (segno per residuo ≤ 0,5σ).
    **Chiusura forzata**: differenza (o residuo) oltre 3σ nel verso della perdita (segno di apertura per differenza > 3σ), per A e per B. Un gruppo dura 126 giorni di borsa: t … t+125;
    alla chiusura di t+125 (o dell'ultimo giorno dei dati, per i gruppi di fine 2024) si chiude ciò che è aperto, con i costi.
14. **(!) «Non si riapre più di una volta»**: letto alla lettera: dopo una chiusura per incrocio la coppia si può riaprire **una** volta (al massimo 2 aperture per coppia e gruppo); dopo una
    chiusura forzata per perdita non si riapre (scelta più prudente, le regole non dicono). Il «segnale era assente il giorno prima» vale anche per la riapertura.
15. **Costi**: come la 18 (`prova_018/fabbrica.simula` riusata così com'è): 0,02% per lato sulle 100 più scambiate in dollari del mese prima, 0,05% sulle altre, tassa SEC 0,00206% sulle vendite,
    prestito 3% l'anno sul valore dei corti di ieri. Costo sul valore cambiato (le gambe dello stesso titolo in gruppi diversi si compensano: più mite del conto per operazione; dichiaro la scelta della 18).
    La «seconda lettura con i costi misurati» non si fa: `prova_030/risultati/costi_per_fascia.csv` non esiste.
16. **Operazioni all'anno**: conto gli ordini sulle singole gambe (aprire = 2, chiudere = 2) per anno di calendario; durata mediana in giorni di borsa; quota di chiusure per incrocio, perdita, scadenza.

**Esame**
17. Come la 18: `esame.py` non modificato, SPY tenuto sugli stessi giorni, beta su SPY dei rendimenti netti; candidata = nessun motivo, probabilità con sconto N = 20 ≥ 0,80, beta in [−0,3; +0,3],
    Sharpe più alto dello SPY e probabilità di battere lo SPY ≥ 0,80. Giorni di cui si giudica: dal 3 gennaio 2017 al 31 dicembre 2024.
18. Sharpe senza costi: costi e prestito a zero (la tassa SEC resta, come la 18). Sensibilità accanto, non decide: azzerare i salti oltre ±100% (nessuno è corretto nel dato).
19. Il commit delle regole (2911fa4) è quello scritto nel brief; il comando `git log` sulla storia dell'area è bloccato all'agente, quindi non l'ho verificato.
20. Periodo chiuso: tutto da `dati_comuni` (tagliato), `vault.controlla_serie` prima di salvare.
