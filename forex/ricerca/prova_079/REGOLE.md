# Prova 079. I prezzi delle materie prime che un paese esporta, saliti o scesi nel mese, guidano la sua valuta nel mese dopo

Scritta il 2 gennaio 2027, prima di ogni calcolo. Nessun prezzo di valuta guardato.

## Perché dovrebbe funzionare
* Studio: Alexandre Jeanneret e Valeri Sokolovski, «Commodity Prices and Currencies», 10 settembre 2023, [testo](https://ssrn.com/abstract=4564504). 1985 - aprile 2020: per le valute delle materie prime la variazione del mese dell'indice dei prezzi delle esportazioni del paese anticipa il cambio col dollaro del mese dopo (una variazione di una deviazione standard vale circa 0,37% nel mese, cioè 4,4% l'anno); regge nelle due metà del campione e di più quando l'incertezza è alta. Lo studio non dà un guadagno di questa regola dopo le spese.
* Chi paga: chi scambia valute poco seguite senza guardare il prezzo di ferro, carbone, gas, legno o pesce e si adegua con settimane di ritardo.
* Parenti nel registro (solo i nomi): «Dopo una scossa di petrolio o oro la coppia legata rimasta ferma si segue fino a sera», «Le valute di economie gemelle». Domanda diversa: tutto il paniere delle esportazioni del paese, mensile, con un mese di tenuta.

## Dati (gratuiti, raggiunti il 2 gennaio 2027)
* Quote delle esportazioni del 2014, fisse per tutta la prova: Nazioni Unite, senza chiave, `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=PAESE&period=2014&partnerCode=0&flowCode=X&cmdCode=CODICI&partner2Code=0&customsCode=C00&motCode=0`, campo `primaryValue`. Paesi: 36 Australia, 124 Canada, 579 Norvegia, 554 Nuova Zelanda, 710 Sudafrica, 484 Messico. Poche richieste per volta (risponde 429 se troppe: aspettare qualche secondo).
* Prezzi mensili: `https://fred.stlouisfed.org/graph/fredgraph.csv?id=SERIE&cosd=2010-01-01&coed=2024-12-31`. Oro: media del mese dei prezzi di chiusura giornalieri XAUUSD di HistData dal 2010 (`ricerca/scarica.py`).
* Indice della paura (solo versione C): stessa fonte, serie `VIXCLS`.
* Valute: `ricerca/dati.py`, `ricerca/spese.py`.

## L'indice di ogni paese
| Merce | Codici doganali | Serie |
|---|---|---|
| Petrolio e derivati | 2709, 2710 | POILBREUSDM |
| Gas | 2711 | Australia PNGASJPUSDM; Canada e Messico PNGASUSUSDM; Norvegia, Nuova Zelanda, Sudafrica PNGASEUUSDM |
| Carbone | 2701 | PCOALAUUSDM |
| Ferro | 2601 | PIORECRUSDM |
| Rame | 2603, 7403 | PCOPPUSDM |
| Alluminio | 2606, 7601, 281820 | PALUMUSDM |
| Nichel | 2604, 7502 | PNICKUSDM |
| Zinco | 2608, 7901 | PZINCUSDM |
| Oro | 7108 | XAUUSD |
| Grano | 1001 | PWHEAMTUSDM |
| Mais | 1005 | PMAIZMTUSDM |
| Soia | 1201 | PSOYBUSDM |
| Manzo | 0201, 0202 | PBEEFUSDM |
| Agnello | 0204 | PLAMBUSDM |
| Tronchi | 4403 | PLOGOREUSDM |
| Legname segato | 4407 | PSAWMALUSDM |
| Pesce | 0302, 0303, 0304 | PSALMUSDM |
| Lana | 5101 | PWOOLCUSDM |

Peso di una merce = il suo valore 2014 diviso la somma dei valori di tutte le merci della tabella per quel paese. Variazione del mese = somma dei pesi per il logaritmo del prezzo del mese meno quello del mese prima. Latte e platino non hanno un prezzo gratuito e restano fuori (pesano per Nuova Zelanda e Sudafrica: nei risultati si scrive quanto, con i codici 04 e 7110 chiesti alla stessa fonte).
Segnale z = variazione del mese m diviso la deviazione standard delle variazioni dei 60 mesi fino a m compreso (la storia parte dal 2010).

## Quando è noto
I prezzi delle merci sono di mercato e la media del mese m è nota a fine mese. Si entra al **quinto giorno feriale (lunedì-venerdì) del mese m+1 alle 11:00 di New York** (con la sua ora legale), quando le medie sono pubblicate. La prima entrata è a gennaio 2016 (mese m = dicembre 2015); al 31 dicembre 2024 si chiude tutto. I valori usati sono quelli di oggi, con eventuali correzioni successive: da dire nei risultati.

## Coppie e operazioni
* Gruppo deciso prima: AUDUSD, NZDUSD, USDCAD, USDNOK, USDZAR, USDMXN. Il verso è riferito alla valuta del paese: z > 0 la si compra contro dollaro, z < 0 la si vende (sulle coppie col dollaro davanti comprare la valuta vuol dire vendere la coppia).
* Si tiene fino al quinto giorno feriale del mese dopo, alle 11:00. Se il verso non cambia la posizione resta (nessuna spesa nuova, nessun ribilanciamento).
* Quote: 2 volte il conto in tutto, diviso in parti uguali fra le 6 coppie: ogni posizione vale un terzo del conto al momento dell'apertura; mai oltre 5 volte.
* Prezzo mancante: si apre solo se c'è entro 5 minuti, altrimenti alla stessa ora del giorno feriale dopo; si chiude al primo prezzo dopo. Nessuna protezione e nessun obiettivo.
* Conto 10.000 $. Spese: `spese.differenza` all'ora in cui si compra, per 3 entro 5 minuti da un dato forte o da una riunione; `spese.scarto` a ogni ordine; `spese.notte` per ogni notte (margine 2% l'anno su rand e peso, 0,75% sulle altre); guadagno in dollari come da scheda del mercato.

## Versioni (tre, la A è fissata)
* **A (fissata)**: ogni coppia secondo il segno del suo z.
* **B** (senza il dollaro): ogni mese si ordinano le 6 valute per z; si comprano le 3 più alte e si vendono le 3 più basse contro dollaro, un terzo del conto ciascuna.
* **C**: come A, ma solo nei mesi in cui la media del mese m di `VIXCLS` è sopra la mediana delle 60 medie mensili fino a m compreso; negli altri nessuna posizione.

## Letture accanto (non decidono)
Ogni coppia da sola (1 volta il conto, probabilità contata su tutte le coppie provate); gli incroci fra le sei valute presenti fra le 48 coppie (per esempio AUDNZD, AUDCAD, NZDCAD), ognuno con il verso dato dalla differenza dei due z; spese doppie; mesi in guadagno su 100; quota per valuta; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; perdita peggiore dentro il giorno; interessi separati dal movimento dei prezzi.

## Controlli sui dati, prima di ogni rendimento
1. Per ogni paese le merci della tabella devono avere valore 2014 maggiore di zero almeno in questo numero: Australia 6, Canada 8, Norvegia 4, Nuova Zelanda 4, Sudafrica 5, Messico 4. Sotto, la richiesta è andata male: ci si ferma.
2. Ogni serie di prezzo con peso sopra zero deve avere i mesi dal gennaio 2011 al novembre 2024; un mese mancante si riempie con il precedente, e oltre 3 mancanti in una serie con peso sopra il 5% ci si ferma.
3. Tre operazioni a mano (un acquisto, una vendita, un mese con interessi).

## L'esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie della versione A, contando solo le tre versioni. Con `ricerca/esame.py`.

## 2025-2026
Solo se passa, una volta sola, stesso codice, stesse quote del 2014: guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; guadagno fatto solo dagli interessi o da una sola valuta; spese e margine sugli interessi che mangiano il movimento.

## Conto a mente
6 valute, 72 posizioni-mese l'anno, forse 30 cambi di verso. Se lo studio ha ragione, con il solo segno di z si prende circa 0,3% al mese per posizione, cioè 3,5% l'anno a 1 volta il conto e 7% a 2 volte. Spese dei cambi di verso (0,016-0,051% a giro più lo scarto): circa 0,3% l'anno. Margine sugli interessi, pagato in tutti i versi: circa 2% l'anno a 2 volte. **Netto atteso se lo studio ha ragione: circa 4-5% l'anno.** Come può chiudere ogni anno: solo se le sei valute non sbagliano insieme in un anno di dollaro forte; è difficile, e un t da 3 in nove anni chiede più di quanto lo studio prometta. Probabilità di passare l'esame: 1 su 30.
