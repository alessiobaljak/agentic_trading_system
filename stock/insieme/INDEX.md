# Il regista, area azioni: memoria

## Strategie di oggi (30 dicembre 2026)
* **Paper (12)**: 13, 20, 35, 50, 56, 60, 61, 88, 96, 116, 153, 176 (scheda `stock/ricerca/prova_217/STRATEGIE.md`).
* **Demo 1**: la regola sul VIX (prova 34, `B premio|R=10|positivo|lungo_o_fuori`). **Demo 2**, leva 2: 20, 50, 88, 96.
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
