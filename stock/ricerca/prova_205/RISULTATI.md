# Misura 205: nel demo la leva col debito o con un fondo già a leva (27/12/2026). **CORRETTA il 28/12: nel demo il fondo SSO NON conviene**

**L'errore (trovato da portfolio-allocator, verificato il 28/12).** La misura confrontava una strategia alla volta. Nel demo però le parti stanno in un conto solo: i contanti di quelle ferme coprono il debito di quelle dentro, e il 6,75% si paga solo sul netto. Nel 2025-2026 il debito medio è appena il 13% del conto, mentre con SSO la leva si pagherebbe sempre tutta. Sul gruppo (20, 50, 96 e la 88 ferma) nel 2025-2026: **15,4% l'anno col debito, 13,3% con SSO**; nel conto dell'allocatore 16,7% contro 14,8%, e nel 2016-2024 16,6% contro 16,7% (`revisioni/2026-12-28-capitale.md`). La proposta di cambiare è ritirata. I numeri qui sotto valgono solo per una strategia tenuta da sola.


| Guadagno l'anno / discesa, leva 2 | 2016-2024 debito al 6,75% | 2016-2024 SSO | 2025-2026 debito | 2025-2026 SSO |
|---|---|---|---|---|
| 20 | 18,6% / −27,3% | **20,7% / −26,0%** | 15,8% / −20,2% | **16,5% / −19,8%** |
| 50 | 14,5% / −33,8% | **18,1% / −32,5%** | 18,7% / −24,1% | **19,7% / −23,6%** |
| 96 | 18,0% / −38,3% | **21,3% / −37,1%** | 12,0% / −23,1% | **12,7% / −22,6%** |
| SPY | 14,4% / −33,7% | | 11,1% / −18,8% | |

**Lettura fissata: superata** (più rendimento e discesa minore su tutte e tre le parti e nei due periodi).

* **Perché**: SSO paga la leva ai tassi all'ingrosso. Il suo costo vero, spese comprese, è stato 1,5-3,7% l'anno nel 2016-2022, 6,6-6,8% nel 2023-2024, 6,3% nel 2025 e 5,6% nel 2026 (2 volte lo SPY meno SSO), cioè circa 2 punti sopra i buoni del Tesoro a 3 mesi. Il debito di Alpaca è contato al 6,75% fisso.
* **Quanto vale oggi**: con i buoni al 4,26% (11/12/2026) circa 0,5-1 punto l'anno, cioè 50-100 $ per ogni parte da 10.000 $. Se i tassi scendono, di più. Con SSO non serve nemmeno il conto a debito.
* **Limiti**: la strategia non migliora, cambia solo il costo; SSO riporta la leva a 2 ogni giorno, il demo quasi. Nel 2025-2026 nessuna delle tre scende meno dello SPY. Giorni di sola entrata o di contanti (16-41 su 488) tolti da tutti e due i lati.
* **Cosa serve per farlo**: una modifica a `demo2/esegui.py`, il passaggio di live-path-reviewer, il sì del proprietario e l'installazione sulla macchina. Da fare insieme alla prossima modifica, non da sola.
Numeri: `risultati/tabella.csv`, `costo.csv`; codice `misura.py`. Il 2025-2026 usa solo file già in casa da aperture registrate.
