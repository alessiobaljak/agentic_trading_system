# Prova 181: il modello della notte (176) che impara i 5 giorni dopo, fra 1.500 azioni (regole scritte prima del calcolo, 24/12/2026)
## Perché si prova
Il modello ad alberi della 176 funziona sulla notte; nessuna prova l'ha mai fatto imparare su una tenuta di più giorni. Con 5 giorni si fanno un quinto degli ordini e si dipende meno dal prezzo dell'asta, che è il punto debole della notte.
Lo scout (24/12, giro delle 14:43) lo stima sotto le soglie: Avramov, Cheng e Metzker 2023 (https://pubsonline.informs.org/doi/fpi/10.1287/mnsc.2022.4449) e Blitz e altri 2023 (https://www.robeco.com/en-int/insights/2023/07/the-term-structure-of-machine-learning-alpha) trovano poco o niente al netto sulle azioni grandi; le prove 29 e 31 (37 segnali, bersaglio a un mese) erano negative.
Si calcola lo stesso perché i dati ci sono: decisione del proprietario del 7 dicembre («i dati devono dirci se una strategia è valida», nessuna idea scartata con una stima). Probabilità stimata di riuscita: 0,10.
**Cosa può farla fallire**: poche settimane indipendenti per imparare; l'effetto sta tutto nella notte e svanisce subito; il prestito sul venduto.

## Dati (tutti già scaricati)
Righe e dati d'ingresso della 176 versione V2: `prova_176/insieme.py` (`leggi("sviluppo")`, 25 dati `T.F` di `prova_175`, tutti noti alle 15:45 di New York del giorno g). Chiusure aggiustate delle barre giornaliere dei 1.500 titoli (`dati/p167/all_*.csv.gz`), SPY con dividendi, contanti. Periodo di uso 2018-2024; il 2025-2026 non si legge.

## Regole
* **Bersaglio**: rendimento del titolo dalla chiusura di g alla chiusura di g+5 (sedute), meno lo SPY degli stessi giorni, tagliato a ±15%. Titolo che smette di quotare: ultima chiusura.
* **Allenamento**: per ogni anno 2018-2024 un modello con tutte le righe degli anni prima, tolte le ultime 10 sedute (stacco oltre la tenuta); parametri identici alla 176 V2 (200 alberi, 0,03, 15 foglie, 2.000 righe per foglia, `l2_regularization=1`, metà dei dati per nodo, `early_stopping=False`), media di 5 semi (1-5).
* **Scelta**: ogni sera, fra i titoli eleggibili della 176, i migliori N comprati e i peggiori N venduti allo scoperto all'asta di chiusura di g. Niente allo scoperto sotto −7% nel giorno né sui titoli non facili da prendere in prestito (`insieme.vietati()`); il posto passa al successivo.
* **Tenuta**: 5 sedute esatte, uscita all'asta di chiusura di g+5. Cinque fette uguali del conto, una per ogni giorno di ingresso; in tutto 50% comprato e 50% venduto, pesi uguali.
* **Spese**: 0,01% per lato (riferimento), tassa sulle vendite della 172, prestito 3% l'anno sul venduto per i giorni di calendario tenuti. Accanto: 0, 0,02% e 0,05% per lato.

## Versioni (nessun'altra)
A: N = 50 (**versione fissata**). B: N = 25. C: come A, ma il titolo resta finché il punteggio sta nella metà buona (comprati sopra la mediana del giorno, venduti sotto), 50 per lato, posti liberi al migliore disponibile. `n_versioni = 3`.

## Lettura fissata (2018-2024)
**P = SPY intero + A** (100% del conto lordo; parte comprata a debito al 6,75% l'anno su 360 giorni). Passa se: P rende più dello SPY degli stessi giorni **e** ha una discesa non superiore **e** A da sola, oltre i contanti, è positiva con t robusto almeno 2 e almeno 5 anni su 7 positivi **e** la probabilità dell'esame (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`) è almeno 0,80.
Accanto, senza decidere: A da sola sul conto con gli interessi; correlazione con la notte della 176; quanta parte del guadagno viene dalla prima notte e quanta dal resto della tenuta (rendimento medio per ogni giorno 1-5); anni; lati separati.
**Controllo a caso**: 200 rimescolamenti dei punteggi dentro il giorno: se la lettura passa più di 5 volte su 100 non dice niente.
**2025-2026**: si apre una volta sola, versione A, solo se la lettura passa e backtest-auditor scrive PASS. Se passa, prima del revisore si rifà con l'elenco completo delle società (`prova_176/completo_conto.py`).
