# Prova 155: meno SPY quando chi specula corre nei fondi a leva al rialzo, più SPY quando corre al ribasso (indice del sentimento speculativo). Regole scritte prima, 23 dicembre 2026

## Perché (meccanismo)
I fondi a leva lunghi e inversi li usa chi scommette a breve. Quando compra in fretta, l'operatore autorizzato crea quote: la differenza fra le quote nate nei fondi al rialzo e in quelli al ribasso misura una domanda non informata che spinge i prezzi e poi rientra. Chi perde: chi specula in quel momento.
Studio: Shaun W. Davies, «Speculation Sentiment», *Journal of Financial and Quantitative Analysis* 57(7), 2022, 2485-2515; bozza del 7 agosto 2017 (`https://d30i16bbj53pdg.cloudfront.net/wp-content/uploads/2020/02/SpeculationSentiment20.pdf`, letta in parte): ottobre 2006 - dicembre 2016, controllo esteso fino a dicembre 2018; una deviazione standard in più dell'indice un mese è seguita da circa −1,2% dell'S&P 500 il mese dopo.
**Date**: 2016-2018 **già visti** dall'autore; 2019-2024 fuori campione. **Nel registro non c'è** (cercati «Davies», «sentimento speculativo», «creazioni», 43, 50, 52, 68). **Dato mai usato.**
Stima nostra: se regge, +3 punti l'anno sopra lo SPY; probabilità 0,15 (quasi tutte le regole per entrare e uscire dallo SPY sono fallite); guadagno atteso circa 0,45.

## Dati (controllati il 23 dicembre: gratis, nessun rendimento guardato)
ProShares, `https://accounts.profunds.com/etfdata/ByFund/<SIMBOLO>-historical_nav.csv` (colonne `Date, NAV, Shares Outstanding (000), Assets Under Management`) per **SSO, QLD, DDM** (al rialzo) e **SDS, QID, DXD** (al ribasso), le sei dello studio, dal 2006. Le quote risultano **già rettificate** per i frazionamenti (SDS 2017, SSO 2020: nessun salto); da ricontrollare in `VERIFICA.md` confrontando le date di `yfinance .splits`. Taglio al 31/12/2024 prima di salvare. Il file può essere stato corretto dopo (trappola 44). SPY e SSO rettificati da Yahoo; contanti `ricerca/contanti.py`.

## Segnale (ogni fine mese)
`P(m)` = penultimo giorno di borsa del mese; per ogni fondo `d = quote a P(m) / quote a P(m−1) − 1`. `netto(m)` = somma dei `d` dei tre fondi al rialzo meno somma dei tre al ribasso, dal mese di ottobre 2006.
Ogni mese si stima `netto(k) = a + g × netto(k−1) + resto(k)` con i minimi quadrati **solo sui mesi fino a m** (almeno 36); `z(m)` = resto(m) diviso la deviazione standard dei resti di quella stima. Ordini all'asta di chiusura dell'ultimo giorno del mese `T0`, tenuti fino al `T0` dopo.
Quota di SPY `e`: fino a 1 si tiene SPY per `e` e il resto in contanti; sopra 1 si tiene SPY `2 − e` e SSO `e − 1` (nessun debito). Quote riportate ai pesi solo ai cambi mensili.

## Varianti (6)
| V | Regola |
|---|---|
| **V1 (fissata ora)** | `z > +0,5`: e = 0,5; `z < −0,5`: e = 1,5; altrimenti 1 |
| V2 | e = 1 − 0,3 × z, fra 0,5 e 1,5 |
| V3 | solo in meno: `z > +0,5`: 0,5; altrimenti 1 |
| V4 | solo in più: `z < −0,5`: 1,5; altrimenti 1 |
| V5 | come V1 ogni settimana (stessa stima su settimane, penultimo giorno, ordine alla chiusura dell'ultimo) |
| V6 | controllo col solo prezzo: al posto di `z`, il rendimento dello SPY del mese (fino a `P(m)`) cambiato di segno e diviso la sua deviazione standard sui mesi passati |

## Costi
SPY 0,02% per lato, SSO 0,05% (accanto 0,02%), tassa SEC; il costo annuo di SSO è già nel suo prezzo. Contanti al rendimento dei buoni del Tesoro.

## Periodo, esame, lettura, consegne
* 2016-2024, esame `ricerca/prova_001/esame.py` con `contanti=` contro lo SPY tenuto, e lo stesso sul **2019-2024** (fuori campione). Accanto il criterio del proprietario.
* **Lettura fissata ora**: interessante solo se V1 passa il criterio del proprietario sia sul 2016-2024 sia sul 2019-2024 e rende più di V6 (cioè le quote dicono qualcosa oltre al prezzo). Allora revisore; periodo chiuso solo per V1 e solo se lo decide la sessione principale.
* Accanto, senza giudicare: per anno, con marzo-aprile 2020 a parte e il risultato senza quei due mesi; numero di mesi a 0,5 / 1 / 1,5; correlazione di `z` con il VIX e col rendimento del mese; 1.000 permutazioni delle quote mensili di V1 (seme 155); ordine alla chiusura del giorno dopo; 2010-2015 (dentro il campione dell'autore).
* Consegne: `scarica.py`, `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md` (max 25 righe), `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), prove automatiche (stima solo sul passato; `T0` non entra nel segnale; nessun dato dal 2025).
