# Prova 314: letture scelte prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 23:03 UTC, con il solo scarico dei prezzi in corso e nessun rendimento calcolato.

## Letture
1. Prezzo delle 15:30: chiusura dell'ultimo minuto con scambi fino alle 15:29 compreso (se il minuto 15:29 manca, il precedente: è noto alle 15:30).
2. Chiusura regolare di ieri: ultimo minuto della seduta regolare di ieri (15:59; dopo una mezza giornata 12:59), sulla serie rettificata (`adjustment=all`).
3. Entrata: apertura del primo minuto con scambi dalle 15:31 alle 15:58; se non ce n'è, niente operazione. Uscita: apertura del minuto 15:59; se manca, chiusura dell'ultimo minuto fino alle 15:58.
4. Scatta se |x| è maggiore o uguale alla soglia. Primo giorno possibile: il 5 gennaio 2016 (le barre cominciano il 4). Il 4 gennaio resta nella serie, in contanti.
5. Quote: intere, conto del momento diviso il prezzo grezzo di entrata, arrotondato in giù. Il guadagno in giornata si conta sui prezzi grezzi.
6. Contanti: il conto intero riceve ogni giorno di borsa il tasso del buono del Tesoro a 3 mesi (`contanti.py`, tasso del giorno prima); la posizione di giornata non lo toglie (è aperta e chiusa nel giorno).
7. Versione C: alle 15:59 (stesso prezzo dell'uscita di A) si apre la posizione opposta, quote intere sul conto dopo la prima gamba; si chiude all'apertura del primo minuto regolare del giorno di borsa dopo, sulla serie rettificata (così un raggruppamento notturno non inventa guadagni). La notte si attribuisce al giorno in cui si chiude. Notte comprata: niente interessi sui contanti. Notte venduta: interessi solo sul conto proprio, non sul ricavato; prestito 3% l'anno sul valore venduto, per giorni di calendario su 365. L'ultimo giorno del 2024 la gamba notturna non si apre (si chiuderebbe nel periodo chiuso).
8. Mezze giornate: nessun segnale. Restano giorni di borsa (contanti, e chiusura della notte di C).
9. Lo SPY degli stessi giorni: tutti i giorni di borsa dal 4 gennaio 2016 al 31 dicembre 2024, rendimento totale di `dati/SPY.csv`.
10. Criterio del punto 1: rendimento composto l'anno del conto (interessi compresi) sopra quello dello SPY, e discesa più grande non peggiore.
11. Le due probabilità: (a) `confronto_spy.probabilita_di_battere_lo_spy` di `esame` (Sharpe oltre i contanti della versione contro quello dello SPY); (b) la serie differenza conto meno SPY con lo sconto per le 3 versioni (`esame` sulla differenza, `sharpe_versioni` = gli Sharpe delle tre differenze). Tutte e due almeno 0,80, con i giorni efficaci mai sopra i giorni veri (si riporta anche senza tetto).
12. Segnale rimescolato: seme 314, 1.000 giri; in ogni anno, fra le sedute intere con prezzi validi (anche quelle vere), tanti giorni quanti i veri, stesso numero di acquisti e vendite, stesso conto e stesse spese.
13. Anni in perdita: come `giudizio.py` (somma dei rendimenti oltre i contanti); accanto il conto col guadagno composto (composto del conto meno composto dei contanti).
14. Rimbalzo regolamentare sulle vendite allo scoperto (quando il titolo perde il 10% si vende allo scoperto solo al rialzo, quel giorno e il dopo): le regole non ne parlano, non si toglie niente; si riporta quante vendite tocca e il risultato senza, solo come informazione.

## Dove stanno i costi di `stock/README.md`
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna |
| Tassa SEC 20,60 per milione venduto (su tutto il periodo) | `prova.py`, `tasse()` |
| Tassa FINRA 0,000166 per azione venduta, massimo 8,30 | `tasse()` |
| Registro degli scambi 0,000003 per azione comprata o venduta | `tasse()` |
| Scarto e slittamento 0,05% per lato (anche sull'apertura in C) | `SCARTO`; accanto lo scarto doppio |
| Aste: 0,0043 per azione per lato | solo la chiusura di C all'apertura (`ASTA`), per prudenza; A e B non usano aste |
| Prestito 3% l'anno | solo le notti vendute di C; accanto 0% e 15%. A e B in giornata: zero |
| Dividendi | VIXY non ne distribuisce |
| Debito 6,75% | non serve: mai oltre il 100% del conto |
| Margine dei corti, conto mai sotto zero | C: controllato a ogni apertura dopo una notte venduta (il più alto fra 5 per quota e il 30%; sotto 5 di prezzo il più alto fra 2,50 e il 100%) |
| Tetto di notte 200% | C tiene al massimo il 100% |
| Adesioni volontarie | nessuna |
