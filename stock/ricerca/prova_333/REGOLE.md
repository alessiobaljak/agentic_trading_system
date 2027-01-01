# Prova 333: il richiamo dei titoli prestati prima della data di registrazione dell'assemblea

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento dell'idea è stato guardato. **In coda dopo la 332**: stesso tipo di forza, prova sui prezzi più debole e
scarico molto più lungo.

## Perché dovrebbe funzionare
Vota in assemblea chi ha le azioni alla data di registrazione. Chi le ha prestate deve richiamarle prima, se vuole votare: l'offerta di titoli in prestito cala nelle settimane precedenti e il prestito
rincara, soprattutto dove è già molto usato. Chi è venduto allo scoperto e perde il prestito deve ricomprare. Fonti: R. Aggarwal, P. Saffi, J. Sturgess, «The role of institutional investors in voting:
evidence from the securities lending market», Journal of Finance 70, 2015 (l'offerta scende da circa 15 giorni prima e torna subito dopo); P. Christoffersen, C. Geczy, D. Musto, A. Reed, «Vote trading and
information aggregation», Journal of Finance 62, 2007. **Questi studi misurano il prestito, non il prezzo**: l'effetto sul prezzo è un ragionamento nostro, appoggiato a Blocher, Reed e Van Wesep (2013),
che lo trova per lo stesso tipo di taglio dell'offerta attorno alle cedole.

Parenti nel registro (solo nomi): 327 (prima dell'assemblea, società andate male), 280 e 281 (mancate consegne), 332 (richiamo per la cedola). Domanda diversa: **titoli difficili da prestare, comprati prima
della data di registrazione del voto, prevista dall'anno prima**.

## Dati
* Data di registrazione: dal modulo `DEF 14A` della SEC (testo «record date»), scaricato al massimo a 1 richiesta ogni 2 secondi. Circa 25.000 documenti: molte ore.
* Mancate consegne SEC (due file al mese, controllato il 1° gennaio 2027), `barre_tutte.parquet`, `legame_tutte.parquet`, `correggi()`.
* **Primo passo del ricercatore, senza rendimenti**: su 300 moduli presi a caso la data si deve leggere in almeno l'85%, e la data prevista (sotto) deve cadere entro 5 giorni da quella vera in almeno il 70%
  dei casi. Altrimenti si ferma.

## Universo
Azioni ordinarie americane in `barre_tutte`, prezzo non corretto almeno 5 $, mediana a 20 sedute dei dollari scambiati almeno 1 milione. Fuori fondi, società estere, titoli di prova.

## Segnale
* Data prevista D = data di registrazione dell'assemblea annuale dell'anno prima **più 364 giorni**, presa da un modulo già depositato. La data vera dell'anno in corso non si usa mai per decidere.
* Difficoltà = media dei saldi di mancate consegne dell'ultimo file pubblicato (seconda metà del mese: dal 16 del mese dopo; prima metà: dal primo del mese dopo) divisa per le azioni scambiate al giorno
  (media 20 sedute). Entra il titolo nel 10% più alto dell'universo, con valore sopra zero, misurata alla chiusura del giorno prima dell'entrata.

## Entrata, uscita, quote, spese
Comprato all'asta di chiusura 10 sedute prima di D, venduto alla chiusura di D-2 sedute. 10 posti da 9,5%, prima la difficoltà più alta, una posizione per società. IWM venduto per lo stesso valore,
riportato ogni chiusura; resto in contanti con interessi. Spese: 0,05% per lato sui titoli, 0,02% su IWM, 0,0043 $ per azione per lato, tasse SEC e FINRA, prestito IWM 3%, margine di `README.md`.
Conto 10.000 $.

## Versioni (3, la prima è fissata)
1. **V1 (fissata)**: da D-10 a D-2, primo 10%.
2. V2: da D-15 a D-2.
3. V3: da D-10 a D-2, primo 20%.

Controllo informativo: la stessa V1 sulla metà con meno mancate consegne (deve stare vicino a zero).

## Il conto a mente
Stima, non contata: circa 3.000 società l'anno, il 10% più tirato = 250-350 casi, 8 sedute l'uno, circa 10 posti nei mesi pieni (le date si ammassano fra febbraio e aprile: molti casi restano fuori).
200 casi presi × 9,5% × 0,7% netto = circa 13 punti più gli interessi: arriva appena allo SPY, e solo con un effetto grande. Con 0,3% netto non ci arriva. Guadagni ammassati in primavera.
**Anni in cui la borsa scende**: coperta con l'IWM.

## Lettura, scritta prima
1. V1 sul 2016-2024: più dello SPY degli stessi giorni con discesa non peggiore; le due probabilità almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
2. segnale rimescolato: 100 giri con le date previste spostate a caso di almeno 60 sedute, stessi titoli e stesso filtro: il criterio passa al massimo in 5.

**Esame intero, obbligatorio** (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi), t robusto almeno 3, probabilità almeno 0,80. Per avere il 2016 servono i moduli del 2015.

**2025-2026** (solo se passa e il revisore dice PASS): stesso codice; più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la farebbe fallire
Il taglio dell'offerta c'è ma non muove il prezzo; le date previste sbagliano di troppo; i prestatori non richiamano per le assemblee di routine; i titoli tirati scendono più dell'IWM.
