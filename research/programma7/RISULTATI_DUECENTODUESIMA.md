# Risultati prova 202 — rendimento per fascia oraria fra le monete (a settimana come F5)

### Riepilogo
Cancello 0 superato. Esame in vigore: **NON PROMETTENTE** per A e B (netto negativo, t robusto -0,67 e -0,96). Non giudico la credibilità.

### La prova come è scritta e scala di tempo
Regole `DUECENTODUESIMA.md` (b75b8d9): ogni lunedì 00:00 UTC, 28 giorni di rendimenti orari log; A somma delle ore piene (lun-ven 13-21 UTC), long il 20% più alto, short il più basso; B somma di sabato e domenica, short il più alto, long il più basso; entrata 20%, uscita oltre 40%, pesi di F5, esposizione 200%, ordini limite. Scala: settimanale, lunedì a lunedì. Sviluppo fino al 31 dicembre 2024 (primo lunedì 1° febbraio 2021, ultimo 23 dicembre 2024: 204 settimane).

### Implementazione
`research/programma7/duecentoduesima.py` (usa le funzioni di calcolo della 189 senza modificarle). Commit di base b75b8d9 (codice non committato, come da brief). Verifica: `risultati_duecentoduesima/VERIFICA.md`.

### Varianti provate
2 (A, B), nessuna fallita. Registro `research/trials/duecentoduesima.csv` (2 righe di variante più una riga d'intestazione).

### Cancello 0 (`risultati_duecentoduesima/cancello0.json`)
1. Monete con il segnale: mediana 99 su 100; sotto 40 in 6 lunedì (l'universo ne ha 32 a inizio 2021): quelle settimane saltano (netto 0).
2. Stesso lato con F5/G1: A 28%/30%, B 27%/28% (massimo 53%, media sotto 40%). Rango medio con F5: A +0,02, B -0,02.
3. Rango con il momento a 28 giorni: A +0,45, B +0,37 (sotto 0,8). A con B -0,06. Nessun fermo.

### Risultati (netto, 204 settimane)
| | A | B |
|---|---|---|
| composto totale | -36,6% | -47,2% |
| composto l'anno | -11,0% | -15,1% |
| Sharpe su 52 settimane | -0,30 | -0,46 |
| discesa più grande | -54,3% | -59,3% |
| anni (2021/22/23/24) | +14,5 / +4,2 / -7,8 / -42,3 | -22,1 / +1,8 / -28,9 / -6,3 |
| lordo l'anno (punti) | -5,3 | -9,0 |
| spese + funding l'anno (punti) | 2,8 + 0,0 | 2,6 + 0,9 |
| costo medio per unità di giro | 0,04% | 0,04% |
| corr F5 / G1 | +0,00 / +0,06 | +0,04 / +0,02 |
| Sharpe dopo F5 | -0,31 | -0,53 |
| beta Bitcoin | -0,10 | +0,04 |
| senza la settimana migliore | -45,7% | -54,2% |
| senza il 2021 | -44,6% | -32,2% |
Esame in vigore: A t robusto -0,67, probabilità 0,00, settimane efficaci 250; B t -0,96, 225. Regola di prima del 27 novembre: stesso esito.
Promettente: **no**: l esame in vigore non è superato e il composto senza la settimana migliore è negativo; la correlazione con F5 è sotto 0,3.

### Variante migliore e sensibilità
A (Sharpe -0,30), comunque negativa; segno opposto non provato (vietato dalle regole).

### Anomalie e possibili errori
Nessun errore di motore o dati visto. Nota: il lordo di A e B è negativo ma le spese (2,6-2,8 punti) sono più basse dei 6-7 stimati dalle regole.

### Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: il segno opposto è escluso dalle regole (sarebbe una prova nuova).

### Domande aperte e letture scelte
1. Inizio al 1° febbraio 2021: le prime 6 settimane saltano per universo sotto 40 (restano nella serie a zero; con partenza dal 15 marzo la serie sarebbe più corta di 6 zeri).
2. «13:00-21:00» letto come candele delle 13..20 (8 ore); con la candela delle 21 le liste coincidono all'84%.
3. Ora valida = chiusura dell'ora e dell'ora prima presenti; soglia 90% sul numero di ore della fascia.
4. Rango del cancello 0 calcolato col segno di entrata (B = -B) contro -funding a 7 giorni di F5.
