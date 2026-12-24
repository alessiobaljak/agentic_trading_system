# Prova 182: lo stop e la presa di profitto di notte sulla notte fra azioni (176 V2) (regole scritte prima del calcolo, 24/12/2026)
**Da dove viene**: domanda del proprietario (24/12/2026): «perché lo stop loss di notte non scatta, dal 2026 la borsa non è aperta 23 su 24?». Ha ragione: dal 6 dicembre 2026 cinque borse scambiano anche dalle 21:00 alle 4:00 di New York, Alpaca lo fa dal maggio 2025 su un mercato privato, e dalle 16:00 alle 20:00 e dalle 4:00 alle 9:30 si scambia da molti anni.
Alpaca di notte accetta **solo ordini limite** (https://docs.alpaca.markets/us/docs/245-trading-for-trading-api): lo stop non lo tiene il broker, deve farlo un nostro programma che guarda i prezzi e manda un ordine limite. La domanda da misurare: conviene?
**Perché potrebbe servire**: taglia le notizie della sera (risultati, offerte) prima che peggiorino. **Perché potrebbe non servire**: pochi scambi e prezzi larghi fuori orario; la mossa arriva quasi tutta in un colpo; chi esce rinuncia al rimbalzo verso l'apertura, che è il guadagno della strategia.

## Dati
Posizioni della 176 V2 come in `prova_176/conto_finale.py` (`prudente(tavola.parquet)`, 10.000 $, leva 1, 25 per lato, azioni intere, 0,01% per lato). Per ogni notte e titolo in mano: barre da 5 minuti non aggiustate di Alpaca (`stock/ricerca/scarica_opzioni.chiedi`, `v2/stocks/bars`, più titoli per richiesta), `feed=sip` dalle 16:00 (13:00 nelle sedute corte) alle 9:28 della seduta dopo, più `feed=boats` dalle 20:00 alle 4:00 dove esiste (scrivere da quando). Fine settimana e feste compresi. Sviluppo 2018-2024; il 2025-2026 solo se la lettura passa.

## Regole
* Prezzo di partenza: asta di chiusura. Mossa contro di noi: scesa per i comprati, salita per i venduti.
* **Scatto**: la **chiusura** di una barra da 5 minuti supera la soglia (non il massimo o il minimo: una stampa sola non basta), con almeno 100 azioni scambiate nella barra. Mai sulla prima barra dopo la chiusura.
* **Uscita**: nella prima barra dopo che ha scambi, entro le 9:28, al suo prezzo **peggiore per noi** (minimo se vendiamo, massimo se ricompriamo). Se non c'è un'altra barra, si esce all'asta d'apertura come sempre. Nessun rientro.
* Dividendi e frazionamenti della notte: titolo escluso dallo scatto quella notte (si contano).
## Versioni (nessun'altra)
Stop a 3%, **5% (versione fissata)**, 10%; presa di profitto a 3%, 5%, 10%. Sei in tutto. Accanto la strategia senza niente, stessi giorni.
## Lettura fissata (2018-2024)
Lo stop al 5% **serve** se, rispetto alla strategia senza stop: la discesa più grande e la notte peggiore migliorano, il guadagno annuo non cala di oltre 1 punto, e il rapporto guadagno / discesa migliora in almeno 5 anni su 7. Si riporta: quante volte scatta, mossa media all'uscita e mossa che avrebbe fatto aspettando l'apertura, quota di posizioni con almeno una barra fuori orario, notti con uscita impossibile, anni.
**Controllo a caso**: 200 volte, stesso numero di uscite anticipate per notte su posizioni scelte a caso fra quelle con barre, alla stessa ora: posto dello stop vero.
Se serve: 2025-2026 una volta sola (con `boats`), poi backtest-auditor, poi variante accanto all'originale nel paper. Se non serve si chiude, e la perdita di notte si limita con la grandezza delle posizioni (ogni titolo il 2% del conto).
