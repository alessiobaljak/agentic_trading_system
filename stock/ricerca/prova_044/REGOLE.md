# Prova 44: le società scorporate (spin-off), comprate dopo il primo mese e coperte con l'indice (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
Quando una società ne scorpora un'altra, gli azionisti ricevono le azioni nuove senza averle scelte. Molti non possono o non vogliono tenerle: fondi indicizzati che
non hanno quel titolo nell'indice, fondi di grandi società che ricevono una piccola, chi non vuole la nuova attività. Vendono in blocco nei primi giorni, per costrizione e non per
valore; poi il prezzo rientra. In più nessun analista segue una società appena nata. **Chi perde: chi è costretto a vendere.** Il premio non dipende dalla direzione della borsa
(coperto con l'indice, guadagna anche quando scende) e viene dal calendario di un evento obbligato.
Fonti: Cusatis, Miles e Woolridge 1993, «Restructuring through spinoffs», *Journal of Financial Economics* 33; McConnell e Ovtchinnikov 2004,
«Predictability of the stock returns of spin-offs», *Financial Analysts Journal* 60; Greenblatt 1997, *You Can Be a Stock Market Genius* (libro, capitolo sugli scorpori). Gli studi dicono rendimenti
anormali forti fino al 2000, poi più deboli: la prova lo misura.
**Cercato nel registro** (spin-off, scorporo, Cusatis, Greenblatt, 10-12B): niente. La prova 7 (quotazioni nuove) vende allo scoperto **tutte** le nuove quotate (IPO) per un motivo
opposto; qui si **comprano** solo quelle nate da uno scorporo. Famiglia nuova: **scorpori**.

## Dati
1. Elenco delle quotazioni nuove 2016-2024 già in casa (prova 7: 942 quotazioni, data della prima barra Alpaca).
2. EDGAR via `data.sec.gov` (intestazione generica, al massimo 8 richieste al secondo): `submissions/CIK##########.json` di ogni quotazione nuova, cercando un modulo
   **10-12B** (o 10-12B/A) depositato **prima** della prima barra e non più di 540 giorni prima. CIK da `company_tickers.json` e, per le società uscite, dal nome (come la prova 23).
   Prezzi: Alpaca barre giornaliere **non aggiustate** per il filtro sul valore, **aggiustate** per i rendimenti (i due mai mescolati: lezione prova 23).
3. Filtro anti-vuoti: valore di borsa al giorno 21 (prezzo non aggiustato × azioni dichiarate, `companyfacts` EntityCommonStockSharesOutstanding) **almeno 150 milioni di dollari**; chi non ha il dato resta fuori e si conta.
**Limite dichiarato**: le scorporate poi uscite o fallite hanno meno probabilità di avere CIK e dato: distorsione verso l'alto. La prova misura quante hanno CIK e quante sono uscite; se oltre il 30% delle nuove
quotate senza dato sono uscite dalla borsa, la prova dice «non misurabile» invece di un numero.

## Regole
* **Evento** = prima barra giornaliera Alpaca del titolo (giorno 1). **Entrata** all'asta di chiusura del giorno `k` (k = 1 è il primo giorno), **uscita** all'asta di chiusura del giorno `k + H`;
  l'elenco e il filtro sono noti al giorno 1 (nessuno sguardo avanti oltre il valore al giorno 21: per k = 1 il filtro usa il valore al giorno 1).
* Ogni titolo pesa **1/30 del capitale** (con più di 30 titoli aperti si riducono in proporzione; lordo massimo 1,0). Contro ogni posizione, **venduto l'indice di copertura in uguale valore** (SPY, oppure
  IWM), ricalcolato ogni giorno. Entrate e uscite **solo il primo giorno di borsa del mese** (ritardo medio di 2 settimane, dichiarato): al massimo 24 cambi all'anno.
* Costi: 0,05% per lato sulle azioni nuove (prova 21); 0,02% sul fondo di copertura; SEC 20,60 $ per milione venduto; prestito del fondo di copertura 0,3% l'anno; i titoli sono solo lunghi.
* Periodo: entrate dal 2016 al 31 dicembre 2023 (uscita entro il 31 dicembre 2024); le entrate dopo non si contano.

## Varianti (tutte e sole queste, 8)
`k` ∈ {1, 21} × `H` ∈ {126, 252} giorni di borsa × copertura ∈ {SPY, IWM}. **Conti accanto**: senza copertura; quota di scorpori sul totale delle nuove quotate; rendimento medio per scorporo per anno e quanti
(stima nostra 15-30 l'anno); correlazione con la prova 7; titoli sopra e sotto 500 milioni.

## L'esame
`ricerca/prova_001/esame.py` (batte lo SPY con probabilità ≥ 0,80; in pari: anche Sharpe accanto), sconto **N = 8**, ogni anno 2016-2024 positivo, t robusto ≥ 3 (settimane efficaci), beta con lo SPY come informazione.
Con meno di 120 scorpori totali dopo i filtri: «non misurabile», nessun esito. Candidata → backtest-auditor → periodo chiuso (2025-2026).

## Cosa si consegna
`prova.py`, `scarica.py` (EDGAR e Alpaca, riprende da dove si è fermato), `RISULTATI.md` (max 25 righe), `varianti.csv`, `elenco_scorpori.csv` (simbolo, CIK, data 10-12B, primo giorno, valore), test del filtro.
**Dato che potrebbe mancare**: elenco completo degli scorpori usciti dalla borsa (a pagamento: Compustat; gratuito solo parziale via EDGAR).
