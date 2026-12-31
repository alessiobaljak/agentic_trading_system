# Prova 303: i settori dentro il mese (il primo giorno si segue, i due dopo si va contro)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento calcolato da noi.

## Perché dovrebbe funzionare, e la fonte
Fonte: Quantpedia, «Sectoral Intramonth Momentum Cycle: Exploiting Turn-of-the-Month Patterns in Sector ETF Strategies» (https://quantpedia.com/sectoral-intramonth-momentum-cycle/). Il denaro dei fondi si muove a calendario:
a cavallo del mese i soldi nuovi vanno sui settori che sono andati meglio, poi la spinta rientra; prima della fine del mese chi deve far bella figura compra ancora i vincenti. Paga chi è obbligato a comprare in quei giorni.
**Attenzione**: l'autore ha visto i dati fino all'anno scorso compreso: per questa idea il secondo periodo non è pulito, e va scritto nel registro.

Parenti (solo nomi): 11, 2, 85, 259. Domanda diversa: l'ordine dei settori usato in giorni precisi del mese e con il segno che cambia.

## Dati e disponibilità (gratuiti)
I nove fondi di settore XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY più SPY. Prezzi con dividendi: Yahoo (controllato il 31 dicembre 2026: risponde) o Alpaca. Periodo 2016-2024 (il 2015 solo per il primo ordine dei settori).

## Segnale
Ordine dei nove settori per rendimento totale delle ultime 252 sedute: i primi 3 sono i «forti», gli ultimi 3 i «deboli». Si chiama T la prima seduta del mese; D−n è la n-esima seduta prima dell'ultima del mese (D−0 è l'ultima, nota dal calendario di borsa).

## Entrata, uscita, quote (tutto alle aste di chiusura)
* Gamba A (ordine noto alla chiusura di D−0): lunghi i forti e corti i deboli dalla chiusura di D−0 alla chiusura di T.
* Gamba B: lunghi i deboli e corti i forti dalla chiusura di T alla chiusura della terza seduta del mese.
* Gamba C (ordine calcolato alla chiusura di D−11): lunghi i forti e corti i deboli dalla chiusura di D−10 alla chiusura di D−5.
* Per calcolare l'ordine prima dell'asta di chiusura di D−0 si usano i prezzi fino a D−1 (stessa regola per D−10 con D−11).
* Quote uguali; 100% del conto comprato e 100% venduto quando la gamba è aperta; contanti negli altri giorni.

## Versioni (tre; **fissata la V1**)
* **V1 (fissata)**: le tre gambe, lunghi 3 e corti 3.
* V2: le tre gambe, ma al posto dei corti si vende allo scoperto SPY (e nella gamba B si comprano i deboli contro SPY).
* V3: solo le gambe A e B.

Con 10.000 $ tutte le posizioni si aprono (quote da circa 3.300 $).

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto e tassa FINRA; 0,0043 $ per azione per lato alle aste; prestito dei corti 3% l'anno (accanto, informazione, prestito zero); dividendi; margine con chiusura forzata; contanti secondo `stock/ricerca/contanti.py`.

## La lettura, scritta prima
Sulla V1, sul 2016-2024, tutte insieme:
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: l'ordine dei nove settori assegnato a caso ogni mese, stesso calendario (100 giri, seme 303): il criterio 1 passa al massimo 5 volte.
4. Esame intero (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti; t robusto almeno 3; probabilità almeno 0,80. Accanto, gli anni col guadagno composto e i giorni efficaci mai sopra i veri.

Nessun modello stimato.

## Secondo periodo, solo se passa tutto e c'è il PASS del revisore
Dal 1° gennaio 2025, stesso codice, V1: più dello SPY degli stessi giorni con discesa non superiore (periodo già visto dall'autore della fonte).

## Cosa la farebbe fallire
Spinta troppo piccola per battere lo SPY con 200% di esposizione; giorni scelti guardando il passato dall'autore; un anno in perdita.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Quote**: il numero che conta è il conto da 10.000 $, comprati con le frazioni, venduti allo scoperto a quote intere (arrotondate per difetto); la copertura si calcola sulle posizioni che si aprono davvero. Accanto, come informazione, le frazioni anche per i corti.
* **Inizio**: conto e SPY partono dalla stessa seduta, la prima in cui un segnale è possibile; il 2016 si giudica su quei mesi.
* **Prezzi**: rendimenti da chiusura a chiusura con dividendi (Yahoo); accanto, un controllo su 50 sedute a caso con le aste ufficiali di Alpaca.
* **Secondo periodo**: l'autore della fonte l'ha già visto, quindi se la prova passasse la conferma non sarebbe pulita: si scrive nel registro e si chiede al revisore.
