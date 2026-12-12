# Prova 17: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Ambiguità trovate e come le chiudo (sempre la scelta più prudente). Nessuna cambia l'esito in modo che io possa vedere prima del calcolo.

1. **72 riunioni o 71?** Le regole dicono 72 programmate; l'elenco della sessione principale ne ha 71 (2020: 7, perché 17-18 marzo 2020 fu annullata e
   sostituita dalla riunione straordinaria del 15 marzo; 2019-10-04 è una conferenza). Chiusura: uso le 71 dell'elenco (nessuna data aggiunta a mano). Il
   «72» delle regole diventa 71; la soglia di t resta 3. Non cambia l'esito (un evento in più non sposta un t di 2-3).
2. **t robusto «sulle 72 riunioni» e rendimenti giornalieri con zeri.** Calcolo due cose: (a) t con scarto robusto sulle riunioni (una
   osservazione per riunione, senza ritardi: le riunioni distano settimane); (b) l'esame di `prova_001/esame.py` sulla serie giornaliera (zero fuori
   finestra, tutti i giorni di borsa 2016-2024) per la probabilità e il t «in vigore». Passa solo se **tutti e due i t sono almeno 3** e la
   probabilità (sulla serie giornaliera) è almeno 0,80. Il t della riunione (a) è quello delle regole.
3. **Dove va il rendimento della finestra nella serie giornaliera**: tutto nel giorno dell'annuncio (la finestra finisce lì), costi inclusi; fuori
   finestra zero. Con entrata alle 14:00 del giorno prima e uscita 13:59: finestra di 24 ore, notte e fine settimana inclusi.
4. **«Giorno prima»** = il giorno di borsa precedente (dai dati stessi di SPY; per un annuncio di mercoledì è il martedì).
5. **Variante 2: «alla chiusura (barra delle 15:59)»**: uso l'Open della barra delle 15:59, come dice la regola generale («Open della barra di
   entrata»). Se la barra manca, l'ultima barra del giorno.
6. **Barre mancanti**: entrata = prima barra a partire dall'ora (entro 5 minuti), uscita = ultima barra fino alle 13:59 (entro 5 minuti); se
   non c'è, la data si scrive fra i problemi e la riunione si tiene fuori solo in quella variante (sempre elencata).
7. **Controllo del volume**: barra delle 14:00 del giorno dell'annuncio con volume almeno 2 volte la mediana delle barre del giorno; le date che
   falliscono si scrivono e si tengono.
8. **Costi**: 0,02% per lato, 2 lati, per il peso (peso 2: 0,08%; peso 1: 0,04%) per riunione. Finanziamento (solo con peso 2, 1 volta il capitale
   preso a prestito): 5% l'anno per i giorni di calendario fra entrata e uscita, su 365. «Senza leva» = peso 1 e nessun finanziamento.
9. **Rendimento con peso w** = w per il rendimento della finestra (nessun ribilanciamento dentro la finestra).
10. **Sharpe e anno**: 252 giorni, senza tasso senza rischio, come la prova 1. «Anni positivi» = media giornaliera per 252 positiva.
11. **QQQ al minuto**: non è ancora scaricato: lo carico con `barre_alpaca` (caricatore ufficiale), solo per i giorni delle finestre. Aggiustamento «all».
12. **Confronto con lo SPY tenuto**: giornalieri di Alpaca (chiusura su chiusura, aggiustati) 2016-2024: Sharpe sullo stesso periodo; rendimento medio per
    giorno di finestra (1 unità per riunione, rendimento SPY nella stessa finestra) contro media per giorno di borsa fuori finestra (giorni che non
    sono il giorno dell'annuncio, chiusura su chiusura).
13. **Periodo chiuso**: tutto passa dai caricatori tagliati al 31/12/2024 e `controlla_serie`.
