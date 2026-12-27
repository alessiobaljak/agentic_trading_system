# Prova 204: sopra lo SPY, titoli di Stato quando fanno da paracadute e oro quando non lo fanno più (regole scritte il 27/12/2026, prima del calcolo)
Idea dello scout del 27/12, stimata sotto 0,10 e scartata da lui; si prova lo stesso perché i dati sono in casa (regola del proprietario del 7 dicembre: decidono i dati).

## Idea
Per anni i titoli di Stato salivano quando la borsa scendeva: tenerli sopra lo SPY riduceva la discesa. Dal 2021 scendono insieme alla borsa (2022), e il loro posto l'ha preso in parte l'oro. Il legame recente fra le due cose dice quale dei due usare.
**Chi paga**: nessuno in particolare: è un modo di tenere più rischi diversi con lo stesso conto. Contro: il debito costa il 6,75% e i titoli di Stato rendono meno; per guadagnarci serve che la discesa cali abbastanza.
**Fonte**: https://www.imf.org/en/blogs/articles/2026/02/18/stock-bond-diversification-offers-less-protection-from-market-selloffs (il paracadute delle obbligazioni è più debole). **Ripetizioni**: 95 (parità di rischio fissa: no, 2022 −24%), 123 (fondi a leva con la loro tendenza: no), 101 (oro con dollaro e tassi: no). La scelta fra i due con il legame recente non è mai stata provata.

## Dati e conto
SPY, IEF, TLT e GLD corretti per cedole e dividendi (`dati/p28_yahoo_*.csv`), dal 3/1/2006 al 31/12/2024 (19 anni); niente dopo. Decisione alla chiusura dell'ultima seduta del mese con i dati fino al giorno prima, ordini vicino a quella chiusura. Legame = correlazione fra i rendimenti giornalieri di SPY e IEF nelle 252 sedute fino al giorno prima. **Legame negativo: titoli di Stato; zero o positivo: oro.**
Pesi riportati al valore scritto ogni fine mese. Costo 0,02% per lato sul cambiato. Debito 6,75% l'anno su 360 giorni sulla parte oltre il 100%.

| Versione | SPY | Sopra | Titoli di Stato usati |
|---|---|---|---|
| **V0 fissata** | 100% | 50% | IEF |
| V1 | 100% | 25% | TLT |
| V2 | 75% | 75% | IEF |
| V3 | 100% | 100% | IEF |

## Lettura della V0 (tutte)
1. Rende più dello SPY degli stessi giorni con discesa non superiore, su tutto il 2006-2024.
2. La stessa cosa sul solo 2016-2024.
3. Sopra lo SPY in almeno 13 anni su 19.
4. Probabilità di battere lo SPY almeno 0,80 con lo sconto per 4 versioni, due numeri (come `prova_190/prova.py`).
5. **La scelta conta**: meglio della stessa leva con metà IEF e metà GLD fissi, e la serie delle scelte fatta scorrere in cerchio (1.000 volte, almeno 12 mesi, seme 204) rende meno nel 95% dei casi.
V1-V3 si riportano e non sostituiscono la V0. Accanto, senza peso: debito ai contanti più 2,5 punti.

Periodo chiuso: IEF, TLT e GLD del 2025-2026 sono già stati visti da altre prove della famiglia; si apre solo dopo il PASS del revisore. Stima: +1 punto l'anno, probabilità **0,06**.

Precisazione prima del calcolo: gli scorrimenti possibili di almeno 12 mesi sono circa 200 in tutto; si usano tutti, una volta sola, invece di 1.000 a caso con doppioni.
