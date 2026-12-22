# Prova 149: letture delle regole, chiuse prima del calcolo (22 dicembre 2026)

Scritte mentre si scaricavano i dati della SEC, prima di vedere prezzi e rendimenti.

## Dati e legame fra società e simbolo
1. **Società**: chi ha almeno un modulo con codice di settore 2834, 2835, 2836 o 8731 nell'indice dei moduli della SEC (Financial Statement Data
   Sets 2015-2024, campo `sic` del momento). I valori vengono da `companyfacts`, tagliati ai depositi entro il 31/12/2024. Solo moduli 10-K e
   10-Q (anche corretti): le società estere (20-F, 40-F) restano fuori, perché il numero di azioni ordinarie non corrisponde alle ricevute
   quotate in America.
2. **Simbolo**: dai file «fails» (2015-2024). Si accetta se il nome della società (anche quello di prima) coincide con la descrizione, oppure
   se il simbolo nel nome del file depositato coincide E la prima parola del nome coincide. Il solo nome del file non basta mai (trappola 52).
3. **Conferma sui prezzi**: il legame vale solo se il prezzo dei «fails» concorda (entro il 5%) con la chiusura non rettificata di Alpaca del
   giorno prima in almeno l'80% dei confronti. Un simbolo conteso da due società va a chi ha il nome uguale; se restano due, si scarta.
4. **Copertura** (decide «non misurabile»): denominatore = coppie società-anno (2016-2024) con almeno un 10-K o 10-Q nell'anno e flottante
   dichiarato (`dei:EntityPublicFloat`) di almeno 20 milioni di $ nell'anno o nel precedente (cioè con buona probabilità quotate in borsa);
   numeratore = quelle con simbolo confermato e barre di Alpaca nell'anno. Soglia 80% sul totale E sulle società poi uscite (ultimo deposito
   prima del 2024). Le società solo fuori borsa abbassano la copertura: lettura prudente.
## Bilancio e numero di azioni
5. Bilancio: l'ultimo 10-K o 10-Q depositato entro la data di decisione T (compresa) e da non più di 120 giorni di calendario; valori alla data
   di bilancio più recente di quel modulo.
6. Cassa: `CashAndCashEquivalentsAtCarryingValue`, poi `Cash`, poi quella con i vincolati. Investimenti a breve: `ShortTermInvestments`, poi
   `MarketableSecuritiesCurrent`, poi titoli disponibili per la vendita + tenuti a scadenza (correnti); se c'è solo il totale cassa+investimenti,
   si usa quello. Passività: `Liabilities`; se manca, attivo − patrimonio netto (con le minoranze).
7. Azioni: `dei:EntityCommonStockSharesOutstanding` più recente depositato entro T, dello stesso modulo del bilancio. Più valori diversi nella
   stessa data: si sommano (classi). Senza, la società non ha segnale (nessun ripiego).
8. Raggruppamenti e frazionamenti fra la data di copertina e T: le azioni si correggono col rapporto prezzo non rettificato / prezzo rettificato
   per i soli frazionamenti di Alpaca nelle due date.
9. Errori di unità: niente segnale se le azioni (corrette) sono sotto un quinto di quelle del modulo precedente, o se differiscono di oltre 20
   volte da `CommonStockSharesOutstanding` dello stesso modulo. I «warrant prefinanziati» non sono contati (limite della regola, scritto).
## Regole del portafoglio
10. Segnale all'ultima seduta del mese T con barra quel giorno; volume = media di (chiusura × volume) non rettificati delle ultime 20 sedute del
    calendario (giorni senza barra = 0). Ingresso all'apertura della seduta dopo; se quel giorno non c'è barra, niente ingresso.
11. Uscita: all'apertura della seduta numero 252 dopo l'ingresso (126 in V5), con costo. «Uscita dalla borsa» = la serie finisce (nessuna barra
    successiva fino al 31/12/2024 e ultima barra prima degli ultimi 20 giorni): incasso all'ultima chiusura, con costo. Dopo un'uscita la società
    può rientrare a una decisione successiva. Aperte al 31/12/2024: valutate alla chiusura.
12. Peso: min(3%, parte / n) per ogni posizione, n = posizioni aperte; si ribilanciano tutte (e il fondo) alla prima apertura di ogni mese,
    insieme agli ingressi. Parte non usata: contanti al tasso dei buoni del Tesoro.
13. **V1, V4, V5, V6**: SSO 50% + paniere con parte 50%. **V3**: paniere con parte 100% (peso ancora al massimo 3%), senza fondo. **V2**: V3 più
    XBI corto = beta del paniere × quanto è investito nel paniere; beta del paniere = regressione, sugli ultimi 252 giorni noti, dei rendimenti
    del paniere coi pesi di oggi su quelli di XBI (fra 0 e 2; con meno di 60 giorni vale 1); lunghi + corti mai oltre 2 volte.
14. **V6**: valore di borsa fra 1 e 2 volte (cassa + investimenti − passività), tutto il resto come V1. **V4**: sotto 0,5 volte.
15. Costi: paniere 0,05% + 0,25% per lato; SSO e XBI 0,05% per lato; tassa SEC 20,60 $ per milione sulle vendite. Corti: prestito 3% l'anno,
    dividendi dentro la serie rettificata, margine 30% sul corto + 25% sui lunghi con chiusura forzata. Nessun interesse sul ricavato del corto.
16. Fondi (SSO, SPY, XBI): Yahoo (trappola 48). Azioni: Alpaca, rettificate («all») per i rendimenti, non rettificate per valore e volume.
17. Criterio del proprietario: rendimento composto sul conto sopra quello dello SPY e discesa massima non peggiore, stessi giorni
    (dalla prima seduta di febbraio 2016).
18. «Il giudizio si legge anche sul 2022-2024»: le stesse misure sul sotto-periodo, solo come informazione; l'esame resta quello intero.
19. Accanto, solo informazione (fuori dall'esame, decisa ora): V1 con un ulteriore −50% sul ricavato delle uscite in cui l'ultima chiusura è
    sotto 1 $ (titoli che vanno fuori borsa), e V1 con scarto 0,50% per lato.

## Aggiunte dopo il controllo dei dati (conteggi dei segnali visti, nessun rendimento)
20. Settore «del momento»: il modulo del bilancio usato deve avere lui il codice 2834, 2835, 2836 o 8731 (chi lo diventa dopo non conta prima).
21. Simboli di 5 lettere che finiscono per W, R, U o P (warrant, diritti, unità, privilegiate) esclusi.
22. Se Alpaca segna il raggruppamento a ridosso della data di copertina (da 10 giorni prima a 15 dopo) e le azioni dichiarate sono già scese
    (non oltre 1,5 volte il rapporto rispetto al modulo prima), non si correggono una seconda volta (caso COGT, novembre 2020).
23. Società con ricevute americane che valgono meno di un'azione ordinaria (valore di borsa dimezzato o diviso per 10: segnale falso):
    DBV Technologies (mezza azione) e Nabriva AG fino a giugno 2017 (un decimo): escluse. Trovate fra le società estere dei segnali;
    le ricevute pari a una o più azioni non creano segnali falsi e restano. Scritto a mano, prima dei rendimenti.
24. Dividendi grandi: la rettifica «all» di Alpaca è proporzionale e gonfia il rendimento nel giorno di un dividendo straordinario (PharmAthene
    6/2/2017: +159% contro +19% vero, 2,91 $ su 3,30 $). Il rendimento di ogni giorno è: variazione rettificata per i soli frazionamenti +
    dividendo / chiusura di prima (ricavato dal salto fra «all» e «split»). Trovato nel controllo dei prezzi, prima dei rendimenti.

## Aggiunta DOPO il primo calcolo (correzione di un errore nei dati, vista dai numeri)
25. Raggruppamenti che le barre di Alpaca non applicano: si applicano dalle azioni societarie (anche sotto il simbolo nuovo) se il prezzo salta di
    conseguenza; senza registrazione, un'apertura almeno 2,5 volte la chiusura di prima con volume sotto 3 volte la media viene annullata
    (`frazionamenti.py`). Vale per prezzi e numero di azioni. Il primo calcolo resta nel registro.
