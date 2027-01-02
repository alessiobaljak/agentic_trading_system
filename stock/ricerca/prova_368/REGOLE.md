# Prova 368: un modello che impara da solo le relazioni fra 1.000 titoli (regole scritte il 2 gennaio 2027, prima di ogni rendimento)

Idea del proprietario (2 gennaio 2027): «impegnati di più nel trovare strategie vincenti , […] prova tutti gli indicatori tecnici tra di loro»; «Perché due a due e perché quelli più comuni , perché ti limiti , non ragionare come un umano ragiona come un intelligenza che è in grado di fare calcoli e relazioni molto più complesse».

**La domanda**: 480 misure per titolo, di cui 178 sulle relazioni fra titoli ricavate dai dati (gemelli, gruppi, chi guida chi, movimenti comuni), imparate insieme da quattro famiglie di modelli, dicono quali titoli faranno meglio degli altri nei 5 e nei 21 giorni dopo, abbastanza da rendere più dello SPY al netto delle spese?
**Parenti** (solo nomi, domanda diversa): azioni 29, 31, 93, 94, 176, 181, 188, 196, 246; crypto 118, 215, 252. Nessuna di queste, dai nomi, usa gruppi, gemelli e rete di guida ricavati dai prezzi come ingressi di un modello a giorni sulle azioni.

## Perché potrebbe funzionare
* Chi paga: chi compra o vende di fretta (il prezzo si sposta e poi rientra) e chi guarda un titolo alla volta (le notizie passano con ritardo fra società legate, anche quando il settore ufficiale è diverso).
* Gu, Kelly, Xiu, «Empirical Asset Pricing via Machine Learning», RFS 2020 (https://dachxiu.chicagobooth.edu/download/ML.pdf). Tabella 8: comprati i primi e venduti gli ultimi decimi, al mese, lordo, 1987-2016: reti 2,26% a pesi di valore e 3,33% a pesi uguali, con un ricambio del 110-150% al mese; dopo il 2000 il lato venduto è piatto. Dentro ci sono anche le società minuscole e il lordo.
* Krauss, Do, Huck, EJOR 2017 (alberi, reti e foreste sull'S&P 500, un giorno avanti, 1992-2015): 0,45% al giorno lordo e 0,25% netto, in calo, negli ultimi anni a tratti negativo. Letto il riassunto, non le tabelle (il sito chiede una verifica del navigatore).
* Bennett, Cucuringu, Reinert, «Lead-lag detection and network clustering…», 2022 (arXiv:2201.08283), sezione 6.2: il segnale dai gruppi che guidano ha un indice di Sharpe di 0,62 contro 0,40 dell'S&P 500, **senza spese**, e perde forza dopo il 2012.
* I limiti: Avramov, Cheng, Metzker, Management Science 2023 (il guadagno dei modelli si riduce molto senza le società minuscole e con le spese; letto il riassunto); Blitz, Hanauer, Hoogteijling, Howard 2023 (a un mese il guadagno netto dopo il 2004 è molto calato, le durate più lunghe e la fascia di tolleranza aiutano; letta la pagina di Robeco); Jensen, Kelly, Malamud, Pedersen (le spese vanno dentro la scelta; letto il riassunto).

## Dati (tutti in casa, fino al 31/12/2024; nessuna richiesta necessaria)
| Cosa | File |
|---|---|
| Prezzi e scambi | `ricerca/dati/barre_tutte.parquet` (11.635.877 righe, 8.934 serie, comprese le sparite) |
| Massimo, minimo, prezzo medio | `ricerca/dati/p176d_barre.parquet` (copre il 98,8% delle righe dell'universo) |
| Correzioni | `correggi()` di `ricerca/rettifiche.py` |
| VIX, VIX3M | `ricerca/dati/p34_yahoo_VIX.csv`, `p34_yahoo_VIX3M.csv` |
| SPY con dividendi | `ricerca/dati/SPY.csv` (apertura corretta = `Open × Adj Close / Close`) |
| Contanti | `ricerca/contanti.py` |

## Universo (contato il 2 gennaio 2027, `dati/p368/tmp/conta.py`)
Ogni ultima seduta del mese, per il mese dopo: le 1.000 serie con la mediana più alta degli scambi in dollari nelle 63 sedute (almeno 50), `c_r ≥ 5`, almeno 252 barre prima. Fuori: barre senza scambi, titoli di prova (simboli che iniziano per CBX, IGZ, ZBZX; IBO prima del 2019), nomi di oggi che indicano un fondo (espressione `FONDO` di `ricerca/serie_piccole.py`).
* Mesi: 96 (gennaio 2017 - dicembre 2024), sempre 1.000 titoli; 2.031 serie diverse, 423 finite prima del 20/12/2024.
* Righe titolo-giorno: **1.988.385**; a passo di 5 sedute **397.279**. Misure: **480** (`MISURE.md`).
* Il 1.000° titolo scambia fra 33 e 51 milioni di dollari al giorno (mediana).
* Buchi: 39 righe dopo una seduta mancante (26 serie); massimo e minimo mancanti 1,2%.

## Cosa impara
Per `H` = 5 e `H` = 21: `R_H = o(t+1+H)/o(t+1) − 1` (se la serie finisce prima: ultima chiusura; se manca la barra: la prima dopo; se non c'è barra dopo `t`: niente riga). `M_H` = media di `R_H` sull'universo. `z = (R_H − b × M_H)/(dev.std63(r) × √H)`. Obiettivo `y` = posto di `z` fra i titoli del giorno, fra −0,5 e +0,5.

**Perché 5 e 21.** Spesa se a ogni scadenza si cambia tutto (4 passaggi da 96%, 0,05% l'uno): ogni giorno circa 48% l'anno, ogni 5 giorni 9,7%, ogni 21 giorni 2,3%. Un giorno non si paga. Si decide ogni 5 sedute (le relazioni fra titoli sono veloci) con la media dei due punteggi (il 21 frena il ricambio) e la fascia di tolleranza: ci si aspetta circa un terzo del ricambio, quindi 3-4% l'anno.

## Come si impara (niente si sceglie guardando i risultati)
**In avanti a finestra.** Anni di giudizio **2019-2024** (il 2016 serve alle finestre, il 2017-2018 sono il primo allenamento). Per l'anno `Y` il modello impara dalle righe con `t % 5 == 0`, dal 2017, con `t+1+H ≤ T_Y − 21` (`T_Y` = prima seduta di `Y`): 21 sedute di distacco oltre la fine dell'obiettivo. La finestra cresce. Un addestramento l'anno. Nessuna scelta di parametri, nessun fermo anticipato.

| Famiglia | Modello (scikit-learn; il resto è di serie) | Semi |
|---|---|---|
| Alberi | `HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=1000, l2_regularization=1.0, max_features=0.5, early_stopping=False)` | 1 |
| Rete | `MLPRegressor(hidden_layer_sizes=(64,32,16), alpha=1e-3, batch_size=2048, learning_rate_init=1e-3, max_iter=15, early_stopping=False)` | 1, 2, 3 |
| Trasformazioni casuali | `Z = [X, max(0, X·W + a)]`, `W` 480×1.000 da N(0, 12/480), `a` da N(0,1); retta con freno: `(Z'Z/n + 0,001·I) β = Z'y/n`, `Z` e `y` senza media (la media si rimette) | 1, 2 |
| Retta | la stessa formula su `X` sola | — |

**Come si uniscono.** Per ogni `H` e famiglia: media dei semi; posto nel giorno fra −0,5 e +0,5. Per ogni `H`: media dei quattro posti con pesi uguali, poi di nuovo posto. Punteggio finale `s` = posto della media di `s_5` e `s_21`. Poi si toglie il beta: ogni giorno retta di `s` su `b` (con costante) fra i titoli, `s` = il resto, di nuovo posto.

## Come diventa una strategia
Si decide alla chiusura delle sedute con `t % 5 == 0`, si esegue con ordini d'apertura (`opg`) della seduta dopo; il modello è quello dell'anno della seduta di esecuzione. La prima esecuzione è la prima utile del 2019. Conto 10.000 $, quote intere.

**Versione A (fissata): 25 comprate e 25 vendute, senza borsa sotto.** `E` = valore del conto alla chiusura `t`.
1. Escono le comprate con posto oltre il 100° dall'alto, le vendute oltre il 100° dal basso, e chi è uscito dall'universo.
2. Si riempiono le comprate fino a 25 dall'alto di `s`, saltando: chi è già tenuto, chi porterebbe oltre 5 titoli dello stesso gruppo (D2, K=10, ultima rete) su quel lato, chi ha `floor(0,0384·E / c_r) < 1`.
3. Le vendute allo stesso modo dal basso; in più non si apre una vendita se in `t` il titolo ha fatto `r ≤ −10%` o `L/c1 − 1 ≤ −10%` (regola SEC 201).
4. Quote volute `n* = floor(0,0384·E / c_r)` (96% per lato). Una posizione tenuta si tocca solo se si è scostata più del 25% da `n*`; ogni quarta decisione si riportano tutte a `n*`.

**Versione B**: le comprate di A; al posto delle 25 vendute lo SPY venduto allo scoperto per il 96% (quote intere, stesse regole di ritocco).
**Versione C**: SPY comprato al 100% (ritocco ogni quarta decisione) più 12 comprate e 12 vendute di A al 4% l'una (48% per lato), fascia al 100° posto, al massimo 3 per gruppo. Lordo 196%.

**Simulazione e spese.** Valore di ogni posizione: `n × c_r(t)` deciso, portato all'esecuzione con `o(t+1)/c(t)` e poi con le chiusure corrette (dividendi dentro). Serie finita: si chiude all'ultima chiusura. Ogni passaggio paga 0,02% sulle 100 più scambiate dell'universo e sullo SPY, 0,05% sulle altre (anche in asta: l'apertura della barra non è il prezzo d'asta); vendite: 20,60 $ per milione e 0,000166 $ per quota (massimo 8,30 $); allo scoperto 3% l'anno sul valore vero, giorni di calendario su 360; il ricavato dei corti e la cassa non rendono; cassa negativa 6,75%. Ogni giorno si controlla il margine (`stock/README.md`) e si chiude alla chiusura se manca. Nessun nuovo acquisto se il lordo supera il 200%.
**Accanto, solo per informazione**: prestito zero; prestito 15%; senza i titoli oggi non facili da prestare; spese 0 in asta; spese 0,10% per passaggio.

## Pseudocodice
```
misure (MISURE.md) per ogni riga dell'universo        -> float16 su disco
per Y in 2019..2024:
  per H in (5, 21):
    righe = t%5==0, dal 2017, t+1+H <= T_Y-21
    allena le quattro famiglie; prevedi tutte le decisioni eseguite in Y
unisci -> s; togli il beta; simula A, B, C; giudica
controllo contro il caso (sotto)
```
Semi: quelli della tabella come `random_state`; `KMeans` 368; `W, a` con `numpy.random.default_rng(seme)`; rimescolamenti `default_rng(368000 + giro)`. Al massimo 2 fili per processo.

## Controllo contro il caso
1. **Si riallena tutto.** Per ogni blocco di 21 sedute una sola permutazione dei titoli del blocco: la riga (titolo i, giorno t) riceve l'`y` del titolo `π(i)` nello stesso giorno (se manca, la riga si toglie dall'allenamento). Le misure restano; cambia solo ciò che si impara. Poi tutto il procedimento e il conto A. **40 giri** se un procedimento intero dura al massimo 20 minuti, altrimenti **20**: si decide dal tempo del primo, **prima di guardare qualsiasi rendimento**. Due giri insieme, 2 fili l'uno, misure lette dallo stesso file.
2. **Punteggi rimescolati** (1.000 giri, veloce): permutazione dei punteggi finali fra i titoli, uguale dentro ogni blocco di 21 sedute, stesse regole del conto A.

## La lettura (tutte, sulla versione A, 2019-2024)
1. Rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80: lo Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`) e la serie A meno SPY con lo sconto per 3 versioni (`esame(A − SPY, sharpe_versioni=[le tre differenze], n_versioni=3)`).
3. Esame intero: `prova_001/esame.py` con `contanti=`, `confronto=SPY`, `sharpe_versioni=` le tre, `n_versioni=3`, letto con `ricerca/giudizio.py`: nessun anno in perdita oltre i contanti, t robusto da 3, probabilità 0,80.
4. Contro il caso: il criterio del punto 1 passa in al massimo 5 giri su 100 (2 su 40, 1 su 20; lo stesso sui 1.000 punteggi rimescolati), **e** lo Sharpe di A sta sopra almeno 95 giri riallenati su 100 (38 su 40, 19 su 20).

**Detto chiaro**: gli anni di giudizio possibili sono 6 (2019-2024), non 9: prima del 2019 non c'è abbastanza passato per imparare. Con 6 anni un t di 3 chiede uno Sharpe di circa 1,22.

**2025-2026** (solo se passa tutto e il revisore dice PASS): stesso codice, riaddestrato alla fine del 2024 e del 2025. Passa se A rende più dello SPY con discesa non peggiore, guadagna oltre i contanti sia nel 2025 sia nel 2026, e il suo Sharpe è almeno la metà di quello 2019-2024. I prezzi 2025-2026 si scaricano solo allora.

**Cosa la fa fallire**: la lettura non passa; i giri rimescolati arrivano vicino ad A; il guadagno sta solo nel 2020 o sparisce senza i titoli difficili da prestare; le spese a 0,10% la azzerano (si scrive, non cambia l'esame).

## Coerenza con l'esame
A è comprata e venduta per la stessa somma, con il beta tolto dal punteggio: un anno in cui la borsa scende forte può chiudere in guadagno se le comprate scendono meno delle vendute.

## Il conto a mente
Circa 50 posizioni tenute in media 3 settimane = circa 850 l'anno, ognuna il 3,84% del conto. Spese: ricambio circa 3,3% + prestito 2,9% + tasse 0,1% ≈ 6,4% l'anno. Per battere una borsa da circa 10% oltre i contanti serve un lordo del 18-22%, cioè circa **0,6% di vantaggio per posizione** in 3 settimane. Con un movimento tipico di un titolo contro gli altri di 8% in 3 settimane e le scelte a circa 2 scarti dalla media, vuol dire una correlazione fra previsione ed esito di circa 0,035-0,04. Per azioni molto scambiate, di solito si vede 0,01-0,03. **Quindi è difficile**: con 0,02 il lordo è circa 11% e il netto batte di poco i contanti. Stima mia di passare tutto: circa 3%. Se riesce: 10-15% l'anno oltre i contanti, senza seguire la borsa.

## Varianti e informazioni
Tre versioni (A, B, C), tutte in `varianti.csv`. Nessun'altra si calcola come conto. Solo per informazione, e mai per scegliere: la correlazione fra previsione ed esito per famiglia, durata e anno; la stessa rifacendo il procedimento **senza le 178 misure D** (solo la correlazione, non il conto); quanto è venduta davvero la gamba; posizioni non apribili con 10.000 $; ricambio; beta; peso dei primi 10 titoli sul guadagno; 10 posizioni a caso controllate a mano sui prezzi.

## Cosa si salva (in `stock/ricerca/prova_368/`)
Codice; `AMBIGUITA.md`; `varianti.csv`; `serie_giornaliere.csv` (A, B, C, SPY, contanti); `operazioni_A.csv.gz`; `nulli.csv` (un rigo per giro); `ic.csv`; `RISULTATI.md`. File grandi in `ricerca/dati/p368/` (al massimo 4.000 MB: misure circa 2 GB, cancellate a fine prova); previsioni per giorno e titolo tenute in `punteggi.parquet` lì.

## Ore di calcolo (misurate su numeri finti, 2 fili, `dati/p368/tmp/tempi.py` e `tempi_misure.py`)
Alberi 400.000 × 480: 200 giri 81 s, quindi circa 60 s a 150; rete 15 passate 14 s; trasformazioni casuali 7 s; una rete di correlazioni di 1.000 titoli 0,9 s; una misura a finestra sull'intera tabella 0,1-1 s. Memoria massima misurata 3,2 GB.
* Misure: circa 15-30 minuti (stima, non misurata sul codice intero).
* Un procedimento intero (6 anni × 2 durate): circa 15-20 minuti.
* 40 giri a due per volta: circa 5-7 ore. Il procedimento vero, quello senza D e il resto: circa 1 ora.
* **Totale 6-8 ore**; con 20 giri circa 4.

## Aggiunta del 2 gennaio 2027, 16:08 UTC: la base del proprietario (prima del giudizio)
Il proprietario: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso [...] questa è la base di partenza». Quindi nell'esame gli anni che bocciano sono quelli **dal 2021**; un anno in perdita fra il 2016 e il 2020 si scrive accanto e non boccia (a parità di tutto il resto è meglio chi non perde dal 2018). Il resto dell'esame non cambia. Lo applica `stock/ricerca/giudizio.py`.
