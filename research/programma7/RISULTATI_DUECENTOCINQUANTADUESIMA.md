# Risultati della prova 252 (AL: le 82 formule senza settori di «101 Formulaic Alphas», scelte ogni mese)

## Riepilogo
**Non promettente.** Il cancello 0 passa (nessuna parentela con G1, F5, funding, inversioni), ma le due varianti perdono dopo i costi in ogni anno: A Sharpe −1,11, composto −65%; B Sharpe −1,46, composto −53%.
Esame in vigore: non promettente (t robusto −2,00 e −2,65, nessun anno positivo). Controllo a caso: la scelta in avanti **non aggiunge niente** al catalogo (percentile 40 per A e 11 per B su 100 giri; serve sopra il 95°).
Regola delle compagne: non passa, con F5 né con G1. Nessun dato dopo il 31 dicembre 2024 letto o stampato (le serie di F5 e G1 sono tagliate appena lette).

## La prova come è scritta e scala di tempo
`research/programma7/DUECENTOCINQUANTADUESIMA.md` (commit e3ac5b7; prima 9cf56e9). Per ogni primo giorno del mese dal 1° luglio 2021: punteggio z di ognuna delle 82 formule sui 180 giorni prima (quinto alto meno quinto basso, pesi uguali, almeno 20 monete),
segno capovolto se z < 0; A = le 10 con |z| più alto, B = tutte con |z| ≥ 2 (almeno 3, altrimenti contanti); segnale composto = media dei ranghi; motore di G1 (quintili con banda 20%/40%, inverso della volatilità a 30 giorni, ogni lato 100%, ordine
limite poi mercato, funding vero, costi confermati). Scala di tempo: decisione ogni giorno alle 00:00 UTC; serie per settimana (lunedì-domenica). Periodo: giorni di decisione dal 1° luglio 2021 al 29 dicembre 2024; **182 settimane intere**, dal lunedì 5 luglio 2021 al 23 dicembre 2024
(la prima settimana parziale, 1-4 luglio, non è nelle serie).

## Implementazione (file, commit)
* Programma della prova: `research/programma7/duecentocinquantaduesima.py` (non committato; `fase1` = formule, scelta mensile, cancello 0; `fase2` = rendimenti, controllo a caso, esame, compagne).
* Traduzione delle 82 formule: **fuori dal repository** (diritti WorldQuant). Il percorso previsto `research/data/alpha101/` mi è bloccato in scrittura da una regola di permesso, quindi il file sta in
  `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/alpha101_codice/alpha101.py`; il programma lo legge dalla variabile `ALPHA101_PERCORSO` (o dal percorso previsto). Impronta sha256 in
  `risultati_duecentocinquantaduesima/cancello0.json` e `risultati.json`. Va spostato dalla sessione principale in `research/data/alpha101/` se si vuole rieseguire.
* Motore: funzioni di `duecentotrentunesima.py` (pesi, conto con ordini limite, quota e correlazione per rango) e di 224/205 (misure, riferimento con Bitcoin), non modificate. Nessun commit.

## Varianti provate
2 varianti (A e B) + controllo a caso (100 giri ciascuna, semi 252+i) + 4 miscele (A e B accanto a F5 e a G1, 200 mescolamenti). Registro: `research/trials/duecentocinquantaduesima.csv`.

## Risultati
Cancello 0 (media dei giorni; A 1.278 giorni con posizioni, B 643):

| | A | B |
|---|---|---|
| quota sullo stesso lato di G1, lunghe / corte | 28,0% / 27,9% | 29,2% / 27,8% |
| quota sullo stesso lato di F5 (lunedì), lunghe / corte | 27,1% / 28,0% | 29,0% / 27,8% |
| Spearman col segnale di G1 / di F5 | −0,01 / −0,01 | +0,00 / 0,00 |
| Spearman con rendimento 1 giorno / 7 giorni | −0,16 / −0,18 | −0,08 / −0,20 |
| giro medio al giorno (un lato = 1) | 0,85 | 0,73 |
| esito | passa (costi da inversione: sì, sopra 0,40) | passa (costi da inversione: sì) |

Sulle stesse 182 settimane:

| | A | B | F5 | G1 |
|---|---|---|---|---|
| composto | −65,2% | −52,9% | +320,5% | +170,8% |
| Sharpe (52 settimane) | −1,11 | −1,46 | 1,72 | 1,22 |
| volatilità annua | 24,4% | 14,1% | 25,9% | 26,0% |
| discesa a fine settimana | −72,1% | −55,6% | −26,9% | −28,8% |
| discesa a fine giorno | −74,3% | −56,2% | – | – |
| 2021 (mezzo anno) / 2022 / 2023 / 2024 | −19 / −15 / −37 / −19% | −15 / −17 / −30 / −4% | +29 / +35 / +32 / +84% | +2 / +33 / +5 / +90% |
| spese e funding l'anno | 26,7% e 1,2% | 12,0% e 1,2% | – | – |
| correlazione con F5 / G1 | +0,06 / 0,00 | +0,03 / −0,03 | | |

Il lordo prima dei costi è circa +0,6% l'anno per A e −7,3% per B: A è uno scambio troppo veloce che i costi (26,7% l'anno) mangiano; B perde anche prima dei costi.
Formule scelte più spesso (numero, volte, volte capovolta): per A 20 (20 mesi su 42, 7 capovolte), 28 (19, 14), 11 (17, 9), 26 (16, 2), 72 (16, 10), 44 (14, 5); per B 28 (7, 6), 47 (6, 3), 39 (5, 0), 20 (5, 0).
Mesi senza posizione: A 0 su 42; B 21 su 42.
Esame in vigore (`asticella.esame`): A t robusto −2,00, 169 settimane efficaci, probabilità che non sia fortuna 0,00; B t robusto −2,65, 169 settimane efficaci, 0,00; regola di prima: stessa conclusione. Controllo a caso: A vero −1,11, mediana dei giri a caso −1,00,
95° percentile −0,16 (percentile del vero 40); B vero −1,46, mediana −0,67, 95° percentile −0,04 (percentile 11). Le formule scelte a caso perdono quanto o meno di quelle scelte in avanti.
Regola delle compagne (80% base + 20% candidata): guadagno di Sharpe −0,32 (A con F5), −0,22 (B con F5), −0,28 (A con G1), −0,20 (B con G1): passano solo i criteri «discesa non più profonda» e «anni negativi non di più» (con F5 anche quello); falliscono Sharpe +0,10, riferimento con Bitcoin, mescolate e caso.

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna: tutte e due perdono. B perde meno in valore assoluto del composto (−53% contro −65%) ma ha lo Sharpe peggiore (−1,46 contro −1,11).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. Il motore a limite è quello di 231, usato senza cambiamenti.
* Delle 82 formule solo circa 47-57 sono «selezionabili» in ogni mese: le altre hanno vuoti nei 180 giorni di addestramento (finestre lunghe, correlazioni su 2-3 giorni con ranghi costanti, formule che divergono per prezzi in zero). Vedi la lettura 4.
* Le formule sui livelli di prezzo (rango dell'alto, dell'apertura) danno ranghi quasi costanti nei giorni: le correlazioni su 3 giorni di quei ranghi sono spesso vuote. È la conseguenza delle regole, non un errore.
* Giro medio molto alto (0,85 e 0,73 per giorno): costi da inversione, già previsti dalle regole.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte. Se si volesse riprovare il catalogo, la variante sensata è con segnali a rotazione lenta (media di 5 giorni del composto) per abbassare il giro, ma il lordo di A è già vicino a zero: non la propongo.

## Domande aperte
Vedi sotto (letture da confermare).

## Chiuso prima del calcolo / letture delle regole che ho dovuto scegliere
1. **Posizione della traduzione**: scritta fuori dal repository, ma in `/tmp/.../scratchpad/alpha101_codice/` (scrittura in `research/data/alpha101/` bloccata).
2. **`rank` fra le monete**: rango percentile medio fra le monete valide dell'universo del giorno di decisione (il giorno dopo il dato); una moneta fuori dall'universo viene classificata come se fosse aggiunta, così le finestre guardano la storia anche prima dell'ingresso (come dicono le regole).
3. **`ts_argmax`, `ts_argmin`**: posizione nella finestra con 1 = il giorno più vecchio. L'articolo non lo dice; capovolgendo il verso cambierebbero le formule 1, 57, 60, 96, 98 (rango invertito).
4. **Formula selezionabile in un mese**: serve il rendimento lungo-corto valido in **tutti** i 180 giorni (almeno 20 monete con segnale ogni giorno); altrimenti non entra nella classifica di quel mese. Le regole non dicevano cosa fare con addestramento incompleto. Il punteggio usa √180 come scritto.
5. **Quinto alto e basso**: rango percentile > 0,8 e ≤ 0,2 fra le monete dell'universo con segnale (come la banda d'ingresso di G1); rendimento = quello del giorno del motore (apertura → apertura dopo).
6. **Finestra di addestramento**: i 180 giorni di decisione dal 2 gennaio 2021 al 30 giugno 2021 per il primo mese (le regole dicono «dal 3 gennaio»: 180 giorni prima del 1° luglio partono dal 2).
7. **Cancello 0**: F5 = stessi pesi di G1 decisi nei lunedì (il segnale è lo stesso, −funding dei 7 giorni); Spearman fatto sui giorni con posizioni; rendimento 1 giorno = chiusura del giorno prima su quella di due giorni prima. Giro = metà della somma dei cambi di peso, con un lato = 1.
8. **Segnale composto**: moneta presente se almeno la metà (arrotondata per eccesso) delle formule scelte è disponibile.
9. **Controllo a caso**: estrazione fra le formule selezionabili quel mese (non fra tutte e 82), con segno a caso; B a caso ne estrae tante quante la procedura vera quel mese (se zero, contanti).
10. **Riferimento con Bitcoin**: per F5 la serie «F5 + 20% Bitcoin» della prova 205 sulle stesse settimane; per G1 `riferimento_g1` (0,05% sullo spostamento).
11. **Delay-0**: le formule 42, 53, 54 usano il dato del giorno prima della decisione (come ogni altra), come deciso.
