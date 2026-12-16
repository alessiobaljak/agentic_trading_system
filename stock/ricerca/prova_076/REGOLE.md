# Prova 76: il direttore d'orchestra, che ogni mese sceglie fra le strategie già provate (regole scritte prima del calcolo, 16 dicembre 2026)

## Perché
Il proprietario (16 dicembre 2026): «hai mai pensato di usare più strategie insieme combinandole per capire quando è meglio usare cosa trovando così un modello
vincente... una strategia vincente può essere anche la combinazione di molte scelte nel momento giusto».
Fonti: DeMiguel, Garlappi e Uppal 2009, «Optimal versus naive diversification: how inefficient is the 1/N portfolio strategy?», *Review of Financial Studies* 22 (pesi uguali
difficili da battere con stime fatte sul passato: è il controllo V6 e la base di V1); Kritzman, Page e Turkington 2012, «Regime shifts: implications for dynamic strategies»,
*Financial Analysts Journal* 68 (scegliere per regime di mercato: V4); Moreira e Muir 2017, «Volatility-managed portfolios», *Journal of Finance* 72 (scalare alla volatilità
obiettivo: V5); Ledoit e Wolf 2004, «Honey, I shrunk the sample covariance matrix», *Journal of Portfolio Management* 30 (stima della covarianza con restringimento: V3).
Chi paga dall'altra parte: nessuno in particolare; il guadagno atteso viene dal fatto che gli Sharpe passati di una strategia sono un po' persistenti e le correlazioni
cambiano con il regime (volatilità alta o bassa, mercato in salita o in discesa). Studi seri dicono anche che la scelta sul passato di solito non batte i pesi uguali dopo i costi:
per questo V6 (tutte a pesi uguali, nessuna scelta) è il controllo vero.
**Cercato nel registro** (`direttore`, `orchestra`, `allocazione`, `rischio uguale`, `minima varianza`, `regime`, `miscela`): nessuna prova sceglie fra serie di strategie già
provate. Le più vicine: 29 (combina i **segnali** della 18, non i rendimenti di strategie), 47 (miscela di segnali pubblicati, pesi decisi sul 1995-2015 e tenuti fissi), 36 e 40-42 (media dei voti
di più finestre di una stessa idea), 75 (regime dei tassi della Fed su una sola strategia). **Famiglia nuova «direttore d'orchestra»**: le 6 varianti contano per 6 (accanto, senza giudicare, anche
il conto con N = numero di famiglie del registro).
Stima nostra: se riesce, 3-6 punti l'anno oltre i contanti a rischio 10% (non decine di punti: le serie dentro sono quasi tutte bocciate da sole); probabilità 0,07; guadagno atteso circa 0,3 (non è una misura).

## Dati (nessun rendimento calcolato per scrivere queste regole)
* **Le serie**: l'elenco fisso e completo è `stock/ricerca/prova_076/universo.csv` (2.084 righe, scritto il 16 dicembre 2026 da `INVENTARIO.md`; una riga = prova, file, colonna, tipo,
  primo giorno, ultimo giorno, giorni). **Non si aggiunge né si toglie niente dopo il calcolo**; le prove 77 in poi non entrano. Ogni serie si legge con `vault.taglia` fino al 31 dicembre 2024
  (nessun dato del 2025-2026; le serie `chiuso_*` delle prove 40, 60 e 61 non sono nell'elenco e i loro risultati 2025-2026 non si guardano né si usano per scegliere).
* Lo SPY tenuto (riga `SPY_tenuto`, `stock/ricerca/dati/SPY.csv`, `Adj Close`, chiusura su chiusura, senza costi): è una strategia dell'elenco **e** il confronto dell'esame.
* Contanti: `stock/ricerca/contanti.py` (`contanti_giornalieri`). Prestito della leva: `stock/ricerca/dati/p61_fred_DFF.csv` (tasso DFF, valore del giorno prima).
* Regimi di V4: VIX `stock/ricerca/dati/p34_yahoo_VIX.csv` (colonna `Close`, dal 3 gennaio 2000) e SPY `Adj Close`.

## Un'unità sola: il rendimento oltre i contanti
Il tipo di ogni serie è in `universo.csv` (E, C0, C1: spiegato in `INVENTARIO.md`). Ogni serie `x_i(t)` diventa `r_i(t) = x_i(t)` se il tipo è **E** (già in pari, coperta o in giornata) e
`r_i(t) = x_i(t) − c(t)` se è **C0** o **C1** (`c(t)` = contanti del giorno). Tutto il direttore lavora su `r_i`. Per l'esame la serie del direttore `d(t)` (oltre i contanti) si consegna **sul conto**:
`y(t) = d(t) + c(t)`; l'esame con `contanti=c` la riporta a `d(t)`. Il rendimento di un giorno senza valore (serie finita o non ancora iniziata) vale 0 oltre i contanti, senza ridistribuire il peso.

## L'universo di ogni decisione (a)
Decisione = ultimo giorno di borsa di ogni mese `t`, con i dati fino alla **chiusura di `t`** compresa. Una serie è **ammessa** a `t` se, nella finestra di valutazione (gli ultimi **36 mesi di calendario** che finiscono a `t`):
1. ha almeno **700 giorni con un valore** (un valore 0 conta come valore) e l'ultimo valore non è prima di `t − 10` giorni di calendario;
2. ha almeno **30 giorni con rendimento diverso da zero** e deviazione standard maggiore di zero.
Le serie con meno di 3 anni (per esempio perché partono nel 2019) entrano solo quando soddisfano la regola 1: nessuna serie entra con meno di 36 mesi. Il numero di serie ammesse a ogni `t` si scrive in `risultati/universo_per_data.csv`.
Per ogni serie ammessa: `sharpe_i` = media / deviazione standard (ddof 1) di `r_i` nella finestra × radice di 252; `sigma_i` = deviazione standard annua nella finestra.

## Le decisioni (b) e le 6 varianti (c), tutte e sole queste
I pesi decisi a `t` valgono per i rendimenti dei giorni **dopo `t`** fino alla prossima decisione (il primo rendimento usato è quello del primo giorno di borsa del mese dopo; nessun peso cambia dentro il mese; i pesi non si ribilanciano per la deriva).
Somma dei pesi 1, tutti positivi (nessun corto fra strategie), salvo V5. Se nessuna serie è selezionabile: 100% contanti (oltre i contanti 0).
1. **V1, rischio uguale sulle positive**: tutte le serie ammesse con `sharpe_i > 0`; peso ∝ `1/sigma_i`, normalizzato a 1.
2. **V2, le 10 migliori**: le 10 serie ammesse con `sharpe_i` più alto (e `sharpe_i > 0`: se sono meno di 10, quelle che ci sono; parità: ordine alfabetico del nome serie); peso ∝ `1/sigma_i`.
3. **V3, minima varianza con tetto**: tutte le serie ammesse (nessuna scelta per Sharpe). Covarianza nella finestra, restringimento fisso verso la diagonale: `Σ_s = 0,5·Σ + 0,5·diag(Σ)` (sulle serie con giorni mancanti: giorni a coppie). Pesi `w ≥ 0`, somma 1, **tetto 2% per serie**,
   che minimizzano `w'Σ_s w`; risolto col metodo «risolvi sul gruppo libero, taglia a 0 e al tetto chi esce, ripeti fino a nessuna violazione» (nessun solutore da installare; il test controlla che l'obiettivo non sia peggiore di quello dei pesi uguali tagliati).
4. **V4, per regime**: il regime del giorno `d` si legge **a chiusura di `d`**: VIX(`d`) sopra o sotto la **mediana dei VIX di tutti i giorni dal 3 gennaio 2000 a `d`** (mediana che si allunga, solo passato) e SPY(`d`) sopra o sotto la media dei suoi ultimi 200 `Adj Close` fino a `d` compreso: 4 regimi. Un rendimento di `r_i(d)` si assegna al regime letto a chiusura di `d − 1`.
   A `t` il regime in corso è quello letto a chiusura di `t`; si assume che duri. Per ogni serie ammessa, `sharpe_i,R` e `sigma_i,R` sono calcolati **solo sui giorni della finestra assegnati a quel regime**; si selezionano le serie con `sharpe_i,R > 0` e almeno 60 giorni di quel regime nella finestra; peso ∝ `1/sigma_i,R`, normalizzato a 1.
   Se nella finestra il regime in corso ha meno di 100 giorni in tutto: si usano i pesi di V1 (scritto ora, non si cambia).
5. **V5, V1 alla volatilità 10%**: pesi di V1 per un fattore `k = 0,10 / s`, dove `s` = deviazione standard annua nella finestra del rendimento che avrebbe dato il portafoglio con i pesi di V1 di oggi (stima all'indietro; nessun dato dopo `t`). **Tetto `k` = 2,0**; la parte dei pesi oltre la somma 1 paga ogni giorno `(DFF + 1,0%)/252` (la stessa regola della leva delle prove 60 e 75); `k < 1` lascia il resto ai contanti (oltre i contanti 0).
6. **V6, controllo**: tutte le serie ammesse a pesi uguali `1/n`, nessuna scelta (né per Sharpe né per regime). È il confronto con cui V1-V5 devono dimostrare che **scegliere** aggiunge qualcosa.

## Costi (d)
Le serie sono già nette dei costi delle loro prove (convenzioni diverse, vedi limiti). In più, ogni decisione paga un **costo di passaggio fra strategie**: `0,10% × Σ_i |w_i(t) − w_i(t−1)|` (somma delle variazioni assolute dei pesi; per la prima decisione `w(t−1)` = 0), tolto dal rendimento del primo giorno del mese dopo.
Perché 0,10%: la commissione 0,05% e lo scarto 0,02% per lato dei costi confermati dal proprietario sono 0,07%; si arrotonda a 0,10% perché ridimensionare una strategia con gambe lunga e corta tocca più di un titolo. Accanto, senza giudicare: 0% e 0,20%.
La leva di V5 paga `DFF + 1,0%` come scritto sopra. Nessun altro costo.

## Il periodo (e)
* Prima decisione: **31 dicembre 2018** (le serie che partono nel gennaio 2016 hanno allora 36 mesi: ammesse circa 613 su 2.084; salgono a circa 1.900 a fine 2019 e a circa 2.080 dal 2022: conteggio sui primi giorni, nessun rendimento guardato).
* **Si giudica dal 2 gennaio 2019 al 31 dicembre 2024**: 72 mesi, circa 1.510 giorni, **6 anni interi (2019-2024)** e il tutto dentro il periodo di sviluppo. Ogni anno deve essere positivo (sono 6 anni, non 9: l'esame è meno potente, vedi limiti).
* Accanto, **senza giudicare**: lettura estesa che parte dalla prima decisione possibile con le sole serie lunghe (VIX con almeno 3 anni di mediana: dal 2 gennaio 2003, circa 100-250 serie secondo l'anno, quasi tutte C0 e a mese/giorno); dà più anni ma un'altra miscela di strategie.

## L'esame (f)
`stock/ricerca/prova_001/esame.py` **con `contanti=contanti_giornalieri(indice)`**, serie `y` di ogni variante, confronto = SPY tenuto (`Adj Close`), sul 2019-2024: Sharpe oltre i contanti, **ogni anno 2019-2024 positivo**, t robusto da 3, e la probabilità con sconto di `C.sharpe_corretto` (`prova_018/conto.py`, la stessa chiamata della prova 75) almeno **0,80** con:
* **N = 2.084** = il numero di serie dell'universo (il direttore sceglie fra tutte), `sr_prove` = `C.v_simmetrica` degli Sharpe oltre i contanti, sul periodo giudicato, di tutte le serie dell'universo con almeno 252 giorni nel periodo (le misure `E.misure` di ciascuna); scritti in `RISULTATI.md` anche `sr0` e la soglia dello Sharpe annuo che ne viene;
* accanto, senza giudicare: N = 6 (solo le varianti del direttore) e N = numero di famiglie del registro.
Inoltre: **batte lo SPY tenuto** con probabilità almeno 0,80 **oppure** guadagno per unità di rischio sopra lo SPY **e** discesa massima di almeno 8 punti più bassa (come la 75); e **batte V6** (il controllo) con probabilità almeno 0,80, calcolata con `E.prob_non_fortuna(..., soglia_annua = Sharpe di V6 oltre i contanti)`:
una variante che non batte i pesi uguali senza scelta non dimostra che il direttore serva. V6 si giudica con lo stesso esame ma non può «passare» (è il controllo).
Regola delle compagne: nessuna lettura più larga sugli anni negativi decide; le letture larghe si scrivono accanto (come nelle prove 60-75).
Accanto, senza giudicare: Sharpe, rendimento composto e discesa per anno 2019-2024 di ogni variante e dello SPY; numero medio di serie in portafoglio; rotazione mensile media (`Σ|Δw|`); quota media del peso nei **7 gruppi grandi** (prove 18, 19, 20, 21, 22, 28, 31 = 1.708 serie su 2.084) contro il resto; peso medio per tipo (E, C0, C1); finestra 24 e 60 mesi invece di 36; costo di passaggio 0% e 0,20%; **universo ridotto** (le 376 serie delle prove con meno di 100 serie, SPY compreso); **V1b** = V1 a due livelli (peso uguale fra le prove con almeno una serie positiva, poi rischio uguale dentro la prova), per vedere quanto V1 dipende dalle griglie grandi; correlazione di V1-V5 con lo SPY e con V6.

## Il controllo contro lo sguardo avanti (g)
`test_prova076_regole.py` (consegna obbligatoria; ogni controllo deve fallire se si introduce lo sguardo avanti):
1. **Spostare i dati futuri non cambia la decisione**: per 12 date di decisione (la prima, l'ultima e 10 a caso con seme 0), si ricalcola l'intera decisione (ammissione, Sharpe, regime, pesi di V1-V6) dopo aver **sostituito** tutti i rendimenti delle serie, il VIX e lo SPY dei giorni **dopo `t`** con numeri casuali (e, in una seconda prova, con zeri e con i valori spostati di 30 giorni): i pesi devono essere **identici** (differenza 0) per ogni variante.
2. Il pannello tagliato a `t` e il pannello intero danno gli stessi pesi a `t`.
3. La mediana del VIX a `t` usa solo i giorni fino a `t`; il regime di un rendimento è quello letto a chiusura del giorno prima; la media a 200 giorni include `t` e non `t+1`.
4. Un'ammissione non usa mai righe dopo `t` (una serie che parte dopo `t − 36 mesi` non entra).
5. Il primo rendimento che usa i pesi di `t` è quello del primo giorno di borsa dopo `t` (mai `t`); il costo di passaggio è nel rendimento di quel giorno.
6. Conversione: `y − c` = `d` (oltre i contanti) a 1e-12; la serie E non viene toccata; C0 e C1 sì.
7. **Mutazione**: con una copia del codice che usa i rendimenti fino a `t+1` il test 1 deve fallire (si controlla che il test sappia vedere lo sguardo avanti).
8. Somma dei pesi 1 (V1-V4, V6), `k ≤ 2` (V5), tetto 2% di V3, nessun peso negativo, nessuna serie con dati dal 2025.

## Limiti dichiarati (scritti prima, non dopo il calcolo)
* **Pregiudizio di selezione**: le 2.083 varianti sono le idee che **abbiamo scelto noi** di provare nel 2016-2024; molte prove sono nate dopo aver visto i risultati di una prima (12 dopo la 6, 13 dopo la 12, 36 e 40-42 dopo la 34, 31 dopo la 18, 29 dalla 18). L'elenco non è un campione neutro e le serie bocciate non sono casuali. Le serie sono quasi tutte negative
  oltre i contanti: il direttore sceglie fra molte perdenti e poche vicine allo zero; se non trova niente non vuol dire che «più strategie insieme» non servano con strategie buone. Se trova qualcosa, il guadagno viene dal periodo che ha già visto tutte quelle idee.
* **Convenzioni diverse**: serie sul conto (C0, C1) e oltre i contanti (E); chiusura su chiusura (SPY, fondi) e apertura su apertura o in giornata (le altre); costi della stima, a metà, o misurati (prova 39); alcune con prestito 0,5-3% sui corti, altre senza. Un peso 1 su una serie E non è lo stesso capitale impegnato di un peso 1 su una C0:
  le serie E sono per capitale unitario e il direttore **non** calcola il margine o la leva necessaria a tenerle tutte: un risultato buono non è ancora un portafoglio eseguibile (servirebbe una prova a parte con capitale e margine veri).
* **Serie simili**: 1.708 serie su 2.084 vengono da 7 griglie di segnali vicini (prove 18-22, 28, 31); in V1, V2 e V6 pesano molto. La 29, la 31 e la 39 ripetono idee della 18: non sono indipendenti. Alcune serie hanno solo giorni di evento (molti zeri).
* **Potenza bassa**: 6 anni di giudizio (2019-2024) e N = 2.084: lo sconto è pesante. Dal controllo `CONTROLLO_ESAME.md` (9 anni): una strategia vera con Sharpe 1,0 passa una volta su cinque; con 6 anni e N = 2.084 anche meno. Un «non passa» pesa poco; un «passa» sarebbe molto notevole e va comunque al revisore.
* Dati non tradabili o simulati dentro l'elenco: prova 50 (indici Cboe senza costi di esecuzione), 69 (opzioni simulate con Black-Scholes), 43 e 45 (finanziamento assunto a costo zero); il SPY tenuto senza costi.
* Le serie del 2016-2024 contengono anche i giorni 2020-2022: il regime di VIX e media a 200 giorni è letto una volta per giorno, con confini a una soglia fissa: pochi cambi di regime l'anno (nel 2022 e nel 2020 molti), costo di passaggio inclusi.
* V4 divide una finestra di 36 mesi in 4 regimi: alcune serie hanno poche decine di giorni per regime (soglia 60 giorni, fissata ora).

## Cosa si consegna
`prova.py` (legge solo `universo.csv`, costruisce il pannello oltre i contanti e le 6 varianti), `test_prova076_regole.py` (i controlli (g)), `RISULTATI.md` (al massimo 25 righe), `varianti.csv` (6 righe più V1b accanto),
`risultati/pesi_mensili.csv.gz` (data, variante, serie, peso; solo pesi diversi da zero), `risultati/rendimenti_giornalieri_conto.csv` (Date, V1…V6, SPY: sul conto), `risultati/universo_per_data.csv`, `risultati/per_anno.csv`.
Il periodo chiuso (dal 1° gennaio 2025) non si legge (`VAULT.md`).

## Nota della sessione principale (da compilare prima del calcolo)
La sessione principale committa queste regole e `universo.csv`, aggiunge la riga al registro (la 76) con il codice del salvataggio. Una modifica a universo, soglie, costo o finestre dopo il calcolo è una prova nuova (77) con N e conto nuovi.

## Nota della sessione principale sullo sconto (16 dicembre 2026, prima del calcolo)
La scelta fra le 2.084 serie è fatta ogni mese SOLO con i dati passati: è già fuori campione, e scontarla anche con N = 2.084 la conterebbe due
volte. Quindi lo sconto ufficiale usa **N = 6** (le varianti del direttore); N = 2.084 e N = famiglie del registro si scrivono accanto, senza
decidere. Resta tutto il resto: esame comune con `contanti=` (compresa «ogni anno positivo»), batte lo SPY con probabilità 0,80, batte V6 con
probabilità 0,80, test contro lo sguardo avanti.
