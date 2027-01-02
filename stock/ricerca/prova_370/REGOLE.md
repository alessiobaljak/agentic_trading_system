# Prova 370: una rete che guarda il disegno del grafico

Scritta il 2 gennaio 2027 da chi cerca le idee, prima di ogni calcolo. Nessun rendimento è stato guardato. Numero: 370.

## Perché, e la fonte
* Jiang, Kelly e Xiu, «(Re-)Imag(in)ing Price Trends», Journal of Finance 78(6), 2023, https://economics.yale.edu/sites/default/files/2023-11/The%20Journal%20of%20Finance%20-%202023%20-%20JIANG%20-%20Re%25E2%2580%2590%20Imag%20in%20ing%20Price%20Trends_0.pdf
  Una rete di riconoscimento delle immagini guarda il disegno di 20 giorni (barre, media, volumi) e stima la probabilità di salire. Addestrata sul 1993-2000, misurata sul 2001-2019: a tenuta di 5 giorni, pesata per valore di borsa, il decimo migliore rende il 20% l'anno e il peggiore -3%
  (tabella I, immagini di 20 giorni); sulle 500 più grandi il rapporto rendimento-rischio resta sopra 1 (tabella IV, detto nel testo).
* Chi paga: chi reagisce piano o in eccesso a forme di prezzo e volume che una regola scritta a mano non descrive. È un'idea che solo un programma può provare.
* Parenti, solo i nomi: azioni 29, 196, 368 (modelli che imparano da misure calcolate). La domanda diversa: **il modello riceve il disegno, non le misure**.
* Rischi detti prima: pubblicata (2023), più forte sui titoli piccoli, campione dello studio finito nel 2019; qui prima del 2016 ci sono solo fondi per addestrare. Probabilità di passare: circa 10 su 100 (giudizio di chi scrive).

## Dati (in casa, gratuiti)
Come la prova 369: `ricerca/dati/p176d_barre.parquet` con riempimento dei buchi, `correggi()`, senza volume zero, titoli di prova e fondi; per addestrare prima del 2016 i 30 fondi Yahoo di casa dal 1999 (127.912 giorni-fondo). Nessun dato nuovo.
**Manca la libreria**: PyTorch non è installata in questo ambiente (controllato il 2 gennaio). Serve installarla in versione solo processore e aggiungerla ai requisiti della ricerca (lo decide la sessione). Memoria sotto 2 GB: immagini disegnate al volo, un processo. Il tempo di addestramento non è misurato: si misura su un'epoca prima di partire.

## Universo, segnale, ora
Primi 1.000 titoli per scambi (come la 369), prezzo grezzo da 5 $. Immagine 64x60 punti come nello studio (20 giorni, 3 colonne al giorno: apertura, barra massimo-minimo, chiusura; media a 20 giorni; volumi nel quinto in basso), nota alla chiusura dell'ultima seduta della settimana.
Rete dello studio (figura 3: tre blocchi da 64, 128, 256 filtri 5x3, attivazione con pendenza anche sotto zero, riduzione 2x1, uscita a due classi). Etichetta: 1 se il prezzo sale nelle 5 sedute dopo.
**Stima**: il modello dell'anno Y si addestra solo su immagini con etichetta chiusa prima del 1/1/Y: i fondi 1999-2015 (ogni giorno) più le azioni 2016 fino a Y-1 (ogni settimana). Adam, passo 0,00001, gruppi di 128, dropout 50%, avvio di Xavier, 70/30 a caso per fermarsi dopo 2 giri senza miglioramento;
3 semi (1, 2, 3; lo studio ne usa 5) e si fa la media. Parità di punteggio: vince chi ha più scambi. Un titolo a un soffio dalla soglia segue la classifica com'è.

## Il conto (10.000 $) e le versioni (tre; la A è fissata)
Si decide a fine settimana, si opera all'apertura della seduta dopo con ordini a mercato validi per il giorno.
* **A**: 25 titoli col punteggio più alto, 4% l'uno; uno si tiene finché resta fra i primi 100. SPY sopra la media a 200: senza copertura. SPY sotto: SPY venduto per lo stesso valore (quote intere).
* **B**: come A, sempre coperta con lo SPY.
* **C**: 25 comprati contro 25 venduti (i punteggi più bassi, solo facili da prestare, quote intere; un titolo sopra la quota di 400 $ si salta). Si riporta quanto è venduta davvero la gamba. Si rispetta la regola SEC 201.
Nessuna posizione lunga è impossibile (frazioni ammesse).

## Spese
`stock/README.md`: 0,02% per lato su SPY e prime 100, 0,05% sulle altre; tasse di vendita; allo scoperto prestito 3% l'anno e dividendi; accanto, per informazione, prestito zero.

## Conto a mente
Se lo studio regge per metà sui 1.000 più scambiati: circa 5,5 punti sopra la borsa; spese con 25 posti e circa il 60% cambiato a settimana: 0,6 x 0,10% x 52 = circa 3 punti. Restano 2-3 punti sopra lo SPY (8 se regge per intero). È un margine stretto: per questo è dopo la 369 in fila.
In un anno di forte calo la A è coperta quando lo SPY è sotto la media a 200 e può chiudere in guadagno se i 25 scelti battono lo SPY.

## Casi (contati sul 2023)
52.000 immagini settimanali di titoli nel 2023 (1.000 per 52 settimane); 127.912 giorni-fondo per l'addestramento iniziale. I casi riempiono il conto ogni settimana.

## Lettura, scritta prima
1. A: più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py`, `n_versioni=3`, `contanti=`, `sharpe_versioni=`).
3. Punteggi rimescolati fra i titoli di ogni settimana, 100 volte: il criterio 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): nessun anno 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
**Per passare il 2025-2026** (stesso codice, modelli del 2025 e 2026 addestrati solo sul prima): netto positivo, più dello SPY con discesa non peggiore.
**La fa fallire**: un punto qui sopra; punteggio che non ordina i rendimenti (il decimo alto non meglio del basso); guadagno tutto nel 2016-2019 o in un anno solo.

## Cambi decisi dalla sessione prima di ogni rendimento (2 gennaio 2027, 12:30 UTC)
Il ricercatore ha misurato il tempo: 27 modelli (nove anni per tre semi) chiedono almeno 110 ore. Nessun rendimento è stato calcolato. Quindi:
* **tre modelli invece di nove**, istruiti con quello che c'era prima del 1/1/2016, del 1/1/2019 e del 1/1/2022; ognuno decide fino al modello dopo. È più vicino allo studio, che istruisce una volta sola e poi decide per 19 anni;
* **un solo seme** (il numero 1);
* nel 2016 vale la storia che c'è (almeno 39 barre), dal 2017 l'anno di storia come scritto sopra; prima decisione il 4 marzo 2016.
Tutto il resto non cambia. L'addestramento parte quando i processori si liberano; prima si misura di nuovo il tempo.

## Aggiunta del 2 gennaio 2027, 16:30 UTC: la base del proprietario (prima del giudizio)
Il proprietario: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso [...] questa è la base di partenza». Quindi nell'esame gli anni che bocciano sono quelli **dal 2021**; un anno in perdita fra il 2016 e il 2020 si scrive accanto e non boccia (a parità di tutto il resto è meglio chi non perde dal 2018). Il resto dell'esame non cambia. Lo applica `stock/ricerca/giudizio.py`.
