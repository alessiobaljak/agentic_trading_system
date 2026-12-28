# Prova 207: società appena uscite dalla procedura fallimentare — risultati (28/12/2026)

### Riepilogo
**Esito: non misurabile.** Il controllo 3 chiede almeno 40 operazioni nella V0: sono **20**. Come scritto nelle regole, **nessun rendimento è stato calcolato** (né versioni, né esame, né 5 condizioni, né rimescolati, né spese a 0,40%, né le voci «Accanto» e «Si riporta»). Il periodo chiuso non è stato toccato.

### La prova come è scritta e scala di tempo
Regole in `REGOLE.md` (pubblicate in 3e7b99b1, comprese le «Precisazioni»). Barre di un giorno, ingresso alla chiusura della seduta n dopo l'8-K, 2016-2024. «Almeno **40 operazioni** nella V0 e almeno 6 anni con una posizione: sotto, «non misurabile», nessun rendimento.»

### Implementazione
`eventi.py`, `scarica.py`, `dati.py`, `controlli.py`, `sensibilita.py`, `chiusura.py`, `test_prova207.py` (4 passati). Letture scelte in `AMBIGUITA.md` (17 punti, tutti scritti prima di ogni rendimento). Dati intermedi in `stock/ricerca/dati/p207/` (13 MB). Nessun salvataggio in git.

### Varianti provate
4 dichiarate, 0 calcolate. Registrate tutte come «non misurabile» in `varianti.csv`.

### Risultati
Nessuna tabella V0-V3 contro SPY: non calcolata.

**Eventi senza simbolo (prima di tutto).** Eventi 106 (16, 13, 6, 15, 16, 15, 4, 7, 14 dal 2016 al 2024, come le regole). Senza simbolo valido **39** (le regole ne stimavano 28: qui non valgono «NONE», «NA» e i simboli di fallimento con la Q). Fine di ciascuno in `senza_simbolo.csv` (letto nei documenti della SEC, in modo sommario). Nessuno risultava quotato in borsa e comprabile all'uscita. Cinque sono andati in borsa più tardi (Chaparral 2018, Diamond Offshore 2022, Nuverra due mesi dopo, Mallinckrodt quattro mesi dopo, Weatherford 2021); uno è la controllata di PG&E, con lo stesso 8-K della capogruppo, già dentro. Anche contando i cinque non si supera la soglia «più di 5»: **nessun evento rientra**.

**Prezzi.** Dei 67 con simbolo, 39 hanno almeno una barra con scambi dopo l'8-K, 28 nessuna.

**Conteggi**

| Versione | Operazioni | Anni con una posizione | Mai scambiata nella finestra | Controvalore sotto 1 milione | Prezzo sotto 5 $ | Dopo il 2024 |
|---|---|---|---|---|---|---|
| **V0** | **20** | 9 | 37 | 7 | 3 | 0 |
| V1 | 21 | 9 | 38 | 5 | 3 | 0 |
| V2 | 20 | 8 | 36 | 6 | 4 | 1 |
| V3 | 20 | 8 | 37 | 7 | 3 | 0 |

(Sono 67 eventi con simbolo per riga.) Ingressi V0 per anno: 2016 2, 2017 6, 2019 1, 2020 4, 2021 6, 2023 1. Con la chiusura del giorno prima invece di quella del giorno d'ingresso nessuna uscirebbe per il prezzo. Elenco in `operazioni_scelte.csv`.

**Il conteggio non dipende dalle mie letture** (`sensibilita.py`): provando per ogni evento tutti i simboli visti nei moduli, tutte e due le letture di Alpaca e anche tenendo le barre a volume zero, le operazioni V0 restano 20. Anche senza i filtri di prezzo e controvalore, gli eventi con una barra il giorno d'ingresso sono al massimo 35: sotto 40.

**Controllo 1 (l'evento è davvero l'uscita, azioni vecchie annullate).** Letti passi dei documenti dei 21 eventi operabili in almeno una versione; lettura mia, non di un revisore.
* Falsi: **HK** 2017 (collocamento privato per un acquisto, l'uscita era del 2016), **AMPY** 2019 (fusione Midstates-Amplify), **GNK** 2016 (collocamento di azioni privilegiate; solo in V1), **PCG** 2020 (uscita vera, ma i vecchi soci tengono le azioni).
* V0: **17 su 20 (8,5 su 10): sotto la soglia di 9 su 10.** Se PG&E si contasse come giusta: 18 su 20, cioè esattamente 9 su 10. Tutti gli operabili: 17 su 21, o 18 su 21.
* In vari casi contati giusti le azioni vecchie sono annullate ma i vecchi soci ricevono una parte delle nuove o diritti d'acquisto (per esempio UPL, GTX, CBL, SGY, DEN). Con una lettura più stretta di «un piano che lascia i soci» i falsi sarebbero di più.

**Controllo 2 (20 eventi a caso, seme 207, fra i 67 con simbolo).** 12 non hanno alcun prezzo in Alpaca, quindi **la soglia di 18 giusti su 20 non è raggiungibile**. Degli 8 con prezzo (VRS, SD, GNK, AMPY, OAS, NE, FTSI, CORZ) il simbolo risulta giusto in 8; il comunicato o il documento confermano simbolo e inizio degli scambi per VRS (Alpaca parte un giorno dopo), SD, AMPY, OAS, CORZ; per GNK, NE e FTSI il primo prezzo non è confrontato con un comunicato. FTSI è una fusione, non un'uscita. Fra i 12 senza prezzo alcuni simboli sono chiaramente quelli vecchi (per esempio UNT, ASCMA, MILL).

**Controllo 3.** **Fallito**: 20 operazioni su 40 richieste (anni con una posizione 9 su 6 richiesti).

**Controllo 4.** Superato: nessuna riga dal 2025, nessun ingresso prima del giorno dopo l'8-K.

**Ricontrollo a mano** (`a_mano.csv`): 5 eventi a caso rifatti dai file grezzi (scelta e motivo di esclusione, non rendimenti): 5 uguali su 5.

**Le altre condizioni, i rimescolati, il guadagno per operazione con l'errore:** non calcolati.

### Variante migliore e sensibilità
Nessuna: non c'è alcun rendimento.

### Anomalie e possibili errori di motore o dati
1. **Alto — barre a volume zero di Alpaca.** La risposta ripete l'ultimo prezzo con volume zero anche per mesi o anni (spesso il residuo delle azioni vecchie). Nei file giornalieri grezzi già in casa (2015-2024): 1.143 file su 5.035 ne hanno, 214.965 barre su 7,7 milioni. Un programma che considera «scambiata» ogni barra presente può comprare o vendere a un prezzo che non esisteva (per esempio `prova_190/prova.py` usa come barra valida ogni chiusura positiva). Non ho corretto né controllato altre prove.
2. **Alto — lettura del simbolo.** Senza indicare la data, Alpaca legge il simbolo «a oggi»: per NE, DYN, MPO, OAS, CHK, SWTF, HTZZ la serie cambia (manca un pezzo, parte più tardi o attacca un'altra società). Per DYN anche la lettura alla data attacca Dyne Therapeutics dopo un lungo tratto a volume zero.
3. Prima di ogni rendimento ho guardato, per la qualità dei dati, i primi prezzi delle serie e i salti oltre il 100%.
4. Il controllo delle aree ha bloccato due comandi leggendo male il testo (i «>=» e un percorso relativo). Ho riscritto con lo strumento di scrittura e percorsi assoluti; niente è stato scritto fuori dalla cartella dell'area.

### Varianti non previste che proporrei (non eseguite)
* Contare le n sedute dal **primo giorno di scambi in borsa** delle azioni nuove invece che dall'8-K (recupererebbe le quotazioni tardive come NE, HTZ, Diamond Offshore). È un'altra idea, quindi una prova nuova; non ho contato quante operazioni darebbe.

### Domande aperte
1. «Nel controllo 1 PG&E (uscita vera, ma i soci tengono le azioni) è un falso? Da questo dipende se il controllo 1 passa (18 su 20) o no (17 su 20). Non cambia l'esito, deciso dal controllo 3.»
2. «Le barre a volume zero di Alpaca e la lettura del simbolo a oggi toccano prove già fatte sui file in casa? Serve un controllo della sessione principale.»

### Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (punti 1-17). Quelle che pesano sul conteggio: fallimento depositato non dopo l'8-K (1), simboli validi (2), sedute 1..n−1 per mediana e tre quarti (5), barre a volume zero (16), lettura del simbolo alla data (17).
