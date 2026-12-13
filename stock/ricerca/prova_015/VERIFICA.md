# Prova 15: verifica delle regole (ambiguità e come le chiudo), scritta PRIMA di calcolare i rendimenti, 13 dicembre 2026

Non posso aprire la storia di git (blocco dell'area): ho controllato che `REGOLE.md` sia tracciato e senza modifiche (`git ls-files`, stato pulito),
non la data del commit. Nessuna scelta qui sotto è guidata da un risultato (nessun rendimento calcolato). Sempre la scelta più prudente.

## Verifica del dato (fatta prima, non guarda i rendimenti)
1. **Fonte 1 (Alpaca, corporate actions, `cash_dividend`) è gratis e funziona** (stessa via dei prezzi). Dà la data di stacco (`ex_date`), non la data
   di annuncio: nessun sguardo avanti per costruzione. Controllo a mano: KO stacca in marzo, giugno, settembre, novembre (come nella realtà); AAPL 4 febbraio 2016 ecc.
2. **Limite: Alpaca non ha nulla prima del 2016** (richieste 2014-2015 vuote). Il testo scrive «2015-2024»: il 2015 non c'è. Conseguenze:
   a. Variante 1: la prima decisione è l'ultimo giorno di borsa di dicembre 2016 (usa gli stacchi di gennaio 2016): la serie parte a gennaio 2017 come previsto.
   b. Variante 3: l'etichetta è quella del mese prima della finestra; la finestra di gennaio 2017 avrebbe bisogno di dicembre 2015: **la serie parte con la finestra di febbraio 2017**
      (decisione a fine gennaio 2017).
   c. Variante 2 (anche due anni prima): la prima finestra possibile è gennaio 2018 (stacchi 2016 e 2017): **la serie della variante 2 parte a gennaio 2018**,
      non 2017. Non riempio il 2015 con Yahoo (nome per nome mancherebbero i titoli usciti dalla borsa: errore sistematico). Si scrive.
   La fonte 2 (rapporto raw/aggiustato) non serve: la fonte 1 basta per 2016-2024.
3. Quota di titoli con almeno uno stacco, e confronto fra titoli vivi e usciti dalla borsa (per vedere se i morti mancano): si scrive in RISULTATI.md.
4. Si tengono tutti i dividendi in contanti (anche i «special», 0,5% delle righe, e gli stranieri): la regola dice «dividendi in contanti». Più stacchi
   nello stesso mese contano uno.

## Scelte di lettura
5. **Prezzi, universo, calendario**: giornalieri aggiustati («all») di `giornalieri_universo(500)`; calendario = giorni di borsa dello SPY (barre Alpaca);
   titolo ammesso = nella lista `universo_mensile(500)` del mese della finestra (quella nota all'inizio del mese), con una barra nel giorno di decisione.
6. **«Almeno 13 mesi di storia»**: il file dei prezzi parte il 4 gennaio 2016. Un titolo con la prima barra il 4 gennaio 2016 è «vecchio» (storia precedente
   non vista, ma esiste: censura a sinistra, ammesso). Gli altri: prima barra ≤ giorno di decisione meno 13 mesi di calendario (25 mesi nella variante 2).
7. **Mese di calendario dell'anno prima**: stacco con `ex_date` nello stesso mese di calendario 12 mesi prima della finestra. Due anni prima: 24 mesi. Tutti noti alla
   decisione (12 mesi o più prima).
8. **Variante 2**: lunghi = stacco 12 **e** 24 mesi prima; corti = nessuno stacco né 12 né 24 mesi prima; chi ne ha uno solo non si tiene.
9. **Variante 3**: finestra da fine M a fine M+1; etichetta del mese M (stesso calcolo: stacco in M un anno prima), universo e ammissione di fine M (lista del mese M+1).
10. **Pesi**: +0,5/n_lunghi per titolo lungo, −0,5/n_corti per titolo corto, sul valore del conto all'ultima chiusura prima della finestra; poi si lasciano andare (nessun
    ribilanciamento dentro il mese); il conto compone mese dopo mese. Se un lato è vuoto quel mese non si tiene niente (rendimento 0). Nessun minimo
    di titoli, si scrive il numero mediano per lato. L'ultima finestra (dicembre 2024) è tenuta fino all'ultima chiusura (31 dicembre 2024).
11. **Titolo che smette di quotare dentro il mese**: il valore della sua posizione resta fermo all'ultima chiusura (rendimento 0 dopo); alla chiusura del mese si
    paga comunque il costo della chiusura (prudente). Rendimenti = aggiustati fra due barre consecutive del titolo; giorni senza barra: 0.
12. **Costi per titolo**: costo = |nuovo peso − peso andato alla deriva| × aliquota, all'ultima chiusura del mese, aliquota piena (0,02% se il titolo è fra i primi 100 della
    lista del mese della finestra per scambi in dollari del mese prima, altrimenti 0,05%); nessuno sconto d'asta. Tassa SEC 0,00206% sul venduto
    (ogni riduzione del peso con segno: vendita di lunghi o apertura/aumento di corti). Prestito 3% l'anno / 365 sul valore corto tenuto la notte, per i giorni di
    calendario fra una seduta e la successiva, tolto al rendimento del giorno della seduta successiva. I dividendi dei corti sono nei prezzi aggiustati.
    Nessuna copertura con lo SPY.
13. **Esame**: `prova_001/esame.py` senza modifiche con confronto SPY tenuto sugli stessi giorni (alfa/beta con Newey e West a 20 ritardi come in prova 5). Anni
    positivi: media × 252 > 0 per ogni anno solare presente. Probabilità con più famiglie solo come numero accanto (N=10 come in prova 5, non ufficiale).
    Risultato senza costi e 2020-2024 a parte accanto.
14. **Registro**: `varianti.csv` in sola aggiunta, ogni variante anche se fallita.

Esito: nessuna ambiguità cambia l'esito in modo noto prima del calcolo. La più pesante è il punto 2c (la variante 2 parte un anno dopo: 7 anni invece di 8).
