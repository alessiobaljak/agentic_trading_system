# Quanto è severo l'esame su 9 anni? (controllo del 12 dicembre 2026)

Il proprietario: «non ci credo che su 1600 zero sono passate [...] a mio avviso abbiamo un problema». Controllo: strategie finte con uno
Sharpe vero noto, giorni di borsa 2016-2024, 200 estrazioni per riga, esame di `ricerca/prova_001/esame.py` **senza** sconto per le prove
e **senza** il confronto con lo SPY (cioè la versione più facile).

| Sharpe vero | Passa l'esame di oggi | Bocciata per gli anni | Bocciata per il t | Passa con «un anno fino a −2% ammesso» |
|---|---|---|---|---|
| 0,8 | 8% | 88% | 74% | — |
| 1,0 | 22% | 76% | 42% | 22% |
| 1,5 | 54% | 45% | 8% | 70% |
| 2,0 | 86% | 14% | 0% | 90% |
| 3,0 | 100% | 0% | 0% | — |

Lettura: con 9 anni di dati una strategia **vera** con Sharpe 1,0 passa una volta su cinque, una con 1,5 una volta su due; con lo sconto
per centinaia di prove e il confronto con lo SPY passa ancora meno. Lo SPY stesso (2018 e 2022 negativi) non passerebbe. L'esame boccia
anche strategie vere e buone: è un problema di potenza, non (solo) di idee. Le serie finte sono normali, volatilità 10% l'anno, seme
fisso (1 e 2): il calcolo si rifà in pochi secondi.
