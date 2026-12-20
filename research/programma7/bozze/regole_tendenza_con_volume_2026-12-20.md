# Prova 287 (numero provvisorio) — VC: la tendenza confermata dal volume scambiato

Bozza di strategy-scout del 20 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**.

## 1. Il perché
* **Studio**: Lee e Swaminathan, «Price Momentum and Trading Volume», Journal of Finance 55(5), 2000, pp. 2017-2069 (verificato il 20 dicembre su EconPapers): il volume passato predice **grandezza e durata** del momento; i vincenti con volume alto spariscono prima (si invertono), quelli con volume basso durano. Il filtro della tendenza dei 20 giorni (prove 275, 278, 282) guarda solo il prezzo. Il volume dice se la tendenza ha dietro molta gente (che può girare) o poca.
* **Fatto**: nel registro (`--cerca volume`, `Swaminathan`, `rotazione`, `turnover`) il volume non compare mai come condizione **dentro** il filtro di tendenza: 246 (variabilità del volume) e 20 (volume a pronti contro perpetuo) sono segnali a sé.
* **Stima**: +8 punti l'anno su F5T se riesce (80 USDT su 1.000), probabilità 0,06: **atteso circa 5 USDT l'anno**. Rischio: sul filtro già scelto a mano sul 2022-2024 si aggiunge un'altra regola; per questo 4 varianti sole e confronto con il caso.

## 2. Dati
Volume in dollari del perpetuo dal pannello (a giorni, già nel motore), medie del giorno prima: `V20 = media dei volumi dei 20 giorni`, `V60 = media dei volumi dei 60 giorni prima dei 20` (giorni i-80..i-21). Segnale `R = V20 / V60`. Moneta senza dati: «d'accordo» (come la 275).

## 3. Varianti (4, fissate)
Sulle due strategie in cui il filtro funziona, **G1 al 300%** (T1_s, prova 275) e **F5 al 300%** (T1_s con tetto 30%, 282-C), stesso motore, stesso stop:
* **A** una moneta passa il filtro solo se la tendenza T1_s è d'accordo **e** `R ≥ 1` (volume in crescita: la tendenza ha la folla dietro);
* **B** una moneta passa solo se la tendenza T1_s è d'accordo **e** `R < 1` (volume in calo: il caso di Lee-Swaminathan in cui il momento dura);
per ognuna delle due strategie: 2 × 2 = **4**. Regola dei 5 per lato come la 275.

## 4. Cancello 0 e caso
Quota di monete tolte in più rispetto a T1_s e controllo del caso: 1.000 prove in cui il segno di `R − 1` è mescolato fra le monete dello stesso giorno (stesso numero di monete tolte). Una variante con meno del 5% di monete in più tolte non è una regola nuova: si scrive e si ferma.

## 5. Esame
Contro la stessa strategia con T1_s (G1 275, F5 282-C), sul 2022-2024 come la 275 (punti 1-5 della sua sezione) **più** il caso sotto il 95° percentile. Si scrivono: rendimento per anno, monete tolte, quota del guadagno nelle 5 settimane migliori.

## 6. Periodo e consegna
Fino al 31 dicembre 2024; il chiuso è già aperto per 275 e 282, nessuna seconda apertura senza il proprietario. `research/programma7/duecentottantasettesima.py`, `RISULTATI_...`, `research/trials/...csv`. Una famiglia: «volume dentro il filtro di tendenza», 4 varianti.
