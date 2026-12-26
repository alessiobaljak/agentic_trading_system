# Prova 191: la salita prima della decisione dell'agenzia dei farmaci (date annunciate dalle società)
Regole scritte il 26/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento guardato: controllata solo la risposta dei dati.

## Idea e fonti
Le società dei farmaci annunciano mesi prima la data entro cui la FDA deve decidere («PDUFA date», «target action date»). Chi specula compra nelle settimane prima; si vende **prima** della decisione, senza mai tenere attraverso l'esito.
* Fonti deboli e discordi: https://bioradar.io/how-biotech-stocks-move-around-fda-decisions/ (98 casi, +2,1% nei 30 giorni prima; sito commerciale); https://github.com/rgosmano/biotech-event-study (303 decisioni, +1,1% nei 10 giorni, non distinguibile dal caso); uno studio su 1980-1999 non trova salita (citato dalla ricerca web, non letto).
* Video (strategia descritta, senza regole complete): https://www.youtube.com/watch?v=a7tjBkLf7Eg
**Chi paga**: chi entra tardi spinto dall'attesa. **Perché potrebbe continuare**: titoli piccoli, rischio di un salto di -50% il giorno della decisione che tiene lontani i grandi fondi.
**Dato mai usato** nella ricerca (cercato «PDUFA», «FDA», «farmac»: nessuna prova).

## Dati
* Ricerca a testo pieno della SEC (`efts.sec.gov/LATEST/search-index`), moduli 8-K con allegati, frasi «PDUFA» e «target action date», dal 2015 al 2024 (risponde: 21 documenti con la frase lunga nel 2016, circa 300-400 l'anno con «PDUFA» nel 2018-2024). Data di conoscenza = ora di accettazione (`submissions.zip`, come la 184). User-Agent «ricerca-azioni contatto@example.com».
* Dal testo si estrae la data della decisione (futura rispetto al documento, entro 14 mesi). Rinvii: vale l'ultima data annunciata fino a quel giorno.
* Prezzi: Alpaca giornalieri dal 2016 (anche uscite), XBI, SPY. Niente dopo il 31/12/2024.
* Copertura minima: 40 decisioni l'anno nell'universo e 85% con prezzo. Sotto: «senza dati».

## Universo ed esecuzione
Azioni comuni, prezzo almeno 5 $, mediana del controvalore a 20 sedute almeno 2 milioni di $. Entrata: chiusura di N sedute prima della data annunciata (se l'annuncio arriva dopo, la prima chiusura dopo l'annuncio, purché manchino almeno 5 sedute). Uscita: chiusura di 2 sedute prima della data. Se la decisione esce prima, si esce alla chiusura del giorno in cui è nota (l'esito conta, nel bene e nel male).

## Conto
SPY 100% sempre. Sopra: ogni titolo 3% del conto, al massimo 10 insieme, contro lo stesso valore di XBI venduto allo scoperto (quote intere). Debito 6,75% l'anno su 360 giorni sui lunghi oltre il 100%, prestito di XBI 3% l'anno, dividendi pagati, margine come da `README.md`.
Spese per lato: 0,05% se il controvalore mediano è almeno 10 milioni, 0,15% sotto; XBI e SPY 0,02%; tassa SEC sulle vendite. Accanto: spese doppie.

## Versioni: 4
| Versione | N (sedute prima) | Titoli |
|---|---|---|
| **V0 fissata** | 30 | tutti |
| V1 | 60 | tutti |
| V2 | 10 | tutti |
| V3 | 30 | solo controvalore mediano sotto 20 milioni di $ |

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 50 date prese a caso lette sul documento: almeno 47 giuste (società, farmaco, data).
2. Conteggi per anno; quota senza simbolo o senza prezzo; società uscite comprese.
3. Nessuna entrata prima dell'ora di accettazione dell'annuncio; nessuna riga dal 2025.

## Esame e lettura, scritti prima
Sviluppo 2016-2024. `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)`.
La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. la parte aggiunta (titoli meno XBI, meno spese e debito) è positiva in almeno 6 anni su 9;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe; serie differenza);
4. con spese doppie batte ancora lo SPY;
5. tolte le 5 operazioni migliori la parte aggiunta resta positiva.
Si riporta accanto l'esame intero. V1-V3 non sostituiscono la V0.
**Rimescolati** (20 giri): stesse società e stesso numero di operazioni per anno, date di decisione finte (nessuna vera entro 90 giorni). La lettura 1-5 passa al massimo 1 volta su 20.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor.

## Stima (non misura)
+3 punti l'anno sopra lo SPY se l'effetto c'è (salita oltre XBI di circa il 3-4% a operazione, 60-70 operazioni l'anno al 3%, meno il debito); probabilità di passare **0,10**.
