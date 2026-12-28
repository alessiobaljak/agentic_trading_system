# Prova 206: comprare le azioni buttate fuori dagli indici S&P e tenerle un anno (4 versioni)
Regole scritte il 28/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento guardato: contati solo gli eventi e la presenza dei file dei prezzi.

## Idea e chi paga
Quando un titolo esce da un indice (o scende in uno più piccolo) i fondi che lo copiano vendono a qualunque prezzo, di solito dopo un anno di caduta, e molti gestori non vogliono tenerlo in elenco. Chi paga: questi venditori obbligati. Chi compra alla fine della vendita e aspetta un anno incassa il ritorno.
* Arnott e Henslee (Research Affiliates), «Nixed: The Upside of Getting Dumped», agosto 2024, https://www.advisorperspectives.com/commentaries/2024/08/13/nixed-upside-getting-dumped : gli usciti fanno oltre il 5% l'anno in più per cinque anni (1991-2023) contro le piccole società a buon mercato (letto solo il riassunto della ricerca web: la pagina rifiuta la lettura diretta).
* **Contro, scritto dagli stessi autori** (dallo stesso riassunto): negli ultimi dieci anni gli usciti non hanno battuto l'S&P 500; lo studio è di chi vende il fondo che applica l'idea (NIXT).
* Video (visti solo titolo e descrizione): «Value Stocks, and the Appeal of Index Dropouts», https://www.youtube.com/watch?v=wI7Mx8xlnYY

**Parentela**: 67 e 78 vendono allo scoperto gli usciti **fino** all'entrata in vigore; 157 compra gli entrati negli indici piccoli fino all'ingresso. Comprare **dopo** e tenere mesi non è mai stato provato (cercato nel registro e nell'elenco).

## Dati e conteggio
* Eventi: `ricerca/prova_078/risultati/eventi.csv` (pagine Wikipedia degli indici 500, 400, 600) con la classe meccanica della 78: si tengono `pura` e `migrazione_basso`. Le righe senza classe (400 nel 2016 e 2017, 600 nel 2019) si classificano con la stessa regola del motivo (`prova_078/eventi.py`): qui la data d'annuncio non serve.
* Eventi già classificati per anno 2016-2024: 4, 9, 13, 27, 52, 46, 54, 120, 85 (**410**); con il file dei prezzi già in casa intorno alla data: 3, 9, 11, 25, 46, 45, 51, 120, 76. Il 600 comincia dalla fine del 2019 (limite della pagina): prima gli eventi sono pochi.
* Prezzi Alpaca giornalieri (`rettifiche.correggi()`, dividendi compresi), quelli mancanti con lo scaricatore già usato. SPY, IWM, contanti come sempre. Niente dopo il 31/12/2024 (`ricerca/vault.py`).
* Un evento vale se il nome Alpaca contiene la prima parola del nome della riga (simboli riusati, regola della 67), alla chiusura di E−1 il prezzo grezzo è almeno 1 $ e il controvalore mediano a 20 sedute almeno 1 milione di dollari.

## Versioni: 4
Ingresso per tutte alla **chiusura del giorno E** (entrata in vigore; i fondi hanno venduto alla chiusura di E−1). Vendita alla chiusura dopo H sedute.
| Versione | Quali | H |
|---|---|---|
| **V0 fissata** | pure e scese di indice | 252 |
| V1 | come V0 | 126 |
| V2 | come V0 | 504 |
| V3 | solo uscite da 500 e 400 (le più grandi) | 252 |

Titolo sparito prima (comprato o cancellato): venduto all'ultimo prezzo; accanto, per i cancellati non comprati da altri, ultimo prezzo meno 30%. Un titolo già in portafoglio non si raddoppia.

## Conto e spese
10.000 $, frazioni di quota, niente debito né corti. Ogni posizione aperta ha lo stesso peso, **al massimo 4%**; il resto in SPY. Si ribilancia solo quando entra o esce qualcuno, se un peso si scosta di oltre un quarto (e a ogni ribilancio si conta la spesa).
Spese per lato: 0,05% sui titoli usciti da 500 e 400, **0,15% su quelli del 600**, 0,02% sullo SPY, tassa SEC 0,00206% sulle vendite. Accanto: il doppio sui titoli. Ordine normale vicino alla chiusura.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. 30 eventi a caso: titolo, data e motivo rifatti contro il comunicato o la pagina citata; almeno 28 giusti, e la serie dei prezzi è della società giusta.
2. Copertura: per ogni anno 2017-2024 almeno l'80% degli eventi ha i prezzi all'ingresso; contati i titoli spariti durante la tenuta e perché.
3. Scorpori dentro la tenuta: verificato su 5 casi che il prezzo corretto non mostra un crollo finto; se lo mostra si aggiunge il valore della società staccata o si toglie l'evento, scritto prima.
4. Nessuna riga dal 2025; nessun acquisto prima di E.

## Esame e lettura, scritti prima
Giudizio **2017-2024** (nel 2016 ci sono pochi eventi; le loro posizioni aperte contano nel 2017). `esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`ricerca/prova_001/esame.py`). La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. più dello SPY in almeno 6 anni su 8;
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza, come in `prova_190/prova.py`);
4. con le spese doppie batte ancora lo SPY;
5. senza il 2020 e il 2021 il rendimento in più resta positivo.

**Segnale rimescolato** (200 giri, seme 206): stessi giorni e stesse tenute, ma al posto di ogni titolo uno a caso fra le serie con controvalore mediano da metà al doppio del suo quel giorno. La lettura 1-5 deve passare al massimo 10 volte e il rendimento della V0 deve superare il 95° centile.
**Accanto** (non nella lettura): lo stesso con titoli a caso che hanno avuto anche un rendimento simile nell'anno prima (entro 15 punti): dice se conta l'uscita dall'indice o solo l'essere caduto; e IWM al posto dello SPY.
Esame intero (anni, t robusto) accanto. V1-V3 si riportano e non sostituiscono la V0.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor. **Non del tutto pulito**: le uscite dagli indici del 2025-2026 sono già state viste dalle prove 67 e 78 (lato corto, pochi giorni); la tenuta lunga no.

## Stima (non misura)
+1,5 punti l'anno sopra lo SPY se l'effetto c'è; probabilità di passare **0,08** (sono società medie e piccole a buon mercato, che nel 2017-2024 hanno fatto peggio dello SPY).

## Precisazioni della sessione principale (28/12/2026, prima di ogni rendimento)
* Il giorno E è la data di entrata in vigore scritta nella pagina: il titolo esce prima dell'apertura di E, i fondi vendono alla chiusura della seduta prima. Si compra alla chiusura di E, mai prima.
* Per la società di una serie si usa `ricerca/legame.py` accanto alla prima parola del nome: se i due non concordano, l'evento si scarta e si conta.
* Con più di 25 posizioni aperte il peso è 1/n (niente SPY); sotto, 4% ciascuna e il resto in SPY.
* I due numeri della condizione 3 come in `prova_190/prova.py`. Si riporta anche il guadagno medio per operazione oltre lo SPY e oltre IWM, con l'errore raggruppato per trimestre d'ingresso.
