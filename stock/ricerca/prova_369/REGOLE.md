# Prova 369: tutti gli indicatori tecnici fra di loro sulle singole azioni

Scritta il 2 gennaio 2027 da chi cerca le idee, prima di ogni calcolo. Nessun rendimento è stato guardato. Numeri: 369.

## Perché, e la fonte
* Idea del proprietario (2 gennaio 2027), con le sue parole: «prova tutti gli indicatori tecnici tra di loro»; «ragiona come un intelligenza che è in grado di fare calcoli e relazioni molto più complesse».
* Il perché economico è debole e si dice: gli indicatori vedono solo prezzo e volume. Dove funzionano, paga chi ha fretta di comprare o vendere (rimbalzi) e chi si adegua piano (tendenze). Nessuno studio promette un guadagno:
  la letteratura (Sullivan, Timmermann e White 1999; Bajgrowicz e Scaillet 2012) avverte che le regole tecniche scelte sul passato spesso non durano. Probabilità di passare: bassa, circa 5-8 su 100 (giudizio di chi scrive, non un conto).
* Parenti, solo i nomi: forex 44 (la stessa domanda su un altro mercato), azioni 18, 19, 38 (famiglie di segnali), azioni 365 (formule trovate da un programma, su fondi), azioni 368 (modello che impara, relazioni fra titoli).
  La domanda diversa: **condizioni classiche unite a una, due e tre, a eventi, sulle singole azioni, scelte ogni anno solo sul passato**.

## Dati (già in casa, gratuiti)
* Azioni: `ricerca/dati/p176d_barre.parquet` (apertura, massimo, minimo, chiusura corrette, volume, chiusura grezza), 2016-2024; buchi riempiti come fa `ricerca/prova_272/completa.py`; `correggi()` di `ricerca/rettifiche.py`; via le barre a volume zero, i titoli di prova della borsa e i fondi (elenco proprio).
* Fondi per la scelta prima del 2016: i 9 di settore (`yahoo_XL*.csv`), 17 paesi (`p28_yahoo_EW*.csv`), SPY, QQQ, IWM, DIA (`yahoo_*.csv`): 30 serie, 127.912 giorni-fondo nel 1999-2015 (contati). Apertura, massimo e minimo si moltiplicano per AdjClose/Close.
* SPY e interessi sui contanti: file di casa (`SPY.csv`, `p61_fred_DTB3.csv`).

## Universo
Ogni giorno i primi 1.000 titoli per mediana degli scambi in dollari delle 60 sedute precedenti, prezzo grezzo da 5 $, almeno 252 sedute di storia.

## I mattoni (40, tutti noti alla chiusura del giorno t)
RSI a 2 giorni <10, >90; RSI a 14 <30, >70; posizione della chiusura nel giorno (C-min)/(max-min) <0,2, >0,8; chiusura sotto, sopra le bande di Bollinger (20, 2); MACD (12, 26, 9) che oggi incrocia in su, in giù; stocastico a 14 <20, >80; CCI a 20 <-100, >100;
indice dei flussi a 14 <20, >80; chiusura sopra, sotto la media a 50; sopra, sotto la media a 200; media a 50 sopra quella a 200; chiusura al massimo, al minimo di 20 giorni; entro il 5% del massimo di 252; tre chiusure di fila in giù, in su; apertura oltre il 2% sopra, sotto la chiusura prima;
volume oltre 2 volte, sotto metà della media dei 20 giorni prima; giornata più stretta delle ultime 7; giornata dentro quella prima; ADX a 14 >25; giornata larga oltre 2 volte l'ampiezza media (20) di ieri; chiusura sotto, sopra la media esponenziale a 20 meno, più 2 ampiezze medie;
SPY sopra, sotto la sua media a 200; RSI a 2 giorni dello SPY <10; il titolo ha fatto peggio dello SPY di oltre 5 punti in 5 sedute.
Formule: quelle di `ricerca/dati/p369/tmp/conta2.py` (medie di Wilder per RSI, ADX e ampiezza).

## Le regole cercate
Un mattone, due o tre insieme (10.700 combinazioni), per quattro uscite: chiusura della 1ª, 3ª, 5ª, 10ª seduta (la 1ª è il giorno d'entrata). Circa 42.800 regole, solo in acquisto. Entrata all'apertura di t+1.
Rendimento in eccesso di un caso = titolo (apertura t+1, chiusura d'uscita) meno SPY negli stessi istanti, meno 0,10%.

## La scelta, ogni 1° gennaio dell'anno Y (solo casi chiusi prima di Y)
* Blocco F: i 30 fondi, 1999-2015. Blocco S: le azioni, 2016 fino a Y-1 (vuoto per il 2016).
* Si tengono le regole con eccesso netto medio positivo in F e, dal 2017, anche in S; almeno 100 casi in F e, in S, 300 casi su 100 giorni diversi.
* Voto: t dell'eccesso medio per giorno (Newey-West, ritardi = giorni tenuti), su S dal 2017, su F per il 2016.
* Si prendono le prime 20 in ordine di voto, saltando chi ha oltre il 50% dei casi in comune (indice di Jaccard) con una già presa. Se nessuna regola passa, quell'anno non si compra.

## Il conto (10.000 $)
20 posti da 5% del conto. Ogni mattina si guardano i titoli con una delle 20 regole vera alla chiusura prima e non già in mano; si riempiono i posti liberi in ordine di numero di regole vere, poi di scambi. L'uscita è quella della regola col voto più alto fra le vere.
Ordini a mercato validi per il giorno (quindi frazioni ammesse: nessuna posizione impossibile per il capitale).

## Versioni (tre; la A è fissata)
* **A**: con SPY sopra la media a 200 (chiusura di t) i soldi liberi stanno nello SPY e le azioni non sono coperte; con SPY sotto, soldi liberi nei contanti e SPY venduto allo scoperto per il valore delle azioni in mano (quote intere).
* **B**: sempre coperta con lo SPY, soldi liberi nei contanti.
* **C**: come A, ma regole scelte una volta sola su F (1999-2015) e mai più cambiate.

## Spese
`stock/README.md`: 0,02% per lato su SPY e sulle 100 azioni più scambiate, 0,05% sulle altre; tasse di vendita; SPY venduto: prestito 3% l'anno e dividendi pagati; la versione con prestito zero accanto, solo per informazione. Nessun debito oltre il 100% di acquisti.

## Conto a mente
20 posti, tenuta media 5 sedute, occupati per l'80%: circa 800 operazioni l'anno x 5% del conto x 0,25% di eccesso netto (ipotesi, non viene da uno studio) = circa +10 punti sopra lo SPY. Se l'eccesso vero è sotto lo 0,05% la strategia non serve.
In un anno di borsa in forte calo le azioni sono coperte quando lo SPY è sotto la media a 200: può chiudere in guadagno se le regole scelte battono lo SPY; il rischio è il tratto fra il massimo e la rottura della media.

## Casi (contati sul 2023, nessun rendimento)
250.000 righe titolo-giorno in 250 sedute. Delle 40 regole a un mattone tutte hanno almeno 500 casi; delle 780 a due, 598; delle 9.880 a tre, 3.592 (2.580 mai vere: contraddizioni). Regola di prova (RSI 2 <10, sopra la media a 200, volume oltre 2 volte): 935 casi;
10 letti a mano (ET 15/3, IR 23/6, SPGI 27/7, AI 7/9, VRTX 16/11, LECO 26/4, BLD 21/9, RIG 22/2, VOYA 3/5, CX 12/9): tutti con calo netto negli ultimi giorni e chiusura sopra la media. Minimo richiesto: 2.000 operazioni in 9 anni nella A.

## Lettura, scritta prima
1. A: più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato, 100 volte: stessi giorni, stesso numero di entrate e stesse tenute, titoli presi a caso dall'universo; il criterio 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): nessun anno 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
**Per passare il 2025-2026** (stesso codice, scelta al 1/1/2025 e al 1/1/2026 coi soli dati di prima): netto positivo, più dello SPY con discesa non peggiore.
**La fa fallire**: un punto qui sopra; regole scelte che l'anno dopo hanno eccesso netto vicino a zero; tutto il guadagno da un solo anno.

## Per chi calcola
Il conto delle regole si fa con maschere di vero e falso (un processo, memoria sotto 2 GB): prima le 10.700 maschere una alla volta, sommando per giorno. Riportare per ogni anno le 20 regole scelte e il loro eccesso nell'anno dopo. Tre righe in `varianti.csv`, non 42.800.
