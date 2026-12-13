# Prova 34: verifica delle regole prima del calcolo (13 dicembre 2026)

Regole lette: `REGOLE.md` e `griglia.py` (18 varianti: A 6, B 8, C 4). Dati controllati (`scarica.py`, nessun calcolo di segnali ancora):
`^VIX` 2000-01-03 → 2024-12-31 (6289 righe), `^VIX3M` 2006-07-17 → 2024-12-31 (4647), `^VVIX` 2007-01-03 → 2024-12-31 (4521; non entra in nessuna variante).
Sui 4279 giorni di borsa dello SPY fra 2008-01-02 e 2024-12-31: VIX e VIX3M non mancano di nessun giorno, nessun valore zero o negativo; il VVIX manca di 9 giorni (inutile,
non si usa). Il salto del VIX3M del 5 febbraio 2018 (+65%) è reale (giorno della caduta dei prodotti sulla volatilità), non un errore.

Nessuna lettura sotto cambia le varianti, i parametri, il periodo o la soglia dell'esame: sono scelte di realizzazione. Non c'è niente che renda impossibile eseguire.

| # | Ambiguità | Come la chiudo |
|---|---|---|
| 1 | Prezzo dello SPY: chiusura o chiusura corretta dai dividendi | Chiusura corretta (`Adj Close` di `dati/SPY.csv`) per i rendimenti, per le medie e per la volatilità; lo stesso per lo SPY di confronto (comprato e tenuto). Chi è lungo incassa i dividendi, chi è corto li paga: coerente. |
| 2 | «Ordine alla chiusura di t+1»: quale rendimento prende la posizione | Segnale con le chiusure di t; ordine alla chiusura di t+1; la posizione guadagna il rendimento da chiusura t+1 a chiusura t+2. Posizione del giorno d = segnale di due giorni di borsa prima (nessuno sguardo nel futuro). |
| 3 | Inizio del periodo e storia per i segnali | Il rendimento si misura dal 2 gennaio 2008 al 31 dicembre 2024. I segnali usano anche i giorni prima del 2008 (VIX dal 2000, VIX3M dal luglio 2006, SPY dal 1993) solo come storia per medie e mediane; la posizione del 2 gennaio 2008 viene dal segnale del 27 dicembre 2007. Nessun costo di ingresso sulla posizione iniziale (come lo SPY di confronto). |
| 4 | B: come si calcola la volatilità realizzata | Deviazione standard (n−1) dei rendimenti giornalieri semplici dello SPY sugli R giorni che finiscono in t, × √252 × 100; PV = VIX² − quel numero². «Mediana dei 252 giorni precedenti» = mediana di PV da t−252 a t−1 (t esclusa); acceso se PV(t) è strettamente maggiore. «PV > 0» strettamente. |
| 5 | A: confronto con la soglia | Acceso se S = VIX/VIX3M è strettamente minore della soglia (anche per 1,00). |
| 6 | C: media del VIX e media dello SPY | Media del VIX sugli ultimi 10 giorni compresa t; condizione VIX(t)/media − 1 ≥ X (maggiore o uguale); SPY(t) strettamente sopra la sua media semplice di 200 giorni (compresa t). |
| 7 | C: durata T e riavvio | Un segnale in s dà posizione lunga sui rendimenti dei giorni s+2 … s+1+T; un segnale nuovo durante la tenuta prolunga (riavvia T): posizione = massimo degli ultimi T segnali ritardati di due giorni. Una posizione sola, mai più del 100%. |
| 8 | Costi: come si contano | Per ogni cambio di posizione (valore scambiato = variazione della posizione, da −1 a +1, fino a 2 in un giro lungo↔corto): 0,01% per lato; tassa SEC 0,00206% sul valore venduto (vendita di un lungo o apertura di un corto, cioè le variazioni negative); prestito 0,3% l'anno diviso 365 per ogni giorno di calendario trascorso, sul valore corto tenuto. Il costo si toglie nel giorno dell'ordine (chiusura t+1). Nessun costo di ribilanciamento della deriva: la posizione resta nominale +1/0/−1 fra un cambio e l'altro. Contanti a zero (dichiarato nelle regole). |
| 9 | Esame: «sconto N = 18 in 3 famiglie (dispersione V delle 18)» | Ufficiale: `prova_018/conto.sharpe_corretto` con N = 18 e V = dispersione degli Sharpe netti delle 18 varianti (tutte, nessuna esclusa), sui giorni efficaci di `esame.py` (`in_vigore`). Accanto, come numero NON ufficiale: lo stesso con le famiglie per correlazione (`conto.gruppi` e `v_simmetrica`, N = numero di gruppi). Le «3 famiglie» A, B, C sono dichiarate nelle regole ma il conto dello sconto usa N = 18, come scritto. |
| 10 | «Passa con lo sconto» e «battere lo SPY» | Candidata solo se TUTTE: (a) probabilità con sconto ≥ 0,80; (b) probabilità di battere lo SPY di `esame.py` (`confronto_spy`, senza sconto, come nella prova 18) ≥ 0,80 e Sharpe più alto di quello dello SPY; (c) ogni anno 2008-2024 con rendimento netto composto positivo; (d) t robusto ≥ 3 (`esame.in_vigore`); (e) discesa massima della strategia minore (in valore assoluto) di quella dello SPY comprato e tenuto sugli stessi giorni. Nessun limite sul beta. |
| 11 | «Ogni anno positivo»: composto o medio | Rendimento composto dell'anno di calendario. `esame.py` guarda il segno della media giornaliera (quasi sempre uguale); scrivo anche quello e, se per una candidata i due divergono, lo segnalo. |
| 12 | Giorni «accesi», cambi all'anno, correlazione | Accesa = posizione diversa da zero (per lungo-o-corto: giorni lunghi e giorni corti separati); cambi = numero di variazioni di posizione diviso 17 anni (per A e B); correlazione dei rendimenti giornalieri con lo SPY. Sharpe senza costi = stessa serie, costi a zero. |
| 13 | Seme | Nessuna casualità: seme 0 scritto per il registro. |
| 14 | Commit nel registro | Si scrive l'impronta del commit attuale con l'avviso che il codice della prova non è ancora committato (come la prova 18). |

Esito della verifica: nessuna ambiguità rende la prova ineseguibile; le scelte 1-3 e 8 sono le più «pesanti» (cambierebbero i numeri di poco, non la griglia). Le chiudo come sopra
senza provarle in alternativa (nessuna variante in più).
