# Risultati della prova 203 — il giorno della settimana che la moneta ripete (SG)

### Riepilogo
Il cancello 0 FERMA la prova: il giro basta a ucciderla, senza guardare nessun rendimento. Giro medio 2,60 al giorno (mediana 2,58-2,59), con la sola commissione a mercato dello 0,07% sono 66 punti l'anno di spese stimate, contro il limite di 40 (la prova 16 ne pagò 23,8). Nessun rendimento calcolato; `settimane_A` e `settimane_B` non esistono. Promettente: no (non eseguita). Le altre condizioni del cancello passano.

### La prova come è scritta (citata) e scala di tempo
«Cancello 0 [...] 2. Giro: mediana del giro giornaliero (somma delle variazioni dei pesi): si ferma se la spese stimate con il solo giro e la commissione a mercato (giro medio × 0,07%) superano 40 punti l'anno [...] Se si ferma, si scrive che il giro uccide l'idea senza guardare i rendimenti.» Scala: giornaliera, da apertura a apertura; serie settimanali = somma dei giorni. Regole: `research/programma7/DUECENTOTREESIMA.md` (commit b75b8d9).

### Implementazione (file, commit)
`research/programma7/duecentotreesima.py` (modi `cancello` e `prova`; `prova` con cancello fermo registra e si ferma, senza leggere i rendimenti). Commit di partenza d93c67c; codice non committato. Verifica: `risultati_duecentotreesima/VERIFICA.md`. Dati: solo `vault.pannello_sviluppo()` (fino al 31 dicembre 2024).

### Varianti provate
2 (A e B), entrambe registrate come «FERMATA DAL CANCELLO 0» in `research/trials/duecentotreesima.csv`. Nessuna variante eseguita.

### Risultati (cancello 0, misure descrittive: `risultati_duecentotreesima/cancello0.json`)
Giorni attivi 1.213 (dal 6 settembre 2021, primo giorno con lista 1 settembre 2021).
- Monete con il segnale: minimo 43, mediana 100, massimo 100; giorni saltati dopo l'inizio: 0 (609 giorni saltati prima, universo sotto 40).
- Giro: A medio 2,597 / mediana 2,584; B medio 2,595 / mediana 2,588. Spese stimate solo giro: A 66,4 punti, B 66,3 (con la mediana 66,0 e 66,1). FERMA (limite 40).
- Contro F5: quota sullo stesso lato A 27,8% (tutti i giorni) e 28,2% (lunedì); B 27,7% e 27,9% (a caso circa 25%; limite 40%). Rango con F5: A +0,02 / +0,03, B +0,02 / +0,03 (limite 0,5). Non è il contrario di F5.
- Rango di A con il rendimento di ieri -0,01, con il momento a 7 giorni +0,05 (B uguale): nessuno sopra 0,5.
Composto, spese vere, Sharpe, discesa, anni, esame: non calcolati.

### Variante migliore e sensibilità
Non applicabile (nessun rendimento).

### Anomalie e possibili errori di motore o dati
Nessuna. Nota: l'universo ha meno di 40 monete fino a fine agosto 2021, quindi l'inizio è il 6 settembre 2021 e non luglio 2021 come dicevano le regole («circa»).

### Varianti non previste che proporrei (non eseguite)
Nessuna sul rendimento: il giro (2,6 al giorno) viene dalla lista che cambia ogni giorno con la banda 20/40. Una lista più lenta (per esempio decisa una volta a settimana) sarebbe un'altra idea, non una variante di questa; non la eseguo.

### Domande aperte
1. Il giro è letto come somma dei valori assoluti delle variazioni dei pesi (come il motore). Letto a un verso solo (metà) la stima sarebbe 33 punti e il cancello non fermerebbe; le regole dicono «somma», quindi non cambia nulla, ma lo segnalo.
2. L'inizio è il 6 settembre 2021, non «circa luglio 2021».

### Letture delle regole scelte
1. Giro: somma dei valori assoluti delle variazioni dei pesi, media sui giorni attivi (mediana scritta accanto; stesso verdetto).
2. Quota stesso lato: monete della variante con lo stesso segno in F5 / monete della variante; F5 ricostruito sul pannello di sviluppo con la lista del lunedì tenuta fino al lunedì dopo.
3. Rango con F5: media dei ranghi giornalieri fra segnale e meno-funding a 7 giorni (anche negli altri giorni, come se F5 si ricalcolasse).
4. B: media di mercato dell'universo del giorno passato di ogni rendimento.
5. Giorno con meno di 40 monete con segnale: salta (pesi zero e liste azzerate).
6. Conto a limite: non eseguito (cancello fermo).
