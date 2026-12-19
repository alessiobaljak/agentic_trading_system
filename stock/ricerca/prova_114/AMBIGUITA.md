# Prova 114: ambiguità trovate nella verifica (19 dicembre 2026). Nessun calcolo eseguito.

## Ambiguità che cambia i risultati (blocca)
**1. Quando cade E25 (e E10, V5, V6).** Le regole dicono: «primo giorno di borsa che cade **dopo** il 25° giorno di calendario dal giorno 1
(data del giorno 1 + 25 giorni, **poi in avanti**)». Due letture:
* (a) stretta: E25 = primo giorno di borsa con data **maggiore** di giorno 1 + 25 (se giorno 1 + 25 è un giorno di borsa, E25 è il giorno
  dopo; il 25° giorno è l'ultimo di silenzio, le banche scrivono il 26°);
* (b) larga: E25 = primo giorno di borsa con data **uguale o maggiore** di giorno 1 + 25 (la data e poi in avanti, se è festa o fine settimana).
Quando giorno 1 + 25 cade in un giorno di borsa (circa 5 volte su 7) le due letture differiscono di un giorno di borsa: entrata e uscita
si spostano di un giorno, e l'effetto che si cerca è proprio concentrato attorno alla data. Lo stesso vale per E10, V5 (17 giorni) e V6 (33).
Serve una frase sola, scritta e committata. Lettura che consiglio: (a), perché «dopo» è la parola della frase principale e l'inizio
della copertura delle banche è il 26° giorno.

## Scelte minori che farei da solo (le scrivo in fondo a RISULTATI.md, non cambiano il verdetto)
2. Capitale per posizione = 10% del valore del conto alla chiusura dell'entrata (come la prova 109), non del capitale iniziale.
3. Commissione: il README dice 0, le regole dicono 0,05% a mercato per lato: vale quanto scritto nelle regole.
4. «Primi 30 giorni di vita» per lo scarto 0,10%: giorni di borsa dal giorno 1 (come la prova 7). Tocca solo la V6 e qualche caso limite.
5. Filtro nuovo: simbolo tolto se compare come simbolo nuovo (`new_symbol`) di cambio di nome o scorporo, o come società che resta/nasce da
   fusione, in qualunque data 2016-2024; il formato esatto dei campi delle fusioni lo leggo dai dati scaricati (solo `/v1/corporate-actions`).
6. V7: la data a caso è il giorno di entrata (giorno di vita in giorni di borsa fra 30 e 120), tenuta 4 notti come la V1 (entrata alla
   chiusura E-3, uscita alla chiusura E+1); 200 estrazioni, seme 114 + indice.
7. Controllo a mano su 30 titoli: i dati in casa non hanno una data di quotazione vera; confronto il giorno 1 con la prima barra e con la
   presenza di barre prima (dal 2015) e con le azioni societarie; la quota sbagliata è quella stimata così, e lo scrivo.
8. «N = tutte» per lo sconto: numero di prove e di righe del registro azioni al momento (lo leggo dal registro, sola lettura).
9. Il commit 06ea4c7 delle regole non l'ho potuto verificare: il blocco delle aree ha rifiutato `git log` su `stock/`.
