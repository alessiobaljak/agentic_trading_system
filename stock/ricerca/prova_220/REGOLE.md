# Prova 220: il rimbalzo dopo il prezzo fissato di un'obbligazione convertibile

Regole scritte il 30 dicembre 2026 (strategy-scout), prima di ogni rendimento. Nessun risultato di altre prove è stato aperto. Periodo di sviluppo: 2016-2024 (`stock/VAULT.md`).

## Perché dovrebbe funzionare
Quando una società emette un'obbligazione convertibile (che si può cambiare in azioni), la comprano soprattutto fondi di arbitraggio. Per coprirsi vendono allo scoperto l'azione della società **subito, a qualunque prezzo**, nel giorno in cui il prezzo dell'obbligazione viene fissato. È una vendita meccanica: non dice niente di nuovo sul valore della società. Chi compra dopo, quando la vendita è finita, raccoglie il recupero del prezzo. Dall'altra parte paga il fondo di arbitraggio (e la società che emette), per avere subito la copertura.

Fonti (lette solo come riassunti della ricerca web: il ricercatore non le usa per cambiare le regole):
* Duca, Dutordoir, Veld, Verwijmeren, «Why are convertible bond announcements associated with increasingly negative issuer stock returns? An arbitrage-based explanation», Journal of Banking & Finance, 2012: nel periodo dei fondi di arbitraggio dopo l'emissione c'è un recupero, più grande dove la vendita è stata più forte. https://www.sciencedirect.com/science/article/pii/S0378426612000817
* de Jong, Dutordoir, Verwijmeren, «Why do convertible issuers simultaneously repurchase stock?», Journal of Financial Economics, 2011: il recupero nelle settimane dopo c'è per le emissioni **senza** riacquisto di azioni insieme; con il riacquisto il calo del giorno è quasi nullo. https://www.sciencedirect.com/science/article/abs/pii/S0304405X10002527
* Choi, Getmansky, Tookes, «Convertible bond arbitrage, liquidity externalities, and stock prices», Journal of Financial Economics, 2009: la vendita allo scoperto di copertura è misurabile attorno all'emissione. [da ricontrollare]

Limiti detti subito: gli studi usano dati fino a circa il 2010; altri studi trovano sul lungo periodo un andamento **negativo** delle società che emettono convertibili; non so se il recupero esiste ancora.

Parenti (solo i nomi): 190 (collocamento di un blocco venduto da un grande socio), 27, 90. Domanda diversa: qui chi vende è il fondo che compra la convertibile e si copre, in un giorno noto dal comunicato della società.

## Dati e disponibilità
* Eventi: ricerca testuale della SEC (`https://efts.sec.gov/LATEST/search-index`), moduli 8-K e allegati, frasi `"convertible senior notes"` e `"pricing of"`; ora di deposito (`acceptanceDateTime`) da `data.sec.gov/submissions`. Gratis, senza registrazione, al massimo 2 richieste al secondo.
  * Controllo del 30 dicembre 2026 (solo conteggio dei documenti trovati): 2016 163, 2017 177, 2018 241, 2019 247, 2020 417, 2021 408, 2022 errore del server (da rifare), 2023 209, 2024 303. Sono documenti, non emissioni: su una pagina da 100 i depositi distinti sono 73-81, e ci sono annunci e prezzi insieme. Stima: **circa 80-200 emissioni l'anno** [da contare].
  * La risposta della SEC a volte è un errore interno: riprovare con pause; un anno non scaricato per intero ferma la prova.
* Prezzi: Alpaca, barre giornaliere dal 2016 con `asof` (anche società uscite; provato il 12 dicembre, `stock/README.md`; non riprovato in questo giro). Regole di `stock/README.md`: società presa con `ricerca/legame.py` (`attacca()`), non dal simbolo; `ricerca/rettifiche.py` (`correggi()`); barre a volume zero buttate.

## Universo ed eventi
Evento valido se:
1. il documento annuncia il **prezzo fissato** (non la sola proposta) di una nuova emissione di obbligazioni convertibili o scambiabili in azioni ordinarie della società stessa o della sua capogruppo quotata (si riconosce da: tasso, prezzo o rapporto di conversione);
2. azioni ordinarie americane o ADR quotate al Nasdaq o al NYSE; esclusi fondi, fondi chiusi, società veicolo;
3. prezzo non corretto alla chiusura del giorno prima del segnale di almeno 5 $ e controvalore mediano scambiato nelle 20 sedute prima di almeno 10 milioni di dollari;
4. niente azioni privilegiate a conversione obbligatoria, niente riaperture o scambi di debito senza soldi nuovi;
5. una sola posizione per società: un secondo evento mentre la posizione è aperta si ignora.
«Senza riacquisto»: nel comunicato del prezzo non è scritto che parte dei soldi ricompra azioni ordinarie (o che la società ricompra azioni insieme all'emissione). La copertura «capped call» non conta come riacquisto.
La classificazione si fa con regole di testo scritte nel codice; prima di ogni rendimento si controllano a mano 100 documenti presi a caso (sbagliati al massimo 10, altrimenti si correggono le regole di testo; il controllo non guarda prezzi).

## Segnale, ora, entrata, uscita
* Il segnale è noto all'ora di deposito sulla SEC del primo 8-K che contiene il prezzo fissato. Se il deposito arriva più di 5 sedute dopo la data del comunicato, l'evento si scarta.
* Entrata: **asta di chiusura** della prima seduta in cui il deposito è già pubblico alle 15:45 di New York (depositato entro le 15:45 di un giorno di borsa: quel giorno; altrimenti il giorno di borsa dopo). Mai la chiusura del giorno in cui il prezzo viene fissato se il deposito arriva dopo.
* Uscita: asta di chiusura dopo N sedute (N secondo la versione). Titolo che sparisce prima: si esce all'ultima chiusura disponibile.

## Quote e spese
* Conto sempre investito in SPY (con dividendi). Ogni evento aperto prende **il 10% del conto**, tolto dallo SPY; al massimo 10 eventi insieme (oltre, il nuovo si salta, in ordine di ora di deposito). Nessun debito, nessuna vendita allo scoperto. All'uscita i soldi tornano nello SPY.
* Spese (`stock/README.md`): commissione 0; aste senza scarto; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto e tassa FINRA sulle vendite, anche sulle vendite di SPY; dividendi incassati. Accanto, solo come informazione: 0,05% per lato in più sulle azioni.
* Stesso conto per lo SPY di confronto, stessi giorni.

## Versioni (tre, tutte riportate)
| Versione | Eventi | Tenuta |
|---|---|---|
| **V1 (fissata)** | senza riacquisto | 10 sedute |
| V2 | senza riacquisto | 20 sedute |
| V3 | tutti, anche con riacquisto | 10 sedute |

## La lettura, scritta prima (si giudica V1)
Passa solo se **tutte**:
1. rende più dello SPY degli stessi giorni con una discesa più grande non peggiore (criterio del proprietario);
2. probabilità di battere lo SPY almeno 0,80, tutti e due i numeri di `stock/README.md` (Sharpe sopra lo SPY; serie differenza con lo sconto), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=` = 3, solo queste versioni;
3. **segnale rimescolato**: 100 giri in cui ogni evento tiene la stessa società e prende una seduta a caso dello stesso anno, lontana almeno 20 sedute dai suoi eventi, con gli stessi filtri di prezzo e volume; il criterio del proprietario passa al massimo in 5 giri su 100;
4. **esame intero** (`stock/ricerca/giudizio.py`): al massimo un anno del 2016-2024 in perdita (guadagno contato oltre gli interessi sui contanti), t robusto almeno 3, probabilità almeno 0,80.

Da riportare accanto, senza effetto sul verdetto: numero di eventi per anno, rendimento medio dell'evento meno SPY a 5, 10 e 20 sedute, beta medio dei titoli tenuti, quota media del conto impegnata, risultato senza il 2020-2021 (gli anni con più emissioni).

## Il 2025-2026
Si apre solo dopo esame, lettura e revisione (PASS), una volta, con lo stesso codice. Passa se V1 rende più dello SPY degli stessi giorni con discesa non peggiore, con almeno 30 eventi e la media evento meno SPY positiva.

## Cosa la farebbe fallire
* Il recupero non c'è più: troppi lo conoscono, o i fondi si coprono insieme al collocamento e il prezzo si rimette a posto nella stessa giornata (prima che noi possiamo comprare, per il ritardo del deposito SEC).
* Il calo è notizia vera (diluizione, bisogno di soldi) e continua.
* Titoli molto più nervosi dello SPY (tecnologia, biotecnologie, società legate a Bitcoin): nel 2022 la discesa può superare quella dello SPY.
* Il conto è quasi tutto SPY, che da solo ha anni in perdita (2018 e 2022): per avere al massimo un anno in perdita gli eventi devono recuperarne almeno uno.
* Depositi SEC in ritardo o mancanti: il campione è diverso da quello degli studi.

## Cosa si consegna
`AMBIGUITA.md`, `eventi.csv` (società, data del comunicato, ora di deposito, riacquisto sì/no, scartato e perché), `varianti.csv` con le tre versioni, `RISULTATI.md`. Dati in `stock/ricerca/dati/p220/` (al massimo 200 MB).

## Stima prima del calcolo (non misurata)
Se riesce: forse **5-12 punti l'anno sopra lo SPY** (ipotesi: 1% netto in più per evento, 80-150 eventi l'anno presi, 10% del conto ciascuno). Probabilità di passare tutto: circa **0,15** (effetto pubblicato e con un venditore costretto, ma studi vecchi, titoli nervosi ed esame severo).
