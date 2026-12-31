# Prova 269: le azioni legate dagli stessi analisti

## Riepilogo
**Ferma al controllo del sostituto, prima di ogni rendimento. Non promettente: non calcolata.** La quota del peso dei legami fra società con le stesse prime due cifre del codice SIC è **38,0%**, sotto il 40% chiesto dalle regole. Nessun rendimento, né della strategia né dello SPY, è stato calcolato. Esame intero: **non calcolato**.

Attenzione: l'esito dipende da come si somma. Con il peso di tutti i mesi insieme (scritto in `AMBIGUITA.md`, punto 13, prima del numero) è 38,0%; con la media dei mesi a peso uguale sarebbe 45,0% (mediana 40,8%, 50 mesi su 105 sotto il 40%).

## La prova come è scritta, e scala di tempo
`REGOLE.md`: «la quota del peso dei legami fra società con le stesse prime due cifre del codice SIC (EDGAR; si prende il codice di oggi) deve essere almeno il 40% [...] Sotto il 40% il sostituto non riconosce gli analisti: la versione fissata non si calcola, lo si scrive e la prova finisce (non si ripiega su un'altra).» Decisione a fine mese, 2016-2024.

## I due controlli sui dati
| Anno | Coperti su 500 (media dei mesi) | Mese peggiore | Usciti dalla borsa nell'universo | di cui coperti | Titoli con 3 legati | Peso nello stesso settore |
|---|---|---|---|---|---|---|
| 2016 | 369 | 365 | 74 | 3 | 264 | 60,8% |
| 2017 | 373 | 361 | 67 | 3 | 194 | 67,1% |
| 2018 | 398 | 383 | 50 | 3 | 311 | 46,4% |
| 2019 | 409 | 401 | 43 | 3 | 296 | 49,3% |
| 2020 | 428 | 423 | 34 | 4 | 383 | 37,8% |
| 2021 | 431 | 416 | 27 | 4 | 367 | 37,1% |
| 2022 | 454 | 444 | 19 | 4 | 416 | 39,2% |
| 2023 | 468 | 462 | 11 | 2 | 450 | 32,9% |
| 2024 | 482 | 474 | 2 | 1 | 465 | 32,0% |

* Copertura: passa (350 richiesti). Titoli diversi nell'universo 1.215, con giudizi 929; società uscite dalla borsa 234, con giudizi **6**.
* Settori: 38,0% del peso (a caso sarebbe 5,1%); il codice SIC è noto per il 99,99% del peso. **Non passa.**

## Fonti dei giudizi
File FMP della prova 107 (13 titoli), FMP gratuito (4 titoli nuovi; 222 richieste, 217 «a pagamento», poi 429: **quota di oggi esaurita**), `yfinance` per il resto (chiesto con la sua sessione e un solo lasciapassare: Yahoo blocca chi ne chiede tanti). Nessuna spesa e nessuna registrazione. GOOGL, MSFT, NFLX e TSLA hanno da Yahoo un elenco troncato (circa 1.000 righe).

## Implementazione
`universo.py`, `cik.py`, `cik2.py`, `nomi_a_mano.py`, `finale.py` (i 500 di ogni mese), `giudizi.py` e `yahoo.py` (giudizi), `scarica.py` (barre mancanti da Alpaca, scaricate e non usate per alcun conto), `legami.py` (controlli). Non salvati in git. Dati in `stock/ricerca/dati/p269/` (71 MB). I file `conta_*.py` erano già nella cartella. Il conto e l'esame non sono stati scritti.

## Varianti provate
Zero calcolate su tre scritte: `varianti.csv`.

## Risultati, variante migliore, sensibilità
Nessuno: la tabella contro SPY e universo, i punti 1-5 della lettura, i 200 giri rimescolati, l'informazione sul rendimento proprio, il t coi giorni efficaci e gli anni composti **non esistono**.

## Anomalie e problemi
* **Alto**: i giudizi mancano quasi del tutto per le società uscite dalla borsa (6 su 234); il controllo di copertura passa lo stesso, quindi una prova su questo dato guarderebbe quasi solo sopravvissuti.
* **Alto**: l'esito del controllo sui settori dipende dal modo di sommare (38,0% contro 45,0%) e il legame si può leggere in un secondo modo, non calcolato (`AMBIGUITA.md`, punto 27).
* Medio: la soglia «almeno 2 giorni» con nomi di società di analisi (non di analisti) lega sempre più titoli di settori diversi negli anni recenti (da 61-67% a 32%).
* Medio: nomi delle società di analisi uniti con una tabella a mano (due fonti diverse).

## Cosa non è verificato
La storia di git delle regole (solo che il file non risulta modificato); che Yahoo non mescoli i giudizi di un simbolo riusato da un'altra società; le esclusioni di estere, fondi e classi titolo per titolo; il codice SIC di allora (si usa quello di oggi, come scritto).

## Varianti non previste che proporrei (non eseguite)
Nessuna da far girare ora. Una prova nuova, con numero suo e regole scritte prima, potrebbe legare i titoli solo per la stessa società di analisi in due date; non va usata per riaprire questa.

## Domande aperte
1. Il 40% sui settori va inteso sul peso di tutti i mesi insieme (38,0%, come ho scritto prima del numero) o sulla media dei mesi (45,0%)? Ho tenuto la prima.
2. Se si volesse il dato completo sulle società uscite, serve il piano a pagamento di FMP (prezzo non verificato): vale la spesa?

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-29).
