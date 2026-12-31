# Prova 274: comprare chi aumenta molto la spesa di ricerca. Risultati

## Riepilogo
**Non passa.** Esame intero: no (t robusto 1,80 sotto 3; un anno in perdita, il 2022, che è ammesso). V1 rende quanto lo SPY con una discesa molto peggiore (-47,9% contro -33,7%).
Solo dati fino al 31 dicembre 2024; il 2025-2026 non è stato visto.

## La prova come è scritta
`REGOLE.md` (impronta 26c76124ab46fff089ebf63196eed7da), dati e spese come nella prova 273. Segnale: «spesa di ricerca su attivo almeno 5%; spesa su ricavi almeno 5%; spesa in dollari cresciuta almeno del 5% sull'anno prima;
spesa su attivo cresciuta almeno del 5% (in proporzione)». Ribilancio mensile, serie giornaliera, 2 maggio 2016 - 31 dicembre 2024, conto da 10.000 $.

## Implementazione
`segnali.py`, `pannello.py`, `membri.py`, `aste_scarica.py`, `prova.py`, `controllo.py` (20 casi), `controllo_conto.py` (seconda strada). Letture in `AMBIGUITA.md`. Il commit delle regole non è stato controllato (storia di git vietata dall'incarico).
Dati scaricati in `../dati/p274/` (29 MB: barre di 509 serie in più e aste d'apertura). Esiti completi in `esiti.json`, serie giornaliere in `serie.csv`.

## Lettura, condizione per condizione (V1)
| Condizione | Numero | Esito |
|---|---|---|
| Più dello SPY con discesa non peggiore | 231,2% contro 228,6%; discesa -47,9% contro -33,7% | no |
| Probabilità: Sharpe sopra quello dello SPY (almeno 0,80) | 0,30 (con i giorni veri 0,31); Sharpe 0,57 contro 0,74 | no |
| Probabilità: serie differenza con sconto per 2 versioni (almeno 0,80) | 0,63 | no |
| Segnale rimescolato: criterio 1 in non più di 5 giri su 100 | 0 giri su 100 | sì |
| Al massimo un anno in perdita oltre gli interessi | 1 (2022), uguale col guadagno composto | sì |
| t robusto almeno 3 | 1,80 (con i giorni veri, 2.182 e non 2.483: 1,69) | no |
| Probabilità che non sia fortuna, con sconto (almeno 0,80) | 0,95 (senza sconto 0,96; con i giorni veri 0,95) | sì |
| Meno di 30 società in più di un mese su quattro | 0 mesi su 104 (minimo 74, mediana 96, massimo 211) | sì |

## Versioni contro lo SPY
| | Totale | L'anno | Discesa peggiore | Sharpe oltre gli interessi (252 giorni) | 10.000 $ diventano | Spese l'anno | Giro l'anno |
|---|---|---|---|---|---|---|---|
| V1 (tenuta 12 mesi) | 231,2% | 14,8% | -47,9% | 0,57 | 33.115 | 0,07% | 3,1 |
| V2 (tenuta 36 mesi) | 259,9% | 15,9% | -42,8% | 0,62 | 35.990 | 0,05% | 2,0 |
| SPY | 228,6% | 14,7% | -33,7% | 0,74 | 32.862 | | |
| QQQ (solo informazione) | 414,4% | 20,8% | -35,1% | 0,87 | 51.445 | | |

V2: esame intero: no (t robusto 1,99 sotto 3; 1,82 con i giorni veri); probabilità 0,34 (Sharpe) e 0,69 (differenza); un anno in perdita (2022).
Rimescolato (100 giri): totale fra 107% e 277%, mediana 175%; V1 sta sopra 97 giri su 100, ma la discesa di V1 (-47,9%) è peggiore di quella di tutti i giri (da -46,2% a -36,4%).

## Anni di V1, oltre gli interessi (composto)
2016 +18,0% (parziale), 2017 +32,4%, 2018 +6,9%, 2019 +27,8%, 2020 +45,6%, 2021 +4,5%, 2022 -36,2%, 2023 +23,0%, 2024 +10,1%. La discesa peggiore va dal 9 febbraio 2021 al 16 giugno 2022.

## Società
| Anno (media per mese, V1) | Totale | Software | Farmaci e biotecnologie | Semiconduttori | Apparecchi medici | Altro (voce «altro») |
|---|---|---|---|---|---|---|
| 2016 | 83 | 26 | 17 | 9 | 4 | 11 |
| 2017 | 90 | 31 | 20 | 9 | 8 | 12 |
| 2018 | 93 | 26 | 24 | 15 | 7 | 10 |
| 2019 | 105 | 32 | 27 | 18 | 10 | 9 |
| 2020 | 93 | 25 | 30 | 8 | 11 | 10 |
| 2021 | 82 | 26 | 22 | 9 | 5 | 11 |
| 2022 | 148 | 53 | 40 | 13 | 13 | 14 |
| 2023 | 198 | 85 | 39 | 19 | 12 | 23 |
| 2024 | 146 | 53 | 38 | 12 | 10 | 19 |

Mese per mese e tutti i settori in `conteggi_V1.csv` e `conteggi_V2.csv`.
* V1: 1.103 società con un segnale; 486 mai nell'universo, di cui 155 senza alcuna serie di prezzi (112 con moduli esteri: per esempio PDD, Baidu, Li Auto, Shire, NetEase, Sea, Yandex, NIO, Shopify, Trip.com, Open Text; fra le altre Arris).
* V1: 617 società comprate, per 169 la serie finisce prima del 2025 (uscite dalla borsa o cambio di simbolo); 68 uscite mentre erano in portafoglio. V2: 704, 219, 155.
* Fuori asta: 96 scambi su 12.910 (V1), 177 su 24.349 (V2). Non comprate per mancanza di barra: 3 e 13.

## Controllo dei dati
20 segnali a caso ricontrollati a mano (`controllo_274.txt`): 1 errore (Beam Therapeutics 2021: 155 dei 387 milioni di spesa sono ricerca comprata con un'acquisizione). Sotto il limite di 2.
Seconda strada di calcolo (media semplice apertura-apertura, senza spese): V1 232,9% contro 231,2% del conto.
Movimenti di un giorno oltre -70% o +150% fra le società tenute: 4 in V1, 9 in V2. Ricontrollati solo per plausibilità (crolli di biotecnologiche), non su una fonte esterna.

## Problemi
Bloccanti: nessuno. Alti: nessuno che possa cambiare l'esito di una condizione mancata di molto (t 1,80 contro 3; discesa di 14 punti peggiore).
Limiti: nell'universo il 14,1% delle serie fine mese non ha un legame con una società SEC e resta fuori (dove il pannello aveva il simbolo vecchio, per esempio Square e ora XYZ, è stata scaricata la serie col simbolo del legame);
le società estere senza moduli degli amministratori restano fuori; la voce di spesa di ricerca a volte contiene ricerca comprata (9 segnali usati hanno una voce a parte di almeno un quinto della spesa; i casi dentro la spesa senza voce a parte non si contano).

## Non verificato
* L'ora e il commit delle regole in git.
* I costi d'asta e le esecuzioni sul conto demo; i prezzi delle aste non ricontrollati contro una seconda fonte.
* I dividendi sono reinvestiti nello stesso titolo (prezzi corretti), non lasciati in contanti fino al ribilancio.
* Il confronto a pari pesi (RSP) non è richiesto da questa prova e non è calcolato.

## Varianti non previste
Nessuna proposta.

## Domande aperte
Nessuna.
