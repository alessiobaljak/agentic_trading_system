# Prova 180: uno SPY intero più la notte fra azioni (176 V2) di notte (regole scritte prima del calcolo, 24/12/2026)
**Che cos'è**: una misura, non un'idea nuova. La V2 e lo SPY sono già stati visti nel 2018-2024 e nel 2025-2026: nessun periodo chiuso resta da aprire e nessun numero di qui conferma niente. Serve a decidere **come usare un conto da 10.000 $** se la notte regge in avanti.
**Perché dovrebbe servire**: la notte occupa il margine solo dalla chiusura all'apertura, mezza al rialzo e mezza al ribasso; il conto può tenere accanto uno SPY intero. L'obiettivo del proprietario è rendere più dello SPY con discesa non peggiore.
**Cosa può sbagliare**: la notte si muove in parte con la borsa (0,51 nel 2025-2026): le due perdite possono sommarsi.

## Regole
* Conto 10.000 $ fisso ogni giorno (come `prova_176/conto_finale.py`). SPY per il 100% del conto, tenuto sempre (`spy_cc`, dividendi compresi, dalla chiusura del giorno alla chiusura dopo).
* Sopra, ogni notte, la V2 con 25 per lato, elenchi completi, prezzo peggiore, azioni intere, soli corti possibili, per una quota **q** del conto (metà comprata, metà venduta). Margine di notte: 1 + q volte il conto, mai oltre 2 (regola americana): q massimo 1.
* Quattro versioni, tutte riportate: q = 0,5 e q = 1, ognuna con 0,01% e 0,02% di scarto per lato. **Versione di riferimento: q = 1 con 0,01%.**
* Debito: la parte comprata (q/2) è a prestito al 6,75% l'anno su 360 giorni per i giorni di calendario della notte; nessun interesse sui ricavi delle vendite allo scoperto; nessun interesse sui contanti (sono tutti nello SPY). Prestito dei titoli e tassa come nella 172.
* Accanto, stesse date: SPY da solo; la V2 da sola a leva 1 e 1,5; metà SPY e metà conto alla V2 (q = 0,5 senza debito).
## Lettura fissata
Passa se nel 2018-2024 **e** nel 2025-2026 la versione di riferimento rende più dello SPY degli stessi giorni **e** la discesa più grande (chiusura su chiusura, conto composto) non è superiore. Si riporta anche: anni sotto lo SPY, peggior giorno e mese, guadagno nei 20 giorni peggiori dello SPY, quante volte la lettura passa con il punteggio della V2 rimescolato fra i titoli dello stesso giorno (200 volte; se più di 5 su 100 la lettura non dice niente).
**Uso**: se passa, è la forma da proporre dopo 60 notti di paper (`paper/LETTURA_NOTTE.md`), non prima; nessuna promozione oggi.
