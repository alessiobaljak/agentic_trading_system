# Metodo di una prova nuova (per chi la scrive e per chi la calcola)

Pagina senza risultati di nessuna strategia: la può leggere anche chi scrive le idee nuove. Sostituisce per loro la sezione 3 di `METODO.md`, che resta storia.

1. **La regola di pietra** (`research/VAULT.md`): ogni strategia è indipendente; vede prima il 2021-2024, poi, solo se passa esame e revisione, il 2025-2026 una volta sola, e solo dopo il paper.
2. **Regole scritte e committate prima del calcolo**, un file per prova, al massimo tre varianti fisse, tutte riportate. I numeri si scelgono con un perché, mai guardando i rendimenti; si possono contare i casi.
3. **Esame in vigore** dal 29 dicembre 2026 (`research/programma6/asticella.py`, `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`): netto positivo, ogni anno solare positivo, t robusto da 3 (Newey e West,
   4 settimane di ritardo), probabilità che non sia fortuna da 0,80, tutto sulla sola serie della strategia. Le altre prove non contano. I numeri «non ufficiali» che leggono serie di altre prove non si guardano e non si riportano.
4. **Nel risultato**, per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite per tipo, perdite peggiori, conto ai prezzi peggiori, i controlli scritti prima.
5. **Costi**: 0,02% con ordine limite, 0,05% a mercato, scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre, funding vero. Entrate e obiettivi a ordine limite dove si può; un ordine limite è riempito solo se il prezzo passa oltre il livello.
   **Copertura sotto il minimo di Binance** (30 dicembre 2026): se la vendita di Bitcoin che copre una posizione vale meno del minimo, **non si arrotonda in su**: la posizione si salta, o si apre senza copertura se le regole lo dicono, e si conta. Arrotondare fa crescere il lato venduto oltre il tetto.
   **Il 2018-2020 a pronti** (30 dicembre 2026): per le idee che usano solo prezzo e volume ci sono le candele giornaliere delle coppie in Bitcoin (274 monete, `trecentotrentaduesima_scarico.py`, pannello in `trecentotrentaduesima.py`). Le regole nuove di quel tipo prevedono **dall'inizio** lo stesso conto anche su quegli anni, come secondo
   controllo scritto prima. **Informa, non blocca** (il proprietario, 30 dicembre 2026 sera: «se una strategia passa 2021-2024 apri in auto, non chiudere»): il risultato si scrive accanto, ma chi passa l'esame e la revisione va nel 2025-2026 anche se negli anni vecchi perde.
   **Somma e composto** (30 dicembre 2026): l'esame in vigore resta com'è (somma delle settimane), ma nei controlli scritti a parte (2018-2020, periodo chiuso, confronto con le basi) «positivo» vuol dire **il conto composto**: con discese grandi la somma può essere positiva e il conto in perdita. Si riportano tutti e due.
   **Minimi di Binance** (30 dicembre 2026): quelli veri del file `risultati_ottantaseiesima/filtri_binance_2026-11-06.json` (parte «vero»: Bitcoin 50 USDT, Ether 20, le altre 5 o 20), con la quantità arrotondata in giù al passo; 100 USDT sul Bitcoin era il valore di prima. Nel 2018-2020 gli stessi.
   **I cinque giorni mancanti del 2022**: le prove nuove possono usare da subito il pannello con le candele vere riempite (`pannello_pieno.sviluppo()`), scrivendolo nelle regole.
6. **Verifica prima del calcolo**: strategy-researcher controlla che le regole si eseguano senza interpretare; le ambiguità si chiudono in fondo al file («Chiuso prima del calcolo») e si ricommittano.
7. Ogni prova promettente passa da un **revisore separato** prima di aprire il periodo chiuso.
