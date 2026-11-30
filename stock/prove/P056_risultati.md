# Prova 56 — risultati

**Riesame del 2026-11-30 con i contanti al tasso dei buoni del Tesoro** (`METODO.md`, sezione 4: dalla prova 54 i contanti rendono il DTB3; la prima versione di questi risultati li teneva a zero ed è nella storia di git). Rifatto da `python -m stock.prove.p056r` (`riesame_contanti.py`) con le stesse regole e lo stesso esame; DTB3 di FRED dal 1954-01-04 al 2026-11-25. I contanti comprendono i soldi delle vendite allo scoperto, come la prova 58; le cifre in dollari del simulatore (costi, valore finale) restano con i contanti a zero. **Con i contanti a zero** (la versione di prima): Sharpe con i costi -0.62, con i costi doppi -1.26, senza costi -0.06; guadagno totale con i costi -29.5%.

Calcolato da `python -m stock.prove.p056` il 2026-11-30 11:24 UTC con le regole di `P056_aziende_legate.md` (committate prima). Dal 2017-01-03 al 2024-12-31. Nel conto dell'asticella: 118 serie.

**Le ambiguità chiuse così** (la lettura più letterale delle regole, scritta prima di vedere il risultato):

* **«Nei 12 mesi prima della decisione»**: le notizie create dopo la chiusura (16:00 di New York) dell'ultimo giorno di borsa dello stesso mese dell'anno prima e fino alla chiusura del giorno della decisione compresa: i 12 tratti fra due chiusure di fine mese, come i periodi della prova 28 (per la decisione di fine dicembre 2016 il tratto parte dalla chiusura del 31 dicembre 2015, il giorno prima dell'archivio). Una notizia creata dopo la chiusura della decisione non si guarda mai.
* **«Al massimo 5 simboli»**: si contano i simboli distinti della notizia, tutti (anche quelli che non sono membri, i fondi, le valute), prima di tenere solo i membri: una notizia con 6 simboli non collega nessuno anche se due soli sono membri; una notizia con un solo simbolo non collega nessuno.
* **«Membri quel giorno»**: i membri dell'indice al giorno della decisione (`P028_membri.csv.gz`), con il simbolo scritto come nell'archivio delle notizie (lo stesso confronto diretto delle prove 46, 51 e 53). Chi alla decisione non è membro non collega, anche se lo era quando la notizia è uscita.
* **«Il peso»**: il numero di notizie della finestra (con al massimo 5 simboli) che nominano tutti e due; i collegati di un membro sono gli altri membri con peso almeno 1. Il titolo stesso non è mai fra i suoi collegati.
* **«Il rendimento del mese»** di un collegato: dalla chiusura dell'ultimo giorno di borsa del mese prima a quella del giorno della decisione, sui prezzi rettificati (la funzione `ritorno` delle prove 28-55). Un collegato senza il prezzo a una delle due chiusure non ha il rendimento: non entra né nella media né nel conto dei 3 (la media pesata è sempre di almeno 3 rendimenti).
* **I membri senza il prezzo** del giorno della decisione restano fuori dalla scelta (non si possono comprare), come nelle prove 39, 41 e 55, e si contano; per essere scelto un titolo non ha bisogno del proprio rendimento del mese.
* **«Il 20% più alto, al massimo 50»**: il numero per parte è il 20% dei titoli con il segnale, arrotondato per difetto, al massimo 50 (la funzione `scegli` delle prove 31, 39 e 41): da 100 a 249 titoli con il segnale, meno di 50 per parte.
* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti, come gli elenchi vuoti delle prove 31-55.
* **L'esecuzione**: la decisione alla chiusura, gli ordini all'apertura del giorno di borsa dopo (il simulatore delle prove 31-55); «comprati meno venduti» si misura da chiusura a chiusura, come nelle prove 39, 41 e 55. La serie della strategia comincia dal primo ordine; i mesi senza posizioni dopo contano come contanti.
* **La lettura «il momento del titolo»**: gli stessi titoli che hanno il segnale dei collegati, con il proprio rendimento del mese al posto di quello dei collegati (chi non ha il proprio rendimento resta fuori), e la stessa scelta (20%, al massimo 50, almeno 100).
* **I trimestri**: si contano i trimestri di calendario che cominciano dal primo giorno del mese del primo ordine in poi, fino al dicembre 2024 (come la prova 55: la condizione delle prove prima, inizio del trimestre non prima del primo giorno della serie, avrebbe tolto il primo trimestre per i giorni senza borsa a inizio mese); se il primo ordine cade a metà di un trimestre, quel trimestre non conta.
* **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); accanto il valore con tutti i gruppi nella varianza.

* Decisioni 96 (fine dicembre 2016 → fine novembre 2024); membri dell'indice nelle decisioni 679, senza prezzi 0; membri senza il prezzo del giorno, sommati sui mesi, 170. Mesi senza posizioni (meno di 100 titoli con il segnale): 0.
* **Le notizie**: nell'archivio 1,647,822; nei tratti 1,647,741; con 0 o 1 simbolo 1,386,988; con 2-5 simboli 186,301; con più di 5 simboli 74,452; con almeno 2 simboli dell'universo 58,516.
* **Quanti membri hanno almeno 3 collegati** (media per anno della decisione, sui membri con il prezzo; fra parentesi quanti ne hanno almeno uno): 2016: 402 su 494 (473); 2017: 390 su 496 (458); 2018: 398 su 503 (458); 2019: 344 su 505 (426); 2020: 317 su 505 (403); 2021: 358 su 505 (430); 2022: 377 su 504 (447); 2023: 405 su 503 (461); 2024: 406 su 503 (465).
* **Il numero mediano di collegati** (con il rendimento del mese): 8 fra tutti i membri con il prezzo, 11 fra quelli con il segnale (mediana delle mediane mensili).
* **Comprati meno venduti, il mese dopo, prima dei costi: -0.09% al mese (t -0.22), mesi positivi 53% su 96**; prima del 2020 -0.48% al mese (t -1.04), mesi positivi 50% su 36, dal 2020 +0.14% al mese (t 0.25), mesi positivi 55% su 60. Per anno (media al mese): 2017: +0.11% 2018: -0.48% 2019: -1.07% 2020: +0.48% 2021: -0.87% 2022: -0.15% 2023: +0.65% 2024: +0.61%.
* **Lo stesso con il rendimento del titolo stesso** nel mese prima al posto di quello dei collegati (il momento del titolo): -0.32% al mese (t -0.60), mesi positivi 52% su 96; correlazione fra le due serie mensili 0.87.
* **Quanto cambia il portafoglio**: ogni mese cambia il 84% dei comprati e il 81% dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) 165% al mese in media.
* **I costi pagati**: ordini 14860, liquidati 27, rifiutati 0; commissioni 14,644 dollari, scarto e slittamento 7,889; in tutto, con il prestito dei venduti, il conto finisce 24,456 dollari sotto quello senza costi (capitale 100,000).
* **Le azioni intere** (da leggere): ogni mese restano a zero azioni in mediana 0 comprati e 0 venduti (al massimo 7 e 6); il peso vero mediano è 44.4% nei comprati e 45.1% nei venduti (voluto 49%).
* **Marzo-aprile 2020 a parte**: la strategia con i costi -1.1% in quei due mesi; comprati meno venduti 2020-03 +17.53%, 2020-04 -15.72%; lo Sharpe con i costi senza quei due mesi -0.32.

| | La strategia | Tenere lo SPY |
|---|---|---|
| Guadagno totale senza costi / con i costi / costi doppi | +13.3% / -15.9% / -41.2% | +197.2% |
| **1.** Sharpe annuo con i costi | **-0.29** (senza costi 0.27) | 0.85 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 1.18; gruppi 40, di cui 6 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -0.82) | — |
| **3.** Sharpe con i costi doppi (> 0) | -0.94 | — |
| **4.** Trimestri in guadagno (60%) | 10 su 32 (31%) | — |
| Perdita massima dal picco | -28.6% | -33.8% |
| Anno per anno | 2017: -1.2% 2018: -4.9% 2019: -8.0% 2020: -0.4% 2021: -8.5% 2022: -1.3% 2023: +4.8% 2024: +3.3% | — |
| **Esito da sola** | **bocciata** | |

**Per entrare nella miscela** (giorni in comune dal 2017-01-03 al 2024-12-31): Sharpe della parte -0.29, con i costi doppi -0.94; correlazione con la miscela -0.09 (soglia 0,3); miscela nuova 1.00 contro 1.07 della miscela e 0.85 del tenere lo SPY; **t dello Sharpe della parte -0.82, senza marzo 2020 -1.27 (soglia 1,3 tutti e due)**; **miscela nuova più alta nel 16% dei campionamenti (soglia 80%)**. **Esito: non entra**

Se passa uno dei due esami: revisore separato, poi la misura a tavolino sui giorni in avanti dal 1° ottobre 2026 (il periodo chiuso la famiglia «notizie» l'ha già usato, prova 29). Nel conto: 2 prove (la strategia e la miscela).
