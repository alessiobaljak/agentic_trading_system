# Verifica (voce 6): la 176 V2 con le società che mancavano. Risultati (31 dicembre 2026)

Regole: `REGOLE.md`. Codice: `scarica.py`, `conto.py`. Numeri: `risultati/`. Solo 2018-2024; 10.000 $, azioni intere, leva 1, 0,01% di scarto per lato.

**Il cambio è dentro il caso, su tutti e quattro i punti.** La strategia resta com'è; il numero di riferimento non cambia.

## Controlli prima del conto
* Senza aggiunte: 2.527.660 righe identiche alla tavola di oggi (risultato, punteggio e prezzi con zero differenze) e conto 30,41% / −8,64%.
* Dieci gruppi di semi (scritto alle 04:01 UTC, prima del conto): t semplice fra 6,78 e 7,03 (larghezza 0,25), t robusto fra 4,85 e 4,97 (0,12); solo il 2018 è a cavallo dello zero.

## Modelli di oggi (risposta principale)
| | Originale | Con le società | Differenza | Soglia |
|---|---|---|---|---|
| Guadagno l'anno | 30,41% | 30,17% | −0,23 | 1,6 |
| Discesa peggiore | −8,64% | −8,58% | +0,07 | 1,2 |
| t | 6,96 | 6,94 | −0,02 | 0,25 |
| t robusto | 4,90 | 4,89 | −0,01 | 0,12 |
| Anni in perdita oltre gli interessi | 1 | 1 | 0 | stessi anni |
| Con 0,0043 $ per azione in più | 18,33% | 18,08% | −0,25 | informazione |
| Scarto zero / 0,02% | 36,36% / 24,72% | 36,11% / 24,49% | −0,24 / −0,22 | informazione |

| Anno (interessi compresi) | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Originale | 0,65 | 10,33 | 98,51 | 56,35 | 19,78 | 22,44 | 26,49 |
| Con le società | 0,92 | 10,62 | 100,01 | 54,31 | 18,83 | 22,66 | 25,73 |

SPY degli stessi giorni: 13,6% l'anno, discesa −33,8%.

## Riallenamento (solo informazione)
Stessi semi, 1.566 righe nuove su 2,9 milioni: 29,13% l'anno (−1,28), discesa −7,98% (+0,66), t 6,86 (−0,10), t robusto 4,86, stessi anni in perdita. Anche questo è dentro le soglie; il 2020 scende di 6,2 punti e il 2021 di 4,6.

## Cosa è entrato
* Righe nuove 1.586 sui 1.814 giorni attesi; uscite 1.699 (i titoli in coda ai 1.500). Posizioni sulle righe nuove: 246 su 88.050 (0,3%): FSR 153, GOEV 50, ESV 33, MULN 10. Resa media per lato: comprate +41,7 punti base, vendute allo scoperto −29,4. Nessuna senza asta d'uscita.
* Barre di prezzo aggiunte solo per le 7 società assenti (6.682). Le altre 17 avevano già le barre: mancavano i prezzi delle 15:45 o delle aste.
* I 228 giorni non entrati: 71 sono il primo giorno idoneo, 116 hanno meno di 5 giorni con la riga nei 21 precedenti (stima approssimata), 41 altro; 38 dei 228 sono senza i minuti e 3 senza asta. La 176 li esclude con le sue condizioni.
* Le dieci notti aggiunte più grandi (`risultati/notti_grandi.csv`) hanno asta e barra vicine: nessun errore di dato evidente.
* `correggi()` ha neutralizzato 2 giorni nelle serie scaricate. JOYY, OPLN e PPLI hanno chiusure rettificate diverse oltre lo 0,5% fra le due fonti: vince il dato di prima e non hanno barre aggiunte.

## Differenze dal programmato
* **Memoria sopra i 3 GB** in due passaggi: il primo controllo (punta 4,97 GB, poi rifatto identico con 2,68 GB) e la tabella principale (punta 4,54 GB). Riallenamento e sua tabella: sotto 2 GB.
* Per la memoria il conto riempie direttamente le tabelle e lavora un anno alla volta; il controllo dà righe identiche.
* Scarico: 2.580 finestre al minuto (stimate circa 2.475), circa 24 richieste al minuto, 252 MB su disco.
* Il riallenamento è stato interrotto una volta dal limite di tempo del comando (10 minuti) e rilanciato; l'esecuzione completa è durata circa 17 minuti, in tutto meno di un'ora.
* Le regole salvate in git: detto dalla sessione principale, non controllato da chi ha calcolato (la storia non si legge).
