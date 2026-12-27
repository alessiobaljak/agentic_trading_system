# Misura 205: nel demo la leva col debito o con un fondo già a leva (27/12/2026). **Il fondo a leva SSO è meglio, di poco**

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
