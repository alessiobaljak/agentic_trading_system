# Prova 185: più SPY nei giorni ricchi di dividendi. Esito: **NON PASSA**
**Attenzione: solo dal 1/7/2020 al 31/12/2024** (la data di pagamento prima non c'è) e **un solo anno di ribasso, il 2022**. 0,01% per lato. Letture: `AMBIGUITA.md`.

## Controlli sui dati (superati)
* Azioni note per pagamento: 92,4 / 92,7 / 92,9 / 93,0 / 91,4% (2020-2024, soglia 85%). Mancano le società a più classi (BNY, V, MA, NKE, UPS, CMCSA, CME, SPG...).
* Date contro i comunicati SEC: 48 su 50 uguali (96%, soglia 95%), senza correzioni a mano (115 estratte per averne 50 lette).
* SPY: rendimento anno per anno uguale a Yahoo (0,01 punti). Nessun prezzo d'asta lontano oltre il 5%.

## Versioni (annuo composto; SPY stessi giorni 17,0%, discesa -24,5%)
| V | annuo | contro SPY | contro SPY costante | discesa | anni sopra SPY | senza i 5 migliori | t differenza | probabilità* | spese 0,005 / 0,02% (contro SPY) |
|---|---|---|---|---|---|---|---|---|---|
| **V0** 1,8/0,8 | 19,0% | +2,0 | +2,4 | -23,7% | 3 su 5 | -1,0%/anno | 0,65 | 0,59 e 0,55 | +2,4 / +1,1 |
| V1 1,5/1,0 | 19,3% | +2,3 | +1,6 | -25,5% | 4 | +0,5% | 0,79 | 0,65 e 0,55 | +2,5 / +1,9 |
| V2 2,0/1,0 | 21,5% | +4,5 | +3,0 | -27,9% | 4 | +1,0% | 0,79 | 0,65 e 0,57 | +4,9 / +3,6 |
| V3 V0 senza esclusioni | 16,6% | -0,5 | -0,5 | -27,0% | 4 | -3,0% | -0,04 | 0,32 e 0,41 | -0,1 / -1,3 |

\* contro SPY a esposizione costante: esame della differenza con lo sconto per 4 versioni, e probabilità di Sharpe più alto. Soglia 0,80 per tutte e due.

## Lettura voce per voce (V0)
1. Più dello SPY con discesa non peggiore: **sì** (19,0 contro 17,0; -23,7 contro -24,5).
2. Almeno 1 punto e 4 anni su 5: **no** (+2,0 punti, ma 3 anni su 5).
3. Probabilità almeno 0,80 contro SPY costante: **no** (0,59 e 0,55; t robusto 0,65).
4. Positiva senza i 5 giorni migliori: **no**.
V1 e V2 passano 2 e 4 ma non 1 (discesa peggiore) né 3; non sostituiscono la V0.
## Anni (V0 meno SPY, punti)
2020 (mezzo anno) +1,4; 2021 +12,9; 2022 +7,9; 2023 -3,5; 2024 -11,4. Esame intero contro SPY: t robusto 2,15 (sotto 3), 2022 negativo.

## Rimescolati e controlli
* 20 rimescolati: 1 passa le condizioni 1, 2 e 4; il vero (+2,0) sta sotto il 95° percentile (+3,1), 4 rimescolati su 20 fanno meglio. **Non vale.**
* 1.133 giorni, 191 ricchi (154 blocchi), 308 ordini, spese 0,76% l'anno, esposizione media 0,97. Primo del mese: 52 giorni ricchi; metà mese: 35.
* SPY nei giorni ricchi +15,5 punti base contro +5,0 negli altri, ma cala ogni anno: 29,6 / 38,4 / 17,1 / 6,8 / -9,9 (2020-2024).
* Conferma su altri titoli (differenza contro il fondo tenuto): QQQ +4,1, IWM +3,7 punti; stesso disegno per anno, 2023-2024 negativi. Non è una prova indipendente (stessi giorni).

## Cosa può sbagliare
* L'effetto si è spento nel 2023-2024 (dopo la pubblicazione, o solo caso: il t è molto basso).
* Aprile-giugno 2020 ha date di pagamento incomplete (42% mancanti a marzo): la soglia di luglio-settembre 2020 è meno affidabile.
* Senza le società a più classi il segnale è parziale. Il simbolo BNY mescola un fondo e la banca (senza azioni note, quindi fuori).
* Azioni in circolazione con errori di unità nella SEC: filtro aggiunto dopo aver visto il valore dell'universo, prima dei rendimenti.
* La prima seduta del mese è spesso «ricca»: il segnale si confonde col calendario.
Domanda aperta: nessuna che cambi l'esito. Periodo chiuso non aperto. File: `risultati/varianti.csv`, `serie.csv.gz`, `esito.json`; test `test_prova185.py` (4 passati).
