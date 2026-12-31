# Prova 299: la soglia dei 5 dollari (chi è costretto a vendere)

Scritta il 31 dicembre 2026, prima di ogni rendimento. Solo conteggio dei casi (`conta.py`).

## Perché dovrebbe funzionare (idea dello scout)
Sotto i 5 $ un'azione cambia categoria: molti gestori hanno nel mandato il divieto di tenerla e molti intermediari chiedono più margine. Chi vende in quei giorni lo fa per regola, non per un giudizio sul valore. Chi compra da lui
dovrebbe essere pagato con un recupero nelle settimane dopo. Paga il venditore obbligato.
* Spunto, non prova: Cheng, Hameed, Subrahmanyam e Titman, «Short-Term Reversals: The Effects of Past Returns and Institutional Exits», Journal of Financial and Quantitative Analysis, 2017 (le uscite obbligate degli istituzionali
  e il recupero dopo). Non studia la soglia dei 5 $: nessuno studio trovato la prova da sola. Il divieto nei mandati e il margine più alto sono da controllare, non sono stati verificati.
* Contro: chi scende sotto 5 $ è spesso una società in crisi, che continua a scendere.

## Parenti (solo nome e domanda diversa)
* 79 (avvisi di cancellazione dalla borsa): là l'evento è il modulo della società, qui il prezzo che attraversa 5 $.
* 112 (rimbalzo con VIX alto): là il rimbalzo di tutti, qui solo chi attraversa la soglia.

## Dati (gratuiti, già in casa)
* `ricerca/dati/barre_complete.parquet` (`ricerca/serie_complete.py`): `c_r` chiusura non corretta per la soglia; `o_a`, `c_a` corretti e passati a `rettifiche.correggi()` per i rendimenti; `attacca_serie()` per la società.
* Buttare le barre a volume zero. Fondi, fondi chiusi e società veicolo esclusi con un elenco proprio. Nome vecchio e nuovo della stessa società contano una volta.
* Dividendi e frazionamenti: operazioni societarie di Alpaca; un attraversamento dovuto a un frazionamento non è un evento. SPY totale da `ricerca/dati/SPY.csv`.
* IWM: barre di Alpaca con dividendi.

## Universo e segnale
Al giorno t (noto alla chiusura di t):
* chiusura non corretta sotto 5 $, e tutte le 120 chiusure prima a 5 $ o più;
* valore scambiato mediano delle 60 sedute prima di almeno 2 milioni di dollari al giorno;
* la stessa serie non ha avuto un altro evento nelle 250 sedute prima.

Casi contati (tetto: fondi e frazionamenti non ancora tolti): 1.464 fra 2016 e 2024, da 38 (2016, mezzo anno) a 383 in un anno.

## Entrata, uscita, quote
* Comprato all'asta di chiusura del giorno t + n (ordine «cls»), venduto all'asta di chiusura dopo h sedute.
* Ogni posizione 7% del conto, al massimo 10 insieme (70%). Se i segnali sono di più, prima quelli con più valore scambiato. Nessuna sostituzione a metà tenuta.
* Copertura: IWM venduto allo scoperto per lo stesso valore delle posizioni lunghe, aggiornato a ogni entrata e uscita (quote intere). Il resto in contanti, con gli interessi.
* Serie che finisce durante la tenuta: ultima chiusura; se non c'è un accordo di acquisto, un altro 30% di perdita sulla posizione.

## Spese (`stock/README.md`)
Commissione 0; tassa SEC e FINRA sulle vendite; 0,0043 $ per azione per lato nelle aste; accanto, solo come informazione, scarto dello 0,05% per lato; IWM allo scoperto 3% l'anno di prestito e paga i dividendi; margine: lunghi sotto 5 $
contati al 100% del valore, corti al 30% (il conto non va sotto il minimo). Riportare anche il risultato con lo scarto dello 0,05% per lato: se così non batte lo SPY, scriverlo in cima.

## Versioni (tre, fissata la V2)
| versione | n (ritardo di entrata) | h (sedute di tenuta) |
|---|---|---|
| V1 | 1 | 20 |
| **V2 (fissata)** | 5 | 20 |
| V3 | 5 | 60 |

La V2 aspetta che le vendite obbligate si siano fatte. Registrate tutte in `varianti.csv`.

## La lettura scritta prima
1. Criterio del proprietario: la V2 rende più dello SPY (con dividendi) degli stessi giorni, con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`: solo le versioni di questa prova).
3. Segnale rimescolato, 100 giri: stesso numero di entrate negli stessi mesi, ma su serie a caso fra quelle con le stesse condizioni di scambio e chiusura non corretta fra 5 e 15 $. Il criterio 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): **nessun anno del 2016-2024 in perdita**, col guadagno contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Conto di partenza 10.000 $.

Accanto, solo come informazione (non sono versioni, non si scelgono): la stessa V2 con la soglia a 7 $ e a 10 $. Riportare quante posizioni non si aprono con 10.000 $ (quote intere di IWM).

## Nel periodo chiuso (solo se passa tutto e il revisore dice PASS)
Stesso codice, V2. Passa se rende più dello SPY degli stessi giorni con discesa non superiore e guadagna oltre gli interessi sui contanti.

## Cosa la fa fallire
Un anno in perdita (i candidati sono gli anni di crisi dei piccoli titoli); le soglie a 7 e 10 $ che rendono uguale o più (allora i 5 $ non contano); il guadagno che sparisce con lo scarto dello 0,05%; meno di 200 eventi usati in tutto.

## Stima onesta prima del calcolo
Se riesce, alcuni punti l'anno sopra i contanti; per battere lo SPY ne servono molti di più. Probabilità di passare l'esame intero: bassa, intorno a 3 su 100. È un giudizio dello scout, non una misura.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Periodo**: servono 120 chiusure prima dell'evento e i prezzi cominciano il 4 gennaio 2016: conto e SPY partono tutti e due dalla prima seduta in cui un evento è possibile (estate 2016) e il 2016 si giudica su quei mesi.
* **Entrata**: si compra n sedute dopo anche se nel frattempo il titolo è tornato sopra 5 $; non si compra se la serie è finita o se quel giorno non ha scambi.
* **Contanti**: rendono gli interessi solo sulla parte del conto non investita nei titoli; il ricavato dell'IWM venduto allo scoperto non frutta.
* **Raggruppamenti di azioni** durante la tenuta: si contano come cambio di numero, non come guadagno o perdita; si riporta quanti sono.
