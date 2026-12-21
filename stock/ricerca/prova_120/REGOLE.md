# Prova 120: miscela a leva delle serie con Sharpe sopra lo SPY (regole scritte prima del calcolo, 21 dicembre 2026)

**Dichiarazione 1: nessun segnale nuovo.** Si miscelano serie già salvate (elenco fisso sotto, scelto da `stock/ELENCO_PROVE.md` **prima della 119** e senza guardare i risultati della 119) e si decide solo quanto conto è investito in ciascuna e quanta leva.
**Dichiarazione 2: il periodo chiuso di tutte le serie dell'elenco è GIÀ STATO APERTO** (`CHIUSO_TUTTE.md`). Il giudizio vero è il 2016-2024; il 2025-2026 si riporta soltanto (non pulito, non entra nel criterio).
**Dichiarazione 3: la scelta dell'elenco guarda il 2016-2024** (Sharpe della versione migliore di ogni prova, scelta dopo averle viste): è una selezione favorevole, dichiarata; il controllo a pesi a caso (sotto) usa lo stesso elenco.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: fare più dello SPY in rendimento; la 118 ha mostrato che la leva fissa 2 sulle sette promosse dà 19,8% con discesa −24,6% contro 14,7% e −33,7% dello SPY. Mancano la **miscela più larga**
  (tutte le serie con Sharpe sopra lo SPY, non solo le promosse) e la leva guidata dalla **volatilità dello SPY** (non da un bersaglio fisso come nella 118).
* **Fonti**: Moreira e Muir 2017, *Journal of Finance* (leva inversa alla volatilità recente); Harvey, Hoyle, Korgaard, Rattray, Sargaison e Van Hemert 2018, «The Impact of Volatility Targeting», *Journal of Portfolio Management*
  (il bersaglio di volatilità aiuta le attività rischiose, meno le altre); Maillard, Roncalli e Teïletche 2010, «The Properties of Equally Weighted Risk Contribution Portfolios», *Journal of Portfolio Management* (pesi inversi alla volatilità);
  DeMiguel, Garlappi e Uppal 2009, *Review of Financial Studies* (pesi uguali spesso battono ottimizzazioni: perciò sono una variante). Valore proprio: se le serie hanno rendimenti poco correlati la miscela ha volatilità molto minore della media,
  e la leva la riporta a quella dello SPY: il rendimento sale senza salire la discesa.
* **Chi perde dall'altra parte**: ogni serie ha il suo (chi paga la posizione affollata, i flussi forzati, chi vende la paura); la miscela non crea vantaggio, usa meglio quello esistente.
* **Stima del guadagno** (non misura): miscela con leva a volatilità SPY: 16-22% l'anno sul conto, discesa circa −20/−28% (la 118 su sette serie: 19,4% e −18,8% con bersaglio 15%);
  probabilità circa 40% che superi lo SPY (14,4%) con discesa minore nel 2016-2024, circa 10% che passi l'esame (anni positivi e t da 3 dipendono dalle serie, non dalla leva). **Guadagno atteso circa 0,8.**
* **Cercato nel registro**: 28, 29 (miscele di segnali), 61, 73 (miscela di scommesse), 118 (sette in parti uguali, leva 2 o per volatilità): la 120 è nuova per l'elenco più largo (20 serie), i pesi inversi alla volatilità a 252 giorni, la leva guidata dallo SPY e il controllo a pesi a caso.

## L'elenco fisso delle 20 serie (Sharpe oltre i contanti sopra 0,73 = SPY, righe di `ELENCO_PROVE.md` del 20 dicembre; file, colonna e tipo come in `prova_119/elenco.csv`)
13 (E, 1,17), 19 (E, giornata, 0,81), 20 (C0, 0,91), 22 (E, 0,97), 34 (C0, 1,08), 35 (C0, 0,82), 36 (C0, 0,90), 40 (C0, 0,98), 41 (C0, 0,87), 50 (C0, 0,74), 55 (C0, 0,77), 56 (C0, 0,74), 60 (C1, 0,86), 62 (C1, 0,78),
64 (C1, 0,83), 69 (C1, 0,92), 85 (C1, 0,74), 88 (E, 1,00), 96 (C0, 0,91), 116 (C0, 0,79).
**Escluse dalla soglia e perché**: 46 (solo mensile), 76 (da rifare dopo i tipi, miscela di 66 e 67), 109 (bocciata dal revisore: il conto poteva andare sotto zero). Nessuna serie si aggiunge né si toglie dopo. L'elenco è quello di `ELENCO_PROVE.md` (incarico del proprietario): le serie delle prove 86, 89, 91 e 117 hanno Sharpe sopra 0,73 in `varianti.csv` ma non stanno in quella tabella (la 89 V2 non ha nemmeno la serie salvata) e **restano fuori**, scritto qui prima del calcolo; si possono aggiungere in una prova successiva.
Nota: la 69 ha put calcolate con Black-Scholes (discesa −44%, non eseguibile con ordini veri come scritto): resta nell'elenco e **accanto** si scrive la miscela senza di lei (non è una variante).

## Il conto di ogni serie (come la 118: `stock/ricerca/prova_118/prova.py`, `rendimento(...)`)
Tipi e contabilità come in `prova_119/REGOLE.md` («Contabilità della leva»): **E** = contanti + L × serie; **C0** = L × r − 6,75%/360 × max(0, L × lunga − 1) con i contanti una volta sola; **C1** = i contanti dentro nei giorni fermi si tolgono una volta sola.
Per la 96 e la 116 si legge `posizioni.csv`; per la 116 si toglie il prestito al 3% dentro la serie e si rimette al 6,75%. Costi e prestito dei corti scalano con la leva totale.
Periodo comune: dal primo giorno in cui tutte e venti hanno un dato (la 13 comincia il 28 novembre 2016) al 31 dicembre 2024; giorni mancanti di una serie = rendimento sul conto zero (si contano).

## La miscela
* **Pesi (ribilanciati il primo giorno di borsa di ogni mese, fissi nel mese; la quota di ogni serie deriva con il suo rendimento fra un ribilanciamento e l'altro)**:
  - *inversi alla volatilità*: w_i ∝ 1/σ_i, con σ_i = deviazione standard dei rendimenti giornalieri oltre i contanti della serie (a leva 1, giorni fermi compresi) negli ultimi **252 giorni di borsa fino all'ultimo giorno del mese prima**; tetto **25%** per serie
    (il resto ridistribuito in proporzione; serve perché le serie quasi sempre ferme, come la 88 e la 20, avrebbero peso enorme); una serie con meno di 126 giorni di storia al ribilanciamento ha peso uguale agli altri e si scrive;
  - *uguali*: 1/N.
* **Leva della miscela**: *a volatilità SPY*: L(t) = σ_SPY(t−1) / σ_mix(t−1), con σ_SPY dei 252 giorni di borsa fino a t−1 dello SPY oltre i contanti (per √252) e σ_mix quella della miscela a leva 1 negli stessi 252 giorni;
  L fra **0 e 2** (tagliata; esposizione lorda del conto × L al massimo 2, come la 119); i primi 60 giorni L = 1; **decisa con dati fino alla chiusura di t−1**, mai il giorno stesso. *Fissa 2*: L = 2 ogni giorno (con il taglio di Alpaca).
  Costo del cambio di leva 0,02% sul valore cambiato (|L(t) − L(t−1)| × conto), come la 118.
* **Dentro la giornata** (la 19): resta nella miscela con il suo peso; la leva totale non supera 2, perciò vale il limite di notte.

## Le varianti (6, tutte e sole queste)
| V | Pesi | Con la 13? | Leva |
|---|---|---|---|
| V1 | inversi alla volatilità | sì (20 serie) | a volatilità SPY, 0-2 |
| V2 | inversi alla volatilità | **no** (19 serie; la 13 non si esegue sul demo, costi d'asta non rimisurati) | a volatilità SPY, 0-2 |
| V3 | uguali | sì | a volatilità SPY, 0-2 |
| V4 | uguali | no | a volatilità SPY, 0-2 |
| V5 | inversi alla volatilità | sì | fissa 2 |
| V6 | inversi alla volatilità | no | fissa 2 |
Accanto (non varianti): V1 e V2 a leva 1 (la miscela senza leva); V1 senza la 69; la miscela in parti uguali delle sette promosse a leva 2 (118, per confronto).

## Misure, criterio, esame (come la 119 e la 118)
2016-2024 sugli stessi giorni dello SPY: Sharpe oltre i contanti, rendimento annuo composto sul conto, discesa massima, t robusto, anni non positivi, leva media e massima, giorni tagliati, giorno peggiore, volatilità.
* **Criterio del proprietario**: annuo sul conto sopra quello dello SPY stessi giorni e sopra 14,4%; discesa non oltre quella dello SPY e non oltre −34%.
* **Esame** (`prova_001/esame.py`): Sharpe, t robusto da 3, ogni anno positivo, battere lo SPY con probabilità da 0,80; niente sconto per le prove (`stock/METODO.md` sezione 1). **Avvertenza scritta prima**: la leva non cambia il t né il segno degli anni, e la miscela
  ha ogni anno positivo solo se le serie lo hanno in comune: l'esame dirà quanti anni negativi restano.
* Conto sotto zero o giorno peggiore sotto −40%: scartata (come la 118).

## Controllo a pesi a caso (e contro la fortuna)
1. **Pesi a caso**: 1.000 estrazioni (seme 120) di pesi Dirichlet(1,…,1) ribilanciati ogni mese, stesso insieme di serie, stessa leva della variante; per ogni variante V1-V4 si dà il percentile della variante vera su annuo e Sharpe. La miscela vera deve stare sopra il **95° percentile** per
   dire che i pesi inversi alla volatilità valgono più del caso (altrimenti il merito è dell'elenco, non dei pesi).
2. **Elenco a caso**: 1.000 estrazioni di 20 serie scelte a caso fra le 98 di `prova_119/elenco.csv` (stessa miscela V1, tolte quelle con meno di 500 giorni): annuo e Sharpe contro la V1 vera: se la V1 sta sotto il 95° percentile, la scelta delle serie «con Sharpe sopra lo SPY» non vale più del caso.
   Si scrive anche che l'elenco è scelto sugli stessi anni che si giudicano (circolare): il controllo è l'unica difesa.
3. **Sconto**: 6 varianti × 2 leve ⇒ la probabilità di battere lo SPY si dà anche con lo sconto di Šidák per M = 6 e per M = 6 più le 330 combinazioni della 119 (stessa famiglia di idee).

## Cosa NON prova
Gli ordini veri su Alpaca: venti strumenti, quantità piccole sul conto da 1.000 €, margine reale, costi d'asta con quantità doppie (non rimisurati), due serie non eseguibili o non copiabili (13 sul demo; 69 con put calcolate); la 19 dentro la giornata richiede ordini di mezzogiorno ogni giorno.
Il 2025-2026 non è pulito.

## Il periodo chiuso
Resta chiuso (`stock/VAULT.md`) per la variante nuova (miscela): si apre una volta sola per la variante che passa esame e revisione, con lo stesso codice. Il 2025-2026 delle serie dell'elenco è già stato visto: solo riportato, come la 118
(riga a parte, `riportato_2025_2026.csv`, stessa contabilità, nessuna scelta nuova). Condizioni scritte prima per aprire: rendimento netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte quella del 2016-2024, Sharpe sopra lo SPY.

## Cosa si consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv` (6 righe + 4 accanto), `prova.py` (legge solo file salvati, importa la contabilità della 118; scrive solo qui), `VERIFICA.md` (ambiguità chiuse prima: lunga per le serie senza `posizioni.csv`, lorda, giorni mancanti, tetto 25% quante volte scatta),
serie giornaliere, `riportato_2025_2026.csv`, controllo a caso (due file), 1.000 € reinvestiti. **Dati che servono**: tutti già in casa. Nessun costo, nessuna registrazione. Famiglia **nuova «miscela a leva di serie già fatte»** (vicina 118 e 119).

## Chiarimento del 21 dicembre, prima di ogni calcolo (domanda della verifica in `AMBIGUITA.md`)
Periodo comune: lettura **B**. La miscela parte il 28/11/2016 (primo giorno della 13); una serie che non ha ancora dati (la 55 fino al 4/4/2017, la 62 fino al 14/1/2019) è fuori dalla miscela e il suo peso si ridistribuisce sulle presenti con la stessa regola di pesi e lo stesso tetto del 25%; entra al primo ribilancio mensile dopo che ha 126 giorni di storia (fino ad allora, se serve, il peso è la media degli altri come già scritto). Le tre varianti senza la 13 usano lo stesso periodo. Le altre letture minori in `AMBIGUITA.md` vanno bene.
