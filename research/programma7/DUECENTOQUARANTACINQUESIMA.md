# Prova 245 (FE): F5 che si tiene lontana dalle monete che stanno per muoversi molto

Regole della sessione principale del 17 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
La prova 242 (anticipare le grandi mosse, idea del proprietario del 17 dicembre) ha trovato un fatto: il modello indovina **quali** monete
faranno una grande mossa nei 7 giorni dopo (2,3 volte il caso a settimana, 4,5 volte a giorno), ma **non il verso**
(`programma7/RISULTATI_DUECENTOQUARANTADUESIMA.md`). F5 vende le monete con il funding alto e compra quelle con il funding basso: le sue
perdite grandi vengono dalle monete che si muovono di colpo contro la posizione (le «fiammate» della voce 14 di G1). Se si sa quali monete
stanno per muoversi molto, F5 può **non starci dentro** e perdere meno, senza dover indovinare il verso.

## Le probabilità
Quelle della variante A della prova 242 (a settimana, bersaglio a 7 giorni, modello stimato ogni primo lunedì del mese solo sul passato),
con il codice di `programma7/duecentoquarantaduesima.py` importato e non modificato: per ogni moneta e lunedì, **p = probabilità di grande
salita + probabilità di grande discesa**. Periodo: dal 2 gennaio 2023 (prima settimana con il modello) al 29 dicembre 2024.

## Le varianti (fisse)
Ogni lunedì, fra le monete dell'universo di F5 con la probabilità, il **10% con la p più alta** è «a rischio»:
* **A**: F5 senza le monete a rischio (peso zero su tutti e due i lati; i pesi rimasti di ogni lato riportati alla somma di prima);
* **B**: F5 senza le sole vendite sulle monete a rischio (i lati venduti sono quelli che pagano con le fiammate), pesi riportati come in A;
* **C**: F5 con le monete a rischio a metà peso, senza riportare (si tiene un po' meno esposizione).
Motore, banda, costi e ordini a limite di F5 (come nelle prove 231 e 242), 200%.

## Quando passa (sul 2023-2024, contro F5 sulle stesse settimane)
1. Sharpe almeno **0,10 sopra** F5 e discesa più grande **non più profonda**;
2. **contro il caso**: 200 giri in cui le monete «a rischio» di ogni lunedì sono lo stesso numero ma scelte a caso fra l'universo (semi
   245+i); la variante sopra il 95° percentile per Sharpe;
3. l'esame in vigore (`asticella.esame`), solo da mostrare (due anni sono pochi; F5 stessa ci passa a fatica).
Si scrivono anche le perdite di F5 nelle settimane peggiori e quanto ne toglie ogni variante.

## Il periodo chiuso
Resta chiuso; si apre una volta sola, con lo stesso codice, per una variante che passa e dopo la revisione di backtest-auditor.

## Cosa si consegna
`research/programma7/duecentoquarantacinquesima.py`, `RISULTATI_DUECENTOQUARANTACINQUESIMA.md`, `risultati_duecentoquarantacinquesima/` con
`settimane_A/B/C.csv.gz`. A schermo al massimo 20 righe.

## Conto delle prove
Tre varianti, nella famiglia di F5 (ritocchi di F5).
