# Prova 308 — FN: vendere in attesa sulle fiammate delle monete appena quotate

Regole scritte da strategy-scout il 28 dicembre 2026 (giro delle 20:17), idea 335, rilette e adottate dalla sessione principale **prima di ogni calcolo di rendimento** (contati solo i casi).

## Perché
Le monete appena quotate su Binance tendono a scendere nel primo mese (prova 32: la regola delle monete nuove, +4,29% a evento su
613 monete, passa l'esame scritto) perché chi ha ricevuto i gettoni li vende. Nello stesso mese il libro degli ordini è sottile e fa
fiammate. Chi ha un ordine di vendita fermo molto sopra il prezzo vende a chi compra di corsa, paga 0,02% senza scarto e ha un prezzo
migliore. Dall'altra parte: compratori in fretta e venditori allo scoperto chiusi a forza. Il rischio: l'ordine si esegue proprio quando
la moneta sta esplodendo.

## Parenti (da dire nel rapporto)
* Prova 32 e 59 (monete nuove vendute a mercato a un giorno fisso). La domanda nuova è se **aspettare la fiammata** rende più che
  vendere a un'ora qualunque sulle stesse monete.
* Programma 5, E-002, lato vendita (monete con almeno uno storico, non appena nate): al lordo −1,26% (3 scarti, 24 ore), −0,80%
  (2 scarti): vendere le fiammate delle monete già avviate perdeva. Prova 327 in coda (stessa cosa). Prova 306 (comprare la fiammata):
  no. Prove 75, 76 (vendere le fiammate in giornata delle monete piccole, a mercato): leggere i numeri prima del calcolo.

## Dati e universo
* `research/src/vault.pannello_sviluppo()`; tutti i perpetui in USDT con la prima candela giornaliera dal 2021-01-01 (312 nel 2021-2024),
  compresi quelli poi tolti; esclusi i non monete e le parti dopo un rilancio.
* Candele a 1 ora (`ore_sviluppo`) e **candele a 1 minuto dei soli giorni con un ordine eseguito**: per le monete fuori dalle 100 possono
  mancare; il ricercatore lo controlla per primo e, se mancano, le scarica dall'archivio pubblico. Senza minuti non si calcola.

## Regole
* Giorni di vita dal 3° al 31° (indice 2..30 dalla prima candela giornaliera). Alle 00:00 UTC, se non c'è una posizione sulla moneta,
  ordine di vendita limite a `apertura × (1 + X)`, valido 24 ore.
* Eseguito solo se il prezzo di un minuto **supera** il livello di almeno 0,02%; prezzo di esecuzione = il livello, mai meglio. Chi non
  si esegue è perso, nessun inseguimento.
* Protezione: ricompra a mercato a `prezzo di vendita × 1,30` (scarto doppio, 0,04%; se il minuto apre oltre, si paga l'apertura). Se il
  minuto dell'esecuzione arriva anche alla protezione, è presa.
* Uscita: a mercato 72 ore dopo l'esecuzione (o all'ultimo prezzo se il contratto chiude prima).
* Spese: 0,02% in entrata; 0,05% più 0,02% di scarto in uscita; funding vero.
* Conto: 5% del valore a operazione, al massimo 10 insieme (se sono di più nello stesso minuto, ordine alfabetico).

## Varianti (2)
* **A**: X = 25% (393 casi contati sul giornaliero, 183 monete, 279 giorni; 2021 113, 2022 28, 2023 104, 2024 148).
* **B**: X = 15% (1.062 casi, 265 monete, 559 giorni; 287, 86, 268, 421).
I casi contati sono giorni, prima della regola «una posizione per moneta»: le operazioni saranno meno.

## Periodo ed esame
2021-2024 (sviluppo); il 2025-2026 resta chiuso (`research/VAULT.md`). Esame di sempre (`asticella.esame`, ogni anno positivo, t da 3,
Sharpe corretto da 0,80). Perché non sia la prova 32 con un altro nome, deve **anche** battere: per ogni operazione, 200 vendite a
un'ora a caso della stessa moneta fra il 3° e il 31° giorno, stesse uscita e protezione (percentile almeno 95).

## Cosa si consegna
Operazioni, lordo e netto a operazione, per anno, vinte, protezioni scattate, peggiore operazione, senza le 10 migliori e le 10
peggiori, confronto con le ore a caso, conto composto e discesa, correlazione settimanale con F5 e rendimento nelle settimane di rialzo
delle monete piccole (atteso: **non** è una compagna per i rialzi), nozionale a 1.000 USDT.

## Chiuso prima del calcolo (28 dicembre 2026; verifica in `verifica_trecentoottesima.md`, nessun rendimento guardato)
Le quattordici scelte proposte dalla verifica sono accettate, con una precisazione al punto 3. Le principali:
* **Cancello**: A almeno 200 operazioni e 15 per anno; B almeno 400 e 40 per anno; minuti presenti per almeno il 95% degli eseguiti. Altrimenti «inconcludente». Eseguiti contati: A 391 (113 / 28 / 103 / 147), B 1.057 (287 / 84 / 266 / 420), minuti al 100%.
* **Ore a caso**: 200 estrazioni per operazione (seme 308, stessa moneta, giorno di vita dal 3° al 31°, ora 0-23), vendita all'apertura con la stessa spesa d'entrata (0,02%), stesse uscita, protezione e funding; la media vera deve stare sopra il 95° percentile delle 200 medie.
* **Ordine** attivo dal minuto 00:01; se apre già sopra è eseguito al livello; massimo del minuto ≥ livello × 1,0002. **Protezione** se il prezzo tocca 1,30 volte la vendita, anche nel minuto dell'esecuzione. **Uscita** all'apertura del minuto d'esecuzione + 4.320.
* **Funding che manca** (11 casi di A, 15 di B): si cerca su Binance fino al 2024; se non c'è vale zero, e **la variante deve reggere anche senza quei casi** (chi vende monete nuove spesso paga: lo zero sarebbe generoso).
* Il filtro di prezzo storico di Binance non si può sapere: una vendita sopra il prezzo è accettata con le regole di oggi; se la prova passa si controlla sul demo.
* Settimane dal 4 gennaio 2021 al 29 dicembre 2024, ordini fino al 26 dicembre 2024. F5 solo descrittivo.
