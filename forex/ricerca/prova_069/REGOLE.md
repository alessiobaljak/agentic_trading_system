# Prova 69: le valute con l'interesse più alto comprate solo di giorno, senza la notte

Area forex. Regole scritte il 2 gennaio 2027, prima di ogni rendimento. Idea in coda.

## Perché potrebbe funzionare, e la fonte
* Ingomar Krohn, Philippe Mueller, Paul Whelan, «FX Premia Around the Clock», bozza di dicembre 2018 ([versione per la conferenza](https://topcat.aeaweb.org/conference/2019/preliminary/paper/QQ73KSH8)). Nove valute contro il dollaro, gennaio 1994 - dicembre 2017, «giorno» dalle 8:00 alle 17:00 di New York. Il terzo di valute con l'interesse più alto rende **6% l'anno di giorno e −3,05% di notte** (rendimento in più sul dollaro, con la quota di interesse del tratto, prima delle spese). Del guadagno della differenza dei tassi (4,33% l'anno) il 75% nasce di giorno.
* La versione pubblicata (Journal of Finance, 2024, «Foreign Exchange Fixings and Returns around the Clock») tiene il disegno a forma di W attorno ai cambi di riferimento e segnala che si è indebolito verso la fine del campione.
* Chi paga: chi si copre o converte in dollari nelle ore di lavoro americane e chi tiene il rischio della notte (Breedon e Ranaldo sulle ore d'ufficio; Krohn, Mueller e Whelan).
* Parenti nel registro: forex 3 («Il dollaro attorno ai cambi di riferimento europei») e forex 24 («Ogni valuta scende nelle ore d'ufficio di casa sua»). **Domanda diversa**: lì il verso è fissato dall'ora e dal paese, qui è la differenza dei tassi a decidere quali valute si comprano.

## Avvertenza scritta prima
Chi chiude prima delle 17:00 **non incassa l'interesse della notte**: gli resta solo il movimento del prezzo. Nello studio il guadagno di giorno del paniere alto è circa 6% l'anno prima delle spese, di cui una parte è interesse attribuito alle ore. Fra il 2016 e il 2024 il paniere alto ha avuto quasi lo stesso interesse del dollaro (media per anno fra −0,64 e +1,1 punti, contata su `tassi.csv`). Il conto a mente qui sotto dice che le spese mangiano tutto. La prova è in fondo alla lista per guadagno atteso.

## Dati (tutti già in casa)
Prezzi a un minuto 2016-2024 (`ricerca/dati.py`), tassi ufficiali (`spese.tassi()`, spostati di un giorno: noti), spese (`ricerca/spese.py`).

## Gruppo deciso prima
Le nove valute contro il dollaro dello studio: AUD, CAD, CHF, EUR, GBP, JPY, NOK, NZD, SEK.

Composizione contata (solo tassi): ci stanno quasi sempre AUD, CAD e NZD; la sterlina nel 2022-2024; la corona norvegese a tratti. Non sono tre scommesse diverse: la posizione è soprattutto contro il dollaro.

## Segnale
Il giorno G (da lunedì a venerdì) si prendono i tassi di `spese.tassi()` alla data G (cioè quelli del giorno prima) e si ordinano le nove valute dal tasso più alto. A parità vale l'ordine alfabetico. Il segnale è noto alle 00:00.

## Versioni (tre; la fissata è la A)
* **A (fissata)**: si comprano contro il dollaro le **tre** valute col tasso più alto, 1 volta il conto ciascuna (leva totale 3).
* **B**: si comprano contro il dollaro **solo le valute, fra le nove, col tasso strettamente più alto di quello americano**; leva totale 3 divisa in parti uguali, al massimo 1 per valuta. Nessuna sopra il dollaro: si sta fermi.
* **C**: le tre col tasso più alto comprate e le tre col tasso più basso vendute, tutte contro il dollaro, 0,8 ciascuna (leva totale 4,8).

## Entrata e uscita
* Entrata: primo prezzo dalle **8:00 di New York** (con la sua ora legale), a mercato. Se manca entro 5 minuti, quella coppia quel giorno salta.
* Uscita: primo prezzo dalle **15:55 di New York** dello stesso giorno. Se manca, primo prezzo dopo; se si passano le 17:00 si conta la notte con `spese.notte` e si scrive quante volte è successo.
* Nessuna protezione e nessun obiettivo.
* Comprare la valuta significa comprare AUDUSD, NZDUSD, EURUSD, GBPUSD e vendere USDCAD, USDCHF, USDJPY, USDNOK, USDSEK. La differenza fra i prezzi si paga una volta per giro, all'ora in cui si compra (le 8:00 nel primo caso, le 15:55 nel secondo); lo scarto a ogni ordine. Vale `forex/README.md` per tutto il resto.

## Letture in più (non decidono)
La stessa regola su **ognuna delle 48 coppie**, 1 volta il conto: si compra il lato col tasso più alto e si vende quello col tasso più basso, 8:00-15:55 di New York; tassi uguali, fermi. Una coppia passa da sola solo se supera l'esame contando nella probabilità tutte le coppie e tutte le versioni provate. Per la lira turca venduta vale il conto con l'interesse più alto di 20 punti (qui conta solo se un'uscita passa la notte).

## Controlli sui dati, con la soglia (se uno fallisce ci si ferma prima dei rendimenti)
1. Coppie-giorno saltate per prezzo mancante (entrata o uscita nello stesso giorno), sul gruppo della A: al massimo 8% in ogni anno tranne il 2023, al massimo 35% nel 2023.
2. Spesa di un giro su EURUSD alle 8:00 di New York (`spese.differenza` più due scarti), media 2016-2024: fra 1,0 e 2,0 punti base (contata: 1,44; AUDUSD 2,49; NZDUSD 2,81; USDCAD 1,97).
3. Controllo a mano di un acquisto diretto, uno rovesciato (USDCAD) e una composizione del paniere contro `tassi.csv`.

## Conto a mente
Circa 250 giorni l'anno e tre posizioni da 1 volta il conto. Studio: 6% l'anno di giorno su 1 volta il conto, meno circa 0,8 di interesse che noi non incassiamo, circa 5% di prezzo. Spese: 250 × circa 2,4 punti base = **6%**. Risultato atteso circa **−1% a leva 1, −3% a leva 3**, anche se lo studio ha ragione sul 1994-2017.

Come può chiudere in guadagno ogni anno: solo se di giorno le tre valute salgono contro il dollaro più di 2,4 punti base in media in ogni anno, cioè più che nello studio. Probabilità di passare l'esame stimata: **sotto il 3%**.

## Esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno del 2016-2024 in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 sulla sola serie della strategia, contando solo le tre versioni (`ricerca/esame.py`). Accanto, senza decidere: mesi in guadagno su 100; guadagno medio per posizione prima e dopo le spese; i giorni 15 gennaio 2015 (serve il 2015, solo per informazione, se i tassi lo permettono), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; perdita peggiore dentro il giorno; conto con la differenza doppia.

## 2025-2026 (solo se passa)
Stesso codice, versione fissata: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Guadagno medio per posizione prima delle spese sotto i 2,4 punti base; un solo anno in perdita (il più probabile: 2018 o 2022, dollaro in salita).
