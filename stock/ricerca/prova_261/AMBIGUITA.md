# Prova 261: letture scelte

## Prima di ogni ricerca e di ogni rendimento (30 dicembre 2026, 22:45 UTC)

1. Il commit delle regole non è controllato: l'incarico vieta di leggere la storia di git.
2. Documenti: tutti quelli che la ricerca a testo rende con `forms=8-K` (testo o allegato), deposito dal 1° gennaio 2016 al 31 dicembre 2024. Un evento è un deposito. Per la regola dei 90 giorni si cerca anche da ottobre a dicembre 2015 (quei depositi non generano operazioni).
3. Finestra di lettura: ogni frase con «accelerated share repurchase» insieme alla frase prima e a quella dopo. Le tre condizioni valgono sulla finestra; basta una finestra buona nel deposito. Verbi: solo quelli scritti («entered into», «will enter into», «intends to enter into», «executed», «to repurchase ... under an accelerated»). Parole che escludono: solo le quattro scritte.
4. Importo: quello in dollari più vicino alla frase cercata (prima nella stessa frase, poi nelle vicine), almeno 1 milione, mai un prezzo per azione né un importo detto autorizzazione, programma o residuo.
5. Stessa società = stesso numero SEC. «Senza un altro evento nei 90 giorni prima» conta ogni evento riconosciuto nel testo, anche se poi scartato o non operato.
6. «Chiusura prima del segnale»: l'ultima seduta chiusa (16:00 di New York) prima dell'ora di accettazione. Scambiato mediano: le 60 sedute fino a quella compresa; con meno di 60 sedute di storia l'evento si scarta (Alpaca parte dal 2016: i primi tre mesi del 2016 restano fuori).
7. Entrata: apertura della prima seduta con apertura (09:30) almeno 30 minuti dopo l'accettazione. Uscita: chiusura della 60ª (120ª) seduta, entrata compresa. Posizioni aperte al 31 dicembre 2024: si chiudono a quella chiusura.
8. Azioni in circolazione: l'ultimo frontespizio depositato prima dell'ora di accettazione, al massimo 400 giorni prima; altrimenti le voci di `conti/`. Uno scorporo o frazionamento fra la data del numero e il segnale si corregge col rapporto fra prezzi corretti e grezzi.
9. V2 («nessuna» intensità minima) tiene anche gli eventi senza valore di borsa, in coda all'ordine del giorno.
10. La società della serie di prezzi: `legame()` (mai il simbolo scritto nel documento). Con più serie vale quella con più scambi. Nome vecchio e nuovo contano una volta: per un evento si sceglie una sola serie, e nel rimescolato due serie con le stesse barre nello stesso giorno contano una.
11. Fondi e non ordinarie, elenco mio: borse ARCA e BATS (tranne CBOE) e nomi da fondo, ricevuta estera, privilegiata, diritto, unità. Le società estere quotate direttamente con azioni ordinarie restano.
12. Posto: 5% del valore del conto all'apertura dell'entrata. Il posto di chi esce alla chiusura si libera dal giorno dopo. La stessa società può avere due posizioni se i due eventi distano più di 90 giorni.
13. Le 100 azioni più scambiate: per scambiato mediano di 60 sedute alla chiusura prima.
14. SPY: Yahoo, apertura corretta = Open x AdjClose / Close. Confronto: SPY comprato e tenuto dal 4 gennaio 2016 al 31 dicembre 2024.
15. «Discesa non peggiore»: con una tolleranza di un miliardesimo per gli arrotondamenti del computer.
16. Le due probabilità: (a) Sharpe del conto sopra quello dello SPY, oltre i contanti; (b) serie conto meno SPY con lo sconto per le 3 versioni. Entrambe almeno 0,80.
17. Rimescolato: eventi della V1, stessa entrata e durata, società a caso dall'universo della chiusura prima (stessi filtri, senza fondi), stessa intensità per l'ordine. «Al massimo 5 su 100» = al massimo 50 giri su 1000.
18. Voce 2.02: l'elenco delle voci del deposito dato dalla ricerca a testo.
19. «Niente fondi» anche nel rimescolato: una serie entra nell'universo solo se `legame()` le dà una società quel giorno (i fondi quotati non depositano i moduli degli amministratori) e il nome non è da fondo (scritto alle 22:55 UTC, prima di ogni rendimento).

## Dove stanno i costi di `stock/README.md`

| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna |
| Tassa SEC sulle vendite 20,60 $ per milione | `prova.py`, ogni vendita di azioni e di SPY, tutto il periodo |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `prova.py`, ogni vendita |
| Scarto e slittamento 0,02% / 0,05% | `prova.py`, ogni lato, azione e parte di SPY venduta e ricomprata (si usano le barre, non le aste) |
| 0,0043 $ per azione per lato | `prova.py`, ogni acquisto e vendita (messo anche senza aste, per prudenza) |
| Adesione volontaria 100 $ | non serve: la prova non aderisce a nessuna offerta |
| Prestito titoli, margine dei corti | non servono: nessun corto |
| Debito 6,75% | non serve: nessun debito |
| Dividendi | dentro i prezzi corretti (azioni) e la chiusura corretta di Yahoo (SPY) |
| Interessi sui contanti | il conto non tiene contanti; l'esame toglie il buono del Tesoro a 3 mesi (`contanti=`) |
