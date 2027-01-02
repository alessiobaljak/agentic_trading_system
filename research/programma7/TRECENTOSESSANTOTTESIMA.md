# Prova 368 — il mercato intero forte (o debole) a mezzogiorno, paniere fino a sera (idea 365)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
* Shen, Urquhart e Wang, «Bitcoin intraday time series momentum», Financial Review 57(2), 2022
  (https://research.birmingham.ac.uk/en/publications/bitcoin-intraday-time-series-momentum/): sul Bitcoin l'inizio della giornata anticipa la fine, e gli autori
  lo spiegano con chi fornisce liquidità. Letto solo il riassunto.
* **Estensione nostra, non dello studio**: il segnale è quante monete salgono insieme, e si opera un paniere. Quando quasi tutte sono sopra l'apertura a metà giornata, c'è un
  acquisto diffuso che non riguarda una moneta: chi deve spostare somme grandi lo fa in più ore, e chi guarda una moneta sola lo vede tardi. Specchio in discesa (chiusure forzate a catena).
  Dall'altra parte: chi vende presto contro il flusso e gli fornisce liquidità.

## Parenti (solo nomi) e domanda diversa
Prova 316 (la tendenza di un giorno pesata per il volume), prova 329 (l'accensione della marea), prova 310 (la rottura dell'escursione di ieri), prova 191 (la stagionalità oraria),
prova 334 (la marea del volume). Qui: **la larghezza del mercato a metà giornata** decide il resto della giornata.

## Dati e disponibilità
In casa: `lettori.giornaliere()` (apertura, volume, funding), `lettori.ore()` per le candele a 1 ora, `lettori.funding()` per i regolamenti. Alle 12:00 UTC è nota la chiusura della candela delle 11:00.

## Universo
Le 100 del metodo, volumi fino a d−1.

## Segnale
Quota = monete dell'universo con chiusura della candela delle 11:00 sopra l'apertura delle 00:00, divisa per quelle che hanno tutti e due i prezzi. **Giorno in su**: quota almeno 0,90. **Giorno in giù**: quota al massimo 0,10.
0,90 è il numero che traduce «quasi tutte».

## Ordini
Paniere: le 20 monete più scambiate dell'universo, **senza Bitcoin ed Ether** (ordini minimi grandi per un paniere da 1.000 USDT). Entrata all'apertura della candela delle 12:00, uscita all'apertura delle 00:00
del giorno dopo, tutto a mercato, spese come da metodo. Funding: i regolamenti dopo le 12:00 fino a quello di mezzanotte compreso.

## Quote, posti, copertura
Un ventesimo del conto per moneta (100% in tutto), nessuna copertura. Senza segnale, contanti.

## Versioni (fisse; la principale è A)
* **A**: compra nei giorni in su, vende allo scoperto nei giorni in giù.
* **B**: solo i giorni in su.
* **C**: solo i giorni in giù.

## Casi contati (giorni con segnale, 2021 / 2022 / 2023 / 2024)
In su 77 / 67 / 46 / 41; in giù 48 / 72 / 44 / 43. A è la somma.

## Esame
Come da metodo. Ritardo di un'ora e controllo a caso (l'ora è fissa: si spostano i segnali nel tempo) come da metodo, punti 46 e 47.

## Controlli scritti prima (informano, non bloccano)
Conto severo; senza i cinque giorni migliori; lordo separato dalle spese.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
La seconda metà della giornata non continua la prima, o continua meno di circa 0,14% (il giro intero di spese); oppure il guadagno sta in un anno solo.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
