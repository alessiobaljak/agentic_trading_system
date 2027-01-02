# Prova 366: letture scelte prima di ogni rendimento

Chiuse il 2027-01-02 alle 10:40 UTC. A quest'ora esistevano solo l'elenco dei candidati (condizioni di ingresso) e le barre giornaliere scaricate: nessuna operazione e nessun rendimento calcolato.

## Dati e universo
1. "Cinque sedute prima": la quinta barra precedente del titolo con scambi, al massimo 10 giorni di calendario indietro. Vale sia in `barre_tutte` (rapporto almeno 1,5) sia in Alpaca corretta per i frazionamenti (almeno 1,45).
2. Se Alpaca non permette di controllare la salita (mancano le barre), il caso si scarta e si conta.
3. In più (scheda del mercato, serie senza `asof`): la chiusura grezza di T-1 di Alpaca deve stare entro il 5% di quella di `barre_tutte`, altrimenti è un'altra società e si scarta. Si conta.
4. T è la seduta di borsa successiva a T-1 (calendario preso da `SPY.csv`), anche se il titolo in `barre_tutte` non ha quel giorno.
5. Fondi: filtro per nome come in `scout_conta.py`. Quattordici simboli presi dal filtro ma che sono società (letti a mano: simbolo riusato da un fondo, o parole Bear, Units, Invesco) restano dentro: ACOR, ARLP, BBW, COOL, EYEG, HLTH, IVR, NBLX, OMP, PAA, PAGP, RLX, SDC, SONN. Tolti anche UWTI e DWTI (fondi a leva senza nome nell'elenco).
6. Rettifiche: `correggi()` sui prezzi di `barre_tutte`. Un candidato con una data dell'elenco delle rettifiche sbagliate fra T-5 e T si scarta e si conta (la serie per i soli frazionamenti lì non è affidabile).
7. L = 70% (80% per C) della chiusura di T-1 portata nei prezzi grezzi di T (fattore grezzo/corretto di T), arrotondato al centesimo per difetto. Minuti e giornaliere: si scaricano grezze e corrette, i conti sono sui prezzi grezzi (quote intere e centesimo veri).

## Entrata
8. L'ordine parte nella prima barra fra 9:30 e 10:59 con minimo a L o sotto; si esegue nella prima barra successiva, iniziata entro le 10:59, con minimo a L - 0,01 o sotto, al prezzo più basso fra L e l'apertura di quella barra.
9. I 4 posti del giorno si occupano quando l'ordine parte (senza debito non si possono tenere più di 4 ordini da 25%): in ordine di minuto di invio, a pari minuto il più scambiato (mediana di 5 sedute). Un ordine non eseguito tiene il posto. Si conta in quanti giorni la cosa fa differenza.
10. Quote: intere, pavimento di 25% del conto di inizio giornata diviso L × 1,0005. Con zero quote l'ordine non parte e non occupa il posto.

## Uscita
11. "Prezzo pagato" = prezzo eseguito × 1,0005. Obiettivo = 1,15 × prezzo pagato, arrotondato al centesimo per eccesso; si controlla dalle barre dopo quella dell'acquisto fino alla chiusura della seduta (13:00 nelle mezze giornate); si esegue se il massimo lo tocca, al più alto fra obiettivo e apertura della barra, meno 0,05%.
12. Chiusura: asta di chiusura ufficiale (codice 6 o M, lo scambio più grande). Senza asta ma con scambi negli ultimi 15 minuti: chiusura grezza del giorno (si conta). Altrimenti il titolo è considerato sospeso: si vende alla prima apertura successiva con lo 0,05% di scarto; se non c'è prezzo, zero.

## Costi: dove sta ciascuno (`calcolo.py`)
13. Commissioni 0. Scarto 0,05% in acquisto (`compra`) e sulla vendita a obiettivo; asta 0 di scarto più 0,0043 $ per azione (`vendi`). Tassa SEC 20,60 $ per milione venduto e FINRA 0,000166 $ per azione, massimo 8,30 $ per ordine (`tasse`). Registro degli scambi 0,000003 $ per azione comprata o venduta (`tasse`).
14. Debito 6,75%: non si usa mai (al massimo 100% del conto). Prestito dei titoli, corti, margine dei corti, regola SEC 201: la prova compra soltanto, non si applicano. Dividendi: niente titoli di notte. Adesioni volontarie: nessuna.
15. Contanti: tasso dei buoni a 3 mesi del giorno prima (`contanti.py`) diviso 252, sull'intero conto (le posizioni si chiudono in giornata).

## Confronto, esame, segnale rimescolato
16. SPY a rendimento totale da `SPY.csv` (colonna corretta), dal 4 gennaio 2016 al 31 dicembre 2024. Il criterio 1 usa il conto intero, interessi compresi; l'esame usa il guadagno oltre gli interessi.
17. Le due probabilità: (a) Sharpe della versione sopra quello dello SPY (`probabilita_di_battere_lo_spy`); (b) serie differenza versione meno SPY con lo sconto per 3 versioni.
18. Rimescolato (solo A, 200 giri, seme 366): per ogni operazione si sceglie a caso un altro candidato confermato dello stesso giorno, non comprato quel giorno e con minimo fra 9:30 e 10:59 sopra L, con una barra dal minuto dell'esecuzione in poi; si compra all'apertura di quella barra più 0,05%. "Non c'è": si prende dai candidati-giorno dello stesso mese con le stesse condizioni. Stesse uscite, quote e spese; lo stesso titolo-giorno non si usa due volte in un giro.
19. Informazioni accanto (non contano come versioni): scarto 0,50% su ogni lato (anche la vendita in asta); esecuzione solo se il minimo passa L di almeno l'1% (L × 0,99); conto senza le 10 operazioni con il rendimento netto più alto.
20. Minimo 150 esecuzioni di A: sotto, la prova vale come non passata.
