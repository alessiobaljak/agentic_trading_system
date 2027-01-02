# Prova 382 — l'ordine d'acquisto sotto il numero tondo, come compagna di una strategia in corso (idea 399)

Scritta dalla sessione principale il 2 gennaio 2027, dopo l'esito della 363 presa da sola. Dove tace vale `METODO_PROVE.md`.

## Fonte e perché
La regola delle compagne (il proprietario, 15 dicembre 2026): una strategia che perde in qualche anno va bene se, accanto a una base in corso con quote fisse, batte la base da sola e la base con il 20% di Bitcoin, anche su un periodo diverso.
Il motivo per cui può aiutare: gli ordini in attesa comprano nelle discese improvvise, quando le basi spesso perdono; un dato e un momento diversi dal loro segnale.
**Non è vergine**: il revisore del capitale (`audits/reports/2027-01-02-CAPITALE.md`), guardando 378 combinazioni, ha già visto che accanto a F5 passa i cinque criteri della funzione `compagna`; con F5 con la tendenza in due versioni su tre, con G1 in nessuna. Trovarne una su tante può essere caso: per questo si chiede di più.

## Parenti (solo nomi) e domanda diversa
Prova 363: stessa strategia, presa da sola. Qui la domanda è solo se migliora il conto di una base.

## Dati e disponibilità
* La serie settimanale della versione **A** della 363, com'è salvata: `research/programma7/risultati_trecentosessantatreesima/settimane_A.csv`, colonna `netto`. Non si rifà e non si ritocca.
* Le basi e la quota in Bitcoin: lette come in `trecentodiciottesima.py` (F5, F5 con la tendenza, G1).

## Versioni
Una sola (**A**): 80% base e 20% compagna, rifatte ogni lunedì. Le versioni B e C della 363 non si provano: la principale era A.

## Se è una compagna
Basi F5, F5 con la tendenza, G1. Giudice: la funzione `compagna` di `trecentocinquesima.py`, con seme 382. I tre gruppi di settimane (F5 sotto −5%, da −5% a sotto 0, da 0 in su): se nel primo gruppo la strategia non guadagna in media, è un no.

## Esame
Passa se vale tutto:
1. con **almeno due basi su tre**, F5 compresa, `passa` è vero: Sharpe della miscela almeno 0,10 sopra la base, discesa non più grande, non più anni negativi, Sharpe sopra la base con il 20% di Bitcoin e discesa non più grande, guadagno di Sharpe oltre il 95° percentile del caso;
2. nel primo gruppo di settimane la strategia guadagna in media.
3. **perché è stata trovata fra 378 combinazioni**: il guadagno di Sharpe accanto a F5 sta oltre il 99,9° percentile del caso (2.000 rimescolamenti, seme 382) e il punto 1 vale anche **senza il 2021**;
4. **discesa al minuto**: la miscela con F5, con la 363 letta ai prezzi peggiori del giorno, non scende più di F5 da sola.

## Controlli scritti prima (informano, non bloccano)
Miscela 70/30; correlazione settimanale con ogni base; il guadagno della miscela anno per anno; la stessa miscela con la serie di A senza la settimana migliore e senza la moneta che ha reso di più (il contributo di ogni operazione diviso in parti uguali sui suoi giorni, rapportato al conto a inizio settimana); solo dal 2022.

## Il periodo chiuso: che cosa deve succedere per passare
Prima il PASS del revisore sulla 363 A e su questa prova. Poi, una volta sola: la 363 A rifatta sul 2025-2026 con lo stesso codice; la miscela 80/20 con F5 deve battere in Sharpe F5 da sola e F5 con il 20% di Bitcoin, e non avere una discesa più grande di F5.

## Che cosa la farebbe fallire
Guadagna nelle stesse settimane delle basi; il guadagno viene da poche settimane; una quota del 20% è troppo piccola per spostare lo Sharpe.

## Chiuso prima del calcolo
Serie, basi e funzione sono già salvate: nessun punto aperto.
