# Prova 375: quanto costa davvero comprare e vendere i fondi che usiamo (2 gennaio 2027)
Misura, non strategia. Regole salvate prima: `REGOLE.md`. Programma `misura.py`, celle in `celle.csv`, tabelle `per_fondo.csv` e `per_anno.csv`.
114 giorni dal 2016 al 2024 (uno ogni 20 sedute), 10 secondi dalle 9:35 e dalle 15:50; 1.420 celle, 76 vuote, nessuna troncata.

## Mezzo scarto (il costo di un ordine a mercato), per lato
| Fondo | Ipotesi delle prove | Medio vero, 9:35 | Medio vero, 15:50 | 9 volte su 10 sotto | **Da usare nelle prove nuove** |
|---|---|---|---|---|---|
| SPY | 0,02% | 0,0018% | 0,0018% | 0,0026% | **0,005%** |
| QQQ | 0,02% | 0,0030% | 0,0030% | 0,0046% | **0,005%** |
| IEF | 0,05% | 0,0050% | 0,0048% | 0,0054% | **0,0054%** |
| SSO | 0,05% | 0,0097% | 0,0103% | 0,0142% | **0,0142%** |
| QLD | 0,05% | 0,0129% | 0,0114% | 0,0199% | **0,0199%** |
| BIL | 0,05% | 0,0072% | 0,0068% | 0,0109% | **0,0109%** |
| BOXX (da fine 2022, 12-21 giorni) | 0,05% | 0,0118% | 0,0056% | 0,0285% la mattina, 0,0049% la sera | **0,0285% / 0,005%** |

10.000 $ stavano dentro la quantità mostrata al miglior prezzo praticamente sempre (BIL alle 9:35: 98,7%).
Nel 2020 gli scarti di SSO e QLD alle 15:50 si sono allargati (9 volte su 10 sotto 0,047% e 0,070%); SPY, QQQ e IEF quasi no.

## Accanto: il conto insieme (prova 374, versione A) con lo scarto misurato, 2016-2024 (`accanto_374.py`)
| | l'anno | discesa | spese, punti l'anno | debito, punti l'anno | 2022 | anni in perdita |
|---|---|---|---|---|---|---|
| scarto prudente (quello che decide) | 31,2% | −24,4% | 3,24 | 2,61 | +0,5% | nessuno |
| scarto misurato | 34,5% | −23,1% | 0,74 | 2,61 | +3,7% | nessuno |
| scarto misurato, un giorno di ritardo | 27,6% | −30,1% | | | −17,0% | 2022 |

La 374 non cambia e non si rigiudica: la versione che decide resta quella con lo scarto prudente.

## Che cosa regge e che cosa no
* **Regge**: sui fondi grandi pagavamo nei conti da 7 a 11 volte il costo vero. Chi compra e vende spesso SPY, QQQ e IEF è stato giudicato troppo severamente.
* **Non regge**: la misura è delle quotazioni, non di ordini nostri. Un ordine a mercato può finire peggio se il prezzo si muove mentre parte; sul demo due ordini dello SPY (21 e 22 dicembre 2026) sono finiti a −0,001% e +0,008% dal prezzo letto prima. Non vale per le azioni singole né per gli altri fondi.
* Il costo più grande che resta al conto insieme è il **debito** (2,6 punti l'anno).
