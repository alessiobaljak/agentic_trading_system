# Prova 103: verifica delle regole (scritta PRIMA di ogni rendimento, 18 dicembre 2026)

Regole: `REGOLE.md` (la storia di git non si apre: il controllo delle aree la blocca; non ho potuto leggere il commit delle regole).
Prima di questo file ho guardato solo date, righe e ultimo valore dei dati scaricati: nessun rendimento calcolato.

## Dati
* FRED T10Y3M, DGS30, DGS2, DGS10 scaricati con curl senza intestazione «Mozilla/5.0», fino al 31/12/2024, in `dati_fred/p103_fred_*.csv` (la cartella `dati/` delle regole è fuori dal mio perimetro: l'ho messa dentro la prova; DGS10 scaricato ma non usato da nessuna variante).
* TLT `p61_yahoo_TLT.csv` (dal 2007), IEF `p28_yahoo_IEF.csv` (dal 2002), SPY `SPY.csv`, contanti `contanti_giornalieri` (DTB3). Tutto passa da `vault.controlla_serie/taglia`.

## Ambiguità e come le ho chiuse (lettura più prudente)
1. **Calendario**: le righe di `SPY.csv`. Ogni serie FRED si riporta al calendario con l'ultimo valore pubblicato fino a quel giorno (vuoti dei giorni festivi riempiti in avanti).
2. **Segnale**: `T0` = ultimo giorno di borsa del mese (da dicembre 2015 a novembre 2024; il segnale di dicembre 2024 vale per il 2025: fuori). La pendenza usata è quella della riga `T0-1` (giorno di borsa precedente). La soglia è la mediana delle pendenze delle righe `T0-1000 … T0-1` (1.000 righe, `T0` escluso, la riga `T0-1` compresa perché è «prima» di `T0`).
3. **«Sopra la mediana»** = strettamente maggiore. Uguale = non sopra: contanti per la V1, V2, V3; per la V4 (contrario esatto) uguale = strumento. Peso V4 = 1 − peso V1.
4. **V3**: pendenza = DGS30 − DGS2, soglia mediana mobile della stessa pendenza, stessa finestra.
5. **V5**: peso = quota delle 1.000 pendenze della finestra (righe `T0-1000 … T0-1`) minori o uguali alla pendenza di `T0-1` (da 0 a 1, compreso se stessa); il resto contanti. Il peso cambia ogni mese: costi sul valore scambiato.
6. **Posizione iniziale**: contanti. Il primo segnale è del 31/12/2015 (ordine all'apertura del 4/1/2016); i 1.000 giorni di storia vengono dal calendario prima del 2016. Periodo di prova 2016-01-04 / 2024-12-31.
7. **Esecuzione e conto**: come la 96: notte (chiusura corretta di ieri → apertura corretta, apertura corretta = Open × AdjClose/Close) con la posizione vecchia, giorno (apertura → chiusura) con la nuova; contanti sulla quota non investita (media delle due tappe). Serie tipo C0, `E.esame(x, SPY, contanti=c)`.
8. **Costi**: commissione 0,05% (a mercato, lettura prudente) + scarto 0,02% su TLT e IEF, per lato, su |variazione del peso|, solo quando cambia. Niente tassa SEC (non scritta).
9. **V6 (controllo a caso)**: sequenza giornaliera dei pesi della V1 sfasata in modo circolare di `s` giorni, `s` a caso fra 126 giorni di borsa (6 mesi) e (giorni − 126), `default_rng(7)`, 1.000 volte; costi ricalcolati. Si confronta lo Sharpe oltre i contanti della V1 con il 95° percentile.
10. **Sconto**: N = 10 (6 + 4 famiglie vicine: 28, 61, 88, 95); accanto N = 6 e N = 102 (tutte le prove fino alla 102). V = Sharpe oltre i contanti delle varianti 1-5 (con `v_simmetrica`), giorni = min(giorni efficaci, giorni). Sia V1 che V4 entrano nel conto di V e di N (sono due delle 6).
11. **Giudizio**: una variante passa se: oltre i contanti positivo, nessun anno non positivo, t robusto ≥ 3, prob. con N=10 ≥ 0,80, prob. di battere lo SPY ≥ 0,80, e (solo V1) Sharpe sopra il 95° percentile del controllo. Si giudicano le varianti 1-5 (e la V4 vale come variante a sé; la V6 non si giudica).
12. **Accanto, senza giudicare**: TLT e IEF sempre tenuti (AdjClose, senza costi), correlazione giornaliera (oltre i contanti) con SPY, con la V3 della 88 e con la V4 della 96 (le due migliori delle promosse indicate; solo le serie `rendimenti_giornalieri.csv`), miscela 50% SPY + 50% V1 e 50% SPY + 50% V4 (ribilanciata ogni giorno, senza costi aggiuntivi), 2018, 2020, 2022.
13. **Registro**: `varianti.csv` (6 righe, anche se fallite, solo aggiunta; copia in `risultati/`).
