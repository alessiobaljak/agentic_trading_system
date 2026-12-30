# Prova 228: il segnale dei servizi pubblici. Risultati 2016-2024

### Riepilogo
**Non passa.** La versione fissata V1 rende 7,70% l'anno contro 14,63% dello SPY, con discesa -41,9% contro -33,7%. Esame intero: no (t robusto 1,23 sotto 3; 2022 e 2023 in perdita). Il 2025-2026 non è stato aperto né letto come rendimenti.

### La prova come è scritta, e scala di tempo
Regole in `REGOLE.md` (citate, non riscritte): «Alla chiusura dell'ultima seduta della settimana: rendimento totale delle ultime 20 sedute di XLU meno quello di VTI. Positivo: difesa. Negativo o zero: attacco.» «All'apertura della prima seduta della settimana dopo; si cambia solo se cambia il segnale.» V1 (fissata): difesa XLU, attacco VTI. V2: difesa XLU, attacco metà SPY e metà SSO. Scala settimanale, conto 10.000 $.

### Implementazione
`dati.py` (dati e primo controllo), `seconda_fonte.py` (confronto con Alpaca), `prova.py` (calcolo), `ricontrollo.py` (secondo calcolo della V1). Nessun salvataggio in git, per incarico. Uso di `prova_001/esame.py`, `giudizio.py`, `contanti.py`, `vault.py` senza modifiche.

### Varianti provate
Due (V1, V2), registrate in `varianti.csv`. I 100 giri rimescolati sono un controllo, non varianti (`risultati/rimescolato.csv`). Nessuna variante in più.

### Risultati (4 gennaio 2016 - 31 dicembre 2024, 2264 sedute, 470 settimane, 222 in difesa)
| | V1 (fissata) | V2 | SPY |
|---|---|---|---|
| Da 10.000 $ a | 19.473 $ | 23.792 $ | 34.091 $ |
| Rendimento annuo composto | 7,70% | 10,13% | 14,63% |
| Senza spese | 8,48% | 11,08% | - |
| Discesa più grande | -41,9% | -44,6% | -33,7% |
| Sharpe oltre i contanti (252 giorni) | 0,39 | 0,46 | 0,75 |
| Cambi di posizione | 109 | 109 | 0 |
| Spesa media per cambio | 0,06% | 0,07% | - |
| Spese totali | 908 $ | 1.191 $ | 0 |
| Probabilità di battere lo SPY | 0,13 | 0,19 | - |
| Probabilità sulla differenza, con lo sconto | 0,05 | 0,17 | - |
| Probabilità dell'esame, con lo sconto | 0,86 | 0,90 | - |
| t robusto | 1,23 | 1,48 | - |
| Anni in perdita oltre i contanti | 2022, 2023 | 2022, 2023 | - |

Lettura scritta prima, sulla V1:
1. Più dello SPY con discesa non peggiore: **no** (7,70% contro 14,63%; -41,9% contro -33,7%).
2. Due probabilità almeno 0,80: **no** (0,13 e 0,05).
3. Segnale rimescolato, criterio al massimo in 5 giri su 100: **sì** (3). Il dato però non sostiene il segnale: 88 giri su 100 rendono più della V1; rendimento annuo mediano dei giri 10,56% contro 7,70%.
4. Esame intero: **no**. «esame intero: no (t robusto 1.23 sotto 3; 2 anni in perdita (2022, 2023), al massimo 1)».

V2 (informazione): 1 no, 2 no, 4 no (t 1,48; 2022 e 2023).

Per anno (rendimento composto):
| Anno | V1 | V2 | SPY | contanti | discesa V1 | discesa SPY |
|---|---|---|---|---|---|---|
| 2016 | 0,1% | 1,5% | 13,9% | 0,3% | -16,9% | -9,2% |
| 2017 | 18,6% | 24,8% | 21,7% | 0,9% | -2,9% | -2,6% |
| 2018 | 1,7% | 1,0% | -4,6% | 1,9% | -10,2% | -19,3% |
| 2019 | 27,9% | 33,5% | 31,2% | 2,1% | -6,3% | -6,6% |
| 2020 | 1,6% | 5,3% | 18,3% | 0,4% | -41,9% | -33,7% |
| 2021 | 21,0% | 25,8% | 28,7% | 0,0% | -6,8% | -5,1% |
| 2022 | -25,2% | -25,0% | -18,2% | 2,0% | -29,6% | -24,5% |
| 2023 | 2,9% | 2,8% | 26,2% | 5,2% | -15,9% | -10,0% |
| 2024 | 33,1% | 36,4% | 24,9% | 5,1% | -6,0% | -8,4% |

Osservazione sull'esame: `esame.py` conta l'anno in perdita sulla somma dei rendimenti giornalieri oltre i contanti. Contando il composto, la V1 starebbe sotto i contanti anche nel 2016 e nel 2018. Non cambia il verdetto.

### Variante migliore e sensibilità
La V2 è la migliore per rendimento (10,13%) ma ha la discesa peggiore e non batte lo SPY. Le regole fissano la V1; non ci sono varianti vicine dichiarate (finestra, soglia) e non ne ho provate.

### Controlli, anomalie, possibili errori di dati
* Nessuna seduta mancante, doppia o a volume zero. Il primo controllo segnava SSO (27 dividendi contro la mia soglia di 30): la soglia era sbagliata (`AMBIGUITA.md`, punto 12). Contro Alpaca la differenza annua è SSO -0,03 punti, VTI 0,00, XLU +0,09, SPY +0,12 (`controllo_seconda_fonte.csv`).
* Secondo calcolo della V1 senza spese: scarto massimo 4e-16. Segnali con i dati troncati al giorno della decisione: 0 diversi.
* Il controllo delle aree ha fermato i miei primi due comandi di scrittura (AMBIGUITA.md e dati.py) perché il percorso era in una variabile (`$D/...`) e li leggeva come area crypto. Li ho ripetuti con lo stesso strumento e il percorso per intero, dentro la cartella assegnata. Nessun altro strumento usato per passare.
* Non verificato: valori di tassa SEC e FINRA e scarto 0,02% sul conto vero o demo (per SSO e VTI il README direbbe 0,05%: peggiorerebbe di poco, il verdetto non può cambiare); esecuzione all'apertura al prezzo di Yahoo; che le regole fossero senza rendimenti guardati (dichiarato nel file); nessuna revisione indipendente.

### Varianti non previste che proporrei (non eseguite)
Nessuna.

### Domande aperte
Nessuna.

### Letture delle regole scelte
Tutte in `AMBIGUITA.md` (punti 1-13).
