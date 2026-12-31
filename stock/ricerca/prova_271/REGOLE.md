# Prova 271 — Il mese che continua fra i titoli molto scambiati (Medhat e Schmeling 2022)

Scritte il 31 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato. Non cambiano dopo.

## Perché
Medhat e Schmeling, «Short-term Momentum», Review of Financial Studies 35(3), 2022, pagine 1480-1526 (doi 10.1093/rfs/hhab055).
Il rendimento dell'ultimo mese si inverte fra i titoli poco scambiati (chi fornisce liquidità viene pagato) e **continua** fra
quelli molto scambiati (gli investitori reagiscono poco a ciò che gli scambi rivelano); gli autori dicono che l'effetto è più
forte fra i titoli grandi e liquidi, cioè quelli che un conto piccolo compra senza costi alti. Perde dall'altra parte chi vende la
salita di un mese (o compra la caduta) credendo che torni indietro, anche quando è stata fatta con molti scambi.
Il campione dello studio finisce nel dicembre 2018: **2019-2024 è fuori dal loro campione, 2016-2018 no**.
Testo integrale non letto (sito bloccato): la regola qui sotto è fissata da noi sul riassunto, non è una replica.

Parenti (solo nomi): azioni 4, 21, 46, 92, 263. La domanda diversa: il mese passato dentro il solo gruppo ad alto ricambio
(volume del mese diviso per il numero di azioni).

## Dati
Barre giornaliere Alpaca (`raw` per volume e prezzo, `all` per i rendimenti), già in `stock/ricerca/dati/`; numero di azioni da
`dati/azioni_frontespizio.parquet` (dal 2016: 6.000-6.500 società l'anno, contate) e dove manca da `dati/conti/`; aste di apertura
con `scarica_aste.py`; SPY a rendimento totale da `dati/SPY.csv`. Tutto gratuito. Solo fino al 31/12/2024.
Strumenti: `simboli_noti()` (`simboli.py`), `attacca()` (`legame.py`), `correggi()` (`rettifiche.py`); barre a volume zero buttate;
FB e META contano una volta; fondi quotati esclusi con un elenco proprio; delle società con più classi senza numero si dice quante sono.

## Universo (ultimo giorno di borsa del mese t)
Azioni ordinarie americane con chiusura `raw` almeno 5 $, almeno 15 barre nel mese e numero di azioni noto (usato solo dopo
`depositato`; se la data di deposito manca, dopo 75 giorni). Le **500 di maggior valore di borsa** (numero di azioni per chiusura `raw`).

## Segnale (noto dopo la chiusura dell'ultimo giorno del mese t)
* Ricambio = somma dei volumi `raw` del mese / numero di azioni. Se fra la data del numero di azioni e il mese c'è un frazionamento,
  il numero si moltiplica per il rapporto del frazionamento (un salto del rapporto `raw`/`all` di almeno 1,2 volte).
* Rendimento = chiusura `all` di fine mese t su chiusura `all` di fine mese t−1.
* Gruppo ad alto ricambio = il quinto delle 500 con il ricambio più alto (100 titoli). Fra questi: i **20** con il rendimento più
  alto (comprati) e i **20** con il più basso (venduti allo scoperto).

## Entrata, uscita, quote
Asta di apertura del primo giorno di borsa del mese t+1; uscita e nuove posizioni all'asta di apertura del primo giorno del mese
dopo (si scambia solo la differenza). Pesi uguali, rifatti ogni mese. Conto 10.000 $; comprati a frazioni, venduti a **quote intere**
(arrotondate in giù; si riporta quante posizioni corte restano vuote e quanto pesa).

## Versioni (tre, nessun'altra)
* **V1 (fissata)**: SPY 100% + 30% comprati nei 20 vincenti + 30% venduti nei 20 perdenti.
* V2: senza scoperto: SPY 70% + 30% nei 20 vincenti.
* V3: come V1 ma l'universo sono le 200 società di maggior valore (40 ad alto ricambio, 10 per lato).

## Spese
Quelle di `stock/README.md`: aste senza scarto, 0,0043 $ per azione per lato, tassa SEC e FINRA sulle vendite, prestito 3% l'anno
sui corti (accanto, solo informazione, 0%), dividendi pagati sui corti, debito al 6,75% sui lunghi oltre il 100% (il ricavato dei
corti non lo riduce), margine dei corti controllato ogni giorno. Titoli segnati non prestabili oggi: restano (sul passato non si sa),
si riporta quanti sono.

## Lettura, scritta prima (su V1; serie dal febbraio 2016 al 2024)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di `stock/README.md`, tutte e due almeno 0,80 (Sharpe sopra quello dello SPY; serie differenza con lo sconto
   per **3 versioni**).
3. Segnale rimescolato: 1.000 giri con 20 e 20 titoli presi a caso fra i 100 ad alto ricambio di ogni mese, stesse spese; il criterio 1
   passa al massimo in 5 giri su 100.
4. Esame intero: `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, giudizio di `giudizio.py` (al massimo un anno
   in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80).
Accanto, solo informazione: la stessa V1 fatta nel quinto a ricambio più basso, e gli anni 2019-2024 da soli.

**Nel 2025-2026** (solo se passa tutto e il revisore dà PASS): stesso codice; rende più dello SPY con discesa non superiore, netto
positivo, Sharpe almeno metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
L'effetto sparito dopo la pubblicazione; i vincenti ad alto ricambio sono titoli agitati e crollano insieme; circa 3 punti l'anno di
debito e prestito in V1; una sola condizione sopra mancata.

## Si consegna
`AMBIGUITA.md`, `varianti.csv`, `RISULTATI.md` con ogni condizione e il suo numero, tabella delle versioni contro lo SPY, conteggi dei
titoli per mese (universo, senza numero di azioni, corti non apribili).

## Stima di chi scrive (non è un risultato)
Se riesce: 1-4 punti l'anno sopra lo SPY. Probabilità di passare tutto fino al 2025-2026: circa 6 su 100.
