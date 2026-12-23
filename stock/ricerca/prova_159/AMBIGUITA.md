# Prova 159: letture delle regole, chiuse il 23 dicembre 2026 prima di qualunque rendimento

## Procedura
1. Salvataggio delle regole: `git log` è bloccato per l'area (errore ricorrente 8); ci si affida al salvataggio 274a529 indicato nel compito, non verificato qui.

## Eventi e lista
2. Dividendi: `dati/p15_dividendi_alpaca.csv.gz`; regolari = `special` falso, `foreign` falso, `rate` > 0; righe identiche una volta, tassi diversi con lo stesso stacco sommati (come la 87).
3. P = primo giorno di borsa (righe di SPY) >= `process_date`. Un evento per simbolo e P; basta che uno degli stacchi pagati in P abbia lo stacco (primo giorno di borsa >= `ex_date`) almeno 2 giorni di borsa prima di P.
4. Universo del mese di P (`universo_mensile(500)`), lista calcolata alla chiusura dell'ultimo giorno di borsa di M-1, D.
5. Rendimento: stacchi con `ex_date` in (D-365 giorni, D]. Riportati con i frazionamenti come nella 87: F = chiusura `p20_split` / chiusura `p20_raw`; somma(rate x F allo stacco) / (grezzo(D) x F(D)). Prezzo grezzo = ultima chiusura nota nel mese M-1.
6. Quinto più alto = i primi ceil(n/5) per rendimento (parità: simbolo); n = titoli dell'universo con almeno uno stacco e rendimento calcolabile. V2: primi ceil(n/2). GOOG e simili restano distinti.
7. Periodo: eventi con P fra 1/4/2020 e 31/12/2024; serie dei rendimenti sugli stessi giorni (il rendimento del 1/4 parte dalla chiusura del 31/3). Uscite oltre il 31/12/2024 (V3, V4, controlli): chiuse all'ultimo giorno; nei controlli spostati le finestre che cadono fuori si scartano.

## Conto
8. Titoli: chiusure Alpaca «all»; SPY: `Adj Close` di `dati/SPY.csv` (Yahoo), come la 87. Manca la chiusura in P-1 (il giorno prima dell'entrata): evento saltato. Manca dopo: ultimo prezzo noto.
9. Peso per posizione = min(10%, 100%/posizioni aperte), corti compresi (V4); con più giorni aperti (V3, V4) i pesi si riportano alla parte uguale a ogni chiusura, pagando il costo della differenza; la deriva del prezzo dentro la finestra si trascura.
10. SPY = 100% - titoli lunghi + titoli corti, mai sotto zero; oltre 100% di titoli (V5) è debito.
11. Costi: per ogni variazione di peso di una posizione si pagano titolo (0,05%), SPY (0,02%) e una tassa SEC (0,00206%, in ogni scambio c'è una vendita). Gli scambi di SPY dello stesso giorno NON si compensano (lettura letterale, evento per evento); la versione compensata si riporta accanto, senza giudicarla. Nessun costo sull'acquisto iniziale dello SPY, né per la strategia né per il confronto.
12. V4: alla chiusura di P si vende il lungo e si apre il corto (due scambi), fino a P+5; SPY 100% + corto. Solo titoli oggi `vendibile_scoperto` e `facile_prestito`; per gli altri resta il solo lungo. Prestito 2% l'anno su 360, giorni di calendario.
13. V5: 20% per posizione, tetto 200%; 6,75%/360 sul (titoli - 100%), giorni di calendario fra il regolamento dell'entrata e quello dell'uscita (T+1).
14. C1: V1 con la finestra P+9 -> P+10. C3: finestre spostate di -1, +1, +2 giorni di borsa.
15. (1) «rende più dello SPY» = rendimento composto del conto netto sopra quello dello SPY sugli stessi giorni. (2) discesa peggiore del conto <= quella dello SPY + 1e-9. (3) «guadagno sopra lo SPY» = composto annuo meno composto annuo dello SPY, V1 > C1.
16. C2: ogni evento della lista di V1 spostato di k uniforme in [-20,-3] o [3,20] (seme 159), prezzi e tetto ricalcolati; la «lettura intera» di ogni estrazione usa il suo C1 (la stessa estrazione spostata di altri 10 giorni). Accanto, anche contro il C1 vero. Percentile di V1 = quota delle estrazioni con guadagno sopra lo SPY minore di V1.
17. C4: società con un S-3D o S-3DPOS depositato negli ultimi 4 anni prima di P (elenco dei depositi di data.sec.gov); eventi senza CIK certo fuori dai due gruppi.

## Passo 0
18. Estrazione: per anno, eventi V1 in ordine a caso (seme 159); i primi 30 per anno, al massimo 2 per simbolo in tutto il campione. Se i trovati sono meno di 100 si continua lo stesso ordine fino a 50 per anno.
19. CIK: simbolo di allora nei moduli 3/4/5 della SEC (+/- 270 giorni, dati della prova 151), poi `company_tickers`; nomi confrontati a mano con l'elenco di Alpaca; dubbio = non trovato.
20. Ricerca: testo intero di EDGAR (`efts.sec.gov`), parole «dividend», «dividends», «distribution», «distributions», «payable» (l'indice non unisce singolare e plurale), per CIK, moduli 8-K e allegati, depositati fra P-100 giorni di calendario e il giorno di borsa P-2 compreso. Nessuna altra fonte. Si leggono al massimo i 40 documenti più recenti. Le parole sono state completate dopo una prima passata di 17 casi (rifatti da capo), prima di qualunque rendimento.
21. «Trovato» = almeno un documento di quelli con una data di pagamento di un dividendo entro 30 giorni di calendario da P (le date dei trimestri prima non contano). «Coincide» = una di quelle date è `process_date`, oppure cade in un giorno senza borsa e `process_date` è il giorno di borsa dopo.
22. Vale solo la data di un dividendo sulle azioni ordinarie: «dividend»/«distribution» vicino, non interessi, obbligazioni o privilegiate (regola del lettore ristretta dopo 56 casi, senza usare la data di Alpaca; tutti rifatti da capo, prima di qualunque rendimento). Le date le legge un programma; ogni caso non coincidente o non trovato si rilegge a mano; le correzioni a mano stanno in `risultati/correzioni_a_mano.csv` con la frase letta.

## Esame
23. `esame` con i contanti (DTB3), Sharpe delle 5 versioni, `n_versioni=5`. Accanto n=13 (con le 3 della 15 e le 5 della 87; Sharpe: le tre della 15 come registrate, cioè non oltre i contanti, e V1-V4 della 87).
24. «Guadagno medio per evento» = rendimento del titolo meno quello dello SPY nella finestra (lordo); netto = lordo meno due volte il costo del punto 11.

## Letture aggiunte dopo la modifica delle regole (23 dicembre 2026), chiuse prima di qualunque rendimento
25. Passo 0 nuovo: limite inferiore di Clopper-Pearson a una coda al 95% della quota di date giuste fra i documenti trovati (dopo la rilettura a mano) almeno 0,90, con almeno 60 documenti. Ricalcolato dal programma e controllato da `prova.py`.
26. B, COR, AMTD: i loro dividendi escono del tutto (lista ed eventi). LMT: esce la riga del dividendo pagato il 24/3/2021 (anche dal rendimento di Lockheed).
27. Filtro anomali: dividendo dell'evento (somma di quelli che lo formano) contro la mediana dei 4 dividendi regolari con stacco precedente dello stesso simbolo, tutti riportati con i frazionamenti (senza, ogni frazionamento 4 a 1 passerebbe per anomalia). Fuori se rapporto > 3 o < 1/3. Vale sugli eventi, non sulla lista.
28. I pesi degli eventi restanti si calcolano dopo aver tolto gli eventi. Il minimo si conta sugli eventi V1 rimasti.
29. Il costo di ogni scambio si toglie il giorno della chiusura in cui si fa (quello del 31/3/2020 va sul 1/4).
30. V5: l'ultimo giorno (31/12/2024) il debito conta 2 giorni (la seduta dopo è il 2 gennaio, solo calendario).
31. C2: i pesi e i costi si rifanno su ogni estrazione; il suo C1 parte dagli eventi spostati.
32. C4: moduli S-3D e S-3DPOS del codice SEC della società con deposito in (P - 4 anni, P - 1 giorno].
