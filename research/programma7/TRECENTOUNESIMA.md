# Prova 301 (CF): fuori dal lato venduto di F5 le monete con la febbre coreana

Regole della sessione principale del 25 dicembre 2026 (salvate alle 06:15 UTC), **scritte prima di ogni calcolo**. Idea 304 (strategy-scout, 23 dicembre).

**Da dichiarare**
* La prova 114 dice il contrario di quello che questa regola spera: le monete che in Corea **costano** di più rispetto a Binance dopo fanno un po' peggio (Sharpe 0,31 vendendole). Qui si guarda il **volume** in won, mai usato,
  non il prezzo; ma se la moda coreana si sgonfia, togliere quelle monete dalle vendite peggiora F5. Il verso è fissato qui e non si gira dopo.
* Lo spunto viene anche da un fatto visto in avanti (DIA, +175% all'annuncio di Upbit, 23 dicembre 2026): è un caso solo e fuori dal periodo della prova.
* È una modifica di F5: le 2 varianti si sommano a quelle già provate su F5 nel conto delle prove.

## 1. Il perché
* **Chi perde**: i compratori al dettaglio coreani inseguono la stessa moneta tutti insieme, senza badare al prezzo. Mentre comprano, chi è venduto subisce la salita e deve ricomprare. F5 vende le monete con il funding alto, spesso proprio
  quelle di moda: nelle settimane di rialzo il suo lato venduto è quello che perde.
* **Perché il volume e non il prezzo**: il volume in won dice quanta folla c'è adesso; la differenza di prezzo dice quanto ha già pagato (prova 114).
* **Contro**: la moda dura poco; le monete tolte sono poche, quindi l'effetto è piccolo; quasi tutte le modifiche provate su F5 finora non l'hanno migliorata (l'eccezione è la tendenza, prove 278 e 282).
* **Stima**: probabilità 0,08; se riesce circa 60 USDT l'anno su 1.000; **atteso circa 5**. Si prova perché il principio del proprietario è che decidono i dati, e il dato c'è già.

## 2. Dati e periodo
* Solo sviluppo: dal 4 gennaio 2021 al 29 dicembre 2024 (`research/src/vault.py`). Le candele di Upbit si tagliano al 31 dicembre 2024 nel programma, con un controllo.
* Candele giornaliere in won di Upbit con il valore scambiato, abbinate ai perpetui come nella prova 114 (`cinquantaduesima.py`, multipli tolti). La giornata è 00:00-00:00 UTC, come Binance. I mercati chiusi da Upbit non sono nell'elenco:
  si dichiara.
* Il won in dollari: prezzo del Bitcoin in won diviso per quello in USDT, dello stesso giorno.

## 3. Segnale (noto alla chiusura della domenica)
Per ogni moneta venduta da F5 con un mercato in won aperto da almeno 60 giorni:
* **q** = valore scambiato su Upbit negli ultimi 7 giorni, in dollari, diviso per il valore scambiato sul perpetuo di Binance negli stessi 7 giorni;
* **febbre** se q è almeno **2 volte** la mediana dei suoi valori delle 8 domeniche prima (almeno 6 valori) **e** q è almeno il **10%**.
I due numeri sono scelti qui e non si toccano.

## 4. Regola e varianti (2)
La moneta con la febbre esce dal lato venduto quel lunedì; il suo peso va alle altre vendute in proporzione. Il lunedì dopo si ricontrolla. Il lato comprato non cambia.
* **CF-A**: sopra F5. * **CF-B**: sopra F5 con la tendenza e il tetto al 50% (prova 282 B), con il tetto riapplicato dopo.
Motore, 300%, stop di conto, ordini, spese e funding: quelli delle basi (prove 296-297), senza cambiarli.

## 5. Controlli (scritti prima)
* **Cancello 0** (prima dei rendimenti), su CF-A: almeno 60 monete-settimana tolte, in almeno 40 settimane diverse e almeno 8 in ogni anno; altrimenti «inconcludente».
* **Il motivo economico** (decide): fra le monete vendute da F5, il rendimento della settimana dopo di quelle con la febbre meno la media delle altre vendute della stessa settimana deve essere positivo (salgono di più, quindi venderle costa),
  con il limite inferiore dell'intervallo al 95% sopra zero (ricampionamento a blocchi di 4 settimane, 1.000 giri, seme 301). Il rendimento è quello del prezzo, senza funding.
* **A caso**: 500 volte si tolgono ogni settimana lo stesso numero di monete vendute, scelte a caso fra quelle con un mercato in won (seme 301); il composto della variante deve superare il 95° percentile. Decide.

## 6. Esame
Ogni variante contro la sua base, i 5 punti delle prove 278 e 282: (1) composto più alto, e in almeno 3 anni su 4; (2) Sharpe non più basso; (3) discesa oraria non più profonda di oltre 3 punti; (4) l'esame in vigore
(`asticella.esame`) con le 2 varianti nel conto; (5) i due controlli che decidono del punto 5. Se una passa va dal revisore; il periodo chiuso si apre una volta sola dopo.
Si riportano: per anno, monete e settimane tolte, peso medio tolto, guadagno del lato venduto, settimane con il Bitcoin oltre +5% e sotto −5%, le 10 monete-settimana che pesano di più nel risultato, e il risultato senza quelle.

## 7. Consegna
`trecentounesima.py`, `RISULTATI_TRECENTOUNESIMA.md`, `risultati_trecentounesima/`, `research/trials/trecentounesima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiusa al cancello 0 (sessione principale, 25 dicembre 2026; verifica in `verifica_trecentounesima.md`)
**Inconcludente**: 63 monete-settimana tolte (ne servivano 60) in 47 settimane (40), ma nel 2024 le settimane sono **7** e ne servivano 8 (2021: 19, 2022: 9, 2023: 12). «Almeno 8 in ogni anno» si legge con le settimane, il nome che la
precede nella regola: l'altra lettura (monete-settimana) sarebbe passata di zero, e si sarebbe scelta dopo aver visto i numeri. Nessun rendimento è stato calcolato, nessuna variante conta nel registro.
Capito: con questa definizione la febbre coreana tocca il lato venduto di F5 una volta ogni tre o quattro settimane, con una moneta sola e il 7% del peso: anche se il motivo fosse vero, F5 cambierebbe pochissimo.
