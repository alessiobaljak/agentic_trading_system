# Prova 60 — risultati

Calcolato da `python -m stock.prove.p060` il 2026-12-02 03:03 UTC con le regole di `P060_vendite_allo_scoperto_del_giorno.md` (committate prima). Dal 2018-09-04 al 2024-12-31. I file giornalieri di FINRA (CNMS), i prezzi di Alpaca con il simbolo di allora, DTB3 di FRED dal 1954-01-04 al 2026-11-30 (i contanti del conto al tasso, il valore del giorno prima /360 per giorno di calendario). **Ogni Sharpe, il t, i trimestri e l'asticella sono oltre i contanti** (`METODO.md`, sezione 4). Nel conto dell'asticella: 122 serie, tutte oltre i contanti.

**Le ambiguità chiuse così** (scelte nel programma prima della prima esecuzione):

* **I giorni di borsa** sono quelli delle barre al giorno dello SPY di Alpaca (`1Day_raw`) fino al 31 dicembre 2024; «gli ultimi 5 giorni di borsa fino al giorno della decisione compreso» sono gli ultimi 5 di questi con data fino alla decisione. Un file di FINRA di un giorno che non è di borsa non si guarda.
* **Un giorno di borsa senza il file di FINRA** (il server risponde 403 due volte) resta uno dei 5 ma non ha righe: le somme sono sui giorni che hanno il file (la finestra non si allunga). Questi giorni e le decisioni toccate si contano sotto. Un membro è «senza righe» se non ha righe in nessuno dei 5 giorni; uno che le ha solo in alcuni resta, con le somme di quelli.
* **I simboli**: FINRA scrive le classi con la barra (`BRK/B`, `BF/B`, visto nei file del 1° agosto 2018 e del 27 novembre 2026), l'elenco dei membri con il punto (`BRK.B`, `BF.B`): la barra diventa un punto (`finra_giorno.simbolo_comune`); BRK.B e BF.B sono gli unici membri con un segno che non è una lettera. Tutti e due usano il simbolo di allora (il file del giorno e i membri del fine mese); un cambio di simbolo dentro la finestra toglie i giorni con il simbolo vecchio. Due righe dello stesso giorno con lo stesso simbolo dopo il cambio si sommano (contate sotto). I membri senza righe si contano per anno, con i simboli più frequenti.
* **Le somme**: `ShortVolume` e `TotalVolume` come sono nel file, con i decimali (FINRA ha le frazioni di azione); `ShortExemptVolume` non si usa a parte (è già dentro `ShortVolume`). Un membro con la somma di `TotalVolume` a zero resta fuori.
* **I membri senza il prezzo** del giorno della decisione restano fuori dalla scelta (non si possono comprare), come nelle prove 39, 41, 55 e 56, e si contano; «meno di 100» si conta sui membri con il segnale e con il prezzo.
* **«I 50»**: con almeno 100 membri con il segnale, sempre 50 comprati (la parte più bassa) e 50 venduti (la più alta), a parità in ordine alfabetico, come dice la regola. Le prove sorelle (31, 39, 41, 56) prendevano il 20%, al massimo 50: le due letture sono uguali da 250 membri con il segnale in su; i mesi fra 100 e 249 si contano sotto.
* **«Quel mese niente»**: alla decisione si chiude tutto e il mese si passa in contanti (al tasso dei buoni), come le prove 31-56.
* **L'esecuzione**: la decisione alla chiusura del giorno della decisione (il file di FINRA di quel giorno esce la sera), gli ordini all'apertura del giorno di borsa dopo (il simulatore delle prove 31-59); «comprati meno venduti» si misura da chiusura a chiusura (`ritorno` delle prove 28-56), come nelle prove 39, 41, 55 e 56. La serie della strategia comincia dal primo ordine.
* **I contanti al tasso dei buoni del Tesoro** (come la prova 58): ogni giorno in più la parte del conto in contanti alla chiusura prima (contanti diviso valore del conto, letti dal simulatore con `riesame_contanti.con_la_cassa`, compresi i soldi delle vendite allo scoperto) per il DTB3 del giorno prima /360 per i giorni di calendario. Senza FRED il programma si ferma.
* **Oltre i contanti** (come la prova 59, con le sue funzioni `esame_da_sola` ed `esame_miscela`): ogni Sharpe, il t, l'asticella (con tutte le serie del conto passate da `oltre_i_contanti`) e i trimestri (le finestre di `METODO.md` dal primo giorno della serie, `p054.trimestri`) sono sui rendimenti meno i contanti dello stesso giorno; le correlazioni restano sui rendimenti. Le serie salvate sono i rendimenti con i costi e con i contanti al tasso.
* **I 20 giorni** (da leggere): gli ultimi 20 giorni di borsa fino alla decisione, con la stessa scelta (50 e 50, almeno 100). **I quinti** (da leggere): fra i membri con il segnale e il prezzo, il quinto più basso meno il quinto più alto (n/5 arrotondato per difetto per parte, senza tetto, a parità in ordine alfabetico), a pesi uguali, da chiusura a chiusura.
* **La parte venduta mediana per anno**: la mediana dei segnali dei 5 giorni di tutti i membri con il segnale e il prezzo, in tutte le decisioni dell'anno insieme; fra parentesi le mediane dei comprati e dei venduti. **I membri fuori per anno**: la media per decisione.
* **I trimestri**: si contano quelli delle finestre di `METODO.md` che cominciano dal primo giorno della serie in poi (il primo ordine è nel settembre 2018: il trimestre luglio-settembre 2018 non conta). **La soglia dello Sharpe corretto** è 0,80, con i gruppi che perdono di sicuro fuori dalla varianza (`METODO.md`, sezione 1); accanto il valore con tutti i gruppi nella varianza.
* **Lo scarico da FINRA**: solo i giorni di borsa dal 1° agosto 2018 all'ultima decisione, solo i simboli dei membri, fuori dal repository; sei file alla volta, con i ritentativi (un giorno che non si scarica ferma la prova: i file già scaricati restano). Se più di 20 giorni di borsa risultano senza file, la prova si ferma (FINRA pubblica un file per ogni giorno di borsa: tanti 403 vogliono dire che il server rifiuta le richieste, e i membri risulterebbero senza righe).

## I dati

* Decisioni 76 (2018-08-31 → 2024-11-29); membri dell'indice nelle decisioni 642, senza prezzi 0. Mesi senza posizioni (meno di 100 membri con il segnale e il prezzo): 0. Mesi con fra 100 e 249 membri con il segnale (dove «i 50» e «il 20%, al massimo 50» sarebbero diversi): 0.
* **I file di FINRA**: giorni di borsa chiesti 1594 (dal 2018-08-01 al 2024-11-29), già in archivio 0, scaricati 1594, senza file 0; righe dei membri 920,670; righe doppie sommate 0. Decisioni con almeno un giorno senza file fra i 5: 0.
* **I membri fuori, per anno** (media per decisione): 2018: membri 505, senza righe in FINRA 1.0, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 504; 2019: membri 505, senza righe in FINRA 0.1, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 505; 2020: membri 505, senza righe in FINRA 0.0, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 505; 2021: membri 505, senza righe in FINRA 0.0, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 505; 2022: membri 504, senza righe in FINRA 0.0, volume zero 0.0, senza il prezzo 0.2, con il segnale e il prezzo 504; 2023: membri 503, senza righe in FINRA 0.0, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 503; 2024: membri 503, senza righe in FINRA 0.0, volume zero 0.0, senza il prezzo 0.0, con il segnale e il prezzo 503.
* **I membri senza righe più frequenti** (quante decisioni): CPRI (5), LHX (1).
* **La parte venduta allo scoperto mediana** (5 giorni, tutti i membri con il segnale e il prezzo; fra parentesi i comprati e i venduti): 2018: 42.2% (23.4% / 62.4%); 2019: 42.9% (24.3% / 64.3%); 2020: 44.4% (27.3% / 63.7%); 2021: 43.5% (26.5% / 61.6%); 2022: 48.4% (29.3% / 65.5%); 2023: 50.4% (31.2% / 68.7%); 2024: 48.6% (29.7% / 67.5%).

## L'esame da sola

| | La strategia | Tenere lo SPY |
|---|---|---|
| Giorni | 1592 (2018-09-04 → 2024-12-31) | 1591 |
| Guadagno totale senza costi / con i costi / costi doppi | +39.7% / +14.6% / -8.1% | +124.5% |
| **1.** Sharpe annuo oltre i contanti, con i costi | **-0.07** (senza costi 0.87) | 0.63 |
| **2.** Sharpe corretto (soglia 0.80) | 0.00 (lo Sharpe annuo del migliore fra prove senza vantaggio 0.97; gruppi 42, di cui 13 perdenti fuori dalla varianza; con tutti i gruppi nella varianza 0.00; t dello Sharpe -0.18) | — |
| **3.** Sharpe oltre i contanti con i costi doppi (> 0) | -1.01 | — |
| **4.** Trimestri in guadagno oltre i contanti (60%) | 10 su 25 (40%) | — |
| Sharpe sui rendimenti grezzi (con l'interesse dei contanti dentro): con i costi / senza costi / costi doppi; con i contanti a zero | 0.65 / 1.61 / -0.35; -0.06 | 0.75 |
| Volatilità annua | 3.4% | 19.5% |
| Perdita massima dal picco | -7.2% | -33.8% |
| Anno per anno | 2018: -0.2% 2019: +1.4% 2020: +2.9% 2021: -3.9% 2022: +4.8% 2023: +4.5% 2024: +4.4% | 2018: -12.8% 2019: +31.1% 2020: +18.5% 2021: +28.6% 2022: -18.2% 2023: +26.2% 2024: +24.9% |
| **Esito da sola** | **bocciata** | |

## Per entrare nella miscela

Giorni in comune con la miscela della prova 25 dal 2018-09-04 al 2024-12-31 (1592), tutto oltre i contanti: Sharpe della parte -0.07, con i costi doppi -1.01; correlazione con la miscela **-0.13** (soglia 0,3); miscela nuova (3/4 la miscela, 1/4 la parte) **0.66** contro 0.66 della miscela e 0.63 del tenere lo SPY; **t dello Sharpe della parte -0.18, senza marzo 2020 -0.63** (soglia 1,3 tutti e due); **miscela nuova più alta nel 48% dei campionamenti** (2000 a blocchi di 20 giorni, soglia 80%). **Esito della miscela: non entra**

## Da leggere accanto (non cambiano l'esito)

* **Comprati meno venduti, il mese dopo, prima dei costi (5 giorni): +0.52% al mese (t 2.08), mesi positivi 64% su 76**; prima del 2020 +0.26% al mese (t 0.44), mesi positivi 56% su 16, dal 2020 +0.59% al mese (t 2.13), mesi positivi 67% su 60. Per anno (media al mese): 2018: -0.14% 2019: +0.39% 2020: +0.91% 2021: -0.13% 2022: +1.17% 2023: +0.50% 2024: +0.49%.
* **Lo stesso con i 20 giorni di borsa**: +0.35% al mese (t 1.25), mesi positivi 51% su 76; correlazione con la serie dei 5 giorni 0.79.
* **I quinti** (il quinto più basso meno il più alto, tutti i membri con il segnale): +0.37% al mese (t 1.62), mesi positivi 55% su 76.
* **Quanto cambia il portafoglio**: ogni mese cambia il 73% dei comprati e il 70% dei venduti; la parte del conto che passa di mano (somma dei cambi di peso) 143% al mese in media.
* **I costi pagati**: ordini 11809, liquidati 22, rifiutati 0; commissioni 11,550 dollari, scarto e slittamento 6,842; in tutto, con il prestito dei venduti, il conto finisce 21,506 dollari sotto quello senza costi (capitale 100,000; le cifre in dollari sono con i contanti a zero, come nel simulatore).
* **I contanti al tasso dei buoni del Tesoro**: contanti in media il 99% del conto (la vendita allo scoperto paga i comprati); guadagno totale con i costi +14.6% contro -1.6% con i contanti a zero.
* **Le azioni intere**: ogni mese restano a zero azioni in mediana 0 comprati e 0 venduti (al massimo 2 e 4); il peso vero mediano è 46.2% nei comprati e 45.0% nei venduti (voluto 49%).
* **Marzo-aprile 2020 a parte**: la strategia con i costi +4.8% in quei due mesi; comprati meno venduti 2020-03 +8.49%, 2020-04 +1.57%; lo Sharpe oltre i contanti con i costi senza quei due mesi -0.31.

## Esito

* **Da sola: bocciata.**
* **Per entrare nella miscela: non entra.**

Se passa uno dei due esami: revisore separato, poi il periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) una volta: la famiglia «vendite allo scoperto» (prove 24 e 32) non l'ha mai usato. Nel conto: 2 prove (la strategia e la miscela).
