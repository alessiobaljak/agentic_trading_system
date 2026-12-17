# Risultati della prova 241 (FR): le monete che reggono quando il mercato scende

Calcolata il 17 dicembre 2026, solo sul periodo di sviluppo (dal 4 gennaio 2021 al 29 dicembre 2024; 208 settimane, ultimo lunedì 23 dicembre 2024). Niente dopo il 2024 letto né stampato.

### Riepilogo
* **Cancello 0**: A si ferma (correlazione per rango con il rendimento a 7 giorni 0,63, il limite è 0,6); C si ferma (quota sullo stesso lato di G1 37,4% sul lungo, di F5 35,4%, il limite è 35%); **B passa**.
* Solo B è stata calcolata: Sharpe −0,27, −12,7% l'anno, discesa −73,7%, composto −61,5% in 4 anni. F5 sugli stessi giorni: Sharpe 2,03; G1: 1,84. **Non promettente** (nessuno dei punti 1, 2, 3, 4 regge).
* Il verso opposto (long chi crolla nei giorni di discesa, short chi regge) ha Sharpe +0,26, anch'esso sotto la media del caso a 95° percentile: nessuna delle due direzioni è un segnale.
* Varianti provate: 3 (A e C ferme al cancello, B calcolata) più il verso opposto di B e 200 giri a caso di B.

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOQUARANTUNESIMA.md` (commit 4bf5e78). Segnale: `r(i,d)` = media, sui giorni di discesa del Bitcoin fra gli N giorni prima di d, di (rendimento della moneta − rendimento del Bitcoin); long il quinto più alto, short il quinto più basso. A: ogni giorno, N=7 (almeno 2 giorni di discesa), G1; B: ogni lunedì, N=28 (almeno 6), F5; C: ogni lunedì, ±10 punti sul Bitcoin a 7 giorni, pesi uguali, ogni lato 100%. Scala: giorno (A) e settimana da lunedì a domenica (B, C; A sommata per settimana).

### Implementazione
`research/programma7/duecentoquarantunesima.py` (due fasi: `cancello`, `calcolo`), motori di `duecentotrentunesima.py` importati senza cambiarli (spese a limite, banda 20/40, pesi a inverso della volatilità). Commit del codice: nessuno (non committato come richiesto; il registro riporta il commit di base 4bf5e78 o successivo). Risultati in `research/programma7/risultati_duecentoquarantunesima/` (`cancello0.json`, `risultati.json`, `settimane_B.csv.gz`, `settimane_F5.csv.gz`, `settimane_G1.csv.gz`). F5 e G1 di confronto: dallo stesso motore (ordini a limite) sugli stessi giorni; il controllo delle spese veloci contro il motore lento è 0,0; F5 dal file del controllo di parità sullo stesso periodo dà Sharpe 2,03, uguale.

### Varianti provate
Totale 3 (A, B, C) + verso opposto di B + 200 giri a caso di B. Registro: `research/trials/duecentoquarantunesima.csv` (17 righe, anche A e C come «non_calcolata»).

### Risultati
Cancello 0 (giorni con posizioni; monete per lato):
| variante | quota stessa lato G1 (lungo/corto) | quota F5 (lungo/corto) | corr. con punteggio F5 | corr. rend 7 g | corr. rend 28 g | esito |
|---|---|---|---|---|---|---|
| A | 32,7% / 30,3% | 30,6% / 28,4% | +0,06 | **0,63** | 0,27 | FERMATA (rend 7 g) |
| B | 32,4% / 31,2% | 32,0% / 29,4% | +0,07 | 0,24 | 0,58 | passata |
| C | **37,4%** / 28,7% | **35,4%** / 28,1% | +0,04 | 1,00 (per costruzione) | 0,38 | FERMATA (quota) |

Accanto (C, A, B), correlazione per rango con il momento delle 3 settimane (prova 49): A 0,32, B 0,46, C 0,45; con l'inversione di una settimana (prova 192, letta come meno il rendimento a 7 giorni): A −0,63, B −0,24, C −1,00 (per costruzione). A ha 75 giorni su 1.456 senza segnale (il Bitcoin con meno di 2 giorni di discesa nei 7 prima): quei giorni il portafoglio è fermo.

B (208 settimane, 24,3 monete lunghe e 25,4 corte in media):
| | B | F5 (stessi giorni) | G1 (stessi giorni) |
|---|---|---|---|
| Sharpe a 52 settimane | −0,27 | 2,03 | 1,84 |
| annuo (media) | −12,7% | +61,1% | +54,5% |
| composto | −61,5% in 4 anni (−21,2% l'anno) | +75,6% l'anno | +64,9% l'anno |
| discesa più grande | −73,7% | −26,7% | −28,8% |
| 2021 / 2022 / 2023 / 2024 (composto) | +0,1 / −22,9 / −38,2 / −19,4 % | +178 / +37 / +33 / +88 % | +178 / +34 / +5 / +90 % |
| spese l'anno / funding l'anno | 3,1% / −2,5% | 3,1% / −20,5% | 6,3% / −23,2% |
| costo medio per giro | 0,10% | | |
| corr. con F5 / G1 / Bitcoin | 0,23 / 0,14 / −0,36 | | |
Lungo +57,6% l'anno, corto −70,1% l'anno (lordo di segno: il corto perde).

### Variante migliore e sensibilità
Nessuna variante buona. B contro il caso (200 giri, semi 241+i): mediana −0,15, 95° percentile 0,63, B al 40,5° percentile: B è sotto il caso tipico. Verso opposto: Sharpe +0,26, +13,3% l'anno, anni −31/+12/+39/−5%: non meglio del caso a 95° percentile e instabile. Regola delle compagne (80% F5 + 20% B): Sharpe 1,67 contro F5 2,03 e F5+20% Bitcoin 2,29: non passa. Accanto 90/10: 1,88; 70/30: 1,40 (non nel verdetto). Esame in vigore (famiglia nuova): NON PROMETTENTE (netto non positivo, t robusto −0,56, probabilità 0,00).

### Anomalie e possibili errori
Nessun errore di motore o dati. Nota: i limiti del cancello sono stati superati di poco da A (0,63 contro 0,6) e da C (37,4% contro 35%): il cancello non guarda rendimenti e le due varianti non sono state calcolate. F5 e G1 dallo stesso motore a limite mostrano Sharpe 2,03 e 1,84 sul 2021-2024 (sono i valori di riferimento nelle prove di questa famiglia, non un errore).

### Varianti non previste che proporrei (non eseguite)
Nessuna. (Il verso opposto è solo controllo.)

### Domande aperte
1. La regola «promettente» dice «(2) ... oppure, se perde un anno, (2b) la regola delle compagne»: non è chiaro se 2b sostituisce solo il punto 2 (lettura Y: esame e Sharpe+0,10, oppure compagne) o anche il punto 1 (lettura X: come nel codice della 233, `(esame o compagne) e Sharpe+0,10`). Nel codice sono calcolate entrambe: B è non promettente in tutte e due, quindi il numero non cambia.
2. «Almeno 2 (6) giorni di discesa»: letto come giorni di discesa del Bitcoin nella finestra; la moneta deve avere tutti gli N rendimenti (le monete nuove senza storia completa non hanno segnale).
3. Quando il Bitcoin ha meno di 2 giorni di discesa in 7, A non ha segnale per nessuna moneta e il portafoglio sta fermo quel giorno (75 giorni su 1.456); letto così perché le regole dicono «la moneta non ha segnale e non si sceglie».
4. Le compagne a 80/20 sono quelle del verdetto; 90/10 e 70/30 sono mostrate solo come sensibilità.
5. Periodo: dal 4 gennaio 2021 (primo lunedì usato anche da prova 224) all'ultima settimana finita entro il 31 dicembre 2024 (23 dicembre 2024 lunedì; A fino al 29 dicembre); esposizione 200% di A e B come scritto (non il 300% in vigore dal 7 dicembre).
6. L'inversione di una settimana (prova 192) è letta come l'opposto del rendimento a 7 giorni, senza il filtro del volume della prova 192.
