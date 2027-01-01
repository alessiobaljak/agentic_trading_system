# Prova 366 — la quota del volume su Coinbase, come compagna di una strategia in corso (idea 405)

Scritta dalla sessione principale il 1° gennaio 2027, dopo l'esito della 362 presa da sola e **prima di calcolare qualunque miscela o somiglianza con le basi**. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
La regola delle compagne (il proprietario, 15 dicembre 2026): una strategia che perde in qualche anno va bene se, accanto a una base in corso con quote fisse, batte la base da sola e la base con il 20% di Bitcoin, anche su un periodo diverso.
Il motivo per cui può aiutare: il segnale viene da dove comprano gli americani, un dato che le basi non usano, e con una fetta piccola un salto violento di una moneta venduta (il 7 giugno 2022 di UNFI) pesa un quinto.

## Parenti (solo nomi) e domanda diversa
Prova 362: stessa strategia, presa da sola. Qui la domanda è solo se migliora il conto di una base.

## Dati e disponibilità
* La serie settimanale della versione **A** della 362, com'è salvata: `research/programma7/risultati_trecentosessantaduesima/settimane_A.csv`, colonna `netto`. Non si rifà e non si ritocca.
* Le basi e la quota in Bitcoin: lette come in `trecentodiciottesima.py` (F5, F5 con la tendenza, G1).

## Versioni
Una sola (**A**): 80% base e 20% compagna, rifatte ogni lunedì. Le versioni B e C della 362 non si provano: la principale era A.

## Se è una compagna
Basi F5, F5 con la tendenza, G1. Giudice: la funzione `compagna` di `trecentocinquesima.py`, con seme 366. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): se nel primo gruppo la strategia non guadagna in media, è un no.

## Esame
Passa se vale tutto:
1. con **almeno due basi su tre**, F5 compresa, `passa` è vero: Sharpe della miscela almeno 0,10 sopra la base, discesa non più grande, non più anni negativi, Sharpe sopra la base con il 20% di Bitcoin e discesa non più grande, guadagno di Sharpe oltre il 95° percentile del caso;
2. nel primo gruppo di settimane la strategia guadagna in media.

## Controlli scritti prima (informano, non bloccano)
Miscela 70/30; correlazione settimanale con ogni base; il guadagno della miscela anno per anno; la stessa miscela con la serie di A senza UNFI e senza la settimana migliore; la miscela minuto per minuto il 7 giugno 2022 (serie delle operazioni di A, candele a 1 minuto di UNFI, le altre monete alla chiusura dell'ora).

## Il periodo chiuso: che cosa deve succedere per passare
Prima il PASS del revisore sulla 362 A e su questa prova. Poi, una volta sola: la 362 A rifatta sul 2025-2026 con lo stesso codice; la miscela 80/20 con F5 deve battere in Sharpe F5 da sola e F5 con il 20% di Bitcoin, e non avere una discesa più grande di F5.

## Che cosa la farebbe fallire
Guadagna nelle stesse settimane delle basi; il guadagno viene da poche settimane; una quota del 20% è troppo piccola per spostare lo Sharpe.

## Chiuso prima del calcolo
1. Serie, basi e funzione sono già salvate.
2. **Senza UNFI**: si toglie dalla serie di A il contributo delle sue operazioni (netto di ogni operazione diviso in parti uguali sui suoi giorni, rapportato al conto a inizio settimana).
3. **Il 7 giugno 2022 al minuto**: la base ferma al valore della mezzanotte prima; della miscela si muove solo la fetta del 20%. I minuti di UNFI di quel giorno si possono scaricare (`data.binance.vision`, un file).
