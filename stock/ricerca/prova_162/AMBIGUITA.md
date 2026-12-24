# Prova 162: ambiguità e letture scelte (scritte PRIMA di ogni calcolo, 24 dicembre 2026)

Il controllo del salvataggio delle regole con la storia di git è bloccato per quest'area: le regole sono prese dal file così com'è.

1. **Cosa è noto alle 15:45 di t (NOTTE)**: medie delle notti e «ultima notte» fino alla notte finita all'apertura di t (come la 13); medie dei giorni,
   rendimenti, oscillazione, valore scambiato, rapporto di volume e distanza dal massimo solo fino alla seduta t-1; «ultimo giorno» = apertura t -> P1545 di t.
2. **GIORNO di t**: tutto fino alla chiusura di t-1 (la notte che finisce all'apertura di t NON è usata).
3. **Idoneità NOTTE**: stessa regola della 13 (mese, 5 $, 60 sedute) ma con P1545 di t al posto della chiusura di t (non nota alle 15:45), e solo titoli
   con barre 15:40-15:44. Se poi manca la notte, rendimento 0 (come la 13). GIORNO: idoneità di t-1, come la 13. La 13 di riferimento è identica alla 13.
4. **Finestre**: minimo di dati 90% della finestra (come la 13). «Rendimento su 5, 21, 252 meno gli ultimi 21» = tre dati: t-6..t-1, t-22..t-1, t-253..t-22.
   Massimo a 252 = massimo delle chiusure. Valore scambiato = chiusura non aggiustata x volume non aggiustato (noto allora); rapporto di volume sul volume aggiustato.
   Giorno della settimana: quello della seduta t, 0-4.
5. **Posizione -0,5..+0,5**: rango fra i titoli idonei del giorno, parità a metà, (rango-1)/(n-1)-0,5; mancante = 0 (dopo la trasformazione).
6. **Allenamento**: le righe sono i giorni di decisione (NOTTE) o di operazione (GIORNO) dal 2016 alla fine di Y-1 meno gli ultimi 5; il modello di Y lavora sulle
   decisioni prese in Y. Modelli costruiti esattamente con i parametri scritti (il resto di serie: l'albero di serie usa l'arresto anticipato con 10% a caso delle righe di allenamento).
7. **Giorni comuni**: tutte le versioni, la 13 e lo SPY sugli stessi giorni: dal primo giorno in cui esistono NOTTE e GIORNO al 31/12/2024.
8. **Tutti e due**: (1+notte netta)x(1+giorno netto)-1 (stesso capitale in sequenza); le spese dei due si pagano per intero, senza compensare gli ordini.
9. **Interessi**: la serie lunghi-corti è già «oltre gli interessi» (come nella 117): il conto rende interessi + serie; l'esame si chiama con serie+contanti e contanti=.
10. **Spese**: C_posizioni della 13 per gruppo e asta (negativi = 0), per il giorno gli stessi valori; gruppo (prime 100) con gli scambi di t-1.
    «0,02% in più» e «0,05%»: tutte e due IN PIU' rispetto alla lettura base (lettura più prudente). Scarto che azzera = scarto in più per lato che porta a zero la media giornaliera oltre interessi.
11. **Quote intere** (la definizione di «vincente» chiede quote vere su 10.000 $): i numeri delle 9 versioni restano a pesi uguali come scritto; accanto, solo come
    lettura (non è una versione), la stessa cosa con 100 $ per nome e numero di azioni intero arrotondato per difetto (le aste non accettano frazioni).
12. **Sedute corte**: elenco delle chiusure alle 13:00 di NYSE 2016-2024, controllato sui volumi di SPY; lì barre 12:40-12:44.
13. **Perdita peggiore in giorni di recupero**: peggior giorno diviso il guadagno medio di tutti i giorni (oltre interessi).
14. **Aggiunta sulle aste** (letta prima di qualsiasi risultato): la seconda lettura, che decide, lascia **invariate posizioni, dati d'ingresso e allenamento** (fatti
    sulle barre) e cambia solo i rendimenti (asta aggiustata col rapporto chiusura aggiustata/non aggiustata delle barre dello stesso giorno) e le spese di scambio
    (niente C_posizioni; tassa e prestito restano; le letture +0,02% e +0,05% per lato si sommano). Rifare l'allenamento sui rendimenti d'asta sarebbe una versione
    nuova: non eseguita. Lo Sharpe delle 9 versioni per lo sconto è quello della stessa lettura.
