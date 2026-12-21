# F5 nel paper, domenica 20 dicembre 2026: −4,5% (domanda del proprietario del 21 dicembre)

**Fonti**: il valore di F5 nel paper dagli stati della macchina (`docs/state.md`, la storia di git): 20 dicembre 00:24 UTC 12.436,68, 23:34 UTC
11.918,67 (circa −4,2% nella giornata, −4,5% dalla chiusura del 19); i pesi del lunedì 14 dicembre (`research/programma6/paper/paper.json`, uguali
al bot: gate2 del 21 dicembre) portati alla chiusura del 19 con il pannello, al 300%; i prezzi del 20 dicembre ora per ora da Hyperliquid
(stima: l'archivio di Binance del 20 non è ancora pubblico). Script `f5_20dic.py`, numeri in `f5_20dic.json`.

* **Stima sulle 34 monete che Hyperliquid ha (77% dei pesi)**: −5,53%, di cui le comprate −4,77 e le vendute −0,76. Le 19 monete piccole senza
  candele su Hyperliquid (23% dei pesi) non sono contate: il conto vero del giorno (−4,2/−4,5%) è un po' meno grave della stima.
* **Perché**: domenica il mercato è sceso (Bitcoin −1,2%, «AI security scare», deflussi dai fondi): le monete comprate da F5 sono scese di più
  (FET −11%, WLD −7%, STX −5%, EIGEN −5%, INJ −5%, ATOM, SAND, XLM −4%, APT −4%), e tre vendute sono salite forte (USELESS +13%, INIT +17%,
  VVV +9%: da sole −3,4 punti). Le altre vendute sono scese e hanno aiutato (SKY −6%, LIT −5%, ZRO −5%, FARTCOIN −3%: +2,1 punti).
* **Ore**: la perdita è sparsa nella giornata (le ore peggiori 01, 11, 14, 18 e 20 UTC, circa −0,8/−0,9 punti l'una), non un crollo solo.
* **Quanto è raro**: nella prova 278 (F5 al 300% con lo stop del conto vero, 2021-2024, 1.446 giorni) i giorni sotto −4,5% sono 25 (1,7%, circa
  6 l'anno), deviazione di un giorno 2,3%: un giorno brutto ma nella norma di F5. F5 con la tendenza ne ha 48 (3,3%) con una deviazione di 2,9%:
  guadagna di più ma ha più giorni così.
* Il 21 dicembre F5 ha anche pagato 71,78 dollari di spese al cambio del lunedì (0,6%; gate2 del 21 dicembre, problema A19, da spiegare).

## L'andamento ora per ora (aggiunto il 21 dicembre, 08:15 UTC; `f5_19_20dic_ore.py`, grafico `f5_19_20dic_ore.png`)
Valori veri di F5 nel paper (gli stati della macchina, ogni 1-4 ore), dalla mezzanotte di sabato 19 (ora svizzera): sabato sale fino a **+3,2%**
alle 13:08, scende a +0,6% alle 18:06, risale a +2,3% alle 22:18; domenica +1,5% all'01:24, −0,4% alle 05:28, di nuovo **+1,4% alle 12:31**, poi
scende quasi senza pause fino a **−2,7%** all'00:34 di lunedì. Dal massimo di sabato alla chiusura di domenica: 12.636,41 → 11.918,67 (−5,7%).
La perdita di domenica è quasi tutta fra le 13:00 e mezzanotte (circa −4 punti). La stima moneta per moneta da Hyperliquid copre il 77% dei pesi
e la mattina di domenica non torna con i valori veri (la stima −3,1 punti, il vero quasi fermo): le 19 monete piccole che Hyperliquid non ha (quasi
tutte vendute) si sono mosse in senso opposto. Il conto esatto moneta per moneta si rifà con i prezzi di Binance quando l'archivio pubblica il 20
dicembre.

## Il conto esatto con i prezzi di Binance (21 dicembre, 17:00 UTC; `f5_20dic_binance.py`, grafico `f5_20dic_binance.png`)
Tutte le 53 monete, candele orarie dell'archivio pubblico di Binance; le quantità di F5 non cambiano in settimana, quindi il valore ora per ora è esatto a
meno del funding (non contato, 0,1-0,2 punti al giorno a favore di F5: la ricostruzione sta mezzo punto-un punto sotto i valori veri la domenica sera).
* **Sabato 19**: +1,33% (le comprate +5,51 punti, le vendute −4,18).
* **Domenica 20**: **−4,23%**: le comprate **−5,93 punti**, le vendute **+1,70**. Ore svizzere 01-13: −1,24; **13-01: −2,99**.
* **Le peggiori della domenica** (peso al 300%, contributo in punti): USELESS (venduta −8,1%) −1,31; INIT (venduta −6,6%) −0,95; VVV (venduta −9,7%) −0,90;
  FET (comprata 6,7%) −0,76; WLD (comprata 7,3%) −0,58; MMT (comprata 2,5%) −0,49; ATOM e EIGEN −0,36. **Le migliori**: AKE (venduta) +1,24, SKY +0,68,
  LIT +0,60, ZRO +0,49 (vendute scese), STRK (comprata salita) +0,41.
* La stima di stamattina con Hyperliquid (vendute −0,76) era sbagliata per le vendute: le 19 monete piccole che mancavano (AKE la più grande) sono scese e
  hanno aiutato. Il motivo vero: **le comprate sono scese tutte insieme** (il mercato), e tre vendute sono salite tutto il fine settimana.
