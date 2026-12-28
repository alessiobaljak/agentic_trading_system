# Prova 207: comprare le società appena uscite dalla procedura fallimentare (4 versioni)
Regole scritte il 28/12/2026 (cercatore di idee), prima di ogni calcolo. Nessun rendimento guardato: contati solo i documenti e i file dei prezzi presenti.

## Idea e chi paga
Alla fine della procedura le azioni vecchie si annullano e le nuove vanno ai creditori (banche, fondi di obbligazioni), che spesso non possono o non vogliono tenere azioni. Pochi analisti le seguono. Chi paga: il creditore che vende in fretta.
* Eberhart, Altman e Aggarwal, «The Equity Performance of Firms Emerging from Bankruptcy», *Journal of Finance* 54, 1999, https://ideas.repec.org/a/bla/jfinan/v54y1999i5p1855-1868.html : società uscite fra 1980 e 1993, molto sopra il confronto nei 200 giorni dopo l'uscita (letti i riassunti della ricerca web).
* **Contro, forte**: Jiang, Wang e Yang, «The Disappearing Outperformance of Post-reorg Equity», https://sites.duke.edu/thefinregblog/2021/09/17/has-post-reorg-equity-outperformed-in-the-last-three-decades/ : il vantaggio c'era da fine anni '90 a fine anni 2000 e poi è sparito; era concentrato nei titoli fuori borsa, che noi non compriamo (riassunto).
* Video: due ricerche, nessuna regola completa.

**Parentela**: nessuna prova sul fallimento (cercato «fallim», «reorg», «emerg» in registro ed elenco); vicine per meccanismo (venditori obbligati) 72 sugli scorpori e 78.

## Dati e conteggio
* Depositi SEC in casa (`ricerca/dati/p184/depositi.parquet`). **Evento (uscita)**: primo 8-K con le voci **3.03 e 5.03** (diritti dei soci cambiati e statuto nuovo) e almeno una fra 3.02, 5.01, 5.02, di una società con un 8-K voce 1.03 (fallimento) nei 1.095 giorni prima o nello stesso deposito; una società conta una volta ogni 730 giorni.
* Eventi per anno 2016-2024: 16, 13, 6, 15, 16, 15, 4, 7, 14 (**106**).
* **Simbolo nuovo**: quello dei moduli 3/4/5 (`prova_184/scarica.py`, `moduli()`) depositati da 5 giorni prima a 120 giorni dopo l'uscita (i nuovi amministratori li depositano subito); senza, l'evento si scarta e si conta. 28 dei 106 sono senza.
* Prezzi Alpaca giornalieri, **solo dal giorno dell'8-K in poi** (la serie di un simbolo riusato può attaccare le azioni vecchie alle nuove). Già in casa con prezzo almeno 5 $ nei 45 giorni dopo: 14 casi; gli altri si scaricano con lo scaricatore già usato. Attesi 40-70 operabili (stima). `rettifiche.correggi()`; niente dopo il 31/12/2024.
* Operabile al giorno d'ingresso: prezzo grezzo almeno 5 $, controvalore mediano delle sedute dopo l'uscita almeno 1 milione di dollari, scambi in almeno tre quarti delle sedute dall'uscita.

## Versioni: 4
| Versione | Ingresso (chiusura della seduta n dopo l'8-K) | Tenuta |
|---|---|---|
| **V0 fissata** | n = 21 (il grosso delle prime vendite è passato) | 252 sedute |
| V1 | n = 5 | 252 |
| V2 | n = 63 | 252 |
| V3 | n = 21 | 126 |

Titolo sparito prima: venduto all'ultimo prezzo (accanto: meno 30% se non comprato da altri).

## Conto e spese
10.000 $, frazioni di quota, niente debito né corti. Posizioni aperte a pesi uguali, **al massimo 10% l'una**; il resto in SPY. Si ribilancia quando entra o esce qualcuno, se un peso si scosta di oltre un quarto.
Spese per lato: **0,15%** sui titoli, 0,02% sullo SPY, tassa SEC 0,00206% sulle vendite. Accanto: 0,40% sui titoli. Ordine normale vicino alla chiusura.

## Controlli prima dei rendimenti (se uno fallisce ci si ferma e si scrive)
1. **Tutti** gli eventi operabili letti nel documento: è davvero l'uscita, le azioni vecchie annullate (non un piano che lascia i soci, non solo il deposito della domanda). Almeno 9 su 10 giusti con la regola meccanica; i falsi si contano e **restano** (la regola non si ritocca a mano).
2. 20 eventi a caso: simbolo nuovo e primo prezzo confrontati col comunicato; almeno 18 giusti.
3. Almeno **40 operazioni** nella V0 e almeno 6 anni con una posizione: sotto, «non misurabile», nessun rendimento.
4. Nessuna riga dal 2025; nessun ingresso prima dell'8-K.

## Esame e lettura, scritti prima (dal primo ingresso possibile al 31/12/2024)
`esame(x, confronto=SPY, contanti=contanti_giornalieri(x.index), sharpe_versioni=[V0, V1, V2, V3], n_versioni=4)` (`ricerca/prova_001/esame.py`). La **V0** passa solo se valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. più dello SPY in almeno tre quarti degli anni (arrotondati per eccesso);
3. probabilità di battere lo SPY con lo sconto almeno 0,80, **due numeri** (Sharpe sopra quello dello SPY; serie differenza);
4. con 0,40% per lato batte ancora lo SPY;
5. tolti i 3 titoli migliori il rendimento in più resta positivo (pochi casi: un solo nome non deve fare tutto).

**Segnale rimescolato** (200 giri, seme 207): stessi ingressi e uscite, al posto di ogni titolo uno a caso con controvalore da metà al doppio quel giorno. La lettura 1-5 deve passare al massimo 10 volte e il rendimento della V0 deve superare il 95° centile.
Accanto: IWM al posto dello SPY; per le società di petrolio e gas (molte uscite 2016-2017 e 2020-2021) il confronto con XOP.
Esame intero (anni, t robusto) accanto. V1-V3 si riportano e non sostituiscono la V0.

## Periodo chiuso
Una volta sola, per la V0, stesso codice, solo dopo il PASS scritto di backtest-auditor. Pulito: nessuna prova della famiglia lo ha visto.

## Stima (non misura)
+2 punti l'anno sopra lo SPY se l'effetto c'è ancora; probabilità di passare **0,07**; probabilità di finire «non misurabile» **0,3**.

## Precisazioni della sessione principale (28/12/2026, prima di ogni rendimento)
* **Eventi senza simbolo** (28 su 106): prima dei rendimenti si guarda che fine hanno fatto (mai quotate, quotate fuori borsa, fallite di nuovo) e si scrive; se più di 5 erano quotate in borsa ed erano comprabili, il simbolo si prende dal documento dell'8-K o dal modulo di quotazione (8-A12B) e l'evento rientra, senza guardare i prezzi.
* I piani che lasciano le azioni ai vecchi soci restano dentro se la regola meccanica li prende, si contano e si riporta la V0 anche senza di loro (accanto, senza peso).
* I prezzi si scaricano da Alpaca in sola lettura con lo scaricatore della ricerca (dati di mercato, nessun ordine).
* «Meno del 5 $ o del milione di dollari al giorno d'ingresso»: l'operazione si perde, non si aspetta.
* I due numeri della condizione 3 come in `prova_190/prova.py`. Si riporta il guadagno medio per operazione oltre lo SPY con l'errore.
