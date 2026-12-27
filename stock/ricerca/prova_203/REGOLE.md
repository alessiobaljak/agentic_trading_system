# Prova 203: ogni gennaio scegliere le strategie andate meglio fino a quel momento, fra tutte quelle già calcolate (regole scritte il 27/12/2026, prima del calcolo)

## Idea
In due settimane abbiamo calcolato circa 2.000 versioni di strategie, ognuna con la sua serie giornaliera dal 2016. Nessuna da sola batte lo SPY in modo convincente, ma sono fonti diverse. La domanda: **chi ogni 1° gennaio avesse scelto le migliori fino a quel giorno, senza sapere il dopo, avrebbe battuto lo SPY?** Se sì, il metodo «scegli dal passato e metti insieme» vale più di qualunque strategia singola; se no, sappiamo che le nostre classifiche non dicono niente del futuro, ed è altrettanto utile.
**Chi paga**: gli stessi che pagano le singole strategie; in più, il mettere insieme fonti slegate abbassa la discesa senza abbassare il rendimento.
**Fonti**: DeMiguel, Garlappi e Uppal 2009 (https://doi.org/10.1093/rfs/hhm075: pesi semplici battono pesi stimati); McLean e Pontiff 2016 (https://doi.org/10.1111/jofi.12365: dopo la pubblicazione i segnali rendono meno, ma restano in parte). Citati a memoria, non riletti.
**Ripetizioni**: la 119 (leva su una serie per prova) e la 120 (miscela delle 20 migliori) sceglievano guardando **tutto** il 2016-2024: «scelta sugli stessi anni» è il motivo per cui la 120 non è valsa. La 29 e la 47 mischiano segnali, non strategie. La scelta fatta solo sul passato, anno per anno, non è mai stata provata.

## Universo (fissato adesso, prima di ogni conto)
Tutte le colonne dei file `serie_nette*.csv.gz`, `serie_giornaliere*.csv.gz`, `serie_V*.csv` e `serie.csv` delle prove 1-159 che: cominciano entro il 31/12/2016 e arrivano al 31/12/2024; hanno almeno il 95% dei giorni di borsa (i giorni mancanti valgono «fermo»); sono serie nette dei costi di base di quella prova.
**Fuori**: controlli, placebo, versioni a costi alternativi, a direzione contraria o solo diagnostiche; le prove dichiarate sbagliate dal revisore o da noi (21 e 39: corti non prestabili; 22: errore sui frazionamenti; 56; 109); tutto ciò che vive solo alle aste (6, 12, 13, 117, 122); le miscele e le leve su altre serie (76, 118, 119, 120, 121).
Tipo di ogni prova (già oltre i contanti, o sul conto) da `prova_119/elenco.csv`; per quelle che lì mancano si legge nelle regole della prova, **prima** di guardare rendimenti. Tutto si porta a «oltre i contanti».
L'elenco finale (prova, file, colonna, tipo) si scrive in `universo.csv` prima di ogni classifica. Almeno 40 prove diverse, altrimenti ci si ferma.

## Regola
* Il 1° gennaio di ogni anno dal **2019 al 2024**: per ogni colonna lo Sharpe oltre i contanti dal primo giorno del 2016 al 31 dicembre dell'anno prima. In ogni prova resta solo la colonna migliore; fra le prove si prendono le prime **N** con Sharpe positivo.
* Pesi: inversi all'oscillazione delle ultime 252 sedute, somma 1, fissi per l'anno (la deriva dentro l'anno si ignora; si paga 0,05% sul cambio dei pesi a ogni gennaio).
* Leva sul tutto: oscillazione dello SPY diviso quella della miscela, tutte e due sulle 252 sedute prima, mai sopra 2. Sulla parte oltre 1 si paga il debito al 6,75% l'anno; i contanti rendono come sempre.

| Versione | N | Forma |
|---|---|---|
| **V0 fissata** | 10 | miscela a leva, senza SPY aggiunto |
| V1 | 5 | come V0 |
| V2 | 20 | come V0 |
| V3 | 10, solo prove con legame con lo SPY fra −0,3 e +0,3 nel passato | SPY al 100% più la miscela al 100% del conto, a debito |

## Controlli prima dei risultati
1. Per 20 colonne a caso lo Sharpe 2016-2024 rifatto coincide con quello scritto nei risultati della prova (tolleranza 0,03, dopo il tipo).
2. Nessuna classifica usa un giorno dell'anno in cui si opera (test: cambiare i dati dopo il 1° gennaio non cambia la scelta).
3. Conteggi: quante prove e colonne per famiglia; quali scelte ogni anno.

## Lettura della V0 (2019-2024; tutte)
1. Rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Sopra lo SPY in almeno 4 anni su 6.
3. Probabilità di battere lo SPY almeno 0,80 con lo sconto per 4 versioni, due numeri (come `prova_190/prova.py`).
4. Senza il 2020 il rendimento in più resta almeno la metà.
5. **La scelta conta**: 200 miscele di 10 prove prese a caso nello stesso universo (una colonna a caso per prova, stessa leva, seme 203): le condizioni 1 e 2 insieme passano al massimo 10 volte e la V0 supera il 95° centile.
V1-V3 si riportano e non sostituiscono la V0. Accanto: legame fra Sharpe del passato e Sharpe dell'anno dopo, per tutte le colonne, anno per anno (è la misura che risponde alla domanda di fondo).

## Difetti dichiarati
* Le strategie sono state pensate nel dicembre 2026, conoscendo studi scritti dopo il 2016: l'universo stesso contiene un po' di futuro. Un «passa» va letto come limite superiore.
* 2025-2026: per quasi tutte le prove è salvata solo la versione scelta dopo, quindi qui **non si usa**. Una conferma viene solo in avanti.
* Alcune strategie dell'universo chiedono molte azioni: se la V0 passa, si rifà con le sole eseguibili con fondi quotati prima di proporre qualcosa.

## Stima (non misura)
+3 punti l'anno sopra lo SPY se le classifiche dicono qualcosa; probabilità di passare **0,15**.
