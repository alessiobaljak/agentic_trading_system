# Prova 55 — risultati

**Riesame del 2026-11-30 con i contanti al tasso dei buoni del Tesoro** (`METODO.md`, sezione 4: dalla prova 54 i contanti rendono il DTB3; la prima versione di questi risultati li teneva a zero ed è nella storia di git). Rifatto da `python -m stock.prove.p055r` (`riesame_contanti.py`) con le stesse regole e lo stesso esame; DTB3 di FRED dal 1954-01-04 al 2026-11-25. I contanti comprendono i soldi delle vendite allo scoperto, come la prova 58; le cifre in dollari del simulatore (costi, valore finale) restano con i contanti a zero. **Con i contanti a zero** (la versione di prima): Sharpe con i costi -1.25, con i costi doppi -2.38, senza costi 0.99; guadagno totale con i costi -21.4%.

Calcolato da `python -m stock.prove.p055` il 2026-11-30 11:22 UTC con le regole di `P055_mese_del_dividendo.md` (committate prima). Dal 2017-01-03 al 2024-12-31. Nel conto dell'asticella: 118 serie.

**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):

* **«Nei 12 mesi prima della decisione»**: uno stacco con data dopo la stessa data dell'anno prima (il 29 febbraio diventa il 28) e fino al giorno della decisione compreso: lo stacco di quel giorno è già avvenuto all'apertura e alla chiusura si sa. Le date dopo il giorno della decisione non si guardano mai (l'archivio arriva al gennaio 2025).
* **«Nel mese»**: almeno uno stacco nel mese di calendario che viene, un anno prima (decisione di fine gennaio 2018: febbraio 2017; di fine dicembre 2017: gennaio 2017). Quel mese sta sempre dentro i 12 mesi, quindi chi è «nel mese» paga.
* **Le date di stacco** sono tutte le righe «dividendo» dell'archivio delle azioni societarie di allora (`azioni_allora`), anche i dividendi straordinari (l'archivio non li separa), senza guardare l'importo; nessun dividendo aggiunto a mano (quelli a mano ci sono solo per SPY e QQQ, che non sono membri). Uno stacco in un giorno senza borsa conta con la sua data.
* **I membri senza il prezzo** del giorno della decisione restano fuori dalle due parti, come nelle prove 39 e 41, e si contano; la parte dei membri che pagano si misura sui membri con il prezzo.
* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti, come gli elenchi vuoti delle prove 31-41.
* **L'esecuzione**: la decisione alla chiusura, gli ordini all'apertura del giorno di borsa dopo (il simulatore delle prove 31-41); «comprati meno venduti» si misura da chiusura a chiusura, come nelle prove 39 e 41.
* **I trimestri**: si contano i 32 trimestri dal gennaio 2017 al dicembre 2024 (la strategia c'è dal primo giorno di borsa del 2017; la condizione delle prove prima, inizio del trimestre non prima del primo giorno della serie, avrebbe tolto il primo per il 1° e il 2 gennaio senza borsa).
* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); accanto il valore con tutti i gruppi nella varianza.

* Decisioni 96 (fine dicembre 2016 → fine novembre 2024); membri dell'indice nelle decisioni 679, senza prezzi 0; membri senza il prezzo del giorno, sommati sui mesi, 170. Mesi senza posizioni (una parte sotto i 20 titoli): 0.
* **Quanti titoli**: «nel mese» mediana 148 (da 63 a 190), «fuori mese» mediana 256 (da 215 a 351). Per mese tenuto, in media nel/fuori: 1: 71/338; 2: 158/251; 3: 166/243; 4: 72/335; 5: 173/234; 6: 148/260; 7: 74/332; 8: 174/233; 9: 146/263; 10: 74/334; 11: 177/230; 12: 147/262.
* **La parte dei membri che pagano** (almeno uno stacco nei 12 mesi prima, per anno della decisione; per vedere i buchi di Alpaca): 2016: 83% 2017: 83% 2018: 82% 2019: 83% 2020: 83% 2021: 78% 2022: 79% 2023: 80% 2024: 80%.
* **Comprati meno venduti, il mese dopo, prima dei costi: +0.17% al mese (t 2.32)**, mesi positivi 57% su 96; prima del 2020 +0.04% (t 0.38), dal 2020 +0.25% (t 2.61). Per anno (media al mese): 2017: -0.01% 2018: +0.31% 2019: -0.16% 2020: +0.35% 2021: +0.39% 2022: +0.17% 2023: +0.12% 2024: +0.20%.
* **Quanto cambia il portafoglio**: ogni mese cambia il 99% dei comprati e il 47% dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) 153% al mese in media.
* **I costi pagati**: ordini 30612, liquidati 51, rifiutati 0; commissioni 28,155 dollari, scarto e slittamento 6,641; in tutto, con il prestito dei venduti, il conto finisce 36,447 dollari sotto quello senza costi (capitale 100,000).
* **Le azioni intere** (da leggere): ogni mese restano a zero azioni in mediana 5 comprati e 63 venduti (al massimo 55 e 170); il peso vero mediano è 40.4% nei comprati e 30.3% nei venduti (voluto 49%).

| | La strategia | Tenere lo SPY |
|---|---|---|
| Guadagno totale senza costi / con i costi / costi doppi | +35.3% / -7.8% / -42.7% | +197.2% |
| **1.** Sharpe annuo con i costi | **-0.42** (senza costi 2.11) | 0.85 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.20; gruppi 40, di cui 6 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -1.17) | — |
| **3.** Sharpe con i costi doppi (> 0) | -1.86 | — |
| **4.** Trimestri in guadagno (60%) | 11 su 32 (34%) | — |
| Perdita massima dal picco | -12.2% | -33.8% |
| Anno per anno | 2017: -2.9% 2018: -2.7% 2019: -1.1% 2020: -1.1% 2021: +0.2% 2022: -3.0% 2023: +2.5% 2024: +0.1% | — |
| **Esito da sola** | **bocciata** | |

**Per entrare nella miscela** (giorni in comune dal 2017-01-03 al 2024-12-31): Sharpe della parte -0.42, con i costi doppi -1.86; correlazione con la miscela 0.43 (soglia 0,3); miscela nuova 1.00 contro 1.07 della miscela e 0.85 del tenere lo SPY; **t dello Sharpe della parte -1.17, senza marzo 2020 -0.92 (soglia 1,3 tutti e due)**; **miscela nuova più alta nel 0% dei campionamenti (soglia 80%)**. **Esito: non entra**

Se passa uno dei due esami: revisore separato, poi il periodo chiuso una volta (prima si controlla nel registro la famiglia «dividendi», prova 40). Nel conto: 2 prove (la strategia e la miscela).
