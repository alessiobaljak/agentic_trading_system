# Prova 196: punti non chiari e lettura scelta (scritti il 26/12/2026, prima di qualunque rendimento di strategia)

Si sceglie la lettura più prudente. Nessuno di questi punti cambia il senso della prova.

## Giorno della decisione e tempi
1. «Fino alla chiusura di g−1»: tutti i dati di prezzo si ricalcolano dalle barre giornaliere fino a g−1. Anche notte e giorno a 252 si ricalcolano: le colonne delle tavole di g contengono l'apertura di g.
2. Bilanci: accettati dalla SEC entro le 16:00 di New York di g−1.
3. Amministratori: il deposito ha solo la data e vale dalla seduta dopo: contano i depositi con data **prima** di g−1 (quindi al massimo g−2), nei 90 giorni di calendario che finiscono a g−1. Se i 90 giorni cominciano prima del 1/7/2016 il dato è vuoto.
4. Scoperto FINRA: il file di un giorno esce dopo la chiusura, quindi si usa fino a g−2 (media di 5, almeno 3 valori; di 21, almeno 15).
5. Universo di g: le righe (g, titolo) delle due tavole della 176 (chiedono anche che il titolo abbia aperto e scambiato il giorno g fino alle 15:45), più prezzo grezzo di g−1 almeno 5 $.
6. Allenamento per l'anno A: il bersaglio deve finire prima dell'ultima seduta di A−1 (la prima decisione usata per l'anno A è a quella seduta). Il modello di A decide dall'ultima seduta di A−1 alla penultima decisione di A. Esempi: una seduta ogni 5 contando dalla prima del 2016.
7. Rendimenti dal 2020: prima decisione all'ultima seduta del 2019, rendimenti da gennaio 2020 a dicembre 2024.

## Dati d'ingresso
8. Ogni dato entra nel modello come posto in classifica fra i titoli di quel giorno (da −0,5 a +0,5), come nelle tavole; il vuoto resta vuoto.
9. Volatilità, beta: rendimenti giornalieri fino a g−1, almeno il 90% dei valori (le altre finestre lo stesso). Beta sullo SPY. Distanza dal massimo: chiusura di g−1 sul massimo delle chiusure.
10. Utili, utile lordo, cassa: ultimi 12 mesi (bilancio annuale, oppure annuale precedente più progressivo di quest'anno meno progressivo dell'anno prima, presi dai depositi già usciti). Patrimonio, attività: ultimo bilancio. Se un pezzo manca, il dato è vuoto.
11. «Utile del trimestre meno quello di un anno prima»: trimestre di 3 mesi; per il quarto trimestre annuale meno progressivo dei primi nove mesi.
12. Moduli usati: 10-K, 10-Q, 20-F, 40-F, anche corretti (/A) e di transizione (/T), dal loro giorno di accettazione; per la stessa voce e periodo vale l'ultimo valore già uscito. Solo valori in dollari (azioni: numero). Fuori S-1, 8-K e simili.
13. Un bilancio accettato da più di 400 giorni non vale più: conti vuoti, `giorni dall'ultimo bilancio` resta.
14. Azioni medie diluite (se mancano: di base): il valore di durata più corta dell'ultimo bilancio. Crescita delle azioni: ultimo periodo contro lo stesso di un anno prima.
15. «Frazionamenti successivi al trimestre applicati»: si applicano i frazionamenti con data **dopo il deposito** del bilancio (quelli fra fine trimestre e deposito sono già dentro il bilancio per regola contabile; applicarli due volte sbaglierebbe). Un frazionamento si riconosce da un salto di almeno il 15% nel rapporto fra prezzo corretto e grezzo di Alpaca.
16. «utile/valore di borsa» e gli altri: valore di borsa di g−1, ricalcolato ogni giorno.

## Simboli riusati e valori assurdi (scritto prima dei rendimenti)
17. Il codice SEC è quello della 184 (ultimo modulo 3/4/5 con quel simbolo, depositato prima di g−1, entro 540 giorni). Alpaca invece dà sotto un simbolo la storia della società che lo ha **oggi** (COR = Cencora anche quando i moduli «COR» erano di CoreSite). Controllo di identità, con i dati degli amministratori: per ogni coppia (simbolo, codice SEC), la quota delle operazioni con prezzo entro il 7% dalla chiusura grezza di Alpaca di quel giorno. Con almeno 5 operazioni confrontabili e quota sotto il 50% la coppia è **sbagliata**: conti e amministratori vuoti. È un controllo di identità su tutto il periodo di sviluppo, non un segnale. Con meno di 5 operazioni la coppia resta, non verificabile.
18. Valore di borsa assurdo (sotto 30 milioni, sopra 4.000 miliardi, oppure scambi mediani di un giorno oltre metà del valore): utili/valore, patrimonio/valore e crescita delle azioni vuoti. Si contano.
19. Buchi nella serie di un titolo di oltre 10 sedute: la parte dopo si tratta come un altro titolo (nessun calcolo attraversa il buco; chi lo ha in mano lo vende all'ultimo prezzo).

## Conto ed esame
20. Valore dei titoli tenuti: la metà in titoli torna al 50% ogni mese scalando tutti i tenuti dello stesso fattore; i nuovi entrano con 1/100 (V1: 1/50) della metà. Chi non ha punteggio o è uscito dall'universo conta come fuori dai primi 200. Uscito dalla borsa: venduto all'ultimo prezzo, i soldi restano fermi fino alla decisione dopo.
21. Le 100 più scambiate: per scambi mediani a 21 sedute a g−1 fra i titoli del giorno.
22. Base: 50% SPY + 50% tutto l'universo a pesi uguali, riportata al peso ogni mese, **senza spese** (più difficile da battere); accanto la base con le stesse spese.
23. «Più dello SPY» e «sopra la base di 2 punti»: rendimento composto annuo; per i 2 punti deve valere anche la media giornaliera per 252.
24. «Con 0,15% batte ancora lo SPY»: rendimento più alto e discesa non peggiore.
25. Rimescolati: seme 196, ai titoli dello stesso giorno di decisione si scambiano i punteggi; «superare il 95° centile» deve valere per rendimento annuo e per Sharpe oltre i contanti. Sharpe delle versioni per lo sconto: le 3 vere più la V0 rimescolata al posto della V0.
26. Parte del guadagno dai 500 grandi: somma dei contributi giornalieri (peso per rendimento) delle posizioni che stanno nella tavola dei 500.
27. Peso dei dati nel modello: somma dei guadagni delle divisioni negli alberi, per dato.

## Conteggi e controlli (prima di qualunque rendimento di strategia)
* Controllo di identità (punto 17): 2.636 coppie simbolo-società, 92 sbagliate (fra cui COR con CoreSite e BRK.B, i cui amministratori scambiano l'altra classe), 109 non verificabili; 32.270 righe senza conti e amministratori.
* Valori di borsa assurdi (punto 18): 15.717 righe, 160 titoli. Molti sono bilanci con le azioni scritte in migliaia o milioni (KO, MCD, COP): si svuotano, non si correggono.
* Il codice della 184 non lega GOOGL, né META prima del 2022 (i moduli usano un altro simbolo): conti e amministratori vuoti.
* Controllo 2: le prime 30 per scambi con un valore usato sono tutte entro il 10% della copertina; per arrivare a 30 se ne sono guardate 34 (BA, XOM, BMY, MRK senza azioni nel bilancio: vuote).
