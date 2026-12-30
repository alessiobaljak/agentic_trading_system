# Prova 251: la reazione ai conti dei vicini si smonta quando arrivano i propri

Scritta il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato, nessun risultato di altre prove.
Parenti solo per nome: 91, 98 (seguire i colleghi dopo i conti del primo). Domanda diversa: **il contrario e al momento dei conti propri** di chi pubblica tardi.

## Perché
Quando i primi di un settore pubblicano i conti, il mercato muove anche chi non ha ancora pubblicato, e lo muove troppo: ai suoi conti una parte torna indietro. Chi paga: chi compra o vende il vicino come se i conti del primo fossero i suoi.
Fonte: Thomas e Zhang, «Overreaction to Intra-industry Information Transfers?», Journal of Accounting Research 46(4), 2008, 909-940.
Riserva dichiarata: Chung, Hrazdil e Trottier (2015) trovano che l'effetto si è indebolito (letto solo il riassunto in rete).
Video cercati: parlano di «sympathy plays» senza regole precise, non usati.

## Dati (gratuiti)
* SEC `data.sec.gov/submissions`: moduli 8-K con voce 2.02 e ora di arrivo (verificato su una società: 4-5 l'anno, 2016-2024; gli anni vecchi di chi deposita molto stanno nei file aggiuntivi indicati nella stessa risposta), codice di settore SIC (è quello di oggi: detto come limite).
* Barre giornaliere Alpaca con `correggi()`, senza volume zero, universo da `ricerca/simboli.py`, società da `ricerca/legame.py`. SPY con dividendi da `ricerca/dati/SPY.csv`. Contanti da `ricerca/contanti.py`.

## Universo
Ogni giorno: azioni ordinarie americane, le 1.000 più scambiate in dollari nei 63 giorni prima, prezzo di almeno 5 $. Settore = prime 3 cifre del SIC.

## Giorni e segnale
* Giorno di reazione di un comunicato: lo stesso giorno se arriva prima delle 16:00 di New York, il giorno di borsa dopo se arriva dalle 16:00 in poi.
* Data prevista D della società: giorno di reazione dello stesso trimestre di un anno prima + 364 giorni (primo giorno di borsa da lì). Mai la data vera.
* P = somma dei rendimenti della società meno SPY nei giorni di reazione dei vicini di settore che hanno pubblicato nei 45 giorni prima, contati fino alla chiusura di D−3. Servono almeno 2 vicini e la società non deve aver già pubblicato nel trimestre.
* Soglie note alla chiusura di D−3: quinto più basso e quinto più alto di P fra tutti i casi dei 90 giorni prima.

## Entrata, uscita, spese
Entrata all'apertura di D−2, uscita alla chiusura di D+1, anche se i conti escono fuori da quella finestra. Lungo il quinto più basso, corto il quinto più alto. Se i posti sono pieni vincono i P più estremi. Scarto per lato 0,02% sulle 100 più scambiate e sullo SPY, 0,05% sulle altre; tasse SEC e FINRA; commissione 0; dividendi compresi; frazioni per i lunghi. Corti a quote intere (si contano quelli impossibili con 10.000 $), prestito 3% l'anno, margini di `stock/README.md`; debito 6,75% su 360 giorni sui lunghi oltre il 100%, senza compensarlo col ricavato dei corti. Conto 10.000 $.

## Versioni (tre, riportate tutte)
* **V1, fissata**: conto nello SPY; ogni lungo prende il 4% togliendolo dallo SPY, al massimo 25 insieme. Niente debito, niente corti.
* V2: 100% SPY + lunghi al 2% e corti al 2%, al massimo 25 e 25.
* V3: come V2 senza SPY, i contanti rendono il tasso dei buoni del Tesoro.

## Prima dei rendimenti
Si contano i casi per anno. Meno di 200 casi lunghi l'anno in più di un anno: «non misurabile».

## Lettura scritta prima (serve tutto, sulla V1, 2017-2024, il 2016 serve per le date previste)
1. Criterio del proprietario: rendimento composto più alto dello SPY degli stessi giorni, discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutte e due almeno 0,80: (a) `esame(V1, confronto=SPY, contanti=, sharpe_versioni=[le tre], n_versioni=3)`, voce `probabilita_di_battere_lo_spy`; (b) `esame(V1 − SPY, sharpe_versioni=[le tre differenze], n_versioni=3)`, probabilità con lo sconto.
3. Segnale rimescolato: 200 giri, P scambiato a caso fra i casi con D nello stesso mese; il criterio 1 deve passare in al massimo 5 giri su 100.
4. Esame intero con `ricerca/giudizio.py`: al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80. I giorni efficaci si riportano anche mai sopra i giorni veri.
Informazioni, fuori dalla lettura: rendimento medio per caso prima e dopo i costi, lunghi e corti separati, quante volte i conti cadono nella finestra.

## Il 2025-2026
Solo se passa 1-4 e la revisione dà PASS: stesso codice; la V1 deve rendere più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la fa fallire
Effetto consumato dopo la pubblicazione; circa 600 operazioni l'anno che pagano lo scarto; data prevista che manca i conti veri; settore SIC grossolano; il 2018 e il 2022 tutti e due in perdita.

## Stima (opinione dello scout, non un dato)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità di passare tutta la lettura: circa 3%.
