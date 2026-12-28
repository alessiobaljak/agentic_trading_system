# Misura 208: esito (28/12/2026)
`python3 -m stock.ricerca.prova_208.misura`, tabelle in `risultati/`. Conto da 10.000 $, interessi sui contanti compresi.

| | 2018-2024, l'anno | discesa | senza 2020-21 | 2025-2026, l'anno | discesa |
|---|---|---|---|---|---|
| **10 comprati, metà del conto** | **44,7%** | −17,5% | 19,1% | **16,8%** | −13,7% |
| 10 comprati e 10 venduti (197) | 47,5% | −11,0% | 24,1% | 29,3% | −14,9% |
| 10 comprati, tutto il conto | 100,0% | −33,6% | 35,7% | 26,3% | −27,8% |
| 10 titoli a caso, metà del conto (mediana di 200) | 3,3% | | | 2,7% | |
| SPY | 13,6% | −33,8% | 9,9% | 11,9% | −18,8% |

**Cosa regge.** Anche senza vendere niente rende più dello SPY con una discesa più piccola in tutti e due i periodi, usando metà del conto; nessuno dei 200 sorteggi a caso la raggiunge, nei due periodi. Batte lo SPY in 5 anni su 7 nel 2018-2024 (non nel 2019 e nel 2023). Il prestito dei titoli quindi non è una condizione per farla.

**Cosa non regge.**
* **Tutto sta nel prezzo d'apertura.** Se l'uscita è peggiore di 0,05% per operazione si scende a 36,3% e 10,1% (nel 2025-2026 già sotto lo SPY); a 0,1% 28,4% e 3,8%; a 0,2% 14,0% e −7,7%.
* **Il 2025-2026 dipende da poche notti**: senza le 10 migliori −1,6% l'anno; un solo titolo fa il 14% del guadagno. Il vantaggio sullo SPY in quel periodo non si distingue dal caso (t 0,3) e quello sui titoli a caso è debole (t 1,3).
* Il 2026 fa 2,1% contro 4,0% dello SPY; il 2022 −7,3% (SPY −19,0%).
* Le vendite allo scoperto servono: nel 2025-2026 portano 12 punti l'anno. Senza, la strategia si muove di più con la borsa (0,29 e 0,44 dello SPY).

**Cosa se ne fa.** Dalla prima notte (24 → 28 dicembre) il paper scrive accanto anche `208-soli-comprati`. Solo misura: nessun ordine.
