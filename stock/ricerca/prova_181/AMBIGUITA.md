# Prova 181: punti a più letture (scritti il 24/12/2026, prima di ogni risultato)
Controllato prima: `leggi("sviluppo")` va dal 1/4/2016 al 31/12/2024, nessuna riga 2025; la notte dell'ultimo giorno è vuota; nessuna riga senza chiusura in `dati/p167`.
Che le regole siano salvate in git non è stato controllato (storia bloccata per questa prova).

1. **Taglio a ±15%**: si taglia la differenza titolo meno SPY (come nella 176).
2. **Stacco**: si tolgono le ultime 10 sedute degli anni precedenti (si allena fino all'undicesima dal fondo).
3. **Titolo senza chiusura**: vale l'ultima chiusura nota (guadagno 0 finché manca); se ricompare entro la tenuta si usa il prezzo vero. Si contano i casi.
4. **Giorni d'ingresso**: dal 2/1/2018 alla penultima seduta del 2024 (entrare il 31/12 darebbe solo spese). Le ultime posizioni escono al 31/12/2024. All'inizio le fette non ancora aperte sono ferme.
5. **Pesi**: ogni nome vale 0,5/(5×N) del conto all'ingresso, numero di azioni fermo fino all'uscita, senza ribilanciare e senza comporre la fetta.
6. **Stesso titolo in più fette** (anche comprato in una e venduto in un'altra): nessuna compensazione, spese su tutte (lettura più cara).
7. **Spese**: scarto e tassa sulle vendite sul valore d'ingresso, un'andata e ritorno per posizione; prestito sui giorni di calendario tenuti; spese d'ingresso nel primo giorno di tenuta.
8. **Versione C**: un solo libro di 50 + 50 (niente fette, nessuna durata massima), controllato ogni sera; esce chi non è più nella metà buona o non è più fra le righe del giorno; la mediana è su tutte le righe del giorno; il divieto del −7% vale solo per aprire; chi esce può essere sostituito la sera stessa. Numero di azioni fermo.
9. **«A da sola, oltre i contanti»**: conto con A (50% di liquidità libera che rende il tasso dei contanti) meno i contanti sul 100%, cioè A netta meno mezzo tasso (lettura più severa). Accanto, senza decidere: la sola differenza comprati meno venduti.
10. **«La probabilità dell'esame»**: si applica ad A da sola (più severa che su P), con lo sconto per 3 versioni; gli Sharpe delle versioni sono quelli di A, B, C costruiti allo stesso modo. Accanto quella di P e quella di battere lo SPY.
11. **P**: SPY con dividendi (barre aggiustate) + A netta − 6,75%/360 sul 50% per i giorni di calendario. Nessun interesse sul ricavato delle vendite allo scoperto. «Rende più» = composto sugli stessi giorni; discesa sul composto, con tolleranza 1e-9.
12. **Correlazione con la notte**: serie 176 «V2 tutti 25, corti possibili» (e 50), spostata al giorno in cui il rendimento si realizza.
13. **Giorni 1-5 e «prima notte»**: rendimento medio per posizione da chiusura a chiusura per i giorni 1-5 e, accanto, la notte asta di chiusura → asta d'apertura (colonna `y`). Lordo, in punti base sul valore d'ingresso.
14. **Rimescolamenti**: punteggi mescolati dentro il giorno fra tutte le righe, stessi filtri, solo versione A, lettura intera (gli Sharpe di B e C restano quelli veri per lo sconto).
