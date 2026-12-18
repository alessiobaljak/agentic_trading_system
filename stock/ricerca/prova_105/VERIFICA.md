# Prova 105: verifica delle regole (scritta PRIMA di ogni rendimento, 18 dicembre 2026)

Regole: `REGOLE.md` (nessuna modifica in sospeso nel repo, `git status` pulito; la storia di git non si apre: il controllo delle aree la blocca, come nella 88 e 96).
Prima di questo file ho guardato solo date, righe, valori vuoti e valori <= 0: nessun rendimento di strategia calcolato.

## Dati (nessun rendimento)
* FRED scaricato con curl senza intestazione «Mozilla/5.0», dal 1986-01-01 al 2024-12-31, in `dati_fred/` (la cartella chiesta dal brief; le regole dicevano `dati/p105_fred_*.csv`: vale il brief).
  WTI: 10.174 righe dal 2/1/1986 al 31/12/2024, nessun «.», nessuna data doppia, ordinate; un solo prezzo <= 0: 20/4/2020 (mancante). Brent: 9.815 righe dal 20/5/1987 al 31/12/2024, nessun «.», nessun prezzo <= 0.
* `SPY.csv`: 8.038 righe dal 29/1/1993 al 31/12/2024 (colonne `Adj Close, Close, Open`...). Contanti: `contanti_giornalieri` (DTB3). Nessun dato dal 2025.

## Ambiguità e come le ho chiuse (lettura più prudente; nessuna guarda un rendimento)
1. **Giorno del prezzo**: `T0` = ultima riga di SPY del mese; `D` = la riga di SPY precedente a `T0` (giorno di borsa precedente). Prezzo del petrolio a `D` = ultimo valore valido (> 0) con data <= `D`.
2. **«Corrispondente giorno del mese prima»**: la data `D` meno 1 mese di calendario (meno 3 per la V3; se il giorno non esiste si prende l'ultimo del mese), prezzo = ultimo valore valido con data <= quella. Non si usa il calendario di SPY per la data di confronto.
3. **Mesi prima del 1993** (la storia dei ranghi della V5 parte dal 1986, SPY dal 29/1/1993): per i mesi fino a gennaio 1993 `T0` = ultimo giorno lavorativo (lunedì-venerdì) e `D` il lavorativo prima; dal febbraio 1993 il calendario di SPY. Serve solo alla V5; i segnali veri 2015-2024 usano SPY.
4. **Variazione mancante** (Brent prima del 1988): il mese non entra nei ranghi. Nei segnali veri non succede.
5. **Segnali**: 108 (fine dicembre 2015 ... fine novembre 2024); la posizione dell'ultimo vale fino al 31/12/2024; il segnale di fine dicembre 2024 non si fa. Posizione prima del primo segnale: contanti.
6. **V1-V3**: SPY (peso 1) se la variazione è <= 0 (uguale a 0 = SPY), contanti altrimenti. **V4**: peso = 1 − peso V1 (SPY se la variazione > 0). V2: Brent mensile. V3: WTI a 3 mesi.
7. **V5**: rango percentile = (n. valori passati minori + 0,5 × n. uguali) / n, sui 60 segnali mensili **prima** (il mese in corso escluso); prima dei 60 mesi tutta la storia disponibile (mai meno di 12 mesi); peso = 1 − rango, il resto contanti.
8. **Esecuzione**: all'apertura del giorno dopo `T0`: notte (chiusura corretta -> apertura corretta, `Open` × AdjClose/Close) con la posizione vecchia, giorno con la nuova; interessi sulla quota non investita (media dei pesi delle due tappe). Costi: 0,05% + scarto 0,01% sul valore scambiato (|variazione del peso|), solo quando il peso cambia (lettura prudente: sempre a mercato, 0,02% non usato).
9. **Esame**: serie giornaliera sul conto (tipo C0) con `E.esame(x, spy_tenuto, contanti=c)`, 2016-01-04 / 2024-12-31. «Ogni anno positivo» = `anni_non_positivi` vuoto.
10. **Sconto**: la probabilità che decide usa **N = 6** (come scritto; V = Sharpe oltre i contanti delle varianti 1-5 con `v_simmetrica`, giorni = min(efficaci, giorni)). Accanto, senza decidere, N = 8 (6 + vicine 80 e 82) e N = 104 (tutte le prove fino alla 104). Ambiguità: «N = 6; accanto N = 6 + vicine» può anche voler dire che decide N = 8; riporto entrambe e dico se cambiano l'esito.
11. **«V1 e V4 contano tutte e due»**: tutte le varianti 1-5 si giudicano con lo stesso esame; V1 e V4 sono le due candidate dichiarate (la V4 è il contrario). Il controllo (V6) giudica la V1 (95° percentile). Il controllo della V4 lo calcolo solo accanto, con gli stessi sfasamenti, senza decidere.
12. **Controllo (V6)**: la sequenza dei 108 pesi mensili della V1 si sposta in modo circolare di `s` mesi, `s` intero a caso fra 6 e 102, `default_rng(7)`, 1.000 volte; stessi rendimenti, costi ricalcolati, posizione di partenza contanti. Rango e 95° percentile dello Sharpe oltre i contanti; «prob. di battere il controllo» = probabilità con soglia = 95° percentile.
13. **Battere lo SPY**: probabilità con soglia = Sharpe dello SPY tenuto oltre i contanti (AdjClose su AdjClose, senza costi), almeno 0,80.
14. **Accanto, senza giudicare**: SPY sempre tenuto; correlazione giornaliera (oltre i contanti) con lo SPY e con la prova 82 (colonna `V1` di `prova_082/risultati/rendimenti_giornalieri_conto.csv`, solo la serie); anni 2018, 2020, 2022; miscela 50% SPY + 50% V1 (quote fisse ribilanciate ogni giorno, sul conto) contro SPY.
15. **Registro**: `varianti.csv` (6 righe, anche se fallite, in sola aggiunta; copia in `risultati/`), commit = HEAD con nota «codice non ancora committato».
