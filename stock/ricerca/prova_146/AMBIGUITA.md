# Prova 146: ambiguità chiuse prima del calcolo (22 dicembre 2026)

Scritte dopo lo scarico e il controllo dei dati (`VERIFICA.md`) e prima di ogni segnale o rendimento di variante. Per le formule ho letto
lo studio citato dalle regole (copia edhec, pdf salvato fuori dal repository): formule B.1 e B.2 e strategia della sezione 4. Nel pdf ci
sono anche i numeri degli autori (rapporto 1,11 nel 1997-2023): li ho visti, non cambiano nessuna scelta.

Nessuna ambiguità è tale da non potersi fissare prima: si procede.

## Segnali
1. **«Scarto almeno δ»**: in valore assoluto (|peso azioni − 60%| >= δ). La formula dello studio è scritta a un lato solo (w − 60% >= δ),
   il testo delle regole dice «lo scarto»: valgono le regole. Con δ = 0 il portafoglio torna a posto ogni giorno.
2. **Ordine nel giorno t**: i pesi si muovono coi rendimenti totali (Yahoo, «Adj Close») di t; lo scarto si legge dopo il movimento e
   prima del ritorno al 60/40. S(t) = media semplice dei 26 scarti (con segno).
3. **Inizio dei portafogli finti**: 60/40 alla chiusura del primo giorno di IEF (30/7/2002).
4. **Prezzo delle 15:45** (dal 2016, V1, V2, V3, V5, V6): solo l'ultimo punto del segnale usa il prezzo delle 15:45 di t; la storia dei
   portafogli (movimenti e ritorni al 60/40 fino a t−1) è fatta di chiusure. Prezzo rettificato = AdjClose(t) × prezzo 15:45 Alpaca /
   Close(t) Yahoo, come la prova 142. Giorni a metà orario: 12:45. Se manca la barra: chiusura di t−1 (contato; oggi non manca mai).
5. **Ultimi 5 giorni del mese**: il giorno è quello del **segnale** t (il rendimento è quello di t+1), come nello studio. Sono le posizioni
   da quint'ultimo a ultimo giorno di borsa. **Quart'ultimo** = il quarto contando dall'ultimo (l'ultimo è il primo): coincide con il
   giorno «−4» delle figure dello studio. Calendario di borsa: i giorni veri (le chiusure straordinarie non previste cambiano la conta solo
   a ottobre 2012, fuori dal periodo giudicato).
6. **Primo giorno del mese nuovo**: segno (positivo, cioè opposto a quello degli ultimi 5 giorni) di C del quart'ultimo giorno del mese
   prima, calcolato con la chiusura di quel giorno (è già storia). Segno di 0 = 0.
7. **Taglio**: w = (−S/1,5% + calendario) / 2, poi tagliato fra −1 e +1. V5: w = −S/1,5% tagliato fra −1 e +1.
8. **V6**: w del giorno t = w di V1 del giorno di borsa t−63 (segnale vecchio, nessuno sguardo avanti).

## Esecuzione e conti
9. V1, V2, V3, V5, V6 nel 2016-2024: segnale alle 15:45 di t, ordine alla chiusura di t (prezzo di chiusura Yahoo, costi per lato pieni
   anche in asta: le regole li scrivono). V4: segnale con la chiusura di t, ordine all'apertura di t+1 (apertura rettificata = Open ×
   AdjClose / Close). 2003-2015 (solo informazione): tutte le varianti con la chiusura di t e l'apertura di t+1.
10. **Periodo giudicato**: primo ordine alla chiusura del 4/1/2016 (V4: apertura del 5/1/2016), rendimenti dal 5/1/2016 al 31/12/2024,
    uguali per tutte le varianti e per lo SPY. Il primo giorno di V4 parte dai contanti.
11. Si ribilancia **ogni giorno** ai pesi voluti (w cambia ogni giorno).
12. **Costi**: SPY 0,02% per lato; IEF 0,05% per lato (non è SPY, QQQ, IWM né un'azione: «sulle altre», trappola 9); tassa SEC 20,60 $ per
    milione sulle vendite. TAF trascurata.
13. **Debito**: 6,75% l'anno su (lunghi − conto), se positivo, per giorni di calendario / 360; il ricavato dei corti non lo riduce.
    Accanto (solo informazione) la stessa variante con il debito ridotto dal ricavato. **Prestito** dei corti: 3% l'anno sul valore
    venduto, stessi giorni / 360. **Contanti**: su (conto − lunghi), se positivo, il tasso dei buoni del Tesoro di `contanti.py` (per V3 è
    il «contanti sotto»; il ricavato dei corti non rende). Margine: ogni chiusura conto >= 25% dei lunghi + 30% dei corti, se no chiusura
    di tutto; conto mai sotto zero.
14. SPY di confronto: comprato e tenuto, dividendi compresi, senza costi.
15. **Esame**: `esame.py` come chiesto (anni = somma dei giorni oltre i contanti); accanto il composto oltre i contanti per anno
    (trappola 50) e il t con i giorni efficaci limitati ai giorni veri (trappola 5).
16. **Accanto**: aprile 2023-2024 = dal 3/4/2023. Correlazione con la 45 = tutte le sue 8 serie (`prova_045/risultati/serie_nette.csv.gz`),
    mettendo in vista la versione scelta dalla 45; con la 88 = V3 (sul conto); con le altre promosse le serie di `prova_120/serie.py`.
    Tutte oltre i contanti, giorni comuni 2016-2024.
17. **Periodo chiuso**: non si apre qui. Se V1 passa esame e criterio, lo scrivo e mi fermo.
18. **Contanti prima del 2006**: il file del tasso (`contanti.py`) comincia dal 2006: nel 2003-2005 il tasso vale 0 (solo il controllo
    lungo, informazione; non si scarica altro). Accanto il controllo dal 2006.
