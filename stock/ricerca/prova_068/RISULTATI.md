# Prova 68: i fondi a leva comprano nell'ultima mezz'ora dopo i giorni grandi (SPY e QQQ, 15:30-15:59), risultati

## Riepilogo
**Non promettente: nessuna delle 6 varianti passa l'esame** (nessun anno negativo con almeno 8 giorni, t robusto da 3, probabilità con sconto N=9 da 0,80, battere la base lunga da 0,80).
Il segno c'è ma è piccolo: il lordo è positivo in tutte e 6 (Sharpe lordo 0,16-0,49, da 3,8 a 10,8 punti base per operazione) e **il segno opposto perde in tutte e 6** (Sharpe netto da -0,20 a -0,67): la direzione è quella dei fondi, come nella tesi.
Ma il lordo per operazione (9,1 punti base a soglia 2% sullo SPY) dopo i costi (2,4 in media con il corto) lascia 6,7 punti base, in 129 giorni in 9 anni (14 l'anno): 0,9% l'anno, t robusto 0,82. Con lo 0,03% per lato lo Sharpe netto cade a 0,11 (V1) e a -0,01 (V4).
Migliore per Sharpe netto: **V4 (QQQ, soglia 2%)**, 0,30; V1 (SPY, 2%) 0,28. Nessuna delle due supera 0,70 di probabilità con sconto.
Anni: 2018 e 2020 guadagnano (V1 +5,2% e +6,0%), 2021 perde (-1,9%), il 2022 è a zero (+0,04%) dove si sperava nel corto: sullo SPY nel 2022 corto 19 volte e lungo 21, quasi pari.

## La prova come è scritta (citata) e scala di tempo
«Per ogni giorno di borsa con seduta intera: `r15` = rendimento fra la **chiusura del giorno prima** e il **prezzo di apertura della barra delle 15:30** (cioè solo dati fino alle 15:29:59). Se `|r15| ≥ S` (soglia della variante), si entra **a mercato all'apertura della barra delle 15:30** nel **senso di `r15`** (lungo se positivo, corto se negativo) e si esce alla **chiusura della barra delle 15:59**. Una posizione per giorno; nessun'altra regola.»
Varianti: 1 SPY 2,0% quota 100%; 2 SPY 1,5%; 3 SPY 3,0%; 4 QQQ 2,0%; 5 SPY 2,0% quota 200% (DFF + 1% sull'eccesso); 6 SPY 2,0% con volume 15:00-15:29 oltre 1,5 volte la mediana dei 20 giorni prima. Costi 0,01% per lato + tassa SEC; accanto 0,03% per lato.
Scala di tempo: giorni di borsa (252 l'anno), posizione di 30 minuti, nessuna notte. Regole committate: 960114b (dal brief). Letture scelte: `VERIFICA.md`, scritta prima di ogni rendimento 15:30-15:59.

## Implementazione
`/home/user/agentic_trading_system/stock/ricerca/prova_068/`: `scarica.py` (minuti SPY dalla cache della prova 8 con il volume, uguali riga per riga a `spy_prova008_seduta.csv.gz`; QQQ da Alpaca; DFF), `prova.py`, `test_prova068_segnale.py` (6 test, passati), `VERIFICA.md`, `risultati/` (`controllo_dati.md` con l'elenco dei giorni con posizione dello SPY a soglia 1,5%, `varianti.csv`, `varianti.json`, `rendimenti_giornalieri_netti.csv`).
Non committato (come da brief). Commit di partenza nel registro: HEAD + «codice non committato». Nessun caso casuale.

## Varianti provate
12 righe in `risultati/varianti.csv` (solo aggiunta, un'unica esecuzione, nessun errore): le 6 previste (V1-V6) e il controllo col segno opposto di ciascuna (C1-C6, **non contano in N**). Nessuna variante non prevista eseguita.

## Risultati
Calendario: giorni validi (SPY 2.251, QQQ 2.244 su 2016-2024), rendimento 0 nei giorni senza posizione. Annuo = composto. Anni 2018/2020/2021/2022 = composto dell'anno, netto, costo principale. t col tetto ai giorni veri.

| Var. | Op. (lunghi/corti) | Sharpe netto | Sharpe lordo | Lordo/op | Costo/op | Annuo | Discesa | 2018 | 2020 | 2021 | 2022 | t robusto | p N=9 | p batte base | Anni neg. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 SPY 2% | 129 (55/74) | 0,28 | 0,38 | 9,1 pb | 2,4 pb | 0,91% | -8,6% | +5,16% | +5,97% | -1,92% | +0,04% | 0,82 | 0,67 | 0,59 | 2016 |
| V2 SPY 1,5% | 260 (128/132) | 0,11 | 0,30 | 3,8 | 2,4 | 0,34% | -14,4% | +4,40% | +1,89% | -3,94% | +3,10% | 0,31 | 0,47 | 0,54 | 2016, 2019, 2021, 2023, 2024 |
| V3 SPY 3% | 39 (16/23) | 0,13 | 0,16 | 10,8 | 2,4 | 0,32% | -8,8% | +1,40% | +3,51% | 0,00% | -1,57% | 0,38 | 0,49 | 0,09 | 2022 |
| V4 QQQ 2% | 276 (129/147) | 0,30 | 0,49 | 6,3 | 2,4 | 1,13% | -10,4% | +2,56% | +5,98% | -2,80% | +6,69% | 0,90 | 0,70 | 0,53 | 2016, 2019, 2021, 2023 |
| V5 SPY 2% x2 | 129 (55/74) | 0,26 | 0,38 | 18,3 | 5,5 | 1,61% | -17,2% | +10,34% | +11,08% | -3,83% | -0,29% | 0,78 | 0,66 | 0,58 | 2016, 2022 |
| V6 SPY 2% + volume | 61 (12/49) | 0,15 | 0,21 | 8,7 | 2,5 | 0,38% | -7,0% | +3,97% | +1,65% | -1,69% | +0,85% | 0,44 | 0,52 | 0,30 | nessuno |

Costo/op = costo medio sulle sole operazioni (scambi 2,0 + SEC 0,2 + corto 0,4 sui corti; V5: il doppio più il prestito della leva). pb = punti base.
Costo alto (0,03% per lato, 6,2 pb): Sharpe netto V1 0,11, V2 -0,20, V3 0,07, V4 -0,01, V5 0,10, V6 0,05.
Segno opposto (controllo): Sharpe netto C1 -0,47, C2 -0,48, C3 -0,20, C4 -0,67, C5 -0,48, C6 -0,26; nessuno guadagna lo stesso: il segno è quello dei fondi.
Probabilità con altri N (V1): N=6 0,69, N=71 0,58; V4: 0,72 e 0,62. V dello sconto: Sharpe delle 6 varianti, tutte con |t| sotto 3 (nessuna esclusa), soglia Sharpe dello sconto 0,13.
Giorni efficaci: V1 2.251 (senza tetto 2.501), V3 2.251 (3.693), V6 2.251 (4.707): il tetto toglie fino a metà dei giorni efficaci delle varianti con pochi giorni di posizione; il t senza tetto è comunque sotto 1.
Anni con meno di 8 giorni di posizione (non giudicati): V1 2017 (0), 2019 (7), 2021 (6), 2023 (2), 2024 (5); V4 solo 2017 (3).
Correlazione con lo SPY: da 0,04 a 0,16 in valore assoluto. Base lunga (lo stesso titolo tenuto nella stessa mezz'ora degli stessi giorni, senza costi): Sharpe 0,20 (V1), 0,07 (V2), 0,57 (V3), 0,28 (V4), 0,32 (V6).
Giorni con posizione per anno (lunghi/corti), V1: 2016 3/5, 2017 0/0, 2018 4/11, 2019 1/6, 2020 20/26, 2021 1/5, 2022 21/19, 2023 2/0, 2024 3/2. Guadagno medio per operazione lordo e netto: V1 9,1 e 6,7 pb; V4 6,3 e 3,9 pb.

## Variante migliore e sensibilità
V4 (QQQ, 2%) per Sharpe netto 0,30 e V1 (SPY, 2%) 0,28: **entrambe sotto 0,70 di probabilità con sconto e con t robusto 0,8-0,9**. Le varianti vicine di V1: soglia 1,5% (V2) 0,11 e soglia 3,0% (V3) 0,13: il picco è solo a 2%, non c'è un guadagno stabile al variare della soglia. La leva (V5) non cambia lo Sharpe (0,26) e raddoppia la discesa; il filtro del volume toglie quasi tutti i lunghi (12 su 61) e il guadagno. Il 2021 è negativo in tutte le varianti con il segno giusto, il 2016 anche.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati. Controlli (in `controllo_dati.md`, scritti prima dei rendimenti): SPY 2.264 giorni con barre, 2.251 validi (13 scartati: mezze sedute e giorno dopo); QQQ 2.244 validi (20 scartati, soprattutto minuti senza scambi); nessun salto di r15 oltre il 10%.
* Il prezzo di uscita è la chiusura della barra delle 15:59, non l'asta di chiusura: rischio dichiarato nelle regole, non misurato qui. Se il flusso dei fondi arriva nell'asta (come dice la tesi) il lordo qui non lo vede; serve il prezzo d'asta per dirlo.
* `r15` con la chiusura delle 15:29 o con l'apertura delle 15:30 decide diversamente 1 giorno su 2.251 (soglia 1,5%), 0 a 2% e 3%: la scelta della voce 1 non pesa.
* La tabella della prova 30 non ha celle per SPY e QQQ né per i giorni sopra l'1,5%: non usata come colonna.

## Varianti non previste che proporrei (non eseguite)
* Uscita all'asta di chiusura (serve il prezzo d'asta) invece della barra delle 15:59, perché la tesi dice che il flusso arriva nell'asta.
* Soglia in unità di volatilità del giorno invece di una percentuale fissa (la leva dei fondi reagisce al movimento rispetto alla volatilità; 2018 e 2022 hanno giorni diversi).
* Entrata più tardi (15:45) con lo stesso segnale delle 15:30: è un'altra prova, non un ritocco.

## Domande aperte
1. `r15` con la chiusura delle 15:29 invece dell'apertura delle 15:30 (voce 1 di `VERIFICA.md`): confermate? (cambia 1 giorno su 2.251 a soglia 1,5%.)
2. Costo del corto «non ha costo ... si conta»: letto come 1% annuo su 252 giorni (0,004%): confermato? (peso massimo 0,4 punti base sui corti.)
3. Giorni efficaci col tetto: usato per t, sconto e confronto; `esame.py` in sé non ha il tetto (la decisione sta in STATO e nelle revisioni): va messo in `esame.py`?
4. La correlazione della 4 (QQQ) si calcola con lo SPY, la base di confronto è QQQ lungo: voluto?
5. Anni con meno di 8 giorni di posizione (V1: 5 anni su 9) non giudicati come da regole; per la V1 l'unico anno negativo con almeno 8 giorni è il 2016 (-0,28%).

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (16 voci); le decisive: 1 (`r15` con la chiusura delle 15:29), 4 (costo del corto 0,004% e confronto con la prova 14), 9 (base senza costi), 11 (tetto ai giorni efficaci), 12 (V dello sconto sulle 6 varianti), 13 (anni con meno di 8 giorni non giudicati).
