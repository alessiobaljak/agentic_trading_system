# Risultati prova 261: grandi conti contro la folla, Bitcoin ed Ether in acquisto

### Riepilogo
NON PROMETTENTE. Cancello 0 passato solo con la lettura letterale (vedi letture); con la lettura «anni di segnale» si sarebbe fermato (1,81 anni). Variante A: t robusto 0,71, probabilita' 0,04. Variante B: t robusto 1,11, probabilita' 0,06. Entrambe sotto i tenuti sempre (Sharpe 1,21) e sotto il 95% del caso.

### La prova come e' scritta e scala di tempo
Regole: `research/programma7/DUECENTOSESSANTUNESIMA.md` (commit 2e1e3e6; il brief citava d390e76, che non ho trovato). Segnale z a 90 giorni di log T meno log C, A: zT - zC > 0; B: zT > 0 e zC < 0,5. Giornaliera, apertura 00:00 UTC, segnale con dati del giorno prima; esame sulle settimane lunedi'-domenica.

### Implementazione
`research/programma7/duecentosessantunesima.py` (scarico, cancello, varianti). Dati scaricati in `research/data/p7gb/` (fuori da git; i file di p7oi hanno solo la colonna dell'interesse aperto, non i rapporti, quindi li ho riscaricati: 1.127 file ETH, BTC gia' completo). Impronte in `risultati_duecentosessantunesima/impronte_scarico.json`. Commit: vedi registro delle varianti.

### Varianti provate
2 (A, B) piu' il cancello 0 e il riferimento R0 (sempre tenuti, non variante). Registro: `research/trials/duecentosessantunesima.csv`.

### Cancello 0 (copertura)
Giorni validi (T e C, almeno 100 valori su 288): BTC 2021 364, 2022 47, 2023 365, 2024 366 (buco quasi tutto il 2022). ETH 2021 30, 2022 47, 2023 365, 2024 366; 60 di fila dal 14 dicembre 2022. Correlazione zT/zC: BTC 0,07, ETH 0,04 (sotto 0,9: i due rapporti sono davvero diversi). Periodo comune: primo giorno con z valido in entrambe 13 marzo 2023; giorni di acquisto possibili 659 (1,81 anni). ETH ha 2 anni solari interi (2023, 2024) di dati validi.

### Risultati (periodo 14 marzo 2023 - 31 dicembre 2024, 659 giorni)
| | rendimento | discesa | Sharpe 365 | 2023 / 2024 | spese l'anno | quota giorni BTC/ETH |
|---|---|---|---|---|---|---|
| R0 sempre tenuti | +136,4% | -38,6% | 1,21 | +46,2% / +61,6% | 0,07% | 1,00/1,00 |
| A | +41,3% | -40,5% | 0,72 | +27,7% / +10,6% | 3,0% | 0,56/0,55 |
| B | +48,3% | -21,8% | 1,00 | +17,1% / +26,6% | 3,0% | 0,40/0,31 |
Costo medio per giro 0,06% (0,05% a mercato + 0,01% scarto).
Esame in vigore (settimane): A non promettente, t 0,71, prob. 0,04, 77 settimane efficaci, ogni anno positivo si'. B non promettente, t 1,11, prob. 0,06, 86 settimane efficaci, ogni anno positivo si'.
Contro il caso (1.000 mescolamenti, stessi giorni per moneta): A percentile Sharpe 0,54 (95%: 1,33), B 0,84 (95%: 1,34). Rendimento: A percentile 0,56, B 0,84.
F5 (38 settimane in cui perde, media -2,54%): correlazione A -0,15, B -0,06; rendimento medio di A in quelle settimane +1,21%, di B +0,76% (positivo). Giorni in posizione nei mesi di rialzo di Bitcoin: A 74%, B 74% (tutti i giorni: 67%).

### Variante migliore e sensibilita'
B (Sharpe 1,00) ma non promettente; nessuna variante vicina provata (non previste).

### Anomalie e possibili errori
BTC metrics quasi tutto vuoto nel 2022 (47 giorni validi). Nessun errore di motore visto. Costo alto per i cambi frequenti di posizione (3% l'anno).

### Varianti non previste che proporrei
Nessuna.

### Domande aperte e letture scelte
1. Cancello 0: «giorni validi meno di 2 anni interi»: letto come giorni con T e C validi (ETH: 2023 e 2024 interi = passa). Se si legge come giorni di segnale dopo i 90 di avvio: 1,81 anni, si fermava. Ho eseguito e lo segnalo; l'esito e' comunque negativo.
2. Periodo comune alle due monete (dal primo giorno con z valido in entrambe), non BTC da solo prima.
3. Valore del giorno richiede almeno 100 valori su 288 sia per T sia per C.
4. Segnale del giorno d = z del giorno d-1 (mediana delle 24 ore di d-1).
5. «Giorni in cui F5 perde» letto come settimane (F5 di controllo parita' e' solo settimanale).
6. Mescolamento: per ogni moneta separata, stesso numero di giorni in posizione, a caso.
7. «Mesi di rialzo»: mese di calendario con Bitcoin chiuso sopra l'apertura.
8. Peso 50% per moneta, funding pagato dal lungo, ultimo giorno chiuso, come la prova 219.
