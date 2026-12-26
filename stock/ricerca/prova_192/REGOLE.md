# Prova 192: la strategia della notte solo quando la notte rende, lo SPY quando la borsa è calma (regole scritte il 26/12/2026, prima di ogni calcolo)

## Idea
La misura 189 dice che la notte fra azioni (176 V2) guadagna molto quando la borsa si agita e resta dietro lo SPY negli anni calmi (2019: 13% contro 32%; 2023: 21% contro 26%). Se la calma si riconosce **prima** della notte, in quei giorni conviene tenere lo SPY.
**Perché dovrebbe funzionare**: la notte è pagata da chi deve vendere o comprare in fretta alla chiusura; quando la borsa è agitata chi ha fretta è di più e lascia più soldi. Nella calma quel compenso è piccolo e il premio normale della borsa vale di più.
**Vantaggio pratico**: nelle notti calme non si mandano 100 ordini.
**Dubbio dichiarato**: l'idea nasce dagli anni già visti (2018-2024). Il calcolo su quegli anni è quindi di parte a favore, e nemmeno il 2025-2026 è vergine: le due serie sono già state viste intere, mai però divise per stato della borsa. Anche passando, la conferma vera è solo in avanti nel paper.
**Parentela**: 180 (SPY sempre, più la notte sopra: non passa), 112 (altra strategia, solo con VIX alto: non passa). Qui è una scelta fra due, giorno per giorno: mai provata.

## Dati (tutti in casa)
Tavole della 176 V2 con gli elenchi completi e il prezzo peggiore (`prova_176/conto_finale.py`: `TAV`, `prudente`), `conto()` di `prova_176/conto_vero.py`, `spy_cc` di `p172_*.parquet`, chiusure del VIX di Yahoo già in `ricerca/dati` (`p34_yahoo_VIX.csv` e `chiuso_g1_yahoo_VIX.csv`). Conto di 10.000 $ fisso ogni giorno, azioni intere, 25 per lato, 0,01% di scarto per lato, prestito, tassa e debito come nella 180.

## Stato della borsa, deciso prima della chiusura del giorno g
| Versione | «Agitata» se | Giorno agitato | Giorno calmo |
|---|---|---|---|
| **V0 fissata** | VIX di chiusura della seduta **prima** di g ≥ mediana delle 2.520 chiusure del VIX che finiscono in quella seduta | notte a leva 1, contanti di giorno | SPY al 100% dalla chiusura di g alla chiusura dopo |
| V1 | distanza prevista dal modello per stanotte (media dei 25 punteggi V2 più alti meno media dei 25 più bassi, scelti come in `conto()`) ≥ mediana delle 252 notti prima | come V0 | come V0 |
| V2 | movimento medio (valore assoluto di `y`, tutti i titoli della tavola) nelle ultime 20 notti già finite ≥ mediana dello stesso numero nelle 252 notti prima | come V0 | come V0 |
| V3 | come V0 | notte a leva 1,5 | SPY al 100% più la notte a leva 1 (debito come nella 180) |

Nella V1 e nella V2, finché mancano le 252 notti si tiene la notte da sola. Nel 2025-2026 la storia prosegue dal 2024.
Cambio di stato: ogni volta che lo SPY si compra o si vende tutto si paga 0,02% del conto.
Confronto: V0, V1, V2 contro la notte da sola a leva 1; V3 contro la notte da sola a leva 1,5. Accanto sempre lo SPY.

## Controlli prima dei risultati (se uno fallisce ci si ferma)
1. La notte da sola a leva 1 e a leva 1,5 rifà i numeri della 180: 30,4%/−8,6% e 47,7%/−12,7% nel 2018-2024; 20,5%/−7,7% e 31,6%/−14,6% nel 2025-2026 (tolleranza 0,1 punti).
2. Su 20 giorni a caso lo stato si rifà a mano dalle righe dei dati con date tutte precedenti a g.
3. Quota di giorni agitati per anno; fra 20% e 80% in tutto il 2018-2024, altrimenti la versione non sceglie niente e si dichiara nulla.

## Lettura della V0, fissata prima (2018-2024; tutte)
1. Rende più dello SPY con discesa più grande non superiore.
2. Rende almeno 2 punti l'anno in più della notte da sola a leva 1.
3. Probabilità di battere la notte da sola almeno 0,80 con lo sconto per 4 versioni, **due numeri**: Sharpe sopra quello della notte da sola; serie differenza (`prova_001/esame.py`, `confronto=` notte da sola).
4. Meglio della notte da sola in almeno 4 anni su 7, e il guadagno in più resta positivo togliendo il 2019.
5. **Lo stato conta davvero**: la serie degli stati si fa scorrere in cerchio di un numero a caso di notti (almeno 60, 1.000 volte, seme 192); il rendimento della V0 deve battere almeno il 95% di quelle finte. È il controllo più importante: senza, si sta solo mescolando SPY e notte.
6. Nel 2025-2026 rende più della notte da sola e scende al massimo quanto lo SPY.
V1, V2 e V3 si riportano con le stesse sei righe e non sostituiscono la V0.

## Da riportare
* Tabella che risponde alla domanda di fondo: divisi i giorni in tre gruppi uguali per VIX del giorno prima (tagli sul 2018-2024), guadagno medio per notte della 176, sua oscillazione, guadagno medio dello SPY dalla chiusura alla chiusura, numero di giorni; lo stesso per la distanza prevista dal modello.
* Anni, discesa, giorno peggiore, numero di cambi di stato, notti con ordini all'anno.

## Dopo
Se passa: revisore (senza motivazioni), poi nel paper **accanto** alla 176, mai al suo posto. Se non passa: la 176 resta com'è e non si provano altri interruttori sullo stesso dato.

## Stima (non misura)
+3 punti l'anno sulla notte da sola, con discesa più grande; probabilità di passare tutte e sei **0,10** (la differenza fra le due serie è molto rumorosa).
