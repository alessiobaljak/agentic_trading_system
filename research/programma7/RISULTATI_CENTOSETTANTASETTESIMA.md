# Risultati della prova 177 (la folla di Polymarket, verso contrario)

## Riepilogo
**Il cancello 0 non passa: la prova si ferma, nessun rendimento calcolato.** Settimane con il segnale (dal 5 maggio 2025 al 23 novembre 2026, 82 lunedì):
variante A (almeno 3 monete su 4) **14**; variante B (Bitcoin) **40**; soglia 60. Per moneta nel periodo: BTC 40, ETH 25, SOL 14, XRP 9.
Conto: +1 (340 -> 341), perché si è fermata al cancello 0. Le due varianti non sono state eseguite.

Testo per il proprietario: «Ho scaricato tutti i mercati di previsione di Polymarket su Bitcoin, Ether, Solana e XRP (1.962 mercati, 93 eventi, gratis).
Funzionano, ma servono quasi sempre due livelli di prezzo, uno al +10% e uno al -10%, e quasi ogni settimana ne manca uno: i livelli sono lontani
fra loro e quelli già toccati nel mese spariscono. Così le settimane utili sono solo 14 (con tre monete) e 40 (solo Bitcoin), invece delle 60 richieste.
La prova si ferma qui, senza guardare nessun guadagno. Non è una bocciatura della folla: sono dati troppo radi per misurarla.»

Testo proposto per la riga 177 del registro: «177 | la folla di Polymarket (verso contrario) | FERMATA al cancello 0: pochi dati (settimane utili 14 per A e 40 per B, soglia 60; anche con la lettura più larga solo 25 e 51) | +1 prova (341) | nessun rendimento calcolato | dati e scarico in research/polymarket/, trials/centosettantasettesima.csv».

## La prova come è scritta e scala di tempo
Regole `research/programma7/CENTOSETTANTASETTESIMA.md` (commit 72166eb0): segnale ogni lunedì 00:00 UTC, Lr = (u − d)/(u + d) con u e d
interpolati (log del livello) a +10% e −10% dello spot; A = short Lr più alto, long Lr più basso (almeno 3 monete su 4), metà capitale per gamba;
B = solo BTC, terzo alto short, terzo basso long. Scala di tempo: settimana (lunedì 00:00 -> lunedì 00:00). «Cancello 0: meno di 60 settimane
-> la prova si ferma, si consegna solo il conteggio e il motivo».

## Implementazione
`research/polymarket/scarica.py` (elenco, prezzi a 1 ora in pezzi da 14 giorni, 4 richieste alla volta con pausa), `research/programma7/centosettantasettesima.py`
(`cancello` fatto; `varianti` pronte ma non eseguite, il programma rifiuta di partire con il cancello chiuso). Dati in `research/data/polymarket/`
(eventi.json.gz, prezzi/<evento>.json.gz; fuori da git). Segnali e conteggi: `research/programma7/risultati_centosettantasettesima/` (segnali.csv.gz, cancello0.json).
Il commit non c'è ancora: i file sono non committati (lo fa la sessione principale).

## Varianti provate
0 varianti di rendimento. Registro `research/trials/centosettantasettesima.csv`: `cancello0` (lettura delle regole) e
`cancello0_controllo_livelli_colpiti` (solo conteggio, lettura più larga, non è la regola).

## Risultati
| Lettura | Primo lunedì con 3 monete | Settimane A | Settimane B | BTC / ETH / SOL / XRP |
|---|---|---|---|---|
| Regole (livello senza prezzo entro 1 h 5 min prima delle 00:00 = assente) | 2025-05-05 | 14 | 40 | 40 / 25 / 14 / 9 |
| Più larga (livello già toccato tenuto all'ultimo prezzo; non è la regola) | 2025-04-21 | 25 | 51 | 51 / 32 / 25 / 21 |
Rendimento, discesa, Sharpe, costo medio: non calcolati (cancello chiuso).
Motivi dei lunedì senza Lr (tutte le monete, 357 casi): manca il livello +10% e/o −10% fra quelli con prezzo: solo su 56, solo giù 77, tutti e due 224.

## Variante migliore e sensibilità
Non applicabile.

## Anomalie e possibili errori di motore o dati
- Nessun errore di rete o di dati: 1.962 mercati scaricati senza errori, prezzi orari densi (nessun buco oltre 2 ore nel campione guardato).
- Causa del conteggio basso, verificata a mano (BTC, 13 e 20 gennaio 2025): i livelli sono ogni 5.000 dollari e quelli già toccati nel mese
  restano senza prezzi dopo il giorno in cui si risolvono (l'ultimo punto è 0,9995), quindi con spot 94.500 il livello +10% (104.000) cade sotto il livello più basso rimasto (105.000).
  Non è un errore del codice: è come sono fatti i mercati e come dice la regola («livello assente»).
- Eventi in più rispetto al brief: i mercati di BTC ed ETH di marzo 2025 hanno titolo «hit by March 31?» (non «in March»); non ci sono mercati mensili di BTC per dicembre 2025 (c'è solo quello annuale) né XRP gennaio 2025 e novembre 2024 (nell'elenco trovato).
- Il controllo dei dati `buchi_archivio` ha riscritto `research/programma6/buchi_archivio.json` (modifica non mia, da non committare se non voluta); 3 monete con giorni mancanti, non le nostre.

## Varianti non previste che proporrei (non eseguite)
1. Lettura dei livelli già toccati come probabilità 1 fino alla fine del mese e interpolazione più larga: anche così 25 e 51 settimane, non basta.
2. Usare i mercati settimanali di Polymarket («What price will Bitcoin hit July 14-20?»), molto più fitti: esistono da luglio 2025 (ho visto l'elenco fino a dicembre 2025, il resto non verificato), ma sono un'altra prova con regole nuove (orizzonte 1 settimana, livelli diversi).
3. Calcolare il segnale solo con lo spot e la probabilità del livello più vicino (un solo livello per lato): regola nuova.

## Domande aperte
1. Il cancello conta A e B separati: se B passasse e A no, si fermava lo stesso? (qui falliscono entrambi: la domanda non serve).
2. Letture scelte: «ora del segnale» = ultimo prezzo entro 3.900 secondi prima delle 00:00; fine mese = ultimo giorno del mese (data, non ora); evento di marzo 2025 «by March 31» incluso; eventi settimanali, annuali e «before» esclusi; livelli doppi: vince il volume maggiore; volume minimo 50.000 sull'evento. Nessuna cambia il risultato (la lettura più larga resta sotto 60).
3. Dal 7 dicembre lo scarico in avanti: `python3 -m research.polymarket.scarica nuovi` (rifà l'elenco e i prezzi); con il cancello chiuso non serve finché non si decide cosa fare.
