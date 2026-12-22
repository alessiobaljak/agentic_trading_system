# Prova 150: ambiguità chiuse prima del calcolo (22 dicembre 2026)

## A. Controllo dei dati (scritte prima di scaricare e confrontare i prezzi)
1. **Fonte principale: Yahoo** (le regole lasciano «Alpaca o Yahoo»; Alpaca perde distribuzioni, trappola 48). Apertura rettificata =
   Open × AdjClose / Close. Alpaca (rettifica «all») è la seconda fonte.
2. **Controllo**, per XLU, SPY, SSO e anno 2016-2024: rendimento totale dell'anno (Alpaca «all» contro Yahoo «AdjClose»), somma dei dividendi
   su prezzo (operazioni societarie di Alpaca contro Yahoo), frazionamenti, giorni mancanti, chiusure e aperture diverse oltre lo 0,5%.
3. **Che cosa ferma la prova**: una differenza di 0,5 punti o più in un anno (rendimento o dividendi) che venga da un errore di Yahoo
   (distribuzione trimestrale mancante o in più, prezzo sbagliato) o che non si spiega. Se si spiega con un buco di Alpaca (distribuzione
   assente in Alpaca) o con l'ultimo scambio di Alpaca diverso dalla chiusura ufficiale, si va avanti con Yahoo e lo si scrive.
4. Accanto (solo informazione, registrato): V1 con i soli prezzi Alpaca. Se cambia l'esito di esame o criterio, l'esito si dichiara
   dipendente dalla fonte.
5. Il 2015 serve solo al riscaldamento ed è solo Yahoo (Alpaca parte dal 2016).

## B. Regole (scritte prima di qualunque rendimento)
1. **Settimana** = settimana di calendario (ISO); «ultima seduta» = l'ultima seduta di borsa di quella settimana (giovedì se venerdì è festa).
2. **R**: chiusure rettificate (dividendi compresi) di XLU e SPY; «20 sedute prima» = 20 sedute del calendario dello SPY (13 per V5).
   R > 0 da una parte, R ≤ 0 dall'altra.
3. **Ordine** all'apertura della prima seduta dopo. **Ogni settimana** il conto torna ai pesi della tabella (conta per V2, V3, V4; per V1 e
   V5 senza cambio di segnale non c'è niente da fare). Fra due ordini le quote restano ferme.
4. **Partenza**: il conto gira dal primo ordine del 2015 (già investito il 1° gennaio 2016); si giudica dal 4 gennaio 2016 al 31 dicembre
   2024. Così non si salta a mano il primo scarto di prezzo del 2016.
5. **Contanti** (il 25% di V2): rendono il buono del Tesoro a 3 mesi (`ricerca/contanti.py`, giorno di borsa), come nella 141. Accanto:
   V2 con contanti a zero (il demo non paga interessi, trappola 33).
6. **Debito** (V3): 6,75% l'anno, giorni di calendario / 360, sulla cassa negativa. Si controlla ogni giorno il conto contro il margine
   (25% sul lungo) e si scrive il minimo.
7. **Costi** per lato: SPY 0,02%, XLU e SSO 0,05% (le regole); tassa SEC 20,60 $ per milione sulle vendite; tassa FINRA trascurata.
8. **SPY di confronto**: SPY comprato e tenuto (chiusura su chiusura, dividendi compresi) sugli stessi giorni, senza costi.
9. **Criterio del proprietario**: rendimento annuo composto del conto (contanti e debito dentro) sopra quello dello SPY E discesa massima
   (sulle chiusure) non peggiore. **Esame**: `esame(x, spy, contanti=)`, anni contati come lì (somma dei giorni); accanto il composto di ogni
   anno, assoluto e oltre i contanti (trappola 50). Famiglie = 1.
10. **V6** è un controllo: non può diventare la versione scelta.
11. **Ora del'ordine** (trappola 45), solo informazione, registrata: V1 con ordine alla chiusura del giorno dopo il segnale e all'apertura di
    due giorni dopo. Le 15:45 si calcolano solo se V1 passa esame o criterio.
12. **Versione per il periodo chiuso**: V1, fissata dalle regole. «Passa» = esame e criterio tutti e due. Il periodo chiuso non si apre qui.
13. **Correlazione** con le promosse 13, 20, 50, 56, 88, 96, 116: rendimenti giornalieri oltre i contanti, giorni comuni, serie di
    `prova_120/serie.py`.
14. I «2018, 2020, 2022» e i giorni con SPY sotto −2% (chiusura su chiusura) si riportano per ogni variante.
