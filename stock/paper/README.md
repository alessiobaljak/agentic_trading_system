# Paper a tavolino delle prove 60, 61, 35, 20, 50 e 56

Decisione del proprietario del 15 dicembre 2026: «60 e 61 paper». Qui si seguono in avanti, giorno per giorno, le due prove **solo con calcoli
e file**: nessun ordine, nessun conto, niente di `stock/servizio/`. Decisione del 17 dicembre 2026: «la 35 mi raccomando in paper»: si aggiunge
la prova 35 nella versione fissata in `stock/ricerca/CHIUSO_TUTTE.md`, «A IBS | QQQ | soglia=0.1 | uscita=t+2». Lo stesso giorno, con la regola di
promozione di `stock/STATO.md` (sezione «Promosse al paper» di `stock/ELENCO_PROVE.md`), entrano la **20** e la **50**, con lo SPY tenuto accanto;
poi, con la stessa regola, la **56** (versione V4 «DZ4 sopra 1 fuori»), dal 18/12/2026.

## Cosa segue
Undici linee, ognuna parte da 100:

| Linea | Cosa | Base del rendimento |
|---|---|---|
| 60-V1 | prova 60, variante 1: volatilità su 21 giorni, obiettivo 15%, quota fra 0,25 e 1,5 | apertura-apertura |
| 60-V5 | prova 60, variante 5: 21 giorni, obiettivo 20%, quota fino a 2 | apertura-apertura |
| 61-V1 | prova 61, variante 1: SPY al 100% più la gamba di tendenza a 252 giorni su TLT, GLD, DBC, UUP (lunga e corta, r = 4%) | chiusura-chiusura |
| 61-V2 | prova 61, variante 2: come la 1 con 126 giorni | chiusura-chiusura |
| SPY | lo SPY tenuto, comprato all'apertura del 16/12 (confronto delle 61; per la 20 e la 50 dalla chiusura del 17/12) | chiusura-chiusura |
| SPY-apertura | lo SPY tenuto, da apertura ad apertura (confronto delle 60) | apertura-apertura |
| 35-IBS-QQQ | prova 35: se l'IBS del QQQ alla chiusura è sotto 0,10, comprato all'apertura del giorno dopo e venduto alla chiusura del secondo giorno; liquidità (zero) negli altri giorni | giorni in posizione |
| QQQ | il QQQ tenuto, comprato all'apertura del 18/12 (confronto della 35) | chiusura-chiusura |
| 20-vigilia | prova 20, «CAL \| vigilia di festa \| entrata −5 \| uscita +5 \| SPY \| lungo»: SPY comprato alla chiusura 5 giorni di borsa prima dell'ultimo giorno prima di una festa di borsa e venduto alla chiusura 5 giorni dopo; zero negli altri giorni | chiusura-chiusura |
| 50-VIX9D | prova 50, versione B3: SPY se alla chiusura il VIX9D non supera il VIX, fuori (zero) se lo supera; ordine alla chiusura del giorno dopo | chiusura-chiusura |
| 56-incertezza | prova 56, versione V4: ogni venerdì fuori dallo SPY (zero) per la settimana se l'indice dell'incertezza dai giornali è salito molto in 4 settimane (DZ4 sopra +1), altrimenti SPY al 100%; ordine alla chiusura del venerdì | chiusura-chiusura |

## Da quando e con quali regole
* Le quote di partenza si decidono alla **chiusura del 15/12/2026** e gli ordini vanno all'**apertura del 16/12/2026**, il primo giorno di
  borsa dopo la decisione. La prima quota si prende sempre (come la prima quota delle due prove).
* Poi le regole di `stock/ricerca/prova_060/REGOLE.md` e `prova_061/REGOLE.md`, con le letture delle loro `VERIFICA.md`:
  * **60**: si decide alla chiusura dell'ultimo giorno di borsa di ogni settimana, l'ordine va all'apertura del giorno dopo, banda 0,10.
    Costi: 0,01% per lato più la tassa SEC sulle vendite; la parte sopra 1 paga DFF + 1% l'anno, la parte sotto 1 rende DTB3; i tassi sono
    quelli del giorno di borsa prima, per ogni giorno di calendario. Il costo di scambio si conta nel giorno in cui la quota nuova comincia a
    rendere (la prima riga delle 60 è il 17/12).
  * **61**: si decide alla chiusura dell'ultimo giorno di borsa del mese, l'ordine va all'apertura del giorno dopo; una classe cambia solo se
    cambia il segno o di almeno 0,10; somma dei valori assoluti mai sopra 1,5. Costi: 0,05% per lato; il lungo paga DFF + 1%, il corto 0,3%
    l'anno (nessun interesse sul ricavato); lo SPY non si scambia.
* Le funzioni del segnale si **importano da `prova.py` senza modificarle** (`sigma`, `decisioni`, `quote` della 60; `fine_mese`,
  `bersagli`, `ordini`, `limita` della 61). In `aggiorna.py` c'è solo la contabilità giornaliera, scritta come `conto` della 60 e
  `simula` della 61 ma che comincia dal giorno di partenza. `test_paper_parita.py` controlla che, sui dati del 2016-2024, dia le stesse quote
  e gli stessi rendimenti netti di `prova.py` (tutte le 2.258 righe della 60 e le 4.238 della 61, uguali entro 1e-12).
* Letture mie (dichiarate): la decisione di partenza del 15/12 è un martedì, non una fine settimana o mese: è la decisione del proprietario;
  dopo, il calendario è quello delle prove. Le 61 partono da zero alla decisione del 15/12 (come la prova parte da zero) e il primo giorno
  lo SPY si compra all'apertura. Un giorno si conta solo quando è chiuso (dalle 16:15 di New York), quando tutti e cinque i fondi lo hanno e
  quando FRED ha pubblicato i tassi del giorno prima: così una riga scritta non cambia più.

## La prova 35 (dal 18/12/2026)
* Regole di `stock/ricerca/prova_035/REGOLE.md` e `VERIFICA.md`: IBS(t) = (chiusura − minimo)/(massimo − minimo) con i prezzi grezzi del
  giorno t; se IBS(t) < 0,10 comprato all'apertura di t+1 (prezzo aggiustato) e venduto alla chiusura di t+2; nessuna nuova entrata mentre si
  è dentro; capitale intero; 0,02% per lato (0,01% di commissione più 0,01% di scarto d'asta) su entrata e uscita.
* La decisione di partenza è la **chiusura del 17/12/2026**; il primo ordine possibile è all'**apertura del 18/12/2026** (prima riga, valore 100).
* La funzione del segnale e della contabilità è `simula_ibs` di `prova_035/prova.py`, **importata senza modifiche**; `linea_35` le dà solo i
  prezzi dalla chiusura del 17/12 in avanti (l'IBS usa solo la barra del giorno). Una sola aggiunta, per l'idempotenza: se l'uscita di
  un'operazione cade dopo l'ultimo giorno dei dati (la prova la chiuderebbe lì), il costo d'uscita si conta il giorno vero dell'uscita.
* Parità (`test_paper_35.py`): sul 2000-2024, partendo dal 3/1/2000 come la prova, le 6.288 righe nette sono uguali a
  `prova_035/risultati/serie_nette.csv.gz` entro 1e-12 (638 operazioni).
* Il QQQ non dipende dai tassi né dagli altri fondi: un suo giorno si conta appena è chiuso e ha la barra intera (apertura, massimo, minimo,
  chiusura).

## Le prove 20 e 50 (dal 18/12/2026)
* Decisione di partenza alla **chiusura del 17/12/2026**, primo ordine alla **chiusura del 18/12/2026** (le due prove entrano ed escono alla
  chiusura); il 18/12 entrambe partono da zero (prima riga di rendimento il 18/12: guadagno zero, più il costo dell'ordine di quella chiusura).
  Giudicate con i contanti tolti ogni giorno (tipo C0): fuori dallo SPY la linea vale zero, senza interessi. Confronto: lo SPY già nel paper,
  misurato dalla chiusura del 17/12 allo stesso giorno della linea.
* **20** (`stock/ricerca/prova_020/REGOLE.md`, `VERIFICA.md`): vigilia = ultimo giorno di borsa prima di un giorno feriale senza borsa;
  entrata alla chiusura di vigilia −5, uscita alla chiusura di vigilia +5 (giorni di borsa); una finestra che comincia prima della fine della
  precedente si salta, una che comincia il giorno della sua uscita si apre; peso 1; 0,02% per lato più la tassa SEC sulle vendite. Importate
  senza modifiche `calendari`, `eventi_fondi` e `simula_gambe` di `prova_020/prova.py` (con `simula` della prova 18). Lettura mia (dichiarata):
  nel paper le feste future vengono dal calendario pubblicato della borsa di New York (`FESTIVI` in `aggiorna.py`, fino al 31/12/2027: da
  allungare; il programma si ferma 45 giorni prima), perché la vigilia e l'entrata si conoscono in anticipo; la prova le leggeva dai giorni
  mancanti dello SPY. Una chiusura fuori programma (come il 9/1/2025) si vede solo quando avviene. Il motore riceve solo i giorni dal 18/12: la
  finestra di Natale (entrata il 17/12) comincia prima e si salta, come la prova salta le finestre prima del suo primo giorno; la prima è
  quella di Capodanno, **entrata alla chiusura del 23/12/2026, uscita alla chiusura dell'8/1/2027**. Prezzi = rapporti dell'AdjClose di Yahoo
  (i conti non cambiano se Yahoo riaggiusta i prezzi vecchi). Parità (`test_paper_20_50.py`): sullo SPY di Alpaca del 2016-2024 le 2.264 righe
  nette sono uguali a `prova_020/risultati/serie_nette.csv.gz` entro 1e-12 (73 finestre).
* **50** (`stock/ricerca/prova_050/REGOLE.md`, `VERIFICA.md`): segnale alla chiusura di t (VIX9D > VIX: fuori, altrimenti SPY), ordine alla
  chiusura di t+1, peso dal rendimento di t+2; 1,5 punti base per lato più la tassa SEC. Importate senza modifiche `su_calendario`, `segnale` e
  `simula_b` di `prova_050/prova.py`. Il costo dell'ordine di una chiusura si conta nella riga di quel giorno (come `simula_b`), quindi una riga
  si scrive solo quando c'è anche il segnale del giorno prima; il segnale di un giorno c'è solo quando il Cboe ha pubblicato i due indici fino
  a quel giorno. Dati: VIX9D e VIX dal Cboe (`cdn-api.cboe.com`, `VIX9D_History.csv`, `VIX_History.csv`), SPY da Yahoo. La prova usava il VIX di
  Yahoo: sul 2011-2024 il segnale con il VIX del Cboe è diverso in 5 giorni su 3.521 (VIX9D identico). Parità (`test_paper_20_50.py`): sui dati
  della prova le 3.519 righe nette sono uguali alla serie salvata entro 1e-12, tranne l'ultima (la prova a fine dati non paga l'ultimo ordine).

## La prova 56 (dal 18/12/2026)
* Regole di `stock/ricerca/prova_056/REGOLE.md` e `VERIFICA.md`, versione fissata in `chiuso_2025_2026.py` (variante 4, `V4_DZ4_sopra_1_fuori`):
  E5 = media dell'indice FRED USEPUINDXD sui 5 giorni di calendario fino al giorno prima della decisione; z = scarto di log E5 dalla media delle
  ultime 156 settimane, diviso la deviazione; DZ4 = z − z di 28 giorni prima; peso 0 se DZ4 > +1, altrimenti 1. Decisione l'ultimo giorno di borsa
  di ogni settimana (il venerdì, o il giorno aperto prima se è festa) con il dato fino al **giorno prima**; ordine all'asta di chiusura; il peso
  nuovo rende dal giorno di borsa dopo. Costi 0,01% per lato sulla variazione del peso (peso derivato w(1+R)/(1+wR)) più la tassa SEC sulle vendite.
* Prima decisione e primo ordine alla **chiusura di venerdì 18/12/2026** (partenza 100; la riga del 18/12 ha solo il costo di quell'ordine).
  Giudicata con i contanti tolti (tipo C0): fuori dallo SPY la linea vale zero. Confronto: lo SPY del paper dalla chiusura del 18/12.
* Importate senza modifiche `serie_e5`, `v5_vix`, `giorni_decisione`, `giorno_dati`, `segnali`, `eventi`, `rendimenti` di `prova_056/prova.py`
  (`INIZIO` e `FINE` del modulo si impostano solo durante la chiamata e si rimettono, come fa `chiuso_2025_2026.py`). Il VIX (Yahoo `^VIX`,
  chiusura) serve perché `eventi` calcola anche il segnale della variante 8 e si ferma se manca.
* Dati: indice con curl **senza** l'agente «Mozilla/5.0» (come `stock/ricerca/chiuso_gruppo_b.py`), dal 2023 solo per le finestre del segnale;
  VIX e SPY da Yahoo. Se l'indice o il VIX non arrivano, la 56 salta il giro (le altre linee no).
* Letture mie (dichiarate): (a) una decisione si scrive solo quando FRED ha pubblicato l'indice fino al giorno prima e il VIX c'è fino all'ultimo
  giorno di borsa prima; finché manca, quel giorno e i seguenti aspettano. Il 17/12/2026 alle 08 di New York l'ultimo valore pubblicato era del
  15/12: l'indice arriva con circa due giorni di ritardo, quindi il dato del giovedì di solito **non c'è ancora alla chiusura del venerdì**; la
  prova lo dava per noto (VERIFICA.md punto 12). Il paper segue la regola della prova e lo scrive quando arriva: è un vantaggio che dal vivo non si
  avrebbe, da misurare (per esempio con il dato fino al mercoledì). (b) Il peso deciso si salva nella riga del giorno della decisione
  (`quota` = `SPY=peso del giorno|ordine=peso nuovo`) e al rilancio resta quello: una revisione dell'indice da parte di FRED non cambia una
  decisione già presa. (c) Un giovedì prima di un venerdì di festa decide: lo si sa dal calendario pubblicato (`FESTIVI`).
* Parità (`test_paper_56.py`): sui dati salvati della prova (2016-2024) le righe nette sono uguali a `prova_056/risultati/rendimenti_giornalieri.csv`
  (colonna 4) entro 1e-12, e i pesi a `pesi_per_ordine.csv`.

## Il periodo chiuso (`stock/VAULT.md`)
Dal 1° gennaio 2025 i dati sono chiusi per il giudizio delle prove. Il paper legge i prezzi dal giugno 2025 **solo** per riempire le finestre
dei segnali (fino a 252 + 63 giorni) e calcolare le quote dalla decisione del 15/12/2026 in avanti. È **vietato** calcolare, stampare o salvare
un rendimento di strategia per una data prima del 16/12/2026 (prima del **18/12/2026** per la 35, il QQQ, la 20, la 50 e la 56):
* `_guardia` in `aggiorna.py`: il motore rifiuta una partenza prima del 16/12/2026 se i dati passano il 31/12/2024 (le partenze vecchie sono
  ammesse solo sui dati di sviluppo, per il test di parità);
* `_guardia_35`: lo stesso per la 35 (decisione prima del 17/12/2026 solo sui dati di sviluppo); `_guardia_nuove`: lo stesso per la 20 e la 50;
  `_guardia_56`: lo stesso per la 56 (partenza prima del 18/12/2026 solo sui dati di sviluppo);
* `controlla_righe`: prima di scrivere, errore se una riga ha una data prima del 16/12/2026 (18/12/2026 per le linee 35-IBS-QQQ, QQQ, 20-vigilia, 50-VIX9D e 56-incertezza);
* i prezzi scaricati non si salvano su disco;
* `test_paper_avanti.py`, `test_paper_35.py`, `test_paper_20_50.py` e `test_paper_56.py` lo controllano.

## Come si lancia
```
python3 -m stock.paper.aggiorna                 # dalla cartella del repository, ogni giorno dopo la chiusura di New York
python3 -m pytest stock/paper -q                # i test
```
Rilanciabile quante volte si vuole: aggiunge in coda a `paper_60_61.csv` solo le righe dei giorni nuovi (`data, linea, tipo, quota, lordo,
costi, rendimento_netto, valore`; `tipo` è `partenza` o `giorno`; per le 61 `quota` è la posizione di ogni fondo, per la 35 `QQQ=1.0000` nei giorni in posizione e `QQQ=0.0000` negli altri, per la 20, la 50 e la 56 `SPY=1.0000` o `SPY=0.0000`, il peso sul
rendimento del giorno, e per la 56 nel giorno della decisione anche `|ordine=` con il peso nuovo; nella partenza della 50 il peso deciso alla chiusura del 17/12) e riscrive
`STATO_PAPER.md` (al massimo 30 righe: valori di oggi, rendimento da inizio, confronto con lo SPY sulla stessa base, ultima decisione).
Dati: Yahoo con l'agente «Mozilla/5.0» (SPY, TLT, GLD, DBC, UUP, QQQ, ^VIX; prezzi aggiustati, e per il QQQ anche massimo e minimo); Cboe (VIX9D, VIX); FRED `DFF`, `DTB3` e `USEPUINDXD` (fredgraph.csv) **senza** quell'agente,
perché con quello il proxy dell'ambiente chiude la connessione verso FRED (visto il 15/12/2026).
Prima della chiusura del 15/12 il file ha solo l'intestazione e lo stato mostra quote **provvisorie** (non scritte); prima della chiusura del
17/12 lo stato mostra per la 35 solo l'IBS provvisorio e per la 20 e la 50 solo la prossima finestra e gli ultimi VIX9D e VIX (non scritti); prima della chiusura del 18/12 per la 56 solo il
segnale provvisorio (non scritto).
