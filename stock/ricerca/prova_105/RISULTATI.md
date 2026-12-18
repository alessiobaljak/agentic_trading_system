# Prova 105: il petrolio anticipa le azioni (2016-2024, 108 mesi, 2.264 giorni; esame comune, oltre i contanti)

**Cosa può sbagliare**: 108 mesi sono pochi (anche nel miglior caso t robusto 2,12 sotto 3); l'effetto dello studio è più debole dopo il 2008; la V4 (il contrario) è una direzione scelta e dichiarata prima, ma ogni variante conta nello sconto; il 2022 (petrolio su, azioni giù) decide molto. Letture scelte in `VERIFICA.md`; commit del codice: non ancora committato; regole 18/12/2026.

**Esito: nessuna variante promettente.** Nessuna passa t robusto da 3, nessuna batte lo SPY con probabilità 0,80 (la migliore 0,35), nessuna ha ogni anno positivo.

| Var | Sharpe oltre contanti | annuo oltre contanti | conto annuo | discesa | t robusto | prob. N=6 / N=8 / N=104 | batte SPY | anni non positivi | cambi |
|---|---|---|---|---|---|---|---|---|---|
| SPY tenuto | 0,73 | 12,19% | - | -33,8% | - | - | - | - | - |
| V1 WTI mese ≤ 0 | 0,41 | 4,85% | 6,93% | -34,1% | 1,29 | 0,81 / 0,80 / 0,71 | 0,15 | 2016, 2018, 2022 | 53 |
| V2 Brent | 0,52 | 6,56% | 8,68% | -34,1% | 1,65 | 0,89 / 0,88 / 0,81 | 0,25 | 2018, 2022 | 53 |
| V3 WTI 3 mesi | 0,44 | 5,41% | 7,50% | -34,1% | 1,43 | 0,83 / 0,82 / 0,74 | 0,17 | 2018, 2021, 2022 | 25 |
| V4 contrario (SPY se WTI salito) | 0,62 | 6,38% | 8,49% | -26,6% | 2,12 | 0,93 / 0,93 / 0,88 | 0,35 | 2022 (-18,0%), 2023 | 52 |
| V5 quota continua | 0,53 | 6,07% | 8,17% | -32,0% | 1,68 | 0,89 / 0,88 / 0,82 | 0,26 | 2018, 2022 | 107 |
| V6 controllo a caso (V1 sfasata, seme 7) | mediana 0,47, 95° perc. 0,90 | | | | | | | | |

* Controllo: la V1 (0,41) sta al rango 0,38 del controllo, sotto il 95° percentile (0,90): non c'è nulla. La V4 (0,62), accanto, al rango 0,66 (95° percentile 0,90).
* Costo medio dei costi di scambio: V1 0,35% l'anno, V2 0,35%, V3 0,17%, V4 0,35%, V5 0,24% (commissione 0,05% + scarto 0,01% per lato).
* Accanto, senza giudicare: correlazione con lo SPY 0,79 (V1), 0,80, 0,81, 0,61 (V4), 0,88; con la 82: 0,29, 0,29, 0,41, 0,73 (V4), 0,39. Anni 2018 / 2020 / 2022 (oltre i contanti): V1 -8,2% / +1,1% / -2,9%; V4 +1,2% / +15,4% / -18,0%; SPY tenuto -6,4% / +17,9% / -19,8%.
* Miscela 50% SPY + 50% V4: Sharpe 0,77 contro 0,73 dello SPY, annuo oltre 9,5% contro 12,2%, discesa -23,7% contro -33,8% (meno rischio, meno rendimento; non decide). Con la V1: Sharpe 0,62.
* Variante migliore: V4 per Sharpe; le vicine (V1 la sua opposta, V2, V3, V5) sono tutte più basse (0,41-0,53): il segnale «petrolio sale, azioni salgono» è debole, non stabile fra anni (V4 perde nel 2022 e nel 2023). Con N=8 o N=104 l'esito non cambia (decide t e battere lo SPY).
* Registro delle varianti: `stock/ricerca/prova_105/varianti.csv` (6 righe, copia in `risultati/`); serie, posizioni, segnali mensili e controllo in `risultati/`.
* Anomalie: nessuna. WTI al 20/4/2020 (prezzo negativo) trattato come mancante. Dati: FRED fino al 31/12/2024 in `dati_fred/`.

## Letture scelte (dettaglio in VERIFICA.md)
Giorno del prezzo = riga di SPY prima di T0; «giorno del mese prima» = data meno 1 (o 3) mesi di calendario; prima del 1993 giorni lavorativi per i ranghi della V5; uguale a zero = SPY; rango con metà ai pari; N che decide = 6 (N=8 e N=104 accanto); controllo della V4 solo accanto; costi sempre a mercato 0,05%; FRED in `dati_fred/` come chiede il brief (le regole indicavano `dati/`).
