# Prova 076: i depositi alla banca centrale svizzera come spia dei suoi acquisti

Scritta il 2 gennaio 2027, prima di ogni calcolo sui prezzi. Nessun rendimento guardato: dei dati si sono solo contate le settimane con segnale fino al 31/12/2024.

## Perché dovrebbe funzionare
La banca centrale svizzera, quando il franco sale troppo, compra valuta estera pagando in franchi: quei franchi finiscono sui conti che le banche tengono presso di lei ("depositi a vista"). Il totale esce ogni lunedì per la settimana prima. Chi paga: la banca centrale, che compra senza cercare un guadagno e tiene il franco più basso di dove andrebbe. Se la pressione che l'ha costretta a comprare dura, chi compra franchi subito dopo lo prende a un prezzo tenuto basso.

Il verso contrario (l'intervento funziona e il franco scende) è possibile: la prova serve a deciderlo. Il verso qui è fissato e non si rovescia.

Fonti: Banca nazionale svizzera, portale dati, cubo `snbgwdchfsgw`; P. Kugler, documento di lavoro 2020/04 (https://www.econstor.eu/bitstream/10419/240413/1/2020-04.pdf), che usa la variazione settimanale dei depositi come misura degli interventi (i suoi risultati non sono stati letti); FXMacroData, «Sight Deposits and CHF Intervention Signals». **Nessuna fonte ha provato questa regola di scambio**: è un'idea nostra con un dato mai usato.

## Dati
* `https://data.snb.ch/api/cube/snbgwdchfsgw/data/csv/en?fromDate=2015-01-01&toDate=2024-12-31`, gratis, senza registrazione (controllato il 2 gennaio 2027). Separatore `;`, tre righe di testa, colonne Date, D0, Value. Si usa solo `D0 = TG` (totale), in milioni di franchi, una riga con valore per ogni venerdì: 470 venerdì nel 2016-2024.
* Si salva in `forex/ricerca/dati/p076/`.
* Prezzi e spese: `forex/ricerca/dati.py`, `spese.py`.

### Controllo dei dati (prima di ogni rendimento; se fallisce ci si ferma)
1. Ogni venerdì dal 25/12/2015 al 27/12/2024 ha un valore `TG`.
2. Questi otto valori, pubblicati allora dalle agenzie, coincidono con il file entro 0,15 miliardi: 10/09/2021 714,8; 03/09/2021 714,9; 03/12/2021 720,3; 25/02/2022 725,2; 23/09/2022 747,1; 16/09/2022 754,5; 13/01/2023 536,2; 21/06/2024 451,8.

## Segnale
* `D(v) = TG(v) − TG(v−7 giorni)`, dove `v` è un venerdì, in miliardi di franchi.
* Il dato di `v` esce il lunedì dopo (il martedì se il lunedì è festa in Svizzera). Per non dipendere dal calendario si entra sempre il **martedì `v+4` alle 13:00 di Londra** (ora legale di Londra compresa).
* Segnale acceso se `D(v) ≥ soglia`. Quando i depositi scendono non si fa niente (dopo il 2022 le discese vengono anche da operazioni interne per assorbire liquidità).
* Conta dei casi con soglia 2: 78 settimane nel 2016-2024 (2016: 9, 2017: 10, 2018: 0, 2019: 3, 2020: 20, 2021: 3, 2022-2024: 33). Con soglia 1: 138.

## Cosa si scambia
* **Gruppo deciso prima: EURCHF e USDCHF, tutte e due vendute** (cioè si compra il franco), 1,5 volte il conto ciascuna: 3 volte in tutto, tutte sul franco (una sola scommessa).
* Si tiene fino al martedì dopo alle 13:00 di Londra. Se anche quella settimana il segnale è acceso, la posizione resta aperta senza chiudere e ricomprare e senza ribilanciare; altrimenti si chiude. La quota si calcola sul conto al momento dell'apertura.
* Nessuna protezione e nessun obiettivo.
* Entrata solo se c'è un prezzo entro 5 minuti dalle 13:00, per ogni coppia da sola; se manca, quella coppia salta la settimana. In uscita si usa il primo prezzo dopo, contando le notti in più.
* Una posizione ancora aperta il 31/12/2024 si chiude all'ultimo prezzo.
* Il primo segnale utile è `v = 25/12/2015`, se la sua entrata cade nel 2016.

## Spese
Differenza fra acquisto e vendita con `spese.differenza` all'ora in cui si compra (qui chi vende la coppia ricompra all'uscita), scarto `spese.scarto` su ogni ordine, commissione già dentro, interessi `spese.notte` per ogni notte (il mercoledì tripla). Nessuna ora con la spesa per 3 alle 13:00 di Londra; se una riunione di banca centrale in `banche_centrali.csv` cade entro 5 minuti, per 3.

## Versioni (tre)
* **A (fissata)**: soglia 2 miliardi, 2016-2024.
* **B**: soglia 1 miliardo.
* **C**: come A, ma il segnale vale solo fino a `v = 16/09/2022` compreso (dal 22/09/2022 la banca ha annunciato operazioni che muovono i depositi senza essere acquisti di valuta); dopo, fermi.

## Altre letture (informano, non sono versioni)
Ogni coppia col franco da sola, quota 1 volta il conto, comprando il franco: EURCHF, USDCHF, GBPCHF, AUDCHF, CADCHF, NZDCHF (vendute) e CHFJPY (comprata). Una coppia da sola passa solo contando nella probabilità tutte le sette. Le altre 41 coppie non si calcolano: il motivo riguarda solo il franco. Riportare anche la media del movimento lordo nella settimana dopo un segnale, senza leva.

## Esame
Quello del forex: guadagno netto positivo dopo tutte le spese, nessun anno del 2016-2024 in perdita (un anno senza operazioni vale zero, non è in perdita), t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni. Accanto: mesi in guadagno su 100, giorni peggiori (7/10/2016, 3/01/2019, 5/08/2024), conto con differenza doppia. Il 15/01/2015 è fuori dal periodo: scrivere solo che a 3 volte il conto, dalla parte del franco comprato, quel giorno sarebbe stato un guadagno, e che il movimento contrario della stessa misura azzererebbe il conto.

## 2025-2026 (solo se passa)
Stesso codice, versione A. Passa se: almeno 5 settimane con segnale, guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte. Con meno di 5 settimane: non passa.

## Cosa la farebbe fallire
Movimento lordo dopo il segnale vicino a zero o contrario; guadagno concentrato in un anno o in poche settimane; interessi che si mangiano il movimento (dal 2023 comprare franchi contro dollaro o euro costa circa 2-4 punti l'anno).

## Conto a mente
Circa 9 settimane in posizione l'anno. Movimento medio ipotizzato (nostro, non di uno studio): 0,10% a settimana a favore; per 3 di quota = circa 2,7% l'anno. Spese: differenza media alle 13:00 di martedì 0,017% a giro, al più 9 giri per 3 = circa 0,4%; interessi contrari circa 0,04% a settimana per 3 = circa 1%. Resta circa 1% l'anno. **Come può chiudere in guadagno ogni anno**: solo se negli anni con segnale il franco sale quasi sempre nella settimana dopo un acquisto; gli anni senza segnale restano a zero. Probabilità di passare: circa 0,03.

## Chiarimento della sessione principale (2 gennaio 2027, 11:16 UTC, prima di ogni prezzo)
L'anno senza operazioni: `esame.py` conta in perdita un anno che non chiude sopra zero, quindi anche un anno fermo. La scritta dell'esame resta quella del programma; accanto si scrive quali anni sono fermi e non in perdita, e se sono l'unico motivo del «no».
