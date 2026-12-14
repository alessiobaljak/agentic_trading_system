# Prova 49: la posizione dei grandi speculatori nei futures (CFTC) per decidere lo SPY (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
Ogni martedì la CFTC (l'ente dei futures) conta le posizioni lunghe e corte dei futures sull'indice S&P 500 e sui titoli di Stato, divise
per tipo di operatore (rapporto «Traders in Financial Futures»): intermediari, gestori di patrimoni, **fondi con leva**, altri. Lo
pubblica il venerdì alle 15:30 (ora di New York). Nessuna prova del registro lo ha usato (cercato: «CFTC», «Commitments», «futures»: nessun
risultato). Ragione economica: i fondi con leva che sono tutti dalla stessa parte (posizione affollata) sono costretti a chiudere insieme
quando il prezzo si muove contro (il 2020 e l'aprile 2025 sono i due casi visti con i titoli di Stato); chi arriva per ultimo paga. Un indicatore
di affollamento può dire quando stare fuori o corti sullo SPY, quindi **guadagnare anche quando la borsa scende**; pochi scambi (al massimo 52
l'anno, in pratica 10-20 cambi di segno).
Studi vicini, **da controllare** (la sessione non li ha letti per intero): Brunetti, Büyükşahin e Harris 2016, «Speculators, Prices, and
Market Volatility» (Journal of Financial and Quantitative Analysis; sui futures dell'energia). Qui è soprattutto un'idea nostra.

## Dato (scarico di prova riuscito il 14 dicembre 2026)
API aperta della CFTC, senza chiave: `https://publicreporting.cftc.gov/resource/gpe5-46if.json` (rapporto TFF, solo futures).
* S&P 500 Consolidated, codice `13874+`: provato, 861 settimane dal 15 giugno 2010 all'8 dicembre 2026, risposta 200 (2,8 MB).
  Campi: `lev_money_positions_long/short`, `asset_mgr_positions_long/short`, `dealer_positions_long/short`, `open_interest_all`.
* Titoli di Stato (stessa tabella): UST 2Y `042601`, UST 5Y `044601`, UST 10Y `043602`, UST BOND `020601`, ULTRA UST BOND `020604`
  (nomi trovati con la richiesta dei nomi distinti, risposta 200).
* Prezzi: SPY da `stock/ricerca/dati/SPY.csv`. Periodo: **giugno 2010 - 31 dicembre 2024** (`vault.py`).
* Le cifre della CFTC si possono correggere dopo; la prova usa il valore scaricato oggi (limite scritto: la prima versione pubblicata non c'è
  gratis). Si controlla accanto che le correzioni siano rare (confronto con il rapporto della settimana dopo non possibile: dichiarato).

## Segnale e tempi
Posizione netta di un operatore = (lunghe − corte) / open_interest. Punteggio z = (netta − media delle ultime 156 settimane) / deviazione delle
stesse 156 settimane, **solo settimane già note** (la settimana del martedì X è nota il venerdì X+3 alle 15:30). Ordine all'**asta di chiusura del
lunedì dopo** (un giorno di ritardo in più, prudente); tenuta fino al lunedì dopo; se il lunedì è festa, il primo giorno aperto.
Peso sullo SPY p, mai con leva sopra 1 e con corto solo dove scritto; costi: 1,5 punti base per lato all'asta di chiusura (prova 30,
fascia 1-25), tassa SEC sulle vendite, prestito 0 per lo SPY.

## Varianti (8, tutte e sole queste)
1. Fondi con leva sullo S&P 500, **contro** la folla: p = clip(−z/2, −1, +1) (compra quando sono molto corti, vende quando molto lunghi).
2. Come la 1 ma solo comprato o fuori: p = max(p, 0).
3. Fondi con leva sullo S&P 500, **con** la folla: p = clip(+z/2, −1, +1).
4. Gestori di patrimoni sullo S&P 500, contro la folla, come la 1.
5. Gestori di patrimoni, con la folla, come la 3.
6. Intermediari sullo S&P 500 (fanno da controparte ai clienti), con la folla: p = clip(+z/2, −1, +1).
7. Fondi con leva sui titoli di Stato (somma delle 5 scadenze, netta/open interest della somma): p = clip(−z/2, −1, +1) sullo SPY
   (molta posizione corta affollata sui titoli di Stato = molta leva nel sistema = rischio per le azioni).
8. Media dei voti: p = media di p della 1 e p della 6 (due punti di vista opposti sullo stesso mercato).
Una variante con p tutto zero in un anno non si giudica in quell'anno; si dice.

## L'esame (giugno 2010 - 2024)
Rendimenti **giornalieri** della posizione, poi mensili; date di fine mese allineate con quelle dello SPY (restano almeno 170 mesi su 175: sotto,
si corregge il calendario). Sharpe netto, t robusto da 3, probabilità che non sia fortuna almeno 0,80 con sconto **N = 8** (famiglia nuova),
ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure, per le varianti con corto, guadagno per unità di rischio sopra
lo SPY (`VAULT.md`). Accanto, senza giudicare: beta sullo SPY, rendimento nelle settimane in cui lo SPY scende, numero di cambi, correlazione
fra le varianti. Chi passa: revisore, periodo chiuso (2025 e 2026: dati già scaricabili, non guardati).

## Cosa si consegna
`scarica.py` (CFTC; cartella a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test del calendario (venerdì → lunedì).
