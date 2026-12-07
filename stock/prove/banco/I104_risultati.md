# Banco di prova — idea I104: risultati

Calcolato da `python -m stock.prove.banco --idea I104` il 2026-12-07 23:31 UTC con le regole comuni di `BANCO.md` e la scheda `banco/SCHEDA_I104.md` (committate prima del calcolo). Forma **B** (lo SPY dentro o fuori); parametri della scheda: passo giorno; fattore 0.3; soglia_vix 3.0; famiglia: volatilità. DTB3 di FRED dal 1954-01-04 al 2026-12-04. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto: 2 prove (l'idea da sola e nella miscela).

Dal 2016-01-08 al 2024-12-31. Nel conto dell'asticella: 196 serie, tutte oltre i contanti.

**Le ambiguità chiuse così** (scelte nel programma comune prima della prima esecuzione):

* **I giorni**: i giorni di borsa del calendario di Alpaca dal 2 novembre 2015 al 31 dicembre 2024, chiesti solo fino a lì (i giorni prima del 2016 servono solo alla storia dei segnali). **I giorni della decisione** sono, dal 1° gennaio 2016: per il passo «mese» l'ultimo giorno di borsa di ogni mese (fino a novembre 2024: la decisione di fine dicembre si eseguirebbe nel 2025); per il passo «settimana» l'ultimo giorno di borsa di ogni settimana (il venerdì, o il giorno prima se il venerdì la borsa è chiusa: la lettura che non salta settimane); per il passo «giorno» ogni giorno di borsa fino al 30 dicembre 2024. **La serie dell'esame comincia** il giorno della prima esecuzione, come le prove 13 e 70 (correzione della revisione del 7 dicembre 2026, prima di qualsiasi calcolo): i mesi prima che la storia basti, o prima del primo segnale, stanno in contanti e non entrano nell'esame, nei trimestri, nell'asticella né nella miscela.
* **Il periodo chiuso**: barre, chiusure rettificate, giorni, composizione dell'indice, SPY, DTB3 e dati in più della scheda con la data dal 1° gennaio 2025 in poi si tolgono appena letti, e un controllo ferma il programma se ne resta uno (le righe tolte si contano sotto). Le barre e le chiusure di un giorno che il calendario non ha si tolgono e si contano (come la prova 73).
* **Niente sguardo nel futuro**: il segnale riceve una vista (`Vista`) con le chiusure rettificate (dividendi, frazionamenti e scissioni, `p003.prepara_titolo`) e le barre fino al giorno della decisione compreso, e i dati in più della scheda con la data fino a quel giorno o con l'ora fino alle 16 di New York di quel giorno (senza fuso: ora di New York). I dati in più devono avere nell'indice la data in cui sono pubblici (lo dice la scheda); quelli senza una data nell'indice non si tagliano e la scheda ne risponde.
* **I costi** sono quelli della prova 70 (`p011.costi_per`) per ogni titolo e fondo, **anche per lo SPY**: per i simboli con lo scarto misurato in `dati/ESITO_CONTROLLI_UNIVERSO.md` metà della mediana più 0,5 punti base di slittamento, per gli altri (anche lo SPY, che lì non c'è: la lettura più cara, come la prova 73; lo scarto dello SPY di `ESITO_CONTROLLI.md` non si usa) 5 punti base più 2; Interactive Brokers «fisso»; il prestito dei venduti allo scoperto 0,5% l'anno, ogni notte (diviso 252), sul valore venduto alla chiusura, anche per lo SPY venduto; i costi doppi raddoppiano tutto (`Costi.raddoppiati`: il prestito all'1%); senza costi, niente.
* **L'esecuzione**: il simulatore delle prove 31-73 (`simula_conto`): la decisione alla chiusura del giorno della decisione, gli ordini a mercato all'apertura del giorno di borsa dopo, azioni intere, prima le vendite poi gli acquisti; il limite di un conto con margine, 2 volte il valore (un ordine oltre si rifiuta e si conta); un ordine per un titolo senza la barra del giorno non si esegue e si conta (un'uscita si riprova alla prima barra); **i titoli che spariscono** (5 giorni di borsa di fila senza barra) si chiudono all'ultima chiusura, senza costi, e si contano (`liquida_dopo` 5, come la prova 70).
* **La chiusura del 31 dicembre 2024**: le posizioni ancora aperte alla chiusura dell'ultimo giorno si chiudono a quella chiusura pagando i costi d'uscita di un ordine a mercato (metà scarto e slittamento sul valore, più la commissione; doppi con i costi doppi, niente senza costi), tolti dal valore del conto di quella sera, cioè dall'ultimo rendimento (`p070.chiudi_alla_fine`).
* **I contanti al tasso dei buoni del Tesoro** (come le prove 58-73): ogni giorno in più la parte del conto in contanti alla chiusura prima (dal simulatore, compresi i soldi delle vendite allo scoperto) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma. Il DTB3 della prova si legge solo fino al 31 dicembre 2024; **l'asticella** passa oltre i contanti tutte le serie del conto con il DTB3 intero, come le prove 59-73 (alcune serie salvate hanno i giorni del periodo chiuso: risultati già visti, non prezzi).
* **L'esame** è quello della prova 70 (`p070.esami`, le funzioni delle prove 59 e 60): ogni Sharpe, il t, l'asticella e i trimestri sui rendimenti meno i contanti dello stesso giorno; le correlazioni sui rendimenti. **Tenere lo SPY** è lo SPY rettificato di Alpaca sugli stessi giorni, con le barre dal 2025 tolte prima della rettifica (`p070.spy_vero`). **La miscela** è 3/4 la miscela della prova 25 e 1/4 l'idea con i costi, ogni giorno, sui giorni in comune. Le serie salvate (`BANCO_Ixxx`, `BANCO_Ixxx_miscela`) sono i rendimenti con i costi e con i contanti al tasso, come le prove prima: nel conto 2 prove. I trimestri sono quelli delle finestre di `METODO.md` che cominciano dal primo giorno della serie in poi; la soglia dello Sharpe corretto 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (accanto il valore con tutti i gruppi).
* **Lo Sharpe corretto contato come le crypto** (da leggere, non decide): gli stessi gruppi dell'esame (le serie del conto oltre i contanti, correlazione 0,5); fuori dalla varianza i gruppi con il t dello Sharpe (Sharpe al giorno della serie media del gruppo × √giorni) sotto −3 **e sopra +3**, che restano nel numero dei gruppi (nelle azioni non c'è un elenco di serie bocciate dal revisore da togliere, come la 157 delle crypto); la probabilità sui **giorni efficaci** (i giorni × la varianza semplice / la varianza di lungo periodo di Newey e West, pesi di Bartlett, della serie dell'idea oltre i contanti) e il **t robusto** (Sharpe al giorno × √giorni efficaci). I ritardi di Newey e West su una serie giornaliera non sono scritti: si riportano tutti e due i conti, con i ritardi della regola delle azioni (4·(n/100)^(2/9), come `confronti.alfa_beta`) e con 20 giorni di borsa (le 4 settimane delle crypto); accanto, la soglia 0,80 e il t da 3.
* **Dentro o fuori** (forma B): il segnale si legge a ogni giorno della decisione; None (o un valore non numerico) vuol dire senza il segnale, e si sta fuori. Acceso e senza lo SPY: comprate le azioni intere del 98% del valore del conto alla chiusura della decisione (`verso_pesi`); acceso e già dentro: niente (le azioni si tengono e il peso si muove con il prezzo, senza ribilanciare); spento: venduto tutto. Ordini solo ai cambi, all'apertura del giorno di borsa dopo. Il 2% e i giorni fuori rendono il tasso dei buoni. Da leggere: lo SPY oltre i contanti nei giorni dentro e fuori (dentro: più di metà del conto nello SPY alla chiusura prima).
* **Le date.** Le decisioni cominciano dove le schede le fanno cominciare: le giornaliere dal 4 gennaio 2016 (il primo giorno di borsa del 2016), la I105 da fine gennaio 2016; le storie che servono ai segnali (il VIX dal 1990, le quote di ProShares dal 2006, le aste dal 2015, le chiusure dello SPY dal 2 novembre 2015) si leggono prima. Tutti i dati in più si tagliano al 31 dicembre 2024 appena letti (le aste si chiedono solo fino a lì) e il banco li taglia e li controlla di nuovo.
* **La media μ** (I104): μ(t − 1) = 0,7 × Σ 0,3^k × VIX(t − 1 − k) sulle chiusure del file della CBOE prima di t (i giorni del file, non il calendario del banco), troncata al 2 gennaio 1990 come scrive la scheda; VIX(t) deve avere la data di t (altrimenti senza il segnale, fuori, e si conta); acceso con VIX(t) − μ(t − 1) ≥ 3,0 (l'uguale acceso). Dentro e fuori con le regole della forma B: due salti di fila, si resta dentro.

## I dati

* Decisioni 2263 (2016-01-04 → 2024-12-30, passo giorno); giorni di borsa 2306 (dal 2015-11-02 al 2024-12-31); simboli chiesti 1, senza prezzi 0. **Righe del periodo chiuso tolte appena lette** (barre, chiusure e giorni dal 1° gennaio 2025): 0; dei dati in più della scheda: 0. Righe di giorni fuori dal calendario tolte: 0.
* Decisioni con il segnale acceso 94, spento 2169 (di cui senza il segnale 0); cambi di stato 158.
* Ordini eseguiti 158; senza barra 0; rifiutati per il limite di margine 0; chiusi all'ultimo prezzo perché spariti dal listino 0; uscite rimandate 0; rimasti in mano nessuno. Chiusura di tutto il 2024-12-31.

## L'esame da sola

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2260 (2016-01-08 → 2024-12-31) | 2259 |
| Guadagno totale senza costi / con i costi / costi doppi | +22.0% / +9.2% / -2.3% | +256.1% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.10** (senza costi 0.07) | 0.78 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.11; gruppi 69, di cui 23 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -0.31) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -0.27 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 11 su 32 (34%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.17 / 0.34 / 0.00; -0.10 | 0.90 |
| Volatilità annua | 7.3% | 17.5% |
| Perdita massima dal picco | -16.6% | -33.8% |
| Anno per anno | 2016: +2.9% 2017: +1.7% 2018: +4.4% 2019: +1.2% 2020: -11.4% 2021: +2.2% 2022: -2.8% 2023: +4.9% 2024: +6.9% | 2016: +19.0% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2259 giorni, Newey-West con 7 ritardi): -3.00% l'anno, t -1.41; beta 0.18.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2259 giorni): -0.08 contro 0.78, differenza -0.86, correlazione 0.43, z -2.40 (p a una coda 0.992).
* **Senza il mese migliore** (2024-08, +2.9%): Sharpe -0.15 contro -0.10, t -0.44 contro -0.31; lo SPY senza lo stesso mese 0.78 (con 0.78).

## Per entrare nella miscela

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte -0.13, con i costi doppi -0.30; correlazione con la miscela **0.31** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.76** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte -0.31, senza marzo 2020 -0.03** (soglia 1,3 tutti e due); **miscela nuova più alta nel 3% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Da leggere accanto (non cambiano l'esito)

* **Lo SPY nei giorni dentro e fuori** (dentro: più di metà del conto nello SPY alla chiusura prima; prima dei costi): dentro 94 giorni, SPY oltre i contanti -42.1% l'anno (t -0.69); fuori 2165 giorni, SPY oltre i contanti +16.1% l'anno (t 2.93). La strategia oltre i contanti, con i costi: -0.7% l'anno.
* **Lo Sharpe corretto contato come le crypto dal 27 novembre 2026** (da leggere, non decide; 69 gruppi, nella varianza 46: fuori 23 con il t sotto −3 e 0 con il t sopra +3; lo Sharpe annuo del migliore fra prove senza vantaggio 1.11): con i ritardi regola delle azioni (7): probabilità **0.00** sui 4601 giorni efficaci (rapporto 2.04), t robusto -0.44 → non passerebbe 0,80 e t 3; con i ritardi 20 giorni (20): probabilità **0.00** sui 5832 giorni efficaci (rapporto 2.58), t robusto -0.49 → non passerebbe 0,80 e t 3.
* **I costi pagati**: commissioni 240 dollari, scarto e slittamento 10,568, prestito dei venduti 0 (con i costi doppi 0), chiusura del 2024-12-31 0; in tutto il conto con i costi finisce 10,737 dollari sotto quello senza costi (capitale 100,000; cifre con i contanti a zero, come nel simulatore).
* **I contanti al tasso dei buoni del Tesoro**: contanti in media il 96% del conto; guadagno totale con i costi +9.2% contro -8.3% con i contanti a zero.

## Esito

* **Da sola: bocciata.**
* **Per entrare nella miscela: non entra.**

Se passa uno dei due esami: revisore separato sui conti, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta per famiglia, poi la proposta al proprietario per il demo (`BANCO.md`). Nel conto: 2 prove (l'idea da sola e la miscela).
