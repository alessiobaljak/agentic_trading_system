# Prova 356 — i gettoni che entrano nei portafogli di Binance, come compagna di una strategia in corso (idea 221)

Scritta dalla sessione principale il 1° gennaio 2027, dopo l'esito della 349 presa da sola e **prima di calcolare qualunque miscela o somiglianza con le basi**. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
La regola delle compagne (il proprietario, 15 dicembre 2026): una strategia che perde in qualche anno va bene se, accanto a una base in corso con quote fisse, batte la base da sola e la base con il 20% di Bitcoin, anche su un periodo diverso.
Il motivo per cui può aiutare: il segnale viene dai depositi e dai prelievi letti sulla catena, un dato che le basi non usano.

## Parenti (solo nomi) e domanda diversa
Prova 349: stessa strategia, presa da sola. Qui la domanda è solo se migliora il conto di una base.

## Dati e disponibilità
* La serie settimanale della versione **A** della 349, com'è salvata: `research/programma7/risultati_trecentoquarantanovesima/settimane_A.csv`, colonna `netto`. Non si rifà e non si ritocca.
* Le basi e la quota in Bitcoin: lette come in `trecentodiciottesima.py` (F5, F5 con la tendenza, G1).

## Versioni
Una sola (**A**): 80% base e 20% compagna, rifatte ogni lunedì. Le versioni B e C della 349 non si provano: non passano da sole in nessun modo e la principale era A.

## Se è una compagna
Basi F5, F5 con la tendenza, G1. Giudice: la funzione `compagna` di `trecentocinquesima.py`, con seme 356. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): se nel primo gruppo la strategia non guadagna in media, è un no.

## Esame
Passa se vale tutto:
1. con **almeno due basi su tre**, F5 compresa, `passa` è vero: Sharpe della miscela almeno 0,10 sopra la base, discesa non più grande, non più anni negativi, Sharpe sopra la base con il 20% di Bitcoin e discesa non più grande, guadagno di Sharpe oltre il 95° percentile del caso;
2. nel primo gruppo di settimane la strategia guadagna in media.

## Controlli scritti prima (informano, non bloccano)
Miscela 70/30; correlazione settimanale con ogni base; il guadagno della miscela anno per anno; la stessa miscela senza le cinque monete più ricche della 349 (si toglie il loro contributo dalla serie, da `operazioni_A.csv`).

## Il periodo chiuso: che cosa deve succedere per passare
Prima il PASS del revisore sulla 349 A e su questa prova. Poi, una volta sola: la 349 A rifatta sul 2025-2026 con lo stesso codice; la miscela 80/20 con F5 deve battere in Sharpe F5 da sola e F5 con il 20% di Bitcoin, e non avere una discesa più grande di F5.

## Che cosa la farebbe fallire
Guadagna nelle stesse settimane delle basi; il guadagno viene da poche monete e da poche settimane; una quota del 20% è troppo piccola per spostare lo Sharpe.

## Chiuso prima del calcolo
Nessun punto aperto: serie, basi e funzione sono già salvate.
