# Prova 338 (CB): F5 con la tendenza, le vendite che salgono sostituite da Bitcoin ed Ether

Regole di strategy-improver del 30 dicembre 2026, **scritte prima di ogni calcolo di rendimento** (richiesta del proprietario: «vedo che c'è allocatore e miglioratore fermi»). Metodo e costi:
`programma7/METODO_PROVE.md`. Contati solo i casi (`miglioramenti/misure_f5/conta_338.py` e `.json`): nomi e pesi al lunedì, nessun rendimento. Variante **accanto** alle originali, mai al loro posto.

## 1. Il perché
* F5 con la tendenza toglie dal lato venduto le monete sopra la media dei 20 giorni e **ridà il loro peso alle altre**. Se ne restano meno di 5, **il filtro sul lato venduto si spegne** e si vendono tutte, anche quelle che salgono.
* Contato sul 2021-2024: succede in **59 lunedì su 208**, e in quei lunedì le monete che salgono sono in media il **91%** del peso venduto. Il filtro manca proprio quando quasi tutto sale.
* La settimana brutta tipica di F5 (misura della base, `insieme/quando_perde_f5.json`): perde il lato venduto, le monete piccole salgono insieme più del Bitcoin, poche monete fanno metà del danno.
* L'idea: il peso delle vendite che salgono non va né sulle poche rimaste né sulle stesse monete che salgono, ma su una **vendita di Bitcoin ed Ether a metà per uno**. Il lato venduto resta pieno (il conto resta bilanciato) senza monete che possono raddoppiare in una settimana.
* **Contro**: si perde il funding delle monete tolte, che è la ragione per cui F5 vende; Bitcoin ed Ether nei rialzi salgono anche loro.

## 2. Da dichiarare
* Il filtro della tendenza e il tetto sono stati scelti e provati sugli stessi anni (prove 275, 278, 282, 302): nessuna variante è una scoperta indipendente.
* Parenti sul lato venduto: 97, 206, 281, 288, 303 (metà del lato venduto **sempre** in Bitcoin, senza tendenza), 328. Nessuna sostituisce con Bitcoin ed Ether **le sole monete contro la tendenza**. Non ho aperto i loro risultati per scrivere queste regole (dal diario e dall'elenco dei nomi ho visto righe di 281, 287, 323 e di altre prove non usate qui).
* La regola dei 5 non è mai stata messa in discussione da una prova (cercato con `--doppioni`).

## 3. Dati, periodo, motore
* Solo sviluppo: 208 lunedì dal 4 gennaio 2021, ultima uscita il 30 dicembre 2024 (`research/src/vault.py`). **Il 2025-2026 resta chiuso.**
* Pannello con i cinque giorni del 2022 riempiti (`pannello_pieno.riempi(vault.pannello_sviluppo())`), per varianti **e originali**.
* Motore orario della prova 302 (quello delle 296-297), senza cambiarlo: 300%, stop di conto orario, ordini, spese, funding vero, costi di `METODO_PROVE` punto 5.
* **Originali**, ricalcolati nello stesso programma: **F5TB** (tendenza sui due lati, tetto 50%) e **F5TL** (= SQ-C della 302: tendenza solo sulle comprate, tetto 50%). **F5** accanto, solo da mostrare.

## 4. Varianti (3, fissate)
Il lato comprato è **identico a F5TB** in tutte e tre (filtro, regola dei 5). Parole:
* *contro*: moneta del lato venduto di F5 di quel lunedì con tendenza T1 in su (`duecentosettantottesima.tendenze278`, valore > 0; non calcolabile o zero = non è contro).
* *d'accordo*: le altre vendute. Tengono **il peso che hanno in F5**, senza ridistribuzione.
* *Q*: la somma dei pesi F5 delle monete contro (parte del lato).

| | Quando | Cosa prende il peso Q | Perché |
|---|---|---|---|
| **A** | solo i lunedì in cui le d'accordo sono **meno di 5** e le contro almeno 1; negli altri è esattamente F5TB | Bitcoin ed Ether venduti, Q/2 ciascuno | il cambio più piccolo: agisce solo dove oggi il filtro si spegne |
| **B** | ogni lunedì; la regola dei 5 sul venduto non esiste più | come A | toglie insieme lo spegnimento e il peso concentrato sulle poche rimaste; il lato comprato è lo stesso di F5TB e di F5TL |
| **C** | ogni lunedì | prima altre monete, poi il resto a Bitcoin ed Ether | tiene una parte del funding e allarga il numero di nomi |

**Rimpiazzo di C**: con `n` monete contro, si cercano fino a `n` monete dell'universo di F5 di quel lunedì, con volatilità e funding calcolabili, in nessuno dei due lati di F5, con T1 **strettamente in giù** e funding dei 7 giorni **sopra la mediana** dell'universo; si prendono dal funding più alto (parità: ordine del nome). Trovate `m`: hanno insieme il peso `Q·m/n`, diviso fra loro secondo l'inverso della volatilità; il resto `Q·(n−m)/n` va a Bitcoin ed Ether a metà. La mediana serve a non vendere monete che non pagano.

Numeri scelti e perché: Bitcoin ed Ether perché sono i due perpetui più grandi e quelli che meno probabilmente raddoppiano in una settimana; a metà per uno per non tenere un solo nome troppo grande; 5 è la regola esistente, non si tocca.

**Somme e limiti**: se Bitcoin o Ether sono già in un lato, i pesi si sommano con il segno. Il tetto del 50% per moneta vale per tutte le altre; per **Bitcoin ed Ether il tetto è 90% del capitale** (il limite per moneta del conto vero), l'eccesso resta in contanti e si conta. Il resto del tetto è quello della 282.

## 5. Casi (contati, nessun rendimento)
| | 2021 | 2022 | 2023 | 2024 | totale |
|---|---|---|---|---|---|
| Lunedì in cui agisce A | 20 | 11 | 14 | 14 | 59 |
| Lunedì in cui agisce B e C (almeno una contro) | 46 | 40 | 45 | 51 | 182 |
| Monete-settimana contro | 513 | 461 | 682 | 643 | 2.299 |
| Peso medio del lato venduto spostato in B | 55% | 32% | 50% | 46% | 46% |
| Lo stesso nei lunedì di A | 91% | 94% | 97% | 81% | 91% |

Il rimpiazzo di C trova poco: **729 monete-settimana su 2.299** (142 lunedì), e anche così 51 dei 59 lunedì di A restano sotto le 5 vendute. In C il grosso di Q va quindi a Bitcoin ed Ether. B e C cambiano molto il lato venduto (in media quasi metà): sono parenti vicine della 303 «metà Bitcoin».

## 6. Controlli (prima dei rendimenti)
* **Parità**: con Q lasciato come in F5TB il programma ridà i pesi di F5TB e SQ-C (scarto massimo 1e-12); su pannello **non** riempito ridà le serie salvate della 302 (capitale finale entro 0,1%); nei lunedì non toccati A = F5TB.
* **Conto dei pesi**: prima del tetto, il lato venduto di A, B e C somma a 1 (150% del capitale) al netto di Bitcoin ed Ether già comprati.
* **Cancello 0**: A agisce in almeno 40 lunedì e 8 per anno; B e C in almeno 100.

## 7. Riferimenti contro il motivo dichiarato (non sono varianti; 100 estrazioni, seme 338, serie intera con stop)
* **R-settimane** (per A): le stesse mosse in altrettanti lunedì per anno scelti **a caso** fra quelli con almeno una contro (Q di quel lunedì). Dice se conta il «meno di 5» o solo avere meno monete piccole.
* **R-monete** (per B e C): ogni lunedì si spostano su Bitcoin ed Ether monete vendute scelte a caso, **tante quante le contro**. Dice se conta la tendenza.
* **R-contanti** (una corsa per variante): Q resta in contanti. Dice quanto viene dal togliere le monete e quanto dalla vendita di Bitcoin ed Ether.
* **R-leva**: l'originale con la leva ridotta finché la sua discesa è uguale a quella della variante. Se rende di più, la variante è solo «meno rischio» comprato caro.

## 8. Cosa si riporta, per variante e originale
Per anno: netto, composto, lordo, spese, funding, guadagno dei due lati, parte di Bitcoin ed Ether, Sharpe dei giorni, discesa oraria, stop, giorni sotto −4,5%, peso massimo per moneta. Settimane in quattro classi **dell'originale** (sotto −5%, fra −5% e 0, fra 0 e +5%, sopra +5%): numero, media e mediana dell'originale e della variante; a parte le stesse classi secondo il Bitcoin. Le 10 settimane che fanno più differenza.
* **Un giorno di ritardo**: universo, funding, volatilità e tendenza letti con un giorno in meno (fino al sabato), ordini sempre il lunedì; per varianti e originali.
* **Conto da 1.000 USDT**: stessi pesi, minimi e passi veri di `risultati_ottantaseiesima/filtri_binance_2026-11-06.json` (parte «vero»), quantità arrotondata in giù; una posizione sotto il minimo non si apre (mai arrotondata in su), le chiusure si eseguono sempre. Si contano le posizioni e il valore saltati.

## 9. Quando «migliora» (scritto prima)
Ogni variante contro **F5TB**; B e C anche contro **F5TL**, con gli stessi punti. Servono tutti:
1. nelle settimane in cui l'originale perde oltre il 5%, la media della variante è migliore di **almeno 1 punto**;
2. composto annuo **almeno il 90%** di quello dell'originale, e in più **o** composto più alto **o** discesa oraria meno profonda di almeno 3 punti;
3. Sharpe non più basso e discesa non più profonda dell'originale;
4. in almeno 3 anni su 4 il composto è almeno il 90% di quello dell'originale, e nessun anno negativo;
5. Sharpe sopra il **90° percentile** del suo riferimento a caso (R-settimane o R-monete) e composto sopra R-leva;
6. con un giorno di ritardo i punti 1 e 3 restano veri;
7. con il conto da 1.000 USDT i punti 2 e 3 restano veri;
8. esame in vigore (`asticella.esame`, sola serie della variante).

Se ne passa più di una si propone A, poi B, poi C (dal cambio più piccolo). Chi passa va dal revisore. Se nessuna passa si scrive «no» e non si ritocca (né altre monete, né altre quote, né un numero diverso da 5).

## 10. Il 2025-2026 (criterio scritto prima; il periodo si apre una volta sola, solo dopo esame e revisione)
Stesso codice, dal 30 dicembre 2024 al 27 dicembre 2026, capitale da 1, per la variante passata e il suo originale. **Passa** se: (1) composto positivo; (2) Sharpe almeno la metà di quello dello sviluppo; (3) discesa non oltre 1,5 volte quella dello sviluppo; (4) contro l'originale sugli stessi giorni, composto almeno il 90%, Sharpe non più basso di oltre 0,05, discesa non più profonda di oltre 3 punti. Si riporta anche quante volte la regola ha agito e il punto 1 della sezione 9 (con poche settimane brutte non decide). Parenti stretti (F5TB, F5TL) hanno già visto quel periodo: passare vale meno che per un'idea nuova. Passa → paper accanto, con un suo conto da 1.000 USDT; il passaggio lo decide la sessione principale.

## 11. Consegna
`trecentotrentottesima.py`, `RISULTATI_TRECENTOTRENTOTTESIMA.md`, `risultati_trecentotrentottesima/`, `research/trials/trecentotrentottesima.csv` (tutte le varianti). Un processo solo, nessuno scarico, a schermo al massimo 20 righe. Niente `bot/`.

## Chiuso prima del calcolo (sessione principale, 30 dicembre 2026)
1. **Tetto di Bitcoin ed Ether**: 90% del capitale ciascuno, come scritto (il limite per moneta del conto vero); si conta quante volte scatta e quanto resta in contanti.
2. **Un giorno di ritardo**: i segnali con i dati fino al sabato, gli ordini il lunedì, come scritto.
3. **Conto da 1.000 USDT**: parte da 1.000 e segue il capitale del momento (si reinveste). I minimi si applicano agli ordini del lunedì sul valore all'apertura: sotto il minimo l'ordine non parte e la quota resta com'era (in contanti se la posizione non c'era); le chiusure intere si eseguono sempre. Il motore orario non cambia: riceve i pesi già arrotondati.
4. **R-leva**: la leva dell'originale si cerca a metà (bisezione, 12 passi, fra 0,3 e 1 volta il 300%) finché la discesa oraria è uguale a quella della variante entro 0,2 punti; se la discesa non cambia in modo regolare per colpa dello stop, vale la leva più alta con la discesa non più profonda. Se la variante scende più dell'originale, il riferimento non serve e si scrive.
5. **Originali** ricalcolati con i giorni del 2022 riempiti: sono loro il confronto; le serie salvate servono solo alla parità sul pannello non riempito.
6. **Le due classi di settimane** si leggono sull'originale ricalcolato, F5TB. Le medie valgono con lo stop acceso.
7. Tempo: tutto entro le 23:40 UTC; se le estrazioni a caso non finiscono si dichiara quante sono (almeno 60 per riferimento) e il percentile si legge su quelle.
