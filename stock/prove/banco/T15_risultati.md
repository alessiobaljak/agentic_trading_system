# Banco di prova — idea T15: risultati

> **TARATURA, non un'idea**: calcolato da `python -m stock.prove.p015t` con le funzioni del banco (`banco.py` non è cambiato); le serie di T15 non sono salvate in `serie/` e non entrano nel conto delle prove. Le attese, scritte prima: `banco/TARATURA_T15.md`.

Calcolato da `python -m stock.prove.banco --idea T15` il 2026-12-08 01:27 UTC con le regole comuni di `BANCO.md` e la scheda `banco/SCHEDA_T15.md` (committate prima del calcolo). Forma **B** (lo SPY dentro o fuori, con la quota data dal segnale, entro il 98%); parametri della scheda: passo settimana; fondo SPY; quota variabile; soglia 0.1; sedute 21; obiettivo 0.16; massimo 1.5; famiglia: taratura (non è un'idea: non entra nel conto delle prove). DTB3 di FRED dal 1954-01-04 al 2026-12-04. **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto: 2 prove (l'idea da sola e nella miscela).

Dal 2016-02-08 al 2024-12-31. Nel conto dell'asticella: 210 serie, tutte oltre i contanti.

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
* **Dentro o fuori** (forma B): il segnale si legge a ogni giorno della decisione; None (o un valore non numerico) vuol dire senza il segnale, e si sta fuori. Gli ordini, la quota del conto nello SPY e i contanti sono quelli della quota che cambia con il segnale (qui sotto). Da leggere: lo SPY oltre i contanti nei giorni dentro e fuori (dentro: lo SPY in mano alla chiusura prima).
* **La quota che cambia con il segnale** (forma B, primo allargamento di `BANCO.md`): a ogni decisione il segnale dà la quota del conto voluta nel fondo (0: fuori); una quota oltre il 98% si riduce al 98% e si conta; un numero sotto zero ferma il programma; None o un valore non numerico: senza il segnale, fuori. **Gli ordini**, all'apertura del giorno di borsa dopo, portano il conto alla quota voluta (azioni intere del valore del conto alla chiusura della decisione, `verso_pesi`) solo se la quota in mano alla chiusura (azioni per la chiusura, diviso il valore del conto) differisce da quella voluta **strettamente di più** della soglia (quella che il segnale dà con `Quota`, o la `soglia` della scheda, 0 se manca), oppure se la quota voluta è zero e il fondo è in mano (si vende tutto). Il resto del conto in contanti al tasso dei buoni.
* **T15 è una taratura, non un'idea** (`banco/TARATURA_T15.md`): rifà la prova 15 sullo SPY con il banco per controllare il banco. Non entra nel conto delle prove: le sue serie non si salvano in `serie/` e l'esito qui sotto non conta; la riga «Nel conto: 2 prove» del testo comune qui non vale.
* **Il segnale di T15** è quello della prova 15 (`strategia_calma`), con gli stessi numeri: 21 sedute, 16% / agitazione tagliata a 1,5, la posizione quota × 98% del conto, la decisione alla chiusura dell'ultimo giorno di borsa della settimana, l'ordine all'apertura dopo, la soglia del 10%.
* **Le differenze dalla prova 15 che il banco non permette di togliere** (quanto pesano: `banco/TARATURA_T15.md`): la quota tagliata al 98% (niente leva: la prova 15 arrivava al 147%); i contanti al tasso dei buoni e niente interesse sul prestito; i costi dello SPY dei titoli non misurati (5 + 2 punti base a ordine invece di 0,185 + 0,5); i prezzi e il calendario dal novembre 2015 (la prima esecuzione a gennaio 2016 invece dell'8 febbraio 2016); la soglia sulle quote invece che sulle azioni intere; senza il segnale fuori invece di fermi; la chiusura del 31 dicembre 2024; l'esame oltre i contanti con il conto di oggi.

## I dati

* Decisioni 469 (2016-01-08 → 2024-12-27, passo settimana); giorni di borsa 2306 (dal 2015-11-02 al 2024-12-31); simboli chiesti 1, senza prezzi 0. **Righe del periodo chiuso tolte appena lette** (barre, chiusure e giorni dal 1° gennaio 2025): 0; dei dati in più della scheda: 0. Righe di giorni fuori dal calendario tolte: 0.
* Decisioni con il segnale acceso 465, spento 4 (di cui senza il segnale 4); cambi di stato 1.
* **Gli allargamenti della forma B**: fondo SPY; il segnale letto alla chiusura del giorno della decisione; quota voluta quando acceso in media 89.1% (da 18.4% a 98.0%); quote oltre il 98% ridotte 311.
* Ordini eseguiti 51; senza barra 0; rifiutati per il limite di margine 0; chiusi all'ultimo prezzo perché spariti dal listino 0; uscite rimandate 0; rimasti in mano nessuno. Chiusura di tutto il 2024-12-31.

## L'esame da sola

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 2240 (2016-02-08 → 2024-12-31) | 2239 |
| Guadagno totale senza costi / con i costi / costi doppi | +196.0% / +193.9% / +194.0% | +268.6% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **0.85** (senza costi 0.86) | 0.81 |
| **2.** Sharpe corretto (soglia 0.80) | 0.24 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.10; gruppi 70, di cui 23 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe 2.55) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | 0.85 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 25 su 32 (78%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 1.01 / 1.02 / 1.01; 0.99 | 0.93 |
| Volatilità annua | 12.8% | 17.5% |
| Perdita massima dal picco | -22.0% | -33.8% |
| Anno per anno | 2016: +18.3% 2017: +19.2% 2018: -4.9% 2019: +25.8% 2020: +5.9% 2021: +26.4% 2022: -15.3% 2023: +24.3% 2024: +23.6% | 2016: +23.1% 2017: +21.7% 2018: -4.5% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

* **L'alfa contro lo SPY** (oltre i contanti, 2239 giorni, Newey-West con 7 ritardi): +1.17% l'anno, t 0.82; beta 0.69.
* **Lo Sharpe contro quello dello SPY come differenza** (Jobson e Korkie con la correzione di Memmel, 2239 giorni): 0.86 contro 0.81, differenza +0.04, correlazione 0.94, z 0.37 (p a una coda 0.354).
* **Senza il mese migliore** (2020-11, +8.4%): Sharpe 0.79 contro 0.85, t 2.35 contro 2.55; lo SPY senza lo stesso mese 0.75 (con 0.81).

## Per entrare nella miscela

Giorni in comune con la miscela della prova 25 dal 2016-11-01 al 2024-12-31 (2054), tutto oltre i contanti: Sharpe della parte 0.80, con i costi doppi 0.80; correlazione con la miscela **0.96** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.86** contro 0.87 della miscela e 0.76 del tenere lo SPY; **t dello Sharpe della parte 2.55, senza marzo 2020 2.86** (soglia 1,3 tutti e due); **miscela nuova più alta nel 34% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Da leggere accanto (non cambiano l'esito)

* **Lo SPY nei giorni dentro e fuori** (dentro: SPY in mano alla chiusura prima; prima dei costi): dentro 2239 giorni, SPY oltre i contanti +14.2% l'anno (t 2.42); fuori 0 giorni. La strategia oltre i contanti, con i costi: +10.9% l'anno.
* **Lo Sharpe corretto contato come le crypto dal 27 novembre 2026** (da leggere, non decide; 70 gruppi, nella varianza 47: fuori 23 con il t sotto −3 e 0 con il t sopra +3; lo Sharpe annuo del migliore fra prove senza vantaggio 1.10): con i ritardi regola delle azioni (7): probabilità **0.23** sui 2435 giorni efficaci (rapporto 1.09), t robusto 2.66 → non passerebbe 0,80 e t 3; con i ritardi 20 giorni (20): probabilità **0.23** sui 2451 giorni efficaci (rapporto 1.09), t robusto 2.67 → non passerebbe 0,80 e t 3.
* **I costi pagati**: commissioni 52 dollari, scarto e slittamento 1,020, prestito dei venduti 0 (con i costi doppi 0), chiusura del 2024-12-31 193; in tutto il conto con i costi finisce 2,038 dollari sotto quello senza costi (capitale 100,000; cifre con i contanti a zero, come nel simulatore).
* **I contanti al tasso dei buoni del Tesoro**: contanti in media il 14% del conto; guadagno totale con i costi +193.9% contro +188.3% con i contanti a zero.
* **La taratura con la prova 15** (da leggere, `banco/TARATURA_T15.md`): Sharpe sui rendimenti grezzi con i costi e i contanti a zero (il conto della prova 15) **0.99** contro 0.93 del tenere lo SPY dal 2016-02-08; sui giorni della prova 15 (dal 2016-02-08) **0.99** contro 0.93 (la prova 15: 0.95 contro 0.93, con la leva). Ordini 51 (vendite 24; la prova 15 126 e 59); investito in media il 86% del conto (la prova 15 il 114%); quote oltre il 98% ridotte 311 su 469 decisioni; costi dello SPY 5.00 + 2.00 punti base a ordine (la prova 15 0.185 + 0.5).

## Esito

* **Da sola: bocciata.**
* **Per entrare nella miscela: non entra.**
* **T15 è una taratura**: l'esito qui sopra non conta e non entra nel conto delle prove; si legge solo il confronto con la prova 15 (`banco/TARATURA_T15.md`).

Se passa uno dei due esami: revisore separato sui conti, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta per famiglia, poi la proposta al proprietario per il demo (`BANCO.md`). Nel conto: 2 prove (l'idea da sola e la miscela).

## La taratura: la prova 15 rifatta

Rendimenti grezzi (lo Sharpe della prova 15: media su deviazione dei rendimenti giornalieri × √252) dalla prima esecuzione al 31 dicembre 2024; «giorni della prova 15»: dall'8 febbraio 2016. Le attese, scritte prima del calcolo: `banco/TARATURA_T15.md`.

| | Dal | Sharpe con i costi (costi doppi; senza costi) | SPY stessi giorni | Dall'8 feb 2016: conto / SPY | Ordini (vendite) | Guadagno senza costi / con i costi / costi doppi | Perdita massima |
|---|---|---|---|---|---|---|---|
| Prova 15 pubblicata (`P015_risultati.md`) | 2016-02-08 | **0.95** (0.85; —) | 0.93 | 0.95 / 0.93 | 126 (59) | +282.9% / +236.3% / +194.9% | -24.2% |
| A. Il codice della prova 15 com'era (leva fino a 1,5, interesse 6%, prezzi e calendario dal 2016, i suoi costi) | 2016-02-08 | **0.95** (0.85; 1.04) | 0.93 | 0.95 / 0.93 | 126 (59) | +282.9% / +236.3% / +194.9% | -24.2% |
| C. Come A senza leva (quota al massimo 1, cioè il 98% del conto) | 2016-02-08 | **1.01** (1.01; 1.01) | 0.93 | 1.01 / 0.93 | 54 (26) | +195.3% / +195.1% / +194.7% | -21.9% |
| B. Il codice della prova 15 senza leva, con il calendario, i prezzi, i costi e la chiusura finale del banco | 2016-02-08 | **1.00** (0.99; 1.01) | 0.93 | 1.00 / 0.93 | 54 (26) | +195.3% / +193.1% / +186.6% | -22.0% |
| T15 nel banco, contanti a zero | 2016-02-08 | **0.99** (0.99; 1.00) | 0.93 | 0.99 / 0.93 | 51 (24) | +190.3% / +188.3% / +188.4% | -22.0% |
| T15 nel banco, contanti al tasso dei buoni | 2016-02-08 | **1.01** (1.01; 1.02) | 0.93 | — | 51 (24) | +196.0% / +193.9% / +194.0% | -22.0% |
| T15 nel banco, oltre i contanti (l'esame) | 2016-02-08 | **0.85** (0.85; 0.86) | 0.81 | — | — | — | — |

* **Il codice della prova 15 (B) e il banco (T15) sugli stessi prezzi, con gli stessi costi**: ordini uguali per giorno e quantità 6 (B 54, T15 51); il primo giorno diverso 2016-07-11: alla decisione prima la quota in mano era a 9.97% del conto da quella voluta (la soglia 10%) e un'azione valeva il 0.19% del conto → **al bordo della soglia**, come atteso (le due soglie differiscono solo lì). Sharpe con i contanti a zero: B 1.004, T15 0.995.
* **Come leggerla**: il banco fa i conti giusti se A ritrova la prova 15 pubblicata (lo stesso codice sugli stessi prezzi) e se T15 a contanti zero ritrova B (lo stesso segnale; gli ordini si separano solo al bordo della soglia, dove le azioni intere della prova 15 e le quote del banco danno risposte diverse, e da lì i due conti vanno per strade vicine). Da A a C pesa la leva; da C a B il gennaio 2016 in più, i costi dello SPY del banco e la chiusura finale; da T15 a contanti zero a T15 al tasso i contanti; da qui all'esame il tasso dei buoni tolto. Quote oltre il 98% ridotte 311 su 469 decisioni; senza il segnale 4.
