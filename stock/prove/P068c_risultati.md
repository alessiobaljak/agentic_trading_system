# Prova 68c — risultati

Calcolato da `python -m stock.prove.p068c` il 2026-12-07 03:03 UTC con le regole di `P068c_video_su_spy_2026.md` (committate prima) e il calcolo delle prove 68 e 68b (`p068.py`, `p068b.py`). Il calendario, le barre al minuto e al giorno dello SPY (come scambiate, feed «sip») e le azioni societarie da Alpaca. **Il periodo del video è l'apertura del periodo chiuso solo per lo SPY, dal 1° ottobre 2025 all'11 settembre 2026, decisa dal proprietario il 7 dicembre 2026: si legge e non decide niente. Non c'è un esame, nessuna serie si salva.**

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

* **La regola è quella delle prove 68 e 68b** (`p068.AMBIGUITA`, ristampate più sotto): le candele da 3 minuti della seduta, la EMA a 9 continua, il VWAP della seduta su ohlc4, l'esecuzione all'apertura del minuto dopo, l'uscita sulla media, l'asta di chiusura, la variante B, le barre al minuto. **Non valgono** le scelte sul conto in proporzione (il 98% del conto), sui gruppi, sullo scarto di IWM, DIA e MS, sui contanti al tasso, sull'esame e sull'asticella: qui non c'è un esame, nessuna serie si salva, il DTB3 di FRED non si chiede (TradingView non paga i contanti).
* **Il conto a 500 quote fisse**: ogni operazione compra o vende allo scoperto **500 quote** ai prezzi d'esecuzione della prova 68; il netto è verso × 500 × (uscita − ingresso) meno i costi dei due ordini; il conto parte da **10'000 dollari** alla chiusura della seduta prima e somma i netti in dollari (niente interesse sui contanti, niente costo del prestito per lo scoperto, niente margine). Il conto si guarda **alla chiusura di ogni operazione**: se è a zero o sotto **si ferma lì**, nessun'altra operazione, e si scrive il giorno. Il valore resta quello vero, anche sotto zero (con un contratto fisso si può perdere più del conto): la perdita massima può passare il −100%; i rendimenti di ogni giorno (per lo Sharpe annuo) quel giorno sono −100% e poi 0, come la 68b. Dentro un'operazione la curva può scendere sotto zero senza fermare il conto: la regola somma il netto di ogni operazione.
* **I costi per ordine** (metà all'ingresso, metà all'uscita; i costi dell'ingresso contano già nella curva della perdita massima): il video 1,5 dollari di commissioni per ordine (3 a operazione); il future ES 2,25 dollari di commissioni e tasse e 6,25 dollari di slittamento (mezzo tick, 0,125 punti × 50) per ordine (17 a operazione); lo SPY `p068.costo` su 500 quote, cioè la metà dello scarto delle prove 1 e 2 (0,185 punti base) e lo slittamento di 0,5 punti base sul valore dell'ordine, più Interactive Brokers «fisso» (0,005 dollari per quota: 2,5 dollari per ordine). Il prezzo è sempre quello dello SPY, anche con i costi del future: lo SPY segue l'ES da vicino nella seduta regolare, non alla perfezione (dividendi, base): è la lettura delle regole («lo SPY, che segue il future»).
* **I periodi e i tagli** (`taglia_*` della 68b e `controlla_date` di qui): si apre solo lo SPY **dal 1° ottobre 2025 all'11 settembre 2026**; ogni altro giorno dal 1° gennaio 2025 al 30 settembre 2026 è vietato. Prima il 2016-2024 (solo dati dal 1° gennaio 2016 al 31 dicembre 2024), poi il periodo del video (il calendario, le barre al giorno e al minuto e le azioni societarie si chiedono solo dal 1° ottobre 2025 all'11 settembre 2026: le azioni societarie **senza i 120 giorni oltre la fine** che Alpaca aggiunge di serie, come la 68b), poi i giorni nuovi (dal 1° ottobre 2026). Ogni pezzo si taglia appena arriva; poi si controllano i giorni delle candele, delle operazioni, dei conti e del tenere: **un giorno vietato ferma il programma senza scrivere niente**. Alpaca filtra le azioni societarie sulla data di pagamento: un dividendo staccato prima del 1° ottobre 2025 e pagato dopo arriva lo stesso; è un importo, non un prezzo, e il taglio lo toglie appena arriva (non si usa). Come nelle prove 68 e 68b, le azioni societarie del 2016-2024 (se l'archivio della 68 manca) si chiedono fino a 120 giorni oltre la fine e si tengono solo gli stacchi fino al 31 dicembre 2024. Il calendario del periodo aperto deve andare dal 1° ottobre 2025 all'11 settembre 2026, quello dei giorni nuovi cominciare il 1° ottobre 2026.
* **La EMA**: nel periodo del video parte dalla **prima candela del 1° ottobre 2025** (prima è vietato) e le decisioni dal 10 novembre 2025: 28 sedute di riscaldamento, il peso della prima chiusura scende sotto l'1% dopo 21 candele. Nel 2016-2024 come la prova 68 (dalla prima candela del 2016, decisioni dal 1° febbraio 2016). Nei giorni nuovi dalla prima candela del 1° ottobre 2026, come la 68b (dal 12 al 30 settembre 2026 è vietato).
* **La parte dal 10 febbraio al 29 maggio 2026**: un conto nuovo da 10'000 dollari alla chiusura della seduta prima (il 9 febbraio), con le stesse operazioni del periodo del video in quei giorni (la EMA continua). I numeri del video sono di tutto il suo periodo: qui non si mettono accanto.
* **La tabella alla maniera del video** (`p068b.statistiche`, senza i contanti al tasso): un'operazione è **vincente se il netto della sua versione dei costi è sopra zero** (a zero non è né vincente né perdente, e rompe tutti e due i fili); guadagni / perdite è la somma dei netti positivi diviso quella dei negativi; il guadagno medio a operazione è il netto medio di tutte le operazioni; vincita media diviso perdita media in dollari; **il filo più lungo** è il numero più alto di operazioni di fila con il netto sopra zero (o sotto); i costi pagati sono le commissioni più lo scarto e lo slittamento. Lo Sharpe in due letture, come la 68b: alla TradingView (mesi, tasso 2%, non annuo) e annuo sui rendimenti di ogni giorno; la perdita massima anche dentro le operazioni (alla chiusura di ogni candela con la posizione aperta) e solo sulle operazioni chiuse.
* **Le letture senza costi**: il guadagno di un'operazione è verso × (uscita / ingresso − 1), come la prova 68; **i punti dell'indice** sono verso × (uscita − ingresso) × 10 (lo SPY vale circa un decimo dell'indice: il rapporto non è esatto); una vincita è un'operazione sopra zero; le operazioni per seduta e la quota delle sedute con almeno un'operazione sono sulle sedute del calendario del periodo; la fascia oraria è quella della prova 68 (l'esecuzione dell'ingresso); il mese è quello di calendario.
* **Il t a operazione**: due t della stessa media (il guadagno medio a operazione): quello semplice (le operazioni come indipendenti) e quello con **l'errore raggruppato per giorno** (le operazioni dello stesso giorno non sono indipendenti: la somma per giorno degli scarti dalla media, con la correzione G/(G−1)). Il «t sulla media di ogni giorno» delle prove 68 e 68b misura un'altra cosa (la media delle medie dei giorni: un giorno con un'operazione pesa come uno con dieci) e qui non si usa. La frase scritta prima («guadagna prima dei costi con un t di almeno 2 a operazione») si legge sul **periodo del video intero**, per ciascuna variante, con **la media sopra zero e il più piccolo dei due t almeno 2** (la lettura più prudente).
* **Tenere lo SPY**: le chiusure della barra al giorno con i dividendi (`p068.spy_rettificato`) su 10'000 dollari dalla chiusura della seduta prima (il periodo del video dal 7 novembre 2025, la parte dal 9 febbraio 2026); nei giorni nuovi dall'apertura del 1° ottobre, come la 68b (il 30 settembre è vietato). Nel periodo aperto si aspettano **3 stacchi** dello SPY (dicembre 2025, marzo e giugno 2026, pagati entro luglio). Se Alpaca ne dà meno **il programma non si ferma** (il tenere è una lettura accanto, non decide) e lo scrive accanto al tenere: ogni stacco mancante toglie circa lo 0,3% al tenere.
* **La leva che servirebbe** (solo un conto, solo sul periodo del video intero: il +200,1% è il suo): `p068b.leva_necessaria` sui guadagni senza costi di ogni operazione (verso × (uscita / ingresso − 1)): la leva è il valore della posizione diviso il conto, rimessa a ogni operazione. Accanto: la leva di un contratto all'inizio (500 quote al primo prezzo d'ingresso diviso 10'000) e quanti contratti fissi servirebbero per i +20'010 dollari del video senza costi (20'010 diviso il netto senza costi di un contratto).
* **Il 2016-2024 per anno**: le operazioni dal 1° febbraio 2016 (come la prova 68), le sedute del calendario dell'anno da quella data; i dollari per un contratto sono la somma di verso × 500 × (uscita − ingresso), senza conto (nessuna fermata a zero); con i costi del future meno 17 dollari per operazione. Nella stessa forma, sotto, il periodo del video, la parte e i giorni nuovi.
* **I dati completi**, come la 68b: ci si ferma senza scrivere niente se la barra al giorno o le candele dello SPY mancano in **più di 2 giorni** del calendario di un periodo (nel periodo del video su tutto il tratto aperto, dal 1° ottobre 2025); un archivio di minuti appena scaricato vuoto o con più di 2 giorni senza barre non si salva (`p068b.scarica_minuti`).
* **Gli archivi** hanno nomi propri (`p068c_1Day_video`, `azioni_p068c_video`, `p068c_1Min_video_<anno>` e per i giorni nuovi gli stessi con la data della fine), diversi da quelli di ogni altra prova (l'archivio della 68b per lo SPY copre giorni vietati qui); il 2016-2024 viene dagli archivi della prova 68 (`p068.giorno_vero`, `p068.minuti_veri`). Per questo lo scarico delle barre al giorno, delle azioni societarie e dei minuti per periodo è riscritto qui con questi nomi; `p068b.scarica_minuti` si usa com'è.
* **L'ultima seduta chiusa dei giorni nuovi**: come la 68b (`p068b.sedute_chiuse`: la chiusura almeno un'ora prima del calcolo).
* **La previsione scritta prima**, confrontata così: «450-650 operazioni» sono le operazioni della regola nel periodo del video; «25-35% di vincenti» e «fra −0,5 e +0,5 punti base» senza costi; «con i costi di un future perde» vuol dire il netto del conto con i costi del future sotto zero; «niente vicino al +200%» vuol dire il guadagno senza costi sotto il +100% (metà strada).

Quelle della prova 68 (valgono quelle sulla regola e sulle barre al minuto; non quelle sul conto, sui gruppi, sui contanti e sull'esame):

* **Il conto** (le regole dicono le parti, non come si tiene il conto): il simulatore delle prove 1 e 2 chiama la strategia a ogni barra e non ha l'asta di chiusura, quindi un **conto semplice in dollari** per gruppo. Alla chiusura di ogni giorno di borsa il valore del gruppo si divide in parti uguali (un quarto per gli indici, un decimo per le azioni; un titolo dell'elenco senza candele quel giorno tiene la sua parte in contanti); ogni parte è un conto a sé: a ogni ingresso compra (o vende allo scoperto) per il **98% del suo valore in quel momento** (i soldi della parte dopo le operazioni già chiuse nel giorno), in azioni frazionarie (dollari diviso il prezzo come scambiato), ed esce con tutte le azioni; alla chiusura le parti si sommano.
* **I costi di ogni ordine**: metà dello scarto del titolo e lo slittamento di 0,5 punti base sul valore dell'ordine, più le commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni **arrotondate per eccesso**; l'uscita le paga sulle stesse azioni dell'ingresso, al prezzo d'uscita. **Un'uscita e un ingresso nello stesso minuto** (la variante A all'incrocio contrario, la B al ritorno che chiude oltre la media) sono **due ordini**, ognuno con i suoi costi (la lettura più prudente: le regole dicono «prima si esce»). I costi doppi raddoppiano tutto (`Costi.raddoppiati`).
* **Lo scarto di IWM e DIA** è misurato «allo stesso modo» di SPY e QQQ (`stock/dati/scarica.py`, `misura_scarto`, le misure di `ESITO_CONTROLLI.md`): il primo giorno di borsa di ogni trimestre dal 2016 al 2024, tre finestre di 5 minuti alle 10:00, alle 12:30 e alle 15:30, una fotografia per minuto (l'ultima quotazione valida del minuto, `stock/dati/scarto.py`), la **mediana** di tutte le fotografie e **metà per lato**; con meno di 20 fotografie 1 punto base di metà scarto (le regole). Le azioni: le misure della prova 23 (META, se mancasse, quella di FB; un titolo senza misura avrebbe la più alta delle misure, e si direbbe).
* **Le candele da 3 minuti**: i minuti della seduta del calendario di Alpaca (apertura ≤ t < chiusura) a blocchi fissi dalle 9:30 (9:30-9:32, 9:33-9:35, …; 130 candele nei giorni interi, 70 nelle chiusure alle 13:00); un blocco senza minuti non c'è; nessun giorno si toglie per i minuti mancanti (la regola dice solo che il blocco vuoto non c'è). I minuti doppi tengono l'ultimo; quelli con un prezzo mancante o non positivo non contano.
* **La EMA a 9 e i frazionamenti**: la EMA è sulle chiusure delle candele, continua da un giorno all'altro; un frazionamento (dalle azioni societarie di Alpaca) **riscala la EMA** del rapporto il giorno dello stacco: è lo stesso che calcolarla sui prezzi corretti per i frazionamenti, come fa un grafico. I dividendi e le scissioni non si correggono (i grafici di solito non lo fanno). Parte dalla prima candela del 2016 del titolo (per un titolo quotato dopo, dalla sua prima candela); i giorni senza candele si saltano (la EMA riprende dall'ultima candela vista, come un grafico della sola seduta).
* **Il VWAP**: quello delle candele da 3 minuti del giorno fino a quella compresa, con (apertura + massimo + minimo + chiusura)/4; se il volume del giorno fino lì è zero il VWAP non c'è e quella candela non fa incroci. **L'incrocio** è stretto (EMA > VWAP per «sopra», EMA < VWAP per «sotto») e si confronta con la candela prima **dello stesso giorno** (dalla seconda candela del giorno).
* **Il minuto dopo**: ogni decisione alla chiusura di una candela si esegue all'apertura del primo minuto della seduta dopo la fine del suo blocco (se il minuto subito dopo manca, il primo che c'è). Se nella seduta non c'è più un minuto: un ingresso non si fa (si conta); un'uscita va all'asta di chiusura (si conta).
* **L'asta di chiusura**: la chiusura della barra al giorno di Alpaca (come scambiata), con i costi di ogni ordine; se la barra al giorno manca, la chiusura dell'ultimo minuto della seduta (si conta). L'ora dell'asta è la chiusura del calendario.
* **L'uscita sulla media**: la chiusura è **strettamente** dall'altra parte della EMA della stessa candela (la EMA che comprende quella chiusura, come sul grafico), dalla candela dopo quella del segnale d'ingresso. Nella variante A, se alla candela dell'incrocio contrario la chiusura non ha già passato la media, l'uscita si conta come «all'incrocio contrario»; un nuovo incrocio nella stessa direzione della posizione (possibile solo con EMA e VWAP uguali) non fa niente, salvo che la posizione esca nella stessa candela: allora si rientra.
* **La variante B**: il ritorno si cerca dalla candela **dopo** quella dell'incrocio, nello **stesso giorno** (il regime è quello del VWAP della seduta: l'attesa finisce con la giornata); il minimo (o il massimo) si confronta con la EMA della stessa candela; un incrocio in una candela (contrario o no) chiude l'attesa di prima e ne apre una nuova da quell'incrocio, e quella candela non è un ritorno. Se al ritorno si è già nella stessa direzione la posizione resta com'è e l'ingresso dell'incrocio è consumato; un ritorno all'ultima candela o senza il minuto dopo consuma l'ingresso senza farlo.
* **Da quando**: gli indici decidono dal 1° febbraio 2016; **le azioni dal 2 maggio 2016**, il primo giorno di borsa del primo mese dell'elenco delle 10 di allora (`dieci_di_allora.csv` comincia dal maggio 2016). Ogni conto è in contanti (100'000 dollari) alla chiusura del giorno di borsa prima. Le chiusure anticipate entrano (70 candele).
* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-67): ogni giorno il DTB3 del giorno prima /360 per i giorni di calendario dalla chiusura prima, sulla **parte del periodo senza posizione**: per ogni parte 1 − (minuti con una posizione aperta, dall'esecuzione dell'ingresso a quella dell'uscita) / (1440 × giorni di calendario), la media delle parti; una parte con una posizione aperta non rende niente in quei minuti (anche il 2% che resta e i soldi della vendita allo scoperto: la lettura più prudente). Si somma ai rendimenti come `p058.con_i_contanti`.
* **Oltre i contanti** (come le prove 59-67, con le loro funzioni): ogni Sharpe, il t, l'asticella e i trimestri sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. **L'asticella** usa le serie salvate prima del lancio (senza le `P068_` di un lancio di prima) più le 8 della prova. **Tenere lo SPY**: le chiusure della barra al giorno di Alpaca con i dividendi (`integrazioni.azioni_complete`, come la prova 1), sugli stessi giorni. **I trimestri**: le finestre di `METODO.md` dal 2016 (`p054.trimestri`). La soglia dello Sharpe corretto è 0,80.
* **Le barre al minuto**: per ogni titolo e anno l'archivio delle prove 1, 2, 17 e 23 (`1Min_raw`, feed «sip», come scambiate) se ha i minuti di almeno il 90% dei giorni con la barra al giorno del titolo in quell'anno; altrimenti l'anno si scarica da Alpaca (feed «sip», come scambiato, si tiene solo la seduta) in un archivio a parte. Si chiedono fino al 31 dicembre 2024: il periodo chiuso non si scarica.
* **Le letture**: il guadagno di un'operazione prima dei costi è verso × (prezzo d'uscita / prezzo d'ingresso − 1); il t è sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti); la fascia oraria è quella dell'esecuzione dell'ingresso (prima ora: entro 60 minuti dall'apertura; ultima ora: negli ultimi 60 minuti prima della chiusura del calendario, anche nelle chiusure alle 13:00; metà giornata: il resto); le operazioni di un titolo contano nel gruppo solo nei giorni in cui il titolo è nel gruppo.

## In breve: il video, la previsione scritta prima e la regola mostrata (il periodo del video)

| | Il video | La previsione scritta prima | Variante A | Variante B |
|---|---|---|---|---|
| Operazioni | 174 | 450-650 | 615 (dentro) | 488 (dentro) |
| Vincenti, senza costi | 55,8% (dopo i costi del video) | 25-35% | 33.8% (dentro) | 31.4% (dentro) |
| Punti base medi a operazione, senza costi | circa +3 | fra −0,5 e +0,5 | +0.10 (dentro; t 0.15 / 0.14) | +0.12 (dentro; t 0.20 / 0.20) |
| Guadagno con i costi di un future ES (conto da 10'000) | — | perde | -100.1% (perde) | -100.8% (perde) |
| Guadagno senza costi (conto da 10'000) | +200,1% (con i costi del video) | niente vicino al +200% | +19.0% (lontano) | +20.2% (lontano) |
| Guadagno con i costi del video | +200,1% | — | +0.5% | +5.5% |
| Operazioni per seduta; sedute con un'operazione | circa 0,83; circa 37% | 2-3, tutti i giorni (la prova 68) | 2.93; 89.5% | 2.32; 89.0% |
| Vincita / perdita media in punti dell'indice, senza costi | 7,6 / 4,4 | — | 11.06 / 5.56 | 9.02 / 4.02 |

## I dati

* **Il 2016-2024**: 2264 giorni di borsa dal 2016-01-04 al 2024-12-31 (18 chiusure anticipate), decisioni dal 2016-02-01; lo SPY con candele in 2264 giorni (7 con blocchi senza minuti), 293212 candele; i minuti: archivio delle prove 1-23 9 anni; frazionamenti nessuno.
* **Il periodo del video**: 210 sedute dal 2025-11-10 al 2026-09-11 (in contanti alla chiusura del 2025-11-07); la EMA dalle candele del 2025-10-01 (238 sedute aperte in tutto); lo SPY con candele in 210 sedute del periodo (0 con blocchi senza minuti); frazionamenti nessuno. La parte: 76 sedute dal 2026-02-10 al 2026-05-29 (in contanti alla chiusura del 2026-02-09).
* **I dividendi dello SPY nel periodo aperto**: 3 stacchi su 3 attesi.
* **I giorni nuovi**: 46 sedute dal 2026-10-01 al 2026-12-04 (l'ultima seduta chiusa prima del calcolo, 2026-12-07 03:02 UTC); lo SPY con candele in 46 giorni (0 con blocchi senza minuti); la EMA dalla prima candela del 1° ottobre.
* **I costi dello SPY** (metà per lato): scarto 0.185 punti base (le prove 1 e 2), slittamento 0.5 punti base, commissioni di Interactive Brokers «fisso» su 500 quote.
* **I tagli controllati**: il 2016-2024 dal 1° gennaio 2016 al 31 dicembre 2024; il periodo del video dal 1° ottobre 2025 (solo la EMA fino al 7 novembre) all'11 settembre 2026; i giorni nuovi dal 1° ottobre 2026; nessun giorno vietato (dal 1° gennaio al 30 settembre 2025 e dal 12 al 30 settembre 2026) in candele, operazioni, conti e tenere.

## Il periodo del video (2025-11-10 - 2026-09-11), da leggere

Un conto da **10'000 dollari** con **500 quote SPY fisse** a operazione (un contratto ES), le quattro versioni dei costi una accanto all'altra; i numeri del video dalle sue immagini. Il tenere lo SPY sugli stessi giorni, con i dividendi.

### La variante A (all'incrocio)

| | Il video | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|---|
| Guadagno | +200.1% | +19.0% | +0.5% | -100.1% | -101.8% | +14.9% |
| Netto (dollari, conto di 10'000) | +20,010 | +1,898 | +53 | -10,011 | -10,178 | +1,485 |
| Operazioni | 174 | 615 | 615 | 461 | 176 | — |
| Vincenti (netto sopra zero) | 55.8% | 33.8% | 33.8% | 33.0% | 30.1% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 1.80 (non dice come) | 0.19 | 0.16 | -0.21 | -0.32 | 0.29 |
| Sharpe annuo sui rendimenti di ogni giorno | 1.80 (non dice come) | 0.88 | 0.86 | -0.19 | -1.93 | 1.33 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -22.2% | -88.6% | -95.3% | -100.0% | -100.9% | -8.9% |
| Perdita massima sulle operazioni chiuse | — | -87.9% | -95.1% | -100.1% | -100.9% | — |
| Guadagni / perdite | 2.17 | 1.02 | 1.00 | 0.90 | 0.74 | — |
| Guadagno medio a operazione (dollari) | +115 | +3 | +0 | -22 | -58 | — |
| Vincita media / perdita media (dollari) | 382 / 221 | 553 / 278 | 550 / 281 | 570 / 313 | 551 / 320 | — |
| Vincita media diviso perdita media | 1.73 | 1.99 | 1.96 | 1.82 | 1.72 | — |
| Il filo più lungo di vincite / di perdite | 5 / 4 | 6 / 14 | 6 / 14 | 6 / 14 | 5 / 18 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 522 / — | 0 / 0 | 1,845 / 0 | 2,074 / 5,762 | 880 / 8,244 | — |
| Il conto si ferma (a zero o sotto) | — | no | no | 2026-07-10 | 2026-02-10 | — |

Senza costi (letture della regola, non del conto):

* **Operazioni per seduta**: 2.93 su 210 sedute (video: circa 0,83); **sedute con almeno un'operazione** 89.5% (video: circa 37%); nelle sedute con operazioni 3.3 per seduta (video: circa 2,2).
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 11.06 / 5.56 (video: 7,6 / 4,4).
* **Il guadagno medio a operazione**: **+0.10 punti base (t per operazione 0.15, raggruppato per giorno 0.14)**; vincenti 33.8% su 615; mediana -3.09 punti base; un contratto +1,898 dollari (video: circa +3 punti base a operazione).
* **Comprate contro vendute**: comprate 314, -0.32 punti base (t per operazione -0.37, raggruppato per giorno -0.37), vincenti 31.8%; vendute 301, +0.55 punti base (t per operazione 0.47, raggruppato per giorno 0.46), vincenti 35.9%.
* **Per ora del giorno** (all'ingresso): prima ora 180, -0.59 pb (t -0.46 / -0.43); metà giornata 362, +0.37 pb (t 0.37 / 0.36); ultima ora 73, +0.51 pb (t 0.30 / 0.33).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2025-11 +6.51 pb (36; +7,841 $), 2025-12 -0.68 pb (63; -1,443 $), 2026-01 -2.31 pb (66; -5,292 $), 2026-02 +1.91 pb (37; +2,458 $), 2026-03 -1.24 pb (63; -2,561 $), 2026-04 +2.54 pb (64; +5,687 $), 2026-05 -0.27 pb (61; -662 $), 2026-06 -3.32 pb (55; -6,740 $), 2026-07 -0.44 pb (62; -1,079 $), 2026-08 +1.08 pb (75; +3,098 $), 2026-09 +0.45 pb (33; +591 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 593 / 3 / 19.

### La variante B (al primo ritorno dopo l'incrocio)

| | Il video | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|---|
| Guadagno | +200.1% | +20.2% | +5.5% | -100.8% | -101.3% | +14.9% |
| Netto (dollari, conto di 10'000) | +20,010 | +2,016 | +552 | -10,077 | -10,129 | +1,485 |
| Operazioni | 174 | 488 | 488 | 204 | 131 | — |
| Vincenti (netto sopra zero) | 55.8% | 31.4% | 31.1% | 27.9% | 23.7% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 1.80 (non dice come) | 0.17 | 0.14 | -0.36 | -0.50 | 0.29 |
| Sharpe annuo sui rendimenti di ogni giorno | 1.80 (non dice come) | 0.82 | 0.78 | -0.93 | -2.34 | 1.33 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -22.2% | -74.7% | -79.0% | -100.6% | -101.1% | -8.9% |
| Perdita massima sulle operazioni chiuse | — | -74.1% | -78.5% | -100.6% | -101.2% | — |
| Guadagni / perdite | 2.17 | 1.03 | 1.01 | 0.70 | 0.56 | — |
| Guadagno medio a operazione (dollari) | +115 | +4 | +1 | -49 | -77 | — |
| Vincita media / perdita media (dollari) | 382 / 221 | 451 / 201 | 451 / 202 | 407 / 226 | 416 / 230 | — |
| Vincita media diviso perdita media | 1.73 | 2.24 | 2.23 | 1.80 | 1.81 | — |
| Il filo più lungo di vincite / di perdite | 5 / 4 | 4 / 10 | 4 / 10 | 4 / 12 | 3 / 12 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 522 / — | 0 / 0 | 1,464 / 0 | 918 / 2,550 | 655 / 6,132 | — |
| Il conto si ferma (a zero o sotto) | — | no | no | 2026-03-30 | 2026-02-06 | — |

Senza costi (letture della regola, non del conto):

* **Operazioni per seduta**: 2.32 su 210 sedute (video: circa 0,83); **sedute con almeno un'operazione** 89.0% (video: circa 37%); nelle sedute con operazioni 2.6 per seduta (video: circa 2,2).
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 9.02 / 4.02 (video: 7,6 / 4,4).
* **Il guadagno medio a operazione**: **+0.12 punti base (t per operazione 0.20, raggruppato per giorno 0.20)**; vincenti 31.4% su 488; mediana -2.48 punti base; un contratto +2,016 dollari (video: circa +3 punti base a operazione).
* **Comprate contro vendute**: comprate 249, +0.32 punti base (t per operazione 0.38, raggruppato per giorno 0.38), vincenti 30.1%; vendute 239, -0.09 punti base (t per operazione -0.10, raggruppato per giorno -0.10), vincenti 32.6%.
* **Per ora del giorno** (all'ingresso): prima ora 101, +0.44 pb (t 0.25 / 0.24); metà giornata 332, +0.21 pb (t 0.30 / 0.31); ultima ora 55, -0.98 pb (t -0.92 / -0.94).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2025-11 +0.93 pb (28; +857 $), 2025-12 +0.85 pb (50; +1,457 $), 2026-01 -2.68 pb (46; -4,256 $), 2026-02 +0.85 pb (32; +958 $), 2026-03 -1.09 pb (52; -1,980 $), 2026-04 +2.57 pb (53; +4,708 $), 2026-05 +2.13 pb (45; +3,535 $), 2026-06 -1.07 pb (45; -1,821 $), 2026-07 -1.51 pb (49; -2,777 $), 2026-08 +1.09 pb (61; +2,543 $), 2026-09 -1.18 pb (27; -1,207 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 482 / 0 / 6.

### La leva che servirebbe per il +200,1% del video (solo un conto)

* **Variante A** (senza costi, con la posizione uguale al conto rimessa a ogni operazione: +0.5%; un contratto all'inizio vale circa 34 volte il conto, nel video circa 38): nessuna leva arriva al +200,1%: il massimo è +1.1% con una leva di 3.4; con contratti fissi ne servirebbero 10.5 per i +20'010 dollari del video (un contratto senza costi +1,898 dollari).
* **Variante B** (senza costi, con la posizione uguale al conto rimessa a ogni operazione: +0.6%; un contratto all'inizio vale circa 34 volte il conto, nel video circa 38): nessuna leva arriva al +200,1%: il massimo è +2.1% con una leva di 7.0; con contratti fissi ne servirebbero 9.9 per i +20'010 dollari del video (un contratto senza costi +2,016 dollari).

## La parte dal 2026-02-10 al 2026-05-29 (le due date leggibili del video), da leggere

Un conto nuovo da 10'000 dollari (i numeri del video sono di tutto il suo periodo: qui non si mettono accanto).

### La variante A (all'incrocio)

| | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|
| Guadagno | +67.9% | +61.4% | +31.1% | -46.1% | +9.3% |
| Netto (dollari, conto di 10'000) | +6,786 | +6,138 | +3,114 | -4,607 | +931 |
| Operazioni | 216 | 216 | 216 | 216 | — |
| Vincenti (netto sopra zero) | 36.1% | 36.1% | 34.3% | 30.6% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 0.52 | 0.48 | 0.32 | -0.16 | 0.33 |
| Sharpe annuo sui rendimenti di ogni giorno | 1.90 | 1.80 | 1.31 | 0.07 | 2.20 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -55.2% | -56.4% | -62.1% | -79.4% | -8.7% |
| Perdita massima sulle operazioni chiuse | -51.7% | -53.0% | -59.5% | -77.5% | — |
| Guadagni / perdite | 1.17 | 1.15 | 1.07 | 0.90 | — |
| Guadagno medio a operazione (dollari) | +31 | +28 | +14 | -21 | — |
| Vincita media / perdita media (dollari) | 599 / 289 | 596 / 292 | 614 / 298 | 650 / 317 | — |
| Vincita media diviso perdita media | 2.07 | 2.04 | 2.06 | 2.05 | — |
| Il filo più lungo di vincite / di perdite | 6 / 9 | 6 / 9 | 6 / 9 | 5 / 12 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 0 / 0 | 648 / 0 | 972 / 2,700 | 1,080 / 10,313 | — |
| Il conto si ferma (a zero o sotto) | no | no | no | no | — |

* **Operazioni per seduta**: 2.84 su 76 sedute; **sedute con almeno un'operazione** 89.5%; nelle sedute con operazioni 3.2 per seduta.
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 11.98 / 5.79.
* **Il guadagno medio a operazione**: **+0.90 punti base (t per operazione 0.72, raggruppato per giorno 0.74)**; vincenti 36.1% su 216; mediana -3.54 punti base; un contratto +6,786 dollari.
* **Comprate contro vendute**: comprate 110, +0.78 punti base (t per operazione 0.43, raggruppato per giorno 0.46), vincenti 33.6%; vendute 106, +1.02 punti base (t per operazione 0.59, raggruppato per giorno 0.57), vincenti 38.7%.
* **Per ora del giorno** (all'ingresso): prima ora 59, +1.79 pb (t 0.66 / 0.60); metà giornata 127, +0.50 pb (t 0.32 / 0.35); ultima ora 30, +0.84 pb (t 0.29 / 0.34).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2026-02 +4.48 pb (28; +4,323 $), 2026-03 -1.24 pb (63; -2,561 $), 2026-04 +2.54 pb (64; +5,687 $), 2026-05 -0.27 pb (61; -662 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 205 / 2 / 9.

### La variante B (al primo ritorno dopo l'incrocio)

| | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|
| Guadagno | +86.2% | +81.0% | +56.5% | -5.8% | +9.3% |
| Netto (dollari, conto di 10'000) | +8,621 | +8,096 | +5,646 | -584 | +931 |
| Operazioni | 175 | 175 | 175 | 175 | — |
| Vincenti (netto sopra zero) | 34.3% | 34.3% | 33.7% | 31.4% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 0.74 | 0.70 | 0.52 | 0.08 | 0.33 |
| Sharpe annuo sui rendimenti di ogni giorno | 2.18 | 2.09 | 1.69 | 0.82 | 2.20 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -51.8% | -53.1% | -59.4% | -76.1% | -8.7% |
| Perdita massima sulle operazioni chiuse | -49.5% | -50.9% | -57.4% | -74.8% | — |
| Guadagni / perdite | 1.34 | 1.32 | 1.21 | 0.98 | — |
| Guadagno medio a operazione (dollari) | +49 | +46 | +32 | -3 | — |
| Vincita media / perdita media (dollari) | 562 / 220 | 559 / 221 | 554 / 233 | 558 / 260 | — |
| Vincita media diviso perdita media | 2.55 | 2.53 | 2.38 | 2.14 | — |
| Il filo più lungo di vincite / di perdite | 4 / 8 | 4 / 8 | 4 / 8 | 4 / 8 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 0 / 0 | 525 / 0 | 788 / 2,188 | 875 / 8,330 | — |
| Il conto si ferma (a zero o sotto) | no | no | no | no | — |

* **Operazioni per seduta**: 2.30 su 76 sedute; **sedute con almeno un'operazione** 89.5%; nelle sedute con operazioni 2.6 per seduta.
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 11.24 / 4.40.
* **Il guadagno medio a operazione**: **+1.39 punti base (t per operazione 1.12, raggruppato per giorno 1.16)**; vincenti 34.3% su 175; mediana -3.39 punti base; un contratto +8,621 dollari.
* **Comprate contro vendute**: comprate 91, +2.91 punti base (t per operazione 1.50, raggruppato per giorno 1.60), vincenti 35.2%; vendute 84, -0.25 punti base (t per operazione -0.17, raggruppato per giorno -0.16), vincenti 33.3%.
* **Per ora del giorno** (all'ingresso): prima ora 30, +5.22 pb (t 1.19 / 1.12); metà giornata 124, +0.73 pb (t 0.55 / 0.59); ultima ora 21, -0.18 pb (t -0.07 / -0.08).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2026-02 +2.73 pb (25; +2,358 $), 2026-03 -1.09 pb (52; -1,980 $), 2026-04 +2.57 pb (53; +4,708 $), 2026-05 +2.13 pb (45; +3,535 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 172 / 0 / 3.

## I giorni nuovi, da leggere

Dal 2026-10-01 al 2026-12-04, un conto da 10'000 dollari a 500 quote; la EMA dalla prima candela del 1° ottobre; il tenere dall'apertura del 1° ottobre.

### La variante A (all'incrocio)

| | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|
| Guadagno | +84.8% | +81.1% | +63.9% | +15.1% | -4.7% |
| Netto (dollari, conto di 10'000) | +8,478 | +8,109 | +6,387 | +1,513 | -475 |
| Operazioni | 123 | 123 | 123 | 123 | — |
| Vincenti (netto sopra zero) | 35.0% | 35.0% | 35.0% | 34.1% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | 0.68 | 0.66 | 0.56 | 0.23 | -1.42 |
| Sharpe annuo sui rendimenti di ogni giorno | 2.92 | 2.81 | 2.35 | 1.24 | -1.07 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -30.4% | -31.0% | -34.0% | -44.5% | -11.5% |
| Perdita massima sulle operazioni chiuse | -26.4% | -26.9% | -29.5% | -38.5% | — |
| Guadagni / perdite | 1.33 | 1.31 | 1.23 | 1.05 | — |
| Guadagno medio a operazione (dollari) | +69 | +66 | +52 | +12 | — |
| Vincita media / perdita media (dollari) | 798 / 323 | 795 / 326 | 781 / 340 | 760 / 375 | — |
| Vincita media diviso perdita media | 2.47 | 2.44 | 2.30 | 2.02 | — |
| Il filo più lungo di vincite / di perdite | 6 / 9 | 6 / 9 | 6 / 9 | 6 / 9 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 0 / 0 | 369 / 0 | 554 / 1,538 | 615 / 6,350 | — |
| Il conto si ferma (a zero o sotto) | no | no | no | no | — |

* **Operazioni per seduta**: 2.67 su 46 sedute; **sedute con almeno un'operazione** 93.5%; nelle sedute con operazioni 2.9 per seduta.
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 15.96 / 6.46.
* **Il guadagno medio a operazione**: **+1.84 punti base (t per operazione 0.84, raggruppato per giorno 0.87)**; vincenti 35.0% su 123; mediana -2.60 punti base; un contratto +8,478 dollari.
* **Comprate contro vendute**: comprate 63, +2.37 punti base (t per operazione 0.81, raggruppato per giorno 0.79), vincenti 41.3%; vendute 60, +1.29 punti base (t per operazione 0.39, raggruppato per giorno 0.37), vincenti 28.3%.
* **Per ora del giorno** (all'ingresso): prima ora 35, +6.94 pb (t 1.23 / 1.18); metà giornata 73, -0.06 pb (t -0.02 / -0.02); ultima ora 15, -0.81 pb (t -0.32 / -0.26).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2026-10 +1.51 pb (63; +3,662 $), 2026-11 +4.81 pb (48; +8,485 $), 2026-12 -8.30 pb (12; -3,669 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 118 / 0 / 5.

### La variante B (al primo ritorno dopo l'incrocio)

| | senza costi | costi del video | costi di un future ES | costi dello SPY | Tenere lo SPY |
|---|---|---|---|---|---|
| Guadagno | -44.7% | -47.8% | -62.1% | -112.1% | -4.7% |
| Netto (dollari, conto di 10'000) | -4,474 | -4,780 | -6,208 | -11,211 | -475 |
| Operazioni | 102 | 102 | 102 | 88 | — |
| Vincenti (netto sopra zero) | 29.4% | 29.4% | 28.4% | 25.0% | — |
| Sharpe alla TradingView (mesi, tasso 2%, non annuo) | -0.95 | -1.02 | -1.34 | -0.83 | -1.42 |
| Sharpe annuo sui rendimenti di ogni giorno | -1.02 | -1.09 | -1.31 | -4.12 | -1.07 |
| Perdita massima (anche dentro le operazioni; il tenere sulle chiusure) | -70.1% | -72.1% | -81.5% | -110.1% | -11.5% |
| Perdita massima sulle operazioni chiuse | -69.0% | -71.1% | -80.9% | -110.3% | — |
| Guadagni / perdite | 0.77 | 0.76 | 0.70 | 0.45 | — |
| Guadagno medio a operazione (dollari) | -44 | -47 | -61 | -127 | — |
| Vincita media / perdita media (dollari) | 504 / 276 | 501 / 275 | 504 / 285 | 424 / 311 | — |
| Vincita media diviso perdita media | 1.83 | 1.82 | 1.77 | 1.36 | — |
| Il filo più lungo di vincite / di perdite | 3 / 11 | 3 / 11 | 3 / 11 | 2 / 11 | — |
| Costi pagati: commissioni / scarto e slittamento (dollari) | 0 / 0 | 306 / 0 | 459 / 1,275 | 440 / 4,568 | — |
| Il conto si ferma (a zero o sotto) | no | no | no | 2026-11-25 | — |

* **Operazioni per seduta**: 2.22 su 46 sedute; **sedute con almeno un'operazione** 93.5%; nelle sedute con operazioni 2.4 per seduta.
* **Vincita media / perdita media in punti dell'indice** (lo SPY per 10): 10.08 / 5.52.
* **Il guadagno medio a operazione**: **-1.17 punti base (t per operazione -0.78, raggruppato per giorno -0.87)**; vincenti 29.4% su 102; mediana -2.84 punti base; un contratto -4,474 dollari.
* **Comprate contro vendute**: comprate 54, -0.20 punti base (t per operazione -0.09, raggruppato per giorno -0.08), vincenti 31.5%; vendute 48, -2.26 punti base (t per operazione -1.25, raggruppato per giorno -1.24), vincenti 27.1%.
* **Per ora del giorno** (all'ingresso): prima ora 8, -2.55 pb (t -0.92 / -0.92); metà giornata 83, -0.77 pb (t -0.44 / -0.54); ultima ora 11, -3.18 pb (t -0.95 / -0.93).
* **Per mese** (punti base, operazioni, dollari di un contratto): 2026-10 -0.13 pb (53; -248 $), 2026-11 -2.36 pb (40; -3,548 $), 2026-12 -2.02 pb (9; -679 $).
* **Le uscite**: sulla media / all'incrocio contrario / alla chiusura del giorno: 99 / 0 / 3.

## Il 2016-2024 per anno, con un contratto (da leggere: il periodo del video è diverso dal passato?)

Senza il conto da 10'000 (in nove anni un conto fisso si sarebbe fermato presto). Sotto, nella stessa forma, i periodi del 2025-2026.

### La variante A (all'incrocio)

| Anno | Sedute | Operazioni per seduta | Sedute con operazioni | Operazioni | Vincenti | Punti base medi (t per operazione; t raggruppato) | Dollari per un contratto, senza costi | Con i costi del future (17 a operazione) |
|---|---|---|---|---|---|---|---|---|
| 2016 | 233 | 3.10 | 94.4% | 723 | 30.3% | -0.56 (-1.14; -1.24) | -3,952 | -16,243 |
| 2017 | 251 | 3.09 | 92.8% | 775 | 31.4% | -0.46 (-1.68; -1.70) | -4,363 | -17,538 |
| 2018 | 251 | 3.13 | 92.8% | 785 | 33.8% | -0.32 (-0.47; -0.50) | -3,594 | -16,939 |
| 2019 | 252 | 3.25 | 90.9% | 818 | 32.4% | -0.60 (-1.42; -1.43) | -7,123 | -21,029 |
| 2020 | 253 | 2.96 | 92.9% | 750 | 36.8% | +0.63 (0.62; 0.65) | +7,568 | -5,182 |
| 2021 | 252 | 3.08 | 94.0% | 777 | 33.6% | +0.35 (0.65; 0.66) | +5,688 | -7,521 |
| 2022 | 251 | 2.97 | 92.0% | 746 | 34.2% | -0.24 (-0.26; -0.27) | -4,083 | -16,765 |
| 2023 | 250 | 3.03 | 90.8% | 758 | 34.0% | +0.17 (0.28; 0.28) | +3,372 | -9,514 |
| 2024 | 252 | 3.02 | 92.5% | 762 | 34.0% | +0.32 (0.48; 0.48) | +7,756 | -5,198 |
| **2016-2024 insieme** | 2245 | 3.07 | 92.6% | 6894 | 33.4% | -0.08 (-0.38; -0.39) | +1,268 | -115,930 |
| **Il periodo del video** (2025-11-10 - 2026-09-11) | 210 | 2.93 | 89.5% | 615 | 33.8% | +0.10 (0.15; 0.14) | +1,898 | -8,557 |
| La parte (2026-02-10 - 2026-05-29) | 76 | 2.84 | 89.5% | 216 | 36.1% | +0.90 (0.72; 0.74) | +6,786 | +3,114 |
| I giorni nuovi (2026-10-01 - 2026-12-04) | 46 | 2.67 | 93.5% | 123 | 35.0% | +1.84 (0.84; 0.87) | +8,478 | +6,387 |

### La variante B (al primo ritorno dopo l'incrocio)

| Anno | Sedute | Operazioni per seduta | Sedute con operazioni | Operazioni | Vincenti | Punti base medi (t per operazione; t raggruppato) | Dollari per un contratto, senza costi | Con i costi del future (17 a operazione) |
|---|---|---|---|---|---|---|---|---|
| 2016 | 233 | 2.55 | 94.4% | 593 | 30.0% | +0.12 (0.28; 0.29) | +942 | -9,139 |
| 2017 | 251 | 2.37 | 91.6% | 596 | 26.2% | -0.44 (-1.61; -1.70) | -3,243 | -13,375 |
| 2018 | 251 | 2.44 | 92.4% | 613 | 31.3% | -0.13 (-0.20; -0.19) | -968 | -11,389 |
| 2019 | 252 | 2.54 | 90.9% | 640 | 27.7% | -0.81 (-2.10; -2.11) | -7,314 | -18,194 |
| 2020 | 253 | 2.37 | 92.5% | 600 | 29.0% | -0.16 (-0.18; -0.19) | -985 | -11,185 |
| 2021 | 252 | 2.45 | 93.7% | 617 | 30.8% | +0.76 (1.33; 1.34) | +9,389 | -1,100 |
| 2022 | 251 | 2.48 | 91.2% | 623 | 28.1% | -0.66 (-0.75; -0.77) | -8,804 | -19,395 |
| 2023 | 250 | 2.40 | 89.6% | 599 | 29.4% | -0.19 (-0.33; -0.34) | -2,948 | -13,131 |
| 2024 | 252 | 2.37 | 91.7% | 598 | 31.8% | +0.71 (1.14; 1.16) | +12,310 | +2,144 |
| **2016-2024 insieme** | 2245 | 2.44 | 92.0% | 5479 | 29.3% | -0.09 (-0.46; -0.47) | -1,621 | -94,764 |
| **Il periodo del video** (2025-11-10 - 2026-09-11) | 210 | 2.32 | 89.0% | 488 | 31.4% | +0.12 (0.20; 0.20) | +2,016 | -6,280 |
| La parte (2026-02-10 - 2026-05-29) | 76 | 2.30 | 89.5% | 175 | 34.3% | +1.39 (1.12; 1.16) | +8,621 | +5,646 |
| I giorni nuovi (2026-10-01 - 2026-12-04) | 46 | 2.22 | 93.5% | 102 | 29.4% | -1.17 (-0.78; -0.87) | -4,474 | -6,208 |

## Cosa vuol dire (scritto prima)

* **Variante A**: nel periodo del video non guadagna prima dei costi con un t di almeno 2 (media +0.10 punti base su 615 operazioni, t per operazione 0.15, raggruppato per giorno 0.14): **i numeri del video non vengono dalle regole mostrate**. Lo strumento, il periodo e le impostazioni ora sono quelli del video.
* **Variante B**: nel periodo del video non guadagna prima dei costi con un t di almeno 2 (media +0.12 punti base su 488 operazioni, t per operazione 0.20, raggruppato per giorno 0.20): **i numeri del video non vengono dalle regole mostrate**. Lo strumento, il periodo e le impostazioni ora sono quelli del video.

In nessun caso la prova entra nella miscela o sul demo: non c'è un esame.

Nel conto: 3 prove (le varianti A e B sullo SPY con un contratto, più l'apertura del periodo chiuso).
