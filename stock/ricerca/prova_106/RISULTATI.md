# Prova 106: RSP contro SPY, risultati (18 dicembre 2026; periodo 4/1/2016 - 31/12/2024, 2.264 giorni)

**Cosa può sbagliare:** (1) RSP prima del 4/1/2016 viene da Yahoo (copia in `dati/`), solo per i segnali; la V1 con RSP tutto Yahoo dà Sharpe 0,70 contro 0,69 e un solo mese diverso. (2) Prezzi Alpaca arrotondati a 2 decimali. (3) V4 con 100% lungo e 100% corto: dimensionamento letto da me. (4) Prima esecuzione registrata con un errore (notte del primo giorno senza chiusura precedente): rifatta, le prime 6 righe di `varianti.csv` sono superate (vedi note).
Regole: `REGOLE.md`; letture chiuse: `VERIFICA.md`. Codice `prova.py` (non ancora committato), test `test_prova106_regole.py` (5 passati). Dati: `risultati/` (risultati.json, rendimenti_giornalieri.csv, posizioni.csv, controllo_a_caso.csv).

| Variante | Sharpe oltre contanti | Annuo oltre contanti | Discesa | t robusto | Prob. sconto N=6 (N=8; N=105) | Batte lo SPY | Anni non positivi | Cambi | Costo/anno |
|---|---|---|---|---|---|---|---|---|---|
| SPY tenuto | 0,73 | 12,19% | -33,8% | 2,48 | | | 2018, 2022 | | |
| RSP tenuto | 0,58 | 9,40% | -39,1% | 1,81 | | | 2018, 2022 | | |
| V1 RSP se D>0 (12 mesi) | 0,69 | 11,33% | -34,1% | 2,32 | 0,79 (0,75; 0,36) | 0,45 | 2018, 2022 | 13 | 0,18% |
| V2 (6 mesi) | 0,71 | 11,66% | -34,1% | 2,37 | 0,80 (0,76; 0,37) | 0,47 | 2018, 2022 | 15 | 0,21% |
| V3 contrario di V1 | 0,61 | 10,03% | -39,5% | 1,91 | 0,71 (0,66; 0,27) | 0,35 | 2018, 2022 | 13 | 0,18% |
| V4 lungo-corto in pari | -0,06 | -0,51% | -21,7% | -0,17 | 0,08 (0,06; 0,00) | 0,01 | 2016, 2017, 2019, 2021, 2023 | 13 | 0,36% |
| V5 RSP sopra media 200 giorni | 0,37 | 3,99% | -28,6% | 1,17 | 0,44 (0,39; 0,09) | 0,13 | 2018, 2022, 2023 | 17 | 0,13% |

**Esito: non promettente (nessuna variante passa).** Migliore: V2 (Sharpe 0,71), ma sotto lo SPY tenuto (0,73): batte lo SPY con probabilità 0,47, t 2,37, anni 2018 e 2022 negativi (anche lo SPY); sopra 0,80 solo la probabilità con sconto N=6 (0,8038), che con N=8 scende a 0,76.
**V1 contro il controllo a caso:** Sharpe 0,69, 95° percentile 0,77 (mediana 0,67, rango 0,631): non sopra. V1 e V3 contano tutte e due: nessuna ha una tendenza utile, V3 è peggiore di V1 ma la differenza è piccola. Contro RSP tenuto (accanto): V1 0,63, V2 0,65, V3 0,54.
**V4 (la differenza pura):** senza prestito Sharpe 0,11, con prestito 3% -0,39: la tendenza relativa RSP-SPY a 12 mesi non guadagna come differenza. Correlazione con lo SPY: V1 0,99, V2 0,99, V3 0,96, V4 -0,04, V5 0,64.
Anni 2018 / 2020 / 2022 / 2023 oltre i contanti: SPY -6,4 / +17,9 / -19,8 / +20,0%; RSP -9,6 / +12,2 / -13,4 / +8,1%; V1 -6,3 / +17,2 / -15,8 / +13,5%; V2 -7,5 / +17,2 / -16,0 / +15,0%; V4 +2,7 / +2,4 / +0,7 / -2,0%.
Anomalie: nessun errore di motore o dati oltre al punto (4); RSP Alpaca parte dal 2016 anche nel file «2015».

## Letture scelte (dettaglio in `VERIFICA.md`)
Finestra di D da fine mese a fine mese; D = 0 va al ramo «altrimenti»; RSP prima del 2016 da Yahoo solo per i segnali; ordine all'apertura dopo, entrata iniziale con costi; commissione 0,05% a mercato + scarto 0,02% RSP e 0,01% SPY, niente tassa SEC; V4 100%/100% con prestito 1% (accanto 0% e 3%) e contanti sul ricavato; V5 con segnale mensile e media 200 giorni inclusa; controllo = spostamento circolare dei 108 pesi mensili (6-102 mesi); sconto giudicato con N=6, N=8 e N=105 accanto; serie scritte sul conto per l'esame (V4 tipo E: conto = oltre i contanti + contanti).
