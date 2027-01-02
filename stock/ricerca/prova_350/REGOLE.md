# Prova 350: la notte con il modello, con più somma quando il VIX è alto (regole scritte prima del calcolo, 1° gennaio 2027)

Variante della strategia del paper «la notte con il modello» (prova 176, versione V2: l'**originale**). Entra, se mai, **accanto**: l'originale resta com'è.

## 1. Cosa cambia e perché
Stessi titoli, stesso modello, stessi orari. Cambia solo **quanto** si investe ogni notte: da 100% (come oggi) fino a 190% del conto, di più quando il VIX è alto.

* **Chi paga**: chi alla chiusura deve comprare o vendere in fretta. Quando la paura è alta, chi fornisce liquidità ha meno mezzi e si fa pagare di più (Nagel 2012, «Evaporating Liquidity», Review of Financial Studies 25: il guadagno delle strategie di ritorno cresce con il VIX; Brunnermeier e Pedersen 2009).
* **Perché potrebbe non funzionare**: anche le perdite crescono con la somma; le commissioni crescono in proporzione; lo studio misura il ritorno di pochi giorni, non la notte.
* La somma non scende mai sotto quella di oggi: la prova non toglie rischio, ne aggiunge nelle notti scelte.

**Doppioni controllati per nome** (`python3 -m research.src.registro --doppioni`): parenti 112 (altra strategia, solo con VIX alto), 178 (somma ridotta secondo l'oscillazione della strategia), 180 e 193 (leva fissa), 192 (notte accesa o spenta), 344 (dose sul VIX per lo SPY). La notte con più somma quando il VIX è alto non risulta calcolata.

**Cosa ho già visto**: dell'originale ho visto tutto, anno per anno, e di parenti il riassunto; **non è una scelta alla cieca**. Non ho visto i rendimenti delle singole notti messi accanto al VIX, né questa variante. I dettagli, con i numeri, sono in `../../miglioramenti/VISTO_350.md`.

## 2. Il VIX e la somma
* Dato: chiusura del VIX da `dati/p34_yahoo_VIX.csv` (2000 - 31/12/2024). Per la notte che parte la sera di g si usa **solo la chiusura del giorno di borsa prima (g−1)**, nota prima dell'ordine di chiusura. Se manca, vale l'ultima precedente.
* Le soglie si calcolano ogni sera con i soli dati fino a g−1.
* La somma è `m` volte quella di oggi (`m` = 1 vuol dire 50% comprato e 50% venduto).

| Versione | Somma della notte, `m` | |
|---|---|---|
| **V0** | VIX(g−1) diviso la mediana di tutte le chiusure dal 2000 a g−1, fra 1 e 1,9 | **fissata** |
| V1 | 1,9 se VIX(g−1) è sopra l'80° percentile di tutte le chiusure dal 2000 a g−1, altrimenti 1 | accanto |
| V2 | 1,5 se VIX(g−1) è sopra la mediana delle 252 sedute fino a g−1, altrimenti 1 | accanto |

Tre versioni, nessun'altra. Solo V0 decide; le altre non la sostituiscono. La V0 segue la forma dello studio (il premio cresce con il VIX, senza salti).

## 3. Il conto
10.000 $, **quote intere**, `dati/p176d/tavola.parquet` con la pulizia `prova_176/conto_finale.pulita`, notti con giorno prima del 31/12/2024. Codice nuovo in questa cartella, sullo stampo di `prova_348/conto.py`.

* **I titoli sono quelli dell'originale**, notte per notte: il filtro sul prezzo resta quello di oggi (`P1` × 1,01 al massimo 200 $). Cambiano solo le quote: parte intera di `m` × 200 / (`P1` × 1,01). Così non cambia quali titoli si scelgono.
* **Comprato più venduto al massimo 200% del conto** quando si apre: `m` non supera 1,9 e le quote si contano con il margine dell'1% sul prezzo delle 15:45. Si riporta il lordo massimo ai prezzi d'asta; se in una notte supera 200%, le quote di quella notte si riducono in proporzione (arrotondate per difetto) e si conta quante notti sono.
* Spese di `stock/README.md`, uguali per tutte le righe: 0 scarto nelle aste; commissione d'asta **0,0043 $ per azione per lato**; tassa SEC 20,60 $ per milione venduto; FINRA 0,000166 $ per azione venduta (al massimo 8,30 $ a ordine); prestito 3% l'anno sul venduto; **debito 6,75% l'anno su 360 giorni** sulla parte comprata oltre il conto (il ricavato dei corti non lo riduce).
* Contanti al rendimento del buono del Tesoro sulla quota `1 − m/2` del conto, mai sotto zero (con `m` = 1 è la metà, come l'originale).
* **Accanto**, per tutte le righe: lo stesso conto con 0,01% di scarto per lato in più.
* **Confronto a somma fissa**: per ogni versione, l'originale con `m` costante uguale alla media dell'`m` di quella versione sulle notti 2018-2024, stesso codice. Serve a separare la scelta del momento dalla sola leva. La media si conosce solo dopo: è un metro, non una strategia.
* Detto a parte: il piano di Alpaca che usa le aste chiede 30.000 $ di deposito; 10.000 $ è la base di tutte le strategie.

## 4. Parità, prima di ogni rendimento delle varianti
1. Con `m` = 1 e 0,01% di scarto il codice rifà la colonna `originale_G1` di `prova_258/risultati/serie.csv.gz`: stessi giorni, differenza massima 1e-8.
2. Con `m` = 1 senza scarto rifà la colonna `originale` di `prova_348/serie.csv.gz`, stessa tolleranza. È l'originale con cui si confronta.
3. Titoli di ogni versione e del confronto a somma fissa identici a quelli dell'originale, notte per notte.
4. Il VIX c'è per tutte le notti e la data usata precede sempre g.
Se una fallisce ci si ferma e si cerca il perché.

## 5. La lettura, scritta prima (tutte, sulla V0, 2018-2024, senza scarto in più)
1. **Contro lo SPY**: rende l'anno (composto) più dello SPY degli stessi giorni, con la discesa più grande non peggiore.
2. **Meglio dell'originale**: rende l'anno più dell'originale e il suo Sharpe, oltre i contanti, non è più basso.
3. **Meglio della sola leva**: rende l'anno più dell'originale a somma fissa uguale, con la discesa al massimo 1 punto peggiore, e le due probabilità almeno 0,80 (il suo Sharpe sopra quello del confronto; la serie differenza con lo sconto per 3 versioni).
4. **Battere lo SPY**: le due probabilità almeno 0,80, come in `stock/README.md` (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=` delle tre, `n_versioni=3`).
5. **Non solo due anni**: tolti il 2020 e il 2021, la V0 rende ancora più del suo confronto a somma fissa.
6. **Il momento rimescolato**: 1.000 scorrimenti circolari della serie di `m` (di almeno 60 notti, seme 350), che tengono la stessa somma media e gli stessi grappoli ma in notti sbagliate; al massimo 50 rendono quanto la V0 o di più.
7. **Esame intero** con `ricerca/giudizio.py`: **nessun anno in perdita** oltre gli interessi (guardato anche col guadagno composto), t robusto almeno 3, probabilità almeno 0,80.

Si riportano accanto, senza decidere: anno per anno, **mesi in guadagno su cento** (mesi con almeno 10 sedute; anche originale e SPY), discesa, notte peggiore, `m` medio per anno, quota di notti sopra 1, lordo medio e massimo, commissioni e interessi in dollari l'anno, la riga con 0,01% in più, i giorni efficaci contro i veri, la V1 e la V2.

## 6. Il periodo chiuso
Si apre solo se passano **tutte** le sette condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice, il 2025-2026. Cosa deve succedere: la V0 rende più dello SPY degli stessi giorni con discesa non peggiore, più dell'originale e più del confronto a somma fissa (con la media dell'`m` del 2025-2026). Solo allora va nel paper, accanto all'originale. Il 2025-2026 di questa famiglia è già stato guardato molte volte: non è una conferma pulita.

## 7. Quando è fallita
Manca una sola condizione. Niente ritocchi a soglie, tetto, finestre o forma della somma dopo il risultato.

## Nota della sessione (2 gennaio 2027, 16:08 UTC): la base nuova del proprietario, prima della revisione e prima di aprire il 2025-2026
Il proprietario, 2 gennaio 2027, in chat: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso di porta in paper demo [...] questa è la base di partenza» (`stock/VAULT.md`). Per questa prova vuol dire: nella condizione 7 bocciano gli anni **dal 2021** (il 2018 si scrive accanto); la condizione 3 (meglio della sola leva) era aggiunta da noi e da oggi informa, non ferma. La V0, com'è, va al revisore. Nessun numero e nessuna regola cambiano. Il 2025-2026 si apre una volta sola, solo V0, solo con il PASS: deve rendere più dello SPY degli stessi giorni con discesa non peggiore e chiudere in guadagno il 2025 e il 2026; il confronto con l'originale e con la somma fissa si riporta accanto. La decisione di rileggere è presa conoscendo i risultati del 2018-2024.
* **Apertura**: il revisore ha scritto PASS; il 2025-2026 si apre una volta sola, solo V0, stesso codice, dal 2/1/2025 all'ultimo giorno della tavola della 176 già in casa, con il criterio scritto qui sopra. Accanto: l'originale, la somma fissa con la media dell'`m` del periodo, la riga con 0,01% in più per lato, mese per mese.
