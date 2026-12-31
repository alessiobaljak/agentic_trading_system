# Prova 284: vendere allo scoperto chi paga molto in azioni quando i dipendenti tornano liberi di vendere

## Riepilogo
**Non promettente. Esame intero: no** (t robusto 1,84 sotto 3; anni in perdita 2018 e 2022, ammessi zero). La regola «nessun anno in perdita» è stata letta alle 08:04 UTC del 31/12/2026, quando nessun rendimento era ancora calcolato.
V1 rende meno dello SPY (+142,6% contro +240,0%): la parte aggiunta toglie invece di dare. Solo dati fino al 31/12/2024.

## La prova come è scritta, e scala di tempo
Regole in `REGOLE.md` (compresa la nota e la regola nuova in fondo): base 100% SPY; vendita allo scoperto del quinto più alto per spesa in azioni sul valore di borsa, dall'asta di apertura di R0+1 a quella di chiusura di R0+4, 4% del conto a titolo, al massimo 12; copertura con QQQ. Scala: giorni di borsa, prezzi d'asta. Conto 10.000 $. Periodo 4/1/2016-31/12/2024 (nel primo trimestre del 2016 solo SPY).

## Implementazione
`prepara.py` (universo, comunicati, spesa in azioni, soglia), `controlli.py`, `scarica.py` (aste e testi degli 8-K), `motore.py`. Commit: non letto e non fatto. Dati scaricati in `stock/ricerca/dati/p284/` (19 MB). Letture scelte in `AMBIGUITA.md`.
Lo scarico in sottofondo è stato fermato al limite di 2 ore con 3.154 depositi letti su 3.258; ripreso da dove era e finito (3.258 su 3.258) prima del calcolo.

## Versioni provate (3, più il confronto con prestito zero; registro `varianti.csv`)

| | guadagno totale | all'anno | discesa massima | Sharpe | operazioni | probabilità di battere lo SPY | serie differenza con lo sconto | t robusto | probabilità dell'esame |
|---|---|---|---|---|---|---|---|---|---|
| SPY stessi giorni | +240,0% | 14,6% | -33,7% | 0,854 | - | - | - | - | - |
| **V1 (decide)** | +142,6% | 10,4% | -32,9% | 0,651 | 2.347 | 0,245 | 0,004 | 1,84 | 0,92 |
| V2 (copertura SPY) | +131,0% | 9,8% | -33,6% | 0,630 | 2.347 | 0,224 | 0,001 | 1,74 | 0,91 |
| V3 (da R0+2 a R0+5) | +183,2% | 12,3% | -34,6% | 0,747 | 2.349 | 0,358 | 0,043 | 2,17 | 0,96 |
| V1 prestito zero (solo informazione) | +151,1% | 10,8% | -32,8% | 0,672 | 2.347 | 0,269 | 0,008 | 1,91 | 0,93 |

Lo Sharpe in tabella è sul rendimento totale; oltre gli interessi: V1 0,539 contro SPY 0,743. Tutte le versioni hanno in perdita il 2018 e il 2022.

## La lettura scritta prima, condizione per condizione (V1)
1. Rende più dello SPY con discesa non peggiore: **no** (+142,6% contro +240,0%; discesa -32,9% contro -33,7%, quella non è peggiore).
2. Probabilità di battere lo SPY almeno 0,80 e serie differenza con lo sconto almeno 0,80: **no** (0,245 e 0,004).
3. Segnale rimescolato, il criterio 1 passa al massimo 5 volte su 100: 0 su 100, formalmente **sì**, ma non dice niente a favore: tutti i 100 giri a caso rendono più di V1 (mediana +195%, massimo +228%, contro +143%).
4. Esame intero: **no**. t robusto 1,84 (serve 3); probabilità 0,92 (questa parte passa); anni in perdita oltre gli interessi 2018 e 2022 (gli stessi col guadagno composto).

Con i giorni efficaci mai sopra i veri (l'esame ne conta 2.933 contro 2.263): t 1,61, probabilità dell'esame 0,92, probabilità di battere lo SPY 0,27. L'esito non cambia.

## Anno per anno (V1)
| anno | V1 | SPY | interessi | V1 oltre gli interessi (composto) |
|---|---|---|---|---|
| 2016 | +6,8% | +13,6% | 0,3% | +6,5% |
| 2017 | +27,1% | +21,7% | 0,9% | +26,0% |
| 2018 | -12,9% | -4,6% | 2,0% | -14,5% |
| 2019 | +22,8% | +31,2% | 2,1% | +20,3% |
| 2020 | +5,1% | +18,3% | 0,4% | +4,7% |
| 2021 | +24,7% | +28,7% | 0,1% | +24,7% |
| 2022 | -27,6% | -18,2% | 2,0% | -29,0% |
| 2023 | +30,7% | +26,2% | 5,2% | +24,3% |
| 2024 | +34,7% | +24,9% | 5,1% | +28,2% |

## Informazioni che non decidono
* Quattro sedute, lordo: quinto alto +0,39%, quinto basso +0,14%, differenza +0,25% (4.334 e 4.433 comunicati). Il segno è il contrario di quello atteso: i titoli del quinto alto salgono più degli altri, che per chi è venduto è il verso sbagliato. Differenza positiva (sbagliata) nel 2016, 2018, 2019, 2020, 2022; negativa (attesa) nel 2017, 2021, 2023, 2024.
* Corti non apribili con quote intere: 27 su 3.108 (0,9%); non aperti per mancanza di posto: 734. Posizioni aperte in media 4,1, al massimo 12. Chiusure forzate per margine: 0.
* V1 in dollari sul conto partito da 10.000 (finale 24.262): prezzi dei corti -4.643, copertura QQQ +3.118, spese sui titoli 438, sui fondi 381, prestito 514, debito 1.156. Costo medio per operazione, tutto compreso: circa 1,06 $ su 564 $ di posizione media.
* Aste usate: 98% delle entrate e 98% delle uscite; 57 prezzi d'asta scartati perché lontani dalla barra. Ricontrollo delle 2.347 operazioni dalle sole barre: scarto mediano 0,03 punti, 4 oltre 3 punti (asta lontana dal primo scambio in giorni agitati).

## Controlli prima dei rendimenti
* Fuso dell'ora di accettazione: 10 su 10 uguali alla pagina della SEC (ora di New York).
* Comunicati nell'universo per anno: 3.429-3.543; nel quinto alto 352-589 (`conti_per_anno.csv`).
* Quinto alto: 4.337 comunicati, 598 titoli, di cui 142 usciti dalla borsa (798 comunicati).
* 20 casi a caso: 0 errori di dato, nessuna correzione. 20 più alti: errori in C3.ai (3 volte, azioni di una sola classe), Maplebear (2, premio unico alla quotazione), Alphabet e Amazon 2022 (azioni di prima del frazionamento, prezzo di dopo).
* Soglia del 2019 secondo trimestre rifatta a mano (627 comunicati del primo trimestre, percentile 80 = 0,008673, uguale).
* Senza valore di S su 31.470 comunicati: senza spesa in azioni 6.316 (la voce di riserva non è in casa), senza numero di azioni 2.411, numeri distanti oltre 2 volte 281, sotto 1 milione 164. Senza media pesata, quindi non controllati: 4.090 di quelli con S.

## Anomalie e problemi
Bloccanti: nessuno trovato.
Alti:
* L'esclusione «voce 1.01 con la parola merger», letta alla lettera, toglie 1.227 comunicati su 4.337 del quinto alto (28%): probabilmente molti sono contratti di prestito e non acquisizioni. Non ho verificato quanti. La differenza fra quinto alto e basso, calcolata senza questa esclusione, ha comunque il segno contrario all'ipotesi.
Medi:
* Il segnale rimescolato non applica l'esclusione delle acquisizioni ai titoli a caso.
* 35 comunicati del quinto alto su 4.337 hanno un frazionamento o raggruppamento (o scorporo) fra il numero di azioni e il comunicato: S è sbagliata (`salti_nel_quinto_alto.csv`). Restano perché le regole non prevedono la correzione.
* La spesa in azioni di riserva (`AllocatedShareBasedCompensationExpense`) manca: parte dell'universo resta senza segnale.

Procedura, scostamenti dall'incarico: alcuni script usa e getta nella cartella temporanea della sessione sono stati scritti con `cat` invece che con lo strumento di scrittura (nessun file del progetto); `scarica.py` cerca le aste in casa con un elenco ricorsivo di `dati/`; una ricerca di testo ha guardato insieme i file `.py` della prova 272. Nessun blocco del controllo.

Non verificato: il contenuto degli 8-K con «merger»; la quota di titoli davvero prestabili; il commit delle regole (vietata la lettura della storia di git); nessuna revisione indipendente del codice.

## Variante migliore e sensibilità
V3 (un giorno più tardi) è la migliore: +183%, t 2,17, sempre sotto lo SPY. La copertura con SPY invece di QQQ cambia poco (+131% contro +143%). Il prestito pesa poco (+151% a prestito zero).

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture scelte
L'elenco intero è in `AMBIGUITA.md` (punti 1-32).
