# Il regista, area azioni: memoria

## Strategie di oggi (1° gennaio 2027)
* **Paper**: la notte con il modello (176) e il conto tutte insieme (224, che dentro continua a calcolare le sue undici regole).
* **Demo**: la regola sul VIX (34, primo demo) e le feste a leva 2 (20, secondo demo).
* Le altre sono spente dal 31 dicembre 2026 e non si riaccendono. Obiettivo dal 1° gennaio 2027: ogni anno in guadagno, ogni mese quando si può, e più dello SPY con discesa non peggiore.
* Tutte hanno già visto il 2025-2026 da sole: per un conto insieme non è un periodo pulito.

## Prove già fatte sulle strategie insieme (stessi anni)
| Prova | Cosa | Versioni | Esito |
|---|---|---|---|
| 118 | 13 e sette promosse, leva e stop sul conto | 8 | nessuna passa l'esame (anni) |
| 120 | 20 serie, pesi e leva | 6 | scelta sugli stessi anni |
| 203 | ogni gennaio le migliori fra tutte | 4 | non passa |
| 217 | 12 del paper, accese secondo il passato | 4 | non passa |
| 218 | 12 del paper, secondo il clima | 4 | non passa |

Versioni provate prima della 224: **26**. Con la 224: **29**. (La 76, direttore d'orchestra, usa altre serie: non contata. 119 e 121 lavorano su una strategia alla volta.)

## Prove del regista
* **224** (regole `REGOLE_224.md`, risultati `RISULTATI_224.md`, 30 dicembre 2026): calcolate A, B, C. A 20,8% l'anno, discesa -18,2% (SPY 14,8%, -33,7%; parti uguali 18,2%, -21,6%; VIX da sola 17,3%, -16,8%): **non passa** per la sola condizione contro la migliore da sola.
  B non passa (3, 4, 7, caso); C non passa (2, due anni in perdita); parti uguali non proponibili (esame). 2025-2026 non aperto. Nessun revisore. Versioni di conti insieme provate: 29.

* **346** (regole `REGOLE_346.md`, risultati `RISULTATI_346.md`, 1° gennaio 2027): le quattro accese, 2018-2024. A (notte intera, borsa in terzi fino a 0,9) 39,3% l'anno, -13,0% (SPY 13,7%, -33,7%; notte da sola 23,6%, -9,0%): **non passa** (2, 6 per il 2018, 7). B e C non passano; parti uguali non proponibili. 2025-2026 non aperto, nessun revisore.
  La notte titolo per titolo a quote intere sta in `calcolo_346.py`. Con soldi veri chiede 30.000 $.
  Misura preliminare (`misura/346_*`): conto224, vix e feste somigliano (0,44-0,83), la notte no (0,02). **Versioni di conti insieme provate: 32.**

## File
`posizioni.py` (posizioni giornaliere delle 11 strategie su fondi), `misura.py` (misura preliminare), uscite in `misura/`; `calcolo_224.py` e `lettura_224.py` (prova 224), uscite in `risultati_224/`. Tutto solo fino al 31/12/2024.

## Misura preliminare (2018-2024, tutte le 13 presenti; `misura/`)
* Somiglianza media a coppie 0,31; le strategie sullo SPY fra 0,74 e 0,91. La 13, la 88, la 176 quasi a zero con il resto.
* Nel quinto peggiore dei mesi dello SPY guadagnano in media solo 176, 88 e 13 (oltre i contanti); 20 e 35 perdono poco.
* Unendo le posizioni non si annulla quasi niente nella direzione; gli scambi scendono da 16,5 a 15,6 volte il conto l'anno.
* A parti uguali il conto investe in media il 72% di giorno e l'87% di notte; al massimo 123% di notte.
* Parità delle posizioni ricostruite con le serie salvate: correlazione da 0,998 a 1 (`misura/parita.csv`); le differenze di rendimento sono spese, debito e interessi.

## Revisione della 224 (30 dicembre 2026, `stock/revisioni/2026-12-30-prova-224.md`)
Conti giusti. Il vantaggio di A sulle parti uguali viene dalla scelta delle tre a turno; nel 2008 la stessa costruzione con 8 strategie su 11 scende quasi come lo SPY (−48,4%), con moltiplicatore fermo a 1 −38,3%. La 56 usa un indice corretto dopo
(con i valori di allora A fa 20,7% e −19,0%). Le frazioni di azione non si possono ordinare alle aste: servono ordini alle 15:50 e alle 9:35 (20,6% e −18,7%). Il 2025-2026 si apre solo se il proprietario fa un'eccezione.
* **Apertura del 2025-2026** (31 dicembre 2026, eccezione decisa dal proprietario; `APERTURA_224.md`, in fondo a `RISULTATI_224.md`): A 17,5% l'anno, -15,4% (SPY 13,6%, -18,8%; U 16,5%, -16,1%): passa le tre condizioni. Vantaggio su U di 1 punto, non distinguibile dal caso; nessun revisore sull'apertura.

## Prova 374 (2 gennaio 2027): PASS del revisore, aperta sul 2025-2026 e NON passata
`REGOLE_374.md`: A fissata = VIX, 20, 35, 88 intere (tetto 1,9, precedenza 88, 35, 20, VIX); B = A più le altre sette nello spazio libero; C = 88, 35, 20 al limite. Solo SPY, QQQ, IEF in A. Versioni di conti insieme con la 374: 35.
**Esito** (`RISULTATI_374.md`): A passa le tre condizioni (31,2% l'anno contro 14,4%, discesa -24,4% contro -33,7%, 73 mesi su 100, nessun anno in rosso 2016-2024); B e C no o non del tutto. 2000-2015: -62% di discesa e sette anni in rosso. **Apertura** (una volta sola): A 15,4% l'anno contro 13,6%, nessun anno in perdita, ma discesa -23,7% contro -18,8%: non passa.

## Apertura del 2025-2026 della 346 (2 gennaio 2027, una volta sola)
A 24,0% l'anno contro 13,6% dello SPY, discesa -14,4% contro -18,8%, 2025 e 2026 in guadagno, batte le parti uguali vere; **non passa** per lo Sharpe (1,02 contro 1,03 chiesto). Con 0,01% in più sulla notte 18,7% e Sharpe 0,79. Dettagli in fondo a `RISULTATI_346.md`.
