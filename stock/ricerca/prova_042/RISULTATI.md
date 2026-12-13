# Prova 42: risultati (13 dicembre 2026; 2008-01-02 – 2024-12-31; non è un giudizio di credibilità)

## Riepilogo
Esito secondo l'esame scritto prima: **non promettente**. Nessuna delle 4 varianti passa. La migliore (media, M=100) ha Sharpe 0,75, t robusto 3,40, probabilità con sconto N=32 0,85,
ma batte lo SPY con probabilità 0,74 (soglia 0,80) e ha ancora gli anni negativi 2008, 2018, 2022. **Peggiora la 36 sola** (Sharpe 0,78, t 3,66, batte lo SPY 0,79, stessi tre anni
negativi): il credito non corregge gli anni negativi, e nel 2022 li peggiora (-22,7% contro -10,3%). Tabelle complete: `RISULTATI_AUTO.md`; numeri: `risultati/risultati.json`.

## La prova come è scritta (citata) e scala di tempo
«C(t) = AdjClose HYG(t) / AdjClose IEF(t). voto_C(t) = 1 se C(t) è sopra la media semplice di C sugli ultimi M giorni (t compreso), altrimenti 0; M ∈ {50, 100}. Media: w = (w36 + voto_C)/2.
Prodotto: w = w36 × voto_C. Tempi, costi e contanti come la 36 (vale dal rendimento di t+2; 0,02% per lato; tassa SEC; contanti a zero).» Esame: «N = 32, ogni anno positivo, t robusto ≥ 3,
probabilità di battere lo SPY ≥ 0,80, discesa massima minore di quella dello SPY». Scala di tempo: giorni di borsa, segnale a chiusura t, peso dal rendimento t+2.

## Implementazione (file, commit)
`scarica.py` (HYG), `prova.py` (importa senza modifiche `prova_036/prova.py`, `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`), `test_prova042_motore.py`, `VERIFICA.md`, `controllo_dati.md`,
`varianti.csv`, `RISULTATI_AUTO.md`, `risultati/`. Nessun commit (richiesto): il commit del registro è quello attuale con l'avviso «codice non ancora committato». Le regole (commit ced95b7) non ho potuto
verificarle con `git log` (blocco dell'area sulla storia di git). Il codice della 36 ricalcolato dà Sharpe 0,781, come il suo risultato: nessuna deriva.

## Varianti provate
4 (tutte e sole quelle delle regole), 0 fallite. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_042/varianti.csv`. Accanto, non varianti: la 36 sola e voto_C da solo su SPY (M=50 e 100).

## Risultati
| variante | giorni | annuo comp. | discesa max | Sharpe | t robusto | p sconto N=32 | p batte SPY | anni non positivi | costo bp/giorno |
|---|---|---|---|---|---|---|---|---|---|
| 1 media M=50 | 4280 | 8,0% | -28,9% | 0,69 | 3,13 | 0,78 | 0,65 | 2008, 2018, 2022 | 0,13 |
| 2 media M=100 | 4280 | 8,7% | -30,0% | 0,75 | 3,40 | 0,85 | 0,74 | 2008, 2018, 2022 | 0,10 |
| 3 prodotto M=50 | 4280 | 4,9% | -30,3% | 0,50 | 2,22 | 0,45 | 0,31 | 2014, 2015, 2018, 2022 | 0,19 |
| 4 prodotto M=100 | 4280 | 6,1% | -32,2% | 0,62 | 2,73 | 0,66 | 0,52 | 2008, 2014, 2015, 2018, 2022 | 0,14 |
| accanto: 36 sola | 4280 | 11,1% | -29,7% | 0,78 | 3,66 | 0,89 | 0,79 | 2008, 2018, 2022 | 0,11 |
| accanto: voto_C solo M=50 | 4280 | 4,6% | -39,1% | 0,45 | 1,98 | 0,37 | 0,24 | 2009, 2011, 2014, 2015, 2018, 2022 | 0,16 |
| accanto: voto_C solo M=100 | 4280 | 5,9% | -40,4% | 0,56 | 2,42 | 0,57 | 0,42 | 2008, 2014, 2015, 2018, 2022 | 0,11 |
SPY comprato e tenuto: Sharpe 0,60, 10,6% l'anno, discesa massima -51,9%. (I giorni: il numero esatto è in `risultati.json`, campo `giorni`; la colonna qui è indicativa se differisce.)
Anni chiave (composto netto), 2008 / 2018 / 2022: SPY -36,8 / -4,6 / -18,2; 36 sola -8,1 / -1,1 / -10,3; media M=50 -3,5 / -3,7 / -23,3; media M=100 -7,4 / -1,0 / -22,7; prodotto M=50 +0,4 / -4,2 / -23,1;
prodotto M=100 -6,8 / -2,4 / -22,3. Il credito aiuta solo nel 2008 (M=50), e solo per un po'; nel 2022 (azioni e obbligazioni scendono insieme: HYG/IEF non dà l'allarme) non serve e fa perdere i rialzi.
Correlazione dei voti (2008-2024): voto_C con w36 0,23 (M=50) e 0,25 (M=100); con la maggioranza della 36 0,22; con voto_S della 41 0,35 (soglia 0,95) / 0,34 (1,00) per M=50 e 0,36 / 0,33 per M=100.
Bassa ma non zero: «abbastanza indipendente», meno della promessa «vicina a zero» con il voto della 41.

## Variante migliore e sua sensibilità
Migliore per Sharpe: media M=100 (0,75), non promettente. Vicine: media M=50 0,69; prodotto 0,50 e 0,62. Il passo da 50 a 100 giorni alza lo Sharpe in tutte le coppie (0,69→0,75, 0,50→0,62): nessun picco, ma
nessuna sopra la 36 sola (0,78). Il prodotto è peggio della media: azzera troppi giorni e perde i rialzi (peso medio 0,57-0,59 contro 0,85).
Sconto: l'esito della migliore cambia fra le letture di V (0,85 con 24 Sharpe; 0,81 con i 20 della 34+36; 0,99 con i soli 4); N=100 la porta a 0,71. Non cambia l'esito dell'esame, perché manca il confronto con lo SPY.

## Anomalie e possibili errori di motore o dati
Nessun errore trovato. Note: (1) il codice della prova 41 non esiste ancora: voto_S l'ho costruito dalle sue regole (VIX/VIX3M sotto soglia) e il suo numero va riguardato quando la 41 sarà calcolata. (2) La V dell'sconto
usa 24 Sharpe perché le prove 40 e 41 non hanno ancora risultati (N resta 32). (3) Non ho potuto verificare il commit delle regole con `git log`.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il credito da solo ha Sharpe 0,45-0,56. Se mai, il segnale come uscita su soglia di discesa di HYG/IEF (non media mobile) o il credito sostituito alla 36 invece che sommato: ma si rischia di cercare fino a trovare.

## Domande aperte
1. Le prove 40 e 41, quando saranno calcolate, vogliono la V ufficiale sui loro Sharpe: la 42 va ricalcolata con quella V, o resta com'è? (Per l'esito non cambia nulla: il confronto con lo SPY manca già.)
2. La condizione «discesa massima minore di quella dello SPY» è nelle regole della 42 ma non in quelle della 36: tutte e 4 la passano comunque.
