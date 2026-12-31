# Prova 257 (azioni): vendere allo scoperto le società che stanno finendo la cassa e devono per forza emettere azioni

Scritte il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun prezzo e nessun rendimento guardato per questa idea.

## Perché dovrebbe funzionare
* Chi è costretto: una società che brucia cassa e ne ha per meno di un anno deve raccogliere soldi, di solito vendendo azioni nuove a sconto. Il venditore forzato è la società stessa, e il momento
  si legge in anticipo nel suo bilancio pubblico.
* DeAngelo, DeAngelo, Stulz, «Seasoned equity offerings, market timing, and the corporate lifecycle», Journal of Financial Economics 2010: il bisogno di cassa a breve è il motivo principale delle
  nuove emissioni (la maggior parte di chi emette finirebbe senza cassa l'anno dopo).
* Loughran, Ritter 1995 («The new issues puzzle») e Pontiff, Woodgate 2008 (Journal of Finance): chi emette azioni rende meno negli anni dopo. Sono studi su dati vecchi: possono non reggere più.
* Chi perde dall'altra parte: chi compra per la storia (biotecnologie, tecnologie nuove) senza guardare i mesi di cassa rimasti.
* Aiuta quando la borsa scende, perché le società fragili di solito scendono di più. Può perdere molto nelle corse di acquisti sui titoli piccoli (ricoperture forzate).

Parenti nel registro (solo i nomi): azioni 63 (società «zombie»), azioni 149 (biotecnologie sotto la loro cassa), azioni 22 (qualità dei bilanci, riacquisti). La domanda qui è diversa: non
l'utile che non paga gli interessi né il prezzo sotto la cassa, ma **quanto tempo manca alla fine della cassa**.

## Dati
* Bilanci: «Financial Statement Data Sets» della SEC, gratuiti, stesso metodo di `stock/ricerca/scarica_conti.py`. **Le voci di cassa non sono in `ricerca/dati/conti/`** (guardata la lista `VOCI`
  del codice): vanno riscaricate dal 2014 al 2024, in `stock/ricerca/dati/p257/`, zip cancellati, al massimo 1 richiesta ogni 2 secondi, User-Agent generico. Al massimo 500 MB.
* Voci: `CashAndCashEquivalentsAtCarryingValue`; investimenti a breve (`ShortTermInvestments`, altrimenti `MarketableSecuritiesCurrent`, altrimenti `AvailableForSaleSecuritiesCurrent`, altrimenti 0);
  `NetCashProvidedByUsedInOperatingActivities` (anche la versione «ContinuingOperations»); numero di azioni (voci già in `VOCI`); settore `sic`.
* Prezzi: barre giornaliere di Alpaca (corrette, passate da `correggi()` di `ricerca/rettifiche.py`, volume zero buttato; grezze per prezzo e valore di borsa); società con `attacca()` di
  `ricerca/legame.py`; simboli da `simboli_noti()`. SPY da `ricerca/dati/SPY.csv`, IWM da Alpaca o Yahoo, contanti da `ricerca/contanti.py`.
* **Non verificato dallo scout**: il conteggio dei casi. Il comando di conteggio sui dati SEC è stato fermato dal blocco del codice e non è stato rifatto per altra strada. La SEC risponde (una
  richiesta di ricerca testuale riuscita il 30 dicembre 2026).
* Controllo prima di ogni rendimento: contare per ogni fine mese le società col segnale. Se la mediana è sotto 10 nella versione fissata, la prova si ferma e si scrive «materia insufficiente».
  Controllare a mano 10 casi contro il bilancio originale.

## Universo (a ogni ultimo giorno di borsa del mese, T)
Azioni ordinarie americane con bilancio collegato; prezzo grezzo almeno 5 $; mediana a 20 giorni del controvalore scambiato almeno 5 milioni $; valore di borsa almeno 300 milioni $. Esclusi:
settore `sic` 6000-6999 (banche, assicurazioni, immobiliari, società veicolo), fondi quotati e chiusi.

## Segnale (noto a T, sera)
* Ultimo 10-Q o 10-K con data di deposito **al più il giorno di borsa prima di T**, con periodo chiuso da non più di 200 giorni. Vale il numero come depositato allora, non le correzioni dopo.
* Flusso operativo degli ultimi 12 mesi: ultimo anno intero + parte dell'anno in corso − stessa parte dell'anno prima (nei 10-Q il flusso è cumulato da inizio anno).
* Mesi di autonomia: (cassa + investimenti a breve) / (−flusso operativo 12 mesi) × 12, solo se il flusso è negativo.
* Segnale: autonomia sotto 12 mesi. Se le candidate sono più di 25, le 25 con l'autonomia più corta.

## Entrata, uscita, quote
* Ordini all'asta d'apertura del primo giorno di borsa dopo T; si tiene fino all'asta d'apertura del mese dopo; pesi rimessi ogni mese. Nessuno stop.
* Versioni (tre, fissata la **V1**):
  * **V1**: comprati SPY 70% e IWM 30%; venduto allo scoperto il paniere per il 30% del conto, 1,2% a nome. L'IWM pareggia la scommessa piccole contro grandi senza debito.
  * **V2**: come V1 con autonomia sotto 24 mesi (le 25 più corte fra queste cambiano poco se le candidate sono tante: in quel caso si prendono **tutte** fino a 50, 0,6% a nome).
  * **V3**: come V1 con SPY 50%, IWM 50%, paniere 50%, 2% a nome.
* Se i nomi sono meno del massimo, il peso a nome resta quello scritto e la parte vuota del paniere non si vende; il fondo IWM è pari al paniere davvero aperto, il resto in SPY.
* Conto 10.000 $, quote intere allo scoperto: dire quanti nomi non si sono potuti aprire. Dopo ogni uscita dalla borsa si chiude all'ultimo prezzo disponibile; riportare quanti casi.

## Spese (`stock/README.md`)
Scarto 0,05% per lato sui titoli del paniere (prudente anche in asta) e 0,02% su SPY e IWM; 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; prestito 3% l'anno sul venduto;
dividendi incassati e pagati; 6,75% l'anno sui lunghi oltre il 100% (in V1-V3 non dovrebbe esserci: controllare); margine controllato ogni giorno (corti da 5 $: il più alto fra 5 $ a quota e 30%;
sotto 5 $: il più alto fra 2,50 $ e 100%; fondi lunghi 30%), chiusura forzata sotto il minimo.
Accanto, solo come informazione: prestito zero; prestito 25% l'anno (i titoli difficili); quota dei nomi oggi segnati come prestabili, se il dato è leggibile senza credenziali nuove.

## Periodo
Sviluppo 2016-31 dicembre 2024 (primo segnale a fine gennaio 2016; gennaio 2016 con solo SPY e IWM nelle quote della versione). Il 2025-2026 resta chiuso.

## Lettura scritta prima (tutte le condizioni, sulla V1)
1. Criterio del proprietario: rende più dello SPY (totale, stessi giorni) con discesa peggiore non superiore.
2. Probabilità di battere lo SPY almeno 0,80, tutti e due i numeri: Sharpe sopra lo SPY e serie differenza con lo sconto per 3 versioni (`prova_001/esame.py`, `contanti=`,
   `sharpe_versioni=` le tre di questa prova, `n_versioni=3`).
3. Segnale rimescolato, 100 giri: stesso numero di nomi ogni mese presi a caso dallo stesso universo (senza la condizione sulla cassa), stesse quote e spese. Il criterio del punto 1 passa al
   massimo in 5 giri su 100.
4. Esame intero con `ricerca/giudizio.py`: al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80. Giorni efficaci mai sopra i veri.

Si riportano tutte e tre le versioni e gli anni uno per uno. Il modello non è stimato: nessuna soglia da aggiustare.

## Nel 2025-2026, solo se passa tutto e il revisore scrive PASS
Stesso codice: rende più dello SPY degli stessi giorni con discesa non superiore. Solo così va nel paper.

## Cosa la farebbe fallire
Ricoperture forzate del 2020-2021; titoli che nella realtà non si prestano (il conto a 3% li dà per facili: se la versione passa solo così e perde al 25%, va scritto in cima); l'emissione già
scontata nel prezzo quando il bilancio esce; SPY + IWM che resta indietro rispetto allo SPY più di quanto rende il paniere.

## Correzione del dato, prima di ogni rendimento (30 dicembre 2026, sera)
Il primo passo (controllo a mano di 10 casi) ha trovato che le tre voci degli investimenti a breve scritte sopra perdono quelle usate dal 2018: società piene di soldi sembravano senza cassa. **Nessun rendimento era stato
calcolato né visto.** Cambia solo la definizione della cassa; segnale, universo, versioni, quote, spese e lettura restano uguali.
* **Investimenti a breve** = il valore **più alto** fra queste voci dello stesso bilancio (più alto e non somma, perché spesso una contiene l'altra): `ShortTermInvestments`, `MarketableSecuritiesCurrent`,
  `AvailableForSaleSecuritiesCurrent`, `AvailableForSaleSecuritiesDebtSecuritiesCurrent`, `DebtSecuritiesCurrent`, `DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent`.
* Se nessuna c'è, vale il più alto fra le voci senza divisione fra breve e lungo, `MarketableSecurities` e `AvailableForSaleSecuritiesDebtSecurities`: sono titoli che si vendono in borsa in pochi giorni, quindi contano
  come soldi disponibili. Se manca anche questa: zero.
* Le società senza codice di settore (risultate tutte fondi chiusi di credito) sono escluse.
* **Nuovo controllo a mano, prima di ogni rendimento**: 20 casi nuovi presi a caso (seme 2570) contro il bilancio originale. Un caso è sbagliato se la società in realtà ha 12 mesi o più di autonomia. Con più di 2 sbagliati su
  20 la prova si ferma e resta «non misurabile»; non si aggiungono altre voci.
* Il conteggio minimo resta quello scritto (mediana di almeno 10 società al mese). Si riporta quante società col segnale non hanno una serie di prezzi, anno per anno.

## Regola nuova del proprietario (31/12/2026, scritta prima di ogni rendimento di questa prova)
«Per quanto riguarda gli anni metti per ora nessuno in perdita»: nell'esame intero dove è scritto «al massimo un anno in perdita» vale **nessun anno in perdita** (oltre gli interessi sui contanti, contato anche col guadagno composto).
`ricerca/giudizio.py` è già aggiornato. Nient'altro cambia.
