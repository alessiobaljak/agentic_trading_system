# Prova 71 — risultati

Calcolato da `python -m stock.prove.p071` il 2026-12-07 03:08 UTC con le regole di `P071_vwap_1_minuto.md` (committate prima) e le funzioni delle prove 68 e 68b. Il calendario, le barre al minuto e al giorno (come scambiate, feed «sip») e le azioni societarie da Alpaca (gli archivi della prova 68); DTB3 di FRED dal 1954-01-04 al 2026-12-03 (i contanti al tasso nelle ore senza posizione, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe dell'esame, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 168 serie, tutte oltre i contanti (le serie salvate prima del lancio più le 4 della prova). Il periodo chiuso (dal 1° gennaio 2025) non si è chiesto né usato.

**Le ambiguità chiuse così** (nel programma, prima della prima esecuzione; la lettura più prudente dove le regole non dicono):

* **Le candele da 1 minuto** sono quelle della prova 68 (`p068.candele_da_minuti`) con blocchi da 1 minuto: ogni minuto della seduta del calendario di Alpaca (apertura ≤ t < chiusura, comprese le chiusure alle 13:00) è una candela; i minuti doppi tengono l'ultimo, quelli con un prezzo mancante o non positivo non contano; un minuto che manca non c'è e nessun giorno si toglie per i minuti mancanti (390 candele nei giorni interi, 210 nelle chiusure alle 13:00). Le barre al minuto sono quelle della prova 68 (`p068.minuti_veri`: l'archivio delle prove 1-23 o gli archivi scaricati per la 68, feed «sip», come scambiate), fino al 31 dicembre 2024.
* **Il VWAP** è `p068b.vwap_hlc3`: la somma di (massimo + minimo + chiusura)/3 × volume divisa per la somma dei volumi, dalla prima candela della seduta a quella compresa; se il volume fino lì è zero il VWAP non c'è e la candela non è né sopra né sotto. Riparte ogni giorno, quindi non serve correggere i frazionamenti.
* **Sopra, sotto, uguale**: la chiusura è «uguale» al VWAP se la differenza è entro un miliardesimo del prezzo (|C − VWAP| ≤ 10⁻⁹ × C). Serve solo per gli arrotondamenti dei conti con la virgola: una prima candela con massimo, minimo e chiusura uguali ha il VWAP uguale alla chiusura, ma il calcolo può dare una differenza all'ultima cifra. Una chiusura uguale non cambia niente.
* **L'ingresso** è il primo lato della giornata: di norma la chiusura della candela delle 9:30 contro il VWAP calcolato su di lei, eseguito all'apertura della candela delle 9:31. Se la candela delle 9:30 manca, è senza volume o chiude uguale al VWAP, si entra alla prima candela dopo che chiude sopra o sotto (le regole: «sempre dentro»; si conta). Ogni ordine si esegue all'apertura del primo minuto della seduta dopo la candela (se il minuto subito dopo manca, il primo che c'è: come la prova 68).
* **Il giro**: alla chiusura di una candela dall'altra parte rispetto alla posizione, all'apertura del minuto dopo **due ordini** allo stesso prezzo, la chiusura e la nuova apertura, ognuno con i suoi costi (le regole: «un giro costa due volte»); la nuova posizione è il 98% del conto dopo la chiusura. **Una candela senza un minuto dopo nella seduta** (l'ultima, anche quando mancano gli ultimi minuti) non fa né ingressi né giri (le regole: «un giro segnato dall'ultima candela prima della chiusura non si fa»; si conta).
* **L'asta di chiusura** come la prova 68: la chiusura della barra al giorno di Alpaca (come scambiata), con i costi di un ordine; senza la barra al giorno, la chiusura dell'ultimo minuto della seduta (si conta). L'ora dell'asta è la chiusura del calendario.
* **I dati completi** (prima di salvare le serie e di scrivere i risultati, come la prova 68b): per QQQ e per lo SPY, nei giorni di borsa del calendario dal 1° febbraio 2016 al 31 dicembre 2024, ci si ferma senza scrivere niente se più di **2 giorni** (`TOLLERANZA_GIORNI`) sono senza la chiusura della barra al giorno (l'asta), o più di 2 senza candele, o più di 2 con candele per **meno del 95% dei minuti della seduta** (`QUOTA_MINUTI`: servono almeno 371 candele dei 390 minuti, 200 dei 210 nelle chiusure alle 13:00; una sosta di 15 minuti di tutto il mercato lascia 375 candele e passa). I tre tipi si contano ognuno per sé. Un archivio con un anno senza minuti ferma quindi la prova. Entro la tolleranza quei giorni restano come dicono le altre ambiguità (senza candele in contanti, senza la barra al giorno l'asta dall'ultimo minuto, un minuto che manca non c'è) e si elencano nei dati.
* **Il conto** è quello della prova 68 (`p068.conto`) con una parte sola: 100'000 dollari in contanti alla chiusura del giorno di borsa prima del 1° febbraio 2016; ogni ingresso compra o vende allo scoperto per il **98% del conto del momento**, in azioni frazionarie; ogni ordine paga metà dello scarto misurato (SPY 0,185 e QQQ 0,28 punti base per lato, le prove 1 e 2) e 0,5 punti base di slittamento sul suo valore, più le commissioni di Interactive Brokers «fisso» (0,005 dollari per azione, almeno 1 dollaro, al massimo l'1% del valore) sulle azioni arrotondate per eccesso. I costi doppi raddoppiano tutto. Lo scoperto in giornata non paga prestito. Un conto che arrivasse a zero si chiude come nella prova 68b (`p068b.chiudi_a_zero`).
* **I contanti al tasso, oltre i contanti, l'asticella, i trimestri e il tenere lo SPY** come la prova 68 (`p068.con_i_contanti`, `p068.esami`): il DTB3 del giorno prima /360 per giorno di calendario, sulla parte del periodo senza posizione (1 − minuti con la posizione / (1440 × giorni di calendario)); ogni Sharpe, il t, l'asticella e i trimestri oltre i contanti; l'asticella con le serie salvate prima del lancio (senza le `P071_` di un lancio di prima) più le 4 della prova; la soglia dello Sharpe corretto è 0,80.
* **Il periodo chiuso non si tocca**: il calendario, le barre al giorno, le azioni societarie e i minuti si chiedono solo fino al 31 dicembre 2024 (le funzioni della prova 68); ogni pezzo si taglia al 2016-2024 appena arriva (`p068b.taglia_*`) e poi si controllano i giorni del calendario, delle barre, dei minuti, delle candele, delle operazioni, dei rendimenti e delle serie: un giorno dal 1° gennaio 2025 ferma la prova senza scrivere niente.
* **Il controllo dello studio** (QQQ dal 2 gennaio 2018 al 28 settembre 2023, da leggere): le stesse operazioni di QQQ della prova in quei giorni, un conto operazione per operazione (`p068b.conto_operazioni`, gli stessi passi di `p068.conto`) da **25'000 dollari** in contanti alla chiusura del giorno di borsa prima; ogni posizione il 98% del conto come la regola della prova (lo studio scrive «tutto il capitale»: la differenza è il 2% della posizione); commissioni di 0,0005 dollari per azione sulle azioni arrotondate per eccesso, senza minimo né massimo, niente scarto né slittamento; **senza i contanti al tasso** (lo studio non li conta). All'anno: (1 + guadagno)^(252 / giorni) − 1; volatilità: la deviazione standard dei rendimenti di ogni giorno × √252; Sharpe: la media diviso la deviazione standard dei rendimenti di ogni giorno × √252, senza togliere il tasso (lo studio non dice come lo conta); perdita massima sul conto alla chiusura dei giorni, dal picco che comprende il capitale iniziale (una perdita del primo giorno conta; per il tenere, dalla chiusura del giorno di borsa prima). Accanto lo stesso conto senza costi e con i costi della prova, e il tenere QQQ con i dividendi (`p068b.chiusure_rettificate`) sugli stessi giorni.
* **La misura «sopra contro sotto»** (da leggere): ogni candela con il suo lato (sopra, sotto, uguale o senza VWAP); la quota è le candele sopra diviso tutte le candele; **la variazione del minuto dopo** è la chiusura della candela dopo nella stessa seduta meno la chiusura della candela, in dollari per azione (prezzi come scambiati) e in punti base (il rapporto − 1); l'ultima candela di ogni seduta non ha variazione (niente notte); le variazioni si sommano per lato. Per anno dal 1° febbraio 2016, su tutto il periodo e sul periodo dello studio.
* **Le letture**: il guadagno di un'operazione prima dei costi è verso × (prezzo d'uscita / prezzo d'ingresso − 1); il t sulla media di ogni giorno (le operazioni dello stesso giorno non sono indipendenti); **i giri al giorno** sono le operazioni chiuse da un giro diviso i giorni di borsa; la fascia oraria è quella dell'ingresso (come la prova 68). **La correlazione con la prova 68**: sui rendimenti con i costi e i contanti, nei giorni in comune, con le serie `P068_` salvate (senza le miscele). **L'asta per le posizioni aperte negli ultimi 5 minuti** (`ASTA_ENTRO`; per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55: la regola chiude all'asta anche loro, e la regola non cambia): le operazioni chiuse all'asta con l'ingresso alla chiusura del calendario meno 5 minuti o dopo (dalle 15:55, dalle 12:55 nelle chiusure alle 13:00), con il guadagno prima dei costi all'asta e alla chiusura dell'ultimo minuto della seduta; e per tutte le operazioni chiuse all'asta la differenza fra il prezzo dell'asta e la chiusura dell'ultimo minuto nel verso della posizione, verso × (asta / ultimo minuto − 1), in punti base.

## I dati

* **Il calendario di Alpaca**: 2264 giorni di borsa dal 2016-01-04 al 2024-12-31, di cui 18 chiusure anticipate (210 candele).
* **Le candele da 1 minuto** (giorni con candele; giorni con meno candele dei minuti della seduta; candele; la fonte dei minuti): QQQ 2264, 6, 879,605, scaricate 9 anni; SPY 2264, 8, 879,616, archivio delle prove 1-23 9 anni.
* **I dati completi** (i giorni di borsa dal 2016-02-01; ci si ferma oltre 2 giorni per tipo): QQQ senza la barra al giorno (l'asta) 0, senza candele 0, con candele per meno del 95% dei minuti della seduta 1 (2016-02-22); SPY senza la barra al giorno (l'asta) 0, senza candele 0, con candele per meno del 95% dei minuti della seduta 1 (2019-08-12).
* **I frazionamenti** (il VWAP riparte ogni giorno: non servono): nessuno.
* **Lo scarto** (metà per lato, le prove 1 e 2): QQQ 0.280 punti base, SPY 0.185 punti base; slittamento 0.5 punti base per ordine; commissioni di Interactive Brokers «fisso».
* **Il periodo chiuso**: i dati si chiedono fino al 31 dicembre 2024, si tagliano al 2016-2024 appena arrivano e i giorni si controllano (nessun giorno dal 1° gennaio 2025).
* **I conti arrivati a zero o sotto** (le commissioni minime sulle azioni arrotondate per eccesso pesano su un conto che scende: il conto si chiude, quel giorno −100% e poi 0, come nella prova 68b; con i costi doppi a zero la condizione 3 dell'esame e quella dei costi doppi della miscela non passano): P071_QQQ costi il 2019-04-16; P071_QQQ costi doppi il 2017-06-30; P071_SPY costi il 2019-03-05; P071_SPY costi doppi il 2017-08-25.

## In breve

| Serie | Sharpe oltre i contanti, con i costi | SPY | Sharpe corretto | Costi doppi | Trimestri | Da sola | Miscela: corr / t / campionamenti | Miscela |
|---|---|---|---|---|---|---|---|---|
| P071_QQQ | -2.15 | 0.78 | 0.00 | -2.11 | 0% | **bocciata** | -0.02 / -6.40 / 0% | **bocciata** |
| P071_SPY | -2.18 | 0.78 | 0.00 | -1.97 | 0% | **bocciata** | -0.00 / -6.49 / 0% | **bocciata** |

## L'esame da sola e quello della miscela (il 2016-2024, decide)

### P071_QQQ — QQQ, il prezzo contro il VWAP sulle candele da 1 minuto

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +991.1% / -100.0% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-2.15** (senza costi 1.67) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.12; gruppi 56, di cui 20 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -6.40) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -2.11 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 0 su 32 (0%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -2.10 / 1.80 / -2.06; -2.11 | 0.90 |
| Volatilità annua | 44.7% | 17.5% |
| Perdita massima dal picco | -100.0% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | -0.00 | — |
| Anno per anno | 2016: -62.4% 2017: -66.3% 2018: -78.8% 2019: -100.0% 2020: +0.0% 2021: +0.0% 2022: +0.0% 2023: +0.0% 2024: +0.0% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -95.82% l'anno, t -3.41; beta -0.01.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -2.15 contro 0.78, differenza -2.93, correlazione -0.00, z -6.15 (p a una coda 1.000).
* **Senza il mese migliore** (2018-02, +4.1%): Sharpe -2.17 contro -2.15, t -6.44 contro -6.40; lo SPY senza lo stesso mese 0.82 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -2.03, con i costi doppi -1.74; correlazione con la miscela **-0.02** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-1.21** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -6.40, senza marzo 2020 -6.41** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

### P071_SPY — SPY, il prezzo contro il VWAP sulle candele da 1 minuto

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2245 (2016-02-01 → 2024-12-31; in contanti alla chiusura del 2016-01-29) | 2245 |
| Guadagno totale senza costi / con i costi / costi doppi | +134.1% / -100.0% / -100.0% | +252.8% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-2.18** (senza costi 0.70) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.12; gruppi 56, di cui 20 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -6.49) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -1.97 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 0 su 32 (0%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | -2.13 / 0.87 / -1.93; -2.14 | 0.90 |
| Volatilità annua | 43.3% | 17.5% |
| Perdita massima dal picco | -100.0% | -33.8% |
| Correlazione con lo SPY (rendimenti con i costi) | 0.00 | — |
| Anno per anno | 2016: -56.3% 2017: -63.5% 2018: -88.6% 2019: -100.0% 2020: +0.0% 2021: +0.0% 2022: +0.0% 2023: +0.0% 2024: +0.0% | 2016: +17.9% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2245 giorni, Newey-West con 7 ritardi): -94.24% l'anno, t -3.50; beta 0.00.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2245 giorni): -2.18 contro 0.78, differenza -2.96, correlazione 0.00, z -6.23 (p a una coda 1.000).
* **Senza il mese migliore** (2018-02, +1.0%): Sharpe -2.19 contro -2.18, t -6.51 contro -6.49; lo SPY senza lo stesso mese 0.82 (con 0.78).

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -2.09, con i costi doppi -1.73; correlazione con la miscela **-0.00** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **-1.22** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -6.49, senza marzo 2020 -6.49** (soglia 1,3 tutti e due); **miscela nuova più alta nel 0% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Il controllo dello studio, da leggere (QQQ dal 2 gennaio 2018 al 28 settembre 2023)

Le stesse operazioni di QQQ della prova, un conto da 25'000 dollari senza i contanti al tasso. Se i costi dello studio rifanno i suoi numeri, il resto è una questione di costi; se non li rifanno, lo diciamo.

| | Lo studio (dichiarato) | Rifatto: i costi dello studio | Rifatto: senza costi | Rifatto: i costi della prova | Tenere QQQ: lo studio | Tenere QQQ: rifatto |
|---|---|---|---|---|---|---|
| Guadagno totale | +671.0% | +599.6% | +669.0% | -100.0% | +126.0% | +139.3% |
| All'anno | +43.0% | +40.4% | +42.7% | — | +15.0% | +16.4% |
| Volatilità annua | 18.0% | 17.5% | 17.4% | 55.8% | 25.0% | 25.3% |
| Sharpe annuo (senza togliere il tasso) | 2.10 | 2.03 | 2.13 | -2.37 | 0.70 | 0.73 |
| Perdita massima | -9.4% | -8.6% | -8.5% | -100.0% | -35.6% | -35.1% |
| Il conto alla fine (dollari, da 25'000) | 192,750 | 174,904 | 192,244 | 0 | — | — |
| Commissioni / scarto e slittamento (dollari) | — | 6,578 / 0 | 0 / 0 | 17,308 / 15,578 | — | — |

1445 giorni di borsa dal 2018-01-02 al 2023-09-28 (in contanti alla chiusura del 2017-12-29); 23222 operazioni, 21777 giri (**15.1 al giorno**). Conti arrivati a zero: prova il 2020-02-13.

## Da leggere accanto (non cambiano l'esito)

### La misura dello studio sui nostri dati: sopra contro sotto il VWAP

#### QQQ

| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | Il minuto dopo una chiusura sopra: dollari per azione / punti base | Dopo una chiusura sotto | Dopo una uguale |
|---|---|---|---|---|---|---|---|
| 2016 | 90,631 | 52.7% | 47.3% | 0.01% | +5.6 / +560 | +6.7 / +684 | +0.0 / +3 |
| 2017 | 97,530 | 61.4% | 38.6% | 0.01% | +6.1 / +476 | +10.6 / +835 | -0.2 / -15 |
| 2018 | 97,350 | 56.0% | 44.0% | 0.00% | +18.5 / +1,182 | -45.5 / -2,663 | -0.4 / -26 |
| 2019 | 97,740 | 57.9% | 42.1% | 0.01% | +24.7 / +1,419 | +2.3 / +224 | +0.4 / +20 |
| 2020 | 98,254 | 59.3% | 40.7% | 0.00% | +90.6 / +4,131 | -59.2 / -2,246 | -0.3 / -13 |
| 2021 | 98,100 | 57.6% | 42.4% | 0.00% | +84.3 / +2,453 | -57.9 / -1,649 | -0.9 / -26 |
| 2022 | 97,710 | 49.6% | 50.4% | 0.00% | +51.5 / +1,682 | -132.3 / -3,854 | +0.0 / +0 |
| 2023 | 97,140 | 56.0% | 44.0% | 0.00% | +66.6 / +2,162 | +24.6 / +834 | +0.1 / +2 |
| 2024 | 97,740 | 55.0% | 45.0% | 0.00% | +48.3 / +1,114 | -56.1 / -1,161 | -0.7 / -14 |
| **2016-02-01 → 2024-12-31** | 872,195 | 56.2% | 43.8% | 0.00% | +396.3 / +15,179 | -306.8 / -8,996 | -2.1 / -69 |
| Il periodo dello studio (2018-01-02 → 2023-09-28) | 561,514 | 56.1% | 43.9% | 0.00% | +328.5 / +12,819 | -282.7 / -9,753 | -1.3 / -43 |
| **Lo studio, dichiarato** (QQQ 2018-2023) | — | 56% | — | — | circa +320 / — | circa -280 / — | — |

#### SPY

| | Candele | Chiudono sopra il VWAP | Sotto | Uguali o senza VWAP | Il minuto dopo una chiusura sopra: dollari per azione / punti base | Dopo una chiusura sotto | Dopo una uguale |
|---|---|---|---|---|---|---|---|
| 2016 | 90,681 | 53.4% | 46.6% | 0.01% | +7.6 / +397 | +22.4 / +1,128 | +0.1 / +5 |
| 2017 | 97,530 | 59.6% | 40.3% | 0.01% | +1.7 / +83 | +17.7 / +752 | -0.1 / -4 |
| 2018 | 97,350 | 54.7% | 45.3% | 0.00% | -14.1 / -472 | -33.9 / -1,230 | -0.1 / -2 |
| 2019 | 97,710 | 57.9% | 42.1% | 0.00% | +11.8 / +446 | +24.0 / +914 | -0.1 / -2 |
| 2020 | 98,254 | 58.5% | 41.5% | 0.00% | +50.2 / +1,852 | -43.8 / -1,208 | -0.2 / -6 |
| 2021 | 98,095 | 59.3% | 40.7% | 0.00% | +57.3 / +1,359 | -24.3 / -549 | +0.0 / +1 |
| 2022 | 97,710 | 50.3% | 49.7% | 0.00% | +31.2 / +788 | -86.4 / -1,904 | +0.1 / +3 |
| 2023 | 97,136 | 55.7% | 44.3% | 0.00% | +43.1 / +1,086 | +20.9 / +504 | +0.4 / +8 |
| 2024 | 97,740 | 54.1% | 45.9% | 0.00% | +35.6 / +700 | -27.5 / -449 | +0.4 / +7 |
| **2016-02-01 → 2024-12-31** | 872,206 | 56.0% | 44.0% | 0.00% | +224.3 / +6,240 | -130.8 / -2,041 | +0.6 / +10 |
| Il periodo dello studio (2018-01-02 → 2023-09-28) | 561,475 | 56.1% | 43.9% | 0.00% | +181.2 / +5,099 | -163.6 / -3,922 | +0.2 / +3 |

### P071_QQQ — QQQ, il prezzo contro il VWAP sulle candele da 1 minuto

* **Le operazioni**: 37195 in 2245 giorni di borsa (2245 con un ingresso); **15.6 giri al giorno** (34950 in tutto); durata media 23 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.65 punti base (t per operazione 4.72), vincenti 17% su 37195**; t sulla media di ogni giorno **13.06** su 2245 giorni; mediana -3.20 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +0.82 punti base (t per operazione 4.30), vincenti 18% su 18703; t sulla media di ogni giorno **11.60** su 2237 giorni; vendute +0.48 punti base (t per operazione 2.41), vincenti 16% su 18492; t sulla media di ogni giorno **8.94** su 2222 giorni.
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.73 (15007), metà giornata +0.54 (18634), ultima ora +0.88 (3554).
* **Le uscite**: al giro 34950, alla chiusura del giorno 2245.
* **Gli eventi contati**: ingresso dopo la prima candela (quella delle 9:30 manca, è senza volume o chiude uguale al VWAP) 30, segnale all'ultima candela della seduta: niente (né ingresso né giro) 112, giorno con le candele ma senza ingresso 0, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0; giorni di borsa senza candele (in contanti) 0.
* **I costi pagati** (con i costi): commissioni 42,825 dollari, scarto e slittamento 59,636, su 764,563,089 dollari scambiati (**1.34 punti base per lato** in media); il conto finisce 942,958 dollari sotto quello senza costi. Con i costi doppi: commissioni 41,675, scarto e slittamento 57,089.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 91.7%; guadagno totale con i costi -100.0% contro -100.0% con i contanti a zero.
* **La correlazione con la prova 68** (rendimenti con i costi, giorni in comune): P068_azioni_A 0.01, P068_azioni_B -0.00, P068_indici_A -0.01, P068_indici_B 0.04.
* **L'asta per le posizioni aperte negli ultimi 5 minuti** (da leggere: la regola chiude all'asta anche loro, ma per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55): 199 operazioni delle 2245 chiuse all'asta (0.09 al giorno); prima dei costi all'asta +3.13 punti base a operazione (+622 in tutto), alla chiusura dell'ultimo minuto +3.21 (+640). Su tutte le operazioni chiuse all'asta, l'asta contro la chiusura dell'ultimo minuto nel verso della posizione: -0.25 punti base in media (1.82 in valore assoluto).
* **Il 2020**: la strategia +0.0% (Sharpe oltre i contanti -8.50, perdita massima 0.0%), lo SPY +18.5% (0.68); prima dei costi +1.57 punti base (t per operazione 2.66), vincenti 19% su 4026; comprate +2.05 punti base (t per operazione 2.56), vincenti 20% su 2025, vendute +1.08 punti base (t per operazione 1.25), vincenti 18% su 2001.
* **Il 2022**: la strategia +0.0% (Sharpe oltre i contanti -15.48, perdita massima 0.0%), lo SPY -18.2% (-0.79); prima dei costi +1.32 punti base (t per operazione 1.94), vincenti 18% su 3887; comprate +0.74 punti base (t per operazione 0.79), vincenti 17% su 1955, vendute +1.90 punti base (t per operazione 1.94), vincenti 18% su 1932.

Per anno:

| Anno | Giri al giorno | Operazioni | Prima dei costi (punti base a operazione, t per operazione) | Vincenti | Comprate (punti base, operazioni) | Vendute | Guadagno con i costi e i contanti |
|---|---|---|---|---|---|---|---|
| 2016 | 16.8 | 4144 | +0.06 (0.21) | 15.8% | +0.36 (2079) | -0.25 (2065) | -62.4% |
| 2017 | 16.3 | 4349 | +0.00 (0.01) | 16.5% | +0.31 (2191) | -0.31 (2158) | -66.3% |
| 2018 | 15.3 | 4098 | +1.01 (2.10) | 16.8% | +0.65 (2055) | +1.37 (2043) | -78.8% |
| 2019 | 15.3 | 4120 | +0.29 (0.99) | 17.0% | +0.69 (2076) | -0.13 (2044) | -100.0% |
| 2020 | 14.9 | 4026 | +1.57 (2.66) | 18.6% | +2.05 (2025) | +1.08 (2001) | +0.0% |
| 2021 | 14.7 | 3955 | +0.95 (2.62) | 17.7% | +1.16 (1994) | +0.74 (1961) | +0.0% |
| 2022 | 14.5 | 3887 | +1.32 (1.94) | 17.6% | +0.74 (1955) | +1.90 (1932) | +0.0% |
| 2023 | 16.1 | 4281 | +0.30 (0.85) | 17.3% | +0.99 (2159) | -0.40 (2122) | +0.0% |
| 2024 | 16.2 | 4335 | +0.49 (1.49) | 16.2% | +0.47 (2169) | +0.51 (2166) | +0.0% |

### P071_SPY — SPY, il prezzo contro il VWAP sulle candele da 1 minuto

* **Le operazioni**: 40156 in 2245 giorni di borsa (2245 con un ingresso); **16.9 giri al giorno** (37911 in tutto); durata media 22 minuti.
* **Il guadagno di un'operazione prima dei costi**: **+0.20 punti base (t per operazione 2.03), vincenti 16% su 40156**; t sulla media di ogni giorno **12.67** su 2245 giorni; mediana -2.33 punti base.
* **Comprate contro vendute** (prima dei costi): comprate +0.30 punti base (t per operazione 2.24), vincenti 17% su 20166; t sulla media di ogni giorno **11.22** su 2240 giorni; vendute +0.09 punti base (t per operazione 0.65), vincenti 16% su 19990; t sulla media di ogni giorno **7.59** su 2234 giorni.
* **Per ora del giorno** (all'ingresso; punti base prima dei costi, operazioni): prima ora +0.13 (16015), metà giornata +0.25 (19977), ultima ora +0.18 (4164).
* **Le uscite**: al giro 37911, alla chiusura del giorno 2245.
* **Gli eventi contati**: ingresso dopo la prima candela (quella delle 9:30 manca, è senza volume o chiude uguale al VWAP) 33, segnale all'ultima candela della seduta: niente (né ingresso né giro) 143, giorno con le candele ma senza ingresso 0, asta senza la barra al giorno (la chiusura dell'ultimo minuto) 0; giorni di borsa senza candele (in contanti) 0.
* **I costi pagati** (con i costi): commissioni 33,542 dollari, scarto e slittamento 60,476, su 882,856,316 dollari scambiati (**1.06 punti base per lato** in media); il conto finisce 202,325 dollari sotto quello senza costi. Con i costi doppi: commissioni 33,928, scarto e slittamento 61,377.
* **I contanti al tasso**: la parte del periodo senza posizione in media il 92.0%; guadagno totale con i costi -100.0% contro -100.0% con i contanti a zero.
* **La correlazione con la prova 68** (rendimenti con i costi, giorni in comune): P068_azioni_A 0.00, P068_azioni_B -0.00, P068_indici_A -0.01, P068_indici_B 0.04.
* **L'asta per le posizioni aperte negli ultimi 5 minuti** (da leggere: la regola chiude all'asta anche loro, ma per QQQ, al Nasdaq, gli ordini per l'asta di chiusura non si mandano più dopo le 15:55): 256 operazioni delle 2245 chiuse all'asta (0.11 al giorno); prima dei costi all'asta +2.87 punti base a operazione (+735 in tutto), alla chiusura dell'ultimo minuto +2.55 (+652). Su tutte le operazioni chiuse all'asta, l'asta contro la chiusura dell'ultimo minuto nel verso della posizione: -0.42 punti base in media (1.56 in valore assoluto).
* **Il 2020**: la strategia +0.0% (Sharpe oltre i contanti -8.50, perdita massima 0.0%), lo SPY +18.5% (0.68); prima dei costi +0.54 punti base (t per operazione 1.20), vincenti 18% su 4461; comprate +0.71 punti base (t per operazione 1.14), vincenti 19% su 2243, vendute +0.36 punti base (t per operazione 0.56), vincenti 18% su 2218.
* **Il 2022**: la strategia +0.0% (Sharpe oltre i contanti -15.48, perdita massima 0.0%), lo SPY -18.2% (-0.79); prima dei costi +0.63 punti base (t per operazione 1.36), vincenti 17% su 4277; comprate +0.35 punti base (t per operazione 0.55), vincenti 17% su 2149, vendute +0.91 punti base (t per operazione 1.37), vincenti 18% su 2128.

Per anno:

| Anno | Giri al giorno | Operazioni | Prima dei costi (punti base a operazione, t per operazione) | Vincenti | Comprate (punti base, operazioni) | Vendute | Guadagno con i costi e i contanti |
|---|---|---|---|---|---|---|---|
| 2016 | 17.1 | 4223 | -0.15 (-0.74) | 15.4% | +0.20 (2128) | -0.51 (2095) | -56.3% |
| 2017 | 17.1 | 4535 | -0.11 (-1.00) | 16.0% | +0.06 (2272) | -0.29 (2263) | -63.5% |
| 2018 | 17.9 | 4742 | +0.16 (0.50) | 15.5% | -0.20 (2371) | +0.52 (2371) | -88.6% |
| 2019 | 17.3 | 4609 | -0.10 (-0.54) | 16.0% | +0.18 (2319) | -0.39 (2290) | -100.0% |
| 2020 | 16.6 | 4461 | +0.54 (1.20) | 18.1% | +0.71 (2243) | +0.36 (2218) | +0.0% |
| 2021 | 16.1 | 4316 | +0.47 (1.98) | 16.6% | +0.65 (2167) | +0.29 (2149) | +0.0% |
| 2022 | 16.0 | 4277 | +0.63 (1.36) | 17.5% | +0.35 (2149) | +0.91 (2128) | +0.0% |
| 2023 | 17.1 | 4528 | +0.13 (0.54) | 16.9% | +0.49 (2277) | -0.23 (2251) | +0.0% |
| 2024 | 16.7 | 4465 | +0.25 (1.07) | 15.5% | +0.33 (2240) | +0.17 (2225) | +0.0% |

La correlazione fra QQQ e lo SPY della prova (rendimenti con i costi): 0.09.

## Esito

* **P071_QQQ** (QQQ, il prezzo contro il VWAP sulle candele da 1 minuto): da sola bocciata; miscela non entra.
* **P071_SPY** (SPY, il prezzo contro il VWAP sulle candele da 1 minuto): da sola bocciata; miscela non entra.

Nessuna delle due serie passa un esame.

Nel conto: 4 prove (QQQ e lo SPY, ciascuno da solo e per la miscela).
