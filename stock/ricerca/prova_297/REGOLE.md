# Prova 297: il giorno in cui maturano le azioni dei dipendenti, previsto un anno prima (regole scritte il 31/12, prima di ogni calcolo)

## Perché dovrebbe funzionare
Molte società pagano i dipendenti in azioni che maturano in giorni fissi (spesso ogni tre mesi, lo stesso giorno). Quel giorno molti ricevono azioni insieme e parecchi vendono: per le tasse o per non tenere tutto
in una società. Vendono senza guardare il prezzo e il mercato lo può sapere in anticipo. Chi paga: il dipendente che vende in quel giorno. Chi incassa: chi vende prima di lui e ricompra dopo, o chi compra
quando la vendita è finita. Sarebbe una pressione di pochi giorni, che poi rientra.
Il dato mai usato: il codice «F» (azioni trattenute per le tasse) dei moduli 4 degli amministratori, che segna il giorno della maturazione. Il modulo dà il giorno degli amministratori; si assume che molte
società maturino le azioni del personale negli stessi giorni (assunzione, non verificata).

## Fonti (quello che ho letto e quello che non c'è)
* SEC, «Insider Transactions Data Sets» (moduli 3, 4 e 5 per trimestre, gratuiti): sec.gov/data-research/sec-markets-data/insider-transactions-data-sets
* Edmans, Goncalves-Pinto, Groen-Xu, Wang, «Strategic News Releases in Equity Vesting Months» (parla delle notizie nei mesi di maturazione, non della pressione di vendita):
  lebow.drexel.edu/sites/default/files/event/XU-Edmans-GoncalvesPinto-Wang_CorporateNewsReleasesAndEquityVesting.pdf
* Pearl Meyer, «Planning for RSUs»: le vendite per le tasse possono pesare sul prezzo nei titoli con pochi scambi: pearlmeyer.com/insights-and-research/article/planning-for-rsus-key-program-design-decisions
* **Non ho trovato nessuno studio che misuri questa pressione sul prezzo.** C'è anche un parere contrario di un dipendente sul forum Bogleheads (bogleheads.org/forum/viewtopic.php?t=385258): nel suo caso non si
  vedeva niente. L'idea è mia; la probabilità che passi l'esame è bassa.

## Parente (solo il nome, numeri non aperti)
284 «Vendere allo scoperto per quattro sedute, dopo i conti, le società che pagano molto i dipendenti in azioni, quando tornano liberi di vendere»: là il segnale è la data dei conti; qui è il giorno di
maturazione visto un anno prima, senza i conti. Altre sui moduli 4 (24, 128) guardano gli acquisti volontari dei dirigenti.

## Dati e disponibilità (controllati il 31/12)
* Moduli: `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip`, dal 2015q1 al 2024q4 (circa 10 MB l'uno; scaricati 2018q2 e 2019q2). Tavole `SUBMISSION`,
  `NONDERIV_TRANS`, `REPORTINGOWNER`. Si usano solo moduli depositati entro il 31/12/2024; non si scaricano i pacchetti dal 2025.
* Spesa per paga in azioni: voce `ShareBasedCompensation`, `data.sec.gov/api/xbrl/frames/us-gaap/ShareBasedCompensation/USD/CYaaaa.json` (controllata: 4.680 società per il 2018); dove manca,
  `AllocatedShareBasedCompensationExpense`. La cifra dell'anno Y si usa solo dal 1° maggio di Y+1. Limite da dichiarare: la voce può contenere valori corretti in seguito.
* Prezzi: `ricerca/serie_complete.py` (`barre()`, `attacca_serie()`), con `correggi()` di `rettifiche.py`. Rendimento totale dello SPY da `dati/SPY.csv`.
* Conteggio di prova (nessun rendimento): nel secondo trimestre 2018 ci sono 792 coppie società-giorno con almeno 3 persone col codice F; circa il 60% si ritrova un anno dopo entro 3 giorni. Sui giorni
  previsti per il 2019, con i filtri qui sotto e la soglia di grandezza 0,25, restano 169 casi nel trimestre (circa 600-700 l'anno).

## Universo
Azioni di società legate da `attacca_serie()`, prezzo non corretto da 5 $ in su, mediana a 60 sedute dei dollari scambiati da 5 milioni in su (tutto alla chiusura del giorno prima dell'entrata). Fondi quotati
esclusi con un elenco proprio (nomi con ETF, ETN, Fund, Trust in `dati/titoli_alpaca.csv`).

## Segnale (noto un anno prima)
1. «Giorno visto»: società e giorno di operazione in cui almeno 3 persone diverse hanno il codice `F` in un modulo «4» (le correzioni «4/A» si ignorano).
2. «Giorno previsto» D: stesso mese e giorno dell'anno dopo; se la borsa è chiusa, la seduta seguente. Il giorno visto vale solo se i suoi moduli erano depositati prima dell'entrata.
3. «Grandezza»: spesa annua per paga in azioni, divisa per 4, divisa per la mediana dei dollari scambiati. Si tiene il caso se la grandezza è almeno 0,25 (un quarto di una giornata di scambi).
4. Due giorni previsti della stessa società a meno di 15 sedute: vale il primo.

## Entrata, uscita, quote
* Tutto in chiusura d'asta (ordini «cls», scarto 0 nelle aste secondo `stock/README.md`, con la commissione di 0,0043 $ per azione per lato della misura 193; accanto, solo informazione, con scarto 0,05%).
  Nel criterio si usa lo scarto dello README per le azioni fuori asta (0,05%, 0,02% per le 100 più scambiate) come prudenza.
* **Versione 1 (pressione)**: venduta allo scoperto alla chiusura di D-1, ricoperta alla chiusura di D+3.
* **Versione 2 (rientro)**: comprata alla chiusura di D+3, venduta alla chiusura di D+13.
* **Versione 3 (le due insieme) — FISSATA.**
* Ogni posizione vale l'8% del conto; al massimo 100% comprato e 100% venduto in titoli; se i casi sono di più vince la grandezza più alta. Ogni posizione ha l'opposto in SPY per lo stesso importo (si
  tiene in SPY solo la differenza netta). I contanti rendono gli interessi (`contanti.py`).
* Spese: tutte quelle di `stock/README.md` (tasse SEC e FINRA, prestito 3% l'anno sui corti, accanto prestito zero solo come informazione, dividendi, margine, debito 6,75% se i comprati passano il 100%).
  Corti a quote intere: si conta quante posizioni non si aprono con 10.000 $ (800 $ a posizione: le azioni sopra 800 $ non si possono vendere) e il prestito a lotti di 100 azioni per i difficili. Il segno di
  «prestabile» di oggi non esiste per il passato: è un limite da dichiarare.

## L'esame (tutto obbligatorio, con `ricerca/giudizio.py`)
Sul 2016-2024 (i giorni visti del 2015 servono per il 2016), versione 3:
1. criterio del proprietario: più guadagno dello SPY degli stessi giorni e discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80: sullo Sharpe contro quello dello SPY e sulla serie differenza con lo sconto (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. probabilità dell'esame almeno 0,80, t robusto almeno 3;
4. **nessun anno del 2016-2024 in perdita**, contato oltre gli interessi sui contanti (si riporta anche col guadagno composto);
5. segnale rimescolato: 100 giri in cui ogni società riceve giorni previsti a caso nello stesso trimestre (stesso numero, stessa grandezza, stesse regole); il criterio 1 passa al massimo 5 volte.
Informazione accanto, fuori dall'esame: beta verso lo SPY, casi per anno, resa per giorno del mese (1, 15, altri).

## Secondo periodo (dal 1/1/2025, chiuso: si apre solo se passa tutto e il revisore dice PASS)
Stesso codice, versione 3: rende più dello SPY degli stessi giorni con discesa non superiore; guadagno oltre gli interessi positivo; Sharpe almeno metà di quello del primo periodo; discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
La pressione non esiste o è già scontata; le maturazioni del personale non cadono nei giorni degli amministratori; il guadagno per caso non copre scarti e prestito; una gamba senza esposizione al mercato
non arriva a battere lo SPY (è il rischio più grande: serve un vantaggio largo per caso e tanti casi insieme).

## Nota della sessione (31/12/2026, prima di ogni calcolo)
* **Spese nel criterio**: il punto sulle spese dice due cose diverse. Vale la stessa misura di tutte le prove (`stock/README.md`): aste di chiusura con scarto 0, 0,0043 $ per azione per lato, tasse, prestito 3%. Accanto, con lo scarto di 0,05%
  (0,02% per le 100 più scambiate e lo SPY): se la prova passa con lo scarto 0 e non con questo, si scrive in cima al rapporto.
* **Quote**: il numero che conta è il conto da 10.000 $, comprati con le frazioni e venduti allo scoperto a quote intere (arrotondate per difetto); la copertura in SPY si calcola sulle posizioni che si aprono davvero.
* **Moduli**: servono anche quelli del 2015; il giorno visto si usa solo se tutti i moduli contati erano depositati prima dell'entrata dell'anno dopo.
* **Primi mesi del 2016**: la mediana degli scambi usa le sedute che ci sono fra le 60 prima, almeno 20; prima di quella data nessuna posizione e il conto resta in contanti con gli interessi.
