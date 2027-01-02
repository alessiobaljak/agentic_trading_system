# Paper a tavolino delle prove 60, 61, 35, 20, 50, 56, 13, 88, 96 e 116

**31 dicembre 2026, il proprietario: «Togli dal paper quelle che non battono SPY».** Tolte le dieci strategie che dal 2016 rendono meno dello SPY degli
stessi giorni con le spese vere (13, 20, 35, 50, 56, 60, 61, 88, 96, 116, in tutte le versioni): nessuna riga nuova dopo il 30/12/2026, quelle scritte
restano (`ordine.py`, `FERMATE`; in dashboard Archivio, «Spente da te»). Lo stesso giorno è stata spenta anche la 153, per la regola «nessun anno in perdita» (2018 e 2022). **In corso** («Ok solo queste 4», il proprietario, 31/12/2026): la 176 (`notte_t5.py`), il conto insieme 224
(`insieme.py`, che continua a calcolarsi da solo le undici strategie). Il secondo demo non cambia. Il testo sotto resta per le regole e lo storico.

Decisione del proprietario del 15 dicembre 2026: «60 e 61 paper». Qui si seguono in avanti, giorno per giorno, le due prove **solo con calcoli
e file**: nessun ordine, nessun conto, niente di `stock/servizio/`. Decisione del 17 dicembre 2026: «la 35 mi raccomando in paper»: si aggiunge
la prova 35 nella versione fissata in `stock/ricerca/CHIUSO_TUTTE.md`, «A IBS | QQQ | soglia=0.1 | uscita=t+2». Lo stesso giorno, con la regola di
promozione di `stock/STATO.md` (sezione «Promosse al paper» di `stock/ELENCO_PROVE.md`), entrano la **20** e la **50**, con lo SPY tenuto accanto;
poi, con la stessa regola, la **56** (versione V4 «DZ4 sopra 1 fuori»), dal 18/12/2026, e la **13** (la notte fra azioni, variante 1), dal
18/12/2026, con tre serie di costo. Ancora con la stessa regola (17 dicembre), dal 18/12/2026: la **88** (variante 3, l'IEF negli ultimi 3
giorni di borsa del mese) e la **96** (variante 4, SPY fuori quando la volatilità supera la soglia, senza modello). Promossa il 20 dicembre
2026: la **116** (versione V5 «quota dosata», il DIX e la GEX di SqueezeMetrics), dal 21/12/2026.

## Cosa segue
Diciassette linee, ognuna parte da **10.000 $** (nel file `valore` è un indice da 100; pagina e stato lo mostrano in dollari; controllo in `stock/test_base_10mila.py`). Anno per anno contro lo SPY: `CONFRONTO_SPY.md`.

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
| 13-notte | prova 13, variante 1: ogni sera 50 azioni lunghe e 50 corte in pari (0,5 + 0,5 del capitale) fra le 500 dell'universo, comprate e vendute all'asta di chiusura e chiuse all'asta d'apertura del giorno dopo; costi d'asta misurati nella prova | chiusura-apertura (la notte) |
| 13-notte+1pb | la stessa, con 1 punto base in più per lato (ogni asta, ogni titolo) | chiusura-apertura |
| 13-notte+2pb | la stessa, con 2 punti base in più per lato | chiusura-apertura |
| 153-SPY-IEF | prova 153, versione pratica consigliata dal revisore: SPY sempre al 100% del conto, più IEF al 95% a debito dalla chiusura di T−3 alla chiusura di T0 (ultima seduta del mese); interessi 6,75%/360 contati dal regolamento. Dal 23/12/2026 | chiusura-chiusura |
| 176-notte, 176-notte-1pb, 175-T5, 176-T5-medie, 175-176-meta | la notte fra azioni con il modello ad alberi (prova 176, versione V2, la principale è 176-notte): `notte_t5.py`, file suoi `notte_t5.csv` e `notte_t5_titoli.csv`, lettura in avanti `LETTURA_NOTTE.md`. Dal 24/12/2026 | asta di chiusura - asta d'apertura |
| 350-notte-paura | la notte con il modello con più somma quando il VIX è alto (prova 350, versione V0): `notte_350.py`, file suoi `notte_350_titoli.csv`, `notte_350.csv`, `paper_350.csv`. Dal 4/1/2027 (prima chiusura), accanto alla 176 | asta di chiusura - asta d'apertura; somma da 1 a 1,9 volte con il VIX della seduta prima; titoli fino a 198 $, quote intere, ogni spesa dentro, senza gli interessi sui contanti |
| 13-notte-L2 | la 13-notte a leva 2 (dal 22/12, richiesta del proprietario): lunghe 100% e corte 100% del conto, guadagni e costi per 2 (prova 118, gestione A) | chiusura-apertura |
| 88-IEF-fine-mese | prova 88, variante 3: IEF comprato alla chiusura di T−3 (3 giorni di borsa prima dell'ultimo del mese) e venduto alla chiusura di T0 (l'ultimo giorno di borsa del mese); contanti (DTB3) il resto del tempo | chiusura-chiusura, sul conto |
| 96-volatilità | prova 96, variante 4: l'ultimo giorno di borsa del mese, dopo la chiusura, SPY al 100% se la volatilità a 21 giorni dello SPY è sotto l'80° percentile dei 1.000 giorni prima, contanti (DTB3) se è sopra (il cambio solo se due giorni di fila dicono lo stesso); ordine all'apertura del giorno dopo | notte con il peso vecchio, giorno con il nuovo, sul conto |
| 116-DIX-GEX | prova 116, versione V5 «quota dosata»: SPY al 125% se la GEX non è sotto il suo 20° percentile e il DIX è sopra la sua mediana, al 50% se la GEX è sotto il 20° percentile, al 100% negli altri giorni (soglie dai 504 giorni di borsa prima); il dato del giorno t decide la quota dall'apertura di t+2; contanti (DTB3) sulla parte fuori, prestito 3% l'anno sulla parte oltre il 100% | notte con la quota vecchia, giorno con la nuova, sul conto |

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
  mancanti dello SPY. Una chiusura fuori programma (come il 9/1/2025) si vede solo quando avviene.
* **20, la prima finestra (correzione del 18/12/2026, revisione `stock/revisioni/2026-12-18-regole-paper-demo.md`, Alto 1)**: le finestre si
  contano su un calendario che parte dal **2/11/2026** (`CALENDARIO_20`; solo date del calendario pubblicato, nessun prezzo prima del 18/12),
  così la regola delle finestre che si sovrappongono (`prova_020/REGOLE.md` riga 48, `VERIFICA.md` riga 25) vede anche quella di Natale. Come
  la regola: **Natale tenuta (17/12/2026 → 4/1/2027), Capodanno saltata** (23/12 → 8/1, si sovrappone), poi 8/1 → 25/1/2027 (festa del 18/1).
  Nel 2016-2024 la regola ha fatto così 7 anni su 7. **Differenza dichiarata: un giorno sull'entrata.** La regola entra alla chiusura del
  17/12, ma il paper parte il 18/12 (decisione alla chiusura del 17/12, nessun rendimento prima del 18/12 per il periodo chiuso): una finestra
  già cominciata entra alla **prima chiusura possibile, il 18/12** (la riga del 18/12 compra alla chiusura: guadagno zero più il costo
  dell'acquisto; partenza `SPY=1.0000`) ed **esce alla chiusura del 4/1/2027, come la regola**. Il giorno perso è il rendimento dello SPY
  dalla chiusura del 17/12 a quella del 18/12. Prima della correzione il motore riceveva solo i giorni dal 18/12: Natale cominciava prima e si
  saltava, e il paper teneva Capodanno (23/12 → 8/1), una finestra che la regola non tiene mai. Il calendario dal 2/11 dà le stesse finestre di
  quello dal 2/1/2026 (test `test_vigilia_come_la_regola_di_continuo`); sul 2016-2024 il calendario parte dal primo giorno dei dati, come la
  prova: finestre e serie identiche (`python3 stock/revisioni/repro_regole_20.py`, `test_parita_prova20`). Prezzi = rapporti dell'AdjClose di Yahoo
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

## La prova 13 (dal 18/12/2026)
* Regole di `stock/ricerca/prova_013/REGOLE.md` e `VERIFICA.md`, variante 1 («1 C_posizioni», la versione aperta sul periodo chiuso in
  `prova_013/chiuso_2025_2026.py`): segnale della prova 6 variante 3, cioè per ogni azione la media dei rendimenti della notte
  (apertura di t / chiusura di t−1 − 1, prezzi aggiustati) sugli ultimi 252 giorni (almeno 227); alla chiusura di t, fra le azioni eleggibili
  (nell'universo del mese, chiusura ≥ 5 $, almeno 60 giorni di storia), le 50 con la media più alta lunghe e le 50 con la più bassa corte, peso
  0,01 ciascuna; entrata all'**asta di chiusura di t**, uscita all'**asta d'apertura di t+1**. Prezzi d'asta = Open e Close della barra
  giornaliera. Costi della prova: per gruppo (le 100 più scambiate / le altre) e per asta, dalla parte A (`risultati/costi_asta.csv`), più la
  tassa SEC (0,00206% sulle vendite) e il prestito dei corti (3% l'anno sul peso corto 0,5, per giorno di calendario).
* **13-notte-L2** (richiesta del proprietario del 22/12/2026, «aggiungi anche la 13 a leva 2, solo calcolata»): rendimento netto della 13-notte per 2, costi
  compresi; nessun interesse sul debito, perché le lunghe non superano il conto; leva 2 è il massimo di Alpaca di notte. Parte dal 18/12/2026 come la
  13-notte, per confrontarle dallo stesso giorno: le righe fino al 22/12 sono state calcolate il 22/12, già sapendo che la prima notte era in perdita. Come
  la 13-notte non conta gli interessi sui contanti.
* **Tre serie accanto**, perché il revisore ha indicato il costo come il punto debole: **13-notte** (costi misurati della prova), **13-notte+1pb**
  (+1 punto base per lato), **13-notte+2pb** (+2 punti base). Ogni punto base per lato pesa 0,02% a notte (100 titoli × 0,01 × 2 aste), circa
  5% l'anno. Il lordo è lo stesso per le tre.
* Prima decisione e primo ordine alla **chiusura di venerdì 18/12/2026** (partenza 100); prima riga di rendimento lunedì 21/12 (la notte dal
  18 al 21). La riga del giorno t è la notte che finisce all'apertura di t; si scrive quando t è chiuso.
* Importate senza modifiche `prepara` della prova 6 (`carica` solo nel test di parità) e `serie_notte`, `tassi_da_costi`, `posizioni_di` della prova 13. Le decisioni
  prima del 18/12 non si prendono (eleggibili tolti): i giorni prima servono solo alle finestre del segnale e degli scambi.
* Dati: barre giornaliere aggiustate di Alpaca (`data.alpaca.markets`, feed sip; le chiavi le aggiunge il proxy) dei titoli dell'universo e
  dello SPY (il calendario), dal giugno 2025, in memoria. **Sì, servono le barre di 500 azioni ogni giorno**: circa 192 mila barre, una decina
  di richieste, circa 7 secondi. L'universo di ogni mese (le 500 azioni con più scambi in dollari nel mese prima, `dati_comuni.universo_mensile`)
  si calcola una volta sola dalle barre mensili di tutti i titoli (circa 10 mila simboli, un centinaio di richieste, meno di un minuto) e si
  aggiunge a `universo_13.csv` (solo simboli): quello di dicembre 2026 coincide con quello del periodo chiuso della prova (500 su 500).
* Letture mie (dichiarate): (a) un giorno si conta solo se ha le barre di almeno il 90% dei titoli che le avevano il giorno prima (altrimenti
  aspetta il giro dopo); un titolo senza apertura rende zero come nella prova. (b) L'elenco dei titoli è quello salvato dalla prova
  (`dati_comuni.elenco_titoli`, 12/12/2026): le società quotate dopo non entrano nell'universo. (c) Eleggibilità e gruppo usano la chiusura del
  giorno stesso, come la prova; dal vivo gli ordini all'asta di chiusura vanno mandati prima (circa le 15:50), con i dati di un momento prima.
* Parità (`test_paper_13.py`): sui dati di sviluppo del 2019-2020 le righe nette e lorde sono uguali a `prova_013/risultati/serie_1.csv` entro
  1e-10 (anche con i dati che cominciano solo un anno e mezzo prima, come nel paper).
* **Cosa il paper non misura**: il costo vero delle aste (il nostro ordine, lo scarto fra prezzo d'asta e mercato dei giorni del paper) e le
  esecuzioni mancate (ordini d'asta non eseguiti, titoli non prestabili per il corto). Il paper usa i costi stimati sul 2016-2024 e suppone
  tutte le esecuzioni al prezzo d'asta: solo un conto demo con ordini d'asta veri lo può dire.

## Le prove 88 e 96 (dal 18/12/2026)
* Versioni fissate in `stock/ricerca/prova_088/chiuso_2025_2026.py` (V3) e `stock/ricerca/prova_096/chiuso_2025_2026.py` (V4); regole in
  `REGOLE.md` e `VERIFICA.md` delle due cartelle. Funzioni importate senza modifiche: per la 88 `finestre`, `posizione`, `simula`, `LATO`, `SEC`;
  per la 96 `segnale_soglia`, `PESO`, `posizioni`, `aggiorna`, `serie_conto`, `COMM`, `SCARTO` (l'import di `prova_096` spegne gli avvisi di
  Python: qui lo si fa dentro `warnings.catch_warnings()`, così il resto non cambia). Qui solo la contabilità dal giorno di partenza.
* **Contanti dentro, come nelle prove**: le due serie sono «sul conto» (fuori dal fondo la linea rende il DTB3 del giorno di borsa prima /
  252, stessa formula di `stock/ricerca/contanti.py`, `contanti_88_96`), non zero come la 20, la 50 e la 56. Un giorno si scrive solo quando
  FRED ha pubblicato il DTB3 fino all'ultimo giorno feriale prima; finché manca, quel giorno e i seguenti aspettano il giro dopo.
* **88, quando decide e quando entra**: prima decisione alla chiusura di **venerdì 18/12/2026** (partenza 100, `IEF=0.0000`: quel giorno non è
  T−3). Il calendario è quello pubblicato della borsa (`FESTIVI`), quindi T0 e T−3 si sanno prima: compra all'**asta di chiusura di T−3**,
  vende all'**asta di chiusura di T0**; il costo (0,01% per lato, più la tassa SEC sulla vendita) sta nella riga del giorno dell'ordine; fuori
  dalla finestra i contanti. Prima riga di rendimento lunedì 21/12. **Dicembre 2026**: nella lettura del periodo chiuso (dati fino all'11/12)
  il mese non era finito e non era un evento; qui è la **prima finestra** (entrata alla chiusura del 28/12, uscita alla chiusura del 31/12),
  tutta dopo la partenza: nessun giorno contato due volte. Senza calendario futuro (solo nel test di parità) una finestra che finisce
  sull'ultimo giorno dei dati vale solo se quel giorno chiude il mese, come nella lettura del periodo chiuso.
* **96, quando decide e quando entra**: la prova decide l'ultimo giorno di borsa di ogni mese, dopo la chiusura. Lettura mia (dichiarata): come
  per le 60 e le 61, la **prima decisione è la chiusura del 18/12/2026** (partendo dai contanti, come la prova parte dai contanti il
  31/12/2015), poi l'ultimo giorno di borsa di ogni mese; ordine all'**apertura del giorno di borsa dopo** (lunedì 21/12 la prima); la notte
  rende con il peso vecchio, il giorno con il nuovo; costo 0,05% + scarto 0,01% sullo SPY solo quando il peso cambia. Servono 1.021 giorni di
  SPY prima della decisione: lo SPY per la 96 si scarica da Yahoo dal 2022, solo per la soglia, in memoria.
* **Dati usati prima che fossero noti**: nessuno trovato. 88: T0 e T−3 vengono dal calendario della borsa, pubblicato in anticipo (nella prova si
  leggono dalle righe dei dati, che sono gli stessi giorni); il tasso è quello del giorno prima. 96: il segnale usa la chiusura di T0 e l'ordine è
  all'apertura dopo; l'apertura corretta è Open × AdjClose / Close dello stesso giorno. Unico limite: i due ordini della 88 sono all'asta di
  chiusura con il prezzo di chiusura, come nella prova (dal vivo l'ordine va mandato qualche minuto prima, ma la decisione non dipende dal prezzo).
* Se Yahoo non dà l'IEF o lo SPY lungo, la 88 e la 96 saltano il giro (le altre linee no). Nessuna riga prima del 18/12/2026 (`_guardia_88_96`
  rifiuta una prima decisione prima del 18/12/2026 se i dati passano il 31/12/2024; `controlla_righe`).
* Parità (`test_paper_88_96.py`): sui dati di sviluppo (2016-2024), con la prima decisione al 31/12/2015, le righe nette sono uguali a
  `prova_088/risultati/rendimenti_giornalieri.csv` (colonna `V3_sul_conto`) e a `prova_096/risultati/rendimenti_giornalieri.csv` (colonna `V4`)
  entro 1e-10 (scarto massimo trovato 1e-16), le posizioni della 96 a `posizioni.csv`, i contanti a `contanti_giornalieri`. Poi, su dati finti:
  nessuna riga prima del 18/12, entrate a T−3 e uscite a T0, cambi della 96 solo all'apertura dopo una decisione, attesa del DTB3, idempotenza.

## La prova 116 (dal 21/12/2026)
* Versione fissata in `stock/ricerca/prova_116/chiuso_2025_2026.py` (V5); regole in `stock/ricerca/prova_116/REGOLE.md` (variante 5), revisione
  `stock/revisioni/2026-12-20-prova-116.md`. Funzioni **importate senza modifiche** da `prova_116/prova.py`: `segnali` (D50, G20 con le soglie dai
  504 valori **prima** del giorno t), `bersagli` (V5: 125% se non G20 e D50, 50% se G20, 100% altrimenti), `sul_calendario` (il segnale della riga
  t del file vale dall'apertura della riga t+2, `LAG` = 2), `simula` (il conto: ogni apertura si riporta alla quota, scarto 0,02% per lato, tassa
  SEC sulle vendite, contanti sulla parte fuori, prestito sulla parte oltre il 100%, margine e chiusura forzata). In `aggiorna.py` solo
  `quote_116` (le quote dei giorni del calendario) e `linea_116` (il conto dalla partenza), che chiamano quelle funzioni.
* **Partenza lunedì 21/12/2026, valore 100**: il conto parte dai contanti e compra all'apertura del 21/12 con la quota decisa dal **DIX del
  17/12/2026** (t+2: 18/12 è t+1). La riga di partenza (valore 100, prima dell'apertura) e la prima riga di rendimento hanno la stessa data, il
  21/12; nessuna riga prima (`_guardia_116`: una partenza prima del 21/12/2026 solo sui dati di sviluppo; `controlla_righe`). Il paper scrive
  solo giorni chiusi: il 20/12 (domenica) lo stato dice «in attesa della prima chiusura» con la quota del 21/12 già decisa.
* **Costo del prestito**: resta quello della prova, stesso codice: **3% l'anno** (`P116.PRESTITO`, su 252 giorni di borsa) sulla parte oltre il
  100% quando la quota è 125%. **Alpaca chiede il 6,75% l'anno** (conti normali, su 360 giorni e anche sul fine settimana): la revisione lo segna
  come Medio 1 (con il tasso di Alpaca lo Sharpe della V5 scende da 0,791 a 0,763 nel 2016-2024 e a 0,768 nel 2025-2026, sempre sopra lo SPY).
  Il paper quindi sovrastima un poco i giorni al 125%: circa (6,75% − 3%) × 0,25 / 252 ≈ 0,004% per giorno di borsa (0,94 punti l'anno se
  fosse sempre al 125%; un po' di più con il conto di Alpaca su 360 giorni di calendario).
* **Dati**: il file DIX di SqueezeMetrics (`https://squeezemetrics.com/monitor/static/DIX.csv`, gratuito; la riga del giorno t esce verso le 17:59
  di New York dello stesso giorno), tutto dal 2011, in memoria; se ha valori vuoti, date doppie o fuori ordine la 116 si ferma quel giro. Lo SPY
  è quello della prova: **barre giornaliere aggiustate di Alpaca** (`data.alpaca.markets`, `adjustment=all`, feed sip, le chiavi le aggiunge il
  proxy), non Yahoo, perché `REGOLE.md` («Prezzi: barre giornaliere di Alpaca aggiustate per i dividendi») non ne ammette altre; dal
  1/12/2026, in memoria. La barra del giorno si conta solo dalle 16:31 di New York (Alpaca gratuito non dà gli ultimi 15 minuti). Fonti nella
  tabella `FONTI` (`SPY_116` «Alpaca SPY», `DIX` «SqueezeMetrics DIX»): una giù ferma solo la 116.
* **Il DTB3 solo quando serve** (lettura mia, dichiarata): con la quota al 50% metà del conto è in contanti e rende il DTB3 del giorno prima (stessa
  formula di `contanti_giornalieri`, `contanti_88_96`); con la quota al 100% o al 125% i contanti sono zero e il tasso non entra nel conto (uguale
  al bit). Per questo il DTB3 non è nella tabella `FONTI` della 116: senza FRED (403 dal 19/12/2026) la 116 scrive i giorni al 100% e al 125% e si
  ferma al primo giorno al 50%, che aspetta FRED (lo stato lo dice); quando FRED torna il file continua uguale a un calcolo fatto tutto insieme.
* **Il calendario delle righe**: la prova conta t+2 sulle righe del file DIX. Dopo l'ultima riga del file i giorni di borsa del calendario
  pubblicato (`FESTIVI`) contano come righe ancora vuote, così un giorno chiuso la cui riga non è ancora uscita non sposta il conto; un giorno
  la cui riga che decide non c'è ancora aspetta il giro dopo (succede solo se SqueezeMetrics è in ritardo di due giorni). Fino all'ultima riga
  vale il file, come nella prova. Rischio dichiarato (REGOLE.md): SqueezeMetrics può rivedere i valori vecchi; una riga già scritta non cambia.
* Confronto nello stato: lo SPY del paper dalla chiusura del 18/12 (come la 88 e la 96).
* Controlli (`test_paper_116.py`): **parità** sui dati di sviluppo della prova (DIX salvato, SPY di Alpaca e DTB3 fino al 31/12/2024), partendo
  dal 4/1/2016 come la prova: le 2.264 righe nette uguali a `prova_116/risultati/rendimenti_giornalieri.csv` (colonna `V5`) entro 1e-12 e le quote
  a `posizioni.csv`; **coerenza col periodo chiuso**: con `quote_116` e il DIX scaricato dalla prova il 20/12/2026, le quote dei 488 giorni dal
  2/1/2025 all'11/12/2026 sono quelle della colonna `quota` di `prova_116/risultati/chiuso_2025_2026_serie_completa.csv` (tutte uguali, solo
  segnali, nessun rendimento; il periodo chiuso della 116 è aperto); poi, su dati finti: nessuna riga prima del 21/12, quota del giorno = riga del
  DIX di due giorni di borsa prima, attesa del DIX e del DTB3, idempotenza, controllo del file DIX.

## Il periodo chiuso (`stock/VAULT.md`)
Dal 1° gennaio 2025 i dati sono chiusi per il giudizio delle prove. Il paper legge i prezzi dal giugno 2025 **solo** per riempire le finestre
dei segnali (fino a 252 + 63 giorni) e calcolare le quote dalla decisione del 15/12/2026 in avanti. È **vietato** calcolare, stampare o salvare
un rendimento di strategia per una data prima del 16/12/2026 (prima del **18/12/2026** per la 35, il QQQ, la 20, la 50, la 56, la 13, la 88 e la 96;
prima del **21/12/2026** per la 116):
* `_guardia` in `aggiorna.py`: il motore rifiuta una partenza prima del 16/12/2026 se i dati passano il 31/12/2024 (le partenze vecchie sono
  ammesse solo sui dati di sviluppo, per il test di parità);
* `_guardia_35`: lo stesso per la 35 (decisione prima del 17/12/2026 solo sui dati di sviluppo); `_guardia_nuove`: lo stesso per la 20 e la 50;
  `_guardia_56`: lo stesso per la 56 (partenza prima del 18/12/2026 solo sui dati di sviluppo); `_guardia_13`: lo stesso per la 13;
  `_guardia_88_96`: lo stesso per la 88 e la 96; `_guardia_116`: lo stesso per la 116 (partenza prima del 21/12/2026 solo sui dati di sviluppo);
* `controlla_righe`: prima di scrivere, errore se una riga ha una data prima del 16/12/2026 (18/12/2026 per le linee 35-IBS-QQQ, QQQ, 20-vigilia, 50-VIX9D, 56-incertezza, le tre 13-notte, 88-IEF-fine-mese e 96-volatilità; 21/12/2026 per la 116-DIX-GEX);
* i prezzi scaricati non si salvano su disco (per la 13 si salva solo l'elenco dei simboli dell'universo, `universo_13.csv`);
* `test_paper_avanti.py`, `test_paper_35.py`, `test_paper_20_50.py`, `test_paper_56.py`, `test_paper_13.py`, `test_paper_88_96.py` e `test_paper_116.py` lo controllano.

## Come si lancia
```
python3 -m stock.paper.aggiorna                 # dalla cartella del repository, ogni giorno dopo la chiusura di New York
python3 -m pytest stock/paper -q                # i test
```
Rilanciabile quante volte si vuole: aggiunge in coda a `paper_60_61.csv` solo le righe dei giorni nuovi (`data, linea, tipo, quota, lordo,
costi, rendimento_netto, valore`; `tipo` è `partenza` o `giorno`; per le 61 `quota` è la posizione di ogni fondo, per la 35 `QQQ=1.0000` nei giorni in posizione e `QQQ=0.0000` negli altri, per la 20, la 50 e la 56 `SPY=1.0000` o `SPY=0.0000`, il peso sul
rendimento del giorno, e per la 56 nel giorno della decisione anche `|ordine=` con il peso nuovo; per la 13 `lunghi=50|corti=50`; per la 88 `IEF=1.0000` o `IEF=0.0000` e per la 96 `SPY=1.0000` o `SPY=0.0000` (il peso tenuto quel giorno; `lordo` = rendimento sul conto prima dei costi); nella partenza della 50 il peso deciso alla chiusura del 17/12) e riscrive
`STATO_PAPER.md` (una trentina di righe, mai tagliate; le due serie di costo in più della 13 stanno nella riga della 13-notte; le due 60, le due 61, la 88 e la 96 hanno l'ultima decisione su una riga a coppia: valori di oggi, rendimento da inizio, confronto con lo SPY sulla stessa base, ultima decisione).
Dati: Alpaca per la 13 (barre giornaliere e mensili delle azioni, SPY); Yahoo con l'agente «Mozilla/5.0» (SPY, TLT, GLD, DBC, UUP, QQQ, ^VIX, IEF, e lo SPY dal 2022 per la 96; prezzi aggiustati, e per il QQQ anche massimo e minimo); Cboe (VIX9D, VIX); FRED `DFF`, `DTB3` e `USEPUINDXD` (fredgraph.csv) **senza** quell'agente,
perché con quello il proxy dell'ambiente chiude la connessione verso FRED (visto il 15/12/2026).
**Fonti ferme (dal 19/12/2026, quando FRED ha cominciato a rispondere 403 a questa macchina e il giro si fermava tutto)**: ogni fonte si
scarica da sola e una che non risponde ferma solo le linee che la usano (tabella `FONTI` di `aggiorna.py`): quel giorno non scrivono righe,
lo stato lo dice in alto («Fonti in questo giro») e nella tabella («ferma»); le altre scrivono come sempre, e quando la fonte torna la linea
ferma recupera i giorni mancanti con gli stessi numeri (le righe già scritte non cambiano). Riserve, solo se FRED non risponde e solo se
danno gli stessi numeri di FRED: per `DFF` il tasso effettivo della New York Fed (`markets.newyorkfed.org`), confrontato a ogni uso con
le copie FRED salvate in `stock/ricerca/dati/` (il 19/12/2026 uguale su tutti i 3.939 giorni dal 1/3/2016 al 12/12/2026); se non coincide
non si usa e le 60 e 61 restano ferme. Per `USEPUINDXD` il file di `policyuncertainty.com` **non** si usa: negli ultimi 30 giorni non dà
gli stessi numeri di FRED (l'indice si rivede per circa un mese; per il 17/12 FRED 792,07, il file 644,28), e sono i giorni del segnale
della 56. Per `DTB3` nessuna riserva (i tassi del Tesoro non sono la stessa serie): 60, 88 e 96 restano ferme finché FRED non torna.
`test_paper_fonti.py` lo controlla.
Prima della chiusura del 15/12 il file ha solo l'intestazione e lo stato mostra quote **provvisorie** (non scritte); prima della chiusura del
17/12 lo stato mostra per la 35 solo l'IBS provvisorio e per la 20 e la 50 solo la prossima finestra e gli ultimi VIX9D e VIX (non scritti); prima della chiusura del 18/12 per la 56, la 13 e la 96 solo il
segnale provvisorio, per la 88 la prossima finestra (non scritti).
