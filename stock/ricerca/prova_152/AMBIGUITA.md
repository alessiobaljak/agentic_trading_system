# Prova 152: letture delle regole, chiuse PRIMA di calcolare qualsiasi rendimento della 152 (22 dicembre 2026)
Quando questo file è stato scritto c'erano solo: i dati della 151, il controllo che la V3 della 151 torni identica
(`risultati/controllo_151.txt`) e il conteggio degli eventi. Nessuna esecuzione, nessun rendimento della 152. I rendimenti della
151 (V3 e le altre) erano già noti: lo dicono le regole.

1. **Barre mancanti.** Le barre al minuto della 151 hanno solo apertura, chiusura e volume: manca il massimo. Sono «minuti mancanti»
   delle regole: si scaricano da Alpaca (stesse richieste e stesse tre fonti della 151, non rettificate, SIP) le barre 9:30-10:09 complete
   in `prova_152/dati/minuti/`, per tutti i giorni con almeno un evento (salto ≤ −4%, società trovata, chiusura prima ≥ 10 $), più SPY.
   La 151 non si tocca. Si confrontano apertura e chiusura delle barre nuove con quelle salvate.
2. **Eventi**: quelli della 151 (stessi salti falsi e doppioni tolti, stesso flag del modulo, dal 1/2/2016 al 31/12/2024).
3. **Prezzo almeno 10 $**: chiusura non rettificata del giorno di borsa prima (`c_r_prima`), come scrivono le regole della 152. È diverso
   dalla 151, che guardava l'apertura del giorno.
4. **Serie al minuto** del simbolo: come nella 151, quella la cui prima barra torna con l'apertura giornaliera vera entro il 3% (se più di una,
   la più vicina). Se nessuna torna, niente ordine.
5. **«Ultimo prezzo prima delle 9:35»**: chiusura dell'ultima barra al minuto fra le 9:30 e le 9:34 compresa (tutta chiusa alle 9:35). Se non
   ce n'è (titolo o mercato fermo, non ancora aperto), non c'è ordine: non si usano prezzi prima dell'apertura né di dopo le 9:35.
   L = quel prezzo + 0,01 $, senza arrotondare.
6. **Esecuzione**: massimo fra tutte le barre con orario da 9:35 a 10:04 ≥ L × 1,0005. Prezzo L, anche se il titolo riapre molto più in alto.
7. **I 10 posti**: si danno alle 9:35 fra gli eventi per cui l'ordine si può mettere (punti 3-5), in ordine di scambi del mese prima; un ordine
   non eseguito tiene il posto. Un evento senza prezzo prima delle 9:35 non occupa posto.
8. **Uscita**: chiusura giornaliera non rettificata (asta), come la 151.
9. **Costi**: entrata senza scarto, tassa SEC 0,00206%; uscita come la 13 (`C_posizioni` chiusura: prime 100 / altre); prestito 3%/360 (accanto
   20%/360). Niente tassa FINRA, come la 151.
10. **V2 e V3**: fra i moduli dell'evento (8-K o 6-K, finestra della 151, di tutte le società candidate): V2 se almeno uno è un 6-K o un 8-K
    con la voce 2.02; V3 = tutti gli altri eventi con modulo. V2 e V3 hanno ognuna i suoi 10 posti.
11. **V4**: per ogni vendita **eseguita** di V1, lo stesso importo (10%) di SPY comprato all'apertura della prima barra di SPY dalle 10:05 (entro
    le 10:09) e venduto alla chiusura giornaliera non rettificata. Costo SPY: 0,02% in entrata (scheda dell'area), uscita all'asta come sopra più
    tassa SEC. Se manca la barra di SPY, quel giorno la gamba SPY non si fa (si conta).
12. **V5**: 5% per titolo, al massimo 20 posti. **V6**: eventi senza modulo con società trovata, stessa regola, stessi 10 posti.
13. **Quota di ordini eseguiti** = eseguiti / ordini messi (dopo i 10 posti). **Eseguiti contro non eseguiti**: rendimento lordo del corto da L
    alla chiusura (1 − chiusura/L), medio nelle due parti; per i non eseguiti è un prezzo mai ottenuto, serve solo al confronto.
14. **Senza i 10 giorni migliori**: nei 10 giorni in cui la parte a eventi (conto meno SPY) rende di più, il conto rende quanto lo SPY.
    **Sotto −10% e sopra**: salto ≤ −10% contro il resto, misure per operazione e somma annua sul conto.
15. **Conto**: rendimento del giorno = SPY + somma di peso × netto; esame e criterio del proprietario con le stesse funzioni della 151.
16. **In più, non previsto dalle regole, dichiarato ora** (trappola 45 dell'area, chiesto nell'incarico): la sola V1 con l'ordine messo alle 9:31
    e alle 9:40 (L dall'ultima barra chiusa prima di quell'ora; finestra fino alle 10:04). Non giudica e non sceglie; registrate nel registro come
    «accanto».
