# Risultati prova 185 (F5 con la folla che paga)

### Riepilogo
Il cancello 0 passa con la lettura in quote chiusa al commit 0225c74 (periodo dal 6 dicembre 2021 al 31 dicembre 2024, 3,07 anni). Le due varianti, A (filtro) e B (pesi), battono F5 in rendimento composto sugli stessi 160 lunedì, ma **nessuna è promettente** secondo l'esame in vigore: il 2021 (solo 4 settimane, dal 6 dicembre) è negativo per tutte e due e anche per F5, e il t robusto e la probabilità che non sia fortuna restano sotto la soglia. Solo periodo di sviluppo, niente dopo il 2024.

### La prova come è scritta e scala di tempo
`research/programma7/CENTOTTANTACINQUESIMA.md` (commit f78610e, chiusura del cancello in 0225c74). Scala settimanale (lunedì-domenica), pesi fermi dal lunedì al lunedì, ordini limite come la prova 56.

### Implementazione
`research/programma7/centottantacinquesima.py` (comandi `scarico`, `cancello`, `varianti`, `t`). Dati: metrics già scaricati (258 monete, 135.086 giorni, tutti già richiesti, niente da scaricare). Commit al momento della corsa: 6a5ba18 (nessun commit mio).

### Varianti provate (3 righe di calcolo + 2 del cancello)
A, B (e il riferimento F5 ricalcolato). Registro: `research/trials/centottantacinquesima.csv` (righe: cancello0 lettura assoluta, cancello0_quote passato, A, B, riferimento).

### Risultati (160 lunedì, 6 dic 2021 - 23 dic 2024; ordini limite, m = 1)
| | F5 (rif.) | A filtro | B pesi |
|---|---|---|---|
| composto | +208,3% | +240,2% | +246,8% |
| discesa a fine settimana | -26,7% | -26,4% | -21,7% |
| Sharpe 52 sett. | 1,56 | 1,48 | 1,73 |
| spese totali (somma) | 0,098 | 0,105 | 0,099 |
| funding totale (somma) | -0,551 | -0,527 | -0,536 |
| costo medio per giro | 0,00045 | 0,00039 | 0,00043 |
| composto 2021 / 22 / 23 / 24 | -9,8 / +36,5 / +33,5 / +87,6 | -14,2 / +81,4 / +15,4 / +89,3 | -9,1 / +54,2 / +20,9 / +104,6 |

Esame in vigore: A NON PROMETTENTE (anni non positivi 2021; t robusto 2,40; probabilità che non sia fortuna 0,44). B NON PROMETTENTE (anni non positivi 2021; t robusto 2,56; probabilità 0,59). L'anno positivo non regge nemmeno per F5 (2021 parziale).
Confronto con F5 settimana per settimana: A vantaggio composto +31,9 punti, differenza media 0,085% a settimana, t 0,41 (robusto 0,40), migliore in 85 settimane su 160, correlazione con F5 0,78; B +38,6 punti, differenza media 0,072%, t 0,96 (robusto 0,93), meglio in 89 settimane, correlazione 0,96. Settimana migliore (lunedì 11 novembre 2024, giorno 20038): vale il 63% (A) e il 42% (B) della somma delle differenze; senza di lei il composto è ancora sopra F5 (A +214,3%, B +231,6% contro +208,3%), ma il vantaggio per settimana non è distinguibile da zero (t sotto 1).
La regola delle compagne non è scritta nelle regole della prova 185: non applicata.

### Variante migliore e sensibilità
B è la migliore per rendimento, Sharpe e discesa, ma è quasi F5 (correlazione 0,96) e il vantaggio non è significativo. Nessuna variante vicina provata (non previste).

### Anomalie e possibili errori
1. Il 28 febbraio 2022 l'universo di F5 ha 70 monete (tenuto com'è, deciso dalla sessione principale).
2. Controllo di parità: il riferimento ricalcolato col pannello di sviluppo differisce dalla tabella `risultati_controllo_parita` (F9 a limite e F5 a mercato) in 16 lunedì consecutivi, dal 27 febbraio al 12 giugno 2023, con differenza massima del lordo 0,0063 e del funding 0,00018 a settimana; negli altri 144 lunedì le colonne coincidono entro 1e-9. Probabile causa: le tabelle di ottobre sono anteriori alle correzioni del pannello del 27 novembre (come previsto dalla prova 174, punto 3), ma non l'ho verificato. Il riferimento usato è quello del motore ricalcolato.
3. La formula del t della differenza nella prima corsa era sbagliata (12): corretta con `python3 -m research.programma7.centottantacinquesima t`; i valori giusti sono quelli sopra. Nessuna riga del registro lo conteneva.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
1. Il rango di folla usa i dollari scambiati dei giorni L-7..L-1 (candele chiuse) mentre l'interesse aperto usa i giorni L-6..L: le regole dicono «media dei 7 giorni» per entrambi, la scelta è mia (lettura 3 sotto).
2. Per il 2021 con sole 4 settimane «ogni anno positivo» è praticamente impossibile da passare: la regola vale così com'è?
3. La differenza del 2023 nel controllo di parità va al backlog o va indagata?

### Letture delle regole che ho dovuto scegliere
1. Cancello 0 in quote (chiuso dalla sessione principale).
2. Periodo: dal lunedì 6 dicembre 2021 all'ultimo lunedì intero (23 dicembre 2024, settimana fino al 29 dicembre); la settimana dal 30 dicembre non entra perché finirebbe nel 2025.
3. Dollari scambiati: giorni L-7..L-1; interesse aperto: giorni L-6..L; servono almeno 4 valori su 7 per ciascuno, altrimenti rango 0,5.
4. Rango: tra le monete dell'universo del lunedì con dato, (posizione-1)/(n-1).
5. A: il filtro rango ≥ 0,5 entra nell'universo di `pesi_banda`, che mantiene lo stato di banda dal primo lunedì del pannello (non dal 6 dicembre 2021). Le monete senza dato (rango 0,5) restano ammesse.
6. B: ogni lato (lunghi, corti) riportato alla stessa somma di F5 di quel lunedì.
7. Esame e confronto sulla serie netta a ordini limite (come F5 del bot).

## Il periodo chiuso (16 dicembre 2026, una sola esecuzione; decisione del proprietario «Prova B sul 2025-2026»)
Programma `centottantacinquesima_chiuso.py` al commit approvato 3668033, apertura registrata il 16 dicembre alle 22:45 UTC (34b03ca);
99 lunedì dal 6 gennaio 2025 al 23 novembre 2026; copertura dell'interesse aperto sul peso di F5: 100% ogni lunedì (378 monete).

| | composto | discesa a fine settimana | Sharpe | 2025 | 2026 |
|---|---|---|---|---|---|
| F5 (stessi lunedì) | +150,0% | −17,3% | 2,02 | +62,1% | +54,2% |
| **B** | **+152,3%** | **−16,4%** | 1,94 | +63,1% | +54,7% |
| A (solo da mostrare) | +89,2% | −38,2% | 1,09 | +66,5% | +13,6% |

* **Domanda scritta prima** (B batte F5: composto più alto e discesa non più profonda): **sì**, di poco: +2,3 punti in quasi due anni,
  discesa 0,9 punti meno profonda. Criterio di prima (netto positivo, Sharpe almeno metà dello sviluppo): sì.
* Detto onestamente: la differenza settimanale da F5 ha t 0,15; B fa meglio di F5 in 52 settimane su 99; senza la settimana migliore
  (5,4 punti) non batte F5 (+140,4%). Sul periodo chiuso B è quasi uguale a F5, con la discesa un po' più bassa.
