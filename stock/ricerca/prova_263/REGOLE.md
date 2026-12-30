# Prova 263: le vincenti salite poco alla volta («la rana nella pentola»)

Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
Tante piccole salite attirano meno attenzione di pochi balzi: chi vende alle vincenti «silenziose» sottovaluta la notizia che arriva a gocce,
e il rialzo continua. Fonte: Da, Gurun e Warachka, «Frog in the Pan», Review of Financial Studies 2014 (27/7): nel loro campione la
continuazione a sei mesi scende da 5,94% (informazione continua) a -2,07% (a balzi). Video di contesto (lette solo schede, senza regole):
Wesley Gray, «Momentum Investing: Simple, But Not Easy», QuantCon 2017, https://www.youtube.com/watch?v=F2TTfZzigYk ; «Wes Gray's
Quantitative Momentum», https://www.youtube.com/watch?v=HrLHTYInSVA .
Parenti nel registro: azioni 16, 92, 46. Domanda diversa: a parità di salita passata, conta **come** ci si è arrivati. Che la regola non sia
fra i segnali in blocco della 46 non è verificato: il ricercatore lo controlla sul solo elenco dei nomi nel codice, senza risultati.

Stima (giudizio): se riesce, da 2 a 5 punti l'anno sopra lo SPY; probabilità di superare tutto circa 0,07.

## Dati
Barre giornaliere di Alpaca 2016-2024 (senza volume zero, `correggi()`); SPY totale da Yahoo; contanti di `contanti.py`. Gratuiti e già
usati dall'area (`stock/README.md`); raggiungibilità non ricontrollata in questo giro.

## Universo
A ogni fine mese le 500 azioni ordinarie più scambiate (mediana dei dollari su 60 sedute), prezzo grezzo da 5 $, senza fondi (elenco di
esclusione proprio), da `simboli_noti()`; una società una volta sola; almeno 200 sedute di storia nella finestra.

## Segnale (noto alla chiusura dell'ultima seduta del mese t)
Finestra: dalla fine del mese t-12 alla fine del mese t-1 (l'ultimo mese si salta). PRET = rendimento della finestra.
ID = segno(PRET) × (quota di giorni negativi - quota di giorni positivi). Si prende il quinto alto per PRET (100 titoli), poi i 50 con ID più
basso (la salita più continua). Primo portafoglio a inizio 2017.

## Esecuzione, quote, spese
Ingresso all'apertura della prima seduta del mese t+1, parti uguali, fino al ribilancio dopo (si scambia solo la differenza). Scarto 0,02%
per lato su SPY e sulle 100 più scambiate, 0,05% sulle altre; tasse sulle vendite; prestito dei corti 3% (accanto a zero, informazione);
debito 6,75% su 360 giorni sui lunghi oltre il 100%, non ridotto dai corti; dividendi; margine di Alpaca. Conto 10.000 $.

## Versioni (tre, in `varianti.csv`)
* **V1, fissata**: 100% nel paniere dei 50.
* V2: 50% SPY + 50% paniere.
* V3: 100% SPY + 30% paniere - 30% le 50 perdenti «continue» (quinto basso di PRET, ID più basso), corti a quote intere.

## Lettura scritta prima (V1), 2017 - 31 dicembre 2024
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Due probabilità almeno 0,80: (a) Sharpe sopra quello dello SPY oltre i contanti (`confronto_spy` di `prova_001/esame.py`); (b) serie
   strategia meno SPY in `esame` con `sharpe_versioni=` delle tre differenze e `n_versioni=3`, probabilità con lo sconto.
3. Segnale rimescolato: 200 giri con le coppie (PRET, ID) scambiate a caso fra i titoli dello stesso mese; il punto 1 passa al massimo in 5
   su 100. Accanto, informazione: rimescolando il solo ID fra le 100 vincenti (dice se la continuità aggiunge qualcosa alla salita).
4. Esame intero con `contanti=`, `sharpe_versioni=`, `n_versioni=3` e `giudizio.py`: al massimo un anno in perdita oltre gli interessi, t
   robusto da 3, probabilità da 0,80; accanto t e probabilità con i giorni efficaci mai sopra i veri e anni col guadagno composto.

## Periodo chiuso
Solo dopo lettura, esame e PASS del revisore, stesso codice, una volta: nel 2025-2026 più dello SPY con discesa non superiore, netto positivo
e Sharpe almeno metà di quello di sviluppo.

## Cosa la farebbe fallire
Discesa peggiore dello SPY nei rovesci dei vincenti; effetto assorbito dopo il 2014; nelle 500 più scambiate (molto seguite) la disattenzione
è piccola; il rimescolato del solo ID che fa uguale.
