# Prova 48: le letture delle regole, chiuse prima di ogni calcolo dei rendimenti (14 dicembre 2026)

Regole: `REGOLE.md` (commit 5727c66 dal brief; `git log` sulla storia è bloccato dall'area, non verificato da me). Scritto PRIMA di calcolare
qualsiasi rendimento, Sharpe o t. Finora visto solo: la struttura dei file (colonne, date di inizio dei prezzi), il blocco della SEC (403) e il
nome dei file. Ogni scelta qui sotto è presa guardando solo il testo, non un risultato.

| # | Ambiguità o fatto | Come la chiudo |
|---|---|---|
| 1 | Nome dei file SEC («AAAAqN») | `{anno}q{n}_form13f.zip`, dal 2013q2. Per il 2024 provo prima il nome per trimestre; se non c'è, le finestre nuove della SEC (gen-feb, mar-mag, giu-ago, set-nov). Il file dic 2024-feb 2025 **non si scarica** (dati del 2025). Si tengono solo i depositi con FILING_DATE fino al 31/12/2024. Le regole dicono «2013q2-2024q3»: per l'ordine dopo il trimestre di settembre 2024 (15 novembre 2024) serve anche il file che contiene i depositi di ottobre-novembre 2024, lo prendo (filtrato ai depositi fino al 31/12/2024). |
| 2 | Un file «2023q4» contiene i depositi **fatti** nel trimestre, non i trimestri **riferiti** | Si usano PERIODOFREPORT (arrotondato alla fine del trimestre) e FILING_DATE di ogni deposito; i file sono solo contenitori. |
| 3 | Rifiuti della SEC (403 «Request Rate Threshold Exceeded») | Pausa 4 secondi fra richieste, su 403/429 attesa di 240 secondi e nuovo tentativo, intestazione `ricerca-azioni/1.0`. L'indirizzo di uscita è condiviso con le altre istanze (prove 49 e 50): il blocco può essere per il traffico delle altre. |
| 4 | Limite di OpenFIGI | Le regole dicono 25 CUSIP per chiamata; senza chiave il limite vero è **10 lavori per chiamata** e 25 chiamate al minuto: uso 10 per chiamata, una chiamata ogni 2,6 secondi. Solo i CUSIP delle posizioni dei gestori ammessi. Si preferisce la riga con borsa `US`. |
| 5 | «Azioni comuni» | Righe con tipo quantità `SH` (azioni, non importi di obbligazioni), senza opzioni, e con TITLEOFCLASS senza le parole PFD, PREF, NOTE, BOND, DEBT, DEBENT, WARRANT, WT, RIGHT, UNIT, CONV, ETF, FUND, ETN. Una riga per (deposito, CUSIP), valore e quantità sommati. Gli ETF che passano il filtro non entrano comunque come idee, perché non stanno nel pannello. |
| 6 | Valore in migliaia/dollari | Per data di deposito: prima del 3 gennaio 2023 migliaia (×1000), dopo dollari. Controllo per deposito (nel codice): rapporto mediano fra prezzo implicito (VALORE/quantità) e chiusura non aggiustata alla fine del trimestre sulle posizioni abbinate (almeno 3); se è fra 300 e 3.000 si divide per 1.000, se fra 0,0003 e 0,003 si moltiplica per 1.000. Si contano i depositi corretti. |
| 7 | «Depositati in almeno 8 dei 12 trimestri precedenti» | Esiste almeno un deposito 13F-HR (o 13F-HR/A) del gestore (CIK) per quel trimestre di riferimento, con FILING_DATE entro il giorno noto di T (anche se i depositi sono fuori dalle 10-150 posizioni). Trimestri prima di giugno 2013 non osservabili = non depositati (finestra troncata ai dati che ho). |
| 8 | Rettifiche | Si usa il deposito originale 13F-HR; una 13F-HR/A conta (e sostituisce) solo se AMENDMENTTYPE = RESTATEMENT e FILING_DATE entro il giorno noto. Le rettifiche «NEW HOLDINGS» si ignorano (dichiarato). In ogni (gestore, trimestre) vale l'ultimo deposito utilizzabile entro il giorno noto di T. |
| 9 | Ammissione: 10-150 posizioni e 100 milioni | Dopo il filtro del punto 5: da 10 a 150 CUSIP distinti e valore totale (con le correzioni del punto 6) almeno 100.000.000 $ nel deposito di T. |
| 10 | Peso di borsa e «valore totale della borsa» | Peso della società = valore di borsa del file `prova_031/risultati/universo.npz` (valore, azioni dei 10-K/10-Q × prezzo non aggiustato) alla riga del primo giorno di borsa del mese dopo la fine del trimestre (usa la chiusura dell'ultimo giorno del trimestre) diviso la **somma dei valori disponibili** di quella riga. Il totale non comprende le società senza valore (nel pannello di 1.472 simboli): dichiarato; il peso di borsa è quindi un po' sopra il vero. Una posizione senza valore di borsa non ha eccesso: non può essere un'idea. |
| 11 | Peso nel portafoglio | valore della posizione / valore totale delle posizioni ammesse (punto 5) del deposito, comprese quelle non mappate. |
| 12 | Mappa CUSIP→simbolo | Il simbolo OpenFIGI è di oggi; per entrare nel pannello deve coincidere con un simbolo del pannello (con `/` → `.`). Due quote in tabella: **mappata** = valore dei gestori ammessi con un simbolo OpenFIGI (questa è quella con la soglia dell'85%: è la «mappa» delle regole) e **nel pannello** = valore con simbolo presente nel pannello con valore di borsa (quanto è davvero usabile). Un trimestre sotto l'85% mappato **non si giudica**: il suo portafoglio non si tiene (mesi mancanti) e si dice. |
| 13 | Date | T = fine trimestre; noto = T + 46 giorni di calendario; ordine al primo giorno di borsa **strettamente dopo** quel giorno, alla chiusura (chiusura aggiustata del pannello); tenuta fino all'ordine del trimestre dopo; l'ultimo portafoglio (T = settembre 2024, ordine 18 novembre 2024) finisce il 31 dicembre 2024 (periodo di sviluppo). |
| 14 | Universo delle 1.000 per scambi in dollari «nei 12 mesi prima» | Somma dei dollari scambiati (volume × prezzo medio del pannello) nei 252 giorni di borsa prima del giorno dell'ordine, o quelli disponibili se meno (il pannello comincia il 4 gennaio 2016; 20 giorni almeno). Per i primi ordini del 2016 la finestra è quindi più corta: dichiarato. Si compra solo fra le 1.000 (le idee si contano comunque su tutti i gestori). |
| 15 | «Compaiono più volte» e parità | Ordine: numero di gestori che la hanno fra le 3 idee, poi somma degli eccessi, poi simbolo. Anche chi compare una volta sola può entrare se mancano azioni per arrivare a 20/50. Se le azioni acquistabili sono meno di 20/50 si comprano quelle che ci sono (si registra il numero). |
| 16 | Idee «nuove» (variante 3) | Idea di T non fra le 3 idee dello stesso gestore al trimestre prima (stesse regole di ammissione). Se il gestore non aveva un deposito ammesso al trimestre prima, le sue idee non contano (nessun termine di paragone). |
| 17 | Gestori «bravi» | Per ogni gestore ammesso a T con depositi (ammessi come posizioni) per T-4, T-3, T-2, T-1, T: rendimento composto di 4 periodi, il periodo k tiene le posizioni (pesi del 13F di fine trimestre k, quelle con prezzo) dalla chiusura della fine del trimestre k alla chiusura della fine del trimestre k+1 (ultimo periodo T-1→T: finisce alla fine di T, noto). Prezzi aggiustati del pannello alle date di fine trimestre (ultimo giorno di borsa a o prima della fine). Pesi rinormalizzati sulle posizioni con prezzo. Terzo migliore = rango ≤ ceil(n/3) sui gestori con i 4 rendimenti. **Conseguenza**: il pannello comincia il 4 gennaio 2016, il primo periodo utilizzabile comincia a fine marzo 2016; la prima T con 4 periodi interi è **marzo 2017** (ordine 16 maggio 2017). Le varianti 4-6 hanno quindi al massimo 91-92 mesi (vedi punto 22). |
| 18 | Variante 6 | Dollari = somma, sui gestori bravi, del valore (13F, fine T) delle posizioni nuove (CUSIP assenti dal deposito ammesso di T-1 dello stesso gestore, che deve esistere); le prime 20 per somma. |
| 19 | Pesi e portafoglio | Pesi uguali nel giorno dell'ordine; le azioni restano ferme fino al prossimo ordine (pesi che si spostano); lo SPY venduto per lo stesso valore del lato comprato **solo al giorno dell'ordine**, quantità ferme fino al prossimo ordine. Capitale di riferimento = valore comprato (1); nessun interesse sui contanti. Il rendimento mensile = variazione mensile del valore (lungo − corto) / 1, meno i costi del mese. Il mese in cui comincia il primo portafoglio è parziale. |
| 20 | Costi | Mezzo scarto della colonna `mezzo_scarto`, finestra 15:59:50, per anno e fascia di rango (1-25, 26-100, 101-250, 251-500) di `prova_030/risultati/costi_per_fascia.csv`; il rango è quello per scambi in dollari dentro le 1.000. **Il rango 501-1.000 non è misurato**: uso la fascia 251-500 (dichiarato; il controllo a costi doppi lo copre). Tassa SEC (colonna `tassa_sec_vendita`) sulle vendite di azioni. Si paga su ogni variazione di quantità (comprato o venduto). Lo SPY: 1,5 punti base per lato su ogni variazione della quantità venduta. La differenza d'asta (prova 30, punto 3) non è nelle regole: non si aggiunge. |
| 21 | Controlli accanto | (a) costi doppi; (b) ritardo di un trimestre intero: portafoglio di T tenuto da ordine(T+1) a ordine(T+2) (cioè lo stesso segnale con ordine un trimestre dopo; stessa regola di costi); (c) la variante 1 senza copertura (beta); (d) correlazione mensile con le prove 46-47 solo se i loro file mensili esistono in forma leggibile (`prova_047/serie_mensili.csv`; per la 46 la tabella non ha serie mensili: nessuna correlazione, scritto). |
| 22 | «Almeno 105 mesi su 108» | Conto i mesi solari 2016-2024 con rendimento. Sotto 105 la variante **non si giudica** (esito «non giudicata», le cifre restano scritte come informazione). Variante 1-3: partono a metà febbraio 2016 (T = dicembre 2015: ammessa perché 8 trimestri su 11 osservabili bastano; ordine il 16 febbraio 2016) → circa 106 mesi pieni e uno parziale. Varianti 4-6: partono a maggio 2017 → circa 92 mesi, quindi **non giudicate** per costruzione. È una conseguenza delle regole (pannello dal 2016), non una scelta mia: la segnalo come domanda. |
| 23 | Esame | Copia mensile di `prova_001/esame.py` (come `prova_046/p46_esame.py`: 12 periodi, 6 ritardi, Newey-West). Sharpe netto senza tasso privo di rischio; t robusto da 3; probabilità con lo sconto: N = 6, V = dispersione (ddof 1) degli Sharpe annui delle 6 varianti **escluse** quelle con |t semplice| > 3 (come `conto.v_simmetrica`); se restano meno di 2 in V, V = tutte e 6 (scritto). Anni positivi = somma dei mesi netti dell'anno solare > 0 per ogni anno con almeno un mese (2016 parziale compreso). Battere lo SPY: probabilità ≥ 0,80 e Sharpe più alto, con lo SPY tenuto negli stessi mesi (Yahoo aggiustato, mese solare). |
| 24 | Calendario | Rendimenti di fine mese solare (ultimo giorno di borsa del mese) per portafoglio e SPY dalla stessa colonna dei giorni del pannello (SPY del pannello); si conta e si scrive il numero di mesi in comune. |
| 25 | Seme | Nessun caso nel calcolo (seme 0). Parità decise per ordine alfabetico. |

Esito delle letture: nessuna cambia in modo prevedibile il segno del risultato. Le tre che toccano molto il numero di mesi e quindi il «non si giudica»
(punti 14, 17, 22) le ho chiuse nel modo più vicino al testo; le segnalo come domande. Procedo con lo scarico.

# Parte B: il controllo dei dati (22 dicembre 2026, prima di ogni rendimento)

## 1. Date dei depositi 13F: regge
Ogni deposito dei «Data Sets» confrontato con l'indice ufficiale di EDGAR (`master.gz`, «Date Filed»), 2013q2-2024q4.
* 258.975 depositi 13F-HR e rettifiche; 258.973 trovati nell'indice (2 no).
* Data diversa: 95 (0,04%, sotto lo 0,1% fissato). In tutti i 95 l'indice è **prima** dei Data Sets (1 giorno nella maggior parte, fino a 40):
  si usa la più tarda, cioè quella dei Data Sets (`risultati/date_diverse.csv`). Nessun deposito viene usato prima di quando è stato depositato.
* 4 depositi datati entro la fine del trimestre; 92% degli originali depositati entro 46 giorni (mediana 41).
* Nel segnale entra solo `FILING_DATE` <= fine trimestre + 46 giorni; l'ordine è al primo giorno di borsa **strettamente dopo** (controllato nel codice
  e in `verifiche_prova048.py`).

## 2. Simboli: regge, con buchi dichiarati
* OpenFIGI: 28.208 CUSIP chiesti (tutti quelli dei gestori candidati), più la seconda richiesta di A13 (`dati/figi.csv`, `dati/figi2.csv`).
* Prezzo implicito entro il 10% dalla chiusura non rettificata: **99,7%** del valore con un simbolo presente nel pannello (soglia fissata 95%);
  959 coppie (CUSIP, trimestre) scartate (`risultati/simboli_falliti_primi200.csv`).
* Quota mappata per trimestre (`mappa_quota.csv`): 84-99%. **Sotto l'85%: dicembre 2015 (84,5%) e marzo 2016 (83,6%)**, non tenuti.
  Giugno 2016 è a 85,0%, sul filo.
* Quota del valore legata a un titolo del pannello: 70-89% (il resto: fondi quotati, società fuori dal pannello, CUSIP vecchi senza simbolo).
* Società uscite: ci sono nel pannello (per esempio Twitter, Activision, SVB). 57 dei 3.505 titoli legati restano senza CIK. In portafoglio 11 posizioni su
  5.850 non hanno più il prezzo al ribilancio dopo (fermo all'ultima chiusura).

## 3. Valore di borsa: il punto più debole
Quota del valore dei gestori ammessi con un valore di borsa: **61-78%** (media 70%). Senza valore non si può essere «idea migliore».
* Società con più classi (Visa, Berkshire, Shopify, Snowflake, DoorDash, Twilio, Workday): le azioni per classe non sono in `companyfacts`.
* Società estere che depositano il 20-F e non il 10-K (Alibaba, TSM, Sea, JD, PDD, ASML, CNI): le regole chiedono 10-K/10-Q.
* La regola dei valori impossibili della prova 31 scarta ancora 9.315 fatti: non esaminati uno per uno.

## 4. Errori trovati nei dati (non corretti)
* **Pannello della prova 134**: Fiserv manca dal 2016 al 2022. Il titolo 5666 (`FI FISV XPRO`) è Frank's International fino al 2021 e Fiserv nel
  2023-2024 (prezzo mediano 5,7 $ nel 2019 contro circa 103 $ di Fiserv). Riguarda ogni prova che usa quel pannello.
* OpenFIGI restituisce per Exxon solo simboli esteri più «XOM» senza borsa «US» (risolto con A13).
* 13F: depositi con valori 1.000 o 100.000 volte il vero e CUSIP inventati da un foglio di calcolo (00507V109, 110, 111...): vedi A6, A14, A15.
* SPY Alpaca contro Yahoo: +0,59% nel 2016 e +0,39% nel 2018 (dividendo mancante, trappola 48); si usa Yahoo.
