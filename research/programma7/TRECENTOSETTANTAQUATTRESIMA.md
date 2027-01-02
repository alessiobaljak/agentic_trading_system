# Prova 374 — le monete con il volume che si sveglia, come compagna di una strategia in corso (idea 363)

Scritta dalla sessione principale il 2 gennaio 2027, dopo l'esito della 370 presa da sola e **prima di calcolare qualunque miscela o somiglianza con le basi**. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
La regola delle compagne (il proprietario, 15 dicembre 2026): una strategia che perde in qualche anno va bene se, accanto a una base in corso con quote fisse, batte la base da sola e la base con il 20% di Bitcoin, anche su un periodo diverso.
Il motivo per cui può aiutare: il segnale è il volume della moneta rispetto al suo, un dato che le basi non usano, e sta dalla parte di chi compra, coperto con il Bitcoin.

## Parenti (solo nomi) e domanda diversa
Prova 370: stessa strategia, presa da sola. Qui la domanda è solo se migliora il conto di una base.

## Dati e disponibilità
* La serie settimanale della versione **A** della 370, com'è salvata: `research/programma7/risultati_trecentosettantesima/settimane_A.csv`, colonna `netto`. Non si rifà e non si ritocca.
* Le basi e la quota in Bitcoin: lette come in `trecentodiciottesima.py` (F5, F5 con la tendenza, G1).

## Versioni
Una sola (**A**): 80% base e 20% compagna, rifatte ogni lunedì. Le versioni B e C della 370 non si provano: la principale era A.

## Se è una compagna
Basi F5, F5 con la tendenza, G1. Giudice: la funzione `compagna` di `trecentocinquesima.py`, con seme 374. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): se nel primo gruppo la strategia non guadagna in media, è un no.

## Esame
Passa se vale tutto:
1. con **almeno due basi su tre**, F5 compresa, `passa` è vero: Sharpe della miscela almeno 0,10 sopra la base, discesa non più grande, non più anni negativi, Sharpe sopra la base con il 20% di Bitcoin e discesa non più grande, guadagno di Sharpe oltre il 95° percentile del caso;
2. nel primo gruppo di settimane la strategia guadagna in media.

## Controlli scritti prima (informano, non bloccano)
Miscela 70/30; correlazione settimanale con ogni base; il guadagno della miscela anno per anno; la stessa miscela con la serie di A senza la settimana migliore e senza la moneta che ha reso di più (il contributo di ogni operazione diviso in parti uguali sui suoi giorni, rapportato al conto a inizio settimana); solo dal 2022.

## Il periodo chiuso: che cosa deve succedere per passare
Prima il PASS del revisore sulla 370 A e su questa prova. Poi, una volta sola: la 370 A rifatta sul 2025-2026 con lo stesso codice; la miscela 80/20 con F5 deve battere in Sharpe F5 da sola e F5 con il 20% di Bitcoin, e non avere una discesa più grande di F5.

## Che cosa la farebbe fallire
Guadagna nelle stesse settimane delle basi; il guadagno viene da poche settimane; una quota del 20% è troppo piccola per spostare lo Sharpe.

## Chiuso prima del calcolo
Serie, basi e funzione sono già salvate: nessun punto aperto.
