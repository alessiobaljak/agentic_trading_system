# Prova 299 (CQ): dopo i riacquisti forzati di chi era venduto, lo specchio della prova 112

Regole della sessione principale del 24 dicembre 2026, ore 07:20 UTC, **scritte prima di ogni calcolo**. Idea 309 (nata nel giro di strategy-scout del 23 dicembre).

**Da dichiarare**: scritta dopo aver visto le prove 112 (dopo le cascate di vendite il prezzo rimbalza dello 0,27% prima dei costi, troppo poco), 295 e 298
(nelle giornate di forte rialzo il prezzo continua). Nel conto delle prove le 2 varianti si sommano alle loro. Il segnale (una salita con le posizioni che si chiudono) non è mai stato guardato.

## 1. Il perché
* Chi è venduto con la leva e viene liquidato, o tocca lo stop, **ricompra a qualunque prezzo**. Se in un'ora una moneta sale del 5% e nella stessa ora le posizioni aperte scendono del 5%, gran parte di quegli
  acquisti è forzata. Due letture opposte, tutte e due scritte prima:
  * **la pressione passa** (Nagel 2012; Brunnermeier e Pedersen 2009; è quello che la 112 ha visto a parti invertite): finiti gli acquisti forzati il prezzo torna giù. Guadagna chi vende;
  * **la spinta continua** (Caporale e Plastun 2020; prove 295 e 298): chi è venduto continua a chiudere per ore. Guadagna chi compra.
* **La previsione**: dopo una salita con le posizioni in calo il prezzo rende **meno** che dopo una salita con le posizioni in aumento (compratori nuovi, che ci credono).
* **Contro**: la 112 ha dato +0,15% a operazione dopo i costi, da pochi giorni; la 104 (vendere e comprare le fiammate) è negativa; vendere una moneta che sale forte ha perdite senza limite vicino.
* **Stima**: probabilità 0,08; se riesce circa 15 punti l'anno; **atteso circa 12 USDT l'anno su 1.000**. Si fa perché serve qualcosa che lavori quando il mercato sale e il dato è già in casa.

## 2. Dati, periodo, universo
* Solo sviluppo: **dal 1° dicembre 2021 al 31 dicembre 2024** (`research/src/vault.py`; l'inizio è quello dei dati a 5 minuti sulle posizioni, come la 112). Niente dal 2025.
* Universo: le 100 monete più scambiate di ogni settimana della prova 112 (`terza.pannello_settimane`, comprese quelle poi tolte dal listino).
* Candele da 1 ora per il segnale; posizioni aperte in monete (`sum_open_interest`) a 5 minuti dell'archivio di Binance, **ordinate per `create_time`**, solo per i giorni-moneta che passano la condizione sul prezzo;
  candele da 1 minuto del giorno dell'evento e di quello dopo. I giorni-moneta senza dati si saltano e si contano.

## 3. Segnale ed esecuzione (gli stessi numeri della 112, a parti invertite: nessuna scelta nuova)
* Alla fine dell'ora t: (a) chiusura dell'ora t almeno il **5% sopra** quella dell'ora prima; (b) posizioni aperte in monete dell'ultima rilevazione dell'ora t almeno il **5% sotto** quella dell'ultima
  rilevazione dell'ora prima.
* Entrata all'apertura del minuto 5 dell'ora dopo; uscita dopo **4 ore**; protezione al **15%** contro, uscita a quel livello più l'1% di scarto; se i dati finiscono, all'ultima chiusura.
* Una posizione per moneta alla volta. Ogni posizione vale il **5%** del conto, al massimo 20 aperte, in ordine di ora e poi di alfabeto; le altre si saltano e si contano.
* Costi: 0,05% a mercato per lato, scarto 0,01% su Bitcoin, Ether e Solana e 0,02% sulle altre, funding vero dei pagamenti dentro la posizione. Senza verdetto: scarto 0,10% per lato.

## 4. Varianti (2)
* **CQ-V**: vende la moneta. * **CQ-C**: compra la moneta. Prima dei costi sono l'una il contrario dell'altra: al massimo una può reggere.

## 5. Controlli (scritti prima)
* **Cancello 0** (si conta prima di guardare i rendimenti): almeno 300 operazioni in almeno 100 giorni diversi e almeno 40 in ogni anno dal 2022 al 2024; se no «inconcludente».
* **Il motivo economico** (decide): stesso segnale di prezzo con le posizioni **in aumento o ferme** (gruppo di controllo). La differenza di prezzo a 4 ore fra i due gruppi, prima di costi e funding, media anno per
  anno pesata con gli eventi della prova, deve avere il segno della previsione (negativa per CQ-V; se regge CQ-C, positiva) con l'intervallo al 95% (blocchi di settimane, 1.000 giri, seme 299) che non tocca zero.
* **Ore a caso**: per ogni operazione un'ora qualunque dello stesso giorno-moneta **dopo la fine dell'ora del segnale o di un altro giorno dello stesso mese** in cui la moneta era nell'universo, stessa direzione e durata;
  1.000 estrazioni (seme 299); la media netta vera oltre il 95° percentile.
* **Non è solo il mercato**: la stessa operazione con la posizione opposta in Bitcoin per lo stesso valore, riportata accanto.

## 6. Esame e lettura
1. **Da sola**: serie settimanale del conto dentro `asticella.esame(...)["candidate"][nome]["in_vigore"]`, soglia 0,80; ogni anno intero (2022, 2023, 2024) positivo; t robusto da 3; i due controlli che decidono.
2. **Come compagna** (criteri della prova 224 senza modifiche): 80% base e 20% variante con base F5 e F5 con la tendenza e il tetto al 50%, dal 2022 al 2024, contro la base da sola e la base + 20% Bitcoin.

Si riportano: operazioni e giorni per anno, monete, media lorda e netta per anno, funding, saltate, uscite per protezione, senza i 5 giorni migliori, discesa, rendimento nelle settimane con il Bitcoin oltre +5% e sotto −5%.
Descrittivo, senza verdetto: uscite dopo 1 ora e dopo 24 ore. Non diventano varianti.

## 7. Consegna
`duecentonovantanovesima.py`, `RISULTATI_DUECENTONOVANTANOVESIMA.md`, `risultati_duecentonovantanovesima/` (elenchi degli eventi come `elenco_eventi_*`), `research/trials/duecentonovantanovesima.csv`. A schermo al
massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (sessione principale, 24 dicembre 2026, 07:30 UTC; verifica in `verifica_duecentonovantanovesima.md`)
Le 19 scelte della verifica sono accettate prima di vedere qualunque rendimento. Le tre domande aperte:
1. La serie dell'esame comprende dicembre 2021 (160 settimane, dal 6 dicembre 2021 al 29 dicembre 2024); positivi devono essere gli anni interi 2022, 2023 e 2024.
2. Anche la compagna deve passare i due controlli che decidono (come nella 298).
3. Nel periodo chiuso, se si arrivasse ad aprirlo, vale la regola di base di `research/VAULT.md`.

Scritto prima perché conta nella lettura: metà delle operazioni sta nel 2022 (173 su 344), un anno di discesa; la differenza dal gruppo di controllo si pesa anno per anno.
Cancello 0 passato in verifica: 344 operazioni in 152 giorni (2022: 173, 2023: 75, 2024: 90).
