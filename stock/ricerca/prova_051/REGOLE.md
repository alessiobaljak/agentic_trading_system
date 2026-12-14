# Prova 51: il volume delle vendite allo scoperto di ogni giorno (FINRA), azioni contro azioni (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (dato nuovo)
Ogni sera la FINRA pubblica, per ogni azione americana, quanto del volume del giorno è stato venduto allo scoperto (file «Reg SHO daily short sale volume»):
campi `ShortVolume`, `ShortExemptVolume`, `TotalVolume`. Cercato nel registro e in `PROPOSTE_SCOUT.md` («FINRA», «short», «ShortVolume», «Boehmer», «Diether»): la prova 22
(famiglia E) ha usato solo l'**interesse corto quindicinale** (`shrtAAAAMMGG.csv`, giorni di copertura); il volume corto **di ogni giorno** non è mai stato usato.
Sono due dati diversi: il primo è una fotografia ogni 15 giorni delle posizioni aperte, il secondo è il flusso giornaliero di chi vende allo scoperto.
Studi: Boehmer, Jones e Zhang 2008, «Which Shorts Are Informed?» (Journal of Finance 63: le azioni con molte vendite allo scoperto rendono meno nelle settimane dopo);
Diether, Lee e Werner 2009, «Short-Sale Strategies and Return Predictability» (Review of Financial Studies 22: vendere allo scoperto in eccesso predice rendimenti bassi);
Engelberg, Reed e Ringgenberg 2012, «How Are Shorts Informed?» (Journal of Financial Economics 105: parte del segnale viene dalle notizie, la parte dal volume
dura qualche giorno). **Avvertenze scritte**: gli studi sono su dati 2000-2008; dopo la pubblicazione il segnale è stato mangiato in parte (Comerton-Forde e Putniņš 2008
e altri); il volume corto include i venditori che fanno da intermediari (non sono tutti scommesse ribassiste). Per questo la prova usa solo il 2018-2024.
Chi perde dall'altra parte: chi compra proprio le azioni che i venditori informati scaricano (compratori che non conoscono la notizia).
**Guadagna anche quando la borsa scende**: la strategia è comprata e venduta in pari (varianti «pari»: beta vicino a zero) o con il lato corto contro lo SPY.

## Dato (scarico di prova riuscito il 14 dicembre 2026, senza calcolare nulla)
* Indirizzo: `https://cdn.finra.org/equity/regsho/daily/CNMSshvolAAAAMMGG.txt` (un file per giorno di borsa, testo con barre verticali, circa 250-350 KB).
  Provati: 2018-08-02, 2018-08-03, 2018-08-06, 2018-11-02, 2019-01-02, 2020-01-02, 2021-01-04, 2024-12-31 → risposta 200, campi `Date|Symbol|ShortVolume|ShortExemptVolume|TotalVolume|Market`.
  **Prima del 1° agosto 2018 non c'è**: 2018-07-31, 2018-07-05, 2018-06-05, 2018-06-01, 2018-04-02, 2018-01-02, 2017-01-03, 2016-01-04 rispondono 403 (AccessDenied).
  Il primo file valido trovato è del **1° agosto 2018** (verificato 2018-08-01 con la sequenza dei giorni vicini; il primo giorno si conferma al primo scarico).
* Periodo: **1° agosto 2018 - 31 dicembre 2024** (circa 1.610 giorni di borsa). Nessun file oltre il 31 dicembre 2024 (`vault.taglia`).
  Anno 2018 solo da agosto (5 mesi): lo si scrive in ogni tabella.
* Calendario dei giorni: i giorni di `stock/ricerca/dati/SPY.csv` dal 2018-08-01. Un giorno di borsa con 403 si riprova 3 volte (pause di 5 secondi); se resta 403 il giorno è
  «mancante»; se i giorni mancanti sono più del 3% la prova non si giudica e lo si scrive. Una pausa di mezzo secondo fra i file; intestazione del programma con un recapito
  generico, non quello del proprietario.
* Si tengono solo le righe dei simboli dell'universo (sotto), salvate compresse in `stock/ricerca/dati/p51_finra/` (non si legge l'intero file due volte).
* Prezzi e universo: come la prova 18 (`dati_comuni.universo_mensile(500)`, `giornalieri_universo(500)`, prezzo non aggiustato almeno 5 dollari, fuori i fondi).
  Si stampa la quota di azioni-giorno dell'universo trovate nel file FINRA (se sotto il 90% lo si scrive in cima ai risultati).

## Segnale (tutti con solo dati fino alla sera di t)
Quota corta del giorno: `Q(s,t) = ShortVolume / TotalVolume`, solo se `TotalVolume` almeno 10.000 azioni (sotto, il giorno di quella azione non conta).
Tre punteggi (servono almeno l'80% dei giorni della finestra, sennò l'azione non ha punteggio):
* **A**: media di Q negli ultimi 5 giorni (t-4..t) meno la media di Q dei 60 giorni prima (t-64..t-5).
* **B**: Q(t) meno la media di Q dei 60 giorni (t-60..t-1).
* **C**: media di Q negli ultimi 20 giorni (t-19..t) meno la media di Q dei 120 giorni prima (t-139..t-20).
Ogni giorno si ordinano le azioni con punteggio (servono almeno 100, sennò quel giorno non si apre niente). **Alto** = 10% con il punteggio più alto (più vendite allo scoperto del solito),
**basso** = 10% con il punteggio più basso.

## Esecuzione
Il file di t esce la sera di t: l'ordine va all'**asta di chiusura di t+1** (un giorno di ritardo), si tiene H giorni di borsa e si esce all'asta di chiusura di t+1+H.
Portafogli sovrapposti: ogni giorno si apre 1/H del portafoglio (come la prova 18). Pesi uguali dentro ogni lato.
* «pari»: **lato lungo = basso, lato corto = alto**; rendimento del giorno = media(lungo) − media(corto) (un dollaro per lato).
* «spy»: lato lungo = SPY, lato corto = alto; rendimento = SPY − media(corto).
* «contrario»: lato lungo = alto, lato corto = basso (controllo dell'ipotesi: se il segno degli studi fosse invertito).
Costi: 0,05% per lato sulle azioni, 0,01% sullo SPY, tassa SEC 0,00206% sulle vendite, prestito 3% l'anno sulla parte corta (come le prove 18-22). Controllo accanto, non
ufficiale: prestito 6% e 10% (le azioni molto vendute allo scoperto costano di più da prendere in prestito: dichiarato che il 3% è ottimista per il lato «alto»).

## Varianti (14, tutte e sole queste)
| n | segnale | tenuta H | forma |
|---|---|---|---|
| 1 | A | 5 | pari |
| 2 | A | 10 | pari |
| 3 | A | 5 | spy |
| 4 | A | 10 | spy |
| 5 | B | 5 | pari |
| 6 | B | 10 | pari |
| 7 | B | 5 | spy |
| 8 | B | 10 | spy |
| 9 | C | 5 | pari |
| 10 | C | 10 | pari |
| 11 | C | 5 | spy |
| 12 | C | 10 | spy |
| 13 | A | 5 | contrario |
| 14 | A | 10 | contrario |
Perché 14: tre modi di misurare l'eccesso (veloce, di un giorno, lento), due tenute (la durata del segnale negli studi è di qualche giorno), due modi di coprire; il contrario solo
per A (il più vicino agli studi). Nessun'altra variante, nessuna soglia cambiata dopo aver visto i numeri.

## L'esame (agosto 2018 - dicembre 2024)
`ricerca/prova_001/esame.py` sui rendimenti giornalieri netti: Sharpe netto, t robusto da 3, probabilità che non sia fortuna almeno 0,80 con sconto **N = 14** (famiglia nuova),
ogni anno solare positivo (2018 da agosto, 2019-2024), batte lo SPY con probabilità almeno 0,80 oppure, per le varianti «pari» e «contrario», guadagno per unità di rischio
sopra lo SPY e t da 3 sul rendimento in eccesso su beta. Accanto, senza giudicare: beta sullo SPY, rendimento nei 20 giorni peggiori dello SPY, numero di cambi, costo
al giorno, correlazione fra le varianti, correlazione con le candidate delle prove 18-22, rendimento senza costi, prestito 6% e 10%. Chi passa: revisore, poi periodo chiuso
(2025-2026: file già scaricabili, non guardati).

## Cosa si consegna
`scarica.py` (FINRA; cartella a parte), `prova.py`, `RISULTATI.md`, `varianti.csv` (14 righe, colonne come la prova 49), test (calendario dei giorni, ritardo di un giorno, 403 contati).
