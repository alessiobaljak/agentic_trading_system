# Prova 29: la combinazione dei segnali, imparata solo sul passato (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
`stock/METODO_REVISIONE.md`: un segnale pubblico da solo non arriva all'asticella; molti segnali deboli e poco legati, combinati, sì
(Gu, Kelly e Xiu 2020, *Review of Financial Studies*; Grinold e Kahn, *Active Portfolio Management*). I segnali sono già stati visti uno
per uno (prove 4, 6, 18, 21, 22): lo si dichiara; il giudice vero è il periodo chiuso.

## Dati
Universo e prezzi della prova 18 (`dati_comuni.universo_mensile(500)`, `giornalieri_universo(500)`, 2016-2024; `vault.py`). Settore: le
prime due cifre del codice SIC di EDGAR (`stock/ricerca/dati/p22_sec/` e `p27_sec/`, campo `sic` delle `submissions`); titoli senza
settore = gruppo «altro». Nessun dato dopo il 31/12/2024.

## I segnali (tutti quelli già definiti in `ricerca/prova_018/segnali.py`, nessuno nuovo)
I 37 segnali della prova 18, calcolati ogni giorno t con dati fino alla chiusura di t. Ogni segnale si trasforma in **classifica
normalizzata** fra i titoli ammessi del giorno (da −0,5 a +0,5), poi si **neutralizza per settore** (si toglie la media del settore).

## Il modello (rifatto il primo giorno di borsa di ogni mese, solo con il passato)
* Bersaglio: il rendimento dei 21 giorni di borsa dopo t, meno la media dei titoli ammessi dello stesso giorno (rendimento relativo).
* Addestramento: tutti i giorni dall'inizio dei dati fino a 21 giorni di borsa prima del giorno del ricalcolo (niente sovrapposizione con
  il futuro), con almeno 504 giorni di storia: il primo mese con un modello è quindi circa febbraio 2018; prima la strategia è ferma.
* Varianti del modello (3): **(a)** regressione lineare con penalità ridge, forza fissa λ = 1 sulle classifiche normalizzate;
  **(b)** media semplice dei segnali con il segno della correlazione media di ciascuno nel passato (pesi ±1/K sui K segnali con
  correlazione passata di t-statistica oltre 2 in valore); **(c)** alberi a gradiente (LightGBM se installabile, altrimenti
  `sklearn.ensemble.HistGradientBoostingRegressor`) con 200 alberi, profondità 3, tasso 0,05, seme 29, gli altri parametri di serie.

## Il portafoglio (ogni giorno t, alla chiusura)
* Punteggio = previsione del modello in vigore. Obiettivo: comprati il 10% dei titoli con punteggio più alto, venduti il 10% più basso.
* **Pesi per rischio**: peso di ogni titolo proporzionale a 1 / deviazione standard dei suoi rendimenti su 63 giorni, poi riscalato a
  metà capitale per lato; **neutrale per settore**: dentro ogni settore il lato comprato e venduto si bilanciano per quanto possibile
  (si toglie da ogni lato la parte in eccesso del settore); poi si riporta ogni lato a metà capitale.
* **Controllo dei cambi** (2 varianti): **(i)** ribilancio ogni giorno verso l'obiettivo; **(ii)** si tiene un titolo finché resta nel 20%
  più alto (o più basso per i venduti), si entra solo nel 10%: banda di tenuta.
* Costi come la prova 18 (0,02% per lato sulle prime 100, 0,05% sulle altre, tassa SEC, prestito 3% l'anno), sul valore cambiato.

## Le varianti (tutte e sole queste): 3 modelli × 2 controlli dei cambi = **6 varianti**, una famiglia («combinazione»).

## L'esame
`ricerca/prova_001/esame.py` (con il confronto con lo SPY a 0,80) più lo sconto: N = 6 della prova **e** N = 6 + 111 (prova 18, perché
i segnali sono gli stessi): una variante è candidata solo se passa **con N = 117**. Accanto: lo Sharpe senza costi, la rotazione media
al giorno, il beta, il peso dei settori, i 5 segnali con il peso medio più alto (per capire, non per scegliere).

## Il periodo chiuso
Regola di base di `stock/VAULT.md`, con lo stesso codice e il modello rifatto ogni mese anche nel 2025-2026 (sempre solo sul passato).

## Correzione prima del calcolo (sessione principale, 12 dicembre 2026)
Il campo `sic` non era nei file scaricati dalle prove 22 e 27. Il settore si prende da `stock/ricerca/dati/sec_sic.csv`, scaricato dalla
sessione principale il 12 dicembre 2026 da `data.sec.gov/submissions/CIK##########.json` (campi `sic`, `sicDescription`, `tickers`) per
tutti i CIK delle cartelle `p22_sec` e `p27_sec`. **Limite dichiarato**: è il settore di oggi usato anche sul passato (i cambi di settore
sono rari). Settore = prime due cifre del SIC; senza SIC = «altro». Per il modello (b) la t-statistica passata si calcola come scritto,
senza correzione per la sovrapposizione dei bersagli. Tutto il resto resta com'è.
