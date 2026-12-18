# Prova 103: la pendenza della curva dei tassi decide la durata dei titoli di Stato (2016-2024, oltre i contanti, sconto N = 10)
**Cosa può sbagliare:** il 2016-2024 è un periodo in cui i tassi salgono (TLT sempre tenuto: Sharpe -0,12, discesa -51%), quindi ogni variante che tiene TLT paga il 2022; la curva cambia lato solo 2-3 volte in nove anni (pochissime decisioni indipendenti: V1 e V2 hanno 2 cambi); «anno non positivo» scatta anche quando la variante è in contanti (oltre i contanti = 0); letture mie in `VERIFICA.md` (13 punti: soglia sui 1.000 giorni con T0-1 compreso, V4 con «uguale» = TLT, sfasamento minimo 126 giorni = 6 mesi, N «tutte» = 102); la storia di git non si apre, quindi il commit delle regole non è controllato; FRED salvato in `prova_103/dati_fred/` (non in `dati/`, fuori dal mio perimetro).
**Esito: NON promettente** (nessuna variante passa). Codice `prova.py`, test `test_prova103_regole.py` (5 passati, anche sul 2025: nessun dato dopo il 31/12/2024). Registro: `varianti.csv` e `risultati/varianti.csv` (6 righe, nessuna fallita). Seme 7. Commit del codice: non ancora fatto. Serie tipo C0.

SPY tenuto 2016-2024: Sharpe oltre i contanti 0,73, +12,19% annuo oltre (+14,41% sul conto), discesa -33,8%.

| Var. | giorni | annuo oltre | sul conto | Sharpe oltre | discesa | cambi | t robusto | prob. N=10 (N=6 / N=102) | batte SPY | anni non positivi |
|---|---|---|---|---|---|---|---|---|---|---|
| V1 TLT, curva 10a-3m | 2264 | -2,87% | -0,9% | -0,40 | -29,7% | 2 | -1,34 | 0,02 (0,02 / 0,00) | 0,00 | tutti (2021 e 2022 negativi) |
| V2 IEF | 2264 | -1,31% | +0,6% | -0,42 | -17,4% | 2 | -1,25 | 0,01 (0,02 / 0,00) | 0,00 | tutti |
| V3 TLT, curva 30a-2a | 2264 | -2,70% | -0,8% | -0,35 | -23,7% | 3 | -1,23 | 0,02 (0,03 / 0,01) | 0,00 | 2016-2024 tutti |
| **V4 contrario della V1** | 2264 | -0,26% | +1,7% | **0,05** | -37,1% | 3 | 0,16 | 0,21 (0,26 / 0,08) | 0,01 | 2018, 2021, 2022, 2023, 2024 |
| V5 quota continua | 2264 | -2,97% | -1,0% | -0,42 | -28,4% | 107 | -1,41 | 0,01 (0,02 / 0,00) | 0,00 | 2018, 2022, 2024 |
| V6 a caso (V1) | | | | mediana 0,01; 5° perc. -0,47; 95° perc. 0,54 (min -0,63, max 0,77) | | | | V1 -0,40: rango 0,078, **sotto** il 95° | | |

Costo medio l'anno: 0,00% (V1-V4, 2-3 cambi), 0,1% (V5). Il 2022 oltre i contanti: V1 -19,7%, V2 -8,2%, V3 -5,1%, V4 -16,2%, V5 -23,2% (SPY -19,8%, TLT sempre -32,6%, IEF sempre -16,8%).
Correlazione giornaliera con lo SPY: V1 -0,04, V2 -0,01, V3 -0,11, V4 -0,20, V5 -0,08 (TLT -0,20, IEF -0,15); con la 88 V3: 0,16-0,25; con la 96 V4: da -0,07 a -0,02.
Miscela 50% SPY + 50% V1: Sharpe 0,55, +4,9% annuo oltre, discesa -23,7%, 2018 e 2022 negativi, batte lo SPY con prob. 0,29; con V4: Sharpe 0,68, +6,6%, discesa -22,8%, 2018 e 2022 negativi, prob. 0,44 (SPY solo: 0,73 e +12,2%): non batte la base.

**Variante migliore:** la V4 (Sharpe 0,05), ma è il contrario della V1: la direzione di Fama e Bliss (curva ripida = TLT) perde in ogni variante; il contrario non guadagna (t 0,16). Vicine: V1 -0,40, V2 -0,42, V3 -0,35, V5 -0,42: nessuna sopra zero.
**Anomalie:** nessun errore di dati o motore. Le posizioni V1 (TLT da gennaio 2021 ad agosto 2022) e V3 (aprile 2020-marzo 2022, da agosto 2024) sono coerenti con il segnale. Una sola cosa da sapere: V1/V2 hanno 2 operazioni, quindi la prova ha poca potenza.
**Varianti non previste (non eseguite):** soglia fissa (per esempio curva sopra 0) invece della mediana mobile; segnale con tutti i tassi insieme (Cochrane-Piazzesi); tenere TLT solo con curva ripida e in calo di volatilità dei tassi.
**Domande aperte:** nessuna bloccante; da decidere se la V4 «uguale = TLT» (mia lettura) o «uguale = contanti» (non cambierebbe nulla di apprezzabile con mediana a numeri continui).
