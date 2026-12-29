# Prova 213: risultati (2016-2024, calcolo del 29 dicembre 2026)

## Riepilogo
**V1 (fissata) non passa la lettura scritta prima.** Cadono le condizioni 1, 2 e 3; passa solo la 4. Anche V2, riportata, resta sotto lo SPY.
Il periodo 2025-2026 non è stato aperto né letto. Nessuna revisione fatta.

| Condizione (V1) | Numero | Soglia | Esito |
|---|---|---|---|
| 1. Rendimento annuo composto contro SPY | 8,09% contro 14,41% | sopra | non passa |
| 1. Discesa più grande contro SPY | -48,8% contro -33,7% | non peggiore | non passa |
| 2. Probabilità (con lo sconto) di Sharpe sopra lo SPY | 0,088 (senza sconto 0,145) | 0,80 | non passa |
| 3. Probabilità (con lo sconto) della differenza V1 meno SPY | 0,087 | 0,80 | non passa |
| 4. Giri rimescolati che passano la condizione 1 | 18 su 1.000 | al massimo 50 | passa |

Giri rimescolati che passano insieme le condizioni 1, 2 e 3: 0 su 1.000. Il 65,8% dei giri rimescolati rende più della V1 vera (mediana 9,42% l'anno): il mese giusto del calendario non ha aggiunto nulla.

## La prova come è scritta e scala di tempo
`REGOLE.md`, «Lettura scritta prima (2016-2024)»: «V1 passa solo se valgono tutte: 1. rendimento annuo composto sopra lo SPY degli stessi giorni **e** discesa più grande non peggiore [...];
2. probabilità, con lo sconto per le 2 versioni, che lo Sharpe di V1 sia sopra quello dello SPY almeno 0,80 [...]; 3. la serie differenza V1 meno SPY, con lo sconto per le 2 versioni, ha probabilità almeno 0,80;
4. con il segnale rimescolato (sotto) la condizione 1 passa al massimo in 5 giri su 100.» Scala: si decide una volta al mese (aste di chiusura), si misura giorno per giorno.

## Implementazione
`scarica.py` (Yahoo, in `ricerca/dati/p213/`, 20 MB), `prova.py` (conto, lettura, rimescolato), `AMBIGUITA.md` (letture, scritte alle 07:00 UTC prima di ogni rendimento), `risultati/`.
Azioni: `ricerca/dati/p176d_barre.parquet`. Commit: non salvato in git e storia non letta (vincolo dell'incarico). Seme 213. Due corse danno gli stessi numeri alle cifre stampate.

## Varianti provate
Due versioni (V1, V2) e il controllo «altri 11 mesi». Registro: `varianti.csv`, 6 righe: la prima corsa (07:05) conteneva nella lista delle azioni UWTI e DWTI, che non sono azioni; tolti con la lista già scritta
nel codice e rifatto (07:09). I numeri non cambiano alle cifre stampate. Il registro non ha la colonna del commit.

## Risultati
| | V1 (fondi) | V2 (azioni) | Controllo: altri 11 mesi | SPY |
|---|---|---|---|---|
| Giorni | 2.264 | 2.263 | 2.264 | stessi |
| Rendimento annuo composto | 8,09% | 13,55% | 10,54% | 14,41% (Yahoo), 14,48% (Alpaca) |
| Discesa più grande | -48,8% | -36,4% | -39,3% | -33,7% / -33,8% |
| Sharpe su 252 giorni, oltre i contanti | 0,37 | 0,65 | 0,46 | 0,73 / 0,75 |
| Probabilità di Sharpe sopra SPY, con sconto | 0,088 | 0,266 | 0,108 | |
| Probabilità della differenza, con sconto | 0,087 | 0,273 | 0,174 | |
| t robusto | 1,09 | 2,08 | 1,54 | |
| Anni non positivi (oltre i contanti) | 2018, 2022 | 2018, 2022 | 2016, 2018, 2022 | |
| Spese l'anno | 0,95% | 0,22% | non salvate | |
| Scambio l'anno (volte il conto, compre più vendite) | 19,2 | 4,1 | non salvato | |

Sharpe su 365 giorni: non applicabile (giorni di borsa). Operazioni: V1 108 mesi da 5 fondi; V2 72 mesi da 50 azioni (2019-2024), prima è solo SPY.

**Esame intero (accanto, fuori dalla lettura)**: non passa né V1 (anni negativi, t 1,09, probabilità di Sharpe sopra zero con sconto 0,780) né V2 (anni negativi, t 2,08; probabilità 0,947).

Rendimento per anno (V1 / V2 / SPY Yahoo): 2016 4,7 / 13,0 / 12,0; 2017 10,6 / 21,7 / 21,7; 2018 -5,2 / -5,0 / -4,6; 2019 32,0 / 28,0 / 31,2; 2020 14,4 / 26,9 / 18,3; 2021 7,6 / 23,9 / 28,7;
2022 -14,9 / -23,7 / -18,2; 2023 27,2 / 30,5 / 26,2; 2024 4,2 / 19,6 / 24,9.

## Variante migliore e varianti vicine
V2 è la migliore delle due, ma rende 0,9 punti l'anno meno dello SPY con discesa peggiore. Non ci sono varianti vicine nelle regole. V2 con -30% sui titoli spariti: 13,39%, discesa -36,4%, probabilità 0,261.

## Anomalie e possibili errori di dati
* La discesa di V1 è quella di gennaio-marzo 2020: a marzo, il mese sceglie XOP, VNQ, IYR, XHB, ITB.
* V1 sceglie spesso gli stessi fondi: XBI in 45 mesi su 108, IBB e SOXX in 36, GDX in 32.
* Rifacimento separato di V1 dai soli prezzi di fine mese: stessi rendimenti mensili, con scarto uguale alle spese (al massimo 0,13% in un mese, mai positivo).
* UWTI e DWTI passavano il filtro dell'elenco delle barre (vedi sopra). Il caricatore non è stato toccato.
* Filtro «americane» imperfetto: per esempio Linde resta fuori (nome con «plc» e senza società in `legame.py`) e BP resta dentro. 861 serie escluse in tutto il periodo; 2,5% delle righe di lista senza società.
* V2: 7 titoli spariti mentre erano in mano (date compatibili con acquisizioni, non controllate una per una); 57 correzioni di `rettifiche.py`; 83.383 barre a volume zero tolte.
* Il disco della macchina è al 98% (circa 2 GB liberi al momento del calcolo).
* Il blocco delle aree ha rifiutato una scrittura con percorso relativo dentro `prova_213/` (l'ha presa per un file delle crypto); riscritta con il percorso assoluto.

## Cosa non è verificato
Revisione indipendente; correttezza di `legame.py` e della lista delle società uscite; che la chiusura giornaliera di Yahoo e Alpaca sia il prezzo d'asta; tariffe SEC, FINRA e d'asta; la storia di OIH prima del 2012 su Yahoo
(entra nel segnale); le rettifiche dei dividendi di Yahoo oltre il controllo sui salti.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Letture delle regole scelte
Sono in `AMBIGUITA.md`, punti 1-13 e la correzione dopo la prima corsa. Per trasparenza: per un controllo sui dati ho cercato tre parole in `prova_134/AMBIGUITA.md` e `VERIFICA.md` (è uscita una sola riga, sull'elenco dei titoli, senza risultati) e ho letto l'inizio di `prova_134/REGOLE.md`.
