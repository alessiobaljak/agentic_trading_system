# Verifica della prova 294 (regole 6761540), 23 dicembre 2026

Modalità verifica: nessun rendimento stampato o scritto, registro non toccato, niente scaricato, motori e caricatori non modificati.
I cancelli di partenza calcolano le serie delle basi in memoria e stampano solo le differenze.

## Esito

**Non eseguibile adesso**, per un probabile errore nel caricatore dell'interesse aperto (punto 0). Chiuso quello, le regole sono
eseguibili con le scelte proposte sotto, che vanno scritte nel file di regole prima del calcolo.

## 0. Problema che ferma la prova: «ultimo valore del giorno» preso da file non in ordine di orario

`research/programma6/scarico_metrics.py`, `riassunto`: `oi_valore_fine` è `dropna().iloc[-1]`, cioè l'ultima riga **nell'ordine del file**,
senza ordinare per `create_time`.

* Controllo sui file grezzi locali (`research/data/p5`, solo la colonna degli orari, un file ogni 11, 5.155 file): righe **non in ordine**
  nell'82% dei file; ultima riga non la più recente nel 75%; distante più di un'ora dalla più recente nel 49%; fino a 24 ore.
* Esempio: `BTCUSDT-metrics-2025-06-11`, orari nell'ordine del file 00:40, 00:50, 04:15, 09:00, 10:55, ... 22:50, 23:05, 00:00 (288 righe, un solo giorno).
* I grezzi locali sono solo del 2025 e del 2026. Per il 2021-2024 restano solo i riassunti (`research/data/p6m`): **non ho potuto
  controllare** se anche quei file erano in disordine, perché servirebbe scaricarli.
* Effetto: il valore può essere di un'ora qualunque della domenica. Non guarda nel futuro (è sempre prima del lunedì), ma non è «l'ultima ora
  prima del lunedì» delle regole. Tocca anche le altre prove e il paper che leggono `oi_valore_fine` (non le ho guardate).
* Dichiarazione: per questo controllo ho aperto file del periodo chiuso leggendo solo gli orari, nessun valore di mercato stampato.

**Proposta** (sessione principale, non io): scaricare di nuovo un campione di domeniche 2022-2024; se sono in disordine, ordinare per
`create_time` in `riassunto`, rifare i riassunti delle domeniche e rifare il cancello 0. Se sono in ordine, scriverlo e procedere.
Perché: è l'unica lettura fedele alle regole; la media del giorno sarebbe una regola diversa.

## Copertura del dato (universo di F5: prime 100 con volatilità valida)

| Anno | Settimane | Monete-settimane | Con D | Manca la domenica | Interesse aperto zero | Meno di 7 giorni di volume | Minimo di monete con D in una settimana | D: quantili 0,1% / 50% / 99,9%, massimo |
|---|---|---|---|---|---|---|---|---|
| 2022 | 52 | 5.170 | 99,56% | 23 | 0 | 75 | 69 | 0,022 / 0,21 / 1,07, 1,74 |
| 2023 | 52 | 5.200 | 99,92% | 4 (tutte con un valore venerdì o sabato) | 0 | 0 | 96 | 0,032 / 0,27 / 1,26, 2,15 |
| 2024 | 52 | 5.200 | 100,00% | 0 | 0 | 0 | 100 | 0,033 / 0,30 / 1,70, 2,60 |

Nessuna settimana sotto il 90% di copertura, nessuna moneta dell'universo senza alcun dato. Funding dei 7 giorni negativo nel 22,6% delle
monete-settimane, zero nello 0,4%.

## Cancello di partenza

| Base | Confronto | Differenza finale / massima |
|---|---|---|
| F5 | motore orario della 257 contro `base_F5.csv.gz` | 0,0 / 4e-16, **passa** |
| 282 B (al minuto) | `simula_m` al minuto, solo file già in cache, contro `giorni_F5T_B.csv.gz` | 0,0 / 2e-16, **passa** |
| 282 B (orario) | `simula_m` orario contro la stessa serie | 1,1e-2: **non è la stessa serie** (stessi giorni di stop, ore diverse: 18872 alle 21 invece delle 20:46, 19872 alle 17 invece delle 16:58) |

## Cancello 0 (156 lunedì dal 3 gennaio 2022; con l'interesse aperto com'è oggi)

| Variante | Stesso lato di F5 (media dei lunedì) | Mediana | Insieme | 2022 / 2023 / 2024 | Correlazione per rango fra S e funding (media, minimo, massimo) | Esito |
|---|---|---|---|---|---|---|
| A | **70,85%** | 74,8% | 70,8% | 82 / 69 / 62% | 0,768 (0,09; 0,99) | **ferma** |
| B | **72,15%** | 75,5% | 72,0% | 83 / 71 / 63% | 0,786 (0,09; 0,99) | **ferma** |
| C | 69,50% (contro la sua base 68,7%) | 71,9% | 69,8% | 82 / 68 / 58% | 0,768 (come A) | passa di 0,5 punti |

A e B superano il 70% con tutte e tre le letture provate. Sono però numeri da rifare dopo il punto 0: A è a meno di un punto dalla soglia.

## Punti ambigui, con una sola scelta proposta

Le scelte 11 e 12 le propongo **dopo** aver visto le quote: la sessione le deve sapere.

1. **Ora dell'interesse aperto**: in locale c'è un valore per giorno (`oi_valore_fine`), non le ore. Scelta: il valore di fine domenica
   (ultimo per orario, vedi punto 0). Perché: è «l'ultima ora prima del lunedì».
2. **Domenica mancante**: la moneta è esclusa quella settimana, senza recuperare venerdì o sabato. Perché: regola letterale; tocca 27
   monete-settimane su 15.570.
3. **Volume**: media del `quote_volume` del pannello sui 7 giorni prima, contando i giorni con volume sopra zero, almeno 5 su 7. Perché: è la
   soglia già usata per i dati di questo archivio (`undicesima.p1`).
4. **Valori assurdi**: interesse aperto zero o negativo vale mancante (zero casi); nessun taglio agli estremi. Perché: D arriva a 2,6 giorni,
   la classifica usa solo l'ordine e la B fa già il logaritmo.
5. **Monete senza interesse aperto**: fuori dalla classifica della variante (non D mediano); la base F5 resta sull'universo intero. Se restano
   meno di 20 monete, settimana in contanti (regola di `pesi_banda`, mai attivata).
6. **Funding**: somma dei 7 giorni come in F5 (stesso ordine della media), moltiplicata per D con il suo segno: funding negativo e D grande
   danno un punteggio molto negativo, quindi si compra. Logaritmo naturale (la base non cambia l'ordine). Il codice passa a `pesi_banda` `-S`.
7. **Banda 20-40%**: `pesi_banda` applicata a S, pesi 1/volatilità come F5. La variante parte senza monete ereditate il 3 gennaio 2022;
   F5 tiene le sue liste, come nel conto vero.
8. **Partenza nel 2022**: varianti **e basi** ripartono il 3 gennaio 2022 con conto nuovo (capitale 1, massimo e stop azzerati, spese di
   apertura dal conto vuoto nella prima settimana), tagliando le righe nel codice della prova. Perché: lo stop dipende dal percorso; tagliare
   la serie salvata dal 2021 darebbe alle basi una storia diversa.
9. **Stop al minuto o orario**: orario per varianti **e** basi (la base C è la 282 B ricalcolata con lo stop orario); il cancello di partenza
   resta la riproduzione al minuto. Perché: le varianti al minuto chiederebbero candele mark non in cache, e il confronto va fatto con lo
   stesso motore. Accanto si scrive il numero salvato della 282 B.
10. **Ultima settimana**: l'ultimo lunedì è il 23 dicembre 2024; serie di 1.092 giorni fino al 29 dicembre 2024 (quella del 30 finisce nel periodo chiuso).
11. **Quota sullo stesso lato**: funzione già usata nel repository (`centottantanovesima.quota_comune`, «stesso lato»): per ogni lunedì, la quota
    dei nomi della variante che F5 ha sullo stesso lato; poi la media. Ogni variante sulle sue liste finali, contro F5 (testo letterale);
    per la C si scrive accanto anche contro la sua base. La correlazione per rango è la media settimanale di Spearman fra S e il funding.
12. **La C quando la A è ferma**: la C si giudica sulle sue liste e si calcola (69,5%). Perché: «si ferma la variante», una per una. Lettura
    contraria possibile: ha lo stesso punteggio della A e la stessa correlazione, quindi eredita il fermo e non si calcola niente. Decide la
    sessione prima del calcolo.
13. **Variante ferma**: si registra «ferma al cancello 0», senza rendimenti, senza caso, esame e compagne. All'esame entrano solo le serie
    calcolate; il conto delle varianti dichiarate resta 3 nel rapporto.
14. **Controllo del caso**: a ogni lunedì D si mescola a caso fra le monete valide di quel lunedì (indipendente fra lunedì), seme 294, 1.000
    giri; poi punteggio, banda e, per la C, tendenza e tetto. Misura: composto 2022-2024 **senza spese e senza stop** al 300%, anche per la
    vera. Passa se la vera è sopra il 95° percentile. Perché: mescolare ogni settimana gonfia il giro delle monete e con le spese il caso
    perderebbe per questo, non per il segnale. Il numero con le spese si scrive accanto.
15. **Criteri dell'esame**: composto 2022-2024 e per anno (almeno 2 su 3); Sharpe dai giorni su 365; discesa con le chiusure orarie, al più 3
    punti più profonda; esame con le serie settimanali (156, indice il lunedì), `annuo` = composto del periodo, `per_anno`. L'esame in vigore
    chiede già ogni anno positivo.
16. **Compagne**: ogni lunedì 50% F5 e 50% variante (serie settimanali nette con i loro stop), senza costi in più; contro F5 da sola e contro
    80% F5 + 20% Bitcoin con lo 0,05% sullo spostamento del ribilancio. Si scrivono composto, per anno, Sharpe su 52 settimane e discesa sulle
    chiusure settimanali; nessun esito. Per la C il confronto resta con F5, come scritto.
17. **Settimane migliori**: le 5 più alte; quota = somma dei logaritmi di quelle 5 diviso la somma di tutte, con accanto il composto senza.

## Tempi

Calcoli: preparazione 4 secondi; F5 con il motore orario circa 45 secondi, la 282 B circa 5-60 secondi; una classifica con banda, tendenza e
tetto meno di 0,1 secondi, quindi 1.000 giri circa 2 minuti. Prova intera circa 5 minuti di calcolo, circa 15 minuti miei con codice e
rapporto. Lo scarico del punto 0 non è compreso.
