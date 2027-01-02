# Prova 50: rottura della prima ora (o mezz'ora) di Londra e di New York

Scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
All'apertura di una piazza arrivano gli ordini accumulati. Chi fornisce liquidità nei primi minuti li assorbe e definisce una fascia. Quando il prezzo ne esce, lo squilibrio è più grande di quanto quella liquidità regga: chi ha venduto il bordo deve ricoprirsi e le protezioni oltre il bordo spingono nello stesso verso. Si segue l'uscita.
**Fonti**: Toby Crabel, «Day Trading with Short Term Price Patterns and Opening Range Breakout», 1990 (fascia di apertura); Mark Fisher, «The Logical Trader», 2002 (fascia di apertura più una distanza, e il prezzo deve restarci). I due libri nascono sui contratti a termine, non sulle valute: portarli sulle valute e sulle due aperture è una scelta nostra. Video trovati, solo come conferma che la regola si usa ancora: «The London & New York ORB Strategy For A Week», YouTube `watch?v=mB41oa2y0-k`; «How to Trade the First 30 Minutes Like a Pro», `watch?v=yueTJHIA978` (visti solo titolo e descrizione, autore e data non verificati).
**Parenti**: forex 9, 10, 14; azioni 37, 89, 124, 126. Domanda diversa: la fascia è il primo tratto di ciascuna delle due aperture delle valute, e si segue l'uscita.

## Dati
Minuti HistData 2016-2024 (`ricerca/dati.py`, ora di Greenwich), prezzo di vendita. Spese `ricerca/spese.py`. Tutto già disponibile. Per le versioni servono i massimi e minimi giornalieri (`dati.giorni`).

## Gruppo di coppie (deciso prima)
* **Gruppo che decide**: le 28 principali e incroci (`coppie.PRINCIPALI + coppie.INCROCI`).
* Altre letture, che non decidono: le altre 20; tutte le 48; ogni coppia da sola (passa solo contando nella probabilità gli Sharpe di tutte le 48).

## Le due sessioni
Londra: apertura alle **8:00 di Londra**. New York: apertura alle **8:00 di New York** (ciascuna con la sua ora legale). Sono due operazioni separate per coppia e giorno: sulla stessa coppia possono essere aperte insieme, anche in versi opposti.

## Versione A (fissata): la prima ora
1. **Fascia**: massimo e minimo del prezzo di vendita nei minuti da 8:00 a 8:59 (ora del posto). Vale se sono presenti almeno 30 minuti su 60; altrimenti quel giorno la sessione si salta.
2. **Segnale ed entrata**: dalle 9:00 alle 11:59, minuto per minuto. Il primo minuto in cui il prezzo di vendita supera il massimo: si compra, a `max(massimo, apertura del minuto)`, più differenza e scarto. Il primo in cui scende sotto il minimo: si vende, a `min(minimo, apertura del minuto)`, meno lo scarto. Una sola operazione per coppia e sessione.
3. Se nello stesso primo minuto sono superati tutti e due i bordi, si conta un giro in perdita (comprato al massimo e venduto al minimo, con le spese).
4. **Protezione** al bordo opposto della fascia, guardata minuto per minuto, anche nel minuto dell'entrata. Comprato: il prezzo di vendita tocca il minimo, si esce a `min(minimo, apertura del minuto)` meno lo scarto. Venduto: il prezzo di vendita tocca il massimo, si ricompra a `max(massimo, apertura del minuto)` più differenza e scarto (a livello di chi compra: massimo per (1 + differenza)).
5. **Nessun obiettivo.** Uscita a tempo: Londra alle **16:00 di Londra**, New York alle **15:00 di New York**, al primo prezzo disponibile da quell'istante.

## Versione B: la prima mezz'ora
Come A, con la fascia da 8:00 a 8:29 (almeno 15 minuti presenti) e le entrate dalle 8:30 alle 11:59.

## Versione C: alla Fisher
1. Fascia: la prima mezz'ora (come B).
2. Distanza `d` = 10% della media di (massimo meno minimo) dei 10 giorni di scambio precedenti (`dati.giorni`). Il 10% è una scelta nostra.
3. Soglie: massimo della fascia + `d` e minimo − `d`.
4. Conferma: le chiusure di tutti i minuti presenti in 15 minuti di orologio di fila (metà della fascia) stanno oltre la stessa soglia, con almeno 10 minuti presenti. Si entra a mercato all'apertura del minuto dopo, purché cominci prima delle 12:00. Conta la prima conferma.
5. Protezione al bordo opposto della fascia (senza `d`); uscita a tempo come A.

## Quote, leva, spese
* Ogni posizione vale **5/56 del conto** (28 coppie per 2 sessioni): con tutto aperto la leva è 5. Per le altre letture: 5/(2 × numero di coppie); coppia da sola 0,5 per sessione.
* Conto 10.000 $. Esposizione massima su una valuta: 7 coppie per 2 sessioni, circa 1,25 volte il conto nello stesso verso.
* Spese: `spese.differenza` una volta per giro, all'ora in cui si compra; `spese.scarto` a ogni ordine; differenza del mercato e scarto per 3 nei 5 minuti dalle 8:30 e 10:00 di New York, dalle 7:00 (dal 2020), 9:30 (prima del 2020) e 12:00 di Londra, e attorno alle riunioni di `banche_centrali.csv` (`forti`). Interessi: nessuna notte, salvo prezzo mancante fino a dopo le 17:00 di New York (allora `spese.notte`).
* Settimane con ora legale diversa: vale sempre l'ora del posto.

## Se manca il prezzo
Fascia con troppi pochi minuti: sessione saltata. Buco dopo la fascia: la rottura si vede al primo minuto presente, e si entra al peggiore fra bordo e apertura. Buco sull'uscita: primo prezzo dopo. Nessun prezzo si riempie. Nei risultati: sessioni saltate per coppia e anno (il 2023 ha buchi).

## Conteggi (2016-2024, `conta.py`, `conteggio.csv`; 28 coppie)
| Fascia | Giorni validi/anno | Rotture/anno per coppia | Rotta dai due lati | Ampiezza mediana | Spesa di un giro |
|---|---|---|---|---|---|
| Londra 60 min | 259 | 249 | 23% | 0,180% | 0,025% |
| Londra 30 min | 259 | 257 | 42% | 0,133% | 0,025% |
| New York 60 min | 253 | 247 | 34% | 0,187% | 0,025% |
| New York 30 min | 253 | 253 | 60% | 0,117% | 0,025% |

## Il conto a mente
A: circa 28 × 496 = 13.900 operazioni l'anno, quota 5/56, spesa 0,025%: le spese da sole valgono circa **31% del conto l'anno**. Serve un guadagno medio lordo di almeno 0,025% a operazione, cioè il 14% dell'ampiezza della fascia. Le fonti non danno un numero per le valute. Ipotesi nostra: con il 20% dell'ampiezza (0,037%) sarebbe circa +15% l'anno; con il 10% circa −9%.
**Come può chiudere in guadagno ogni anno**: solo se le giornate in cui il prezzo parte e non torna ci sono tutti gli anni, in tante coppie, e pagano più di 13.900 spese. Probabilità che passi: bassa, sotto il 10% (giudizio nostro).

## L'esame
Sul 2016-2024, versione A, gruppo delle 28, serie giornaliera del conto su `calendario()` (`ricerca/esame.py`): guadagno netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo le tre versioni di questa prova.
Accanto, senza decidere: mesi in guadagno su 100; perdita peggiore dentro il giorno, minuto per minuto; leva massima raggiunta; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, e il 15 gennaio 2015 calcolato a parte (spese di gennaio 2016); quota di guadagno di ogni valuta; risultato di Londra e di New York separati; conto con la differenza doppia.

## Cosa deve succedere nel 2025-2026
Stesso codice e stessa versione A: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte. Tutti e tre.

## Cosa la farebbe fallire
Guadagno lordo per operazione sotto la spesa; molte rotture che tornano indietro fino al bordo opposto; un solo anno in perdita; guadagno che sparisce con la differenza doppia; guadagno che viene quasi tutto da una valuta o da pochi giorni.
