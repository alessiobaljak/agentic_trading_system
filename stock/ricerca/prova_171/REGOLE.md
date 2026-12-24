# Prova 171: la notte fra azioni decisa alle 15:58 (regole scritte prima del calcolo, 24/12/2026, 06:32 UTC)

**Idea**: tre fonti lente e diverse, sommate senza modello, tenute solo di notte, al rialzo e al ribasso in parti uguali (quindi senza dipendere dalla borsa):
1. **rimbalzo di fine seduta**: chi viene spinto giù negli ultimi minuti da chi deve vendere per forza risale nella notte (Bogousslavsky e Muravyev 2023);
2. **oggi**: chi è salito dall'apertura alle 15:45 continua nella notte (chi compra di giorno e chi compra di notte non sono gli stessi; Lou, Polk e Skouras 2019);
3. **la 13**: chi sale di più di notte da un anno continua.
**Già visto prima di scrivere (dichiarato)**: sullo sviluppo parziale (2018-ottobre 2022), con il prezzo dell'asta di chiusura usato sia per decidere sia per comprare (**non eseguibile**, limite alto), la somma dei tre posti con 50 titoli per lato fa Sharpe 3,8, 64% di
giorni e 90% di mesi in guadagno; le tre fonti da sole 2,8 / 1,8 / 1,1. Qui si misura quello che si può eseguire davvero.
**Dati nuovi**: barre al minuto 15:50-15:59 dei 500 titoli del mese (`dati/ore1559/`, `raw`, `sip`; sedute corte 12:50-12:59). Il resto come la 170 (aste ufficiali, P1 = 15:40-15:44).
**Decisione alle 15:58:00**, con barre chiuse entro le 15:57: r1 = posto di −(P57 / P1 − 1), P57 = prezzo medio delle barre 15:56 e 15:57; r2 = posto di P1 / asta d'apertura di oggi − 1; r3 = posto della media delle notti d'asta a 252 sedute (minimo 227).
**Entrata**: ordini a mercato, prezzo medio pesato delle barre 15:58 e 15:59, più il mezzo scarto misurato nella prova 30 alla chiusura (1,52 / 1,75 / 2,09 / 2,51 punti base per fascia 1-25, 26-100, 101-250, 251-500). **Uscita**: asta ufficiale d'apertura del giorno dopo, corretta
per dividendi e frazionamenti. Tassa SEC, prestito 3% l'anno sul venduto. Titolo senza barre alle 15:58-15:59: saltato.
**Versioni**: E1 = r1 + r2 + r3 alle 15:58; E2 = 2 r1 + r2 + r3 alle 15:58; E3 = r2 + r3 decisi alle 15:45, entrata con ordine all'asta di chiusura (prezzo ufficiale, nessuno scarto); E4 = i due modelli della 170 (media L e A) riaddestrati con r1 al posto di d, alle 15:58.
Per ognuna N = 25, 50, 100 titoli per lato, metà del capitale per lato: 12 versioni. **V0 fissata: E1, N = 50.**
**Letture obbligate**: scarto più caro di 0,02% e di 0,05% per l'entrata; per anno; senza le 10 giornate migliori; senza le notti dei conti (salto oltre 10%); solo i 250 titoli più scambiati; lato lungo e lato corto; beta; ritardo di un minuto (entrata alla sola barra 15:59).
**Capitale**: con azioni intere e leva 1 e 2 (di notte Alpaca concede 2 volte il conto): 10.000, 25.000, 50.000, 100.000 $.
**Periodo**: 2016-2024 (r3 parte a fine 2016). **Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`, esame con `n_versioni=12`; accanto lo SPY. Periodo chiuso 2025-2026 una volta per V0 se nello sviluppo passa i punti 1-4 della definizione; revisore prima del paper.
