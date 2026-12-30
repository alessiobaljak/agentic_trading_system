# Prova 244: vendere allo scoperto chi avvisa la SEC che consegnerà il bilancio in ritardo

Scritte il 30 dicembre 2026, prima di ogni calcolo. Parente (solo il nome): 27 «allarmi e richieste nei documenti». Domanda diversa: tutte le società quotate (non solo le più grandi), solo il primo avviso in dodici mesi, venduto allo scoperto e coperto con le piccole società.

## Perché dovrebbe funzionare
Il modulo NT 10-K o NT 10-Q dice che la società non riesce a chiudere i conti: spesso è il primo segno di problemi contabili o operativi. Il mercato reagisce subito solo in parte e il prezzo
continua a scendere nei mesi dopo (Bartov e Konchitchki, «SEC filings, regulatory deadlines, and capital market consequences», Accounting Horizons, 2017; 2.115 primi ritardatari). Perde chi tiene
il titolo aspettando il bilancio; la deriva resta perché vendere allo scoperto società piccole è scomodo. Studio su dati vecchi: può non reggere più. Il cestino allo scoperto dovrebbe anche guadagnare di più quando la borsa scende.
Stima: +2-5% l'anno sopra lo SPY, probabilità di passare circa 10% (stima, non misura).

## Dati
Indice dei depositi EDGAR (moduli NT 10-K, NT 10-Q, con data e ora di accettazione), gratuito; lo stesso archivio `submissions.zip` che usa `stock/ricerca/scarica_depositi.py` (va aggiunto il modulo). Prezzi Alpaca dal 2016, società
con `legame.py` (`attacca()`), `simboli.py`, `rettifiche.py`, barre a volume zero buttate. **Casi non contati** (richiesta alla SEC fermata dal blocco): primo passo del ricercatore.

## Universo
Azioni ordinarie di NYSE, Nasdaq, NYSE American; prezzo dell'ultima chiusura almeno 5 $; controvalore mediano di 20 sedute almeno 1 milione di $. Esclusi fondi, società veicolo (codice di settore 6770), titoli esteri senza 10-K/10-Q.
Vale solo il **primo** avviso di quella società negli ultimi 12 mesi.

## Segnale, esecuzione, quote
* Segnale: ora di accettazione del modulo. Entrata: prima asta d'apertura dopo l'ora (accettato entro le 9:00 di New York: la stessa mattina; dopo: la seduta seguente).
* Ogni posizione corta 2% del conto, azioni intere, al massimo 25 posizioni (50% del conto); oltre, il caso si salta. Si riportano quelle non apribili con 10.000 $. Niente ribilanciamenti.
* Uscita: asta d'apertura della 60ª seduta dopo l'entrata; titolo sospeso o uscito: ultimo prezzo trattato (e, accanto, il +30% contro di noi come caso prudente).
* Spese: come `stock/README.md`: tasse SEC e FINRA, scarto 0 nelle aste più 0,0043 $ per azione per lato, prestito 3% l'anno, dividendi pagati sui corti, margine dei corti con chiusura forzata, debito 6,75% sui lunghi oltre il 100% senza compensare col ricavato dei corti.
  La facilità di prestito di allora non si conosce: limite dichiarato; il revisore guarda quanto conta chi oggi non è prestabile.

## Versioni (3)
* **V1 (fissata)**: 100% SPY, cestino corto, più IWM comprato per lo stesso valore del cestino (copertura), aggiornato a fine settimana.
* V2: 100% SPY e cestino corto, senza IWM (meno borsa: la versione che difende nei ribassi).
* V3: come V1 con uscita dopo 20 sedute.

## Lettura scritta prima (tutte le condizioni, su V1, 2016-2024)
1. Rende più dello SPY (rendimento totale, Yahoo) degli stessi giorni con discesa peggiore non superiore.
2. Probabilità di battere lo SPY, tutti e due i numeri almeno 0,80 (`stock/README.md`), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato, 100 giri: stesse date, titoli a caso della stessa fascia di prezzo e di scambi senza avviso; il criterio del punto 1 passa in al massimo 5 giri.
4. Esame intero (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Conto di partenza 10.000 $.

## 2025-2026 (solo dopo esame e revisione)
Stesso codice: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
La caduta avviene tutta nella notte dell'avviso; rimbalzi violenti di titoli molto venduti (2021); titoli non prestabili; spese di prestito molto sopra il 3%.
