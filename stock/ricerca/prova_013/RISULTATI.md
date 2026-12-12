# Prova 13: la notte fra azioni con il costo d'asta misurato (sviluppo, fino al 31 dicembre 2024)
Codice `prova.py` (parti A e B), dati `scarica.py`, scelte `VERIFICA.md` (scritta prima), registro `varianti.csv` (3 righe, nessuna fallita), seme 13. Dettagli: `risultati/`. Non giudico la credibilità.
**Esito secondo l'esame scritto prima: NESSUNA delle 3 varianti passa.** Il segnale è già visto (prova 6, W=252); parte A e test usano gli stessi giorni: costo e risultato non sono indipendenti.
## Parte A: il costo misurato (225 giorni, 219.563 casi; `risultati/costi_asta.csv`; ± = intervallo 95%, blocchi per mese)
Controllo A contro minuto: apertura 89,2%, chiusura 85,5% (sotto 90%: come scritto, A = valore della barra al minuto; sul risultato cambia poco, vedi VERIFICA). Quota tenuta: prime 100 apertura 53% (due finestre), chiusura 82% (solo «prima»: due finestre 43%); altre 400 apertura 95% (solo «dopo»), chiusura 69% (solo «prima»).
| Per lato | prime 100 chiusura | prime 100 apertura | altre 400 chiusura | altre 400 apertura |
|---|---|---|---|---|
| C_posizioni | 0,0013% (−0,002/+0,009) | 0,002% (−0,017/+0,029) | 0,0033% (−0,001/+0,006) | −0,007% → vale 0 (−0,022/+0,008) |
| C_assoluto | 0,040% | 0,141% | 0,042% | 0,202% |
Il costo sulle posizioni è circa zero con errore largo (la mediana dell'asta cade a metà fra prima e dopo); il prudente è 0,04-0,20% per lato. Costo solo tasse: 0,008% al giorno (Sharpe 1,29 con le sole tasse, limite alto, non esaminato).
## Parte B: la notte con quei costi (2036 giorni, 2017-2024; Sharpe su 252 giorni)
| Variante | Rend. annuo | Sharpe | Discesa max | t robusto | Prob. | Costo medio/giorno | Anni non positivi | Beta g/n | Alfa (t) |
|---|---|---|---|---|---|---|---|---|---|
| 1 C_posizioni | 8,1% | 1,17 | −9,1% | 3,52 | 1,00 | 0,011% | 2019, 2023 | 0,00/0,00 | 8,1% (3,35) |
| 2 C_assoluto | −39,2% | −7,20 | −98,2% | −21,49 | 0,00 | 0,239% | tutti | 0,00/0,00 | −49,4% (−20,4) |
| 3 controllo metà costi | −2,4% | −0,32 | −27,1% | −0,96 | 0,17 | 0,052% | 2017, 18, 19, 22, 23 | 0,00/0,00 | −2,2% (−0,9) |
Variante 3 riproduce la prova 6 (Sharpe −0,32, differenza 0,00): nessun errore. Senza costi (tutte): 11,3% annuo, Sharpe 1,59, t 4,76.
**Variante 1** (la migliore): Sharpe sopra lo SPY (0,85; probabilità 0,82), beta ok, t sopra 3, ma 2019 (−0,9%) e 2023 (−3,3%) negativi: bocciata solo dagli anni. Anni: 2016 12,4%, 2017 8,1%, 2018 1,1%, 2020 18,8%, 2021 17,1%, 2022 9,9%, 2024 13,1%; 5 peggiori 2023, 2019, 2018, 2017, 2022; 2020-2024: Sharpe 1,34, annuo 11,4%, discesa −9,1%; giorni in guadagno 56%. Vicine: la 3 (costo 5 volte più alto) è negativa, la 2 distrutta: il risultato dipende interamente dalla scelta fra «scarto medio dalle barre vicine» e «scarto assoluto».
## Anomalie, proposte, domande
* Errore mio corretto prima di ogni calcolo: le barre giornaliere scaricate con ora legale erano del giorno dopo; riscaricate con l'ora giusta (`scarica.py`).
* C_posizioni ≈ 0 non misura spread né impatto né il rischio di non eseguire (limite scritto): la variante 1 è un limite alto. Due giorni di gennaio 2016 senza universo (225 giorni).
* Proposte (non eseguite): costo = metà di C_assoluto (via di mezzo); solo le prime 100 azioni; segnale più lungo.
* Domanda aperta: l'intervallo del costo sulle posizioni (±0,02%) è più largo del valore: si accetta il valore centrale o il limite alto per il passo seguente (demo, che misura l'esecuzione vera)?
